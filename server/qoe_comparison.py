"""
QoE Comparison module for fairness analysis across participants.

This module analyzes QoE distribution across multiple participants
to detect quality imbalances and fairness issues in video conferencing.
"""

from typing import Dict, Optional, Tuple
import statistics


class QoEComparison:
    """
    Analyzes QoE fairness and disparity across multiple participants.
    
    This class computes comparison metrics including:
    - Best and worst QoE participants
    - QoE variance across participants
    - Imbalance detection
    """
    
    def __init__(self, variance_threshold: float = 1.5):
        """
        Initialize QoE comparison analyzer.
        
        Args:
            variance_threshold: QoE variance threshold for imbalance detection
        """
        self.variance_threshold = variance_threshold
    
    def analyze(self, participants_data: Dict[str, Dict]) -> Dict:
        """
        Analyze QoE distribution across participants.
        
        Args:
            participants_data: Dictionary mapping participant_id to their QoE data
                              Each entry should have a "qoe" key with numeric value
            
        Returns:
            Dictionary with comparison metrics:
            - best_user: Participant ID with highest QoE
            - worst_user: Participant ID with lowest QoE
            - qoe_variance: Variance in QoE scores
            - qoe_mean: Average QoE across participants
            - imbalance_detected: Boolean indicating if variance exceeds threshold
            - imbalance_message: Human-readable message if imbalance detected
        """
        if not participants_data:
            return {
                "best_user": None,
                "worst_user": None,
                "qoe_variance": 0.0,
                "qoe_mean": 0.0,
                "imbalance_detected": False,
                "imbalance_message": None
            }
        
        # Extract QoE scores
        qoe_scores = {pid: data["qoe"] for pid, data in participants_data.items() 
                     if "qoe" in data and data["qoe"] is not None}
        
        if not qoe_scores:
            return {
                "best_user": None,
                "worst_user": None,
                "qoe_variance": 0.0,
                "qoe_mean": 0.0,
                "imbalance_detected": False,
                "imbalance_message": None
            }
        
        # Find best and worst participants
        best_user = max(qoe_scores.items(), key=lambda x: x[1])[0]
        worst_user = min(qoe_scores.items(), key=lambda x: x[1])[0]
        
        # Calculate statistics
        qoe_values = list(qoe_scores.values())
        qoe_mean = statistics.mean(qoe_values)
        
        # Calculate variance (population variance)
        if len(qoe_values) > 1:
            qoe_variance = statistics.variance(qoe_values)
        else:
            qoe_variance = 0.0
        
        # Check for imbalance
        imbalance_detected = qoe_variance > self.variance_threshold
        imbalance_message = None
        
        if imbalance_detected:
            imbalance_message = (
                f"QoE imbalance detected across participants. "
                f"Variance: {qoe_variance:.2f} (threshold: {self.variance_threshold:.2f}). "
                f"Best: {best_user} ({qoe_scores[best_user]:.2f}), "
                f"Worst: {worst_user} ({qoe_scores[worst_user]:.2f})"
            )
        
        return {
            "best_user": best_user,
            "worst_user": worst_user,
            "qoe_variance": round(qoe_variance, 2),
            "qoe_mean": round(qoe_mean, 2),
            "imbalance_detected": imbalance_detected,
            "imbalance_message": imbalance_message
        }
