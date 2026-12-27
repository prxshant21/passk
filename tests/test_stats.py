import random
from itertools import combinations

import pytest

from passk import attempts_needed, band, pass_at_k, summarize, wilson
from passk.cli import main


@pytest.mark.parametrize("passes,attempts,k", [(0, 5, 2), (1, 5, 3), (3, 8, 4), (5, 5, 1), (4, 6, 5)])
def test_pass_at_k_matches_brute_force(passes, attempts, k):
    draws = list(combinations([1] * passes + [0] * (attempts - passes), k))
    assert pass_at_k(passes, attempts, k) == pytest.approx(sum(map(any, draws)) / len(draws))


def test_pass_at_k_is_unbiased():
    rng, p, n, k = random.Random(1), 0.3, 8, 3
    runs = [sum(rng.random() < p for _ in range(n)) for _ in range(20_000)]
    truth = 1 - (1 - p) ** k
    estimate = sum(pass_at_k(c, n, k) for c in runs) / len(runs)
    plug_in = sum(1 - (1 - c / n) ** k for c in runs) / len(runs)
    assert abs(estimate - truth) < 0.005 < abs(plug_in - truth)


def test_wilson_known_value():
    # 8 of 10 at 95%: the standard worked example
    assert wilson(8, 10) == pytest.approx((0.4902, 0.9433), abs=1e-3)


def test_wilson_at_the_edges():
    assert wilson(0, 10)[0] == 0 and wilson(0, 10)[1] > 0.2
    assert wilson(10, 10)[1] == pytest.approx(1) and wilson(10, 10)[0] < 0.8


def test_attempts_needed():
    assert attempts_needed(0.5) == 5 and attempts_needed(0.1) == 29 and attempts_needed(1) == 1


@pytest.mark.parametrize("passes,attempts,want", [
    (0, 50, "too hard"), (50, 50, "too easy"), (25, 50, "on target"), (0, 5, "unclear"), (2, 5, "unclear")])
def test_band(passes, attempts, want):
    assert band(passes, attempts) == want


@pytest.mark.parametrize("call", [lambda: pass_at_k(3, 2, 1), lambda: pass_at_k(1, 5, 6), lambda: pass_at_k(1, 5, 0),
                                  lambda: wilson(0, 0), lambda: attempts_needed(0), lambda: attempts_needed(0.5, 1)])
def test_invalid_input(call):
    with pytest.raises(ValueError):
        call()


def test_summarize_groups_by_task_and_model():
    rows = [("a", "m1", True), ("a", "m2", False), ("a", "m1", False)]
    assert [(s.task, s.model, s.passes, s.attempts) for s in summarize(rows)] == [("a", "m1", 1, 2), ("a", "m2", 0, 1)]


def test_cli(tmp_path, capsys):
    path = tmp_path / "runs.csv"
    path.write_text("task,model,passed\na,m,1\na,m,fail\n")
    assert main([str(path), "-k", "2"]) == 0
    assert "1/2" in capsys.readouterr().out


def test_cli_reports_the_bad_line(tmp_path):
    path = tmp_path / "runs.csv"
    path.write_text("task,model,passed\na,m,1\na,m,maybe\n")
    with pytest.raises(SystemExit, match=":3:"):
        main([str(path)])
