#!/usr/bin/env python3
"""
Automated Backup & Sync System
Handles automatic session saving, conflict resolution, and cloud backup integration
"""

import os
import json
import shutil
import hashlib
import datetime
from pathlib import Path
from typing import Dict, List, Optional
import subprocess

class AutoBackup:
    def __init__(self):
        self.sessions_dir = "/Volumes/ORICO_Storage/MacApps/.app-sessions"
        self.backup_dir = f"{self.sessions_dir}/backups"
        self.cloud_backup_dir = f"{os.path.expanduser('~')}/Library/CloudStorage"
        self.max_backups = 10
        
        # Ensure backup directory exists
        Path(self.backup_dir).mkdir(parents=True, exist_ok=True)
        
    def calculate_file_hash(self, filepath: str) -> str:
        """Calculate MD5 hash of file for change detection"""
        hash_md5 = hashlib.md5()
        try:
            with open(filepath, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except (FileNotFoundError, PermissionError):
            return ""
            
    def get_session_files(self) -> List[str]:
        """Get list of all session-related files"""
        session_files = []
        sessions_path = Path(self.sessions_dir)
        
        if sessions_path.exists():
            for file_path in sessions_path.rglob("*"):
                if file_path.is_file() and not file_path.name.startswith('.'):
                    session_files.append(str(file_path))
                    
        return session_files
        
    def create_session_snapshot(self) -> str:
        """Create a timestamped snapshot of all session data"""
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        snapshot_dir = f"{self.backup_dir}/snapshot_{timestamp}"
        
        Path(snapshot_dir).mkdir(parents=True, exist_ok=True)
        
        # Copy session files
        session_files = self.get_session_files()
        copied_files = []
        
        for file_path in session_files:
            try:
                relative_path = os.path.relpath(file_path, self.sessions_dir)
                target_path = os.path.join(snapshot_dir, relative_path)
                
                # Create target directory if needed
                Path(os.path.dirname(target_path)).mkdir(parents=True, exist_ok=True)
                
                shutil.copy2(file_path, target_path)
                copied_files.append(relative_path)
                
            except (FileNotFoundError, PermissionError) as e:
                print(f"Warning: Could not backup {file_path}: {e}")
                
        # Create manifest
        manifest = {
            "timestamp": timestamp,
            "files": copied_files,
            "total_files": len(copied_files),
            "snapshot_dir": snapshot_dir
        }
        
        with open(f"{snapshot_dir}/manifest.json", 'w') as f:
            json.dump(manifest, f, indent=2)
            
        return snapshot_dir
        
    def cleanup_old_backups(self) -> int:
        """Remove old backup snapshots, keeping only the most recent ones"""
        backup_path = Path(self.backup_dir)
        if not backup_path.exists():
            return 0
            
        # Get all snapshot directories
        snapshots = [d for d in backup_path.iterdir() 
                    if d.is_dir() and d.name.startswith('snapshot_')]
        
        # Sort by creation time (newest first)
        snapshots.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        
        # Remove old snapshots
        removed_count = 0
        for snapshot in snapshots[self.max_backups:]:
            try:
                shutil.rmtree(snapshot)
                removed_count += 1
            except PermissionError:
                print(f"Warning: Could not remove old backup {snapshot}")
                
        return removed_count
        
    def detect_session_changes(self) -> Dict[str, Dict]:
        """Detect changes in session files since last backup"""
        last_hashes_file = f"{self.backup_dir}/last_hashes.json"
        current_hashes = {}
        changes = {"added": [], "modified": [], "deleted": []}
        
        # Calculate current hashes
        for file_path in self.get_session_files():
            relative_path = os.path.relpath(file_path, self.sessions_dir)
            current_hashes[relative_path] = self.calculate_file_hash(file_path)
            
        # Load previous hashes
        last_hashes = {}
        if Path(last_hashes_file).exists():
            try:
                with open(last_hashes_file, 'r') as f:
                    last_hashes = json.load(f)
            except json.JSONDecodeError:
                pass
                
        # Compare hashes
        for file_path, current_hash in current_hashes.items():
            if file_path not in last_hashes:
                changes["added"].append(file_path)
            elif last_hashes[file_path] != current_hash:
                changes["modified"].append(file_path)
                
        # Check for deleted files
        for file_path in last_hashes:
            if file_path not in current_hashes:
                changes["deleted"].append(file_path)
                
        # Save current hashes
        with open(last_hashes_file, 'w') as f:
            json.dump(current_hashes, f, indent=2)
            
        return changes
        
    def sync_to_cloud(self) -> bool:
        """Sync session data to cloud storage if available"""
        # Check for common cloud storage services
        cloud_services = [
            "iCloud Drive",
            "Dropbox", 
            "Google Drive",
            "OneDrive"
        ]
        
        cloud_path = None
        for service in cloud_services:
            potential_path = f"{self.cloud_backup_dir}/{service}"
            if Path(potential_path).exists():
                cloud_path = f"{potential_path}/AppSessions"
                break
                
        if not cloud_path:
            return False
            
        try:
            # Create cloud backup directory
            Path(cloud_path).mkdir(parents=True, exist_ok=True)
            
            # Sync critical session files
            critical_files = [
                "app_sessions.json",
                "drive-config.json"
            ]
            
            for filename in critical_files:
                source_file = f"{self.sessions_dir}/{filename}"
                target_file = f"{cloud_path}/{filename}"
                
                if Path(source_file).exists():
                    shutil.copy2(source_file, target_file)
                    
            return True
            
        except (PermissionError, OSError):
            return False
            
    def auto_backup_session(self, app_name: str, app_path: str) -> None:
        """Automatically backup session for a specific app"""
        from session_tracker import AppSessionTracker
        
        tracker = AppSessionTracker()
        tracker.auto_detect_and_save(app_path, app_name)
        
        # Create snapshot if significant changes detected
        changes = self.detect_session_changes()
        if changes["added"] or changes["modified"]:
            snapshot_dir = self.create_session_snapshot()
            print(f"Session snapshot created: {snapshot_dir}")
            
            # Cleanup old backups
            removed = self.cleanup_old_backups()
            if removed > 0:
                print(f"Cleaned up {removed} old backups")
                
            # Sync to cloud
            if self.sync_to_cloud():
                print("Session data synced to cloud storage")
                
    def restore_from_backup(self, snapshot_name: str = None) -> bool:
        """Restore session data from a backup snapshot"""
        backup_path = Path(self.backup_dir)
        
        if snapshot_name:
            snapshot_dir = backup_path / f"snapshot_{snapshot_name}"
        else:
            # Get most recent snapshot
            snapshots = [d for d in backup_path.iterdir() 
                        if d.is_dir() and d.name.startswith('snapshot_')]
            if not snapshots:
                print("No backup snapshots found")
                return False
                
            snapshot_dir = max(snapshots, key=lambda x: x.stat().st_mtime)
            
        if not snapshot_dir.exists():
            print(f"Snapshot not found: {snapshot_dir}")
            return False
            
        try:
            # Read manifest
            manifest_file = snapshot_dir / "manifest.json"
            if manifest_file.exists():
                with open(manifest_file, 'r') as f:
                    manifest = json.load(f)
                    
                print(f"Restoring from snapshot: {manifest['timestamp']}")
                print(f"Files to restore: {manifest['total_files']}")
                
            # Restore files
            for file_path in snapshot_dir.rglob("*"):
                if file_path.is_file() and file_path.name != "manifest.json":
                    relative_path = os.path.relpath(file_path, snapshot_dir)
                    target_path = os.path.join(self.sessions_dir, relative_path)
                    
                    # Create target directory
                    Path(os.path.dirname(target_path)).mkdir(parents=True, exist_ok=True)
                    
                    shutil.copy2(file_path, target_path)
                    
            print("Session data restored successfully")
            return True
            
        except Exception as e:
            print(f"Error restoring backup: {e}")
            return False
            
    def get_backup_status(self) -> Dict:
        """Get current backup status and statistics"""
        backup_path = Path(self.backup_dir)
        
        if not backup_path.exists():
            return {"status": "no_backups", "snapshots": 0}
            
        snapshots = [d for d in backup_path.iterdir() 
                    if d.is_dir() and d.name.startswith('snapshot_')]
        
        if not snapshots:
            return {"status": "no_backups", "snapshots": 0}
            
        # Get latest snapshot info
        latest_snapshot = max(snapshots, key=lambda x: x.stat().st_mtime)
        manifest_file = latest_snapshot / "manifest.json"
        
        latest_info = {}
        if manifest_file.exists():
            try:
                with open(manifest_file, 'r') as f:
                    latest_info = json.load(f)
            except json.JSONDecodeError:
                pass
                
        # Check cloud sync status
        cloud_synced = self.sync_to_cloud()
        
        return {
            "status": "active",
            "snapshots": len(snapshots),
            "latest_backup": latest_info.get("timestamp", "unknown"),
            "latest_files": latest_info.get("total_files", 0),
            "cloud_synced": cloud_synced,
            "backup_directory": str(backup_path)
        }

def main():
    import sys
    
    backup = AutoBackup()
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "snapshot":
            snapshot_dir = backup.create_session_snapshot()
            print(f"Snapshot created: {snapshot_dir}")
            
        elif command == "restore":
            snapshot_name = sys.argv[2] if len(sys.argv) > 2 else None
            success = backup.restore_from_backup(snapshot_name)
            if not success:
                print("Restore failed")
                
        elif command == "status":
            status = backup.get_backup_status()
            print("=== Backup Status ===")
            print(f"Status: {status['status']}")
            print(f"Snapshots: {status['snapshots']}")
            print(f"Latest Backup: {status.get('latest_backup', 'None')}")
            print(f"Files in Latest: {status.get('latest_files', 0)}")
            print(f"Cloud Synced: {status.get('cloud_synced', False)}")
            
        elif command == "cleanup":
            removed = backup.cleanup_old_backups()
            print(f"Removed {removed} old backups")
            
        elif command == "sync":
            if backup.sync_to_cloud():
                print("Successfully synced to cloud storage")
            else:
                print("Cloud sync failed or no cloud storage found")
                
        elif command == "auto" and len(sys.argv) > 3:
            app_name = sys.argv[2]
            app_path = sys.argv[3]
            backup.auto_backup_session(app_name, app_path)
            
        else:
            print("Unknown command")
            print("Available commands: snapshot, restore [name], status, cleanup, sync, auto <app_name> <app_path>")
    else:
        # Default: show status
        status = backup.get_backup_status()
        print(f"Backup Status: {status['status']}")
        print(f"Total Snapshots: {status['snapshots']}")

if __name__ == "__main__":
    main()