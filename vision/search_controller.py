class SearchController:

    def __init__(self):

        self.direction = 1

        self.search_speed = 20

        self.frames_without_target = 0

        self.max_frames = 30

    # ------------------------------------

    def reset(self):

        self.frames_without_target = 0

    # ------------------------------------

    def target_lost(self):

        self.frames_without_target += 1

    # ------------------------------------

    def should_search(self):

        return self.frames_without_target >= self.max_frames

    # ------------------------------------

    def search(self):

        return {

            "yaw": self.direction * self.search_speed,

            "pitch": 0,

            "forward": 0,

            "roll": 0

        }

    # ------------------------------------

    def reverse(self):

        self.direction *= -1
