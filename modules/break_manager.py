"""Break window management"""

import tkinter as tk
import time
import threading
import cv2
import numpy as np
from PIL import Image, ImageTk
from modules import config
from modules.detection import DetectionService
from modules.camera import CameraService
from modules.renderer import FrameRenderer
from modules.break_window_ui import BreakWindowUI


class BreakWindowManager:
    """Manages the break window and monitoring"""
    
    def __init__(self, root, timer_service):
        """
        Initialize break window manager
        
        Args:
            root: Root tkinter window
            timer_service: Timer service instance
        """
        self.root = root
        self.timer_service = timer_service
        self.break_window = None
        self.ui = None
        self.camera = CameraService()
        self.detection = DetectionService()
        self.is_monitoring = False
        
    def create_break_window(self, on_break_complete):
        """
        Create and show break window
        
        Args:
            on_break_complete: Callback when break completes
        """
        self.on_break_complete = on_break_complete
        self.break_window = tk.Toplevel(self.root)
        self.break_window.attributes('-fullscreen', True)
        self.break_window.attributes('-topmost', True)
        self.break_window.config(bg=config.COLOR_DARK_BG)
        
        # Disable closing
        self.break_window.protocol("WM_DELETE_WINDOW", lambda: None)
        self.break_window.bind('<Escape>', lambda e: "break")
        self.break_window.bind('<Alt-F4>', lambda e: "break")
        self.break_window.bind('<Control-w>', lambda e: "break")
        self.break_window.bind('<Control-q>', lambda e: "break")
        
        self.break_window.grab_set()
        self.break_window.focus_force()
        
        # Get screen dimensions
        screen_width = self.break_window.winfo_screenwidth()
        screen_height = self.break_window.winfo_screenheight()
        
        # Create UI
        self.ui = BreakWindowUI(self.break_window, screen_width, screen_height)
        self.ui.setup()
        
        # Start monitoring
        self.is_monitoring = True
        camera_thread = threading.Thread(target=self.monitor_break, daemon=True)
        camera_thread.start()
    
    def monitor_break(self):
        """Monitor break with camera and detection"""
        if not self.camera.initialize():
            self.root.after(0, lambda: self.ui.update_detection_details(
                "⚠️ Camera not available - Running without monitoring",
                config.COLOR_DANGER
            ))
            self._run_break_without_camera()
            return
        
        self.camera.warmup_camera()
        
        face_detection_buffer = []
        eye_detection_buffer = []
        last_update = time.time()
        consecutive_detections = 0
        consecutive_no_detections = 0
        
        # Show blank frame initially
        blank_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        blank_frame[:] = (29, 29, 53)
        cv2.putText(blank_frame, "Initializing camera...", (180, 240),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (168, 178, 209), 2)
        
        rgb_blank = cv2.cvtColor(blank_frame, cv2.COLOR_BGR2RGB)
        img_blank = Image.fromarray(rgb_blank)
        imgtk_blank = ImageTk.PhotoImage(image=img_blank)
        self.root.after(0, lambda: self.ui.update_camera_label(imgtk_blank))
        
        frame_count = 0
        
        while self.timer_service.break_timer > 0 and self.is_monitoring:
            ret, frame = self.camera.get_frame()
            
            if ret:
                frame_count += 1
                
                # Prepare frame
                display_frame = FrameRenderer.prepare_display_frame(frame)
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                gray = cv2.equalizeHist(gray)
                
                # Detect faces
                faces = self.detection.detect_faces(gray)
                face_count = len(faces)
                eye_count = 0
                
                # Scale factor
                scale_x = 640 / frame.shape[1]
                scale_y = 480 / frame.shape[0]
                
                # Process detections
                for (x, y, w, h) in faces:
                    FrameRenderer.draw_face_detection(display_frame, x, y, w, h, scale_x, scale_y)
                    
                    # Detect eyes
                    roi_gray = gray[y:y+h, x:x+w]
                    eyes = self.detection.detect_eyes(roi_gray, w, h)
                    eye_count += len(eyes)
                    
                    for (ex, ey, ew, eh) in eyes:
                        FrameRenderer.draw_eye_detection(
                            display_frame, ex, ey, ew, eh, x, y, scale_x, scale_y
                        )
                
                # Buffer management
                face_detection_buffer.append(face_count > 0)
                eye_detection_buffer.append(eye_count > 0)
                
                if len(face_detection_buffer) > config.BUFFER_SIZE:
                    face_detection_buffer.pop(0)
                if len(eye_detection_buffer) > config.BUFFER_SIZE:
                    eye_detection_buffer.pop(0)
                
                # Stable detection
                face_stable = sum(face_detection_buffer) >= (config.BUFFER_SIZE * 0.6)
                eye_stable = sum(eye_detection_buffer) >= (config.BUFFER_SIZE * 0.6)
                
                # Calculate confidence
                face_conf = int((sum(face_detection_buffer) / len(face_detection_buffer)) * 100) if face_detection_buffer else 0
                eye_conf = int((sum(eye_detection_buffer) / len(eye_detection_buffer)) * 100) if eye_detection_buffer else 0
                
                # Add header overlay
                status_text = f"Timer: {self.timer_service.break_timer}s | Faces: {face_count} ({face_conf}%) | Eyes: {eye_count} ({eye_conf}%)"
                detail_text = "STATUS: PAUSED - Move Away!" if (face_stable or eye_stable) else "STATUS: Active - Keep Looking Away"
                FrameRenderer.add_header_overlay(display_frame, status_text, detail_text)
                
                if face_stable or eye_stable:
                    FrameRenderer.add_warning_border(display_frame)
                
                # Convert to PhotoImage
                rgb_frame = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(rgb_frame)
                imgtk = ImageTk.PhotoImage(image=img)
                
                self.root.after(0, lambda im=imgtk: self.ui.update_camera_label(im))
                
                # Update timer based on detection
                current_time = time.time()
                
                if face_stable or eye_stable:
                    consecutive_detections += 1
                    consecutive_no_detections = 0
                    
                    if consecutive_detections >= config.DETECTION_THRESHOLD:
                        if not self.timer_service.timer_paused:
                            self.timer_service.pause_break_timer()
                            self.root.after(0, lambda: self.ui.set_status_paused())
                        
                        det_text = f"👤 {face_count} face(s) ({face_conf}%)  |  👁️ {eye_count} eye(s) ({eye_conf}%)"
                        self.root.after(0, lambda t=det_text: self.ui.update_detection_details(t, config.COLOR_DANGER))
                else:
                    consecutive_no_detections += 1
                    consecutive_detections = 0
                    
                    if consecutive_no_detections >= config.DETECTION_THRESHOLD:
                        if self.timer_service.timer_paused:
                            self.timer_service.resume_break_timer()
                            self.root.after(0, lambda: self.ui.set_status_active())
                        
                        det_text = f"👤 No face ({face_conf}%)  |  👁️ No eyes ({eye_conf}%) - Great job!"
                        self.root.after(0, lambda t=det_text: self.ui.update_detection_details(t, config.COLOR_SUCCESS))
                        
                        if current_time - last_update >= 1.0 and not self.timer_service.timer_paused:
                            self.timer_service.break_timer -= 1
                            last_update = current_time
                            self.root.after(0, lambda t=self.timer_service.break_timer: self.ui.update_break_timer(t))
            
            time.sleep(0.025)
        
        self.camera.release()
        self.is_monitoring = False
        self.root.after(0, self.on_break_complete)
    
    def _run_break_without_camera(self):
        """Run break without camera"""
        while self.timer_service.break_timer > 0 and self.is_monitoring:
            time.sleep(1)
            self.timer_service.break_timer -= 1
            self.root.after(0, lambda t=self.timer_service.break_timer:
                          self.ui.update_break_timer(t))
        
        self.is_monitoring = False
        self.root.after(0, self.on_break_complete)
    
    def close_break_window(self):
        """Close break window"""
        self.is_monitoring = False
        if self.camera:
            self.camera.release()
        if self.break_window:
            try:
                self.break_window.destroy()
            except:
                pass
