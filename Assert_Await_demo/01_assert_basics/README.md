# 📌 第一章：Assert 基礎語法

## 核心概念

`assert` 是 Python 內建的條件斷言工具，用於：
- 驗證程式執行過程中的假設條件
- 快速偵測邏輯錯誤
- 提升程式碼的可靠性

## 語法格式

```python
assert condition, "錯誤訊息"wwㄊ
```

## ✅ 基本範例

```python
# 檢查輸入參數
def divide(a: float, b: float) -> float:
    assert b != 0, "除數不能為零"
    return a / b

# 檢查數據範圍
def get_grade(score: int) -> str:
    assert 0 <= score <= 100, "分數必須在 0-100 之間"
    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    else:
        return "C"
```

## ⚠️ 重要提醒

1. **僅用於開發階段**：正式環境可能會被優化掉
2. **不能取代錯誤處理**：不要用來處理預期的異常情況
3. **效能考量**：頻繁的 assert 可能影響效能

## 執行方式

```bash
python demo.py
``` 