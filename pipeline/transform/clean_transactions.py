from typing import List, Dict, Any, Generator, Tuple
from pipeline.common.quarentine import QuarentineManager
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime
from pathlib import Path
import pandas as pd
import logging
import csv
import copy

"""
Fields:
'transaction_id', 'date', 'timestamp', 'customer', 
'product_name', 'category', 'quantity', 
'unit_price', 'total_amount', 'region', 'is_valid'

Rules:
- Customer name cannot be empty.                    *Sales* - **MEDIUM** 
- Unit price must be > 0.                           *Finance* - **CRITICAL**
- Reegion must be one of [North,West,South,East].   *Sales* - **MEDIUM** 
- Transaction data cannot be in future.             *Operations* - **HIGH** 
- Total must by equal quantity x unit price.         *Finace* - **CRITICAL** 

"""
logger = logging.getLogger(__name__)


class TransactionCleaner:
    regions  = ["North","West","South","East"]
    _regions_lower = [x.lower() for x in regions]
    logger = logging.getLogger(__name__)
    quaretine = QuarentineManager(Path("data/quarentine"))

    def __init__(self, quarentine_dir=Path):
        self.quarentine_path = quarentine_dir
        self.quarentine_path.mkdir(exist_ok=True, parents=True)
        self.metrics = {
            "processed":0,
            "passed":0,
            "quarentine":0
        }

    def clean(self, raw_data:Generator[Any,Any,Any]) -> List[Dict[str, Any]]:
        #clean the raw data tandarisation
        all_valid = []
        for chunk in raw_data:
            
            standarised_chunk = self._chunk_standarisation(chunk)

            valid_chunks, bad_chunks, error_chunks = self._validate(standarised_chunk)
                
            all_valid.extend(valid_chunks)
                
            bad_rows = copy.deepcopy(bad_chunks)
            error_rows = copy.deepcopy(error_chunks)
            
            json_bad_row = []
            for row in bad_rows:
                bad_row = {
                    'transaction_id': str(row.get('transaction_id')), 
                    'date': datetime.strftime(row.get('date', '1970-01-01'), "%Y-%m-%d"), 
                    'timestamp': datetime.strftime(row.get('timestamp', '1970-01-01T00:00:00'), "%Y-%m-%d %H:%M:%S"), 
                    'customer': str(row.get('customer', '')).strip().title(), 
                    'product_name': str(row.get('product_name', '')).strip().title(), 
                    'category': str(row.get('category', 'unknown')).lower(), 
                    'quantity': str(row.get('quantity')), 
                    'unit_price': str(row.get('unit_price')), 
                    'total_amount': str(row.get('total_amount')), 
                    'region': str(row.get('region', 'unknown')).strip().title(),
                    'is_valid': str(row.get('is_valid', 'False')).lower() == 'true'
                }
                json_bad_row.append(bad_row)

            self.quaretine.save_bad_records(json_bad_row, "dara/raw/", error_rows)
        
        logger.info(f"=" * 60)
        logger.info(f"Cleaning raw data")
        self._report_metrics()
        logger.warning(f"saving {len(json_bad_row)} bad records to {self.quarentine_path}")
        logger.info(f"End of cleaning raw data")
        logger.info(f"=" * 60)
        return all_valid
    
    
    def _chunk_standarisation(self, chunk:List[Dict[str,Any]]=None) ->List[Dict[str,Any]]:
        clean_chunk = []

        for row in chunk:
            #prcessed data
            self.metrics['processed'] += 1

            #decimal hndeling
            quantity = Decimal(str(row.get('quantity', 0)))
            unit_price = Decimal(str(row.get('unit_price', 0)))
            total_amount = Decimal(str(row.get('total_amount', 0)))

            #aplying the standarisation for all  row's fileds
            clean_row = {
                'transaction_id': int(row.get('transaction_id')), 
                'date': datetime.fromisoformat(row.get('date', '1970-01-01')[:10]).date(), 
                'timestamp': datetime.fromisoformat(row.get('timestamp', '1970-01-01T00:00:00')), 
                'customer': str(row.get('customer', '')).strip().title(), 
                'product_name': str(row.get('product_name', '')).strip().title(), 
                'category': str(row.get('category', 'unknown')).lower(), 
                'quantity': quantity, 
                'unit_price': unit_price, 
                'total_amount': total_amount, 
                'region': str(row.get('region', 'unknown')).strip().title(),
                'is_valid': str(row.get('is_valid', 'False')).lower() == 'true'
            }
            
            clean_chunk.append(clean_row)

        return clean_chunk


    def _validate(self, standar_chunk:List[Dict[str,Any]]) -> Tuple[List[Dict], List[Dict]]:
        #applaing rules for validation
        valid = [] 
        bad_rows = [] 
        errors_rows = []

        for row in standar_chunk:
            errors = {}
            #Aplying Rules

            #Names can not by empty
            if not row['customer']:
                errors['customer_error'] = f"Empty customer name"
            
            #Unit price most be > 0
            if row['unit_price'] <= 0:
                errors['unit_price_error'] = f"Invalid price {row['unit_price']}"
            
            #Region must be standarised
            if str(row['region']).lower() not in self._regions_lower:
                errors['region_error'] = f"Invalid region {row['region']}"

            #transactions can not be from the fututre
            if row['date'] > datetime.now().date():
                errors['date_error'] = f"future date or {row['date']}"

            #Total amount most be equal to unit_prize * quantity
            if not row['unit_price']: 
                errors['unit_price'] = f"unit_price not valid"
            if not row['quantity']:
                errors['quantity'] = f"quantity not valid"
            if not row['total_amount']:
                errors['total_amount'] = f"total_amount not valid"
            
            expected_total = row['quantity'] * row['unit_price']
            if abs(row['total_amount'] - expected_total) > Decimal(0.01):
                errors['total_mismatch'] = f"expected total {expected_total:.5f} got {row['total_amount']:.5f}"
            
            if abs(expected_total - row['total_amount']) > Decimal(0.01):
                errors['total_mismatch'] = f"expected total {expected_total:.5f} got {row['total_amount']:.5f}"

            if errors:
                self.metrics['quarentine'] += 1
                bad_rows.append(row)
                errors_rows.append(errors)

            else:
                self.metrics['passed'] += 1
                valid.append(row)
            
        return valid, bad_rows, errors_rows
        

    def _quarentine(self, bad_chunk):
        #sending bad rwcords to cuarentine
        time_now = datetime.now()
        current_quarentine_time = self.quarentine_path / str(time_now.year) / str(time_now.month)
        Path(current_quarentine_time).mkdir(exist_ok=True, parents=True)

        quarentine_file =  current_quarentine_time / "bad_records_quarentine.csv"
        quarentine_chunk = []
        
        for error_row in bad_chunk:
            current_cuarentine = {
                "row": error_row['bad_row'],
                "errors": error_row['errors'],
                "timestamp": datetime.now().strftime("%Y-%m-%d")
            }
            quarentine_chunk.append(current_cuarentine)

        with open(quarentine_file, "w", encoding="utf-8", newline='') as f:
            fields = ["row","errors","timestamp"]
            writer = csv.DictWriter(f, fieldnames = fields)
            writer.writeheader()
            writer.writerows(quarentine_chunk)


    def _report_metrics(self):
        #reporting metrics for that file
        logger.info(f"""
            Transfomation Completed:
            -Processed: {self.metrics['processed']}
            -Passed: {self.metrics['passed']}
            -Quarentine: {self.metrics['quarentine']}
            -Sucess Rate: {(self.metrics['passed'] / self.metrics['processed']) * 100:.1f}%  
            """)
        

