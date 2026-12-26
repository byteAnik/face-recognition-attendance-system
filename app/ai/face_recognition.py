import cv2
from app.ai.face_detector import FaceDetector


class FaceRecognition:
    def __init__(self):
        self.face_detector = FaceDetector()

    def extract_faces(self, frame):
        faces = self.face_detector.detect_faces(frame)

        face_images = []

        for (x, y, w, h) in faces:
            face = frame[y:y + h, x:x + w]

            if face.size == 0:
                continue

            face = cv2.resize(face, (160, 160))
            face = cv2.cvtColor(face, cv2.COLOR_BGR2RGB)

            face_images.append(face)

        return face_images
