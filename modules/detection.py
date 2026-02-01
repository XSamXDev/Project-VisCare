"""Detection service for face and eye detection using OpenCV cascades"""

import cv2
import numpy as np
from modules import config


class DetectionService:
    """Handles face and eye detection with cascading classifiers"""
    
    def __init__(self):
        """Initialize cascade classifiers for face and eye detection"""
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
        
    def detect_faces(self, gray):
        """
        Detect faces using multiple cascades
        
        Args:
            gray: Grayscale image
            
        Returns:
            List of face detections (x, y, w, h)
        """
        faces1 = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=config.FACE_SCALE_FACTOR,
            minNeighbors=config.FACE_MIN_NEIGHBORS,
            minSize=config.FACE_MIN_SIZE,
            flags=cv2.CASCADE_SCALE_IMAGE
        )
        
        faces2 = self.face_cascade_alt.detectMultiScale(
            gray,
            scaleFactor=config.FACE_SCALE_FACTOR,
            minNeighbors=config.FACE_MIN_NEIGHBORS,
            minSize=config.FACE_MIN_SIZE,
            flags=cv2.CASCADE_SCALE_IMAGE
        )
        
        # Combine and remove duplicates
        all_faces = list(faces1) + list(faces2)
        return self.remove_duplicate_detections(all_faces)
    
    def detect_eyes(self, roi_gray, roi_width, roi_height):
        """
        Detect eyes in a face region
        
        Args:
            roi_gray: Grayscale ROI of face region
            roi_width: Width of ROI
            roi_height: Height of ROI
            
        Returns:
            List of eye detections (x, y, w, h)
        """
        eyes1 = self.eye_cascade.detectMultiScale(
            roi_gray,
            scaleFactor=config.EYE_SCALE_FACTOR,
            minNeighbors=config.EYE_MIN_NEIGHBORS,
            minSize=config.EYE_MIN_SIZE,
            maxSize=(int(roi_width * 0.4), int(roi_height * 0.3))
        )
        
        eyes2 = self.eye_cascade_glasses.detectMultiScale(
            roi_gray,
            scaleFactor=config.EYE_SCALE_FACTOR,
            minNeighbors=config.EYE_MIN_NEIGHBORS,
            minSize=config.EYE_MIN_SIZE,
            maxSize=(int(roi_width * 0.4), int(roi_height * 0.3))
        )
        
        # Combine eye detections
        all_eyes = list(eyes1) + list(eyes2)
        eyes = self.remove_duplicate_detections(all_eyes)
        
        # Filter eyes to top half of face and reasonable positions
        valid_eyes = []
        for (ex, ey, ew, eh) in eyes:
            if ey < roi_height * 0.6:
                valid_eyes.append((ex, ey, ew, eh))
        
        # Take only top 2 eyes if more detected
        valid_eyes = sorted(valid_eyes, key=lambda e: e[1])[:2]
        return valid_eyes
    
    def remove_duplicate_detections(self, detections, overlap_threshold=None):
        """
        Remove duplicate/overlapping detections
        
        Args:
            detections: List of detections (x, y, w, h)
            overlap_threshold: Threshold for overlap (default from config)
            
        Returns:
            List of non-overlapping detections
        """
        if overlap_threshold is None:
            overlap_threshold = config.OVERLAP_THRESHOLD
            
        if len(detections) == 0:
            return []
        
        detections = list(detections)
        detections = sorted(detections, key=lambda d: d[2] * d[3], reverse=True)
        
        keep = []
        for detection in detections:
            x1, y1, w1, h1 = detection
            overlaps = False
            
            for kept in keep:
                x2, y2, w2, h2 = kept
                
                # Calculate overlap
                x_overlap = max(0, min(x1 + w1, x2 + w2) - max(x1, x2))
                y_overlap = max(0, min(y1 + h1, y2 + h2) - max(y1, y2))
                overlap_area = x_overlap * y_overlap
                
                area1 = w1 * h1
                area2 = w2 * h2
                
                if overlap_area > overlap_threshold * min(area1, area2):
                    overlaps = True
                    break
            
            if not overlaps:
                keep.append(detection)
        
        return keep
