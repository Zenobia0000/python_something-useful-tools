# 📌 第四章：非同步程式設計

## 進階概念

深入理解非同步程式設計的核心模式與最佳實踐。

## 🔧 主要工具

| 工具 | 用途 | 範例 |
|------|------|------|
| `asyncio.gather()` | 並發執行多個協程 | 同時處理多個請求 |
| `asyncio.create_task()` | 建立可調度的任務 | 背景任務執行 |
| `asyncio.wait_for()` | 設定超時限制 | 避免無限等待 |
| `asyncio.Queue` | 生產者-消費者模式 | 任務隊列管理 |
| `asyncio.Semaphore` | 限制並發數量 | 控制資源使用 |

## 🏗️ 設計模式

### 生產者-消費者模式
```python
async def producer(queue):
    for i in range(10):
        await queue.put(f"item-{i}")

async def consumer(queue):
    while True:
        item = await queue.get()
        # 處理項目
        queue.task_done()
```

### 並發限制模式
```python
semaphore = asyncio.Semaphore(5)  # 最多 5 個並發

async def limited_operation():
    async with semaphore:
        # 受限制的操作
        pass
```

## ⚡ 效能最佳化

1. **批次處理**：將小任務組合成批次
2. **連接池**：重用網路連接
3. **背景任務**：不阻塞主流程的處理
4. **快取機制**：避免重複計算

## 執行方式

```bash
python demo.py
``` 