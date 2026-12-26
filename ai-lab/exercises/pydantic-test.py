from typing import Literal

from pydantic import BaseModel
from pydantic import ValidationError
from pydantic import Field

class Order(BaseModel):
    id: int=0 # optional
    shipping_cost: int
    total_cost: int
    order_date: str
    shipping_date: str
    order_status: Literal['NEW','OUT_FOR_DELIVERY','SHIPPED']

class Product(BaseModel):
    id: int = Field(default=0)
    name: str
    price: float = Field(gt=0)


if __name__ == '__main__':
    try:
        wrong_order = Order(id='AAS',shipping_cost=100,total_cost=1000,order_date='2020-04-03',shipping_date='2020-04-03',order_status='NEW')

    except ValidationError as e:
        print("Validation failed:", e.errors()[0]['msg'])

    correct_order = Order(id=1, shipping_cost=100, total_cost=1000, order_date='2020-04-03', shipping_date='2020-04-03',
                          order_status='NEW')

    product = Product(id=1,name='Mouse',price= -5)
    print(correct_order.id)