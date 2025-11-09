# Database Backup Utility - Usage Guide

This guide provides detailed instructions on how to use the Database Backup Utility.

## Quick Start

### 1. Installation

```bash
# On Linux/macOS
./install.sh

# On Windows
install.bat
```

### 2. Configuration

Copy the example configuration and customize it:

```bash
cp config.yaml.example config.yaml
cp env.example .env
```

Edit `.env` with your credentials and `config.yaml` with your database configurations.

### 3. Test Installation

```bash
python test_backup.py
```

## Basic Usage

### Test Database Connection

```bash
# Test MySQL connection
python db_backup.py test-connection --db-type mysql --host localhost --username root --password mypass --database mydb

# Test PostgreSQL connection
python db_backup.py test-connection --db-type postgresql --host localhost --username postgres --password mypass --database mydb

# Test SQLite connection
python db_backup.py test-connection --db-type sqlite --database-path /path/to/database.db

# Test MongoDB connection
python db_backup.py test-connection --db-type mongodb --host localhost --username user --password pass --database mydb
```

### Create Backups

#### Basic Backup

```bash
# MySQL backup
python db_backup.py backup --db-type mysql --host localhost --username root --password mypass --database mydb

# PostgreSQL backup
python db_backup.py backup --db-type postgresql --host localhost --username postgres --password mypass --database mydb

# SQLite backup
python db_backup.py backup --db-type sqlite --database-path /path/to/database.db

# MongoDB backup
python db_backup.py backup --db-type mongodb --host localhost --username user --password pass --database mydb
```

#### Advanced Backup Options

```bash
# Compressed backup
python db_backup.py backup --db-type mysql --host localhost --username root --password mypass --database mydb --compress --compression-type gzip

# Incremental backup
python db_backup.py backup --db-type mysql --host localhost --username root --password mypass --database mydb --backup-type incremental

# Backup with custom output path
python db_backup.py backup --db-type mysql --host localhost --username root --password mypass --database mydb --output /custom/path/backup.sql

# Backup with cloud storage
python db_backup.py backup --db-type mysql --host localhost --username root --password mypass --database mydb --storage-type aws_s3 --storage-config storage_config.yaml
```

### Restore Backups

```bash
# Full restore
python db_backup.py restore --backup-file backup.sql --db-type mysql --host localhost --username root --password mypass --database mydb

# Selective restore (specific tables)
python db_backup.py restore --backup-file backup.sql --db-type mysql --host localhost --username root --password mypass --database mydb --tables "users,orders,products"
```

### List Available Backups

```bash
# List local backups
python db_backup.py list-backups

# List cloud backups
python db_backup.py list-backups --storage-type aws_s3 --storage-config storage_config.yaml
```

### Scheduled Backups

```bash
# Start backup scheduler
python db_backup.py schedule --config config.yaml
```

## Configuration

### Environment Variables

Create a `.env` file with your credentials:

```bash
# Database Configuration
DB_HOST=localhost
DB_PORT=3306
DB_USERNAME=root
DB_PASSWORD=password
DB_NAME=mydatabase

# AWS S3 Configuration
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
AWS_S3_BUCKET=your-backup-bucket

# Google Cloud Storage Configuration
GOOGLE_CLOUD_PROJECT_ID=your_project_id
GOOGLE_CLOUD_BUCKET=your-backup-bucket

# Azure Blob Storage Configuration
AZURE_STORAGE_ACCOUNT_NAME=your_account_name
AZURE_STORAGE_ACCOUNT_KEY=your_account_key
AZURE_STORAGE_CONTAINER=your-container

# Slack Notifications
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...
SLACK_CHANNEL=#backups

# Logging
LOG_LEVEL=INFO
LOG_FILE=backup.log
```

### YAML Configuration

Create a `config.yaml` file for complex backup scenarios:

```yaml
databases:
  - name: "production_mysql"
    type: "mysql"
    host: "localhost"
    port: 3306
    username: "root"
    password: "password"
    database: "production_db"
    backup_type: "full"
    schedule: "0 2 * * *"  # Daily at 2 AM
    storage:
      local: "/backups/mysql"
      cloud:
        provider: "aws_s3"
        bucket: "my-backup-bucket"
        path: "mysql-backups"
    compression: true
    compression_type: "gzip"
    retention_days: 30

notifications:
  slack:
    webhook_url: "https://hooks.slack.com/services/..."
    channel: "#backups"
```

## Supported Database Types

### MySQL
- **Connection**: Uses `mysql` and `mysqldump` commands
- **Backup Types**: Full, incremental, differential
- **Restore**: Uses `mysql` command
- **Requirements**: MySQL client tools installed

### PostgreSQL
- **Connection**: Uses `psql` command
- **Backup Types**: Full, incremental, differential
- **Restore**: Uses `pg_restore` command
- **Requirements**: PostgreSQL client tools installed

### MongoDB
- **Connection**: Uses `mongo` command
- **Backup Types**: Full, incremental
- **Restore**: Uses `mongorestore` command
- **Requirements**: MongoDB tools installed

### SQLite
- **Connection**: Direct file access
- **Backup Types**: Full (file copy)
- **Restore**: File replacement
- **Requirements**: Python sqlite3 module

## Storage Options

### Local Storage
```bash
python db_backup.py backup --db-type mysql --host localhost --username root --password mypass --database mydb --storage-type local
```

### AWS S3
```bash
python db_backup.py backup --db-type mysql --host localhost --username root --password mypass --database mydb --storage-type aws_s3 --storage-config s3_config.yaml
```

### Google Cloud Storage
```bash
python db_backup.py backup --db-type mysql --host localhost --username root --password mypass --database mydb --storage-type gcs --storage-config gcs_config.yaml
```

### Azure Blob Storage
```bash
python db_backup.py backup --db-type mysql --host localhost --username root --password mypass --database mydb --storage-type azure --storage-config azure_config.yaml
```

## Compression Options

### Gzip (Default)
```bash
python db_backup.py backup --db-type mysql --host localhost --username root --password mypass --database mydb --compress --compression-type gzip
```

### ZIP
```bash
python db_backup.py backup --db-type mysql --host localhost --username root --password mypass --database mydb --compress --compression-type zip
```

### TAR.GZ
```bash
python db_backup.py backup --db-type mysql --host localhost --username root --password mypass --database mydb --compress --compression-type tar
```

### 7Z
```bash
python db_backup.py backup --db-type mysql --host localhost --username root --password mypass --database mydb --compress --compression-type 7z
```

## Notifications

### Slack Notifications
```bash
python db_backup.py backup --db-type mysql --host localhost --username root --password mypass --database mydb --slack-webhook "https://hooks.slack.com/services/..." --slack-channel "#backups"
```

## Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Check database credentials
   - Ensure database server is running
   - Verify network connectivity
   - Check firewall settings

2. **Backup Creation Failed**
   - Ensure sufficient disk space
   - Check file permissions
   - Verify database user has backup privileges

3. **Cloud Storage Upload Failed**
   - Check cloud storage credentials
   - Verify network connectivity
   - Check storage quotas

4. **Compression Failed**
   - Ensure sufficient disk space
   - Check file permissions
   - Try different compression type

### Logs

Check the log file for detailed error information:

```bash
tail -f backup.log
```

### Testing

Run the test suite to verify installation:

```bash
python test_backup.py
```

## Examples

### Daily MySQL Backup with Compression and S3 Upload

```bash
python db_backup.py backup \
  --db-type mysql \
  --host localhost \
  --username root \
  --password mypass \
  --database production_db \
  --backup-type full \
  --compress \
  --compression-type gzip \
  --storage-type aws_s3 \
  --storage-config s3_config.yaml \
  --slack-webhook "https://hooks.slack.com/services/..." \
  --slack-channel "#backups"
```

### Automated Backup Schedule

```bash
# Start scheduler with configuration file
python db_backup.py schedule --config config.yaml
```

### Selective Table Restore

```bash
python db_backup.py restore \
  --backup-file backup.sql \
  --db-type mysql \
  --host localhost \
  --username root \
  --password mypass \
  --database mydb \
  --tables "users,orders"
```

## Advanced Usage

### Custom Backup Scripts

Create custom backup scripts using the Python API:

```python
from src.database.factory import DatabaseConnectorFactory
from src.storage.factory import StorageProviderFactory
from src.compression.compressor import BackupCompressor

# Create database connector
db_config = {
    'type': 'mysql',
    'host': 'localhost',
    'username': 'root',
    'password': 'password',
    'database': 'mydb'
}
connector = DatabaseConnectorFactory.create_connector('mysql', db_config)

# Create backup
connector.create_backup('backup.sql', 'full')

# Compress backup
compressor = BackupCompressor()
compressed_path = compressor.compress_file('backup.sql', 'gzip')

# Upload to storage
storage_config = {'bucket': 'my-bucket'}
storage = StorageProviderFactory.create_provider('aws_s3', storage_config)
storage.upload_file(compressed_path, 'backups/backup.sql.gz')
```

## Support

For issues and questions:
1. Check the logs for error messages
2. Run the test suite to verify installation
3. Review the configuration files
4. Check the documentation

## License

MIT License - see LICENSE file for details.
