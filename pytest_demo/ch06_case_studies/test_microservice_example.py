"""
第六章：微服務架構測試
展示微服務測試的各種策略和技巧
"""
import pytest
import asyncio
from unittest.mock import AsyncMock, Mock, patch
from datetime import datetime, timedelta
import httpx
from microservice_example import (
    ServiceResponse, UserService, ProductService, OrderService,
    ServiceOrchestrator, CircuitBreaker, ResilientServiceWrapper,
    ServiceRegistry, Event, EventBus, EventDrivenOrchestrator
)


# ===== 測試工具 =====

class MockHTTPService:
    """模擬 HTTP 服務"""
    
    def __init__(self, responses: dict = None):
        self.responses = responses or {}
        self.call_history = []
    
    async def _make_request(self, method: str, endpoint: str, **kwargs):
        """模擬 HTTP 請求"""
        self.call_history.append({
            "method": method,
            "endpoint": endpoint,
            "kwargs": kwargs
        })
        
        # 查找預定義的回應
        key = f"{method} {endpoint}"
        if key in self.responses:
            response_data = self.responses[key]
            if isinstance(response_data, Exception):
                raise response_data
            return response_data
        
        # 默認成功回應
        return ServiceResponse(success=True, data={"id": 1, "status": "ok"})
    
    async def health_check(self):
        """模擬健康檢查"""
        return self.responses.get("health", True)


# ===== 基本服務測試 =====

class TestServiceBase:
    """基本服務測試"""
    
    @pytest.fixture
    def mock_service(self):
        """模擬服務 fixture"""
        return MockHTTPService({
            "GET /health": ServiceResponse(success=True, data={"status": "healthy"}),
            "GET /users/1": ServiceResponse(success=True, data={"id": 1, "name": "Alice", "email": "alice@example.com"}),
            "GET /users/999": ServiceResponse(success=False, error="User not found", status_code=404),
            "POST /users": ServiceResponse(success=True, data={"id": 2, "name": "Bob", "email": "bob@example.com"}),
        })
    
    @pytest.mark.asyncio
    async def test_service_health_check(self, mock_service):
        """測試服務健康檢查"""
        result = await mock_service.health_check()
        assert result is True
    
    @pytest.mark.asyncio
    async def test_successful_request(self, mock_service):
        """測試成功的請求"""
        response = await mock_service._make_request("GET", "/users/1")
        
        assert response.success is True
        assert response.data["id"] == 1
        assert response.data["name"] == "Alice"
    
    @pytest.mark.asyncio
    async def test_failed_request(self, mock_service):
        """測試失敗的請求"""
        response = await mock_service._make_request("GET", "/users/999")
        
        assert response.success is False
        assert response.error == "User not found"
        assert response.status_code == 404


# ===== 用戶服務測試 =====

class TestUserService:
    """使用者服務測試"""
    
    @pytest.fixture
    def user_service(self):
        """使用者服務 fixture"""
        service = UserService("http://user-service")
        return service
    
    @pytest.mark.asyncio
    async def test_get_user_success(self, user_service):
        """測試成功獲取使用者"""
        with patch.object(user_service, '_make_request') as mock_request:
            mock_request.return_value = ServiceResponse(
                success=True,
                data={"id": 1, "name": "Alice", "email": "alice@example.com"}
            )
            
            response = await user_service.get_user(1)
            
            assert response.success is True
            assert response.data["name"] == "Alice"
            mock_request.assert_called_once_with("GET", "/users/1")
    
    @pytest.mark.asyncio
    async def test_create_user_success(self, user_service):
        """測試成功建立使用者"""
        user_data = {"name": "Bob", "email": "bob@example.com"}
        
        with patch.object(user_service, '_make_request') as mock_request:
            mock_request.return_value = ServiceResponse(
                success=True,
                data={"id": 2, **user_data}
            )
            
            response = await user_service.create_user(user_data)
            
            assert response.success is True
            assert response.data["id"] == 2
            mock_request.assert_called_once_with("POST", "/users", json=user_data)
    
    @pytest.mark.asyncio
    async def test_validate_user_exists(self, user_service):
        """測試驗證使用者存在"""
        with patch.object(user_service, 'get_user') as mock_get_user:
            mock_get_user.return_value = ServiceResponse(success=True, data={"id": 1})
            
            exists = await user_service.validate_user_exists(1)
            assert exists is True
            
            mock_get_user.return_value = ServiceResponse(success=False, error="Not found")
            exists = await user_service.validate_user_exists(999)
            assert exists is False


# ===== 商品服務測試 =====

class TestProductService:
    """商品服務測試"""
    
    @pytest.fixture
    def product_service(self):
        """商品服務 fixture"""
        return ProductService("http://product-service")
    
    @pytest.mark.asyncio
    async def test_get_product_success(self, product_service):
        """測試成功獲取商品"""
        with patch.object(product_service, '_make_request') as mock_request:
            mock_request.return_value = ServiceResponse(
                success=True,
                data={"id": 1, "name": "Laptop", "price": 999.99, "inventory": 10}
            )
            
            response = await product_service.get_product(1)
            
            assert response.success is True
            assert response.data["name"] == "Laptop"
            assert response.data["inventory"] == 10
    
    @pytest.mark.asyncio
    async def test_update_inventory_success(self, product_service):
        """測試成功更新庫存"""
        with patch.object(product_service, '_make_request') as mock_request:
            mock_request.return_value = ServiceResponse(
                success=True,
                data={"id": 1, "inventory": 8}
            )
            
            response = await product_service.update_inventory(1, -2)
            
            assert response.success is True
            assert response.data["inventory"] == 8
            mock_request.assert_called_once_with(
                "PATCH", "/products/1/inventory", 
                json={"quantity_change": -2}
            )
    
    @pytest.mark.asyncio
    async def test_check_availability(self, product_service):
        """測試檢查商品可用性"""
        with patch.object(product_service, 'get_product') as mock_get_product:
            # 庫存充足的情況
            mock_get_product.return_value = ServiceResponse(
                success=True,
                data={"id": 1, "inventory": 10}
            )
            
            available = await product_service.check_availability(1, 5)
            assert available is True
            
            # 庫存不足的情況
            mock_get_product.return_value = ServiceResponse(
                success=True,
                data={"id": 1, "inventory": 2}
            )
            
            available = await product_service.check_availability(1, 5)
            assert available is False
            
            # 商品不存在的情況
            mock_get_product.return_value = ServiceResponse(
                success=False,
                error="Product not found"
            )
            
            available = await product_service.check_availability(999, 1)
            assert available is False


# ===== 訂單服務測試 =====

class TestOrderService:
    """訂單服務測試"""
    
    @pytest.fixture
    def mock_user_service(self):
        """模擬使用者服務"""
        service = AsyncMock()
        service.validate_user_exists.return_value = True
        return service
    
    @pytest.fixture
    def mock_product_service(self):
        """模擬商品服務"""
        service = AsyncMock()
        service.check_availability.return_value = True
        service.update_inventory.return_value = ServiceResponse(success=True)
        return service
    
    @pytest.fixture
    def order_service(self, mock_user_service, mock_product_service):
        """訂單服務 fixture"""
        return OrderService("http://order-service", mock_user_service, mock_product_service)
    
    @pytest.mark.asyncio
    async def test_create_order_success(self, order_service, mock_user_service, mock_product_service):
        """測試成功建立訂單"""
        order_data = {
            "user_id": 1,
            "product_id": 1,
            "quantity": 2
        }
        
        with patch.object(order_service, '_make_request') as mock_request:
            mock_request.return_value = ServiceResponse(
                success=True,
                data={"id": 1, **order_data, "status": "pending"}
            )
            
            response = await order_service.create_order(order_data)
            
            assert response.success is True
            assert response.data["id"] == 1
            
            # 驗證相關服務被調用
            mock_user_service.validate_user_exists.assert_called_once_with(1)
            mock_product_service.check_availability.assert_called_once_with(1, 2)
            mock_product_service.update_inventory.assert_called_once_with(1, -2)
    
    @pytest.mark.asyncio
    async def test_create_order_user_not_exists(self, order_service, mock_user_service, mock_product_service):
        """測試使用者不存在的情況"""
        mock_user_service.validate_user_exists.return_value = False
        
        order_data = {
            "user_id": 999,
            "product_id": 1,
            "quantity": 1
        }
        
        response = await order_service.create_order(order_data)
        
        assert response.success is False
        assert "使用者不存在" in response.error
        assert response.status_code == 400
    
    @pytest.mark.asyncio
    async def test_create_order_insufficient_inventory(self, order_service, mock_user_service, mock_product_service):
        """測試庫存不足的情況"""
        mock_product_service.check_availability.return_value = False
        
        order_data = {
            "user_id": 1,
            "product_id": 1,
            "quantity": 100
        }
        
        response = await order_service.create_order(order_data)
        
        assert response.success is False
        assert "商品庫存不足" in response.error
        assert response.status_code == 400


# ===== 服務編排器測試 =====

class TestServiceOrchestrator:
    """服務編排器測試"""
    
    @pytest.fixture
    def mock_services(self):
        """模擬服務集合"""
        user_service = AsyncMock()
        product_service = AsyncMock()
        order_service = AsyncMock()
        
        # 設定默認回應
        user_service.health_check.return_value = True
        product_service.health_check.return_value = True
        order_service.health_check.return_value = True
        
        return {
            "user": user_service,
            "product": product_service,
            "order": order_service
        }
    
    @pytest.fixture
    def orchestrator(self, mock_services):
        """服務編排器 fixture"""
        return ServiceOrchestrator(
            mock_services["user"],
            mock_services["product"],
            mock_services["order"]
        )
    
    @pytest.mark.asyncio
    async def test_check_all_services_health(self, orchestrator, mock_services):
        """測試檢查所有服務健康狀態"""
        health_status = await orchestrator.check_all_services_health()
        
        assert health_status["user"] is True
        assert health_status["product"] is True
        assert health_status["order"] is True
        
        # 驗證每個服務的健康檢查都被調用
        for service in mock_services.values():
            service.health_check.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_check_services_health_with_failure(self, orchestrator, mock_services):
        """測試服務健康檢查失敗的情況"""
        mock_services["product"].health_check.return_value = False
        
        health_status = await orchestrator.check_all_services_health()
        
        assert health_status["user"] is True
        assert health_status["product"] is False
        assert health_status["order"] is True
    
    @pytest.mark.asyncio
    async def test_create_complete_order_success(self, orchestrator, mock_services):
        """測試成功建立完整訂單"""
        # 設定模擬回應
        mock_services["user"].create_user.return_value = ServiceResponse(
            success=True,
            data={"id": 1, "name": "Alice", "email": "alice@example.com"}
        )
        
        mock_services["order"].create_order.return_value = ServiceResponse(
            success=True,
            data={"id": 1, "user_id": 1, "product_id": 1, "quantity": 2}
        )
        
        mock_services["user"].get_user.return_value = ServiceResponse(
            success=True,
            data={"id": 1, "name": "Alice", "email": "alice@example.com"}
        )
        
        mock_services["product"].get_product.return_value = ServiceResponse(
            success=True,
            data={"id": 1, "name": "Laptop", "price": 999.99}
        )
        
        user_data = {"name": "Alice", "email": "alice@example.com"}
        response = await orchestrator.create_complete_order(user_data, 1, 2)
        
        assert response.success is True
        assert "user_details" in response.data
        assert "product_details" in response.data
        assert response.data["user_details"]["name"] == "Alice"
        assert response.data["product_details"]["name"] == "Laptop"
    
    @pytest.mark.asyncio
    async def test_get_user_summary(self, orchestrator, mock_services):
        """測試獲取使用者摘要"""
        # 設定模擬回應
        mock_services["user"].get_user.return_value = ServiceResponse(
            success=True,
            data={"id": 1, "name": "Alice", "email": "alice@example.com"}
        )
        
        mock_services["order"].get_user_orders.return_value = ServiceResponse(
            success=True,
            data={
                "orders": [
                    {"id": 1, "total_price": 100.0},
                    {"id": 2, "total_price": 200.0}
                ]
            }
        )
        
        response = await orchestrator.get_user_summary(1)
        
        assert response.success is True
        assert response.data["user"]["name"] == "Alice"
        assert response.data["order_statistics"]["total_orders"] == 2
        assert response.data["order_statistics"]["total_spent"] == 300.0


# ===== 斷路器測試 =====

class TestCircuitBreaker:
    """斷路器測試"""
    
    @pytest.fixture
    def circuit_breaker(self):
        """斷路器 fixture"""
        return CircuitBreaker(failure_threshold=3, recovery_timeout=1)
    
    @pytest.mark.asyncio
    async def test_circuit_breaker_closed_state(self, circuit_breaker):
        """測試斷路器關閉狀態"""
        async def success_func():
            return "success"
        
        result = await circuit_breaker.call(success_func)
        assert result == "success"
        assert circuit_breaker.state == "CLOSED"
        assert circuit_breaker.failure_count == 0
    
    @pytest.mark.asyncio
    async def test_circuit_breaker_failure_tracking(self, circuit_breaker):
        """測試斷路器失敗追蹤"""
        async def failing_func():
            raise ValueError("Test error")
        
        # 測試失敗次數追蹤
        for i in range(2):
            with pytest.raises(ValueError):
                await circuit_breaker.call(failing_func)
            assert circuit_breaker.failure_count == i + 1
            assert circuit_breaker.state == "CLOSED"
        
        # 第三次失敗應該開啟斷路器
        with pytest.raises(ValueError):
            await circuit_breaker.call(failing_func)
        assert circuit_breaker.state == "OPEN"
    
    @pytest.mark.asyncio
    async def test_circuit_breaker_open_state(self, circuit_breaker):
        """測試斷路器開啟狀態"""
        # 手動設置為開啟狀態
        circuit_breaker.state = "OPEN"
        circuit_breaker.last_failure_time = datetime.now()
        
        async def any_func():
            return "should not be called"
        
        with pytest.raises(Exception, match="Circuit breaker is OPEN"):
            await circuit_breaker.call(any_func)
    
    @pytest.mark.asyncio
    async def test_circuit_breaker_recovery(self, circuit_breaker):
        """測試斷路器恢復"""
        # 設置為開啟狀態，但時間已過恢復期
        circuit_breaker.state = "OPEN"
        circuit_breaker.last_failure_time = datetime.now() - timedelta(seconds=2)
        
        async def success_func():
            return "recovered"
        
        result = await circuit_breaker.call(success_func)
        assert result == "recovered"
        assert circuit_breaker.state == "CLOSED"
        assert circuit_breaker.failure_count == 0


# ===== 彈性服務包裝器測試 =====

class TestResilientServiceWrapper:
    """彈性服務包裝器測試"""
    
    @pytest.fixture
    def mock_service(self):
        """模擬服務"""
        service = AsyncMock()
        service.get_data.return_value = "success"
        return service
    
    @pytest.fixture
    def circuit_breaker(self):
        """斷路器"""
        return CircuitBreaker(failure_threshold=2)
    
    @pytest.fixture
    def resilient_wrapper(self, mock_service, circuit_breaker):
        """彈性包裝器"""
        return ResilientServiceWrapper(mock_service, circuit_breaker)
    
    @pytest.mark.asyncio
    async def test_successful_call_with_resilience(self, resilient_wrapper, mock_service):
        """測試成功的彈性調用"""
        result = await resilient_wrapper.call_with_resilience("get_data")
        
        assert result == "success"
        mock_service.get_data.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_failed_call_with_fallback(self, resilient_wrapper, mock_service, circuit_breaker):
        """測試失敗調用的降級處理"""
        mock_service.get_data.side_effect = Exception("Service error")
        
        # 使斷路器進入開啟狀態
        circuit_breaker.state = "OPEN"
        circuit_breaker.last_failure_time = datetime.now()
        
        result = await resilient_wrapper.call_with_resilience("get_data")
        
        assert result.success is False
        assert "Service temporarily unavailable" in result.error
        assert result.status_code == 503


# ===== 服務註冊表測試 =====

class TestServiceRegistry:
    """服務註冊表測試"""
    
    @pytest.fixture
    def registry(self):
        """服務註冊表 fixture"""
        return ServiceRegistry()
    
    def test_register_service(self, registry):
        """測試註冊服務"""
        registry.register_service("user-service", "http://user-service:8000")
        
        services = registry.list_services()
        assert "user-service" in services
        assert services["user-service"]["url"] == "http://user-service:8000"
        assert "registered_at" in services["user-service"]
    
    def test_get_service_url(self, registry):
        """測試獲取服務 URL"""
        registry.register_service("user-service", "http://user-service:8000")
        
        url = registry.get_service_url("user-service")
        assert url == "http://user-service:8000"
        
        url = registry.get_service_url("nonexistent-service")
        assert url is None
    
    @pytest.mark.asyncio
    async def test_check_service_health_success(self, registry):
        """測試成功的服務健康檢查"""
        registry.register_service("test-service", "http://test-service:8000")
        
        with patch('httpx.AsyncClient') as mock_client:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_client.return_value.__aenter__.return_value.get.return_value = mock_response
            
            healthy = await registry.check_service_health("test-service")
            assert healthy is True
            
            # 檢查健康狀態記錄
            assert registry.health_status["test-service"]["healthy"] is True
    
    @pytest.mark.asyncio
    async def test_check_service_health_failure(self, registry):
        """測試失敗的服務健康檢查"""
        registry.register_service("test-service", "http://test-service:8000")
        
        with patch('httpx.AsyncClient') as mock_client:
            mock_client.return_value.__aenter__.return_value.get.side_effect = Exception("Connection error")
            
            healthy = await registry.check_service_health("test-service")
            assert healthy is False
            
            # 檢查健康狀態記錄
            assert registry.health_status["test-service"]["healthy"] is False


# ===== 事件系統測試 =====

class TestEventSystem:
    """事件系統測試"""
    
    @pytest.fixture
    def event_bus(self):
        """事件總線 fixture"""
        return EventBus()
    
    @pytest.fixture
    def sample_event(self):
        """範例事件"""
        return Event("test_event", {"message": "Hello, World!"})
    
    def test_event_creation(self, sample_event):
        """測試事件建立"""
        assert sample_event.event_type == "test_event"
        assert sample_event.data["message"] == "Hello, World!"
        assert sample_event.timestamp is not None
        assert sample_event.event_id.startswith("test_event_")
    
    def test_event_subscription(self, event_bus):
        """測試事件訂閱"""
        handler = Mock()
        event_bus.subscribe("test_event", handler)
        
        assert "test_event" in event_bus.subscribers
        assert handler in event_bus.subscribers["test_event"]
    
    @pytest.mark.asyncio
    async def test_event_publishing_sync_handler(self, event_bus, sample_event):
        """測試事件發布（同步處理器）"""
        handler = Mock()
        event_bus.subscribe("test_event", handler)
        
        await event_bus.publish(sample_event)
        
        handler.assert_called_once_with(sample_event)
    
    @pytest.mark.asyncio
    async def test_event_publishing_async_handler(self, event_bus, sample_event):
        """測試事件發布（異步處理器）"""
        handler_called = False
        
        async def async_handler(event):
            nonlocal handler_called
            handler_called = True
            assert event.event_type == "test_event"
        
        event_bus.subscribe("test_event", async_handler)
        await event_bus.publish(sample_event)
        
        assert handler_called is True
    
    @pytest.mark.asyncio
    async def test_event_publishing_multiple_handlers(self, event_bus, sample_event):
        """測試多個處理器的事件發布"""
        call_count = 0
        
        def handler1(event):
            nonlocal call_count
            call_count += 1
        
        async def handler2(event):
            nonlocal call_count
            call_count += 1
        
        event_bus.subscribe("test_event", handler1)
        event_bus.subscribe("test_event", handler2)
        
        await event_bus.publish(sample_event)
        
        assert call_count == 2


# ===== 事件驅動編排器測試 =====

class TestEventDrivenOrchestrator:
    """事件驅動編排器測試"""
    
    @pytest.fixture
    def mock_services(self):
        """模擬服務"""
        return {
            "user": AsyncMock(),
            "product": AsyncMock(),
            "order": AsyncMock()
        }
    
    @pytest.fixture
    def event_bus(self):
        """事件總線"""
        return EventBus()
    
    @pytest.fixture
    def event_orchestrator(self, mock_services, event_bus):
        """事件驅動編排器"""
        return EventDrivenOrchestrator(
            mock_services["user"],
            mock_services["product"],
            mock_services["order"],
            event_bus
        )
    
    @pytest.mark.asyncio
    async def test_order_created_event_handling(self, event_orchestrator, event_bus):
        """測試訂單建立事件處理"""
        order_event = Event("order_created", {"id": 1, "user_id": 1, "total": 100.0})
        
        with patch.object(event_orchestrator, '_handle_order_created') as mock_handler:
            await event_bus.publish(order_event)
            mock_handler.assert_called_once_with(order_event)
    
    @pytest.mark.asyncio
    async def test_inventory_updated_event_handling(self, event_orchestrator, event_bus):
        """測試庫存更新事件處理"""
        inventory_event = Event("inventory_updated", {
            "product_id": 1,
            "new_quantity": 3  # 低於警告閾值
        })
        
        warning_published = False
        
        async def check_warning_event(event):
            nonlocal warning_published
            if event.event_type == "low_inventory_warning":
                warning_published = True
        
        event_bus.subscribe("low_inventory_warning", check_warning_event)
        
        await event_bus.publish(inventory_event)
        
        # 等待一下讓事件處理完成
        await asyncio.sleep(0.1)
        
        assert warning_published is True
    
    @pytest.mark.asyncio
    async def test_user_registered_event_handling(self, event_orchestrator, event_bus):
        """測試使用者註冊事件處理"""
        user_event = Event("user_registered", {
            "id": 1,
            "email": "test@example.com",
            "name": "Test User"
        })
        
        with patch.object(event_orchestrator, '_handle_user_registered') as mock_handler:
            await event_bus.publish(user_event)
            mock_handler.assert_called_once_with(user_event)


# ===== 整合測試 =====

class TestMicroserviceIntegration:
    """微服務整合測試"""
    
    @pytest.mark.asyncio
    async def test_full_order_workflow_with_events(self):
        """測試完整的訂單工作流程（含事件）"""
        # 設定服務
        user_service = AsyncMock()
        product_service = AsyncMock()
        order_service = AsyncMock()
        event_bus = EventBus()
        
        orchestrator = EventDrivenOrchestrator(
            user_service, product_service, order_service, event_bus
        )
        
        # 設定模擬回應
        user_service.create_user.return_value = ServiceResponse(
            success=True,
            data={"id": 1, "name": "Alice", "email": "alice@example.com"}
        )
        
        order_service.create_order.return_value = ServiceResponse(
            success=True,
            data={"id": 1, "user_id": 1, "product_id": 1, "quantity": 2}
        )
        
        user_service.get_user.return_value = ServiceResponse(
            success=True,
            data={"id": 1, "name": "Alice", "email": "alice@example.com"}
        )
        
        product_service.get_product.return_value = ServiceResponse(
            success=True,
            data={"id": 1, "name": "Laptop", "price": 999.99}
        )
        
        # 追蹤事件發布
        events_published = []
        
        async def event_tracker(event):
            events_published.append(event.event_type)
        
        event_bus.subscribe("order_created", event_tracker)
        event_bus.subscribe("user_registered", event_tracker)
        
        # 執行工作流程
        user_data = {"name": "Alice", "email": "alice@example.com"}
        response = await orchestrator.create_complete_order(user_data, 1, 2)
        
        # 驗證結果
        assert response.success is True
        assert "user_details" in response.data
        assert "product_details" in response.data
        
        # 手動發布事件以測試事件處理
        await event_bus.publish(Event("user_registered", user_data))
        await event_bus.publish(Event("order_created", response.data))
        
        # 等待事件處理
        await asyncio.sleep(0.1)
        
        assert "user_registered" in events_published
        assert "order_created" in events_published


# ===== 性能測試 =====

@pytest.mark.slow
class TestMicroservicePerformance:
    """微服務性能測試"""
    
    @pytest.mark.asyncio
    async def test_concurrent_service_calls(self):
        """測試並發服務調用性能"""
        import time
        
        # 模擬服務
        async def mock_service_call():
            await asyncio.sleep(0.1)  # 模擬網路延遲
            return ServiceResponse(success=True, data={"id": 1})
        
        start_time = time.time()
        
        # 並發執行 10 個服務調用
        tasks = [mock_service_call() for _ in range(10)]
        results = await asyncio.gather(*tasks)
        
        end_time = time.time()
        duration = end_time - start_time
        
        # 並發執行應該接近單次調用時間，而不是總和
        assert duration < 0.5  # 應該在 0.5 秒內完成
        assert len(results) == 10
        assert all(result.success for result in results)
    
    @pytest.mark.asyncio
    async def test_circuit_breaker_performance_impact(self):
        """測試斷路器對性能的影響"""
        import time
        
        circuit_breaker = CircuitBreaker()
        
        async def fast_service():
            return "success"
        
        # 測試無斷路器的性能
        start_time = time.time()
        for _ in range(100):
            await fast_service()
        no_cb_duration = time.time() - start_time
        
        # 測試有斷路器的性能
        start_time = time.time()
        for _ in range(100):
            await circuit_breaker.call(fast_service)
        with_cb_duration = time.time() - start_time
        
        # 斷路器的開銷應該很小
        overhead_ratio = with_cb_duration / no_cb_duration
        assert overhead_ratio < 2.0  # 開銷應該小於 100% 