from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from ..database import get_session
from ..models import Product, User
from ..schemas import ProductCreate, ProductRead
from ..security import get_current_user, require_main_owner


router = APIRouter(prefix="/products", tags=["products"])


@router.post("", response_model=ProductRead)
def create_product(
    product_in: ProductCreate,
    session: Session = Depends(get_session),
    _: User = Depends(require_main_owner),
):
    statement = select(Product).where(Product.sku == product_in.sku)
    existing = session.exec(statement).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="SKU already exists",
        )

    product = Product(
        sku=product_in.sku,
        name=product_in.name,
        description=product_in.description,
        brand=product_in.brand,
        category=product_in.category,
    )
    session.add(product)
    session.commit()
    session.refresh(product)
    return product


@router.get("", response_model=list[ProductRead])
def list_products(
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    statement = select(Product).where(Product.is_active == True)  # noqa: E712
    return session.exec(statement).all()


@router.get("/{product_id}", response_model=ProductRead)
def get_product(
    product_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    product = session.get(Product, product_id)
    if not product or not product.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )
    return product


