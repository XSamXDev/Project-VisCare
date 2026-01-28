import cv2
import time
import threading
import numpy as np
from datetime import datetime
import tkinter as tk
from tkinter import ttk
import sys

class EyeCareApp:
    def __init__(self):
        self.work_duration = 1 * 10  # 20 minutes
        self.break_duration = 5  # 20 seconds
        self.work_timer = self.work_duration
        self.break_timer = 0
        self.is_running = False
        self.in_break = False
        self.face_detected = False
        self.break_window = None
        self.timer_paused = False
        self.timer_thread = None
        
        # Face detection setup
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        # Main window setup
        self.root = tk.Tk()
        self.root.title("20-20-20 Eye Care Assistant")
        self.root.geometry("400x300")
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        self.setup_ui()
        
    def setup_ui(self):
        # Header
        header = tk.Label(
            self.root,
            text="👁️ 20-20-20 Eye Care Rule",
            font=("Arial", 16, "bold"),
            fg="#2c3e50"
        )
        header.pack(pady=10)
        
        # Timer display
        self.timer_label = tk.Label(
            self.root,
            text="20:00",
            font=("Arial", 48, "bold"),
            fg="#27ae60"
        )
        self.timer_label.pack(pady=20)
        
        # Status label
        self.status_label = tk.Label(
            self.root,
            text="Click START to begin 20-20-20 rule",
            font=("Arial", 11),
            fg="#7f8c8d"
        )
        self.status_label.pack(pady=5)
        
        # Progress bar
        self.progress = ttk.Progressbar(
            self.root,
            length=350,
            mode='determinate',
            maximum=100
        )
        self.progress.pack(pady=10)
        self.progress['value'] = 0
        
        # Control buttons
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)
        
        self.start_btn = tk.Button(
            btn_frame,
            text="▶ START",
            command=self.start_timer,
            bg="#27ae60",
            fg="white",
            font=("Arial", 11, "bold"),
            width=12,
            height=2
        )
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn = tk.Button(
            btn_frame,
            text="⏹ STOP",
            command=self.stop_timer,
            bg="#e74c3c",
            fg="white",
            font=("Arial", 11, "bold"),
            width=12,
            height=2,
            state=tk.DISABLED
        )
        self.stop_btn.pack(side=tk.LEFT, padx=5)
        
    def start_timer(self):
        self.is_running = True
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.status_label.config(text="Working... Next break in:", fg="#27ae60")
        
        # Start work timer thread
        self.timer_thread = threading.Thread(target=self.work_timer_loop, daemon=True)
        self.timer_thread.start()
        
        # Start UI update loop
        self.update_ui()
        
    def stop_timer(self):
        self.is_running = False
        self.work_timer = self.work_duration
        self.in_break = False
        self.start_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
        self.status_label.config(text="Timer stopped. Click START to begin again", fg="#7f8c8d")
        self.timer_label.config(text="20:00", fg="#27ae60")
        self.progress['value'] = 0
        
    def work_timer_loop(self):
        while self.is_running and not self.in_break:
            if self.work_timer > 0:
                time.sleep(1)
                self.work_timer -= 1
            else:
                # Work time complete, start break
                self.root.after(0, self.start_break)
                break
                
    def update_ui(self):
        if self.is_running and not self.in_break:
            mins = self.work_timer // 60
            secs = self.work_timer % 60
            self.timer_label.config(text=f"{mins:02d}:{secs:02d}", fg="#27ae60")
            
            # Update progress bar
            progress_val = ((self.work_duration - self.work_timer) / self.work_duration) * 100
            self.progress['value'] = progress_val
            
            # Schedule next update
            self.root.after(100, self.update_ui)
            
    def start_break(self):
        self.in_break = True
        self.break_timer = self.break_duration
        self.is_running = False
        
        # Create break window (fullscreen, uninterruptible)
        self.break_window = tk.Toplevel(self.root)
        self.break_window.attributes('-fullscreen', True)
        self.break_window.attributes('-topmost', True)
        self.break_window.config(bg='#2c3e50')
        
        # Disable window closing
        self.break_window.protocol("WM_DELETE_WINDOW", lambda: None)
        
        # Try to prevent Alt+F4 and Escape
        self.break_window.bind('<Escape>', lambda e: None)
        self.break_window.bind('<Alt-F4>', lambda e: None)
        
        # Break message
        msg = tk.Label(
            self.break_window,
            text="⏸️ BREAK TIME!\n\nLook at something 20 feet (6 meters) away",
            font=("Arial", 32, "bold"),
            fg="white",
            bg="#2c3e50"
        )
        msg.pack(expand=True, pady=30)
        
        # Break timer display
        self.break_timer_label = tk.Label(
            self.break_window,
            text=f"{self.break_duration}s",
            font=("Arial", 80, "bold"),
            fg="#e74c3c",
            bg="#2c3e50"
        )
        self.break_timer_label.pack(pady=20)
        
        # Instructions
        instructions = tk.Label(
            self.break_window,
            text="📸 Camera is monitoring your position\n"
                 "Timer will PAUSE if you come near the screen!",
            font=("Arial", 16),
            fg="#ecf0f1",
            bg="#2c3e50"
        )
        instructions.pack(pady=20)
        
        # Status indicator
        self.break_status = tk.Label(
            self.break_window,
            text="✓ Perfect! Keep looking away...",
            font=("Arial", 18, "bold"),
            fg="#27ae60",
            bg="#2c3e50"
        )
        self.break_status.pack(pady=15)
        
        # Start camera monitoring
        camera_thread = threading.Thread(target=self.monitor_break, daemon=True)
        camera_thread.start()
        
    def monitor_break(self):
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("⚠️ Warning: Camera not accessible. Break will run without monitoring.")
            # Run break without camera
            while self.break_timer > 0 and self.in_break:
                time.sleep(1)
                self.break_timer -= 1
                self.root.after(0, lambda: self.break_timer_label.config(text=f"{self.break_timer}s"))
            self.root.after(0, self.complete_break)
            return
        
        last_update = time.time()
        
        while self.break_timer > 0 and self.in_break:
            ret, frame = cap.read()
            
            if ret:
                # Detect faces
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = self.face_cascade.detectMultiScale(
                    gray, 
                    scaleFactor=1.1, 
                    minNeighbors=5, 
                    minSize=(60, 60)
                )
                
                # Check if face detected
                current_time = time.time()
                
                if len(faces) > 0:
                    # Face detected - PAUSE timer
                    if not self.timer_paused:
                        self.timer_paused = True
                        self.root.after(0, lambda: self.break_status.config(
                            text="⚠️ FACE DETECTED - TIMER PAUSED!\n👉 Please move away from screen",
                            fg="#e74c3c"
                        ))
                else:
                    # No face - RESUME timer
                    if self.timer_paused:
                        self.timer_paused = False
                        self.root.after(0, lambda: self.break_status.config(
                            text="✓ Perfect! Keep looking away...",
                            fg="#27ae60"
                        ))
                    
                    # Only countdown if no face detected AND 1 second has passed
                    if current_time - last_update >= 1.0:
                        self.break_timer -= 1
                        last_update = current_time
                        # Update UI
                        current_timer = self.break_timer
                        self.root.after(0, lambda t=current_timer: 
                                      self.break_timer_label.config(text=f"{t}s"))
            
            time.sleep(0.1)  # Check 10 times per second
            
        cap.release()
        self.root.after(0, self.complete_break)
        
    def complete_break(self):
        if self.break_window:
            self.break_window.destroy()
            
        self.in_break = False
        self.timer_paused = False
        self.work_timer = self.work_duration
        
        # Show completion message
        completion = tk.Toplevel(self.root)
        completion.title("Break Complete ✓")
        completion.geometry("450x250")
        completion.attributes('-topmost', True)
        completion.config(bg="#ecf0f1")
        
        msg = tk.Label(
            completion,
            text="✓ Break Complete!\n\n👏 Great job taking care of your eyes!",
            font=("Arial", 16, "bold"),
            fg="#27ae60",
            bg="#ecf0f1"
        )
        msg.pack(expand=True, pady=20)
        
        info = tk.Label(
            completion,
            text="Ready to start the next 20-minute work cycle?",
            font=("Arial", 11),
            fg="#7f8c8d",
            bg="#ecf0f1"
        )
        info.pack()
        
        btn_frame = tk.Frame(completion, bg="#ecf0f1")
        btn_frame.pack(pady=20)
        
        start_btn = tk.Button(
            btn_frame,
            text="▶ Start Next Cycle",
            command=lambda: [completion.destroy(), self.start_timer()],
            bg="#27ae60",
            fg="white",
            font=("Arial", 11, "bold"),
            width=15,
            height=2
        )
        start_btn.pack(side=tk.LEFT, padx=5)
        
        later_btn = tk.Button(
            btn_frame,
            text="Later",
            command=completion.destroy,
            bg="#95a5a6",
            fg="white",
            font=("Arial", 11, "bold"),
            width=10,
            height=2
        )
        later_btn.pack(side=tk.LEFT, padx=5)
        
        self.stop_btn.config(state=tk.DISABLED)
        self.start_btn.config(state=tk.NORMAL)
        self.status_label.config(text="Break completed! Click START when ready", fg="#7f8c8d")
        
    def on_closing(self):
        self.is_running = False
        self.in_break = False
        if self.break_window:
            self.break_window.destroy()
        self.root.destroy()
        
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    try:
        print("🚀 Starting 20-20-20 Eye Care Application...")
        print("📋 Instructions:")
        print("   1. Click START button")
        print("   2. Work for 20 minutes")
        print("   3. Take automatic 20-second break")
        print("   4. Look at something 20 feet away")
        print("   5. Camera will monitor - stay away from screen!\n")
        
        app = EyeCareApp()
        app.run()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)