"""Green Early Detection (GED) leaderboard of MentalRiskES 2023-2025.

This script computes the scores of "Introducing a Green Leaderboard for Sustainable Risk
Prediction in Streaming NLP Shared Tasks" (NLP4Ecology @ LREC 2026). For each submitted run:

    P          = Macro-F1 * (1 - ERDE30)                    predictive effectiveness, in [0, 1]
    E_X        = 1 - (X - X_min) / (X_max - X_min)          efficiency, in [0, 1] (1 = most efficient)
    GED_CO2    = alpha * P + (1 - alpha) * E_CO2            X = mean CO2 emissions per prediction
    GED_energy = alpha * P + (1 - alpha) * E_energy         X = mean energy per prediction

X_min and X_max are taken over all runs of the same year (all tasks of that edition together),
because each edition has its own data and submission pool. The paper uses alpha = 0.7
("performance-oriented"); alpha = 0.5 gives the "balanced" variant.

Input:  data/<year>/<task>.csv, one row per run (see the README for the columns).
Output: leaderboards/green_leaderboard_<year>.csv, one row per run, sorted by task and GED_CO2.

Usage:
    python green_leaderboard.py                # alpha = 0.7
    python green_leaderboard.py --alpha 0.5    # writes green_leaderboard_<year>_alpha0.5.csv

The functions load() and add_scores() are also used by notebooks/analysis.ipynb.
"""
import argparse
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
NUMERIC = ["Macro_F1", "ERDE30", "emissions_mean", "energy_consumed_mean"]
LEADERBOARD_COLUMNS = [
    "year", "task", "GED_CO2_Rank", "GED_energy_Rank", "Rank", "Team", "Run", "Algoritmo",
    "Macro_F1", "ERDE30", "P", "emissions_mean", "energy_consumed_mean", "E_CO2", "E_energy",
    "GED_CO2", "GED_energy",
]


def load(data_dir: Path = HERE / "data") -> pd.DataFrame:
    """Read every data/<year>/<task>.csv into one table and keep the runs the paper scores.

    Adds the columns `year` (int) and `task` ("Task 1a", "Task 2", ...). A run is dropped when:
      - Macro-F1, ERDE30, emissions or energy is missing or not numeric (e.g. "No valid run");
      - its model family (`Algoritmo`) is "Unknown";
      - ERDE30 is outside [0, 1] or Macro-F1 is 0.
    The source data also spell the family "Unkown" in a few rows. As in the paper, those rows are
    kept here, so they count for the min-max normalisation of their year.
    """
    parts = []
    for f in sorted(data_dir.glob("*/*.csv")):
        d = pd.read_csv(f)
        d["year"] = int(f.parent.name)
        d["task"] = "Task " + f.stem.removeprefix("task")
        parts.append(d)
    df = pd.concat(parts, ignore_index=True)
    for c in NUMERIC:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=NUMERIC)
    df = df[df["Algoritmo"].str.lower() != "unknown"]
    df = df[df["ERDE30"].between(0, 1) & (df["Macro_F1"] > 0)]
    return df.reset_index(drop=True)


def efficiency(x: pd.Series) -> pd.Series:
    """Min-max efficiency score: 1 for the lowest value, 0 for the highest."""
    if x.max() == x.min():
        return pd.Series(1.0, index=x.index)
    return 1 - (x - x.min()) / (x.max() - x.min())


def add_scores(df: pd.DataFrame, alpha: float = 0.7) -> pd.DataFrame:
    """Return a copy of `df` with the official rank, P, E_CO2, E_energy, the GED scores and their ranks.

    `Rank` is the performance-only rank (by Macro-F1) within each year and task. The GED ranks are
    computed within each year and task as well. Ties share the best rank ("min" method).
    """
    if not 0 <= alpha <= 1:
        raise ValueError("alpha must be in [0, 1]")
    beta = 1 - alpha
    df = df.copy()
    df["Rank"] = df.groupby(["year", "task"])["Macro_F1"].rank(method="min", ascending=False).astype(int)
    df["P"] = df["Macro_F1"] * (1 - df["ERDE30"])
    df["E_CO2"] = df.groupby("year")["emissions_mean"].transform(efficiency)
    df["E_energy"] = df.groupby("year")["energy_consumed_mean"].transform(efficiency)
    df["GED_CO2"] = alpha * df["P"] + beta * df["E_CO2"]
    df["GED_energy"] = alpha * df["P"] + beta * df["E_energy"]
    for score in ("GED_CO2", "GED_energy"):
        df[f"{score}_Rank"] = (df.groupby(["year", "task"])[score]
                               .rank(method="min", ascending=False).astype(int))
    return df


def main():
    ap = argparse.ArgumentParser(description="Compute the Green Early Detection leaderboards.")
    ap.add_argument("--alpha", type=float, default=0.7, help="weight of P; beta = 1 - alpha (default 0.7)")
    ap.add_argument("--data", type=Path, default=HERE / "data", help="folder with <year>/<task>.csv")
    ap.add_argument("--out", type=Path, default=HERE / "leaderboards", help="output folder")
    args = ap.parse_args()

    lb = add_scores(load(args.data), args.alpha)[LEADERBOARD_COLUMNS]
    lb = lb.sort_values(["year", "task", "GED_CO2_Rank", "Rank"])
    args.out.mkdir(exist_ok=True)
    suffix = "" if args.alpha == 0.7 else f"_alpha{args.alpha:g}"
    for year, g in lb.groupby("year"):
        g.to_csv(args.out / f"green_leaderboard_{year}{suffix}.csv", index=False, float_format="%.6g")
    print(f"{len(lb)} runs scored, leaderboards written to {args.out}")

    # Short preview: the top 3 runs of each task under GED_CO2.
    show = ["GED_CO2_Rank", "GED_energy_Rank", "Rank", "Team", "Run", "Macro_F1", "ERDE30", "P",
            "GED_CO2", "GED_energy"]
    for (year, task), g in lb.groupby(["year", "task"]):
        print(f"\n{year} {task}\n" + g[show].head(3).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
