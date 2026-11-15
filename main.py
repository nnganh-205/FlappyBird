import cv2
import numpy as np
import time

cap = cv2.VideoCapture(1)

while True:
    success, img = cap.read()
    if not success:
        break

    img_flipped = cv2.flip(img, 1)  # lật ngang ảnh như gương

    cv2.imshow("Image", img_flipped)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
