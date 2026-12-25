import math
import pytest
from src.graph import Graph, haversine_distance


def test_haversine_known_distance():
    azadi_lat, azadi_lon = 35.6997, 51.3380
    milad_lat, milad_lon = 35.7448, 51.3754
    dist = haversine_distance(azadi_lat, azadi_lon, milad_lat, milad_lon)
    assert 7000 <= dist <= 7300


def test_graph_adjacency_and_interfaces():
    g = Graph()
    g.add_node(1, 35.70, 51.30)
    g.add_node(2, 35.71, 51.31)
    g.add_node(3, 35.72, 51.32)

    g.add_edge(1, 2, distance=100.0, speed_kph=60.0, highway_type="primary", bidirectional=False)
    g.add_edge(2, 3, distance=200.0, speed_kph=100.0, highway_type="motorway", bidirectional=True)

    n1 = g.neighbors(1, weight_mode="distance")
    assert n1 == [(2, 100.0)]

    n2 = g.neighbors(2, weight_mode="distance")
    assert (1, 100.0) not in n2
    assert (3, 200.0) in n2

    n2_avoid = g.neighbors(2, weight_mode="distance", avoid_highways=True)
    assert len(n2_avoid) == 0


def test_dynamic_traffic_affects_travel_time():
    g = Graph()
    g.add_node(1, 35.70, 51.30)
    g.add_node(2, 35.71, 51.31)
    g.add_edge(1, 2, distance=1000.0, speed_kph=36.0)

    normal_time = g.neighbors(1, weight_mode="time")[0][1]
    assert math.isclose(normal_time, 100.0, rel_tol=1e-2)

    g.set_traffic_factor(1, 2, 2.0)
    heavy_time = g.neighbors(1, weight_mode="time")[0][1]
    assert math.isclose(heavy_time, 200.0, rel_tol=1e-2)
