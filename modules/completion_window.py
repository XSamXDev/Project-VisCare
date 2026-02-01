"""Completion window after break"""

import tkinter as tk
from modules import config


class CompletionWindow:
    """Displays break completion message"""
    
    @staticmethod
    def show(root, cycles_completed, on_next_cycle, on_later):
        """
        Show break completion window
        
        Args:
            root: Root window
            cycles_completed: Number of cycles completed
            on_next_cycle: Callback for starting next cycle
            on_later: Callback for taking a break
        """
        completion = tk.Toplevel(root)
        completion.title("Break Complete ✓")
        completion.geometry("550x380")
        completion.attributes('-topmost', True)
        completion.config(bg=config.COLOR_DARK_BG)
        completion.resizable(False, False)
        
        # Success frame
        success_frame = tk.Frame(completion, bg=config.COLOR_HEADER_BG, height=110)
        success_frame.pack(fill=tk.X)
        success_frame.pack_propagate(False)
        
        success_icon = tk.Label(
            success_frame,
            text="✓",
            font=("Segoe UI", 60, "bold"),
            fg=config.COLOR_SUCCESS,
            bg=config.COLOR_HEADER_BG
        )
        success_icon.pack(pady=20)
        
        # Content
        content = tk.Frame(completion, bg=config.COLOR_DARK_BG)
        content.pack(fill=tk.BOTH, expand=True, padx=50, pady=25)
        
        msg = tk.Label(
            content,
            text="Break Complete!",
            font=("Segoe UI", 26, "bold"),
            fg=config.COLOR_PRIMARY,
            bg=config.COLOR_DARK_BG
        )
        msg.pack(pady=12)
        
        praise = tk.Label(
            content,
            text="👏 Great job taking care of your eyes!",
            font=("Segoe UI", 14),
            fg=config.COLOR_TEXT_PRIMARY,
            bg=config.COLOR_DARK_BG
        )
        praise.pack(pady=8)
        
        stats = tk.Label(
            content,
            text=f"You've completed {cycles_completed} cycle(s) today",
            font=("Segoe UI", 12),
            fg=config.COLOR_TEXT_MUTED,
            bg=config.COLOR_DARK_BG
        )
        stats.pack(pady=8)
        
        info = tk.Label(
            content,
            text="Ready for the next 20-minute work cycle?",
            font=("Segoe UI", 12, "italic"),
            fg=config.COLOR_TEXT_PRIMARY,
            bg=config.COLOR_DARK_BG
        )
        info.pack(pady=18)
        
        # Buttons
        btn_frame = tk.Frame(content, bg=config.COLOR_DARK_BG)
        btn_frame.pack(pady=18)
        
        start_btn = tk.Button(
            btn_frame,
            text="▶  Start Next Cycle",
            command=lambda: [completion.destroy(), on_next_cycle()],
            bg=config.COLOR_SUCCESS,
            fg=config.COLOR_DARK_BG,
            font=("Segoe UI", 12, "bold"),
            width=18,
            height=2,
            relief=tk.FLAT,
            cursor="hand2",
            activebackground="#00cc6f",
            bd=0
        )
        start_btn.pack(side=tk.LEFT, padx=10)
        
        later_btn = tk.Button(
            btn_frame,
            text="Take a Break",
            command=completion.destroy,
            bg=config.COLOR_TEXT_MUTED,
            fg="white",
            font=("Segoe UI", 12, "bold"),
            width=14,
            height=2,
            relief=tk.FLAT,
            cursor="hand2",
            activebackground="#4a5568",
            bd=0
        )
        later_btn.pack(side=tk.LEFT, padx=10)
