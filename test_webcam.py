import cv2

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Error: Webcam not found!")
else:
    print("Webcam connected successfully!")

    ret, frame = camera.read()

    if ret:
        cv2.imshow("Webcam Test", frame)
        print("Press Q to close the webcam window.")
        cv2.waitKey(0)
    else:
        print("Could not read webcam frame.")

camera.release()
cv2.destroyAllWindows()
