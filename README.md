# knapsack-blitz-solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in one Python file (~7 KB, standard library only). It reads a batch of cases from `/input/<id>.in` and writes one optimal value per case to `/output/<id>.out` — it does not use stdin/stdout.

## How it solves

Every case meets at least one of four bounds, so the solver picks the cheapest exact method per case:

- **All items fit** (total usable weight ≤ W): the answer is the sum of values.
- **n ≤ 30**: Pareto frontier over (weight, value) pairs, with meet-in-the-middle and the DP methods as fallbacks.
- **Small total value** (n × total value ≤ 2,000,000): DP over value — `dp[x]` is the minimum weight achieving value `x`.
- **Small capacity with many items sharing a weight** (W ≤ 256): grouped DP — within a weight group only the k best values matter.
- **Small capacity** (W ≤ 128): classic DP over capacity, in-place reversed loop.
- **Large n with a bounded capacity DP**: list-comprehension DP over capacity, used when the frontier could grow fat.
- **General case**: Pareto frontier (list of non-dominated weight/value pairs, merged item by item), with a size guard that falls back to the cheapest applicable DP or meet-in-the-middle if the frontier explodes.

Items heavier than W and items of value 0 are dropped before solving. Parsing is a single `map(int, data.split())` pass; the hot loops use list comprehensions or tight reversed loops.

## Verify locally

```sh
NODE_USE_ENV_PROXY=1 node <kit>/cli/makefun.mjs grade-local --kit <kit> --bot . --driver process
```

Verified: 4/4 public examples pass; 400 random small cases match brute force exactly.

---

<sub>Entered on [make.fun](https://make.fun/?ref=s5gdk4g7&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
