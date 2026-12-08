# Knapsack Blitz Solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=knapsack-blitz-solver)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/daviddika/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=knapsack-blitz-solver)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/daviddika/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=knapsack-blitz-solver)

A fast exact 0/1 knapsack solver in a single Python 3 file
([`main.py`](main.py), standard library only, no network), built for the
make.fun bounty **0/1 Knapsack Blitz: Fastest Solver Wins**.

## How it works

For each case it reads `N` and `W` followed by `N` weight/value pairs
and writes the maximum total value of a subset whose total weight is at
most `W` — always the exact optimum, never a heuristic.

Per case it:

1. Drops items heavier than `W` and items of value 0 (they can never help).
2. If every usable item fits, answers their total value immediately (O(n)).
3. Otherwise picks the cheapest exact method for the instance shape:
   - **Weight DP** when `n × W` is smallest (one list comprehension per
     item over a capacity slice — the fastest exact-DP shape in CPython).
   - **Value DP** (minimum weight per exact value) when
     `n × totalValue` is smallest; the answer is found with
     `itertools.accumulate` + `bisect` at C speed.
   - **Meet in the middle** with a Pareto-pruned second half when
     `n ≤ 30` and both DPs would be large.

## I/O modes

- **File mode (the graded mode):** if `/input` holds a single
  `<id>.in` file, answers go to `/output/<id>.out`.
- **stdin/stdout fallback:** when `/input` has no `.in` file, the
  program reads stdin and writes stdout (the brief's mode).

The program is deterministic: the same input always produces the same
output bytes. It uses no Python 3.13-only features.

## Verification (local, Python 3.12.3)

- All 4 public examples match their reference outputs byte-for-byte, in
  both file mode and stdin/stdout mode (including ex2's second answer 11).
- 613 random cases across 14 shapes (tiny, W=0, zero values, duplicates,
  all-fit, meet-in-the-middle, value-DP, weight-DP, huge W, exact fit,
  all-too-heavy, greedy traps, plus hand edge cases) all match an
  independent Pareto-frontier oracle (with full subset enumeration for
  n ≤ 20).
- Cold-process wall times on synthetic worst-shape inputs stay well inside
  the 1.5–1.6 s caps (worst observed 0.27 s on this machine).
- Two runs on the same input produce byte-identical output.

## License

MIT — see [LICENSE](LICENSE).
