"""Um span representa uma unidade de trabalho dentro de um trace
distribuido (ex.: uma chamada de API, uma query de banco). Spans se
aninham por parent_span_id, formando a arvore de execucao completa de
uma requisicao atraves de varios servicos."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Span:
    trace_id: str
    span_id: str
    parent_span_id: str | None
    name: str
    start_time: float
    end_time: float | None = None
    tags: dict = field(default_factory=dict)

    @property
    def duration_ms(self) -> float | None:
        if self.end_time is None:
            return None
        return (self.end_time - self.start_time) * 1000
