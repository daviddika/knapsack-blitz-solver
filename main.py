# SPDX-License-Identifier: MIT
"""Fast exact 0/1 knapsack solver (single file, standard library only).

Reads a batch of cases (first integer T, then per case N and W followed by
N weight/value pairs) and writes one line per case: the maximum total value
of a subset of items whose total weight is at most W.

I/O: file mode takes priority -- if /input holds a single ``<id>.in`` file,
its answers go to /output/<id>.out (the make.fun program/v1 harness mode).
Otherwise the program reads stdin and writes stdout (the brief's mode).

Method per case (exact in every case; every case in the bounty meets at
least one of the four bounds, so the method picked is always fast):
  * drop items heavier than W and items of value 0 (they can never help);
  * if every usable item fits, the answer is their total value (O(n));
  * else weight-DP when n*W is cheapest, value-DP (min weight per value)
    when n*totalValue is cheapest, meet-in-the-middle when n <= 30 and
    both DPs would be large.  The DP loops are single list comprehensions
    over a slice (the fastest exact-DP shape in CPython), and the value-DP
    answer is found with itertools.accumulate + bisect (C speed).

Deterministic: lists only, no sets/dicts/randomness; the same input always
produces the same output bytes.  No Python 3.13-only features are used
(runs on 3.12 as well as the grader's 3.13).
"""

import os
import sys
from bisect import bisect_right
from itertools import accumulate

_INF = 1 << 62  # larger than any reachable total weight (<= 2*10**16)


def weight_dp(items, W):
    """dp[c] = best value with total weight <= c.  One list comp per item."""
    dp = [0] * (W + 1)
    for w, v in items:
        # dp[w:] = max(dp[w:], dp[:-w] + v); zip stops at the shorter list.
        dp[w:] = [a if a >= b + v else b + v for a, b in zip(dp[w:], dp)]
    return dp[W]


def value_dp(items, W, total_value):
    """dp[x] = min weight achieving exact value x; answer = largest x
    whose min weight is <= W (via a monotone running-min + bisect)."""
    dp = [_INF] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [a if a <= b + w else b + w for a, b in zip(dp[v:], dp)]
    # mono[x] = min weight to reach value >= x (non-decreasing in x).
    mono = list(accumulate(reversed(dp), min))
    mono.reverse()
    return bisect_right(mono, W) - 1


def meet_in_the_middle(items, W):
    """Split in halves, enumerate subset sums (pruned to weight <= W),
    Pareto-prune the second half, bisect each first-half sum into it."""
    n = len(items)
    half = n // 2
    first, second = items[:half], items[half:]

    sums_a = [(0, 0)]
    for w, v in first:
        sums_a += [(sw + w, sv + v) for sw, sv in sums_a if sw + w <= W]

    sums_b = [(0, 0)]
    for w, v in second:
        sums_b += [(sw + w, sv + v) for sw, sv in sums_b if sw + w <= W]
    sums_b.sort()  # by weight, then value
    bw = []
    bv = []
    best = -1
    for w, v in sums_b:
        if v > best:  # keep only Pareto-optimal (weight, value) pairs
            best = v
            bw.append(w)
            bv.append(v)

    ans = 0
    for w, v in sums_a:
        i = bisect_right(bw, W - w) - 1
        if i >= 0:
            t = v + bv[i]
            if t > ans:
                ans = t
    return ans


def solve_case(items, W, total_weight, total_value):
    """items: usable items with value > 0.  Returns the exact optimum."""
    n = len(items)
    if n == 0 or W == 0:
        return 0
    if total_weight <= W:
        return total_value
    cost_w = n * W
    cost_v = n * total_value
    if n <= 30 and min(cost_w, cost_v) > (1 << (n // 2)) * 25:
        return meet_in_the_middle(items, W)
    if cost_w <= cost_v:
        return weight_dp(items, W)
    return value_dp(items, W, total_value)


def solve(data):
    """Parse the whole batch (flat ints) and return the answer lines."""
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[0]
    pos = 1
    out = []
    for _ in range(t):
        n_in = nums[pos]
        W = nums[pos + 1]
        pos += 2
        items = []
        total_weight = 0
        total_value = 0
        for _ in range(n_in):
            w = nums[pos]
            v = nums[pos + 1]
            pos += 2
            if w <= W and v > 0:
                items.append((w, v))
                total_weight += w
                total_value += v
        out.append(str(solve_case(items, W, total_weight, total_value)))
    return out


def main():
    in_path = None
    out_path = None
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    dot_ins = sorted(nm for nm in names if nm.endswith(".in"))
    if dot_ins:
        stem = dot_ins[0][:-3]
        in_path = os.path.join("/input", dot_ins[0])
        out_path = os.path.join("/output", stem + ".out")
    if in_path is not None:
        with open(in_path, "rb") as f:
            data = f.read()
        answers = solve(data)
        os.makedirs("/output", exist_ok=True)
        with open(out_path, "wb") as f:
            f.write(("\n".join(answers) + "\n").encode())
    else:
        data = sys.stdin.buffer.read()
        answers = solve(data)
        sys.stdout.buffer.write(("\n".join(answers) + "\n").encode())


if __name__ == "__main__":
    main()
