"""
第四章：API 客戶端模組
用於展示 HTTP 請求測試和模擬
"""
import httpx
from typing import Dict, List, Optional
import json


class APIClient:
    """API 客戶端基類"""
    
    def __init__(self, base_url: str, timeout: int = 30):
        self.base_url = base_url.rstrip('/')
        self.client = httpx.Client(
            base_url=self.base_url,
            timeout=timeout,
            headers={"User-Agent": "PyTest-API-Client/1.0"}
        )
    
    def close(self):
        """關閉客戶端連接"""
        self.client.close()
    
    def get(self, endpoint: str, params: Dict = None) -> httpx.Response:
        """發送 GET 請求"""
        return self.client.get(endpoint, params=params)
    
    def post(self, endpoint: str, data: Dict = None, json_data: Dict = None) -> httpx.Response:
        """發送 POST 請求"""
        if json_data:
            return self.client.post(endpoint, json=json_data)
        return self.client.post(endpoint, data=data)
    
    def put(self, endpoint: str, json_data: Dict = None) -> httpx.Response:
        """發送 PUT 請求"""
        return self.client.put(endpoint, json=json_data)
    
    def delete(self, endpoint: str) -> httpx.Response:
        """發送 DELETE 請求"""
        return self.client.delete(endpoint)


class UserAPIClient(APIClient):
    """使用者 API 客戶端"""
    
    def __init__(self, base_url: str, auth_token: str = None):
        super().__init__(base_url)
        if auth_token:
            self.client.headers["Authorization"] = f"Bearer {auth_token}"
    
    def get_users(self) -> Dict:
        """獲取使用者列表"""
        response = self.get("/users")
        response.raise_for_status()
        return response.json()
    
    def get_user(self, user_id: int) -> Dict:
        """獲取特定使用者"""
        response = self.get(f"/users/{user_id}")
        response.raise_for_status()
        return response.json()
    
    def create_user(self, user_data: Dict) -> Dict:
        """建立新使用者"""
        response = self.post("/users", json_data=user_data)
        response.raise_for_status()
        return response.json()
    
    def update_user(self, user_id: int, user_data: Dict) -> Dict:
        """更新使用者資訊"""
        response = self.put(f"/users/{user_id}", json_data=user_data)
        response.raise_for_status()
        return response.json()
    
    def delete_user(self, user_id: int) -> bool:
        """刪除使用者"""
        response = self.delete(f"/users/{user_id}")
        response.raise_for_status()
        return response.status_code == 204
    
    def search_users(self, query: str, limit: int = 10) -> Dict:
        """搜尋使用者"""
        params = {"q": query, "limit": limit}
        response = self.get("/users/search", params=params)
        response.raise_for_status()
        return response.json()


class ProductAPIClient(APIClient):
    """商品 API 客戶端"""
    
    def get_products(self, category: str = None, page: int = 1) -> Dict:
        """獲取商品列表"""
        params = {"page": page}
        if category:
            params["category"] = category
        
        response = self.get("/products", params=params)
        response.raise_for_status()
        return response.json()
    
    def get_product(self, product_id: int) -> Dict:
        """獲取特定商品"""
        response = self.get(f"/products/{product_id}")
        response.raise_for_status()
        return response.json()
    
    def create_product(self, product_data: Dict) -> Dict:
        """建立新商品"""
        response = self.post("/products", json_data=product_data)
        response.raise_for_status()
        return response.json()
    
    def update_product_price(self, product_id: int, new_price: float) -> Dict:
        """更新商品價格"""
        data = {"price": new_price}
        response = self.put(f"/products/{product_id}/price", json_data=data)
        response.raise_for_status()
        return response.json()


class OrderAPIClient(APIClient):
    """訂單 API 客戶端"""
    
    def create_order(self, order_data: Dict) -> Dict:
        """建立訂單"""
        response = self.post("/orders", json_data=order_data)
        response.raise_for_status()
        return response.json()
    
    def get_order(self, order_id: int) -> Dict:
        """獲取訂單詳情"""
        response = self.get(f"/orders/{order_id}")
        response.raise_for_status()
        return response.json()
    
    def get_user_orders(self, user_id: int) -> Dict:
        """獲取使用者的所有訂單"""
        response = self.get(f"/users/{user_id}/orders")
        response.raise_for_status()
        return response.json()
    
    def update_order_status(self, order_id: int, status: str) -> Dict:
        """更新訂單狀態"""
        data = {"status": status}
        response = self.put(f"/orders/{order_id}/status", json_data=data)
        response.raise_for_status()
        return response.json()
    
    def cancel_order(self, order_id: int) -> bool:
        """取消訂單"""
        response = self.delete(f"/orders/{order_id}")
        response.raise_for_status()
        return response.status_code in [200, 204]


class WeatherAPIClient(APIClient):
    """天氣 API 客戶端（用於外部 API 測試範例）"""
    
    def __init__(self, api_key: str):
        super().__init__("https://api.openweathermap.org/data/2.5")
        self.api_key = api_key
    
    def get_current_weather(self, city: str) -> Dict:
        """獲取當前天氣"""
        params = {
            "q": city,
            "appid": self.api_key,
            "units": "metric"
        }
        response = self.get("/weather", params=params)
        response.raise_for_status()
        return response.json()
    
    def get_forecast(self, city: str, days: int = 5) -> Dict:
        """獲取天氣預報"""
        params = {
            "q": city,
            "appid": self.api_key,
            "units": "metric",
            "cnt": days * 8  # 每天 8 個時間點
        }
        response = self.get("/forecast", params=params)
        response.raise_for_status()
        return response.json()


def validate_api_response(response: httpx.Response, expected_status: int = 200) -> Dict:
    """驗證 API 回應"""
    # 檢查狀態碼
    if response.status_code != expected_status:
        raise ValueError(f"期望狀態碼 {expected_status}，實際為 {response.status_code}")
    
    # 檢查內容類型
    content_type = response.headers.get("content-type", "")
    if "application/json" not in content_type:
        raise ValueError(f"期望 JSON 回應，實際為 {content_type}")
    
    try:
        return response.json()
    except json.JSONDecodeError as e:
        raise ValueError(f"無法解析 JSON 回應: {e}")


def handle_api_error(response: httpx.Response) -> Dict:
    """處理 API 錯誤回應"""
    try:
        error_data = response.json()
        return {
            "status_code": response.status_code,
            "error": error_data.get("error", "Unknown error"),
            "message": error_data.get("message", "No message provided"),
            "details": error_data.get("details", {})
        }
    except json.JSONDecodeError:
        return {
            "status_code": response.status_code,
            "error": "Invalid JSON response",
            "message": response.text,
            "details": {}
        }


class APIClientManager:
    """API 客戶端管理器"""
    
    def __init__(self, base_url: str, auth_token: str = None):
        self.base_url = base_url
        self.auth_token = auth_token
        self._clients = {}
    
    def get_user_client(self) -> UserAPIClient:
        """獲取使用者 API 客戶端"""
        if "user" not in self._clients:
            self._clients["user"] = UserAPIClient(self.base_url, self.auth_token)
        return self._clients["user"]
    
    def get_product_client(self) -> ProductAPIClient:
        """獲取商品 API 客戶端"""
        if "product" not in self._clients:
            self._clients["product"] = ProductAPIClient(self.base_url)
        return self._clients["product"]
    
    def get_order_client(self) -> OrderAPIClient:
        """獲取訂單 API 客戶端"""
        if "order" not in self._clients:
            self._clients["order"] = OrderAPIClient(self.base_url)
        return self._clients["order"]
    
    def close_all(self):
        """關閉所有客戶端連接"""
        for client in self._clients.values():
            client.close()
        self._clients.clear() 