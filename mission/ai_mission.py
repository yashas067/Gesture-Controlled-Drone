import asyncio

from vision.vision_manager import VisionManager
from mission.mission_controller import (
    MissionController,
    MissionState
)

from src.drone_controller import DroneController

from vision.pid_controller import PIDController


class AIMission:

    def __init__(self):

        self.vision = VisionManager()

        self.drone = DroneController()

        self.pid = PIDController()

        self.mission = MissionController()

    async def initialize(self):

        print("STEP 1")
        await self.drone.connect()

        print("STEP 2")
        await asyncio.sleep(2)

        print("STEP 3")
        await self.drone.arm()

        print("STEP 4")
        await asyncio.sleep(2)

        print("STEP 5")
        await self.drone.takeoff()

        print("Waiting to stabilize...")
        await asyncio.sleep(6)

        print("STEP 6")
        await self.drone.start_offboard()

        print("INITIALIZED")

    async def run(self):

        while True:

            target = self.vision.update()

            state = self.mission.update(target)

            if state == MissionState.SEARCH:

                await self.search()

            elif state == MissionState.FOLLOW:

                await self.follow(target)
    async def search(self):

        print("Searching...")

        await self.drone.move(

            forward=0,

            right=0,

            down=0,

            yaw=20

        )

    async def follow(self, target):

        if target is None:

            await self.drone.hover()

            return

        control = self.pid.compute(

            target["frame_size"],

            target["center"],

            target["width"]

        )

        await self.drone.move(

            forward=control["forward"],

            right=control["right"],

            down=control["down"],

            yaw=control["yaw"]

        )
