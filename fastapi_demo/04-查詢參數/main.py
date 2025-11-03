from typing import Union
from fastapi import FastAPI

app = FastAPI()

@app.get("/items/")
async def read_items(q: Union[str, None] = None, short: bool = False):
    results = {"items": [{"item_id": "Foo"}, {"item_id": "Bar"}]}
    if q:
        results["items"].append({"q": q})
    if not short:
        results["description"] = "This is a long description"
    return results
