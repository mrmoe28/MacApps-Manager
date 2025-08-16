#!/usr/bin/env python3
"""
App Session State Tracker
Tracks and restores application session states including:
- Last opened files/projects
- Window positions and sizes
- Git branch and working directory
- Recently accessed files
"""

import json
import os
import subprocess
import datetime
from pathlib import Path
from typing import Dict, Any, Optional

class AppSessionTracker:
    def __init__(self, sessions_dir: str = "/Volumes/ORICO_Storage/MacApps/.app-sessions"):
        self.sessions_dir = Path(sessions_dir)
        self.sessions_dir.mkdir(exist_ok=True)
        self.session_file = self.sessions_dir / "app_sessions.json"
        
    def save_session(self, app_name: str, session_data: Dict[str, Any]) -> None:
        """Save session state for an application"""
        sessions = self.load_all_sessions()
        
        session_data.update({
            'last_updated': datetime.datetime.now().isoformat(),
            'app_name': app_name
        })
        
        sessions[app_name] = session_data
        
        with open(self.session_file, 'w') as f:
            json.dump(sessions, f, indent=2)
            
    def load_session(self, app_name: str) -> Optional[Dict[str, Any]]:
        """Load session state for an application"""
        sessions = self.load_all_sessions()
        return sessions.get(app_name)
        
    def load_all_sessions(self) -> Dict[str, Any]:
        """Load all session data"""
        if not self.session_file.exists():
            return {}
            
        try:
            with open(self.session_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}
            
    def capture_xcode_session(self, project_path: str) -> Dict[str, Any]:
        """Capture Xcode project session state"""
        try:
            # Get current git branch
            git_branch = subprocess.check_output(
                ['git', 'rev-parse', '--abbrev-ref', 'HEAD'],
                cwd=project_path,
                stderr=subprocess.DEVNULL
            ).decode().strip()
        except subprocess.CalledProcessError:
            git_branch = None
            
        # Get recently opened files (Xcode user data)
        xcuserdata_path = Path(project_path) / "*.xcodeproj/project.xcworkspace/xcuserdata"
        
        return {
            'project_path': project_path,
            'git_branch': git_branch,
            'last_opened': datetime.datetime.now().isoformat(),
            'project_type': 'xcode'
        }
        
    def capture_vscode_session(self, project_path: str) -> Dict[str, Any]:
        """Capture VS Code/Cursor session state"""
        vscode_settings = Path(project_path) / ".vscode"
        workspace_state = {}
        
        if vscode_settings.exists():
            # Read VS Code settings if available
            settings_file = vscode_settings / "settings.json"
            if settings_file.exists():
                try:
                    with open(settings_file, 'r') as f:
                        workspace_state['vscode_settings'] = json.load(f)
                except json.JSONDecodeError:
                    pass
                    
        try:
            git_branch = subprocess.check_output(
                ['git', 'rev-parse', '--abbrev-ref', 'HEAD'],
                cwd=project_path,
                stderr=subprocess.DEVNULL
            ).decode().strip()
        except subprocess.CalledProcessError:
            git_branch = None
            
        return {
            'project_path': project_path,
            'git_branch': git_branch,
            'workspace_state': workspace_state,
            'last_opened': datetime.datetime.now().isoformat(),
            'project_type': 'vscode'
        }
        
    def capture_generic_session(self, app_path: str, app_type: str = 'generic') -> Dict[str, Any]:
        """Capture generic application session state"""
        return {
            'app_path': app_path,
            'last_opened': datetime.datetime.now().isoformat(),
            'project_type': app_type
        }
        
    def auto_detect_and_save(self, app_path: str, app_name: str) -> None:
        """Auto-detect application type and save session"""
        app_path = Path(app_path)
        
        if any(app_path.glob("*.xcodeproj")):
            session_data = self.capture_xcode_session(str(app_path))
        elif (app_path / "package.json").exists() or (app_path / ".vscode").exists():
            session_data = self.capture_vscode_session(str(app_path))
        else:
            session_data = self.capture_generic_session(str(app_path))
            
        self.save_session(app_name, session_data)
        
if __name__ == "__main__":
    tracker = AppSessionTracker()
    
    # Example usage
    import sys
    if len(sys.argv) > 2:
        command = sys.argv[1]
        if command == "save":
            app_path = sys.argv[2]
            app_name = sys.argv[3] if len(sys.argv) > 3 else Path(app_path).name
            tracker.auto_detect_and_save(app_path, app_name)
            print(f"Session saved for {app_name}")
        elif command == "load":
            app_name = sys.argv[2]
            session = tracker.load_session(app_name)
            if session:
                print(json.dumps(session, indent=2))
            else:
                print(f"No session found for {app_name}")
    else:
        print("Usage: session-tracker.py save <app_path> [app_name]")
        print("       session-tracker.py load <app_name>")