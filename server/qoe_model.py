"""
QoE Model module for loading and using the trained PyTorch neural network.

This module handles model loading, feature scaling, and QoE prediction
for real-time video quality assessment.
"""

import torch
import numpy as np
import joblib
from typing import Dict


class QoEModel:
    """
    Wrapper class for the QoE prediction neural network model.
    
    This class handles model loading, feature scaling, and prediction.
    The model predicts QoE scores on a scale of 1-5 (MOS-style).
    """
    
    def __init__(self, model_path: str = "./experiments/qoe_model.pth", 
                 scaler_path: str = "./experiments/scaler.save"):
        """
        Initialize the QoE model and scaler.
        
        Args:
            model_path: Path to the trained PyTorch model file
            scaler_path: Path to the feature scaler file
        """
        self.model = self._load_model(model_path)
        self.scaler = joblib.load(scaler_path)
    
    def _load_model(self, model_path: str) -> torch.nn.Module:
        """
        Load the trained PyTorch model.
        
        Args:
            model_path: Path to the model file
            
        Returns:
            Loaded and evaluated PyTorch model
        """
        class QoENetwork(torch.nn.Module):
            """Neural network architecture for QoE prediction."""
            def __init__(self, input_dim=3):
                super().__init__()
                self.net = torch.nn.Sequential(
                    torch.nn.Linear(input_dim, 16),
                    torch.nn.ReLU(),
                    torch.nn.Linear(16, 8),
                    torch.nn.ReLU(),
                    torch.nn.Linear(8, 1)
                )
            
            def forward(self, x):
                return self.net(x)
        
        model = QoENetwork(input_dim=3)
        model.load_state_dict(torch.load(model_path))
        model.eval()
        return model
    
    def predict(self, video_features: Dict[str, float], 
                bandwidth: float, latency: float) -> float:
        """
        Predict QoE score from video features and network metrics.
        
        Args:
            video_features: Dictionary with 'blur', 'brightness', 'contrast'
            bandwidth: Network bandwidth in Mbps
            latency: Network latency in milliseconds
            
        Returns:
            QoE score (1-5 scale)
        """
        # Prepare feature vector: [blur, brightness, contrast]
        X_video = np.array([[video_features["blur"], 
                           video_features["brightness"], 
                           video_features["contrast"]]])
        X_video = self.scaler.transform(X_video)
        
        # Get base QoE prediction from video features
        with torch.no_grad():
            qoe_base = self.model(torch.tensor(X_video, dtype=torch.float32)).item()
        
        # Apply network-aware adjustment to QoE score
        # Normalize network metrics:
        # - Bandwidth: divide by 100 (assuming typical range 0-100 Mbps)
        # - Latency: divide by 1000 (assuming typical range 0-1000 ms)
        normalized_bandwidth = bandwidth / 100.0
        normalized_latency = latency / 1000.0
        
        # Simple heuristic: good network conditions boost QoE, poor conditions reduce it
        # This is a temporary approach until model is retrained with network features
        network_factor = 1.0
        if normalized_bandwidth < 0.1:  # < 10 Mbps
            network_factor -= 0.3
        elif normalized_bandwidth < 0.5:  # < 50 Mbps
            network_factor -= 0.1
        elif normalized_bandwidth > 1.0:  # > 100 Mbps
            network_factor += 0.1
        
        if normalized_latency > 0.1:  # > 100 ms
            network_factor -= 0.2
        elif normalized_latency > 0.05:  # > 50 ms
            network_factor -= 0.1
        
        qoe = qoe_base * network_factor
        qoe = float(np.clip(qoe, 1, 5))
        
        return qoe


def get_qoe_label(qoe_score: float) -> str:
    """
    Convert numeric QoE score to human-readable quality label.
    
    Args:
        qoe_score: QoE score (1-5)
        
    Returns:
        Quality label string
    """
    if qoe_score >= 4.0:
        return "Excellent"
    elif qoe_score >= 3.0:
        return "Good"
    elif qoe_score >= 2.0:
        return "Fair"
    else:
        return "Poor"

