"""
第一章：基本函式範例
包含用於測試練習的基本函式
"""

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

def is_positive(number: int) -> bool:
    """判斷是否為正數"""
    return number > 0

def format_name(first_name: str, last_name: str) -> str:
    """格式化姓名"""
    return f"{first_name} {last_name}".strip()

def validate_email(email: str) -> bool:
    """簡單的電子郵件驗證"""
    return "@" in email and "." in email

def get_grade(score: int) -> str:
    """根據分數獲取等級"""
    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    elif score >= 70:
        return "C"
    elif score >= 60:
        return "D"
    else:
        return "F" 