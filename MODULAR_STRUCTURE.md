# 20-20-20 Eye Care Assistant - Modular Version

## Project Structure

The application has been converted into a modular architecture with the following modules:

```
Project SxR/
├── main.py                          # Entry point
├── projectX.py                      # Original monolithic version (kept for reference)
└── modules/
    ├── __init__.py                  # Package initialization
    ├── config.py                    # Configuration & constants
    ├── timer.py                     # Timer service (work/break timers)
    ├── detection.py                 # Face & eye detection service
    ├── camera.py                    # Camera capture service
    ├── renderer.py                  # Frame rendering & annotations
    ├── ui_factory.py                # UI component factory
    ├── main_window.py               # Main application window
    ├── break_window_ui.py           # Break window UI components
    ├── break_manager.py             # Break window management & monitoring
    ├── completion_window.py         # Break completion dialog
    └── app.py                       # Main application controller
```

## Module Descriptions

### config.py
- Central configuration file with all constants
- Timer settings, detection parameters, color scheme
- Easy to modify all settings in one place

### timer.py
- **TimerService**: Manages work and break timers
- Handles timer state (running, paused, break mode)
- Provides formatted time strings and progress calculations

### detection.py
- **DetectionService**: Face and eye detection using OpenCV cascades
- Multi-cascade detection for better accuracy
- Duplicate detection removal
- Methods: `detect_faces()`, `detect_eyes()`, `remove_duplicate_detections()`

### camera.py
- **CameraService**: Camera capture and frame handling
- Initializes camera with optimal settings
- Frame conversion to tkinter PhotoImage
- Camera warmup and cleanup

### renderer.py
- **FrameRenderer**: Handles all frame rendering and annotations
- Drawing face/eye rectangles and labels
- Header overlays with status information
- Warning borders and text annotations

### ui_factory.py
- **UIFactory**: Factory pattern for creating styled UI components
- Centralized UI creation with consistent styling
- Methods for creating headers, buttons, labels, progress bars, etc.

### main_window.py
- **MainWindow**: Main application window management
- Displays timer, progress, stats, and controls
- Handles UI updates during work phase
- Button event handling

### break_window_ui.py
- **BreakWindowUI**: Break window UI components
- Creates side-by-side layout (camera + break info)
- Manages detection display, timer, and status indicators

### break_manager.py
- **BreakWindowManager**: Orchestrates break phase
- Creates fullscreen break window
- Runs camera monitoring with detection
- Handles pause/resume logic based on detection
- Fallback for when camera is unavailable

### completion_window.py
- **CompletionWindow**: Break completion message dialog
- Shows completion stats and options
- Callback handlers for next cycle or rest

### app.py
- **EyeCareApp**: Main application controller
- Coordinates between all modules
- Manages workflow (work → break → completion → work)
- Thread management and timing logic

### main.py
- Simple entry point that imports and runs the application

## Key Benefits of Modularization

1. **Separation of Concerns**: Each module has a single responsibility
2. **Reusability**: Modules can be used independently
3. **Testability**: Easier to unit test individual components
4. **Maintainability**: Changes are localized to relevant modules
5. **Scalability**: Easy to add new features without affecting existing code
6. **Configuration**: All settings in one place (config.py)
7. **Readability**: Cleaner, more understandable code structure

## Running the Application

```bash
python main.py
```

## Dependencies

- opencv-python (cv2)
- pillow (PIL)
- tkinter (built-in with Python)

## Comparison with Original

| Aspect | Original | Modular |
|--------|----------|---------|
| Lines of Code | 857 in 1 file | Distributed across 12 files |
| Class Count | 1 monolithic class | 10+ focused classes |
| Configuration | Scattered constants | Centralized in config.py |
| Testability | Difficult | Easy per module |
| Maintainability | Challenging | Simple |
| Extensibility | Limited | Highly extensible |

## Future Improvements

The modular structure makes it easy to:
- Add new detection methods
- Implement different UI themes
- Create alternative break window layouts
- Add logging and analytics
- Implement data persistence
- Create API endpoints
- Add configuration files (JSON/YAML)
- Implement scheduling features
