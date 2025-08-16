#!/bin/bash

# App Launcher - Quick access to organized apps on external drive
# This script provides a menu-driven interface to launch apps

EXTERNAL_DRIVE="/Volumes/ORICO_Storage"
APPS_DIR="$EXTERNAL_DRIVE/MacApps"
SESSIONS_DIR="$APPS_DIR/.app-sessions"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

# Function to check if external drive is mounted
check_drive() {
    if [ ! -d "$EXTERNAL_DRIVE" ]; then
        echo -e "${RED}❌ External drive not found!${NC}"
        echo "Please connect your ORICO_Storage drive and try again."
        read -p "Press Enter to exit..."
        exit 1
    fi
}

# Function to show app categories
show_categories() {
    echo -e "${BLUE}📱 App Categories:${NC}"
    echo "1. 🌐 Web Development"
    echo "2. 📱 Mobile Development" 
    echo "3. 🔧 Tools & Utilities"
    echo "4. 📄 Templates"
    echo "5. 🗂️  All Apps"
    echo "6. 📊 Session Status"
    echo "7. ⚙️  Management Tools"
    echo "8. 🔄 Backup & Sync"
    echo "0. ❌ Exit"
}

# Function to list and launch apps in a category
launch_category_apps() {
    local category="$1"
    local category_dir="$APPS_DIR/Development/$category"
    
    if [ ! -d "$category_dir" ]; then
        echo -e "${RED}Category directory not found: $category${NC}"
        return
    fi
    
    echo -e "${YELLOW}Apps in $category:${NC}"
    local apps=($(ls -1 "$category_dir" 2>/dev/null))
    
    if [ ${#apps[@]} -eq 0 ]; then
        echo "No apps found in this category."
        return
    fi
    
    # List apps with numbers
    for i in "${!apps[@]}"; do
        echo "$((i+1)). ${apps[i]}"
    done
    
    echo -n "Select app to launch (0 to go back): "
    read choice
    
    if [[ "$choice" -ge 1 && "$choice" -le ${#apps[@]} ]]; then
        local selected_app="${apps[$((choice-1))]}"
        local app_path="$category_dir/$selected_app"
        
        echo -e "${GREEN}Launching $selected_app...${NC}"
        python3 "$SESSIONS_DIR/smart-launcher.py" launch "$selected_app" 2>/dev/null || {
            # Fallback launch method
            if [[ -d "$app_path" ]]; then
                echo "Opening in Finder..."
                open "$app_path"
            fi
        }
    fi
}

# Function to show session status
show_session_status() {
    echo -e "${BLUE}📊 Session Status:${NC}"
    python3 "$SESSIONS_DIR/smart-launcher.py" list 2>/dev/null || {
        echo "Session tracker not available"
    }
    
    echo -e "\n${BLUE}💾 Backup Status:${NC}"
    python3 "$SESSIONS_DIR/auto-backup.py" status 2>/dev/null || {
        echo "Backup system not available"
    }
    
    echo -e "\n${BLUE}💽 Drive Status:${NC}"
    python3 "$SESSIONS_DIR/drive-manager.py" status 2>/dev/null || {
        echo "Drive manager not available"
    }
}

# Function to show management tools
show_management_tools() {
    echo -e "${BLUE}⚙️  Management Tools:${NC}"
    echo "1. 📦 Organize remaining apps"
    echo "2. 🔄 Update symbolic links" 
    echo "3. 📂 Open apps directory"
    echo "4. 🖥️  Open sessions directory"
    echo "0. ⬅️  Back to main menu"
    
    echo -n "Select tool: "
    read choice
    
    case $choice in
        1)
            echo -e "${YELLOW}Running app organizer...${NC}"
            bash "$SESSIONS_DIR/app-manager.sh" organize
            ;;
        2)
            echo -e "${YELLOW}Updating symbolic links...${NC}"
            python3 "$SESSIONS_DIR/drive-manager.py" update_links
            ;;
        3)
            open "$APPS_DIR"
            ;;
        4)
            open "$SESSIONS_DIR"
            ;;
    esac
}

# Function to show backup and sync options
show_backup_sync() {
    echo -e "${BLUE}🔄 Backup & Sync:${NC}"
    echo "1. 📸 Create snapshot"
    echo "2. ♻️  Restore from backup"
    echo "3. 🧹 Cleanup old backups"
    echo "4. ☁️  Sync to cloud"
    echo "0. ⬅️  Back to main menu"
    
    echo -n "Select option: "
    read choice
    
    case $choice in
        1)
            echo -e "${YELLOW}Creating backup snapshot...${NC}"
            python3 "$SESSIONS_DIR/auto-backup.py" snapshot
            ;;
        2)
            echo -e "${YELLOW}Restoring from latest backup...${NC}"
            python3 "$SESSIONS_DIR/auto-backup.py" restore
            ;;
        3)
            echo -e "${YELLOW}Cleaning up old backups...${NC}"
            python3 "$SESSIONS_DIR/auto-backup.py" cleanup
            ;;
        4)
            echo -e "${YELLOW}Syncing to cloud storage...${NC}"
            python3 "$SESSIONS_DIR/auto-backup.py" sync
            ;;
    esac
}

# Main function
main() {
    clear
    echo -e "${GREEN}🚀 App Launcher${NC}"
    echo "========================================"
    
    check_drive
    
    while true; do
        echo ""
        show_categories
        echo -n "Select option: "
        read choice
        
        case $choice in
            1)
                launch_category_apps "Web"
                ;;
            2)
                launch_category_apps "Mobile"
                ;;
            3)
                launch_category_apps "Tools"
                ;;
            4)
                launch_category_apps "Templates"
                ;;
            5)
                echo -e "${YELLOW}All available apps:${NC}"
                python3 "$SESSIONS_DIR/smart-launcher.py" list
                ;;
            6)
                show_session_status
                ;;
            7)
                show_management_tools
                ;;
            8)
                show_backup_sync
                ;;
            0)
                echo -e "${GREEN}Goodbye! 👋${NC}"
                exit 0
                ;;
            *)
                echo -e "${RED}Invalid option. Please try again.${NC}"
                ;;
        esac
        
        echo -e "\nPress Enter to continue..."
        read
        clear
        echo -e "${GREEN}🚀 App Launcher${NC}"
        echo "========================================"
    done
}

# Run main function
main