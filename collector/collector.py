"""Air quality collector.

Reads AirQuality variables from an OPC UA server every few seconds
and stores them in PostgreSQL.
"""

import asyncio
import os
from datetime import datetime, timezone

import psycopg
from asyncua import Client

# --- OPC UA settings ---
OPCUA_URL = os.getenv(
    "OPCUA_URL", "opc.tcp://172.23.48.1:53530/OPCUA/SimulationServer"
)
NAMESPACE_URI = "http://www.prosysopc.com/OPCUA/SimulationNodes/"
VARIABLES = ["PM25", "PM10", "CO2", "Temperature", "Humidity"]
INTERVAL_SECONDS = int(os.getenv("INTERVAL_SECONDS", "5"))

# --- Database settings (read from environment, never hardcoded) ---
DB_SETTINGS = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "dbname": os.environ["POSTGRES_DB"],
    "user": os.environ["POSTGRES_USER"],
    "password": os.environ["POSTGRES_PASSWORD"],
}

INSERT_SQL = """
    INSERT INTO readings (time, pm25, pm10, co2, temperature, humidity)
    VALUES (%s, %s, %s, %s, %s, %s)
"""


async def main() -> None:
    async with await psycopg.AsyncConnection.connect(
        **DB_SETTINGS, autocommit=True
    ) as db:
        print("Connected to PostgreSQL")

        async with Client(url=OPCUA_URL) as client:
            ns = await client.get_namespace_index(NAMESPACE_URI)
            nodes = {
                name: client.get_node(f"ns={ns};s=AirQuality.{name}")
                for name in VARIABLES
            }
            print(f"Connected to {OPCUA_URL}")

            while True:
                values = {name: await node.read_value() for name, node in nodes.items()}
                now = datetime.now(timezone.utc)

                await db.execute(
                    INSERT_SQL, (now, *(values[name] for name in VARIABLES))
                )

                line = " | ".join(f"{n}={v:.1f}" for n, v in values.items())
                print(f"[{now:%H:%M:%S}] saved: {line}", flush=True)
                await asyncio.sleep(INTERVAL_SECONDS)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nStopped.")