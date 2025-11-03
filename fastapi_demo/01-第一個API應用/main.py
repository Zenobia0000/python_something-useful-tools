# main.py
from fastapi import FastAPI

# 創建 FastAPI 應用實例
app = FastAPI()

# 定義根路由
@app.get("/")
async def root():
    return {"message": "Hello, FastAPI!"}