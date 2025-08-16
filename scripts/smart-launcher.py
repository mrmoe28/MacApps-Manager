#!/usr/bin/env python3
"""
Smart App Launcher
Launches applications and restores their session states
"""

import json
import os
import subprocess
import sys
from pathlib import Path

# Add current directory to Python path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from session_tracker import AppSessionTracker
except ImportError:
    # Fallback if import fails - create minimal tracker
    class AppSessionTracker:
        def __init__(self):
            self.sessions_dir = "/Volumes/ORICO_Storage/MacApps/.app-sessions"
            self.session_file = f"{self.sessions_dir}/app_sessions.json"
            
        def load_all_sessions(self):
            if not os.path.exists(self.session_file):
                return {}
            try:
                with open(self.session_file, 'r') as f:
                    return json.load(f)
            except:
                return {}
                
        def load_session(self, app_name):
            sessions = self.load_all_sessions()
            return sessions.get(app_name)

class SmartLauncher:
    def __init__(self):
        self.tracker = AppSessionTracker()
        self.external_drive = "/Volumes/ORICO_Storage"
        
    def check_external_drive(self) -> bool:
        """Check if external drive is mounted"""
        return Path(self.external_drive).exists()
        
    def mount_external_drive(self) -> bool:
        """Attempt to mount external drive"""
        if self.check_external_drive():
            return True
            
        print("External drive not found. Please connect ORICO_Storage drive.")
        return False
        
    def launch_xcode_project(self, app_name: str, session_data: dict) -> None:
        """Launch Xcode project with session restoration"""
        project_path = session_data.get('project_path')
        
        if not project_path or not Path(project_path).exists():
            print(f"Project path not found: {project_path}")
            return
            
        # Restore git branch if specified
        git_branch = session_data.get('git_branch')
        if git_branch:
            try:
                subprocess.run(
                    ['git', 'checkout', git_branch],
                    cwd=project_path,
                    check=True,
                    capture_output=True
                )
                print(f"Switched to branch: {git_branch}")
            except subprocess.CalledProcessError:
                print(f"Could not switch to branch: {git_branch}")
                
        # Find and open Xcode project
        xcodeproj_files = list(Path(project_path).glob("*.xcodeproj"))
        if xcodeproj_files:
            subprocess.run(['open', str(xcodeproj_files[0])])
            print(f"Opened Xcode project: {xcodeproj_files[0].name}")
        else:
            print("No Xcode project file found")
            
    def launch_vscode_project(self, app_name: str, session_data: dict) -> None:
        """Launch VS Code/Cursor project with session restoration"""
        project_path = session_data.get('project_path')
        
        if not project_path or not Path(project_path).exists():
            print(f"Project path not found: {project_path}")
            return
            
        # Restore git branch if specified
        git_branch = session_data.get('git_branch')
        if git_branch:
            try:
                subprocess.run(
                    ['git', 'checkout', git_branch],
                    cwd=project_path,
                    check=True,
                    capture_output=True
                )
                print(f"Switched to branch: {git_branch}")
            except subprocess.CalledProcessError:
                print(f"Could not switch to branch: {git_branch}")
                
        # Try to open with Cursor first, then VS Code
        try:
            subprocess.run(['cursor', project_path], check=True)
            print(f"Opened with Cursor: {project_path}")
        except (subprocess.CalledProcessError, FileNotFoundError):
            try:
                subprocess.run(['code', project_path], check=True)
                print(f"Opened with VS Code: {project_path}")
            except (subprocess.CalledProcessError, FileNotFoundError):
                print("Neither Cursor nor VS Code found. Opening in Finder.")
                subprocess.run(['open', project_path])
                
    def launch_generic_app(self, app_name: str, session_data: dict) -> None:
        """Launch generic application"""
        app_path = session_data.get('app_path')
        
        if not app_path or not Path(app_path).exists():
            print(f"App path not found: {app_path}")
            return
            
        subprocess.run(['open', app_path])
        print(f"Opened: {app_path}")
        
    def launch_app(self, app_name: str) -> None:
        """Launch application and restore session"""
        if not self.mount_external_drive():
            return
            
        session_data = self.tracker.load_session(app_name)
        
        if not session_data:
            print(f"No session data found for {app_name}")
            return
            
        project_type = session_data.get('project_type', 'generic')
        
        print(f"Launching {app_name} (type: {project_type})...")
        
        if project_type == 'xcode':
            self.launch_xcode_project(app_name, session_data)
        elif project_type == 'vscode':
            self.launch_vscode_project(app_name, session_data)
        else:
            self.launch_generic_app(app_name, session_data)
            
        print(f"Session restored for {app_name}")
        
    def list_available_apps(self) -> None:
        """List all apps with saved sessions"""
        if not self.mount_external_drive():
            return
            
        sessions = self.tracker.load_all_sessions()
        
        if not sessions:
            print("No saved app sessions found.")
            return
            
        print("Available apps:")
        for app_name, session_data in sessions.items():
            last_updated = session_data.get('last_updated', 'Unknown')
            project_type = session_data.get('project_type', 'generic')
            print(f"  • {app_name} ({project_type}) - Last used: {last_updated}")

if __name__ == "__main__":
    launcher = SmartLauncher()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "launch" and len(sys.argv) > 2:
            app_name = sys.argv[2]
            launcher.launch_app(app_name)
        elif command == "list":
            launcher.list_available_apps()
        else:
            print("Usage: smart-launcher.py launch <app_name>")
            print("       smart-launcher.py list")
    else:
        launcher.list_available_apps()