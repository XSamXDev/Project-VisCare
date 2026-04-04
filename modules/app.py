"""Main application controller"""

import time
import threading
import tkinter as tk
from modules import config
from modules.timer import TimerService
from modules.main_window import MainWindow
from modules.break_manager import BreakWindowManager


class EyeCareApp:
    """Main application controller"""
    
    def __init__(self):
        """Initialize the application"""
        self.timer_service = TimerService(config.WORK_DURATION, config.BREAK_DURATION)
        self.main_window = MainWindow(self._on_timer_start, self._on_timer_stop)
        self.root = self.main_window.show()
        self.break_manager = BreakWindowManager(self.root, self.timer_service)
        
        self.cycles_completed = 0
        self.session_start = None
        self.timer_thread = None
        
    def _on_timer_start(self):
        """Called when user clicks START"""
        self.timer_service.start_work()
        
        if self.session_start is None:
            self.session_start = time.time()
        
        # Start work timer thread
        self.timer_thread = threading.Thread(target=self._work_timer_loop, daemon=True)
        self.timer_thread.start()
        
        # Start UI update loop
        self._update_ui()
    
    def _on_timer_stop(self):
        """Called when user clicks STOP"""
        self.timer_service.stop()
    
    def _work_timer_loop(self):
        """Timer loop for work phase"""
        start_time = time.time()
        while self.timer_service.is_running and not self.timer_service.in_break:
            elapsed = time.time() - start_time
            self.timer_service.work_timer = max(0, self.timer_service.work_duration - int(elapsed))
            
            if self.timer_service.work_timer <= 0:
                # Work time complete
                self.timer_service.work_timer = 0
                self.root.after(0, self._start_break)
                break
            
            time.sleep(0.1)
    
    def _update_ui(self):
        """Update UI during work phase"""
        if self.timer_service.is_running and not self.timer_service.in_break:
            # Update timer display
            time_str = self.timer_service.get_work_time_formatted()
            self.main_window.update_timer_display(time_str)
            
            # Update progress
            progress = self.timer_service.get_progress_percentage()
            self.main_window.update_progress(progress)
            
            # Update session time
            if self.session_start:
                session_mins = int((time.time() - self.session_start) / 60)
                self.main_window.update_session_time(session_mins)
            
            # Schedule next update
            self.root.after(100, self._update_ui)
    
    def _start_break(self):
        """Start break phase"""
        self.timer_service.start_break()
        self.break_manager.create_break_window(self._complete_break)
    
    def _complete_break(self):
        """Complete break and prepare for next cycle"""
        self.break_manager.close_break_window()
        
        self.cycles_completed += 1
        self.main_window.update_cycles(self.cycles_completed)
        
        # Update UI
        self.main_window.status_label.config(
            text="✓ Break completed! Starting next cycle...",
            fg=config.COLOR_SUCCESS
        )
        
        # Automatically start next cycle
        self.root.after(1000, self._start_next_cycle_auto)
    
    def _start_next_cycle_auto(self):
        """Automatically start the next cycle without user interaction"""
        # Reset and start timer for next work session
        self.timer_service.start_work()
        
        # Update UI
        self.main_window.start_btn.config(state=tk.DISABLED, bg=config.COLOR_SUCCESS)
        self.main_window.start_btn.config(fg=config.COLOR_DARK_BG)
        self.main_window.stop_btn.config(state=tk.NORMAL, bg=config.COLOR_DANGER)
        self.main_window.stop_btn.config(fg="white")
        self.main_window.status_label.config(
            text="✓ Working... Keep looking away!",
            fg=config.COLOR_TEXT_PRIMARY
        )
        
        # Start work timer thread
        self.timer_thread = threading.Thread(target=self._work_timer_loop, daemon=True)
        self.timer_thread.start()
        
        # Start UI update loop
        self._update_ui()
    
    def run(self):
        """Start the application"""
        self.root.mainloop()
    
    def on_closing(self):
        """Handle window closing"""
        self.timer_service.stop()
        self.break_manager.close_break_window()
        self.main_window.close()


def main():
    """Main entry point"""
    
    try:
        print("🚀 Starting 20-20-20 Eye Care Application...")
        print("=" * 55)
        
        app = EyeCareApp()
        
        # Handle window close
        def on_window_close():
            app.on_closing()
        
        app.root.protocol("WM_DELETE_WINDOW", on_window_close)
        app.run()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        import sys
        sys.exit(1)


if __name__ == "__main__":
    main()
