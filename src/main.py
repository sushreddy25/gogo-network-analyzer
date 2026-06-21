import sys
import os
import time
import argparse

# Add src to path
sys.path.insert(0, os.path.dirname(__file__))

from atg_analyzer      import ATGAnalyzer
from satellite_analyzer import SatelliteAnalyzer
from network_switcher  import NetworkSwitcher
from report_generator  import ReportGenerator

def print_header():
    print("\n================================================")
    print("   Gogo 5G Network Performance Analyzer")
    print("   Multi-orbit Connectivity Monitor")
    print("================================================")

def print_result(result):
    print(f"\n  Network     : {result['network']}")
    print(f"  Latency     : {result['latency_ms']:.1f} ms")
    print(f"  Packet Loss : {result['packet_loss']:.1f}%")
    print(f"  Throughput  : {result['throughput']:.2f} Mbps")
    print(f"  Score       : {result['score']:.0f}/100")
    print(f"  Status      : {result['status']}")
    if result["issues"]:
        for issue in result["issues"]:
            print(f"  [ISSUE] {issue}")
    print("  ------------------------------------------------")

def print_switch(event):
    print(f"\n  Active Network : {event['selected']}")
    print(f"  Reason         : {event['reason']}")
    if event["switched"]:
        print(f"  [SWITCH] {event['previous']} -> {event['selected']}")

def main():
    parser = argparse.ArgumentParser(
        description="Gogo Network Performance Analyzer")
    parser.add_argument("--interface", default="ens33",
                        help="Network interface")
    parser.add_argument("--cycles", type=int, default=3,
                        help="Number of monitoring cycles")
    parser.add_argument("--interval", type=int, default=5,
                        help="Seconds between cycles")
    args = parser.parse_args()

    print_header()
    print(f"\nInterface : {args.interface}")
    print(f"Cycles    : {args.cycles}")
    print(f"Mode      : REAL measurement")
    print("================================================\n")

    # Initialize components
    atg      = ATGAnalyzer(interface=args.interface)
    leo      = SatelliteAnalyzer(interface=args.interface,
                                  target="1.1.1.1")
    switcher = NetworkSwitcher()
    reporter = ReportGenerator(report_dir="reports")

    # Run monitoring cycles
    for cycle in range(1, args.cycles + 1):
        print(f"\n[Cycle {cycle}/{args.cycles}] "
              f"{'-'*30}")

        # Analyze ATG 5G
        print("\n[ATG 5G Analysis]")
        atg_result = atg.analyze()
        print_result(atg_result)

        # Analyze Galileo LEO
        print("\n[Galileo LEO Analysis]")
        leo_result = leo.analyze()
        print_result(leo_result)

        # Network switching decision
        print("\n[Network Selection]")
        switch_event = switcher.evaluate(atg_result, leo_result)
        print_switch(switch_event)

        # Wait between cycles
        if cycle < args.cycles:
            print(f"\n  Waiting {args.interval}s for next cycle...")
            time.sleep(args.interval)

    # Generate reports
    print("\n\n================================================")
    print("   Generating Reports")
    print("================================================")
    html_file = reporter.generate_html(
        atg.get_history(),
        leo.get_history(),
        switcher.get_history()
    )
    csv_file = reporter.generate_csv(
        atg.get_history(),
        leo.get_history()
    )

    # Final summary
    print("\n================================================")
    print("   Final Summary")
    print("================================================")
    print(f"  Cycles completed  : {args.cycles}")
    print(f"  Network switches  : {switcher.get_switch_count()}")
    print(f"  Active network    : {switcher.get_active_network()}")
    print(f"  HTML report       : {html_file}")
    print(f"  CSV report        : {csv_file}")
    print("================================================\n")

if __name__ == "__main__":
    main()
