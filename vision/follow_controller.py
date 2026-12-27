class FollowController:

    def __init__(self):

        self.x_deadzone = 60
        self.y_deadzone = 50

    def follow(self, frame_size, target_center):

        width, height = frame_size

        frame_x = width // 2
        frame_y = height // 2

        target_x, target_y = target_center

        error_x = target_x - frame_x
        error_y = target_y - frame_y

        yaw = 0
        pitch = 0

        # LEFT / RIGHT
        if error_x > self.x_deadzone:
            yaw = 1

        elif error_x < -self.x_deadzone:
            yaw = -1

        # UP / DOWN
        if error_y > self.y_deadzone:
            pitch = -1

        elif error_y < -self.y_deadzone:
            pitch = 1

        return yaw, pitch

    def print_command(self, yaw, pitch):

        if yaw == 1:
            print("MOVE RIGHT")

        elif yaw == -1:
            print("MOVE LEFT")

        else:
            print("HOLD X")

        if pitch == 1:
            print("MOVE UP")

        elif pitch == -1:
            print("MOVE DOWN")

        else:
            print("HOLD Y")
