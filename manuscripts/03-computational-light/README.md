# Can Tensor Geometry Determine the Speed of Light?

**J. R. Landers** · December 13, 2026

[Paper](computational_light.pdf) · [LaTeX source](computational_light.tex) · [Experiment](../../experiments/maxwell_walk.py) · [Numerical results](../../experiments/data/maxwell_walk.json)

The central result is an agreement between two independent calculations. The first follows a smooth field over many lattice sites and recovers Maxwell's equations. The second tracks how much of a point disturbance can travel outward, including contributions from the shortest wavelengths the lattice can represent. **Both calculations give a limiting speed of half a lattice spacing per cycle.**

## Three ways to measure propagation

Let $a$ be the distance between neighboring sites and $\tau$ the time for one cycle of local mixing and transport. All three measurements use the same reversible update.

| Measurement | Speed in units of $a/\tau$ | What the measurement captures |
|---|---:|---|
| Long-wavelength wave speed | $1/2$ | The speed of the continuum Maxwell field in every direction |
| Largest asymptotic reach | $1/\sqrt{2}$ | The farthest nonzero response, attained along face diagonals |
| Transport of a persistent fraction | $1/2$ | The outer speed for a nonvanishing fraction of the conserved squared amplitude |

![The central plane after twelve cycles contains nonzero responses beyond the circular wavefront. The phase speeds of three directions approach one half at long wavelengths.](../../experiments/plots/10_maxwell_walk.png)

On the left, the blue dots mark sites that can respond after twelve cycles. The green circle is the Maxwell wavefront. The red square encloses the exact response in this plane. Its corners lie beyond the circle. On the right, the three curves show how the grid affects waves of shorter wavelength.

The corners have a simple explanation. After its first step, a disturbance must turn onto a different axis every cycle. Alternating between two axes takes it six steps along each in twelve cycles. Its displacement is $6\sqrt{2}$ lattice spacings. Each turn also halves the amplitude along that particular path.

Counting individual paths leaves an important question open. Could many faint paths together carry a substantial fraction of the pulse beyond the circle? Theorems 6 and 7 in the [paper](computational_light.pdf) answer this using the full dispersion relation. For any sphere expanding faster than $a/(2\tau)$, the fraction of squared amplitude outside the sphere tends to zero. For any slower sphere, some input leaves a persistent fraction outside it. This test collects amplitude over a growing region. The performance of a fixed receiver remains a separate question.

## Where Maxwell's equations enter

The [computational speed-limit paper](../02-computational-speed-limit/computational_speed_limit.pdf) uses geometric price to bound the reach of one gate. The new paper adds a specific reversible dynamics. Each site sends two transverse components along each of six links. A local orthogonal reflection mixes the twelve components before they move. The stationary fields consist of an ordinary vector $P$ and an axial vector $Q$.

Cubic symmetry, reflections and preservation of the norm fix how these vectors fit into the minimal link space, up to choices of sign. Expanding the update at long wavelengths yields

$$
\partial_t P = v_{\mathrm{wave}}\,\nabla\times Q,
\qquad
\partial_t Q = -v_{\mathrm{wave}}\,\nabla\times P,
\qquad
v_{\mathrm{wave}}=\frac{a}{2\tau}.
$$

For divergence-free initial data, these are the source-free Maxwell equations in scaled variables. They give two transverse polarizations, the dispersion relation $\omega^2=v_{\mathrm{wave}}^2|k|^2$ and a local energy conservation law. The usual gauge freedom appears when the fields are written in terms of potentials.

The factor of one half is also a sharp upper bound for the class of models in Theorem 4. The proof assumes a single transport layer per cycle and a representation of the full six-component Maxwell generator by positive channel weights.

## What would connect the result to vacuum light?

The model predicts the dimensionless ratio $v_{\mathrm{wave}}\tau/a=1/2$. Three questions separate that result from a physical prediction for light.

1. **Which dynamics does nature select?** Adding stationary coordinates and adjusting their weight changes the speed from 0.5 to 0.3 spacings per cycle while leaving the wire price and clock unchanged.
2. **What sets the clock?** Slowing every event by the same factor preserves the ordered tensor states and internal counter readings. An independent physical length and duration would be needed to test the ratio. The [SI definition of the metre](https://www.bipm.org/en/si-base-units/metre) already fixes the numerical value of $c$ in metres per second.
3. **Why would moving observers agree?** The long-wavelength wave speed is isotropic in the grid frame. The paper derives the additional symmetry conditions under which moving observers would share a common speed. The lattice by itself supplies a preferred frame.

## Reproduce the calculation

From the repository root, run the following commands with Python and a LaTeX installation that includes pdfLaTeX.

```sh
python -m pip install -r experiments/requirements.txt
python experiments/maxwell_walk.py
cd manuscripts/03-computational-light
pdflatex computational_light.tex
pdflatex computational_light.tex
```

The script checks all twelve input columns through twelve ticks, compares the spectrum at 1,027 momenta, and samples 100 directions at long wavelengths. In the [recorded run](../../experiments/data/maxwell_walk.json), the maximum spectral residual was below $2.2\times10^{-14}$. Refining the continuum calculation from 16 to 512 steps reduced the operator error from 0.07853 to 0.00245.

[All experiments](../../experiments/README.md) · [Repository overview](../../README.md)
