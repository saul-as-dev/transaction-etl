from pathlib import Path
import logging
from datetime import datetime
import sys
import shutil

project_path = Path(__file__).parent
if project_path not in sys.path:
    sys.path.insert(0, project_path)

from pipeline.extract.csv_extractor import extract_csv
from pipeline.transform.clean_transactions import TransactionCleaner
from pipeline.load.parquet_loader import ParquetLoader

from pipeline.common.metrics import MetricsCollector
from pipeline.common.logging_config import setup_logging


def main():
    """Main pipeline orchestration"""

    #setup
    setup_logging()
    logger = logging.getLogger(__name__)
    metrics = MetricsCollector()

    start_time = datetime.now()
    logger.info(f"Pipeline started at {start_time}")

    #raw ingection
    try:
        source_path = Path(__file__).parent.parent / "sources" / "current_pipeline_sources" / "transactions.csv"
        raw_path = Path(f"data/raw/trasactions{datetime.now().strftime('%Y%m%d')}.csv")
        
        if source_path.name == raw_path.name:
            print(f"allready copyied") #later with chech point and has file sys
        else:
            shutil.copy2(source_path, raw_path)

    except Exception as e:
        logger.critical(f"Ingection to Raw failed: {e}", exc_info=True)
        sys.exit(1)


    try:
        raw_dir = Path('data/raw/').rglob("*.csv")

        for file_path in raw_dir:      
              
            #Extract
            metrics.start_timer('extract')
            logger.info(f"extracting from {file_path}")

            raw_data = extract_csv(file_path, chunk_size = 1000)
            metrics.stop_timer('extract')
            
            
            
            #Transform
            metrics.start_timer('transform')
            cleaner = TransactionCleaner(quarentine_dir=Path('data/quarentine'))
            clean_data = cleaner.clean(raw_data)
            metrics.stop_timer('transform')

            logger.info(f"Cleaned {len(clean_data)} records")
            
            #Load
            metrics.start_timer('load')
            loader = ParquetLoader(archived_path=Path('data/archived'), processed_path=Path("data/processed"))
            result = loader.load(clean_data)
            metrics.stop_timer('load')

            logger.info(f"Loaded to {result}")

            #archiving
            if result["sucessful"]:
                loader.archive(file_path)
            else:
                logger.error(f"Pipeline fialed, raw file preserved for retry")

            #Report
            duration = (datetime.now() - start_time).total_seconds()
            logger.info(f"pipeline completed in {duration:.2f} seconds")
            
            metrics.report()
            

    except Exception as e:
        logger.critical(f"Pipeline failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
    

