# 附錄

## 📦 常用 pytest 插件

### 1. 核心插件

#### pytest-cov (覆蓋率測試)
```bash
pip install pytest-cov

# 使用方式
pytest --cov=src --cov-report=html
pytest --cov=src --cov-report=term-missing
pytest --cov=src --cov-fail-under=80
```

#### pytest-mock (模擬對象)
```python
pip install pytest-mock

def test_with_mock(mocker):
    """使用 pytest-mock"""
    mock_function = mocker.patch('module.function')
    mock_function.return_value = 'mocked result'
    
    result = call_function()
    assert result == 'mocked result'
    mock_function.assert_called_once()
```

#### pytest-httpx (HTTP 請求模擬)
```python
pip install pytest-httpx

def test_api_call(httpx_mock):
    """使用 pytest-httpx"""
    httpx_mock.add_response(
        url="https://api.example.com/data",
        json={"result": "success"}
    )
    
    response = httpx.get("https://api.example.com/data")
    assert response.json()["result"] == "success"
```

### 2. Web 框架插件

#### pytest-django
```bash
pip install pytest-django

# 使用方式
@pytest.mark.django_db
def test_model_creation():
    """Django 模型測試"""
    user = User.objects.create(name="Test User")
    assert user.name == "Test User"
```

#### pytest-flask
```python
pip install pytest-flask

@pytest.fixture
def app():
    """Flask 應用 fixture"""
    app = Flask(__name__)
    app.config['TESTING'] = True
    return app

def test_flask_route(client):
    """Flask 路由測試"""
    response = client.get('/')
    assert response.status_code == 200
```

### 3. 效能與並行插件

#### pytest-benchmark
```python
pip install pytest-benchmark

def test_performance(benchmark):
    """效能基準測試"""
    result = benchmark(expensive_function, arg1, arg2)
    assert result is not None
```

#### pytest-xdist (並行測試)
```bash
pip install pytest-xdist

# 並行執行測試
pytest -n auto  # 自動偵測核心數
pytest -n 4     # 使用 4 個進程
pytest --dist loadscope  # 按作用域分配
```

### 4. 報告與監控插件

#### pytest-html (HTML 報告)
```bash
pip install pytest-html

pytest --html=report.html --self-contained-html
```

#### pytest-json-report
```bash
pip install pytest-json-report

pytest --json-report --json-report-file=report.json
```

#### pytest-timeout (超時控制)
```python
pip install pytest-timeout

@pytest.mark.timeout(5)  # 5 秒超時
def test_slow_function():
    """可能很慢的測試"""
    time.sleep(3)
    assert True
```

## 🔄 測試驅動開發 (TDD) 實踐

### 1. TDD 基本流程

#### Red-Green-Refactor 循環
```python
# 步驟 1: Red - 寫一個失敗的測試
def test_calculate_tax():
    """測試稅金計算"""
    calculator = TaxCalculator()
    result = calculator.calculate_tax(100, 0.1)
    assert result == 10.0  # 此時會失敗，因為還沒實作

# 步驟 2: Green - 讓測試通過的最簡實作
class TaxCalculator:
    def calculate_tax(self, amount, rate):
        return amount * rate  # 最簡實作

# 步驟 3: Refactor - 重構改進
class TaxCalculator:
    def calculate_tax(self, amount: float, rate: float) -> float:
        """計算稅金"""
        if amount < 0:
            raise ValueError("金額不能為負數")
        if rate < 0 or rate > 1:
            raise ValueError("稅率必須在 0-1 之間")
        
        return round(amount * rate, 2)
```

### 2. TDD 實際案例

#### 案例：購物車系統
```python
# 第一輪：基本功能
def test_empty_cart():
    """測試空購物車"""
    cart = ShoppingCart()
    assert cart.total() == 0
    assert len(cart.items) == 0

class ShoppingCart:
    def __init__(self):
        self.items = []
    
    def total(self):
        return 0

# 第二輪：添加商品
def test_add_item():
    """測試添加商品"""
    cart = ShoppingCart()
    cart.add_item("Apple", 1.99, 2)
    
    assert len(cart.items) == 1
    assert cart.total() == 3.98

class ShoppingCart:
    def __init__(self):
        self.items = []
    
    def add_item(self, name, price, quantity):
        self.items.append({
            'name': name,
            'price': price,
            'quantity': quantity
        })
    
    def total(self):
        return sum(item['price'] * item['quantity'] for item in self.items)

# 第三輪：移除商品
def test_remove_item():
    """測試移除商品"""
    cart = ShoppingCart()
    cart.add_item("Apple", 1.99, 2)
    cart.add_item("Banana", 0.99, 3)
    
    cart.remove_item("Apple")
    
    assert len(cart.items) == 1
    assert cart.total() == 2.97

class ShoppingCart:
    # ... 之前的方法
    
    def remove_item(self, name):
        self.items = [item for item in self.items if item['name'] != name]
```

### 3. TDD 最佳實踐

#### 測試命名規範
```python
# ✅ 好的測試命名
def test_calculate_discount_for_premium_member():
    """測試計算高級會員折扣"""
    pass

def test_should_throw_exception_when_amount_is_negative():
    """當金額為負數時應該拋出異常"""
    pass

def test_given_empty_cart_when_calculate_total_then_return_zero():
    """給定空購物車，當計算總額時，應該返回零"""
    pass

# ❌ 不好的測試命名
def test_1():
    pass

def test_discount():
    pass

def test_exception():
    pass
```

#### 測試隔離與獨立性
```python
# ✅ 每個測試都是獨立的
@pytest.fixture
def clean_database():
    """清理資料庫"""
    # 設定乾淨的資料庫狀態
    yield
    # 清理

def test_create_user(clean_database):
    """測試建立使用者"""
    user = create_user("Alice")
    assert user.name == "Alice"

def test_update_user(clean_database):
    """測試更新使用者"""
    user = create_user("Bob")
    update_user(user.id, name="Robert")
    updated_user = get_user(user.id)
    assert updated_user.name == "Robert"
```

## ❓ 常見問題與解決方案

### 1. 測試執行速度優化

#### 問題：測試執行太慢
```python
# 解決方案 1: 使用適當的 fixture 作用域
@pytest.fixture(scope="module")  # 而不是 "function"
def expensive_setup():
    """昂貴的設定只執行一次"""
    return setup_expensive_resource()

# 解決方案 2: 並行執行
# pytest -n auto

# 解決方案 3: 跳過慢速測試
@pytest.mark.slow
def test_slow_operation():
    pass

# 執行時排除慢速測試
# pytest -m "not slow"
```

#### 問題：資料庫測試太慢
```python
# 解決方案：使用記憶體資料庫
@pytest.fixture
def fast_db():
    """快速的記憶體資料庫"""
    engine = create_engine("sqlite:///:memory:")
    # 設定表格
    return engine
```

### 2. 測試除錯技巧

#### 使用 pytest 除錯功能
```python
# 在測試失敗時進入除錯器
pytest --pdb

# 在特定測試中設定中斷點
def test_complex_logic():
    result = complex_calculation()
    import pdb; pdb.set_trace()  # 設定中斷點
    assert result > 0
```

#### 詳細的錯誤資訊
```python
# 使用描述性的斷言訊息
def test_user_validation():
    user_data = {"name": "Alice", "age": 17}
    is_valid = validate_user(user_data)
    
    assert is_valid, f"使用者驗證失敗: {user_data}"

# 使用 pytest.approx 進行浮點數比較
def test_calculation():
    result = 0.1 + 0.2
    assert result == pytest.approx(0.3), f"計算結果不正確: {result}"
```

### 3. 複雜依賴處理

#### 問題：複雜的外部依賴
```python
# 解決方案：使用依賴注入
class UserService:
    def __init__(self, database, email_service):
        self.database = database
        self.email_service = email_service
    
    def create_user(self, user_data):
        user = self.database.save(user_data)
        self.email_service.send_welcome_email(user.email)
        return user

# 測試時注入模擬依賴
def test_create_user():
    mock_db = Mock()
    mock_email = Mock()
    
    service = UserService(mock_db, mock_email)
    user_data = {"name": "Alice", "email": "alice@example.com"}
    
    service.create_user(user_data)
    
    mock_db.save.assert_called_once_with(user_data)
    mock_email.send_welcome_email.assert_called_once()
```

### 4. 測試資料管理

#### 問題：測試資料維護困難
```python
# 解決方案：使用工廠和建構器模式
class UserFactory:
    @staticmethod
    def create_user(**kwargs):
        default_data = {
            "name": "Default User",
            "email": "user@example.com",
            "age": 25
        }
        default_data.update(kwargs)
        return default_data

def test_adult_user():
    """測試成年使用者"""
    adult = UserFactory.create_user(age=30)
    assert is_adult(adult)

def test_minor_user():
    """測試未成年使用者"""
    minor = UserFactory.create_user(age=16)
    assert not is_adult(minor)
```

### 5. CI/CD 整合問題

#### 問題：CI 環境測試失敗
```python
# 解決方案：環境特定的配置
import os

@pytest.mark.skipif(
    os.getenv("CI") == "true",
    reason="跳過 CI 環境中的測試"
)
def test_local_only():
    """只在本地執行的測試"""
    pass

# 使用環境變數配置
DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL", 
    "sqlite:///:memory:"
)
```

## 📚 學習資源

### 官方文檔
- [pytest 官方文檔](https://docs.pytest.org/)
- [pytest 插件列表](https://plugincompat.herokuapp.com/)

### 推薦書籍
- "Test-Driven Development with Python" by Harry Percival
- "Effective Python Testing with pytest" by Brian Okken
- "Architecture Patterns with Python" by Harry Percival & Bob Gregory

### 線上資源
- [Real Python - pytest 教程](https://realpython.com/pytest-python-testing/)
- [pytest 官方教程](https://pytest-with-eric.com/)
- [Testing Best Practices](https://github.com/goldbergyoni/testing-best-practices)

## 🎯 總結

完成本課程後，您已經具備：

### 技術能力
- ✅ 熟練使用 pytest 框架
- ✅ 建立完整的測試策略
- ✅ 實作各種測試類型
- ✅ 自動化測試流程

### 實務技能
- ✅ TDD 開發流程
- ✅ 測試覆蓋率分析
- ✅ CI/CD 整合
- ✅ 問題除錯與解決

### 持續改進建議
1. **實際專案應用**：將所學應用到實際專案
2. **社群參與**：參與開源專案，學習最佳實踐
3. **工具探索**：持續學習新的測試工具和技術
4. **知識分享**：透過分享鞏固學習成果

**記住**：好的測試不僅是程式碼品質的保證，更是開發效率和團隊信心的基石！

---
**上一章**：[實務案例研究](../ch06_case_studies/)  
**回到首頁**：[課程總覽](../README.md) 