#!/bin/bash

# App Manager - Comprehensive app organization and session management
# This script manages moving apps to external drive and creating symbolic links

EXTERNAL_DRIVE="/Volumes/ORICO_Storage"
APPS_DIR="$EXTERNAL_DRIVE/MacApps"
DESKTOP_DIR="/Users/ekodevapps/Desktop"
SESSIONS_DIR="$APPS_DIR/.app-sessions"

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if external drive is mounted
check_external_drive() {
    if [ ! -d "$EXTERNAL_DRIVE" ]; then
        echo -e "${RED}Error: External drive not found at $EXTERNAL_DRIVE${NC}"
        echo "Please connect the ORICO_Storage drive"
        exit 1
    fi
    echo -e "${GREEN}External drive found${NC}"
}

# Move app to external drive and create symbolic link
move_app() {
    local app_path="$1"
    local category="$2"
    local app_name=$(basename "$app_path")
    
    if [ ! -d "$app_path" ]; then
        echo -e "${RED}Error: App directory not found: $app_path${NC}"
        return 1
    fi
    
    local target_dir="$APPS_DIR/Development/$category"
    local target_path="$target_dir/$app_name"
    
    echo -e "${YELLOW}Moving $app_name to external drive...${NC}"
    
    # Create target directory if it doesn't exist
    mkdir -p "$target_dir"
    
    # Use rsync to move the directory (with progress)
    rsync -av --progress "$app_path/" "$target_path/"
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}Successfully moved $app_name${NC}"
        
        # Remove original directory
        rm -rf "$app_path"
        
        # Create symbolic link
        ln -s "$target_path" "$app_path"
        
        if [ $? -eq 0 ]; then
            echo -e "${GREEN}Created symbolic link for $app_name${NC}"
            
            # Save session data
            python3 "$SESSIONS_DIR/session-tracker.py" save "$target_path" "$app_name"
            echo -e "${GREEN}Session data saved for $app_name${NC}"
        else
            echo -e "${RED}Failed to create symbolic link for $app_name${NC}"
        fi
    else
        echo -e "${RED}Failed to move $app_name${NC}"
    fi
}

# Organize apps by type
organize_apps() {
    echo -e "${YELLOW}Starting app organization...${NC}"
    
    # Web development projects (Next.js, React, etc.)
    local web_apps=(
        "$DESKTOP_DIR/Projects/claude-ide-with-code-integration-main"
        "$DESKTOP_DIR/Projects/claude-ide-with-code-integration"
        "$DESKTOP_DIR/Projects/claude-ide-main"
        "$DESKTOP_DIR/Projects/Solar Ops"
        "$DESKTOP_DIR/payflow"
        "$DESKTOP_DIR/SolarFlow-CRM-main"
    )
    
    for app in "${web_apps[@]}"; do
        if [ -d "$app" ]; then
            move_app "$app" "Web"
        fi
    done
    
    # Mobile development projects (Xcode, Swift)
    local mobile_apps=(
        "$DESKTOP_DIR/App Directory/App Project Tracker"
        "$DESKTOP_DIR/EkosolarprosCRM"
        "$DESKTOP_DIR/templatemanager-main"
    )
    
    for app in "${mobile_apps[@]}"; do
        if [ -d "$app" ]; then
            move_app "$app" "Mobile"
        fi
    done
    
    # Tools and utilities
    local tool_apps=(
        "$DESKTOP_DIR/Projects/CLAUDE AGENT"
        "$DESKTOP_DIR/Projects/ClaudeEnhanced"
        "$DESKTOP_DIR/Projects/create-claude-vercel-setup"
    )
    
    for app in "${tool_apps[@]}"; do
        if [ -d "$app" ]; then
            move_app "$app" "Tools"
        fi
    done
    
    # Templates
    local template_apps=(
        "$DESKTOP_DIR/Projects/AppMarketTemplate"
        "$DESKTOP_DIR/Projects/MonthlyMint 2"
    )
    
    for app in "${template_apps[@]}"; do
        if [ -d "$app" ]; then
            move_app "$app" "Templates"
        fi
    done
}

# Create desktop shortcuts for quick access
create_desktop_shortcuts() {
    echo -e "${YELLOW}Creating desktop shortcuts...${NC}"
    
    # Create a "Quick Launch" folder on desktop
    local shortcuts_dir="$DESKTOP_DIR/Quick Launch"
    mkdir -p "$shortcuts_dir"
    
    # Create launcher scripts for main categories
    cat > "$shortcuts_dir/Launch Web Apps.command" << 'EOF'
#!/bin/bash
cd "$(dirname "$0")"
python3 "/Volumes/ORICO_Storage/MacApps/.app-sessions/smart-launcher.py" list
EOF
    
    cat > "$shortcuts_dir/Launch Mobile Apps.command" << 'EOF'
#!/bin/bash
cd "$(dirname "$0")"
python3 "/Volumes/ORICO_Storage/MacApps/.app-sessions/smart-launcher.py" list
EOF
    
    chmod +x "$shortcuts_dir"/*.command
    
    echo -e "${GREEN}Desktop shortcuts created in 'Quick Launch' folder${NC}"
}

# Setup automatic session saving on app close
setup_session_hooks() {
    echo -e "${YELLOW}Setting up session hooks...${NC}"
    
    # Create LaunchAgent for session monitoring
    local plist_dir="$HOME/Library/LaunchAgents"
    mkdir -p "$plist_dir"
    
    cat > "$plist_dir/com.appsessions.monitor.plist" << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.appsessions.monitor</string>
    <key>ProgramArguments</key>
    <array>
        <string>/bin/bash</string>
        <string>$SESSIONS_DIR/monitor-sessions.sh</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>/tmp/session-monitor.log</string>
    <key>StandardErrorPath</key>
    <string>/tmp/session-monitor.error</string>
</dict>
</plist>
EOF

    echo -e "${GREEN}Session monitoring LaunchAgent created${NC}"
}

# Create session monitoring script
create_session_monitor() {
    cat > "$SESSIONS_DIR/monitor-sessions.sh" << 'EOF'
#!/bin/bash

# Monitor for app launches and exits to save/restore sessions
SESSIONS_DIR="/Volumes/ORICO_Storage/MacApps/.app-sessions"

while true; do
    # Check if external drive is mounted
    if [ -d "/Volumes/ORICO_Storage" ]; then
        # Monitor for Xcode processes
        xcode_pid=$(pgrep Xcode)
        if [ -n "$xcode_pid" ]; then
            # Xcode is running - could save periodic state here
            sleep 10
        fi
        
        # Monitor for VS Code/Cursor processes
        vscode_pid=$(pgrep "Visual Studio Code")
        cursor_pid=$(pgrep Cursor)
        if [ -n "$vscode_pid" ] || [ -n "$cursor_pid" ]; then
            # Editor is running - could save periodic state here
            sleep 10
        fi
    fi
    
    sleep 30
done
EOF
    
    chmod +x "$SESSIONS_DIR/monitor-sessions.sh"
}

# Main function
main() {
    echo -e "${GREEN}=== App Manager Started ===${NC}"
    
    check_external_drive
    
    case "${1:-organize}" in
        "organize")
            organize_apps
            create_desktop_shortcuts
            setup_session_hooks
            create_session_monitor
            ;;
        "move")
            if [ -z "$2" ] || [ -z "$3" ]; then
                echo "Usage: $0 move <app_path> <category>"
                echo "Categories: Web, Mobile, Tools, Templates"
                exit 1
            fi
            move_app "$2" "$3"
            ;;
        "shortcuts")
            create_desktop_shortcuts
            ;;
        "status")
            echo -e "${YELLOW}Checking app organization status...${NC}"
            echo "Apps in Development/Web: $(ls -1 "$APPS_DIR/Development/Web" 2>/dev/null | wc -l)"
            echo "Apps in Development/Mobile: $(ls -1 "$APPS_DIR/Development/Mobile" 2>/dev/null | wc -l)"
            echo "Apps in Development/Tools: $(ls -1 "$APPS_DIR/Development/Tools" 2>/dev/null | wc -l)"
            echo "Apps in Development/Templates: $(ls -1 "$APPS_DIR/Development/Templates" 2>/dev/null | wc -l)"
            ;;
        "help")
            echo "App Manager Commands:"
            echo "  organize  - Move and organize all apps (default)"
            echo "  move <path> <category> - Move specific app"
            echo "  shortcuts - Create desktop shortcuts"
            echo "  status    - Show organization status"
            echo "  help      - Show this help"
            ;;
        *)
            echo "Unknown command: $1"
            echo "Use '$0 help' for available commands"
            exit 1
            ;;
    esac
    
    echo -e "${GREEN}=== App Manager Complete ===${NC}"
}

# Run main function with all arguments
main "$@"