"""
CLI commands for the database backup utility.
"""

import click
import os
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.database.factory import DatabaseConnectorFactory
from src.storage.factory import StorageProviderFactory
from src.compression.compressor import BackupCompressor
from src.notifications.slack import SlackNotifier
from src.utils.logger import setup_logger, log_backup_operation

logger = setup_logger()


@click.command()
@click.option('--db-type', required=True, help='Database type (mysql, postgresql, mongodb, sqlite)')
@click.option('--host', help='Database host')
@click.option('--port', type=int, help='Database port')
@click.option('--username', help='Database username')
@click.option('--password', help='Database password')
@click.option('--database', help='Database name')
@click.option('--database-path', help='SQLite database file path')
@click.option('--backup-type', default='full', type=click.Choice(['full', 'incremental', 'differential']), 
              help='Type of backup to perform')
@click.option('--output', '-o', help='Output path for backup file')
@click.option('--compress', is_flag=True, help='Compress backup file')
@click.option('--compression-type', default='gzip', type=click.Choice(['gzip', 'zip', 'tar', '7z']), 
              help='Compression type')
@click.option('--storage-type', help='Storage type (local, aws_s3, gcs, azure)')
@click.option('--storage-config', help='Storage configuration file path')
@click.option('--slack-webhook', help='Slack webhook URL for notifications')
@click.option('--slack-channel', default='#backups', help='Slack channel for notifications')
@click.pass_context
def backup(ctx, db_type, host, port, username, password, database, database_path, 
           backup_type, output, compress, compression_type, storage_type, 
           storage_config, slack_webhook, slack_channel):
    """Create a database backup."""
    
    start_time = datetime.now()
    
    try:
        # Build database configuration
        db_config = {
            'type': db_type,
            'host': host,
            'port': port,
            'username': username,
            'password': password,
            'database': database
        }
        
        # Add database-specific configurations
        if db_type == 'sqlite' and database_path:
            db_config['database_path'] = database_path
        
        # Create database connector
        logger.info(f"Connecting to {db_type} database...")
        connector = DatabaseConnectorFactory.create_connector(db_type, db_config)
        
        if not connector.test_connection():
            logger.error("Database connection failed")
            sys.exit(1)
        
        # Generate backup filename if not provided
        if not output:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output = f"backup_{database}_{timestamp}.sql"
            if db_type == 'mongodb':
                output = f"backup_{database}_{timestamp}"
            elif db_type == 'sqlite':
                output = f"backup_{database}_{timestamp}.db"
        
        # Create backup
        logger.info(f"Creating {backup_type} backup...")
        if not connector.create_backup(output, backup_type):
            logger.error("Backup creation failed")
            sys.exit(1)
        
        # Compress if requested
        if compress:
            logger.info(f"Compressing backup with {compression_type}...")
            compressor = BackupCompressor()
            compressed_path = compressor.compress_file(output, compression_type)
            if compressed_path:
                # Remove original file
                Path(output).unlink()
                output = str(compressed_path)
                logger.info(f"Backup compressed: {output}")
        
        # Upload to storage if specified
        if storage_type:
            logger.info(f"Uploading to {storage_type} storage...")
            # Load storage configuration
            storage_config_dict = {}
            if storage_config and Path(storage_config).exists():
                import yaml
                with open(storage_config, 'r') as f:
                    storage_config_dict = yaml.safe_load(f)
            
            storage_provider = StorageProviderFactory.create_provider(storage_type, storage_config_dict)
            remote_path = f"backups/{Path(output).name}"
            
            if not storage_provider.upload_file(Path(output), remote_path):
                logger.error("Failed to upload backup to storage")
                sys.exit(1)
            
            logger.info(f"Backup uploaded to {storage_type}: {remote_path}")
        
        # Send notification
        if slack_webhook:
            notifier = SlackNotifier({
                'webhook_url': slack_webhook,
                'channel': slack_channel
            })
            
            duration = (datetime.now() - start_time).total_seconds()
            file_size = Path(output).stat().st_size if Path(output).exists() else 0
            
            notifier.send_backup_completed(database, output, duration, file_size)
        
        # Log operation
        duration = (datetime.now() - start_time).total_seconds()
        log_backup_operation(logger, "backup", database, "success", duration)
        
        logger.info(f"Backup completed successfully: {output}")
        click.echo(f"Backup completed: {output}")
        
    except Exception as e:
        duration = (datetime.now() - start_time).total_seconds()
        log_backup_operation(logger, "backup", database or "unknown", "failed", duration, str(e))
        
        if slack_webhook:
            try:
                notifier = SlackNotifier({
                    'webhook_url': slack_webhook,
                    'channel': slack_channel
                })
                notifier.send_backup_failed(database or "unknown", str(e), duration)
            except:
                pass  # Don't fail if notification fails
        
        logger.error(f"Backup failed: {str(e)}")
        click.echo(f"Error: {str(e)}", err=True)
        sys.exit(1)


@click.command()
@click.option('--backup-file', required=True, help='Path to backup file')
@click.option('--db-type', required=True, help='Database type (mysql, postgresql, mongodb, sqlite)')
@click.option('--host', help='Database host')
@click.option('--port', type=int, help='Database port')
@click.option('--username', help='Database username')
@click.option('--password', help='Database password')
@click.option('--database', help='Database name')
@click.option('--database-path', help='SQLite database file path')
@click.option('--tables', help='Comma-separated list of tables to restore (optional)')
@click.option('--slack-webhook', help='Slack webhook URL for notifications')
@click.option('--slack-channel', default='#backups', help='Slack channel for notifications')
@click.pass_context
def restore(ctx, backup_file, db_type, host, port, username, password, database, 
            database_path, tables, slack_webhook, slack_channel):
    """Restore a database from backup."""
    
    start_time = datetime.now()
    
    try:
        # Build database configuration
        db_config = {
            'type': db_type,
            'host': host,
            'port': port,
            'username': username,
            'password': password,
            'database': database
        }
        
        # Add database-specific configurations
        if db_type == 'sqlite' and database_path:
            db_config['database_path'] = database_path
        
        # Create database connector
        logger.info(f"Connecting to {db_type} database...")
        connector = DatabaseConnectorFactory.create_connector(db_type, db_config)
        
        if not connector.test_connection():
            logger.error("Database connection failed")
            sys.exit(1)
        
        # Parse tables if provided
        table_list = None
        if tables:
            table_list = [t.strip() for t in tables.split(',')]
        
        # Restore backup
        logger.info(f"Restoring database from {backup_file}...")
        if not connector.restore_backup(backup_file, table_list):
            logger.error("Restore failed")
            sys.exit(1)
        
        # Send notification
        if slack_webhook:
            notifier = SlackNotifier({
                'webhook_url': slack_webhook,
                'channel': slack_channel
            })
            
            duration = (datetime.now() - start_time).total_seconds()
            notifier.send_restore_completed(database, duration)
        
        # Log operation
        duration = (datetime.now() - start_time).total_seconds()
        log_backup_operation(logger, "restore", database, "success", duration)
        
        logger.info("Restore completed successfully")
        click.echo("Restore completed successfully")
        
    except Exception as e:
        duration = (datetime.now() - start_time).total_seconds()
        log_backup_operation(logger, "restore", database or "unknown", "failed", duration, str(e))
        
        if slack_webhook:
            try:
                notifier = SlackNotifier({
                    'webhook_url': slack_webhook,
                    'channel': slack_channel
                })
                notifier.send_restore_failed(database or "unknown", str(e), duration)
            except:
                pass  # Don't fail if notification fails
        
        logger.error(f"Restore failed: {str(e)}")
        click.echo(f"Error: {str(e)}", err=True)
        sys.exit(1)


@click.command()
@click.option('--db-type', required=True, help='Database type (mysql, postgresql, mongodb, sqlite)')
@click.option('--host', help='Database host')
@click.option('--port', type=int, help='Database port')
@click.option('--username', help='Database username')
@click.option('--password', help='Database password')
@click.option('--database', help='Database name')
@click.option('--database-path', help='SQLite database file path')
@click.pass_context
def test_connection(ctx, db_type, host, port, username, password, database, database_path):
    """Test database connection."""
    
    try:
        # Build database configuration
        db_config = {
            'type': db_type,
            'host': host,
            'port': port,
            'username': username,
            'password': password,
            'database': database
        }
        
        # Add database-specific configurations
        if db_type == 'sqlite' and database_path:
            db_config['database_path'] = database_path
        
        # Create database connector
        logger.info(f"Testing connection to {db_type} database...")
        connector = DatabaseConnectorFactory.create_connector(db_type, db_config)
        
        if connector.test_connection():
            logger.info("Database connection successful")
            click.echo("✓ Database connection successful")
            
            # Get database info
            info = connector.get_database_info()
            if info and 'error' not in info:
                click.echo(f"Database info: {info}")
        else:
            logger.error("Database connection failed")
            click.echo("✗ Database connection failed", err=True)
            sys.exit(1)
        
    except Exception as e:
        logger.error(f"Connection test failed: {str(e)}")
        click.echo(f"Error: {str(e)}", err=True)
        sys.exit(1)


@click.command()
@click.option('--config', '-c', required=True, help='Configuration file path')
@click.pass_context
def schedule(ctx, config):
    """Schedule automated backups using configuration file."""
    
    try:
        import yaml
        import schedule
        import time
        
        # Load configuration
        with open(config, 'r') as f:
            config_data = yaml.safe_load(f)
        
        if 'databases' not in config_data:
            logger.error("No databases configured")
            sys.exit(1)
        
        logger.info("Starting backup scheduler...")
        
        def run_backup(db_config):
            """Run backup for a database configuration."""
            try:
                logger.info(f"Running scheduled backup for {db_config['name']}")
                
                # Create database connector
                connector = DatabaseConnectorFactory.create_connector(
                    db_config['type'], 
                    db_config
                )
                
                # Generate backup filename
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                backup_filename = f"backup_{db_config['name']}_{timestamp}.sql"
                
                # Create backup
                if connector.create_backup(backup_filename, db_config.get('backup_type', 'full')):
                    logger.info(f"Scheduled backup completed: {backup_filename}")
                else:
                    logger.error(f"Scheduled backup failed: {db_config['name']}")
                    
            except Exception as e:
                logger.error(f"Scheduled backup error for {db_config['name']}: {str(e)}")
        
        # Schedule backups
        for db_config in config_data['databases']:
            if 'schedule' in db_config:
                schedule.every().day.at(db_config['schedule']).do(run_backup, db_config)
                logger.info(f"Scheduled backup for {db_config['name']}: {db_config['schedule']}")
        
        # Run scheduler
        logger.info("Backup scheduler started. Press Ctrl+C to stop.")
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
            
    except KeyboardInterrupt:
        logger.info("Backup scheduler stopped")
        click.echo("Backup scheduler stopped")
    except Exception as e:
        logger.error(f"Scheduler failed: {str(e)}")
        click.echo(f"Error: {str(e)}", err=True)
        sys.exit(1)


@click.command()
@click.option('--storage-type', help='Storage type to list backups from')
@click.option('--storage-config', help='Storage configuration file path')
@click.option('--prefix', default='', help='Path prefix to filter backups')
@click.pass_context
def list_backups(ctx, storage_type, storage_config, prefix):
    """List available backups."""
    
    try:
        if storage_type:
            # Load storage configuration
            storage_config_dict = {}
            if storage_config and Path(storage_config).exists():
                import yaml
                with open(storage_config, 'r') as f:
                    storage_config_dict = yaml.safe_load(f)
            
            storage_provider = StorageProviderFactory.create_provider(storage_type, storage_config_dict)
            files = storage_provider.list_files(prefix)
            
            if files:
                click.echo(f"Found {len(files)} backup files:")
                for file in files:
                    click.echo(f"  {file}")
            else:
                click.echo("No backup files found")
        else:
            # List local backups
            backup_dir = Path('./backups')
            if backup_dir.exists():
                files = list(backup_dir.rglob('*'))
                backup_files = [f for f in files if f.is_file()]
                
                if backup_files:
                    click.echo(f"Found {len(backup_files)} local backup files:")
                    for file in backup_files:
                        click.echo(f"  {file}")
                else:
                    click.echo("No local backup files found")
            else:
                click.echo("No local backup directory found")
        
    except Exception as e:
        logger.error(f"Failed to list backups: {str(e)}")
        click.echo(f"Error: {str(e)}", err=True)
        sys.exit(1)
