from fastapi import FastAPI
from pydantic import BaseModel

class Item(BaseModel):
    name: str
    description: str = None
    price: float
    tax: float = None

class ItemOut(BaseModel):
    name: str
    price: float
    price_with_tax: float

app = FastAPI()

@app.post("/items/", response_model=ItemOut)
async def create_item(item: Item):
    return {
        "name": item.name,
        "price": item.price,
        "price_with_tax": item.price * 1.1
    }