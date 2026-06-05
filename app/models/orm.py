"""
app/models/orm.py
──────────────────
SQLAlchemy ORM models matching the restaurant DB schema.
"""
from decimal import Decimal
from sqlalchemy import (
    Column, Integer, SmallInteger, String,
    Numeric, Date, DateTime, Boolean,
    ForeignKey, func,
)
from sqlalchemy.orm import relationship

from app.core.database import Base


class Menu(Base):
    __tablename__ = "menus"

    id   = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False)

    categories = relationship("Category", back_populates="menu")


class Category(Base):
    __tablename__ = "categories"

    id      = Column(Integer, primary_key=True)
    name    = Column(String(50), nullable=False)
    menu_id = Column(Integer, ForeignKey("menus.id"), nullable=False)

    menu  = relationship("Menu", back_populates="categories")
    items = relationship("MenuItem", back_populates="category")


class MenuItem(Base):
    __tablename__ = "menu_items"

    id          = Column(SmallInteger, primary_key=True)
    name        = Column(String(100), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    menu_id     = Column(Integer, ForeignKey("menus.id"), nullable=False)
    has_sizes   = Column(Boolean, nullable=False, default=False)

    category = relationship("Category", back_populates="items")
    menu     = relationship("Menu")
    prices   = relationship("ItemPrice", back_populates="item")
    orders   = relationship("Order", back_populates="item")


class ItemPrice(Base):
    __tablename__ = "item_prices"

    id      = Column(Integer, primary_key=True, autoincrement=True)
    item_id = Column(SmallInteger, ForeignKey("menu_items.id"), nullable=False)
    size    = Column(String(20), nullable=True)
    price   = Column(Numeric(10, 4), nullable=False)

    item = relationship("MenuItem", back_populates="prices")


class Order(Base):
    __tablename__ = "orders"

    id           = Column(Integer, primary_key=True, autoincrement=True)
    order_id     = Column(Integer, nullable=False, index=True)
    item_id      = Column(SmallInteger, ForeignKey("menu_items.id"), nullable=False)
    size         = Column(String(20), nullable=True)
    price        = Column(Numeric(10, 4), nullable=False)
    qty          = Column(SmallInteger, nullable=False, default=1)
    order_status = Column(String(20), nullable=False, default="Pending")
    total        = Column(Numeric(10, 4), nullable=False)
    order_date   = Column(Date, nullable=False, index=True)
    created_at   = Column(DateTime, server_default=func.now())
    updated_at   = Column(DateTime, server_default=func.now(), onupdate=func.now())

    item = relationship("MenuItem", back_populates="orders")


class Payment(Base):
    __tablename__ = "payments"

    id             = Column(Integer, primary_key=True, autoincrement=True)
    payment_id     = Column(Integer, unique=True, nullable=False)
    order_id       = Column(Integer, nullable=False, index=True)
    amount_due     = Column(Numeric(10, 4), nullable=False)
    tips           = Column(Numeric(10, 4), nullable=False, default=0)
    discount       = Column(Numeric(10, 4), nullable=False, default=0)
    total_paid     = Column(Numeric(10, 4), nullable=False)
    payment_type   = Column(String(20), nullable=False)
    payment_status = Column(String(20), nullable=False, default="Pending")
    payment_date   = Column(Date, nullable=False)
    created_at     = Column(DateTime, server_default=func.now())
    updated_at     = Column(DateTime, server_default=func.now(), onupdate=func.now())
