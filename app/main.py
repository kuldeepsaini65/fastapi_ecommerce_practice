from fastapi import( FastAPI, HTTPException, Query, Path,
 status, Depends, Request)
from schema.products import ProductsSchema,UpdateProductsSchema
from uuid import uuid4, UUID
from datetime import datetime
from service.products import (load_products, add_products,save_products,
update_product_by_id)
from typing import Dict, List

app = FastAPI()



# Middleware 
@app.middleware(middleware_type='http')
async def permission_checker(request:Request, call_next):
    print('calling before ')
    response = await call_next(request)
    print('calling after ')
    return response


def common_logic():
    a = 56 + 4
    return a


app = FastAPI()




@app.get('/')
def home(dep = Depends(common_logic)):
    print('hello this is home page')
    return {"user":'user', 'dep':dep}


@app.get('/products', response_model=Dict)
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



@app.get('/products/{product_id}',responses={
        404: {"description": "Product not found",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Product not found using id : 82869c4e-501a-4893-aa4e-f15f35d93769"
                        }
                    }
                },
            }
        },
    )
def get_product_by_id(
    product_id:str = Path(...,
    min_length=36, max_length=36,
    examples=['82869c4e-501a-4893-aa4e-f15f35d93769', '82869c4e-501a-4893-aa4e-f56x35d93769'])
    ):
    product = [item for item in load_products() if item.get('id') == product_id]
    print(product)
    if product_id and product:
        if len(product) == 1:
            return product[0]
        else:
            return product
    else:
        raise HTTPException(status_code=404, detail=f'Product not found using id : {product_id}')



@app.post('/products')
def add_new_product(product:ProductsSchema):
    product_dict = product.model_dump(mode='json')
    product_dict['id'] = str(uuid4())
    product_dict['created_at'] = datetime.utcnow().isoformat() + 'Z'

    add_products(product_dict)
    return product



@app.delete('/products/{id}')
def delete_product(id: UUID = Path(...,  description="UUID of the Product")):
    products = load_products()

    for idx, product in enumerate(products):
        if product["id"] == str(id):
            deleted_product = products.pop(idx)
            save_products(products)

            return {
                "message": "Product deleted successfully",
                "data": deleted_product
            }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"Product not found with id {id}"
    )


@app.put('/product/{id}')
def update_product(id:UUID = Path(..., description="UUID of Product"), payload:UpdateProductsSchema = None):
    update_product = update_product_by_id(id, data=payload.model_dump(mode='json',exclude_unset=True))
    return {
        "statusCode" : status.HTTP_200_OK,
        "data" : update_product
        }
