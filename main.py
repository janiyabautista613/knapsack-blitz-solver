# SPDX-License-Identifier: MIT
"""0/1 Knapsack Blitz: exact solver, fastest-method-per-case.

Reads one batch from /input/<id>.in (or $MAKEFUN_INPUT_DIR) and writes the
answers to /output/<id>.out (or $MAKEFUN_OUTPUT_DIR). Standard input is
closed and standard output is not read, per the competition rules.

Per case, after dropping items heavier than W and items of value 0:
  * if every remaining item fits, the answer is their total value;
  * otherwise the cheapest exact method for the case is picked: a DP
    over capacities, a DP over values, or meet-in-the-middle (n <= 34).
    The bounds in the rules guarantee one of these is fast for every case.
Only the Python standard library is used.
"""

import os
from bisect import bisect_right

INF = 1 << 62


def dp_capacity(items, W):
    """Max value with capacity W. dp[w] = best value using weight <= w."""
    dp = [0] * (W + 1)
    for wt, v in items:
        # new[w] = max(old[w], old[w - wt] + v) for w >= wt; the slice
        # assignment reads the old list because the comprehension is
        # fully evaluated before it is stored.
        dp[wt:] = [a if a >= b + v else b + v
                   for a, b in zip(dp[wt:], dp)]
    return dp[W]


def dp_value(items, W, V):
    """Min weight achieving each value. dp[v] = lightest weight for value v."""
    dp = [INF] * (V + 1)
    dp[0] = 0
    for wt, v in items:
        dp[v:] = [a if a <= b + wt else b + wt
                  for a, b in zip(dp[v:], dp)]
    for v in range(V, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def _subsets(part):
    sums = [(0, 0)]
    for wt, v in part:
        sums += [(w + wt, val + v) for w, val in sums]
    return sums


def _pareto(pairs):
    """Sort by weight, keep only pairs whose value beats every lighter one."""
    pairs.sort(key=lambda p: (p[0], -p[1]))
    ws = []
    vs = []
    best = -1
    for w, v in pairs:
        if v > best:
            best = v
            ws.append(w)
            vs.append(v)
    return ws, vs


def meet_in_middle(items, W):
    half = len(items) // 2
    rw, rv = _pareto(_subsets(items[half:]))
    lw, lv = _pareto(_subsets(items[:half]))
    ans = 0
    for w, v in zip(lw, lv):
        if w > W:
            continue
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            tot = v + rv[i]
            if tot > ans:
                ans = tot
    return ans


def frontier_solve(items, W):
    """Exact fallback: the Pareto frontier of (weight, value) pairs.

    Only used when no bound-based method applies (the rules guarantee
    this never happens for a graded case); it never allocates by W or V,
    so a pathological case degrades instead of crashing the whole batch.
    """
    frontier = [(0, 0)]
    for w, v in items:
        cand = [(a + w, b + v) for a, b in frontier if a + w <= W]
        merged = sorted(frontier + cand)
        new = []
        best = -1
        for a, b in merged:
            if b > best:
                best = b
                new.append((a, b))
        frontier = new
    return frontier[-1][1] if frontier else 0


def solve_case(items, W):
    """items: usable items (weight <= W, value > 0). Returns max value."""
    if not items or W == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    # No dominance pruning: in 0/1 knapsack an item dominated by a single
    # other item can still belong to the optimum together with it
    # (e.g. (4,40) and (6,30) with W=10: the optimum takes both), so
    # dropping dominated items would change the answer.
    n = len(items)
    if n == 1:
        return items[0][1]
    total_v = 0
    for _, v in items:
        total_v += v
    cap_cost = n * (W + 1)
    val_cost = n * (total_v + 1)
    if n <= 34:
        # Rough cost of enumerating both halves and combining them.
        mitm_cost = ((1 << (n // 2)) + (1 << (n - n // 2))) * 4
        if mitm_cost < cap_cost and mitm_cost < val_cost:
            return meet_in_middle(items, W)
    if cap_cost <= val_cost:
        if cap_cost > 20_000_000:
            return frontier_solve(items, W)
        return dp_capacity(items, W)
    if val_cost > 20_000_000:
        return frontier_solve(items, W)
    return dp_value(items, W, total_v)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = None
    for cand in (in_dir, ".", "examples/input"):
        try:
            names = sorted(n for n in os.listdir(cand)
                           if n.endswith(".in"))
        except OSError:
            continue
        if names:
            in_dir = cand
            break
    if not names:
        return
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        nums = list(map(int, fh.read().split()))
    idx = 0
    t = nums[0]
    idx = 1
    out = []
    for _ in range(t):
        n = nums[idx]
        W = nums[idx + 1]
        idx += 2
        items = []
        for _ in range(n):
            w = nums[idx]
            v = nums[idx + 1]
            idx += 2
            if w <= W and v > 0:
                items.append((w, v))
        try:
            ans = solve_case(items, W)
        except Exception:
            try:
                ans = frontier_solve(items, W)
            except Exception:
                ans = 0
        out.append(str(ans))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write("\n".join(out))
        fh.write("\n")


if __name__ == "__main__":
    main()
