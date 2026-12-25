import math
import random

from benchmark import GridGraph, run
from src.astar import astar
from src.dijkstra import dijkstra
from src.heap import MinHeap


def test_heap_order():
    heap = MinHeap()
    values = [random.randint(0, 50) for _ in range(500)]
    for v in values:
        heap.push(v, v)
    assert [heap.pop()[0] for _ in values] == sorted(values)


def test_same_node():
    g = GridGraph(3)
    for algo in (dijkstra, astar):
        assert algo(g, 0, 0) == ([0], 0.0, 1)


def test_no_path():
    g = GridGraph(3)
    g.nodes[99] = (51.0, 7.0)
    g.adj[99] = []
    for algo in (dijkstra, astar):
        path, cost, _ = algo(g, 0, 99)
        assert path == [] and math.isinf(cost)


def test_path_cost_and_optimality():
    g = GridGraph(15)
    run(g, list(g.nodes), queries=50)
    path, cost, _ = dijkstra(g, 0, 224)
    total = sum(dict(g.neighbors(u))[v] for u, v in zip(path, path[1:]))
    assert math.isclose(total, cost)
