"""Pydantic models = the shape of data we want back from the LLM (Chapter 7)."""

from typing import Literal

from pydantic import BaseModel, Field


class Intent(BaseModel):
    """What the customer wants. The LLM must fill exactly these fields."""

    intent: Literal["order_status", "product_search", "policy_question", "cancel_order", "smalltalk", "other"]
    order_id: int | None = Field(default=None, description="Order number if the user gave one")
    product_keywords: list[str] = Field(default_factory=list)
    language: Literal["en", "ar", "other"] = "en"


class Ticket(BaseModel):
    """Example for the extraction exercise: turn a free-text complaint into data."""

    category: Literal["delivery", "payment", "product_quality", "other"]
    urgency: Literal["low", "medium", "high"]
    order_id: int | None = None
    summary: str = Field(max_length=200)
