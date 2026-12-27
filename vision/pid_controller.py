class PIDController:

    def __init__(self):

        self.kp_right = 0.005
        self.kp_forward = 0.020
        self.kp_down = 0.010

    def compute(self, frame_size, target_center, target_width):

        width, height = frame_size

        cx = width // 2
        cy = height // 2

        tx, ty = target_center

        # Horizontal
        error_x = tx - cx

        # Vertical
        error_y = ty - cy

        if abs(error_x) < 40:
            error_x = 0

        if abs(error_y) < 35:
            error_y = 0

        # Distance
        desired_width = width * 0.25
        error_distance = desired_width - target_width

        right = error_x * self.kp_right
        down = error_y * self.kp_down
        forward = error_distance * self.kp_forward

        right = max(min(right, 0.25), -0.25)
        down = max(min(down, 0.20), -0.20)
        forward = max(min(forward, 0.30), -0.30)

        return {
            "forward": forward,
            "right": right,
            "down": down,
            "yaw": 0
        }
