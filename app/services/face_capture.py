import sys
from pathlib import Path

import cv2

from app.ai.face_detector import FaceDetector
from app.camera.webcam import Webcam
from app.database.connection import SessionLocal
from app.services.employee_service import EmployeeService

SAMPLE_COUNT = 5


def capture_faces(employee_code, camera_source=0):
    db = SessionLocal()
    webcam = Webcam(camera_source)

    try:
        employee = EmployeeService.get_employee_by_code(db, employee_code)
        if employee is None:
            print(f"Employee not found: {employee_code}")
            return

        save_dir = Path("data/employees") / employee.employee_code
        save_dir.mkdir(parents=True, exist_ok=True)

        detector = FaceDetector()
        webcam.start()
        count = 0
        print("Press S to save a photo, Q to quit")

        while count < SAMPLE_COUNT:
            success, frame = webcam.read_frame()
            if not success:
                print("Could not read from camera")
                break

            faces = detector.detect_faces(frame)
            preview = frame.copy()
            for (x, y, w, h) in faces:
                cv2.rectangle(preview, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(preview, f"Saved: {count}/{SAMPLE_COUNT}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
            cv2.imshow("Face Capture", preview)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key == ord("s"):
                if len(faces) != 1:
                    print("Exactly one face must be visible")
                    continue
                path = save_dir / f"face_{count + 1:02d}.jpg"
                if cv2.imwrite(str(path), frame):
                    count += 1
                    print(f"Saved: {path}")

        if count == SAMPLE_COUNT:
            employee.face_image_path = str(save_dir)
            db.commit()
            print("Face capture completed")
        else:
            print("Face capture not completed")

    finally:
        webcam.stop()
        cv2.destroyAllWindows()
        db.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python -m app.services.face_capture EMPLOYEE_CODE")
    else:
        capture_faces(sys.argv[1])
