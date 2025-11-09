"""
Compression utilities for database backup files.
"""

import gzip
import zipfile
import tarfile
import py7zr
from pathlib import Path
from typing import Optional, Union
import logging


class BackupCompressor:
    """
    Utility class for compressing and decompressing backup files.
    """
    
    def __init__(self):
        self.logger = logging.getLogger(f"{self.__class__.__module__}.{self.__class__.__name__}")
    
    def compress_file(self, source_path: Union[str, Path], 
                     compression_type: str = "gzip", 
                     compression_level: int = 6) -> Optional[Path]:
        """
        Compress a backup file.
        
        Args:
            source_path: Path to the file to compress
            compression_type: Type of compression (gzip, zip, tar, 7z)
            compression_level: Compression level (1-9, higher = better compression)
        
        Returns:
            Path to compressed file or None if compression failed
        """
        source_path = Path(source_path)
        
        if not source_path.exists():
            self.logger.error(f"Source file not found: {source_path}")
            return None
        
        try:
            if compression_type.lower() == "gzip":
                return self._compress_gzip(source_path, compression_level)
            elif compression_type.lower() == "zip":
                return self._compress_zip(source_path, compression_level)
            elif compression_type.lower() == "tar":
                return self._compress_tar(source_path, compression_level)
            elif compression_type.lower() == "7z":
                return self._compress_7z(source_path, compression_level)
            else:
                self.logger.error(f"Unsupported compression type: {compression_type}")
                return None
                
        except Exception as e:
            self.logger.error(f"Compression failed: {str(e)}")
            return None
    
    def decompress_file(self, compressed_path: Union[str, Path], 
                       output_path: Optional[Union[str, Path]] = None) -> Optional[Path]:
        """
        Decompress a backup file.
        
        Args:
            compressed_path: Path to the compressed file
            output_path: Path where to extract the file (optional)
        
        Returns:
            Path to decompressed file or None if decompression failed
        """
        compressed_path = Path(compressed_path)
        
        if not compressed_path.exists():
            self.logger.error(f"Compressed file not found: {compressed_path}")
            return None
        
        try:
            # Determine compression type by file extension
            if compressed_path.suffix == '.gz':
                return self._decompress_gzip(compressed_path, output_path)
            elif compressed_path.suffix == '.zip':
                return self._decompress_zip(compressed_path, output_path)
            elif compressed_path.suffix in ['.tar', '.tar.gz', '.tgz']:
                return self._decompress_tar(compressed_path, output_path)
            elif compressed_path.suffix == '.7z':
                return self._decompress_7z(compressed_path, output_path)
            else:
                self.logger.error(f"Unsupported file format: {compressed_path.suffix}")
                return None
                
        except Exception as e:
            self.logger.error(f"Decompression failed: {str(e)}")
            return None
    
    def _compress_gzip(self, source_path: Path, compression_level: int) -> Path:
        """Compress file using gzip."""
        compressed_path = source_path.with_suffix(source_path.suffix + '.gz')
        
        with open(source_path, 'rb') as f_in:
            with gzip.open(compressed_path, 'wb', compresslevel=compression_level) as f_out:
                f_out.write(f_in.read())
        
        self.logger.info(f"File compressed with gzip: {compressed_path}")
        return compressed_path
    
    def _decompress_gzip(self, compressed_path: Path, output_path: Optional[Path] = None) -> Path:
        """Decompress gzip file."""
        if output_path is None:
            output_path = compressed_path.with_suffix('')
        
        with gzip.open(compressed_path, 'rb') as f_in:
            with open(output_path, 'wb') as f_out:
                f_out.write(f_in.read())
        
        self.logger.info(f"File decompressed from gzip: {output_path}")
        return output_path
    
    def _compress_zip(self, source_path: Path, compression_level: int) -> Path:
        """Compress file using zip."""
        compressed_path = source_path.with_suffix('.zip')
        
        with zipfile.ZipFile(compressed_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=compression_level) as zipf:
            zipf.write(source_path, source_path.name)
        
        self.logger.info(f"File compressed with zip: {compressed_path}")
        return compressed_path
    
    def _decompress_zip(self, compressed_path: Path, output_path: Optional[Path] = None) -> Path:
        """Decompress zip file."""
        if output_path is None:
            output_path = compressed_path.parent / compressed_path.stem
        
        with zipfile.ZipFile(compressed_path, 'r') as zipf:
            zipf.extractall(output_path)
        
        self.logger.info(f"File decompressed from zip: {output_path}")
        return output_path
    
    def _compress_tar(self, source_path: Path, compression_level: int) -> Path:
        """Compress file using tar.gz."""
        compressed_path = source_path.with_suffix('.tar.gz')
        
        with tarfile.open(compressed_path, 'w:gz', compresslevel=compression_level) as tar:
            tar.add(source_path, arcname=source_path.name)
        
        self.logger.info(f"File compressed with tar.gz: {compressed_path}")
        return compressed_path
    
    def _decompress_tar(self, compressed_path: Path, output_path: Optional[Path] = None) -> Path:
        """Decompress tar file."""
        if output_path is None:
            output_path = compressed_path.parent
        
        with tarfile.open(compressed_path, 'r:*') as tar:
            tar.extractall(output_path)
        
        self.logger.info(f"File decompressed from tar: {output_path}")
        return output_path
    
    def _compress_7z(self, source_path: Path, compression_level: int) -> Path:
        """Compress file using 7z."""
        compressed_path = source_path.with_suffix('.7z')
        
        with py7zr.SevenZipFile(compressed_path, 'w') as archive:
            archive.writeall(source_path, source_path.name)
        
        self.logger.info(f"File compressed with 7z: {compressed_path}")
        return compressed_path
    
    def _decompress_7z(self, compressed_path: Path, output_path: Optional[Path] = None) -> Path:
        """Decompress 7z file."""
        if output_path is None:
            output_path = compressed_path.parent
        
        with py7zr.SevenZipFile(compressed_path, 'r') as archive:
            archive.extractall(output_path)
        
        self.logger.info(f"File decompressed from 7z: {output_path}")
        return output_path
    
    def get_compression_ratio(self, original_path: Union[str, Path], 
                            compressed_path: Union[str, Path]) -> float:
        """
        Calculate compression ratio.
        
        Args:
            original_path: Path to original file
            compressed_path: Path to compressed file
        
        Returns:
            Compression ratio (compressed_size / original_size)
        """
        original_size = Path(original_path).stat().st_size
        compressed_size = Path(compressed_path).stat().st_size
        
        ratio = compressed_size / original_size
        self.logger.info(f"Compression ratio: {ratio:.2%}")
        return ratio
