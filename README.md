# Tensor Geometry and Computation

**J. R. Landers**

**[Visit the research website ↗](https://jonland82.github.io/tensor-geometry-and-computation/)** · [Explore the interactive wavefront](https://jonland82.github.io/tensor-geometry-and-computation/#latest)

How far can one computational operation carry information? Building on [OpenAI’s work on Euclidean geometry in the asymptotic spectrum of tensors](https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf), these manuscripts use a geometric price for tensor transformations to study communication, time and the propagation of waves.

## Can tensor geometry determine the speed of light?

[Read the latest paper](manuscripts/03-computational-light/computational_light.pdf) · [Explore the result](manuscripts/03-computational-light/README.md) · [View the LaTeX source](manuscripts/03-computational-light/computational_light.tex)

Send a smooth wave through a reversible network. Then change a single register and look for the faintest trace of that change. How fast does each disturbance travel?

In the model developed here, the smooth field obeys the source-free Maxwell equations in the continuum limit. It travels **half a lattice spacing per cycle**. A point disturbance leaves a trace as far as about **0.707 spacings per cycle** along a face diagonal.

The difference raises a third question. How fast can a lasting fraction of the disturbance travel? The answer comes from the full lattice spectrum and agrees exactly with the Maxwell wave speed.

$$
v_{\mathrm{wave}}=v_{\mathrm{transport}}=\frac{a}{2\tau},
\qquad
v_{\mathrm{support}}=\frac{a}{\sqrt{2}\,\tau}.
$$

Here $a$ is the link length and $\tau$ is the duration of a cycle. The result depends on the model's reversible update rule. A physical identification with vacuum light would require an independent account of the clock, the dynamics and the agreement of moving observers.

## Manuscripts in reading order

| Topic | Manuscript | Source |
|---|---|---|
| Geometric conservation | [What Does a Reversible Computation Conserve?](manuscripts/01-geometric-conservation/geometric_conservation.pdf) | [LaTeX](manuscripts/01-geometric-conservation/geometric_conservation.tex) |
| Communication and deadlines | [What Does a Reversible Computation Conserve? · Extended version](manuscripts/01-geometric-conservation/geometric_conservation_extended.pdf) | [LaTeX](manuscripts/01-geometric-conservation/geometric_conservation_extended.tex) |
| Computational speed limits | [Can Computational Constraints Give Rise to a Universal Speed Limit?](manuscripts/02-computational-speed-limit/computational_speed_limit.pdf) | [LaTeX](manuscripts/02-computational-speed-limit/computational_speed_limit.tex) |
| Wave propagation | [Can Tensor Geometry Determine the Speed of Light?](manuscripts/03-computational-light/computational_light.pdf) | [LaTeX](manuscripts/03-computational-light/computational_light.tex) |

The [five computational experiments](experiments/README.md) include reproducible scripts, numerical results and figures. The [latest experiment](experiments/maxwell_walk.py) checks the Maxwell limit, the full spectrum and the exact response to a point disturbance.
