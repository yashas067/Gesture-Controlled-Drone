import cv2

tracker = cv2.TrackerCSRT_create()

cap = cv2.VideoCapture(0)

print("Press 's' to select target")
print("ESC to exit")

tracking = False

while True:

    ret, frame = cap.read()

    if not ret:
        break

    if tracking:

        ok, bbox = tracker.update(frame)

        if ok:

            x, y, w, h = map(int, bbox)

            cv2.rectangle(
                frame,
                (x, y),
                (x+w, y+h),
                (0,255,0),
                3
            )

            cv2.putText(
                frame,
                "TRACKING",
                (x, y-10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0,255,0),
                2
            )

        else:

            tracking = False

            cv2.putText(
                frame,
                "TARGET LOST",
                (30,50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0,0,255),
                2
            )

    cv2.imshow("Target Tracker", frame)

    key = cv2.waitKey(1)

    if key == ord('s'):

        bbox = cv2.selectROI(
            "Target Tracker",
            frame,
            False
        )

        tracker = cv2.TrackerCSRT_create()

        tracker.init(frame, bbox)

        tracking = True

    elif key == 27:

        break

cap.release()

cv2.destroyAllWindows()
