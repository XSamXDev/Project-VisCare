"""UI Components for the break window"""

import tkinter as tk
from modules import config


class BreakWindowUI:
    """Handles break window UI components"""
    
    def __init__(self, window, screen_width, screen_height):
        """
        Initialize break window UI
        
        Args:
            window: Tkinter window
            screen_width: Screen width
            screen_height: Screen height
        """
        self.window = window
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.camera_label = None
        self.detection_details = None
        self.break_timer_label = None
        self.break_status = None
        
    def setup(self):
        """Setup break window UI"""
        # Left side - Camera feed
        left_frame = tk.Frame(self.window, bg=config.COLOR_DARK_BG,
                             width=self.screen_width // 2)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        camera_header = tk.Label(
            left_frame,
            text="📸 AI Monitoring",
            font=("Segoe UI", 20, "bold"),
            fg=config.COLOR_PRIMARY,
            bg=config.COLOR_DARK_BG
        )
        camera_header.pack(pady=10)
        
        # Camera display label
        camera_card = tk.Frame(left_frame, bg=config.COLOR_CARD_ALT, relief=tk.FLAT,
                              width=660, height=500)
        camera_card.pack(pady=10, padx=20)
        camera_card.pack_propagate(False)
        
        self.camera_label = tk.Label(camera_card, bg=config.COLOR_CARD_ALT)
        self.camera_label.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Detection info
        self.detection_details = tk.Label(
            left_frame,
            text="👤 Initializing detection...",
            font=("Segoe UI", 13, "bold"),
            fg=config.COLOR_TEXT_PRIMARY,
            bg=config.COLOR_DARK_BG
        )
        self.detection_details.pack(pady=10)
        
        # Right side - Main break info
        right_frame = tk.Frame(self.window, bg=config.COLOR_DARK_BG,
                              width=self.screen_width // 2)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=40)
        
        # Center content vertically
        center_frame = tk.Frame(right_frame, bg=config.COLOR_DARK_BG)
        center_frame.pack(expand=True)
        
        # Break header
        header = tk.Label(
            center_frame,
            text="🌟 BREAK TIME 🌟",
            font=("Segoe UI", 48, "bold"),
            fg=config.COLOR_ACCENT,
            bg=config.COLOR_DARK_BG
        )
        header.pack(pady=20)
        
        # Instructions
        instructions = tk.Label(
            center_frame,
            text="Look at something 20 feet (6 meters) away\nRelax your eyes and blink naturally",
            font=("Segoe UI", 18),
            fg="#a8dadc",
            bg=config.COLOR_DARK_BG,
            justify=tk.CENTER
        )
        instructions.pack(pady=20)
        
        # Timer display
        timer_frame = tk.Frame(center_frame, bg=config.COLOR_CARD_ALT, relief=tk.FLAT)
        timer_frame.pack(pady=30, ipady=30, ipadx=60)
        
        self.break_timer_label = tk.Label(
            timer_frame,
            text="20",
            font=("Segoe UI", 100, "bold"),
            fg="#ff006e",
            bg=config.COLOR_CARD_ALT
        )
        self.break_timer_label.pack()
        
        seconds_label = tk.Label(
            timer_frame,
            text="seconds remaining",
            font=("Segoe UI", 16),
            fg=config.COLOR_TEXT_PRIMARY,
            bg=config.COLOR_CARD_ALT
        )
        seconds_label.pack(pady=5)
        
        # Status indicator
        status_card = tk.Frame(center_frame, bg=config.COLOR_CARD_ALT, relief=tk.FLAT)
        status_card.pack(pady=25, ipady=20, ipadx=40)
        
        self.break_status = tk.Label(
            status_card,
            text="✓ Perfect! Keep looking away...",
            font=("Segoe UI", 22, "bold"),
            fg=config.COLOR_SUCCESS,
            bg=config.COLOR_CARD_ALT
        )
        self.break_status.pack()
        
        # Warning text
        warning = tk.Label(
            center_frame,
            text="⚠️ Timer will PAUSE if you look at the screen",
            font=("Segoe UI", 14, "italic"),
            fg=config.COLOR_WARNING,
            bg=config.COLOR_DARK_BG
        )
        warning.pack(pady=15)
    
    def update_camera_label(self, imgtk):
        """Update camera display"""
        if self.camera_label and self.camera_label.winfo_exists():
            self.camera_label.imgtk = imgtk
            self.camera_label.configure(image=imgtk)
            self.camera_label.update_idletasks()
    
    def update_detection_details(self, text, fg_color=None):
        """Update detection details text"""
        if self.detection_details and self.detection_details.winfo_exists():
            if fg_color is None:
                fg_color = config.COLOR_TEXT_PRIMARY
            self.detection_details.config(text=text, fg=fg_color)
    
    def update_break_timer(self, seconds):
        """Update break timer display"""
        if self.break_timer_label and self.break_timer_label.winfo_exists():
            self.break_timer_label.config(text=f"{seconds}")
    
    def set_status_paused(self):
        """Set status to paused"""
        if self.break_status and self.break_status.winfo_exists():
            self.break_status.config(
                text="⚠️ PAUSED - Move Away!",
                fg=config.COLOR_DANGER
            )
    
    def set_status_active(self):
        """Set status to active"""
        if self.break_status and self.break_status.winfo_exists():
            self.break_status.config(
                text="✓ Perfect! Keep looking away...",
                fg=config.COLOR_SUCCESS
            )
