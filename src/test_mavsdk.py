import asyncio
from pathlib import Path

from mavsdk import System
from mavsdk.offboard import VelocityBodyYawspeed, OffboardError

COMMAND_FILE = Path(__file__).with_name("gesture_command.txt")


def read_command():
    if COMMAND_FILE.exists():
        return COMMAND_FILE.read_text().strip()
    return "NONE"


async def wait_until_airborne(drone):
    async for position in drone.telemetry.position():
        print(f"Altitude : {position.relative_altitude_m:.2f} m")

        if position.relative_altitude_m >= 2.0:
            print("Reached Takeoff Altitude")
            break


async def main():

    drone = System()

    print("Connecting to PX4...")
    await drone.connect(system_address="udpin://0.0.0.0:14540")

    print("Waiting for connection...")

    async for state in drone.core.connection_state():
        if state.is_connected:
            print("Connected to PX4!")
            break

    in_air = False
    offboard_started = False
    last_command = ""

    while True:

        command = read_command()

        # ==============================
        # TAKEOFF
        # ==============================

        if command == "TAKEOFF" and not in_air and last_command != "TAKEOFF":

            print("Arming...")
            await drone.action.arm()

            await asyncio.sleep(1)

            print("Taking Off...")
            await drone.action.takeoff()

            print("Waiting to reach altitude...")
            await wait_until_airborne(drone)

            print("Preparing Offboard...")

            for _ in range(10):
                await drone.offboard.set_velocity_body(
                    VelocityBodyYawspeed(0.0, 0.0, 0.0, 0.0)
                )
                await asyncio.sleep(0.05)

            try:
                await drone.offboard.start()
                print("Offboard Started")
                offboard_started = True
                in_air = True

            except OffboardError as e:
                print(e)

            last_command = "TAKEOFF"

        # ==============================
        # LAND
        # ==============================

        elif command == "LAND" and in_air and last_command != "LAND":

            print("Landing...")

            try:
                if offboard_started:
                    await drone.offboard.stop()
            except:
                pass

            await drone.action.land()

            in_air = False
            offboard_started = False
            last_command = "LAND"

        # ==============================
        # MOVEMENT
        # ==============================

        if in_air:

            if command == "FORWARD":

                await drone.offboard.set_velocity_body(
                    VelocityBodyYawspeed(
                        1.0,
                        0.0,
                        0.0,
                        0.0
                    )
                )

            elif command == "BACKWARD":

                await drone.offboard.set_velocity_body(
                    VelocityBodyYawspeed(
                        -1.0,
                        0.0,
                        0.0,
                        0.0
                    )
                )

            elif command == "RIGHT":

                await drone.offboard.set_velocity_body(
                    VelocityBodyYawspeed(
                        0.0,
                        1.0,
                        0.0,
                        0.0
                    )
                )

            elif command == "LEFT":

                await drone.offboard.set_velocity_body(
                    VelocityBodyYawspeed(
                        0.0,
                        -1.0,
                        0.0,
                        0.0
                    )
                )

            else:

                # Hover

                await drone.offboard.set_velocity_body(
                    VelocityBodyYawspeed(
                        0.0,
                        0.0,
                        0.0,
                        0.0
                    )
                )

        await asyncio.sleep(0.1)


if __name__ == "__main__":
    asyncio.run(main())
