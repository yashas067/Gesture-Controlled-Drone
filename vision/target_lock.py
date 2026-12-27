import time


class TargetLock:

    def __init__(self):

        self.track_id = None
        self.similarity = 0

        self.locked = False

        self.last_seen = 0

        # Seconds to wait before unlocking
        self.timeout = 2.0

    # ---------------------------------
    # Lock a target
    # ---------------------------------

    def lock(self, track_id, similarity):

        self.track_id = int(track_id)

        self.similarity = similarity

        self.locked = True

        self.last_seen = time.time()

        print("\n==============================")
        print("TARGET LOCKED")
        print("Track ID :", self.track_id)
        print(f"Similarity : {similarity*100:.2f}%")
        print("==============================\n")

    # ---------------------------------
    # Update while tracking
    # ---------------------------------

    def update(self):

        self.last_seen = time.time()

    # ---------------------------------
    # Check if locked
    # ---------------------------------

    def is_locked(self):

        return self.locked

    # ---------------------------------
    # Get current track
    # ---------------------------------

    def get_track(self):

        return self.track_id

    # ---------------------------------
    # Target lost?
    # ---------------------------------

    def target_lost(self):

        if not self.locked:
            return

        elapsed = time.time() - self.last_seen

        if elapsed > self.timeout:

            print("\n==============================")
            print("TARGET LOST")
            print("==============================\n")

            self.locked = False

            self.track_id = None

            self.similarity = 0

    # ---------------------------------

    def reset(self):

        self.locked = False

        self.track_id = None

        self.similarity = 0

        self.last_seen = 0
