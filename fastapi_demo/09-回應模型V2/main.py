from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

class Item(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    tax: Optional[float] = 10.5

# 1️⃣ response_model_exclude_unset=True
# ➡️ 排除未設定的欄位（即沒有明確提供值的）
@app.get("/items/unset", response_model=Item, response_model_exclude_unset=True)
async def get_item_unset():
    return {
        "name": "A", 
        "price": 100.0 
        # 沒有設定 description 和 tax（即使 model 有預設值）
    }

# 2️⃣ response_model_exclude_defaults=True
# ➡️ 排除回傳內容中「等於預設值」的欄位
@app.get("/items/defaults", response_model=Item, response_model_exclude_defaults=True)
async def get_item_defaults():
    return {
        "name": "B",
        "price": 200.0,
        "tax": 10.5  # 雖有設定，但等於 model 預設值 → 被排除
    }

# 3️⃣ response_model_exclude_none=True
# ➡️ 排除值為 None 的欄位（即使有明確設定）
@app.get("/items/none", response_model=Item, response_model_exclude_none=True)
async def get_item_none():
    return {
        "name": "C",
        "price": 300.0,
        "description": None  # 明確給了 None，但會被排除
    }

# 4️⃣ response_model_include={"name", "price"}
# ➡️ 僅包含這些欄位
@app.get("/items/include", response_model=Item, response_model_include={"name", "price"})
async def get_item_include():
    return {
        "name": "D",
        "price": 400.0,
        "description": "hidden",
        "tax": 99.9
    }

# 5️⃣ response_model_exclude={"tax"}
# ➡️ 明確排除特定欄位
@app.get("/items/exclude", response_model=Item, response_model_exclude={"tax"})
async def get_item_exclude():
    return {
        "name": "E",
        "price": 500.0,
        "description": "visible",
        "tax": 123.4  # 被排除
    }



# | 選項                      | 行為說明             |
# | ----------------------- | ---------------- |
# | `exclude_unset=True`    | 沒有傳入的欄位不回傳       |
# | `exclude_defaults=True` | 等於預設值的欄位不回傳      |
# | `exclude_none=True`     | 值為 `None` 的欄位不回傳 |
# | `include={...}`         | 只回傳指定欄位          |
# | `exclude={...}`         | 不回傳指定欄位          |
