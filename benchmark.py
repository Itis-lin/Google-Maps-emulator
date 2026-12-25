"""مقایسه‌ی Dijkstra و A*.

اجرا:  python benchmark.py --demo   (گراف مصنوعی)
       python benchmark.py          (گراف واقعی بخش الف)
"""
import argparse
import csv
import random
import statistics
import time
from pathlib import Path

from src.astar import astar, haversine
from src.dijkstra import dijkstra


class GridGraph:
    """گراف شبکه‌ای برای تست بدون داده‌ی OSM."""

    def __init__(self, size=100, seed=1):
        rng = random.Random(seed)
        self.nodes = {r * size + c: (50.0 + r * 0.001, 6.0 + c * 0.0015)
                      for r in range(size) for c in range(size)}
        self.adj = {n: [] for n in self.nodes}
        for r in range(size):
            for c in range(size):
                u = r * size + c
                for v in ([u + 1] if c + 1 < size else []) + ([u + size] if r + 1 < size else []):
                    w = haversine(self.nodes[u], self.nodes[v]) * rng.uniform(1.0, 1.3)
                    self.adj[u].append((v, w))
                    self.adj[v].append((u, w))

    def neighbors(self, node_id):
        return self.adj[node_id]


def load_graph():
    """این تابع را با کد بخش الف تنظیم کنید."""
    from src.osm_parser import load_graph as load  # نام فرضی
    return load()


def run(graph, node_ids, queries=100, seed=42):
    rng = random.Random(seed)
    rows = []
    for _ in range(queries):
        s, g = rng.sample(node_ids, 2)
        row = {"start": s, "goal": g}
        for name, algo in (("dijkstra", dijkstra), ("astar", astar)):
            t0 = time.perf_counter()
            _, cost, visited = algo(graph, s, g)
            row[f"{name}_ms"] = (time.perf_counter() - t0) * 1000
            row[f"{name}_cost"] = cost
            row[f"{name}_visited"] = visited
        a, b = row["dijkstra_cost"], row["astar_cost"]
        if a != b and abs(a - b) > 1e-6 * max(1.0, a):
            raise AssertionError(f"هزینه‌ها برابر نیستند {s}->{g}: {a} != {b}")
        rows.append(row)
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--queries", type=int, default=100)
    args = parser.parse_args()

    graph = GridGraph() if args.demo else load_graph()
    node_ids = list(graph.nodes)
    rows = run(graph, node_ids, args.queries)

    out = Path("report/benchmark_results.csv")
    out.parent.mkdir(exist_ok=True)
    with out.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"nodes={len(node_ids)} queries={len(rows)}")
    for name in ("dijkstra", "astar"):
        ms = statistics.mean(r[f"{name}_ms"] for r in rows)
        visited = statistics.mean(r[f"{name}_visited"] for r in rows)
        print(f"{name:9s} mean_time={ms:8.2f} ms  mean_visited={visited:9.1f}")


if __name__ == "__main__":
    main()
