"""
Slack notification provider for backup status updates.
"""

import requests
import json
from typing import Dict, Any, Optional
import logging
from datetime import datetime


class SlackNotifier:
    """
    Slack notification provider for backup operations.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Slack notifier.
        
        Args:
            config: Slack configuration dictionary
        """
        self.webhook_url = config.get('webhook_url')
        self.channel = config.get('channel', '#backups')
        self.username = config.get('username', 'Database Backup Bot')
        self.icon_emoji = config.get('icon_emoji', ':floppy_disk:')
        self.logger = logging.getLogger(f"{self.__class__.__module__}.{self.__class__.__name__}")
        
        if not self.webhook_url:
            raise ValueError("Slack webhook URL is required")
    
    def send_notification(self, message: str, status: str = "info", 
                         database: str = "", duration: float = None) -> bool:
        """
        Send notification to Slack.
        
        Args:
            message: Notification message
            status: Status type (success, error, warning, info)
            database: Database name
            duration: Operation duration in seconds
        
        Returns:
            True if notification sent successfully, False otherwise
        """
        try:
            # Determine color based on status
            color_map = {
                'success': 'good',
                'error': 'danger',
                'warning': 'warning',
                'info': '#36a64f'
            }
            color = color_map.get(status, '#36a64f')
            
            # Build attachment
            attachment = {
                'color': color,
                'title': f"Database Backup - {database}" if database else "Database Backup",
                'text': message,
                'footer': 'Database Backup Utility',
                'ts': int(datetime.now().timestamp())
            }
            
            # Add duration field if provided
            if duration is not None:
                attachment['fields'] = [
                    {
                        'title': 'Duration',
                        'value': f"{duration:.2f} seconds",
                        'short': True
                    }
                ]
            
            # Build payload
            payload = {
                'channel': self.channel,
                'username': self.username,
                'icon_emoji': self.icon_emoji,
                'attachments': [attachment]
            }
            
            # Send request
            response = requests.post(
                self.webhook_url,
                data=json.dumps(payload),
                headers={'Content-Type': 'application/json'},
                timeout=30
            )
            
            if response.status_code == 200:
                self.logger.info("Slack notification sent successfully")
                return True
            else:
                self.logger.error(f"Failed to send Slack notification: {response.status_code} - {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error sending Slack notification: {str(e)}")
            return False
        except Exception as e:
            self.logger.error(f"Unexpected error sending Slack notification: {str(e)}")
            return False
    
    def send_backup_started(self, database: str, backup_type: str) -> bool:
        """Send notification when backup starts."""
        message = f"Backup started for database '{database}' (type: {backup_type})"
        return self.send_notification(message, "info", database)
    
    def send_backup_completed(self, database: str, backup_path: str, 
                            duration: float, file_size: int = None) -> bool:
        """Send notification when backup completes successfully."""
        message = f"Backup completed successfully for database '{database}'"
        if backup_path:
            message += f"\nBackup file: {backup_path}"
        if file_size:
            message += f"\nFile size: {file_size / (1024*1024):.2f} MB"
        
        return self.send_notification(message, "success", database, duration)
    
    def send_backup_failed(self, database: str, error_message: str, duration: float = None) -> bool:
        """Send notification when backup fails."""
        message = f"Backup failed for database '{database}'"
        if error_message:
            message += f"\nError: {error_message}"
        
        return self.send_notification(message, "error", database, duration)
    
    def send_restore_started(self, database: str, backup_file: str) -> bool:
        """Send notification when restore starts."""
        message = f"Restore started for database '{database}' from backup: {backup_file}"
        return self.send_notification(message, "info", database)
    
    def send_restore_completed(self, database: str, duration: float) -> bool:
        """Send notification when restore completes successfully."""
        message = f"Restore completed successfully for database '{database}'"
        return self.send_notification(message, "success", database, duration)
    
    def send_restore_failed(self, database: str, error_message: str, duration: float = None) -> bool:
        """Send notification when restore fails."""
        message = f"Restore failed for database '{database}'"
        if error_message:
            message += f"\nError: {error_message}"
        
        return self.send_notification(message, "error", database, duration)
