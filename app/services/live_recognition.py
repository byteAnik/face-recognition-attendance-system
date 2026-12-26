from pathlib import Path

import cv2
import numpy as np

from app.ai.face_embedder import FaceEmbedder
from app.camera.webcam import Webcam
from app.database.connection import SessionLocal
from app.services.employee_service import EmployeeService

EMBEDDING_DIR = Path("data/face_embeddings")
MATCH_THRESHOLD = 0.45


def load_known_faces():
    db = SessionLocal()
    known = []
    try:
        for employee in EmployeeService.get_all_employees(db):
            path = EMBEDDING_DIR / f"{employee.employee_code}.npy"
            if employee.status == "active" and path.exists():
                known.append(
                    (employee.employee_code, employee.full_name, np.load(path))
                )
    finally:
        db.close()
    return known


def identify(vector, known):
    best_code, best_name, best_score = None, "Unknown", 0.0
    for code, name, embeddings in known:
        score = float(np.max(embeddings @ vector))
        if score > best_score:
            best_code, best_name, best_score = code, name, score

    if best_score < MATCH_THRESHOLD:
        return None, "Unknown", best_score
    return best_code, best_name, best_score


def run(camera_source=0):
    known = load_known_faces()
    if not known:
        print("No registered face found")
        return

    embedder = FaceEmbedder()
    webcam = Webcam(camera_source)

    try:
        webcam.start()
        print("Press Q to quit")

        while True:
            success, frame = webcam.read_frame()
            if not success:
                print("Could not read from camera")
                break

            preview = frame.copy()
            for face in embedder.detect(frame):
                code, name, score = identify(embedder.embed(frame, face), known)
                x, y, w, h = face[:4].astype(int)
                color = (0, 255, 0) if code else (0, 0, 255)
                label = f"{name} ({score:.2f})"
                cv2.rectangle(preview, (x, y), (x + w, y + h), color, 2)
                cv2.putText(preview, label, (x, max(y - 10, 20)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

            cv2.imshow("Live Recognition", preview)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        webcam.stop()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    run()
