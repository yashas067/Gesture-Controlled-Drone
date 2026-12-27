import asyncio
from mavsdk import System

async def main():

    print("Creating System...")

    drone = System()

    print("Connecting...")

    await drone.connect(system_address="udpin://0.0.0.0:14580")

    print("Waiting for connection...")

    async for state in drone.core.connection_state():

        if state.is_connected:
            print("CONNECTED!")
            break

asyncio.run(main())
