import importlib.util
import os
import sys

import numpy as np
import scipy.sparse as sp

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))

import gated_runs  # noqa: E402


def _load_runner():
    spec = importlib.util.spec_from_file_location("run_cohort", os.path.join(PKG, "scripts", "run_cohort.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_row_normalized_rows_sum_to_zero_and_empty_rows_stay_zero():
    A = sp.csr_matrix(np.array([[0, 1, 1], [0, 0, 0], [1, 0, 0]], dtype=float))
    L = gated_runs.row_normalized_laplacian(A).toarray()
    assert np.allclose(L.sum(axis=1), 0.0)
    assert np.allclose(L[1], 0.0)
    assert np.allclose(L[0], [1.0, -0.5, -0.5])


def test_unnormalized_matches_upstream():
    A = sp.csr_matrix(np.array([[0, 1, 1], [1, 0, 0], [1, 1, 0]], dtype=float))
    L = gated_runs.laplacian(A, "unnormalized").toarray()
    assert np.allclose(L, np.diag(A.toarray().sum(axis=1)) - A.toarray())


def test_small_run_is_deterministic_and_reaches_consensus():
    a = gated_runs.run(3, ["E", "F"], ["unnormalized", "row"], [-0.4], n_nodes=300, p_edge=0.1)
    b = gated_runs.run(3, ["E", "F"], ["unnormalized", "row"], [-0.4], n_nodes=300, p_edge=0.1)
    va = [v for c in a["cells"] for v in c["b_star"].values()]
    vb = [v for c in b["cells"] for v in c["b_star"].values()]
    assert np.allclose(va, vb, rtol=0, atol=1e-12)
    assert len(a["cells"]) == 2 * 2 * len(gated_runs.PS_VALUES)
    assert all(c["settled"] for c in a["cells"])


def test_extension_refuses_without_valid_seal(tmp_path, monkeypatch):
    runner = _load_runner()
    monkeypatch.setattr(runner, "PKG", str(tmp_path))
    (tmp_path / "results").mkdir()
    assert any("no seal" in p for p in runner.preflight("extension"))


def test_refuses_to_overwrite_existing_results(tmp_path, monkeypatch):
    runner = _load_runner()
    monkeypatch.setattr(runner, "PKG", str(tmp_path))
    out = tmp_path / "results" / "baseline"
    out.mkdir(parents=True)
    (out / "r0.json").write_text("{}")
    assert any("already has results" in p for p in runner.preflight("baseline"))
