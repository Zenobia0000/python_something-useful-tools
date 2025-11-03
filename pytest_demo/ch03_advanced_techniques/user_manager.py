"""
第三章：使用者管理系統
用於展示 Fixture、參數化測試等進階技巧
"""
from typing import List, Optional, Dict
from datetime import datetime
import re


class User:
    """使用者類別"""
    
    def __init__(self, name: str, email: str, age: int):
        self.name = name
        self.email = email
        self.age = age
        self.created_at = datetime.now()
        self.is_active = True
    
    def is_adult(self) -> bool:
        """判斷是否為成年人"""
        return self.age >= 18
    
    def is_valid_email(self) -> bool:
        """驗證電子郵件格式"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, self.email) is not None
    
    def deactivate(self):
        """停用使用者"""
        self.is_active = False
    
    def activate(self):
        """啟用使用者"""
        self.is_active = True
    
    def to_dict(self) -> Dict:
        """轉換為字典格式"""
        return {
            "name": self.name,
            "email": self.email,
            "age": self.age,
            "created_at": self.created_at.isoformat(),
            "is_active": self.is_active
        }


class UserManager:
    """使用者管理器"""
    
    def __init__(self):
        self.users: List[User] = []
        self._next_id = 1
    
    def add_user(self, user: User) -> bool:
        """添加使用者"""
        if not user.is_valid_email():
            return False
        
        # 檢查電子郵件是否已存在
        if self.get_user_by_email(user.email):
            return False
        
        self.users.append(user)
        return True
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """根據電子郵件獲取使用者"""
        for user in self.users:
            if user.email == email:
                return user
        return None
    
    def get_adult_users(self) -> List[User]:
        """獲取所有成年使用者"""
        return [user for user in self.users if user.is_adult()]
    
    def get_active_users(self) -> List[User]:
        """獲取所有活躍使用者"""
        return [user for user in self.users if user.is_active]
    
    def remove_user(self, email: str) -> bool:
        """移除使用者"""
        user = self.get_user_by_email(email)
        if user:
            self.users.remove(user)
            return True
        return False
    
    def get_user_count(self) -> int:
        """獲取使用者總數"""
        return len(self.users)
    
    def get_users_by_age_range(self, min_age: int, max_age: int) -> List[User]:
        """根據年齡範圍獲取使用者"""
        return [
            user for user in self.users 
            if min_age <= user.age <= max_age
        ]


class DatabaseConnection:
    """模擬資料庫連線"""
    
    def __init__(self, connection_string: str):
        self.connection_string = connection_string
        self.is_connected = False
        self.data = {}
    
    def connect(self):
        """連接資料庫"""
        if "memory" in self.connection_string:
            self.is_connected = True
            return True
        return False
    
    def disconnect(self):
        """斷開資料庫連接"""
        self.is_connected = False
        self.data.clear()
    
    def save_user(self, user_data: Dict) -> int:
        """儲存使用者資料"""
        if not self.is_connected:
            raise ConnectionError("資料庫未連接")
        
        user_id = len(self.data) + 1
        self.data[user_id] = user_data
        return user_id
    
    def get_user(self, user_id: int) -> Optional[Dict]:
        """獲取使用者資料"""
        if not self.is_connected:
            raise ConnectionError("資料庫未連接")
        
        return self.data.get(user_id)
    
    def delete_user(self, user_id: int) -> bool:
        """刪除使用者資料"""
        if not self.is_connected:
            raise ConnectionError("資料庫未連接")
        
        if user_id in self.data:
            del self.data[user_id]
            return True
        return False


class EmailService:
    """模擬電子郵件服務"""
    
    def __init__(self):
        self.sent_emails = []
        self.is_configured = False
    
    def configure(self, smtp_server: str, username: str, password: str):
        """配置郵件服務"""
        self.smtp_server = smtp_server
        self.username = username
        self.password = password
        self.is_configured = True
    
    def send_welcome_email(self, user_email: str) -> bool:
        """發送歡迎郵件"""
        if not self.is_configured:
            raise RuntimeError("郵件服務未配置")
        
        email_data = {
            "to": user_email,
            "subject": "歡迎加入我們的平台",
            "body": f"親愛的使用者，歡迎加入我們的平台！",
            "sent_at": datetime.now()
        }
        
        self.sent_emails.append(email_data)
        return True
    
    def get_sent_emails(self) -> List[Dict]:
        """獲取已發送的郵件列表"""
        return self.sent_emails.copy()


def calculate_user_score(user: User, bonus_points: int = 0) -> int:
    """計算使用者分數"""
    base_score = 100
    
    # 年齡加分
    if user.is_adult():
        base_score += 50
    
    # 電子郵件驗證加分
    if user.is_valid_email():
        base_score += 25
    
    # 活躍使用者加分
    if user.is_active:
        base_score += 25
    
    return base_score + bonus_points 