import sys

import cv2

from app.ai.face_embedder import FaceEmbedder
from app.attendance.attendance_service import AttendanceService
from app.camera.webcam import Webcam
from app.database.connection import SessionLocal
from app.services.live_recognition import identify, load_known_faces

CONFIRM_FRAMES = 5
WINDOW = "Room Tracker"


def run(room_name="Room-1", camera_source=0):
    known = load_known_faces()
    if not known:
        print("No registered face found")
        return

    embedder = FaceEmbedder()
    webcam = Webcam(camera_source)
    db = SessionLocal()
    mode = "IN"
    streak = {}

    try:
        webcam.start()
        print("I = IN mode, O = OUT mode, Q = quit")

        while True:
            success, frame = webcam.read_frame()
            if not success:
                print("Could not read from camera")
                break

            preview = frame.copy()
            seen = set()

            for face in embedder.detect(frame):
                code, name, score = identify(embedder.embed(frame, face), known)
                x, y, w, h = face[:4].astype(int)
                color = (0, 255, 0) if code else (0, 0, 255)
                cv2.rectangle(preview, (x, y), (x + w, y + h), color, 2)
                cv2.putText(preview, f"{name} ({score:.2f})", (x, max(y - 10, 20)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

                if not code:
                    continue

                seen.add(code)
                streak[code] = streak.get(code, 0) + 1
                if streak[code] != CONFIRM_FRAMES:
                    continue

                if mode == "IN":
                    log = AttendanceService.mark_in(db, code, room_name)
                    if log:
                        print(f"IN  | {name} | {room_name} | {log.in_time:%H:%M:%S}")
                else:
                    log = AttendanceService.mark_out(db, code, room_name)
                    if log:
                        print(f"OUT | {name} | {room_name} | {log.out_time:%H:%M:%S}")

            streak = {code: n for code, n in streak.items() if code in seen}

            cv2.putText(preview, f"{room_name}  MODE: {mode}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
            cv2.imshow(WINDOW, preview)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key in (ord("i"), ord("o")):
                mode = "IN" if key == ord("i") else "OUT"
                streak = {}
            if cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
                break
    finally:
        webcam.stop()
        cv2.destroyAllWindows()
        db.close()


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "Room-1")
