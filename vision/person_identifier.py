import cv2
import numpy as np
from pathlib import Path
from ultralytics import YOLO
from insightface.app import FaceAnalysis

# -----------------------------------
# Paths
# -----------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE = BASE_DIR / "database"

TARGET = np.load(str(DATABASE / "target_embedding.npy"))

# -----------------------------------
# YOLO
# -----------------------------------

yolo = YOLO("yolov8n.pt")

# -----------------------------------
# InsightFace
# -----------------------------------

face_app = FaceAnalysis(name="buffalo_l")
face_app.prepare(ctx_id=0)

# -----------------------------------
# Camera
# -----------------------------------

cap = cv2.VideoCapture(0)

print("Press ESC to Exit")

while True:

    ret, frame = cap.read()

    if not ret:
        break

    results = yolo(frame, verbose=False)

    for result in results:

        for box in result.boxes:

            cls = int(box.cls[0])

            # Only detect persons
            if cls != 0:
                continue

            x1, y1, x2, y2 = map(int, box.xyxy[0])

            person = frame[y1:y2, x1:x2]

            if person.size == 0:
                continue

            faces = face_app.get(person)

            target_found = False
            similarity = 0

            for face in faces:

                embedding = face.embedding

                similarity = np.dot(
                    TARGET,
                    embedding
                ) / (
                    np.linalg.norm(TARGET)
                    * np.linalg.norm(embedding)
                )

                if similarity > 0.60:
                    target_found = True
                    break

            if target_found:

                color = (0,255,0)

                text = f"TARGET {similarity*100:.1f}%"

            else:

                color = (0,0,255)

                text = f"UNKNOWN {similarity*100:.1f}%"

            cv2.rectangle(
                frame,
                (x1,y1),
                (x2,y2),
                color,
                3
            )

            cv2.putText(
                frame,
                text,
                (x1,y1-10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                color,
                2
            )

    cv2.imshow("Person Identifier", frame)

    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()
