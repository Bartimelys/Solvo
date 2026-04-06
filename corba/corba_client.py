from __future__ import annotations

from typing import Any


class FakeCorbaClient:
    def __init__(self, order_repository: Any):
        self._order_repository = order_repository

    def prepare_order(self, order_id: int) -> None:
        current_status = self._order_repository.get_order_status(order_id)
        if current_status is None:
            raise ValueError(f"Order {order_id} does not exist")
        self._order_repository.update_status(order_id=order_id, status="Ready")


class OmniOrbCorbaClient:
    def __init__(self, orb: Any, ior: str):
        self._orb = orb
        self._ior = ior

    def prepare_order(self, order_id: int) -> None:
        obj = self._orb.string_to_object(self._ior)
        if obj is None:
            raise RuntimeError("Failed to resolve CORBA object")
        obj.prepareOrder(order_id)
