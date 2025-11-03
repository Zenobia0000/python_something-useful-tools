# 📌 第五章：實務整合範例

## 整合應用

結合 `assert` 與 `await` 打造可靠且高效的實際應用程式。

## 🎯 應用場景

### Web API 開發
- 使用 `assert` 驗證輸入參數
- 使用 `await` 處理非同步請求
- 組合兩者實現可靠的 API 服務

### 資料處理管道
- Assert 確保數據品質
- Await 提升處理效率
- 錯誤處理與重試機制

### 微服務架構
- 服務間通信驗證
- 非同步任務調度
- 監控與日誌記錄

## 🔧 關鍵技術

| 技術組合 | 用途 | 範例 |
|---------|------|------|
| `assert` + 輸入驗證 | API 參數檢查 | 確保請求格式正確 |
| `await` + 重試機制 | 可靠的外部調用 | 網路請求重試 |
| 條件斷言 + 非同步流程 | 狀態驗證 | 確保處理順序 |
| 效能監控 + 資源限制 | 系統穩定性 | 防止資源耗盡 |

## 🏗️ 架構模式

### 三層驗證模式
```python
async def process_request(data):
    # 1. 輸入驗證 (assert)
    assert_valid_input(data)
    
    # 2. 非同步處理 (await)
    result = await async_processing(data)
    
    # 3. 輸出驗證 (assert)
    assert_valid_output(result)
    return result
```

## 執行方式

```bash
python demo.py           # 基本示範
python web_api_demo.py   # Web API 示範
``` 