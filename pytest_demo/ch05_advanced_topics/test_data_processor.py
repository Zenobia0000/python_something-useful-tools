"""
第五章：資料處理測試範例
展示測試覆蓋率、資料管理等進階測試技巧
"""
import pytest
import pandas as pd
import sqlite3
import json
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
from data_processor import (
    DataProcessor, DatabaseManager, DataValidator, 
    ReportGenerator
)


# ===== Fixtures =====

@pytest.fixture
def data_processor():
    """資料處理器 fixture"""
    return DataProcessor(log_level="ERROR")  # 使用 ERROR 避免測試時的日誌輸出

@pytest.fixture
def sample_user_data():
    """範例使用者資料"""
    return [
        {"name": "Alice", "email": "alice@example.com", "age": 25},
        {"name": "Bob", "email": "bob@example.com", "age": 30},
        {"name": "Charlie", "email": "CHARLIE@EXAMPLE.COM", "age": 22},
        {"name": "Diana", "email": "diana@example.com", "age": 28},
        {"name": "  Eve  ", "email": "  EVE@EXAMPLE.COM  ", "age": "35"},  # 測試資料清理
    ]

@pytest.fixture
def sample_sales_data():
    """範例銷售資料"""
    return [
        {"product_id": 1, "quantity": 2, "price": 100.0, "order_date": "2023-01-15"},
        {"product_id": 2, "quantity": 1, "price": 50.0, "order_date": "2023-01-16"},
        {"product_id": 1, "quantity": 3, "price": 100.0, "order_date": "2023-02-01"},
        {"product_id": 3, "quantity": 1, "price": 200.0, "order_date": "2023-02-15"},
    ]

@pytest.fixture
def temp_csv_file():
    """臨時 CSV 檔案 fixture"""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        # 寫入測試資料
        f.write("name,email,age\n")
        f.write("Alice,alice@example.com,25\n")
        f.write("Bob,bob@example.com,30\n")
        f.write("Charlie,charlie@example.com,22\n")
        
        temp_file_path = f.name
    
    yield temp_file_path
    
    # 清理
    if os.path.exists(temp_file_path):
        os.unlink(temp_file_path)

@pytest.fixture
def temp_database():
    """臨時資料庫 fixture"""
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
        db_path = f.name
    
    # 建立測試資料庫
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 建立測試表
    cursor.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            age INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    cursor.execute("""
        CREATE TABLE products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            category TEXT
        )
    """)
    
    # 插入測試資料
    cursor.execute("INSERT INTO users (name, email, age) VALUES (?, ?, ?)", 
                   ("Alice", "alice@example.com", 25))
    cursor.execute("INSERT INTO users (name, email, age) VALUES (?, ?, ?)", 
                   ("Bob", "bob@example.com", 30))
    
    cursor.execute("INSERT INTO products (name, price, category) VALUES (?, ?, ?)", 
                   ("Laptop", 999.99, "electronics"))
    cursor.execute("INSERT INTO products (name, price, category) VALUES (?, ?, ?)", 
                   ("Book", 29.99, "books"))
    
    conn.commit()
    conn.close()
    
    yield db_path
    
    # 清理
    if os.path.exists(db_path):
        os.unlink(db_path)

@pytest.fixture
def database_manager(temp_database):
    """資料庫管理器 fixture"""
    return DatabaseManager(temp_database)


# ===== 資料處理測試 =====

class TestDataProcessor:
    """資料處理器測試"""
    
    def test_clean_user_data_basic(self, data_processor, sample_user_data):
        """測試基本使用者資料清理"""
        df = data_processor.clean_user_data(sample_user_data)
        
        # 驗證資料框不為空
        assert not df.empty
        assert len(df) == 5
        
        # 驗證欄位存在
        expected_columns = ['name', 'email', 'age', 'is_valid']
        for col in expected_columns:
            assert col in df.columns
        
        # 驗證資料清理
        assert df.loc[0, 'name'] == 'Alice'
        assert df.loc[0, 'email'] == 'alice@example.com'
        assert df.loc[2, 'email'] == 'charlie@example.com'  # 轉小寫
        assert df.loc[4, 'name'] == 'Eve'  # 去除空白
        assert df.loc[4, 'email'] == 'eve@example.com'  # 去除空白並轉小寫
        assert df.loc[4, 'age'] == 35  # 字串轉數字
    
    def test_clean_user_data_empty_input(self, data_processor):
        """測試空輸入資料"""
        with pytest.raises(ValueError, match="No data provided"):
            data_processor.clean_user_data([])
    
    def test_clean_user_data_invalid_input(self, data_processor):
        """測試無效輸入格式"""
        invalid_data = [
            {"name": "Alice"},  # 缺少必要欄位
            {"email": "bob@example.com"},  # 缺少必要欄位
        ]
        
        with pytest.raises(ValueError, match="Missing required columns"):
            data_processor.clean_user_data(invalid_data)
    
    def test_validate_email_format(self, data_processor):
        """測試郵件格式驗證"""
        test_cases = [
            ("alice@example.com", True),
            ("bob+test@domain.co.uk", True),
            ("invalid-email", False),
            ("@example.com", False),
            ("alice@", False),
            ("", False),
        ]
        
        for email, expected in test_cases:
            result = data_processor.validate_email_format(email)
            assert result == expected, f"Email {email} validation failed"
    
    def test_calculate_age_statistics(self, data_processor, sample_user_data):
        """測試年齡統計計算"""
        df = data_processor.clean_user_data(sample_user_data)
        stats = data_processor.calculate_age_statistics(df)
        
        assert 'mean_age' in stats
        assert 'median_age' in stats
        assert 'age_groups' in stats
        
        # 驗證統計值
        assert stats['mean_age'] == pytest.approx(28.0, rel=1e-1)
        assert stats['median_age'] == 28.0
        assert isinstance(stats['age_groups'], dict)
    
    def test_process_sales_data(self, data_processor, sample_sales_data):
        """測試銷售資料處理"""
        df = data_processor.process_sales_data(sample_sales_data)
        
        # 驗證基本結構
        assert not df.empty
        assert 'total_amount' in df.columns
        assert 'month' in df.columns
        
        # 驗證計算
        first_row = df.iloc[0]
        expected_total = first_row['quantity'] * first_row['price']
        assert first_row['total_amount'] == expected_total
    
    def test_generate_monthly_report(self, data_processor, sample_sales_data):
        """測試月度報告生成"""
        df = data_processor.process_sales_data(sample_sales_data)
        report = data_processor.generate_monthly_report(df)
        
        assert 'total_revenue' in report
        assert 'total_orders' in report
        assert 'monthly_breakdown' in report
        
        # 驗證數值
        assert report['total_revenue'] > 0
        assert report['total_orders'] == len(sample_sales_data)
        assert isinstance(report['monthly_breakdown'], dict)


# ===== 資料庫管理測試 =====

class TestDatabaseManager:
    """資料庫管理器測試"""
    
    def test_connection_establishment(self, database_manager):
        """測試資料庫連接建立"""
        assert database_manager.test_connection()
    
    def test_get_table_info(self, database_manager):
        """測試獲取表格資訊"""
        tables = database_manager.get_table_info()
        
        assert 'users' in tables
        assert 'products' in tables
        
        # 驗證 users 表結構
        users_columns = tables['users']
        expected_columns = ['id', 'name', 'email', 'age', 'created_at']
        for col in expected_columns:
            assert col in users_columns
    
    def test_execute_query(self, database_manager):
        """測試查詢執行"""
        query = "SELECT * FROM users WHERE age > ?"
        results = database_manager.execute_query(query, (20,))
        
        assert len(results) >= 2  # Alice 和 Bob
        
        # 驗證結果格式
        first_result = results[0]
        assert 'name' in first_result
        assert 'email' in first_result
        assert 'age' in first_result
    
    def test_insert_data(self, database_manager):
        """測試資料插入"""
        user_data = {
            'name': 'Charlie',
            'email': 'charlie@example.com',
            'age': 25
        }
        
        result = database_manager.insert_user(user_data)
        assert result is True
        
        # 驗證插入成功
        users = database_manager.execute_query("SELECT * FROM users WHERE email = ?", 
                                               (user_data['email'],))
        assert len(users) == 1
        assert users[0]['name'] == user_data['name']
    
    def test_insert_duplicate_email(self, database_manager):
        """測試重複郵件插入"""
        user_data = {
            'name': 'Duplicate Alice',
            'email': 'alice@example.com',  # 已存在的郵件
            'age': 30
        }
        
        result = database_manager.insert_user(user_data)
        assert result is False  # 應該失敗
    
    def test_update_data(self, database_manager):
        """測試資料更新"""
        # 更新 Alice 的年齡
        success = database_manager.update_user_age('alice@example.com', 26)
        assert success is True
        
        # 驗證更新成功
        users = database_manager.execute_query("SELECT * FROM users WHERE email = ?", 
                                               ('alice@example.com',))
        assert len(users) == 1
        assert users[0]['age'] == 26
    
    def test_delete_data(self, database_manager):
        """測試資料刪除"""
        # 刪除 Bob
        success = database_manager.delete_user('bob@example.com')
        assert success is True
        
        # 驗證刪除成功
        users = database_manager.execute_query("SELECT * FROM users WHERE email = ?", 
                                               ('bob@example.com',))
        assert len(users) == 0
    
    def test_transaction_rollback(self, database_manager):
        """測試事務回滾"""
        initial_count = len(database_manager.execute_query("SELECT * FROM users"))
        
        # 模擬事務失敗
        with pytest.raises(Exception):
            with database_manager.transaction():
                database_manager.insert_user({
                    'name': 'Test User',
                    'email': 'test@example.com',
                    'age': 25
                })
                # 故意引發錯誤
                raise Exception("Test transaction rollback")
        
        # 驗證資料沒有被插入
        final_count = len(database_manager.execute_query("SELECT * FROM users"))
        assert final_count == initial_count


# ===== 資料驗證器測試 =====

class TestDataValidator:
    """資料驗證器測試"""
    
    @pytest.fixture
    def validator(self):
        """資料驗證器 fixture"""
        return DataValidator()
    
    def test_validate_user_data_valid(self, validator, sample_user_data):
        """測試有效使用者資料驗證"""
        df = pd.DataFrame(sample_user_data)
        errors = validator.validate_user_data(df)
        
        # 某些記錄可能有格式問題，但不應該全部錯誤
        assert len(errors) < len(sample_user_data)
    
    def test_validate_user_data_invalid(self, validator):
        """測試無效使用者資料驗證"""
        invalid_data = [
            {"name": "", "email": "invalid-email", "age": -5},
            {"name": "Valid Name", "email": "valid@example.com", "age": 200},
        ]
        
        df = pd.DataFrame(invalid_data)
        errors = validator.validate_user_data(df)
        
        # 應該檢測到多個錯誤
        assert len(errors) > 0
        
        # 檢查錯誤類型
        error_types = [error['type'] for error in errors]
        assert 'invalid_email' in error_types
        assert 'invalid_age' in error_types
    
    def test_validate_sales_data(self, validator, sample_sales_data):
        """測試銷售資料驗證"""
        df = pd.DataFrame(sample_sales_data)
        errors = validator.validate_sales_data(df)
        
        # 範例資料應該是有效的
        assert len(errors) == 0
    
    def test_validate_required_columns(self, validator):
        """測試必要欄位驗證"""
        # 缺少必要欄位
        incomplete_data = pd.DataFrame([
            {"name": "Alice", "email": "alice@example.com"}  # 缺少 age
        ])
        
        required_columns = ['name', 'email', 'age']
        missing = validator.validate_required_columns(incomplete_data, required_columns)
        
        assert 'age' in missing
    
    def test_validate_data_types(self, validator):
        """測試資料類型驗證"""
        data_with_wrong_types = pd.DataFrame([
            {"name": "Alice", "email": "alice@example.com", "age": "not_a_number"},
            {"name": 123, "email": "bob@example.com", "age": 25},
        ])
        
        type_specs = {
            'name': str,
            'email': str,
            'age': (int, float)
        }
        
        errors = validator.validate_data_types(data_with_wrong_types, type_specs)
        assert len(errors) > 0


# ===== 報告生成器測試 =====

class TestReportGenerator:
    """報告生成器測試"""
    
    @pytest.fixture
    def report_generator(self):
        """報告生成器 fixture"""
        return ReportGenerator()
    
    def test_generate_user_report(self, report_generator, sample_user_data):
        """測試使用者報告生成"""
        df = pd.DataFrame(sample_user_data)
        report = report_generator.generate_user_report(df)
        
        assert 'summary' in report
        assert 'demographics' in report
        assert 'data_quality' in report
        
        # 驗證摘要資訊
        summary = report['summary']
        assert summary['total_users'] == len(sample_user_data)
        assert 'average_age' in summary
    
    def test_generate_sales_report(self, report_generator, sample_sales_data):
        """測試銷售報告生成"""
        df = pd.DataFrame(sample_sales_data)
        report = report_generator.generate_sales_report(df)
        
        assert 'revenue_summary' in report
        assert 'product_performance' in report
        assert 'time_analysis' in report
        
        # 驗證收入摘要
        revenue = report['revenue_summary']
        assert revenue['total_revenue'] > 0
        assert revenue['total_orders'] == len(sample_sales_data)
    
    def test_export_report_json(self, report_generator, sample_user_data):
        """測試 JSON 格式報告匯出"""
        df = pd.DataFrame(sample_user_data)
        report = report_generator.generate_user_report(df)
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json_file = f.name
        
        try:
            success = report_generator.export_report(report, json_file, format='json')
            assert success is True
            
            # 驗證檔案內容
            with open(json_file, 'r') as f:
                loaded_report = json.load(f)
            
            assert loaded_report == report
            
        finally:
            if os.path.exists(json_file):
                os.unlink(json_file)
    
    def test_export_report_csv(self, report_generator, sample_sales_data):
        """測試 CSV 格式報告匯出"""
        df = pd.DataFrame(sample_sales_data)
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            csv_file = f.name
        
        try:
            success = report_generator.export_dataframe(df, csv_file)
            assert success is True
            
            # 驗證檔案內容
            loaded_df = pd.read_csv(csv_file)
            assert len(loaded_df) == len(df)
            assert list(loaded_df.columns) == list(df.columns)
            
        finally:
            if os.path.exists(csv_file):
                os.unlink(csv_file)


# ===== 檔案操作測試 =====

class TestFileOperations:
    """檔案操作測試"""
    
    def test_read_csv_file(self, data_processor, temp_csv_file):
        """測試 CSV 檔案讀取"""
        df = data_processor.read_csv_file(temp_csv_file)
        
        assert not df.empty
        assert len(df) == 3
        assert 'name' in df.columns
        assert 'email' in df.columns
        assert 'age' in df.columns
    
    def test_read_nonexistent_file(self, data_processor):
        """測試讀取不存在的檔案"""
        with pytest.raises(FileNotFoundError):
            data_processor.read_csv_file('/nonexistent/file.csv')
    
    def test_write_csv_file(self, data_processor, sample_user_data):
        """測試 CSV 檔案寫入"""
        df = pd.DataFrame(sample_user_data)
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            output_file = f.name
        
        try:
            success = data_processor.write_csv_file(df, output_file)
            assert success is True
            
            # 驗證寫入的檔案
            loaded_df = pd.read_csv(output_file)
            assert len(loaded_df) == len(df)
            
        finally:
            if os.path.exists(output_file):
                os.unlink(output_file)
    
    def test_read_json_file(self, data_processor):
        """測試 JSON 檔案讀取"""
        test_data = {"users": [{"name": "Alice", "age": 25}]}
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(test_data, f)
            json_file = f.name
        
        try:
            data = data_processor.read_json_file(json_file)
            assert data == test_data
            
        finally:
            if os.path.exists(json_file):
                os.unlink(json_file)


# ===== Mock 和 Patch 測試 =====

class TestMockingAndPatching:
    """模擬和補丁測試"""
    
    def test_database_connection_failure(self, data_processor):
        """測試資料庫連接失敗處理"""
        with patch('sqlite3.connect') as mock_connect:
            mock_connect.side_effect = sqlite3.Error("Connection failed")
            
            result = data_processor.test_database_connection("fake_db.db")
            assert result is False
    
    def test_api_call_with_mock(self, data_processor):
        """測試 API 調用模擬"""
        mock_response_data = [
            {"id": 1, "name": "Alice", "email": "alice@example.com"}
        ]
        
        with patch('requests.get') as mock_get:
            mock_response = Mock()
            mock_response.json.return_value = mock_response_data
            mock_response.status_code = 200
            mock_get.return_value = mock_response
            
            result = data_processor.fetch_user_data_from_api("http://fake-api.com/users")
            
            assert result == mock_response_data
            mock_get.assert_called_once_with("http://fake-api.com/users")
    
    def test_file_system_operations_mock(self, data_processor):
        """測試檔案系統操作模擬"""
        with patch('builtins.open', create=True) as mock_open:
            mock_file = MagicMock()
            mock_open.return_value.__enter__.return_value = mock_file
            mock_file.read.return_value = "name,email,age\nAlice,alice@example.com,25"
            
            content = data_processor.read_file_content("fake_file.csv")
            
            assert "Alice" in content
            mock_open.assert_called_once_with("fake_file.csv", 'r')
    
    @patch('data_processor.datetime')
    def test_time_dependent_function(self, mock_datetime, data_processor):
        """測試時間相關函式"""
        # 設定固定時間
        fixed_time = datetime(2023, 1, 1, 12, 0, 0)
        mock_datetime.now.return_value = fixed_time
        
        timestamp = data_processor.get_current_timestamp()
        
        assert timestamp == fixed_time
        mock_datetime.now.assert_called_once()


# ===== 參數化測試 =====

class TestParametrizedTests:
    """參數化測試"""
    
    @pytest.mark.parametrize("email,expected", [
        ("alice@example.com", True),
        ("bob+tag@domain.co.uk", True),
        ("invalid-email", False),
        ("@example.com", False),
        ("alice@", False),
        ("", False),
        (None, False),
    ])
    def test_email_validation_parametrized(self, data_processor, email, expected):
        """參數化郵件驗證測試"""
        result = data_processor.validate_email_format(email)
        assert result == expected
    
    @pytest.mark.parametrize("age,expected_group", [
        (17, "minor"),
        (25, "adult"),
        (65, "senior"),
        (70, "senior"),
    ])
    def test_age_group_classification(self, data_processor, age, expected_group):
        """參數化年齡組分類測試"""
        group = data_processor.classify_age_group(age)
        assert group == expected_group
    
    @pytest.mark.parametrize("data,expected_errors", [
        ([{"name": "Alice", "email": "alice@example.com", "age": 25}], 0),
        ([{"name": "", "email": "alice@example.com", "age": 25}], 1),
        ([{"name": "Alice", "email": "invalid", "age": 25}], 1),
        ([{"name": "Alice", "email": "alice@example.com", "age": -5}], 1),
        ([{"name": "", "email": "invalid", "age": -5}], 3),
    ])
    def test_validation_error_count(self, data_processor, data, expected_errors):
        """參數化驗證錯誤計數測試"""
        df = pd.DataFrame(data)
        validator = DataValidator()
        errors = validator.validate_user_data(df)
        assert len(errors) == expected_errors


# ===== 效能測試 =====

@pytest.mark.slow
class TestPerformance:
    """效能測試"""
    
    def test_large_dataset_processing(self, data_processor):
        """測試大型資料集處理效能"""
        import time
        
        # 生成大型測試資料集
        large_dataset = []
        for i in range(10000):
            large_dataset.append({
                "name": f"User{i}",
                "email": f"user{i}@example.com",
                "age": (i % 50) + 18
            })
        
        start_time = time.time()
        df = data_processor.clean_user_data(large_dataset)
        processing_time = time.time() - start_time
        
        assert len(df) == 10000
        assert processing_time < 5.0  # 應該在 5 秒內完成
    
    def test_memory_usage(self, data_processor):
        """測試記憶體使用量"""
        import tracemalloc
        
        tracemalloc.start()
        
        # 處理中型資料集
        dataset = []
        for i in range(1000):
            dataset.append({
                "name": f"User{i}",
                "email": f"user{i}@example.com",
                "age": (i % 50) + 18
            })
        
        df = data_processor.clean_user_data(dataset)
        
        current, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        
        # 記憶體使用量應該合理（小於 50MB）
        assert peak < 50 * 1024 * 1024


# ===== 錯誤處理測試 =====

class TestErrorHandling:
    """錯誤處理測試"""
    
    def test_malformed_data_handling(self, data_processor):
        """測試畸形資料處理"""
        malformed_data = [
            {"name": "Alice"},  # 缺少欄位
            {"email": "bob@example.com", "age": "not_a_number"},  # 錯誤類型
            {},  # 空記錄
        ]
        
        # 應該能夠處理而不崩潰，但可能產生警告
        with pytest.warns(UserWarning):
            result = data_processor.clean_user_data_safe(malformed_data)
            
        # 結果應該只包含有效記錄
        assert len(result) < len(malformed_data)
    
    def test_resource_cleanup_on_error(self, data_processor):
        """測試錯誤時的資源清理"""
        with patch('builtins.open', side_effect=IOError("File access error")):
            with pytest.raises(IOError):
                data_processor.process_large_file("/fake/path")
            
            # 驗證清理工作已完成
            assert not hasattr(data_processor, '_temp_resources')
    
    def test_graceful_degradation(self, data_processor):
        """測試優雅降級"""
        # 模擬外部服務不可用
        with patch.object(data_processor, 'external_validation_service', side_effect=Exception("Service unavailable")):
            # 應該能夠繼續處理，但使用本地驗證
            data = [{"name": "Alice", "email": "alice@example.com", "age": 25}]
            result = data_processor.clean_user_data_with_fallback(data)
            
            assert not result.empty
            assert len(result) == 1


# ===== 整合測試 =====

class TestIntegration:
    """整合測試"""
    
    def test_complete_data_pipeline(self, temp_csv_file, temp_database):
        """測試完整資料管線"""
        processor = DataProcessor()
        db_manager = DatabaseManager(temp_database)
        validator = DataValidator()
        report_generator = ReportGenerator()
        
        # 1. 讀取資料
        df = processor.read_csv_file(temp_csv_file)
        assert not df.empty
        
        # 2. 清理資料
        cleaned_df = processor.clean_user_data(df.to_dict('records'))
        
        # 3. 驗證資料
        errors = validator.validate_user_data(cleaned_df)
        assert len(errors) == 0  # 測試資料應該是乾淨的
        
        # 4. 存入資料庫
        for _, row in cleaned_df.iterrows():
            success = db_manager.insert_user(row.to_dict())
            assert success is True
        
        # 5. 生成報告
        final_data = db_manager.execute_query("SELECT * FROM users")
        final_df = pd.DataFrame(final_data)
        report = report_generator.generate_user_report(final_df)
        
        assert report['summary']['total_users'] >= 3  # 原有 2 個 + 新增的
    
    def test_error_recovery_pipeline(self, data_processor):
        """測試錯誤恢復管線"""
        # 模擬部分失敗的資料處理
        mixed_data = [
            {"name": "Alice", "email": "alice@example.com", "age": 25},  # 有效
            {"name": "", "email": "invalid-email", "age": -5},  # 無效
            {"name": "Bob", "email": "bob@example.com", "age": 30},  # 有效
        ]
        
        # 處理應該能夠恢復並處理有效記錄
        result = data_processor.process_with_error_recovery(mixed_data)
        
        assert len(result['valid_records']) == 2
        assert len(result['invalid_records']) == 1
        assert len(result['errors']) > 0 