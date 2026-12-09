# RadarCrowd: event-triggered passability reporting for corridor radar nodes

Code, scenarios and result tables for the Letter "Event-Triggered Passability Reporting for Corridor Radar Nodes in Crowded Emergency Departments" (submitted to IEEE Embedded Systems Letters).

The results come from simulation and an analytic memory and computation budget. No hardware was built.

## Layout
- `Assets/RadarCrowd/Scripts` - Unity (6000.3.2f1) simulation: pedestrian model, radar sensing (`Sensing/`), router (`Control/`), experiment runner (`Experiment/`), hospital layout (`World/`).
- `Assets/RadarCrowd/Scenes`, `Prefabs`, `Editor` - scene, prefabs and build/export tooling. 3D models (`Models/`) are omitted; see "Not included".
- `Tools/` - Python/shell scripts: config generation (`make_*_configs.py`), run launchers (`run_*.sh`), analysis (`sweep_analysis.py`, `final_analysis.py`), analytic budget (`node_budget.py`), calibration and validation (`fit_calibration.py`, `juelich_*.py`, `nhamcs_*.py`).
- `Docs/results` - result tables behind the Letter (`sweep_summary.csv`, `node_budget.csv`, `final_*.csv`, `final_report.txt`).
- `Docs/validation` - pedestrian fundamental-diagram validation tables.
- `Docs/radar_spec_v0.4.md` - sensor and model specification. `Docs/layout.json` - ED layout.
- `Docs/paper` - LaTeX source, PDF and figure script of the Letter.
- `Data/derived` - quantities derived from NHAMCS 2016-2019 public-use files (ED arrival profile, triage mix, length-of-visit quantiles).

## Reproduce
1. Analytic budget: `python Tools/node_budget.py` (writes the memory and operations table).
2. Figure from the included tables: `cd Docs/paper && python make_fig.py`. The analysis scripts `Tools/sweep_analysis.py` and `Tools/final_analysis.py` read raw per-run outputs from `Runs/` (not included) and write the tables in `Docs/results`.
3. Simulation: open the project in Unity 6000.3.2f1, build the player with the scripts in `Assets/RadarCrowd/Editor`, then `EXE=<player> Tools/run_configs.sh <out_dir> <parallel_jobs>` on configs from `Tools/make_sweep_configs.py` or `Tools/make_final_configs.py`. Set `PY` to your Python interpreter for `run_final_campaign.sh`.
4. Determinism: launch the player with `-job-worker-count 0`; NavMesh queries on job workers make identical runs diverge otherwise. Run any config twice and compare outputs.

Python dependencies: numpy, pandas, scipy, matplotlib.

## Not included
- Raw NHAMCS files and the Juelich pedestrian data (public, obtainable from CDC/NCHS and the Juelich data archive); only derived tables are here.
- Raw per-run outputs (about 22 GB); the summary tables in `Docs/results` are what the Letter reports.
- 3D model assets.

## License
MIT (see `LICENSE`). Data derived from public sources keep the terms of those sources.
