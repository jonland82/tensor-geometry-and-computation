"""Reversible 3D walk, its Maxwell limit and its exact finite support."""
from itertools import product
import numpy as np
import matplotlib.pyplot as plt
from common import save, write_json

AXES = np.eye(3, dtype=int)
DIRECTIONS = np.vstack([AXES, -AXES])
I6 = np.eye(6)
TOL = 2e-12


def cross(d):
    x, y, z = d
    return np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])


def maxwell(d):
    x = cross(d)
    zero = np.zeros_like(x)
    return np.block([[zero, -x], [x, zero]])


def walk(q=1.0):
    """Two transverse coordinates per link and, optionally, six resting ones."""
    rows = []
    for d in DIRECTIONS:
        transverse = AXES[AXES @ d == 0]
        rows.append(transverse @ np.hstack([np.eye(3), -cross(d)]) / 2)
    W = np.sqrt(q) * np.vstack(rows)
    shifts = np.repeat(DIRECTIONS, 2, axis=0)
    if q < 1.0:
        W = np.vstack([W, np.sqrt(1-q) * I6])
        shifts = np.vstack([shifts, np.zeros((6, 3), dtype=int)])
    C = 2 * W @ W.T - np.eye(len(W))
    assert np.max(abs(W.T @ W - I6)) < TOL
    assert np.max(abs(C.T @ C - np.eye(len(W)))) < TOL
    for axis in AXES:
        symbol = W.T @ ((shifts @ axis)[:, None] * W)
        assert np.max(abs(symbol - q * maxwell(axis) / 2)) < TOL
    return W, C, shifts


def step_matrix(model, k):
    _, C, shifts = model
    return np.exp(-1j * (shifts @ k))[:, None] * C


def speeds(model, k):
    # The six phases nearest zero are isolated over the plotted interval.
    phases = -np.angle(np.linalg.eigvals(step_matrix(model, k)))
    order = np.argsort(abs(phases))
    assert abs(phases[order[6]]) - abs(phases[order[5]]) > 1e-3
    return np.sort(phases[order[:6]]) / np.linalg.norm(k)


def continuum_test(q):
    model = walk(q)
    W, _, _ = model
    k = np.array([1., -2., 3.])
    values, modes = np.linalg.eigh(q * maxwell(k) / 2)
    target = W @ (modes * np.exp(-1j * values)) @ modes.T
    errors = []
    for n in [16, 32, 64, 128, 256, 512]:
        # Fixed physical wave vector, time 1, spacing and tick both 1/n.
        U = step_matrix(model, k/n)
        errors.append(float(np.linalg.norm(np.linalg.matrix_power(U, n) @ W - target, 2)))
    assert errors[-1] < errors[0]/20 + TOL
    rng = np.random.default_rng(20261213)
    directions = rng.normal(size=(100, 3))
    directions /= np.linalg.norm(directions, axis=1)[:, None]
    branches = np.array([speeds(model, d * 0.001) for d in directions])
    residual = float(np.max(abs(branches - q * np.array([-1,-1,0,0,1,1])/2)))
    assert residual < 1e-7
    return dict(moving_weight=q, steps=[16,32,64,128,256,512],
                full_state_operator_errors=errors, max_speed_error_100_directions=residual,
                positive_speed_range=[float(branches[:,4:].min()),float(branches[:,4:].max())])


def exact_support():
    """Propagate all 12 columns. Integer numerators have denominator 2**n."""
    _, C, shifts = walk()
    twice = (2*C).astype(np.int64)
    assert np.array_equal(twice, 2*C)
    state = {(0,0,0): np.eye(12, dtype=np.int64)}
    checks = []
    for n in range(1, 13):
        new = {}
        for x, block in state.items():
            out = twice @ block
            for i, d in enumerate(DIRECTIONS):
                sl = slice(2*i, 2*i+2)
                if out[sl].any():
                    y = tuple(x + d)
                    if y not in new:
                        new[y] = np.zeros_like(out)
                    new[y][sl] += out[sl]
        state = new
        # At n <= 12, column norms are 2**n, well within int64.
        gram = sum(b.T @ b for b in state.values())
        assert np.array_equal(gram, np.eye(12, dtype=np.int64) * 4**n)
        points = np.array(list(state), dtype=int)
        assert abs(points).max() == (n+1)//2
        assert abs(points).sum(axis=1).max() == n
        if n % 2 == 0:
            vertices = [v for v in product((-1,0,1), repeat=3) if sum(map(abs,v)) == 2]
            for v in vertices:
                b = state[tuple(np.array(v) * (n//2))]
                assert np.sum(b*b) == 16
            checks.append(dict(ticks=n, occupied_sites=len(state), vertices=len(vertices),
                               squared_frobenius_norm_per_vertex=16/4**n))
    return checks, points


def spectrum_test():
    """Test all twelve eigenvalues and the velocity bound on the Brillouin zone."""
    model = walk()
    rng = np.random.default_rng(20261213)
    samples = rng.uniform(-np.pi, np.pi, (1024, 3))
    samples = np.vstack([samples, [1., 0., 0.], [0., 0., 0.], [np.pi, 0., 0.]])
    residual = 0.
    max_speed = 0.
    gradient_error = 0.
    for k in samples:
        cosines = np.cos(k)
        pair_sum = cosines @ np.roll(cosines, 1)
        p = (1 + pair_sum)/4
        z = np.linalg.eigvals(step_matrix(model, k))
        actual = np.sort(z.real**2)
        expected = np.array([p]*8 + [1.]*4)
        residual = max(residual, float(np.max(abs(actual - expected))))
        poly = (z*z-1)*(z**4 + (1-pair_sum)*z*z + 1)
        residual = max(residual, float(np.max(abs(poly))))
        if 1e-6 < p < 1-1e-6:
            velocity = np.sin(k)*(cosines.sum()-cosines)/(8*np.sqrt(p*(1-p)))
            max_speed = max(max_speed, float(np.linalg.norm(velocity)))
            # Compare with the positive slow eigenphase independently.
            def phase(wave):
                return np.sort(abs(np.angle(np.linalg.eigvals(step_matrix(model, wave)))))[2]
            h = 1e-5
            grad = np.array([(phase(k+h*d) - phase(k-h*d))/(2*h) for d in AXES])
            gradient_error = max(gradient_error, float(np.linalg.norm(velocity-grad)))
    assert residual < TOL
    assert abs(max_speed-.5) < TOL
    assert gradient_error < 1e-7
    return dict(sample_count=len(samples), max_spectral_residual=residual,
                max_group_speed=max_speed, max_finite_difference_error=gradient_error)


def boost_test():
    # Time coordinate Vt. Test boosts along a non-coordinate direction.
    direction = np.array([1., 2., -2.])/3
    eta = np.diag([1.,-1.,-1.,-1.])
    residuals = []
    for beta in (-.8, -.3, .3, .8):
        gamma = (1-beta**2)**(-.5)
        B = np.eye(4)
        B[0,0] = gamma
        B[0,1:] = B[1:,0] = -gamma * beta * direction
        B[1:,1:] += (gamma-1)*np.outer(direction, direction)
        residuals.append(float(np.max(abs(B.T @ eta @ B - eta))))
    assert max(residuals) < TOL
    return max(residuals)


def run():
    checks, points = exact_support()
    results = [continuum_test(q) for q in (1., .6, 0.)]
    model = walk()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.4, 5.0))
    blue, red, green = "#24578b", "#b34424", "#007666"
    t = np.linspace(0, 2*np.pi, 401)
    ax.plot(.5*np.cos(t), .5*np.sin(t), color=green, lw=2, label="Continuum wave")
    ax.plot([.5,.5,-.5,-.5,.5], [.5,-.5,-.5,.5,.5], color=red, lw=1.7,
            label="Support hull")
    xy = points[points[:,2]==0,:2]/12
    ax.scatter(*xy.T, color=blue, s=12, zorder=4, label="12-tick support")
    ax.set(aspect="equal", xlabel="x / ticks", ylabel="y / ticks",
           title="Exact response in the z = 0 plane", xlim=(-.62,.62), ylim=(-.62,.62))
    ax.legend(loc="upper center", bbox_to_anchor=(.5, -.18), fontsize=8, ncol=2, frameon=False)
    spectra = {}
    ks = np.linspace(.005, 2.4, 120)
    for direction, label, color in [([1,0,0],"Axis",blue),([1,1,0],"Face diagonal",red),
                                    ([1,1,1],"Body diagonal",green)]:
        unit = np.array(direction)/np.linalg.norm(direction)
        bands = np.array([speeds(model, k*unit) for k in ks])
        assert np.max(abs(bands[:,4]-bands[:,5])) < TOL
        spectra[label] = bands[:,5].tolist()
        bx.plot(ks, bands[:,5], color=color, label=label, lw=2)
    bx.set(title="Phase speed of the positive branches", xlabel="Wave number $|k|a$",
           ylabel="Speed in lattice spacings per tick")
    bx.legend(loc="upper center", bbox_to_anchor=(.5, -.18), fontsize=9, ncol=3, frameon=False)
    save(fig, "10_maxwell_walk")
    write_json("maxwell_walk", dict(continuum=results, exact_support=checks, spectrum=spectrum_test(),
               boost_metric_max_residual=boost_test(), wave_numbers=ks.tolist(), phase_speeds=spectra))
    print(results, checks[-1])


if __name__ == "__main__":
    run()
