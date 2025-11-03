#!/usr/bin/env python3
"""
Assert 除錯應用示範
展示如何使用 assert 進行有效的程式除錯
"""

import os
from typing import List, Dict, Any
from dataclasses import dataclass

# 除錯模式控制
DEBUG = os.getenv("DEBUG", "false").lower() == "true"


@dataclass
class User:
    """使用者資料類別"""
    id: int
    name: str
    email: str
    age: int
    
    def __post_init__(self):
        """使用 assert 進行資料驗證 - 不變條件檢查"""
        assert isinstance(self.id, int) and self.id > 0, f"ID 必須是正整數: {self.id}"
        assert isinstance(self.name, str) and len(self.name) > 0, f"姓名不能為空: {self.name}"
        assert "@" in self.email, f"電子郵件格式錯誤: {self.email}"
        assert 0 <= self.age <= 150, f"年齡超出合理範圍: {self.age}"


class UserManager:
    """使用者管理類別 - 展示前置/後置條件檢查"""
    
    def __init__(self):
        self.users: List[User] = []
        self._next_id = 1
    
    def add_user(self, name: str, email: str, age: int) -> User:
        """新增使用者 - 前置條件檢查"""
        # 前置條件檢查
        assert isinstance(name, str) and name.strip(), "姓名必須是非空字串"
        assert isinstance(email, str) and "@" in email, "電子郵件格式無效"
        assert isinstance(age, int) and 0 <= age <= 150, "年齡必須在 0-150 之間"
        assert not self.email_exists(email), f"電子郵件已存在: {email}"
        
        if DEBUG:
            print(f"🔍 新增使用者前置條件檢查通過: {name}, {email}, {age}")
        
        # 執行業務邏輯
        user = User(self._next_id, name.strip(), email.lower(), age)
        self.users.append(user)
        self._next_id += 1
        
        # 後置條件檢查
        assert len(self.users) > 0, "使用者列表不應為空"
        assert self.users[-1].id == user.id, "新增的使用者 ID 不符"
        
        if DEBUG:
            print(f"✅ 新增使用者後置條件檢查通過: {user}")
        
        return user
    
    def email_exists(self, email: str) -> bool:
        """檢查電子郵件是否已存在"""
        return any(user.email == email.lower() for user in self.users)
    
    def get_user_by_id(self, user_id: int) -> User:
        """根據 ID 取得使用者"""
        # 前置條件檢查
        assert isinstance(user_id, int) and user_id > 0, f"無效的使用者 ID: {user_id}"
        
        # 查找使用者
        for user in self.users:
            if user.id == user_id:
                # 後置條件檢查
                assert user.id == user_id, "回傳的使用者 ID 不符"
                return user
        
        raise ValueError(f"找不到 ID 為 {user_id} 的使用者")
    
    def update_user_age(self, user_id: int, new_age: int) -> None:
        """更新使用者年齡 - 展示狀態不變條件"""
        # 前置條件
        assert isinstance(new_age, int) and 0 <= new_age <= 150, f"無效年齡: {new_age}"
        
        user = self.get_user_by_id(user_id)
        old_age = user.age
        original_user_count = len(self.users)
        
        # 執行更新
        user.age = new_age
        
        # 不變條件檢查 - 確保其他狀態未被意外修改
        assert len(self.users) == original_user_count, "使用者數量不應改變"
        assert user.id == user_id, "使用者 ID 不應改變"
        assert user.age == new_age, "年齡更新失敗"
        
        if DEBUG:
            print(f"🔄 年齡更新: {user.name} 從 {old_age} 歲變更為 {new_age} 歲")


def bubble_sort_with_assertion(arr: List[int]) -> List[int]:
    """氣泡排序演算法 - 展示迴圈不變條件檢查"""
    # 前置條件
    assert isinstance(arr, list), "輸入必須是列表"
    assert all(isinstance(x, int) for x in arr), "所有元素必須是整數"
    
    arr = arr.copy()  # 避免修改原始陣列
    n = len(arr)
    
    for i in range(n):
        # 迴圈不變條件：前 i 個元素已排序完成
        if i > 0 and DEBUG:
            assert all(arr[j] <= arr[j+1] for j in range(n-i, n-1)), \
                f"排序不變條件失敗於第 {i} 輪"
        
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
    
    # 後置條件
    assert len(arr) == n, "陣列長度改變"
    assert all(arr[i] <= arr[i+1] for i in range(len(arr)-1)), "排序結果錯誤"
    
    return arr


def demo_debugging_techniques():
    """示範各種除錯技巧"""
    print("=== Assert 除錯技巧示範 ===\n")
    
    # 1. 資料類別驗證
    print("1️⃣ 資料類別驗證:")
    try:
        user1 = User(1, "張三", "zhang@example.com", 25)
        print(f"✅ 有效使用者: {user1.name}")
        
        # 嘗試建立無效使用者
        user2 = User(-1, "", "invalid-email", 200)
    except AssertionError as e:
        print(f"❌ 捕獲無效資料: {e}")
    
    print()
    
    # 2. 使用者管理系統
    print("2️⃣ 使用者管理系統:")
    manager = UserManager()
    
    # 成功案例
    user = manager.add_user("李四", "li@example.com", 30)
    print(f"✅ 新增使用者成功: {user.name}")
    
    # 更新年齡
    manager.update_user_age(user.id, 31)
    print(f"✅ 年齡更新成功: {user.age} 歲")
    
    # 錯誤案例
    try:
        manager.add_user("", "invalid", -5)
    except AssertionError as e:
        print(f"❌ 新增失敗: {e}")
    
    print()
    
    # 3. 排序演算法驗證
    print("3️⃣ 排序演算法驗證:")
    test_array = [64, 34, 25, 12, 22, 11, 90]
    print(f"原始陣列: {test_array}")
    
    sorted_array = bubble_sort_with_assertion(test_array)
    print(f"排序結果: {sorted_array}")
    print("✅ 排序驗證通過")


def demo_conditional_debugging():
    """示範條件式除錯"""
    print("\n=== 條件式除錯示範 ===\n")
    
    def process_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """資料處理函式 - 使用條件式除錯"""
        if DEBUG:
            print(f"🔍 處理資料: {data}")
            assert isinstance(data, dict), f"資料必須是字典: {type(data)}"
            assert "required_field" in data, f"缺少必要欄位: {list(data.keys())}"
        else:
            assert isinstance(data, dict), "資料格式錯誤"
            assert "required_field" in data, "缺少必要欄位"
        
        # 處理邏輯
        result = {"processed": True, "original": data}
        
        if DEBUG:
            print(f"🔍 處理結果: {result}")
        
        return result
    
    # 測試資料
    valid_data = {"required_field": "value", "optional": "data"}
    result = process_data(valid_data)
    print(f"處理成功: {result['processed']}")
    
    # 測試無效資料
    try:
        invalid_data = {"wrong_field": "value"}
        process_data(invalid_data)
    except AssertionError as e:
        print(f"❌ 處理失敗: {e}")


if __name__ == "__main__":
    print(f"除錯模式: {'開啟' if DEBUG else '關閉'}")
    print("💡 使用 DEBUG=true python demo.py 開啟詳細除錯\n")
    
    demo_debugging_techniques()
    demo_conditional_debugging()
    
    print("\n📝 除錯技巧總結:")
    print("- 前置條件：驗證輸入參數")
    print("- 後置條件：驗證函式結果")
    print("- 不變條件：確保狀態一致性")
    print("- 條件式除錯：依環境調整詳細程度") 