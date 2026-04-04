"""Camera service for capturing and processing video frames"""

import cv2
import time
from PIL import Image, ImageTk
from modules import config


class CameraService:
    """Handles camera operations and frame capture"""
    
    def __init__(self):
        """Initialize camera service"""
        self.cap = None
        self.is_active = False
        
    def initialize(self):
        """Initialize camera capture"""
        self.cap = cv2.VideoCapture(0)
        
        if not self.cap.isOpened():
            return False

        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.CAMERA_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.CAMERA_HEIGHT)
        self.cap.set(cv2.CAP_PROP_FPS, config.CAMERA_FPS)
        self.cap.set(cv2.CAP_PROP_AUTOFOCUS, 1)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        
        self.is_active = True
        return True
    
    def get_frame(self):
        """
        Capture a frame from camera
        
        Returns:
            Tuple of (success, frame) or (False, None)
        """
        if not self.cap or not self.is_active:
            return False, None
        
        ret, frame = self.cap.read()
        return ret, frame
    
    def warmup_camera(self, frames=None):
        """
        Warmup camera by skipping initial frames
        
        Args:
            frames: Number of frames to skip
        """
        if frames is None:
            frames = config.CAMERA_WARMUP_FRAMES
        for _ in range(frames):
            self.cap.read()
            time.sleep(0.033)
    
    def convert_frame_to_tkinter(self, frame):
        """
        Convert OpenCV frame to PhotoImage for tkinter
        
        Args:
            frame: OpenCV frame in BGR format
            
        Returns:
            ImageTk.PhotoImage
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb_frame)
        return ImageTk.PhotoImage(image=img)
    
    def release(self):
        """Release camera resources"""
        if self.cap:
            self.cap.release()
        self.is_active = False
