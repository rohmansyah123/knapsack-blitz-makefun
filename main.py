# 0/1 Knapsack Blitz solver (make.fun).
# Reads the batch from /input/<id>.in, writes answers to /output/<id>.out.
# Exact solver: per case it picks the cheapest exact method among
# DP over capacity, DP over value, grouped DP, Pareto frontier and
# meet-in-the-middle, based on the bounds the case meets.
import os
from bisect import bisect_right


def dp_val(items, W, tot_v):
    """DP over value: dp[x] = min weight achieving value x.
    Reversed loop when tot_v is small, list comps when it is large."""
    INF = 1 << 62
    dp = [INF] * (tot_v + 1)
    dp[0] = 0
    if tot_v <= 5000:
        for w, v in items:
            for x in range(tot_v, v - 1, -1):
                nw = dp[x - v] + w
                if nw < dp[x]:
                    dp[x] = nw
    else:
        for w, v in items:
            cand = [x + w for x in dp[:tot_v + 1 - v]]
            tail = dp[v:]
            dp[v:] = [a if a <= b else b for a, b in zip(tail, cand)]
    for vv in range(tot_v, -1, -1):
        if dp[vv] <= W:
            return vv
    return 0


def dp_cap_comp(items, W):
    """DP over capacity via list comps (best when W is large-ish)."""
    dp = [0] * (W + 1)
    for w, v in items:
        cand = [x + v for x in dp[:W + 1 - w]]
        tail = dp[w:]
        dp[w:] = [a if a >= b else b for a, b in zip(tail, cand)]
    return dp[W]


def dp_cap_grouped(items, W):
    """Group items by equal weight; within a group take the k best values.
    Exact, and far fewer DP passes when many items share a weight."""
    groups = {}
    for w, v in items:
        if w in groups:
            groups[w].append(v)
        else:
            groups[w] = [v]
    dp = [0] * (W + 1)
    for w, vals in groups.items():
        vals.sort(reverse=True)
        pref = [0]
        s = 0
        for x in vals:
            s += x
            pref.append(s)
        kmax = len(vals)
        if kmax > W // w:
            kmax = W // w
        ndp = dp[:]
        for k in range(1, kmax + 1):
            sh = k * w
            pk = pref[k]
            cand = [x + pk for x in dp[:W + 1 - sh]]
            tgt = ndp[sh:]
            ndp[sh:] = [a if a >= b else b for a, b in zip(tgt, cand)]
        dp = ndp
    return dp[W]


def frontier(items, W, limit=0):
    """Pareto frontier: sorted (weight, value) pairs, value strictly
    increasing. Returns best value, or None if the frontier grows past
    `limit` (limit 0 = no limit)."""
    fr = [(0, 0)]
    for w, v in items:
        cand = [(ww + w, vv + v) for ww, vv in fr if ww + w <= W]
        merged = []
        i = j = 0
        n1, n2 = len(fr), len(cand)
        while i < n1 or j < n2:
            if j >= n2 or (i < n1 and fr[i][0] <= cand[j][0]):
                p = fr[i]
                i += 1
            else:
                p = cand[j]
                j += 1
            if merged:
                last = merged[-1]
                if last[0] == p[0]:
                    if p[1] > last[1]:
                        merged[-1] = p
                    continue
                if p[1] <= last[1]:
                    continue
            merged.append(p)
        fr = merged
        if limit and len(fr) > limit:
            return None
    return fr[-1][1]


def mitm(items, W):
    """Meet in the middle (n <= ~34)."""
    h = len(items) // 2
    A, B = items[:h], items[h:]

    def subs(part):
        res = [(0, 0)]
        for w, v in part:
            res += [(ww + w, vv + v) for ww, vv in res if ww + w <= W]
        res.sort()
        pr = []
        best = -1
        for ww, vv in res:
            if vv > best:
                pr.append((ww, vv))
                best = vv
        return pr

    LA, LB = subs(A), subs(B)
    bw = [x[0] for x in LB]
    bv = [x[1] for x in LB]
    best = 0
    for ww, vv in LA:
        i = bisect_right(bw, W - ww) - 1
        if i >= 0:
            s = vv + bv[i]
            if s > best:
                best = s
    return best


def solve_case(items, W, tot_w, tot_v):
    """items: list of (weight, value), usable (w <= W) and value > 0.
    tot_w / tot_v: sums over items. Returns max total value."""
    n = len(items)
    if n == 0:
        return 0
    if tot_w <= W:
        return tot_v
    cap_cost = n * W
    val_cost = n * tot_v
    # Few items: the Pareto frontier stays tiny and is fastest.
    if n <= 30:
        ans = frontier(items, W, 4096)
        if ans is not None:
            return ans
        if cap_cost <= 2000000:
            return dp_cap_comp(items, W)
        if val_cost <= 2000000:
            return dp_val(items, W, tot_v)
        return mitm(items, W)
    # Small total value: DP over value is tiny and deterministic.
    # (val_cost bounds the total list-comp work, so this is safe.)
    if val_cost <= 2000000 and tot_v <= 100000:
        return dp_val(items, W, tot_v)
    # Small capacity with many items sharing weights: grouped DP.
    if W <= 256 and n >= 200:
        counts = {}
        for w, _ in items:
            counts[w] = counts.get(w, 0) + 1
        passes = 0
        for w, c in counts.items():
            k = c if c < W // w else W // w
            passes += k
        if passes < n * 0.7:
            return dp_cap_grouped(items, W)
    # Small capacity, plain DP loop (cheap per-item overhead).
    if W <= 128 and cap_cost <= 2000000:
        return dp_cap(items, W)
    # Large n with a bounded capacity DP: when the frontier could grow
    # fat (up to min(W, tot_v) pairs per item), list-comp DP over the
    # capacity is several times faster than merging the frontier.
    if cap_cost <= 2000000 and n >= 300:
        m = W if W < tot_v else tot_v
        if n * m > 400000:
            return dp_cap_comp(items, W)
    # General case: Pareto frontier (fastest on random data).
    ans = frontier(items, W, 4096)
    if ans is not None:
        return ans
    # Frontier exploded: fall back to the cheapest applicable method.
    if cap_cost <= 2000000:
        return dp_cap_comp(items, W)
    if val_cost <= 2000000:
        return dp_val(items, W, tot_v)
    if n <= 34:
        return mitm(items, W)
    return frontier(items, W)


def dp_cap(items, W):
    """DP over capacity, in-place reversed loop (best when W is small)."""
    dp = [0] * (W + 1)
    for w, v in items:
        for c in range(W, w - 1, -1):
            nv = dp[c - w] + v
            if nv > dp[c]:
                dp[c] = nv
    return dp[W]


def main():
    # The server mounts the batch at /input and collects /output; the
    # local process driver instead points these env vars at temp dirs.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = os.listdir(in_dir)
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    it = iter(nums)
    t = next(it)
    out = []
    for _ in range(t):
        n_in = next(it)
        W = next(it)
        items = []
        tot_w = 0
        tot_v = 0
        for _ in range(n_in):
            w = next(it)
            v = next(it)
            if w <= W and v > 0:
                items.append((w, v))
                tot_w += w
                tot_v += v
        out.append(str(solve_case(items, W, tot_w, tot_v)))
    os.makedirs(out_dir, exist_ok=True)
    stem = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(out_dir, stem + ".out"), "wb") as f:
        f.write("\n".join(out).encode())
        f.write(b"\n")


if __name__ == "__main__":
    main()
