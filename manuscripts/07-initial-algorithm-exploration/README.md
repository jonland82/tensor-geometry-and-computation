# One Extra Bit for Ordered Progressive Comparison

J. R. Landers | Candidate for cs.DS | December 13, 2026

[Eight-page paper](potential-submission.pdf) / [LaTeX](potential-submission.tex) / [Source archive](potential-submission.tar.gz)

The paper connects prefix ambiguity to the two-site price of a restricted comparison table. It gives a conversion from arbitrary trees to ordered trees, a factor-two lower example with one extra bit, an entropy bound and an accelerated exact optimizer. Independent review of the proofs and novelty is still needed. The manuscript has not been submitted.

## Build

From this directory run the following commands with pdfLaTeX. The references are inline. The source archive contains exactly the TeX file and its two vector figures.

```powershell
pdflatex -halt-on-error potential-submission.tex
pdflatex -halt-on-error potential-submission.tex
```

## Reproduce

The scripts run independently from this directory. The checked environment used Python 3.13.5, NumPy 2.1.3, scikit-learn 1.6.1 and Matplotlib 3.10.0. The evaluator verifies the SHA-256 checksum of the Keras MNIST archive and downloads it to `~/scikit_learn_data/mnist.npz` if absent. It does not use PyTorch.

```powershell
python -m pip install numpy==2.1.3 scikit-learn==1.6.1 matplotlib==3.10.0
python verify.py
python evaluate.py
python figures.py
```

- [comparison.py](comparison.py) implements the ordered optimizer, tree conversion and exact read lengths. Trees consist of integer leaves and nested pairs. The optimizer expects a nonnegative int64 histogram with M rows and M+1 columns. Counts and weighted costs must fit in signed 64-bit arithmetic. The code uses zero-based scores and half-open intervals.
- [verify.py](verify.py) checks Figure 1, enumerates all labeled trees up to seven leaves modulo sibling swaps, tests trees through 128 leaves and compares the optimized result with exhaustive ordered search through ten scores. See [checks.json](checks.json).
- [evaluate.py](evaluate.py) records the mean and histogram of read lengths for each split in [scores.json](scores.json). The number at index d counts decisions first certified after d bits. Greedy splits favor the midpoint on ties. The exact solver takes the leftmost optimal split. [work.json](work.json) separates candidate counts from machine-dependent runtimes. Full scan counts use feasible range lengths. We also run the full scans through 128 scores.
- [figures.py](figures.py) builds [the boundary example](cuts.pdf) and [the search and deadline curves](performance.pdf) from the stated construction and the recorded results.

A decision means the receiver can reproduce the quantized comparison for every compatible score. No feedback or reduction in total transmitted bits is assumed.
