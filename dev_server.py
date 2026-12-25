"""سرور آزمایشی با گراف ساختگی. بعداً با کد واقعی الف و ب جایگزین می‌شود."""
import heapq

from app import create_app


class DemoGraph:
    nodes = {
        1: (35.7000, 51.4000), 2: (35.7010, 51.4000),
        3: (35.7020, 51.4000), 4: (35.7020, 51.4020),
        5: (35.7000, 51.4020),
    }
    adj = {
        1: [(2, 111.0), (5, 180.0)],
        2: [(1, 111.0), (3, 111.0)],
        3: [(2, 111.0), (4, 180.0)],
        4: [(3, 180.0), (5, 222.0)],
        5: [(1, 180.0), (4, 222.0)],
    }
    names = {1: "میدان آزادی", 3: "پارک ملت", 4: "دانشگاه"}


def dijkstra(graph, src, dst):
    dist, prev, visited = {src: 0.0}, {}, 0
    pq = [(0.0, src)]
    done = set()
    while pq:
        d, u = heapq.heappop(pq)
        if u in done:
            continue
        done.add(u)
        visited += 1
        if u == dst:
            path = [u]
            while path[-1] in prev:
                path.append(prev[path[-1]])
            return path[::-1], d, visited
        for v, w in graph.adj.get(u, []):
            nd = d + w
            if nd < dist.get(v, float("inf")):
                dist[v], prev[v] = nd, u
                heapq.heappush(pq, (nd, v))
    return [], 0.0, visited


app = create_app(DemoGraph(), {"dijkstra": dijkstra, "astar": dijkstra})

if __name__ == "__main__":
    app.run(debug=True)