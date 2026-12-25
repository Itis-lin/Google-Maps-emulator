import random
from kdtree import KDTree, GeoSnapper


def test_nearest_matches_bruteforce():
    random.seed(1)
    pts = [(random.random() * 1e4, random.random() * 1e4, i) for i in range(2000)]
    tree = KDTree(pts)
    for _ in range(200):
        q = (random.random() * 1e4, random.random() * 1e4)
        expected = min(pts, key=lambda p: (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2)[2]
        assert tree.nearest(*q)[0] == expected


def test_empty_tree():
    assert KDTree([]).nearest(0, 0) is None


def test_single_point():
    assert KDTree([(5.0, 5.0, 42)]).nearest(100, 100)[0] == 42


def test_geosnapper_picks_closest():
    coords = {1: (35.7000, 51.4000), 2: (35.7100, 51.4000), 3: (35.7000, 51.4100)}
    s = GeoSnapper(coords)
    nid, dist = s.snap(35.7001, 51.4001)
    assert nid == 1 and dist < 50


def test_geosnapper_respects_allowed():
    coords = {1: (35.7000, 51.4000), 2: (35.7100, 51.4000)}
    s = GeoSnapper(coords, allowed={2})        # نود ۱ ایزوله است
    assert s.snap(35.7000, 51.4000)[0] == 2


def test_geosnapper_no_nodes():
    import pytest
    with pytest.raises(ValueError):
        GeoSnapper({})