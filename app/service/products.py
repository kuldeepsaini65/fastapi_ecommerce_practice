from pathlib import Path
from typing import List, Dict
import json
from schema.products import ProductsSchema




DATA_FILE = Path(__file__).parent.parent / 'data' / 'products.json'



def load_products():
    if not DATA_FILE.exists():
        return []
    
    with open(DATA_FILE, 'r', encoding='utf-8') as file:
        return json.load(file)
    

def save_products(product:List[Dict]):
    with open(DATA_FILE, 'w', encoding='utf-8') as file:
        json.dump(product, indent=2, fp=file, ensure_ascii=False)
        

def add_products(product:Dict) -> Dict:
    products = load_products()
    if any(p['sku'] == product['sku'] for p in products):
        raise ValueError('Product with this SKU already Exists')
    
    products.append(product)
    save_products(products)
    return product