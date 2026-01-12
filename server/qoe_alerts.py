"""
QoE Alert Generation module for detecting quality degradation events.

This module monitors QoE metrics and network conditions to generate
real-time alerts when quality issues are detected.
"""

from typing import List, Dict, Optional
from datetime import datetime
import time


class QoEAlertManager:
    """
    Manages QoE degradation detection and alert generation.
    
    This class tracks QoE values over time and network conditions
    to detect quality issues and generate appropriate alerts.
    """
    
    def __init__(self, 
                 qoe_threshold: float = 2.5,
                 qoe_duration_seconds: float = 3.0,
                 bandwidth_threshold_mbps: float = 5.0,
                 latency_threshold_ms: float = 150.0):
        """
        Initialize the alert manager with thresholds.
        
        Args:
            qoe_threshold: QoE score below which degradation is detected
            qoe_duration_seconds: Duration (seconds) of poor QoE to trigger alert
            bandwidth_threshold_mbps: Bandwidth below which alert is triggered
            latency_threshold_ms: Latency above which alert is triggered
        """
        self.qoe_threshold = qoe_threshold
        self.qoe_duration_seconds = qoe_duration_seconds
        self.bandwidth_threshold = bandwidth_threshold_mbps
        self.latency_threshold = latency_threshold_ms
        
        # Track QoE history for duration-based detection
        self.qoe_history: List[tuple] = []  # List of (timestamp, qoe_value)
        self.active_alerts: List[Dict] = []
        self.alert_id_counter = 0
    
    def update(self, qoe: float, bandwidth: float, latency: float) -> List[Dict]:
        """
        Update metrics and check for new alerts.
        
        Args:
            qoe: Current QoE score
            bandwidth: Current bandwidth in Mbps
            latency: Current latency in milliseconds
            
        Returns:
            List of active alerts (new and existing)
        """
        current_time = time.time()
        
        # Add current QoE to history
        self.qoe_history.append((current_time, qoe))
        
        # Clean old history (keep only last 10 seconds)
        cutoff_time = current_time - 10.0
        self.qoe_history = [(t, v) for t, v in self.qoe_history if t > cutoff_time]
        
        # Clear resolved alerts
        self.active_alerts = [a for a in self.active_alerts if not a.get("resolved", False)]
        
        # Check for QoE degradation
        qoe_alert = self._check_qoe_degradation(current_time, qoe)
        if qoe_alert:
            self._add_alert(qoe_alert)
        
        # Check for low bandwidth
        if bandwidth < self.bandwidth_threshold:
            bandwidth_alert = {
                "type": "low_bandwidth",
                "severity": "warning",
                "message": f"Low bandwidth detected: {bandwidth:.1f} Mbps",
                "timestamp": current_time,
                "bandwidth": bandwidth
            }
            self._add_alert(bandwidth_alert)
        else:
            # Resolve low bandwidth alerts if bandwidth is now good
            self._resolve_alerts("low_bandwidth")
        
        # Check for high latency
        if latency > self.latency_threshold:
            latency_alert = {
                "type": "high_latency",
                "severity": "warning",
                "message": f"High latency detected: {latency:.0f} ms",
                "timestamp": current_time,
                "latency": latency
            }
            self._add_alert(latency_alert)
        else:
            # Resolve high latency alerts if latency is now good
            self._resolve_alerts("high_latency")
        
        return self.active_alerts
    
    def _check_qoe_degradation(self, current_time: float, current_qoe: float) -> Optional[Dict]:
        """
        Check if QoE has been below threshold for the required duration.
        
        Args:
            current_time: Current timestamp
            current_qoe: Current QoE value
            
        Returns:
            Alert dictionary if degradation detected, None otherwise
        """
        if current_qoe >= self.qoe_threshold:
            # QoE is good, resolve any active QoE alerts
            self._resolve_alerts("qoe_degradation")
            return None
        
        # Check if we have enough history with poor QoE
        poor_qoe_count = sum(1 for _, qoe in self.qoe_history if qoe < self.qoe_threshold)
        time_span = current_time - self.qoe_history[0][0] if self.qoe_history else 0
        
        # Estimate if we've had poor QoE for the required duration
        # (assuming ~20 FPS, so each entry is ~0.05 seconds)
        estimated_duration = poor_qoe_count * 0.05
        
        if estimated_duration >= self.qoe_duration_seconds:
            # Check if we already have an active QoE alert
            existing = any(a.get("type") == "qoe_degradation" and not a.get("resolved", False) 
                          for a in self.active_alerts)
            if not existing:
                return {
                    "type": "qoe_degradation",
                    "severity": "error",
                    "message": f"Call quality degrading (QoE: {current_qoe:.2f})",
                    "timestamp": current_time,
                    "qoe": current_qoe
                }
        
        return None
    
    def _add_alert(self, alert: Dict):
        """
        Add a new alert or update existing one.
        
        Args:
            alert: Alert dictionary to add
        """
        # Check if alert of this type already exists
        existing = next((a for a in self.active_alerts 
                         if a.get("type") == alert.get("type") and not a.get("resolved", False)), 
                        None)
        
        if existing:
            # Update existing alert
            existing.update(alert)
            existing["last_updated"] = alert["timestamp"]
        else:
            # Add new alert
            alert["id"] = self.alert_id_counter
            self.alert_id_counter += 1
            alert["created_at"] = alert["timestamp"]
            self.active_alerts.append(alert)
    
    def _resolve_alerts(self, alert_type: str):
        """
        Mark alerts of a specific type as resolved.
        
        Args:
            alert_type: Type of alert to resolve
        """
        for alert in self.active_alerts:
            if alert.get("type") == alert_type and not alert.get("resolved", False):
                alert["resolved"] = True
                alert["resolved_at"] = time.time()
    
    def get_active_alerts(self) -> List[Dict]:
        """
        Get all currently active (non-resolved) alerts.
        
        Returns:
            List of active alert dictionaries
        """
        return [a for a in self.active_alerts if not a.get("resolved", False)]
    
    def clear_all(self):
        """Clear all alerts and history."""
        self.qoe_history = []
        self.active_alerts = []

