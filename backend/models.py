from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class ReceiptItem(BaseModel):
    name: str = Field(..., description="Ingredient or item name")
    quantity: float = Field(..., gt=0)
    unit: str = Field(..., description="Unit of measure, e.g., g, ml, pcs")
    unit_price: float = Field(..., ge=0)
    total_price: float = Field(0, ge=0)


class Receipt(BaseModel):
    title: str
    currency: str = "EUR"
    diet: Optional[str] = None
    servings: int = Field(2, ge=1)
    items: List[ReceiptItem]
    average_item_price: float = Field(..., ge=0)
    subtotal: float = Field(..., ge=0)
    tax: float = Field(0, ge=0)
    total: float = Field(..., ge=0)
    notes: Optional[str] = None


class ReceiptRequest(BaseModel):
    ingredients: Optional[List[str]] = None
    diet: Optional[str] = None
    budget: Optional[float] = None
    currency: str = "EUR"
    servings: int = 2
    notes: Optional[str] = None


class ReceiptResponse(BaseModel):
    receipt: Receipt
    critic: str
    explanation: str
