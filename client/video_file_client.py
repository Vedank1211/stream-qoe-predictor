"""
Video file client for multi-participant QoE monitoring.

This client reads frames from a pre-recorded video file and sends them
to the QoE server, simulating a remote participant (participant 2).
"""

import cv2
import websocket
import time
import json
import base64
import sys
import os

WS_URL = "ws://127.0.0.1:8000/ws"
PARTICIPANT_ID = "user_2"  # Simulated remote user

def main():
    # Get video file path from command line or use default
    video_path = sys.argv[1] if len(sys.argv) > 1 else "./data/raw/sample.mp4"
    
    if not os.path.exists(video_path):
        print(f"❌ Error: Video file not found: {video_path}")
        print("Usage: python video_file_client.py [video_path]")
        return
    
    ws = websocket.WebSocket()
    ws.connect(WS_URL)
    print(f"📡 Connected to QoE server as {PARTICIPANT_ID}")
    print(f"📹 Playing video: {video_path}")

    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        print(f"❌ Error: Could not open video file: {video_path}")
        return
    
    # Get video FPS to maintain original playback speed
    fps = cap.get(cv2.CAP_PROP_FPS)
    if fps <= 0:
        fps = 20.0  # Default to 20 FPS
    frame_delay = 1.0 / fps

    try:
        frame_count = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                # Loop video
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue

            # Encode frame to JPEG
            _, buffer = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 70])
            frame_b64 = base64.b64encode(buffer).decode("utf-8")

            # Send as JSON with participant_id (multi-participant mode)
            message = {
                "participant_id": PARTICIPANT_ID,
                "frame": frame_b64
            }
            ws.send(json.dumps(message))

            # Receive response
            response = ws.recv()
            data = json.loads(response)
            
            # Handle both single and multi-participant responses
            if data.get("mode") == "multi_participant":
                # Multi-participant mode: get this participant's data
                participants = data.get("participants", {})
                if PARTICIPANT_ID in participants:
                    qoe = participants[PARTICIPANT_ID]["qoe"]
                    label = participants[PARTICIPANT_ID]["label"]
                else:
                    qoe = 0.0
                    label = "Unknown"
            else:
                # Single-participant mode (legacy)
                qoe = data.get("qoe", 0.0)
                label = data.get("label", "Unknown")

            # Display QoE on frame
            cv2.putText(frame, f"{PARTICIPANT_ID} - QoE: {qoe:.2f} ({label})", (30, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(frame, f"Frame: {frame_count}", (30, 80),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            cv2.imshow(f"Video File Client - {PARTICIPANT_ID}", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

            time.sleep(frame_delay)
            frame_count += 1

    except Exception as e:
        print(f"❌ Connection closed: {e}")

    cap.release()
    cv2.destroyAllWindows()
    ws.close()
    print("✅ Clean exit")

if __name__ == "__main__":
    main()
