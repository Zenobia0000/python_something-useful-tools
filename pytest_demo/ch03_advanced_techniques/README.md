# 第三章：進階測試技巧

## 🎯 學習目標
- 掌握 Fixture 機制的使用與設計
- 學會參數化測試的實作技巧
- 了解測試分組與標記策略

## ⚡ Fixture 機制深入應用

### 1. Fixture 基本概念

#### 什麼是 Fixture？
Fixture 是 pytest 的核心功能，用於：
- **準備測試資料**：為測試提供預設的資料或環境
- **資源管理**：建立和清理測試所需的資源
- **依賴注入**：將測試依賴透過參數注入測試函式

#### 基本 Fixture 定義

```python
import pytest

@pytest.fixture
def sample_user():
    """提供範例使用者資料"""
    return {
        "id": 1,
        "name": "Alice",
        "email": "alice@example.com",
        "age": 30
    }

def test_user_info(sample_user):
    """測試使用者資訊"""
    assert sample_user["name"] == "Alice"
    assert sample_user["age"] == 30
    assert "@" in sample_user["email"]
```

### 2. 使用 yield 進行測試前後處理

#### Setup 和 Teardown
```python
import tempfile
import os

@pytest.fixture
def temp_file():
    """建立臨時檔案，測試後自動清理"""
    # Setup: 建立臨時檔案
    with tempfile.NamedTemporaryFile(mode='w', delete=False) as f:
        f.write("測試資料內容")
        temp_path = f.name
    
    yield temp_path  # 提供檔案路徑給測試
    
    # Teardown: 清理臨時檔案
    if os.path.exists(temp_path):
        os.unlink(temp_path)

def test_file_operations(temp_file):
    """測試檔案操作"""
    # 檔案已經建立好了
    assert os.path.exists(temp_file)
    
    # 讀取檔案內容
    with open(temp_file, 'r') as f:
        content = f.read()
    
    assert "測試資料內容" in content
    # 測試結束後，檔案會自動被清理
```

#### 資料庫連線範例
```python
import sqlite3

@pytest.fixture
def db_connection():
    """建立測試資料庫連線"""
    # Setup: 建立記憶體資料庫
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    
    # 建立測試表格
    cursor.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE
        )
    """)
    
    # 插入測試資料
    cursor.execute(
        "INSERT INTO users (name, email) VALUES (?, ?)",
        ("Alice", "alice@example.com")
    )
    conn.commit()
    
    yield conn  # 提供連線給測試
    
    # Teardown: 關閉連線
    conn.close()

def test_database_query(db_connection):
    """測試資料庫查詢"""
    cursor = db_connection.cursor()
    cursor.execute("SELECT name, email FROM users WHERE id = 1")
    result = cursor.fetchone()
    
    assert result[0] == "Alice"
    assert result[1] == "alice@example.com"
```

### 3. Fixture 作用域 (Scope) 設定

#### 四種作用域
- **function** (預設)：每個測試函式執行一次
- **class**：每個測試類別執行一次
- **module**：每個模組執行一次  
- **session**：整個測試 session 執行一次

```python
@pytest.fixture(scope="function")
def function_fixture():
    """每個測試函式都會執行"""
    print("Function fixture setup")
    yield "function_data"
    print("Function fixture teardown")

@pytest.fixture(scope="class")
def class_fixture():
    """每個測試類別執行一次"""
    print("Class fixture setup")
    yield "class_data"
    print("Class fixture teardown")

@pytest.fixture(scope="module")
def module_fixture():
    """每個模組執行一次"""
    print("Module fixture setup")
    yield "module_data"
    print("Module fixture teardown")

@pytest.fixture(scope="session")
def session_fixture():
    """整個測試 session 執行一次"""
    print("Session fixture setup")
    yield "session_data"
    print("Session fixture teardown")

class TestFixtureScopes:
    def test_one(self, function_fixture, class_fixture):
        assert function_fixture == "function_data"
        assert class_fixture == "class_data"
    
    def test_two(self, function_fixture, class_fixture):
        assert function_fixture == "function_data"
        assert class_fixture == "class_data"
```

### 4. Fixture 參數化

```python
@pytest.fixture(params=["sqlite", "mysql", "postgresql"])
def database_type(request):
    """參數化資料庫類型"""
    return request.param

@pytest.fixture
def db_config(database_type):
    """根據資料庫類型提供配置"""
    configs = {
        "sqlite": {"driver": "sqlite3", "memory": True},
        "mysql": {"driver": "pymysql", "host": "localhost"},
        "postgresql": {"driver": "psycopg2", "host": "localhost"}
    }
    return configs[database_type]

def test_database_connection(db_config):
    """測試會針對每種資料庫類型執行"""
    assert "driver" in db_config
    # 此測試會執行 3 次，每次使用不同的資料庫配置
```

## 📊 參數化測試設計

### 1. @pytest.mark.parametrize 基本用法

#### 單參數測試
```python
@pytest.mark.parametrize("input", [1, 2, 3, 4, 5])
def test_is_positive(input):
    """測試正數判斷"""
    assert input > 0

@pytest.mark.parametrize("number", [0, -1, -5, -10])
def test_is_non_positive(number):
    """測試非正數"""
    assert number <= 0
```

#### 多參數測試
```python
@pytest.mark.parametrize("a,b,expected", [
    (2, 3, 5),
    (1, 4, 5), 
    (10, 5, 15),
    (-1, 1, 0),
    (0, 0, 0),
])
def test_addition(a, b, expected):
    """測試加法運算"""
    assert a + b == expected
```

#### 使用元組和字典
```python
# 使用具名參數
@pytest.mark.parametrize("input,expected", [
    pytest.param(2, 4, id="2的平方"),
    pytest.param(3, 9, id="3的平方"),
    pytest.param(4, 16, id="4的平方"),
])
def test_square(input, expected):
    """測試平方運算"""
    assert input ** 2 == expected

# 使用字典參數
test_data = [
    {"name": "Alice", "age": 30, "valid": True},
    {"name": "Bob", "age": 17, "valid": False},
    {"name": "Charlie", "age": 25, "valid": True},
]

@pytest.mark.parametrize("user_data", test_data)
def test_user_validation(user_data):
    """測試使用者驗證"""
    is_valid = user_data["age"] >= 18
    assert is_valid == user_data["valid"]
```

### 2. 多參數測試案例設計

#### 笛卡爾積測試
```python
@pytest.mark.parametrize("x", [1, 2])
@pytest.mark.parametrize("y", [3, 4])
def test_multiplication(x, y):
    """測試會執行 2×2=4 次"""
    result = x * y
    assert result > 0
    # 測試案例: (1,3), (1,4), (2,3), (2,4)
```

#### 複雜資料結構測試
```python
# 測試不同的 API 端點
api_test_cases = [
    ("GET", "/users", 200, {"users": []}),
    ("POST", "/users", 201, {"id": 1, "name": "Alice"}),
    ("GET", "/users/1", 200, {"id": 1, "name": "Alice"}),
    ("PUT", "/users/1", 200, {"id": 1, "name": "Bob"}),
    ("DELETE", "/users/1", 204, None),
]

@pytest.mark.parametrize("method,url,status_code,response_data", api_test_cases)
def test_api_endpoints(method, url, status_code, response_data):
    """測試不同 API 端點"""
    # 這裡會實作 API 請求邏輯
    assert status_code in [200, 201, 204]
    if response_data:
        assert isinstance(response_data, dict)
```

### 3. 參數化測試的最佳實踐

#### 測試資料外部化
```python
# test_data.py
CALCULATION_TEST_DATA = [
    (2, 3, 5, "基本加法"),
    (0, 0, 0, "零的加法"),
    (-1, 1, 0, "正負數相加"),
    (1.5, 2.5, 4.0, "小數加法"),
]

VALIDATION_TEST_DATA = [
    ("valid@email.com", True, "有效電子郵件"),
    ("invalid-email", False, "無效電子郵件"),
    ("", False, "空字串"),
    ("test@domain", False, "缺少頂級域名"),
]

# test_main.py
from test_data import CALCULATION_TEST_DATA, VALIDATION_TEST_DATA

@pytest.mark.parametrize("a,b,expected,description", CALCULATION_TEST_DATA)
def test_addition_with_description(a, b, expected, description):
    """使用描述性測試資料"""
    result = a + b
    assert result == expected, f"測試失敗: {description}"
```

#### 條件性跳過測試
```python
import sys

@pytest.mark.parametrize("platform,expected", [
    pytest.param("win32", "Windows", marks=pytest.mark.skipif(
        sys.platform != "win32", reason="Windows 專用測試"
    )),
    pytest.param("linux", "Linux", marks=pytest.mark.skipif(
        sys.platform != "linux", reason="Linux 專用測試"
    )),
])
def test_platform_specific(platform, expected):
    """平台特定測試"""
    assert sys.platform == platform
```

## 🏷️ 測試分組與標記策略

### 1. 使用 mark 標記測試

#### 基本標記
```python
import pytest

@pytest.mark.slow
def test_slow_operation():
    """標記為緩慢的測試"""
    import time
    time.sleep(2)
    assert True

@pytest.mark.integration
def test_database_integration():
    """標記為整合測試"""
    # 資料庫整合測試邏輯
    assert True

@pytest.mark.unit
def test_pure_function():
    """標記為單元測試"""
    def add(a, b):
        return a + b
    assert add(2, 3) == 5
```

#### 自訂標記
```python
# 在 pytest.ini 中定義
"""
[tool:pytest]
markers =
    slow: 標記運行緩慢的測試
    integration: 標記整合測試
    unit: 標記單元測試
    api: 標記 API 相關測試
    database: 標記資料庫相關測試
    smoke: 標記冒煙測試
"""

@pytest.mark.api
@pytest.mark.smoke
def test_api_health_check():
    """API 健康檢查 - 冒煙測試"""
    # 快速檢查 API 是否正常
    assert True

@pytest.mark.database
@pytest.mark.integration
def test_user_crud_operations():
    """使用者 CRUD 操作整合測試"""
    # 完整的 CRUD 測試
    assert True
```

### 2. 選擇性執行特定測試

#### 執行特定標記的測試
```bash
# 只執行單元測試
pytest -m "unit"

# 只執行整合測試
pytest -m "integration"

# 排除緩慢測試
pytest -m "not slow"

# 複合條件
pytest -m "unit and not slow"
pytest -m "integration or api"
```

#### 條件標記
```python
@pytest.mark.skipif(sys.version_info < (3, 8), reason="需要 Python 3.8+")
def test_walrus_operator():
    """測試海象運算子 (Python 3.8+)"""
    if (n := len("hello")) > 3:
        assert n == 5

@pytest.mark.xfail(reason="已知的 bug，預期失敗")
def test_known_bug():
    """已知問題的測試"""
    assert 2 + 2 == 5  # 預期失敗

@pytest.mark.parametrize("value", [1, 2, 3])
@pytest.mark.xfail(lambda value: value == 2, reason="值為 2 時失敗")
def test_conditional_xfail(value):
    """條件性預期失敗"""
    assert value != 2
```

### 3. 跳過測試與預期失敗

#### 動態跳過測試
```python
import requests

def test_external_api():
    """測試外部 API - 無網路時跳過"""
    try:
        response = requests.get("https://httpbin.org/get", timeout=5)
        assert response.status_code == 200
    except requests.ConnectionError:
        pytest.skip("無法連接到外部 API")

def test_database_connection():
    """測試資料庫連接 - 無資料庫時跳過"""
    db_available = check_database_availability()
    if not db_available:
        pytest.skip("資料庫不可用")
    
    # 資料庫測試邏輯
    assert True
```

#### 跳過整個模組或類別
```python
# 檔案開頭跳過整個模組
pytestmark = pytest.mark.skipif(
    sys.platform == "win32",
    reason="此模組不支援 Windows"
)

@pytest.mark.skipif(not has_docker(), reason="需要 Docker 環境")
class TestDockerIntegration:
    """Docker 整合測試類別"""
    
    def test_container_startup(self):
        assert True
    
    def test_container_networking(self):
        assert True
```

## 🎮 實作練習

### 練習一：建立使用者管理系統測試

```python
# user_manager.py
class User:
    def __init__(self, name: str, email: str, age: int):
        self.name = name
        self.email = email
        self.age = age
    
    def is_adult(self) -> bool:
        return self.age >= 18
    
    def is_valid_email(self) -> bool:
        return "@" in self.email and "." in self.email

class UserManager:
    def __init__(self):
        self.users = []
    
    def add_user(self, user: User) -> bool:
        if user.is_valid_email():
            self.users.append(user)
            return True
        return False
    
    def get_adult_users(self) -> list:
        return [user for user in self.users if user.is_adult()]

# test_user_manager.py
@pytest.fixture
def user_manager():
    """提供乾淨的使用者管理器實例"""
    return UserManager()

@pytest.fixture
def sample_users():
    """提供測試使用者資料"""
    return [
        User("Alice", "alice@example.com", 25),
        User("Bob", "bob@example.com", 17),
        User("Charlie", "charlie@example.com", 30),
    ]

def test_add_valid_user(user_manager):
    """測試添加有效使用者"""
    user = User("Test", "test@example.com", 20)
    result = user_manager.add_user(user)
    assert result is True
    assert len(user_manager.users) == 1

@pytest.mark.parametrize("name,email,age,expected", [
    ("Alice", "alice@example.com", 25, True),
    ("Bob", "invalid-email", 30, False),
    ("Charlie", "charlie@domain", 22, False),
])
def test_user_validation(user_manager, name, email, age, expected):
    """參數化測試使用者驗證"""
    user = User(name, email, age)
    result = user_manager.add_user(user)
    assert result == expected
```

### 練習二：API 測試框架

```python
@pytest.fixture(scope="session")
def api_client():
    """API 客戶端 - session 作用域"""
    # 初始化 API 客戶端
    yield "api_client_instance"
    # 清理連接

@pytest.fixture
def auth_headers():
    """提供認證標頭"""
    return {"Authorization": "Bearer test-token"}

@pytest.mark.api
@pytest.mark.smoke
class TestAPISmoke:
    """API 冒煙測試"""
    
    def test_health_check(self, api_client):
        """健康檢查"""
        assert api_client is not None
    
    @pytest.mark.parametrize("endpoint", ["/users", "/products", "/orders"])
    def test_endpoints_accessible(self, api_client, auth_headers, endpoint):
        """測試端點可存取性"""
        # 模擬 API 請求
        assert endpoint.startswith("/")
```

## 📊 檢查點

完成本章學習後，您應該能夠：
- [ ] 建立和使用各種類型的 fixture
- [ ] 理解 fixture 作用域的差異
- [ ] 實作參數化測試
- [ ] 使用標記組織測試
- [ ] 選擇性執行特定測試
- [ ] 處理測試跳過和預期失敗

## 🚀 下一步

接下來我們將學習 API 測試的實務技巧，包括：
- HTTP 請求測試
- 模擬 API 回應
- API 測試最佳實踐

---
**上一章**：[pytest 環境設置與基本操作](../ch02_pytest_setup/)  
**下一章**：[API 測試實務](../ch04_api_testing/) 