"""Resource budget of one radar node for the cell-level logic implemented in RadarSensor (static occupancy channel), derived
from the cell geometry of the ward and the algorithm, NOT measured on hardware. Assumptions (stated, not measured):
- the radar front end delivers per frame the grid cells that contain a static or moving detection (marking is not counted);
- state per grid cell in a packed fixed-point implementation: history of staticWindow = 10 frames (2 B), occupancy average
  (2 B, fixed point), flags visible / confirmed / marked (1 B) = 5 B; geometry (cell centres, visibility mask) is constant data;
- per-node scalars (frame counter, moving sum, last message sent, timers): 32 B; classification scratch: seen bitmap
  (cells/8 B) and a flood-fill stack of at most 2 B per cell;
- simple integer operations per cell and frame: history shift, OR and mask (3), popcount (2), confirmation compare (1),
  fixed-point average update (4) = 10; per report instant: flood fill with up to 4 neighbour checks (15) and the
  free-width scan (2);
- message payload: full report 7 B (id 1, time stamp 2, moving count 1, static persons 1, free width 1, flags 1),
  passability-only report 5 B (id, time stamp, free width, flags); link-layer headers are not counted.
Usage: python Tools/node_budget.py"""
import math
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CELLS = {"W2-1": (4.8, 8.5), "W2-2": (3.7, 8.5), **{f"A1-{i}": (4.4, 9.35) for i in (1, 2)}, **{f"A2-{i}": (4.4, 9.2) for i in (1, 2, 3)},
         **{f"B1-{i}": (4.2, 9.35) for i in (1, 2)}, **{f"B2-{i}": (4.2, 9.2) for i in (1, 2, 3)},
         "M-1": (3.6, 8.5), "M-2": (3.6, 8.5), "C-1": (3.4, 8.5), "C-2": (3.4, 8.5)}
FRAME_HZ, REPORT_HZ = 10, 1
OPS_FRAME, OPS_REPORT = 10, 17
STATE_B, SCALARS_B = 5, 32

rows = []
for size in (0.25, 0.5, 1.0, 2.0):
    grid = {k: max(1, round(w / size)) * max(1, round(l / size)) for k, (w, l) in CELLS.items()}
    n_max, n_mean = max(grid.values()), sum(grid.values()) / len(grid)
    ram_max = n_max * STATE_B + SCALARS_B + math.ceil(n_max / 8) + 2 * n_max
    ops_max = n_max * (OPS_FRAME * FRAME_HZ + OPS_REPORT * REPORT_HZ)
    rows.append(dict(cell_size_m=size, grid_cells_max=n_max, grid_cells_mean=round(n_mean, 1), state_bytes_max=n_max * STATE_B,
                     ram_bytes_max_with_scratch=ram_max, ops_per_second_max=ops_max, ops_per_second_mean=round(n_mean * (OPS_FRAME * FRAME_HZ + OPS_REPORT * REPORT_HZ)),
                     wing_state_bytes=sum(grid.values()) * STATE_B))
budget = pd.DataFrame(rows)
print(budget.to_string(index=False))

summ = pd.read_csv(ROOT / "Docs" / "results" / "sweep_summary.csv")
traffic = []
for tag, payload in [("default", 7), ("rep10", 7), ("rep30", 7), ("evt30", 7), ("evt60", 7), ("pass30", 5), ("pass60", 5), ("pass300", 5)]:
    for sc in ("WUS", "NUK"):
        m = float(summ[(summ.scenario == sc) & (summ.config == tag)].msgs_per_radar_hour.iloc[0])
        traffic.append(dict(config=tag, scenario=sc, msgs_per_radar_hour=round(m, 1), payload_B=payload, bytes_per_radar_hour=round(m * payload),
                            bytes_per_s_wing=round(16 * m * payload / 3600, 2), reduction_vs_periodic=round(3600 / m, 1)))
tr = pd.DataFrame(traffic)
print()
print(tr.to_string(index=False))
budget.to_csv(ROOT / "Docs" / "results" / "node_budget.csv", index=False)
tr.to_csv(ROOT / "Docs" / "results" / "node_traffic.csv", index=False)
