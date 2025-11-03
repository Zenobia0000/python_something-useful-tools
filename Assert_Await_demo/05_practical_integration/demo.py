#!/usr/bin/env python3
"""
實務整合範例示範
展示 assert 與 await 在實際應用中的結合使用
"""

import asyncio
import json
import random
import time
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import uuid


@dataclass
class User:
    """使用者資料模型"""
    id: str
    name: str
    email: str
    age: int
    created_at: datetime = None
    
    def __post_init__(self):
        """初始化後驗證 - 使用 assert 確保資料完整性"""
        assert isinstance(self.name, str) and len(self.name.strip()) > 0, "姓名不能為空"
        assert isinstance(self.email, str) and "@" in self.email, "電子郵件格式無效"
        assert isinstance(self.age, int) and 13 <= self.age <= 120, f"年齡必須在 13-120 之間: {self.age}"
        
        if self.created_at is None:
            self.created_at = datetime.now()


@dataclass
class APIResponse:
    """API 回應資料模型"""
    success: bool
    data: Any = None
    error: str = None
    timestamp: datetime = None
    processing_time: float = 0.0
    
    def __post_init__(self):
        """確保回應格式正確性"""
        if self.timestamp is None:
            self.timestamp = datetime.now()
        
        # 後置條件檢查
        assert isinstance(self.success, bool), "success 必須是布林值"
        if not self.success:
            assert self.error is not None, "失敗回應必須包含錯誤訊息"


class UserDatabase:
    """模擬使用者資料庫 - 結合 assert 驗證與 await 非同步操作"""
    
    def __init__(self):
        self.users: Dict[str, User] = {}
        self.connection_pool_size = 5
        self.current_connections = 0
    
    async def _simulate_db_delay(self, operation: str = "query") -> None:
        """模擬資料庫延遲"""
        delays = {"query": 0.1, "insert": 0.2, "update": 0.15, "delete": 0.1}
        await asyncio.sleep(delays.get(operation, 0.1))
    
    async def create_user(self, user_data: Dict[str, Any]) -> APIResponse:
        """建立使用者 - 展示輸入驗證與非同步處理的結合"""
        start_time = time.time()
        
        try:
            # 前置條件檢查 - 使用 assert 驗證輸入
            assert isinstance(user_data, dict), "使用者資料必須是字典格式"
            assert "name" in user_data, "缺少必要欄位: name"
            assert "email" in user_data, "缺少必要欄位: email"
            assert "age" in user_data, "缺少必要欄位: age"
            
            # 模擬連接池檢查
            assert self.current_connections < self.connection_pool_size, "資料庫連接池已滿"
            
            self.current_connections += 1
            
            # 建立使用者物件 (這裡會觸發 User.__post_init__ 中的驗證)
            user_id = str(uuid.uuid4())
            user = User(
                id=user_id,
                name=user_data["name"],
                email=user_data["email"],
                age=user_data["age"]
            )
            
            # 檢查電子郵件是否已存在
            email_exists = await self._check_email_exists(user.email)
            assert not email_exists, f"電子郵件已存在: {user.email}"
            
            # 非同步資料庫插入操作
            await self._simulate_db_delay("insert")
            self.users[user_id] = user
            
            # 後置條件檢查
            assert user_id in self.users, "使用者建立失敗"
            assert self.users[user_id].email == user.email, "資料儲存不一致"
            
            processing_time = time.time() - start_time
            
            return APIResponse(
                success=True,
                data=asdict(user),
                processing_time=processing_time
            )
            
        except AssertionError as e:
            return APIResponse(
                success=False,
                error=f"驗證失敗: {str(e)}",
                processing_time=time.time() - start_time
            )
        except Exception as e:
            return APIResponse(
                success=False,
                error=f"系統錯誤: {str(e)}",
                processing_time=time.time() - start_time
            )
        finally:
            self.current_connections = max(0, self.current_connections - 1)
    
    async def _check_email_exists(self, email: str) -> bool:
        """檢查電子郵件是否存在"""
        await self._simulate_db_delay("query")
        return any(user.email == email for user in self.users.values())
    
    async def get_user(self, user_id: str) -> APIResponse:
        """取得使用者 - 展示查詢驗證"""
        start_time = time.time()
        
        try:
            # 輸入驗證
            assert isinstance(user_id, str) and user_id.strip(), "使用者 ID 不能為空"
            
            # 非同步查詢
            await self._simulate_db_delay("query")
            
            if user_id in self.users:
                user = self.users[user_id]
                # 確保回傳的資料完整
                assert hasattr(user, 'id') and hasattr(user, 'email'), "使用者資料不完整"
                
                return APIResponse(
                    success=True,
                    data=asdict(user),
                    processing_time=time.time() - start_time
                )
            else:
                return APIResponse(
                    success=False,
                    error=f"找不到使用者: {user_id}",
                    processing_time=time.time() - start_time
                )
                
        except Exception as e:
            return APIResponse(
                success=False,
                error=f"查詢錯誤: {str(e)}",
                processing_time=time.time() - start_time
            )
    
    async def update_user(self, user_id: str, update_data: Dict[str, Any]) -> APIResponse:
        """更新使用者 - 展示更新操作的完整驗證流程"""
        start_time = time.time()
        
        try:
            # 前置條件驗證
            assert isinstance(user_id, str) and user_id.strip(), "使用者 ID 無效"
            assert isinstance(update_data, dict), "更新資料必須是字典格式"
            assert len(update_data) > 0, "更新資料不能為空"
            
            # 檢查使用者存在
            await self._simulate_db_delay("query")
            assert user_id in self.users, f"使用者不存在: {user_id}"
            
            current_user = self.users[user_id]
            original_data = asdict(current_user)
            
            # 驗證更新欄位
            allowed_fields = {"name", "email", "age"}
            for field in update_data:
                assert field in allowed_fields, f"不允許更新欄位: {field}"
            
            # 執行更新 - 保留原始驗證邏輯
            if "name" in update_data:
                assert isinstance(update_data["name"], str) and len(update_data["name"].strip()) > 0, "姓名不能為空"
                current_user.name = update_data["name"]
            
            if "email" in update_data:
                new_email = update_data["email"]
                assert isinstance(new_email, str) and "@" in new_email, "電子郵件格式無效"
                if new_email != current_user.email:
                    email_exists = await self._check_email_exists(new_email)
                    assert not email_exists, f"電子郵件已存在: {new_email}"
                current_user.email = new_email
            
            if "age" in update_data:
                new_age = update_data["age"]
                assert isinstance(new_age, int) and 13 <= new_age <= 120, f"年齡無效: {new_age}"
                current_user.age = new_age
            
            # 非同步更新操作
            await self._simulate_db_delay("update")
            
            # 後置條件檢查 - 確保資料已更新
            for field, value in update_data.items():
                current_value = getattr(current_user, field)
                assert current_value == value, f"欄位 {field} 更新失敗"
            
            return APIResponse(
                success=True,
                data={
                    "user": asdict(current_user),
                    "updated_fields": list(update_data.keys()),
                    "original_data": original_data
                },
                processing_time=time.time() - start_time
            )
            
        except Exception as e:
            return APIResponse(
                success=False,
                error=f"更新失敗: {str(e)}",
                processing_time=time.time() - start_time
            )


class DataProcessor:
    """資料處理器 - 展示批次處理與驗證的結合"""
    
    def __init__(self, batch_size: int = 10):
        assert batch_size > 0, "批次大小必須大於 0"
        self.batch_size = batch_size
    
    async def process_user_batch(self, user_data_list: List[Dict[str, Any]], 
                                 database: UserDatabase) -> Dict[str, Any]:
        """批次處理使用者資料"""
        # 前置條件檢查
        assert isinstance(user_data_list, list), "輸入必須是列表"
        assert len(user_data_list) > 0, "使用者資料列表不能為空"
        
        start_time = time.time()
        results = {"success": [], "failed": [], "stats": {}}
        
        # 分批處理
        for i in range(0, len(user_data_list), self.batch_size):
            batch = user_data_list[i:i + self.batch_size]
            print(f"📦 處理批次 {i//self.batch_size + 1}: {len(batch)} 筆資料")
            
            # 並發處理批次內的資料
            batch_tasks = [
                database.create_user(user_data) 
                for user_data in batch
            ]
            
            batch_results = await asyncio.gather(*batch_tasks, return_exceptions=True)
            
            # 分類結果
            for user_data, result in zip(batch, batch_results):
                if isinstance(result, Exception):
                    results["failed"].append({
                        "data": user_data,
                        "error": str(result)
                    })
                elif result.success:
                    results["success"].append(result.data)
                else:
                    results["failed"].append({
                        "data": user_data,
                        "error": result.error
                    })
            
            # 批次間小延遲
            await asyncio.sleep(0.05)
        
        # 統計資訊
        total_time = time.time() - start_time
        results["stats"] = {
            "total_processed": len(user_data_list),
            "success_count": len(results["success"]),
            "failed_count": len(results["failed"]),
            "success_rate": len(results["success"]) / len(user_data_list) * 100,
            "processing_time": total_time,
            "throughput": len(user_data_list) / total_time
        }
        
        # 後置條件檢查
        assert (len(results["success"]) + len(results["failed"])) == len(user_data_list), "處理數量不符"
        
        return results


async def demonstrate_integration():
    """示範整合應用"""
    print("🎯 Assert & Await 實務整合示範\n")
    
    # 建立資料庫和處理器
    database = UserDatabase()
    processor = DataProcessor(batch_size=3)
    
    # 1. 單一使用者操作示範
    print("=== 單一使用者操作 ===")
    
    # 建立使用者
    user_data = {
        "name": "張小明",
        "email": "ming@example.com",
        "age": 25
    }
    
    create_result = await database.create_user(user_data)
    if create_result.success:
        user_id = create_result.data["id"]
        print(f"✅ 使用者建立成功: {create_result.data['name']}")
        print(f"⏱️  處理時間: {create_result.processing_time:.3f}s")
        
        # 查詢使用者
        get_result = await database.get_user(user_id)
        if get_result.success:
            print(f"✅ 查詢成功: {get_result.data['email']}")
        
        # 更新使用者
        update_data = {"age": 26}
        update_result = await database.update_user(user_id, update_data)
        if update_result.success:
            print(f"✅ 更新成功: 年齡 -> {update_result.data['user']['age']}")
    
    print()
    
    # 2. 批次處理示範
    print("=== 批次處理示範 ===")
    
    # 產生測試資料
    test_users = [
        {"name": f"使用者{i:02d}", "email": f"user{i:02d}@test.com", "age": 20 + i}
        for i in range(1, 13)  # 12 個使用者
    ]
    
    # 加入一些無效資料測試錯誤處理
    test_users.extend([
        {"name": "", "email": "invalid1@test.com", "age": 25},  # 無效姓名
        {"name": "測試", "email": "invalid", "age": 25},        # 無效電子郵件
        {"name": "測試", "email": "valid@test.com", "age": 200}  # 無效年齡
    ])
    
    batch_results = await processor.process_user_batch(test_users, database)
    
    # 顯示批次處理結果
    stats = batch_results["stats"]
    print(f"📊 批次處理統計:")
    print(f"   總處理: {stats['total_processed']} 筆")
    print(f"   成功: {stats['success_count']} 筆")
    print(f"   失敗: {stats['failed_count']} 筆")
    print(f"   成功率: {stats['success_rate']:.1f}%")
    print(f"   處理時間: {stats['processing_time']:.3f}s")
    print(f"   吞吐量: {stats['throughput']:.1f} 筆/秒")
    
    if batch_results["failed"]:
        print("\n❌ 失敗案例:")
        for i, failed in enumerate(batch_results["failed"][:3], 1):  # 只顯示前 3 個
            print(f"   {i}. {failed['error']}")


async def demonstrate_error_handling():
    """示範錯誤處理與恢復機制"""
    print("\n=== 錯誤處理示範 ===")
    
    database = UserDatabase()
    
    # 測試各種錯誤情況
    error_test_cases = [
        ("空資料", {}),
        ("缺少欄位", {"name": "測試"}),
        ("無效年齡", {"name": "測試", "email": "test@test.com", "age": -5}),
        ("無效電子郵件", {"name": "測試", "email": "invalid", "age": 25}),
    ]
    
    for test_name, test_data in error_test_cases:
        result = await database.create_user(test_data)
        if not result.success:
            print(f"❌ {test_name}: {result.error}")
        else:
            print(f"⚠️  {test_name}: 意外成功")


async def main():
    """主要示範函式"""
    await demonstrate_integration()
    await demonstrate_error_handling()
    
    print("\n🎓 實務整合重點:")
    print("- Assert 確保資料完整性與系統穩定性")
    print("- Await 提升系統效能與使用者體驗")
    print("- 結合使用可建立可靠且高效的應用程式")
    print("- 適當的錯誤處理機制不可或缺")


if __name__ == "__main__":
    asyncio.run(main()) 