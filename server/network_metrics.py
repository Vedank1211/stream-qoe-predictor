"""
Network metrics utility module for real-time bandwidth and latency measurement.

This module provides lightweight network condition monitoring that can be
integrated into QoE prediction models. Results are cached to avoid excessive
computation during high-frequency frame processing.
"""

import time
import subprocess
import socket
import platform
from typing import Tuple, Optional


# Cache for network metrics to avoid frequent heavy operations
_cache = {
    "bandwidth_mbps": None,
    "latency_ms": None,
    "last_update": 0,
}
CACHE_TTL = 5.0  # Cache results for 5 seconds


def measure_latency(host: str = "8.8.8.8", timeout: float = 2.0) -> Optional[float]:
    """
    Measure network latency using socket-based ping (lightweight).
    
    Args:
        host: Target hostname or IP address (default: Google DNS)
        timeout: Maximum time to wait for response in seconds
        
    Returns:
        Latency in milliseconds, or None if measurement fails
    """
    try:
        # Use socket-based approach for cross-platform compatibility
        start = time.time()
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        
        # Try to connect to a common port (53 for DNS)
        result = sock.connect_ex((host, 53))
        sock.close()
        
        if result == 0:
            elapsed_ms = (time.time() - start) * 1000
            return round(elapsed_ms, 2)
        else:
            return None
    except Exception as e:
        print(f"⚠️  Latency measurement failed: {e}")
        return None


def measure_bandwidth_speedtest() -> Optional[float]:
    """
    Measure download bandwidth using speedtest-cli.
    
    Note: This is a heavier operation and should be cached.
    Requires 'speedtest-cli' package: pip install speedtest-cli
    
    Returns:
        Download bandwidth in Mbps, or None if measurement fails
    """
    try:
        import speedtest
        
        st = speedtest.Speedtest()
        st.get_best_server()
        # Measure download speed (in bits per second)
        download_speed_bps = st.download()
        # Convert to Mbps
        download_speed_mbps = download_speed_bps / 1_000_000
        return round(download_speed_mbps, 2)
    except ImportError:
        print("⚠️  speedtest module not installed. Install with: pip install speedtest-cli")
        return None
    except Exception as e:
        print(f"⚠️  Bandwidth measurement failed: {e}")
        return None


def measure_bandwidth_lightweight() -> Optional[float]:
    """
    Lightweight bandwidth estimation using a small download test.
    
    This is a fallback method that doesn't require speedtest-cli.
    It downloads a small file and estimates bandwidth.
    
    Returns:
        Estimated bandwidth in Mbps, or None if measurement fails
    """
    try:
        import urllib.request
        import urllib.error
        
        # Use a small test file (e.g., Google's favicon or a small CDN resource)
        test_url = "https://www.google.com/favicon.ico"
        start_time = time.time()
        
        with urllib.request.urlopen(test_url, timeout=3) as response:
            data = response.read()
            elapsed = time.time() - start_time
            
            if elapsed > 0:
                # Calculate bandwidth: (bytes * 8 bits/byte) / time in seconds / 1e6 for Mbps
                size_bytes = len(data)
                bandwidth_mbps = (size_bytes * 8) / elapsed / 1_000_000
                return round(bandwidth_mbps, 2)
            return None
    except Exception as e:
        print(f"⚠️  Lightweight bandwidth measurement failed: {e}")
        return None


def get_network_metrics(
    use_speedtest: bool = True,
    latency_host: str = "8.8.8.8"
) -> Tuple[float, float]:
    """
    Get current network metrics (bandwidth and latency) with caching.
    
    This function caches results for CACHE_TTL seconds to avoid excessive
    network operations during high-frequency frame processing.
    
    Args:
        use_speedtest: If True, use speedtest-cli (more accurate but heavier).
                      If False, use lightweight estimation.
        latency_host: Hostname/IP for latency measurement
        
    Returns:
        Tuple of (bandwidth_mbps, latency_ms)
        Falls back to last known values if measurement fails.
    """
    current_time = time.time()
    
    # Check if cache is still valid
    if (
        _cache["last_update"] > 0
        and (current_time - _cache["last_update"]) < CACHE_TTL
        and _cache["bandwidth_mbps"] is not None
        and _cache["latency_ms"] is not None
    ):
        return _cache["bandwidth_mbps"], _cache["latency_ms"]
    
    # Measure bandwidth
    if use_speedtest:
        bandwidth = measure_bandwidth_speedtest()
        if bandwidth is None:
            # Fallback to lightweight method
            bandwidth = measure_bandwidth_lightweight()
    else:
        bandwidth = measure_bandwidth_lightweight()
    
    # Measure latency
    latency = measure_latency(host=latency_host)
    
    # Update cache with new values (or keep old ones if measurement failed)
    if bandwidth is not None:
        _cache["bandwidth_mbps"] = bandwidth
    if latency is not None:
        _cache["latency_ms"] = latency
    
    # If we got at least one new measurement, update timestamp
    if bandwidth is not None or latency is not None:
        _cache["last_update"] = current_time
    
    # Return cached values (with fallbacks)
    final_bandwidth = _cache["bandwidth_mbps"] if _cache["bandwidth_mbps"] is not None else 50.0  # Default: 50 Mbps
    final_latency = _cache["latency_ms"] if _cache["latency_ms"] is not None else 20.0  # Default: 20 ms
    
    return final_bandwidth, final_latency

