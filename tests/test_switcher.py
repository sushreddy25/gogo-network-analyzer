import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src'))

from network_switcher import NetworkSwitcher

def make_result(score, network="ATG 5G"):
    return {
        "network"     : network,
        "score"       : score,
        "status"      : "NOMINAL" if score >= 80 else "DEGRADED",
        "latency_ms"  : 20.0,
        "packet_loss" : 0.0,
        "throughput"  : 10.0,
        "issues"      : [],
        "timestamp"   : "2026-06-19 10:00:00"
    }

def test_atg_preferred_when_good():
    sw = NetworkSwitcher()
    atg = make_result(90)
    leo = make_result(85, "Galileo LEO")
    event = sw.evaluate(atg, leo)
    assert event["selected"] == "ATG 5G"

def test_switch_to_leo_when_atg_degraded():
    sw = NetworkSwitcher()
    atg = make_result(50)
    leo = make_result(85, "Galileo LEO")
    event = sw.evaluate(atg, leo)
    assert event["selected"] == "Galileo LEO"

def test_switch_count_increments():
    sw = NetworkSwitcher()
    atg_good = make_result(90)
    atg_bad  = make_result(50)
    leo_good = make_result(85, "Galileo LEO")

    sw.evaluate(atg_good, leo_good)  # stays ATG
    sw.evaluate(atg_bad,  leo_good)  # switches to LEO
    assert sw.get_switch_count() == 1

def test_no_switch_when_atg_stays_good():
    sw = NetworkSwitcher()
    atg = make_result(90)
    leo = make_result(85, "Galileo LEO")
    sw.evaluate(atg, leo)
    sw.evaluate(atg, leo)
    assert sw.get_switch_count() == 0

def test_history_recorded():
    sw = NetworkSwitcher()
    atg = make_result(90)
    leo = make_result(85, "Galileo LEO")
    sw.evaluate(atg, leo)
    assert len(sw.get_history()) == 1

def test_active_network_default():
    sw = NetworkSwitcher()
    assert sw.get_active_network() == "ATG 5G"

def test_both_degraded_uses_better():
    sw = NetworkSwitcher()
    atg = make_result(55)
    leo = make_result(40, "Galileo LEO")
    event = sw.evaluate(atg, leo)
    assert event["selected"] == "ATG 5G"
