from tracing_lite import InMemorySpanRecorder, Tracer


def test_build_tree_reconstructs_parent_child_structure():
    recorder = InMemorySpanRecorder()
    times = iter([0.0, 0.1, 0.2, 0.3, 0.4, 0.5])
    ids = iter([f"id-{i}" for i in range(1, 10)])
    tracer = Tracer(recorder, clock=lambda: next(times), id_generator=lambda: next(ids))

    with tracer.start_span("requisicao-http"):
        with tracer.start_span("consulta-db"):
            pass
        with tracer.start_span("chamada-cache"):
            pass

    arvore = recorder.build_tree("id-1")
    assert len(arvore["roots"]) == 1
    raiz = arvore["roots"][0]
    assert raiz["name"] == "requisicao-http"
    assert len(raiz["children"]) == 2
    assert {child["name"] for child in raiz["children"]} == {"consulta-db", "chamada-cache"}


def test_spans_for_unknown_trace_returns_empty_list():
    recorder = InMemorySpanRecorder()
    assert recorder.spans_for_trace("trace-inexistente") == []


def test_build_tree_for_unknown_trace_has_no_roots():
    recorder = InMemorySpanRecorder()
    arvore = recorder.build_tree("trace-inexistente")
    assert arvore["roots"] == []
