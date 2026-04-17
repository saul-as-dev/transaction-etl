"""

"""

from pipeline.common.exceptions import *
from typing import List, Dict, Any
from datetime import datetime
from pathlib import Path
import pandas as pd
import tempfile
import logging
import shutil
import calendar
try:
    import pyarrow as pa
    import pyarrow.parquet as pq
except Exception as e:
    print(f"e")

logger = logging.getLogger(__name__)

class ParquetLoader:
    month_names = list(calendar.month_name)
    def __init__(self, archived_path:Path=None, processed_path:Path=None):
        
        if not archived_path:
            archived_path = Path("data/archived")
        if not archived_path:
            processed_path = Path("data/processed")

        self.path_to_processed = processed_path 
        self.path_to_archived = archived_path 

    
    def load(self, records: List[Dict[str,Any]], partition_by:str="year_month") -> Dict[str, Any]:
        logger.info(f"=" * 60)
        logger.info(f"Loading cleaned data")
        if not records:
            raise LoadError(f"Not Records Founded")
        
        df = self._add_fileds(records) #nesesary for the folder retaiving saving
        
        #Write to parquet

        ym_uniques = df[partition_by].unique()

        loaded_files = []
        for ym_unique in ym_uniques:
            #identify and gruping partitions unique.
            ym_partition = df[df[partition_by] == ym_unique]

            #creating a path to open and do a atomic move with tem files
            ym_path = self.path_to_processed / str(ym_unique[0:4]) / str(self.month_names[int(str(ym_unique[5:7]).strip())])
            ym_path.mkdir(exist_ok=True, parents=True)
            
            with tempfile.NamedTemporaryFile(suffix=".parquet", dir= ym_path, delete=False) as f:
                temp_file = Path(f.name)#create a temp file to write in it.

                table = pa.Table.from_pandas(ym_partition)#create the parquet transform form pandas
                table = pq.write_table(table, temp_file)#write in the temp file

                final_file = ym_path / f"sales{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.parquet"
                
                #final atomic move
                shutil.move(str(temp_file), str(final_file))
                loaded_files.append(str(final_file))

            #implement the archiving once they get processed firs archived and then loaded
        logger.info(f"End of loading cleaned data")
        logger.info(f"=" * 60)

        return {
            "loaded": len(records),
            "files_loaded": loaded_files,
            "partitions": len(ym_uniques),
            "sucessful": True
        }

    def incremental_load(self):
        """
        Incremental load - only new/update records
        Pattern: Check if record existsbefore loading 
        """
        pass
    
    def archive(self, file:Path) -> Dict[str, Any]:
        """
        Moving all loaded and cleaned files to archived from raw to archive

        Args:
            files: Files to move them all to archived 
        """
        try:
            if file:
                shutil.move(file, self.path_to_archived)

            else: 
                "file not given"
        except Exception as e:
            print(f"error {e}")


    def _add_fileds(self, records) -> pd.DataFrame:
        """Adding fields needed for the recursive load of year and month"""

        df = pd.DataFrame(records)
        df['year'] = pd.to_datetime(df['date']).dt.year
        df['month'] = pd.to_datetime(df['date']).dt.month
        df['year_month'] = df['year'].astype(str) + "_" + df['month'].astype(str)
        
        return df
    

