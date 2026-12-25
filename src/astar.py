"""الگوریتم A* با هیوریستیک فاصله‌ی Haversine."""
from math import asin, cos, radians, sin, sqrt

from .dijkstra import best_first_search

# واحد باید با وزن یال‌ها یکی باشد: متر = 6_371_000 ، کیلومتر = 6371
EARTH_RADIUS = 6_371_000


def haversine(a, b):
    lat1, lon1 = map(radians, a)
    lat2, lon2 = map(radians, b)
    h = (sin((lat2 - lat1) / 2) ** 2
         + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2)
    return 2 * EARTH_RADIUS * asin(min(1.0, sqrt(h)))


def get_coords(graph, node_id):
    """تنها جایی که به ساختار داخلی Graph وابسته است؛ خروجی (lat, lon)."""
    if hasattr(graph, "coords"):
        return graph.coords(node_id)
    n = graph.nodes[node_id]
    if hasattr(n, "lat"):          # گراف الف: شیء Node
        return (n.lat, n.lon)
    return n                       # گراف ساده: تاپل (lat, lon)


def astar(graph, start, goal):
    target = get_coords(graph, goal)

    def heuristic(node):
        return haversine(get_coords(graph, node), target)

    return best_first_search(graph, start, goal, heuristic)
