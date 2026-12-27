from enum import Enum


class DroneState(Enum):

    IDLE = 0

    TAKEOFF = 1

    HOVER = 2

    FORWARD = 3

    BACKWARD = 4

    LEFT = 5

    RIGHT = 6

    FOLLOW = 7

    LAND = 8


class MissionManager:

    def __init__(self):

        self.state = DroneState.IDLE

    def update(self, gesture):

        if gesture == "TAKEOFF":

            self.state = DroneState.TAKEOFF

        elif gesture == "HOVER":

            self.state = DroneState.HOVER

        elif gesture == "FORWARD":

            self.state = DroneState.FORWARD

        elif gesture == "BACKWARD":

            self.state = DroneState.BACKWARD

        elif gesture == "LEFT":

            self.state = DroneState.LEFT

        elif gesture == "RIGHT":

            self.state = DroneState.RIGHT

        elif gesture == "FOLLOW":

            self.state = DroneState.FOLLOW

        elif gesture == "LAND":

            self.state = DroneState.LAND

        return self.state
