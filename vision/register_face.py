import cv2
import numpy as np
from pathlib import Path
from insightface.app import FaceAnalysis

# ----------------------------
# Paths
# ----------------------------
BASE = Path(__file__).resolve().parent.parent
DATABASE = BASE / "database"

DATABASE.mkdir(exist_ok=True)

TARGET_IMAGE = DATABASE / "target.jpg"
TARGET_EMBEDDING = DATABASE / "target_embedding.npy"

# ----------------------------
# Load InsightFace
# ----------------------------
face_model = FaceAnalysis(name="buffalo_l")
face_model.prepare(ctx_id=0)

# ----------------------------
# Load Image
# ----------------------------
image = cv2.imread(str(TARGET_IMAGE))

if image is None:
    print(f"Target image not found:\n{TARGET_IMAGE}")
    exit()

faces = face_model.get(image)

if len(faces) == 0:
    print("No face detected in target image.")
    exit()

# Use the largest detected face
largest_face = max(
    faces,
    key=lambda f: (f.bbox[2] - f.bbox[0]) * (f.bbox[3] - f.bbox[1])
)

embedding = largest_face.embedding

print("Embedding norm:", np.linalg.norm(embedding))
print("Embedding shape:", embedding.shape)

np.save(TARGET_EMBEDDING, embedding)

print("\n===================================")
print("TARGET REGISTERED SUCCESSFULLY")
print("===================================")
print("Image      :", TARGET_IMAGE)
print("Embedding  :", TARGET_EMBEDDING)
print("Shape      :", embedding.shape)
print("===================================")
