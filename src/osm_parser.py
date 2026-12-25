from typing import Any, Dict, Tuple

import networkx as nx
import osmnx as ox

from src.graph import Graph


DEFAULT_SPEED_LIMITS: Dict[str, float] = {
    "motorway": 100.0,
    "motorway_link": 60.0,
    "trunk": 80.0,
    "trunk_link": 50.0,
    "primary": 60.0,
    "primary_link": 40.0,
    "secondary": 50.0,
    "secondary_link": 40.0,
    "tertiary": 40.0,
    "tertiary_link": 30.0,
    "residential": 30.0,
    "living_street": 20.0,
    "service": 20.0,
    "unclassified": 30.0,
}


def parse_speed(maxspeed_val: Any, highway_type: str) -> float:
    if not maxspeed_val:
        return DEFAULT_SPEED_LIMITS.get(highway_type, 30.0)

    if isinstance(maxspeed_val, list):
        maxspeed_val = maxspeed_val[0]

    if isinstance(maxspeed_val, str):
        digits = "".join([c for c in maxspeed_val if c.isdigit()])
        if digits:
            return float(digits)

    try:
        return float(maxspeed_val)
    except (ValueError, TypeError):
        return DEFAULT_SPEED_LIMITS.get(highway_type, 30.0)


def _first(value: Any) -> Any:
    """osmnx گاهی لیست برمی‌گرداند (وقتی چند یال ادغام شده‌اند)."""
    return value[0] if isinstance(value, list) and value else value


def _largest_strong_component(ox_graph):
    """بزرگ‌ترین بخش «قویاً همبند»؛ یعنی از هر نود می‌توان به هر نود دیگر رسید.

    بدون این کار، یک‌طرفه‌ها می‌توانند نودهایی بسازند که مسیر خروج یا ورود ندارند.
    """
    nodes = max(nx.strongly_connected_components(ox_graph), key=len)
    return ox_graph.subgraph(nodes).copy()


def _convert(ox_graph) -> Tuple[Graph, Dict[str, int]]:
    """تبدیل گراف osmnx به مدل داخلی پروژه (Graph)."""
    custom_graph = Graph()
    poi_names: Dict[str, int] = {}

    for node_id, data in ox_graph.nodes(data=True):
        custom_graph.add_node(node_id=node_id, lat=data["y"], lon=data["x"])

    # یال‌های موازی (چند راه بین دو چهارراه): کوتاه‌ترین را نگه می‌داریم
    best: Dict[Tuple[int, int], Dict[str, Any]] = {}

    def keep(u: int, v: int, params: Dict[str, Any]) -> None:
        if u == v:
            return
        cur = best.get((u, v))
        if cur is None or params["distance"] < cur["distance"]:
            best[(u, v)] = params

    for u, v, data in ox_graph.edges(data=True):
        length = float(data.get("length", 0.0))
        highway = _first(data.get("highway", "unclassified")) or "unclassified"
        speed = parse_speed(data.get("maxspeed"), highway)

        name = _first(data.get("name", ""))
        name = name.strip() if isinstance(name, str) else ""
        if name:
            poi_names[name] = u

        params = {"distance": length, "speed_kph": speed,
                  "highway_type": highway, "name": name}

        oneway = data.get("oneway", False)
        if oneway is True or oneway in ("yes", "1", "true"):
            keep(u, v, params)
        elif oneway == -1 or oneway == "reverse":
            keep(v, u, params)
        else:
            keep(u, v, params)
            keep(v, u, params)

    for (u, v), params in best.items():
        custom_graph.add_edge(u, v, bidirectional=False, **params)

    return custom_graph, poi_names


def build_graph_from_place(place_name: str, network_type: str = "drive") -> Tuple[Graph, Dict[str, int]]:
    ox_graph = ox.graph_from_place(place_name, network_type=network_type, simplify=True)
    return _convert(_largest_strong_component(ox_graph))


def build_graph_from_point(center: Tuple[float, float], dist_m: float = 3000,
                           network_type: str = "drive") -> Tuple[Graph, Dict[str, int]]:
    """گراف جاده‌ها در یک مربع به مرکز (lat, lon) و نیم‌ضلع dist_m متر.

    برای شهر بزرگی مثل تهران بهتر از graph_from_place است،
    چون اندازه‌ی گراف را مستقیم کنترل می‌کنید.
    """
    ox_graph = ox.graph_from_point(center, dist=dist_m, network_type=network_type, simplify=True)
    return _convert(_largest_strong_component(ox_graph))