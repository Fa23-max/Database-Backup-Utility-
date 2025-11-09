"""
MySQL database connector implementation.
"""

import subprocess
import os
import tempfile
from typing import Dict, Any, Optional, List
from pathlib import Path
import logging

from .base import DatabaseConnector


class MySQLConnector(DatabaseConnector):
    """
    MySQL database connector using mysqldump and mysql commands.
    """
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.host = config.get('host', 'localhost')
        self.port = config.get('port', 3306)
        self.username = config.get('username')
        self.password = config.get('password')
        self.database = config.get('database')
        self.mysql_path = config.get('mysql_path', 'mysql')
        self.mysqldump_path = config.get('mysqldump_path', 'mysqldump')
    
    def connect(self) -> bool:
        """Establish connection to MySQL database."""
        try:
            # Test connection using mysql command
            cmd = [
                self.mysql_path,
                f"--host={self.host}",
                f"--port={self.port}",
                f"--user={self.username}",
                f"--password={self.password}",
                "--execute=SELECT 1;"
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                self.logger.info("MySQL connection established successfully")
                return True
            else:
                self.logger.error(f"MySQL connection failed: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            self.logger.error("MySQL connection timeout")
            return False
        except Exception as e:
            self.logger.error(f"MySQL connection error: {str(e)}")
            return False
    
    def disconnect(self):
        """Close MySQL connection."""
        # No persistent connection to close for command-line tools
        pass
    
    def test_connection(self) -> bool:
        """Test MySQL database connection."""
        return self.connect()
    
    def create_backup(self, backup_path: str, backup_type: str = "full") -> bool:
        """
        Create MySQL database backup using mysqldump.
        
        Args:
            backup_path: Path where backup should be saved
            backup_type: Type of backup (full, incremental, differential)
        """
        try:
            # Ensure backup directory exists
            Path(backup_path).parent.mkdir(parents=True, exist_ok=True)
            
            # Build mysqldump command
            cmd = [
                self.mysqldump_path,
                f"--host={self.host}",
                f"--port={self.port}",
                f"--user={self.username}",
                f"--password={self.password}",
                "--single-transaction",
                "--routines",
                "--triggers",
                "--events"
            ]
            
            # Add backup type specific options
            if backup_type == "full":
                cmd.extend(["--all-databases"] if not self.database else [f"--databases", self.database])
            elif backup_type == "incremental":
                # For incremental backups, we need binary log information
                cmd.extend(["--master-data=2", "--flush-logs"])
                if self.database:
                    cmd.append(f"--databases")
                    cmd.append(self.database)
            elif backup_type == "differential":
                # Differential backup - similar to full but with specific options
                cmd.extend(["--where=1=1"])  # This is a placeholder - real implementation would be more complex
                if self.database:
                    cmd.append(self.database)
            
            # Add output redirection
            cmd.extend([">", backup_path])
            
            # Execute backup command
            self.logger.info(f"Creating MySQL {backup_type} backup to {backup_path}")
            
            # Use shell=True for output redirection
            result = subprocess.run(" ".join(cmd), shell=True, capture_output=True, text=True, timeout=3600)
            
            if result.returncode == 0:
                self.logger.info(f"MySQL backup created successfully: {backup_path}")
                return True
            else:
                self.logger.error(f"MySQL backup failed: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            self.logger.error("MySQL backup timeout")
            return False
        except Exception as e:
            self.logger.error(f"MySQL backup error: {str(e)}")
            return False
    
    def restore_backup(self, backup_path: str, tables: Optional[List[str]] = None) -> bool:
        """
        Restore MySQL database from backup.
        
        Args:
            backup_path: Path to backup file
            tables: Optional list of specific tables to restore
        """
        try:
            if not Path(backup_path).exists():
                self.logger.error(f"Backup file not found: {backup_path}")
                return False
            
            # Build mysql restore command
            cmd = [
                self.mysql_path,
                f"--host={self.host}",
                f"--port={self.port}",
                f"--user={self.username}",
                f"--password={self.password}",
                self.database if self.database else ""
            ]
            
            # Execute restore command
            self.logger.info(f"Restoring MySQL database from {backup_path}")
            
            with open(backup_path, 'r') as backup_file:
                result = subprocess.run(cmd, stdin=backup_file, capture_output=True, text=True, timeout=3600)
            
            if result.returncode == 0:
                self.logger.info("MySQL database restored successfully")
                return True
            else:
                self.logger.error(f"MySQL restore failed: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            self.logger.error("MySQL restore timeout")
            return False
        except Exception as e:
            self.logger.error(f"MySQL restore error: {str(e)}")
            return False
    
    def get_database_info(self) -> Dict[str, Any]:
        """Get MySQL database information."""
        try:
            cmd = [
                self.mysql_path,
                f"--host={self.host}",
                f"--port={self.port}",
                f"--user={self.username}",
                f"--password={self.password}",
                "--execute=SELECT VERSION() as version, DATABASE() as current_db, NOW() as current_time;"
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                # Parse the output to extract information
                lines = result.stdout.strip().split('\n')
                if len(lines) >= 2:
                    data_line = lines[1].split('\t')
                    return {
                        'version': data_line[0] if len(data_line) > 0 else 'Unknown',
                        'current_database': data_line[1] if len(data_line) > 1 else 'Unknown',
                        'current_time': data_line[2] if len(data_line) > 2 else 'Unknown',
                        'host': self.host,
                        'port': self.port
                    }
            
            return {'error': 'Failed to get database information'}
            
        except Exception as e:
            self.logger.error(f"Error getting MySQL database info: {str(e)}")
            return {'error': str(e)}
