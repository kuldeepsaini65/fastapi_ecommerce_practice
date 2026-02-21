from uuid import UUID, uuid4
from pydantic import BaseModel, Field,AnyUrl, field_validator, model_validator, computed_field, EmailStr
from typing import Annotated, List, Literal, Optional
from datetime import datetime


class SellerSchema(BaseModel):
    seller_id : UUID
    name : Annotated[str, Field(min_length=3, max_length=50)]
    email : EmailStr
    website : AnyUrl

    @field_validator('email', mode='after')
    @classmethod
    def customer_email_domain_validator(cls, value:str):
        valid_domains = ['google.com', 'hpindia.com', 'kuldeepsaini.in']
        customer_domain = str(value).split('@')[-1].lower()
        if customer_domain not in valid_domains:
            raise ValueError('Domain of this email is not supported')
        
        return value


class DimensionsSchema(BaseModel):
    length : Annotated[float, Field(ge = 0)]
    width : Annotated[float, Field(ge = 0)]
    height : Annotated[float, Field(ge = 0)]

    @computed_field
    @property
    def volume_cm3(self) -> float:
        return round(self.length * self.width * self.height,2)

class ProductsSchema(BaseModel):
    id : Annotated[Optional[UUID], Field(description="ID is not Strictly Required")]
    sku : Annotated[str, Field(examples=['XIAO-497GB-048'])]
    name : Annotated[str, Field(min_length=3, max_length=100, description='Name of the Product')]
    description : Annotated[str, Field(examples=['Description of Product'])]
    stock : Annotated[int, Field( le=100, description='Stock Unit of the Products')]
    currency : Literal['INR'] = 'INR'
    price : Annotated[float, Field(default=0.0)]
    discount_percent : Annotated[float, Field(default=0.5, ge=0.1, le = 70)]
    brand : Annotated[str, Field(min_length=2, examples=['Apple', 'Samsung'])]
    category : Annotated[List[str], Field(min_length=1, max_length=10, examples=[['laptop','phone']])]
    tags : Annotated[Optional[List[str]],
            Field(default=None, max_length=10)]
    dimensions_cm : DimensionsSchema
    seller : SellerSchema
    image_url : Annotated[Optional[List[AnyUrl]], Field(default=None, max_length=3)]
    is_active : Annotated[bool, Field(default=False)]
    rating : Annotated[float, Field(default=4.2, ge=0, le=5)]
    created_at: datetime
    
    @field_validator('sku', mode='after')
    @classmethod
    def sku_validator(cls, value:str):
        a = value.split('-')
        if len(a[2]) < 3 or a[2].isdigit() == False:
            raise ValueError('Value of sku is not valid')
        
        underscore_count = value.count('-')
        if underscore_count <= 1 or underscore_count >= 3:
            raise ValueError('_ must be at least only 2 times ')
        
        return value
    
    @model_validator(mode='after')
    @classmethod
    def stock_is_active(cls, model:'ProductsSchema'):
        if model.stock == 0 and model.is_active == True:
            raise ValueError('If Stock is 0 then is_active must be logicaly False')
        return model
    
    @computed_field
    @property
    def discounted_price(self) -> float:
        return self.price * (1 - self.discount_percent / 100)

        




# Update Product Schema

class UpdateProductsSchema(BaseModel):
    id : Annotated[Optional[UUID], Field(default=None, description="ID is not Strictly Required")]
    sku : Annotated[Optional[str], Field(default=None, examples=['XIAO-497GB-048'])]
    name : Annotated[Optional[str], Field(default=None, min_length=3, max_length=100, description='Name of the Product')]
    description : Annotated[Optional[str], Field(default=None, examples=['Description of Product'])]
    stock : Annotated[Optional[int], Field(default=None, le=100, description='Stock Unit of the Products')]
    currency : Literal['INR'] = 'INR'
    price : Annotated[Optional[float], Field(default=None)]
    discount_percent : Annotated[Optional[float], Field(default=None, ge=0.1, le = 70)]
    brand : Annotated[Optional[str], Field(default=None,min_length=2, examples=['Apple', 'Samsung'])]
    category : Annotated[Optional[List[str]], Field(default=None,min_items=1, max_items=10, examples=[['laptop','phone']])]
    tags : Annotated[Optional[List[str]],
            Field(default=None, max_items=10)]
    dimensions_cm : Annotated[Optional[DimensionsSchema], Field(default=None)]
    seller : Annotated[Optional[SellerSchema], Field(default=None)]
    image_url : Annotated[Optional[List[AnyUrl]], Field(default=None, max_items=3)]
    is_active : Annotated[Optional[bool], Field(default=None)]
    rating : Annotated[Optional[float], Field(default=None, le=5)]
    created_at: Annotated[Optional[datetime], Field(default=None)]
    

