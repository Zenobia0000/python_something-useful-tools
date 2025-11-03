# 第一章：測試基礎與 pytest 簡介

## 🎯 學習目標
- 理解軟體測試的重要性與基本概念
- 認識 Python 測試框架生態系統
- 掌握 pytest 的核心優勢與特色

## 📖 理論基礎

### 1. 軟體測試的重要性

#### 為什麼需要測試？
- **確保程式正確性**：驗證程式是否按預期運作
- **提升程式穩定性**：及早發現並修復潛在問題
- **增強可維護性**：程式碼修改時快速驗證功能
- **建立信心**：對程式品質有客觀評估標準

#### 測試在軟體開發生命週期的角色
```
需求分析 → 設計 → 編碼 → 測試 → 部署 → 維護
                     ↑
               測試驅動開發 (TDD)
               先寫測試，再寫程式碼
```

### 2. Python 測試框架概述

#### unittest (內建框架)
```python
import unittest

class TestExample(unittest.TestCase):
    def test_addition(self):
        self.assertEqual(2 + 2, 4)
```

**特點**：
- Python 標準庫的一部分
- 基於 xUnit 架構
- 語法較為冗長

#### pytest (推薦框架)
```python
def test_addition():
    assert 2 + 2 == 4
```

**特點**：
- 語法簡潔直覺
- 功能強大且靈活
- 豐富的外掛生態系統

#### 其他框架比較
- **nose**：已停止維護，建議遷移至 pytest
- **doctest**：適合簡單的文件測試

### 3. pytest 核心特色

#### ✨ 簡潔直覺的語法
```python
# pytest 風格
def test_string_contains():
    text = "Hello, pytest!"
    assert "pytest" in text

# unittest 風格 (對比)
class TestString(unittest.TestCase):
    def test_string_contains(self):
        text = "Hello, pytest!"
        self.assertIn("pytest", text)
```

#### 🔍 自動測試發現機制
pytest 會自動尋找符合以下規則的測試：
- 檔案名稱以 `test_` 開頭或 `_test` 結尾
- 類別名稱以 `Test` 開頭
- 函式名稱以 `test_` 開頭

#### ⚡ 強大的 fixture 系統
```python
import pytest

@pytest.fixture
def sample_data():
    return {"name": "Alice", "age": 30}

def test_user_data(sample_data):
    assert sample_data["name"] == "Alice"
    assert sample_data["age"] == 30
```

#### 📊 參數化測試
```python
@pytest.mark.parametrize("input,expected", [
    (2, 4),
    (3, 9),
    (4, 16),
])
def test_square(input, expected):
    assert input ** 2 == expected
```

#### 📝 詳細的錯誤報告
pytest 提供詳細的失敗資訊，幫助快速定位問題：
```
FAILED test_example.py::test_addition - assert 2 + 2 == 5
E       assert 4 == 5
E        +  where 4 = (2 + 2)
```

#### 🔌 豐富的外掛生態系統
- **pytest-cov**：覆蓋率測試
- **pytest-httpx**：HTTP 請求模擬
- **pytest-mock**：模擬對象
- **pytest-xdist**：平行測試執行

## 💡 快速比較

| 特點 | unittest | pytest |
|------|----------|--------|
| 語法複雜度 | 高 | 低 |
| 測試發現 | 手動配置 | 自動發現 |
| 斷言語法 | self.assert* | assert |
| 外掛支援 | 有限 | 豐富 |
| 學習曲線 | 陡峭 | 平緩 |

## 🎮 實作練習

### 練習一：建立第一個測試檔案

建立 `test_basic.py`：
```python
def test_simple_math():
    """測試基本數學運算"""
    assert 2 + 2 == 4
    assert 10 - 5 == 5
    assert 3 * 4 == 12
    assert 8 / 2 == 4

def test_string_operations():
    """測試字串操作"""
    text = "Python Testing"
    assert len(text) == 14
    assert text.startswith("Python")
    assert text.endswith("Testing")
    assert "Test" in text
```

### 練習二：理解測試失敗

建立 `test_failures.py`：
```python
def test_intentional_failure():
    """故意失敗的測試，觀察錯誤訊息"""
    assert 2 + 2 == 5  # 這會失敗

def test_type_error():
    """型別錯誤測試"""
    result = "hello" + 5  # 這會產生 TypeError
    assert result == "hello5"
```

## 🔧 安裝與執行

```bash
# 安裝 pytest
pip install pytest

# 執行測試
pytest test_basic.py

# 詳細輸出
pytest -v test_basic.py

# 執行所有測試
pytest
```

## 📊 檢查點

完成本章學習後，您應該能夠：
- [ ] 說明軟體測試的重要性
- [ ] 比較不同 Python 測試框架的特點
- [ ] 識別 pytest 的核心優勢
- [ ] 建立簡單的 pytest 測試檔案
- [ ] 理解測試自動發現機制

## 📚 延伸閱讀

- [pytest 官方文檔](https://docs.pytest.org/)
- [Test-Driven Development with Python](https://www.obeythetestinggoat.com/)
- [Python Testing 101](https://realpython.com/python-testing/)

---
**下一章**：[pytest 環境設置與基本操作](../ch02_pytest_setup/) 