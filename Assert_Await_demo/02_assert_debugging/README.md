# 📌 第二章：Assert 除錯應用

## 除錯策略

Assert 在除錯過程中的三大應用場景：

1. **前置條件檢查** - 函式執行前驗證輸入
2. **後置條件檢查** - 函式執行後驗證輸出
3. **不變條件檢查** - 迴圈或重要邏輯段中驗證狀態

## 💡 實用技巧

### 條件組合

```python
# 複合條件檢查
assert isinstance(data, dict) and "id" in data, "資料格式錯誤"

# 使用 all() 和 any()
assert all(x > 0 for x in numbers), "所有數字必須為正數"
```

### 類型與範圍檢查

```python
# 類型與值的雙重檢查
assert isinstance(age, int) and 0 <= age <= 150, f"年齡無效: {age}"

# 集合成員檢查
assert status in {"pending", "active", "inactive"}, f"無效狀態: {status}"
```

## 🔧 除錯模式

使用環境變數控制 assert 的詳細程度：

```python
import os
DEBUG = os.getenv("DEBUG", "false").lower() == "true"

if DEBUG:
    assert condition, f"詳細錯誤訊息: {variable_details}"
else:
    assert condition, "簡要錯誤訊息"
```

## 執行方式

```bash
python demo.py           # 正常模式
DEBUG=true python demo.py # 除錯模式
``` 