"""
SQLite database connector implementation.
"""

import shutil
import sqlite3
from typing import Dict, Any, Optional, List
from pathlib import Path
import logging

from .base import DatabaseConnector


class SQLiteConnector(DatabaseConnector):
    """
    SQLite database connector using direct file operations and sqlite3 module.
    """
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.database_path = config.get('database_path') or config.get('database')
        if not self.database_path:
            raise ValueError("SQLite database path is required")
    
    def connect(self) -> bool:
        """Establish connection to SQLite database."""
        try:
            if not Path(self.database_path).exists():
                self.logger.error(f"SQLite database file not found: {self.database_path}")
                return False
            
            # Test connection by opening the database
            conn = sqlite3.connect(self.database_path)
            conn.execute("SELECT 1")
            conn.close()
            
            self.logger.info("SQLite connection established successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"SQLite connection error: {str(e)}")
            return False
    
    def disconnect(self):
        """Close SQLite connection."""
        # No persistent connection to close
        pass
    
    def test_connection(self) -> bool:
        """Test SQLite database connection."""
        return self.connect()
    
    def create_backup(self, backup_path: str, backup_type: str = "full") -> bool:
        """
        Create SQLite database backup by copying the database file.
        
        Args:
            backup_path: Path where backup should be saved
            backup_type: Type of backup (full, incremental, differential)
        """
        try:
            if not Path(self.database_path).exists():
                self.logger.error(f"SQLite database file not found: {self.database_path}")
                return False
            
            # Ensure backup directory exists
            Path(backup_path).parent.mkdir(parents=True, exist_ok=True)
            
            # For SQLite, we copy the entire database file
            # This is a simplified implementation - real incremental backups would be more complex
            self.logger.info(f"Creating SQLite {backup_type} backup to {backup_path}")
            
            # Use sqlite3 backup API for proper backup
            source_conn = sqlite3.connect(self.database_path)
            backup_conn = sqlite3.connect(backup_path)
            
            # Use SQLite's backup API
            source_conn.backup(backup_conn)
            
            source_conn.close()
            backup_conn.close()
            
            self.logger.info(f"SQLite backup created successfully: {backup_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"SQLite backup error: {str(e)}")
            return False
    
    def restore_backup(self, backup_path: str, tables: Optional[List[str]] = None) -> bool:
        """
        Restore SQLite database from backup.
        
        Args:
            backup_path: Path to backup file
            tables: Optional list of specific tables to restore
        """
        try:
            if not Path(backup_path).exists():
                self.logger.error(f"Backup file not found: {backup_path}")
                return False
            
            self.logger.info(f"Restoring SQLite database from {backup_path}")
            
            # For full restore, we replace the database file
            if not tables:
                # Create a backup of current database
                current_backup = f"{self.database_path}.backup"
                if Path(self.database_path).exists():
                    shutil.copy2(self.database_path, current_backup)
                
                # Replace with backup
                shutil.copy2(backup_path, self.database_path)
                
                self.logger.info("SQLite database restored successfully")
                return True
            else:
                # For selective restore, we need to restore specific tables
                # This is more complex and would require dumping/restoring specific tables
                self.logger.warning("Selective table restore for SQLite is not fully implemented")
                return False
                
        except Exception as e:
            self.logger.error(f"SQLite restore error: {str(e)}")
            return False
    
    def get_database_info(self) -> Dict[str, Any]:
        """Get SQLite database information."""
        try:
            conn = sqlite3.connect(self.database_path)
            cursor = conn.cursor()
            
            # Get SQLite version
            cursor.execute("SELECT sqlite_version()")
            version = cursor.fetchone()[0]
            
            # Get database file size
            file_size = Path(self.database_path).stat().st_size
            
            # Get table count
            cursor.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table'")
            table_count = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'version': f"SQLite {version}",
                'database_path': self.database_path,
                'file_size_bytes': file_size,
                'table_count': table_count
            }
            
        except Exception as e:
            self.logger.error(f"Error getting SQLite database info: {str(e)}")
            return {'error': str(e)}
