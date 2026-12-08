# 0/1 Knapsack Blitz: Fastest Solver Wins

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/AuruumAshcroft/mf-knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/AuruumAshcroft/mf-knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Exact 0/1 knapsack solver in pure Python 3.13 stdlib. It reads the batch from
`/input/<id>.in` and writes answers to `/output/<id>.out` (stdin is closed,
stdout is not read).

## Method selection (per case, cheapest exact method wins)

Items heavier than `W` and value-0 items are dropped first. If all usable
items fit (`sum(weight) <= W`) the answer is their total value.

Otherwise, with `n` usable items, `V` their total value:

- **Weight-class top-k reduction** first: at most `floor(W / w)` items of
  weight `w` can fit in any solution, so per weight class only the
  `floor(W / w)` most valuable items are kept (a dropped item can always
  be swapped for an unused kept item of the same weight, so this is
  exact). This collapses the huge-`n` / tiny-`W` shape (20,000 items,
  `W = 60`) from 20,000 items to a few hundred before any DP runs.

- **DP over capacities** when `n * W` is cheapest: `dp[w] = max(dp[w], dp[w-wt]+v)`,
  done with the C-accelerated slice form
  `dp[wt:] = list(map(max, dp[wt:], map(v.__add__, dp)))`.
- **DP over values** when `n * V` is cheapest: `dp[x]` = min weight to reach
  exactly value `x`, same slice form with `min`; the slice is bounded to
  the values reachable so far (`cur`, the sum of values processed), so
  items with small values do only `O(cur)` work instead of `O(V)` per
  item; answer is the largest `x` with `dp[x] <= W`.
- **Meet-in-the-middle** when `n <= 30` and neither DP is cheap: enumerate
  both halves (discarding subsets over `W`), Pareto-filter the second half,
  and `bisect_right` for each first-half subset so a pair filling `W`
  exactly is found.

No dominance pruning is used (a dominated item can still be taken together
with the item dominating it), and no heuristics — every method is exact.

## Files

- `main.py` — the solver (stdlib only: `os`, `bisect`)
- `LICENSE` — MIT
