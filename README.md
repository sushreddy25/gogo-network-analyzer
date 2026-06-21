# Gogo Network Performance Analyzer

Python-based network monitoring tool simulating
Gogo Business Aviation multi-orbit connectivity platform.
Monitors ATG 5G and Galileo LEO satellite networks,
auto-switches between them, and generates HTML/CSV reports.

## Features
- Real ATG 5G network monitoring
- Real Galileo LEO satellite monitoring
- Auto network switching logic
- HTML and CSV report generation
- Docker containerized
- Jenkins CI/CD pipeline
- pytest unit tests

## Technologies
- Python 3.11
- psutil (network stats)
- pytest (unit testing)
- Docker (multi-stage build)
- Jenkins Pipeline
- GitHub

## Network Targets
- ATG 5G  : 80 Mbps download, 20 Mbps upload, <50ms latency
- Galileo : 200 Mbps download (FDX), <40ms latency

## Run Locally
pip install -r requirements.txt
python src/main.py --cycles 3 --interface ens33

## Run Tests
pytest tests/ -v

## Docker
docker build -t gogo-analyzer .
docker run --rm gogo-analyzer
