import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src'))

from atg_analyzer import ATGAnalyzer

atg = ATGAnalyzer()

def test_evaluate_nominal():
    result = atg._evaluate(20.0, 0.5, 75.0)
    assert result["status"] == "NOMINAL"
    assert result["score"] >= 80

def test_evaluate_degraded_high_latency():
    # High latency + high loss = degraded
    result = atg._evaluate(80.0, 5.0, 75.0)
    assert result["status"] in ["DEGRADED", "CRITICAL"]
    assert len(result["issues"]) > 0

def test_evaluate_degraded_packet_loss():
    result = atg._evaluate(20.0, 10.0, 75.0)
    assert result["status"] in ["DEGRADED", "CRITICAL"]

def test_evaluate_critical_low_throughput():
    result = atg._evaluate(20.0, 0.5, 5.0)
    assert result["status"] in ["DEGRADED", "CRITICAL"]

def test_evaluate_returns_score():
    result = atg._evaluate(20.0, 0.5, 75.0)
    assert "score" in result
    assert 0 <= result["score"] <= 100

def test_evaluate_returns_issues():
    result = atg._evaluate(80.0, 10.0, 5.0)
    assert len(result["issues"]) > 0

def test_history_empty_initially():
    fresh = ATGAnalyzer()
    assert fresh.get_history() == []
