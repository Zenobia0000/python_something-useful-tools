"""
第二章：計算器模組
提供各種數學運算功能
"""

class Calculator:
    """計算器類別"""
    
    def __init__(self):
        """初始化計算器"""
        self.history = []
    
    def add(self, a: float, b: float) -> float:
        """加法運算"""
        result = a + b
        self.history.append(f"{a} + {b} = {result}")
        return result
    
    def subtract(self, a: float, b: float) -> float:
        """減法運算"""
        result = a - b
        self.history.append(f"{a} - {b} = {result}")
        return result
    
    def multiply(self, a: float, b: float) -> float:
        """乘法運算"""
        result = a * b
        self.history.append(f"{a} * {b} = {result}")
        return result
    
    def divide(self, a: float, b: float) -> float:
        """除法運算"""
        if b == 0:
            raise ValueError("除數不能為零")
        result = a / b
        self.history.append(f"{a} / {b} = {result}")
        return result
    
    def power(self, base: float, exponent: float) -> float:
        """次方運算"""
        result = base ** exponent
        self.history.append(f"{base} ^ {exponent} = {result}")
        return result
    
    def square_root(self, number: float) -> float:
        """平方根運算"""
        if number < 0:
            raise ValueError("不能計算負數的平方根")
        result = number ** 0.5
        self.history.append(f"√{number} = {result}")
        return result
    
    def clear_history(self):
        """清除歷史記錄"""
        self.history = []
    
    def get_history(self) -> list:
        """獲取計算歷史"""
        return self.history.copy()


def validate_age(age: int) -> bool:
    """年齡驗證函式"""
    if not isinstance(age, int):
        raise TypeError("年齡必須是整數")
    
    if age < 0:
        raise ValueError("年齡不能為負數")
    elif age > 150:
        raise ValueError("年齡不能超過 150")
    elif age < 18:
        return False
    else:
        return True


def is_valid_password(password: str) -> bool:
    """密碼驗證函式"""
    if len(password) < 8:
        return False
    
    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(c in "!@#$%^&*" for c in password)
    
    return has_upper and has_lower and has_digit and has_special 