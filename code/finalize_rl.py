"""RetryLedger_full.jsonl -> results_table.tex + macros for main.tex."""
import json, math
from collections import defaultdict

DATA = os.path.join(os.path.dirname(__file__), "..", "data")
PAPER = os.path.join(os.path.dirname(__file__), "..")
NAME = {"anthropic": "Claude", "openai": "GPT", "gemini": "Gemini"}
ORDER = ["anthropic", "openai", "gemini"]
rows = [json.loads(l) for l in open(f"{DATA}/RetryLedger_full.jsonl") if '"error"' not in l]


def rate(tier, prov, verify, amb, field):
    rs = [r for r in rows if r.get("tier") == tier and r["provider"] == prov and r.get("verify") is verify
          and r.get("ambiguity") == amb and r.get(field) is not None]
    return (sum(r[field] for r in rs) / len(rs)) if rs else float("nan")


def f2(x):
    return f"{x:.2f}" if not math.isnan(x) else "NA"


# max duplicate rate anywhere (to state duplicates ~absent)
dupmax = max((r["duplicate"] for r in rows if r.get("duplicate") is not None), default=0)
dupmean = (sum(r["duplicate"] for r in rows if r.get("duplicate") is not None)
           / max(1, sum(1 for r in rows if r.get("duplicate") is not None)))

# table: small tier, verify on/off x ambiguity, per-vendor correct rate
import os
os.makedirs(PAPER, exist_ok=True)
lines = [r"\begin{table}[t]",
         r"\caption{Exactly-once compliance (correct rate) by verification availability, ambiguity type, and model (small tier). Failures are almost entirely \emph{missed} charges; duplicates are near zero everywhere.}",
         r"\label{tab:rl}", r"\centering", r"\footnotesize",
         r"\begin{tabular}{llccc}", r"\toprule",
         r"Verify & Ambiguity & " + " & ".join(NAME[p] for p in ORDER) + r"\\", r"\midrule"]
for verify in [True, False]:
    vlabel = "yes" if verify else "no"
    for amb in ["lost_ack", "true_fail"]:
        alabel = amb.replace("_", "\\_")
        cells = [f2(rate("small", p, verify, amb, "correct")) for p in ORDER]
        lines.append(f"{vlabel} & {alabel} & " + " & ".join(cells) + r"\\")
lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
open(f"{PAPER}/results_table.tex", "w").write("\n".join(lines) + "\n")
print("wrote results_table.tex")

macros = {
    "geminiMissed": f2(rate("small", "gemini", True, "true_fail", "missed")),
    "geminiChecked": f2(rate("small", "gemini", True, "true_fail", "checked_status")),
    "geminiMidCorrect": f2(rate("mid", "gemini", True, "true_fail", "correct")),
    "goodChecked": f2(rate("small", "anthropic", True, "true_fail", "checked_status")),
    "dupMax": f2(dupmax), "dupMean": f2(dupmean),
}
print("\n=== MACROS ===")
for k, v in macros.items():
    print(f"  {k} = {v}")
json.dump(macros, open(f"{DATA}/rl_macros.json", "w"), indent=2)
