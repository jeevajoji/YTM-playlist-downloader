"""
Performance tracking and metrics for ytmusic-downloader.
"""

import time
import threading
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from collections import defaultdict

@dataclass
class DownloadMetrics:
    """Track metrics for individual downloads."""
    track_name: str
    start_time: float = field(default_factory=time.time)
    end_time: Optional[float] = None
    file_size: int = 0
    success: bool = False
    error_type: Optional[str] = None
    download_speed: float = 0.0  # bytes per second
    
    @property
    def duration(self) -> float:
        """Get download duration in seconds."""
        if self.end_time:
            return self.end_time - self.start_time
        return time.time() - self.start_time
    
    @property
    def speed_mbps(self) -> float:
        """Get download speed in Mbps."""
        if self.duration > 0 and self.file_size > 0:
            return (self.file_size * 8) / (self.duration * 1000000)  # Convert to Mbps
        return 0.0

@dataclass 
class SessionMetrics:
    """Track overall session metrics."""
    start_time: float = field(default_factory=time.time)
    total_tracks: int = 0
    completed_tracks: int = 0
    failed_tracks: int = 0
    skipped_tracks: int = 0
    total_bytes: int = 0
    error_counts: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    failed_files: List[str] = field(default_factory=list)
    download_metrics: List[DownloadMetrics] = field(default_factory=list)
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate as percentage."""
        if self.total_tracks == 0:
            return 0.0
        return (self.completed_tracks / self.total_tracks) * 100
    
    @property
    def average_speed_mbps(self) -> float:
        """Calculate average download speed in Mbps."""
        successful_downloads = [m for m in self.download_metrics if m.success and m.file_size > 0]
        if not successful_downloads:
            return 0.0
        return sum(m.speed_mbps for m in successful_downloads) / len(successful_downloads)
    
    @property
    def eta_seconds(self) -> float:
        """Estimate time remaining in seconds."""
        if self.completed_tracks == 0:
            return 0.0
        
        elapsed = time.time() - self.start_time
        remaining_tracks = self.total_tracks - self.completed_tracks - self.skipped_tracks
        
        if remaining_tracks <= 0:
            return 0.0
            
        avg_time_per_track = elapsed / self.completed_tracks
        return remaining_tracks * avg_time_per_track

class PerformanceTracker:
    """Thread-safe performance tracker."""
    
    def __init__(self):
        self.session = SessionMetrics()
        self._lock = threading.Lock()
    
    def start_session(self, total_tracks: int):
        """Initialize a new download session."""
        with self._lock:
            self.session = SessionMetrics()
            self.session.total_tracks = total_tracks
            self.session.start_time = time.time()
    
    def start_download(self, track_name: str) -> DownloadMetrics:
        """Start tracking a new download."""
        metric = DownloadMetrics(track_name=track_name)
        with self._lock:
            self.session.download_metrics.append(metric)
        return metric
    
    def complete_download(self, metric: DownloadMetrics, file_size: int, success: bool, error_type: str = None):
        """Mark a download as completed."""
        with self._lock:
            metric.end_time = time.time()
            metric.file_size = file_size
            metric.success = success
            metric.error_type = error_type
            
            if success:
                self.session.completed_tracks += 1
                self.session.total_bytes += file_size
            else:
                self.session.failed_tracks += 1
                self.session.failed_files.append(metric.track_name)
                if error_type:
                    self.session.error_counts[error_type] += 1
    
    def skip_download(self, track_name: str):
        """Mark a download as skipped."""
        with self._lock:
            self.session.skipped_tracks += 1
    
    def get_current_stats(self) -> dict:
        """Get current session statistics."""
        with self._lock:
            return {
                'total_tracks': self.session.total_tracks,
                'completed': self.session.completed_tracks,
                'failed': self.session.failed_tracks,
                'skipped': self.session.skipped_tracks,
                'success_rate': self.session.success_rate,
                'average_speed_mbps': self.session.average_speed_mbps,
                'eta_seconds': self.session.eta_seconds,
                'total_mb': self.session.total_bytes / (1024 * 1024),
                'error_counts': dict(self.session.error_counts),
                'failed_files': self.session.failed_files.copy()
            }
    
    def get_failed_files(self) -> List[str]:
        """Get list of failed download filenames."""
        with self._lock:
            return self.session.failed_files.copy()

# Global tracker instance
tracker = PerformanceTracker()