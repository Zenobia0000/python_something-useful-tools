"""
第六章：FastAPI 應用程式案例
完整的 Web API 應用程式範例
"""
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from typing import List, Optional, Dict
from datetime import datetime, timedelta
import sqlite3
import hashlib
import jwt
from contextlib import contextmanager


# ===== 資料模型 =====

class UserCreate(BaseModel):
    """建立使用者請求模型"""
    name: str
    email: EmailStr
    password: str
    age: Optional[int] = None

class UserResponse(BaseModel):
    """使用者回應模型"""
    id: int
    name: str
    email: str
    age: Optional[int]
    created_at: datetime
    is_active: bool

class UserUpdate(BaseModel):
    """更新使用者請求模型"""
    name: Optional[str] = None
    age: Optional[int] = None

class LoginRequest(BaseModel):
    """登入請求模型"""
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    """令牌回應模型"""
    access_token: str
    token_type: str = "bearer"

class ProductCreate(BaseModel):
    """建立商品請求模型"""
    name: str
    description: Optional[str] = None
    price: float
    category: str
    stock: int = 0

class ProductResponse(BaseModel):
    """商品回應模型"""
    id: int
    name: str
    description: Optional[str]
    price: float
    category: str
    stock: int
    created_at: datetime

class OrderCreate(BaseModel):
    """建立訂單請求模型"""
    product_id: int
    quantity: int

class OrderResponse(BaseModel):
    """訂單回應模型"""
    id: int
    user_id: int
    product_id: int
    quantity: int
    unit_price: float
    total_price: float
    status: str
    created_at: datetime


# ===== 資料庫管理 =====

class Database:
    """資料庫管理類別"""
    
    def __init__(self, db_path: str = ":memory:"):
        self.db_path = db_path
        self.init_database()
    
    @contextmanager
    def get_connection(self):
        """獲取資料庫連接的上下文管理器"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()
    
    def init_database(self):
        """初始化資料庫表格"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # 使用者表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    age INTEGER,
                    is_active BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 商品表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    description TEXT,
                    price DECIMAL(10,2) NOT NULL,
                    category TEXT NOT NULL,
                    stock INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 訂單表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    product_id INTEGER NOT NULL,
                    quantity INTEGER NOT NULL,
                    unit_price DECIMAL(10,2) NOT NULL,
                    total_price DECIMAL(10,2) NOT NULL,
                    status TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id),
                    FOREIGN KEY (product_id) REFERENCES products (id)
                )
            ''')
            
            conn.commit()


# ===== 業務邏輯 =====

class UserService:
    """使用者服務"""
    
    def __init__(self, database: Database):
        self.db = database
    
    def hash_password(self, password: str) -> str:
        """雜湊密碼"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_password(self, password: str, password_hash: str) -> bool:
        """驗證密碼"""
        return self.hash_password(password) == password_hash
    
    def create_user(self, user_data: UserCreate) -> UserResponse:
        """建立使用者"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            # 檢查郵件是否已存在
            cursor.execute("SELECT id FROM users WHERE email = ?", (user_data.email,))
            if cursor.fetchone():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="電子郵件已被使用"
                )
            
            # 插入新使用者
            password_hash = self.hash_password(user_data.password)
            cursor.execute('''
                INSERT INTO users (name, email, password_hash, age)
                VALUES (?, ?, ?, ?)
            ''', (user_data.name, user_data.email, password_hash, user_data.age))
            
            user_id = cursor.lastrowid
            conn.commit()
            
            # 返回建立的使用者
            return self.get_user(user_id)
    
    def get_user(self, user_id: int) -> UserResponse:
        """獲取使用者"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, name, email, age, is_active, created_at
                FROM users WHERE id = ?
            ''', (user_id,))
            
            row = cursor.fetchone()
            if not row:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="使用者不存在"
                )
            
            return UserResponse(**dict(row))
    
    def get_user_by_email(self, email: str) -> Optional[Dict]:
        """根據郵件獲取使用者（包含密碼雜湊）"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM users WHERE email = ?
            ''', (email,))
            
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def update_user(self, user_id: int, user_data: UserUpdate) -> UserResponse:
        """更新使用者"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            # 建構更新語句
            update_fields = []
            params = []
            
            if user_data.name is not None:
                update_fields.append("name = ?")
                params.append(user_data.name)
            
            if user_data.age is not None:
                update_fields.append("age = ?")
                params.append(user_data.age)
            
            if not update_fields:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="沒有提供更新欄位"
                )
            
            params.append(user_id)
            query = f"UPDATE users SET {', '.join(update_fields)} WHERE id = ?"
            
            cursor.execute(query, params)
            
            if cursor.rowcount == 0:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="使用者不存在"
                )
            
            conn.commit()
            return self.get_user(user_id)
    
    def delete_user(self, user_id: int) -> bool:
        """刪除使用者"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
            
            if cursor.rowcount == 0:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="使用者不存在"
                )
            
            conn.commit()
            return True
    
    def list_users(self, skip: int = 0, limit: int = 100) -> List[UserResponse]:
        """列出使用者"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, name, email, age, is_active, created_at
                FROM users
                ORDER BY created_at DESC
                LIMIT ? OFFSET ?
            ''', (limit, skip))
            
            rows = cursor.fetchall()
            return [UserResponse(**dict(row)) for row in rows]


class ProductService:
    """商品服務"""
    
    def __init__(self, database: Database):
        self.db = database
    
    def create_product(self, product_data: ProductCreate) -> ProductResponse:
        """建立商品"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO products (name, description, price, category, stock)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                product_data.name,
                product_data.description,
                product_data.price,
                product_data.category,
                product_data.stock
            ))
            
            product_id = cursor.lastrowid
            conn.commit()
            
            return self.get_product(product_id)
    
    def get_product(self, product_id: int) -> ProductResponse:
        """獲取商品"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
            
            row = cursor.fetchone()
            if not row:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="商品不存在"
                )
            
            return ProductResponse(**dict(row))
    
    def list_products(self, category: Optional[str] = None, skip: int = 0, limit: int = 100) -> List[ProductResponse]:
        """列出商品"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            if category:
                cursor.execute('''
                    SELECT * FROM products 
                    WHERE category = ?
                    ORDER BY created_at DESC
                    LIMIT ? OFFSET ?
                ''', (category, limit, skip))
            else:
                cursor.execute('''
                    SELECT * FROM products 
                    ORDER BY created_at DESC
                    LIMIT ? OFFSET ?
                ''', (limit, skip))
            
            rows = cursor.fetchall()
            return [ProductResponse(**dict(row)) for row in rows]
    
    def update_stock(self, product_id: int, quantity_change: int) -> ProductResponse:
        """更新庫存"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE products 
                SET stock = stock + ?
                WHERE id = ? AND stock + ? >= 0
            ''', (quantity_change, product_id, quantity_change))
            
            if cursor.rowcount == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="庫存不足或商品不存在"
                )
            
            conn.commit()
            return self.get_product(product_id)


class OrderService:
    """訂單服務"""
    
    def __init__(self, database: Database, product_service: ProductService):
        self.db = database
        self.product_service = product_service
    
    def create_order(self, user_id: int, order_data: OrderCreate) -> OrderResponse:
        """建立訂單"""
        # 獲取商品資訊
        product = self.product_service.get_product(order_data.product_id)
        
        # 檢查庫存
        if product.stock < order_data.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="庫存不足"
            )
        
        # 計算總價
        unit_price = product.price
        total_price = unit_price * order_data.quantity
        
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            
            # 插入訂單
            cursor.execute('''
                INSERT INTO orders (user_id, product_id, quantity, unit_price, total_price)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, order_data.product_id, order_data.quantity, unit_price, total_price))
            
            order_id = cursor.lastrowid
            conn.commit()
            
            # 更新庫存
            self.product_service.update_stock(order_data.product_id, -order_data.quantity)
            
            return self.get_order(order_id)
    
    def get_order(self, order_id: int) -> OrderResponse:
        """獲取訂單"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
            
            row = cursor.fetchone()
            if not row:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="訂單不存在"
                )
            
            return OrderResponse(**dict(row))
    
    def get_user_orders(self, user_id: int) -> List[OrderResponse]:
        """獲取使用者的所有訂單"""
        with self.db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM orders 
                WHERE user_id = ?
                ORDER BY created_at DESC
            ''', (user_id,))
            
            rows = cursor.fetchall()
            return [OrderResponse(**dict(row)) for row in rows]


# ===== 認證 =====

class AuthService:
    """認證服務"""
    
    SECRET_KEY = "your-secret-key-here"
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 30
    
    def __init__(self, user_service: UserService):
        self.user_service = user_service
    
    def authenticate_user(self, email: str, password: str) -> Optional[Dict]:
        """驗證使用者"""
        user = self.user_service.get_user_by_email(email)
        if not user:
            return None
        
        if not self.user_service.verify_password(password, user["password_hash"]):
            return None
        
        return user
    
    def create_access_token(self, data: Dict) -> str:
        """建立存取令牌"""
        to_encode = data.copy()
        expire = datetime.utcnow() + timedelta(minutes=self.ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode.update({"exp": expire})
        
        encoded_jwt = jwt.encode(to_encode, self.SECRET_KEY, algorithm=self.ALGORITHM)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[Dict]:
        """驗證令牌"""
        try:
            payload = jwt.decode(token, self.SECRET_KEY, algorithms=[self.ALGORITHM])
            email: str = payload.get("sub")
            if email is None:
                return None
            return {"email": email}
        except jwt.PyJWTError:
            return None


# ===== FastAPI 應用程式 =====

# 初始化依賴
database = Database()
user_service = UserService(database)
product_service = ProductService(database)
order_service = OrderService(database, product_service)
auth_service = AuthService(user_service)

# 建立 FastAPI 應用程式
app = FastAPI(
    title="電商 API",
    description="使用 FastAPI 建立的電商 API 範例",
    version="1.0.0"
)

# 安全性設定
security = HTTPBearer()

# 依賴注入
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict:
    """獲取當前使用者"""
    token_data = auth_service.verify_token(credentials.credentials)
    if token_data is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="無效的認證令牌",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = user_service.get_user_by_email(token_data["email"])
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="使用者不存在"
        )
    
    return user


# ===== API 路由 =====

@app.get("/")
async def root():
    """根路徑"""
    return {"message": "歡迎使用電商 API"}

@app.get("/health")
async def health_check():
    """健康檢查"""
    return {"status": "healthy", "timestamp": datetime.utcnow()}

# 認證相關
@app.post("/auth/register", response_model=UserResponse)
async def register(user_data: UserCreate):
    """註冊新使用者"""
    return user_service.create_user(user_data)

@app.post("/auth/login", response_model=TokenResponse)
async def login(login_data: LoginRequest):
    """使用者登入"""
    user = auth_service.authenticate_user(login_data.email, login_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="電子郵件或密碼錯誤"
        )
    
    access_token = auth_service.create_access_token(
        data={"sub": user["email"]}
    )
    
    return TokenResponse(access_token=access_token)

# 使用者相關
@app.get("/users/me", response_model=UserResponse)
async def get_current_user_profile(current_user: Dict = Depends(get_current_user)):
    """獲取當前使用者資料"""
    return user_service.get_user(current_user["id"])

@app.put("/users/me", response_model=UserResponse)
async def update_current_user(
    user_data: UserUpdate,
    current_user: Dict = Depends(get_current_user)
):
    """更新當前使用者資料"""
    return user_service.update_user(current_user["id"], user_data)

@app.get("/users", response_model=List[UserResponse])
async def list_users(skip: int = 0, limit: int = 100):
    """列出所有使用者"""
    return user_service.list_users(skip, limit)

@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int):
    """獲取特定使用者"""
    return user_service.get_user(user_id)

# 商品相關
@app.post("/products", response_model=ProductResponse)
async def create_product(
    product_data: ProductCreate,
    current_user: Dict = Depends(get_current_user)
):
    """建立新商品"""
    return product_service.create_product(product_data)

@app.get("/products", response_model=List[ProductResponse])
async def list_products(
    category: Optional[str] = None,
    skip: int = 0,
    limit: int = 100
):
    """列出商品"""
    return product_service.list_products(category, skip, limit)

@app.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(product_id: int):
    """獲取特定商品"""
    return product_service.get_product(product_id)

# 訂單相關
@app.post("/orders", response_model=OrderResponse)
async def create_order(
    order_data: OrderCreate,
    current_user: Dict = Depends(get_current_user)
):
    """建立新訂單"""
    return order_service.create_order(current_user["id"], order_data)

@app.get("/orders/me", response_model=List[OrderResponse])
async def get_my_orders(current_user: Dict = Depends(get_current_user)):
    """獲取當前使用者的訂單"""
    return order_service.get_user_orders(current_user["id"])

@app.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: int,
    current_user: Dict = Depends(get_current_user)
):
    """獲取特定訂單"""
    order = order_service.get_order(order_id)
    
    # 確保使用者只能查看自己的訂單
    if order.user_id != current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="無權查看此訂單"
        )
    
    return order


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 