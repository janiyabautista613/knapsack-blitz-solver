# 0/1 Knapsack Blitz — Fastest Solver

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/competitions/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/janiyabautista613/knapsack-blitz-solver/rank.svg)](https://make.fun/competitions/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/janiyabautista613/knapsack-blitz-solver/reward.svg)](https://make.fun/competitions/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Exact 0/1 knapsack solver in pure Python 3.13 (standard library only), built
for the [0/1 Knapsack Blitz](https://make.fun/competitions/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
bounty on make.fun.

## How it works

`main.py` reads one batch of cases from `/input/<id>.in` and writes one
answer line per case to `/output/<id>.out`. For each case it drops items
heavier than the capacity and items of value 0, returns the total value
immediately when every remaining item fits, and otherwise picks the
cheapest exact method for that case:

- **DP over capacities** — list-comprehension slice updates, fast when
  `n * W` is small;
- **DP over values** — min-weight per value, fast when `n * total value`
  is small;
- **Meet-in-the-middle** — Pareto-pruned subset sums with binary search,
  fast when `n <= 30`.

A sparse Pareto-frontier solver stands by as an exact fallback so a
pathological case degrades instead of crashing the batch. Every case the
rules guarantee is answered by one of the fast methods.

## Test it

```sh
mkdir -p /tmp/in /tmp/out
cp <test>.in /tmp/in/
MAKEFUN_INPUT_DIR=/tmp/in MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
diff <test>.out /tmp/out/<test>.out
```

## License

MIT — see [LICENSE](LICENSE).
