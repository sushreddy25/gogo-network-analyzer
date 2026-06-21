import os
import datetime
import json
import csv

class ReportGenerator:
    """
    Generates HTML and CSV reports
    from network monitoring data
    """

    def __init__(self, report_dir="reports"):
        self.report_dir = report_dir
        os.makedirs(report_dir, exist_ok=True)

    def generate_html(self, atg_history,
                      leo_history, switch_history):
        """Generate full HTML report"""
        timestamp = datetime.datetime.now().strftime(
            "%Y%m%d_%H%M%S")
        filename  = f"{self.report_dir}/report_{timestamp}.html"

        # Summary stats
        atg_avg_tp  = self._avg([r["throughput"]
                                 for r in atg_history])
        leo_avg_tp  = self._avg([r["throughput"]
                                 for r in leo_history])
        atg_avg_lat = self._avg([r["latency_ms"]
                                 for r in atg_history])
        leo_avg_lat = self._avg([r["latency_ms"]
                                 for r in leo_history])
        switches    = len([s for s in switch_history
                          if s["switched"]])

        html = f"""<!DOCTYPE html>
<html>
<head>
<title>Gogo Network Performance Report</title>
<style>
  body {{ font-family: Arial, sans-serif;
          background: #0f1117; color: #e0e0e0;
          padding: 20px; }}
  h1   {{ color: #00d4ff; text-align: center; }}
  h2   {{ color: #00d4ff; border-bottom: 1px solid #333;
          padding-bottom: 8px; }}
  .grid {{ display: grid;
           grid-template-columns: 1fr 1fr;
           gap: 20px; margin: 20px 0; }}
  .card {{ background: #1a1d27;
           border-radius: 10px; padding: 20px;
           border: 1px solid #2a2d3a; }}
  .metric {{ display: flex;
             justify-content: space-between;
             padding: 6px 0;
             border-bottom: 1px solid #2a2d3a; }}
  .val  {{ font-weight: bold; color: #00d4ff; }}
  .ok   {{ color: #00ff88; font-weight: bold; }}
  .warn {{ color: #ff8800; font-weight: bold; }}
  .bad  {{ color: #ff4444; font-weight: bold; }}
  table {{ width: 100%; border-collapse: collapse;
           margin: 10px 0; }}
  th    {{ background: #2a2d3a; padding: 8px;
           text-align: left; color: #00d4ff; }}
  td    {{ padding: 8px; border-bottom: 1px solid #2a2d3a; }}
  tr:hover {{ background: #1a1d27; }}
</style>
</head>
<body>
<h1>Gogo Network Performance Report</h1>
<p style="text-align:center; color:#888;">
  Generated: {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
</p>

<h2>Summary</h2>
<div class="grid">
  <div class="card">
    <h3 style="color:#00ff88">ATG 5G Network</h3>
    <div class="metric">
      <span>Avg Throughput</span>
      <span class="val">{atg_avg_tp:.2f} Mbps</span>
    </div>
    <div class="metric">
      <span>Avg Latency</span>
      <span class="val">{atg_avg_lat:.1f} ms</span>
    </div>
    <div class="metric">
      <span>Target Download</span>
      <span class="val">80 Mbps</span>
    </div>
    <div class="metric">
      <span>Cycles Measured</span>
      <span class="val">{len(atg_history)}</span>
    </div>
  </div>
  <div class="card">
    <h3 style="color:#aa44ff">Galileo LEO Satellite</h3>
    <div class="metric">
      <span>Avg Throughput</span>
      <span class="val">{leo_avg_tp:.2f} Mbps</span>
    </div>
    <div class="metric">
      <span>Avg Latency</span>
      <span class="val">{leo_avg_lat:.1f} ms</span>
    </div>
    <div class="metric">
      <span>Target Download</span>
      <span class="val">200 Mbps</span>
    </div>
    <div class="metric">
      <span>Network Switches</span>
      <span class="val">{switches}</span>
    </div>
  </div>
</div>

<h2>ATG 5G Measurements</h2>
<table>
  <tr>
    <th>Timestamp</th>
    <th>Latency (ms)</th>
    <th>Packet Loss %</th>
    <th>Throughput (Mbps)</th>
    <th>Score</th>
    <th>Status</th>
  </tr>
"""
        for r in atg_history:
            status_class = ("ok" if r["status"] == "NOMINAL"
                           else "warn" if r["status"] == "DEGRADED"
                           else "bad")
            html += f"""  <tr>
    <td>{r["timestamp"]}</td>
    <td>{r["latency_ms"]:.1f}</td>
    <td>{r["packet_loss"]:.1f}</td>
    <td>{r["throughput"]:.2f}</td>
    <td>{r["score"]:.0f}</td>
    <td class="{status_class}">{r["status"]}</td>
  </tr>
"""

        html += """</table>

<h2>Galileo LEO Measurements</h2>
<table>
  <tr>
    <th>Timestamp</th>
    <th>Latency (ms)</th>
    <th>Packet Loss %</th>
    <th>Throughput (Mbps)</th>
    <th>Score</th>
    <th>Status</th>
  </tr>
"""
        for r in leo_history:
            status_class = ("ok" if r["status"] == "NOMINAL"
                           else "warn" if r["status"] == "DEGRADED"
                           else "bad")
            html += f"""  <tr>
    <td>{r["timestamp"]}</td>
    <td>{r["latency_ms"]:.1f}</td>
    <td>{r["packet_loss"]:.1f}</td>
    <td>{r["throughput"]:.2f}</td>
    <td>{r["score"]:.0f}</td>
    <td class="{status_class}">{r["status"]}</td>
  </tr>
"""

        html += """</table>

<h2>Network Switch Events</h2>
<table>
  <tr>
    <th>Timestamp</th>
    <th>Previous</th>
    <th>Selected</th>
    <th>ATG Score</th>
    <th>LEO Score</th>
    <th>Switched</th>
    <th>Reason</th>
  </tr>
"""
        for s in switch_history:
            switched_class = "warn" if s["switched"] else "ok"
            html += f"""  <tr>
    <td>{s["timestamp"]}</td>
    <td>{s["previous"]}</td>
    <td>{s["selected"]}</td>
    <td>{s["atg_score"]:.0f}</td>
    <td>{s["leo_score"]:.0f}</td>
    <td class="{switched_class}">
      {"YES" if s["switched"] else "NO"}</td>
    <td>{s["reason"]}</td>
  </tr>
"""

        html += """</table>
</body>
</html>"""

        with open(filename, "w") as f:
            f.write(html)

        print(f"  [Report] HTML saved: {filename}")
        return filename

    def generate_csv(self, atg_history, leo_history):
        """Generate CSV report"""
        timestamp = datetime.datetime.now().strftime(
            "%Y%m%d_%H%M%S")
        filename  = f"{self.report_dir}/report_{timestamp}.csv"

        with open(filename, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                "timestamp", "network", "latency_ms",
                "packet_loss", "throughput", "score", "status"
            ])
            for r in atg_history + leo_history:
                writer.writerow([
                    r["timestamp"], r["network"],
                    r["latency_ms"], r["packet_loss"],
                    r["throughput"], r["score"], r["status"]
                ])

        print(f"  [Report] CSV saved: {filename}")
        return filename

    def _avg(self, values):
        return sum(values) / len(values) if values else 0.0
