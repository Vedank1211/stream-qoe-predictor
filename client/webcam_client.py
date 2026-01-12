"""
Webcam client for multi-participant QoE monitoring.

This client captures webcam feed and sends it to the QoE server
with a participant_id for multi-participant scenarios.
"""

import cv2
import websocket
import time
import json
import base64
import sys

WS_URL = "ws://127.0.0.1:8000/ws"

def main():
    # Get participant_id from command line or use default
    participant_id = sys.argv[1] if len(sys.argv) > 1 else "user_1"
    
    ws = websocket.WebSocket()
    ws.connect(WS_URL)
    print(f"📡 Connected to QoE server as {participant_id}")

    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Error: Could not open webcam")
        return

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            # Encode frame to JPEG
            _, buffer = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 70])
            frame_b64 = base64.b64encode(buffer).decode("utf-8")

            # Send as JSON with participant_id (multi-participant mode)
            message = {
                "participant_id": participant_id,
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
                if participant_id in participants:
                    qoe = participants[participant_id]["qoe"]
                else:
                    qoe = 0.0
            else:
                # Single-participant mode (legacy)
                qoe = data.get("qoe", 0.0)

            # Display QoE on frame
            cv2.putText(frame, f"{participant_id} - QoE: {qoe:.2f}", (30, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            cv2.imshow(f"Live QoE Prediction - {participant_id}", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

            time.sleep(0.05)  # ~20 FPS

    except Exception as e:
        print(f"❌ Connection closed: {e}")

    cap.release()
    cv2.destroyAllWindows()
    ws.close()
    print("✅ Clean exit")

if __name__ == "__main__":
    main()
