"""
MongoDB database connector implementation.
"""

import subprocess
import os
from typing import Dict, Any, Optional, List
from pathlib import Path
import logging

from .base import DatabaseConnector


class MongoDBConnector(DatabaseConnector):
    """
    MongoDB database connector using mongodump and mongorestore commands.
    """
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.host = config.get('host', 'localhost')
        self.port = config.get('port', 27017)
        self.username = config.get('username')
        self.password = config.get('password')
        self.database = config.get('database')
        self.mongodump_path = config.get('mongodump_path', 'mongodump')
        self.mongorestore_path = config.get('mongorestore_path', 'mongorestore')
        self.mongo_path = config.get('mongo_path', 'mongo')
    
    def connect(self) -> bool:
        """Establish connection to MongoDB database."""
        try:
            # Build connection string
            if self.username and self.password:
                connection_string = f"mongodb://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}"
            else:
                connection_string = f"mongodb://{self.host}:{self.port}/{self.database}"
            
            # Test connection using mongo command
            cmd = [
                self.mongo_path,
                connection_string,
                "--eval", "db.runCommand('ping')"
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                self.logger.info("MongoDB connection established successfully")
                return True
            else:
                self.logger.error(f"MongoDB connection failed: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            self.logger.error("MongoDB connection timeout")
            return False
        except Exception as e:
            self.logger.error(f"MongoDB connection error: {str(e)}")
            return False
    
    def disconnect(self):
        """Close MongoDB connection."""
        # No persistent connection to close for command-line tools
        pass
    
    def test_connection(self) -> bool:
        """Test MongoDB database connection."""
        return self.connect()
    
    def create_backup(self, backup_path: str, backup_type: str = "full") -> bool:
        """
        Create MongoDB database backup using mongodump.
        
        Args:
            backup_path: Path where backup should be saved
            backup_type: Type of backup (full, incremental, differential)
        """
        try:
            # Ensure backup directory exists
            Path(backup_path).parent.mkdir(parents=True, exist_ok=True)
            
            # Build mongodump command
            cmd = [
                self.mongodump_path,
                f"--host={self.host}:{self.port}",
                f"--db={self.database}",
                f"--out={backup_path}"
            ]
            
            # Add authentication if provided
            if self.username and self.password:
                cmd.extend([f"--username={self.username}", f"--password={self.password}"])
            
            # Add backup type specific options
            if backup_type == "full":
                # Full backup - default behavior
                pass
            elif backup_type == "incremental":
                # For incremental backups, we would need oplog information
                # This is a simplified implementation
                cmd.append("--oplog")
            elif backup_type == "differential":
                # Differential backup - similar to full but with specific options
                pass
            
            # Execute backup command
            self.logger.info(f"Creating MongoDB {backup_type} backup to {backup_path}")
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=3600)
            
            if result.returncode == 0:
                self.logger.info(f"MongoDB backup created successfully: {backup_path}")
                return True
            else:
                self.logger.error(f"MongoDB backup failed: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            self.logger.error("MongoDB backup timeout")
            return False
        except Exception as e:
            self.logger.error(f"MongoDB backup error: {str(e)}")
            return False
    
    def restore_backup(self, backup_path: str, tables: Optional[List[str]] = None) -> bool:
        """
        Restore MongoDB database from backup.
        
        Args:
            backup_path: Path to backup file
            tables: Optional list of specific collections to restore
        """
        try:
            if not Path(backup_path).exists():
                self.logger.error(f"Backup file not found: {backup_path}")
                return False
            
            # Build mongorestore command
            cmd = [
                self.mongorestore_path,
                f"--host={self.host}:{self.port}",
                f"--db={self.database}",
                backup_path
            ]
            
            # Add authentication if provided
            if self.username and self.password:
                cmd.extend([f"--username={self.username}", f"--password={self.password}"])
            
            # Add collection-specific restore if specified
            if tables:
                for collection in tables:
                    cmd.extend(["--collection", collection])
            
            # Execute restore command
            self.logger.info(f"Restoring MongoDB database from {backup_path}")
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=3600)
            
            if result.returncode == 0:
                self.logger.info("MongoDB database restored successfully")
                return True
            else:
                self.logger.error(f"MongoDB restore failed: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            self.logger.error("MongoDB restore timeout")
            return False
        except Exception as e:
            self.logger.error(f"MongoDB restore error: {str(e)}")
            return False
    
    def get_database_info(self) -> Dict[str, Any]:
        """Get MongoDB database information."""
        try:
            # Build connection string
            if self.username and self.password:
                connection_string = f"mongodb://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}"
            else:
                connection_string = f"mongodb://{self.host}:{self.port}/{self.database}"
            
            cmd = [
                self.mongo_path,
                connection_string,
                "--eval", "db.runCommand('buildInfo')"
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                # Parse the output to extract information
                output = result.stdout.strip()
                return {
                    'version': 'MongoDB',  # Would need to parse buildInfo output
                    'current_database': self.database,
                    'host': self.host,
                    'port': self.port,
                    'connection_string': connection_string
                }
            
            return {'error': 'Failed to get database information'}
            
        except Exception as e:
            self.logger.error(f"Error getting MongoDB database info: {str(e)}")
            return {'error': str(e)}
