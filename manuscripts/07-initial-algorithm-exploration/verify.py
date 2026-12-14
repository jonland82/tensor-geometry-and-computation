"""Independent small-instance checks, including unordered trees and all input pairs."""
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import json

import numpy as np
from comparison import optimal, lengths, convert


@lru_cache(None)
def trees(xs, depth, ordered):
    if len(xs) == 1:
        return (xs[0],)
    if len(xs) > 2**depth:
        return ()
    out = []
    for n in range(1, len(xs)):
        for rest in combinations(xs[1:], n-1):
            left = (xs[0],)+rest
            if ordered and left != xs[:n]:
                continue
            right = tuple(x for x in xs if x not in left)
            out.extend((l, r) for l in trees(left, depth-1, ordered)
                       for r in trees(right, depth-1, ordered))
    return tuple(out)


def check(tree, m, D):
    l = lengths(tree, m)
    H = (m-1).bit_length()+1
    for profile in ([2*d+1 for d in range(1, D+1)],
                    [d+1+(d*(d+1)-1).bit_length() for d in range(1, D+1)],
                    [d+1+(D-1).bit_length() for d in range(1, D+1)]):
        new = convert(tree, m, D, profile)
        def flatten(t):
            return [t] if isinstance(t, int) else flatten(t[0])+flatten(t[1])
        assert flatten(new) == list(range(m))
        assert np.all(lengths(new, m) <= np.minimum(H, np.array([0]+profile)[l]))


def random_tree(xs, D, rng):
    if len(xs) == 1:
        return xs[0]
    h = 2**(D-1)
    k = rng.integers(max(1, len(xs)-h), min(h, len(xs)-1)+1)
    return random_tree(xs[:k], D-1, rng), random_tree(xs[k:], D-1, rng)


if __name__ == '__main__':
    example = (((1, 2), (3, 7)), ((0, 4), (5, 6)))
    weights = np.zeros((8, 9), dtype=np.int64)
    weights[1, 1] = weights[6, 7] = 1
    assert (lengths(example, 8)*weights).sum() == 2
    assert optimal(weights, 3)[0] == 6 and optimal(weights, 4)[0] == 4
    rng = np.random.default_rng(107)
    totals = dict(unordered=0, random=0, interval=0)
    for m in range(2, 8):
        D = m-1
        for tree in trees(tuple(range(m)), D, False):
            check(tree, m, D)
            totals['unordered'] += 1
    for m in [16, 32, 64, 128]:
        for extra in [0, 1, 3, 6]:
            D = (m-1).bit_length()+extra
            for _ in range(12):
                tree = random_tree(rng.permutation(m).tolist(), D, rng)
                check(tree, m, D)
                # Concentrate the deadline budget at a single level. The
                # schedule need not increase, even for a very deep comparator.
                H = (m-1).bit_length()+1
                for d in range(1, H-1):
                    profile = [H]*D
                    profile[d-1] = d+1
                    l = lengths(tree, m)
                    new = lengths(convert(tree, m, D, profile), m)
                    assert new.max() <= H and np.all(new[l == d] <= d+1)
                totals['random'] += 1
    for m in range(2, 11):
        for D in range((m-1).bit_length(), m):
            candidates = np.stack([lengths(t, m) for t in trees(tuple(range(m)), D, True)])
            for _ in range(10):
                counts = rng.integers(0, 20, (m, m+1), dtype=np.int64)
                counts[rng.random(counts.shape) < .65] = 0
                v, t, _, _ = optimal(counts, D)
                assert (v, t) == optimal(counts, D, fast=False)[:2]
                assert v == int((lengths(t, m)*counts).sum())
                assert v == (candidates*counts).sum((1, 2)).min()
                totals['interval'] += 1
    print(totals)
    Path(__file__).with_name('checks.json').write_text(json.dumps(totals)+'\n')
