"""Timer management service"""

import time
import threading


class TimerService:
    """Manages work and break timers"""
    
    def __init__(self, work_duration, break_duration):
        """
        Initialize timer service
        
        Args:
            work_duration: Duration of work timer in seconds
            break_duration: Duration of break timer in seconds
        """
        self.work_duration = work_duration
        self.break_duration = break_duration
        self.work_timer = work_duration
        self.break_timer = 0
        self.is_running = False
        self.in_break = False
        self.timer_paused = False
        
    def start_work(self):
        """Start work timer"""
        self.is_running = True
        self.in_break = False
        self.work_timer = self.work_duration
        self.timer_paused = False
        
    def start_break(self):
        """Start break timer"""
        self.in_break = True
        self.break_timer = self.break_duration
        self.is_running = False
        self.timer_paused = False
        
    def stop(self):
        """Stop all timers"""
        self.is_running = False
        self.in_break = False
        self.work_timer = self.work_duration
        self.timer_paused = False
        
    def pause_break_timer(self):
        """Pause break timer"""
        self.timer_paused = True
        
    def resume_break_timer(self):
        """Resume break timer"""
        self.timer_paused = False
        
    def get_work_time_formatted(self):
        """
        Get formatted work time (MM:SS)
        
        Returns:
            Formatted time string
        """
        mins = self.work_timer // 60
        secs = self.work_timer % 60
        return f"{mins:02d}:{secs:02d}"
    
    def get_progress_percentage(self):
        """
        Get work timer progress as percentage
        
        Returns:
            Progress percentage (0-100)
        """
        if self.work_duration == 0:
            return 0
        return ((self.work_duration - self.work_timer) / self.work_duration) * 100
