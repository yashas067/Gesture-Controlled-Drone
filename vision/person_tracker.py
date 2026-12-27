import cv2
import supervision as sv
from ultralytics import YOLO
import time

# -----------------------------
# Load YOLOv8
# -----------------------------
model = YOLO("yolov8n.pt")

# -----------------------------
# ByteTrack
# -----------------------------
tracker = sv.ByteTrack(
    track_activation_threshold=0.35,
    lost_track_buffer=90,
    minimum_matching_threshold=0.8,
    frame_rate=30
)

# -----------------------------
# Camera
# -----------------------------
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Cannot open camera")
    exit()

selected_id = None

prev_time = time.time()

print("\nPress LEFT MOUSE to select person")
print("Press R to reset target")
print("Press ESC to exit\n")


def mouse_click(event, x, y, flags, param):
    global selected_id

    if event == cv2.EVENT_LBUTTONDOWN:

        detections = param

        if detections.tracker_id is None:
            return

        for bbox, tid in zip(
                detections.xyxy,
                detections.tracker_id):

            x1, y1, x2, y2 = map(int, bbox)

            if x1 < x < x2 and y1 < y < y2:

                selected_id = int(tid)

                print(f"\nSelected Target ID : {selected_id}")

                break


cv2.namedWindow("Tracker")

while True:

    ret, frame = cap.read()

    if not ret:
        break

    results = model.track(
        frame,
        persist=True,
        tracker="bytetrack.yaml",
        verbose=False
    )[0]

    detections = sv.Detections.from_ultralytics(results)

    detections = detections[detections.class_id == 0]

    detections = tracker.update_with_detections(detections)

    cv2.setMouseCallback(
        "Tracker",
        mouse_click,
        detections
    )

    h, w = frame.shape[:2]

    cv2.line(frame, (w//2, 0), (w//2, h), (80,80,80), 1)
    cv2.line(frame, (0, h//2), (w, h//2), (80,80,80), 1)

    target_found = False

    if detections.tracker_id is not None:

        for bbox, tid in zip(
                detections.xyxy,
                detections.tracker_id):

            x1, y1, x2, y2 = map(int, bbox)

            cx = (x1+x2)//2
            cy = (y1+y2)//2

            area = (x2-x1)*(y2-y1)

            color = (255,0,0)

            if selected_id == tid:

                color = (0,255,0)

                target_found = True

                cv2.circle(frame, (cx,cy), 6, (0,0,255), -1)

                cv2.putText(
                    frame,
                    f"CENTER : ({cx},{cy})",
                    (20,80),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0,255,0),
                    2
                )

                cv2.putText(
                    frame,
                    f"AREA : {area}",
                    (20,110),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0,255,0),
                    2
                )

            cv2.rectangle(
                frame,
                (x1,y1),
                (x2,y2),
                color,
                2
            )

            cv2.putText(
                frame,
                f"ID {tid}",
                (x1,y1-10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2
            )

    now = time.time()

    fps = 1/(now-prev_time)

    prev_time = now

    cv2.putText(
        frame,
        f"FPS : {int(fps)}",
        (20,30),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0,255,255),
        2
    )

    status = "TRACKING" if target_found else "SEARCHING"

    cv2.putText(
        frame,
        f"STATUS : {status}",
        (20,55),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255,255,0),
        2
    )

    cv2.imshow("Tracker", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord('r'):

        selected_id = None

        print("Target Reset")

    elif key == 27:
        break

cap.release()
cv2.destroyAllWindows()
