<div align="center">

# 🎯 Project Tracker - Enhanced Desktop Application

![Python](https://img.shields.io/badge/Python-3.6%2B-blue?style=for-the-badge&logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/PySide6-Qt%20for%20Python-green?style=for-the-badge&logo=qt&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)
![Version](https://img.shields.io/badge/Version-2.0-brightgreen?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Active-success?style=for-the-badge)

**A feature-rich desktop application for tracking and managing projects with an intuitive UI, advanced productivity features, and comprehensive project analytics.**

[Features](#-features) • [Installation](#-installation) • [Quick Start](#-quick-start) • [Usage](#-usage-guide) • [Contributing](#-contributing)

</div>

---

## 📋 Table of Contents

- [🌟 Overview](#-overview)
- [✨ Features](#-features)
- [🚀 Installation](#-installation)
- [🎬 Quick Start](#-quick-start)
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

### ✅ Current Version Features (v2.0)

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

### 🔄 Partially Implemented Features

- 💾 **Export Options** `#19`: JSON and CSV export (PDF/iCal pending)
- 🎨 **Theme System**: Dark/light themes (full coverage in progress)
- 📦 **Project Archiving** `#32`: Archive functionality (UI improvements pending)

---

## 🚀 Installation

### Prerequisites

Before you begin, ensure you have the following installed:

- ![Python](https://img.shields.io/badge/Python-3.6%2B-blue?logo=python&logoColor=white) Python 3.6 or higher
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
python -m venv env
env\Scripts\activate
```

</details>

<details>
<summary><b>macOS/Linux</b></summary>

```bash
python3 -m venv env
source env/bin/activate
```

</details>

### Step 3: Install Dependencies

```bash
pip install PySide6
```

Or use the requirements file:

```bash
pip install -r requirements.txt
```

### Step 4: Verify Installation

```bash
python -c "import PySide6; print('PySide6 installed successfully!')"
```

---

## 🎬 Quick Start

### Running the Application

**Main Enhanced Version:**
```bash
python project_tracker_enhanced.py
```

**Basic Version:**
```bash
python project_tracker.py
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

## 📖 Usage Guide

### ⌨️ Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+N` | Create new project |
| `Ctrl+F` | Focus search bar |
| `Ctrl+K` | Open command palette |
| `Ctrl+S` | Manual save |
| `Ctrl+T` | Open templates |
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

### ⏱️ Time Tracking

1. Open project details
2. Navigate to **"⏱️ Time Tracking"** tab
3. Use Pomodoro timer or manual entry
4. View total time spent per project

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

### 💾 Data Management

#### Export Projects

- **File formats**: JSON, CSV
- **Location**: Click **"💾 Export"** button

#### Import Projects

- **Format**: JSON only
- **Location**: Click **"📥 Import"** button
- ⚠️ **Warning**: Replaces current data

#### Backup & Version History

- ✅ Automatic backups every 30 seconds
- 📝 Last 10 versions stored in `~/.project_tracker/history/`
- 🔄 Restore from settings dialog

---

## 🗂️ Project Structure

```
ProjectTracker/
├── project_tracker.py              # Basic version
├── project_tracker_enhanced.py     # Main application (v2.0)
├── INTEGRATION_GUIDE.md            # Integration documentation
├── README.md                       # This file
│
├── Feature Modules/
│   ├── keyboard_shortcuts.py       # Keyboard shortcuts handler
│   ├── command_palette.py          # Command palette UI
│   ├── enhanced_notifications.py   # Notification system
│   ├── statistics_dashboard.py     # Analytics dashboard
│   ├── project_templates.py        # Template manager
│   ├── glassmorphism_effects.py    # UI effects
│   ├── drag_drop_reordering.py     # Drag & drop support
│   ├── context_menus.py            # Context menu system
│   ├── skeleton_loading.py         # Loading animations
│   ├── rich_text_editor.py         # Markdown editor
│   ├── onboarding_tutorial.py      # First-run tutorial
│   ├── focus_mode.py               # Focus mode implementation
│   ├── heatmap_calendar.py         # Activity heatmap
│   └── charts_integration.py       # Chart rendering
│
└── Data/
    └── ~/.project_tracker/
        ├── projects_data.json      # Main data file
        └── history/                # Version backups
```

---

## 🔮 Upcoming Features

### Phase 4 - Performance & Scalability (Next)

- 🚀 **Lazy Loading & Virtualization** `#22`: Virtual scrolling for 100+ projects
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
- ☁️ **Cloud Sync Preparation** `#21`: Sync infrastructure, conflict resolution
- 🔐 **Encrypted Backups** `#31`: Password protection, cloud backup integration

### Phase 8 - Cross-Platform Expansion

- 📱 **Mobile Companion** `#33`: Mobile app, cross-device sync

---

## 🛠️ Configuration

### Settings Location

```
~/.project_tracker/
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

### Customize Settings

1. Click **"⚙️ Settings"** button
2. Modify preferences
3. Changes auto-save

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
- 🧪 Test features before submitting PR
- 📖 Update documentation for new features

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

</details>

<details>
<summary><b>Keyboard Shortcuts Not Working</b></summary>

- Ensure no conflicting system shortcuts
- Try restarting the application

</details>

<details>
<summary><b>Performance Issues with 50+ Projects</b></summary>

- Enable lazy loading (coming in Phase 4)
- Archive old completed projects

</details>

<details>
<summary><b>Theme Not Changing</b></summary>

- Delete settings file and restart
- Check `~/.project_tracker/` for corrupted config

</details>

### Getting Help

- 📖 Check the `INTEGRATION_GUIDE.md` for detailed documentation
- 📝 Review module docstrings in source code
- 🐛 Open an issue on GitHub with:
  - Python version
  - PySide6 version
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

---

## 📊 Version History

### v2.0 (Current)

- ✅ Complete Phase 1-3 features
- ✨ Enhanced UI with glassmorphism
- 📊 Advanced analytics dashboard
- 📝 Rich text editor with Markdown
- 🎓 Interactive onboarding tutorial

### v1.0

- ✅ Basic project tracking
- 📊 Simple progress management
- 💾 JSON data storage

---

<div align="center">

### Made with ❤️ by [venomunicorn](https://github.com/venomunicorn)

[![GitHub](https://img.shields.io/badge/GitHub-View%20Repository-black?style=for-the-badge&logo=github)](https://github.com/venomunicorn/ProjectTracker)
[![Issues](https://img.shields.io/badge/Issues-Report%20Bug-red?style=for-the-badge&logo=github)](https://github.com/venomunicorn/ProjectTracker/issues)
[![Pull Requests](https://img.shields.io/badge/PRs-Welcome-brightgreen?style=for-the-badge&logo=github)](https://github.com/venomunicorn/ProjectTracker/pulls)

**⭐ Star this repository if you find it helpful!**

</div>
