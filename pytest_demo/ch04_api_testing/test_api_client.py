"""
第四章：API 測試範例
展示 HTTP 請求測試和模擬技巧
"""
import pytest
import httpx
from api_client import (
    UserAPIClient, ProductAPIClient, OrderAPIClient, WeatherAPIClient,
    validate_api_response, handle_api_error, APIClientManager
)


# ===== Fixtures =====

@pytest.fixture
def user_api_client():
    """使用者 API 客戶端"""
    client = UserAPIClient("https://api.example.com", "test-token")
    yield client
    client.close()

@pytest.fixture
def product_api_client():
    """商品 API 客戶端"""
    client = ProductAPIClient("https://api.example.com")
    yield client
    client.close()

@pytest.fixture
def order_api_client():
    """訂單 API 客戶端"""
    client = OrderAPIClient("https://api.example.com")
    yield client
    client.close()

@pytest.fixture
def api_manager():
    """API 客戶端管理器"""
    manager = APIClientManager("https://api.example.com", "test-token")
    yield manager
    manager.close_all()


# ===== 基本 API 測試 =====

class TestUserAPIClient:
    """使用者 API 客戶端測試"""
    
    def test_get_users_success(self, httpx_mock, user_api_client):
        """測試成功獲取使用者列表"""
        mock_response = {
            "users": [
                {"id": 1, "name": "Alice", "email": "alice@example.com"},
                {"id": 2, "name": "Bob", "email": "bob@example.com"}
            ],
            "total": 2,
            "page": 1
        }
        
        httpx_mock.add_response(
            method="GET",
            url="https://api.example.com/users",
            json=mock_response,
            status_code=200
        )
        
        result = user_api_client.get_users()
        
        assert result["total"] == 2
        assert len(result["users"]) == 2
        assert result["users"][0]["name"] == "Alice"
    
    def test_get_user_by_id(self, httpx_mock, user_api_client):
        """測試根據 ID 獲取使用者"""
        mock_user = {
            "id": 1,
            "name": "Alice",
            "email": "alice@example.com",
            "age": 30,
            "created_at": "2023-01-01T00:00:00Z"
        }
        
        httpx_mock.add_response(
            method="GET",
            url="https://api.example.com/users/1",
            json=mock_user,
            status_code=200
        )
        
        result = user_api_client.get_user(1)
        
        assert result["id"] == 1
        assert result["name"] == "Alice"
        assert result["email"] == "alice@example.com"
    
    def test_create_user_success(self, httpx_mock, user_api_client):
        """測試成功建立使用者"""
        user_data = {
            "name": "Charlie",
            "email": "charlie@example.com",
            "age": 25
        }
        
        mock_response = {
            "id": 3,
            "name": "Charlie",
            "email": "charlie@example.com",
            "age": 25,
            "created_at": "2023-01-01T00:00:00Z"
        }
        
        httpx_mock.add_response(
            method="POST",
            url="https://api.example.com/users",
            json=mock_response,
            status_code=201
        )
        
        result = user_api_client.create_user(user_data)
        
        assert result["id"] == 3
        assert result["name"] == "Charlie"
        assert result["email"] == "charlie@example.com"
    
    def test_user_not_found(self, httpx_mock, user_api_client):
        """測試使用者不存在的情況"""
        httpx_mock.add_response(
            method="GET",
            url="https://api.example.com/users/999",
            json={"error": "User not found"},
            status_code=404
        )
        
        with pytest.raises(httpx.HTTPStatusError):
            user_api_client.get_user(999)
    
    def test_delete_user_success(self, httpx_mock, user_api_client):
        """測試成功刪除使用者"""
        httpx_mock.add_response(
            method="DELETE",
            url="https://api.example.com/users/1",
            status_code=204
        )
        
        result = user_api_client.delete_user(1)
        assert result is True
    
    def test_search_users(self, httpx_mock, user_api_client):
        """測試搜尋使用者"""
        mock_response = {
            "users": [
                {"id": 1, "name": "Alice", "email": "alice@example.com"}
            ],
            "total": 1,
            "query": "alice"
        }
        
        httpx_mock.add_response(
            method="GET",
            url="https://api.example.com/users/search?q=alice&limit=10",
            json=mock_response,
            status_code=200
        )
        
        result = user_api_client.search_users("alice")
        
        assert result["total"] == 1
        assert result["query"] == "alice"
        assert len(result["users"]) == 1


class TestProductAPIClient:
    """商品 API 客戶端測試"""
    
    def test_get_products_with_category(self, httpx_mock, product_api_client):
        """測試根據類別獲取商品"""
        mock_response = {
            "products": [
                {"id": 1, "name": "Laptop", "price": 999.99, "category": "electronics"},
                {"id": 2, "name": "Mouse", "price": 29.99, "category": "electronics"}
            ],
            "total": 2,
            "page": 1,
            "category": "electronics"
        }
        
        httpx_mock.add_response(
            method="GET",
            url="https://api.example.com/products?page=1&category=electronics",
            json=mock_response,
            status_code=200
        )
        
        result = product_api_client.get_products(category="electronics")
        
        assert result["total"] == 2
        assert result["category"] == "electronics"
        assert len(result["products"]) == 2
    
    def test_create_product(self, httpx_mock, product_api_client):
        """測試建立商品"""
        product_data = {
            "name": "Keyboard",
            "price": 79.99,
            "category": "electronics",
            "description": "Mechanical keyboard"
        }
        
        mock_response = {
            "id": 3,
            "name": "Keyboard",
            "price": 79.99,
            "category": "electronics",
            "description": "Mechanical keyboard",
            "created_at": "2023-01-01T00:00:00Z"
        }
        
        httpx_mock.add_response(
            method="POST",
            url="https://api.example.com/products",
            json=mock_response,
            status_code=201
        )
        
        result = product_api_client.create_product(product_data)
        
        assert result["id"] == 3
        assert result["name"] == "Keyboard"
        assert result["price"] == 79.99
    
    def test_update_product_price(self, httpx_mock, product_api_client):
        """測試更新商品價格"""
        mock_response = {
            "id": 1,
            "name": "Laptop",
            "price": 899.99,  # 更新後的價格
            "category": "electronics",
            "updated_at": "2023-01-01T12:00:00Z"
        }
        
        httpx_mock.add_response(
            method="PUT",
            url="https://api.example.com/products/1/price",
            json=mock_response,
            status_code=200
        )
        
        result = product_api_client.update_product_price(1, 899.99)
        
        assert result["id"] == 1
        assert result["price"] == 899.99
        assert "updated_at" in result


class TestOrderAPIClient:
    """訂單 API 客戶端測試"""
    
    def test_create_order(self, httpx_mock, order_api_client):
        """測試建立訂單"""
        order_data = {
            "user_id": 1,
            "items": [
                {"product_id": 1, "quantity": 2, "price": 999.99},
                {"product_id": 2, "quantity": 1, "price": 29.99}
            ],
            "total": 2029.97
        }
        
        mock_response = {
            "id": 101,
            "user_id": 1,
            "items": order_data["items"],
            "total": 2029.97,
            "status": "pending",
            "created_at": "2023-01-01T00:00:00Z"
        }
        
        httpx_mock.add_response(
            method="POST",
            url="https://api.example.com/orders",
            json=mock_response,
            status_code=201
        )
        
        result = order_api_client.create_order(order_data)
        
        assert result["id"] == 101
        assert result["user_id"] == 1
        assert result["total"] == 2029.97
        assert result["status"] == "pending"
    
    def test_get_user_orders(self, httpx_mock, order_api_client):
        """測試獲取使用者訂單"""
        mock_response = {
            "orders": [
                {"id": 101, "total": 999.99, "status": "completed"},
                {"id": 102, "total": 1299.99, "status": "pending"}
            ],
            "total": 2,
            "user_id": 1
        }
        
        httpx_mock.add_response(
            method="GET",
            url="https://api.example.com/users/1/orders",
            json=mock_response,
            status_code=200
        )
        
        result = order_api_client.get_user_orders(1)
        
        assert result["total"] == 2
        assert result["user_id"] == 1
        assert len(result["orders"]) == 2
    
    def test_update_order_status(self, httpx_mock, order_api_client):
        """測試更新訂單狀態"""
        mock_response = {
            "id": 101,
            "status": "shipped",
            "updated_at": "2023-01-01T12:00:00Z"
        }
        
        httpx_mock.add_response(
            method="PUT",
            url="https://api.example.com/orders/101/status",
            json=mock_response,
            status_code=200
        )
        
        result = order_api_client.update_order_status(101, "shipped")
        
        assert result["id"] == 101
        assert result["status"] == "shipped"
        assert "updated_at" in result


# ===== 錯誤處理測試 =====

class TestAPIErrorHandling:
    """API 錯誤處理測試"""
    
    def test_validation_error(self, httpx_mock, user_api_client):
        """測試驗證錯誤"""
        error_response = {
            "error": "Validation failed",
            "message": "Invalid input data",
            "details": {
                "email": ["Email is required"],
                "age": ["Age must be a positive integer"]
            }
        }
        
        httpx_mock.add_response(
            method="POST",
            url="https://api.example.com/users",
            json=error_response,
            status_code=422
        )
        
        with pytest.raises(httpx.HTTPStatusError) as exc_info:
            user_api_client.create_user({"name": "Invalid User"})
        
        assert exc_info.value.response.status_code == 422
        error_data = exc_info.value.response.json()
        assert error_data["error"] == "Validation failed"
        assert "email" in error_data["details"]
    
    def test_server_error(self, httpx_mock, user_api_client):
        """測試伺服器錯誤"""
        httpx_mock.add_response(
            method="GET",
            url="https://api.example.com/users",
            json={"error": "Internal server error"},
            status_code=500
        )
        
        with pytest.raises(httpx.HTTPStatusError) as exc_info:
            user_api_client.get_users()
        
        assert exc_info.value.response.status_code == 500
    
    def test_timeout_error(self, user_api_client):
        """測試超時錯誤"""
        # 這個測試會實際觸發超時，所以可能會比較慢
        # 在實際測試中，應該使用 mock 來模擬超時
        pass  # 暫時跳過，因為需要真實的超時情況


# ===== 參數化 API 測試 =====

@pytest.mark.parametrize("status_code,expected_success", [
    (200, True),
    (201, True),
    (204, True),
    (400, False),
    (401, False),
    (404, False),
    (500, False),
])
def test_api_status_codes(httpx_mock, user_api_client, status_code, expected_success):
    """參數化測試不同的 HTTP 狀態碼"""
    if expected_success:
        response_data = {"message": "success"}
    else:
        response_data = {"error": "error message"}
    
    httpx_mock.add_response(
        method="GET",
        url="https://api.example.com/users",
        json=response_data,
        status_code=status_code
    )
    
    if expected_success:
        result = user_api_client.get_users()
        assert "message" in result or "users" in result
    else:
        with pytest.raises(httpx.HTTPStatusError):
            user_api_client.get_users()


@pytest.mark.parametrize("user_data,expected_valid", [
    ({"name": "Alice", "email": "alice@example.com", "age": 30}, True),
    ({"name": "", "email": "alice@example.com", "age": 30}, False),
    ({"name": "Bob", "email": "invalid-email", "age": 25}, False),
    ({"name": "Charlie", "email": "charlie@example.com", "age": -5}, False),
])
def test_user_creation_validation(httpx_mock, user_api_client, user_data, expected_valid):
    """參數化測試使用者建立驗證"""
    if expected_valid:
        mock_response = {**user_data, "id": 1, "created_at": "2023-01-01T00:00:00Z"}
        httpx_mock.add_response(
            method="POST",
            url="https://api.example.com/users",
            json=mock_response,
            status_code=201
        )
        
        result = user_api_client.create_user(user_data)
        assert result["id"] == 1
        assert result["name"] == user_data["name"]
    else:
        httpx_mock.add_response(
            method="POST",
            url="https://api.example.com/users",
            json={"error": "Validation failed"},
            status_code=422
        )
        
        with pytest.raises(httpx.HTTPStatusError):
            user_api_client.create_user(user_data)


# ===== 工具函式測試 =====

def test_validate_api_response_success():
    """測試 API 回應驗證 - 成功情況"""
    # 模擬一個成功的回應
    mock_response = httpx.Response(
        status_code=200,
        headers={"content-type": "application/json"},
        content='{"status": "success"}'
    )
    
    result = validate_api_response(mock_response)
    assert result["status"] == "success"


def test_validate_api_response_wrong_status():
    """測試 API 回應驗證 - 錯誤狀態碼"""
    mock_response = httpx.Response(
        status_code=404,
        headers={"content-type": "application/json"},
        content='{"error": "Not found"}'
    )
    
    with pytest.raises(ValueError, match="期望狀態碼 200，實際為 404"):
        validate_api_response(mock_response)


def test_handle_api_error():
    """測試 API 錯誤處理"""
    mock_response = httpx.Response(
        status_code=400,
        headers={"content-type": "application/json"},
        content='{"error": "Bad request", "message": "Invalid data", "details": {"field": "error"}}'
    )
    
    result = handle_api_error(mock_response)
    
    assert result["status_code"] == 400
    assert result["error"] == "Bad request"
    assert result["message"] == "Invalid data"
    assert "field" in result["details"]


# ===== 整合測試 =====

def test_api_client_manager(httpx_mock, api_manager):
    """測試 API 客戶端管理器"""
    # 模擬使用者 API 回應
    httpx_mock.add_response(
        method="GET",
        url="https://api.example.com/users",
        json={"users": []},
        status_code=200
    )
    
    # 模擬商品 API 回應
    httpx_mock.add_response(
        method="GET",
        url="https://api.example.com/products?page=1",
        json={"products": []},
        status_code=200
    )
    
    # 測試使用者客戶端
    user_client = api_manager.get_user_client()
    users = user_client.get_users()
    assert "users" in users
    
    # 測試商品客戶端
    product_client = api_manager.get_product_client()
    products = product_client.get_products()
    assert "products" in products


# ===== 外部 API 測試 =====

@pytest.mark.skip(reason="需要真實的 API key")
def test_weather_api_integration():
    """測試外部天氣 API（需要真實 API key）"""
    # 這個測試需要真實的 API key，通常會跳過
    api_key = "your-api-key"
    weather_client = WeatherAPIClient(api_key)
    
    try:
        result = weather_client.get_current_weather("Taipei")
        assert "main" in result
        assert "temp" in result["main"]
    finally:
        weather_client.close()


def test_weather_api_mocked(httpx_mock):
    """測試天氣 API（使用模擬）"""
    mock_weather = {
        "main": {"temp": 25.5, "humidity": 60},
        "weather": [{"main": "Clear", "description": "clear sky"}],
        "name": "Taipei"
    }
    
    httpx_mock.add_response(
        method="GET",
        url="https://api.openweathermap.org/data/2.5/weather?q=Taipei&appid=test-key&units=metric",
        json=mock_weather,
        status_code=200
    )
    
    weather_client = WeatherAPIClient("test-key")
    try:
        result = weather_client.get_current_weather("Taipei")
        
        assert result["name"] == "Taipei"
        assert result["main"]["temp"] == 25.5
        assert result["weather"][0]["main"] == "Clear"
    finally:
        weather_client.close() 