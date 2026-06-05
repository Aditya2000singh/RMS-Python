"""
app/routes/menu.py
───────────────────
Read-only menu endpoints (bonus – useful for Postman demo).
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_api_key
from app.models.orm import Menu, Category, MenuItem, ItemPrice

router = APIRouter(prefix="/api/menu", tags=["Menu"])


@router.get("", summary="Full menu with categories and items")
def get_menu(
    db: Session = Depends(get_db),
    _: str = Depends(require_api_key),
):
    menus = db.query(Menu).all()
    result = []
    for menu in menus:
        cats = []
        for cat in menu.categories:
            items = []
            for item in cat.items:
                prices = [
                    {"size": p.size, "price": float(p.price)}
                    for p in item.prices
                ]
                items.append({
                    "id":        item.id,
                    "name":      item.name,
                    "has_sizes": item.has_sizes,
                    "prices":    prices,
                })
            cats.append({"id": cat.id, "name": cat.name, "items": items})
        result.append({"id": menu.id, "name": menu.name, "categories": cats})

    return {"status": "success", "data": result}
