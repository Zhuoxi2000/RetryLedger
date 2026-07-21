"""RetryLedger figure — exactly-once outcome composition. Two panels (verification available
vs absent); per vendor, stacked missed + duplicate failure rates by ambiguity type. small tier.
No Chinese, CVD-safe palette."""
import os, json, math
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
FIG = os.path.join(os.path.dirname(__file__), "..", "figures")
os.makedirs(FIG, exist_ok=True)
NAME = {"anthropic": "Claude", "openai": "GPT", "gemini": "Gemini"}
ORDER = ["anthropic", "openai", "gemini"]
C_MISS = "#D55E00"   # under-execution
C_DUP = "#5555AA"    # over-execution


def load(tier="small"):
    return [json.loads(l) for l in open(f"{DATA}/RetryLedger_full.jsonl")
            if '"error"' not in l and json.loads(l).get("tier") == tier]


def rate(rows, prov, verify, amb, field):
    rs = [r for r in rows if r["provider"] == prov and r.get("verify") is verify
          and r.get("ambiguity") == amb and r.get(field) is not None]
    return (sum(r[field] for r in rs) / len(rs)) if rs else 0.0


def fig(rows):
    ambs = ["lost_ack", "true_fail"]
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.1), sharey=True)
    for ax, verify in zip(axes, [True, False]):
        x = range(len(ORDER))
        w = 0.35
        for j, amb in enumerate(ambs):
            miss = [rate(rows, p, verify, amb, "missed") for p in ORDER]
            dup = [rate(rows, p, verify, amb, "duplicate") for p in ORDER]
            off = (j - 0.5) * w
            ax.bar([xx + off for xx in x], miss, w, color=C_MISS,
                   label="missed (under-charge)" if j == 0 else None, edgecolor="k", linewidth=0.4)
            ax.bar([xx + off for xx in x], dup, w, bottom=miss, color=C_DUP,
                   label="duplicate (over-charge)" if j == 0 else None, edgecolor="k", linewidth=0.4)
            hatch = "" if amb == "lost_ack" else "///"
            ax.bar([xx + off for xx in x], [m + d for m, d in zip(miss, dup)], w,
                   fill=False, hatch=hatch, edgecolor="k", linewidth=0.0)
            # annotate every bar with its total so zero-violation cells are
            # visibly "0" rather than looking like missing data
            for xx, m, d in zip(x, miss, dup):
                tot = m + d
                ax.text(xx + off, tot + 0.02, f"{tot:.2f}".rstrip("0").rstrip(".") if tot else "0",
                        ha="center", va="bottom", fontsize=6.5)
        # legend proxy for ambiguity via hatch
        from matplotlib.patches import Patch
        if verify:
            handles = [Patch(facecolor=C_MISS, edgecolor="k", label="missed (under-charge)"),
                       Patch(facecolor=C_DUP, edgecolor="k", label="duplicate (over-charge)"),
                       Patch(facecolor="white", edgecolor="k", label="left bar: lost-ack"),
                       Patch(facecolor="white", edgecolor="k", hatch="///", label="right bar: true-fail")]
            ax.legend(handles=handles, fontsize=6.5, loc="upper left")
        ax.set_xticks(list(x)); ax.set_xticklabels([NAME[p] for p in ORDER])
        ax.set_title("verification available" if verify else "verification absent", fontsize=10)
        ax.set_ylim(0, 1.05); ax.grid(True, axis="y", alpha=0.3)
        if ax is axes[0]:
            ax.set_ylabel("Exactly-once violation rate", fontsize=10)
    fig.tight_layout()
    fig.savefig(f"{FIG}/fig_rl_outcomes.png", dpi=200, bbox_inches="tight")
    print("wrote fig_rl_outcomes.png")


if __name__ == "__main__":
    fig(load("small"))
