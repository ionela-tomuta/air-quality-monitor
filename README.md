# Air Quality Monitor

An end-to-end air quality monitoring system, built as a DevOps learning project.
Sensor data (PM2.5, PM10, CO2, temperature, humidity) is read over **OPC UA**,
stored in a database and visualised live in Grafana, with CI/CD, monitoring,
security hardening and cloud deployment added step by step.

The long-term goal is to plug in real sensors (ESP32) next to a DIY air purifier
and watch its effect on the room in real time.

## Architecture

```
Prosys OPC UA Simulation Server  (Windows)
        |  opc.tcp://...:53530
        v
Python collector (asyncua)  -->  PostgreSQL  -->  Grafana
```

## Roadmap

- [x] **Stage 0** – Simulated sensors in Prosys OPC UA Simulation Server (`AirQuality` object)
- [x] **Stage 1** – Python collector reading OPC UA values
- [ ] **Stage 2** – PostgreSQL + Docker Compose, collector containerised
- [ ] **Stage 3** – Grafana dashboards and alerts (PM2.5 > 15 µg/m³, CO2 > 1000 ppm)
- [ ] **Stage 4** – CI/CD with GitHub Actions (tests, image build, Trivy scan)
- [ ] **Stage 5** – Observability: collector metrics with Prometheus
- [ ] **Stage 6** – Security: encrypted OPC UA (Basic256Sha256 + certificates), non-root containers
- [ ] **Stage 7** – Cloud deployment on AWS with Terraform
- [ ] **Stage 8** – Real hardware: ESP32 + sensors over MQTT, automatic purifier fan control

## OPC UA data model

Object `AirQuality` in namespace `http://www.prosysopc.com/OPCUA/SimulationNodes/`:

| Variable | NodeId (string) | Unit | Simulation |
|---|---|---|---|
| PM25 | `AirQuality.PM25` | µg/m³ | Random 5–80 |
| PM10 | `AirQuality.PM10` | µg/m³ | Random 10–120 |
| CO2 | `AirQuality.CO2` | ppm | Sinusoid 450–1500, period 600 s |
| Temperature | `AirQuality.Temperature` | °C | Sinusoid 19–25, period 900 s |
| Humidity | `AirQuality.Humidity` | % | Random 35–65 |

## Running the collector (WSL / Linux)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r collector/requirements.txt

# Windows host IP as seen from WSL
export OPCUA_URL="opc.tcp://$(ip route show default | awk '{print $3}'):53530/OPCUA/SimulationServer"
python collector/collector.py
```
