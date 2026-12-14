"""Exact point transfers for the minimal walk and bounded-error decisions."""
import numpy as np
from common import plt, save, write_json
from maxwell_walk import walk, DIRECTIONS


def transfers(targets, horizon):
    """Numerators use denominator 2**n. Only retain requested receiver histories."""
    assert 1 <= horizon <= 29
    _, C, _ = walk()
    twice = (2*C).astype(np.int64)
    assert np.array_equal(twice, 2*C)
    out = {p: [] for p in targets}
    state = {(0, 0, 0): np.eye(12, dtype=np.int64)}
    routes = [(tuple(d), slice(2*i, 2*i+2)) for i, d in enumerate(DIRECTIONS)]
    zero = np.zeros((12, 12), dtype=np.int64)
    for n in range(1, horizon+1):
        nxt = {}
        for (x, y, z), block in state.items():
            mixed = twice @ block
            for (a, b, c), sl in routes:
                pos = (x+a, y+b, z+c)
                if pos not in nxt:
                    nxt[pos] = zero.copy()
                nxt[pos][sl] = mixed[sl]
        state = nxt
        assert np.array_equal(sum(v.T @ v for v in state.values()), np.eye(12)*4**n)
        for p in targets:
            out[p].append(state.get(p, zero)/2**n)
    return {p: np.stack(blocks) for p, blocks in out.items()}


def run():
    sites = [(r, r, 0) for r in (3, 6, 9, 12)]
    histories = transfers(sites, 24)
    launch = walk()[1][0]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10, 3.8))
    records = []
    for p, G in histories.items():
        n0 = 2*p[0]
        gain = np.linalg.norm(G @ launch, axis=1)
        peak = np.linalg.norm(G, ord=2, axis=(1, 2))
        assert not peak[:n0-1].any()
        assert gain[n0-1] == 2.**(1-n0)
        assert np.allclose(np.linalg.svd(G[n0-1], compute_uv=False),
                           [gain[n0-1]]*4+[0]*8)
        records.append(dict(site=p, fixed=gain.tolist(), optimal=peak.tolist(),
                            prefix=np.maximum.accumulate(gain).tolist()))
        ts = np.arange(n0, 25, 2)
        bx.semilogy(ts, np.maximum.accumulate(gain)[ts-1], 'o-', ms=4, label=f'r = {p[0]}')
        if p[0] == 6:
            assert np.where(gain > .001)[0][0]+1 == 14
            ax.semilogy(ts, gain[ts-1], 'o-', label='Fixed launch')
            ax.semilogy(ts, peak[ts-1], 's--', label='Best launch per tick')
            ax.axvline(12*np.sqrt(2), color='gray', ls=':', label='Continuum arrival')
    for a in (ax, bx):
        a.axhline(.001, color='firebrick', ls='--', label='Noise radius')
        a.set_xlabel('Tick (even samples)')
        a.legend(fontsize=8)
    ax.set(title='One observation at (6, 6, 0)', ylabel='Amplitude for unit input')
    bx.set(title='Best observation so far at (r, r, 0)', ylabel='Peak amplitude for fixed launch')
    save(fig, '11_decision_speed')
    write_json('decision_speed', dict(ticks=list(range(1, 25)), records=records))


if __name__ == '__main__':
    run()
