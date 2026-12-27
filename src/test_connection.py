import asyncio
from mavsdk import System

async def main():

    print("Creating System...")
    drone = System(
        mavsdk_server_address="localhost",
        port=50051
    )

    print("Connecting...")
    await drone.connect()

    print("Waiting for vehicle...")

    async for state in drone.core.connection_state():
        print(state)

        if state.is_connected:
            print("SUCCESS!")
            break

asyncio.run(main())
