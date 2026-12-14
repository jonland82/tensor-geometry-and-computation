"""Exact integer solvers. Scores 0..M-1, thresholds 0..M, half-open intervals."""
import numpy as np


def optimal(counts, depth, fast=True):
    """Return cost, nested tree and candidate counts for the dense comparison law."""
    m = len(counts)
    assert counts.shape == (m, m+1) and 2**depth >= m and np.min(counts) >= 0
    assert counts.dtype == np.int64 and int(counts.sum())*depth < 2**61
    s = np.pad(counts.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    # Each row stores just the starts of intervals of one feasible width.
    prev = [None, np.zeros(m, dtype=np.int64)]
    cuts = [None]
    scans = full = 0
    for d in range(1, depth+1):
        h = 1 << (d-1)
        curr = [None, prev[1]]
        layer = [None, np.arange(m)]
        for w in range(2, min(m, 2*h)+1):
            row = np.empty(m-w+1, dtype=np.int64)
            arg = np.empty(m-w+1, dtype=np.int32)
            full += len(row)*(min(w-1, h)-max(1, w-h)+1)
            for i in range(len(row)):
                j = i+w
                lo, hi = max(i+1, j-h), min(j-1, i+h)
                if fast and w > 2:
                    lo = max(lo, int(layer[w-1][i]))
                    hi = min(hi, int(layer[w-1][i+1]))
                assert lo <= hi
                best = 2**62
                for k in range(lo, hi+1):
                    v = prev[k-i][i]+prev[j-k][k]
                    if v < best:
                        best, arg[i] = v, k
                scans += hi-lo+1
                row[i] = best + s[j, j]-s[i, j]-s[j, i+1]+s[i, i+1]
            curr.append(row)
            layer.append(arg)
        prev = curr
        cuts.append(layer)

    def build(i, j, d):
        if j-i == 1:
            return i
        k = int(cuts[d][j-i][i])
        return build(i, k, d-1), build(k, j, d-1)
    return int(prev[m][0]), build(0, m, depth), scans, full


def lengths(tree, m):
    """Compute all first-decision depths, also for arbitrary subset trees."""
    out = np.zeros((m, m+1), dtype=np.int64)

    def visit(node):
        if isinstance(node, int):
            return [node]
        a = visit(node[0])+visit(node[1])
        out[a, min(a)+1:max(a)+1] += 1
        return a
    assert sorted(visit(tree)) == list(range(m))
    return out


def convert(tree, m, depth, profile=None):
    """Compile any depth-bounded tree into an ordered tree with one extra bit."""
    H = (m-1).bit_length()+1
    # profile[d-1] gives the requested depth for new boundaries at level d.
    if profile is None:
        profile = [2*d+1 for d in range(1, depth+1)]
    assert len(profile) == depth and min(profile) >= 1
    assert sum(2**(d+1+H-k) for d, k in enumerate(profile) if k < H) <= 2**depth
    deadlines = [H]*m

    def visit(node, d):
        assert d <= depth
        if isinstance(node, int):
            return node, node+1
        (a, b), (c, e) = [visit(child, d+1) for child in node]
        for gap in (max(a, c), min(b, e)):
            deadlines[gap] = min(deadlines[gap], profile[d])
        return min(a, c), max(b, e)

    assert visit(tree, 0) == (0, m)
    pos = [0]
    for k in deadlines[1:]:
        stride = 1 << (H-k)
        pos.append((pos[-1]//stride+1)*stride)
    assert pos[-1] < 2**H

    def trie(i, j):
        if j-i == 1:
            return i
        bit = (pos[i] ^ pos[j-1]).bit_length()-1
        k = i+1
        while pos[k] & (1 << bit) == 0:
            k += 1
        return trie(i, k), trie(k, j)
    return trie(0, m)
