"""
Base database connector class and interfaces.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
import logging


class DatabaseConnector(ABC):
    """
    Abstract base class for database connectors.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize database connector.
        
        Args:
            config: Database configuration dictionary
        """
        self.config = config
        self.logger = logging.getLogger(f"{self.__class__.__module__}.{self.__class__.__name__}")
        self.connection = None
    
    @abstractmethod
    def connect(self) -> bool:
        """
        Establish connection to the database.
        
        Returns:
            True if connection successful, False otherwise
        """
        pass
    
    @abstractmethod
    def disconnect(self):
        """Close database connection."""
        pass
    
    @abstractmethod
    def test_connection(self) -> bool:
        """
        Test database connection.
        
        Returns:
            True if connection is working, False otherwise
        """
        pass
    
    @abstractmethod
    def create_backup(self, backup_path: str, backup_type: str = "full") -> bool:
        """
        Create database backup.
        
        Args:
            backup_path: Path where backup should be saved
            backup_type: Type of backup (full, incremental, differential)
        
        Returns:
            True if backup successful, False otherwise
        """
        pass
    
    @abstractmethod
    def restore_backup(self, backup_path: str, tables: Optional[List[str]] = None) -> bool:
        """
        Restore database from backup.
        
        Args:
            backup_path: Path to backup file
            tables: Optional list of specific tables to restore
        
        Returns:
            True if restore successful, False otherwise
        """
        pass
    
    @abstractmethod
    def get_database_info(self) -> Dict[str, Any]:
        """
        Get database information.
        
        Returns:
            Dictionary containing database information
        """
        pass
    
    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()
