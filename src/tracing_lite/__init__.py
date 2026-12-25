"""Rastreamento distribuido leve: spans aninhados, gravados em memoria e reconstruiveis em arvore."""

from .recorder import InMemorySpanRecorder
from .span import Span
from .tracer import Tracer

__all__ = ["InMemorySpanRecorder", "Span", "Tracer"]
