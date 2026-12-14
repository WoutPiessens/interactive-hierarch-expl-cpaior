# Interactive Hierarchical Explanations in Constraint Solving

Code and appendix of the paper *Interactive Hierarchical Explanations in Constraint Solving*, submitted to CPAIOR 2027.

- `appendix.pdf`: the appendix of the paper.
- `cpmpy/`: a fork of [CPMpy](https://github.com/CPMpy/cpmpy) that contains
  - the framework, H-Marco and IH-Marco, in `cpmpy/cpmpy/tools/explain/` (`hierarchical.py`, `hmarco.py`, `ihmarco.py`);
  - the experiments, in `cpmpy/experiments/`: the benchmarks and scenarios, the simulated user and its strategies, the runner and the analysis.

## Running the experiments

Exact 2.2.1, the solver, is available for Python 3.10–3.13 on x86-64 Linux (glibc 2.34 or later) and Windows. From `cpmpy/experiments/`:

```
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m ihexp.run one hierarch-greedy/nurse/1/0   # one run, printed as JSON
.venv/bin/python -m ihexp.run sweep --workers 8               # all 1,080 runs -> results/sweep.jsonl
```

On Windows, use `python` and `.venv/Scripts/python` instead.

[`cpmpy/experiments/README.md`](cpmpy/experiments/README.md) describes the setup, the replays and the analysis in full.
