import cv2
import time
import threading
import numpy as np
from datetime import datetime
import tkinter as tk
from tkinter import ttk
import sys
from PIL import Image, ImageTk

class EyeCareApp:
    def __init__(self):
        self.work_duration = 1 * 3  # 20 minutes
        self.break_duration = 10  # 20 seconds
        self.work_timer = self.work_duration
        self.break_timer = 0
        self.is_running = False
        self.in_break = False
        self.face_detected = False
        self.eyes_detected = False
        self.break_window = None
        self.timer_paused = False
        self.timer_thread = None
        self.camera_label = None
        self.cap = None
        
        # Face and eye detection setup - Multiple cascades for better accuracy
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        self.face_cascade_alt = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_alt2.xml'
        )
        self.eye_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_eye.xml'
        )
        self.eye_cascade_glasses = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_eye_tree_eyeglasses.xml'
        )
        
        # Detection parameters for better accuracy
        self.face_detection_buffer = []
        self.eye_detection_buffer = []
        self.buffer_size = 5  # 5 frame average for stability
        
        # Main window setup
        self.root = tk.Tk()
        self.root.title("20-20-20 Eye Care Assistant")
        self.root.geometry("650x550")
        self.root.configure(bg='#1a1a2e')
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        self.setup_ui()
        
        # Stats tracking
        self.cycles_completed = 0
        self.session_start = None
        
    def setup_ui(self):
        # Modern gradient-like header frame
        header_frame = tk.Frame(self.root, bg='#16213e', height=70)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        # Header with icon
        header = tk.Label(
            header_frame,
            text="👁️ 20-20-20 Eye Care Assistant",
            font=("Segoe UI", 22, "bold"),
            fg="#00d4ff",
            bg='#16213e'
        )
        header.pack(pady=18)
        
        # Main content frame
        content_frame = tk.Frame(self.root, bg='#1a1a2e')
        content_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=15)
        
        # Timer display with modern card design
        timer_card = tk.Frame(content_frame, bg='#0f3460', relief=tk.FLAT, bd=0)
        timer_card.pack(pady=15, ipady=20, ipadx=40)
        
        self.timer_label = tk.Label(
            timer_card,
            text="20:00",
            font=("Segoe UI", 60, "bold"),
            fg="#00ff88",
            bg='#0f3460'
        )
        self.timer_label.pack()
        
        # Status label with icon
        self.status_label = tk.Label(
            content_frame,
            text="⏱️ Ready to start - Click START button",
            font=("Segoe UI", 12),
            fg="#a8b2d1",
            bg='#1a1a2e'
        )
        self.status_label.pack(pady=12)
        
        # Modern progress bar
        style = ttk.Style()
        style.theme_use('default')
        style.configure(
            "Custom.Horizontal.TProgressbar",
            troughcolor='#0f3460',
            bordercolor='#0f3460',
            background='#00ff88',
            lightcolor='#00ff88',
            darkcolor='#00ff88',
            thickness=25
        )
        
        self.progress = ttk.Progressbar(
            content_frame,
            length=500,
            mode='determinate',
            maximum=100,
            style="Custom.Horizontal.TProgressbar"
        )
        self.progress.pack(pady=15)
        self.progress['value'] = 0
        
        # Statistics frame
        stats_frame = tk.Frame(content_frame, bg='#1a1a2e')
        stats_frame.pack(pady=12, fill=tk.X)
        
        self.cycles_label = tk.Label(
            stats_frame,
            text="🔄 Cycles: 0",
            font=("Segoe UI", 11, "bold"),
            fg="#00d4ff",
            bg='#1a1a2e'
        )
        self.cycles_label.pack(side=tk.LEFT, padx=15)
        
        self.session_label = tk.Label(
            stats_frame,
            text="⏰ Session: 0 min",
            font=("Segoe UI", 11, "bold"),
            fg="#00d4ff",
            bg='#1a1a2e'
        )
        self.session_label.pack(side=tk.RIGHT, padx=15)
        
        # Control buttons with modern design - BIGGER SIZE
        btn_frame = tk.Frame(content_frame, bg='#1a1a2e')
        btn_frame.pack(pady=25)
        
        self.start_btn = tk.Button(
            btn_frame,
            text="▶  START",
            command=self.start_timer,
            bg="#00ff88",
            fg="#1a1a2e",
            font=("Segoe UI", 16, "bold"),
            width=20,
            height=3,
            relief=tk.FLAT,
            cursor="hand2",
            activebackground="#00cc6f",
            activeforeground="#1a1a2e",
            bd=0,
            highlightthickness=0
        )
        self.start_btn.pack(side=tk.LEFT, padx=12)
        
        self.stop_btn = tk.Button(
            btn_frame,
            text="⏹  STOP",
            command=self.stop_timer,
            bg="#ff4757",
            fg="white",
            font=("Segoe UI", 16, "bold"),
            width=20,
            height=3,
            relief=tk.FLAT,
            cursor="hand2",
            state=tk.DISABLED,
            activebackground="#cc3845",
            activeforeground="white",
            bd=0,
            highlightthickness=0
        )
        self.stop_btn.pack(side=tk.LEFT, padx=12)
        
        # Footer
        footer = tk.Label(
            self.root,
            text="💡 Every 20 mins, look 20 feet away for 20 seconds",
            font=("Segoe UI", 10, "italic"),
            fg="#5f6c7b",
            bg='#1a1a2e'
        )
        footer.pack(side=tk.BOTTOM, pady=12)
        
    def start_timer(self):
        self.is_running = True
        self.start_btn.config(state=tk.DISABLED, bg="#5f6c7b")
        self.stop_btn.config(state=tk.NORMAL, bg="#ff4757")
        self.status_label.config(text="🎯 Focus mode - Work in progress...", fg="#00ff88")
        
        if self.session_start is None:
            self.session_start = time.time()
        
        # Start work timer thread
        self.timer_thread = threading.Thread(target=self.work_timer_loop, daemon=True)
        self.timer_thread.start()
        
        # Start UI update loop
        self.update_ui()
        
    def stop_timer(self):
        self.is_running = False
        self.work_timer = self.work_duration
        self.in_break = False
        self.start_btn.config(state=tk.NORMAL, bg="#00ff88")
        self.stop_btn.config(state=tk.DISABLED, bg="#5f6c7b")
        self.status_label.config(text="⏸️ Timer stopped - Click START to resume", fg="#a8b2d1")
        self.timer_label.config(text="20:00", fg="#00ff88")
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
            self.timer_label.config(text=f"{mins:02d}:{secs:02d}", fg="#00ff88")
            
            # Update progress bar
            progress_val = ((self.work_duration - self.work_timer) / self.work_duration) * 100
            self.progress['value'] = progress_val
            
            # Update session time
            if self.session_start:
                session_mins = int((time.time() - self.session_start) / 60)
                self.session_label.config(text=f"⏰ Session: {session_mins} min")
            
            # Schedule next update
            self.root.after(100, self.update_ui)
            
    def start_break(self):
        self.in_break = True
        self.break_timer = self.break_duration
        self.is_running = False
        
        # Create break window (fullscreen with camera embedded)
        self.break_window = tk.Toplevel(self.root)
        self.break_window.attributes('-fullscreen', True)
        self.break_window.attributes('-topmost', True)
        self.break_window.config(bg='#0f0f1e')
        
        # Disable ALL window closing methods
        self.break_window.protocol("WM_DELETE_WINDOW", lambda: None)
        self.break_window.bind('<Escape>', lambda e: "break")
        self.break_window.bind('<Alt-F4>', lambda e: "break")
        self.break_window.bind('<Control-w>', lambda e: "break")
        self.break_window.bind('<Control-q>', lambda e: "break")
        
        # Prevent window from losing focus
        self.break_window.grab_set()
        self.break_window.focus_force()
        
        # Get screen dimensions
        screen_width = self.break_window.winfo_screenwidth()
        screen_height = self.break_window.winfo_screenheight()
        
        # Left side - Camera feed
        left_frame = tk.Frame(self.break_window, bg='#0f0f1e', width=screen_width//2)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        camera_header = tk.Label(
            left_frame,
            text="📸 AI Monitoring",
            font=("Segoe UI", 20, "bold"),
            fg="#00d4ff",
            bg='#0f0f1e'
        )
        camera_header.pack(pady=10)
        
        # Camera display label - Fixed size to prevent blinking
        camera_card = tk.Frame(left_frame, bg='#1d1d35', relief=tk.FLAT, 
                               width=660, height=500)
        camera_card.pack(pady=10, padx=20)
        camera_card.pack_propagate(False)  # Prevent resizing
        
        self.camera_label = tk.Label(camera_card, bg='#1d1d35')
        self.camera_label.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Detection info below camera
        self.detection_details = tk.Label(
            left_frame,
            text="👤 Initializing detection...",
            font=("Segoe UI", 13, "bold"),
            fg="#a8b2d1",
            bg='#0f0f1e'
        )
        self.detection_details.pack(pady=10)
        
        # Right side - Main break info
        right_frame = tk.Frame(self.break_window, bg='#0f0f1e', width=screen_width//2)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=40)
        
        # Center content vertically
        center_frame = tk.Frame(right_frame, bg='#0f0f1e')
        center_frame.pack(expand=True)
        
        # Break header
        header = tk.Label(
            center_frame,
            text="🌟 BREAK TIME 🌟",
            font=("Segoe UI", 48, "bold"),
            fg="#ffd700",
            bg='#0f0f1e'
        )
        header.pack(pady=20)
        
        # Instructions
        instructions = tk.Label(
            center_frame,
            text="Look at something 20 feet (6 meters) away\nRelax your eyes and blink naturally",
            font=("Segoe UI", 18),
            fg="#a8dadc",
            bg='#0f0f1e',
            justify=tk.CENTER
        )
        instructions.pack(pady=20)
        
        # Timer display
        timer_frame = tk.Frame(center_frame, bg='#1d1d35', relief=tk.FLAT)
        timer_frame.pack(pady=30, ipady=30, ipadx=60)
        
        self.break_timer_label = tk.Label(
            timer_frame,
            text=f"{self.break_duration}",
            font=("Segoe UI", 100, "bold"),
            fg="#ff006e",
            bg='#1d1d35'
        )
        self.break_timer_label.pack()
        
        seconds_label = tk.Label(
            timer_frame,
            text="seconds remaining",
            font=("Segoe UI", 16),
            fg="#a8b2d1",
            bg='#1d1d35'
        )
        seconds_label.pack(pady=5)
        
        # Status indicator
        status_card = tk.Frame(center_frame, bg='#1d1d35', relief=tk.FLAT)
        status_card.pack(pady=25, ipady=20, ipadx=40)
        
        self.break_status = tk.Label(
            status_card,
            text="✓ Perfect! Keep looking away...",
            font=("Segoe UI", 22, "bold"),
            fg="#00ff88",
            bg='#1d1d35'
        )
        self.break_status.pack()
        
        # Warning text
        warning = tk.Label(
            center_frame,
            text="⚠️ Timer will PAUSE if you look at the screen",
            font=("Segoe UI", 14, "italic"),
            fg="#ff9f43",
            bg='#0f0f1e'
        )
        warning.pack(pady=15)
        
        # Start camera monitoring with embedded display
        camera_thread = threading.Thread(target=self.monitor_break_embedded, daemon=True)
        camera_thread.start()
        
    def monitor_break_embedded(self):
        self.cap = cv2.VideoCapture(0)
        
        if not self.cap.isOpened():
            print("⚠️ Warning: Camera not accessible.")
            self.root.after(0, lambda: self.detection_details.config(
                text="⚠️ Camera not available - Running without monitoring",
                fg="#ff4757"
            ))
            # Run break without camera
            while self.break_timer > 0 and self.in_break:
                time.sleep(1)
                self.break_timer -= 1
                self.root.after(0, lambda: self.break_timer_label.config(text=f"{self.break_timer}"))
            self.root.after(0, self.complete_break)
            return
        
        # Set camera properties for better quality
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        self.cap.set(cv2.CAP_PROP_AUTOFOCUS, 1)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Minimize buffer to reduce lag
        
        last_update = time.time()
        consecutive_detections = 0
        consecutive_no_detections = 0
        detection_threshold = 3  # Need 3 consecutive frames to confirm
        
        # Clear detection buffers
        self.face_detection_buffer = []
        self.eye_detection_buffer = []
        
        # Pre-create a blank frame to avoid blinking
        blank_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        blank_frame[:] = (29, 29, 53)  # Dark background color
        cv2.putText(blank_frame, "Initializing camera...", (180, 240), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (168, 178, 209), 2)
        
        # Show blank frame initially
        rgb_blank = cv2.cvtColor(blank_frame, cv2.COLOR_BGR2RGB)
        img_blank = Image.fromarray(rgb_blank)
        imgtk_blank = ImageTk.PhotoImage(image=img_blank)
        
        if self.camera_label and self.camera_label.winfo_exists():
            self.camera_label.imgtk = imgtk_blank
            self.camera_label.configure(image=imgtk_blank)
        
        # Warm up camera (skip first few frames)
        for _ in range(5):
            self.cap.read()
            time.sleep(0.033)
        
        frame_count = 0
        
        while self.break_timer > 0 and self.in_break:
            ret, frame = self.cap.read()
            
            if ret:
                frame_count += 1
                
                # Resize for display while keeping original for better detection
                display_frame = cv2.resize(frame, (640, 480))
                
                # Convert to grayscale
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                gray_display = cv2.resize(gray, (640, 480))
                
                # Apply histogram equalization for better detection in varying light
                gray = cv2.equalizeHist(gray)
                
                # Multi-scale face detection with two cascades
                faces1 = self.face_cascade.detectMultiScale(
                    gray, 
                    scaleFactor=1.05,
                    minNeighbors=6,
                    minSize=(80, 80),
                    flags=cv2.CASCADE_SCALE_IMAGE
                )
                
                faces2 = self.face_cascade_alt.detectMultiScale(
                    gray,
                    scaleFactor=1.05,
                    minNeighbors=6,
                    minSize=(80, 80),
                    flags=cv2.CASCADE_SCALE_IMAGE
                )
                
                # Combine face detections and remove duplicates
                all_faces = list(faces1) + list(faces2)
                faces = self.remove_duplicate_detections(all_faces)
                
                face_count = len(faces)
                eye_count = 0
                
                # Scale factor for display
                scale_x = 640 / frame.shape[1]
                scale_y = 480 / frame.shape[0]
                
                # Enhanced face and eye detection
                for (x, y, w, h) in faces:
                    # Scale coordinates for display
                    x_display = int(x * scale_x)
                    y_display = int(y * scale_y)
                    w_display = int(w * scale_x)
                    h_display = int(h * scale_y)
                    
                    # Draw face rectangle with glow effect
                    cv2.rectangle(display_frame, (x_display-2, y_display-2), 
                                 (x_display+w_display+2, y_display+h_display+2), 
                                 (0, 0, 100), 2)
                    cv2.rectangle(display_frame, (x_display, y_display), 
                                 (x_display+w_display, y_display+h_display), 
                                 (0, 0, 255), 3)
                    
                    # Add face label with background
                    label = 'FACE DETECTED!'
                    (label_w, label_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
                    cv2.rectangle(display_frame, (x_display, y_display-30), 
                                 (x_display+label_w+10, y_display-5), (0, 0, 255), -1)
                    cv2.putText(display_frame, label, (x_display+5, y_display-12), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                    
                    # Enhanced eye detection in face region
                    roi_gray = gray[y:y+h, x:x+w]
                    
                    # Try both eye cascades
                    eyes1 = self.eye_cascade.detectMultiScale(
                        roi_gray,
                        scaleFactor=1.05,
                        minNeighbors=8,
                        minSize=(25, 25),
                        maxSize=(int(w*0.4), int(h*0.3))
                    )
                    
                    eyes2 = self.eye_cascade_glasses.detectMultiScale(
                        roi_gray,
                        scaleFactor=1.05,
                        minNeighbors=8,
                        minSize=(25, 25),
                        maxSize=(int(w*0.4), int(h*0.3))
                    )
                    
                    # Combine eye detections
                    all_eyes = list(eyes1) + list(eyes2)
                    eyes = self.remove_duplicate_detections(all_eyes)
                    
                    # Filter eyes to top half of face and reasonable positions
                    valid_eyes = []
                    for (ex, ey, ew, eh) in eyes:
                        # Eyes should be in top 60% of face
                        if ey < h * 0.6:
                            # Check if two eyes are roughly horizontally aligned
                            valid_eyes.append((ex, ey, ew, eh))
                    
                    # Take only top 2 eyes if more detected
                    valid_eyes = sorted(valid_eyes, key=lambda e: e[1])[:2]
                    eye_count += len(valid_eyes)
                    
                    # Draw eye rectangles
                    for (ex, ey, ew, eh) in valid_eyes:
                        # Scale for display
                        ex_display = x_display + int(ex * scale_x)
                        ey_display = y_display + int(ey * scale_y)
                        ew_display = int(ew * scale_x)
                        eh_display = int(eh * scale_y)
                        
                        # Draw eye rectangle
                        cv2.rectangle(display_frame, (ex_display, ey_display), 
                                     (ex_display+ew_display, ey_display+eh_display), 
                                     (255, 200, 0), 2)
                        
                        # Draw eye center
                        center_x = ex_display + ew_display//2
                        center_y = ey_display + eh_display//2
                        cv2.circle(display_frame, (center_x, center_y), 5, (0, 255, 0), -1)
                        cv2.circle(display_frame, (center_x, center_y), 8, (0, 255, 0), 2)
                        
                        # Eye label
                        cv2.putText(display_frame, 'EYE', (ex_display, ey_display-5), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 200, 0), 1)
                
                # Add detection to buffer for smoothing
                self.face_detection_buffer.append(face_count > 0)
                self.eye_detection_buffer.append(eye_count > 0)
                
                # Keep buffer size limited
                if len(self.face_detection_buffer) > self.buffer_size:
                    self.face_detection_buffer.pop(0)
                if len(self.eye_detection_buffer) > self.buffer_size:
                    self.eye_detection_buffer.pop(0)
                
                # Use buffer average for stable detection
                face_detected_stable = sum(self.face_detection_buffer) >= (self.buffer_size * 0.6)
                eye_detected_stable = sum(self.eye_detection_buffer) >= (self.buffer_size * 0.6)
                
                # Add modern overlay with stats
                overlay = display_frame.copy()
                cv2.rectangle(overlay, (0, 0), (640, 80), (15, 15, 25), -1)
                cv2.addWeighted(overlay, 0.85, display_frame, 0.15, 0, display_frame)
                
                # Detection confidence bars
                face_confidence = int((sum(self.face_detection_buffer) / len(self.face_detection_buffer)) * 100) if self.face_detection_buffer else 0
                eye_confidence = int((sum(self.eye_detection_buffer) / len(self.eye_detection_buffer)) * 100) if self.eye_detection_buffer else 0
                
                # Add detection stats with confidence
                status_color = (0, 255, 136) if not (face_detected_stable or eye_detected_stable) else (0, 0, 255)
                status_text = f"Timer: {self.break_timer}s | Faces: {face_count} ({face_confidence}%) | Eyes: {eye_count} ({eye_confidence}%)"
                cv2.putText(display_frame, status_text, (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2)
                
                # Status indicator
                if face_detected_stable or eye_detected_stable:
                    cv2.putText(display_frame, "STATUS: PAUSED - Move Away!", (10, 60), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                    # Add warning border
                    cv2.rectangle(display_frame, (0, 0), (639, 479), (0, 0, 255), 5)
                else:
                    cv2.putText(display_frame, "STATUS: Active - Keep Looking Away", (10, 60), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                
                # Convert to RGB for tkinter
                rgb_frame = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(rgb_frame)
                imgtk = ImageTk.PhotoImage(image=img)
                
                # Update camera label WITHOUT creating new widget (prevents blinking)
                if self.camera_label and self.camera_label.winfo_exists():
                    self.camera_label.imgtk = imgtk  # Keep reference
                    self.camera_label.configure(image=imgtk)
                    # Force update immediately
                    self.camera_label.update_idletasks()
                
                # Check timing
                current_time = time.time()
                
                # Update status based on STABLE detection
                if face_detected_stable or eye_detected_stable:
                    consecutive_detections += 1
                    consecutive_no_detections = 0
                    
                    if consecutive_detections >= detection_threshold:
                        if not self.timer_paused:
                            self.timer_paused = True
                            self.root.after(0, lambda: self.break_status.config(
                                text="⚠️ PAUSED - Move Away!",
                                fg="#ff4757"
                            ))
                        
                        detection_text = f"👤 {face_count} face(s) ({face_confidence}%)  |  👁️ {eye_count} eye(s) ({eye_confidence}%)"
                        self.root.after(0, lambda dt=detection_text: 
                                      self.detection_details.config(text=dt, fg="#ff4757"))
                else:
                    consecutive_no_detections += 1
                    consecutive_detections = 0
                    
                    if consecutive_no_detections >= detection_threshold:
                        if self.timer_paused:
                            self.timer_paused = False
                            self.root.after(0, lambda: self.break_status.config(
                                text="✓ Perfect! Keep looking away...",
                                fg="#00ff88"
                            ))
                        
                        detection_text = f"👤 No face ({face_confidence}%)  |  👁️ No eyes ({eye_confidence}%) - Great job!"
                        self.root.after(0, lambda dt=detection_text: 
                                      self.detection_details.config(text=dt, fg="#00ff88"))
                        
                        # Countdown only if stable no detection
                        if current_time - last_update >= 1.0:
                            self.break_timer -= 1
                            last_update = current_time
                            current_timer = self.break_timer
                            self.root.after(0, lambda t=current_timer: 
                                          self.break_timer_label.config(text=f"{t}"))
            
            # Maintain consistent frame rate to prevent blinking
            time.sleep(0.025)  # ~40 FPS for smooth, blink-free display
        
        if self.cap:
            self.cap.release()
        self.root.after(0, self.complete_break)
    
    def remove_duplicate_detections(self, detections, overlap_threshold=0.5):
        """Remove duplicate/overlapping detections"""
        if len(detections) == 0:
            return []
        
        # Convert to list if needed
        detections = list(detections)
        
        # Sort by area (larger first)
        detections = sorted(detections, key=lambda d: d[2]*d[3], reverse=True)
        
        keep = []
        for detection in detections:
            x1, y1, w1, h1 = detection
            
            # Check overlap with kept detections
            overlaps = False
            for kept in keep:
                x2, y2, w2, h2 = kept
                
                # Calculate overlap
                x_overlap = max(0, min(x1+w1, x2+w2) - max(x1, x2))
                y_overlap = max(0, min(y1+h1, y2+h2) - max(y1, y2))
                overlap_area = x_overlap * y_overlap
                
                area1 = w1 * h1
                area2 = w2 * h2
                
                # If overlap is significant, skip this detection
                if overlap_area > overlap_threshold * min(area1, area2):
                    overlaps = True
                    break
            
            if not overlaps:
                keep.append(detection)
        
        return keep
        
    def complete_break(self):
        if self.break_window:
            self.break_window.destroy()
        
        if self.cap:
            self.cap.release()
            
        self.in_break = False
        self.timer_paused = False
        self.work_timer = self.work_duration
        self.cycles_completed += 1
        
        # Update cycles count
        self.cycles_label.config(text=f"🔄 Cycles: {self.cycles_completed}")
        
        # Show completion message
        completion = tk.Toplevel(self.root)
        completion.title("Break Complete ✓")
        completion.geometry("550x380")
        completion.attributes('-topmost', True)
        completion.config(bg='#1a1a2e')
        completion.resizable(False, False)
        
        # Success frame
        success_frame = tk.Frame(completion, bg='#16213e', height=110)
        success_frame.pack(fill=tk.X)
        success_frame.pack_propagate(False)
        
        success_icon = tk.Label(
            success_frame,
            text="✓",
            font=("Segoe UI", 60, "bold"),
            fg="#00ff88",
            bg='#16213e'
        )
        success_icon.pack(pady=20)
        
        # Content
        content = tk.Frame(completion, bg='#1a1a2e')
        content.pack(fill=tk.BOTH, expand=True, padx=50, pady=25)
        
        msg = tk.Label(
            content,
            text="Break Complete!",
            font=("Segoe UI", 26, "bold"),
            fg="#00d4ff",
            bg='#1a1a2e'
        )
        msg.pack(pady=12)
        
        praise = tk.Label(
            content,
            text="👏 Great job taking care of your eyes!",
            font=("Segoe UI", 14),
            fg="#a8b2d1",
            bg='#1a1a2e'
        )
        praise.pack(pady=8)
        
        stats = tk.Label(
            content,
            text=f"You've completed {self.cycles_completed} cycle(s) today",
            font=("Segoe UI", 12),
            fg="#5f6c7b",
            bg='#1a1a2e'
        )
        stats.pack(pady=8)
        
        info = tk.Label(
            content,
            text="Ready for the next 20-minute work cycle?",
            font=("Segoe UI", 12, "italic"),
            fg="#a8b2d1",
            bg='#1a1a2e'
        )
        info.pack(pady=18)
        
        btn_frame = tk.Frame(content, bg='#1a1a2e')
        btn_frame.pack(pady=18)
        
        start_btn = tk.Button(
            btn_frame,
            text="▶  Start Next Cycle",
            command=lambda: [completion.destroy(), self.start_timer()],
            bg="#00ff88",
            fg="#1a1a2e",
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
            bg="#5f6c7b",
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
        
        self.stop_btn.config(state=tk.DISABLED, bg="#5f6c7b")
        self.start_btn.config(state=tk.NORMAL, bg="#00ff88")
        self.status_label.config(text="✓ Break completed! Click START when ready", fg="#00ff88")
        
    def on_closing(self):
        self.is_running = False
        self.in_break = False
        if self.break_window:
            self.break_window.destroy()
        if self.cap:
            self.cap.release()
        self.root.destroy()
        
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    try:
        print("🚀 Starting 20-20-20 Eye Care Application...")
        print("=" * 55)
        print("📋 Features:")
        print("   ✓ 20-minute work timer with progress tracking")
        print("   ✓ 20-second break timer with embedded camera")
        print("   ✓ AI Face & Eye Detection (side-by-side layout)")
        print("   ✓ Live camera feed on left, break info on right")
        print("   ✓ Auto pause when looking at screen")
        print("   ✓ Cycle and session time tracking")
        print("=" * 55)
        print("\n▶️  Click START button to begin!\n")
        
        app = EyeCareApp()
        app.run()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)