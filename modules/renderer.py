"""Rendering utilities for OpenCV frames"""

import cv2
import numpy as np
from modules import config


class FrameRenderer:
    """Handles rendering and annotations on video frames"""
    
    @staticmethod
    def draw_face_detection(frame, x, y, w, h, scale_x=1, scale_y=1):
        """
        Draw face detection rectangle on frame
        
        Args:
            frame: Frame to draw on
            x, y, w, h: Face coordinates and dimensions
            scale_x, scale_y: Scale factors for display
        """
        x_display = int(x * scale_x)
        y_display = int(y * scale_y)
        w_display = int(w * scale_x)
        h_display = int(h * scale_y)
        
        # Draw glow effect
        cv2.rectangle(frame, (x_display - 2, y_display - 2),
                     (x_display + w_display + 2, y_display + h_display + 2),
                     (0, 0, 100), 2)
        # Draw main rectangle
        cv2.rectangle(frame, (x_display, y_display),
                     (x_display + w_display, y_display + h_display),
                     (0, 0, 255), 3)
        
        # Add label
        label = 'FACE DETECTED!'
        (label_w, label_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
        cv2.rectangle(frame, (x_display, y_display - 30),
                     (x_display + label_w + 10, y_display - 5), (0, 0, 255), -1)
        cv2.putText(frame, label, (x_display + 5, y_display - 12),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    @staticmethod
    def draw_eye_detection(frame, x, y, w, h, face_x, face_y, scale_x=1, scale_y=1):
        """
        Draw eye detection on frame
        
        Args:
            frame: Frame to draw on
            x, y, w, h: Eye coordinates in face ROI
            face_x, face_y: Face position offset
            scale_x, scale_y: Scale factors for display
        """
        ex_display = int((face_x + x) * scale_x)
        ey_display = int((face_y + y) * scale_y)
        ew_display = int(w * scale_x)
        eh_display = int(h * scale_y)
        
        # Draw eye rectangle
        cv2.rectangle(frame, (ex_display, ey_display),
                     (ex_display + ew_display, ey_display + eh_display),
                     (255, 200, 0), 2)
        
        # Draw eye center
        center_x = ex_display + ew_display // 2
        center_y = ey_display + eh_display // 2
        cv2.circle(frame, (center_x, center_y), 5, (0, 255, 0), -1)
        cv2.circle(frame, (center_x, center_y), 8, (0, 255, 0), 2)
        
        # Label
        cv2.putText(frame, 'EYE', (ex_display, ey_display - 5),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 200, 0), 1)
    
    @staticmethod
    def add_header_overlay(frame, status_text, detail_text):
        """
        Add semi-transparent header overlay with status
        
        Args:
            frame: Frame to modify
            status_text: Main status text
            detail_text: Additional detail text
        """
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (frame.shape[1], 80), (15, 15, 25), -1)
        cv2.addWeighted(overlay, 0.85, frame, 0.15, 0, frame)
        
        cv2.putText(frame, status_text, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 136), 2)
        cv2.putText(frame, detail_text, (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    
    @staticmethod
    def add_warning_border(frame):
        """Add warning border to frame"""
        cv2.rectangle(frame, (0, 0), (frame.shape[1] - 1, frame.shape[0] - 1),
                     (0, 0, 255), 5)
    
    @staticmethod
    def prepare_display_frame(frame, width=640, height=480):
        """
        Resize frame for display
        
        Args:
            frame: Input frame
            width: Target width
            height: Target height
            
        Returns:
            Resized frame
        """
        return cv2.resize(frame, (width, height))
