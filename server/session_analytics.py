"""
Session Analytics module for tracking QoE metrics over a video call session.

This module tracks session-level statistics including average QoE,
minimum QoE, and duration of poor quality periods.
"""

from typing import List, Dict, Optional
import time


class SessionAnalytics:
    """
    Tracks session-level QoE analytics for a video call.
    
    This class maintains statistics about the entire session including
    average QoE, minimum QoE, and poor quality duration.
    """
    
    def __init__(self):
        """Initialize a new session analytics tracker."""
        self.session_start_time = time.time()
        self.qoe_values: List[float] = []
        self.poor_quality_start: Optional[float] = None
        self.poor_quality_duration = 0.0
        self.poor_quality_threshold = 2.5
        
    def update(self, qoe: float):
        """
        Update session analytics with a new QoE value.
        
        Args:
            qoe: Current QoE score (1-5)
        """
        self.qoe_values.append(qoe)
        
        # Track poor quality periods
        if qoe < self.poor_quality_threshold:
            if self.poor_quality_start is None:
                # Start tracking a poor quality period
                self.poor_quality_start = time.time()
        else:
            if self.poor_quality_start is not None:
                # End of poor quality period
                duration = time.time() - self.poor_quality_start
                self.poor_quality_duration += duration
                self.poor_quality_start = None
    
    def get_stats(self) -> Dict:
        """
        Get current session statistics.
        
        Returns:
            Dictionary with session statistics:
            - average_qoe: Average QoE for the session
            - min_qoe: Minimum QoE observed
            - max_qoe: Maximum QoE observed
            - poor_quality_duration: Total duration (seconds) of poor quality
            - session_duration: Total session duration (seconds)
            - poor_quality_percentage: Percentage of session with poor quality
        """
        if not self.qoe_values:
            return {
                "average_qoe": 0.0,
                "min_qoe": 0.0,
                "max_qoe": 0.0,
                "poor_quality_duration": 0.0,
                "session_duration": 0.0,
                "poor_quality_percentage": 0.0
            }
        
        # Calculate current poor quality duration (including ongoing period)
        current_poor_duration = self.poor_quality_duration
        if self.poor_quality_start is not None:
            current_poor_duration += time.time() - self.poor_quality_start
        
        session_duration = time.time() - self.session_start_time
        poor_quality_percentage = (current_poor_duration / session_duration * 100) if session_duration > 0 else 0.0
        
        return {
            "average_qoe": sum(self.qoe_values) / len(self.qoe_values),
            "min_qoe": min(self.qoe_values),
            "max_qoe": max(self.qoe_values),
            "poor_quality_duration": current_poor_duration,
            "session_duration": session_duration,
            "poor_quality_percentage": round(poor_quality_percentage, 1)
        }
    
    def reset(self):
        """Reset session analytics (start a new session)."""
        self.session_start_time = time.time()
        self.qoe_values = []
        self.poor_quality_start = None
        self.poor_quality_duration = 0.0

