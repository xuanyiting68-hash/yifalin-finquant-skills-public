# -*- coding: utf-8 -*-
"""Tests for the reproducible public-data example.

Runs the example from the committed local CSV (no network), writes to a
tmp_path, and checks the generated metrics.json / report.md. Also guards the
B3/B4 boundaries: the metrics must NOT contain return / P&L / crossover-signal
fields.
"""
import importlib.util
import json
import os
import re

_HERE = os.path.dirname(__file__)
_RUN_PY = os.path.join(_HERE, "..", "examples", "public-data-yield-trend", "run.py")
_DATA = os.path.join(_HERE, "..", "examples", "public-data-yield-trend",
                     "data", "daily_treasury_yield_curve_2024Q1_sample.csv")


def _load_run_module():
    spec = importlib.util.spec_from_file_location("public_data_run",
                                                  os.path.abspath(_RUN_PY))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _run(tmp_path):
    mod = _load_run_module()
    out = str(tmp_path / "out")
    mod.main(["--data", os.path.abspath(_DATA), "--out", out])
    metrics = json.load(open(os.path.join(out, "metrics.json")))
    report = open(os.path.join(out, "report.md")).read()
    return metrics, report, out


def test_outputs_generated(tmp_path):
    metrics, report, out = _run(tmp_path)
    assert os.path.exists(os.path.join(out, "metrics.json"))
    assert os.path.exists(os.path.join(out, "report.md"))
    assert isinstance(metrics, dict)


def test_report_has_disclaimers(tmp_path):
    _, report, _ = _run(tmp_path)
    assert re.search(r"Research/education only", report)
    assert re.search(r"Not investment advice", report)
    assert re.search(r"not a trading strategy", report)


def test_metrics_provenance_fields(tmp_path):
    metrics, _, _ = _run(tmp_path)
    for key in ("data_sha256", "original_data_sha256", "sample_start",
                "sample_end", "window", "original_publisher"):
        assert key in metrics, f"missing metrics field: {key}"
    assert metrics["row_count"] > 0
    assert metrics["original_publisher"] == "U.S. Department of the Treasury"
    # 64-hex sha256 strings
    assert re.fullmatch(r"[0-9a-f]{64}", metrics["data_sha256"])
    assert re.fullmatch(r"[0-9a-f]{64}", metrics["original_data_sha256"])


def test_metrics_has_no_return_or_signal_fields(tmp_path):
    """Guard B3/B4: no return / P&L / crossover-signal fields anywhere."""
    metrics, _, _ = _run(tmp_path)
    forbidden = ("return", "pnl", "expected_return", "fast_sma", "slow_sma")
    for k in metrics.keys():
        low = k.lower()
        for bad in forbidden:
            assert bad not in low, f"forbidden field pattern '{bad}' in metrics key '{k}'"


def test_runs_without_network(tmp_path):
    """The example must complete with no network mocking — proves it is offline.

    We break DNS/socket by disabling socket.socket for the duration of the run;
    if run.py tried any network I/O the test would error.
    """
    import socket
    orig = socket.socket
    socket.socket = None  # any socket construction now raises
    try:
        metrics, report, _ = _run(tmp_path)
    finally:
        socket.socket = orig
    assert metrics["row_count"] > 0
    assert "Not investment advice" in report
