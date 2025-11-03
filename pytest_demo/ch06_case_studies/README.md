# 第六章：實務案例研究

## 🎯 學習目標
- 掌握 Web 應用程式測試實務
- 學會資料處理應用的測試策略
- 了解微服務架構的測試方法

## 🌐 Web 應用程式測試

### 1. FastAPI 應用測試

#### 基本設定
```python
# src/main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI()

class User(BaseModel):
    id: Optional[int] = None
    name: str
    email: str
    age: int

# 記憶體資料庫模擬
users_db = []

@app.get("/")
def read_root():
    return {"message": "Hello World"}

@app.get("/users", response_model=List[User])
def get_users():
    return users_db

@app.post("/users", response_model=User)
def create_user(user: User):
    user.id = len(users_db) + 1
    users_db.append(user)
    return user

@app.get("/users/{user_id}", response_model=User)
def get_user(user_id: int):
    for user in users_db:
        if user.id == user_id:
            return user
    raise HTTPException(status_code=404, detail="User not found")
```

#### 測試設定
```python
# tests/test_main.py
import pytest
from fastapi.testclient import TestClient
from src.main import app, users_db

@pytest.fixture
def client():
    """測試客戶端"""
    with TestClient(app) as c:
        yield c

@pytest.fixture(autouse=True)
def clear_users_db():
    """每次測試前清空資料庫"""
    users_db.clear()
    yield
    users_db.clear()

def test_read_root(client):
    """測試根路徑"""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Hello World"}

def test_create_user(client):
    """測試建立使用者"""
    user_data = {
        "name": "Alice",
        "email": "alice@example.com",
        "age": 30
    }
    
    response = client.post("/users", json=user_data)
    assert response.status_code == 200
    
    data = response.json()
    assert data["id"] == 1
    assert data["name"] == "Alice"
    assert data["email"] == "alice@example.com"

def test_get_users(client):
    """測試獲取使用者列表"""
    # 先建立一個使用者
    client.post("/users", json={
        "name": "Bob",
        "email": "bob@example.com",
        "age": 25
    })
    
    response = client.get("/users")
    assert response.status_code == 200
    
    users = response.json()
    assert len(users) == 1
    assert users[0]["name"] == "Bob"

def test_get_user_not_found(client):
    """測試獲取不存在的使用者"""
    response = client.get("/users/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"
```

### 2. 資料庫整合測試

```python
# tests/test_database_integration.py
import pytest
import sqlite3
from contextlib import contextmanager

@contextmanager
def get_db_connection():
    """資料庫連接上下文管理器"""
    conn = sqlite3.connect(":memory:")
    try:
        yield conn
    finally:
        conn.close()

@pytest.fixture
def setup_database():
    """設定測試資料庫"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # 建立使用者表
        cursor.execute('''
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                age INTEGER
            )
        ''')
        
        # 建立訂單表
        cursor.execute('''
            CREATE TABLE orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                product_name TEXT,
                quantity INTEGER,
                total_price DECIMAL(10,2),
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        conn.commit()
        yield conn

def test_user_order_relationship(setup_database):
    """測試使用者與訂單關聯"""
    conn = setup_database
    cursor = conn.cursor()
    
    # 建立使用者
    cursor.execute(
        "INSERT INTO users (name, email, age) VALUES (?, ?, ?)",
        ("Alice", "alice@example.com", 30)
    )
    user_id = cursor.lastrowid
    
    # 建立訂單
    cursor.execute(
        "INSERT INTO orders (user_id, product_name, quantity, total_price) VALUES (?, ?, ?, ?)",
        (user_id, "Laptop", 1, 999.99)
    )
    
    conn.commit()
    
    # 查詢使用者的訂單
    cursor.execute('''
        SELECT u.name, o.product_name, o.total_price
        FROM users u
        JOIN orders o ON u.id = o.user_id
        WHERE u.id = ?
    ''', (user_id,))
    
    result = cursor.fetchone()
    assert result[0] == "Alice"
    assert result[1] == "Laptop"
    assert float(result[2]) == 999.99
```

## 📊 資料處理應用測試

### 1. 資料轉換測試

```python
# src/data_processor.py
import pandas as pd
from typing import Dict, List

class DataProcessor:
    """資料處理器"""
    
    def clean_user_data(self, raw_data: List[Dict]) -> pd.DataFrame:
        """清理使用者資料"""
        df = pd.DataFrame(raw_data)
        
        # 移除空值
        df = df.dropna()
        
        # 標準化電子郵件
        df['email'] = df['email'].str.lower().str.strip()
        
        # 年齡範圍驗證
        df = df[(df['age'] >= 0) & (df['age'] <= 120)]
        
        return df
    
    def aggregate_sales_data(self, sales_data: pd.DataFrame) -> Dict:
        """聚合銷售資料"""
        result = {
            'total_revenue': sales_data['amount'].sum(),
            'total_orders': len(sales_data),
            'average_order_value': sales_data['amount'].mean(),
            'top_products': sales_data.groupby('product')['amount'].sum().nlargest(5).to_dict()
        }
        return result

# tests/test_data_processor.py
import pytest
import pandas as pd
from src.data_processor import DataProcessor

@pytest.fixture
def processor():
    """資料處理器實例"""
    return DataProcessor()

@pytest.fixture
def raw_user_data():
    """原始使用者資料"""
    return [
        {"name": "Alice", "email": "ALICE@EXAMPLE.COM ", "age": 30},
        {"name": "Bob", "email": "bob@example.com", "age": 25},
        {"name": "Charlie", "email": "charlie@example.com", "age": None},  # 空值
        {"name": "David", "email": "david@example.com", "age": 150},  # 無效年齡
        {"name": "Eve", "email": "eve@example.com", "age": 28}
    ]

def test_clean_user_data(processor, raw_user_data):
    """測試使用者資料清理"""
    result = processor.clean_user_data(raw_user_data)
    
    # 檢查結果是 DataFrame
    assert isinstance(result, pd.DataFrame)
    
    # 檢查空值和無效資料被移除
    assert len(result) == 3  # Alice, Bob, Eve
    
    # 檢查電子郵件標準化
    assert result[result['name'] == 'Alice']['email'].iloc[0] == 'alice@example.com'
    
    # 檢查年齡範圍
    assert all(result['age'] <= 120)
    assert all(result['age'] >= 0)

@pytest.fixture
def sales_data():
    """銷售資料"""
    return pd.DataFrame([
        {"product": "Laptop", "amount": 999.99, "date": "2023-01-01"},
        {"product": "Mouse", "amount": 29.99, "date": "2023-01-02"},
        {"product": "Laptop", "amount": 1299.99, "date": "2023-01-03"},
        {"product": "Keyboard", "amount": 79.99, "date": "2023-01-04"},
        {"product": "Mouse", "amount": 29.99, "date": "2023-01-05"}
    ])

def test_aggregate_sales_data(processor, sales_data):
    """測試銷售資料聚合"""
    result = processor.aggregate_sales_data(sales_data)
    
    # 檢查結果結構
    required_keys = ['total_revenue', 'total_orders', 'average_order_value', 'top_products']
    assert all(key in result for key in required_keys)
    
    # 檢查計算結果
    assert result['total_revenue'] == pytest.approx(2439.95)
    assert result['total_orders'] == 5
    assert result['average_order_value'] == pytest.approx(487.99)
    
    # 檢查熱門商品
    assert 'Laptop' in result['top_products']
    assert result['top_products']['Laptop'] == pytest.approx(2299.98)
```

### 2. 資料驗證測試

```python
# src/validators.py
from typing import List, Dict
import re

class DataValidator:
    """資料驗證器"""
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """驗證電子郵件格式"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_phone(phone: str) -> bool:
        """驗證電話號碼"""
        # 簡化的電話號碼驗證
        pattern = r'^\+?1?-?\.?\s?\(?(\d{3})\)?[\s.-]?(\d{3})[\s.-]?(\d{4})$'
        return re.match(pattern, phone) is not None
    
    def validate_user_data(self, data: Dict) -> Dict:
        """驗證使用者資料"""
        errors = []
        
        # 必要欄位檢查
        required_fields = ['name', 'email', 'age']
        for field in required_fields:
            if field not in data or data[field] is None:
                errors.append(f"Missing required field: {field}")
        
        # 電子郵件格式檢查
        if 'email' in data and not self.validate_email(data['email']):
            errors.append("Invalid email format")
        
        # 年齡範圍檢查
        if 'age' in data:
            try:
                age = int(data['age'])
                if age < 0 or age > 120:
                    errors.append("Age must be between 0 and 120")
            except (ValueError, TypeError):
                errors.append("Age must be a valid number")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors
        }

# tests/test_validators.py
import pytest
from src.validators import DataValidator

@pytest.fixture
def validator():
    return DataValidator()

@pytest.mark.parametrize("email,expected", [
    ("test@example.com", True),
    ("user.name@domain.co.uk", True),
    ("invalid-email", False),
    ("@domain.com", False),
    ("test@", False),
    ("", False)
])
def test_validate_email(validator, email, expected):
    """參數化測試電子郵件驗證"""
    assert validator.validate_email(email) == expected

def test_validate_user_data_valid(validator):
    """測試有效的使用者資料"""
    data = {
        "name": "Alice",
        "email": "alice@example.com",
        "age": 30
    }
    
    result = validator.validate_user_data(data)
    assert result['valid'] is True
    assert len(result['errors']) == 0

def test_validate_user_data_invalid(validator):
    """測試無效的使用者資料"""
    data = {
        "name": "",
        "email": "invalid-email",
        "age": 150
    }
    
    result = validator.validate_user_data(data)
    assert result['valid'] is False
    assert "Invalid email format" in result['errors']
    assert "Age must be between 0 and 120" in result['errors']
```

## 🏗️ 微服務架構測試

### 1. 服務間通訊測試

```python
# src/user_service.py
import httpx
from typing import Optional, Dict

class UserService:
    """使用者服務"""
    
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.client = httpx.Client(base_url=base_url)
    
    async def get_user(self, user_id: int) -> Optional[Dict]:
        """獲取使用者資訊"""
        try:
            response = await self.client.get(f"/users/{user_id}")
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError:
            return None
    
    async def create_user(self, user_data: Dict) -> Dict:
        """建立使用者"""
        response = await self.client.post("/users", json=user_data)
        response.raise_for_status()
        return response.json()

class OrderService:
    """訂單服務"""
    
    def __init__(self, base_url: str, user_service: UserService):
        self.base_url = base_url
        self.client = httpx.Client(base_url=base_url)
        self.user_service = user_service
    
    async def create_order(self, user_id: int, items: list) -> Dict:
        """建立訂單"""
        # 驗證使用者存在
        user = await self.user_service.get_user(user_id)
        if not user:
            raise ValueError("User not found")
        
        order_data = {
            "user_id": user_id,
            "items": items,
            "total": sum(item["price"] * item["quantity"] for item in items)
        }
        
        response = await self.client.post("/orders", json=order_data)
        response.raise_for_status()
        return response.json()

# tests/test_microservices.py
import pytest
import httpx
from src.user_service import UserService, OrderService

@pytest.fixture
def user_service():
    """使用者服務實例"""
    return UserService("https://user-service.example.com")

@pytest.fixture  
def order_service(user_service):
    """訂單服務實例"""
    return OrderService("https://order-service.example.com", user_service)

@pytest.mark.asyncio
async def test_create_order_success(httpx_mock, order_service):
    """測試成功建立訂單"""
    # 模擬使用者服務回應
    httpx_mock.add_response(
        method="GET",
        url="https://user-service.example.com/users/1",
        json={"id": 1, "name": "Alice", "email": "alice@example.com"},
        status_code=200
    )
    
    # 模擬訂單服務回應
    httpx_mock.add_response(
        method="POST", 
        url="https://order-service.example.com/orders",
        json={"id": 1, "user_id": 1, "total": 99.99, "status": "created"},
        status_code=201
    )
    
    items = [{"name": "Product A", "price": 99.99, "quantity": 1}]
    result = await order_service.create_order(1, items)
    
    assert result["id"] == 1
    assert result["user_id"] == 1
    assert result["total"] == 99.99

@pytest.mark.asyncio
async def test_create_order_user_not_found(httpx_mock, order_service):
    """測試使用者不存在時的訂單建立"""
    # 模擬使用者不存在
    httpx_mock.add_response(
        method="GET",
        url="https://user-service.example.com/users/999",
        status_code=404
    )
    
    items = [{"name": "Product A", "price": 99.99, "quantity": 1}]
    
    with pytest.raises(ValueError, match="User not found"):
        await order_service.create_order(999, items)
```

### 2. 契約測試 (Contract Testing)

```python
# tests/test_contracts.py
"""契約測試 - 確保服務間介面一致性"""

import pytest
from pydantic import BaseModel, ValidationError
from typing import List, Optional

# 定義服務契約
class UserContract(BaseModel):
    """使用者服務契約"""
    id: int
    name: str
    email: str
    age: Optional[int] = None

class OrderContract(BaseModel):
    """訂單服務契約"""
    id: int
    user_id: int
    items: List[dict]
    total: float
    status: str

def test_user_service_contract():
    """測試使用者服務契約"""
    # 模擬服務回應
    response_data = {
        "id": 1,
        "name": "Alice",
        "email": "alice@example.com",
        "age": 30
    }
    
    # 驗證契約
    user = UserContract(**response_data)
    assert user.id == 1
    assert user.name == "Alice"
    assert user.email == "alice@example.com"

def test_user_service_contract_validation():
    """測試使用者服務契約驗證"""
    # 無效資料
    invalid_data = {
        "id": "not_an_integer",  # 應該是整數
        "name": "Alice",
        "email": "invalid-email"  # 無效電子郵件
    }
    
    with pytest.raises(ValidationError):
        UserContract(**invalid_data)

def test_order_service_contract():
    """測試訂單服務契約"""
    response_data = {
        "id": 1,
        "user_id": 1,
        "items": [{"name": "Product A", "price": 99.99}],
        "total": 99.99,
        "status": "created"
    }
    
    order = OrderContract(**response_data)
    assert order.id == 1
    assert order.user_id == 1
    assert len(order.items) == 1
```

## 📊 檢查點

完成本章學習後，您應該能夠：
- [ ] 測試 FastAPI Web 應用程式
- [ ] 進行資料庫整合測試
- [ ] 實作資料處理流程測試
- [ ] 測試微服務架構
- [ ] 使用契約測試確保服務介面一致性

## 🎓 課程總結

恭喜您完成 pytest 框架完全指南！您現在已經掌握：

### 核心技能
- ✅ pytest 基礎語法與測試撰寫
- ✅ Fixture 機制與參數化測試
- ✅ API 測試與模擬技巧
- ✅ 測試覆蓋率分析
- ✅ 自動化測試流程

### 實務應用
- ✅ Web 應用程式測試策略
- ✅ 資料處理應用測試
- ✅ 微服務架構測試
- ✅ CI/CD 整合

### 下一步建議
1. **實際專案實踐**：將所學技能應用到真實專案中
2. **持續學習**：關注 pytest 生態系統的新發展
3. **社群參與**：分享經驗，學習他人最佳實踐
4. **工具擴展**：探索更多測試相關工具和框架

---
**上一章**：[測試進階主題](../ch05_advanced_topics/)  
**附錄**：[常用插件與 TDD](../appendix/) 