import math
import pickle
from typing import Dict, List, Tuple, Any, Optional


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371000.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (math.sin(delta_phi / 2.0) ** 2 +
         math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2)
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return R * c


class Node:
    __slots__ = ('id', 'lat', 'lon', 'tags')

    def __init__(self, node_id: int, lat: float, lon: float, tags: Optional[Dict[str, Any]] = None):
        self.id = node_id
        self.lat = lat
        self.lon = lon
        self.tags = tags or {}


class Edge:
    __slots__ = ('u', 'v', 'distance', 'speed_kph', 'highway_type', 'name', 'traffic_factor')

    def __init__(
        self,
        u: int,
        v: int,
        distance: float,
        speed_kph: float = 30.0,
        highway_type: str = "unclassified",
        name: str = "",
        traffic_factor: float = 1.0
    ):
        self.u = u
        self.v = v
        self.distance = distance
        self.speed_kph = speed_kph
        self.highway_type = highway_type
        self.name = name
        self.traffic_factor = traffic_factor

    @property
    def travel_time(self) -> float:
        speed_mps = (self.speed_kph / 3.6) / max(self.traffic_factor, 0.1)
        return self.distance / max(speed_mps, 0.1)


class Graph:
    def __init__(self):
        self.nodes: Dict[int, Node] = {}
        self.adj: Dict[int, Dict[int, Edge]] = {}

    def add_node(self, node_id: int, lat: float, lon: float, tags: Optional[Dict[str, Any]] = None):
        if node_id not in self.nodes:
            self.nodes[node_id] = Node(node_id, lat, lon, tags)
            self.adj[node_id] = {}

    def add_edge(
        self,
        u: int,
        v: int,
        distance: Optional[float] = None,
        speed_kph: float = 30.0,
        highway_type: str = "unclassified",
        name: str = "",
        traffic_factor: float = 1.0,
        bidirectional: bool = False
    ):
        if u not in self.nodes or v not in self.nodes:
            raise KeyError(f"Both nodes ({u}, {v}) must exist before adding an edge.")

        if distance is None:
            distance = haversine_distance(
                self.nodes[u].lat, self.nodes[u].lon,
                self.nodes[v].lat, self.nodes[v].lon
            )

        edge = Edge(u, v, distance, speed_kph, highway_type, name, traffic_factor)
        self.adj[u][v] = edge

        if bidirectional:
            rev_edge = Edge(v, u, distance, speed_kph, highway_type, name, traffic_factor)
            self.adj[v][u] = rev_edge

    def neighbors(
        self,
        node_id: int,
        weight_mode: str = "distance",
        avoid_highways: bool = False
    ) -> List[Tuple[int, float]]:
        if node_id not in self.adj:
            return []

        result: List[Tuple[int, float]] = []
        for neighbor_id, edge in self.adj[node_id].items():
            if avoid_highways and edge.highway_type in ("motorway", "motorway_link", "trunk"):
                continue

            weight = edge.distance if weight_mode == "distance" else edge.travel_time
            result.append((neighbor_id, weight))

        return result

    def set_traffic_factor(self, u: int, v: int, factor: float):
        if u in self.adj and v in self.adj[u]:
            self.adj[u][v].traffic_factor = factor

    def get_stats(self) -> Dict[str, Any]:
        num_nodes = len(self.nodes)
        num_edges = sum(len(edges) for edges in self.adj.values())
        avg_out_degree = (num_edges / num_nodes) if num_nodes > 0 else 0.0

        return {
            "total_nodes": num_nodes,
            "total_edges": num_edges,
            "avg_degree": round(avg_out_degree, 3)
        }

    def save_pickle(self, file_path: str):
        with open(file_path, "wb") as f:
            pickle.dump(self, f, protocol=pickle.HIGHEST_PROTOCOL)

    @classmethod
    def load_pickle(cls, file_path: str) -> "Graph":
        with open(file_path, "rb") as f:
            return pickle.load(f)
