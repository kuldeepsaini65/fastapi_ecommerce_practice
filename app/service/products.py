from pathlib import Path
from typing import List, Dict
import json


DATA_FILE = Path(__file__).parent.parent / 'data' / 'products.json'

def load_products():
    if not DATA_FILE.exists():
        return []
    
    with open(DATA_FILE, 'r', encoding='utf-8') as file:
        return json.load(file)
        
