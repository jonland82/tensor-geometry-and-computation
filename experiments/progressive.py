"""Minimum expected prefix length until a threshold comparison is certain."""
from functools import lru_cache
from itertools import combinations

import numpy as np
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split

from common import plt, save, write_json


def unrestricted(counts, depth):
    """Small alphabet oracle. Charge all unresolved pairs at the current node."""
    @lru_cache(None)
    def solve(A, d):
        if len(A) == 1:
            return 0
        cost = int(counts[list(A), A[0]+1:A[-1]+1].sum())
        h = 2**(d-1)
        best = np.inf
        for size in range(max(1, len(A)-h), min(h, len(A)-1)+1):
            for rest in combinations(A[1:], size-1):
                B = (A[0],)+rest
                other = tuple(x for x in A if x not in B)
                best = min(best, solve(B, d-1)+solve(other, d-1))
        return cost+best
    return solve(tuple(range(len(counts))), depth)


def interval(counts, depth, mode):
    m = len(counts)
    assert m <= 2**depth
    S = np.pad(counts.cumsum(0).cumsum(1), ((1, 0), (1, 0)))

    def mass(i, j):
        return int(S[j+1, j+1]-S[i, j+1]-S[j+1, i+1]+S[i, i+1])

    @lru_cache(None)
    def solve(i, j, d):
        if i == j:
            return 0, None
        h = 2**(d-1)
        def key(k):
            if mode == 'dp':
                value = solve(i, k, d-1)[0]+solve(k+1, j, d-1)[0]
            elif mode == 'greedy':
                value = mass(i, k)+mass(k+1, j)
            else:
                value = 0
            return value, abs(i+j-1-2*k), k
        k = min(range(max(i, j-h), min(j, i+h)), key=key)
        return mass(i, j)+solve(i, k, d-1)[0]+solve(k+1, j, d-1)[0], k

    cost, _ = solve(0, m-1, depth)
    lengths = np.zeros_like(counts)
    splits = []
    def visit(i, j, d):
        if i == j:
            return
        lengths[i:j+1, i+1:j+1] += 1
        k = solve(i, j, d)[1]
        splits.append((i, j, k))
        visit(i, k, d-1)
        visit(k+1, j, d-1)
    visit(0, m-1, depth)
    assert int((lengths*counts).sum()) == cost
    # Decode every input pair independently of the training support.
    tree = {(i, j): k for i, j, k in splits}
    for x, t in np.ndindex(lengths.shape):
        i, j = 0, m-1
        for _ in range(lengths[x, t]):
            k = tree[i, j]
            if x <= k:
                j = k
            else:
                i = k+1
        assert (i >= t) == (j >= t) == (x >= t)
    return cost, lengths, splits


def check():
    example = np.zeros((5, 6), dtype=int)
    for pair in [(0, 1), (0, 4), (1, 1), (2, 2), (3, 4), (4, 3)]:
        example[pair] = 1
    assert [interval(example, 3, mode)[0] for mode in ('greedy', 'dp')] == [11, 10]
    rng = np.random.default_rng(13)
    for m in range(2, 9):
        d = (m-1).bit_length()
        for _ in range(5):
            c = rng.integers(10, size=(m, m+1))
            optimum = unrestricted(c, d)
            assert optimum <= interval(c, d, 'dp')[0] <= interval(c, d, 'greedy')[0]
        uniform = np.ones_like(c)
        assert unrestricted(uniform, d+1) == interval(uniform, d, 'binary')[0]
        if m == 2**d:
            c = np.zeros_like(c)
            c[1, 1] = 1
            assert unrestricted(c, d) == 1 and interval(c, d, 'dp')[0] == d


def trial(X, y, seed):
    fit, hold = train_test_split(np.arange(len(y)), test_size=.5, random_state=seed)
    cal, test = train_test_split(hold, test_size=.5, random_state=seed)
    model = LogisticRegression().fit(X[fit], y[fit])
    a = X[:, :32] @ model.coef_[0, :32]
    b = -model.intercept_[0]-X[:, 32:] @ model.coef_[0, 32:]
    m = 64
    step = np.ptp(a[fit])/(m-1)
    x = np.rint((a-a[fit].min())/step).clip(0, m-1).astype(int)
    t = np.ceil((b-a[fit].min())/step).clip(0, m).astype(int)
    counts = np.zeros((m, m+1), dtype=int)
    np.add.at(counts, (x[cal], t[cal]), 1)
    pred = x[test] >= t[test]
    record = dict(seed=seed, accuracy=float(np.mean(pred == y[test])),
                  disagreement=float(np.mean(pred != model.predict(X[test]))))
    for mode in ('binary', 'greedy', 'dp'):
        cost, lengths, splits = interval(counts, 8, mode)
        bits = lengths[x[test], t[test]]
        record[mode] = dict(calibration=cost/len(cal), mean=float(bits.mean()),
                            histogram=np.bincount(bits, minlength=9).tolist(),
                            splits=splits)
    return record


def run():
    check()
    X, y = load_digits(return_X_y=True)
    results = [trial(X/16, y >= 5, s) for s in range(10)]
    write_json('progressive', results)
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 3.7))
    for mode, label in zip(('binary', 'greedy', 'dp'), ('Binary', 'Greedy', 'Optimal on calibration')):
        cdf = np.mean([np.cumsum(r[mode]['histogram'])/450 for r in results], axis=0)
        means = [r[mode]['mean'] for r in results]
        print(mode, np.mean(means), cdf, np.mean([r[mode]['calibration'] for r in results]))
        ax.plot(means, 'o-', label=label)
        bx.step(range(9), cdf*100, where='post', label=label)
    ax.set(xlabel='Split seed', ylabel='Mean bits to decision', title='Held-out decisions')
    bx.set(xlabel='Available prefix (bits)', ylabel='Certified (%)', title='Deadline curve')
    bx.legend(fontsize=8)
    save(fig, '12_progressive')


if __name__ == '__main__':
    run()
