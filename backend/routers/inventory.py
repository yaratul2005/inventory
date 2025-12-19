from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from ..database import get_session
from ..models import Inventory, Warehouse, Product, StockMovement, User
from ..schemas import (
    WarehouseCreate,
    WarehouseRead,
    InventoryCreate,
    InventoryRead,
)
from ..security import get_current_user, require_main_owner


router = APIRouter(prefix="/inventory", tags=["inventory"])


@router.post("/warehouses", response_model=WarehouseRead)
def create_warehouse(
    warehouse_in: WarehouseCreate,
    session: Session = Depends(get_session),
    _: User = Depends(require_main_owner),
):
    warehouse = Warehouse(
        name=warehouse_in.name,
        location=warehouse_in.location,
        timezone=warehouse_in.timezone,
        type=warehouse_in.type,
    )
    session.add(warehouse)
    session.commit()
    session.refresh(warehouse)
    return warehouse


@router.get("/warehouses", response_model=list[WarehouseRead])
def list_warehouses(
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    statement = select(Warehouse).where(Warehouse.is_active == True)  # noqa: E712
    return session.exec(statement).all()


@router.post("/adjust", response_model=InventoryRead)
def adjust_inventory(
    payload: InventoryCreate,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    product = session.get(Product, payload.product_id)
    warehouse = session.get(Warehouse, payload.warehouse_id)
    if not product or not product.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid product",
        )
    if not warehouse or not warehouse.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid warehouse",
        )

    statement = select(Inventory).where(
        Inventory.product_id == payload.product_id,
        Inventory.warehouse_id == payload.warehouse_id,
    )
    inv = session.exec(statement).first()
    if not inv:
        inv = Inventory(
            product_id=payload.product_id,
            warehouse_id=payload.warehouse_id,
            quantity_available=0,
            quantity_reserved=0,
        )
        session.add(inv)

    inv.quantity_available += payload.quantity
    inv.updated_at = datetime.utcnow()

    movement = StockMovement(
        product_id=payload.product_id,
        warehouse_id=payload.warehouse_id,
        delta=payload.quantity,
        reason=f"manual_adjustment_by_{user.email}",
    )
    session.add(movement)

    session.commit()
    session.refresh(inv)
    return inv


@router.get("", response_model=list[InventoryRead])
def list_inventory(
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    statement = select(Inventory)
    return session.exec(statement).all()


