import subprocess
import psutil
import time
import datetime
import re

class NetworkMonitor:
    def __init__(self, interface="ens33", target="8.8.8.8", ping_count=10):
        self.interface  = interface
        self.target     = target
        self.ping_count = ping_count

    def get_latency_and_loss(self):
        """Run real ping and return latency + packet loss"""
        try:
            cmd = ["ping", "-c", str(self.ping_count),
                   "-W", "1", self.target]
            result = subprocess.run(cmd, capture_output=True, text=True)
            output = result.stdout

            # Parse packet loss
            loss_match = re.search(r'(\d+(?:\.\d+)?)% packet loss', output)
            loss = float(loss_match.group(1)) if loss_match else 100.0

            # Parse avg latency
            rtt_match = re.search(
                r'rtt min/avg/max/mdev = [\d.]+/([\d.]+)/', output)
            latency = float(rtt_match.group(1)) if rtt_match else 999.0

            return latency, loss

        except Exception as e:
            print(f"  [ERROR] Ping failed: {e}")
            return 999.0, 100.0

    def get_throughput(self):
        """Measure real throughput using wget"""
        try:
            cmd = [
                "wget", "-O", "/dev/null",
                "http://speedtest.tele2.net/1MB.zip",
                "--progress=bar:force"
            ]
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=30)
            output = result.stderr

            # Parse speed e.g "384 KB/s"
            speed_match = re.search(
                r'([\d.]+)\s+([KMG]B/s)', output)
            if speed_match:
                value = float(speed_match.group(1))
                unit  = speed_match.group(2)
                if "KB/s" in unit:
                    return (value * 8) / 1000   # Mbps
                elif "MB/s" in unit:
                    return value * 8
                elif "GB/s" in unit:
                    return value * 8000
            return 0.0

        except Exception as e:
            print(f"  [ERROR] Throughput test failed: {e}")
            return 0.0

    def get_interface_stats(self):
        """Read real stats from psutil"""
        try:
            stats = psutil.net_io_counters(pernic=True)
            if self.interface in stats:
                s = stats[self.interface]
                return {
                    "bytes_sent"    : s.bytes_sent,
                    "bytes_recv"    : s.bytes_recv,
                    "packets_sent"  : s.packets_sent,
                    "packets_recv"  : s.packets_recv,
                    "errors_in"     : s.errin,
                    "errors_out"    : s.errout,
                    "drop_in"       : s.dropin,
                    "drop_out"      : s.dropout
                }
        except Exception as e:
            print(f"  [ERROR] Interface stats failed: {e}")
        return {}

    def get_timestamp(self):
        return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
