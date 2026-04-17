"""
common/checkpoint.py

Track what has been processed to enable resume after failure.
Uses SHA256 hashing to detect file changes.
"""

import json
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional
import logging



logger = logging.getLogger(__name__)


class CheckpointManager:
    """
    Save and load processing checkpoints.
    
    Structure:
        checkpoints/
            transactions_20240401.csv.json
            customers_20240401.csv.json
    
    Each checkpoint file:
    {
        "file_name": "transactions_20240401.csv",
        "file_hash": "abc123...",
        "last_row_processed": 5000,
        "total_rows": 10000,
        "status": "in_progress",  # or "completed", "failed"
        "last_updated": "2024-04-01T10:30:00",
        "pipeline_version": "1.0"
    }
    """
    
    def __init__(self, checkpoint_dir: Path = Path("data/checkpoints")):
        self.checkpoint_dir = checkpoint_dir
        self.checkpoint_dir.mkdir(exist_ok=True, parents=True)
    
    def compute_file_hash(self, file_path: Path) -> str:
        """
        Compute SHA256 hash of a file.
        
        Reads file in chunks (memory efficient for large files).
        Returns hex string (64 characters).
        """
        sha256 = hashlib.sha256()
        
        with open(file_path, 'rb') as f:  # Read as bytes
            for chunk in iter(lambda: f.read(65536), b''):  # 64KB chunks
                sha256.update(chunk)
        
        return sha256.hexdigest()
    
    def get_checkpoint(self, file_path: Path) -> Optional[Dict[str, Any]]:
        """
        Load checkpoint for a file if it exists.
        
        Returns:
            None if no checkpoint exists
            Dict with checkpoint data if exists
        """
        checkpoint_file = self.checkpoint_dir / f"{file_path.name}.json"
        
        if not checkpoint_file.exists():
            return None
       
        with open(checkpoint_file, 'r', encoding='utf-8') as f:
            checkpoint = json.load(f)
        
        logger.info(f"Loaded checkpoint: row {checkpoint.get('last_row_processed', 0)}")
        return checkpoint
    
    def save_checkpoint(self, file_path: Path, last_row: int, total_rows: int = None, status: str = "in_progress") -> None:
        """
        Save current processing progress.
        
        Args:
            file_path: Source file being processed
            last_row: Last row number processed (0-indexed)
            total_rows: Total rows in file (optional)
            status: "in_progress", "completed", "failed"
        """
        checkpoint = {
            "file_name": file_path.name,
            "file_path": str(file_path.absolute()),
            "file_hash": self.compute_file_hash(file_path),
            "last_row_processed": last_row,
            "total_rows": total_rows,
            "status": status,
            "last_updated": datetime.now().isoformat(),
            "pipeline_version": "1.0"
        }
        
        checkpoint_file = self.checkpoint_dir / f"{file_path.name}.json"
        
        with open(checkpoint_file, 'w', encoding='utf-8') as f:
            json.dump(checkpoint, f, indent=2)
        
        logger.info(f"Saved checkpoint: row {last_row}, status={status}")
    
    def should_process(self, file_path: Path) -> bool:
        """
        Determine if file needs processing.
        
        Returns:
            True if: No checkpoint OR file changed OR not completed
            False if: Completed and file unchanged
        """
        checkpoint = self.get_checkpoint(file_path)
        
        # No checkpoint = never processed
        if checkpoint is None:
            logger.info(f"No checkpoint found for {file_path.name} - will process")
            return True
        
        # Already completed
        if checkpoint.get('status') == 'completed':
            # Check if file changed since completion
            current_hash = self.compute_file_hash(file_path)
            if current_hash == checkpoint.get('file_hash'):
                logger.info(f"{file_path.name} already completed and unchanged - skipping")
                return False
            else:
                logger.warning(f"{file_path.name} changed since last completion - reprocessing")
                return True
            
        # In progress or failed - resume
        logger.info(f"{file_path.name} has checkpoint (status={checkpoint.get('status')}) - resuming")
        return True
    
    def get_resume_row(self, file_path: Path) -> int:
        """
        Get row number to resume from.
        
        Returns:
            Last processed row + 1 (or 0 if no checkpoint)
        """
        checkpoint = self.get_checkpoint(file_path)
        
        if checkpoint is None:
            return 0
        
        resume_row = checkpoint.get('last_row_processed', 0)
        logger.info(f"Resuming from row {resume_row}")
        return resume_row
    
    def mark_completed(self, file_path: Path, total_rows: int) -> None:
        """Mark file as successfully processed."""
        self.save_checkpoint(file_path, total_rows, total_rows, status="completed")
        logger.info(f"Marked {file_path.name} as completed")
    
    def mark_failed(self, file_path: Path, last_row: int) -> None:
        """Mark pipeline failed at specific row."""
        self.save_checkpoint(file_path, last_row, status="failed")
        logger.error(f"Marked {file_path.name} as failed at row {last_row}")