# 第四章：API 測試實務

## 🎯 學習目標
- 掌握 HTTP 請求測試的基本技能
- 學會使用 pytest-httpx 模擬 API 回應
- 建立完整的 API 測試策略

## 🌐 HTTP 請求測試基礎

### 1. 安裝必要套件

```bash
# 安裝 HTTP 客戶端與測試工具
pip install httpx pytest-httpx requests
```

### 2. 基本 HTTP 請求測試

#### 使用 httpx 發送請求
```python
import httpx
import pytest

def test_get_request_basic():
    """基本 GET 請求測試"""
    response = httpx.get("https://httpbin.org/get")
    
    # 驗證狀態碼
    assert response.status_code == 200
    
    # 驗證回應格式
    assert response.headers["content-type"] == "application/json"
    
    # 驗證回應內容
    data = response.json()
    assert "url" in data
    assert data["url"] == "https://httpbin.org/get"

def test_post_request_with_data():
    """POST 請求測試"""
    payload = {"name": "Alice", "age": 30}
    response = httpx.post("https://httpbin.org/post", json=payload)
    
    assert response.status_code == 200
    
    data = response.json()
    assert data["json"] == payload

def test_request_with_headers():
    """帶標頭的請求測試"""
    headers = {
        "Authorization": "Bearer test-token",
        "Content-Type": "application/json"
    }
    
    response = httpx.get("https://httpbin.org/headers", headers=headers)
    assert response.status_code == 200
    
    data = response.json()
    assert "Authorization" in data["headers"]
    assert data["headers"]["Authorization"] == "Bearer test-token"
```

#### 使用 requests 庫
```python
import requests

def test_requests_library():
    """使用 requests 庫進行測試"""
    response = requests.get("https://httpbin.org/get")
    
    assert response.status_code == 200
    assert response.ok  # 等同於 200 <= status_code < 400
    
    # 檢查回應時間
    assert response.elapsed.total_seconds() < 5.0
    
    # 檢查編碼
    assert response.encoding == "utf-8"
```

### 3. 處理不同 HTTP 狀態碼

```python
@pytest.mark.parametrize("status_code", [200, 201, 204, 400, 401, 404, 500])
def test_http_status_codes(status_code):
    """測試不同的 HTTP 狀態碼"""
    url = f"https://httpbin.org/status/{status_code}"
    response = httpx.get(url)
    
    assert response.status_code == status_code
    
    # 根據狀態碼進行不同的驗證
    if 200 <= status_code < 300:
        assert response.is_success
    elif 400 <= status_code < 500:
        assert response.is_client_error
    elif 500 <= status_code < 600:
        assert response.is_server_error

def test_error_handling():
    """測試錯誤處理"""
    # 測試 404 錯誤
    response = httpx.get("https://httpbin.org/status/404")
    assert response.status_code == 404
    assert not response.is_success
    
    # 測試超時處理
    with pytest.raises(httpx.TimeoutException):
        httpx.get("https://httpbin.org/delay/10", timeout=1.0)
```

### 4. 驗證 API 回應

#### JSON 回應驗證
```python
def test_json_response_validation():
    """JSON 回應驗證"""
    response = httpx.get("https://httpbin.org/json")
    assert response.status_code == 200
    
    data = response.json()
    
    # 驗證資料結構
    assert isinstance(data, dict)
    assert "slideshow" in data
    
    slideshow = data["slideshow"]
    assert "author" in slideshow
    assert "title" in slideshow
    assert isinstance(slideshow["slides"], list)

def test_response_schema():
    """回應結構描述驗證"""
    response = httpx.get("https://httpbin.org/get")
    data = response.json()
    
    # 必要欄位檢查
    required_fields = ["args", "headers", "origin", "url"]
    for field in required_fields:
        assert field in data, f"缺少必要欄位: {field}"
    
    # 資料型別檢查
    assert isinstance(data["args"], dict)
    assert isinstance(data["headers"], dict)
    assert isinstance(data["url"], str)
```

#### 自訂驗證函式
```python
def validate_user_response(data):
    """驗證使用者回應的自訂函式"""
    required_fields = ["id", "name", "email"]
    
    for field in required_fields:
        assert field in data, f"使用者資料缺少欄位: {field}"
    
    # 驗證資料型別
    assert isinstance(data["id"], int)
    assert isinstance(data["name"], str)
    assert isinstance(data["email"], str)
    
    # 驗證電子郵件格式
    assert "@" in data["email"]
    assert "." in data["email"]

def test_user_api_with_validation():
    """使用自訂驗證函式測試使用者 API"""
    # 這裡使用模擬資料，實際情況會請求真實 API
    mock_response = {
        "id": 1,
        "name": "Alice",
        "email": "alice@example.com"
    }
    
    validate_user_response(mock_response)
```

## 🎭 模擬 API 回應

### 1. pytest-httpx 插件介紹

#### 基本用法
```python
import httpx
import pytest

def test_mocked_get_request(httpx_mock):
    """模擬 GET 請求"""
    # 設定模擬回應
    httpx_mock.add_response(
        method="GET",
        url="https://api.example.com/users",
        json={"users": [{"id": 1, "name": "Alice"}]},
        status_code=200
    )
    
    # 發送請求
    response = httpx.get("https://api.example.com/users")
    
    # 驗證回應
    assert response.status_code == 200
    data = response.json()
    assert len(data["users"]) == 1
    assert data["users"][0]["name"] == "Alice"

def test_mocked_post_request(httpx_mock):
    """模擬 POST 請求"""
    # 設定模擬回應
    httpx_mock.add_response(
        method="POST",
        url="https://api.example.com/users",
        json={"id": 2, "name": "Bob", "created": True},
        status_code=201
    )
    
    # 發送 POST 請求
    payload = {"name": "Bob", "email": "bob@example.com"}
    response = httpx.post("https://api.example.com/users", json=payload)
    
    assert response.status_code == 201
    data = response.json()
    assert data["created"] is True
    assert data["name"] == "Bob"
```

### 2. 攔截 HTTP 請求

#### 模式匹配
```python
def test_url_pattern_matching(httpx_mock):
    """URL 模式匹配"""
    # 使用正規表達式匹配 URL
    httpx_mock.add_response(
        url=r"https://api\.example\.com/users/\d+",
        json={"id": 1, "name": "Alice"},
        status_code=200
    )
    
    # 測試不同的使用者 ID
    for user_id in [1, 42, 999]:
        response = httpx.get(f"https://api.example.com/users/{user_id}")
        assert response.status_code == 200
        assert response.json()["name"] == "Alice"

def test_query_parameter_matching(httpx_mock):
    """查詢參數匹配"""
    httpx_mock.add_response(
        method="GET",
        url="https://api.example.com/search",
        match_query_params={"q": "pytest", "limit": "10"},
        json={"results": [], "total": 0}
    )
    
    response = httpx.get("https://api.example.com/search?q=pytest&limit=10")
    assert response.status_code == 200
```

#### 請求內容驗證
```python
def test_request_content_validation(httpx_mock):
    """驗證請求內容"""
    def custom_matcher(request):
        """自訂請求匹配器"""
        if request.method != "POST":
            return False
        
        try:
            data = request.json()
            return "name" in data and len(data["name"]) > 0
        except:
            return False
    
    httpx_mock.add_response(
        method="POST",
        url="https://api.example.com/users",
        match=custom_matcher,
        json={"success": True},
        status_code=201
    )
    
    # 有效請求
    response = httpx.post("https://api.example.com/users", json={"name": "Alice"})
    assert response.status_code == 201
    
    # 無效請求會導致 httpx_mock 找不到匹配的回應
    with pytest.raises(httpx.ConnectError):
        httpx.post("https://api.example.com/users", json={"age": 30})
```

### 3. 模擬成功與失敗回應

#### 成功回應測試
```python
def test_successful_api_responses(httpx_mock):
    """測試成功的 API 回應"""
    # 模擬獲取使用者列表
    httpx_mock.add_response(
        method="GET",
        url="https://api.example.com/users",
        json={
            "users": [
                {"id": 1, "name": "Alice", "active": True},
                {"id": 2, "name": "Bob", "active": False}
            ],
            "total": 2,
            "page": 1
        },
        headers={"X-Total-Count": "2"}
    )
    
    response = httpx.get("https://api.example.com/users")
    assert response.status_code == 200
    
    data = response.json()
    assert data["total"] == 2
    assert len(data["users"]) == 2
    assert response.headers["X-Total-Count"] == "2"

def test_creation_response(httpx_mock):
    """測試建立資源的回應"""
    httpx_mock.add_response(
        method="POST",
        url="https://api.example.com/users",
        json={
            "id": 3,
            "name": "Charlie",
            "email": "charlie@example.com",
            "created_at": "2023-01-01T00:00:00Z"
        },
        status_code=201,
        headers={"Location": "/users/3"}
    )
    
    payload = {"name": "Charlie", "email": "charlie@example.com"}
    response = httpx.post("https://api.example.com/users", json=payload)
    
    assert response.status_code == 201
    assert response.headers["Location"] == "/users/3"
    
    data = response.json()
    assert data["id"] == 3
    assert data["name"] == "Charlie"
```

#### 錯誤回應測試
```python
def test_error_responses(httpx_mock):
    """測試錯誤回應"""
    # 模擬 404 錯誤
    httpx_mock.add_response(
        method="GET",
        url="https://api.example.com/users/999",
        json={"error": "User not found", "code": "USER_NOT_FOUND"},
        status_code=404
    )
    
    response = httpx.get("https://api.example.com/users/999")
    assert response.status_code == 404
    
    error_data = response.json()
    assert error_data["code"] == "USER_NOT_FOUND"

def test_validation_errors(httpx_mock):
    """測試驗證錯誤"""
    httpx_mock.add_response(
        method="POST",
        url="https://api.example.com/users",
        json={
            "error": "Validation failed",
            "details": {
                "email": ["Email is required"],
                "name": ["Name must be at least 2 characters"]
            }
        },
        status_code=422
    )
    
    # 發送無效資料
    invalid_payload = {"name": "A"}  # 缺少 email，name 太短
    response = httpx.post("https://api.example.com/users", json=invalid_payload)
    
    assert response.status_code == 422
    error_data = response.json()
    assert "details" in error_data
    assert "email" in error_data["details"]
    assert "name" in error_data["details"]

def test_server_errors(httpx_mock):
    """測試伺服器錯誤"""
    httpx_mock.add_response(
        method="GET",
        url="https://api.example.com/users",
        json={"error": "Internal server error"},
        status_code=500
    )
    
    response = httpx.get("https://api.example.com/users")
    assert response.status_code == 500
    assert not response.is_success
```

### 4. 測試異常處理機制

#### 網路錯誤模擬
```python
def test_network_errors(httpx_mock):
    """測試網路錯誤"""
    # 模擬連線錯誤
    httpx_mock.add_exception(
        httpx.ConnectError("Connection failed")
    )
    
    with pytest.raises(httpx.ConnectError):
        httpx.get("https://api.example.com/users")

def test_timeout_handling():
    """測試超時處理"""
    # 不使用 mock，測試真實的超時情況
    with pytest.raises(httpx.TimeoutException):
        httpx.get("https://httpbin.org/delay/5", timeout=1.0)

def test_retry_mechanism():
    """測試重試機制"""
    max_retries = 3
    
    for attempt in range(max_retries):
        try:
            response = httpx.get("https://httpbin.org/status/500", timeout=5.0)
            if response.status_code == 200:
                break
        except httpx.RequestError:
            if attempt == max_retries - 1:
                raise
            continue
    else:
        # 所有重試都失敗
        pytest.fail("所有重試嘗試都失敗")
```

## 🏆 API 測試最佳實踐

### 1. 測試隔離原則

#### 獨立的測試環境
```python
import pytest

@pytest.fixture
def api_client():
    """API 客戶端 fixture"""
    return httpx.Client(
        base_url="https://api.example.com",
        headers={"User-Agent": "pytest-test-client"},
        timeout=10.0
    )

@pytest.fixture
def auth_headers():
    """認證標頭"""
    return {"Authorization": "Bearer test-token-123"}

def test_isolated_api_call(httpx_mock, api_client, auth_headers):
    """隔離的 API 測試"""
    httpx_mock.add_response(
        method="GET",
        url="https://api.example.com/profile",
        json={"id": 1, "name": "Test User"},
        status_code=200
    )
    
    response = api_client.get("/profile", headers=auth_headers)
    assert response.status_code == 200
```

#### 清理測試資料
```python
@pytest.fixture
def clean_test_data():
    """提供乾淨的測試資料"""
    test_data = {"created_items": []}
    
    yield test_data
    
    # 清理在測試中建立的資料
    for item_id in test_data["created_items"]:
        # 在真實環境中，這裡會刪除測試資料
        print(f"清理測試項目: {item_id}")

def test_with_cleanup(httpx_mock, clean_test_data):
    """帶清理的測試"""
    # 模擬建立項目
    httpx_mock.add_response(
        method="POST",
        url="https://api.example.com/items",
        json={"id": 123, "name": "Test Item"},
        status_code=201
    )
    
    response = httpx.post("https://api.example.com/items", json={"name": "Test Item"})
    item_id = response.json()["id"]
    
    # 記錄需要清理的項目
    clean_test_data["created_items"].append(item_id)
    
    assert response.status_code == 201
```

### 2. 避免對真實伺服器的依賴

#### 環境變數配置
```python
import os

API_BASE_URL = os.getenv("API_BASE_URL", "https://api.example.com")
USE_MOCK = os.getenv("USE_MOCK", "true").lower() == "true"

def test_configurable_environment(httpx_mock):
    """可配置環境的測試"""
    if USE_MOCK:
        httpx_mock.add_response(
            url=f"{API_BASE_URL}/health",
            json={"status": "healthy"},
            status_code=200
        )
    
    response = httpx.get(f"{API_BASE_URL}/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

# 在 pytest.ini 或環境變數中設定
# API_BASE_URL=https://staging-api.example.com
# USE_MOCK=false
```

#### 測試配置管理
```python
@pytest.fixture
def test_config():
    """測試配置"""
    return {
        "api_base_url": "https://api.example.com",
        "timeout": 30,
        "max_retries": 3,
        "use_mock": True
    }

def create_api_client(config):
    """根據配置建立 API 客戶端"""
    return httpx.Client(
        base_url=config["api_base_url"],
        timeout=config["timeout"]
    )

def test_with_config(httpx_mock, test_config):
    """使用配置的測試"""
    client = create_api_client(test_config)
    
    if test_config["use_mock"]:
        httpx_mock.add_response(
            url=f"{test_config['api_base_url']}/users",
            json={"users": []},
            status_code=200
        )
    
    response = client.get("/users")
    assert response.status_code == 200
```

### 3. 提高測試速度與可靠性

#### 平行測試執行
```python
# 安裝 pytest-xdist
# pip install pytest-xdist

# 執行平行測試
# pytest -n auto  # 自動偵測 CPU 核心數
# pytest -n 4     # 使用 4 個進程
```

#### 測試分層策略
```python
@pytest.mark.unit
def test_data_validation():
    """快速的單元測試"""
    def validate_email(email):
        return "@" in email and "." in email
    
    assert validate_email("test@example.com") is True
    assert validate_email("invalid-email") is False

@pytest.mark.integration
def test_api_integration(httpx_mock):
    """整合測試"""
    httpx_mock.add_response(
        url="https://api.example.com/users",
        json={"users": []},
        status_code=200
    )
    
    response = httpx.get("https://api.example.com/users")
    assert response.status_code == 200

@pytest.mark.e2e
def test_end_to_end_flow():
    """端對端測試（較慢）"""
    # 完整的使用者流程測試
    pass

# 執行不同層級的測試
# pytest -m "unit"                    # 只執行單元測試
# pytest -m "unit or integration"     # 執行單元和整合測試
# pytest -m "not e2e"                 # 排除端對端測試
```

### 4. 測試覆蓋率考量

#### API 端點覆蓋
```python
# api_endpoints.py
API_ENDPOINTS = [
    ("GET", "/users", "獲取使用者列表"),
    ("POST", "/users", "建立新使用者"),
    ("GET", "/users/{id}", "獲取特定使用者"),
    ("PUT", "/users/{id}", "更新使用者"),
    ("DELETE", "/users/{id}", "刪除使用者"),
]

@pytest.mark.parametrize("method,endpoint,description", API_ENDPOINTS)
def test_api_endpoint_coverage(httpx_mock, method, endpoint, description):
    """API 端點覆蓋測試"""
    # 根據方法設定適當的回應
    if method == "GET":
        response_data = {"data": "mock_data"}
        status_code = 200
    elif method == "POST":
        response_data = {"id": 1, "created": True}
        status_code = 201
    elif method in ["PUT", "DELETE"]:
        response_data = {"success": True}
        status_code = 200 if method == "PUT" else 204
    
    # 處理路徑參數
    test_endpoint = endpoint.replace("{id}", "1")
    
    httpx_mock.add_response(
        method=method,
        url=f"https://api.example.com{test_endpoint}",
        json=response_data,
        status_code=status_code
    )
    
    # 發送請求
    if method == "GET":
        response = httpx.get(f"https://api.example.com{test_endpoint}")
    elif method == "POST":
        response = httpx.post(f"https://api.example.com{test_endpoint}", json={})
    elif method == "PUT":
        response = httpx.put(f"https://api.example.com{test_endpoint}", json={})
    elif method == "DELETE":
        response = httpx.delete(f"https://api.example.com{test_endpoint}")
    
    assert response.status_code == status_code
```

## 🎮 實作練習

### 練習一：建立使用者 API 測試套件

```python
class UserAPIClient:
    """使用者 API 客戶端"""
    
    def __init__(self, base_url: str, auth_token: str = None):
        self.base_url = base_url
        self.headers = {}
        if auth_token:
            self.headers["Authorization"] = f"Bearer {auth_token}"
    
    def get_users(self):
        """獲取使用者列表"""
        response = httpx.get(f"{self.base_url}/users", headers=self.headers)
        return response
    
    def create_user(self, user_data):
        """建立新使用者"""
        response = httpx.post(
            f"{self.base_url}/users", 
            json=user_data,
            headers=self.headers
        )
        return response
    
    def get_user(self, user_id):
        """獲取特定使用者"""
        response = httpx.get(f"{self.base_url}/users/{user_id}", headers=self.headers)
        return response

# 測試使用者 API 客戶端
@pytest.fixture
def user_api():
    """使用者 API 客戶端"""
    return UserAPIClient("https://api.example.com", "test-token")

def test_get_users(httpx_mock, user_api):
    """測試獲取使用者列表"""
    # 實作測試邏輯
    pass

def test_create_user(httpx_mock, user_api):
    """測試建立使用者"""
    # 實作測試邏輯
    pass
```

### 練習二：電商 API 測試案例

```python
# 電商 API 測試：商品、訂單、支付流程
def test_ecommerce_workflow(httpx_mock):
    """電商完整流程測試"""
    # 1. 獲取商品列表
    # 2. 添加商品到購物車
    # 3. 建立訂單
    # 4. 處理支付
    # 5. 確認訂單狀態
    pass
```

## 📊 檢查點

完成本章學習後，您應該能夠：
- [ ] 使用 httpx 發送 HTTP 請求
- [ ] 驗證 API 回應的內容和格式
- [ ] 使用 pytest-httpx 模擬 API 回應
- [ ] 處理各種 HTTP 狀態碼
- [ ] 測試異常處理機制
- [ ] 建立可維護的 API 測試套件

## 🚀 下一步

接下來我們將學習測試的進階主題，包括：
- 測試覆蓋率分析
- 測試資料管理
- 測試自動化與整合

---
**上一章**：[進階測試技巧](../ch03_advanced_techniques/)  
**下一章**：[測試進階主題](../ch05_advanced_topics/) 