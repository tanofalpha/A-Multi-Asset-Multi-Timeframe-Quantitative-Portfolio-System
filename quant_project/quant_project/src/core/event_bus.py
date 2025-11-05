# src/core/event_bus.py
from typing import Callable, Dict, List, Tuple
import heapq

class EventBus:
    """
    Single-threaded deterministic event bus.
    Push events with integer 'seq' and event dict, and run handlers synchronously.
    """
    def __init__(self):
        self._heap: List[Tuple[int, Dict]] = []
        self.handlers: List[Callable[[Dict], None]] = []

    def register_handler(self, handler: Callable[[Dict], None]):
        self.handlers.append(handler)

    def push(self, event: Dict):
        if 'seq' not in event:
            raise ValueError("Event must include 'seq'")
        heapq.heappush(self._heap, (event['seq'], event))

    def run_once(self):
        if not self._heap:
            return
        seq, event = heapq.heappop(self._heap)
        for h in self.handlers:
            h(event)

    def run_all(self):
        while self._heap:
            self.run_once()
