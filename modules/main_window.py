"""Main UI window component"""

import tkinter as tk
import time
from modules import config
from modules.ui_factory import UIFactory


class MainWindow:
    """Main application window"""
    
    def __init__(self, on_start, on_stop):
        """
        Initialize main window
        
        Args:
            on_start: Callback for start button
            on_stop: Callback for stop button
        """
        self.root = tk.Tk()
        self.root.title("20-20-20 Eye Care Assistant")
        self.root.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        self.root.configure(bg=config.COLOR_DARK_BG)
        
        self.on_start = on_start
        self.on_stop = on_stop
        
        # UI components
        self.timer_label = None
        self.status_label = None
        self.progress = None
        self.cycles_label = None
        self.session_label = None
        self.start_btn = None
        self.stop_btn = None
        self.session_start_time = None
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup UI components"""
        # Header
        UIFactory.create_header(self.root, "👁️ 20-20-20 Eye Care Assistant")
        
        # Content frame
        content_frame = tk.Frame(self.root, bg=config.COLOR_DARK_BG)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=15)
        
        # Timer card
        _, self.timer_label = UIFactory.create_timer_card(content_frame)
        
        # Status label
        self.status_label = UIFactory.create_status_label(
            content_frame,
            "⏱️ Ready to start - Click START button"
        )
        
        # Progress bar
        self.progress = UIFactory.create_progress_bar(content_frame)
        
        # Stats
        _, self.cycles_label, self.session_label = UIFactory.create_stats_frame(content_frame)
        
        # Control buttons
        _, self.start_btn, self.stop_btn = UIFactory.create_control_buttons(
            content_frame, self._on_start_clicked, self._on_stop_clicked
        )
        
        # Footer
        UIFactory.create_footer(
            self.root,
            "💡 Every 20 mins, look 20 feet away for 20 seconds"
        )
        
        # Prevent window closing
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _on_closing(self):
        """Handle window closing"""
        self.close()
    
    def _on_start_clicked(self):
        """Handle start button click"""
        self.start_btn.config(state=tk.DISABLED, bg=config.COLOR_SUCCESS)
        self.start_btn.config(fg=config.COLOR_DARK_BG)
        self.stop_btn.config(state=tk.NORMAL, bg=config.COLOR_DANGER)
        self.stop_btn.config(fg="white")
        self.status_label.config(text="🎯 Focus mode - Work in progress...", fg=config.COLOR_SUCCESS)
        self.session_start_time = time.time()
        self.on_start()
    
    def _on_stop_clicked(self):
        """Handle stop button click"""
        self.start_btn.config(state=tk.NORMAL, bg=config.COLOR_SUCCESS)
        self.start_btn.config(fg=config.COLOR_DARK_BG)
        self.stop_btn.config(state=tk.DISABLED, bg=config.COLOR_DANGER)
        self.stop_btn.config(fg="white")
        self.status_label.config(text="⏸️ Timer stopped - Click START to resume", fg=config.COLOR_TEXT_PRIMARY)
        self.timer_label.config(text="20:00", fg=config.COLOR_SUCCESS)
        self.progress['value'] = 0
        self.on_stop()
    
    def update_timer_display(self, time_str):
        """Update timer display"""
        self.timer_label.config(text=time_str)
    
    def update_progress(self, value):
        """Update progress bar"""
        self.progress['value'] = value
    
    def update_session_time(self, minutes):
        """Update session time display"""
        self.session_label.config(text=f"⏰ Session: {minutes} min")
    
    def update_cycles(self, count):
        """Update cycles display"""
        self.cycles_label.config(text=f"🔄 Cycles: {count}")
    
    def show(self):
        """Show the window"""
        return self.root
    
    def close(self):
        """Close the window"""
        try:
            self.root.destroy()
        except:
            pass
