"""Armazena os spans concluidos e reconstroi a arvore pai-filho de um
trace a partir deles."""
from __future__ import annotations

from .span import Span


class InMemorySpanRecorder:
    def __init__(self):
        self._spans: list[Span] = []

    def record(self, span: Span) -> None:
        self._spans.append(span)

    def spans_for_trace(self, trace_id: str) -> list[Span]:
        return [s for s in self._spans if s.trace_id == trace_id]

    def build_tree(self, trace_id: str) -> dict:
        spans = self.spans_for_trace(trace_id)
        by_id = {s.span_id: s for s in spans}
        children: dict[str | None, list[Span]] = {}
        for span in spans:
            children.setdefault(span.parent_span_id, []).append(span)

        def _build_node(span: Span) -> dict:
            return {
                "name": span.name,
                "span_id": span.span_id,
                "duration_ms": span.duration_ms,
                "tags": span.tags,
                "children": [_build_node(child) for child in children.get(span.span_id, [])],
            }

        roots = children.get(None, [])
        return {"trace_id": trace_id, "roots": [_build_node(root) for root in roots]}
