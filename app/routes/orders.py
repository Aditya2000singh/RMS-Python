"""
app/routes/orders.py
─────────────────────
Task 2 – All order endpoints.

Endpoints:
  GET /api/orders            → paginated order list with payment summary
  GET /api/orders/{order_id} → full detail: line items + payments
"""
import math
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_api_key
from app.schemas.order import (
    PaginatedOrders,
    OrderDetailResponse,
    OrderSummaryOut,
    OrderDetailOut,
    OrderLineOut,
    PaymentOut,
)

router = APIRouter(prefix="/api/orders", tags=["Orders"])


# ── Helper: build OrderLineOut rows ──────────────────────────────────
def _build_line(row) -> OrderLineOut:
    return OrderLineOut(
        id=row.id,
        item_id=row.item_id,
        item_name=row.item_name,
        category=row.category,
        menu_name=row.menu_name,
        size=row.size,
        price=row.price,
        qty=row.qty,
        total=row.total,
        order_status=row.order_status,
    )


# ── GET /api/orders ───────────────────────────────────────────────────
@router.get(
    "",
    response_model=PaginatedOrders,
    summary="List all orders",
    description=(
        "Returns a paginated list of all business orders with aggregated "
        "payment information. Supports filtering by date and status."
    ),
)
def list_orders(
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    per_page: int = Query(20, ge=1, le=100, description="Results per page"),
    order_status: Optional[str] = Query(None, description="Filter by order status, e.g. Completed"),
    date_from: Optional[str] = Query(None, description="Filter from date YYYY-MM-DD"),
    date_to: Optional[str] = Query(None, description="Filter to date YYYY-MM-DD"),
    db: Session = Depends(get_db),
    _: str = Depends(require_api_key),
):
    offset = (page - 1) * per_page

    # Dynamic WHERE clauses (parameterised – safe from SQL injection)
    filters = []
    params: dict = {}

    if order_status:
        filters.append("o.order_status = :order_status")
        params["order_status"] = order_status
    if date_from:
        filters.append("o.order_date >= :date_from")
        params["date_from"] = date_from
    if date_to:
        filters.append("o.order_date <= :date_to")
        params["date_to"] = date_to

    where = ("WHERE " + " AND ".join(filters)) if filters else ""

    # Count distinct orders for pagination
    count_sql = text(f"""
        SELECT COUNT(DISTINCT o.order_id) AS cnt
        FROM orders o
        {where}
    """)
    total = db.execute(count_sql, params).scalar() or 0

    # Main query – aggregate per order_id
    list_sql = text(f"""
        SELECT
            o.order_id,
            o.order_date,
            o.order_status,
            COUNT(o.id)                                          AS line_count,
            ROUND(SUM(o.total), 4)                               AS order_total,
            GROUP_CONCAT(
                DISTINCT p.payment_type
                ORDER BY p.payment_type
                SEPARATOR ' + '
            )                                                    AS payment_methods,
            ROUND(COALESCE(SUM(p.total_paid), 0), 2)            AS total_paid,
            ROUND(COALESCE(SUM(p.tips), 0), 2)                  AS tips,
            ROUND(COALESCE(SUM(p.discount), 0), 2)              AS discount,
            MAX(p.payment_status)                                AS payment_status
        FROM orders o
        LEFT JOIN payments p ON p.order_id = o.order_id
        {where}
        GROUP BY o.order_id, o.order_date, o.order_status
        ORDER BY o.order_date DESC, o.order_id DESC
        LIMIT :limit OFFSET :offset
    """)
    params.update({"limit": per_page, "offset": offset})
    rows = db.execute(list_sql, params).mappings().all()

    data = [OrderSummaryOut(**dict(r)) for r in rows]

    return PaginatedOrders(
        page=page,
        per_page=per_page,
        total_orders=total,
        total_pages=math.ceil(total / per_page),
        data=data,
    )


# ── GET /api/orders/{order_id} ────────────────────────────────────────
@router.get(
    "/{order_id}",
    response_model=OrderDetailResponse,
    summary="Get full order detail",
    description="Returns all line items (with menu metadata) and all payment records for one order.",
)
def get_order_detail(
    order_id: int,
    db: Session = Depends(get_db),
    _: str = Depends(require_api_key),
):
    if order_id <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="order_id must be positive.")

    # Line items
    items_sql = text("""
        SELECT
            o.id,
            o.item_id,
            mi.name          AS item_name,
            c.name           AS category,
            m.name           AS menu_name,
            o.size,
            o.price,
            o.qty,
            o.total,
            o.order_status
        FROM orders o
        INNER JOIN menu_items mi ON mi.id = o.item_id
        INNER JOIN categories  c  ON c.id  = mi.category_id
        INNER JOIN menus       m  ON m.id  = mi.menu_id
        WHERE o.order_id = :order_id
        ORDER BY o.id
    """)
    item_rows = db.execute(items_sql, {"order_id": order_id}).mappings().all()

    if not item_rows:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Order {order_id} not found.")

    # Payments
    pay_sql = text("""
        SELECT
            payment_id,
            payment_date,
            amount_due,
            tips,
            discount,
            total_paid,
            payment_type,
            payment_status
        FROM payments
        WHERE order_id = :order_id
        ORDER BY payment_id
    """)
    pay_rows = db.execute(pay_sql, {"order_id": order_id}).mappings().all()

    # Build response objects
    items    = [_build_line(r) for r in item_rows]
    payments = [PaymentOut(**dict(r)) for r in pay_rows]

    order_total = round(sum(float(i.total) for i in items), 4)
    total_paid  = round(sum(float(p.total_paid) for p in payments), 4)
    tips        = round(sum(float(p.tips) for p in payments), 4)
    discount    = round(sum(float(p.discount) for p in payments), 4)

    detail = OrderDetailOut(
        order_id=order_id,
        order_date=item_rows[0]["order_date"] if hasattr(item_rows[0], "__getitem__") else item_rows[0].order_date,
        order_status=item_rows[0]["order_status"],
        order_total=order_total,
        total_paid=total_paid,
        balance_due=round(order_total - total_paid, 4),
        tips=tips,
        discount=discount,
        items=items,
        payments=payments,
    )

    return OrderDetailResponse(data=detail)
