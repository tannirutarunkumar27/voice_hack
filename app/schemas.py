"""Request models. Everything a client can send is typed and bounded here, so
the service layer only ever sees clean values."""

from __future__ import annotations

from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator

MAX_QTY = 1_000_000

Category = Literal["micro", "small", "medium", "unknown"]
Trade = Literal["kirana", "hardware", "building", "general"]
Activity = Literal["manufacturer", "service", "trader_retail", "trader_wholesale", "unknown"]


def _clean(v: Optional[str]) -> Optional[str]:
    if v is None:
        return None
    v = " ".join(v.split())
    return v or None


class SupplierIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    category: Category = "unknown"
    activity: Activity = "unknown"
    udyam_no: Optional[str] = Field(default=None, max_length=40)
    reg_date: Optional[date] = None

    @field_validator("name", "udyam_no", mode="before")
    @classmethod
    def _strip_text(cls, v):
        return _clean(v) if isinstance(v, str) else v


class ChallanLineIn(BaseModel):
    item: str = Field(min_length=1, max_length=60)
    item_label: Optional[str] = Field(default=None, max_length=80)
    ordered_qty: int = Field(ge=0, le=MAX_QTY)
    challan_qty: int = Field(ge=0, le=MAX_QTY)
    unit: str = Field(min_length=1, max_length=20)
    unit_price: float = Field(default=0.0, ge=0, le=100_000_000)

    @field_validator("item", "item_label", "unit", mode="before")
    @classmethod
    def _strip_text(cls, v):
        return _clean(v) if isinstance(v, str) else v


class ChallanIn(BaseModel):
    supplier_id: int
    challan_no: str = Field(min_length=1, max_length=40)
    delivery_date: date
    po_no: Optional[str] = Field(default=None, max_length=40)
    vehicle_no: Optional[str] = Field(default=None, max_length=20)
    agreed_due_date: Optional[date] = None
    trade: Optional[Trade] = None            # the shop type; worked out from the items when left out
    lines: list[ChallanLineIn] = Field(min_length=1, max_length=200)

    @field_validator("challan_no", "po_no", "vehicle_no", mode="before")
    @classmethod
    def _strip_text(cls, v):
        return _clean(v) if isinstance(v, str) else v


class ItemIn(BaseModel):
    label: str = Field(min_length=1, max_length=80)
    canonical: Optional[str] = Field(default=None, max_length=40)
    unit: Optional[str] = Field(default=None, max_length=20)
    aliases: list[str] = Field(default_factory=list, max_length=30)

    @field_validator("aliases")
    @classmethod
    def _alias_len(cls, v: list[str]) -> list[str]:
        return [a.strip()[:40] for a in v if a and a.strip()]


class StartIn(BaseModel):
    challan_id: int


class LineIn(BaseModel):
    transcript: str = Field(min_length=1, max_length=300)
    alternatives: list[str] = Field(default_factory=list, max_length=6)
    # A human's explicit choice from a "which item?" question.
    forced_line_id: Optional[int] = None
    ms_to_save: Optional[int] = Field(default=None, ge=0, le=600_000)
    client_id: Optional[str] = Field(default=None, max_length=64)
    speech_lang: Optional[str] = Field(default=None, max_length=10)   # hi-IN / en-IN, for field logs
    confirm_all: bool = False                                         # "confirm every count" mode

    @field_validator("alternatives")
    @classmethod
    def _alts(cls, v: list[str]) -> list[str]:
        return [a[:300] for a in v]


class ResolveIn(BaseModel):
    """The answer to one question, plus the draft the question carried."""
    line_id: int
    counted: Optional[int] = Field(default=None, ge=0, le=MAX_QTY)
    damaged: int = Field(default=0, ge=0, le=MAX_QTY)
    answered: list[str] = Field(default_factory=list, max_length=12)
    recount: bool = False
    damage_ambiguous: bool = False
    damage_unknown: bool = False
    damage_phrase: Optional[str] = Field(default=None, max_length=60)
    part_ship: Optional[bool] = None
    spoken_unit: Optional[str] = Field(default=None, max_length=20)
    raw: str = Field(default="", max_length=300)
    confirm_all: bool = False
    ms_to_save: Optional[int] = Field(default=None, ge=0, le=600_000)
    client_id: Optional[str] = Field(default=None, max_length=64)


class CorrectIn(BaseModel):
    line_id: int
    counted: int = Field(ge=0, le=MAX_QTY)
    damaged: int = Field(default=0, ge=0, le=MAX_QTY)
    reason: str = Field(default="corrected by storekeeper", min_length=1, max_length=200)
    ms_to_save: Optional[int] = Field(default=None, ge=0, le=600_000)


class VoidIn(BaseModel):
    line_id: int
    reason: str = Field(min_length=1, max_length=200)


class FinalizeIn(BaseModel):
    reason: Optional[str] = Field(default=None, max_length=500)
    # Items on the challan that were never counted: "not_delivered" records them
    # as zero received (a shortage). Without it, finishing is refused.
    uncounted: Optional[Literal["not_delivered"]] = None


class LoginIn(BaseModel):
    pin: str = Field(min_length=1, max_length=64)
