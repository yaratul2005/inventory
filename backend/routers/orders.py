from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from ..database import get_session
from ..models import Order, OrderItem, Inventory, Reseller, Product, User
from ..schemas import OrderCreate, OrderRead, OrderItemRead
from ..security import get_current_user


router = APIRouter(prefix="/orders", tags=["orders"])


def _build_order_read(order: Order, items: list[OrderItem]) -> OrderRead:
    return OrderRead(
        id=order.id,
        reseller_id=order.reseller_id,
        status=order.status,
        total=order.total,
        channel=order.channel,
        created_at=order.created_at,
        items=[
            OrderItemRead(
                id=i.id,
                product_id=i.product_id,
                quantity=i.quantity,
                unit_price=i.unit_price,
            )
            for i in items
        ],
    )


@router.post("", response_model=OrderRead)
def create_order(
    order_in: OrderCreate,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    reseller = session.get(Reseller, order_in.reseller_id)
    if not reseller or not reseller.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid reseller",
        )

    total = 0.0
    inventory_updates: list[Inventory] = []
    items: list[OrderItem] = []

    # Basic atomicity via single transaction (session)
    for item in order_in.items:
        product = session.get(Product, item.product_id)
        if not product or not product.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid product {item.product_id}",
            )

        stmt = select(Inventory).where(Inventory.product_id == item.product_id)
        inv = session.exec(stmt).first()
        if not inv or inv.quantity_available < item.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient stock for product {item.product_id}",
            )

        inv.quantity_available -= item.quantity
        inv.quantity_reserved += item.quantity
        inv.updated_at = datetime.utcnow()
        inventory_updates.append(inv)

        line_total = item.quantity * item.unit_price
        total += line_total

    order = Order(
        reseller_id=order_in.reseller_id,
        status="pending",
        total=total,
        channel="api",
    )
    session.add(order)
    session.flush()  # get order.id

    for item in order_in.items:
        order_item = OrderItem(
            order_id=order.id,
            product_id=item.product_id,
            quantity=item.quantity,
            unit_price=item.unit_price,
        )
        session.add(order_item)
        items.append(order_item)

    session.commit()
    for inv in inventory_updates:
        session.refresh(inv)
    session.refresh(order)
    for item in items:
        session.refresh(item)

    return _build_order_read(order, items)


@router.get("", response_model=list[OrderRead])
def list_orders(
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    stmt = select(Order)
    if user.role == "reseller" and user.tenant_id:
        stmt = stmt.where(Order.reseller_id == user.tenant_id)
    orders = session.exec(stmt).all()

    result: list[OrderRead] = []
    for order in orders:
        items_stmt = select(OrderItem).where(OrderItem.order_id == order.id)
        items = session.exec(items_stmt).all()
        result.append(_build_order_read(order, items))
    return result


