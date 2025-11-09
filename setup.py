#!/usr/bin/env python3
"""
Setup script for the Database Backup Utility.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""

# Read requirements
requirements_path = Path(__file__).parent / "requirements.txt"
requirements = []
if requirements_path.exists():
    with open(requirements_path, 'r') as f:
        requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

setup(
    name="database-backup-utility",
    version="1.0.0",
    author="Database Backup Utility Team",
    author_email="support@example.com",
    description="A comprehensive CLI utility for backing up various types of databases",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/example/database-backup-utility",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: System Administrators",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Database",
        "Topic :: System :: Archiving :: Backup",
        "Topic :: Utilities",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "db-backup=db_backup:cli",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.yaml", "*.yml", "*.json", "*.txt"],
    },
    keywords="database backup mysql postgresql mongodb sqlite aws s3 google cloud azure",
    project_urls={
        "Bug Reports": "https://github.com/example/database-backup-utility/issues",
        "Source": "https://github.com/example/database-backup-utility",
        "Documentation": "https://github.com/example/database-backup-utility/wiki",
    },
)
