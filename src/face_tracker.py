import cv2

face_detector = cv2.CascadeClassifier(
    cv2.data.haarcascades +
    "haarcascade_frontalface_default.xml"
)


def track_face(frame):

    gray = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2GRAY
    )

    faces = face_detector.detectMultiScale(
        gray,
        1.3,
        5
    )

    if len(faces) == 0:

        return None

    largest = max(
        faces,
        key=lambda r: r[2] * r[3]
    )

    x, y, w, h = largest

    cv2.rectangle(
        frame,
        (x, y),
        (x+w, y+h),
        (255, 0, 0),
        2
    )

    cx = x + w // 2
    cy = y + h // 2

    return cx, cy, w
