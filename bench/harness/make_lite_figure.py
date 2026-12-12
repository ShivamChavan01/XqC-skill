"""Per-repo and per-track bars for the xQc-Bench Lite reference run.
Usage: make_lite_figure.py baseline_summary.json OUT.pdf"""
import json, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

s = json.load(open(sys.argv[1]))
BLUE, GREY, INK, MUTED = "#257de0", "#d9dce1", "#1f1f1f", "#6b6b6b"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5})

def panel(ax, data, title):
    items = sorted(data.items(), key=lambda kv: (-kv[1]["n"], kv[0]))
    labels = [k.split("/")[-1] for k, _ in items][::-1]
    n = [v["n"] for _, v in items][::-1]
    r = [v["resolved"] for _, v in items][::-1]
    y = range(len(labels))
    ax.barh(y, n, color=GREY, height=0.62, label="instances")
    ax.barh(y, r, color=BLUE, height=0.62, label="resolved")
    for yi, (ri, ni) in enumerate(zip(r, n)):
        ax.text(ni + 0.25, yi, f"{ri}/{ni}", va="center", color=INK, fontsize=8)
    ax.set_yticks(list(y)); ax.set_yticklabels(labels)
    ax.set_title(title, loc="left", fontsize=9, color=INK, fontweight="bold")
    ax.set_xlim(0, max(n) + 3)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    ax.spines["left"].set_color(MUTED); ax.spines["bottom"].set_color(MUTED)
    ax.tick_params(colors=INK)

fig, (a, b) = plt.subplots(1, 2, figsize=(7.0, 2.7), gridspec_kw={"width_ratios": [1.15, 1]})
panel(a, s["by_repo"], "by repository")
panel(b, s["by_track"], "by track")
a.legend(frameon=False, loc="lower right", fontsize=8)
fig.tight_layout()
fig.savefig(sys.argv[2])
