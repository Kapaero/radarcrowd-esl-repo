"""Analysis of the sensor-node design sweep (Runs/sweep): traffic, closure detection, false closures and routing benefit
relative to the default periodic C3 radar, C0 (no sensing) and C1 (perfect sensor) of the final experiment (seeds 1-5).
Usage: python Tools/sweep_analysis.py"""
import json
import statistics as st
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
SWEEPS_DIRS, FINAL = [ROOT / "Runs" / "sweep", ROOT / "Runs" / "sweep2"], ROOT / "Runs" / "final"
OUT = ROOT / "Docs" / "results"
SEEDS = range(1, 6)
WARMUP, RADARS, HOURS = 7200.0, 16, 10
TAGS2 = ["rep60", "rep120", "rep300", "lat30", "lat120", "loss90", "loss97", "conf60", "conf120", "cell200", "pass30", "pass60", "pass300",
         "pass300loss30", "pass300loss70"]
TAGS = ["default", "rep10", "rep30", "lat10", "loss30", "loss70", "rep30loss30", "cell025", "cell100", "conf05", "conf30",
        "evt30", "evt60", "evt30r2", "evt30loss30", "evt30r3loss30"] + TAGS2


def run_dir(scenario, tag, seed):
    if tag == "default":
        return FINAL / f"{scenario}_DopplerStatic_s{seed:02d}"
    for d in SWEEPS_DIRS:
        if (d / f"{scenario}_{tag}_s{seed:02d}").exists():
            return d / f"{scenario}_{tag}_s{seed:02d}"
    raise FileNotFoundError(f"{scenario}_{tag}_s{seed:02d}")


def stretcher_mean(d):
    t = pd.read_csv(d / "trips.csv")
    t = t[(t.t_start >= WARMUP) & (t.stretcher == 1) & (t.kind != "ward_from_corridor")]
    return (t.t_end - t.t_start).mean()


def closure_encounters(d):
    t = pd.read_csv(d / "trips.csv")
    t = t[(t.t_start >= WARMUP) & (t.kind != "ward_from_corridor")]
    c = pd.read_csv(d / "schedule_closures.csv")
    during = np.array([((c.start_s < e) & (c.end_s > s)).any() for s, e in zip(t.t_start, t.t_end)], dtype=bool)
    sel = t[during]
    return 100 * sel.blocked.sum() / max(len(sel), 1)


def sensing(d, scenario):
    cells = pd.read_csv(d / "cells.csv", usecols=["t", "cell", "true_free_w", "sensed", "sensed_free_w"])
    cells = cells[cells.t >= WARMUP]
    sensed = cells[cells.sensed == 1]
    true_ok, flagged = sensed.true_free_w >= 1.2, sensed.sensed_free_w < 1.2
    out = dict(false_share=(flagged & true_ok).sum() / max(true_ok.sum(), 1), delays=[], closures=0, detected=0)
    if scenario == "WUS":
        c = pd.read_csv(d / "schedule_closures.csv")
        c = c[(c.start_s >= WARMUP) & (c.end_s <= cells.t.max())]
        for _, k in c.iterrows():
            rows = cells[(cells.cell == k.cell) & (cells.t >= k.start_s) & (cells.t <= k.end_s)]
            hit = rows[rows.sensed_free_w < 1.2]
            out["closures"] += 1
            if len(hit):
                out["detected"] += 1
                out["delays"].append(hit.t.min() - k.start_s)
    return out


rows = []
for scenario in ("WUS", "NUK"):
    base = {s: dict(c0=stretcher_mean(FINAL / f"{scenario}_NoSensing_s{s:02d}"), c1=stretcher_mean(FINAL / f"{scenario}_Oracle_s{s:02d}"),
                    enc0=closure_encounters(FINAL / f"{scenario}_NoSensing_s{s:02d}")) for s in SEEDS}
    ref = {}
    for tag in TAGS:
        sent, lost, fs, delays, closures, detected, strm, enc = [], [], [], [], 0, 0, [], []
        for s in SEEDS:
            d = run_dir(scenario, tag, s)
            summ = json.loads((d / "summary.json").read_text())
            sent.append(summ["radar_reports_sent"] / (RADARS * HOURS))
            lost.append(summ["radar_reports_lost"] / max(summ["radar_reports_sent"], 1))
            se = sensing(d, scenario)
            fs.append(se["false_share"]); delays += se["delays"]; closures += se["closures"]; detected += se["detected"]
            strm.append(stretcher_mean(d)); enc.append(closure_encounters(d))
        if tag == "default":
            ref = dict(strm=np.array(strm), enc=np.array(enc))
        c0 = np.array([base[s]["c0"] for s in SEEDS]); c1 = np.array([base[s]["c1"] for s in SEEDS]); enc0 = np.array([base[s]["enc0"] for s in SEEDS])
        diff = np.array(strm) - c0
        half = stats.t.ppf(.975, len(diff) - 1) * diff.std(ddof=1) / np.sqrt(len(diff))
        gain_ref = (c0 - ref["strm"]).mean()
        rows.append(dict(scenario=scenario, config=tag, msgs_per_radar_hour=np.mean(sent), loss_share=np.mean(lost), false_closed_share=np.mean(fs),
                         closures=closures, detected_share=detected / closures if closures else np.nan,
                         delay_median=st.median(delays) if delays else np.nan, delay_p90=float(np.percentile(delays, 90)) if delays else np.nan,
                         stretcher_trip_vs_c0=diff.mean(), stretcher_ci=half, benefit_retained=(c0 - np.array(strm)).mean() / gain_ref if gain_ref else np.nan,
                         closure_enc_per100=np.mean(enc), closure_enc_c0=enc0.mean()))
        print(rows[-1], flush=True)
df = pd.DataFrame(rows)
OUT.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT / "sweep_summary.csv", index=False)
with pd.option_context("display.width", 250, "display.max_columns", 30):
    for sc in ("WUS", "NUK"):
        print("\n==", sc)
        cols = ["config", "msgs_per_radar_hour", "loss_share", "false_closed_share"] + (["detected_share", "delay_median", "delay_p90", "closure_enc_per100"] if sc == "WUS"
                else ["stretcher_trip_vs_c0", "stretcher_ci", "benefit_retained"])
        print(df[df.scenario == sc][cols].round(3).to_string(index=False))
