"""
第六章：資料處理管線案例
展示資料管線的測試策略和技巧
"""
import pandas as pd
import sqlite3
import json
from typing import Dict, List, Optional, Callable, Any
from datetime import datetime, timedelta
from pathlib import Path
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
import asyncio
import aiofiles
import httpx


# ===== 資料模型 =====

@dataclass
class ProcessingResult:
    """處理結果模型"""
    success: bool
    processed_records: int
    errors: List[str]
    execution_time: float
    metadata: Dict[str, Any]


@dataclass
class ValidationError:
    """驗證錯誤模型"""
    record_id: str
    field: str
    error_message: str
    severity: str  # 'error', 'warning'


# ===== 抽象接口 =====

class DataSource(ABC):
    """資料來源抽象接口"""
    
    @abstractmethod
    async def read_data(self) -> pd.DataFrame:
        """讀取資料"""
        pass
    
    @abstractmethod
    async def validate_connection(self) -> bool:
        """驗證連接"""
        pass


class DataSink(ABC):
    """資料輸出抽象接口"""
    
    @abstractmethod
    async def write_data(self, data: pd.DataFrame) -> bool:
        """寫入資料"""
        pass
    
    @abstractmethod
    async def validate_connection(self) -> bool:
        """驗證連接"""
        pass


class DataTransformer(ABC):
    """資料轉換器抽象接口"""
    
    @abstractmethod
    async def transform(self, data: pd.DataFrame) -> pd.DataFrame:
        """轉換資料"""
        pass
    
    @abstractmethod
    def validate_schema(self, data: pd.DataFrame) -> List[ValidationError]:
        """驗證資料結構"""
        pass


class DataValidator(ABC):
    """資料驗證器抽象接口"""
    
    @abstractmethod
    def validate(self, data: pd.DataFrame) -> List[ValidationError]:
        """驗證資料"""
        pass


# ===== 資料來源實現 =====

class CSVDataSource(DataSource):
    """CSV 資料來源"""
    
    def __init__(self, file_path: str, encoding: str = "utf-8"):
        self.file_path = Path(file_path)
        self.encoding = encoding
        self.logger = logging.getLogger(__name__)
    
    async def read_data(self) -> pd.DataFrame:
        """讀取 CSV 資料"""
        try:
            # 異步讀取檔案
            async with aiofiles.open(self.file_path, mode='r', encoding=self.encoding) as file:
                content = await file.read()
            
            # 使用 StringIO 讓 pandas 讀取
            from io import StringIO
            df = pd.read_csv(StringIO(content))
            
            self.logger.info(f"Successfully loaded {len(df)} records from {self.file_path}")
            return df
            
        except Exception as e:
            self.logger.error(f"Failed to read CSV file {self.file_path}: {e}")
            raise
    
    async def validate_connection(self) -> bool:
        """驗證檔案是否存在"""
        return self.file_path.exists() and self.file_path.is_file()


class APIDataSource(DataSource):
    """API 資料來源"""
    
    def __init__(self, api_url: str, headers: Dict[str, str] = None, timeout: int = 30):
        self.api_url = api_url
        self.headers = headers or {}
        self.timeout = timeout
        self.logger = logging.getLogger(__name__)
    
    async def read_data(self) -> pd.DataFrame:
        """從 API 讀取資料"""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(self.api_url, headers=self.headers)
                response.raise_for_status()
                
                data = response.json()
                df = pd.DataFrame(data)
                
                self.logger.info(f"Successfully loaded {len(df)} records from API")
                return df
                
        except Exception as e:
            self.logger.error(f"Failed to read from API {self.api_url}: {e}")
            raise
    
    async def validate_connection(self) -> bool:
        """驗證 API 連接"""
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                response = await client.head(self.api_url, headers=self.headers)
                return response.status_code == 200
        except Exception:
            return False


class DatabaseDataSource(DataSource):
    """資料庫資料來源"""
    
    def __init__(self, connection_string: str, query: str):
        self.connection_string = connection_string
        self.query = query
        self.logger = logging.getLogger(__name__)
    
    async def read_data(self) -> pd.DataFrame:
        """從資料庫讀取資料"""
        try:
            # 在實際應用中，這裡應該使用異步資料庫連接
            # 這裡為了簡化使用同步連接
            loop = asyncio.get_event_loop()
            df = await loop.run_in_executor(
                None, 
                lambda: pd.read_sql_query(self.query, self.connection_string)
            )
            
            self.logger.info(f"Successfully loaded {len(df)} records from database")
            return df
            
        except Exception as e:
            self.logger.error(f"Failed to read from database: {e}")
            raise
    
    async def validate_connection(self) -> bool:
        """驗證資料庫連接"""
        try:
            conn = sqlite3.connect(self.connection_string)
            conn.close()
            return True
        except Exception:
            return False


# ===== 資料輸出實現 =====

class CSVDataSink(DataSink):
    """CSV 資料輸出"""
    
    def __init__(self, file_path: str, encoding: str = "utf-8"):
        self.file_path = Path(file_path)
        self.encoding = encoding
        self.logger = logging.getLogger(__name__)
    
    async def write_data(self, data: pd.DataFrame) -> bool:
        """寫入 CSV 資料"""
        try:
            # 確保目錄存在
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 異步寫入
            csv_content = data.to_csv(index=False)
            async with aiofiles.open(self.file_path, mode='w', encoding=self.encoding) as file:
                await file.write(csv_content)
            
            self.logger.info(f"Successfully wrote {len(data)} records to {self.file_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to write CSV file {self.file_path}: {e}")
            return False
    
    async def validate_connection(self) -> bool:
        """驗證寫入權限"""
        try:
            # 嘗試建立父目錄
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            return True
        except Exception:
            return False


class DatabaseDataSink(DataSink):
    """資料庫資料輸出"""
    
    def __init__(self, connection_string: str, table_name: str, if_exists: str = "append"):
        self.connection_string = connection_string
        self.table_name = table_name
        self.if_exists = if_exists
        self.logger = logging.getLogger(__name__)
    
    async def write_data(self, data: pd.DataFrame) -> bool:
        """寫入資料庫"""
        try:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None, 
                lambda: data.to_sql(
                    self.table_name, 
                    self.connection_string, 
                    if_exists=self.if_exists,
                    index=False
                )
            )
            
            self.logger.info(f"Successfully wrote {len(data)} records to table {self.table_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to write to database table {self.table_name}: {e}")
            return False
    
    async def validate_connection(self) -> bool:
        """驗證資料庫連接"""
        try:
            conn = sqlite3.connect(self.connection_string)
            conn.close()
            return True
        except Exception:
            return False


# ===== 資料轉換器實現 =====

class UserDataTransformer(DataTransformer):
    """使用者資料轉換器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.required_columns = ['name', 'email', 'age']
    
    async def transform(self, data: pd.DataFrame) -> pd.DataFrame:
        """轉換使用者資料"""
        try:
            transformed_data = data.copy()
            
            # 清理姓名欄位
            if 'name' in transformed_data.columns:
                transformed_data['name'] = transformed_data['name'].str.strip().str.title()
            
            # 正規化郵件地址
            if 'email' in transformed_data.columns:
                transformed_data['email'] = transformed_data['email'].str.lower().str.strip()
            
            # 轉換年齡為整數
            if 'age' in transformed_data.columns:
                transformed_data['age'] = pd.to_numeric(transformed_data['age'], errors='coerce')
            
            # 添加處理時間戳
            transformed_data['processed_at'] = datetime.now()
            
            # 生成唯一 ID（如果不存在）
            if 'id' not in transformed_data.columns:
                transformed_data['id'] = range(1, len(transformed_data) + 1)
            
            self.logger.info(f"Successfully transformed {len(transformed_data)} user records")
            return transformed_data
            
        except Exception as e:
            self.logger.error(f"Failed to transform user data: {e}")
            raise
    
    def validate_schema(self, data: pd.DataFrame) -> List[ValidationError]:
        """驗證使用者資料結構"""
        errors = []
        
        # 檢查必要欄位
        for column in self.required_columns:
            if column not in data.columns:
                errors.append(ValidationError(
                    record_id="schema",
                    field=column,
                    error_message=f"Missing required column: {column}",
                    severity="error"
                ))
        
        return errors


class SalesDataTransformer(DataTransformer):
    """銷售資料轉換器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.required_columns = ['product_id', 'quantity', 'price', 'order_date']
    
    async def transform(self, data: pd.DataFrame) -> pd.DataFrame:
        """轉換銷售資料"""
        try:
            transformed_data = data.copy()
            
            # 轉換日期格式
            if 'order_date' in transformed_data.columns:
                transformed_data['order_date'] = pd.to_datetime(
                    transformed_data['order_date'], 
                    errors='coerce'
                )
            
            # 計算總金額
            if 'quantity' in transformed_data.columns and 'price' in transformed_data.columns:
                transformed_data['total_amount'] = (
                    transformed_data['quantity'] * transformed_data['price']
                )
            
            # 添加年月欄位方便聚合
            if 'order_date' in transformed_data.columns:
                transformed_data['year_month'] = (
                    transformed_data['order_date'].dt.to_period('M')
                )
            
            self.logger.info(f"Successfully transformed {len(transformed_data)} sales records")
            return transformed_data
            
        except Exception as e:
            self.logger.error(f"Failed to transform sales data: {e}")
            raise
    
    def validate_schema(self, data: pd.DataFrame) -> List[ValidationError]:
        """驗證銷售資料結構"""
        errors = []
        
        # 檢查必要欄位
        for column in self.required_columns:
            if column not in data.columns:
                errors.append(ValidationError(
                    record_id="schema",
                    field=column,
                    error_message=f"Missing required column: {column}",
                    severity="error"
                ))
        
        return errors


# ===== 資料驗證器實現 =====

class EmailValidator(DataValidator):
    """郵件地址驗證器"""
    
    def validate(self, data: pd.DataFrame) -> List[ValidationError]:
        """驗證郵件地址格式"""
        errors = []
        
        if 'email' not in data.columns:
            return errors
        
        import re
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        for idx, email in data['email'].items():
            if pd.isna(email) or not isinstance(email, str):
                errors.append(ValidationError(
                    record_id=str(idx),
                    field="email",
                    error_message="Email is missing or not a string",
                    severity="error"
                ))
            elif not re.match(email_pattern, email):
                errors.append(ValidationError(
                    record_id=str(idx),
                    field="email",
                    error_message=f"Invalid email format: {email}",
                    severity="error"
                ))
        
        return errors


class AgeValidator(DataValidator):
    """年齡驗證器"""
    
    def validate(self, data: pd.DataFrame) -> List[ValidationError]:
        """驗證年齡範圍"""
        errors = []
        
        if 'age' not in data.columns:
            return errors
        
        for idx, age in data['age'].items():
            if pd.isna(age):
                errors.append(ValidationError(
                    record_id=str(idx),
                    field="age",
                    error_message="Age is missing",
                    severity="warning"
                ))
            elif not isinstance(age, (int, float)) or age < 0 or age > 150:
                errors.append(ValidationError(
                    record_id=str(idx),
                    field="age",
                    error_message=f"Invalid age value: {age}",
                    severity="error"
                ))
        
        return errors


class DuplicateValidator(DataValidator):
    """重複記錄驗證器"""
    
    def __init__(self, key_columns: List[str]):
        self.key_columns = key_columns
    
    def validate(self, data: pd.DataFrame) -> List[ValidationError]:
        """檢查重複記錄"""
        errors = []
        
        # 檢查關鍵欄位是否存在
        missing_columns = [col for col in self.key_columns if col not in data.columns]
        if missing_columns:
            errors.append(ValidationError(
                record_id="schema",
                field=",".join(missing_columns),
                error_message=f"Missing key columns for duplicate check: {missing_columns}",
                severity="error"
            ))
            return errors
        
        # 找出重複記錄
        duplicates = data.duplicated(subset=self.key_columns, keep=False)
        duplicate_indices = data[duplicates].index
        
        for idx in duplicate_indices:
            key_values = data.loc[idx, self.key_columns].to_dict()
            errors.append(ValidationError(
                record_id=str(idx),
                field=",".join(self.key_columns),
                error_message=f"Duplicate record found with keys: {key_values}",
                severity="warning"
            ))
        
        return errors


# ===== 資料管線 =====

class DataPipeline:
    """資料處理管線"""
    
    def __init__(self, 
                 source: DataSource,
                 sink: DataSink,
                 transformers: List[DataTransformer] = None,
                 validators: List[DataValidator] = None,
                 error_handler: Callable = None):
        self.source = source
        self.sink = sink
        self.transformers = transformers or []
        self.validators = validators or []
        self.error_handler = error_handler
        self.logger = logging.getLogger(__name__)
    
    async def run(self) -> ProcessingResult:
        """執行資料管線"""
        start_time = datetime.now()
        errors = []
        processed_records = 0
        
        try:
            # 1. 驗證連接
            if not await self.source.validate_connection():
                raise Exception("Source connection validation failed")
            
            if not await self.sink.validate_connection():
                raise Exception("Sink connection validation failed")
            
            # 2. 讀取資料
            data = await self.source.read_data()
            if data.empty:
                return ProcessingResult(
                    success=True,
                    processed_records=0,
                    errors=["No data to process"],
                    execution_time=0.0,
                    metadata={"stage": "read"}
                )
            
            # 3. 執行轉換
            for transformer in self.transformers:
                # 驗證結構
                schema_errors = transformer.validate_schema(data)
                if schema_errors:
                    error_errors = [e for e in schema_errors if e.severity == "error"]
                    if error_errors:
                        raise Exception(f"Schema validation failed: {[e.error_message for e in error_errors]}")
                
                # 執行轉換
                data = await transformer.transform(data)
            
            # 4. 執行驗證
            for validator in self.validators:
                validation_errors = validator.validate(data)
                errors.extend([e.error_message for e in validation_errors])
            
            # 5. 過濾錯誤記錄（可選）
            if errors and self.error_handler:
                data, filtered_errors = await self.error_handler(data, errors)
                errors = filtered_errors
            
            # 6. 寫入資料
            success = await self.sink.write_data(data)
            if not success:
                raise Exception("Failed to write data to sink")
            
            processed_records = len(data)
            execution_time = (datetime.now() - start_time).total_seconds()
            
            return ProcessingResult(
                success=True,
                processed_records=processed_records,
                errors=errors,
                execution_time=execution_time,
                metadata={
                    "transformers": len(self.transformers),
                    "validators": len(self.validators),
                    "data_shape": data.shape
                }
            )
            
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            self.logger.error(f"Pipeline execution failed: {e}")
            
            return ProcessingResult(
                success=False,
                processed_records=processed_records,
                errors=[str(e)],
                execution_time=execution_time,
                metadata={"error_stage": "execution"}
            )
    
    async def dry_run(self) -> Dict[str, Any]:
        """執行乾跑（不實際寫入資料）"""
        try:
            # 驗證連接
            source_valid = await self.source.validate_connection()
            sink_valid = await self.sink.validate_connection()
            
            # 讀取少量資料進行測試
            data = await self.source.read_data()
            sample_data = data.head(10) if not data.empty else data
            
            # 測試轉換
            for transformer in self.transformers:
                schema_errors = transformer.validate_schema(sample_data)
                sample_data = await transformer.transform(sample_data)
            
            # 測試驗證
            all_validation_errors = []
            for validator in self.validators:
                validation_errors = validator.validate(sample_data)
                all_validation_errors.extend(validation_errors)
            
            return {
                "success": True,
                "source_valid": source_valid,
                "sink_valid": sink_valid,
                "sample_records": len(sample_data),
                "total_records": len(data),
                "validation_errors": len(all_validation_errors),
                "transformed_columns": list(sample_data.columns)
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


# ===== 管線建構器 =====

class PipelineBuilder:
    """資料管線建構器"""
    
    def __init__(self):
        self.source = None
        self.sink = None
        self.transformers = []
        self.validators = []
        self.error_handler = None
    
    def set_source(self, source: DataSource) -> 'PipelineBuilder':
        """設定資料來源"""
        self.source = source
        return self
    
    def set_sink(self, sink: DataSink) -> 'PipelineBuilder':
        """設定資料輸出"""
        self.sink = sink
        return self
    
    def add_transformer(self, transformer: DataTransformer) -> 'PipelineBuilder':
        """新增轉換器"""
        self.transformers.append(transformer)
        return self
    
    def add_validator(self, validator: DataValidator) -> 'PipelineBuilder':
        """新增驗證器"""
        self.validators.append(validator)
        return self
    
    def set_error_handler(self, handler: Callable) -> 'PipelineBuilder':
        """設定錯誤處理器"""
        self.error_handler = handler
        return self
    
    def build(self) -> DataPipeline:
        """建構管線"""
        if not self.source:
            raise ValueError("Source is required")
        if not self.sink:
            raise ValueError("Sink is required")
        
        return DataPipeline(
            source=self.source,
            sink=self.sink,
            transformers=self.transformers,
            validators=self.validators,
            error_handler=self.error_handler
        )


# ===== 管線監控 =====

class PipelineMonitor:
    """管線監控器"""
    
    def __init__(self):
        self.execution_history = []
        self.logger = logging.getLogger(__name__)
    
    async def monitor_pipeline(self, pipeline: DataPipeline, pipeline_name: str = "default") -> ProcessingResult:
        """監控管線執行"""
        start_time = datetime.now()
        
        try:
            result = await pipeline.run()
            
            # 記錄執行歷史
            execution_record = {
                "pipeline_name": pipeline_name,
                "start_time": start_time,
                "end_time": datetime.now(),
                "success": result.success,
                "processed_records": result.processed_records,
                "errors": result.errors,
                "execution_time": result.execution_time,
                "metadata": result.metadata
            }
            
            self.execution_history.append(execution_record)
            
            # 記錄日誌
            if result.success:
                self.logger.info(
                    f"Pipeline '{pipeline_name}' completed successfully. "
                    f"Processed {result.processed_records} records in {result.execution_time:.2f}s"
                )
                if result.errors:
                    self.logger.warning(f"Pipeline had {len(result.errors)} validation warnings")
            else:
                self.logger.error(
                    f"Pipeline '{pipeline_name}' failed: {result.errors}"
                )
            
            return result
            
        except Exception as e:
            self.logger.error(f"Pipeline monitoring failed: {e}")
            raise
    
    def get_execution_stats(self) -> Dict[str, Any]:
        """獲取執行統計"""
        if not self.execution_history:
            return {"total_executions": 0}
        
        successful_runs = [r for r in self.execution_history if r["success"]]
        failed_runs = [r for r in self.execution_history if not r["success"]]
        
        return {
            "total_executions": len(self.execution_history),
            "successful_runs": len(successful_runs),
            "failed_runs": len(failed_runs),
            "success_rate": len(successful_runs) / len(self.execution_history) * 100,
            "average_execution_time": sum(r["execution_time"] for r in successful_runs) / len(successful_runs) if successful_runs else 0,
            "total_records_processed": sum(r["processed_records"] for r in successful_runs),
            "last_execution": self.execution_history[-1]["start_time"] if self.execution_history else None
        }


# ===== 批次處理器 =====

class BatchProcessor:
    """批次處理器"""
    
    def __init__(self, batch_size: int = 1000):
        self.batch_size = batch_size
        self.logger = logging.getLogger(__name__)
    
    async def process_in_batches(self, 
                               data: pd.DataFrame, 
                               processor: Callable[[pd.DataFrame], pd.DataFrame]) -> pd.DataFrame:
        """批次處理資料"""
        if len(data) <= self.batch_size:
            return await processor(data)
        
        processed_batches = []
        total_batches = (len(data) + self.batch_size - 1) // self.batch_size
        
        for i in range(0, len(data), self.batch_size):
            batch_num = i // self.batch_size + 1
            batch_data = data.iloc[i:i + self.batch_size]
            
            self.logger.info(f"Processing batch {batch_num}/{total_batches} ({len(batch_data)} records)")
            
            processed_batch = await processor(batch_data)
            processed_batches.append(processed_batch)
        
        result = pd.concat(processed_batches, ignore_index=True)
        self.logger.info(f"Completed batch processing: {len(result)} total records")
        
        return result 