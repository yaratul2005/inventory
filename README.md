## Inventory & Reseller Platform – Local Stack

This is a **deployment-ready but laptop-friendly stack** for the multi-tenant, API-first inventory and reseller platform.  
It runs everything in **Docker** on a single machine.

### 1. What’s Included

- **Backend**: Python **FastAPI** service (API-first, async), with:
  - Auth & JWT (`/auth/token`, `/auth/users`)
  - Resellers (`/resellers`)
  - Products (`/products`)
  - Inventory & warehouses (`/inventory/*`)
  - Orders with basic stock reservation (`/orders`)
- **Database**: **PostgreSQL** for all core data.
- **Cache / short-lived data**: **Redis**.
- **Message broker + async**: **RabbitMQ** + **Celery** worker.
- **Orchestration (local)**: **docker-compose**.

You can build on this to add more services (frontend app, analytics, Keycloak, etc.).

### 2. Prerequisites

- **Docker Desktop** (Windows/macOS) or Docker Engine (Linux).
- **Docker Compose** (comes with recent Docker Desktop).

Optional (for direct backend work without Docker):

- Python **3.12+**
- `pip` or `pipx`

### 3. Quick Start (Recommended: Docker)

From the project root (`d:\INV` or cloned folder):

```bash
docker compose up --build
```

This will:

- Start **Postgres**, **Redis**, **RabbitMQ**.
- Build and start the **backend** API service.
- Start a **Celery worker**.

Once it’s up:

- **Backend API** base URL: `http://localhost:8000`
- Health check: `http://localhost:8000/health`
- Interactive docs (OpenAPI): `http://localhost:8000/docs`
- **Frontend dashboard**: `http://localhost:5173`

To stop:

```bash
docker compose down
```

### 4. Backend Development (Optional – Run Without Docker)

Create and activate a virtual environment, then:

```bash
pip install -r requirements.txt
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

You’ll need a running Postgres, Redis, and RabbitMQ instance; by default the backend expects the same connection settings as in `docker-compose.yml` (see environment variables there).

### 5. API Overview

All endpoints are available from `http://localhost:8000`.  
Interactive docs (with "Try it out"): `http://localhost:8000/docs`

Main groups:

- `GET /health` – basic health.
- `GET /whoami` – simple tenant helper via `X-Tenant-ID` header.
- `POST /auth/token` – login with email/password → JWT access token.
- `POST /auth/users` – create users (protected; for `main_owner` only).
- `POST /resellers`, `GET /resellers`, `GET /resellers/{id}` – reseller management.
- `POST /products`, `GET /products`, `GET /products/{id}` – product catalog.
- `POST /inventory/warehouses`, `GET /inventory/warehouses` – warehouses.
- `POST /inventory/adjust`, `GET /inventory` – stock adjustments & listing.
- `POST /orders`, `GET /orders` – create and list orders.

### 6. Bootstrapping a Main Owner User (One-Time)

To secure the platform, you need at least one **main owner** user.

For local/dev, you can create a default admin from the backend container shell:

```bash
docker exec -it inv_backend python -c "from sqlmodel import Session; from backend.database import engine; from backend.models import User; from backend.security import get_password_hash; s = Session(engine); u = User(email='admin', full_name='Admin', hashed_password=get_password_hash('admin123'), role='main_owner', tenant_id=None); s.add(u); s.commit()"
```

This will create:

- **Email (username)**: `admin`
- **Password**: `admin123`

Then you can log in via `POST /auth/token` or the frontend using these credentials.

### 7. Typical Flow: Reseller, Product, Inventory, Order

1. **Login as main owner**:
   - Call `POST /auth/token` with your main owner email/password.
   - Copy `access_token` from the response.
   - In Swagger UI, click **Authorize** and enter `Bearer <access_token>`.
2. **Create a reseller**:

   - `POST /resellers` with a JSON body like:

     ```json
     {
       "name": "Demo Reseller",
       "country": "BD",
       "currency": "BDT",
       "timezone": "Asia/Dhaka"
     }
     ```

   - Note the returned `id` (this is `reseller_id` / tenant).

3. **Create a reseller user (role=reseller)**:
   - `POST /auth/users` with `role: "reseller"` and `tenant_id` = the reseller `id` from above.

4. **Create products (main owner)**:

   - `POST /products`:

     ```json
     {
       "sku": "SKU-001",
       "name": "Sample Product",
       "description": "Test item"
     }
     ```

5. **Create a warehouse and add inventory**:
   - `POST /inventory/warehouses` to create a warehouse.
   - `POST /inventory/adjust` to add stock:

     ```json
     {
       "product_id": 1,
       "warehouse_id": 1,
       "quantity": 100
     }
     ```

6. **Place an order (stock reservation)**:
   - Login as reseller (or keep main owner, depending on your flow) using `POST /auth/token`.
   - `POST /orders`:

     ```json
     {
       "reseller_id": 1,
       "items": [
         {
           "product_id": 1,
           "quantity": 2,
           "unit_price": 10.0
         }
       ]
     }
     ```

   - The API will:
     - Check inventory.
     - Reserve stock (decrease `quantity_available`, increase `quantity_reserved`).
     - Create `Order` + `OrderItem` rows with computed `total`.

7. **List orders and inventory**:
   - `GET /orders` to see orders (reseller sees its own, main owner sees all).
   - `GET /inventory` to see updated stock levels.

### 8. Background Jobs (Celery)

- The **Celery worker** is started as the `worker` service in `docker-compose.yml`.
- Test it by opening a Python shell inside the `backend` container:

  ```bash
  docker exec -it inv_backend bash
  python -c "from backend.celery_app import ping; print(ping.delay().id)"
  ```

This gives you a foundation to add more async tasks (imports, webhooks, analytics).

### 9. Production Notes

For a real deployment, you should:

- Change `JWT_SECRET_KEY` in your `.env` file to a secure random value.
- Use a proper OAuth2/OIDC provider (Keycloak/Auth0/Okta) if you need SSO and advanced auth.
- Move from automatic `create_all` migrations to **Alembic** migrations.
- Put services behind a reverse proxy (NGINX/Traefik) with HTTPS certificates.

