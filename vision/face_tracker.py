import cv2
import supervision as sv
import numpy as np
import time

from ultralytics import YOLO
from insightface.app import FaceAnalysis

from vision.target_lock import TargetLock
from vision.follow_controller import FollowController

class FaceTracker:

    def __init__(self):

        print("Loading YOLO...")
        self.model = YOLO("yolov8n.pt")

        print("Loading InsightFace...")
        self.face_model = FaceAnalysis(name="buffalo_l")
        self.face_model.prepare(ctx_id=0)

        print("Loading Target Embedding...")
        self.target_embedding = np.load(
            "database/target_embedding.npy"
        )

        print("Initializing ByteTrack...")

        self.tracker = sv.ByteTrack(
            track_activation_threshold=0.35,
            lost_track_buffer=90,
            minimum_matching_threshold=0.80,
            frame_rate=30
        )

        self.lock = TargetLock()

        self.follow = FollowController()

        self.cap = cv2.VideoCapture(0)

        if not self.cap.isOpened():

            raise Exception("Cannot open camera.")

        self.similarity_threshold = 0.75

        self.previous = time.time()

        self.frame = None

        self.target_center = None

        self.target_width = 150

        self.fps = 0

        print("\n====================================")
        print("FACE TRACKER INITIALIZED")
        print("====================================\n")

    # ------------------------------------

    def stop(self):

        self.cap.release()

        cv2.destroyAllWindows()

    # ------------------------------------

    def read(self):

        ret, self.frame = self.cap.read()

        return ret

    # ------------------------------------

    def get_frame_size(self):

        h, w = self.frame.shape[:2]

        return (w, h)

    # ------------------------------------

    def get_target(self):
        return self.target_center

    # ------------------------------------

    def update(self):

        if not self.read():

            return None

        self.target_center = None

        results = self.model.track(

            self.frame,

            persist=True,

            tracker="bytetrack.yaml",

            verbose=False

        )[0]

        detections = sv.Detections.from_ultralytics(
            results
        )

        detections = detections[
            detections.class_id == 0
        ]

        detections = self.tracker.update_with_detections(
            detections
        )

        faces = self.face_model.get(
            self.frame
        )

        current = time.time()

        self.fps = 1 / (current - self.previous)

        self.previous = current

        target_found = False

                # ==========================================
        # PROCESS EVERY DETECTED PERSON
        # ==========================================

        if detections.tracker_id is not None:

            for bbox, track_id in zip(
                detections.xyxy,
                detections.tracker_id
            ):

                x1, y1, x2, y2 = map(int, bbox)

                # ==========================================
                # TARGET IS ALREADY LOCKED
                # ==========================================

                if self.lock.is_locked():

                    if int(track_id) == self.lock.get_track():

                        self.lock.update()

                        target_found = True

                        cx = (x1 + x2) // 2
                        cy = (y1 + y2) // 2

                        self.target_center = (cx, cy)

                        self.target_width = x2 - x1

                        cv2.rectangle(
                            self.frame,
                            (x1, y1),
                            (x2, y2),
                            (0, 255, 0),
                            3
                        )

                        cv2.circle(
                            self.frame,
                            self.target_center,
                            5,
                            (0, 0, 255),
                            -1
                        )

                        cv2.putText(
                            self.frame,
                            "TARGET LOCKED",
                            (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.8,
                            (0, 255, 0),
                            2
                        )

                    continue

                # ==========================================
                # SEARCH MODE
                # ==========================================

                for face in faces:

                    fx1, fy1, fx2, fy2 = map(
                        int,
                        face.bbox
                    )

                    face_cx = (fx1 + fx2) // 2
                    face_cy = (fy1 + fy2) // 2

                    # Face must lie inside person's box
                    if not (
                        x1 <= face_cx <= x2
                        and
                        y1 <= face_cy <= y2
                    ):
                        continue

                    embedding = face.embedding

                    similarity = np.dot(
                        embedding,
                        self.target_embedding
                    ) / (
                        np.linalg.norm(embedding)
                        *
                        np.linalg.norm(
                            self.target_embedding
                        )
                    )

                    print(
                        f"Track {track_id}: "
                        f"{similarity:.2f}"
                    )

                    if similarity >= self.similarity_threshold:

                        self.lock.lock(
                            int(track_id),
                            similarity
                        )

                        target_found = True

                        cx = (x1 + x2) // 2
                        cy = (y1 + y2) // 2

                        self.target_center = (
                            cx,
                            cy
                        )

                        self.target_width = x2 - x1

                        cv2.rectangle(
                            self.frame,
                            (x1, y1),
                            (x2, y2),
                            (0, 255, 0),
                            3
                        )

                        cv2.circle(
                            self.frame,
                            self.target_center,
                            5,
                            (0, 0, 255),
                            -1
                        )

                        cv2.putText(
                            self.frame,
                            f"TARGET {similarity*100:.1f}%",
                            (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.8,
                            (0,255,0),
                            2
                        )

                        print("\n==============================")
                        print("TARGET LOCKED")
                        print(
                            f"Track ID : {track_id}"
                        )
                        print(
                            f"Similarity : {similarity*100:.2f}%"
                        )
                        print("==============================\n")

                        break

                            # ==========================================
        # LOST TARGET CHECK
        # ==========================================

        if self.lock.is_locked():

            found = False

            if detections.tracker_id is not None:

                for tid in detections.tracker_id:

                    if int(tid) == self.lock.get_track():

                        found = True
                        break

            if not found:

                print("\nTARGET LOST\n")

                self.lock.target_lost()

                self.target_center = None

        # ==========================================
        # FOLLOW CONTROLLER
        # ==========================================

        if self.target_center is not None:

            width, height = self.get_frame_size()

            yaw, pitch = self.follow.follow(

                (width, height),

                self.target_center

            )

            self.follow.print_command(
                yaw,
                pitch
            )

            tx, ty = self.target_center

            cv2.line(
                self.frame,
                (width // 2, height // 2),
                (tx, ty),
                (255, 0, 0),
                2
            )

            cv2.circle(
                self.frame,
                (width // 2, height // 2),
                6,
                (255, 255, 0),
                -1
            )

            cv2.circle(
                self.frame,
                (tx, ty),
                6,
                (0, 0, 255),
                -1
            )

        # ==========================================
        # DRAW ALL PERSON BOXES
        # ==========================================

        if detections.tracker_id is not None:

            for bbox, track_id in zip(
                detections.xyxy,
                detections.tracker_id
            ):

                x1, y1, x2, y2 = map(int, bbox)

                if self.lock.is_locked():

                    if int(track_id) != self.lock.get_track():

                        cv2.rectangle(
                            self.frame,
                            (x1, y1),
                            (x2, y2),
                            (0, 0, 255),
                            2
                        )

                        cv2.putText(
                            self.frame,
                            f"ID {track_id}",
                            (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.6,
                            (0, 0, 255),
                            2
                        )

                else:

                    cv2.rectangle(
                        self.frame,
                        (x1, y1),
                        (x2, y2),
                        (255, 0, 0),
                        2
                    )

                    cv2.putText(
                        self.frame,
                        f"ID {track_id}",
                        (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255, 0, 0),
                        2
                    )

                            # ==========================================
        # HUD
        # ==========================================

        cv2.putText(
            self.frame,
            f"FPS : {self.fps:.1f}",
            (20, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 255),
            2
        )

        if self.lock.is_locked():

            cv2.putText(
                self.frame,
                f"TRACK ID : {self.lock.get_track()}",
                (20, 65),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

            cv2.putText(
                self.frame,
                "STATUS : FOLLOWING",
                (20, 95),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

        else:

            cv2.putText(
                self.frame,
                "STATUS : SEARCHING",
                (20, 65),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2
            )

        width, height = self.get_frame_size()

        cv2.line(
            self.frame,
            (width // 2, 0),
            (width // 2, height),
            (255, 255, 0),
            1
        )

        cv2.line(
            self.frame,
            (0, height // 2),
            (width, height // 2),
            (255, 255, 0),
            1
        )

        cv2.imshow(
            "AI Face Tracker",
            self.frame
        )

        key = cv2.waitKey(1) & 0xFF

        if key == 27:

            self.stop()

            raise KeyboardInterrupt

        if self.target_center is None:
            return None

        width, height = self.get_frame_size()

        return {
            "frame_size": (width, height),
            "center": self.target_center,
            "width": self.target_width
        }
