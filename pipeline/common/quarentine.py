"""
Handle bad recods with Jsonl format.
One bad record per line, with metadata.
"""
import copy
import json
import logging
from datetime import datetime
from typing import List, Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)

class QuarentineManager:
    """
    Save and retrive bad records
    
    Structered:
        quaretine/
            year=2024/
                month=04/
                    bad_20240402_143022.jsonl
    
    Each lin in JSONL:
        {
            "timestamp": "2024-04-01T14:30:22",
            "source_file": "transactions.csv",
            "original_row": {...},
            "errors": {...},
        }
    """

    def __init__(self, base_path:Path):
        self.base_path = base_path
        self.base_path.mkdir(exist_ok=True, parents=True)
    
    def save_bad_records(self, bad_records:List[Dict[str,Any]], 
                         source_file:str, errors_by_row:List[Dict[str,str]]) -> Path:
        """
        Save bad records to quarentine.
            
        Args:
            bad_records: List of original rowsthat failed
            source_file: Name of source file
            errors_by_row: List of error dicts for each row
        """
        if not bad_records:
            return None

        now = datetime.now()
        quarenine_dir = self.base_path / f"year={now.year}" / f"month={now.month}"
        quarenine_dir.mkdir(exist_ok=True, parents=True)

        file_name = f"bad_{now.strftime('%Y%m%d_%H%M%S')}.jsonl"
        file_path = quarenine_dir / file_name

        with open(file_path, "w", encoding="utf-8") as f:
            for i, record in enumerate(bad_records):
                error_info = errors_by_row[i] if errors_by_row else {}

                quarentine_records = {
                    "timestamp": now.strftime("%Y-%m-%d_%H:%M:%S"),
                    "source_file": source_file,
                    "original_row": record,
                    "errors": error_info
                }
                f.write(json.dumps(quarentine_records) + "\n")
        return file_path

    def get_all_bad_records(self) -> List[Dict[str,Any]]:
        """Read all quarentined records (for reprocecing)"""
        all_records = []

        for file in self.base_path.rglob("*.jsonl"):
            with open(file, "r", encoding="utf-8") as f:
                for line in f:
                    all_records.append(json.loads(line))

        return all_records

#Usage:
#quarentine = QuarentineManager(Path("data/quarentine"))
#quarentine.save_bad_records(bad_rows, "transactions_csv", errors_list)
#bad_records = quarentine.get_all_bad_records() # get all bad records for analisys

