from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str
    role: str
    tenant_id: Optional[int] = None
    exp: int


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str
    password: str
    role: str = "reseller"
    tenant_id: Optional[int] = None


class UserRead(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: str
    tenant_id: Optional[int] = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ResellerCreate(BaseModel):
    name: str
    country: Optional[str] = None
    currency: Optional[str] = None
    timezone: Optional[str] = None


class ResellerRead(BaseModel):
    id: int
    name: str
    country: Optional[str] = None
    currency: Optional[str] = None
    timezone: Optional[str] = None
    is_active: bool

    class Config:
        from_attributes = True


class ProductCreate(BaseModel):
    sku: str
    name: str
    description: Optional[str] = None
    brand: Optional[str] = None
    category: Optional[str] = None


class ProductRead(BaseModel):
    id: int
    sku: str
    name: str
    description: Optional[str] = None
    brand: Optional[str] = None
    category: Optional[str] = None
    is_active: bool

    class Config:
        from_attributes = True


class WarehouseCreate(BaseModel):
    name: str
    location: Optional[str] = None
    timezone: Optional[str] = None
    type: str = "central"


class WarehouseRead(BaseModel):
    id: int
    name: str
    location: Optional[str] = None
    timezone: Optional[str] = None
    type: str
    is_active: bool

    class Config:
        from_attributes = True


class InventoryCreate(BaseModel):
    product_id: int
    warehouse_id: int
    quantity: int


class InventoryRead(BaseModel):
    id: int
    product_id: int
    warehouse_id: int
    quantity_available: int
    quantity_reserved: int

    class Config:
        from_attributes = True


class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int
    unit_price: float


class OrderCreate(BaseModel):
    reseller_id: int
    items: List[OrderItemCreate]


class OrderItemRead(BaseModel):
    id: int
    product_id: int
    quantity: int
    unit_price: float

    class Config:
        from_attributes = True


class OrderRead(BaseModel):
    id: int
    reseller_id: int
    status: str
    total: float
    channel: str
    created_at: datetime
    items: List[OrderItemRead]

    class Config:
        from_attributes = True


