import asyncio

from mission.ai_mission import AIMission


async def main():

    print("\n===================================")
    print(" AI SELFIE DRONE ")
    print("===================================\n")

    mission = AIMission()

    try:

        await mission.initialize()

        await mission.run()

    except Exception as e:

        import traceback

        traceback.print_exc()

        print(e)

    finally:

        try:
            await mission.drone.hover()
        except:
            pass

        try:
            await mission.drone.land()
        except:
            pass

        try:
            await mission.drone.disarm()
        except:
            pass

        mission.vision.stop()

        print("\nMission Finished")


if __name__ == "__main__":

    asyncio.run(main())
