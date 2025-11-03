"""
第六章：微服務架構測試範例
展示微服務之間的通信和測試策略
"""
import httpx
import asyncio
from typing import Dict, List, Optional
import json
from datetime import datetime
from dataclasses import dataclass, asdict
from abc import ABC, abstractmethod
import logging


# ===== 資料模型 =====

@dataclass
class User:
    """使用者資料模型"""
    id: int
    name: str
    email: str
    created_at: datetime

@dataclass
class Product:
    """商品資料模型"""
    id: int
    name: str
    price: float
    inventory: int

@dataclass
class Order:
    """訂單資料模型"""
    id: int
    user_id: int
    product_id: int
    quantity: int
    total_price: float
    status: str
    created_at: datetime

@dataclass
class ServiceResponse:
    """服務回應模型"""
    success: bool
    data: Optional[Dict] = None
    error: Optional[str] = None
    status_code: int = 200


# ===== 服務接口 =====

class ServiceInterface(ABC):
    """服務基礎接口"""
    
    @abstractmethod
    async def health_check(self) -> bool:
        """健康檢查"""
        pass


class UserServiceInterface(ServiceInterface):
    """使用者服務接口"""
    
    @abstractmethod
    async def get_user(self, user_id: int) -> ServiceResponse:
        """獲取使用者"""
        pass
    
    @abstractmethod
    async def create_user(self, user_data: Dict) -> ServiceResponse:
        """建立使用者"""
        pass


class ProductServiceInterface(ServiceInterface):
    """商品服務接口"""
    
    @abstractmethod
    async def get_product(self, product_id: int) -> ServiceResponse:
        """獲取商品"""
        pass
    
    @abstractmethod
    async def update_inventory(self, product_id: int, quantity_change: int) -> ServiceResponse:
        """更新庫存"""
        pass


class OrderServiceInterface(ServiceInterface):
    """訂單服務接口"""
    
    @abstractmethod
    async def create_order(self, order_data: Dict) -> ServiceResponse:
        """建立訂單"""
        pass
    
    @abstractmethod
    async def get_order(self, order_id: int) -> ServiceResponse:
        """獲取訂單"""
        pass


# ===== HTTP 客戶端服務實現 =====

class HTTPServiceBase:
    """HTTP 服務基類"""
    
    def __init__(self, base_url: str, timeout: int = 30):
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.logger = logging.getLogger(self.__class__.__name__)
    
    async def _make_request(self, method: str, endpoint: str, **kwargs) -> ServiceResponse:
        """發送 HTTP 請求"""
        url = f"{self.base_url}{endpoint}"
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.request(method, url, **kwargs)
                
                if response.status_code == 200:
                    try:
                        data = response.json()
                        return ServiceResponse(success=True, data=data, status_code=response.status_code)
                    except json.JSONDecodeError:
                        return ServiceResponse(success=True, data={"text": response.text}, status_code=response.status_code)
                else:
                    error_msg = f"HTTP {response.status_code}: {response.text}"
                    return ServiceResponse(success=False, error=error_msg, status_code=response.status_code)
                    
        except httpx.TimeoutException:
            self.logger.error(f"Request timeout for {url}")
            return ServiceResponse(success=False, error="Request timeout", status_code=408)
        except httpx.RequestError as e:
            self.logger.error(f"Request error for {url}: {e}")
            return ServiceResponse(success=False, error=str(e), status_code=500)
    
    async def health_check(self) -> bool:
        """健康檢查"""
        response = await self._make_request("GET", "/health")
        return response.success


class UserService(HTTPServiceBase, UserServiceInterface):
    """使用者服務實現"""
    
    async def get_user(self, user_id: int) -> ServiceResponse:
        """獲取使用者"""
        return await self._make_request("GET", f"/users/{user_id}")
    
    async def create_user(self, user_data: Dict) -> ServiceResponse:
        """建立使用者"""
        return await self._make_request("POST", "/users", json=user_data)
    
    async def validate_user_exists(self, user_id: int) -> bool:
        """驗證使用者是否存在"""
        response = await self.get_user(user_id)
        return response.success


class ProductService(HTTPServiceBase, ProductServiceInterface):
    """商品服務實現"""
    
    async def get_product(self, product_id: int) -> ServiceResponse:
        """獲取商品"""
        return await self._make_request("GET", f"/products/{product_id}")
    
    async def update_inventory(self, product_id: int, quantity_change: int) -> ServiceResponse:
        """更新庫存"""
        data = {"quantity_change": quantity_change}
        return await self._make_request("PATCH", f"/products/{product_id}/inventory", json=data)
    
    async def check_availability(self, product_id: int, required_quantity: int) -> bool:
        """檢查商品可用性"""
        response = await self.get_product(product_id)
        if not response.success:
            return False
        
        product_data = response.data
        current_inventory = product_data.get("inventory", 0)
        return current_inventory >= required_quantity


class OrderService(HTTPServiceBase, OrderServiceInterface):
    """訂單服務實現"""
    
    def __init__(self, base_url: str, user_service: UserServiceInterface, product_service: ProductServiceInterface):
        super().__init__(base_url)
        self.user_service = user_service
        self.product_service = product_service
    
    async def create_order(self, order_data: Dict) -> ServiceResponse:
        """建立訂單"""
        user_id = order_data.get("user_id")
        product_id = order_data.get("product_id")
        quantity = order_data.get("quantity", 1)
        
        # 驗證使用者存在
        if not await self.user_service.validate_user_exists(user_id):
            return ServiceResponse(
                success=False,
                error="使用者不存在",
                status_code=400
            )
        
        # 檢查商品可用性
        if not await self.product_service.check_availability(product_id, quantity):
            return ServiceResponse(
                success=False,
                error="商品庫存不足",
                status_code=400
            )
        
        # 建立訂單
        response = await self._make_request("POST", "/orders", json=order_data)
        
        # 如果訂單建立成功，更新庫存
        if response.success:
            inventory_response = await self.product_service.update_inventory(product_id, -quantity)
            if not inventory_response.success:
                self.logger.warning(f"Failed to update inventory for product {product_id}")
                # 在實際系統中，這裡可能需要補償性事務或重試機制
        
        return response
    
    async def get_order(self, order_id: int) -> ServiceResponse:
        """獲取訂單"""
        return await self._make_request("GET", f"/orders/{order_id}")
    
    async def get_user_orders(self, user_id: int) -> ServiceResponse:
        """獲取使用者的所有訂單"""
        return await self._make_request("GET", f"/users/{user_id}/orders")


# ===== 服務編排器 =====

class ServiceOrchestrator:
    """服務編排器 - 協調多個微服務"""
    
    def __init__(self, user_service: UserServiceInterface, 
                 product_service: ProductServiceInterface,
                 order_service: OrderServiceInterface):
        self.user_service = user_service
        self.product_service = product_service
        self.order_service = order_service
        self.logger = logging.getLogger(__name__)
    
    async def check_all_services_health(self) -> Dict[str, bool]:
        """檢查所有服務的健康狀態"""
        services = {
            "user": self.user_service,
            "product": self.product_service,
            "order": self.order_service
        }
        
        health_status = {}
        tasks = []
        
        async def check_service(name: str, service: ServiceInterface):
            try:
                health_status[name] = await service.health_check()
            except Exception as e:
                self.logger.error(f"Health check failed for {name}: {e}")
                health_status[name] = False
        
        for name, service in services.items():
            tasks.append(check_service(name, service))
        
        await asyncio.gather(*tasks)
        return health_status
    
    async def create_complete_order(self, user_data: Dict, product_id: int, quantity: int) -> ServiceResponse:
        """建立完整訂單流程（包含使用者建立）"""
        try:
            # 1. 建立使用者（如果需要）
            user_response = await self.user_service.create_user(user_data)
            if not user_response.success:
                return ServiceResponse(
                    success=False,
                    error=f"建立使用者失敗: {user_response.error}",
                    status_code=400
                )
            
            user_id = user_response.data["id"]
            
            # 2. 建立訂單
            order_data = {
                "user_id": user_id,
                "product_id": product_id,
                "quantity": quantity
            }
            
            order_response = await self.order_service.create_order(order_data)
            
            if order_response.success:
                # 3. 獲取完整的訂單資訊（包含使用者和商品詳情）
                enriched_order = await self._enrich_order_data(order_response.data)
                return ServiceResponse(success=True, data=enriched_order)
            else:
                return order_response
                
        except Exception as e:
            self.logger.error(f"Error in create_complete_order: {e}")
            return ServiceResponse(
                success=False,
                error=f"內部錯誤: {str(e)}",
                status_code=500
            )
    
    async def _enrich_order_data(self, order_data: Dict) -> Dict:
        """豐富訂單資料（添加使用者和商品詳情）"""
        enriched_order = order_data.copy()
        
        # 並行獲取使用者和商品資訊
        user_task = self.user_service.get_user(order_data["user_id"])
        product_task = self.product_service.get_product(order_data["product_id"])
        
        user_response, product_response = await asyncio.gather(user_task, product_task)
        
        if user_response.success:
            enriched_order["user_details"] = user_response.data
        
        if product_response.success:
            enriched_order["product_details"] = product_response.data
        
        return enriched_order
    
    async def get_order_with_details(self, order_id: int) -> ServiceResponse:
        """獲取訂單及其詳細資訊"""
        order_response = await self.order_service.get_order(order_id)
        
        if not order_response.success:
            return order_response
        
        enriched_order = await self._enrich_order_data(order_response.data)
        return ServiceResponse(success=True, data=enriched_order)
    
    async def get_user_summary(self, user_id: int) -> ServiceResponse:
        """獲取使用者摘要（包含訂單統計）"""
        try:
            # 並行獲取使用者資訊和訂單列表
            user_task = self.user_service.get_user(user_id)
            orders_task = self.order_service.get_user_orders(user_id)
            
            user_response, orders_response = await asyncio.gather(user_task, orders_task)
            
            if not user_response.success:
                return user_response
            
            user_data = user_response.data
            
            # 計算訂單統計
            order_stats = {
                "total_orders": 0,
                "total_spent": 0.0,
                "recent_orders": []
            }
            
            if orders_response.success:
                orders = orders_response.data.get("orders", [])
                order_stats["total_orders"] = len(orders)
                order_stats["total_spent"] = sum(order.get("total_price", 0) for order in orders)
                order_stats["recent_orders"] = orders[:5]  # 最近 5 個訂單
            
            summary = {
                "user": user_data,
                "order_statistics": order_stats
            }
            
            return ServiceResponse(success=True, data=summary)
            
        except Exception as e:
            self.logger.error(f"Error in get_user_summary: {e}")
            return ServiceResponse(
                success=False,
                error=f"內部錯誤: {str(e)}",
                status_code=500
            )


# ===== 斷路器模式 =====

class CircuitBreaker:
    """斷路器模式實現"""
    
    def __init__(self, failure_threshold: int = 5, recovery_timeout: int = 60, expected_exception: Exception = Exception):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.expected_exception = expected_exception
        
        self.failure_count = 0
        self.last_failure_time = None
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
    
    async def call(self, func, *args, **kwargs):
        """執行函式並應用斷路器邏輯"""
        if self.state == "OPEN":
            if self._should_attempt_reset():
                self.state = "HALF_OPEN"
            else:
                raise Exception("Circuit breaker is OPEN")
        
        try:
            result = await func(*args, **kwargs)
            self._on_success()
            return result
        except self.expected_exception as e:
            self._on_failure()
            raise e
    
    def _should_attempt_reset(self) -> bool:
        """檢查是否應該嘗試重置斷路器"""
        if self.last_failure_time is None:
            return False
        
        current_time = datetime.now()
        time_since_failure = (current_time - self.last_failure_time).total_seconds()
        return time_since_failure >= self.recovery_timeout
    
    def _on_success(self):
        """成功時的處理"""
        self.failure_count = 0
        self.state = "CLOSED"
    
    def _on_failure(self):
        """失敗時的處理"""
        self.failure_count += 1
        self.last_failure_time = datetime.now()
        
        if self.failure_count >= self.failure_threshold:
            self.state = "OPEN"


# ===== 帶斷路器的服務包裝器 =====

class ResilientServiceWrapper:
    """帶有彈性機制的服務包裝器"""
    
    def __init__(self, service: ServiceInterface, circuit_breaker: CircuitBreaker):
        self.service = service
        self.circuit_breaker = circuit_breaker
        self.logger = logging.getLogger(__name__)
    
    async def call_with_resilience(self, method_name: str, *args, **kwargs):
        """使用彈性機制調用服務方法"""
        method = getattr(self.service, method_name)
        
        try:
            return await self.circuit_breaker.call(method, *args, **kwargs)
        except Exception as e:
            self.logger.error(f"Service call failed with circuit breaker: {e}")
            # 這裡可以實現降級策略
            return self._fallback_response(method_name, e)
    
    def _fallback_response(self, method_name: str, error: Exception) -> ServiceResponse:
        """降級回應"""
        return ServiceResponse(
            success=False,
            error=f"Service temporarily unavailable: {str(error)}",
            status_code=503
        )


# ===== 服務發現 =====

class ServiceRegistry:
    """簡單的服務註冊表"""
    
    def __init__(self):
        self.services = {}
        self.health_status = {}
    
    def register_service(self, name: str, url: str, health_check_url: str = None):
        """註冊服務"""
        self.services[name] = {
            "url": url,
            "health_check_url": health_check_url or f"{url}/health",
            "registered_at": datetime.now()
        }
    
    def get_service_url(self, name: str) -> Optional[str]:
        """獲取服務 URL"""
        service = self.services.get(name)
        return service["url"] if service else None
    
    def list_services(self) -> Dict:
        """列出所有註冊的服務"""
        return self.services.copy()
    
    async def check_service_health(self, name: str) -> bool:
        """檢查服務健康狀態"""
        service = self.services.get(name)
        if not service:
            return False
        
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                response = await client.get(service["health_check_url"])
                healthy = response.status_code == 200
                self.health_status[name] = {
                    "healthy": healthy,
                    "last_checked": datetime.now()
                }
                return healthy
        except Exception:
            self.health_status[name] = {
                "healthy": False,
                "last_checked": datetime.now()
            }
            return False


# ===== 事件系統 =====

class Event:
    """事件基類"""
    
    def __init__(self, event_type: str, data: Dict, timestamp: datetime = None):
        self.event_type = event_type
        self.data = data
        self.timestamp = timestamp or datetime.now()
        self.event_id = f"{event_type}_{int(self.timestamp.timestamp())}"

class EventBus:
    """簡單的事件總線"""
    
    def __init__(self):
        self.subscribers = {}
        self.logger = logging.getLogger(__name__)
    
    def subscribe(self, event_type: str, handler):
        """訂閱事件"""
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(handler)
    
    async def publish(self, event: Event):
        """發布事件"""
        handlers = self.subscribers.get(event.event_type, [])
        
        if not handlers:
            self.logger.info(f"No handlers for event type: {event.event_type}")
            return
        
        self.logger.info(f"Publishing event: {event.event_type} to {len(handlers)} handlers")
        
        # 並行執行所有處理器
        tasks = []
        for handler in handlers:
            if asyncio.iscoroutinefunction(handler):
                tasks.append(handler(event))
            else:
                # 同步處理器包裝為異步
                tasks.append(asyncio.create_task(asyncio.to_thread(handler, event)))
        
        try:
            await asyncio.gather(*tasks, return_exceptions=True)
        except Exception as e:
            self.logger.error(f"Error publishing event {event.event_type}: {e}")


# ===== 事件驅動的服務協調 =====

class EventDrivenOrchestrator(ServiceOrchestrator):
    """事件驅動的服務協調器"""
    
    def __init__(self, user_service: UserServiceInterface, 
                 product_service: ProductServiceInterface,
                 order_service: OrderServiceInterface,
                 event_bus: EventBus):
        super().__init__(user_service, product_service, order_service)
        self.event_bus = event_bus
        self._setup_event_handlers()
    
    def _setup_event_handlers(self):
        """設置事件處理器"""
        self.event_bus.subscribe("order_created", self._handle_order_created)
        self.event_bus.subscribe("inventory_updated", self._handle_inventory_updated)
        self.event_bus.subscribe("user_registered", self._handle_user_registered)
    
    async def _handle_order_created(self, event: Event):
        """處理訂單建立事件"""
        order_data = event.data
        self.logger.info(f"Processing order created event for order {order_data.get('id')}")
        
        # 可以在這裡執行額外的業務邏輯
        # 例如：發送確認郵件、更新統計等
    
    async def _handle_inventory_updated(self, event: Event):
        """處理庫存更新事件"""
        inventory_data = event.data
        product_id = inventory_data.get("product_id")
        new_quantity = inventory_data.get("new_quantity")
        
        self.logger.info(f"Inventory updated for product {product_id}: {new_quantity}")
        
        # 檢查是否需要補貨警告
        if new_quantity < 5:  # 低庫存警告
            warning_event = Event("low_inventory_warning", {
                "product_id": product_id,
                "current_quantity": new_quantity
            })
            await self.event_bus.publish(warning_event)
    
    async def _handle_user_registered(self, event: Event):
        """處理使用者註冊事件"""
        user_data = event.data
        self.logger.info(f"New user registered: {user_data.get('email')}")
        
        # 可以在這裡執行歡迎流程
        # 例如：發送歡迎郵件、分配優惠券等 