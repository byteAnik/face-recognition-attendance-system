import cv2
from app.camera.webcam import Webcam
from app.ai.face_detector import FaceDetector


def main():
    camera = Webcam()
    detector = FaceDetector()

    camera.start()

    print("Face Detection Started. Press Q to exit.")

    try:
        while True:
            ret, frame = camera.read_frame()

            if not ret:
                print("Failed to capture frame")
                break

            faces = detector.detect_faces(frame)

            for (x, y, w, h) in faces:
                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + w, y + h),
                    (0, 255, 0),
                    2
                )

                cv2.putText(
                    frame,
                    "Face Detected",
                    (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2
                )

            cv2.imshow("AI Employee Monitoring - Face Detection", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        camera.stop()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
