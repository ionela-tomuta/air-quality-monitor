"""Air quality collector.

Connects to an OPC UA server (Prosys OPC UA Simulation Server for now),
reads the AirQuality variables every few seconds and prints them.
"""

import asyncio
import os
from datetime import datetime

from asyncua import Client

# OPC UA server address. Override it without touching the code
# by setting the OPCUA_URL environment variable.
OPCUA_URL = os.getenv(
    "OPCUA_URL", "opc.tcp://172.23.48.1:53530/OPCUA/SimulationServer"
)
NAMESPACE_URI = "http://www.prosysopc.com/OPCUA/SimulationNodes/"
VARIABLES = ["PM25", "PM10", "CO2", "Temperature", "Humidity"]
INTERVAL_SECONDS = int(os.getenv("INTERVAL_SECONDS", "5"))


async def main() -> None:
    async with Client(url=OPCUA_URL) as client:
        # Look up the namespace index by its URI instead of hardcoding ns=3,
        # because the index can change between server configurations.
        ns = await client.get_namespace_index(NAMESPACE_URI)
        nodes = {
            name: client.get_node(f"ns={ns};s=AirQuality.{name}")
            for name in VARIABLES
        }
        print(f"Connected to {OPCUA_URL}")

        while True:
            values = {name: await node.read_value() for name, node in nodes.items()}
            now = datetime.now().strftime("%H:%M:%S")
            line = " | ".join(f"{name}={value:.1f}" for name, value in values.items())
            print(f"[{now}] {line}", flush=True)
            await asyncio.sleep(INTERVAL_SECONDS)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nStopped.")
