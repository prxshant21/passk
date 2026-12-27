# passk

Turns raw benchmark attempts into pass@k, confidence intervals and a difficulty band. No dependencies.

```bash
pip install git+https://github.com/prxshant21/passk
passk examples/synthetic_runs.csv -k 3
```

```
task                 model         passed   pass@3  95% interval  band
easy-task            model-a        24/24     1.00  0.86-1.00     too easy
medium-task          model-a        12/24     0.89  0.31-0.69     on target
hard-task            model-a         0/24     0.00  0.00-0.14     too hard
too-few-runs         model-a          1/3     1.00  0.06-0.79     unclear
```

The example data is made up to show each band. Input is a CSV with the columns `task`, `model` and `passed`.

## Why not just divide passes by attempts?

- **pass@k from few attempts is biased** if you use `1 - (1 - p)^k` with the observed rate. This uses
  `1 - C(n-c, k) / C(n, k)`, which isn't. The tests compare both against a known true rate.
- **Three attempts say very little.** One pass in three fits a true rate anywhere from 6% to 79%, so
  `passk` says "unclear" instead of guessing. A task gets a band only when its whole 95% interval agrees.

The target range is a 20% to 80% pass rate. Change it with `--low` and `--high`.

## In Python

```python
from passk import attempts_needed, pass_at_k, wilson

pass_at_k(passes=3, attempts=8, k=4)   # 0.929
wilson(3, 8)                           # (0.137, 0.694)
attempts_needed(rate=0.1)              # 29 attempts for a 95% chance of one pass
```

## Tests

```bash
pip install -e . pytest && pytest
```
