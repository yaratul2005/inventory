from datetime import datetime
from typing import Optional

from sqlmodel import SQLModel, Field


class TenantBase(SQLModel):
    tenant_id: Optional[int] = Field(default=None, index=True)


class User(TenantBase, SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True)
    full_name: str
    hashed_password: str
    role: str = Field(description="main_owner or reseller")
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Reseller(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    country: Optional[str] = None
    currency: Optional[str] = None
    timezone: Optional[str] = None
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Product(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    sku: str = Field(index=True, unique=True)
    name: str
    description: Optional[str] = None
    brand: Optional[str] = None
    category: Optional[str] = None
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Warehouse(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    location: Optional[str] = None
    timezone: Optional[str] = None
    type: str = Field(default="central", description="central/hub/retailer")
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Inventory(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    product_id: int = Field(index=True, foreign_key="product.id")
    warehouse_id: int = Field(index=True, foreign_key="warehouse.id")
    quantity_available: int = Field(default=0)
    quantity_reserved: int = Field(default=0)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class StockMovement(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    product_id: int = Field(index=True, foreign_key="product.id")
    warehouse_id: int = Field(index=True, foreign_key="warehouse.id")
    delta: int
    reason: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Order(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    reseller_id: int = Field(index=True, foreign_key="reseller.id")
    status: str = Field(default="pending")
    total: float = Field(default=0)
    channel: str = Field(default="api")
    created_at: datetime = Field(default_factory=datetime.utcnow)


class OrderItem(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    order_id: int = Field(index=True, foreign_key="order.id")
    product_id: int = Field(index=True, foreign_key="product.id")
    quantity: int
    unit_price: float
    created_at: datetime = Field(default_factory=datetime.utcnow)



