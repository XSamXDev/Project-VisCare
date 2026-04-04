"""Main application controller"""

import time
import threading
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
        self._start_work_cycle()
    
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
                self.timer_service.work_timer = 0
                self.root.after(0, self._start_break)
                break
            
            time.sleep(0.1)
    
    def _update_ui(self):
        """Update UI during work phase"""
        if self.timer_service.is_running and not self.timer_service.in_break:
            time_str = self.timer_service.get_work_time_formatted()
            self.main_window.update_timer_display(time_str)

            progress = self.timer_service.get_progress_percentage()
            self.main_window.update_progress(progress)

            if self.session_start:
                session_mins = int((time.time() - self.session_start) / 60)
                self.main_window.update_session_time(session_mins)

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

        self.main_window.status_label.config(
            text="✓ Break completed! Starting next cycle...",
            fg=config.COLOR_SUCCESS
        )

        self.root.after(1000, self._start_next_cycle_auto)
    
    def _start_next_cycle_auto(self):
        """Automatically start the next cycle without user interaction"""
        self.main_window.set_running_state(
            "✓ Working... Keep looking away!",
            config.COLOR_TEXT_PRIMARY
        )
        self._start_work_cycle()

    def _start_work_cycle(self):
        """Start a work cycle and begin UI/timer loops."""
        self.timer_service.start_work()

        if self.session_start is None:
            self.session_start = time.time()

        self.timer_thread = threading.Thread(target=self._work_timer_loop, daemon=True)
        self.timer_thread.start()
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

        app.root.protocol("WM_DELETE_WINDOW", app.on_closing)
        app.run()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        import sys
        sys.exit(1)


if __name__ == "__main__":
    main()
