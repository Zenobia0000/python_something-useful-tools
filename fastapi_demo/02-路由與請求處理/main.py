from fastapi import FastAPI
from pydantic import BaseModel
from typing import Dict

app = FastAPI()

# 假資料庫
fake_db: Dict[int, str] = {
    1: "Item 1",
    2: "Item 2",
}

# 請求用模型
class Item(BaseModel):
    name: str

# 取得所有項目
@app.get("/items")
async def read_items():
    return [{"id": k, "name": v} for k, v in fake_db.items()]

# 新增一筆項目
@app.post("/items")
async def create_item(item: Item):
    new_id = max(fake_db.keys(), default=0) + 1
    fake_db[new_id] = item.name
    return {"id": new_id, "name": item.name}

# 更新某項目
@app.put("/items/{item_id}")
async def update_item(item_id: int, item: Item):
    if item_id not in fake_db:
        return {"error": "Item not found"}
    fake_db[item_id] = item.name
    return {"id": item_id, "name": item.name, "status": "updated"}

# 刪除某項目
@app.delete("/items/{item_id}")
async def delete_item(item_id: int):
    if item_id not in fake_db:
        return {"error": "Item not found"}
    deleted = fake_db.pop(item_id)
    return {"id": item_id, "deleted": deleted}


