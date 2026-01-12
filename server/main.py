"""
FastAPI server for real-time QoE monitoring in video conferencing systems.

This is a passive monitoring layer that runs alongside video calls (Zoom/Meet/Teams)
to provide real-time Quality of Experience (QoE) predictions and alerts.

ARCHITECTURAL POSITIONING:
- Passive observer: Does not intercept or modify video call streams
- Monitoring layer: Captures webcam feed or screen region for QoE estimation
- QoS-QoE correlation: Correlates network conditions with perceived quality
- Multi-participant: Supports heterogeneous network conditions and distributed clients
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
import numpy as np
import cv2
import base64
import asyncio
import json
import time

from trainer.video_features import extract_video_features
from server.network_metrics import get_network_metrics
from server.qoe_model import QoEModel, get_qoe_label
from server.participant_manager import ParticipantManager
from server.qoe_comparison import QoEComparison

app = FastAPI(
    title="QoE Companion for Video Calls",
    description="Real-time QoE monitoring layer for video conferencing systems with multi-participant support"
)

# -------------------------------
# Initialize QoE Model and Managers
# -------------------------------
qoe_model = QoEModel()
participant_manager = ParticipantManager()
qoe_comparison = QoEComparison(variance_threshold=1.5)

# -------------------------------
# Routes
# -------------------------------
@app.get("/")
def root():
    """Root endpoint returning server status."""
    return {
        "status": "QoE Companion Server Running",
        "description": "Real-time QoE monitoring layer for video conferencing systems",
        "mode": "multi_participant_monitoring",
        "active_participants": participant_manager.get_active_participant_ids()
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time QoE monitoring.
    
    Supports both single-participant (legacy) and multi-participant modes:
    
    Multi-participant mode (JSON):
    {
        "participant_id": "user_1",
        "frame": "<base64 encoded JPEG>"
    }
    
    Single-participant mode (legacy, raw bytes):
    - Sends raw JPEG bytes (backward compatible)
    - Automatically assigned participant_id = "default"
    """
    await websocket.accept()
    print("🎥 QoE Companion client connected")

    # Track frame count for periodic network measurement per participant
    participant_frame_counts: dict = {}
    
    # Default participant ID for legacy single-participant mode
    default_participant_id = "default"

    try:
        while True:
            # Receive message (can be JSON or bytes)
            message = await websocket.receive()
            
            # Check if message is JSON (multi-participant mode)
            if "text" in message:
                try:
                    message_data = json.loads(message["text"])
                    participant_id = message_data.get("participant_id", default_participant_id)
                    frame_b64 = message_data.get("frame", "")
                    
                    if not frame_b64:
                        continue
                    
                    # Decode base64 frame
                    frame_data = base64.b64decode(frame_b64)
                    np_arr = np.frombuffer(frame_data, np.uint8)
                    frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
                except (json.JSONDecodeError, KeyError, ValueError) as e:
                    print(f"⚠️  Error parsing JSON message: {e}")
                    continue
            # Legacy mode: receive raw bytes
            elif "bytes" in message:
                participant_id = default_participant_id
                data = message["bytes"]
                
                # Decode JPEG frame
                np_arr = np.frombuffer(data, np.uint8)
                frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
            else:
                continue

            if frame is None:
                continue

            # Get or create participant state
            participant = participant_manager.get_or_create_participant(participant_id)
            
            # Initialize frame count for this participant if needed
            if participant_id not in participant_frame_counts:
                participant_frame_counts[participant_id] = 0
            
            frame_count = participant_frame_counts[participant_id]

            # Extract video features
            feats = extract_video_features(frame)
            
            # Get network metrics periodically (every ~20 frames, ~1 second at 20 FPS)
            # This avoids heavy computation on every frame
            last_bandwidth = participant.current_bandwidth
            last_latency = participant.current_latency
            
            if frame_count % 20 == 0:
                try:
                    # Run network measurement in executor to avoid blocking
                    loop = asyncio.get_event_loop()
                    bandwidth, latency = await loop.run_in_executor(
                        None, get_network_metrics, False  # Use lightweight method
                    )
                    last_bandwidth = bandwidth
                    last_latency = latency
                except Exception as e:
                    print(f"⚠️  Network metrics error for {participant_id}: {e}, using cached values")
                    # Use last known values on error
            
            participant_frame_counts[participant_id] = frame_count + 1

            # Predict QoE using model
            qoe = qoe_model.predict(feats, last_bandwidth, last_latency)
            
            # Get QoE label
            qoe_label = get_qoe_label(qoe)

            # Update participant state
            participant_data = participant_manager.update_participant(
                participant_id, qoe, qoe_label, last_bandwidth, last_latency
            )

            # Encode frame → Base64 (for browser)
            _, jpeg = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 70])
            frame_b64 = base64.b64encode(jpeg).decode("utf-8")
            
            # Store frame for this participant
            participant.current_frame = frame_b64

            # Get all participants' data for comparison
            all_participants_data = participant_manager.get_all_participants_data()
            
            # Add frames to participant data
            for pid, pdata in all_participants_data.items():
                p = participant_manager.get_or_create_participant(pid)
                if hasattr(p, 'current_frame') and p.current_frame:
                    pdata["frame"] = p.current_frame
            
            # Perform QoE comparison analysis
            comparison_data = qoe_comparison.analyze(all_participants_data)

            # Prepare response
            # For multi-participant mode, send aggregated data
            # For single-participant mode (legacy), send single participant data
            if len(all_participants_data) > 1 or participant_id != default_participant_id:
                # Multi-participant mode: send aggregated response with frames
                response = {
                    "participants": all_participants_data,
                    "comparison": comparison_data,
                    "mode": "multi_participant"
                }
            else:
                # Single-participant mode (legacy): send single participant response
                response = {
                    "frame": frame_b64,
                    "qoe": participant_data["qoe"],
                    "label": participant_data["label"],
                    "bandwidth": participant_data["bandwidth"],
                    "latency": participant_data["latency"],
                    "alerts": participant_data["alerts"],
                    "session_stats": participant_data["session_stats"],
                    "mode": "single_participant"
                }

            await websocket.send_json(response)

    except WebSocketDisconnect:
        print("❌ QoE Companion client disconnected")
        # Note: We don't automatically remove participants on disconnect
        # to allow for reconnection scenarios


@app.get("/participants")
def get_participants():
    """Get current status of all participants."""
    all_data = participant_manager.get_all_participants_data()
    comparison = qoe_comparison.analyze(all_data)
    
    return {
        "participants": all_data,
        "comparison": comparison,
        "active_count": len(all_data)
    }
