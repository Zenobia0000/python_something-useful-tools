"""
第二章：計算器測試
測試 calculator.py 中的各種功能
"""
import pytest
import math
from calculator import Calculator, validate_age, is_valid_password


class TestCalculator:
    """計算器測試類別"""
    
    @pytest.fixture
    def calc(self):
        """計算器 fixture"""
        return Calculator()
    
    def test_add(self, calc):
        """測試加法"""
        assert calc.add(2, 3) == 5
        assert calc.add(-1, 1) == 0
        assert calc.add(0.1, 0.2) == pytest.approx(0.3)
    
    def test_subtract(self, calc):
        """測試減法"""
        assert calc.subtract(5, 3) == 2
        assert calc.subtract(0, 5) == -5
        assert calc.subtract(-2, -3) == 1
    
    def test_multiply(self, calc):
        """測試乘法"""
        assert calc.multiply(3, 4) == 12
        assert calc.multiply(-2, 3) == -6
        assert calc.multiply(0, 100) == 0
    
    def test_divide(self, calc):
        """測試除法"""
        assert calc.divide(10, 2) == 5
        assert calc.divide(7, 2) == 3.5
        assert calc.divide(-6, 3) == -2
    
    def test_divide_by_zero(self, calc):
        """測試除以零的例外處理"""
        with pytest.raises(ValueError, match="除數不能為零"):
            calc.divide(10, 0)
    
    def test_power(self, calc):
        """測試次方運算"""
        assert calc.power(2, 3) == 8
        assert calc.power(5, 0) == 1
        assert calc.power(4, 0.5) == 2
    
    def test_square_root(self, calc):
        """測試平方根運算"""
        assert calc.square_root(9) == 3
        assert calc.square_root(16) == 4
        assert calc.square_root(2) == pytest.approx(math.sqrt(2))
    
    def test_square_root_negative(self, calc):
        """測試負數平方根"""
        with pytest.raises(ValueError, match="不能計算負數的平方根"):
            calc.square_root(-1)
    
    def test_history_tracking(self, calc):
        """測試歷史記錄功能"""
        calc.add(2, 3)
        calc.multiply(4, 5)
        
        history = calc.get_history()
        assert len(history) == 2
        assert "2 + 3 = 5" in history[0]
        assert "4 * 5 = 20" in history[1]
    
    def test_clear_history(self, calc):
        """測試清除歷史記錄"""
        calc.add(1, 1)
        calc.clear_history()
        
        assert len(calc.get_history()) == 0


class TestValidateAge:
    """年齡驗證測試"""
    
    def test_valid_adult_age(self):
        """測試有效的成年年齡"""
        assert validate_age(18) is True
        assert validate_age(25) is True
        assert validate_age(65) is True
    
    def test_minor_age(self):
        """測試未成年年齡"""
        assert validate_age(17) is False
        assert validate_age(0) is False
        assert validate_age(16) is False
    
    def test_invalid_age_negative(self):
        """測試負數年齡"""
        with pytest.raises(ValueError, match="年齡不能為負數"):
            validate_age(-1)
    
    def test_invalid_age_too_old(self):
        """測試年齡過大"""
        with pytest.raises(ValueError, match="年齡不能超過 150"):
            validate_age(151)
    
    def test_invalid_age_type(self):
        """測試錯誤的年齡型別"""
        with pytest.raises(TypeError, match="年齡必須是整數"):
            validate_age("25")
        
        with pytest.raises(TypeError, match="年齡必須是整數"):
            validate_age(25.5)
    
    @pytest.mark.parametrize("age,expected", [
        (0, False),
        (17, False),
        (18, True),
        (25, True),
        (65, True),
        (150, True),
    ])
    def test_age_validation_parametrized(self, age, expected):
        """參數化年齡驗證測試"""
        assert validate_age(age) == expected


class TestPasswordValidation:
    """密碼驗證測試"""
    
    def test_valid_passwords(self):
        """測試有效密碼"""
        assert is_valid_password("Password123!") is True
        assert is_valid_password("MySecure@Pass1") is True
        assert is_valid_password("Test1234#") is True
    
    def test_invalid_passwords_too_short(self):
        """測試過短的密碼"""
        assert is_valid_password("Pass1!") is False
        assert is_valid_password("") is False
    
    def test_invalid_passwords_missing_requirements(self):
        """測試缺少要求的密碼"""
        assert is_valid_password("password123!") is False  # 缺少大寫
        assert is_valid_password("PASSWORD123!") is False  # 缺少小寫
        assert is_valid_password("Password!") is False     # 缺少數字
        assert is_valid_password("Password123") is False   # 缺少特殊字符
    
    @pytest.mark.parametrize("password,expected", [
        ("Password123!", True),
        ("password", False),
        ("PASSWORD", False),
        ("12345678", False),
        ("Pass1!", False),  # 太短
        ("password123!", False),  # 缺少大寫
        ("PASSWORD123!", False),  # 缺少小寫
        ("Password!", False),     # 缺少數字
        ("Password123", False),   # 缺少特殊字符
    ])
    def test_password_validation_parametrized(self, password, expected):
        """參數化密碼驗證測試"""
        assert is_valid_password(password) == expected


def test_assert_examples():
    """assert 語句範例測試"""
    # 基本比較
    assert 2 + 2 == 4
    assert 10 > 5
    assert 3 in [1, 2, 3, 4]
    
    # 字串斷言
    text = "Hello, pytest!"
    assert "pytest" in text
    assert text.startswith("Hello")
    assert text.endswith("!")
    assert len(text) == 14
    
    # 列表斷言
    my_list = [1, 2, 3, 4, 5]
    assert len(my_list) == 5
    assert 3 in my_list
    assert 6 not in my_list
    
    # 字典斷言
    user = {"name": "Alice", "age": 30, "active": True}
    assert user["name"] == "Alice"
    assert "email" not in user
    assert user.get("active") is True
    
    # 浮點數比較
    result = 0.1 + 0.2
    assert result == pytest.approx(0.3)
    
    # 型別檢查
    assert isinstance(text, str)
    assert isinstance(my_list, list)
    assert isinstance(user, dict) 