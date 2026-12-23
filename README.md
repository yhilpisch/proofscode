# How Does a Computer Check a Mathematical Proof?

*Building a Small Proof Assistant in Python, from Function Composition to Compound Interest*

Dr. Yves J. Hilpisch · The Python Quants

[Open in Google Colab](https://colab.research.google.com/github/yhilpisch/proofscode/blob/main/proofs.ipynb) · [Read the paper](https://hilpisch.com/proofs.pdf) · [View the executed notebook](proofs.ipynb)

Twelve deposits of one unit earn a small positive rate of interest.
Why does a familiar Python calculation report a balance of zero?
The examples show how a computer checks a proof, what the theorem
actually tells us and where rounding can erase the answer.

## Start in the notebook

Open the notebook in Colab and choose **Runtime → Run all**.
The notebook includes every Python definition. It needs no package
installation, local files or external services to run its calculations.
You can also open it in Jupyter with a Python 3.10 or later kernel.

After running all cells, try these expressions in a new cell.

```python
print(check(proof, goal))          # True
print(check_certificate([17]))     # False
print(check_certificate([1, 1]))   # True
```

The first call checks a proof of function composition. The other two
test proposed multipliers for an induction step. Try explaining why
seventeen fails even though it predicts the correct residual at every
balance reachable from the initial accounts.

## Run locally

Download the repository or extract the companion ZIP attached to the
paper. From the directory containing the Python files, run the following
commands with Python 3.10 or later. Both use only the standard library.

```sh
python demo.py
python tests.py
```

The paper uses separate Python modules. The notebook keeps both checkers
available in one namespace.

| Example | Python modules | Notebook |
| --- | --- | --- |
| Implication | `logic.check(term, target)` | `check(term, target)` |
| Savings recurrence | `annuity.check(coefficients)` | `check_certificate(coefficients)` |

The tests exercise the proof rules, 625 coefficient lists, malformed
inputs, 186 exact balance calculations and a change in deposit timing.
Keep Python assertions enabled when running them.

## Optional Lean examples

With Lean 4.19.0 installed, run `lean Proofs.lean`. The file uses core
Lean and the repository pins the version in `lean-toolchain`. The four
examples cover composition, two successive steps and induction given a
base and a step. They do not verify the Python implementation or the
annuity algebra.
