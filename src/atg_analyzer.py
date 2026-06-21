from network_monitor import NetworkMonitor
import datetime

class ATGAnalyzer:
    """
    Analyzes ATG 5G link quality
    Gogo ATG 5G targets: 80Mbps down, 20Mbps up, <50ms latency
    """
    ATG_TARGET_DOWNLOAD = 80.0   # Mbps
    ATG_TARGET_UPLOAD   = 20.0   # Mbps
    ATG_TARGET_LATENCY  = 50.0   # ms
    ATG_MAX_LOSS        = 2.0    # %

    def __init__(self, interface="ens33", target="8.8.8.8"):
        self.monitor  = NetworkMonitor(interface, target)
        self.history  = []

    def analyze(self):
        """Run full ATG 5G analysis"""
        print("  [ATG 5G] Measuring latency and packet loss...")
        latency, loss = self.monitor.get_latency_and_loss()

        print("  [ATG 5G] Measuring throughput...")
        throughput = self.monitor.get_throughput()

        stats  = self.monitor.get_interface_stats()
        result = self._evaluate(latency, loss, throughput)

        record = {
            "timestamp"   : self.monitor.get_timestamp(),
            "network"     : "ATG 5G",
            "latency_ms"  : latency,
            "packet_loss" : loss,
            "throughput"  : throughput,
            "status"      : result["status"],
            "score"       : result["score"],
            "issues"      : result["issues"],
            "stats"       : stats
        }
        self.history.append(record)
        return record

    def _evaluate(self, latency, loss, throughput):
        issues = []
        score  = 100.0

        # Check latency
        if latency > self.ATG_TARGET_LATENCY:
            score -= 20
            issues.append(
                f"High latency: {latency}ms (target: {self.ATG_TARGET_LATENCY}ms)")

        # Check packet loss
        if loss > self.ATG_MAX_LOSS:
            score -= 30
            issues.append(
                f"Packet loss: {loss}% (max: {self.ATG_MAX_LOSS}%)")

        # Check throughput vs target
        tp_pct = (throughput / self.ATG_TARGET_DOWNLOAD) * 100
        if tp_pct < 50:
            score -= 30
            issues.append(
                f"Low throughput: {throughput:.1f} Mbps "
                f"({tp_pct:.0f}% of {self.ATG_TARGET_DOWNLOAD} Mbps target)")
        elif tp_pct < 80:
            score -= 10
            issues.append(
                f"Reduced throughput: {throughput:.1f} Mbps")

        # Determine status
        if score >= 80:
            status = "NOMINAL"
        elif score >= 50:
            status = "DEGRADED"
        else:
            status = "CRITICAL"

        return {"score": score, "status": status, "issues": issues}

    def get_history(self):
        return self.history
