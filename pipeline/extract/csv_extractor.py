"""
csv_extractor.py

Extract module for csv files.
Part of ETL-E(raw-List[Dict[str,Any]]).

Responsabilities:
-Read csv file with proper encoding.

Dependecies:
-Python csv module
-pathlib for path handeling
-logging for logs handeling
-typing for better readability

Usage:
    from extract.csv_extractor import extract_csv

    for batch in extract_csv(Path(data/raw/file.csv))

Author: Saul
Date: 2026-4-12
"""

from typing import Any, Generator, List, Dict
from pipeline.common.check_point import CheckpointManager
from pathlib import Path
import logging

from .extract_utils import small_extract, extract_by_chunks 

logger = logging.getLogger(__name__)

def extract_csv(file_path:Path=None, checkpoint_manager = None, chunk_size:int= 100) -> Generator[List[Dict[str,Any]],None,None]:
    """
    Extract data from CSV file in chunks.

    Args:
        file_path: Path to CSV file 
        chunk_size: Rows per chunk 

    Why this exist:
    Data store in the raw dir need a proper extraction base on their type, size.
    Using a proper extractions will guarantee a better performance for the pipeline.

    Rules applied (from raw.csv file to a list of chunks ready to be processed):
        Proper reading for memory performance.
        Handling decisions base on size, type and memory capacity, for a better batching.
        Raising and logging errors for analisys and recovery using (CI-CD).

    Returns:
        Batch Generator,giving List of Dictionaries (all data - for small files only!)
    
    Raises:
        FileNotfoundError: If file doesn't exist
        csv.Error: If csv is malformed 

    Example usage:
        >>> extractor = extract_csv("Path(data/raw/transaction.csv)")
        >>> for batch in extractor:
        ...     print(f"Processing {len(batch)} rows")
        ...     clean_batch(batch)
    """
    
    logger.info(f"=" * 60)
    logger.info(f"Extracting raw data")

    if file_path is None: # File path is required without a file there is nothing to extract
        raise ValueError(f"File is required")

    if not file_path.exists(): # File need to exist, and in the right direction path carefully
        raise FileNotFoundError(f"File not found {file_path}")
    
    if not file_path.stat().st_size:
        logger.warning(f"Empty file {file_path}")

    file_size = file_path.stat().st_size / (1024 * 1024) #we need size of it to decide wich rule to apply
  

    #handeling check points and file hashes
    if not checkpoint_manager:
        checkpoint_manager = CheckpointManager()

    if not checkpoint_manager.should_process(file_path):
        return # skip the extraction
    
    #where we ended last time we extract
    start_row = checkpoint_manager.get_resume_row(file_path) 

    if file_size <= 100: # Small files(<=100mb) 
        logger.info(f"Extracting small file {file_size:.2f} mb, processing by a batch")
        yield from small_extract(file_path, start_row) #a generator by one chunk (for consistency)

    else: # Large files(>100mb)     
        logger.info(f"Extracting large file ({file_size:.2f}mb), processing batches of {chunk_size}")
        return extract_by_chunks(file_path, chunk_size, start_row) #a generator by chunks
        
# latter implementation (deep seek we will implement this in the other etl pipeline we will make)
# a hash file so we know what to avoid when extracting 
# a better handling desition so we know how to generate chunks, base on our current memory sys, file size and, type of the file(scv, jsonl, ...).

