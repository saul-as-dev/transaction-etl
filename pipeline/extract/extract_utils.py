from pathlib import Path
import csv
import logging



logger = logging.getLogger(__name__)

def small_extract(file_path:Path, start_point):
    #size = file_path.stat().st_size / (1024 * 1024)
    #logger.info(f"extracting small file {size:.2f} mb")
    with open(file_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        #skipping the pallready processed rows
        for _ in range(start_point):
            try:
                next(reader)
            except StopIteration:
                break

        yield list(reader)
    logger.info(f"End of extracting row data")
    logger.info(f"=" * 60)
    
    
def extract_by_chunks(file_path, chunk_size, start_point):
    #size = file_path.stat().st_size / (1024 * 1024)
    #logger.info(f"extracting large file {size:.2f} mb")
    chunk = []
    with open(file_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        #skipping the pallready processed rows
        for _ in range(start_point):
            try:
                next(reader)
            except StopIteration:
                break

        for row in reader:
            chunk.append(row) 
                    
            if len(chunk) >= chunk_size:
                yield chunk 
                chunk = []
        if chunk:
            yield chunk
    logger.info(f"End of extracting row data")
    logger.info(f"=" * 60)