from network_monitor import NetworkMonitor

class SatelliteAnalyzer:
    """
    Analyzes Galileo LEO satellite link quality
    Gogo Galileo targets: 200Mbps (FDX), 60Mbps (HDX)
    """
    LEO_TARGET_DOWNLOAD = 200.0  # Mbps FDX
    LEO_TARGET_LATENCY  = 40.0   # ms LEO
    LEO_MAX_LOSS        = 1.0    # %

    def __init__(self, interface="ens33", target="1.1.1.1"):
        self.monitor = NetworkMonitor(interface, target)
        self.history = []

    def analyze(self):
        """Run full Galileo LEO analysis"""
        print("  [Galileo LEO] Measuring latency and packet loss...")
        latency, loss = self.monitor.get_latency_and_loss()

        print("  [Galileo LEO] Measuring throughput...")
        throughput = self.monitor.get_throughput()

        stats  = self.monitor.get_interface_stats()
        result = self._evaluate(latency, loss, throughput)

        record = {
            "timestamp"   : self.monitor.get_timestamp(),
            "network"     : "Galileo LEO",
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

        if latency > self.LEO_TARGET_LATENCY:
            score -= 20
            issues.append(
                f"High latency: {latency}ms "
                f"(target: {self.LEO_TARGET_LATENCY}ms)")

        if loss > self.LEO_MAX_LOSS:
            score -= 30
            issues.append(
                f"Packet loss: {loss}% (max: {self.LEO_MAX_LOSS}%)")

        tp_pct = (throughput / self.LEO_TARGET_DOWNLOAD) * 100
        if tp_pct < 30:
            score -= 30
            issues.append(
                f"Low throughput: {throughput:.1f} Mbps "
                f"({tp_pct:.0f}% of {self.LEO_TARGET_DOWNLOAD} Mbps target)")
        elif tp_pct < 60:
            score -= 10
            issues.append(
                f"Reduced throughput: {throughput:.1f} Mbps")

        if score >= 80:
            status = "NOMINAL"
        elif score >= 50:
            status = "DEGRADED"
        else:
            status = "CRITICAL"

        return {"score": score, "status": status, "issues": issues}

    def get_history(self):
        return self.history
