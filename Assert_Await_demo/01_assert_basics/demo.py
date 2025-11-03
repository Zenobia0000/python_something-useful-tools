#!/usr/bin/env python3
"""
Assert 基礎語法示範
展示 assert 的基本使用方法與常見應用場景
"""

from typing import List
import math


def safe_sqrt(x: float) -> float:
    """安全平方根計算 - 使用 assert 檢查輸入"""
    assert x >= 0, f"平方根只適用於非負數，得到: {x}"
    return math.sqrt(x)


def validate_email(email: str) -> bool:
    """簡單的電子郵件驗證 - 使用 assert 檢查格式"""
    assert isinstance(email, str), "電子郵件必須是字串"
    assert "@" in email, "電子郵件必須包含 @ 符號"
    assert "." in email.split("@")[1], "網域必須包含 . 符號"
    return True


def calculate_average(numbers: List[float]) -> float:
    """計算平均值 - 使用 assert 檢查輸入條件"""
    assert len(numbers) > 0, "數字列表不能為空"
    assert all(isinstance(n, (int, float)) for n in numbers), "所有元素必須是數字"
    return sum(numbers) / len(numbers)


def demo_basic_usage():
    """示範基本使用方法"""
    print("=== Assert 基礎用法示範 ===\n")
    
    # 1. 成功案例
    print("✅ 成功案例:")
    result = safe_sqrt(16)
    print(f"sqrt(16) = {result}")
    
    email_valid = validate_email("user@example.com")
    print(f"Email 驗證: {email_valid}")
    
    avg = calculate_average([1, 2, 3, 4, 5])
    print(f"平均值: {avg}\n")
    
    # 2. 錯誤案例示範
    print("❌ 錯誤案例示範:")
    
    test_cases = [
        ("負數平方根", lambda: safe_sqrt(-4)),
        ("無效電子郵件", lambda: validate_email("invalid-email")),
        ("空列表平均值", lambda: calculate_average([])),
    ]
    
    for name, test_func in test_cases:
        try:
            test_func()
        except AssertionError as e:
            print(f"{name}: AssertionError - {e}")


def demo_assert_vs_exception():
    """示範 assert 與 exception 的差異"""
    print("\n=== Assert vs Exception 比較 ===\n")
    
    def method_with_assert(x: int) -> int:
        assert x > 0, "x 必須大於 0"  # 開發期檢查
        return x * 2
    
    def method_with_exception(x: int) -> int:
        if x <= 0:
            raise ValueError("x 必須大於 0")  # 正式錯誤處理
        return x * 2
    
    # 測試相同的錯誤輸入
    try:
        method_with_assert(-1)
    except AssertionError as e:
        print(f"Assert 方式: {type(e).__name__} - {e}")
    
    try:
        method_with_exception(-1)
    except ValueError as e:
        print(f"Exception 方式: {type(e).__name__} - {e}")


if __name__ == "__main__":
    demo_basic_usage()
    demo_assert_vs_exception()
    
    print("\n💡 提示:")
    print("- Assert 適合開發期的條件檢查")
    print("- Exception 適合正式的錯誤處理")
    print("- 使用 python -O demo.py 可以關閉所有 assert") 