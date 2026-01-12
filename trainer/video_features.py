import cv2
import numpy as np

def extract_video_features(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    blur = cv2.Laplacian(gray, cv2.CV_64F).var()
    brightness = np.mean(gray)
    contrast = np.std(gray)

    return {
        "blur": blur,
        "brightness": brightness,
        "contrast": contrast
    }
