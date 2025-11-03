"""
第一章：基本測試範例
測試 basic_functions.py 中的函式
"""
import pytest
from basic_functions import add, multiply, divide, is_positive, format_name, validate_email, get_grade


def test_add_positive_numbers():
    """測試正數加法"""
    assert add(2, 3) == 5
    assert add(10, 15) == 25


def test_add_negative_numbers():
    """測試負數加法"""
    assert add(-2, -3) == -5
    assert add(-1, 1) == 0


def test_multiply_basic():
    """測試基本乘法"""
    assert multiply(4, 5) == 20
    assert multiply(3, 7) == 21


def test_multiply_by_zero():
    """測試乘以零"""
    assert multiply(10, 0) == 0
    assert multiply(0, 5) == 0


def test_divide_basic():
    """測試基本除法"""
    assert divide(10, 2) == 5.0
    assert divide(15, 3) == 5.0


def test_divide_by_zero():
    """測試除以零的例外處理"""
    with pytest.raises(ValueError, match="除數不能為零"):
        divide(10, 0)


def test_is_positive():
    """測試正數判斷"""
    assert is_positive(5) is True
    assert is_positive(1) is True
    assert is_positive(0) is False
    assert is_positive(-1) is False


def test_format_name():
    """測試姓名格式化"""
    assert format_name("Alice", "Wang") == "Alice Wang"
    assert format_name("Bob", "Chen") == "Bob Chen"
    assert format_name(" John ", " Doe ") == "John   Doe"


def test_validate_email():
    """測試電子郵件驗證"""
    assert validate_email("test@example.com") is True
    assert validate_email("user@domain.co.uk") is True
    assert validate_email("invalid-email") is False
    assert validate_email("@domain.com") is True


@pytest.mark.parametrize("score, expected_grade", [
    (95, "A"),
    (85, "B"),
    (75, "C"),
    (65, "D"),
    (55, "F"),
    (100, "A"),
    (0, "F"),
])
def test_get_grade(score, expected_grade):
    """參數化測試分數等級"""
    assert get_grade(score) == expected_grade


class TestStringOperations:
    """字串操作測試類別"""
    
    def test_string_contains(self):
        """測試字串包含"""
        text = "Hello, pytest!"
        assert "pytest" in text
        assert "Python" not in text
    
    def test_string_length(self):
        """測試字串長度"""
        assert len("Hello") == 5
        assert len("") == 0
    
    def test_string_case(self):
        """測試字串大小寫"""
        text = "Hello World"
        assert text.upper() == "HELLO WORLD"
        assert text.lower() == "hello world" 