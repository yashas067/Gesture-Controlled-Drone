import asyncio

from mavsdk import System
from mavsdk.offboard import VelocityBodyYawspeed, OffboardError
from mavsdk.action import ActionError


class DroneController:

    def __init__(self):
        # Connect directly to PX4 (no external mavsdk_server.exe required)
        self.drone = System( )

    async def connect(self):

        print("\n==============================")
        print("Connecting to PX4...")
        print("==============================")

        # PX4 SITL MAVLink UDP port
        print("Before connect()")

        await self.drone.connect(
            system_address="udpin://0.0.0.0:14540"
        )

        print("After connect()")

        connected = False

        try:

            async for state in self.drone.core.connection_state():

                if state.is_connected:

                    print("✅ PX4 Connected")

                    connected = True

                    break

        except Exception as e:

            print(e)

            raise

        if not connected:
            raise Exception("PX4 not detected")

        print("Connection Successful\n")

    async def arm(self):

        print("Attempting to arm...")

        try:

            await self.drone.action.arm()

            print("Drone Armed")

        except ActionError as e:

            print("\nARM FAILED")
            print("Result:", e)

            async for health in self.drone.telemetry.health():

                print("--------------------------------")
                print("Global Position :", health.is_global_position_ok)
                print("Home Position   :", health.is_home_position_ok)

                # Some MAVSDK versions expose additional flags; guard them.
                if hasattr(health, "is_gyrometer_calibration_ok"):
                    print("Gyro            :", health.is_gyrometer_calibration_ok)
                if hasattr(health, "is_accelerometer_calibration_ok"):
                    print("Accel           :", health.is_accelerometer_calibration_ok)
                if hasattr(health, "is_magnetometer_calibration_ok"):
                    print("Mag             :", health.is_magnetometer_calibration_ok)

                break

            raise

    async def takeoff(self):

        print("Taking Off...")

        await self.drone.action.takeoff()

        await asyncio.sleep(5)

        print("Takeoff Complete\n")

    async def start_offboard(self):

        print("Sending Initial Setpoints...")

        for _ in range(20):

            await self.drone.offboard.set_velocity_body(
                VelocityBodyYawspeed(
                    0.0,
                    0.0,
                    0.0,
                    0.0,
                )
            )

            await asyncio.sleep(0.05)

        print("Starting Offboard Mode...")

        try:

            await self.drone.offboard.start()

            print("✅ Offboard Started\n")

        except OffboardError as error:

            print("❌ Offboard Failed")
            print(error)

            await self.drone.action.disarm()

            raise

    async def move(
        self,
        forward=0.0,
        right=0.0,
        down=0.0,
        yaw=0.0,
    ):

        await self.drone.offboard.set_velocity_body(
            VelocityBodyYawspeed(
                forward,
                right,
                down,
                yaw,
            )
        )

    async def hover(self):
        await self.move()

    async def land(self):

        print("Landing...")

        try:
            await self.drone.offboard.stop()
        except:
            pass

        await self.drone.action.land()

        await asyncio.sleep(5)

        print("Landed")

    async def disarm(self):

        try:
            await self.drone.action.disarm()
            print("Drone Disarmed")
        except:
            pass
