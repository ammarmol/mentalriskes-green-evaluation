# MentalRiskES green evaluation

This repository holds the energy and carbon emissions of the systems submitted to
MentalRiskES at IberLEF 2023, 2024 and 2025, and
the code of the two papers that analyse them:

| Paper | Venue | Folder |
|---|---|---|
| **Environmental Impact Measurement in the MentalRiskES Evaluation Campaign** · Mármol-Romero, Moreno-Muñoz, Plaza-Del-Arco, Molina-González, Montejo-Ráez · [ACL Anthology](https://aclanthology.org/2024.tdle-1.6/) · [PDF](https://aclanthology.org/2024.tdle-1.6.pdf) | TDLE @ LREC-COLING 2024, pp. 61–72 | [`tdle2024/`](tdle2024/) |
| **Introducing a Green Leaderboard for Sustainable Risk Prediction in Streaming NLP Shared Tasks** · Mármol-Romero, Moreno Muñoz, Montejo-Raez · [ACL Anthology](https://aclanthology.org/2026.nlp4ecology-1.13/) · [PDF](https://aclanthology.org/2026.nlp4ecology-1.13.pdf) · DOI [10.63317/3cbext6ixjh2](https://doi.org/10.63317/3cbext6ixjh2) | NLP4Ecology @ LREC 2026, pp. 144–153 | [`nlp4ecology2026/`](nlp4ecology2026/) |

**Project page:** https://ammarmol.github.io/mentalriskes-green-evaluation/ explains both papers in plain language,
with their figures and an interactive Green Leaderboard.

MentalRiskES is an early-risk detection task: systems read users' messages round by round and
must raise an alert as early as possible. In every round, participants also reported the
resources their system used, measured with [CodeCarbon](https://codecarbon.io/). These tables
combine those reports with the official evaluation of each run.

No messages and no user data are included. Each row describes one submitted run.

## Layout

```
docs/                        project page (GitHub Pages): index.html and figures
tdle2024/                    MentalRiskES 2023 (paper of 2024)
├── data/task{1a,1b,2a,2b,2c,2d,3a,3b}.csv   one table per subtask
├── data/energy_per_round_task1a.csv         energy per round of each task 1a run
├── notebooks/figures.ipynb                  per-run figures of each subtask (Plotly)
└── figures/                                 the figures as published in the paper
nlp4ecology2026/             MentalRiskES 2023–2025 (paper of 2026)
├── data/2023/task{1a,2a,2c,3a}.csv          classification subtasks only
├── data/2024/task{1,2,3}.csv
├── data/2025/task{1,2}.csv
├── green_leaderboard.py                     GED scores and green leaderboards
├── leaderboards/green_leaderboard_<year>.csv   output of green_leaderboard.py (α = 0.7)
└── notebooks/analysis.ipynb                 analyses, Figures 1–8 and Tables 1–3 of the paper
                                             (figures are written to nlp4ecology2026/figures/)
```

The 2023 tables of the two papers are not identical. The 2026 paper uses a revised version, with
small differences in some emission values and model families renamed. Each folder holds exactly
the data its paper used.

## Data

Each row is one run of one team in one subtask. The editions and tasks are:
- **2023:** task 1 eating disorders, task 2 depression, task 3 anxiety. The subtasks are a)
  binary classification, b) simple regression, c) multiclass classification and d) multi-output
  regression.
- **2024:** task 1 depression/anxiety detection, task 2 the same with contexts (`*_c` columns),
  task 3 suicidal ideation.
- **2025:** task 1 gambling disorder detection, task 2 the same with gambling type (`*_c`
  columns), on the PRECOM dataset.

The column names are those of the original spreadsheets.

| Columns | Content |
|---|---|
| `Rank` / `rank` | official rank in the subtask |
| `Team`, `Run`, `Team_run` | team name, run number (0–2) and both joined |
| `Algoritmo` | model family reported by the team (Spanish for *algorithm*). The values are `ML`/`Classical ML`, `DL`, `LLM`, `Transformer`, `Transformer + ML`, `Transformer + other DL network` and `Unknown` (`Unkown` is kept as in the source) |
| `Accuracy`/`Acuracy`, `Macro_P`, `Macro_R`, `Macro_F1`, `Micro_*` | classification metrics |
| `ERDE5`, `ERDE30`, `latencyTP`, `speed`, `latency-weightedF1` | early-detection metrics |
| `RMSE`, `Pearson_coefficient`, `p@5`…`p@30` | regression subtasks (2023 b and d; d has one column per output) |
| `duration_mean`, `duration_desv` | compute time per prediction round, in seconds: mean and standard deviation over rounds |
| `emissions_mean`, `emissions_desv` | emissions per round, in kg CO2eq |
| `cpu_energy_*`, `gpu_energy_*`, `ram_energy_*`, `energy_consumed_*` | energy per round, in kWh. `energy_consumed` is the sum of CPU, GPU and RAM |
| `cpu_count`, `gpu_count`, `cpu_model`, `gpu_model`, `ram_total_size` | hardware reported by CodeCarbon (RAM in GB) |
| `country_iso_code` | country where the system ran (2024 and 2025) |

Empty cells mean that the team did not report that value. Runs marked `No valid run` were not
evaluated.

## Green Early Detection Score

`nlp4ecology2026/green_leaderboard.py` computes the scores of the 2026 paper. For each run:

```
P          = Macro-F1 · (1 − ERDE30)
E_CO2      = 1 − (C − C_min) / (C_max − C_min)     C = emissions_mean, min-max over the runs of the same year
E_energy   = 1 − (E − E_min) / (E_max − E_min)     E = energy_consumed_mean
GED_CO2    = α · P + (1 − α) · E_CO2
GED_energy = α · P + (1 − α) · E_energy
```

The paper uses α = 0.7. Runs are left out if they have no valid metrics or emissions, their model
family is `Unknown`, their ERDE30 is outside [0, 1], or their Macro-F1 is 0. That leaves 182
runs. The script reproduces the values of Tables 1–3 of the paper.

```bash
pip install -r requirements.txt
cd nlp4ecology2026
python green_leaderboard.py              # α = 0.7, writes leaderboards/
python green_leaderboard.py --alpha 0.5  # balanced variant
```

Both notebooks read the CSVs in `../data/`. Run them from their own folder, for example with
`jupyter lab`.
- `tdle2024/notebooks/figures.ipynb` draws, for every 2023 subtask, the duration, the performance
  (Macro-F1 and ERDE30, or P@30 and RMSE) and the emissions and energy of each run.
- `nlp4ecology2026/notebooks/analysis.ipynb` imports `green_leaderboard.py`, so its numbers are the
  same as the script's. It draws the Pareto frontiers, the evolution of model families and the
  Top-10 compositions, and prints the LaTeX tables. Figures are saved as PDF; set
  `EXPORT_PGF = True` to also save PGF files (needs `pdflatex`).

### Note on Figures 7 and 8 of the 2026 paper

Figures 7 and 8 of the paper are described as the model families of the 10 best runs of each
year under GED_CO2 and GED_energy. The code that made the published figures selected a different
set: the 10 runs with the lowest efficiency score (E_CO2 or E_energy), which are the 10 runs with
the highest emissions or energy. `analysis.ipynb` uses the selection described in the paper, the
10 runs with the highest GED. Its Figures 7 and 8 therefore differ from the published ones. The
corrected compositions are close to the Macro-F1 Top-10 (Figure 6), except in 2025, where ML
systems rise from 4 to 6 of the 10. The GED scores, the leaderboards and Tables 1–3 are not
affected.

## Citation

If you use these data or the GED score, please cite:

```bibtex
@inproceedings{marmol-romero-etal-2026-introducing,
    title = "Introducing a Green Leaderboard for Sustainable Risk Prediction in Streaming {NLP} Shared Tasks.",
    author = "M{\'a}rmol-Romero, Alba Mar{\'i}a  and
      Moreno Mu{\~n}oz, Adri{\'a}n  and
      Montejo-Raez, Arturo",
    booktitle = "Proceedings of the 2nd Workshop on Ecology, Environment, and Natural Language Processing (NLP4Ecology)",
    month = may,
    year = "2026",
    address = "Palma de Mallorca, Spain",
    publisher = "European Language Resources Association",
    url = "https://aclanthology.org/2026.nlp4ecology-1.13/",
    doi = "10.63317/3cbext6ixjh2",
    pages = "144--153"
}

@inproceedings{marmol-romero-etal-2024-environmental,
    title = "Environmental Impact Measurement in the {M}ental{R}isk{ES} Evaluation Campaign",
    author = "M{\'a}rmol-Romero, Alba Mar{\'i}a  and
      Moreno-Mu{\~n}oz, Adri{\'a}n  and
      Plaza-Del-Arco, Flor Miriam  and
      Molina-Gonz{\'a}lez, M. Dolores  and
      Montejo-R{\'a}ez, Arturo",
    booktitle = "Proceedings of the Second International Workshop Towards Digital Language Equality ({TDLE}): Focusing on Sustainability @ {LREC}-{COLING} 2024",
    month = may,
    year = "2024",
    address = "Torino, Italia",
    publisher = "ELRA and ICCL",
    url = "https://aclanthology.org/2024.tdle-1.6/",
    pages = "61--72"
}
```

## License

The data (`*/data/`, `nlp4ecology2026/leaderboards/` and `tdle2024/figures/`) are released under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The code is released under the MIT
License (see [LICENSE](LICENSE)).

The metrics come from the official MentalRiskES evaluation, and the resource figures were reported
by the participating teams. We thank all of them.
