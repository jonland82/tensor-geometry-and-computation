"""Task communication over exact point transfers, CPU, standard MNIST split."""
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen
import os
import sys

if sys.platform == 'win32':
    os.environ.setdefault('MKL_THREADING_LAYER', 'SEQUENTIAL')

import numpy as np
import torch
from torch import nn
from torch.nn.functional import cross_entropy, normalize

from common import plt, save, write_json
from decision_speed import transfers

URL = 'https://storage.googleapis.com/tensorflow/tf-keras-datasets/mnist.npz'
SHA = '731c5ac602752760c8e48fbffcf8c3b850d9dc2a2aedcf2cc48468fc17b673d1'
SIGMA = .002
METHODS = ['Random', 'Singular vectors', 'Optimized code', 'Joint encoder']


def mnist():
    path = Path.home()/'scikit_learn_data'/'mnist.npz'
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        with urlopen(URL, timeout=90) as stream:
            data = stream.read()
        if sha256(data).hexdigest() != SHA:
            raise ValueError('Unexpected MNIST download')
        path.write_bytes(data)
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError(f'Unexpected MNIST checksum at {path}')
    with np.load(path) as f:
        return [(torch.tensor(f['x_'+s]).flatten(1).float()/255,
                 torch.tensor(f['y_'+s]).long()) for s in ('train', 'test')]


def scores(x, code, H, noise):
    # H is scaled by inverse noise sd. Drop the class-independent term.
    received = x @ H.T + noise
    templates = code @ H.T
    return received @ templates.T - .5*templates.square().sum(1)


def batches(n, epochs):
    for _ in range(epochs):
        yield from torch.randperm(n).split(256)


def train(train_data, test, Hs):
    X, y = train_data
    net = nn.Sequential(nn.Linear(784, 128), nn.ReLU(), nn.Linear(128, 10))
    opt = torch.optim.Adam(net.parameters(), lr=.003)
    for idx in batches(len(y), 6):
        loss = cross_entropy(net(X[idx]), y[idx])
        opt.zero_grad()
        loss.backward()
        opt.step()
    with torch.no_grad():
        labels = net(test).argmax(1)
    random = torch.linalg.qr(torch.randn(12, 10)).Q.T
    sv = torch.linalg.svd(Hs.flatten(0, 1), full_matrices=False).Vh[:10]
    codes = [random, sv]
    # Optimize a table of ten unit vectors with ideal class labels.
    raw = nn.Parameter(random.clone())
    opt = torch.optim.Adam([raw], lr=.025)
    for step in range(600):
        truth = torch.randint(10, (256,))
        C = normalize(raw)
        logits = scores(C[truth], C, Hs[step % len(Hs)], torch.randn(256, 12))
        opt.zero_grad()
        cross_entropy(logits, truth).backward()
        opt.step()
    codes.append(normalize(raw.detach()))
    signals = [C[labels] for C in codes]
    # Fine-tune the image network and code jointly through a noisy walk.
    opt = torch.optim.Adam([dict(params=net.parameters(), lr=.0005),
                            dict(params=[raw], lr=.002)])
    for step, idx in enumerate(batches(len(y), 3)):
        C = normalize(raw)
        x = normalize(net(X[idx]).softmax(1) @ C)
        logits = scores(x, C, Hs[step % len(Hs)], torch.randn(len(idx), 12))
        opt.zero_grad()
        cross_entropy(logits, y[idx]).backward()
        opt.step()
    with torch.no_grad():
        codes.append(normalize(raw))
        signals.append(normalize(net(test).softmax(1) @ codes[-1]))
    assert all(torch.allclose(x.norm(dim=1), torch.ones(len(test)), atol=1e-5)
               for x in signals)
    return labels, list(zip(signals, codes))


def run():
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    train_data, (test, y) = mnist()
    blocks = transfers([(r, r, 0) for r in (4, 6, 8)], 22)
    channels = {p[0]: torch.tensor(G[2*p[0]-1:2*p[0]+6:2], dtype=torch.float32)
                for p, G in blocks.items()}
    results, sequential = [], []
    for seed in range(5):
        torch.manual_seed(seed)
        labels, models = train(train_data, test, channels[6]/SIGMA)
        if seed == 0:
            # Standalone symbol demo needs neither image weights nor torch.
            write_json('signal_code', dict(seed=seed, code=models[2][1].tolist(),
                transfers={str(r): H.tolist() for r, H in channels.items()}))
        base = (labels == y).float().mean().item()
        print(seed, base, flush=True)
        gen = torch.Generator().manual_seed(1000+seed)
        for r, Hs in channels.items():
            evidence = torch.zeros(3, len(y), 10, dtype=torch.float64)
            sent = labels[None, :].expand(3, -1)
            decisions = torch.full_like(sent, -1)
            for j, H in enumerate(Hs):
                noise = torch.randn(len(y), 12, generator=gen)
                # Independent passive observations, one noise draw per tick.
                for k, (x, C) in enumerate(models[:3]):
                    evidence[k] += scores(x.double(), C.double(), H.double()/SIGMA,
                                          noise.double())
                values, ids = evidence.topk(2, dim=2)
                stop = (decisions < 0) & (values[:, :, 0]-values[:, :, 1] >= np.log(900))
                decisions[stop] = ids[:, :, 0][stop]
                done = decisions >= 0
                sequential.append(dict(seed=seed, r=r, tick=2*r+2*j,
                    stopped=done.sum(1).tolist(),
                    wrong_signal=(done & (decisions != sent)).sum(1).tolist(),
                    wrong_digit=(done & (decisions != y)).sum(1).tolist()))
                for energy, sigma in [(1, SIGMA), (.25, SIGMA), (1, .001)]:
                    predictions = torch.stack([scores(x, C, H*np.sqrt(energy).item()/sigma,
                                                      noise).argmax(1) for x, C in models])
                    correct = predictions == y
                    results.append(dict(seed=seed, source=base, r=r, tick=2*r+2*j,
                                        energy=energy, sigma=sigma,
                                        accuracy=correct.double().mean(1).tolist(),
                                        paired_joint_minus_code=int(correct[3].sum()-correct[2].sum())))
    write_json('learned_walk', dict(methods=METHODS, sha256=SHA, results=results,
                                   sequential=sequential))
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.8), sharey=True)
    for ax, r in zip(axes, channels):
        a = np.array([v['accuracy'] for v in results if v['r']==r and
                      v['energy']==1 and v['sigma']==SIGMA]).reshape(5, 4, 4)
        ts = np.arange(2*r, 2*r+7, 2)
        print(r, a.mean(0), a.std(0, ddof=1))
        for k, label in enumerate(METHODS):
            ax.plot(ts, 100*a.mean(0)[:, k], ['o-', 's--', '^:', 'x-.'][k], label=label)
        ax.set(title=f'Receiver at ({r}, {r}, 0)', xlabel='Observation tick',
               xticks=ts, ylim=(0, 102))
    axes[0].set_ylabel('Test accuracy (%)')
    axes[0].legend(fontsize=8)
    save(fig, '13_learned_walk')


if __name__ == '__main__':
    run()
