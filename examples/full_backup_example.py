#!/usr/bin/env python3
"""
Comprehensive example demonstrating all features of the Database Backup Utility.
"""

import sys
import os
import tempfile
import sqlite3
from pathlib import Path
from datetime import datetime

# Add the parent directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.database.factory import DatabaseConnectorFactory
from src.storage.factory import StorageProviderFactory
from src.compression.compressor import BackupCompressor
from src.notifications.slack import SlackNotifier
from src.utils.logger import setup_logger

logger = setup_logger()


def create_sample_database():
    """Create a sample database for demonstration."""
    db_path = Path("sample_database.db")
    
    # Remove existing database
    if db_path.exists():
        db_path.unlink()
    
    # Create database with sample data
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            username TEXT NOT NULL,
            email TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY,
            user_id INTEGER,
            product TEXT NOT NULL,
            amount DECIMAL(10,2),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Insert sample data
    users_data = [
        ('john_doe', 'john@example.com'),
        ('jane_smith', 'jane@example.com'),
        ('bob_wilson', 'bob@example.com'),
        ('alice_brown', 'alice@example.com')
    ]
    
    cursor.executemany('INSERT INTO users (username, email) VALUES (?, ?)', users_data)
    
    orders_data = [
        (1, 'Laptop', 999.99),
        (1, 'Mouse', 29.99),
        (2, 'Keyboard', 79.99),
        (3, 'Monitor', 299.99),
        (4, 'Headphones', 149.99)
    ]
    
    cursor.executemany('INSERT INTO orders (user_id, product, amount) VALUES (?, ?, ?)', orders_data)
    
    conn.commit()
    conn.close()
    
    logger.info(f"Created sample database: {db_path}")
    return db_path


def demonstrate_database_operations():
    """Demonstrate database backup and restore operations."""
    logger.info("=== Database Operations Demo ===")
    
    # Create sample database
    db_path = create_sample_database()
    
    try:
        # Configure database connector
        db_config = {
            'type': 'sqlite',
            'database_path': str(db_path)
        }
        
        # Create connector
        connector = DatabaseConnectorFactory.create_connector('sqlite', db_config)
        
        # Test connection
        if connector.test_connection():
            logger.info("✓ Database connection successful")
        else:
            logger.error("✗ Database connection failed")
            return False
        
        # Get database info
        info = connector.get_database_info()
        logger.info(f"Database info: {info}")
        
        # Create backup
        backup_path = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        if connector.create_backup(backup_path, "full"):
            logger.info(f"✓ Backup created: {backup_path}")
        else:
            logger.error("✗ Backup creation failed")
            return False
        
        # Test restore
        restore_path = f"restored_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        if connector.restore_backup(backup_path, None):
            logger.info(f"✓ Restore successful: {restore_path}")
        else:
            logger.error("✗ Restore failed")
            return False
        
        # Clean up
        Path(backup_path).unlink()
        Path(restore_path).unlink()
        
        return True
        
    except Exception as e:
        logger.error(f"Database operations demo failed: {str(e)}")
        return False
    finally:
        # Clean up sample database
        if db_path.exists():
            db_path.unlink()


def demonstrate_compression():
    """Demonstrate compression functionality."""
    logger.info("=== Compression Demo ===")
    
    # Create a sample file
    sample_file = Path("sample_data.txt")
    with open(sample_file, 'w') as f:
        f.write("Sample data for compression testing. " * 1000)
    
    try:
        compressor = BackupCompressor()
        
        # Test different compression types
        compression_types = ['gzip', 'zip', 'tar', '7z']
        
        for comp_type in compression_types:
            logger.info(f"Testing {comp_type} compression...")
            
            # Compress file
            compressed_path = compressor.compress_file(sample_file, comp_type)
            if compressed_path and compressed_path.exists():
                logger.info(f"✓ {comp_type} compression successful: {compressed_path}")
                
                # Calculate compression ratio
                original_size = sample_file.stat().st_size
                compressed_size = compressed_path.stat().st_size
                ratio = compressed_size / original_size
                logger.info(f"  Compression ratio: {ratio:.2%}")
                
                # Test decompression
                decompressed_path = compressor.decompress_file(compressed_path)
                if decompressed_path and decompressed_path.exists():
                    logger.info(f"✓ {comp_type} decompression successful")
                    decompressed_path.unlink()
                else:
                    logger.error(f"✗ {comp_type} decompression failed")
                
                # Clean up
                compressed_path.unlink()
            else:
                logger.error(f"✗ {comp_type} compression failed")
        
        return True
        
    except Exception as e:
        logger.error(f"Compression demo failed: {str(e)}")
        return False
    finally:
        # Clean up sample file
        if sample_file.exists():
            sample_file.unlink()


def demonstrate_storage():
    """Demonstrate storage operations."""
    logger.info("=== Storage Demo ===")
    
    # Create a sample file
    sample_file = Path("storage_test.txt")
    with open(sample_file, 'w') as f:
        f.write("Sample data for storage testing")
    
    try:
        # Test local storage
        local_config = {'path': './demo_storage'}
        local_storage = StorageProviderFactory.create_provider('local', local_config)
        
        # Upload file
        if local_storage.upload_file(sample_file, "test/uploaded_file.txt"):
            logger.info("✓ Local storage upload successful")
        else:
            logger.error("✗ Local storage upload failed")
            return False
        
        # Check if file exists
        if local_storage.file_exists("test/uploaded_file.txt"):
            logger.info("✓ File exists in local storage")
        else:
            logger.error("✗ File not found in local storage")
            return False
        
        # List files
        files = local_storage.list_files("test/")
        if "test/uploaded_file.txt" in files:
            logger.info("✓ File listing successful")
        else:
            logger.error("✗ File listing failed")
            return False
        
        # Get file info
        file_info = local_storage.get_file_info("test/uploaded_file.txt")
        if file_info:
            logger.info(f"✓ File info retrieved: {file_info}")
        else:
            logger.error("✗ File info retrieval failed")
            return False
        
        # Download file
        download_path = Path("downloaded_file.txt")
        if local_storage.download_file("test/uploaded_file.txt", download_path):
            logger.info("✓ Local storage download successful")
            download_path.unlink()
        else:
            logger.error("✗ Local storage download failed")
            return False
        
        # Delete file
        if local_storage.delete_file("test/uploaded_file.txt"):
            logger.info("✓ Local storage delete successful")
        else:
            logger.error("✗ Local storage delete failed")
            return False
        
        # Clean up storage directory
        import shutil
        if Path('./demo_storage').exists():
            shutil.rmtree('./demo_storage')
        
        return True
        
    except Exception as e:
        logger.error(f"Storage demo failed: {str(e)}")
        return False
    finally:
        # Clean up sample file
        if sample_file.exists():
            sample_file.unlink()


def demonstrate_notifications():
    """Demonstrate notification functionality."""
    logger.info("=== Notifications Demo ===")
    
    # Check if Slack webhook is configured
    slack_webhook = os.getenv('SLACK_WEBHOOK_URL')
    if not slack_webhook:
        logger.info("Slack webhook not configured, skipping notification demo")
        return True
    
    try:
        # Create Slack notifier
        slack_config = {
            'webhook_url': slack_webhook,
            'channel': os.getenv('SLACK_CHANNEL', '#backups')
        }
        
        notifier = SlackNotifier(slack_config)
        
        # Send test notifications
        if notifier.send_notification("Database backup utility demo completed successfully!", "success", "demo_db", 30.5):
            logger.info("✓ Slack notification sent successfully")
        else:
            logger.error("✗ Slack notification failed")
            return False
        
        return True
        
    except Exception as e:
        logger.error(f"Notification demo failed: {str(e)}")
        return False


def demonstrate_full_workflow():
    """Demonstrate a complete backup workflow."""
    logger.info("=== Full Workflow Demo ===")
    
    # Create sample database
    db_path = create_sample_database()
    
    try:
        # Step 1: Create database backup
        logger.info("Step 1: Creating database backup...")
        db_config = {
            'type': 'sqlite',
            'database_path': str(db_path)
        }
        connector = DatabaseConnectorFactory.create_connector('sqlite', db_config)
        
        backup_path = f"workflow_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        if not connector.create_backup(backup_path, "full"):
            logger.error("Backup creation failed")
            return False
        
        # Step 2: Compress backup
        logger.info("Step 2: Compressing backup...")
        compressor = BackupCompressor()
        compressed_path = compressor.compress_file(backup_path, "gzip")
        if not compressed_path:
            logger.error("Compression failed")
            return False
        
        # Step 3: Upload to storage
        logger.info("Step 3: Uploading to storage...")
        storage_config = {'path': './workflow_storage'}
        storage = StorageProviderFactory.create_provider('local', storage_config)
        
        remote_path = f"backups/{compressed_path.name}"
        if not storage.upload_file(compressed_path, remote_path):
            logger.error("Storage upload failed")
            return False
        
        # Step 4: Verify storage
        logger.info("Step 4: Verifying storage...")
        if not storage.file_exists(remote_path):
            logger.error("File not found in storage")
            return False
        
        # Step 5: Download and restore
        logger.info("Step 5: Downloading and restoring...")
        download_path = Path("workflow_restore.db")
        if not storage.download_file(remote_path, download_path):
            logger.error("Storage download failed")
            return False
        
        # Decompress
        decompressed_path = compressor.decompress_file(download_path)
        if not decompressed_path:
            logger.error("Decompression failed")
            return False
        
        # Restore database
        restore_db_path = Path("workflow_restored.db")
        if not connector.restore_backup(str(decompressed_path), None):
            logger.error("Database restore failed")
            return False
        
        logger.info("✓ Full workflow completed successfully!")
        
        # Clean up
        Path(backup_path).unlink()
        Path(compressed_path).unlink()
        Path(download_path).unlink()
        Path(decompressed_path).unlink()
        Path(restore_db_path).unlink()
        
        import shutil
        if Path('./workflow_storage').exists():
            shutil.rmtree('./workflow_storage')
        
        return True
        
    except Exception as e:
        logger.error(f"Full workflow demo failed: {str(e)}")
        return False
    finally:
        # Clean up sample database
        if db_path.exists():
            db_path.unlink()


def main():
    """Run all demonstrations."""
    logger.info("🚀 Starting Database Backup Utility Comprehensive Demo")
    logger.info("=" * 60)
    
    demos = [
        ("Database Operations", demonstrate_database_operations),
        ("Compression", demonstrate_compression),
        ("Storage", demonstrate_storage),
        ("Notifications", demonstrate_notifications),
        ("Full Workflow", demonstrate_full_workflow)
    ]
    
    passed = 0
    total = len(demos)
    
    for demo_name, demo_func in demos:
        logger.info(f"\n--- {demo_name} Demo ---")
        try:
            if demo_func():
                logger.info(f"✓ {demo_name} demo completed successfully")
                passed += 1
            else:
                logger.error(f"✗ {demo_name} demo failed")
        except Exception as e:
            logger.error(f"✗ {demo_name} demo error: {str(e)}")
    
    logger.info("\n" + "=" * 60)
    logger.info(f"Demo Results: {passed}/{total} demos passed")
    
    if passed == total:
        logger.info("🎉 All demos completed successfully!")
        logger.info("\n📚 Next steps:")
        logger.info("1. Configure your database credentials in .env file")
        logger.info("2. Set up cloud storage credentials")
        logger.info("3. Configure Slack notifications (optional)")
        logger.info("4. Create your first backup!")
        return True
    else:
        logger.error(f"❌ {total - passed} demos failed")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
