#!/usr/bin/env python3
"""
External Drive Manager
Handles auto-mounting, path management, and drive health monitoring
"""

import os
import subprocess
import json
import time
from pathlib import Path
from typing import Dict, List, Optional

class DriveManager:
    def __init__(self):
        self.external_drives = [
            "/Volumes/ORICO_Storage",
            "/Volumes/ORICO",
            "/Volumes/RAYCUE"
        ]
        self.preferred_drive = "/Volumes/ORICO_Storage"
        self.mount_check_interval = 30  # seconds
        
    def is_drive_mounted(self, drive_path: str) -> bool:
        """Check if a specific drive is mounted"""
        return Path(drive_path).exists()
        
    def find_available_drive(self) -> Optional[str]:
        """Find the first available external drive"""
        for drive in self.external_drives:
            if self.is_drive_mounted(drive):
                return drive
        return None
        
    def get_apps_directory(self) -> Optional[str]:
        """Get the MacApps directory path on available drive"""
        available_drive = self.find_available_drive()
        if available_drive:
            apps_dir = f"{available_drive}/MacApps"
            if Path(apps_dir).exists():
                return apps_dir
        return None
        
    def create_apps_directory(self, drive_path: str) -> str:
        """Create MacApps directory structure on drive"""
        apps_dir = f"{drive_path}/MacApps"
        
        directories = [
            f"{apps_dir}/Development/Mobile",
            f"{apps_dir}/Development/Web", 
            f"{apps_dir}/Development/Tools",
            f"{apps_dir}/Development/Templates",
            f"{apps_dir}/Productivity",
            f"{apps_dir}/Utilities",
            f"{apps_dir}/Archives",
            f"{apps_dir}/.app-sessions"
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
            
        return apps_dir
        
    def monitor_drive_health(self) -> Dict[str, any]:
        """Monitor drive health and available space"""
        drive = self.find_available_drive()
        if not drive:
            return {"status": "no_drive", "available_space": 0}
            
        try:
            # Get disk usage
            stat = os.statvfs(drive)
            available_space = stat.f_bavail * stat.f_frsize
            total_space = stat.f_blocks * stat.f_frsize
            used_space = total_space - available_space
            
            usage_percent = (used_space / total_space) * 100
            
            return {
                "status": "healthy" if usage_percent < 85 else "warning",
                "drive_path": drive,
                "available_space": available_space,
                "total_space": total_space,
                "used_space": used_space,
                "usage_percent": usage_percent
            }
        except OSError:
            return {"status": "error", "available_space": 0}
            
    def update_symbolic_links(self) -> List[str]:
        """Update symbolic links to point to correct drive"""
        desktop_dir = "/Users/ekodevapps/Desktop"
        apps_dir = self.get_apps_directory()
        updated_links = []
        
        if not apps_dir:
            return []
            
        # Check common app directories that might have symbolic links
        potential_links = [
            f"{desktop_dir}/Projects/PulseCRMv4-main",
            f"{desktop_dir}/Projects/claude-ide-with-code-integration-main",
            f"{desktop_dir}/payflow",
            f"{desktop_dir}/SolarFlow-CRM-main",
            f"{desktop_dir}/App Directory/App Project Tracker"
        ]
        
        for link_path in potential_links:
            if Path(link_path).is_symlink():
                # Check if the target still exists
                try:
                    real_path = os.readlink(link_path)
                    if not Path(real_path).exists():
                        # Try to find the app in the new drive structure
                        app_name = Path(link_path).name
                        
                        # Search for the app in all development categories
                        for category in ["Web", "Mobile", "Tools", "Templates"]:
                            potential_target = f"{apps_dir}/Development/{category}/{app_name}"
                            if Path(potential_target).exists():
                                # Remove old link and create new one
                                os.unlink(link_path)
                                os.symlink(potential_target, link_path)
                                updated_links.append(f"{link_path} -> {potential_target}")
                                break
                except OSError:
                    pass
                    
        return updated_links
        
    def create_mount_monitor(self) -> None:
        """Create a background process to monitor drive mounting"""
        monitor_script = f"""#!/bin/bash
# Drive Mount Monitor
PREFERRED_DRIVE="{self.preferred_drive}"
CHECK_INTERVAL={self.mount_check_interval}

while true; do
    if [ ! -d "$PREFERRED_DRIVE" ]; then
        echo "$(date): Preferred drive not found, checking alternatives..."
        
        # Try to remount or find alternative
        python3 "{self.get_apps_directory() or '/tmp'}/.app-sessions/drive-manager.py" update_links
    fi
    
    sleep $CHECK_INTERVAL
done
"""
        
        monitor_path = "/tmp/drive-monitor.sh"
        with open(monitor_path, 'w') as f:
            f.write(monitor_script)
        os.chmod(monitor_path, 0o755)
        
    def export_config(self) -> Dict[str, any]:
        """Export current configuration for backup"""
        return {
            "external_drives": self.external_drives,
            "preferred_drive": self.preferred_drive,
            "current_drive": self.find_available_drive(),
            "apps_directory": self.get_apps_directory(),
            "drive_health": self.monitor_drive_health(),
            "timestamp": time.time()
        }
        
    def save_config(self, filepath: str = None) -> None:
        """Save configuration to file"""
        if not filepath:
            apps_dir = self.get_apps_directory()
            if apps_dir:
                filepath = f"{apps_dir}/.app-sessions/drive-config.json"
            else:
                filepath = "/tmp/drive-config.json"
                
        config = self.export_config()
        with open(filepath, 'w') as f:
            json.dump(config, f, indent=2)
            
    def format_size(self, bytes_size: int) -> str:
        """Format bytes to human readable format"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_size < 1024.0:
                return f"{bytes_size:.1f} {unit}"
            bytes_size /= 1024.0
        return f"{bytes_size:.1f} PB"

def main():
    import sys
    
    manager = DriveManager()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "status":
            health = manager.monitor_drive_health()
            print(f"Drive Status: {health['status']}")
            if health['status'] != 'no_drive':
                print(f"Drive Path: {health.get('drive_path', 'Unknown')}")
                print(f"Available Space: {manager.format_size(health['available_space'])}")
                print(f"Usage: {health.get('usage_percent', 0):.1f}%")
                
        elif command == "find_drive":
            drive = manager.find_available_drive()
            if drive:
                print(f"Available drive: {drive}")
            else:
                print("No external drives found")
                
        elif command == "update_links":
            updated = manager.update_symbolic_links()
            if updated:
                print("Updated symbolic links:")
                for link in updated:
                    print(f"  {link}")
            else:
                print("No symbolic links needed updating")
                
        elif command == "create_monitor":
            manager.create_mount_monitor()
            print("Drive monitor created")
            
        elif command == "save_config":
            manager.save_config()
            print("Configuration saved")
            
        else:
            print(f"Unknown command: {command}")
            print("Available commands: status, find_drive, update_links, create_monitor, save_config")
    else:
        # Default: show status
        health = manager.monitor_drive_health()
        apps_dir = manager.get_apps_directory()
        
        print("=== Drive Manager Status ===")
        print(f"Drive Status: {health['status']}")
        print(f"Apps Directory: {apps_dir or 'Not found'}")
        
        if health['status'] != 'no_drive':
            print(f"Available Space: {manager.format_size(health['available_space'])}")
            print(f"Usage: {health.get('usage_percent', 0):.1f}%")

if __name__ == "__main__":
    main()