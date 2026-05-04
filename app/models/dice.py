from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class DiceExpression(BaseModel):
    raw: str
    count: int = 1
    sides: int = 20
    modifier: int = 0
    results: list[int] = []
    total: int = 0


class DiceRollRequest(BaseModel):
    expression: str = "1d20"


class DiceRollResult(BaseModel):
    expression: str
    rolls: list[int]
    modifier: int
    total: int
    detail: str
