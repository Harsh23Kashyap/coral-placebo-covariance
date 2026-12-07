import json
import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))

import analysis  # noqa: E402
import coral_da as cd  # noqa: E402
import run_extension as rx  # noqa: E402


def _corr_data(rng, n, d, scale):
    mix = rng.normal(size=(d, d)) * scale
    return rng.normal(size=(n, d)) @ mix


def test_coral_maps_source_covariance_onto_target():
    rng = np.random.default_rng(0)
    xs, xt = _corr_data(rng, 60, 12, 0.5), _corr_data(rng, 90, 12, 1.5)
    a = cd.coral_matrix(xs, cd.sym_power(cd.reg_cov(xt), 0.5))
    assert np.allclose(a.T @ cd.reg_cov(xs) @ a, cd.reg_cov(xt), atol=1e-8)
    assert cd.alignment_residual(xs, a, cd.reg_cov(xt)) < 1e-9
    assert cd.alignment_residual(xs, np.eye(12), cd.reg_cov(xt)) == pytest.approx(1.0)


def test_preprocess_l1_then_population_zscore():
    rng = np.random.default_rng(1)
    raw = rng.integers(0, 9, size=(40, 6)).astype(float) + 1
    x = cd.preprocess(raw)
    l1 = raw / raw.sum(axis=1, keepdims=True)
    assert np.allclose(x, (l1 - l1.mean(0)) / l1.std(0))
    assert np.allclose(x.std(axis=0), 1.0)


def test_sample_source_caps_at_class_size_without_repeats():
    labels = np.array([1] * 5 + [2] * 30 + [3] * 8)
    idx = cd.sample_source(labels, 8, np.random.default_rng(2))
    assert len(set(idx.tolist())) == idx.size
    assert np.bincount(labels[idx]).tolist()[1:] == [5, 8, 8]


def test_trial_rng_is_deterministic_and_cohorts_differ():
    r1, s1 = cd.trial_rng(157900, 3, 4)
    r2, s2 = cd.trial_rng(157900, 3, 4)
    r3, s3 = cd.trial_rng(157001, 3, 4)
    assert s1 == s2 and r1.integers(1 << 30) == r2.integers(1 << 30)
    assert s1 != s3


def test_c_selection_breaks_ties_toward_first_grid_value():
    x = np.array([[0.0], [0.1], [1.0], [1.1]] * 3)
    y = np.array([0, 0, 1, 1] * 3)
    _, c, cv = cd.svm_features(x, y, x, [1.0, 10.0, 100.0], seed=0)
    assert c == 1.0 and cv == 1.0


def test_stratified_ci_and_sample_size():
    ci = analysis.stratified_mean_ci({"a": [1.0, 3.0], "b": [-1.0, 1.0]})
    assert ci["estimate"] == pytest.approx(1.0)
    assert ci["se"] == pytest.approx(np.sqrt(1.0 + 1.0) / 2)
    assert analysis.trials_needed([3.0] * 12) == 12


def test_decision_rules():
    def ci(est, half):
        return {"estimate": est, "ci95": [est - half, est + half]}
    assert analysis.decide(ci(2.0, 0.4), 500) == "target-specific gain"
    assert analysis.decide(ci(0.1, 0.4), 500) == "tie: no target-specific gain"
    assert analysis.decide(ci(-2.0, 0.4), 500) == "placebo better"
    assert analysis.decide(ci(0.8, 0.4), 500) == "inconclusive"
    assert analysis.decide(ci(0.0, 0.9), 500).startswith("inconclusive: CI wider")
    assert analysis.decide(ci(0.0, 0.1), 10).startswith("no contrast")


def test_runner_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit, match="no seal"):
        rx.require_seal(str(tmp_path))


def test_runner_refuses_when_a_sealed_file_changed(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("v1")
    import hashlib
    digest = hashlib.sha256(b"v1").hexdigest()
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": digest}}))
    rx.require_seal(str(tmp_path))
    (tmp_path / "PROTOCOL.md").write_text("v2")
    with pytest.raises(SystemExit, match="changed"):
        rx.require_seal(str(tmp_path))


def test_runner_refuses_to_overwrite_results(tmp_path, monkeypatch):
    monkeypatch.setattr(rx, "require_seal", lambda pkg: None)
    out = tmp_path / "run-1"
    out.mkdir()
    with pytest.raises(FileExistsError):
        rx.run(str(tmp_path), str(out), 1, "unused")


def test_placebo_domains_exclude_source_and_target():
    assert rx.placebo_domains("A", "C") == ["D", "W"]
    assert all(len(rx.placebo_domains(s, t)) == 2 for s, t in cd.SHIFTS)
