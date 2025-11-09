"""
Logging utilities for the database backup tool.
"""

import logging
import os
from datetime import datetime
from pathlib import Path


def setup_logger(name: str = "db_backup", level: str = None) -> logging.Logger:
    """
    Set up and configure the logger for the database backup utility.
    
    Args:
        name: Logger name
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    # Avoid adding multiple handlers if logger already exists
    if logger.handlers:
        return logger
    
    # Set logging level
    log_level = level or os.getenv('LOG_LEVEL', 'INFO').upper()
    logger.setLevel(getattr(logging, log_level, logging.INFO))
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler
    log_file = os.getenv('LOG_FILE', 'backup.log')
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    file_handler = logging.FileHandler(log_path)
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    return logger


def log_backup_operation(logger: logging.Logger, operation: str, database: str, 
                        status: str, duration: float = None, error: str = None):
    """
    Log backup operation details.
    
    Args:
        logger: Logger instance
        operation: Type of operation (backup, restore, test)
        database: Database name
        status: Operation status (success, failed, in_progress)
        duration: Operation duration in seconds
        error: Error message if operation failed
    """
    log_data = {
        'operation': operation,
        'database': database,
        'status': status,
        'timestamp': datetime.now().isoformat()
    }
    
    if duration is not None:
        log_data['duration_seconds'] = duration
    
    if error:
        log_data['error'] = error
        logger.error(f"Backup operation failed: {log_data}")
    else:
        logger.info(f"Backup operation completed: {log_data}")
