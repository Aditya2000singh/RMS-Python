"""
app/schemas/order.py
─────────────────────
Pydantic v2 response schemas – these define the JSON shape returned by the API.
"""
from __future__ import annotations
from datetime import date
from decimal import Decimal
from typing import Optional, List

from pydantic import BaseModel, ConfigDict, field_serializer


# ── Shared config ────────────────────────────────────────────────────
class _Base(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ── Payment ──────────────────────────────────────────────────────────
class PaymentOut(_Base):
    payment_id:     int
    payment_date:   date
    amount_due:     Decimal
    tips:           Decimal
    discount:       Decimal
    total_paid:     Decimal
    payment_type:   str
    payment_status: str

    @field_serializer("amount_due", "tips", "discount", "total_paid")
    def fmt_decimal(self, v: Decimal) -> float:
        return float(round(v, 4))


# ── Order line item ──────────────────────────────────────────────────
class OrderLineOut(_Base):
    id:           int
    item_id:      int
    item_name:    str
    category:     str
    menu_name:    str
    size:         Optional[str]
    price:        Decimal
    qty:          int
    total:        Decimal
    order_status: str

    @field_serializer("price", "total")
    def fmt_decimal(self, v: Decimal) -> float:
        return float(round(v, 4))


# ── Order summary (used in list endpoint) ────────────────────────────
class OrderSummaryOut(BaseModel):
    order_id:        int
    order_date:      date
    order_status:    str
    line_count:      int
    order_total:     float
    payment_methods: Optional[str]
    total_paid:      float
    tips:            float
    discount:        float
    payment_status:  Optional[str]


# ── Order detail (used in detail endpoint) ───────────────────────────
class OrderDetailOut(BaseModel):
    order_id:      int
    order_date:    date
    order_status:  str
    order_total:   float
    total_paid:    float
    balance_due:   float
    tips:          float
    discount:      float
    items:         List[OrderLineOut]
    payments:      List[PaymentOut]


# ── Paginated list wrapper ───────────────────────────────────────────
class PaginatedOrders(BaseModel):
    status:       str = "success"
    page:         int
    per_page:     int
    total_orders: int
    total_pages:  int
    data:         List[OrderSummaryOut]


# ── Single order wrapper ─────────────────────────────────────────────
class OrderDetailResponse(BaseModel):
    status: str = "success"
    data:   OrderDetailOut
