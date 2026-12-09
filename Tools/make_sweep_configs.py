"""Sensor-node and network design sweep (one factor at a time) for the embedded-systems letter.
Base: condition C3 (Doppler + static channel) of the final experiment, scenarios WUS (closure detection) and NUK (stretcher
routing), seeds 1-5. Periodic mode: report period (radar.reportDt), report latency (latencySec), report loss (lossProb),
grid cell size (radar.staticCellSize; the obstacle size threshold and the false-cell probability are scaled to keep the same
physical area: obstacleMinCells = 4 (0.5/cell)^2, staticFalseCellProb = 0.002 (cell/0.5)^2) and obstacle confirmation time
(radar.obstacleMinSeconds). Event-triggered mode (radar.eventTriggered): message only when the cell state changed, plus a
heartbeat (heartbeatDt) and optional repeats of event messages (eventRepeats), also under loss.
Usage: python Tools/make_sweep_configs.py [out_dir_name] [seeds] [extreme]"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Runs" / (sys.argv[1] if len(sys.argv) > 1 else "sweep")
SEEDS = range(1, int(sys.argv[2]) + 1 if len(sys.argv) > 2 else 6)
EVT = {"eventTriggered": True}
SWEEPS = {
    "rep10": {"radar": {"reportDt": 10.0}},
    "rep30": {"radar": {"reportDt": 30.0}},
    "lat10": {"latencySec": 10.0},
    "loss30": {"lossProb": 0.3},
    "loss70": {"lossProb": 0.7},
    "rep30loss30": {"radar": {"reportDt": 30.0}, "lossProb": 0.3},
    "cell025": {"radar": {"staticCellSize": 0.25, "obstacleMinCells": 16, "staticFalseCellProb": 0.0005}},
    "cell100": {"radar": {"staticCellSize": 1.0, "obstacleMinCells": 1, "staticFalseCellProb": 0.008}},
    "conf05": {"radar": {"obstacleMinSeconds": 5.0}},
    "conf30": {"radar": {"obstacleMinSeconds": 30.0}},
    "evt30": {"radar": {**EVT, "heartbeatDt": 30.0}},
    "evt60": {"radar": {**EVT, "heartbeatDt": 60.0}},
    "evt30r2": {"radar": {**EVT, "heartbeatDt": 30.0, "eventRepeats": 2}},
    "evt30loss30": {"radar": {**EVT, "heartbeatDt": 30.0}, "lossProb": 0.3},
    "evt30r3loss30": {"radar": {**EVT, "heartbeatDt": 30.0, "eventRepeats": 3}, "lossProb": 0.3},
}
# second sweep: towards the limits of the operating envelope, and passability-only reporting (densityStep so large that a
# density change never triggers a message: only free width, obstacle flag, heartbeat and repeats are sent)
SWEEPS_EXTREME = {
    "rep60": {"radar": {"reportDt": 60.0}},
    "rep120": {"radar": {"reportDt": 120.0}},
    "rep300": {"radar": {"reportDt": 300.0}},
    "lat30": {"latencySec": 30.0},
    "lat120": {"latencySec": 120.0},
    "loss90": {"lossProb": 0.9},
    "loss97": {"lossProb": 0.97},
    "conf60": {"radar": {"obstacleMinSeconds": 60.0}},
    "conf120": {"radar": {"obstacleMinSeconds": 120.0}},
    "cell200": {"radar": {"staticCellSize": 2.0, "obstacleMinCells": 1, "staticFalseCellProb": 0.032}},
    "pass30": {"radar": {**EVT, "heartbeatDt": 30.0, "densityStep": 1000.0}},
    "pass60": {"radar": {**EVT, "heartbeatDt": 60.0, "densityStep": 1000.0}},
    "pass300": {"radar": {**EVT, "heartbeatDt": 300.0, "densityStep": 1000.0}},
    "pass300loss30": {"radar": {**EVT, "heartbeatDt": 300.0, "densityStep": 1000.0}, "lossProb": 0.3},
    "pass300loss70": {"radar": {**EVT, "heartbeatDt": 300.0, "densityStep": 1000.0}, "lossProb": 0.7},
}
# third sweep: passability-only reporting with repeated event messages under loss (WUS; NUK for the two lossiest cases)
PASS = {**EVT, "densityStep": 1000.0}
SWEEPS_REPEATS = {
    "pass60loss30": {"radar": {**PASS, "heartbeatDt": 60.0}, "lossProb": 0.3},
    "pass60loss70": {"radar": {**PASS, "heartbeatDt": 60.0}, "lossProb": 0.7},
    "pass60r3loss30": {"radar": {**PASS, "heartbeatDt": 60.0, "eventRepeats": 3}, "lossProb": 0.3},
    "pass60r3loss70": {"radar": {**PASS, "heartbeatDt": 60.0, "eventRepeats": 3}, "lossProb": 0.7},
    "pass300r3loss70": {"radar": {**PASS, "heartbeatDt": 300.0, "eventRepeats": 3}, "lossProb": 0.7},
}
NUK_TAGS = None
if len(sys.argv) > 3 and sys.argv[3] == "extreme":
    SWEEPS = SWEEPS_EXTREME
if len(sys.argv) > 3 and sys.argv[3] == "repeats":
    SWEEPS = SWEEPS_REPEATS
    NUK_TAGS = {"pass60r3loss70", "pass300r3loss70"}
OUT.mkdir(parents=True, exist_ok=True)
n = 0
for scenario in ("WUS", "NUK"):
    for seed in SEEDS:
        base = json.loads((ROOT / "Runs" / "final" / f"{scenario}_DopplerStatic_s{seed:02d}.json").read_text())
        for tag, change in SWEEPS.items():
            if NUK_TAGS is not None and scenario == "NUK" and tag not in NUK_TAGS:
                continue
            cfg = dict(base)
            cfg["runId"] = f"{scenario}_{tag}_s{seed:02d}"
            for key, value in change.items():
                cfg[key] = {**cfg.get(key, {}), **value} if isinstance(value, dict) else value
            (OUT / f"{cfg['runId']}.json").write_text(json.dumps(cfg))
            n += 1
print(f"{n} configs in {OUT}")
