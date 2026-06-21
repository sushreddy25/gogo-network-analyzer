import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src'))

from network_monitor import NetworkMonitor

monitor = NetworkMonitor()

def test_get_timestamp():
    ts = monitor.get_timestamp()
    assert ts is not None
    assert len(ts) > 0

def test_get_interface_stats():
    stats = monitor.get_interface_stats()
    assert isinstance(stats, dict)

def test_interface_exists():
    stats = monitor.get_interface_stats()
    # lo always exists on Linux
    monitor_lo = NetworkMonitor(interface="lo")
    stats_lo = monitor_lo.get_interface_stats()
    assert "bytes_sent" in stats_lo

def test_invalid_interface():
    m = NetworkMonitor(interface="fake999")
    stats = m.get_interface_stats()
    assert stats == {}

def test_latency_and_loss_returns_tuple():
    latency, loss = monitor.get_latency_and_loss()
    assert isinstance(latency, float)
    assert isinstance(loss, float)

def test_latency_positive():
    latency, loss = monitor.get_latency_and_loss()
    assert latency > 0

def test_loss_in_range():
    latency, loss = monitor.get_latency_and_loss()
    assert 0.0 <= loss <= 100.0
