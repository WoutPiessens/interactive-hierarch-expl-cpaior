"""The paper's two tables of the sweep, in LaTeX: per bin of the size of the smallest target
(tab:judgments-steps-bins) and per problem class (tab:judgments-steps-classes).

Usage, from the experiments folder:
    python analysis/tables.py [results/sweep.jsonl] [analysis/tables.tex]

Reads the sweep as `report.py` does, with all its checks, and writes both tables. Per group of
scenarios and per strategy: the mean number of judgments per scenario (in total, of groups, and
of primitive constraints: the leaves of the hierarchy), the mean number of steps per scenario
(in total and per type; a prune step counts once, however many items it prunes, and a flat
method's acceptance of an MCS is not a step), and the number
of scenarios repaired within the time limit. Means are over all runs, those that timed out with
their judgments and steps up to the time limit. A column is filled only for the strategies that
can have it ("--" otherwise); within a group, the best value of each column is bold: the lowest,
and the highest number repaired. The strategies appear as the paper's macros: \\mcsnaive{}
(Flat-Naive), \\mcsenum{} (Flat-Prune), \\hierarch{} (Hierarch-Greedy) and \\hierarchstrict{}
(Hierarch-Cautious).
"""
import sys

from report import BINS, FAMILIES, METHODS, load, mean

MACRO = {"flat-naive": r"\mcsnaive{}", "flat-prune": r"\mcsenum{}",
         "hierarch-greedy": r"\hierarch{}", "hierarch-cautious": r"\hierarchstrict{}"}
# The step types, and the strategies (indices into METHODS) that have them.
STEP_TYPES = [("explore", {2, 3}), ("commit", {2, 3}), ("backtrack", {2, 3}),
              ("prune", {1, 2, 3}), ("continue", {0, 1})]


def steps(s, i):
    """The steps of strategy i: those of the types shown for it. A flat method records the
    acceptance of an MCS, which ends the run, as a commit; it is not counted as a step."""
    return sum(s["types"][t] for t, shown in STEP_TYPES if i in shown)


# The columns: the value of a run of strategy i, and the strategies that have it.
COLUMNS = [
    (lambda s, i: s["judgements"], {1, 2, 3}),
    (lambda s, i: s["judg_group"], {2, 3}),
    (lambda s, i: s["judg_prim"], {1, 2, 3}),
    (steps, {0, 1, 2, 3}),
] + [(lambda s, i, t=t: s["types"][t], shown) for t, shown in STEP_TYPES]
NOTE = ("the number of scenarios each method repaired within the time limit, and the mean number "
        "of judgments and steps per scenario; $n$ is the number of scenarios in the group. The "
        "judgments and steps of runs that timed out are included. Judgments are split by the "
        "item judged: a group or a primitive constraint (a leaf node in the constraint hierarchy "
        "is considered to be a primitive constraint). Steps are split by the type of step (see "
        "Subsection~\\ref{sec:framework}).")
BIN_LABELS = {"<=5": "1--5", "6-10": "6--10", "11-15": "11--15"}


def column(values, shown):
    """One column of a group: the values, with "--" for the strategies without it, and the
    lowest value in bold."""
    text = [f"{v:.1f}" if i in shown else "--" for i, v in enumerate(values)]
    best = min((t for i, t in enumerate(text) if i in shown), key=float)
    return [rf"\textbf{{{t}}}" if i in shown and t == best else t for i, t in enumerate(text)]


def table(runs, groups, head, caption, label):
    out = [r"\begin{table}[t]", r"\centering", rf"\caption{{{caption}}}", rf"\label{{{label}}}",
           r"\setlength{\tabcolsep}{2pt}", r"\footnotesize",
           r"\resizebox{\textwidth}{!}{\begin{tabular}{ll|rrr|rrrrrr|r}", r"\toprule",
           rf"{head} & Method & \multicolumn{{3}}{{c|}}{{Judgments}} & "
           rf"\multicolumn{{6}}{{c|}}{{Steps}} & Repaired \\",
           r"\cmidrule(lr){3-5} \cmidrule(lr){6-11}",
           r" & & Total & Group & Prim. & Total & Expl. & Comm. & Backtr. & Prune & Cont. & \\"]
    for name, select in groups:
        rs = [[s for s in runs[m] if select(s)] for m in METHODS]
        n = len(rs[0])
        assert all(len(x) == n for x in rs)
        cols = [column([mean(f(s, i) for s in x) for i, x in enumerate(rs)], shown)
                for f, shown in COLUMNS]
        repaired = [sum(s["finished"] for s in x) for x in rs]
        cells = [f"{k} ({round(100 * k / n)}\\%)" for k in repaired]
        cells = [rf"\textbf{{{t}}}" if k == max(repaired) else t for k, t in zip(repaired, cells)]
        out.append(r"\midrule")
        for i, m in enumerate(METHODS):
            first = rf"\multirow{{4}}{{*}}{{\shortstack{{{name}\\$n$={n}}}}}" if i == 0 else ""
            out.append(f"{first} & {MACRO[m]} & " + " & ".join(c[i] for c in cols)
                       + f" & {cells[i]} \\\\")
    out += [r"\bottomrule", r"\end{tabular}}", r"\end{table}", ""]
    return "\n".join(out)


def main(path="results/sweep.jsonl", dst="analysis/tables.tex"):
    runs = load(path)
    bins = table(runs, [(BIN_LABELS[b], lambda s, b=b: s["bin"] == b) for b in BINS], "Bin",
                 "Results per bin of the size of the smallest target MCS: " + NOTE,
                 "tab:judgments-steps-bins")
    classes = table(runs, [(f, lambda s, f=f: s["family"] == f) for f in FAMILIES], "Class",
                    "Results per problem class: " + NOTE, "tab:judgments-steps-classes")
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write(bins + "\n" + classes)
    print(f"both tables written to {dst}")


if __name__ == "__main__":
    main(*sys.argv[1:])
