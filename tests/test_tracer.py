from tracing_lite import InMemorySpanRecorder, Tracer


def _fake_clock_and_ids():
    times = iter([0.0, 0.1, 0.2, 0.3, 0.4, 0.5])
    ids = iter([f"id-{i}" for i in range(1, 10)])
    return (lambda: next(times)), (lambda: next(ids))


def test_single_span_has_no_parent():
    recorder = InMemorySpanRecorder()
    clock, ids = _fake_clock_and_ids()
    tracer = Tracer(recorder, clock=clock, id_generator=ids)

    with tracer.start_span("operacao-a"):
        pass

    spans = recorder.spans_for_trace("id-1")
    assert len(spans) == 1
    assert spans[0].parent_span_id is None


def test_nested_span_inherits_trace_id_and_parent():
    recorder = InMemorySpanRecorder()
    clock, ids = _fake_clock_and_ids()
    tracer = Tracer(recorder, clock=clock, id_generator=ids)

    with tracer.start_span("pai") as pai:
        with tracer.start_span("filho") as filho:
            pass

    assert filho.trace_id == pai.trace_id
    assert filho.parent_span_id == pai.span_id


def test_span_records_duration_in_milliseconds():
    recorder = InMemorySpanRecorder()
    clock, ids = _fake_clock_and_ids()  # 0.0, 0.1, ... -> cada span dura 0.1s = 100ms
    tracer = Tracer(recorder, clock=clock, id_generator=ids)

    with tracer.start_span("operacao") as span:
        pass

    assert span.duration_ms == 100.0


def test_current_span_reflects_the_top_of_the_stack():
    recorder = InMemorySpanRecorder()
    clock, ids = _fake_clock_and_ids()
    tracer = Tracer(recorder, clock=clock, id_generator=ids)

    assert tracer.current_span is None
    with tracer.start_span("pai") as pai:
        assert tracer.current_span is pai
        with tracer.start_span("filho") as filho:
            assert tracer.current_span is filho
        assert tracer.current_span is pai
    assert tracer.current_span is None


def test_span_still_recorded_even_if_block_raises():
    recorder = InMemorySpanRecorder()
    clock, ids = _fake_clock_and_ids()
    tracer = Tracer(recorder, clock=clock, id_generator=ids)

    try:
        with tracer.start_span("operacao-com-erro"):
            raise RuntimeError("falhou")
    except RuntimeError:
        pass

    spans = recorder.spans_for_trace("id-1")
    assert len(spans) == 1
    assert spans[0].end_time is not None


def test_tags_are_stored_on_the_span():
    recorder = InMemorySpanRecorder()
    clock, ids = _fake_clock_and_ids()
    tracer = Tracer(recorder, clock=clock, id_generator=ids)

    with tracer.start_span("consulta-db", tags={"query": "SELECT 1"}) as span:
        pass

    assert span.tags == {"query": "SELECT 1"}
