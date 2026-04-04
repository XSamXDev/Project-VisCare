"""Break window management"""

import tkinter as tk
import time
import threading
import cv2
import numpy as np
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

    def _ui_call(self, callback, *args):
        """Run UI updates safely on the Tk main thread."""
        self.root.after(0, lambda: callback(*args))

    @staticmethod
    def _append_capped(buffer, value):
        buffer.append(value)
        if len(buffer) > config.BUFFER_SIZE:
            buffer.pop(0)

    @staticmethod
    def _confidence(buffer):
        return int((sum(buffer) / len(buffer)) * 100) if buffer else 0

    @staticmethod
    def _is_stable(buffer):
        return sum(buffer) >= (config.BUFFER_SIZE * 0.6)

    def _tick_break_timer(self, last_update):
        if self.timer_service.timer_paused:
            return last_update

        current_time = time.time()
        if current_time - last_update >= 1.0:
            self.timer_service.break_timer -= 1
            self._ui_call(self.ui.update_break_timer, self.timer_service.break_timer)
            return current_time

        return last_update
        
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
        
        self.break_window.protocol("WM_DELETE_WINDOW", lambda: None)
        self.break_window.bind('<Escape>', lambda e: "break")
        self.break_window.bind('<Alt-F4>', lambda e: "break")
        self.break_window.bind('<Control-w>', lambda e: "break")
        self.break_window.bind('<Control-q>', lambda e: "break")
        
        self.break_window.grab_set()
        self.break_window.focus_force()
        
        screen_width = self.break_window.winfo_screenwidth()
        screen_height = self.break_window.winfo_screenheight()

        self.ui = BreakWindowUI(self.break_window, screen_width, screen_height)
        self.ui.setup()

        self.is_monitoring = True
        camera_thread = threading.Thread(target=self.monitor_break, daemon=True)
        camera_thread.start()
    
    def monitor_break(self):
        """Monitor break with camera and detection"""
        if not self.camera.initialize():
            self._ui_call(self.ui.update_detection_details,
                "⚠️ Camera not available - Running without monitoring",
                config.COLOR_DANGER
            )
            self._run_break_without_camera()
            return
        
        self.camera.warmup_camera()
        
        face_detection_buffer = []
        eye_detection_buffer = []
        last_update = time.time()
        consecutive_detections = 0
        consecutive_no_detections = 0

        blank_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        blank_frame[:] = (29, 29, 53)
        cv2.putText(blank_frame, "Initializing camera...", (180, 240),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (168, 178, 209), 2)
        self._ui_call(self.ui.update_camera_label, self.camera.convert_frame_to_tkinter(blank_frame))

        while self.timer_service.break_timer > 0 and self.is_monitoring:
            ret, frame = self.camera.get_frame()
            
            if ret:
                display_frame = FrameRenderer.prepare_display_frame(frame)
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                gray = cv2.equalizeHist(gray)

                faces = self.detection.detect_faces(gray)
                face_count = len(faces)
                eye_count = 0

                scale_x = 640 / frame.shape[1]
                scale_y = 480 / frame.shape[0]

                for (x, y, w, h) in faces:
                    FrameRenderer.draw_face_detection(display_frame, x, y, w, h, scale_x, scale_y)

                    roi_gray = gray[y:y+h, x:x+w]
                    eyes = self.detection.detect_eyes(roi_gray, w, h)
                    eye_count += len(eyes)
                    
                    for (ex, ey, ew, eh) in eyes:
                        FrameRenderer.draw_eye_detection(
                            display_frame, ex, ey, ew, eh, x, y, scale_x, scale_y
                        )

                self._append_capped(face_detection_buffer, face_count > 0)
                self._append_capped(eye_detection_buffer, eye_count > 0)

                face_stable = self._is_stable(face_detection_buffer)
                eye_stable = self._is_stable(eye_detection_buffer)
                looking_at_screen = face_stable or eye_stable

                face_conf = self._confidence(face_detection_buffer)
                eye_conf = self._confidence(eye_detection_buffer)

                status_text = f"Timer: {self.timer_service.break_timer}s | Faces: {face_count} ({face_conf}%) | Eyes: {eye_count} ({eye_conf}%)"
                detail_text = "STATUS: PAUSED - Move Away!" if looking_at_screen else "STATUS: Active - Keep Looking Away"
                FrameRenderer.add_header_overlay(display_frame, status_text, detail_text)

                if looking_at_screen:
                    FrameRenderer.add_warning_border(display_frame)

                self._ui_call(
                    self.ui.update_camera_label,
                    self.camera.convert_frame_to_tkinter(display_frame)
                )

                if looking_at_screen:
                    consecutive_detections += 1
                    consecutive_no_detections = 0

                    if consecutive_detections >= config.DETECTION_THRESHOLD:
                        if not self.timer_service.timer_paused:
                            self.timer_service.pause_break_timer()
                            self._ui_call(self.ui.set_status_paused)
                        
                        det_text = (
                            f"👤 {face_count} face(s) ({face_conf}%)  |  "
                            f"👁️ {eye_count} eye(s) ({eye_conf}%)"
                        )
                        self._ui_call(self.ui.update_detection_details, det_text, config.COLOR_DANGER)
                else:
                    consecutive_no_detections += 1
                    consecutive_detections = 0

                    if consecutive_no_detections >= config.DETECTION_THRESHOLD:
                        if self.timer_service.timer_paused:
                            self.timer_service.resume_break_timer()
                            self._ui_call(self.ui.set_status_active)
                        
                        det_text = (
                            f"👤 No face ({face_conf}%)  |  "
                            f"👁️ No eyes ({eye_conf}%) - Great job!"
                        )
                        self._ui_call(self.ui.update_detection_details, det_text, config.COLOR_SUCCESS)

                        last_update = self._tick_break_timer(last_update)
            
            time.sleep(0.025)
        
        self.camera.release()
        self.is_monitoring = False
        self._ui_call(self.on_break_complete)
    
    def _run_break_without_camera(self):
        """Run break without camera"""
        while self.timer_service.break_timer > 0 and self.is_monitoring:
            time.sleep(1)
            self.timer_service.break_timer -= 1
            self._ui_call(self.ui.update_break_timer, self.timer_service.break_timer)
        
        self.is_monitoring = False
        self._ui_call(self.on_break_complete)
    
    def close_break_window(self):
        """Close break window"""
        self.is_monitoring = False
        if self.camera:
            self.camera.release()
        if self.break_window:
            try:
                self.break_window.destroy()
            except tk.TclError:
                pass
