# Disciplin - Modern Progress Tracker

A beautiful, modern desktop application for tracking project progress with overlay mode and system integration.

## Features

- **Project Management**: Create, edit, and delete projects with progress tracking
- **Smart Organization**: Automatic grouping into Upcoming (0%), Active (1-99%), and Completed (100%)
- **Active Limit**: Maximum 5 active projects to maintain focus
- **Overlay Mode**: Always-on-top transparent overlay showing active projects
- **System Integration**: Minimize to tray, auto-start, global shortcuts
- **Modern UI**: Glassmorphism, smooth animations, dark/light themes
- **Data Safety**: Automatic saving, backup/restore, CSV export
- **Celebration**: Confetti and fireworks when completing projects

## Installation

### Prerequisites
- Node.js 18+ and npm

### Steps

1. Clone the repository:
```bash
git clone https://github.com/venomunicorn/ProjectTracker.git
cd ProjectTracker
```

2. Install dependencies:
```bash
npm install
```

3. Run in development mode:
```bash
npm run dev
```

4. Build for production:
```bash
# Windows
npm run build:win

# macOS
npm run build:mac

# Linux
npm run build:linux
```

## Usage

### Keyboard Shortcuts
- `Ctrl+Shift+D` (Cmd+Shift+D on Mac): Toggle main window
- `Ctrl+Shift+O` (Cmd+Shift+O on Mac): Toggle overlay

### Project Progress
- Click `-` or `+` buttons to adjust progress
- Configure step size (1%, 5%, 10%) in settings
- Projects automatically move between sections based on progress

### Overlay Mode
- Always stays on top of other windows
- Transparent and click-through
- Shows only active projects
- Toggle from tray or using keyboard shortcut

## Technology Stack

- **Electron**: Cross-platform desktop framework
- **JavaScript**: ES6+ with modern patterns
- **CSS3**: Custom properties, glassmorphism, animations
- **Node.js**: File system operations, IPC

## Project Structure

```
Disciplin/
├── src/
│   ├── main/          # Electron main process
│   ├── renderer/      # UI layer (HTML/CSS/JS)
│   └── utils/         # Shared utilities
├── data/              # User data storage
├── backups/           # Backup files
└── dist/              # Build output
```

## License

MIT License - See LICENSE file for details

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.

## Support

For issues and feature requests, please use the GitHub issue tracker.