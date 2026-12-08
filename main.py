import os
from bisect import bisect_right

INF = 10 ** 30


def solve_cap(ws, vs, W):
    dp = [0] * (W + 1)
    for wt, v in zip(ws, vs):
        # dp[w] = max(dp[w], dp[w-wt] + v) for w >= wt.
        # map(max, dp[wt:], map(v.__add__, dp)) pairs dp[wt+i] with
        # dp[i] + v and stops at the shorter (dp[wt:]) length.
        dp[wt:] = list(map(max, dp[wt:], map(v.__add__, dp)))
    return dp[W]


def solve_val(ws, vs, W, V):
    dp = [INF] * (V + 1)
    dp[0] = 0
    cur = 0  # Largest value reachable so far; dp[x] is INF for x > cur.
    for wt, v in zip(ws, vs):
        lim = cur + v + 1  # new reachable max + 1; entries above stay INF.
        # dp[x] = min(dp[x], dp[x-v] + wt) for v <= x < lim. map() stops at
        # the shorter dp[v:lim], so the dp[x-v] side needs no slice copy.
        dp[v:lim] = list(map(min, dp[v:lim], map(wt.__add__, dp)))
        cur += v
    for x in range(V, -1, -1):
        if dp[x] <= W:
            return x
    return 0


def solve_mitm(ws, vs, W):
    n = len(ws)
    h = n // 2
    # Right half: enumerate, Pareto-filter (weight asc, value strictly
    # increasing). Prefix-max values are in pv (already increasing).
    rp = [(0, 0)]
    for i in range(h, n):
        wt = ws[i]
        v = vs[i]
        rp += [(w + wt, val + v) for w, val in rp if w + wt <= W]
    rp.sort()
    pw = []
    pv = []
    best = -1
    for w, val in rp:
        if val > best:
            best = val
            pw.append(w)
            pv.append(val)
    # Left half: enumerate, bisect_right so a pair filling W exactly is found.
    lp = [(0, 0)]
    for i in range(h):
        wt = ws[i]
        v = vs[i]
        lp += [(w + wt, val + v) for w, val in lp if w + wt <= W]
    ans = 0
    br = bisect_right
    for w, val in lp:
        j = br(pw, W - w) - 1
        if j >= 0:
            tot = val + pv[j]
            if tot > ans:
                ans = tot
    return ans


def topk_by_weight(ws, vs, W):
    """Drop items that no optimal solution can use: at most floor(W / w)
    items of weight w fit in any solution, so per weight class keep only
    the floor(W / w) most valuable items. Exact: any solution using a
    dropped item can swap it for an unused kept item of the same weight
    (same weight, value no smaller) without changing feasibility.
    Returns (ws, vs, sum_w, sum_v) of the reduced instance."""
    groups = {}
    for w, v in zip(ws, vs):
        g = groups.get(w)
        if g is None:
            groups[w] = [v]
        else:
            g.append(v)
    nws = []
    nvs = []
    sum_w = 0
    sum_v = 0
    for w, vals in groups.items():
        # Weight 0 (outside the spec's w >= 1) always fits: keep all.
        k = W // w if w else len(vals)
        if len(vals) > k:
            vals.sort(reverse=True)
            del vals[k:]
        m = len(vals)
        nws.extend([w] * m)
        nvs.extend(vals)
        sum_w += w * m
        sum_v += sum(vals)
    return nws, nvs, sum_w, sum_v


def main():
    names = os.listdir("/input")
    name = names[0]
    stem = name[:-3] if name.endswith(".in") else name
    with open("/input/" + name, "rb") as f:
        nums = list(map(int, f.read().split()))
    if not nums:
        return
    idx = 1
    T = nums[0]
    out = []
    for _ in range(T):
        N = nums[idx]
        W = nums[idx + 1]
        idx += 2
        ws = []
        vs = []
        sum_w = 0
        sum_v = 0
        wa = ws.append
        va = vs.append
        for _ in range(N):
            w = nums[idx]
            v = nums[idx + 1]
            idx += 2
            if w <= W and v:
                wa(w)
                va(v)
                sum_w += w
                sum_v += v
        n = len(ws)
        if n == 0:
            out.append("0")
        elif sum_w <= W:
            out.append(str(sum_v))
        else:
            # Shrink the instance exactly (see topk_by_weight) before
            # choosing the cheapest method; this is what makes the
            # huge-n / tiny-W shape cheap.
            ws, vs, sum_w, sum_v = topk_by_weight(ws, vs, W)
            n = len(ws)
            cost_cap = n * W
            cost_val = n * sum_v
            if n <= 30:
                cost_mitm = ((1 << (n // 2)) + (1 << (n - n // 2))) * 32
            else:
                cost_mitm = 1 << 62
            if cost_cap <= cost_val and cost_cap <= cost_mitm:
                out.append(str(solve_cap(ws, vs, W)))
            elif cost_val <= cost_mitm:
                out.append(str(solve_val(ws, vs, W, sum_v)))
            else:
                out.append(str(solve_mitm(ws, vs, W)))
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + stem + ".out", "wb") as f:
        f.write(("\n".join(out) + "\n").encode())


main()
