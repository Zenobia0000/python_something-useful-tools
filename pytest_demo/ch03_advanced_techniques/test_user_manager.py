"""
第三章：進階測試技巧範例
展示 Fixture、參數化測試、測試標記等功能
"""
import pytest
from datetime import datetime
from user_manager import User, UserManager, DatabaseConnection, EmailService, calculate_user_score


# ===== Fixture 定義 =====

@pytest.fixture
def sample_user():
    """提供範例使用者"""
    return User("Alice", "alice@example.com", 30)

@pytest.fixture
def user_manager():
    """提供乾淨的使用者管理器實例"""
    return UserManager()

@pytest.fixture
def sample_users():
    """提供多個測試使用者"""
    return [
        User("Alice", "alice@example.com", 25),
        User("Bob", "bob@example.com", 17),
        User("Charlie", "charlie@example.com", 30),
        User("Diana", "diana@example.com", 22),
    ]

@pytest.fixture
def db_connection():
    """提供資料庫連線 fixture"""
    conn = DatabaseConnection("memory://test")
    conn.connect()
    yield conn
    conn.disconnect()

@pytest.fixture
def email_service():
    """提供已配置的郵件服務"""
    service = EmailService()
    service.configure("smtp.example.com", "test@example.com", "password")
    return service

@pytest.fixture(scope="class")
def class_setup_data():
    """類別作用域的測試資料"""
    return {"test_started_at": datetime.now()}

@pytest.fixture(params=["memory://test", "sqlite://test.db"])
def database_type(request):
    """參數化資料庫類型 fixture"""
    return request.param


# ===== 基本測試 =====

class TestUser:
    """使用者類別測試"""
    
    def test_user_creation(self, sample_user):
        """測試使用者建立"""
        assert sample_user.name == "Alice"
        assert sample_user.email == "alice@example.com"
        assert sample_user.age == 30
        assert sample_user.is_active is True
    
    def test_is_adult(self, sample_user):
        """測試成年判斷"""
        assert sample_user.is_adult() is True
        
        minor = User("Bob", "bob@example.com", 17)
        assert minor.is_adult() is False
    
    def test_email_validation(self, sample_user):
        """測試電子郵件驗證"""
        assert sample_user.is_valid_email() is True
        
        invalid_user = User("Invalid", "invalid-email", 25)
        assert invalid_user.is_valid_email() is False
    
    def test_user_activation(self, sample_user):
        """測試使用者啟用/停用"""
        sample_user.deactivate()
        assert sample_user.is_active is False
        
        sample_user.activate()
        assert sample_user.is_active is True
    
    def test_user_to_dict(self, sample_user):
        """測試轉換為字典"""
        user_dict = sample_user.to_dict()
        
        assert user_dict["name"] == "Alice"
        assert user_dict["email"] == "alice@example.com"
        assert user_dict["age"] == 30
        assert "created_at" in user_dict
        assert user_dict["is_active"] is True


class TestUserManager:
    """使用者管理器測試"""
    
    def test_add_valid_user(self, user_manager, sample_user):
        """測試添加有效使用者"""
        result = user_manager.add_user(sample_user)
        
        assert result is True
        assert user_manager.get_user_count() == 1
        assert user_manager.get_user_by_email("alice@example.com") == sample_user
    
    def test_add_invalid_email_user(self, user_manager):
        """測試添加無效郵件的使用者"""
        invalid_user = User("Invalid", "invalid-email", 25)
        result = user_manager.add_user(invalid_user)
        
        assert result is False
        assert user_manager.get_user_count() == 0
    
    def test_add_duplicate_email(self, user_manager):
        """測試添加重複郵件的使用者"""
        user1 = User("Alice", "alice@example.com", 25)
        user2 = User("Bob", "alice@example.com", 30)  # 相同郵件
        
        assert user_manager.add_user(user1) is True
        assert user_manager.add_user(user2) is False
        assert user_manager.get_user_count() == 1
    
    def test_get_adult_users(self, user_manager, sample_users):
        """測試獲取成年使用者"""
        for user in sample_users:
            user_manager.add_user(user)
        
        adult_users = user_manager.get_adult_users()
        adult_names = [user.name for user in adult_users]
        
        assert len(adult_users) == 3  # Alice(25), Charlie(30), Diana(22)
        assert "Bob" not in adult_names  # Bob 只有 17 歲
    
    def test_remove_user(self, user_manager, sample_user):
        """測試移除使用者"""
        user_manager.add_user(sample_user)
        
        result = user_manager.remove_user("alice@example.com")
        assert result is True
        assert user_manager.get_user_count() == 0
        
        # 嘗試移除不存在的使用者
        result = user_manager.remove_user("nonexistent@example.com")
        assert result is False


# ===== 參數化測試 =====

@pytest.mark.parametrize("name,email,age,expected_valid", [
    ("Alice", "alice@example.com", 25, True),
    ("Bob", "invalid-email", 30, False),
    ("Charlie", "charlie@domain", 22, False),
    ("Diana", "diana@example.com", 17, True),  # 郵件有效但未成年
])
def test_user_creation_parametrized(user_manager, name, email, age, expected_valid):
    """參數化測試使用者建立"""
    user = User(name, email, age)
    result = user_manager.add_user(user)
    
    assert result == expected_valid


@pytest.mark.parametrize("age,expected_adult", [
    (17, False),
    (18, True),
    (25, True),
    (65, True),
    (0, False),
])
def test_is_adult_parametrized(age, expected_adult):
    """參數化測試成年判斷"""
    user = User("Test", "test@example.com", age)
    assert user.is_adult() == expected_adult


@pytest.mark.parametrize("user_data,bonus,expected_score", [
    ({"name": "Adult", "email": "adult@example.com", "age": 25}, 0, 200),  # 100+50+25+25
    ({"name": "Minor", "email": "minor@example.com", "age": 17}, 0, 150),  # 100+25+25
    ({"name": "Invalid", "email": "invalid-email", "age": 25}, 0, 175),    # 100+50+25
    ({"name": "Bonus", "email": "bonus@example.com", "age": 30}, 50, 250), # 200+50
])
def test_calculate_user_score_parametrized(user_data, bonus, expected_score):
    """參數化測試使用者分數計算"""
    user = User(user_data["name"], user_data["email"], user_data["age"])
    score = calculate_user_score(user, bonus)
    assert score == expected_score


# ===== 測試標記 =====

@pytest.mark.unit
def test_user_basic_properties():
    """單元測試：使用者基本屬性"""
    user = User("Test", "test@example.com", 25)
    assert user.name == "Test"
    assert user.email == "test@example.com"
    assert user.age == 25


@pytest.mark.integration
def test_user_manager_integration(user_manager, email_service):
    """整合測試：使用者管理器與郵件服務"""
    user = User("Integration", "integration@example.com", 25)
    
    # 添加使用者
    assert user_manager.add_user(user) is True
    
    # 發送歡迎郵件
    assert email_service.send_welcome_email(user.email) is True
    
    # 檢查郵件已發送
    sent_emails = email_service.get_sent_emails()
    assert len(sent_emails) == 1
    assert sent_emails[0]["to"] == user.email


@pytest.mark.slow
def test_large_user_dataset():
    """緩慢測試：大量使用者資料"""
    import time
    
    manager = UserManager()
    
    # 模擬處理大量使用者
    start_time = time.time()
    
    for i in range(1000):
        user = User(f"User{i}", f"user{i}@example.com", 20 + (i % 50))
        manager.add_user(user)
    
    processing_time = time.time() - start_time
    
    assert manager.get_user_count() == 1000
    assert processing_time < 1.0  # 應該在 1 秒內完成


@pytest.mark.database
def test_database_operations(db_connection):
    """資料庫測試：資料庫操作"""
    user_data = {
        "name": "DB Test",
        "email": "dbtest@example.com",
        "age": 25
    }
    
    # 儲存使用者
    user_id = db_connection.save_user(user_data)
    assert user_id > 0
    
    # 獲取使用者
    retrieved_user = db_connection.get_user(user_id)
    assert retrieved_user["name"] == "DB Test"
    
    # 刪除使用者
    assert db_connection.delete_user(user_id) is True
    assert db_connection.get_user(user_id) is None


# ===== 跳過測試與預期失敗 =====

@pytest.mark.skip(reason="功能尚未實作")
def test_future_feature():
    """跳過測試：未來功能"""
    # 這個測試會被跳過
    assert False


@pytest.mark.skipif(datetime.now().weekday() == 6, reason="週日不執行")
def test_weekday_only():
    """條件跳過：僅工作日執行"""
    assert True


@pytest.mark.xfail(reason="已知的 bug")
def test_known_bug():
    """預期失敗：已知問題"""
    # 這個測試預期會失敗
    assert 1 == 2


@pytest.mark.xfail(
    condition=datetime.now().hour < 9,
    reason="上午 9 點前可能失敗"
)
def test_time_dependent():
    """條件預期失敗：時間相關測試"""
    assert datetime.now().hour >= 9


# ===== 使用 yield fixture 的測試 =====

@pytest.fixture
def temp_user_with_cleanup():
    """帶清理的使用者 fixture"""
    user = User("Temp", "temp@example.com", 25)
    print(f"\n設定使用者: {user.name}")
    
    yield user
    
    print(f"\n清理使用者: {user.name}")
    # 這裡可以進行清理操作


def test_with_cleanup_fixture(temp_user_with_cleanup):
    """使用帶清理的 fixture"""
    user = temp_user_with_cleanup
    assert user.name == "Temp"
    # fixture 會在測試後自動清理


# ===== 類別作用域測試 =====

class TestUserManagerClass:
    """使用類別作用域 fixture 的測試"""
    
    def test_class_data_access(self, class_setup_data):
        """測試類別作用域資料"""
        assert "test_started_at" in class_setup_data
        assert isinstance(class_setup_data["test_started_at"], datetime)
    
    def test_another_class_test(self, class_setup_data):
        """另一個使用相同類別資料的測試"""
        # 相同的 class_setup_data fixture 實例
        assert "test_started_at" in class_setup_data
