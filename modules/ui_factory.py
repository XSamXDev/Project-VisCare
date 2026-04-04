"""UI Component factories for creating styled UI elements"""

import tkinter as tk
from tkinter import ttk
from modules import config


class UIFactory:
    """Factory for creating styled UI components"""
    
    @staticmethod
    def create_header(parent, text):
        """Create styled header frame"""
        header_frame = tk.Frame(parent, bg=config.COLOR_HEADER_BG, height=70)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        header = tk.Label(
            header_frame,
            text=text,
            font=config.FONT_HEADER,
            fg=config.COLOR_PRIMARY,
            bg=config.COLOR_HEADER_BG
        )
        header.pack(pady=18)
        return header_frame
    
    @staticmethod
    def create_timer_card(parent, initial_text="20:00"):
        """Create timer display card"""
        timer_card = tk.Frame(parent, bg=config.COLOR_CARD_BG, relief=tk.FLAT, bd=0)
        timer_card.pack(pady=15, ipady=20, ipadx=40)
        
        timer_label = tk.Label(
            timer_card,
            text=initial_text,
            font=config.FONT_LARGE,
            fg=config.COLOR_SUCCESS,
            bg=config.COLOR_CARD_BG
        )
        timer_label.pack()
        return timer_card, timer_label
    
    @staticmethod
    def create_status_label(parent, text):
        """Create status label"""
        status_label = tk.Label(
            parent,
            text=text,
            font=config.FONT_SMALL,
            fg=config.COLOR_TEXT_PRIMARY,
            bg=config.COLOR_DARK_BG
        )
        status_label.pack(pady=12)
        return status_label
    
    @staticmethod
    def create_progress_bar(parent, length=500):
        """Create modern progress bar"""
        style = ttk.Style()
        style.theme_use('default')
        style.configure(
            "Custom.Horizontal.TProgressbar",
            troughcolor="#2a3f5f",
            bordercolor="#2a3f5f",
            background=config.COLOR_SUCCESS,
            lightcolor=config.COLOR_SUCCESS,
            darkcolor=config.COLOR_SUCCESS,
            thickness=20
        )
        
        progress = ttk.Progressbar(
            parent,
            length=length,
            mode='determinate',
            maximum=100,
            style="Custom.Horizontal.TProgressbar"
        )
        progress.pack(pady=15)
        progress['value'] = 0
        return progress
    
    @staticmethod
    def create_stats_frame(parent):
        """Create statistics display frame"""
        stats_frame = tk.Frame(parent, bg=config.COLOR_DARK_BG)
        stats_frame.pack(pady=12, fill=tk.X)
        
        cycles_label = tk.Label(
            stats_frame,
            text="🔄 Cycles: 0",
            font=config.FONT_MEDIUM,
            fg=config.COLOR_PRIMARY,
            bg=config.COLOR_DARK_BG
        )
        cycles_label.pack(side=tk.LEFT, padx=15)
        
        session_label = tk.Label(
            stats_frame,
            text="⏰ Session: 0 min",
            font=config.FONT_MEDIUM,
            fg=config.COLOR_PRIMARY,
            bg=config.COLOR_DARK_BG
        )
        session_label.pack(side=tk.RIGHT, padx=15)
        
        return stats_frame, cycles_label, session_label
    
    @staticmethod
    def create_button(parent, text, command, color, width=20, height=3):
        """Create styled button"""
        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg=config.COLOR_DARK_BG if color == config.COLOR_SUCCESS else "white",
            font=("Segoe UI", 16, "bold"),
            width=width,
            height=height,
            relief=tk.FLAT,
            cursor="hand2",
            activebackground="#00cc6f" if color == config.COLOR_SUCCESS else "#cc3845",
            activeforeground=config.COLOR_DARK_BG if color == config.COLOR_SUCCESS else "white",
            bd=0,
            highlightthickness=0,
            disabledforeground=config.COLOR_DARK_BG if color == config.COLOR_SUCCESS else "white"
        )
        return button
    
    @staticmethod
    def create_control_buttons(parent, start_cmd, stop_cmd):
        """Create start/stop buttons"""
        btn_frame = tk.Frame(parent, bg=config.COLOR_DARK_BG)
        btn_frame.pack(pady=25)
        
        start_btn = UIFactory.create_button(
            btn_frame, "▶  START", start_cmd, config.COLOR_SUCCESS
        )
        start_btn.pack(side=tk.LEFT, padx=12)
        
        stop_btn = UIFactory.create_button(
            btn_frame, "⏹  STOP", stop_cmd, config.COLOR_DANGER
        )
        stop_btn.config(state=tk.DISABLED)
        stop_btn.pack(side=tk.LEFT, padx=12)
        
        return btn_frame, start_btn, stop_btn
    
    @staticmethod
    def create_footer(parent, text):
        """Create footer label"""
        footer = tk.Label(
            parent,
            text=text,
            font=("Segoe UI", 10, "italic"),
            fg=config.COLOR_TEXT_MUTED,
            bg=config.COLOR_DARK_BG
        )
        footer.pack(side=tk.BOTTOM, pady=12)
        return footer
