"""Generate numerical tables for the paper using only local code and public data."""
import hashlib
import json
from pathlib import Path
import time
from urllib.request import urlopen

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.datasets import load_digits
from threadpoolctl import threadpool_limits

from comparison import optimal, lengths
HERE = Path(__file__).resolve().parent


def baseline(counts, depth, greedy):
    """Binary order or one-step greedy splits on half-open score intervals."""
    def mass(i, j):
        return int(counts[i:j, i+1:j].sum())

    def build(i, j, d):
        if j == i+1:
            return i
        h = 1 << (d-1)
        if greedy:
            cuts = range(max(i+1, j-h), min(j-1, i+h)+1)
            k = min(cuts, key=lambda k: (mass(i, k)+mass(k, j), abs(2*k-i-j), k))
        else:
            k = (i+j)//2
        return build(i, k, d-1), build(k, j, d-1)

    return build(0, len(counts), depth)


def work():
    rng = np.random.default_rng(7)
    for b in range(4, 11):
        m = 2**b
        for kind in ('dense', 'sparse'):
            a = rng.integers(0, 100, (m, m+1), dtype=np.int64)
            if kind == 'sparse':
                a[rng.random(a.shape) < .99] = 0
            start = time.perf_counter()
            v, tree, checked, full = optimal(a, b+1)
            duration = time.perf_counter()-start
            assert (a*lengths(tree, m)).sum() == v
            if m <= 128:
                assert optimal(a, b+1, fast=False)[:2] == (v, tree)
            yield dict(m=m, kind=kind, tested=checked, full=full, seconds=duration)


def data():
    x, y = load_digits(return_X_y=True)
    for seed in range(10):
        fit, other = train_test_split(np.arange(len(y)), test_size=.5, random_state=seed)
        cal, test = train_test_split(other, test_size=.5, random_state=seed)
        yield 'digits', seed, x/16, y >= 5, fit, cal, test

    path = Path.home()/'scikit_learn_data'/'mnist.npz'
    sha = '731c5ac602752760c8e48fbffcf8c3b850d9dc2a2aedcf2cc48468fc17b673d1'
    if not path.exists():
        path.parent.mkdir(exist_ok=True, parents=True)
        with urlopen('https://storage.googleapis.com/tensorflow/tf-keras-datasets/mnist.npz',
                     timeout=90) as stream:
            blob = stream.read()
        if hashlib.sha256(blob).hexdigest() != sha:
            raise ValueError('Unexpected download')
        path.write_bytes(blob)
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError('Unexpected MNIST checksum')
    with np.load(path) as f:
        x = np.concatenate((f['x_train'], f['x_test'])).reshape(-1, 784)/255
        y = np.concatenate((f['y_train'], f['y_test']))
    for tag, target in [('mnist', y >= 5), ('parity', y % 2 == 1)]:
        yield tag, 0, x, target, np.arange(50000), np.arange(50000, 60000), np.arange(60000, 70000)


def scores(tag, seed, X, y, fit, cal, test):
    model = LogisticRegression(max_iter=500).fit(X[fit], y[fit])
    k = X.shape[1]//2
    a = X[:, :k] @ model.coef_[0, :k]
    b = -model.intercept_[0]-X[:, k:] @ model.coef_[0, k:]
    step = np.ptp(a[fit])/63
    x = np.rint((a-a[fit].min())/step).clip(0, 63).astype(int)
    t = np.ceil((b-a[fit].min())/step).clip(0, 64).astype(int)
    p = np.zeros((64, 65), dtype=np.int64)
    np.add.at(p, (x[cal], t[cal]), 1)
    pred = x[test] >= t[test]
    result = dict(dataset=tag, seed=seed, accuracy=float(np.mean(pred == y[test])),
                  disagreement=float(np.mean(pred != model.predict(X[test]))))
    for method in ('binary', 'greedy7', 'optimal7', 'greedy8', 'optimal8'):
        if method.startswith('optimal'):
            d = int(method[-1])
            cost, tree, _, _ = optimal(p, d)
            assert (cost, tree) == optimal(p, d, fast=False)[:2]
            ell = lengths(tree, 64)
        else:
            d = 6 if method == 'binary' else int(method[-1])
            tree = baseline(p, d, greedy=method != 'binary')
            ell = lengths(tree, 64)
            cost = int((p*ell).sum())
        assert (p*ell).sum() == cost
        bits = ell[x[test], t[test]]
        result[method] = dict(calibration=cost/len(cal), mean=float(bits.mean()),
                              hist=np.bincount(bits, minlength=9).tolist())
    return result


if __name__ == '__main__':
    with threadpool_limits(1):
        runs = [scores(*args) for args in data()]
    (HERE/'scores.json').write_text(json.dumps(runs, indent=2)+'\n')
    rows = []
    for row in work():
        print(row, flush=True)
        rows.append(row)
    (HERE/'work.json').write_text(json.dumps(rows, indent=2)+'\n')
