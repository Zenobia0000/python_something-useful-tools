# 第五章：測試進階主題

## 🎯 學習目標
- 掌握測試覆蓋率分析與報告生成
- 建立有效的測試資料管理策略
- 實作測試自動化與整合流程

## 📊 測試覆蓋率分析

### 1. 安裝與設定 pytest-cov

```bash
# 安裝覆蓋率測試套件
pip install pytest-cov coverage

# 基本覆蓋率測試
pytest --cov=src tests/

# 生成 HTML 報告
pytest --cov=src --cov-report=html tests/

# 生成詳細的終端報告
pytest --cov=src --cov-report=term-missing tests/
```

### 2. 配置覆蓋率設定

#### pytest.ini 配置
```ini
[tool:pytest]
addopts = 
    --cov=src
    --cov-report=term-missing
    --cov-report=html:htmlcov
    --cov-fail-under=80

# 覆蓋率配置
[coverage:run]
source = src
omit = 
    */tests/*
    */venv/*
    */virtualenv/*
    setup.py
    conftest.py

[coverage:report]
exclude_lines =
    pragma: no cover
    def __repr__
    raise AssertionError
    raise NotImplementedError
    if __name__ == .__main__.:
```

#### .coveragerc 檔案
```ini
[run]
source = src
omit = 
    */tests/*
    */migrations/*
    */venv/*
    manage.py
    setup.py

[report]
# 設定最低覆蓋率門檻
fail_under = 80

# 排除特定程式碼行
exclude_lines =
    pragma: no cover
    def __repr__
    raise AssertionError
    raise NotImplementedError
    if 0:
    if __name__ == .__main__.:

[html]
directory = htmlcov
```

### 3. 解讀覆蓋率報告

#### 終端報告解讀
```
Name                 Stmts   Miss  Cover   Missing
--------------------------------------------------
src/calculator.py       20      2    90%   45-46
src/user.py             15      3    80%   23, 28-29
src/utils.py            10      0   100%
--------------------------------------------------
TOTAL                   45      5    89%
```

**重要指標**：
- **Stmts**：程式碼總行數
- **Miss**：未被測試覆蓋的行數
- **Cover**：覆蓋率百分比
- **Missing**：具體未覆蓋的行號

#### HTML 報告分析
```python
def test_coverage_example():
    """覆蓋率測試範例"""
    # 建立測試檔案結構
    # src/
    #   calculator.py
    #   user.py
    #   utils.py
    # tests/
    #   test_calculator.py
    #   test_user.py
    
    pass

# 執行後查看 htmlcov/index.html
# 可以看到：
# - 整體覆蓋率統計
# - 各檔案覆蓋率詳情  
# - 未覆蓋的程式碼行會以紅色標示
```

### 4. 提升覆蓋率的策略

#### 識別未覆蓋的分支
```python
# src/validator.py
def validate_age(age):
    """年齡驗證函式"""
    if age < 0:
        raise ValueError("年齡不能為負數")  # 需要測試
    elif age > 150:
        raise ValueError("年齡不能超過 150")  # 需要測試
    elif age < 18:
        return False  # 需要測試
    else:
        return True   # 需要測試

# test_validator.py - 完整覆蓋測試
import pytest
from src.validator import validate_age

def test_validate_age_negative():
    """測試負數年齡"""
    with pytest.raises(ValueError, match="年齡不能為負數"):
        validate_age(-1)

def test_validate_age_too_old():
    """測試年齡過大"""
    with pytest.raises(ValueError, match="年齡不能超過 150"):
        validate_age(151)

def test_validate_age_minor():
    """測試未成年"""
    assert validate_age(17) is False

def test_validate_age_adult():
    """測試成年人"""
    assert validate_age(18) is True
    assert validate_age(25) is True
```

#### 測試邊界條件
```python
def test_boundary_conditions():
    """邊界條件測試"""
    # 邊界值測試
    assert validate_age(0) is False   # 最小有效值
    assert validate_age(17) is False  # 成年邊界-1
    assert validate_age(18) is True   # 成年邊界
    assert validate_age(150) is True  # 最大有效值
    
    # 邊界錯誤測試
    with pytest.raises(ValueError):
        validate_age(-1)   # 最小值-1
    with pytest.raises(ValueError):
        validate_age(151)  # 最大值+1
```

### 5. 覆蓋率最佳實踐

#### 設定合理的覆蓋率目標
```python
# 不同類型程式碼的覆蓋率目標
COVERAGE_TARGETS = {
    "核心業務邏輯": 95,      # 高風險，需要高覆蓋率
    "工具函式": 90,          # 重要但較穩定
    "配置代碼": 80,          # 相對簡單
    "UI 代碼": 70,           # 較難測試
}

def test_coverage_by_module():
    """模組別覆蓋率檢查"""
    # 可以為不同模組設定不同的覆蓋率要求
    pass
```

#### 品質優於數量
```python
def test_meaningful_coverage():
    """有意義的測試覆蓋"""
    # ❌ 只為了提升覆蓋率的無意義測試
    def useless_test():
        result = some_function()
        assert result is not None  # 這不是好的測試
    
    # ✅ 有意義的功能測試
    def meaningful_test():
        input_data = {"name": "Alice", "age": 30}
        result = process_user_data(input_data)
        
        # 驗證具體的業務邏輯
        assert result["processed"] is True
        assert result["category"] == "adult"
        assert "welcome_message" in result
```

## 🗃️ 測試資料管理策略

### 1. 測試資料準備方式

#### 工廠模式 (Factory Pattern)
```python
# factories.py
import factory
from datetime import datetime, timedelta

class UserFactory(factory.Factory):
    """使用者工廠"""
    class Meta:
        model = dict
    
    id = factory.Sequence(lambda n: n)
    name = factory.Faker("name")
    email = factory.Faker("email") 
    age = factory.Faker("random_int", min=18, max=80)
    is_active = True
    created_at = factory.LazyFunction(datetime.now)

class ProductFactory(factory.Factory):
    """商品工廠"""
    class Meta:
        model = dict
    
    id = factory.Sequence(lambda n: n)
    name = factory.Faker("company")
    price = factory.Faker("random_int", min=100, max=10000)
    category = factory.Faker("word")
    in_stock = True

# 使用工廠建立測試資料
def test_with_factory_data():
    """使用工廠模式的測試"""
    # 建立單個使用者
    user = UserFactory()
    assert user["age"] >= 18
    assert "@" in user["email"]
    
    # 建立多個使用者
    users = UserFactory.build_batch(5)
    assert len(users) == 5
    
    # 建立特定屬性的使用者
    admin_user = UserFactory(name="Admin", is_active=True)
    assert admin_user["name"] == "Admin"
```

#### 資料建構器模式 (Builder Pattern)
```python
class UserBuilder:
    """使用者建構器"""
    
    def __init__(self):
        self.reset()
    
    def reset(self):
        """重設建構器"""
        self._user = {
            "id": 1,
            "name": "Default User",
            "email": "user@example.com",
            "age": 25,
            "is_active": True
        }
        return self
    
    def with_name(self, name):
        """設定姓名"""
        self._user["name"] = name
        return self
    
    def with_email(self, email):
        """設定電子郵件"""
        self._user["email"] = email
        return self
    
    def with_age(self, age):
        """設定年齡"""
        self._user["age"] = age
        return self
    
    def inactive(self):
        """設定為非活躍狀態"""
        self._user["is_active"] = False
        return self
    
    def build(self):
        """建構使用者物件"""
        return self._user.copy()

# 使用建構器建立測試資料
def test_with_builder_pattern():
    """使用建構器模式的測試"""
    builder = UserBuilder()
    
    # 建立預設使用者
    default_user = builder.build()
    assert default_user["name"] == "Default User"
    
    # 建立自訂使用者
    custom_user = (builder
                   .reset()
                   .with_name("Alice")
                   .with_age(30)
                   .inactive()
                   .build())
    
    assert custom_user["name"] == "Alice"
    assert custom_user["age"] == 30
    assert custom_user["is_active"] is False
```

### 2. 測試資料庫管理

#### 記憶體資料庫
```python
import sqlite3
import pytest

@pytest.fixture(scope="function")
def memory_db():
    """記憶體資料庫 fixture"""
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    
    # 建立測試表格
    cursor.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            age INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    cursor.execute("""
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            total DECIMAL(10,2),
            status TEXT DEFAULT 'pending',
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)
    
    conn.commit()
    yield conn
    conn.close()

def test_database_operations(memory_db):
    """資料庫操作測試"""
    cursor = memory_db.cursor()
    
    # 插入測試使用者
    cursor.execute(
        "INSERT INTO users (name, email, age) VALUES (?, ?, ?)",
        ("Alice", "alice@example.com", 30)
    )
    memory_db.commit()
    
    # 查詢並驗證
    cursor.execute("SELECT name, email, age FROM users WHERE id = 1")
    result = cursor.fetchone()
    
    assert result[0] == "Alice"
    assert result[1] == "alice@example.com"
    assert result[2] == 30
```

#### 交易回滾測試
```python
@pytest.fixture
def db_transaction(memory_db):
    """資料庫交易 fixture"""
    # 開始交易
    memory_db.execute("BEGIN")
    
    yield memory_db
    
    # 回滾交易，確保測試隔離
    memory_db.rollback()

def test_with_transaction_rollback(db_transaction):
    """使用交易回滾的測試"""
    cursor = db_transaction.cursor()
    
    # 在交易中進行操作
    cursor.execute(
        "INSERT INTO users (name, email, age) VALUES (?, ?, ?)",
        ("Test User", "test@example.com", 25)
    )
    
    # 驗證資料存在
    cursor.execute("SELECT COUNT(*) FROM users")
    count = cursor.fetchone()[0]
    assert count == 1
    
    # 測試結束後，資料會被回滾
```

### 3. 外部檔案與資源管理

#### 測試檔案管理
```python
import tempfile
import json
import os

@pytest.fixture
def temp_json_file():
    """臨時 JSON 檔案"""
    test_data = {
        "users": [
            {"id": 1, "name": "Alice", "email": "alice@example.com"},
            {"id": 2, "name": "Bob", "email": "bob@example.com"}
        ]
    }
    
    # 建立臨時檔案
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(test_data, f)
        temp_path = f.name
    
    yield temp_path
    
    # 清理檔案
    if os.path.exists(temp_path):
        os.unlink(temp_path)

def test_file_processing(temp_json_file):
    """檔案處理測試"""
    # 讀取測試檔案
    with open(temp_json_file, 'r') as f:
        data = json.load(f)
    
    assert len(data["users"]) == 2
    assert data["users"][0]["name"] == "Alice"

@pytest.fixture
def test_directory():
    """測試目錄"""
    with tempfile.TemporaryDirectory() as temp_dir:
        # 建立測試檔案
        test_files = ["data1.txt", "data2.txt", "config.json"]
        
        for filename in test_files:
            file_path = os.path.join(temp_dir, filename)
            with open(file_path, 'w') as f:
                f.write(f"Test content for {filename}")
        
        yield temp_dir
        # 目錄會自動清理
```

#### 大型資料集處理
```python
@pytest.fixture
def large_dataset():
    """大型資料集 fixture"""
    def generate_users(count):
        """生成大量使用者資料"""
        users = []
        for i in range(count):
            users.append({
                "id": i + 1,
                "name": f"User_{i+1:04d}",
                "email": f"user{i+1}@example.com",
                "age": 20 + (i % 60)  # 20-79 歲
            })
        return users
    
    return generate_users

def test_performance_with_large_dataset(large_dataset):
    """大型資料集效能測試"""
    import time
    
    # 測試處理 10000 筆資料的時間
    start_time = time.time()
    users = large_dataset(10000)
    processing_time = time.time() - start_time
    
    assert len(users) == 10000
    assert processing_time < 1.0  # 應該在 1 秒內完成
```

## 🤖 測試自動化與整合

### 1. GitHub Actions 設定

#### 基本 CI/CD 配置
```yaml
# .github/workflows/test.yml
name: 測試流程

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    
    strategy:
      matrix:
        python-version: [3.8, 3.9, 3.10, 3.11]
    
    steps:
    - uses: actions/checkout@v3
    
    - name: 設定 Python ${{ matrix.python-version }}
      uses: actions/setup-python@v3
      with:
        python-version: ${{ matrix.python-version }}
    
    - name: 安裝依賴
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install -r requirements-dev.txt
    
    - name: 執行測試
      run: |
        pytest --cov=src --cov-report=xml --cov-report=term-missing
    
    - name: 上傳覆蓋率報告
      uses: codecov/codecov-action@v3
      with:
        file: ./coverage.xml
        flags: unittests
        name: codecov-umbrella
```

#### 進階 CI/CD 配置
```yaml
# .github/workflows/advanced-test.yml
name: 進階測試流程

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: 設定 Python
      uses: actions/setup-python@v3
      with:
        python-version: 3.11
    
    - name: 安裝 linting 工具
      run: |
        pip install flake8 black isort mypy
    
    - name: 程式碼格式檢查
      run: |
        black --check src tests
        isort --check-only src tests
        flake8 src tests
        mypy src

  test:
    runs-on: ubuntu-latest
    needs: lint
    
    strategy:
      matrix:
        test-type: [unit, integration, e2e]
    
    steps:
    - uses: actions/checkout@v3
    - name: 設定 Python
      uses: actions/setup-python@v3
      with:
        python-version: 3.11
    
    - name: 安裝依賴
      run: |
        pip install -r requirements.txt
        pip install -r requirements-dev.txt
    
    - name: 執行 ${{ matrix.test-type }} 測試
      run: |
        pytest -m "${{ matrix.test-type }}" --cov=src --cov-report=xml
    
    - name: 上傳測試結果
      uses: actions/upload-artifact@v3
      with:
        name: test-results-${{ matrix.test-type }}
        path: |
          coverage.xml
          .pytest_cache/
```

### 2. 本地自動化腳本

#### 測試執行腳本
```python
# scripts/run_tests.py
"""測試執行腳本"""
import subprocess
import sys
import argparse
from pathlib import Path

def run_command(command, description):
    """執行命令並處理結果"""
    print(f"\n🔄 {description}")
    print(f"執行: {command}")
    
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    
    if result.returncode == 0:
        print(f"✅ {description} 成功")
        if result.stdout:
            print(result.stdout)
    else:
        print(f"❌ {description} 失敗")
        if result.stderr:
            print(result.stderr)
        return False
    
    return True

def main():
    parser = argparse.ArgumentParser(description="執行測試套件")
    parser.add_argument("--type", choices=["unit", "integration", "all"], 
                       default="all", help="測試類型")
    parser.add_argument("--coverage", action="store_true", 
                       help="生成覆蓋率報告")
    parser.add_argument("--html", action="store_true", 
                       help="生成 HTML 覆蓋率報告")
    
    args = parser.parse_args()
    
    # 基本測試命令
    base_command = "pytest"
    
    if args.type != "all":
        base_command += f" -m {args.type}"
    
    if args.coverage:
        base_command += " --cov=src --cov-report=term-missing"
        
        if args.html:
            base_command += " --cov-report=html"
    
    # 執行測試
    success = run_command(base_command, f"執行 {args.type} 測試")
    
    if not success:
        sys.exit(1)
    
    # 如果有 HTML 報告，開啟瀏覽器
    if args.html and args.coverage:
        html_path = Path("htmlcov/index.html")
        if html_path.exists():
            print(f"\n📊 覆蓋率報告已生成：{html_path.absolute()}")

if __name__ == "__main__":
    main()
```

使用方式：
```bash
# 執行所有測試
python scripts/run_tests.py

# 只執行單元測試
python scripts/run_tests.py --type unit

# 執行測試並生成覆蓋率報告
python scripts/run_tests.py --coverage --html
```

### 3. 預提交檢查 (Pre-commit Hooks)

#### 安裝與設定
```bash
# 安裝 pre-commit
pip install pre-commit

# 建立 .pre-commit-config.yaml
```

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.4.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files

  - repo: https://github.com/psf/black
    rev: 23.3.0
    hooks:
      - id: black
        language_version: python3

  - repo: https://github.com/pycqa/isort
    rev: 5.12.0
    hooks:
      - id: isort

  - repo: https://github.com/pycqa/flake8
    rev: 6.0.0
    hooks:
      - id: flake8

  - repo: local
    hooks:
      - id: pytest-check
        name: pytest-check
        entry: pytest
        language: system
        args: ["-m", "unit", "--tb=short"]
        pass_filenames: false
        always_run: true
```

```bash
# 安裝 hooks
pre-commit install

# 手動執行所有檢查
pre-commit run --all-files
```

### 4. 整合報告與監控

#### 測試報告生成
```python
# scripts/generate_report.py
"""生成測試報告"""
import json
import subprocess
from datetime import datetime
from pathlib import Path

def generate_test_report():
    """生成完整的測試報告"""
    report = {
        "timestamp": datetime.now().isoformat(),
        "test_results": {},
        "coverage": {},
        "performance": {}
    }
    
    # 執行測試並收集結果
    test_types = ["unit", "integration"]
    
    for test_type in test_types:
        print(f"執行 {test_type} 測試...")
        
        result = subprocess.run(
            f"pytest -m {test_type} --json-report --json-report-file=report_{test_type}.json",
            shell=True,
            capture_output=True,
            text=True
        )
        
        # 讀取測試結果
        report_file = Path(f"report_{test_type}.json")
        if report_file.exists():
            with open(report_file) as f:
                test_data = json.load(f)
                report["test_results"][test_type] = {
                    "passed": test_data.get("summary", {}).get("passed", 0),
                    "failed": test_data.get("summary", {}).get("failed", 0),
                    "duration": test_data.get("duration", 0)
                }
    
    # 生成覆蓋率報告
    subprocess.run("pytest --cov=src --cov-report=json", shell=True)
    
    coverage_file = Path("coverage.json")
    if coverage_file.exists():
        with open(coverage_file) as f:
            coverage_data = json.load(f)
            report["coverage"] = {
                "total": coverage_data.get("totals", {}).get("percent_covered", 0),
                "files": len(coverage_data.get("files", {}))
            }
    
    # 儲存報告
    with open("test_report.json", "w") as f:
        json.dump(report, f, indent=2)
    
    print("📊 測試報告已生成：test_report.json")
    return report

if __name__ == "__main__":
    generate_test_report()
```

## 🎮 實作練習

### 練習一：建立完整的測試流程

```python
# 建立一個完整的專案測試設定
"""
專案結構：
my_project/
├── src/
│   ├── __init__.py
│   ├── calculator.py
│   ├── user_manager.py
│   └── api_client.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_calculator.py
│   ├── test_user_manager.py
│   └── test_api_client.py
├── scripts/
│   └── run_tests.py
├── .github/
│   └── workflows/
│       └── test.yml
├── pytest.ini
├── .coveragerc
├── requirements.txt
└── requirements-dev.txt
"""

# 實作各個測試檔案，確保：
# 1. 覆蓋率達到 85% 以上
# 2. 包含單元測試和整合測試
# 3. 使用適當的 fixture 和參數化
# 4. 設定 CI/CD 流程
```

### 練習二：效能測試

```python
# test_performance.py
import time
import pytest

@pytest.mark.performance
def test_function_performance():
    """效能測試範例"""
    start_time = time.time()
    
    # 執行需要測試效能的函式
    result = expensive_operation(1000)
    
    end_time = time.time()
    execution_time = end_time - start_time
    
    # 驗證結果正確性
    assert result is not None
    
    # 驗證效能要求
    assert execution_time < 1.0, f"函式執行時間過長: {execution_time:.2f}s"

def expensive_operation(n):
    """模擬耗時操作"""
    return sum(i * i for i in range(n))
```

## 📊 檢查點

完成本章學習後，您應該能夠：
- [ ] 設定和解讀測試覆蓋率報告
- [ ] 建立有效的測試資料管理策略
- [ ] 實作 CI/CD 測試流程
- [ ] 使用工廠模式和建構器模式建立測試資料
- [ ] 設定自動化測試腳本
- [ ] 整合測試報告與監控

## 🚀 下一步

接下來我們將學習實務案例研究，包括：
- Web 應用程式測試
- 資料處理應用測試
- 微服務架構測試

---
**上一章**：[API 測試實務](../ch04_api_testing/)  
**下一章**：[實務案例研究](../ch06_case_studies/) 