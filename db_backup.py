#!/usr/bin/env python3
"""
Database Backup Utility CLI Tool

A comprehensive command-line interface for backing up various types of databases
with support for multiple database management systems, cloud storage, and automated scheduling.
"""

import click
import sys
import os
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from src.cli.commands import backup, restore, test_connection, schedule, list_backups
from src.utils.logger import setup_logger
from src.utils.config import load_config

# Initialize logger
logger = setup_logger()

@click.group()
@click.option('--config', '-c', type=click.Path(exists=True), help='Configuration file path')
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose logging')
@click.pass_context
def cli(ctx, config, verbose):
    """Database Backup Utility - A comprehensive CLI tool for database backups."""
    ctx.ensure_object(dict)
    ctx.obj['config'] = load_config(config) if config else {}
    ctx.obj['verbose'] = verbose
    
    if verbose:
        logger.setLevel('DEBUG')
        logger.debug("Verbose logging enabled")

# Add commands
cli.add_command(backup)
cli.add_command(restore)
cli.add_command(test_connection)
cli.add_command(schedule)
cli.add_command(list_backups)

if __name__ == '__main__':
    cli()
