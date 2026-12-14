# Computational experiments

Eight reproducible experiments accompany the [manuscripts](../manuscripts/). The [decision experiments](#decision-experiments) extend the first five with reliable readout, progressive comparison and learned signals.

- **The price measures a useful computational resource.** For all 256 two-bit gates, it predicts the minimum communication cost after rounding up to whole bits. This gives it operational meaning beyond a formally conserved quantity, within the small model tested.
- **Price alone does not explain actual runtimes.** Networks add pipeline delays that separate distance and capacity bounds miss. A fuller account needs architecture and scheduling as well as geometric price.
- **The communication obstruction can survive small errors, but the price needs a robust extension.** Tiny tensor changes can make the exact price jump, while allowing small copying errors saves no transmitted bits in our model. These are different error criteria; connecting them remains unfinished work.
- **A finite speed ceiling is a step toward a physical theory, not yet a derivation of relativity.** Equal budgets permit different propagation shapes and directional speeds. Agreement between moving observers requires additional physical symmetry that these experiments do not establish.

- **A reversible walk can have two different propagation speeds.** In our twelve-channel model, a persistent fraction of the squared amplitude travels at most half a lattice spacing per tick in the long-time limit. Exponentially small responses can reach farther.

## Run experiments 1–5

From the repository root:

```powershell
python -m pip install -r experiments/requirements.txt
python experiments/run_all.py
```

Each script can also run independently, for example `python experiments/gate_census.py`. Outputs are resolved relative to the scripts, so the working directory does not matter. Every figure is saved as PNG and editable SVG in `plots/`. Numerical results are in `data/`. The disordered-grid experiment uses seed `20261213`; all other calculations are deterministic.

The experiments were run with Python 3.13.5, NumPy 2.1.3, Matplotlib 3.10.0, and SciPy 1.15.3. Dependencies in `requirements.txt` are minimum versions, not a locked environment.

## 1. Small-gate census: price predicts the integer communication cost

Script: [gate_census.py](gate_census.py). Data: [full census](data/gate_census.csv), [summary](data/gate_summary.json).

Alice and Bob each initially hold one bit and each require one output bit. Enumerate all $4^4=256$ deterministic maps $F:\{0,1\}^2\to\{0,1\}^2$, including the 24 permutations. Local records expose the input indices:

$$
J_F=\sum_{a,b} e_a^{R_A}\otimes e_b^{R_B}\otimes e_{F_A(a,b)}\otimes e_{F_B(a,b)}.
$$

Grouping by site makes this a $4\times4$ integer matrix, with row $(a,F_A)$ and column $(b,F_B)$. The manuscript's two-site formula gives

$$
K_p(F)/L=\log_2\operatorname{rank}(J_F).
$$

Ranks are computed by rational Gaussian elimination, with no floating-point rank tolerance.

**Communication model.** Deterministic binary protocols, free local computation, no prior shared resources, and both parties must produce their own output exactly. The cost is the maximum number of messages on any input. A transcript restricts the possible inputs to a rectangle. A terminal rectangle is legal when each party's output depends only on its own bit within that rectangle. Dynamic programming considers every nontrivial row or column partition. Because each input alphabet has only two elements, these exhaust all useful binary messages. Sender choice and termination follow the shared transcript; timing and silence carry no extra information.

![Exact geometric price versus optimal communication](plots/01_gate_price_vs_communication.png)

Marker areas indicate the number of maps sharing a point. The results are:

| Recorded matrix rank | Price divided by $L$ | Minimum binary messages | Number of maps |
|---|---:|---:|---:|
| 1 | 0 | 0 | 16 |
| 2 | 1 | 1 | 96 |
| 3 | $\log_2 3$ | 2 | 128 |
| 4 | 2 | 2 | 16 |

**Finding:** for every map in this census,

$$
C_{\min}(F)=\left\lceil K_p(F)/L\right\rceil.
$$

The unrounded bound is exact for 128 maps. The remaining 128 have a gap $2-\log_2 3\approx0.415$, entirely explained by whole-bit rounding. There is no additional communication obstruction in this small model. This finite result does not imply equality for larger alphabets or more sites.

![Records expose swap's communication](plots/02_swap_records.png)

Without records, swap transposes a two-site matrix and preserves its rank, so its maximum price increase is zero. With records, its tensor is two independent binary wires, giving price $2L$. These bars use the analytic formulas; the script additionally checks transpose-rank equality for all 81 matrices with entries in $\{-1,0,1\}$. They are a calibration, not an empirical estimate of an unrestricted supremum.

## 2. Network schedules: latency and capacity interact

Script: [network_schedules.py](network_schedules.py). Data: [96 exact schedule optima](data/network_schedules.json).

**Model.** Copy $n$ independent bits from a source to a sink on a directed network. Every edge carries at most one bit per round, traversal takes one round, and buffers are unlimited. Nodes may receive and send on different edges concurrently; received bits can be forwarded starting in the next round. The source retains its input. There is no network coding, compression, contention beyond edge capacity, or clean-workspace requirement. This is a packet-routing experiment, not an optimization over every tensor-network implementation.

For each deadline $T$, construct a time-expanded graph. An edge $(u,t)\to(v,t+1)$ of capacity one represents a transmission, and a waiting edge of capacity $n$ represents storage. Integral maximum flow determines whether $n$ packets can arrive. Search deadlines and certify the optimum by checking feasibility at $T$ and infeasibility at $T-1$.

![Minimum schedule times and gaps](plots/03_network_optimal_schedules.png)

The comparison bound is

$$
T\ge\max\{d,\lceil n/\kappa\rceil\},
$$

where $d$ is the shortest directed hop count and $\kappa$ is the static minimum-cut capacity. This is an architecture-specific causal/capacity bound; it is not a numerical evaluation of general multisite $H_p$.

For all $n=1,\ldots,24$, the computed answers are:

| Architecture | Edges | Exact minimum rounds |
|---|---|---:|
| Direct link | $0\to1$ | $n$ |
| Three-hop chain | $0\to1\to2\to3$ | $n+2$ |
| Merge bottleneck | $0\to1,0\to2,1\to3,2\to3,3\to4$ | $n+2$ |
| Two parallel routes | $0\to1,0\to2,1\to3,2\to3$ | $\lceil n/2\rceil+1$ |

**Finding:** the maximum of separate latency and capacity bounds can miss the time required to fill the pipeline. The largest gap here is two rounds. All networks shown are directed acyclic graphs, with the highest-numbered node as sink.

![Parity versus copying on a direct link](plots/04_parity_vs_copy.png)

This second figure is an analytic calibration in the manuscript's different direct-link model: $m$ binary messages may be in flight simultaneously, each for one full travel time $L/c$, and local gates are instantaneous. For $n\ge1$,

$$
\tau_{\rm parity}=L/c,\qquad
\tau_{\rm copy}=\lceil n/m\rceil L/c.
$$

These curves evaluate the proved formulas; they are not a separate optimization result. In-flight slots and edge transmission rate are distinct capacity assumptions.

## 3. Approximation: exact rank is fragile, but operational copying remains costly

Script: [approximation.py](approximation.py). Data: [approximation results](data/approximation.json).

First normalize a two-site tensor:

$$
\widehat T_\varepsilon=
\frac{e_0\otimes e_0+\varepsilon e_1\otimes e_1}{\sqrt{1+\varepsilon^2}},
\qquad 0\le\varepsilon\le1.
$$

Its exact price is zero at $\varepsilon=0$ and $L$ for every positive $\varepsilon$. Its Euclidean coefficient distance to the nearest product tensor, allowing arbitrary product norm, is the smaller singular value:

$$
d_{\rm product}(\widehat T_\varepsilon)
=\frac{\varepsilon}{\sqrt{1+\varepsilon^2}}.
$$

![A discontinuous exact price and a continuous product distance](plots/05_exact_price_instability.png)

**Finding:** a state can be arbitrarily close to a product while retaining the full exact wire price. This establishes a limitation of exact rank as a robust numerical quantity. Coefficient distance is not asserted to be a classical failure probability, and this experiment does not define or establish a smoothed multisite price.

The second calculation uses an explicit operational error criterion: Alice receives a uniformly distributed $n$-bit string, sends a deterministic fixed-length $b$-bit message, and Bob guesses the entire string. No side information or shared resources are supplied. Failure means at least one output bit is wrong; this is not mean Hamming error.

There are at most $2^b$ decoded strings, so optimal success probability is

$$
P_{\rm success}^{\max}=\min\{1,2^{b-n}\}.
$$

The bound is attained by assigning distinct messages to that many input strings. For allowed failure probability $\eta$, put $s=\lceil(1-\eta)2^n\rceil$. Then

$$
b_{\min}=\left\lceil\log_2\max\{1,s\}\right\rceil.
$$

![Copying cost versus allowed whole-string error](plots/06_copy_error_tradeoff.png)

**Finding:** any allowed failure below $1/2$ still requires $n$ transmitted bits in this model. Saving $k$ bits forces failure of at least $1-2^{-k}$. Small operational error does not cause the exact-copying communication requirement to collapse, despite the tensor-norm discontinuity above.

The plot samples failure probabilities in increments of $0.001$ for $n=4,8,16$. All 3,003 optimality checks use exact rational arithmetic. The endpoint $\eta=1$ requires no bits. As an independent small check, the script exhausts every encoder and decoder for $n=2,b=1$ and finds at most two correct input strings out of four.

## 4. Propagation geometry: a scalar budget does not select a circle

Script: [propagation.py](propagation.py). Data: [parameters and finite-distance summaries](data/propagation.json).

In a homogeneous two-dimensional relay model, one round lasts one time unit and each step has length at most five. Waiting is permitted. Compare four axis directions with twelve directions: the four axis steps plus $(\pm3,\pm4)$ and $(\pm4,\pm3)$. Every nonzero step has length five. Enumerate all endpoints after eight rounds, then divide coordinates by eight.

![Exact reachable sets under the same scalar budget](plots/07_reachable_fronts.png)

Dots are genuinely reachable finite-round endpoints. The solid boundary is their convex hull; interior points of that hull need not all be reachable in eight rounds. The dashed circle is the common Euclidean budget ceiling. The convex hull agrees with the convex hull of the allowed steps, as predicted by the manuscript's average-velocity theorem.

![Direction-dependent radial propagation speeds](plots/08_directional_speeds.png)

This polar plot shows **radial boundary speed**, the fastest attainable average velocity parallel to a direction. It differs from the manuscript's maximum projected speed $V(w)$, which is a support function. For axis-only relays,

$$
v_{\rm radial}(\theta)=
\frac{5}{|\cos\theta|+|\sin\theta|}.
$$

It equals five along an axis and $5/\sqrt2$ along a diagonal. The twelve-direction model comes closer to the circle but remains polygonal. **Finding:** identical per-step price and timing ceilings allow different propagation geometries.

### A finite disordered medium

The final calculation uses a $151\times151$ square grid with undirected nearest-neighbor links. Each link has unit length and a traversal time independently sampled uniformly from $[1,3]$, then held fixed. Dijkstra's algorithm computes exact earliest arrival times on this finite weighted graph, up to floating-point arithmetic.

![Earliest arrivals and angular variation on a disordered grid](plots/09_disordered_grid.png)

Left: contours of arrival time from the central site. Right: straight-line distance divided by arrival time at target radii 15, 30, and 60; target coordinates are rounded to grid sites. All speeds obey the unit ceiling because each edge takes at least one time unit.

These are source-to-target average speeds, not optimized macroscopic velocities over all experiments. Paths are restricted to the finite grid. A single random realization does not establish convergence, statistical isotropy, or a preferred-frame-independent limit. Square-grid connectivity itself can preserve angular structure even when the edge-time distribution treats both axes identically.

## 5. A reversible lattice walk with a Maxwell continuum limit

Read [the derivation](../manuscripts/03-computational-light/computational_light.pdf) or [the LaTeX source](../manuscripts/03-computational-light/computational_light.tex). Run [maxwell_walk.py](maxwell_walk.py) to reproduce [the numerical results](data/maxwell_walk.json) and the figure.

Each cubic site has two transverse coordinates for each of its six outgoing links. The local reflection is $C=2WW^T-I$, where the isometry $W$ encodes an ordinary vector $P$ and an axial vector $Q$. A cycle applies $C$ and streams each pair to its neighbor. Orthogonal mixing, transverse links and the stationary vector fields are extra model assumptions. The tensor price bounds the length of the wires.

![Finite point response and dispersion for the reversible walk](plots/10_maxwell_walk.png)

The left panel shows every nonzero transfer block in the central plane after twelve ticks. The circle is the continuum speed in lattice units. The square bounds the exact response in this plane. The right panel shows how the phase speed depends on wavelength and direction.

| Check | Method | Result in lattice units |
|---|---|---|
| Exact support | Propagate all twelve input columns with integer numerators and denominator $2^n$ | 923 sites in 3D at tick twelve. All twelve predicted vertices occur at every even tick through twelve. |
| Full spectrum | Test the characteristic polynomial and squared real parts of eigenvalues at 1,027 momenta | Maximum residual below $2.2\times10^{-14}$ in this run. The largest sampled group speed is $1/2$. |
| Continuum limit | Compare the full evolved encoding at time one with the six-field solution for $k=(1,-2,3)$ | Operator error falls from 0.07853 at 16 steps to 0.00245 at 512 steps. |
| Change of dynamics | Add stationary coordinates and vary the moving weight $q$ at fixed wire length and tick duration | The positive limiting speed changes from 0.5 to 0.3 for $q=0.6$. At $q=0$ all six slow modes are stationary. |
| Boost algebra | Check the metric under four boosts along a non-coordinate axis | The numerical identity tests the conditional formula. The lattice has a preferred frame. |

For the full spectrum, the code also differentiates an eigenphase numerically away from band crossings. Seed 20261213 fixes the sampled momenta and the separate 100-direction long-wavelength test. The manuscript proves the late-time transport statement using the entire dispersion relation. The twelve-tick calculation alone cannot establish it.

The [paper's README](../manuscripts/03-computational-light/README.md) explains how to rebuild the figure and PDF from the repository root.

## What the experiments establish

- All 256 two-bit maps attain the integer-rounded recorded-price communication bound in the stated binary protocol model.
- Exact packet schedules reveal pipeline delays beyond separate latency and capacity bounds.
- Exact price is discontinuous under coefficient perturbations, while small whole-string error leaves the uniform copying cost unchanged in the stated model.
- Equal scalar budgets permit visibly different propagation fronts; disorder alone is not evidence for a circular cone or observer invariance.

- The wave and group speeds in the minimal walk agree at long wavelengths. The fastest exact point response along a face diagonal travels at $1/\sqrt 2$ spacings per tick.

No experiment evaluates an unspecified general multisite $H_p$. Two-site prices use exact ranks. The other experiments use explicit networks or lattice dynamics. Establishing observer independence and identifying the field with vacuum light would require further physical input.

## Decision experiments

### A one-symbol demo

Run `python experiments/read_digit.py 7` from the repository root. This needs only NumPy and [the saved code and transfer matrices](data/signal_code.json). Try `--r 8` for a longer path, `--sigma 0.004` for more noise or `--seed 17` for a different realization. The sender knows the symbol. The receiver reads a single launch at up to four successive even ticks and waits for a log likelihood lead of at least log(900). Under the specified independent Gaussian model the probability of ever accepting a wrong transmitted symbol is at most 1%. The receiver can abstain.

### Reproduce the studies

Run these separately from the original five to keep the PyTorch dependency and dataset download optional.

```powershell
python -m pip install -r experiments/requirements-decisions.txt
python experiments/decision_speed.py
python experiments/progressive.py
python experiments/learned_walk.py
```

The checked results use CPU PyTorch 2.10.0 and scikit-learn 1.6.1. The last script downloads the Keras MNIST archive on first use to `~/scikit_learn_data/mnist.npz`, verifies SHA-256 and trains five seeds. Training and singular vectors can vary with numerical libraries. No MNIST images are stored in the repository.

**6. [Decision speed](decision_speed.py)** propagates all twelve input columns with integer numerators through tick 24 and verifies the Gram identity. For a fixed unit launch and a receiver at (6, 6, 0), the first possible response is at tick 12 and the first reliable binary decision with noise radius 0.001 is at tick 14. [Results](data/decision_speed.json) and [figure](plots/11_decision_speed.png).

**7. [Progressive inference](progressive.py)** learns interval trees from score and threshold pairs. On ten splits of scikit-learn digits the optimized tree uses 1.605 observed bits on average versus 1.845 for binary order. The learned depth cap is eight versus six for binary. Each saved split triple gives the inclusive lower endpoint, upper endpoint and last score of the left child. [Trees and histograms](data/progressive.json) and [figure](plots/12_progressive.png).

**8. [Learned communication](learned_walk.py)** compares four unit-energy encoders on the same Gaussian draws. At (6, 6, 0), tick 14 and noise standard deviation 0.002, mean MNIST accuracy reaches 74.84% with optimized codewords and 74.44% with joint training. The separate sequential test applies only to the first three encoders. Stopped and wrong counts accumulate across ticks within each seed and site. [Results](data/learned_walk.json) and [figure](plots/13_learned_walk.png).

### Rebuild the three PDFs

Run from the repository root after generating the plots. The second pass resolves citations.

```powershell
foreach ($source in Get-ChildItem manuscripts/0[456]*/*.tex) {
    Push-Location $source.DirectoryName
    try {
        foreach ($pass in 1,2) {
            pdflatex -halt-on-error -interaction=nonstopmode $source.Name
            if ($LASTEXITCODE) { throw "PDF build failed for $source" }
        }
    } finally { Pop-Location }
}
```
