"""
Database connector factory for creating appropriate database connectors.
"""

from typing import Dict, Any, Type
from .base import DatabaseConnector
from .mysql import MySQLConnector
from .postgresql import PostgreSQLConnector
from .mongodb import MongoDBConnector
from .sqlite import SQLiteConnector


class DatabaseConnectorFactory:
    """
    Factory class for creating database connectors based on database type.
    """
    
    _connectors: Dict[str, Type[DatabaseConnector]] = {
        'mysql': MySQLConnector,
        'postgresql': PostgreSQLConnector,
        'postgres': PostgreSQLConnector,  # Alias
        'mongodb': MongoDBConnector,
        'mongo': MongoDBConnector,  # Alias
        'sqlite': SQLiteConnector,
        'sqlite3': SQLiteConnector  # Alias
    }
    
    @classmethod
    def create_connector(cls, db_type: str, config: Dict[str, Any]) -> DatabaseConnector:
        """
        Create a database connector for the specified database type.
        
        Args:
            db_type: Type of database (mysql, postgresql, mongodb, sqlite)
            config: Database configuration dictionary
        
        Returns:
            Database connector instance
        
        Raises:
            ValueError: If database type is not supported
        """
        db_type_lower = db_type.lower()
        
        if db_type_lower not in cls._connectors:
            supported_types = ', '.join(cls._connectors.keys())
            raise ValueError(f"Unsupported database type: {db_type}. Supported types: {supported_types}")
        
        connector_class = cls._connectors[db_type_lower]
        return connector_class(config)
    
    @classmethod
    def get_supported_types(cls) -> list:
        """
        Get list of supported database types.
        
        Returns:
            List of supported database type strings
        """
        return list(cls._connectors.keys())
    
    @classmethod
    def register_connector(cls, db_type: str, connector_class: Type[DatabaseConnector]):
        """
        Register a new database connector type.
        
        Args:
            db_type: Database type string
            connector_class: Database connector class
        """
        cls._connectors[db_type.lower()] = connector_class
