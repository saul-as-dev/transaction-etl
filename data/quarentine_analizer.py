from pathlib import Path
import sys
from typing import Dict, List, Any

current_path = Path(__file__).parent.parent

if current_path not in sys.path:
    sys.path.insert(0, str(current_path))

from pipeline.common.quarentine import QuarentineManager

def remove_duplicates_ids(_list: List[Dict[str,Any]]) -> List[Dict[str,Any]]:
    uniques = set()
    list_uniques = []
    for x in _list:
        if str(x['original_row']['transaction_id']) in uniques:
            continue
        else:
            uniques.add(str(x['original_row']['transaction_id']))
            list_uniques.append(x)
    return list_uniques

quarentine_path = current_path / 'data' / 'quarentine'
quarentine = QuarentineManager(quarentine_path)

bad_records = quarentine.get_all_bad_records()

print(len(bad_records))



duplicates_removeed = remove_duplicates_ids(bad_records) 
print(len(duplicates_removeed))

for bad_record in duplicates_removeed[:10]:
    print(bad_record['errors']['region_error'])

print(str(duplicates_removeed[0]))



