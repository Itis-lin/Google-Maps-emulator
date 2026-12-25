import random

import pytest

from src.heap import MinHeap


def test_heap_sorts_like_sorted():
    random.seed(1)
    vals = [random.random() for _ in range(1000)]
    h = MinHeap()
    for i, v in enumerate(vals):
        h.push(v, i)
    out = [h.pop()[0] for _ in range(len(h))]
    assert out == sorted(vals)


def test_heap_empty_pop_raises():
    with pytest.raises(IndexError):
        MinHeap().pop()


def test_heap_duplicates_and_len():
    h = MinHeap()
    for _ in range(5):
        h.push(1.0, "x")
    assert len(h) == 5
    assert [h.pop()[0] for _ in range(5)] == [1.0] * 5
    assert len(h) == 0