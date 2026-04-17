"""
Standard loggig for all pipelines.
Once place to control all loging behavior
"""

import logging
import sys 
from pathlib import Path
from datetime import datetime

def setup_logging(log_level:str="INFO",log_to_file:bool=True,log_dir:Path=Path("logs")) -> None:
    """
    Configure logging for the entire pipeline.

    Args:
        log_level: DEBUG, INFO, WARNING, ERROR
        log_to_file: Whether to write logs to file 
        log_dir: Directory for log files
    """
    #Create a formater how logs look
    formatter_1 = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s", datefmt="%Y-%m-%d %H:%M:%S")

    #console handler (What you see in the terminal)
    consoler_handler = logging.StreamHandler(sys.stdout)
    consoler_handler.setFormatter(formatter_1)
    consoler_handler.setLevel(log_level)

    #Get root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.addHandler(consoler_handler)

    #File Handler optional
    if log_to_file:
        log_dir.mkdir(exist_ok=True, parents=True)
        log_file = log_dir / f"pipeline_{datetime.now().strftime('%Y-%m-%d')}.log"

        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(formatter_1)
        file_handler.setLevel(log_level)
        
        root_logger.addHandler(file_handler)

    logging.info(f"Logging initializing at {log_level} level")
#usage in any module:
#fomr common.logging_config import setup_logging
#setup_logging(log_level="DEBUG")
#logger = logging.getLogger(__name__)

