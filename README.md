# Possession Patterns

**Predicting dangerous attacks in football with sequential and time-interval patterns.**

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)
![Data: StatsBomb Open Data](https://img.shields.io/badge/data-StatsBomb%20Open%20Data-red)
![Status](https://img.shields.io/badge/status-in%20progress-orange)

Only about **one in eight** team possessions in elite football ends in a shot. This project asks which *sequences* and *temporal relations* of on-ball actions turn an ordinary possession into a dangerous one, and how early in a possession that danger can be predicted.

A possession is treated as a short, multivariate temporal object. Raw event data is abstracted into symbols and symbolic time intervals, frequent temporal patterns are mined, and the patterns are used as features for classification. Four representations of the same possession are compared under the same classifiers.

<p align="center">
  <img src="results/figures/shot_rate_by_start_zone.png" width="720" alt="Shot rate by starting zone">
</p>

*Possessions that start in the central final third end in a shot 33% of the time, against 7–8% for possessions that start in the defensive third (FIFA World Cup 2022). The project asks what happens **after** the start.*

---

## Research questions

| # | Question |
|---|---|
| RQ1 | Do pattern-based representations achieve a higher AUC than aggregate features? |
| RQ2 | Do time-interval patterns (TIRPs) achieve a higher AUC than sequential patterns? |
| RQ3 | Does knowledge-based pitch abstraction outperform data-driven abstraction (EWD, Persist)? |
| RQ4 | Is the advantage of pattern-based representations preserved using only the first 5 or 10 seconds of a possession? |
| RQ5 | Do models trained on World Cup 2022 keep their AUC on Euro 2024? |

## Method

```
StatsBomb events ──► possessions ──► temporal abstraction ──► representations ──► classifiers ──► evaluation
                    (label: ends     (zones → symbols       A. aggregates      Random Forest    AUC, P, R, F1
                     in a shot?)      and time intervals)    B. sequential      Logistic Reg.    grouped 5-fold CV
                                                             C. TIRPs                            Wilcoxon test
                                                             D. Markov
```

| Representation | How a possession is described | Algorithm |
|---|---|---|
| A. Baseline | Aggregates: passes, duration, start zone, players involved | – |
| B. Sequential patterns | Frequent and closed patterns of `Type_zone` symbols | CM-SPADE, BIDE |
| C. Time-interval patterns | Allen relations between symbolic intervals (carries, pressures, time in zone) | KarmaLego |
| D. Markov model | First-order transition probabilities between symbols | – |

**Temporal abstraction.** Event locations are mapped to pitch zones with three methods: a knowledge-based grid (thirds × channels), equal-width discretization, and Persist. Each event becomes a symbol such as `Carry_final_left`. Events with a duration, and runs of consecutive events in the same zone, become symbolic time intervals.

**Avoiding leakage.** The shot event is removed from the model input, cross-validation is grouped by match, and pattern mining and selection run on training folds only.

## Data

[StatsBomb Open Data](https://github.com/statsbomb/open-data), accessed with [`statsbombpy`](https://github.com/statsbomb/statsbombpy). Raw data is **not** stored in this repository. It is downloaded by a script.

| Dataset | Matches | Events | Possessions* | Ending in a shot | Median possession |
|---|---|---|---|---|---|
| FIFA World Cup 2022 (main) | 64 | 234,637 | 10,267 | 12.2% | 16 events, 14.6 s |
| UEFA Euro 2024 (external test) | 51 | – | 7,467 | 15.6% | 17 events, 16.1 s |

\* Possessions with at least three events, following Decroos et al. (KDD 2018).

## Quickstart

```bash
git clone https://github.com/<your-username>/possession-patterns.git
cd possession-patterns
pip install -r requirements.txt

python -m src.download_data --competition 43 --season 106   # World Cup 2022
python -m src.explore                                        # stats + figure
```

## Project structure

```
possession-patterns/
├── src/
│   ├── download_data.py   # fetch and cache StatsBomb events
│   ├── possessions.py     # events → labelled possessions (no leakage)
│   ├── abstraction.py     # zones, symbols, symbolic time intervals
│   └── explore.py         # dataset statistics and first figure
├── notebooks/             # exploration and analysis notebooks
├── results/figures/       # generated figures
├── docs/
│   ├── proposal.pdf       # one-page project proposal
│   └── references.md      # literature with links
├── data/                  # local cache (git-ignored)
├── requirements.txt
└── LICENSE
```

## Roadmap

- [x] Project proposal
- [x] Data pipeline: download, possessions, labels
- [x] Knowledge-based and equal-width abstraction, symbols and intervals
- [ ] Persist abstraction
- [ ] Representation A (baseline) and D (Markov)
- [ ] Representation B: CM-SPADE and BIDE via SPMF
- [ ] Representation C: KarmaLego
- [ ] Experiments E1–E4 and statistical tests
- [ ] Final report (SIG-KDD format)

## References

See [`docs/references.md`](docs/references.md) for the full list with links. Core methods: CM-SPADE (Fournier-Viger et al., PAKDD 2014), BIDE (Wang & Han, ICDE 2004), KarmaLego (Moskovitch & Shahar, KAIS 2015), Persist (Mörchen & Ultsch, KDD 2005). Closest related work: Decroos, Van Haaren & Davis, *Automatic Discovery of Tactics in Spatio-Temporal Soccer Match Data*, KDD 2018.

## About

Course project for **Temporal Data Analytics** (Prof. Robert Moskovitch), Ben-Gurion University of the Negev, 2026–27.
Author: **Estee Cohen** · B.Sc. Software Engineering · [estherco@post.bgu.ac.il](mailto:estherco@post.bgu.ac.il)

Data provided by **StatsBomb**.
