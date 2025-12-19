from fastapi import Header, HTTPException, status, Depends
from sqlmodel import Session

from .database import get_session
from .models import Reseller


class TenantContext:
    def __init__(self, tenant_id: int | None, reseller: Reseller | None = None):
        self.tenant_id = tenant_id
        self.reseller = reseller


def get_tenant(
    x_tenant_id: int | None = Header(default=None, alias="X-Tenant-ID"),
    session: Session = Depends(get_session),
) -> TenantContext:
    """
    Simple tenant resolution using X-Tenant-ID header.
    For Main Owner/global actions, this may be optional.
    """
    if x_tenant_id is None:
        # In a real system you might allow unauthenticated / public endpoints,
        # or derive tenant from authenticated user / domain.
        return TenantContext(tenant_id=None)

    reseller = session.get(Reseller, x_tenant_id)
    if not reseller or not reseller.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or inactive tenant",
        )

    return TenantContext(tenant_id=x_tenant_id, reseller=reseller)


