"""Tracer: abre e fecha spans via gerenciador de contexto, aninhando
automaticamente um novo span sob o span atualmente aberto (se houver)
atraves de uma pilha -- o chamador nao precisa passar o span pai
manualmente, igual ao funcionamento real do OpenTelemetry."""
from __future__ import annotations

import contextlib
import uuid
from typing import Callable

from .recorder import InMemorySpanRecorder
from .span import Span


class Tracer:
    def __init__(self, recorder: InMemorySpanRecorder, clock: Callable[[], float] = None, id_generator: Callable[[], str] = None):
        import time

        self.recorder = recorder
        self._clock = clock or time.monotonic
        self._id_generator = id_generator or (lambda: uuid.uuid4().hex)
        self._span_stack: list[Span] = []
        self._trace_id_stack: list[str] = []

    @contextlib.contextmanager
    def start_span(self, name: str, tags: dict | None = None):
        parent = self._span_stack[-1] if self._span_stack else None
        trace_id = parent.trace_id if parent is not None else self._id_generator()
        span = Span(
            trace_id=trace_id,
            span_id=self._id_generator(),
            parent_span_id=parent.span_id if parent is not None else None,
            name=name,
            start_time=self._clock(),
            tags=dict(tags or {}),
        )
        self._span_stack.append(span)
        try:
            yield span
        finally:
            span.end_time = self._clock()
            self._span_stack.pop()
            self.recorder.record(span)

    @property
    def current_span(self) -> Span | None:
        return self._span_stack[-1] if self._span_stack else None
