from fastapi import FastAPI, HTTPException, Query
from service.products import *


app = FastAPI()

productss = ['apple', 'banana', 'mango']

@app.get('/')
def home():
    return {'items': productss}


@app.get('/products')
def products(name:str = Query(default=None, min_length=1, 
                            max_length=30, description="Search Item by its name"),
            sort_by_price:bool = Query(default=False, description='If need to sort then select true'),
            sort_by_price_order:str = Query(default='asc', min_length=3, max_length=4, description="(asc/desc) works only if sort_by_price is true"),
            limits:int = Query(default=10, ge=1, le=100),
            offset:int = Query(default=0, ge=0, description='Pagination offset')            
                            ):
    
    products  = load_products() 

    if name:
        products = [items for items in products
                    if name.lower() in items.get('name').strip().lower()
                    ]
    
    if sort_by_price:
        if sort_by_price_order not in ('asc', 'desc'):
            return HTTPException(status_code=400, detail="sort_by_price_order must be either 'asc' or 'desc'")
        
        reverse_order = sort_by_price_order == 'desc'
        products = sorted(products, key=lambda product: product.get('price', 0), reverse=reverse_order)

    if limits or offset:
        products = products[offset:offset + limits]
    
    return {
        'status_code' : 200,
        'total' : len(products),
        'offset' : offset,
        'items' : products
    }




    

    

            

                

