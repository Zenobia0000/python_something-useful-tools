"""
第六章：FastAPI 應用程式測試
完整的 Web API 測試範例
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, Mock
import json
from datetime import datetime, timedelta
import jwt
from fastapi_app import (
    app, Database, UserService, ProductService, OrderService, AuthService,
    UserCreate, ProductCreate, OrderCreate, LoginRequest
)


# ===== 測試配置 =====

@pytest.fixture
def test_database():
    """測試資料庫 fixture"""
    return Database(":memory:")

@pytest.fixture
def test_services(test_database):
    """測試服務 fixture"""
    user_service = UserService(test_database)
    product_service = ProductService(test_database)
    order_service = OrderService(test_database, product_service)
    auth_service = AuthService(user_service)
    
    return {
        "user": user_service,
        "product": product_service,
        "order": order_service,
        "auth": auth_service
    }

@pytest.fixture
def client():
    """測試客戶端 fixture"""
    return TestClient(app)

@pytest.fixture
def test_user_data():
    """測試使用者資料"""
    return {
        "name": "測試使用者",
        "email": "test@example.com",
        "password": "password123",
        "age": 25
    }

@pytest.fixture
def test_product_data():
    """測試商品資料"""
    return {
        "name": "測試商品",
        "description": "這是一個測試商品",
        "price": 99.99,
        "category": "electronics",
        "stock": 10
    }

@pytest.fixture
def authenticated_user(client, test_user_data):
    """已認證的使用者 fixture"""
    # 註冊使用者
    response = client.post("/auth/register", json=test_user_data)
    assert response.status_code == 200
    user = response.json()
    
    # 登入獲取令牌
    login_data = {
        "email": test_user_data["email"],
        "password": test_user_data["password"]
    }
    response = client.post("/auth/login", json=login_data)
    assert response.status_code == 200
    token_data = response.json()
    
    return {
        "user": user,
        "token": token_data["access_token"],
        "headers": {"Authorization": f"Bearer {token_data['access_token']}"}
    }


# ===== 基本路由測試 =====

class TestBasicRoutes:
    """基本路由測試"""
    
    def test_root_endpoint(self, client):
        """測試根路徑"""
        response = client.get("/")
        assert response.status_code == 200
        assert response.json() == {"message": "歡迎使用電商 API"}
    
    def test_health_check(self, client):
        """測試健康檢查"""
        response = client.get("/health")
        assert response.status_code == 200
        
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data


# ===== 認證測試 =====

class TestAuthentication:
    """認證相關測試"""
    
    def test_register_new_user(self, client, test_user_data):
        """測試註冊新使用者"""
        response = client.post("/auth/register", json=test_user_data)
        
        assert response.status_code == 200
        user = response.json()
        
        assert user["name"] == test_user_data["name"]
        assert user["email"] == test_user_data["email"]
        assert user["age"] == test_user_data["age"]
        assert user["is_active"] is True
        assert "id" in user
        assert "created_at" in user
        assert "password" not in user  # 密碼不應該在回應中
    
    def test_register_duplicate_email(self, client, test_user_data):
        """測試註冊重複郵件"""
        # 第一次註冊
        response = client.post("/auth/register", json=test_user_data)
        assert response.status_code == 200
        
        # 第二次註冊相同郵件
        response = client.post("/auth/register", json=test_user_data)
        assert response.status_code == 400
        assert "電子郵件已被使用" in response.json()["detail"]
    
    def test_register_invalid_email(self, client, test_user_data):
        """測試註冊無效郵件"""
        test_user_data["email"] = "invalid-email"
        response = client.post("/auth/register", json=test_user_data)
        assert response.status_code == 422  # Validation error
    
    def test_login_success(self, client, test_user_data):
        """測試成功登入"""
        # 先註冊
        client.post("/auth/register", json=test_user_data)
        
        # 登入
        login_data = {
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        }
        response = client.post("/auth/login", json=login_data)
        
        assert response.status_code == 200
        token_data = response.json()
        assert "access_token" in token_data
        assert token_data["token_type"] == "bearer"
    
    def test_login_wrong_password(self, client, test_user_data):
        """測試錯誤密碼登入"""
        # 先註冊
        client.post("/auth/register", json=test_user_data)
        
        # 使用錯誤密碼登入
        login_data = {
            "email": test_user_data["email"],
            "password": "wrong_password"
        }
        response = client.post("/auth/login", json=login_data)
        
        assert response.status_code == 401
        assert "電子郵件或密碼錯誤" in response.json()["detail"]
    
    def test_login_nonexistent_user(self, client):
        """測試不存在的使用者登入"""
        login_data = {
            "email": "nonexistent@example.com",
            "password": "password123"
        }
        response = client.post("/auth/login", json=login_data)
        
        assert response.status_code == 401
        assert "電子郵件或密碼錯誤" in response.json()["detail"]


# ===== 使用者 API 測試 =====

class TestUserAPI:
    """使用者 API 測試"""
    
    def test_get_current_user_profile(self, client, authenticated_user):
        """測試獲取當前使用者資料"""
        response = client.get("/users/me", headers=authenticated_user["headers"])
        
        assert response.status_code == 200
        user = response.json()
        assert user["id"] == authenticated_user["user"]["id"]
        assert user["email"] == authenticated_user["user"]["email"]
    
    def test_get_current_user_unauthorized(self, client):
        """測試未認證獲取使用者資料"""
        response = client.get("/users/me")
        assert response.status_code == 403  # No authorization header
    
    def test_get_current_user_invalid_token(self, client):
        """測試無效令牌"""
        headers = {"Authorization": "Bearer invalid_token"}
        response = client.get("/users/me", headers=headers)
        assert response.status_code == 401
    
    def test_update_current_user(self, client, authenticated_user):
        """測試更新當前使用者"""
        update_data = {
            "name": "更新後的姓名",
            "age": 30
        }
        
        response = client.put(
            "/users/me",
            json=update_data,
            headers=authenticated_user["headers"]
        )
        
        assert response.status_code == 200
        user = response.json()
        assert user["name"] == update_data["name"]
        assert user["age"] == update_data["age"]
    
    def test_update_user_no_fields(self, client, authenticated_user):
        """測試更新使用者但沒有提供欄位"""
        response = client.put(
            "/users/me",
            json={},
            headers=authenticated_user["headers"]
        )
        
        assert response.status_code == 400
        assert "沒有提供更新欄位" in response.json()["detail"]
    
    def test_list_users(self, client, test_user_data):
        """測試列出使用者"""
        # 建立幾個測試使用者
        for i in range(3):
            user_data = test_user_data.copy()
            user_data["email"] = f"user{i}@example.com"
            client.post("/auth/register", json=user_data)
        
        response = client.get("/users")
        assert response.status_code == 200
        
        users = response.json()
        assert len(users) == 3
        assert all("email" in user for user in users)
    
    def test_list_users_with_pagination(self, client, test_user_data):
        """測試分頁列出使用者"""
        # 建立測試使用者
        for i in range(5):
            user_data = test_user_data.copy()
            user_data["email"] = f"user{i}@example.com"
            client.post("/auth/register", json=user_data)
        
        # 測試分頁
        response = client.get("/users?skip=2&limit=2")
        assert response.status_code == 200
        
        users = response.json()
        assert len(users) == 2
    
    def test_get_specific_user(self, client, authenticated_user):
        """測試獲取特定使用者"""
        user_id = authenticated_user["user"]["id"]
        response = client.get(f"/users/{user_id}")
        
        assert response.status_code == 200
        user = response.json()
        assert user["id"] == user_id
    
    def test_get_nonexistent_user(self, client):
        """測試獲取不存在的使用者"""
        response = client.get("/users/999")
        assert response.status_code == 404
        assert "使用者不存在" in response.json()["detail"]


# ===== 商品 API 測試 =====

class TestProductAPI:
    """商品 API 測試"""
    
    def test_create_product(self, client, authenticated_user, test_product_data):
        """測試建立商品"""
        response = client.post(
            "/products",
            json=test_product_data,
            headers=authenticated_user["headers"]
        )
        
        assert response.status_code == 200
        product = response.json()
        
        assert product["name"] == test_product_data["name"]
        assert product["price"] == test_product_data["price"]
        assert product["category"] == test_product_data["category"]
        assert product["stock"] == test_product_data["stock"]
        assert "id" in product
        assert "created_at" in product
    
    def test_create_product_unauthorized(self, client, test_product_data):
        """測試未認證建立商品"""
        response = client.post("/products", json=test_product_data)
        assert response.status_code == 403
    
    def test_list_products(self, client, authenticated_user, test_product_data):
        """測試列出商品"""
        # 建立幾個測試商品
        for i in range(3):
            product_data = test_product_data.copy()
            product_data["name"] = f"商品{i}"
            client.post(
                "/products",
                json=product_data,
                headers=authenticated_user["headers"]
            )
        
        response = client.get("/products")
        assert response.status_code == 200
        
        products = response.json()
        assert len(products) == 3
    
    def test_list_products_by_category(self, client, authenticated_user, test_product_data):
        """測試根據類別列出商品"""
        # 建立不同類別的商品
        categories = ["electronics", "books", "electronics"]
        for i, category in enumerate(categories):
            product_data = test_product_data.copy()
            product_data["name"] = f"商品{i}"
            product_data["category"] = category
            client.post(
                "/products",
                json=product_data,
                headers=authenticated_user["headers"]
            )
        
        # 篩選 electronics 類別
        response = client.get("/products?category=electronics")
        assert response.status_code == 200
        
        products = response.json()
        assert len(products) == 2
        assert all(p["category"] == "electronics" for p in products)
    
    def test_get_specific_product(self, client, authenticated_user, test_product_data):
        """測試獲取特定商品"""
        # 建立商品
        response = client.post(
            "/products",
            json=test_product_data,
            headers=authenticated_user["headers"]
        )
        product_id = response.json()["id"]
        
        # 獲取商品
        response = client.get(f"/products/{product_id}")
        assert response.status_code == 200
        
        product = response.json()
        assert product["id"] == product_id
        assert product["name"] == test_product_data["name"]
    
    def test_get_nonexistent_product(self, client):
        """測試獲取不存在的商品"""
        response = client.get("/products/999")
        assert response.status_code == 404
        assert "商品不存在" in response.json()["detail"]


# ===== 訂單 API 測試 =====

class TestOrderAPI:
    """訂單 API 測試"""
    
    @pytest.fixture
    def test_product(self, client, authenticated_user, test_product_data):
        """建立測試商品 fixture"""
        response = client.post(
            "/products",
            json=test_product_data,
            headers=authenticated_user["headers"]
        )
        return response.json()
    
    def test_create_order(self, client, authenticated_user, test_product):
        """測試建立訂單"""
        order_data = {
            "product_id": test_product["id"],
            "quantity": 2
        }
        
        response = client.post(
            "/orders",
            json=order_data,
            headers=authenticated_user["headers"]
        )
        
        assert response.status_code == 200
        order = response.json()
        
        assert order["product_id"] == test_product["id"]
        assert order["quantity"] == 2
        assert order["unit_price"] == test_product["price"]
        assert order["total_price"] == test_product["price"] * 2
        assert order["user_id"] == authenticated_user["user"]["id"]
        assert order["status"] == "pending"
    
    def test_create_order_insufficient_stock(self, client, authenticated_user, test_product):
        """測試庫存不足的訂單"""
        order_data = {
            "product_id": test_product["id"],
            "quantity": 20  # 超過庫存
        }
        
        response = client.post(
            "/orders",
            json=order_data,
            headers=authenticated_user["headers"]
        )
        
        assert response.status_code == 400
        assert "庫存不足" in response.json()["detail"]
    
    def test_create_order_nonexistent_product(self, client, authenticated_user):
        """測試不存在商品的訂單"""
        order_data = {
            "product_id": 999,
            "quantity": 1
        }
        
        response = client.post(
            "/orders",
            json=order_data,
            headers=authenticated_user["headers"]
        )
        
        assert response.status_code == 404
        assert "商品不存在" in response.json()["detail"]
    
    def test_create_order_unauthorized(self, client, test_product):
        """測試未認證建立訂單"""
        order_data = {
            "product_id": test_product["id"],
            "quantity": 1
        }
        
        response = client.post("/orders", json=order_data)
        assert response.status_code == 403
    
    def test_get_my_orders(self, client, authenticated_user, test_product):
        """測試獲取我的訂單"""
        # 建立幾個訂單
        for i in range(2):
            order_data = {
                "product_id": test_product["id"],
                "quantity": 1
            }
            client.post(
                "/orders",
                json=order_data,
                headers=authenticated_user["headers"]
            )
        
        response = client.get("/orders/me", headers=authenticated_user["headers"])
        assert response.status_code == 200
        
        orders = response.json()
        assert len(orders) == 2
        assert all(o["user_id"] == authenticated_user["user"]["id"] for o in orders)
    
    def test_get_specific_order(self, client, authenticated_user, test_product):
        """測試獲取特定訂單"""
        # 建立訂單
        order_data = {
            "product_id": test_product["id"],
            "quantity": 1
        }
        response = client.post(
            "/orders",
            json=order_data,
            headers=authenticated_user["headers"]
        )
        order_id = response.json()["id"]
        
        # 獲取訂單
        response = client.get(
            f"/orders/{order_id}",
            headers=authenticated_user["headers"]
        )
        
        assert response.status_code == 200
        order = response.json()
        assert order["id"] == order_id
    
    def test_get_order_forbidden(self, client, authenticated_user, test_product, test_user_data):
        """測試獲取其他使用者的訂單"""
        # 建立另一個使用者和訂單
        other_user_data = test_user_data.copy()
        other_user_data["email"] = "other@example.com"
        client.post("/auth/register", json=other_user_data)
        
        # 其他使用者登入
        login_response = client.post("/auth/login", json={
            "email": other_user_data["email"],
            "password": other_user_data["password"]
        })
        other_token = login_response.json()["access_token"]
        other_headers = {"Authorization": f"Bearer {other_token}"}
        
        # 其他使用者建立訂單
        order_data = {
            "product_id": test_product["id"],
            "quantity": 1
        }
        response = client.post("/orders", json=order_data, headers=other_headers)
        order_id = response.json()["id"]
        
        # 當前使用者嘗試查看其他使用者的訂單
        response = client.get(
            f"/orders/{order_id}",
            headers=authenticated_user["headers"]
        )
        
        assert response.status_code == 403
        assert "無權查看此訂單" in response.json()["detail"]


# ===== 服務層測試 =====

class TestServices:
    """服務層測試"""
    
    def test_user_service_password_hashing(self, test_services):
        """測試密碼雜湊"""
        user_service = test_services["user"]
        
        password = "test_password"
        hash1 = user_service.hash_password(password)
        hash2 = user_service.hash_password(password)
        
        # 相同密碼應該產生相同雜湊
        assert hash1 == hash2
        
        # 驗證密碼
        assert user_service.verify_password(password, hash1) is True
        assert user_service.verify_password("wrong_password", hash1) is False
    
    def test_auth_service_token_creation(self, test_services):
        """測試令牌建立和驗證"""
        auth_service = test_services["auth"]
        
        # 建立令牌
        data = {"sub": "test@example.com"}
        token = auth_service.create_access_token(data)
        
        # 驗證令牌
        payload = auth_service.verify_token(token)
        assert payload["email"] == "test@example.com"
    
    def test_auth_service_expired_token(self, test_services):
        """測試過期令牌"""
        auth_service = test_services["auth"]
        
        # 模擬過期令牌
        past_time = datetime.utcnow() - timedelta(minutes=1)
        data = {"sub": "test@example.com", "exp": past_time}
        
        token = jwt.encode(data, auth_service.SECRET_KEY, algorithm=auth_service.ALGORITHM)
        
        # 驗證應該失敗
        payload = auth_service.verify_token(token)
        assert payload is None
    
    def test_product_service_stock_update(self, test_services):
        """測試商品庫存更新"""
        product_service = test_services["product"]
        
        # 建立商品
        product_data = ProductCreate(
            name="測試商品",
            price=99.99,
            category="test",
            stock=10
        )
        product = product_service.create_product(product_data)
        
        # 減少庫存
        updated_product = product_service.update_stock(product.id, -3)
        assert updated_product.stock == 7
        
        # 增加庫存
        updated_product = product_service.update_stock(product.id, 5)
        assert updated_product.stock == 12


# ===== 整合測試 =====

class TestIntegration:
    """整合測試"""
    
    def test_complete_order_flow(self, client, test_user_data, test_product_data):
        """測試完整訂單流程"""
        # 1. 註冊使用者
        response = client.post("/auth/register", json=test_user_data)
        assert response.status_code == 200
        
        # 2. 登入
        login_data = {
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        }
        response = client.post("/auth/login", json=login_data)
        assert response.status_code == 200
        
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # 3. 建立商品
        response = client.post("/products", json=test_product_data, headers=headers)
        assert response.status_code == 200
        product = response.json()
        
        # 4. 建立訂單
        order_data = {
            "product_id": product["id"],
            "quantity": 2
        }
        response = client.post("/orders", json=order_data, headers=headers)
        assert response.status_code == 200
        order = response.json()
        
        # 5. 驗證訂單
        assert order["quantity"] == 2
        assert order["total_price"] == product["price"] * 2
        
        # 6. 驗證庫存減少
        response = client.get(f"/products/{product['id']}")
        updated_product = response.json()
        assert updated_product["stock"] == test_product_data["stock"] - 2
        
        # 7. 查看訂單列表
        response = client.get("/orders/me", headers=headers)
        orders = response.json()
        assert len(orders) == 1
        assert orders[0]["id"] == order["id"]


# ===== 錯誤處理測試 =====

class TestErrorHandling:
    """錯誤處理測試"""
    
    def test_invalid_json_request(self, client):
        """測試無效 JSON 請求"""
        response = client.post(
            "/auth/register",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422
    
    def test_missing_required_fields(self, client):
        """測試缺少必要欄位"""
        incomplete_data = {"name": "Test"}  # 缺少 email
        response = client.post("/auth/register", json=incomplete_data)
        assert response.status_code == 422
    
    def test_database_connection_error(self, client):
        """測試資料庫連接錯誤"""
        with patch('fastapi_app.Database') as mock_db:
            mock_db.side_effect = Exception("Database connection failed")
            
            # 這個測試需要重新初始化應用程式或使用依賴注入覆蓋
            # 在實際應用中，我們會使用 FastAPI 的依賴注入機制
            pass  # 簡化示例


# ===== 性能測試 =====

@pytest.mark.slow
class TestPerformance:
    """性能測試"""
    
    def test_bulk_user_creation(self, client):
        """測試批量建立使用者"""
        import time
        
        start_time = time.time()
        
        # 建立 100 個使用者
        for i in range(100):
            user_data = {
                "name": f"User{i}",
                "email": f"user{i}@example.com",
                "password": "password123",
                "age": 25
            }
            response = client.post("/auth/register", json=user_data)
            assert response.status_code == 200
        
        end_time = time.time()
        duration = end_time - start_time
        
        # 應該在合理時間內完成
        assert duration < 30.0  # 30 秒內
        
        # 驗證所有使用者都已建立
        response = client.get("/users?limit=200")
        users = response.json()
        assert len(users) == 100 