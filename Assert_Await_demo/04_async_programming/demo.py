#!/usr/bin/env python3
"""
非同步程式設計進階示範
展示實用的非同步設計模式與最佳實踐
"""

import asyncio
import random
import time
from typing import List, Dict, Any
from dataclasses import dataclass, field


@dataclass
class TaskResult:
    """任務結果資料類別"""
    task_id: str
    result: Any
    duration: float
    status: str = "completed"


@dataclass
class WorkerPool:
    """工作池管理器"""
    max_workers: int = 5
    active_tasks: int = field(default=0, init=False)
    completed_tasks: int = field(default=0, init=False)
    semaphore: asyncio.Semaphore = field(init=False)
    
    def __post_init__(self):
        """初始化信號量限制並發數"""
        self.semaphore = asyncio.Semaphore(self.max_workers)


async def simulate_api_call(endpoint: str, delay: float = None) -> Dict[str, Any]:
    """模擬 API 呼叫 - 基礎非同步操作"""
    if delay is None:
        delay = random.uniform(0.1, 0.5)  # 隨機延遲
    
    print(f"🌐 呼叫 API: {endpoint}")
    await asyncio.sleep(delay)
    
    # 模擬偶爾的失敗
    if random.random() < 0.1:  # 10% 失敗率
        raise ConnectionError(f"API {endpoint} 連接失敗")
    
    return {
        "endpoint": endpoint,
        "data": f"來自 {endpoint} 的資料",
        "timestamp": time.time(),
        "delay": delay
    }


async def producer_consumer_demo():
    """生產者-消費者模式示範"""
    print("=== 生產者-消費者模式示範 ===\n")
    
    # 建立任務隊列
    task_queue = asyncio.Queue(maxsize=10)
    results = []
    
    async def producer(name: str, count: int):
        """生產者 - 產生任務"""
        print(f"🏭 生產者 {name} 開始工作")
        for i in range(count):
            task = f"{name}-task-{i+1}"
            await task_queue.put(task)
            print(f"➕ 生產任務: {task}")
            await asyncio.sleep(0.1)  # 模擬生產間隔
        print(f"✅ 生產者 {name} 完成")
    
    async def consumer(name: str, worker_pool: WorkerPool):
        """消費者 - 處理任務"""
        print(f"👷 消費者 {name} 開始工作")
        while True:
            try:
                # 等待任務，設定超時避免無限等待
                task = await asyncio.wait_for(task_queue.get(), timeout=2.0)
                
                # 使用信號量限制並發
                async with worker_pool.semaphore:
                    worker_pool.active_tasks += 1
                    print(f"🔧 {name} 處理任務: {task} (活躍: {worker_pool.active_tasks})")
                    
                    # 模擬任務處理時間
                    processing_time = random.uniform(0.2, 0.8)
                    await asyncio.sleep(processing_time)
                    
                    result = TaskResult(
                        task_id=task,
                        result=f"處理完成: {task}",
                        duration=processing_time
                    )
                    results.append(result)
                    
                    worker_pool.active_tasks -= 1
                    worker_pool.completed_tasks += 1
                    print(f"✅ {name} 完成任務: {task}")
                
                # 標記任務完成
                task_queue.task_done()
                
            except asyncio.TimeoutError:
                print(f"⏰ {name} 等待超時，停止工作")
                break
            except Exception as e:
                print(f"❌ {name} 處理錯誤: {e}")
    
    # 建立工作池
    worker_pool = WorkerPool(max_workers=3)
    
    # 啟動生產者和消費者
    producers = [
        producer("生產者A", 5),
        producer("生產者B", 3)
    ]
    
    consumers = [
        consumer("消費者1", worker_pool),
        consumer("消費者2", worker_pool),
        consumer("消費者3", worker_pool)
    ]
    
    # 並發執行
    await asyncio.gather(*producers, *consumers, return_exceptions=True)
    
    print(f"\n📊 處理統計: 完成 {worker_pool.completed_tasks} 個任務")
    return results


async def batch_processing_demo():
    """批次處理示範 - 提升效能的重要模式"""
    print("\n=== 批次處理示範 ===\n")
    
    async def process_batch(items: List[str], batch_size: int = 5) -> List[TaskResult]:
        """批次處理項目"""
        results = []
        
        # 將項目分組處理
        for i in range(0, len(items), batch_size):
            batch = items[i:i + batch_size]
            print(f"📦 處理批次 {i//batch_size + 1}: {len(batch)} 個項目")
            
            # 並發處理批次內的項目
            batch_tasks = [
                simulate_api_call(f"api/{item}", 0.2)
                for item in batch
            ]
            
            try:
                batch_results = await asyncio.gather(*batch_tasks, return_exceptions=True)
                
                for item, result in zip(batch, batch_results):
                    if isinstance(result, Exception):
                        print(f"❌ {item} 失敗: {result}")
                        results.append(TaskResult(item, None, 0, "failed"))
                    else:
                        print(f"✅ {item} 成功")
                        results.append(TaskResult(item, result, 0.2, "success"))
                        
            except Exception as e:
                print(f"❌ 批次處理失敗: {e}")
            
            # 批次間的小延遲，避免過載
            await asyncio.sleep(0.1)
        
        return results
    
    # 測試批次處理
    test_items = [f"item-{i:03d}" for i in range(1, 16)]  # 15 個項目
    start_time = time.time()
    
    results = await process_batch(test_items, batch_size=4)
    
    end_time = time.time()
    success_count = sum(1 for r in results if r.status == "success")
    
    print(f"⏱️ 批次處理時間: {end_time - start_time:.2f} 秒")
    print(f"📈 成功率: {success_count}/{len(results)} ({success_count/len(results)*100:.1f}%)")


async def background_task_demo():
    """背景任務示範 - 不阻塞主流程"""
    print("\n=== 背景任務示範 ===\n")
    
    async def background_monitor():
        """背景監控任務"""
        count = 0
        while True:
            count += 1
            print(f"🔍 背景監控運行中... (第 {count} 次)")
            await asyncio.sleep(1)
            
            if count >= 5:  # 運行 5 次後停止
                print("🔍 背景監控完成")
                break
    
    async def main_workflow():
        """主要工作流程"""
        print("🚀 主要工作流程開始")
        
        # 模擬主要業務邏輯
        for i in range(3):
            print(f"📋 執行主要任務 {i+1}")
            await asyncio.sleep(0.8)
        
        print("✅ 主要工作流程完成")
    
    # 啟動背景任務（不等待完成）
    monitor_task = asyncio.create_task(background_monitor())
    
    # 執行主要工作流程
    await main_workflow()
    
    # 等待背景任務完成
    await monitor_task
    
    print("🎯 所有任務完成")


async def retry_with_exponential_backoff(operation, max_retries: int = 3):
    """指數退避重試機制"""
    for attempt in range(max_retries):
        try:
            result = await operation()
            return result
        except Exception as e:
            if attempt == max_retries - 1:
                raise e
            
            backoff_time = 2 ** attempt  # 指數退避
            print(f"🔄 重試 {attempt + 1}/{max_retries}，{backoff_time} 秒後重試")
            await asyncio.sleep(backoff_time)


async def resilient_programming_demo():
    """彈性程式設計示範 - 錯誤處理與重試"""
    print("\n=== 彈性程式設計示範 ===\n")
    
    async def unreliable_operation():
        """不可靠的操作 - 70% 失敗率"""
        if random.random() < 0.7:
            raise ConnectionError("模擬的網路錯誤")
        return "操作成功！"
    
    # 測試重試機制
    try:
        result = await retry_with_exponential_backoff(unreliable_operation)
        print(f"✅ 最終結果: {result}")
    except Exception as e:
        print(f"❌ 重試後仍失敗: {e}")


async def performance_monitoring_demo():
    """效能監控示範"""
    print("\n=== 效能監控示範 ===\n")
    
    async def monitored_operation(name: str, duration: float):
        """受監控的操作"""
        start_time = time.time()
        print(f"⏱️ {name} 開始")
        
        await asyncio.sleep(duration)
        
        end_time = time.time()
        actual_duration = end_time - start_time
        print(f"✅ {name} 完成 - 實際耗時: {actual_duration:.3f}s")
        return actual_duration
    
    # 並發執行多個受監控的操作
    operations = [
        ("快速操作", 0.1),
        ("中等操作", 0.3),
        ("緩慢操作", 0.5)
    ]
    
    start_time = time.time()
    durations = await asyncio.gather(*[
        monitored_operation(name, duration) 
        for name, duration in operations
    ])
    total_time = time.time() - start_time
    
    print(f"📊 總執行時間: {total_time:.3f}s")
    print(f"📊 並發效率: {sum(d for _, d in operations) / total_time:.1f}x")


async def main():
    """主要示範函式"""
    print("📘 非同步程式設計進階示範\n")
    
    # 1. 生產者-消費者模式
    await producer_consumer_demo()
    
    # 2. 批次處理
    await batch_processing_demo()
    
    # 3. 背景任務
    await background_task_demo()
    
    # 4. 彈性程式設計
    await resilient_programming_demo()
    
    # 5. 效能監控
    await performance_monitoring_demo()
    
    print("\n🎓 進階技巧總結:")
    print("- 使用生產者-消費者模式管理工作流")
    print("- 批次處理提升整體效能")
    print("- 背景任務不阻塞主流程")
    print("- 重試機制提升程式可靠性")
    print("- 監控與限制確保資源合理使用")


if __name__ == "__main__":
    asyncio.run(main()) 