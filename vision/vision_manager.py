from vision.face_tracker import FaceTracker

class VisionManager:

    def __init__(self):

        self.tracker = FaceTracker()

    def update(self):

        return self.tracker.update()

    def stop(self):

        self.tracker.stop()
