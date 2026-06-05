# Restaurant API – Python / FastAPI
## Fullstack Developer Assessment

---

## Folder Structure

```
restaurant_api/
├── main.py                          ← FastAPI app entry point
├── requirements.txt
├── .env                             ← DB credentials & API key
├── Restaurant_API.postman_collection.json
├── sql/
│   └── schema.sql                   ← Full DB schema + all seed data
└── app/
    ├── core/
    │   ├── config.py                ← Settings (pydantic-settings)
    │   ├── database.py              ← SQLAlchemy engine + session
    │   └── security.py             ← X-API-Key auth dependency
    ├── models/
    │   └── orm.py                   ← SQLAlchemy ORM models
    ├── schemas/
    │   └── order.py                 ← Pydantic v2 response schemas
    └── routes/
        ├── orders.py                ← Task 2 endpoints
        └── menu.py                  ← Bonus menu endpoint
```

---

## Setup & Run

### 1. Import Database
```bash
mysql -u root -p < sql/schema.sql
```

### 2. Create virtual environment
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure .env
```
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=restaurant_db
API_KEY=change-me-secret
```

### 5. Run the server
```bash
uvicorn main:app --reload
```

Server starts at: **http://127.0.0.1:8000**
Interactive docs: **http://127.0.0.1:8000/docs**

---

## API Endpoints

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/api/orders` | Paginated order list with payment summary |
| GET | `/api/orders?page=1&per_page=20` | Pagination |
| GET | `/api/orders?order_status=Completed` | Filter by status |
| GET | `/api/orders?date_from=2025-10-01&date_to=2025-10-03` | Filter by date |
| GET | `/api/orders/{id}` | Full order detail (items + payments) |
| GET | `/api/menu` | Full menu tree |
| GET | `/health` | Health check |

All endpoints require: **`X-API-Key: change-me-secret`** header.

---

## Postman Setup

1. Open Postman → Import → select `Restaurant_API.postman_collection.json`
2. Click the collection → Variables tab
3. Set `base_url` = `http://127.0.0.1:8000`
4. Set `api_key` = `change-me-secret`
5. Run any request

---

## Task 1 – Data Findings

### Schema Relationships
```
menus (1) → (many) categories → (many) menu_items → (many) item_prices
orders: each row = 1 line item, grouped by order_id
payments: each row = 1 payment transaction, grouped by order_id
```

### Key Findings

1. **Split Payments are the norm**
   Orders 11, 14, 16, 18, 19, 20 all have 2 rows in payments (Cash + Card).
   You must `SUM(total_paid)` — never take a single payment row as the full amount.

2. **Prices in orders ≠ prices in menu**
   E.g. Item5 menu price = £1.00 but appears as £2.75 in Order 11.
   This is correct — order rows store the *price at time of purchase*,
   not a live reference to the menu. Menu prices can change; order prices are frozen.

3. **Floating-point price inconsistency within same order**
   Order 14 has Item1/Large appearing twice: `2.75655` and `2.7556`.
   Same item, same order, different prices — likely a POS bug or modifier applied to one.
   Production fix: enforce a price snapshot from `item_prices` at order creation time.

4. **Refunded payment**
   Order 15 / Payment 107: `payment_status = Refunded`.
   Revenue reports must exclude or negate refunded payments.

5. **Tips and Discounts**
   Only Orders 12, 13, 18 have non-zero tips/discounts.
   `amount_due` on the payment row reflects the order total *before* discount,
   and `total_paid` reflects what was actually collected.

6. **Orders 19 & 20 missing from seed payments**
   These orders have no payment rows in the current dataset.
   `LEFT JOIN` is essential — an `INNER JOIN` would silently drop unpaid orders.

7. **Rounding: sum unrounded, round at the end**
   Order 14 `SUM(order.total)` ≈ 42.8193, which matches `amount_due` on the payment.
   The correct approach is to sum raw values and round the final total — not round each line.

---

## Security Notes

- **API Key auth** via `X-API-Key` header (easily swapped for JWT/OAuth2)
- **Parameterised queries** throughout — no string interpolation in SQL
- **Pydantic validation** on all inputs (query params validated with type + bounds)
- **CORS** restricted to `["*"]` in dev only; locked down for production
- **Global exception handler** — never leaks stack traces to the client

## Performance Notes

- DB indexes on `orders.order_id`, `orders.order_date`, `payments.order_id`
- SQLAlchemy connection pool: `pool_size=10`, `max_overflow=20`
- `pool_pre_ping=True` — auto-reconnects on stale connections
- Pagination on all list endpoints (max 100 per page)
- Single aggregated SQL query for list view (no N+1)
