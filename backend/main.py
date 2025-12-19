from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .database import init_db
from .dependencies import TenantContext, get_tenant
from .routers import auth, resellers, products, inventory, orders


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database schema on startup (for local/dev).
    init_db()
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
)

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(resellers.router)
app.include_router(products.router)
app.include_router(inventory.router)
app.include_router(orders.router)


@app.get("/health", tags=["system"])
def health() -> dict:
    return {"status": "ok", "env": settings.app_env}


@app.get("/whoami", tags=["system"])
def whoami(tenant: TenantContext = Depends(get_tenant)) -> dict:
    """
    Simple endpoint to verify tenant resolution via X-Tenant-ID header.
    """
    return {
        "tenant_id": tenant.tenant_id,
        "reseller_name": tenant.reseller.name if tenant.reseller else None,
    }


