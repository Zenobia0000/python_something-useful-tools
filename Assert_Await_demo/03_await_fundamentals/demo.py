#!/usr/bin/env python3
"""
Await 基礎概念示範
展示非同步程式設計的核心概念與基本用法
"""

import asyncio
import time
from typing import List


async def simple_await_demo():
    """最基本的 await 使用示範"""
    print("🚀 開始非同步操作")
    
    # 模擬非同步等待
    await asyncio.sleep(1)
    
    print("✅ 非同步操作完成")
    return "完成"


async def download_simulation(file_name: str, duration: float) -> str:
    """模擬檔案下載 - 展示基本 await 用法"""
    print(f"📥 開始下載 {file_name}")
    
    # 模擬下載時間
    await asyncio.sleep(duration)
    
    print(f"✅ {file_name} 下載完成")
    return f"{file_name} 已下載"


async def database_query_simulation(query: str, delay: float) -> dict:
    """模擬資料庫查詢 - 展示 await 在資料操作中的應用"""
    print(f"🔍 執行查詢: {query}")
    
    # 模擬查詢處理時間
    await asyncio.sleep(delay)
    
    result = {
        "query": query,
        "rows": 42,
        "time": delay,
        "status": "success"
    }
    
    print(f"✅ 查詢完成: 找到 {result['rows']} 筆資料")
    return result


def sync_download_comparison(files: List[str]) -> float:
    """同步下載比較 - 展示傳統阻塞方式"""
    print("\n=== 同步下載 ===")
    start_time = time.time()
    
    for file_name in files:
        print(f"📥 下載 {file_name}")
        time.sleep(1)  # 模擬下載時間
        print(f"✅ {file_name} 完成")
    
    end_time = time.time()
    total_time = end_time - start_time
    print(f"⏱️ 同步下載總時間: {total_time:.2f} 秒")
    return total_time


async def async_download_comparison(files: List[str]) -> float:
    """非同步下載比較 - 展示 await 並發優勢"""
    print("\n=== 非同步下載 ===")
    start_time = time.time()
    
    # 建立並發任務列表
    download_tasks = [
        download_simulation(file_name, 1.0) 
        for file_name in files
    ]
    
    # 等待所有下載完成
    results = await asyncio.gather(*download_tasks)
    
    end_time = time.time()
    total_time = end_time - start_time
    print(f"⏱️ 非同步下載總時間: {total_time:.2f} 秒")
    print(f"📊 加速比: {len(files):.1f}x")
    
    return total_time


async def sequential_await_demo():
    """順序 await 示範 - 展示順序執行"""
    print("\n=== 順序 Await 示範 ===")
    start_time = time.time()
    
    # 順序執行多個非同步操作
    result1 = await download_simulation("檔案A.txt", 0.5)
    result2 = await database_query_simulation("SELECT * FROM users", 0.8)
    result3 = await download_simulation("檔案B.txt", 0.3)
    
    end_time = time.time()
    total_time = end_time - start_time
    
    print(f"⏱️ 順序執行總時間: {total_time:.2f} 秒")
    return [result1, result2, result3]


async def concurrent_await_demo():
    """並發 await 示範 - 展示並發執行"""
    print("\n=== 並發 Await 示範 ===")
    start_time = time.time()
    
    # 建立並發任務
    task1 = download_simulation("檔案C.txt", 0.5)
    task2 = database_query_simulation("SELECT * FROM products", 0.8)
    task3 = download_simulation("檔案D.txt", 0.3)
    
    # 並發執行所有任務
    results = await asyncio.gather(task1, task2, task3)
    
    end_time = time.time()
    total_time = end_time - start_time
    
    print(f"⏱️ 並發執行總時間: {total_time:.2f} 秒")
    return results


async def error_handling_demo():
    """錯誤處理示範 - 展示 await 中的異常處理"""
    print("\n=== 錯誤處理示範 ===")
    
    async def failing_operation(should_fail: bool = True) -> str:
        """可能失敗的非同步操作"""
        await asyncio.sleep(0.1)
        if should_fail:
            raise ValueError("模擬的操作失敗")
        return "操作成功"
    
    # 處理成功案例
    try:
        result = await failing_operation(False)
        print(f"✅ {result}")
    except ValueError as e:
        print(f"❌ 錯誤: {e}")
    
    # 處理失敗案例
    try:
        result = await failing_operation(True)
        print(f"✅ {result}")
    except ValueError as e:
        print(f"❌ 捕獲錯誤: {e}")


async def timeout_demo():
    """超時處理示範 - 展示 await 的超時控制"""
    print("\n=== 超時處理示範 ===")
    
    async def slow_operation() -> str:
        """緩慢的操作"""
        print("🐌 開始緩慢操作...")
        await asyncio.sleep(3)  # 模擬長時間操作
        return "緩慢操作完成"
    
    try:
        # 設定 2 秒超時
        result = await asyncio.wait_for(slow_operation(), timeout=2.0)
        print(f"✅ {result}")
    except asyncio.TimeoutError:
        print("⏰ 操作超時！")


async def main():
    """主要示範函式"""
    print("📘 Await 基礎概念示範\n")
    
    # 1. 基本 await 使用
    result = await simple_await_demo()
    print(f"結果: {result}\n")
    
    # 2. 同步 vs 非同步效能比較
    test_files = ["檔案1.txt", "檔案2.txt", "檔案3.txt"]
    
    sync_time = sync_download_comparison(test_files)
    async_time = await async_download_comparison(test_files)
    
    speedup = sync_time / async_time
    print(f"🚀 效能提升: {speedup:.1f}x")
    
    # 3. 順序 vs 並發執行比較
    await sequential_await_demo()
    await concurrent_await_demo()
    
    # 4. 錯誤處理
    await error_handling_demo()
    
    # 5. 超時處理
    await timeout_demo()
    
    print("\n📝 重點總結:")
    print("- await 讓程式在等待時不阻塞")
    print("- 並發執行可以大幅提升效能")
    print("- 需要適當的錯誤處理與超時控制")
    print("- 適合 I/O 密集型任務")


if __name__ == "__main__":
    # 執行非同步主程式
    asyncio.run(main()) 