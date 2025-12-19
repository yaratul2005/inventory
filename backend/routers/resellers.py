from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from ..database import get_session
from ..models import Reseller
from ..schemas import ResellerCreate, ResellerRead
from ..security import require_main_owner
from ..security import get_current_user
from ..models import User


router = APIRouter(prefix="/resellers", tags=["resellers"])


@router.post("", response_model=ResellerRead)
def create_reseller(
    reseller_in: ResellerCreate,
    session: Session = Depends(get_session),
    _: User = Depends(require_main_owner),
):
    reseller = Reseller(
        name=reseller_in.name,
        country=reseller_in.country,
        currency=reseller_in.currency,
        timezone=reseller_in.timezone,
    )
    session.add(reseller)
    session.commit()
    session.refresh(reseller)
    return reseller


@router.get("", response_model=list[ResellerRead])
def list_resellers(
    session: Session = Depends(get_session),
    _: User = Depends(require_main_owner),
):
    statement = select(Reseller).where(Reseller.is_active == True)  # noqa: E712
    return session.exec(statement).all()


@router.get("/{reseller_id}", response_model=ResellerRead)
def get_reseller(
    reseller_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
):
    reseller = session.get(Reseller, reseller_id)
    if not reseller or not reseller.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reseller not found",
        )
    return reseller


