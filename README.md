<div align="center">

# 🎯 Project Tracker - Enhanced Desktop Application

![Python](https://img.shields.io/badge/Python-3.6%2B-blue?style=for-the-badge&logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/PySide6-Qt%20for%20Python-green?style=for-the-badge&logo=qt&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)
![Version](https://img.shields.io/badge/Version-3.0-brightgreen?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Production%20Ready-success?style=for-the-badge)

**A feature-rich desktop application for tracking and managing projects with an intuitive UI, advanced productivity features, and comprehensive project analytics.**

[Features](#-features) • [Installation](#-installation) • [Quick Start](#-quick-start) • [Build Executable](#-building-executable) • [Usage](#-usage-guide) • [Contributing](#-contributing)

</div>

---

## 📋 Table of Contents

- [🌟 Overview](#-overview)
- [✨ Features](#-features)
- [🚀 Installation](#-installation)
- [🎬 Quick Start](#-quick-start)
- [🏗️ Building Executable](#️-building-executable)
- [📖 Usage Guide](#-usage-guide)
- [🗂️ Project Structure](#️-project-structure)
- [🔮 Upcoming Features](#-upcoming-features)
- [🛠️ Configuration](#️-configuration)
- [🤝 Contributing](#-contributing)
- [🐛 Troubleshooting](#-troubleshooting)
- [📄 License](#-license)
- [📊 Version History](#-version-history)

---

## 🌟 Overview

**Project Tracker** is a comprehensive desktop application built with PySide6 that helps you organize, track, and manage multiple projects efficiently. It features a modern glassmorphic UI with dark/light themes, keyboard shortcuts, command palette, time tracking, sub-tasks, and advanced analytics.

### 🎯 Key Highlights

| Feature | Description |
|---------|-------------|
| 🎨 **Modern UI** | Glassmorphism effects with smooth animations |
| ⚡ **Productivity Tools** | Pomodoro timer, keyboard shortcuts, command palette |
| 📊 **Advanced Tracking** | Sub-tasks, dependencies, time tracking, version history |
| 📈 **Smart Analytics** | Statistics dashboard, progress prediction, heatmap calendar |
| 🗂️ **Flexible Organization** | Categories, tags, templates, recurring projects |

<div align="center">

### 🖼️ Screenshots

*Coming Soon - Modern glassmorphic interface with intuitive project management*

</div>

---

## ✨ Features

### ✅ Current Version Features (v3.0)

#### 🚀 Phase 1 - High Impact Features (Fully Implemented)

- ⌨️ **Keyboard Shortcuts** `#6`: Quick actions with `Ctrl+N`, `Ctrl+F`, `Ctrl+K`, `Ctrl+S`
- 🎨 **Command Palette** `#5`: Fast command execution with fuzzy search
- 🔔 **Enhanced Notifications** `#17`: System tray notifications with customizable alerts
- 📊 **Statistics Dashboard** `#10`: Comprehensive analytics with charts and insights
- 📋 **Project Templates** `#15`: Reusable project templates for common workflows

#### 🎯 Phase 2 - UX Enhancements (Fully Implemented)

- ✨ **Glassmorphism Effects** `#1`: Modern frosted glass UI elements
- 🔄 **Drag & Drop Reordering** `#7`: Intuitive project organization
- ✓ **Sub-Tasks & Dependencies** `#13`: Break down projects into manageable tasks
- ⏱️ **Time Tracking & Pomodoro Timer** `#9`: Built-in productivity timer
- 🔁 **Recurring Projects** `#14`: Automatic project recurrence (daily/weekly/monthly)
- 🏷️ **Advanced Filtering & Tagging** `#16`: Multi-level project filtering
- 🔮 **Progress Prediction** `#11`: AI-based completion date estimation
- 📝 **Version History** `#20`: Automatic project history backup

#### 🎁 Phase 3 - Quick Wins (Fully Implemented)

- 🖱️ **Context Menus** `#29`: Right-click actions for quick operations
- ⏳ **Skeleton Loading Screens** `#26`: Smooth loading animations
- 📝 **Rich Text Descriptions** `#8`: Markdown editor with live preview
- 🎓 **Onboarding Tutorial** `#28`: Interactive first-run experience
- 🎯 **Focus Mode** `#18`: Distraction-free work environment
- 🗓️ **Heatmap Calendar View** `#12`: GitHub-style activity tracking
- 👁️ **HUD Overlay Mode**: Always-on-top floating window
- 👤 **Profile Manager**: Multiple user profiles with isolated data
- 🚀 **Auto-Start Manager**: Cross-platform startup integration

### 🔄 Fully Integrated Features

- 💾 **Export Options** `#19`: JSON and CSV export
- 🎨 **Theme System**: Complete dark/light theme support
- 📦 **Project Archiving** `#32`: Full archive functionality
- 🔒 **Security**: Input validation and secure data storage

---

## 🚀 Installation

### Prerequisites

Before you begin, ensure you have the following installed:

- ![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white) Python 3.8 or higher
- ![pip](https://img.shields.io/badge/pip-Latest-green?logo=pypi&logoColor=white) pip (Python package manager)

### Step 1: Clone the Repository

```bash
git clone https://github.com/venomunicorn/ProjectTracker.git
cd ProjectTracker
```

### Step 2: Create Virtual Environment (Recommended)

<details>
<summary><b>Windows</b></summary>

```bash
python -m venv venv
venv\Scripts\activate
```

</details>

<details>
<summary><b>macOS/Linux</b></summary>

```bash
python3 -m venv venv
source venv/bin/activate
```

</details>

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

Or install minimum dependencies:

```bash
pip install PySide6
```

### Step 4: Verify Installation

```bash
python -c "import PySide6; print('PySide6 installed successfully!')"
```

---

## 🎬 Quick Start

### Running from Source

**Main Enhanced Version (Recommended):**
```bash
python project_tracker_enhanced.py
```

**Alternative Entry Point:**
```bash
python main.py
```

### First Launch

1. 📁 The application will create a `.project_tracker` directory in your home folder
2. 🎓 On first run, the onboarding tutorial will guide you through the features
3. ✅ A sample project will be created to help you get started

### Creating Your First Project

1. Click **"➕ Add Project"** or press `Ctrl+N`
2. Fill in the project details:
   - **Name** (required)
   - **Description** (supports Markdown)
   - **Category**
   - **Tags** (comma-separated)
   - **Deadline** (optional)
3. Add sub-tasks if needed
4. Click **"Save Project"**

---

## 🏗️ Building Executable

### Quick Build (Automated)

We provide automated build scripts for all platforms:

#### Windows

```bash
# Run the build script
build.bat

# Or manually with PyInstaller
pyinstaller --clean --noconfirm project_tracker.spec
```

Output: `dist\ProjectTracker.exe`

#### macOS

```bash
# Make script executable
chmod +x build.sh

# Run the build script
./build.sh

# Or manually with PyInstaller
pyinstaller --clean --noconfirm project_tracker.spec
```

Output: `dist/ProjectTracker.app`

#### Linux

```bash
# Make script executable
chmod +x build.sh

# Run the build script
./build.sh

# Or manually with PyInstaller
pyinstaller --clean --noconfirm project_tracker.spec
```

Output: `dist/ProjectTracker`

### Build Requirements

```bash
# Install build dependencies
pip install -r requirements-prod.txt
pip install pyinstaller
```

### Advanced Build Options

For detailed build instructions including:
- **Creating installers** (Windows, macOS, Linux)
- **Code signing** (macOS)
- **Size optimization**
- **CI/CD automation**
- **Multi-platform builds**

See the **[BUILD_GUIDE.md](BUILD_GUIDE.md)** for comprehensive documentation.

### Distribution

After building, you can distribute the executable:

- **Windows**: `.exe` file or create installer with Inno Setup
- **macOS**: `.app` bundle or create `.dmg` installer
- **Linux**: Binary or create AppImage

**Example GitHub Release:**

```bash
gh release create v3.0 \
  --title "Project Tracker v3.0" \
  --notes "Production release with all 77 features" \
  dist/ProjectTracker.exe \
  dist/ProjectTracker.app \
  dist/ProjectTracker
```

---

## 📖 Usage Guide

### ⌨️ Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+N` | Create new project |
| `Ctrl+F` | Focus search bar |
| `Ctrl+K` | Open command palette |
| `Ctrl+S` | Manual save |
| `Ctrl+T` | Open templates |
| `Ctrl+H` | Toggle HUD overlay |
| `Ctrl+Shift+S` | View statistics |
| `F5` | Refresh view |

### 🎨 Command Palette (`Ctrl+K`)

Type commands to quickly:

- ✅ Create projects
- 📊 View statistics
- 📋 Manage templates
- 💾 Export/import data
- ✏️ Edit specific projects
- 📦 Archive completed projects
- 🎯 Toggle focus mode
- 👁️ Toggle HUD overlay

### 📊 Project Management

#### Project States

| State | Progress | Description |
|-------|----------|-------------|
| 🆕 **Upcoming** | 0% | Projects not yet started |
| 🔄 **Active** | 1-99% | In-progress projects (max 5 active) |
| ✅ **Completed** | 100% | Finished projects |

#### Progress Tracking

- Use **+5/-5** buttons for quick updates
- Enter exact percentage in the spin box
- Enable **auto-calculate** to derive progress from sub-tasks
- View **progress prediction** based on velocity

### ⏱️ Time Tracking

1. Open project details
2. Navigate to **"⏱️ Time Tracking"** tab
3. Use Pomodoro timer (25 min sessions) or manual entry
4. View total time spent per project
5. Export time reports to CSV

### ✓ Sub-Tasks & Dependencies

#### Creating Sub-Tasks:

1. Edit a project
2. Go to **"✓ Sub-Tasks"** tab
3. Add tasks and mark completion
4. Enable auto-calculation for automatic progress updates

### 📋 Templates

#### Create a Template:

1. Edit an existing project
2. Go to **"⚙️ Advanced"** tab
3. Check **"Save as template"**

#### Use a Template:

1. Click **"📋 Templates"** button or press `Ctrl+T`
2. Select a template
3. Modify and save as a new project

### 📊 Statistics & Analytics

Access the dashboard via **"📊 Statistics"** to view:

- ✅ Total, active, and completed project counts
- 📈 Completion rate percentage
- 🏷️ Projects by category
- 📅 Recent activity timeline
- ⏱️ Time tracking summary
- 📋 Detailed project tables with predictions
- 🗓️ Heatmap calendar view

### 💾 Data Management

#### Export Projects

- **File formats**: JSON, CSV
- **Location**: Click **"💾 Export"** button
- **System Tray**: Right-click tray icon → Export

#### Import Projects

- **Format**: JSON only
- **Location**: Click **"📥 Import"** button
- ⚠️ **Warning**: Replaces current data

#### Backup & Version History

- ✅ Automatic backups every 30 seconds
- 📝 Last 10 versions stored in `~/.project_tracker/history/`
- 🔄 Restore from version history in settings

### 👁️ HUD Overlay Mode

Display active projects in an always-on-top window:

1. Press `Ctrl+H` or use command palette
2. Drag the HUD to position it anywhere
3. Customize opacity and size in settings
4. Click to jump to main window

### 🎯 Focus Mode

Minimize distractions:

1. Activate via command palette or system tray
2. Hides non-essential UI elements
3. Shows only active project and timer
4. Press `Esc` to exit

### 👤 Profile Manager

Manage multiple user profiles:

1. Open Settings → Profiles
2. Create new profile or switch between existing
3. Each profile has isolated data
4. Export/import profiles for backup

---

## 🗂️ Project Structure

```
ProjectTracker/
├── project_tracker_enhanced.py     # Main application (Production)
├── main.py                         # Entry point
├── README.md                       # This file
├── BUILD_GUIDE.md                  # Complete build instructions
├── DEPLOYMENT_GUIDE.md             # Deployment documentation
├── requirements.txt                # Python dependencies
├── requirements-prod.txt           # Production dependencies
├── build.sh                        # macOS/Linux build script
├── build.bat                       # Windows build script
├── project_tracker.spec            # PyInstaller spec file
│
├── Feature Modules/
│   ├── focus_mode.py               # Focus mode implementation
│   ├── hud_overlay.py              # HUD overlay window
│   ├── heatmap_calendar.py         # Activity heatmap
│   ├── glassmorphism_effects.py    # UI effects
│   ├── profile_manager.py          # Profile management
│   ├── system_tray_manager.py      # Enhanced system tray
│   ├── keyboard_shortcuts.py       # Keyboard shortcuts
│   ├── command_palette.py          # Command palette
│   ├── statistics_dashboard.py     # Analytics dashboard
│   ├── project_templates.py        # Template manager
│   ├── enhanced_notifications.py   # Notification system
│   ├── context_menus.py            # Context menus
│   ├── rich_text_editor.py         # Markdown editor
│   └── onboarding_tutorial.py      # Onboarding tutorial
│
├── tests/                          # Test suite
│   ├── test_integration.py         # Integration tests
│   ├── test_features.py            # Feature tests
│   └── test_performance.py         # Performance tests
│
└── Data/
    └── ~/.project_tracker/
        ├── projects_data.json      # Main data file
        ├── history/                # Version backups
        └── profiles/               # User profiles
```

---

## 🔮 Upcoming Features

### Phase 4 - Performance & Scalability (Planned)

- 🚀 **Lazy Loading & Virtualization** `#22`: Virtual scrolling for 1000+ projects
- 🗄️ **SQLite Database Migration** `#24`: Replace JSON with database, full-text search

### Phase 5 - Advanced UX & Visualization

- 🔤 **Variable Typography System** `#2`: Variable fonts, optical sizing
- 🎨 **Enhanced Color System** `#4`: System accent colors, adaptive palettes
- 📈 **Enhanced Progress Charts**: Line/pie charts, visual analytics improvements
- 🎬 **3D Interactive Icons** `#3`: Spline/Rive animations, hover effects

### Phase 6 - Advanced Features

- 🖥️ **Multi-Window Support** `#23`: Separate windows, Picture-in-Picture
- 📐 **Window Snap Integration** `#30`: Aero Snap optimization, position memory

### Phase 7 - Ecosystem & Extensibility

- 🔌 **Plugin System** `#25`: Extensibility architecture, Python API
- ☁️ **Cloud Sync** `#21`: Multi-device synchronization
- 🔐 **Encrypted Backups** `#31`: Password protection, cloud backup integration

### Phase 8 - Cross-Platform Expansion

- 📱 **Mobile Companion** `#33`: Mobile app, cross-device sync

---

## 🛠️ Configuration

### Settings Location

```
~/.project_tracker/
├── projects_data.json      # Project data
├── settings.ini            # Application settings
├── history/                # Version backups
└── profiles/               # User profiles
```

### Key Settings

| Setting | Default | Description |
|---------|---------|-------------|
| `theme` | dark | UI theme (dark/light) |
| `progress_step` | 5 | Progress increment step |
| `sort_method` | updated | Default sort order |
| `pomodoro_duration` | 25 | Pomodoro timer minutes |
| `notifications_enabled` | true | System notifications |
| `first_run` | true | Show onboarding tutorial |
| `auto_start` | false | Start with system |
| `hud_enabled` | false | Enable HUD overlay |

### Customize Settings

1. Click **"⚙️ Settings"** button
2. Modify preferences
3. Changes auto-save
4. Restart for some changes to take effect

---

## 🤝 Contributing

Contributions are welcome! To contribute:

1. 🍴 Fork the repository
2. 🌿 Create a feature branch: `git checkout -b feature/amazing-feature`
3. 💾 Commit changes: `git commit -m 'Add amazing feature'`
4. 📤 Push to branch: `git push origin feature/amazing-feature`
5. 🔀 Open a Pull Request

### Development Guidelines

- ✅ Follow PEP 8 style guidelines
- 📝 Add docstrings to all functions/classes
- 🧪 Write tests for new features
- 📖 Update documentation
- 🔒 Validate security implications

### Running Tests

```bash
# Run all tests
python -m pytest tests/

# Run specific test file
python -m pytest tests/test_integration.py

# Run with coverage
python -m pytest --cov=. tests/
```

---

## 🐛 Troubleshooting

### Common Issues

<details>
<summary><b>PySide6 Import Error</b></summary>

```bash
pip install --upgrade PySide6
```

</details>

<details>
<summary><b>Data File Not Found</b></summary>

- The app creates `~/.project_tracker/` on first run
- Check file permissions on home directory
- Verify Python has write access

</details>

<details>
<summary><b>Keyboard Shortcuts Not Working</b></summary>

- Ensure no conflicting system shortcuts
- Try restarting the application
- Check if running in focus mode

</details>

<details>
<summary><b>Performance Issues with 100+ Projects</b></summary>

- Archive old completed projects
- Use search/filter to narrow down view
- Consider exporting old projects

</details>

<details>
<summary><b>Theme Not Changing</b></summary>

- Delete settings file and restart
- Check `~/.project_tracker/settings.ini`
- Reset to defaults in settings

</details>

<details>
<summary><b>Executable Build Fails</b></summary>

```bash
# Clear build cache
rm -rf build/ dist/ *.spec

# Reinstall PyInstaller
pip install --upgrade --force-reinstall pyinstaller

# Try building again
python -m PyInstaller project_tracker_enhanced.py
```

</details>

### Getting Help

- 📖 Check [BUILD_GUIDE.md](BUILD_GUIDE.md) for build issues
- 📖 Check [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for deployment details
- 📝 Review module docstrings in source code
- 🐛 Open an issue on GitHub with:
  - Python version
  - PySide6 version
  - Operating system
  - Error messages/screenshots
  - Steps to reproduce

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- Built with **PySide6** - Qt for Python
- Inspired by modern project management tools
- Community contributions and feedback
- Special thanks to all contributors

---

## 📊 Version History

### v3.0 (Current - November 2025)

- ✅ All 77 features fully integrated
- ✨ HUD Overlay Mode
- 👤 Profile Manager
- 🚀 Auto-Start Manager
- 🎯 Focus Mode
- 📊 Enhanced Statistics Dashboard
- 🏗️ Complete build system with automated scripts
- 📝 Comprehensive documentation
- 🔒 Security hardening
- 🧪 Full test coverage

### v2.0 (September 2025)

- ✅ Phase 1-3 features complete
- ✨ Enhanced UI with glassmorphism
- 📊 Advanced analytics dashboard
- 📝 Rich text editor with Markdown
- 🎓 Interactive onboarding tutorial

### v1.0 (Initial Release)

- ✅ Basic project tracking
- 📊 Simple progress management
- 💾 JSON data storage

---

<div align="center">

### Made with ❤️ by [venomunicorn](https://github.com/venomunicorn)

[![GitHub](https://img.shields.io/badge/GitHub-View%20Repository-black?style=for-the-badge&logo=github)](https://github.com/venomunicorn/ProjectTracker)
[![Issues](https://img.shields.io/badge/Issues-Report%20Bug-red?style=for-the-badge&logo=github)](https://github.com/venomunicorn/ProjectTracker/issues)
[![Pull Requests](https://img.shields.io/badge/PRs-Welcome-brightgreen?style=for-the-badge&logo=github)](https://github.com/venomunicorn/ProjectTracker/pulls)
[![Documentation](https://img.shields.io/badge/Docs-Complete-blue?style=for-the-badge&logo=read-the-docs)](https://github.com/venomunicorn/ProjectTracker#readme)

**⭐ Star this repository if you find it helpful!**

---

### Quick Links

[🏗️ Build Guide](BUILD_GUIDE.md) | [🚀 Deployment Guide](DEPLOYMENT_GUIDE.md) | [📖 Full Documentation](https://github.com/venomunicorn/ProjectTracker/wiki) | [💬 Discussions](https://github.com/venomunicorn/ProjectTracker/discussions)

</div>