from vision_manager import VisionManager
from mission.mission_controller import (
    MissionController,
    MissionState
)
from search_controller import SearchController


def main():

    print("\n===================================")
    print("AI SELFIE DRONE STARTED")
    print("===================================\n")

    vision = VisionManager()

    mission = MissionController()

    search = SearchController()

    while True:

        target = vision.update()

        state = mission.update(target)

        # ----------------------------------
        # SEARCH MODE
        # ----------------------------------

        if state == MissionState.SEARCH:

            search.target_lost()

            if search.should_search():

                cmd = search.search()

                print(
                    f"SEARCHING... "
                    f"Yaw={cmd['yaw']}"
                )

        # ----------------------------------
        # FOLLOW MODE
        # ----------------------------------

        elif state == MissionState.FOLLOW:

            search.reset()

            if target is not None:

                print(
                    "FOLLOWING TARGET..."
                )

                # ----------------------------------
        # RETURN HOME
        # ----------------------------------

        elif state == MissionState.RETURN_HOME:

            print("RETURNING HOME...")

        # ----------------------------------
        # LAND
        # ----------------------------------

        elif state == MissionState.LAND:

            print("LANDING...")

    vision.stop()


if __name__ == "__main__":

    try:
        main()

    except KeyboardInterrupt:

        print("\nStopping AI...\n")
