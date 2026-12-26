import sys
from pathlib import Path

import cv2
import numpy as np

MODEL_DIR = Path("data/models")
DETECTOR_MODEL = MODEL_DIR / "face_detection_yunet_2023mar.onnx"
RECOGNIZER_MODEL = MODEL_DIR / "face_recognition_sface_2021dec.onnx"


class FaceEmbedder:
    def __init__(self):
        self.detector = cv2.FaceDetectorYN.create(
            str(DETECTOR_MODEL), "", (320, 320), 0.8
        )
        self.recognizer = cv2.FaceRecognizerSF.create(str(RECOGNIZER_MODEL), "")

    def detect(self, frame):
        height, width = frame.shape[:2]
        self.detector.setInputSize((width, height))
        _, faces = self.detector.detect(frame)
        return [] if faces is None else faces

    def embed(self, frame, face):
        aligned = self.recognizer.alignCrop(frame, face)
        vector = self.recognizer.feature(aligned).flatten()
        return vector / np.linalg.norm(vector)


def build_embeddings(employee_code):
    image_dir = Path("data/employees") / employee_code
    embedder = FaceEmbedder()
    embeddings = []

    for path in sorted(image_dir.glob("face_*.jpg")):
        frame = cv2.imread(str(path))
        if frame is None:
            print(f"Skipped {path.name}: could not read")
            continue

        faces = embedder.detect(frame)
        if len(faces) != 1:
            print(f"Skipped {path.name}: {len(faces)} faces found")
            continue

        embeddings.append(embedder.embed(frame, faces[0]))
        print(f"Processed {path.name}")

    if not embeddings:
        print("No embedding created")
        return

    output_dir = Path("data/face_embeddings")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{employee_code}.npy"
    np.save(output_path, np.array(embeddings))
    print(f"Saved {len(embeddings)} embeddings: {output_path}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python -m app.ai.face_embedder EMPLOYEE_CODE")
    else:
        build_embeddings(sys.argv[1])

