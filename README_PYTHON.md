# Disciplin - Modern Progress Tracker (Python/C++ Port)

A beautiful, modern desktop application for tracking project progress with overlay mode and system integration.
Ported from Electron to Python/PyQt6 for better performance and no Node.js dependency.

## Features

- **Project Management**: Create, edit, and delete projects with progress tracking
- **Smart Organization**: Automatic grouping into Upcoming (0%), Active (1-99%), and Completed (100%)
- **Active Limit**: Maximum 5 active projects to maintain focus
- **Overlay Mode**: Always-on-top transparent overlay showing active projects
- **System Integration**: Minimize to tray, auto-start, global shortcuts
- **Modern UI**: Glassmorphism, smooth animations, dark/light themes
- **Data Safety**: Automatic saving, backup/restore, CSV export
- **Celebration**: Confetti and fireworks when completing projects

## Technology Stack

- **Python 3.10+**: Main application language
- **PyQt6**: Cross-platform GUI framework
- **C++**: Performance-critical operations (optional)
- **JSON**: Data storage
- **QSS**: Qt Style Sheets for UI styling

## Installation

### Prerequisites
- Python 3.10 or higher
- pip package manager
- (Optional) C++ compiler for building C++ extensions

### Steps

1. Clone the repository:
```bash
git clone https://github.com/venomunicorn/ProjectTracker.git
cd ProjectTracker
git checkout python-cpp-port
```

2. Create virtual environment (recommended):
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the application:
```bash
python main.py
```

## Building Standalone Executable

To create a standalone executable:

```bash
# Install PyInstaller
pip install pyinstaller

# Build executable
python build.py
```

The executable will be in the `dist/` directory.

## Keyboard Shortcuts

- `Ctrl+Shift+D` (Cmd+Shift+D on Mac): Toggle main window
- `Ctrl+Shift+O` (Cmd+Shift+O on Mac): Toggle overlay
- `Ctrl+N`: New project
- `Ctrl+S`: Save (auto-save enabled by default)
- `Ctrl+B`: Backup data

## Project Structure

```
Disciplin/
├── main.py                 # Application entry point
├── src/
│   ├── ui/                 # UI components
│   │   ├── main_window.py
│   │   ├── overlay.py
│   │   ├── project_card.py
│   │   └── dialogs/
│   ├── core/               # Business logic
│   │   ├── project_manager.py
│   │   ├── data_manager.py
│   │   └── settings_manager.py
│   ├── utils/              # Utilities
│   │   ├── constants.py
│   │   └── helpers.py
│   ├── resources/          # Resources
│   │   ├── styles/         # QSS stylesheets
│   │   └── icons/          # Application icons
│   └── cpp/                # C++ extensions (optional)
├── data/                   # User data
└── backups/                # Backup files
```

## License

MIT License

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.
