"""
PostgreSQL database connector implementation.
"""

import subprocess
import os
from typing import Dict, Any, Optional, List
from pathlib import Path
import logging

from .base import DatabaseConnector


class PostgreSQLConnector(DatabaseConnector):
    """
    PostgreSQL database connector using pg_dump and psql commands.
    """
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.host = config.get('host', 'localhost')
        self.port = config.get('port', 5432)
        self.username = config.get('username')
        self.password = config.get('password')
        self.database = config.get('database')
        self.pg_dump_path = config.get('pg_dump_path', 'pg_dump')
        self.psql_path = config.get('psql_path', 'psql')
    
    def connect(self) -> bool:
        """Establish connection to PostgreSQL database."""
        try:
            # Set password environment variable
            env = os.environ.copy()
            env['PGPASSWORD'] = self.password
            
            # Test connection using psql command
            cmd = [
                self.psql_path,
                f"--host={self.host}",
                f"--port={self.port}",
                f"--username={self.username}",
                f"--dbname={self.database}",
                "--command=SELECT 1;"
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, env=env)
            if result.returncode == 0:
                self.logger.info("PostgreSQL connection established successfully")
                return True
            else:
                self.logger.error(f"PostgreSQL connection failed: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            self.logger.error("PostgreSQL connection timeout")
            return False
        except Exception as e:
            self.logger.error(f"PostgreSQL connection error: {str(e)}")
            return False
    
    def disconnect(self):
        """Close PostgreSQL connection."""
        # No persistent connection to close for command-line tools
        pass
    
    def test_connection(self) -> bool:
        """Test PostgreSQL database connection."""
        return self.connect()
    
    def create_backup(self, backup_path: str, backup_type: str = "full") -> bool:
        """
        Create PostgreSQL database backup using pg_dump.
        
        Args:
            backup_path: Path where backup should be saved
            backup_type: Type of backup (full, incremental, differential)
        """
        try:
            # Ensure backup directory exists
            Path(backup_path).parent.mkdir(parents=True, exist_ok=True)
            
            # Set password environment variable
            env = os.environ.copy()
            env['PGPASSWORD'] = self.password
            
            # Build pg_dump command
            cmd = [
                self.pg_dump_path,
                f"--host={self.host}",
                f"--port={self.port}",
                f"--username={self.username}",
                f"--dbname={self.database}",
                "--verbose",
                "--no-password"
            ]
            
            # Add backup type specific options
            if backup_type == "full":
                cmd.extend(["--format=custom", "--compress=9"])
            elif backup_type == "incremental":
                # For incremental backups, we need WAL files
                cmd.extend(["--format=custom", "--compress=9"])
            elif backup_type == "differential":
                # Differential backup
                cmd.extend(["--format=custom", "--compress=9"])
            
            # Add output file
            cmd.extend(["--file", backup_path])
            
            # Execute backup command
            self.logger.info(f"Creating PostgreSQL {backup_type} backup to {backup_path}")
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=3600, env=env)
            
            if result.returncode == 0:
                self.logger.info(f"PostgreSQL backup created successfully: {backup_path}")
                return True
            else:
                self.logger.error(f"PostgreSQL backup failed: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            self.logger.error("PostgreSQL backup timeout")
            return False
        except Exception as e:
            self.logger.error(f"PostgreSQL backup error: {str(e)}")
            return False
    
    def restore_backup(self, backup_path: str, tables: Optional[List[str]] = None) -> bool:
        """
        Restore PostgreSQL database from backup.
        
        Args:
            backup_path: Path to backup file
            tables: Optional list of specific tables to restore
        """
        try:
            if not Path(backup_path).exists():
                self.logger.error(f"Backup file not found: {backup_path}")
                return False
            
            # Set password environment variable
            env = os.environ.copy()
            env['PGPASSWORD'] = self.password
            
            # Build pg_restore command
            cmd = [
                "pg_restore",
                f"--host={self.host}",
                f"--port={self.port}",
                f"--username={self.username}",
                f"--dbname={self.database}",
                "--verbose",
                "--no-password"
            ]
            
            # Add table-specific restore if specified
            if tables:
                for table in tables:
                    cmd.extend(["--table", table])
            
            # Add backup file
            cmd.append(backup_path)
            
            # Execute restore command
            self.logger.info(f"Restoring PostgreSQL database from {backup_path}")
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=3600, env=env)
            
            if result.returncode == 0:
                self.logger.info("PostgreSQL database restored successfully")
                return True
            else:
                self.logger.error(f"PostgreSQL restore failed: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            self.logger.error("PostgreSQL restore timeout")
            return False
        except Exception as e:
            self.logger.error(f"PostgreSQL restore error: {str(e)}")
            return False
    
    def get_database_info(self) -> Dict[str, Any]:
        """Get PostgreSQL database information."""
        try:
            # Set password environment variable
            env = os.environ.copy()
            env['PGPASSWORD'] = self.password
            
            cmd = [
                self.psql_path,
                f"--host={self.host}",
                f"--port={self.port}",
                f"--username={self.username}",
                f"--dbname={self.database}",
                "--command=SELECT version() as version, current_database() as current_db, now() as current_time;"
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, env=env)
            
            if result.returncode == 0:
                # Parse the output to extract information
                lines = result.stdout.strip().split('\n')
                if len(lines) >= 3:  # Header, data, footer
                    data_line = lines[1].split('|')
                    return {
                        'version': data_line[0].strip() if len(data_line) > 0 else 'Unknown',
                        'current_database': data_line[1].strip() if len(data_line) > 1 else 'Unknown',
                        'current_time': data_line[2].strip() if len(data_line) > 2 else 'Unknown',
                        'host': self.host,
                        'port': self.port
                    }
            
            return {'error': 'Failed to get database information'}
            
        except Exception as e:
            self.logger.error(f"Error getting PostgreSQL database info: {str(e)}")
            return {'error': str(e)}
