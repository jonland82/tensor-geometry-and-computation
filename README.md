# Tensor Geometry and Computation

**J. R. Landers**

**[Visit the research website ↗](https://jonland82.github.io/tensor-geometry-and-computation/)** · [Explore the interactive wavefront](https://jonland82.github.io/tensor-geometry-and-computation/#latest)

How far can one operation carry information, and when can a receiver act on it? Six manuscripts follow these questions from tensor geometry to waves, algorithms and machine learning.

The first two papers use [OpenAI’s Euclidean tensor price theorem](https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf) to relate communication cost to distance. That connection inspires the later papers, which ask how quickly a signal travels and how much of it a receiver needs to make a decision.

## How the six papers fit together

The theorem assigns a wire of dimension $q$ between sites a distance $L$ apart a price of $L\log_2 q$. For a one-bit wire, the price equals the distance between its endpoints.

```mermaid
flowchart TD
    O["OpenAI · Euclidean tensor prices"] --> A["1 · Geometric conservation"]
    O --> B["2 · Communication and speed limits"]
    A --> B
    B -->|Add a reversible lattice rule| C["3 · Maxwell waves"]
    C -->|Add readout noise| D["4 · Reliable decisions"]
    D -->|Learn signals for the same walk| F["6 · Learned communication"]
    A -.->|Which inputs can a receiver distinguish?| E["5 · Progressive inference"]
```

**The wave model.** Paper 3 adds a clock and a specific rule for moving signals. Paper 4 asks how much energy makes an early arrival useful. Paper 6 trains a digit encoder on that walk and tests when a noisy receiver can decide.

**The algorithm.** Paper 5 takes the deadline question from the extended first paper. It chooses which score bits to send first. Its proof works without the lattice model or the general tensor price theorem.

## Can tensor geometry determine the speed of light?

[Read Paper 3](manuscripts/03-computational-light/computational_light.pdf) · [Explore the result](manuscripts/03-computational-light/README.md) · [View the LaTeX source](manuscripts/03-computational-light/computational_light.tex)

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
| Geometric conservation | [1. What Does a Reversible Computation Conserve?](manuscripts/01-geometric-conservation/geometric_conservation.pdf) · [Extended version with deadlines](manuscripts/01-geometric-conservation/geometric_conservation_extended.pdf) | [LaTeX](manuscripts/01-geometric-conservation/geometric_conservation.tex) · [Extended](manuscripts/01-geometric-conservation/geometric_conservation_extended.tex) |
| Computational speed limits | [2. Can Computational Constraints Give Rise to a Universal Speed Limit?](manuscripts/02-computational-speed-limit/computational_speed_limit.pdf) | [LaTeX](manuscripts/02-computational-speed-limit/computational_speed_limit.tex) |
| Wave propagation | [3. Can Tensor Geometry Determine the Speed of Light?](manuscripts/03-computational-light/computational_light.pdf) | [LaTeX](manuscripts/03-computational-light/computational_light.tex) |
| Reliable readout | [4. The Speed of a Decision](manuscripts/04-decision-speed/decision_speed.pdf) | [LaTeX](manuscripts/04-decision-speed/decision_speed.tex) |
| Algorithms | [5. How Many Bits Before a Model Can Decide?](manuscripts/05-progressive-inference/progressive_inference.pdf) | [LaTeX](manuscripts/05-progressive-inference/progressive_inference.tex) |
| Machine learning | [6. Learning to Communicate Through a Reversible Medium](manuscripts/06-learned-communication/learned_communication.pdf) | [LaTeX](manuscripts/06-learned-communication/learned_communication.tex) |

Papers 4–6 are research drafts. In [the MNIST experiment](experiments/plots/13_learned_walk.png), optimizing ten signals raised accuracy from **43.57% to 74.84%** at tick 14 for the receiver at $(6,6,0)$ with unit launch energy and noise standard deviation 0.002. Joint neural training reached 74.44%.

Try `python experiments/read_digit.py 7` with NumPy installed. The demo sends one known digit through the simulated walk using a saved signal code. Watch the receiver accumulate noisy readings until it accepts a symbol or runs out of observations.

The [eight computational experiments](experiments/README.md) include scripts, numerical results and figures. See [reproduction instructions for drafts 4–6](experiments/README.md#decision-experiments) for the training runs and PDF builds.
