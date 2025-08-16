# MacApps Manager 🚀

> **A comprehensive app organization system that manages applications on external drives while maintaining seamless desktop workflow and intelligent session state tracking.**

## ✨ Features

### 🎯 **Smart Organization**
- **Automated categorization** of apps (Web, Mobile, Tools, Templates)
- **Symbolic link management** - apps appear to work normally from desktop
- **External drive integration** with health monitoring and auto-mounting

### 💾 **Session State Tracking**
- **Never lose your place** - remembers last opened files, git branches, window positions
- **Multi-app support** - Xcode, VS Code/Cursor, and generic applications
- **Git-aware** - preserves working directory and branch state

### 🔄 **Automated Backup & Sync**
- **Timestamped snapshots** of session data with automatic cleanup
- **Cloud integration** - syncs to iCloud, Dropbox, Google Drive, OneDrive
- **Conflict resolution** and multi-device support

### 🖥️ **User-Friendly Interface**
- **Menu-driven launcher** with category browsing
- **One-click session restoration** 
- **Health monitoring** and status reporting

## 🚀 Quick Start

### Prerequisites
- macOS with Python 3.x
- External drive (tested with ORICO drives)
- Git (for development projects)

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/ekodevapps/MacApps-Manager.git
   cd MacApps-Manager
   ```

2. **Copy scripts to your external drive:**
   ```bash
   # Replace with your external drive path
   EXTERNAL_DRIVE="/Volumes/YourExternalDrive"
   mkdir -p "$EXTERNAL_DRIVE/MacApps/.app-sessions"
   cp -r scripts/* "$EXTERNAL_DRIVE/MacApps/.app-sessions/"
   chmod +x "$EXTERNAL_DRIVE/MacApps/.app-sessions/"*.{py,sh}
   ```

3. **Install desktop launcher:**
   ```bash
   cp examples/"App Launcher.command" ~/Desktop/
   chmod +x ~/Desktop/"App Launcher.command"
   ```

### First Run

1. **Double-click "App Launcher.command"** on your desktop
2. **Select option 7 (Management Tools) → 1 (Organize remaining apps)**
3. **Your apps will be automatically organized and linked!**

## 📁 Directory Structure

```
MacApps-Manager/
├── scripts/                    # Core management scripts
│   ├── session-tracker.py      # Session state management
│   ├── smart-launcher.py       # App launching with session restore
│   ├── drive-manager.py        # External drive management
│   ├── auto-backup.py          # Backup and sync system
│   └── app-manager.sh          # Main organization script
├── examples/
│   └── App Launcher.command    # Desktop launcher interface
└── README.md                   # This file
```

**On your external drive:**
```
/Volumes/YourDrive/MacApps/
├── Development/
│   ├── Mobile/          # Xcode projects, Swift apps
│   ├── Web/             # Next.js, React, Node.js projects
│   ├── Tools/           # CLI tools, utilities
│   └── Templates/       # App templates, boilerplates
├── Productivity/        # Productivity applications
├── Utilities/           # System utilities
├── Archives/            # Completed/legacy projects
└── .app-sessions/       # Management scripts and session data
```

## 🛠️ Usage

### Desktop Launcher (Recommended)
Double-click **"App Launcher.command"** for an interactive menu to:
- Browse and launch apps by category
- View session and backup status
- Access management tools
- Create backups and sync to cloud

### Command Line Interface

```bash
# List all apps with sessions
python3 smart-launcher.py list

# Launch app with session restoration
python3 smart-launcher.py launch "AppName"

# Organize apps automatically
bash app-manager.sh organize

# Check drive status
python3 drive-manager.py status

# Create backup snapshot
python3 auto-backup.py snapshot
```

## 🔧 Core Components

### Session Tracker (`session-tracker.py`)
- **Captures app state** including file paths, git branches, window positions
- **Auto-detects project types** (Xcode, VS Code, generic)
- **Stores session data** in JSON format for quick restoration

### Smart Launcher (`smart-launcher.py`)
- **Restores previous sessions** when launching apps
- **Handles git branch switching** automatically
- **Graceful fallbacks** if restoration fails

### Drive Manager (`drive-manager.py`)
- **Auto-detects external drives** and handles mounting
- **Health monitoring** with space usage alerts
- **Symbolic link management** for seamless desktop integration

### Auto Backup (`auto-backup.py`)
- **Automated snapshots** with configurable retention
- **Cloud sync integration** for multi-device access
- **Change detection** to minimize unnecessary backups

### App Manager (`app-manager.sh`)
- **Bulk app organization** with category detection
- **Symbolic link creation** for desktop integration
- **Progress reporting** and error handling

## 📊 Supported Applications

| Type | Examples | Session Data Tracked |
|------|----------|---------------------|
| **Xcode Projects** | iOS/macOS apps | Git branch, project files, build settings |
| **VS Code/Cursor** | Web projects | Workspace state, open files, git branch |
| **Generic Apps** | Any application | Last access time, file paths |

## 🔄 Backup & Sync

### Automatic Features
- ✅ **Change detection** - only backs up when sessions change
- ✅ **Retention management** - keeps 10 most recent snapshots
- ✅ **Cloud sync** - automatically syncs to available cloud services
- ✅ **Multi-device support** - session data available across Macs

### Manual Operations
```bash
# Create immediate backup
python3 auto-backup.py snapshot

# Restore from latest backup
python3 auto-backup.py restore

# Force cloud synchronization
python3 auto-backup.py sync

# Clean up old backups
python3 auto-backup.py cleanup
```

## 🚨 Troubleshooting

### External Drive Not Found
```bash
# Check available drives
python3 drive-manager.py find_drive

# Update drive configuration
python3 drive-manager.py status
```

### Broken Symbolic Links
```bash
# Auto-fix broken links
python3 drive-manager.py update_links

# Manual link creation
ln -sf "/Volumes/Drive/MacApps/Development/Web/AppName" "/path/to/desktop/location"
```

### Session Data Lost
```bash
# Check backup status
python3 auto-backup.py status

# Restore from backup
python3 auto-backup.py restore

# Check cloud storage for synced data
```

## 🎨 Customization

### Adding New Categories
1. Create directory: `mkdir "/Volumes/Drive/MacApps/Development/NewCategory"`
2. Update `app-manager.sh` to include new category
3. Modify `App Launcher.command` menu options

### Changing External Drive
1. Update script paths in all Python files
2. Run `python3 drive-manager.py update_links`
3. Recreate symbolic links if needed

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

### Development Setup
```bash
git clone https://github.com/ekodevapps/MacApps-Manager.git
cd MacApps-Manager
# Make your changes
# Test thoroughly with your external drive setup
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⭐ Support

If you find this project helpful, please consider giving it a star ⭐ on GitHub!

## 🐛 Issues

Found a bug or have a feature request? Please open an issue on the [GitHub Issues](https://github.com/ekodevapps/MacApps-Manager/issues) page.

---

**Made with ❤️ for developers who want organized, accessible apps with perfect session management.**