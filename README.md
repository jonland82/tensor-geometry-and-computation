# Tensor Geometry and Computation

**J. R. Landers**

**[Research website ↗](https://jonland82.github.io/tensor-geometry-and-computation/)** · **[3D Paper Explorer ↗](https://jonland82.github.io/tensor-geometry-and-computation/paper-explorer/)** · [Interactive wavefront](https://jonland82.github.io/tensor-geometry-and-computation/#latest)

How far can one operation carry information, and when can a receiver act on it? Seven manuscripts follow these questions from tensor geometry to waves, algorithms and machine learning.

The first two papers use [OpenAI’s Euclidean tensor price theorem](https://github.com/openai/math/blob/main/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf) to relate communication cost to distance. Paper 7 returns to the theorem to ask how much information a receiver still needs after reading part of a message.

## How the seven papers fit together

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
    E -->|Keep the scores in order| G["7 · Ordered comparison"]
    O -->|Price the remaining comparison| G
```

**The wave model.** Paper 3 adds a clock and a specific rule for moving signals. Paper 4 asks how much energy makes an early arrival useful. Paper 6 trains a digit encoder on that walk and tests when a noisy receiver can decide.

**The algorithms.** Paper 5 builds on the deadline question in Paper 1. It chooses which score bits to send first. Paper 7 shows how one extra bit of maximum depth lets an ordered encoder stay within a factor of three of the best unrestricted mean. Both algorithms work independently of the lattice model.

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
| Geometric conservation and deadlines | [1. What Does a Reversible Computation Conserve?](manuscripts/01-geometric-conservation/geometric_conservation_extended.pdf) | [LaTeX](manuscripts/01-geometric-conservation/geometric_conservation_extended.tex) |
| Computational speed limits | [2. Can Computational Constraints Give Rise to a Universal Speed Limit?](manuscripts/02-computational-speed-limit/computational_speed_limit.pdf) | [LaTeX](manuscripts/02-computational-speed-limit/computational_speed_limit.tex) |
| Wave propagation | [3. Can Tensor Geometry Determine the Speed of Light?](manuscripts/03-computational-light/computational_light.pdf) | [LaTeX](manuscripts/03-computational-light/computational_light.tex) |
| Reliable readout | [4. The Speed of a Decision](manuscripts/04-decision-speed/decision_speed.pdf) | [LaTeX](manuscripts/04-decision-speed/decision_speed.tex) |
| Algorithms | [5. How Many Bits Before a Model Can Decide?](manuscripts/05-progressive-inference/progressive_inference.pdf) | [LaTeX](manuscripts/05-progressive-inference/progressive_inference.tex) |
| Machine learning | [6. Learning to Communicate Through a Reversible Medium](manuscripts/06-learned-communication/learned_communication.pdf) | [LaTeX](manuscripts/06-learned-communication/learned_communication.tex) |
| Ordered comparison | [7. One Extra Bit for Ordered Progressive Comparison](manuscripts/07-initial-algorithm-exploration/potential-submission.pdf) | [LaTeX](manuscripts/07-initial-algorithm-exploration/potential-submission.tex) |

Papers 4–7 are research drafts. [Open Paper 7 in the explorer](https://jonland82.github.io/tensor-geometry-and-computation/paper-explorer/#7) to compare its equations, findings and references with the rest of the series.

## Experiments

In [Paper 6’s MNIST experiment](experiments/plots/13_learned_walk.png), optimizing ten signals raised accuracy from **43.57% to 74.84%** at tick 14 for the receiver at $(6,6,0)$ with unit launch energy and noise standard deviation 0.002. Joint neural training reached 74.44%.

Try `python experiments/read_digit.py 7` with NumPy installed. The demo sends one known digit through the simulated walk using a saved signal code. Watch the receiver accumulate noisy readings until it accepts a symbol or runs out of observations.

The [eight computational experiments](experiments/README.md) include scripts, numerical results and figures. See [reproduction instructions for drafts 4–6](experiments/README.md#decision-experiments) for the training runs and PDF builds.

The [standalone experiments for Paper 7](manuscripts/07-initial-algorithm-exploration/) include exhaustive checks, benchmarks and a split-image comparison task.
