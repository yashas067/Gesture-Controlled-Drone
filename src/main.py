import asyncio
import cv2
import time

from gesture_detector import GestureDetector
from gesture_classifier import GestureClassifier
from drone_controller import DroneController


async def main():

    # -----------------------------
    # Initialize
    # -----------------------------
    detector = GestureDetector()
    classifier = GestureClassifier()
    drone = DroneController()

    # -----------------------------
    # Connect Drone
    # -----------------------------
    print("Connecting to Drone...")
    await drone.connect()

    print("Arming...")
    await drone.arm()

    print("Taking Off...")
    await drone.takeoff()

    print("Starting Offboard...")
    await drone.start_offboard()

    print("\nDrone Ready\n")

    # -----------------------------
    # Open Camera
    # -----------------------------
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Cannot open camera")
        return

    previous_gesture = "NONE"

    prev_time = time.time()

    while True:

        ret, frame = cap.read()

        if not ret:
            break

        frame = cv2.flip(frame, 1)

        # -----------------------------
        # Detect Hand
        # -----------------------------
        frame, landmarks = detector.detect(frame)

        # -----------------------------
        # Recognize Gesture
        # -----------------------------
        if landmarks is not None:
            current_gesture = classifier.classify(landmarks)
        else:
            current_gesture = "NONE"

        # -----------------------------
        # Execute Command Only If Gesture Changes
        # -----------------------------
        if current_gesture != previous_gesture:

            print("Gesture :", current_gesture)

            if current_gesture == "FORWARD":

                await drone.move(forward=1)

            elif current_gesture == "BACKWARD":

                await drone.move(forward=-1)

            elif current_gesture == "LEFT":

                await drone.move(right=-1)

            elif current_gesture == "RIGHT":

                await drone.move(right=1)

            elif current_gesture == "UP":

                await drone.move(down=-0.5)

            elif current_gesture == "DOWN":

                await drone.move(down=0.5)

            elif current_gesture == "ROTATE_LEFT":

                await drone.move(yaw=-30)

            elif current_gesture == "ROTATE_RIGHT":

                await drone.move(yaw=30)

            elif current_gesture == "STOP":

                await drone.hover()

            elif current_gesture == "LAND":

                print("Landing...")

                await drone.hover()

                await asyncio.sleep(1)

                await drone.land()

                break

            else:

                await drone.hover()

            previous_gesture = current_gesture

        # -----------------------------
        # FPS
        # -----------------------------
        current_time = time.time()

        fps = 1 / (current_time - prev_time)

        prev_time = current_time

        # -----------------------------
        # Display
        # -----------------------------
        cv2.putText(
            frame,
            f"Gesture : {current_gesture}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            f"FPS : {int(fps)}",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 0, 0),
            2
        )

        cv2.imshow("Gesture Controlled Drone", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == 27:
            break

    # -----------------------------
    # Cleanup
    # -----------------------------
    print("Landing Drone...")

    try:
        await drone.land()
    except:
        pass

    try:
        await drone.disarm()
    except:
        pass

    cap.release()

    cv2.destroyAllWindows()


if __name__ == "__main__":
    asyncio.run(main())
