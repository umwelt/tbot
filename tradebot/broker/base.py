"""Broker interface — paper and live share the same API, the gate decides which."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class Order:
    symbol: str
    qty: int
    side: str           # "buy" | "sell"
    type: str = "market"
    limit_price: float | None = None
    stop_price: float | None = None


class Broker(ABC):
    @abstractmethod
    def account(self) -> dict: ...

    @abstractmethod
    def positions(self) -> list[dict]: ...

    @abstractmethod
    def submit(self, order: Order) -> dict: ...
