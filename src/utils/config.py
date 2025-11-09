"""
Configuration utilities for the database backup tool.
"""

import yaml
import os
from pathlib import Path
from typing import Dict, Any, Optional
from dotenv import load_dotenv


def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Load configuration from YAML file and environment variables.
    
    Args:
        config_path: Path to configuration file
    
    Returns:
        Configuration dictionary
    """
    # Load environment variables
    load_dotenv()
    
    config = {}
    
    # Load from YAML file if provided
    if config_path and Path(config_path).exists():
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f) or {}
    
    # Override with environment variables
    env_config = {
        'databases': _load_database_configs(),
        'storage': _load_storage_config(),
        'notifications': _load_notification_config(),
        'logging': _load_logging_config()
    }
    
    # Merge configurations
    for key, value in env_config.items():
        if value:
            config[key] = value
    
    return config


def _load_database_configs() -> list:
    """Load database configurations from environment variables."""
    databases = []
    
    # Check for single database configuration
    if os.getenv('DB_HOST'):
        db_config = {
            'name': os.getenv('DB_NAME', 'default'),
            'type': os.getenv('DB_TYPE', 'mysql'),
            'host': os.getenv('DB_HOST'),
            'port': int(os.getenv('DB_PORT', '3306')),
            'username': os.getenv('DB_USERNAME'),
            'password': os.getenv('DB_PASSWORD'),
            'database': os.getenv('DB_NAME')
        }
        databases.append(db_config)
    
    return databases


def _load_storage_config() -> Dict[str, Any]:
    """Load storage configuration from environment variables."""
    storage = {}
    
    # Local storage
    if os.getenv('LOCAL_BACKUP_PATH'):
        storage['local'] = os.getenv('LOCAL_BACKUP_PATH')
    
    # Cloud storage
    cloud_config = {}
    
    # AWS S3
    if os.getenv('AWS_ACCESS_KEY_ID'):
        cloud_config['aws_s3'] = {
            'access_key_id': os.getenv('AWS_ACCESS_KEY_ID'),
            'secret_access_key': os.getenv('AWS_SECRET_ACCESS_KEY'),
            'bucket': os.getenv('AWS_S3_BUCKET'),
            'region': os.getenv('AWS_REGION', 'us-east-1')
        }
    
    # Google Cloud Storage
    if os.getenv('GOOGLE_CLOUD_PROJECT_ID'):
        cloud_config['gcs'] = {
            'project_id': os.getenv('GOOGLE_CLOUD_PROJECT_ID'),
            'bucket': os.getenv('GOOGLE_CLOUD_BUCKET'),
            'credentials_path': os.getenv('GOOGLE_CLOUD_CREDENTIALS_PATH')
        }
    
    # Azure Blob Storage
    if os.getenv('AZURE_STORAGE_ACCOUNT_NAME'):
        cloud_config['azure'] = {
            'account_name': os.getenv('AZURE_STORAGE_ACCOUNT_NAME'),
            'account_key': os.getenv('AZURE_STORAGE_ACCOUNT_KEY'),
            'container': os.getenv('AZURE_STORAGE_CONTAINER')
        }
    
    if cloud_config:
        storage['cloud'] = cloud_config
    
    return storage


def _load_notification_config() -> Dict[str, Any]:
    """Load notification configuration from environment variables."""
    notifications = {}
    
    # Slack configuration
    if os.getenv('SLACK_WEBHOOK_URL'):
        notifications['slack'] = {
            'webhook_url': os.getenv('SLACK_WEBHOOK_URL'),
            'channel': os.getenv('SLACK_CHANNEL', '#backups')
        }
    
    return notifications


def _load_logging_config() -> Dict[str, Any]:
    """Load logging configuration from environment variables."""
    return {
        'level': os.getenv('LOG_LEVEL', 'INFO'),
        'file': os.getenv('LOG_FILE', 'backup.log')
    }
