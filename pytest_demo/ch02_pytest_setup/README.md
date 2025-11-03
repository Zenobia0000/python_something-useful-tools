# 第二章：pytest 環境設置與基本操作

## 🎯 學習目標
- 掌握 pytest 的安裝與配置
- 撰寫並執行第一個測試
- 深入理解 assert 語句的使用技巧

## 🔧 安裝與設定

### 1. 安裝 pytest

#### 基本安裝
```bash
# 使用 pip 安裝 pytest
pip install pytest

# 驗證安裝
pytest --version
```

#### 完整安裝 (包含常用插件)
```bash
# 安裝核心測試套件
pip install pytest pytest-cov pytest-httpx pytest-mock

# 或使用 requirements.txt
pip install -r requirements.txt
```

建立 `requirements.txt`：
```txt
pytest>=7.0.0
pytest-cov>=4.0.0
pytest-httpx>=0.21.0
pytest-mock>=3.10.0
```

### 2. 基本配置

#### pytest.ini 配置檔案
在專案根目錄建立 `pytest.ini`：
```ini
[tool:pytest]
# 測試檔案路徑
testpaths = tests

# 最小版本要求
minversion = 7.0

# 測試執行選項
addopts = 
    -v                    # 詳細輸出
    --strict-markers      # 嚴格標記模式
    --tb=short           # 簡短錯誤追蹤
    --cov=src            # 覆蓋率測試
    --cov-report=term-missing

# 自定義標記
markers =
    slow: 標記運行緩慢的測試
    integration: 標記整合測試
    unit: 標記單元測試
```

#### pyproject.toml 配置 (現代方式)
```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
minversion = "7.0"
addopts = "-v --strict-markers --tb=short"
markers = [
    "slow: 標記運行緩慢的測試",
    "integration: 標記整合測試",
    "unit: 標記單元測試"
]
```

### 3. 驗證安裝與設定

```bash
# 顯示 pytest 資訊
pytest --help

# 列出所有標記
pytest --markers

# 檢查配置
pytest --collect-only
```

## 📝 撰寫第一個測試

### 1. 測試檔案命名規則

pytest 自動發現符合以下規則的測試：

#### 檔案命名
- `test_*.py` - 以 test_ 開頭
- `*_test.py` - 以 _test 結尾

#### 函式/類別命名
- `test_*()` - 函式以 test_ 開頭
- `Test*` - 類別以 Test 開頭（不含 `__init__` 方法）

### 2. 基本測試結構

建立 `test_calculator.py`：
```python
"""計算器功能測試範例"""

def add(a: int, b: int) -> int:
    """加法函式"""
    return a + b

def multiply(a: int, b: int) -> int:
    """乘法函式"""
    return a * b

def divide(a: int, b: int) -> float:
    """除法函式"""
    if b == 0:
        raise ValueError("除數不能為零")
    return a / b

# ===== 測試函式 =====

def test_add_positive_numbers():
    """測試正數加法"""
    result = add(2, 3)
    assert result == 5

def test_add_negative_numbers():
    """測試負數加法"""
    result = add(-2, -3)
    assert result == -5

def test_multiply_basic():
    """測試基本乘法"""
    result = multiply(4, 5)
    assert result == 20

def test_multiply_by_zero():
    """測試乘以零"""
    result = multiply(10, 0)
    assert result == 0

def test_divide_basic():
    """測試基本除法"""
    result = divide(10, 2)
    assert result == 5.0

def test_divide_by_zero():
    """測試除以零的例外處理"""
    import pytest
    
    with pytest.raises(ValueError, match="除數不能為零"):
        divide(10, 0)
```

### 3. 測試類別組織

```python
class TestCalculator:
    """計算器測試類別"""
    
    def test_addition(self):
        """測試加法功能"""
        assert add(1, 1) == 2
    
    def test_subtraction(self):
        """測試減法功能"""
        result = add(5, -3)  # 透過加法實現減法
        assert result == 2
    
    def setup_method(self):
        """每個測試方法執行前的設定"""
        self.test_data = [1, 2, 3, 4, 5]
    
    def teardown_method(self):
        """每個測試方法執行後的清理"""
        self.test_data = None
```

## ⚡ assert 語句深入解析

### 1. assert 基本語法

```python
def test_assert_basics():
    """assert 基本用法示範"""
    
    # 基本斷言
    assert True
    assert 1 == 1
    assert "hello" in "hello world"
    
    # 帶自訂錯誤訊息
    x = 10
    assert x > 5, f"期望 x > 5, 但實際 x = {x}"
    
    # 複合條件
    assert 1 < 2 < 3
    assert "a" in ["a", "b", "c"]
```

### 2. 與 if 條件判斷的差異

```python
def check_with_if(value):
    """使用 if 的條件檢查"""
    if value != 42:
        print("值不等於 42")
        return False
    return True

def check_with_assert(value):
    """使用 assert 的條件檢查"""
    assert value == 42, f"期望值為 42，實際為 {value}"
    return True

def test_comparison():
    """比較 if 與 assert 的差異"""
    
    # if 檢查：程式繼續執行
    result1 = check_with_if(30)
    print(f"if 檢查結果: {result1}")
    
    # assert 檢查：失敗時立即停止
    # check_with_assert(30)  # 這會拋出 AssertionError
```

### 3. pytest 中 assert 的增強功能

#### 詳細的失敗資訊
```python
def test_detailed_assertion_info():
    """pytest 提供詳細的斷言失敗資訊"""
    
    # 數值比較
    a, b = 10, 15
    assert a == b  # 失敗時顯示: assert 10 == 15
    
    # 列表比較
    list1 = [1, 2, 3]
    list2 = [1, 2, 4]
    assert list1 == list2  # 顯示詳細差異
    
    # 字典比較
    dict1 = {"name": "Alice", "age": 30}
    dict2 = {"name": "Alice", "age": 31}
    assert dict1 == dict2  # 顯示差異欄位
```

#### 字串比較
```python
def test_string_assertions():
    """字串相關的斷言"""
    text = "Hello, World!"
    
    # 內容檢查
    assert "World" in text
    assert text.startswith("Hello")
    assert text.endswith("!")
    
    # 長度檢查
    assert len(text) == 13
    
    # 大小寫
    assert text.upper() == "HELLO, WORLD!"
    assert text.lower() == "hello, world!"
```

### 4. 常見 assert 模式與最佳實踐

#### 數值比較
```python
import math

def test_numerical_assertions():
    """數值斷言最佳實踐"""
    
    # 整數比較
    assert 2 + 2 == 4
    assert 10 > 5
    assert 3 in [1, 2, 3, 4]
    
    # 浮點數比較（避免精度問題）
    result = 0.1 + 0.2
    assert abs(result - 0.3) < 1e-10  # 使用容差
    
    # 或使用 pytest.approx
    import pytest
    assert result == pytest.approx(0.3)
    assert math.pi == pytest.approx(3.14159, rel=1e-4)
```

#### 異常處理
```python
def test_exception_handling():
    """異常處理測試"""
    import pytest
    
    # 檢查特定異常
    with pytest.raises(ValueError):
        int("not_a_number")
    
    # 檢查異常訊息
    with pytest.raises(ValueError, match="invalid literal"):
        int("abc")
    
    # 檢查異常內容
    with pytest.raises(ZeroDivisionError) as exc_info:
        1 / 0
    assert "division by zero" in str(exc_info.value)
```

#### 集合操作
```python
def test_collection_assertions():
    """集合相關斷言"""
    data = [1, 2, 3, 4, 5]
    
    # 包含檢查
    assert 3 in data
    assert 6 not in data
    
    # 長度檢查
    assert len(data) == 5
    
    # 子集檢查
    subset = [2, 4]
    assert all(item in data for item in subset)
    
    # 空集合檢查
    empty_list = []
    assert not empty_list  # 空集合為 False
    assert len(empty_list) == 0
```

## 🏃‍♂️ 測試執行與結果解讀

### 1. 基本執行命令

```bash
# 執行所有測試
pytest

# 執行特定檔案
pytest test_calculator.py

# 執行特定函式
pytest test_calculator.py::test_add_positive_numbers

# 執行特定類別
pytest test_calculator.py::TestCalculator

# 詳細輸出
pytest -v

# 簡潔輸出
pytest -q
```

### 2. 結果解讀

```
======================== test session starts ========================
platform win32 -- Python 3.11.0, pytest-7.2.0
collected 3 items

test_calculator.py::test_add_positive_numbers PASSED     [ 33%]
test_calculator.py::test_multiply_basic PASSED           [ 66%]
test_calculator.py::test_divide_by_zero PASSED           [100%]

======================== 3 passed in 0.01s ========================
```

**符號說明**：
- `.` - 測試通過
- `F` - 測試失敗 (Failure)
- `E` - 測試錯誤 (Error)
- `s` - 測試跳過 (Skipped)
- `x` - 預期失敗 (xfail)

### 3. 失敗分析

```python
def test_intentional_failure():
    """故意失敗的測試"""
    actual = 2 + 2
    expected = 5
    assert actual == expected
```

執行結果：
```
FAILED test_example.py::test_intentional_failure - assert 4 == 5
E       assert 4 == 5
E        +  where 4 = (2 + 2)
```

## 🎮 實作練習

### 練習一：建立測試環境

1. 建立專案結構：
```
my_project/
├── src/
│   └── calculator.py
├── tests/
│   └── test_calculator.py
├── pytest.ini
└── requirements.txt
```

2. 實作計算器模組
3. 撰寫對應測試
4. 配置 pytest 設定

### 練習二：測試驅動開發實踐

```python
def test_password_validator():
    """密碼驗證測試 - 先寫測試"""
    
    # 測試密碼長度
    assert is_valid_password("12345678") == True
    assert is_valid_password("123") == False
    
    # 測試複雜度要求
    assert is_valid_password("Password123!") == True
    assert is_valid_password("password") == False
    
    # 現在實作 is_valid_password 函式
```

### 練習三：錯誤處理測試

```python
def test_file_operations():
    """檔案操作錯誤處理測試"""
    import pytest
    
    # 測試檔案不存在
    with pytest.raises(FileNotFoundError):
        with open("nonexistent.txt", "r") as f:
            content = f.read()
    
    # 測試權限錯誤
    # 實作對應的檔案操作函式
```

## 📊 檢查點

完成本章學習後，您應該能夠：
- [ ] 安裝並配置 pytest
- [ ] 理解測試檔案命名規則
- [ ] 撰寫基本的測試函式
- [ ] 熟練使用 assert 語句
- [ ] 執行測試並解讀結果
- [ ] 處理異常測試案例

## 🚀 下一步

接下來我們將學習更進階的測試技巧，包括：
- Fixture 機制
- 參數化測試
- 測試分組與標記

---
**上一章**：[測試基礎與 pytest 簡介](../ch01_testing_basics/)  
**下一章**：[進階測試技巧](../ch03_advanced_techniques/) 