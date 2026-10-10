from __future__ import annotations

import asyncio
from collections import defaultdict
from collections.abc import AsyncIterator
from uuid import UUID

from courtroom.domain.models import CaseEvent


class CaseEventBroker:
    """Replays events within this process and fans out new events to SSE clients."""

    def __init__(self) -> None:
        self._history: dict[UUID, list[CaseEvent]] = defaultdict(list)
        self._subscribers: dict[UUID, set[asyncio.Queue[CaseEvent]]] = defaultdict(set)
        self._lock = asyncio.Lock()

    async def publish(self, event: CaseEvent) -> None:
        async with self._lock:
            self._history[event.case_id].append(event)
            subscribers = tuple(self._subscribers[event.case_id])
        for queue in subscribers:
            await queue.put(event)

    async def subscribe(self, case_id: UUID) -> AsyncIterator[CaseEvent]:
        queue: asyncio.Queue[CaseEvent] = asyncio.Queue()
        async with self._lock:
            history = tuple(self._history[case_id])
            self._subscribers[case_id].add(queue)
        try:
            for event in history:
                yield event
            while True:
                event = await queue.get()
                yield event
                if event.type in {
                    "case.completed",
                    "case.failed",
                    "case.cancelled",
                    "stream.closed",
                }:
                    break
        finally:
            async with self._lock:
                self._subscribers[case_id].discard(queue)
