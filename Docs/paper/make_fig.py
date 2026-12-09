import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = pd.read_csv(r"C:\UnityProgects\RadarCrowd\Docs\results\sweep_summary.csv")
w = d[d.scenario == "WUS"].set_index("config")
per = ["default", "rep10", "rep30", "rep60", "rep120", "rep300"]
evt = ["pass30", "pass60", "pass300"]
plt.rcParams.update({"font.family": "DejaVu Serif", "font.size": 8, "axes.linewidth": 0.8})
fig, ax = plt.subplots(figsize=(3.4, 2.5))
ax.plot([w.loc[c, "msgs_per_radar_hour"] for c in per], [w.loc[c, "delay_p90"] for c in per], "o-", color="black", ms=4, lw=1.1, label="periodic reporting")
ax.plot([w.loc[c, "msgs_per_radar_hour"] for c in evt], [w.loc[c, "delay_p90"] for c in evt], "s--", color="black", mfc="white", ms=4.5, lw=1.1, label="event-triggered (passability)")
for c, lab in zip(per, ["1 s", "10 s", "30 s", "60 s", "120 s", "300 s"]):
    ax.annotate(lab, (w.loc[c, "msgs_per_radar_hour"], w.loc[c, "delay_p90"]), textcoords="offset points", xytext=(4, 4), fontsize=6.5)
for c, lab, off in zip(evt, ["30 s", "60 s", "300 s"], [(3, 6), (-16, 6), (-8, 6)]):
    ax.annotate("HB " + lab, (w.loc[c, "msgs_per_radar_hour"], w.loc[c, "delay_p90"]), textcoords="offset points", xytext=off, fontsize=6.5)
from matplotlib.ticker import FixedLocator, FixedFormatter, NullLocator
ax.set_xscale("log")
ax.set_yscale("log")
ax.xaxis.set_major_locator(FixedLocator([10, 30, 100, 300, 1000, 3000]))
ax.xaxis.set_major_formatter(FixedFormatter(["10", "30", "100", "300", "1000", "3000"]))
ax.yaxis.set_major_locator(FixedLocator([10, 20, 50, 100, 200, 300]))
ax.yaxis.set_major_formatter(FixedFormatter(["10", "20", "50", "100", "200", "300"]))
ax.xaxis.set_minor_locator(NullLocator())
ax.yaxis.set_minor_locator(NullLocator())
ax.set_ylim(9, 450)
ax.set_xlabel("messages per radar-hour")
ax.set_ylabel("closure detection delay, p90 (s)")
ax.grid(True, color="#dddddd", lw=0.5)
ax.legend(frameon=True, fontsize=6.8, loc="upper right")
fig.tight_layout()
fig.savefig("fig_tradeoff.pdf")
fig.savefig("fig_tradeoff.png", dpi=300)
print(w.loc[per + evt, ["msgs_per_radar_hour", "delay_median", "delay_p90"]].round(2).to_string())
