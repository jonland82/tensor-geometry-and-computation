"""Transmit one known symbol using the trained code. Requires only NumPy."""
import argparse
import json
from pathlib import Path

import numpy as np


def listen(code, observations, sigma, delta):
    """Yield (tick, leading symbol, log likelihood gap, accepted)."""
    evidence = np.zeros(len(code))
    threshold = np.log((len(code)-1)/delta)
    for tick, H, y in observations:
        error = (code @ H.T-y)/sigma
        evidence -= .5*np.sum(error**2, axis=1)
        runner, best = np.argsort(evidence)[-2:]
        gap = evidence[best]-evidence[runner]
        yield tick, int(best), float(gap), gap >= threshold
        if gap >= threshold:
            return


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('digit', type=int, choices=range(10))
    parser.add_argument('--r', type=int, choices=(4, 6, 8), default=6)
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--sigma', type=float, default=.002)
    args = parser.parse_args()
    if not np.isfinite(args.sigma) or args.sigma <= 0:
        parser.error('sigma must be finite and positive')
    path = Path(__file__).resolve().parent/'data'/'signal_code.json'
    data = json.loads(path.read_text(encoding='utf-8'))
    code = np.array(data['code'])
    blocks = np.array(data['transfers'][str(args.r)])
    rng = np.random.default_rng(args.seed)
    samples = ((2*args.r+2*i, H, H @ code[args.digit]+rng.normal(0, args.sigma, 12))
               for i, H in enumerate(blocks))
    print(f'Transmitting {args.digit} to ({args.r}, {args.r}, 0). '
          f'Continuum arrival at tick {2*np.sqrt(2)*args.r:.2f}.')
    print(' tick    leader    log gap    action')
    for tick, leader, gap, accepted in listen(code, samples, args.sigma, .01):
        action = 'accept' if accepted else 'wait'
        print(f'{tick:5} {leader:9} {gap:10.3f}    {action}')
        if accepted:
            return
    print('No decision by the final observation.')


if __name__ == '__main__':
    main()
