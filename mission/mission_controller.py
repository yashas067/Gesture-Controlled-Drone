from enum import Enum


class MissionState(Enum):

    SEARCH = 0
    FOLLOW = 1
    RETURN = 2
    LAND = 3


class MissionController:

    def __init__(self):

        self.state = MissionState.SEARCH

    def update(self, target):

        if self.state == MissionState.SEARCH:

            if target is not None:

                print("\nMISSION -> FOLLOW\n")

                self.state = MissionState.FOLLOW

        elif self.state == MissionState.FOLLOW:

            if target is None:

                print("\nMISSION -> SEARCH\n")

                self.state = MissionState.SEARCH

        return self.state
