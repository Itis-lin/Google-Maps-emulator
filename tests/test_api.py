import pytest

from app import create_app
from dev_server import dijkstra


class FakeGraph:
    nodes = {1: (35.0000, 51.0), 2: (35.0010, 51.0), 3: (35.0020, 51.0), 4: (35.0100, 51.0)}
    adj = {1: [(2, 111.0)], 2: [(3, 111.0)], 3: [], 4: []}   # یک‌طرفه؛ نود ۴ ایزوله
    names = {1: "دانشگاه", 2: "دانشگاه", 3: "پارک"}          # نام تکراری


@pytest.fixture
def client():
    algos = {"dijkstra": dijkstra, "astar": dijkstra}
    return create_app(FakeGraph(), algos).test_client()


def body(a, b, **kw):
    return {"start_lat": a[0], "start_lon": a[1], "end_lat": b[0], "end_lon": b[1], **kw}


def test_route_ok(client):
    r = client.post("/route", json=body((35.0, 51.0), (35.002, 51.0)))
    assert r.status_code == 200
    assert {"coordinates", "distance_m", "algorithm", "visited_nodes"} <= r.json.keys()


def test_one_way_no_path(client):                 # برگشت مجاز نیست
    r = client.post("/route", json=body((35.002, 51.0), (35.0, 51.0)))
    assert r.status_code == 404 and "error" in r.json


def test_far_outside_area(client):
    r = client.post("/route", json=body((36.0, 52.0), (35.0, 51.0)))
    assert r.status_code == 400


def test_click_near_street_snaps(client):         # حدود ۲۰ متر از خیابان
    r = client.post("/route", json=body((35.0002, 51.0001), (35.002, 51.0)))
    assert r.status_code == 200


@pytest.mark.parametrize("payload", [
    {"start_lat": 1},
    body((35, 51), (35, 51)) | {"start_lat": "abc"},
    body((95, 51), (35, 51)),
    body((35, 51), (35, 51), algorithm="xyz"),
])
def test_invalid_requests(client, payload):
    r = client.post("/route", json=payload)
    assert r.status_code == 400 and "error" in r.json


def test_broken_json(client):
    r = client.post("/route", data="خراب", content_type="application/json")
    assert r.status_code == 400


def test_duplicate_names(client):
    assert len(client.get("/search?q=دانشگاه").json) == 2


def test_search_empty_and_unknown(client):
    assert client.get("/search?q=").json == []
    assert client.get("/search?q=zzz").json == []


def test_info_bounds(client):
    r = client.get("/info")
    assert r.status_code == 200 and "bounds" in r.json