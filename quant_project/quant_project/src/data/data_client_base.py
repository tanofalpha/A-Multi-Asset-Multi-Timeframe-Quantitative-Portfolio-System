# src/data/data_client_base.py
from abc import ABC, abstractmethod
from typing import Callable, Dict, Any, List

class DataClientBase(ABC):
    def __init__(self, tick_callback: Callable[[Dict], None]):
        self.tick_callback = tick_callback

    @abstractmethod
    def connect(self) -> None:
        raise NotImplementedError

    @abstractmethod
    def subscribe(self, symbols: List[str]) -> None:
        raise NotImplementedError

    @abstractmethod
    def close(self) -> None:
        raise NotImplementedError
