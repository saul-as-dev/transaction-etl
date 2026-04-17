import pytest
import sys
from pathlib import Path
import csv
import copy
from typing import Generator, Any

current_project_path = Path(__file__).parent.parent
if current_project_path not in sys.path:
    sys.path.insert(0, str(current_project_path))

from pipeline.extract.csv_extractor import extract_csv


def test_extract_csv_with_valid_file():
    #Given
    test_file_2 = Path(__file__).parent.parent.parent / "sources" / "data" / "transactions.csv" 
    pass    

    test_file = Path(__file__).parent.parent.parent / "sources" / "current_pipeline_sources" / "transactions.csv" 
    results = extract_csv(test_file, chunk_size = 100)

    assert results
    assert str(type(results)) == "<class 'generator'>"
    





 