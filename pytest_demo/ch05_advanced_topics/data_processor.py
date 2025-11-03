"""
第五章：資料處理模組
用於展示測試覆蓋率、資料管理等進階主題
"""
import pandas as pd
import sqlite3
import json
import csv
from typing import Dict, List, Optional, Union
from pathlib import Path
from datetime import datetime, timedelta
import logging


class DataProcessor:
    """資料處理器"""
    
    def __init__(self, log_level: str = "INFO"):
        """初始化資料處理器"""
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(getattr(logging, log_level.upper()))
        
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
    
    def clean_user_data(self, raw_data: List[Dict]) -> pd.DataFrame:
        """清理使用者資料"""
        if not raw_data:
            raise ValueError("原始資料不能為空")
        
        self.logger.info(f"開始清理 {len(raw_data)} 筆使用者資料")
        
        # 轉換為 DataFrame
        df = pd.DataFrame(raw_data)
        
        # 記錄原始筆數
        original_count = len(df)
        
        # 移除空值
        df = df.dropna()
        
        # 標準化電子郵件
        if 'email' in df.columns:
            df['email'] = df['email'].str.lower().str.strip()
        
        # 年齡範圍驗證
        if 'age' in df.columns:
            df = df[(df['age'] >= 0) & (df['age'] <= 120)]
        
        # 移除重複的電子郵件
        if 'email' in df.columns:
            df = df.drop_duplicates(subset=['email'])
        
        cleaned_count = len(df)
        self.logger.info(f"清理完成：{original_count} -> {cleaned_count} 筆資料")
        
        return df
    
    def aggregate_sales_data(self, sales_data: pd.DataFrame) -> Dict:
        """聚合銷售資料"""
        if sales_data.empty:
            return {
                'total_revenue': 0,
                'total_orders': 0,
                'average_order_value': 0,
                'top_products': {}
            }
        
        self.logger.info("開始聚合銷售資料")
        
        # 基本統計
        total_revenue = sales_data['amount'].sum()
        total_orders = len(sales_data)
        average_order_value = sales_data['amount'].mean()
        
        # 熱門商品
        if 'product' in sales_data.columns:
            top_products = sales_data.groupby('product')['amount'].sum().nlargest(5).to_dict()
        else:
            top_products = {}
        
        # 按日期聚合（如果有日期欄位）
        daily_sales = {}
        if 'date' in sales_data.columns:
            sales_data['date'] = pd.to_datetime(sales_data['date'])
            daily_sales = sales_data.groupby(sales_data['date'].dt.date)['amount'].sum().to_dict()
            # 轉換日期為字串格式
            daily_sales = {str(k): v for k, v in daily_sales.items()}
        
        result = {
            'total_revenue': float(total_revenue),
            'total_orders': total_orders,
            'average_order_value': float(average_order_value),
            'top_products': top_products,
            'daily_sales': daily_sales
        }
        
        self.logger.info(f"聚合完成：總營收 {total_revenue}, 總訂單 {total_orders}")
        
        return result
    
    def filter_data_by_date_range(self, data: pd.DataFrame, start_date: str, end_date: str, date_column: str = 'date') -> pd.DataFrame:
        """根據日期範圍篩選資料"""
        if data.empty:
            return data
        
        if date_column not in data.columns:
            raise ValueError(f"資料中沒有 {date_column} 欄位")
        
        # 轉換日期
        data[date_column] = pd.to_datetime(data[date_column])
        start_date = pd.to_datetime(start_date)
        end_date = pd.to_datetime(end_date)
        
        if start_date > end_date:
            raise ValueError("開始日期不能晚於結束日期")
        
        # 篩選資料
        filtered_data = data[(data[date_column] >= start_date) & (data[date_column] <= end_date)]
        
        self.logger.info(f"日期篩選：{len(data)} -> {len(filtered_data)} 筆資料")
        
        return filtered_data
    
    def calculate_growth_rate(self, current_value: float, previous_value: float) -> float:
        """計算成長率"""
        if previous_value == 0:
            if current_value == 0:
                return 0.0
            else:
                return float('inf')  # 無限成長
        
        growth_rate = ((current_value - previous_value) / previous_value) * 100
        return round(growth_rate, 2)
    
    def export_to_csv(self, data: pd.DataFrame, file_path: str) -> bool:
        """匯出資料到 CSV 檔案"""
        try:
            data.to_csv(file_path, index=False, encoding='utf-8')
            self.logger.info(f"資料已匯出到 {file_path}")
            return True
        except Exception as e:
            self.logger.error(f"匯出失敗: {e}")
            return False
    
    def import_from_csv(self, file_path: str) -> pd.DataFrame:
        """從 CSV 檔案匯入資料"""
        try:
            data = pd.read_csv(file_path, encoding='utf-8')
            self.logger.info(f"從 {file_path} 匯入了 {len(data)} 筆資料")
            return data
        except Exception as e:
            self.logger.error(f"匯入失敗: {e}")
            raise


class DatabaseManager:
    """資料庫管理器"""
    
    def __init__(self, db_path: str):
        """初始化資料庫管理器"""
        self.db_path = db_path
        self.connection = None
        self.logger = logging.getLogger(__name__)
    
    def connect(self) -> bool:
        """連接資料庫"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row  # 啟用字典式存取
            self.logger.info(f"已連接到資料庫: {self.db_path}")
            return True
        except Exception as e:
            self.logger.error(f"資料庫連接失敗: {e}")
            return False
    
    def disconnect(self):
        """斷開資料庫連接"""
        if self.connection:
            self.connection.close()
            self.connection = None
            self.logger.info("資料庫連接已關閉")
    
    def create_tables(self) -> bool:
        """建立資料表"""
        if not self.connection:
            raise ConnectionError("資料庫未連接")
        
        try:
            cursor = self.connection.cursor()
            
            # 建立使用者表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    age INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 建立訂單表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    product_name TEXT,
                    quantity INTEGER,
                    unit_price DECIMAL(10,2),
                    total_price DECIMAL(10,2),
                    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            ''')
            
            self.connection.commit()
            self.logger.info("資料表建立完成")
            return True
        except Exception as e:
            self.logger.error(f"建立資料表失敗: {e}")
            return False
    
    def insert_user(self, name: str, email: str, age: int) -> Optional[int]:
        """插入使用者資料"""
        if not self.connection:
            raise ConnectionError("資料庫未連接")
        
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                "INSERT INTO users (name, email, age) VALUES (?, ?, ?)",
                (name, email, age)
            )
            user_id = cursor.lastrowid
            self.connection.commit()
            self.logger.info(f"使用者 {name} 已插入，ID: {user_id}")
            return user_id
        except sqlite3.IntegrityError as e:
            self.logger.error(f"插入使用者失敗（可能是重複的電子郵件）: {e}")
            return None
        except Exception as e:
            self.logger.error(f"插入使用者失敗: {e}")
            return None
    
    def get_user_by_email(self, email: str) -> Optional[Dict]:
        """根據電子郵件獲取使用者"""
        if not self.connection:
            raise ConnectionError("資料庫未連接")
        
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        row = cursor.fetchone()
        
        if row:
            return dict(row)
        return None
    
    def get_user_orders(self, user_id: int) -> List[Dict]:
        """獲取使用者的所有訂單"""
        if not self.connection:
            raise ConnectionError("資料庫未連接")
        
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM orders WHERE user_id = ?", (user_id,))
        rows = cursor.fetchall()
        
        return [dict(row) for row in rows]
    
    def insert_order(self, user_id: int, product_name: str, quantity: int, unit_price: float) -> Optional[int]:
        """插入訂單資料"""
        if not self.connection:
            raise ConnectionError("資料庫未連接")
        
        total_price = quantity * unit_price
        
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                "INSERT INTO orders (user_id, product_name, quantity, unit_price, total_price) VALUES (?, ?, ?, ?, ?)",
                (user_id, product_name, quantity, unit_price, total_price)
            )
            order_id = cursor.lastrowid
            self.connection.commit()
            self.logger.info(f"訂單已插入，ID: {order_id}")
            return order_id
        except Exception as e:
            self.logger.error(f"插入訂單失敗: {e}")
            return None
    
    def get_sales_summary(self, start_date: str = None, end_date: str = None) -> Dict:
        """獲取銷售摘要"""
        if not self.connection:
            raise ConnectionError("資料庫未連接")
        
        cursor = self.connection.cursor()
        
        # 建構查詢語句
        query = "SELECT COUNT(*) as total_orders, SUM(total_price) as total_revenue FROM orders"
        params = []
        
        if start_date and end_date:
            query += " WHERE order_date BETWEEN ? AND ?"
            params.extend([start_date, end_date])
        
        cursor.execute(query, params)
        result = cursor.fetchone()
        
        return {
            'total_orders': result['total_orders'] or 0,
            'total_revenue': float(result['total_revenue'] or 0)
        }


class DataValidator:
    """資料驗證器"""
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """驗證電子郵件格式"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_age(age: Union[int, str]) -> bool:
        """驗證年齡"""
        try:
            age_int = int(age)
            return 0 <= age_int <= 120
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def validate_price(price: Union[float, str]) -> bool:
        """驗證價格"""
        try:
            price_float = float(price)
            return price_float >= 0
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def validate_user_data(data: Dict) -> Dict:
        """驗證使用者資料"""
        errors = []
        
        # 必要欄位檢查
        required_fields = ['name', 'email', 'age']
        for field in required_fields:
            if field not in data or data[field] is None or data[field] == '':
                errors.append(f"Missing required field: {field}")
        
        # 電子郵件格式檢查
        if 'email' in data and data['email'] and not DataValidator.validate_email(data['email']):
            errors.append("Invalid email format")
        
        # 年齡檢查
        if 'age' in data and data['age'] is not None and not DataValidator.validate_age(data['age']):
            errors.append("Age must be between 0 and 120")
        
        # 姓名長度檢查
        if 'name' in data and data['name'] and len(str(data['name']).strip()) < 2:
            errors.append("Name must be at least 2 characters long")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors
        }


class ReportGenerator:
    """報告生成器"""
    
    def __init__(self, data_processor: DataProcessor, db_manager: DatabaseManager):
        """初始化報告生成器"""
        self.data_processor = data_processor
        self.db_manager = db_manager
        self.logger = logging.getLogger(__name__)
    
    def generate_user_report(self) -> Dict:
        """生成使用者報告"""
        if not self.db_manager.connection:
            raise ConnectionError("資料庫未連接")
        
        cursor = self.db_manager.connection.cursor()
        
        # 統計使用者資料
        cursor.execute("SELECT COUNT(*) as total_users FROM users")
        total_users = cursor.fetchone()['total_users']
        
        cursor.execute("SELECT AVG(age) as avg_age FROM users WHERE age IS NOT NULL")
        avg_age = cursor.fetchone()['avg_age']
        
        # 年齡分佈
        cursor.execute("""
            SELECT 
                CASE 
                    WHEN age < 18 THEN '未成年'
                    WHEN age BETWEEN 18 AND 30 THEN '青年'
                    WHEN age BETWEEN 31 AND 50 THEN '中年'
                    ELSE '老年'
                END as age_group,
                COUNT(*) as count
            FROM users 
            WHERE age IS NOT NULL
            GROUP BY age_group
        """)
        age_distribution = {row['age_group']: row['count'] for row in cursor.fetchall()}
        
        report = {
            'total_users': total_users,
            'average_age': round(float(avg_age or 0), 2),
            'age_distribution': age_distribution,
            'generated_at': datetime.now().isoformat()
        }
        
        self.logger.info("使用者報告生成完成")
        return report
    
    def generate_sales_report(self, start_date: str = None, end_date: str = None) -> Dict:
        """生成銷售報告"""
        summary = self.db_manager.get_sales_summary(start_date, end_date)
        
        if not self.db_manager.connection:
            raise ConnectionError("資料庫未連接")
        
        cursor = self.db_manager.connection.cursor()
        
        # 熱門商品
        query = """
            SELECT product_name, SUM(quantity) as total_quantity, SUM(total_price) as total_revenue
            FROM orders
        """
        params = []
        
        if start_date and end_date:
            query += " WHERE order_date BETWEEN ? AND ?"
            params.extend([start_date, end_date])
        
        query += " GROUP BY product_name ORDER BY total_revenue DESC LIMIT 5"
        
        cursor.execute(query, params)
        top_products = [dict(row) for row in cursor.fetchall()]
        
        report = {
            'summary': summary,
            'top_products': top_products,
            'period': {
                'start_date': start_date,
                'end_date': end_date
            },
            'generated_at': datetime.now().isoformat()
        }
        
        self.logger.info("銷售報告生成完成")
        return report
    
    def export_report_to_json(self, report: Dict, file_path: str) -> bool:
        """將報告匯出為 JSON 檔案"""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)
            self.logger.info(f"報告已匯出到 {file_path}")
            return True
        except Exception as e:
            self.logger.error(f"匯出報告失敗: {e}")
            return False 