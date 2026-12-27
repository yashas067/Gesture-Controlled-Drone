class GestureClassifier:

    def __init__(self):
        pass

    def classify(self, lm):

        if lm is None:
            return "NONE"

        # -------------------------
        # Finger States
        # -------------------------

        thumb = lm[4].x < lm[3].x

        index = lm[8].y < lm[6].y

        middle = lm[12].y < lm[10].y

        ring = lm[16].y < lm[14].y

        pinky = lm[20].y < lm[18].y

        # -------------------------
        # Drone Gestures
        # -------------------------

        # ✊ Fist
        if not thumb and not index and not middle and not ring and not pinky:
            return "LAND"

        # 👍 Thumb
        if thumb and not index and not middle and not ring and not pinky:
            return "UP"

        # ☝ Index
        if index and not middle and not ring and not pinky:
            return "FORWARD"

        # ✌ Victory
        if index and middle and not ring and not pinky:
            return "BACKWARD"

        # Three Fingers
        if index and middle and ring and not pinky:
            return "LEFT"

        # Four Fingers
        if index and middle and ring and pinky:
            return "RIGHT"

        # Open Palm
        if thumb and index and middle and ring and pinky:
            return "STOP"

        # 🤘 Rock
        if index and pinky and not middle and not ring:
            return "ROTATE_LEFT"

        # 🤙 Thumb + Pinky
        if thumb and pinky and not index and not middle and not ring:
            return "ROTATE_RIGHT"

        return "NONE"
