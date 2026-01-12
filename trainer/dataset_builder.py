import cv2
import csv
import numpy as np
from video_features import extract_video_features

def build_dataset(video_path, output_csv):
    cap = cv2.VideoCapture(video_path)

    with open(output_csv, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["blur", "brightness", "contrast", "qoe"])

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            feats = extract_video_features(frame)
            qoe = np.clip(5 - feats["blur"] / 100, 1, 5)

            writer.writerow([
                feats["blur"],
                feats["brightness"],
                feats["contrast"],
                qoe
            ])

    cap.release()

if __name__ == "__main__":
    build_dataset(
        "../data/raw/sample.mp4",
        "../data/processed/qoe_dataset.csv"
    )
