import json
import os
import sys

import numpy as np
import pytest

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
sys.path.insert(0, SRC)
import analyze  # noqa: E402
import cpstress  # noqa: E402
import run_cohort  # noqa: E402


def test_split_sizes_disjoint():
    tr, se, ho = cpstress.split(442, 7)
    assert (len(tr), len(se), len(ho)) == (221, 110, 111)
    assert len(set(tr) | set(se) | set(ho)) == 442


def test_qcorr_infinite_when_too_few_scores():
    assert cpstress.qcorr(np.arange(5.0), 0.05) == np.inf
    assert np.isfinite(cpstress.qcorr(np.arange(100.0), 0.05))


@pytest.mark.parametrize("method", ["split_cp", "cp_mda_nested"])
def test_pipelines_return_finite_intervals_with_missing_values(method):
    X, y = cpstress.load_data()
    tr, se, _ = cpstress.split(len(y), 0)
    Xtr = X.iloc[tr].reset_index(drop=True)
    Xtr.iloc[:40, 2] = np.nan
    out = cpstress.PIPELINES[method](0.2)(Xtr, y.iloc[tr].reset_index(drop=True), X.iloc[se].reset_index(drop=True))
    assert out.shape == (110, 2)
    assert np.all(np.isfinite(out))
    # linear CQR quantiles can cross on a few rows, as in the reference code; such rows count as misses
    assert np.mean(out[:, 0] <= out[:, 1]) >= 0.95


def test_coverage_counts_endpoints():
    pred = np.array([[0.0, 1.0], [0.0, 1.0], [2.0, 3.0]])
    assert cpstress.coverage(None, [1.0, 0.0, 1.0], pred) == pytest.approx(2 / 3)


def test_flag_auc_none_without_missing():
    X, _ = cpstress.load_data()
    assert cpstress.missingness_flag_auc(X.iloc[:200], 0) is None


def test_trial_log_restores_objective():
    orig = cpstress.savage.objective
    with cpstress.TrialLog():
        assert cpstress.savage.objective is not orig
    assert cpstress.savage.objective is orig


def test_classify_outcomes():
    assert analyze.classify((0.0, -0.5, 0.5), (3, 2, 4), (0, -1, 1)).startswith("A")
    assert analyze.classify((2, 1, 3), (3, 2, 4), (2, 1, 3)).startswith("B")
    assert analyze.classify((2, 1, 3), (1, -1, 2), (0, -1, 1)).startswith("C")
    assert analyze.classify((0.5, -2, 3), (1, 0, 2), (0, -1, 1)).startswith("inconclusive")


def test_analyze_refuses_overwrite(tmp_path):
    out = tmp_path / "s.json"
    out.write_text("{}")
    sys.argv = ["analyze.py", str(tmp_path), str(out)]
    with pytest.raises(SystemExit):
        analyze.main()


def test_run_cohort_refuses_existing_dir(tmp_path):
    sys.argv = ["run_cohort.py", "dev", str(tmp_path)]
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        run_cohort.main()


def test_eval_refuses_without_seal(tmp_path, monkeypatch):
    monkeypatch.setattr(run_cohort, "PKG", str(tmp_path))
    sys.argv = ["run_cohort.py", "eval", str(tmp_path / "run")]
    with pytest.raises(SystemExit, match="no protocol seal"):
        run_cohort.main()
    assert not (tmp_path / "run").exists()


def test_eval_refuses_broken_seal(tmp_path, monkeypatch):
    (tmp_path / "results").mkdir()
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {}}))
    monkeypatch.setattr(run_cohort, "PKG", str(tmp_path))
    monkeypatch.setattr(run_cohort.integrity, "check_seal", lambda pkg: ["changed: src/cpstress.py"])
    sys.argv = ["run_cohort.py", "eval", str(tmp_path / "run")]
    with pytest.raises(SystemExit, match="seal broken"):
        run_cohort.main()
    assert not (tmp_path / "run").exists()


def test_cohorts_disjoint():
    assert not set(run_cohort.COHORTS["dev"]) & set(run_cohort.COHORTS["eval"])
    assert len(run_cohort.cells("eval")) == 400
