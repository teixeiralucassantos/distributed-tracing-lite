# Distributed Tracing Lite

Rastreamento distribuído leve, no espírito do OpenTelemetry: abre e
fecha **spans** aninhados automaticamente via gerenciador de contexto
Python, gravando a árvore completa de execução de uma requisição
(span pai → spans filhos, cada um com sua duração) sem precisar passar
o span pai manualmente de função em função.

## Problema resolvido

Depurar uma requisição que atravessa várias camadas (handler HTTP →
consulta ao banco → chamada de cache → chamada a outro serviço) exige
saber quanto tempo cada etapa levou e como elas se aninham. Logar isso
manualmente é repetitivo e fácil de esquecer. Este tracer resolve
aninhando os spans automaticamente através de uma pilha de contexto: o
código só precisa abrir um `with tracer.start_span(...)` em cada etapa,
e a árvore pai-filho é reconstruída sozinha.

## Funcionalidades

- **`Span`** (`span.py`): id do trace, id do span, id do span pai, nome,
  horário de início/fim e tags arbitrárias; `duration_ms` calculado
  automaticamente.
- **`Tracer`** (`tracer.py`): `start_span` é um gerenciador de
  contexto — ao abrir um span dentro de outro já aberto, ele herda o
  `trace_id` e vira filho do span atual automaticamente, via uma pilha
  interna; o span é gravado mesmo se o bloco levantar exceção.
- **`InMemorySpanRecorder`** (`recorder.py`): guarda os spans
  concluídos e reconstrói a árvore pai-filho completa de um trace com
  `build_tree`.

## Arquitetura

```
src/tracing_lite/
├── span.py          # modelo do span
├── recorder.py          # armazenamento e reconstrucao da arvore
└── tracer.py                # pilha de contexto e abertura/fechamento de spans
```

Zero dependências.

## Instalação

```bash
pip install -r requirements.txt
```

## Uso

```python
from tracing_lite import InMemorySpanRecorder, Tracer

recorder = InMemorySpanRecorder()
tracer = Tracer(recorder)

with tracer.start_span("requisicao-http"):
    with tracer.start_span("consulta-db", tags={"query": "SELECT * FROM pedidos"}):
        ...
    with tracer.start_span("chamada-cache"):
        ...

# depois de a requisicao terminar:
arvore = recorder.build_tree(trace_id)
```

## Testes

```bash
pytest
```

Os testes cobrem: span raiz sem pai, span aninhado herdando
`trace_id` e `parent_span_id` do span atual corretamente, cálculo de
duração em milissegundos com relógio falso, `current_span` refletindo
exatamente o topo da pilha em cada ponto (incluindo voltar ao span pai
após o filho fechar), gravação do span mesmo quando o bloco levanta
exceção, tags armazenadas corretamente, reconstrução da árvore
pai-filho com múltiplos filhos sob a mesma raiz, e os casos de trace
desconhecido (lista/árvore vazia, sem erro).

## Limitações conhecidas

- Em memória, por processo — rastreamento distribuído de verdade entre
  múltiplos serviços exigiria propagar o `trace_id`/`span_id` via
  cabeçalhos HTTP e um backend central de armazenamento (Jaeger,
  Tempo, etc.), fora do escopo aqui.
- A pilha de spans não é thread-safe nem assíncrona (não usa
  `contextvars`) — adequado para código síncrono de thread única; um
  tracer de produção precisaria de isolamento de contexto por
  requisição concorrente.

## Licença

MIT — ver [LICENSE](LICENSE).
