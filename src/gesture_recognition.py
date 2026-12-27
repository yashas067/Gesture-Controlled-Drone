import cv2
import mediapipe as mp
from pathlib import Path

COMMAND_FILE = Path(__file__).with_name("gesture_command.txt")

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

cap = cv2.VideoCapture(0)

last_command = ""

print("Gesture Recognition Started")


def fingers_up(hand_landmarks):

    tips = [4, 8, 12, 16, 20]

    fingers = []

    # Thumb
    if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:
        fingers.append(1)
    else:
        fingers.append(0)

    # Other fingers
    for tip in tips[1:]:

        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
            fingers.append(1)
        else:
            fingers.append(0)

    return fingers


while True:

    ret, frame = cap.read()

    if not ret:
        break

    frame = cv2.flip(frame, 1)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    result = hands.process(rgb)

    command = "NONE"
    gesture = "NONE"

    if result.multi_hand_landmarks:

        hand = result.multi_hand_landmarks[0]

        lm = hand.landmark


        # Otherwise count fingers


        fingers = fingers_up(hand)
        count = sum(fingers)

        gesture = f"{count} Fingers"

        if count == 0:
            command = "LAND"

        elif count == 1:
            command = "TAKEOFF"

        elif count == 2:
            command = "FORWARD"

        elif count == 3:
            command = "RIGHT"

        elif count == 4:
            command = "LEFT"

        elif count == 5:
            command = "BACKWARD"

        else:
            command = "NONE"

        gesture = f"{count} Fingers"

    if command != last_command:

        COMMAND_FILE.write_text(command)

        last_command = command

        print(command)

    cv2.putText(
        frame,
        gesture,
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2,
    )

    cv2.putText(
        frame,
        command,
        (20, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 0, 255),
        2,
    )

    cv2.imshow("Gesture Drone Control", frame)

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()
