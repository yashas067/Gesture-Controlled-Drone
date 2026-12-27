import cv2
import numpy as np
from insightface.app import FaceAnalysis

# ----------------------------
# Load InsightFace
# ----------------------------
face_model = FaceAnalysis(name="buffalo_l")
face_model.prepare(ctx_id=0)

# ----------------------------
# Load Registered Face
# ----------------------------
target_embedding = np.load("database/target_embedding.npy")

SIMILARITY_THRESHOLD = 0.55

cap = cv2.VideoCapture(0)

print("Searching for registered face...\n")

while True:

    ret, frame = cap.read()

    if not ret:
        break

    faces = face_model.get(frame)

    for face in faces:

        x1, y1, x2, y2 = map(int, face.bbox)

        embedding = face.embedding

        similarity = np.dot(
            embedding,
            target_embedding
        ) / (
            np.linalg.norm(embedding)
            * np.linalg.norm(target_embedding)
        )

        color = (0,0,255)

        if similarity > SIMILARITY_THRESHOLD:

            color = (0,255,0)

            cv2.putText(
                frame,
                f"TARGET {similarity*100:.1f}%",
                (x1,y1-10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2
            )

        else:

            cv2.putText(
                frame,
                f"{similarity*100:.1f}%",
                (x1,y1-10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2
            )

        cv2.rectangle(
            frame,
            (x1,y1),
            (x2,y2),
            color,
            2
        )

    cv2.imshow("Face Detector", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
