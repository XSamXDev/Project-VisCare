"""
Initialize the modules package
"""

from modules.config import *
from modules.timer import TimerService
from modules.detection import DetectionService
from modules.camera import CameraService
from modules.renderer import FrameRenderer
from modules.ui_factory import UIFactory
from modules.break_window_ui import BreakWindowUI
from modules.break_manager import BreakWindowManager
from modules.completion_window import CompletionWindow
from modules.main_window import MainWindow

__all__ = [
    'TimerService',
    'DetectionService',
    'CameraService',
    'FrameRenderer',
    'UIFactory',
    'BreakWindowUI',
    'BreakWindowManager',
    'CompletionWindow',
    'MainWindow',
]
