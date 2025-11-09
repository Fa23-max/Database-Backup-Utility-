# Database Backup Utility

A comprehensive command-line interface (CLI) utility for backing up various types of databases with support for multiple database management systems, cloud storage, and automated scheduling.

## Features

- **Multi-Database Support**: MySQL, PostgreSQL, MongoDB, SQLite
- **Backup Types**: Full, incremental, and differential backups
- **Storage Options**: Local and cloud storage (AWS S3, Google Cloud, Azure Blob)
- **Compression**: Automatic compression of backup files
- **Scheduling**: Automated backup scheduling
- **Logging**: Comprehensive logging and monitoring
- **Notifications**: Slack notifications for backup status
- **Restore Operations**: Full and selective restore capabilities

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd Database-Backup-Utility
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables (optional):
```bash
cp .env.example .env
# Edit .env with your configuration
```

## Usage

### Basic Commands

```bash
# Show help
python db_backup.py --help

# Test database connection
python db_backup.py test-connection --db-type mysql --host localhost --port 3306 --username root --password mypass --database mydb

# Create a full backup
python db_backup.py backup --db-type mysql --host localhost --username root --password mypass --database mydb --backup-type full

# Restore from backup
python db_backup.py restore --backup-file backup_20231201_120000.sql.gz --db-type mysql --host localhost --username root --password mypass --database mydb

# Schedule backups
python db_backup.py schedule --config config.yaml
```

### Configuration File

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
    retention_days: 30

notifications:
  slack:
    webhook_url: "https://hooks.slack.com/services/..."
    channel: "#backups"
```

## Supported Databases

- **MySQL**: Full support with mysqldump
- **PostgreSQL**: Full support with pg_dump
- **MongoDB**: Full support with mongodump
- **SQLite**: Full support with database file copying

## Cloud Storage Providers

- **AWS S3**: Full support with boto3
- **Google Cloud Storage**: Full support with google-cloud-storage
- **Azure Blob Storage**: Full support with azure-storage-blob

## License

MIT License
