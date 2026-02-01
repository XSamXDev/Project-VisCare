"""Configuration settings for the Eye Care Application"""

# Timer settings (in seconds)
WORK_DURATION = 20 * 60  # 20 minutes (demo: 3 seconds)
BREAK_DURATION = 20    # 20 seconds

# Detection settings
BUFFER_SIZE = 5  # 5 frame average for stability
DETECTION_THRESHOLD = 3  # Need 3 consecutive frames to confirm
OVERLAP_THRESHOLD = 0.5  # For duplicate detection removal

# Face detection parameters
FACE_SCALE_FACTOR = 1.05
FACE_MIN_NEIGHBORS = 6
FACE_MIN_SIZE = (80, 80)

# Eye detection parameters
EYE_SCALE_FACTOR = 1.05
EYE_MIN_NEIGHBORS = 8
EYE_MIN_SIZE = (25, 25)

# Camera settings
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720
CAMERA_FPS = 30
CAMERA_WARMUP_FRAMES = 5
CAMERA_DISPLAY_FPS = 40  # ~40 FPS for smooth display

# UI settings
WINDOW_WIDTH = 650
WINDOW_HEIGHT = 550
BREAK_DISPLAY_WIDTH = 640
BREAK_DISPLAY_HEIGHT = 480

# Color scheme (modern dark theme)
COLOR_DARK_BG = '#1a1a2e'
COLOR_HEADER_BG = '#16213e'
COLOR_CARD_BG = '#0f3460'
COLOR_CARD_ALT = '#1d1d35'
COLOR_PRIMARY = '#00d4ff'
COLOR_SUCCESS = '#00ff88'
COLOR_DANGER = '#ff4757'
COLOR_WARNING = '#ff9f43'
COLOR_ACCENT = '#ffd700'
COLOR_TEXT_PRIMARY = '#a8b2d1'
COLOR_TEXT_MUTED = '#5f6c7b'

# Detection status colors
COLOR_DETECTION_ACTIVE = (0, 255, 136)  # BGR format for OpenCV
COLOR_DETECTION_PAUSED = (0, 0, 255)    # BGR format for OpenCV

# Fonts
FONT_HEADER = ("Segoe UI", 22, "bold")
FONT_LARGE = ("Segoe UI", 60, "bold")
FONT_XLARGE = ("Segoe UI", 100, "bold")
FONT_MEDIUM = ("Segoe UI", 14, "bold")
FONT_SMALL = ("Segoe UI", 12)
