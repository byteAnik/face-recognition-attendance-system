import cv2


class Webcam:
    def __init__(self, camera_index=0):
        self.camera_index = camera_index
        self.camera = None

    def start(self):
        self.camera = cv2.VideoCapture(self.camera_index)

        if not self.camera.isOpened():
            raise RuntimeError("Unable to open webcam")

        return True

    def read_frame(self):
        if self.camera is None:
            return False, None

        return self.camera.read()

    def stop(self):
        if self.camera is not None:
            self.camera.release()
            self.camera = None




