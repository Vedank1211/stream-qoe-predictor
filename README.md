# 🎥 QoE Companion for Video Calls

<div align="center">

![QoE Monitoring](https://img.shields.io/badge/QoE-Monitoring-blue)
![Python](https://img.shields.io/badge/Python-3.8+-green)
![FastAPI](https://img.shields.io/badge/FastAPI-Latest-teal)
![PyTorch](https://img.shields.io/badge/PyTorch-ML-orange)

**Real-time Quality of Experience (QoE) monitoring and fairness analysis for video conferencing systems**

[Features](#-features) • [Quick Start](#-quick-start) • [Architecture](#-architecture) • [Usage](#-usage) • [Demo](#-demo)

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Architecture](#-architecture)
- [Prerequisites](#-prerequisites)
- [Installation](#-installation)
- [Quick Start](#-quick-start)
- [Usage](#-usage)
- [Multi-Participant Setup](#-multi-participant-setup)
- [API Documentation](#-api-documentation)
- [Project Structure](#-project-structure)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🎯 Overview

**QoE Companion** is a real-time Quality of Experience monitoring layer designed for video conferencing systems (Zoom, Google Meet, Microsoft Teams). It acts as a **passive observer** that runs alongside video calls to provide:

- 📊 **Real-time QoE predictions** using ML (PyTorch neural network)
- 🚨 **Quality degradation alerts** with configurable thresholds
- 📈 **Session-level analytics** (average QoE, min QoE, poor quality duration)
- 👥 **Multi-participant monitoring** with fairness analysis
- 🌐 **Network-aware QoE** correlation (bandwidth + latency)

### Key Highlights

✨ **Passive Monitoring** - Does not intercept or modify video call streams  
🔒 **Privacy-First** - Runs locally, no data sent to external servers  
🎨 **Modern UI** - Dark professional dashboard with real-time updates  
🤖 **ML-Powered** - Neural network regression model for accurate QoE prediction  
📡 **WebSocket** - Real-time bidirectional communication  

---

## ✨ Features

### 🎥 Single-Participant Mode
- Live webcam feed capture
- Real-time QoE score prediction (1-5 MOS scale)
- Quality labels: Excellent / Good / Fair / Poor
- Network metrics: Bandwidth & Latency tracking
- Live alerts for quality degradation
- Session analytics dashboard
- Real-time QoE trend graph

### 👥 Multi-Participant Mode
- **3 participants support**:
  - Participant 1: Local webcam (Host)
  - Participant 2: Pre-recorded video file (Simulated remote user)
  - Participant 3: Friend's webcam (Remote client)
- **Zoom-style grid view** with live video feeds
- **QoE comparison panel**:
  - Best/worst QoE participant identification
  - QoE variance calculation
  - Imbalance detection across participants
- **Fairness analysis** for heterogeneous network conditions
- **Centralized monitoring** for distributed clients

### 🚨 Alert System
- **QoE degradation**: QoE < 2.5 for > 3 seconds
- **Low bandwidth**: Bandwidth < 5 Mbps
- **High latency**: Latency > 150 ms
- Color-coded alerts (error/warning)
- Real-time alert resolution

### 📊 Analytics
- Average QoE for the session
- Minimum QoE observed
- Duration of poor quality periods
- Session duration tracking
- Poor quality percentage

---

## 🏗️ Architecture

### System Design

```
┌─────────────────────────────────────────────────────────────┐
│                    QoE Companion System                     │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐ │
│  │  Participant │    │  Participant │    │  Participant │ │
│  │   (user_1)   │    │   (user_2)   │    │   (user_3)   │ │
│  │   Webcam     │    │  Video File  │    │   Webcam     │ │
│  └──────┬───────┘    └──────┬───────┘    └──────┬───────┘ │
│         │                    │                    │         │
│         └────────────────────┼────────────────────┘         │
│                              │                              │
│                    ┌─────────▼─────────┐                    │
│                    │  FastAPI Server   │                    │
│                    │   (WebSocket)     │                    │
│                    └─────────┬─────────┘                    │
│                              │                              │
│         ┌────────────────────┼────────────────────┐         │
│         │                    │                    │         │
│  ┌──────▼──────┐    ┌───────▼──────┐    ┌───────▼──────┐ │
│  │   Video     │    │   Network    │    │   QoE Model  │ │
│  │  Features   │    │   Metrics    │    │   (PyTorch)  │ │
│  └─────────────┘    └──────────────┘    └──────────────┘ │
│                                                               │
│                    ┌──────────────┐                         │
│                    │  Frontend    │                         │
│                    │  Dashboard   │                         │
│                    └──────────────┘                         │
└─────────────────────────────────────────────────────────────┘
```

### Technology Stack

**Backend:**
- FastAPI - Modern async web framework
- WebSocket - Real-time bidirectional communication
- PyTorch - Neural network for QoE prediction
- OpenCV - Video frame processing
- NumPy - Numerical computations

**Frontend:**
- Vanilla JavaScript - No framework dependencies
- Chart.js - Real-time QoE trend visualization
- WebRTC - Webcam access
- Modern CSS - Dark professional UI

**ML Model:**
- Input Features: Blur, Brightness, Contrast
- Network Factors: Bandwidth, Latency
- Output: QoE score (1-5 MOS scale)

---

## 📦 Prerequisites

Before you begin, ensure you have:

- **Python 3.8+** installed
- **Webcam** (for local participant)
- **Modern web browser** (Chrome, Firefox, Edge)
- **Git** (for cloning the repository)

---

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/stream-qoe-predictor.git
cd stream-qoe-predictor
```

### 2. Create Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Required packages:**
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `websockets` - WebSocket support
- `torch` - PyTorch for ML model
- `opencv-python` - Video processing
- `numpy` - Numerical operations
- `scikit-learn` - Feature scaling
- `joblib` - Model serialization

### 4. Verify Installation

```bash
python -c "import torch, cv2, fastapi; print('✅ All dependencies installed!')"
```

---

## 🎬 Quick Start

### Step 1: Start the Server

```bash
cd server
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

You should see:
```
🎥 QoE Companion Server Running
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### Step 2: Open the Frontend

1. Open `frontend/index.html` in your web browser
2. Grant webcam permissions when prompted
3. You should see your live video feed and QoE metrics!

### Step 3: (Optional) Start Additional Participants

**Participant 2 (Video File):**
```bash
python client/video_file_client.py ./data/raw/sample.mp4
```

**Participant 3 (Friend's Webcam):**
```bash
python client/webcam_client.py user_3
```

---

## 📖 Usage

### Single-Participant Mode

1. **Start Server:**
   ```bash
   uvicorn server.main:app --reload
   ```

2. **Open Frontend:**
   - Navigate to `frontend/index.html`
   - Allow webcam access
   - View real-time QoE predictions

3. **Monitor:**
   - Current QoE score (1-5)
   - Quality label (Excellent/Good/Fair/Poor)
   - Network metrics (Bandwidth, Latency)
   - Live alerts
   - Session analytics
   - QoE trend graph

### Multi-Participant Mode

#### Setup 3 Participants:

**Terminal 1 - Server:**
```bash
uvicorn server.main:app --reload
```

**Terminal 2 - Frontend (user_1):**
- Open `frontend/index.html` in browser
- Automatically connects as `user_1`

**Terminal 3 - Video File Client (user_2):**
```bash
python client/video_file_client.py ./data/raw/sample.mp4
```

**Terminal 4 - Webcam Client (user_3):**
```bash
python client/webcam_client.py user_3
```

#### What You'll See:

- **Participants Grid**: All 3 participants with live video feeds
- **QoE Comparison Panel**: 
  - Best/worst QoE participants
  - QoE variance
  - Imbalance alerts
- **Individual Metrics**: QoE, bandwidth, latency per participant

---

## 🔧 Configuration

### Alert Thresholds

Edit `server/qoe_alerts.py`:

```python
QoEAlertManager(
    qoe_threshold=2.5,              # QoE degradation threshold
    qoe_duration_seconds=3.0,       # Duration for alert trigger
    bandwidth_threshold_mbps=5.0,     # Low bandwidth threshold
    latency_threshold_ms=150.0       # High latency threshold
)
```

### QoE Variance Threshold

Edit `server/qoe_comparison.py`:

```python
QoEComparison(variance_threshold=1.5)  # Imbalance detection threshold
```

### Network Metrics

Edit `server/network_metrics.py` for custom network measurement settings.

---

## 📡 API Documentation

### WebSocket Endpoint

**URL:** `ws://127.0.0.1:8000/ws`

**Multi-Participant Mode (JSON):**
```json
{
  "participant_id": "user_1",
  "frame": "<base64_encoded_jpeg>"
}
```

**Response:**
```json
{
  "mode": "multi_participant",
  "participants": {
    "user_1": {
      "qoe": 4.2,
      "label": "Excellent",
      "bandwidth": 50.5,
      "latency": 25.0,
      "frame": "<base64_encoded_jpeg>",
      "alerts": [],
      "session_stats": {...}
    }
  },
  "comparison": {
    "best_user": "user_1",
    "worst_user": "user_2",
    "qoe_variance": 1.8,
    "qoe_mean": 3.2,
    "imbalance_detected": true
  }
}
```

### REST Endpoints

**GET `/`** - Server status
```json
{
  "status": "QoE Companion Server Running",
  "mode": "multi_participant_monitoring",
  "active_participants": ["user_1", "user_2"]
}
```

**GET `/participants`** - Get all participants data
```json
{
  "participants": {...},
  "comparison": {...},
  "active_count": 3
}
```

---

## 📁 Project Structure

```
stream-qoe-predictor/
│
├── server/                 # Backend server
│   ├── main.py            # FastAPI app & WebSocket endpoint
│   ├── qoe_model.py       # PyTorch model wrapper
│   ├── qoe_alerts.py      # Alert generation
│   ├── qoe_comparison.py  # Multi-participant comparison
│   ├── participant_manager.py  # Participant state management
│   ├── session_analytics.py    # Session statistics
│   └── network_metrics.py      # Network measurement
│
├── frontend/              # Web dashboard
│   ├── index.html         # Main HTML
│   ├── app.js             # Frontend logic
│   └── style.css          # Styling
│
├── client/                # Client applications
│   ├── webcam_client.py   # Webcam client
│   └── video_file_client.py  # Video file client
│
├── trainer/               # ML model training
│   ├── train_model.py     # Model training script
│   ├── video_features.py  # Feature extraction
│   └── dataset_builder.py # Dataset creation
│
├── experiments/            # Trained models
│   ├── qoe_model.pth      # PyTorch model
│   └── scaler.save        # Feature scaler
│
├── data/                  # Data files
│   ├── raw/               # Raw video files
│   └── processed/        # Processed datasets
│
├── README.md              # This file
├── requirements.txt       # Python dependencies
└── .gitignore            # Git ignore rules
```

---

## 🎨 Screenshots

### Single-Participant Dashboard
- Live video feed with QoE overlay
- Real-time metrics panel
- QoE trend graph
- Session analytics

### Multi-Participant Grid View
- Zoom-style participant grid
- Live video feeds for all participants
- QoE comparison panel
- Fairness analysis

---

## 🔬 How It Works

### QoE Prediction Pipeline

1. **Video Capture**: Webcam or video file frames
2. **Feature Extraction**: 
   - Blur (Laplacian variance)
   - Brightness (mean pixel value)
   - Contrast (standard deviation)
3. **Network Metrics**: 
   - Bandwidth measurement
   - Latency measurement
4. **ML Inference**: 
   - PyTorch neural network
   - Feature scaling
   - QoE score prediction (1-5)
5. **Post-Processing**:
   - Network-aware adjustment
   - Quality label assignment
   - Alert generation

### Multi-Participant Fairness Analysis

- **QoE Variance**: Measures spread of QoE scores
- **Best/Worst Identification**: Finds quality extremes
- **Imbalance Detection**: Alerts when variance > threshold
- **Heterogeneous Network Support**: Handles different network conditions per participant

---

## 🐛 Troubleshooting

### Webcam Not Working
- Check browser permissions
- Ensure no other app is using the webcam
- Try a different browser

### Server Connection Failed
- Verify server is running on port 8000
- Check firewall settings
- Ensure WebSocket support in browser

### Low QoE Scores
- Check lighting conditions
- Ensure stable network connection
- Verify webcam quality

### No Participants Showing
- Check WebSocket connection
- Verify participant_id is correct
- Check server logs for errors

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 🙏 Acknowledgments

- **PyTorch** - Deep learning framework
- **FastAPI** - Modern web framework
- **OpenCV** - Computer vision library
- **Chart.js** - Beautiful charts

---

## 📧 Contact

For questions or support, please open an issue on GitHub.

---

<div align="center">

**Made with ❤️ for better video conferencing experiences**

⭐ Star this repo if you find it helpful!

</div>
