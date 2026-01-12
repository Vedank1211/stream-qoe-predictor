"""
Participant Manager module for multi-participant QoE monitoring.

This module maintains per-participant state including QoE history,
session analytics, alerts, and network metrics for distributed clients
in a video conferencing scenario.
"""

from typing import Dict, Optional
from server.qoe_alerts import QoEAlertManager
from server.session_analytics import SessionAnalytics


class ParticipantState:
    """
    Maintains state for a single participant in a multi-participant session.
    
    Each participant has independent:
    - QoE tracking and alerts
    - Session analytics
    - Network metrics
    - Frame processing state
    """
    
    def __init__(self, participant_id: str):
        """
        Initialize participant state.
        
        Args:
            participant_id: Unique identifier for this participant
        """
        self.participant_id = participant_id
        self.alert_manager = QoEAlertManager()
        self.session_analytics = SessionAnalytics()
        
        # Current metrics
        self.current_qoe: Optional[float] = None
        self.current_label: Optional[str] = None
        self.current_bandwidth: float = 50.0  # Default fallback
        self.current_latency: float = 20.0  # Default fallback
        self.current_frame: Optional[str] = None  # Base64 encoded frame
        
        # Frame processing state
        self.frame_count = 0
        self.last_update_time: Optional[float] = None


class ParticipantManager:
    """
    Centralized manager for all participants in a multi-participant session.
    
    This class tracks QoE state across heterogeneous network conditions
    and distributed clients, enabling fairness analysis and QoE disparity detection.
    """
    
    def __init__(self):
        """Initialize the participant manager."""
        self.participants: Dict[str, ParticipantState] = {}
    
    def get_or_create_participant(self, participant_id: str) -> ParticipantState:
        """
        Get existing participant state or create new one.
        
        Args:
            participant_id: Unique identifier for the participant
            
        Returns:
            ParticipantState instance
        """
        if participant_id not in self.participants:
            self.participants[participant_id] = ParticipantState(participant_id)
            print(f"📊 New participant registered: {participant_id}")
        return self.participants[participant_id]
    
    def update_participant(self, participant_id: str, qoe: float, label: str,
                          bandwidth: float, latency: float) -> Dict:
        """
        Update participant metrics and get current state.
        
        Args:
            participant_id: Unique identifier
            qoe: Current QoE score
            label: QoE quality label
            bandwidth: Current bandwidth in Mbps
            latency: Current latency in ms
            
        Returns:
            Dictionary with participant's current state
        """
        participant = self.get_or_create_participant(participant_id)
        
        # Update current metrics
        participant.current_qoe = qoe
        participant.current_label = label
        participant.current_bandwidth = bandwidth
        participant.current_latency = latency
        participant.frame_count += 1
        import time
        participant.last_update_time = time.time()
        
        # Update session analytics
        participant.session_analytics.update(qoe)
        session_stats = participant.session_analytics.get_stats()
        
        # Update alerts
        alerts = participant.alert_manager.update(qoe, bandwidth, latency)
        
        return {
            "qoe": round(qoe, 2),
            "label": label,
            "bandwidth": round(bandwidth, 2),
            "latency": round(latency, 2),
            "alerts": alerts,
            "session_stats": session_stats
        }
    
    def get_all_participants_data(self) -> Dict[str, Dict]:
        """
        Get current state for all active participants.
        
        Returns:
            Dictionary mapping participant_id to their current state
        """
        result = {}
        for participant_id, participant in self.participants.items():
            if participant.current_qoe is not None:
                result[participant_id] = {
                    "qoe": round(participant.current_qoe, 2),
                    "label": participant.current_label,
                    "bandwidth": round(participant.current_bandwidth, 2),
                    "latency": round(participant.current_latency, 2),
                    "alerts": participant.alert_manager.get_active_alerts(),
                    "session_stats": participant.session_analytics.get_stats()
                }
        return result
    
    def remove_participant(self, participant_id: str):
        """
        Remove a participant from tracking.
        
        Args:
            participant_id: Unique identifier to remove
        """
        if participant_id in self.participants:
            del self.participants[participant_id]
            print(f"🗑️  Participant removed: {participant_id}")
    
    def get_active_participant_ids(self) -> list:
        """
        Get list of all active participant IDs.
        
        Returns:
            List of participant IDs
        """
        return list(self.participants.keys())
