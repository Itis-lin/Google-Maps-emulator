"""KD-Tree برای پیدا کردن نزدیک‌ترین گره‌ی گراف به یک نقطه."""
import math
from dataclasses import dataclass
from typing import Iterable, Optional

EARTH_R = 6_371_000.0


def project(lat: float, lon: float, lat0: float) -> tuple[float, float]:
    """تبدیل lat/lon به متر (تقریب equirectangular؛ برای یک شهر دقیق است)."""
    x = math.radians(lon) * EARTH_R * math.cos(math.radians(lat0))
    y = math.radians(lat) * EARTH_R
    return x, y


@dataclass
class _Node:
    x: float
    y: float
    node_id: int
    axis: int
    left: Optional["_Node"] = None
    right: Optional["_Node"] = None


class KDTree:
    def __init__(self, points: Iterable[tuple[float, float, int]]):
        pts = list(points)
        self.size = len(pts)
        self.root = self._build(pts, 0)

    def _build(self, pts, depth):
        if not pts:
            return None
        axis = depth % 2
        pts.sort(key=lambda p: p[axis])
        mid = len(pts) // 2
        x, y, nid = pts[mid]
        node = _Node(x, y, nid, axis)
        node.left = self._build(pts[:mid], depth + 1)
        node.right = self._build(pts[mid + 1:], depth + 1)
        return node

    def nearest(self, qx: float, qy: float):
        """(node_id, فاصله به متر) یا None اگر درخت خالی است."""
        if self.root is None:
            return None
        best_id, best_d2 = None, float("inf")

        def visit(node):
            nonlocal best_id, best_d2
            if node is None:
                return
            d2 = (node.x - qx) ** 2 + (node.y - qy) ** 2
            if d2 < best_d2:
                best_id, best_d2 = node.node_id, d2
            diff = (qx, qy)[node.axis] - (node.x, node.y)[node.axis]
            near, far = (node.left, node.right) if diff < 0 else (node.right, node.left)
            visit(near)
            if diff * diff < best_d2:   # هرس: شاخه‌ی دور فقط در صورت امکان بررسی شود
                visit(far)

        visit(self.root)
        return best_id, math.sqrt(best_d2)


class GeoSnapper:
    """پوششی که مستقیم با lat/lon کار می‌کند."""

    def __init__(self, coords: dict, allowed: Optional[set] = None):
        ids = [i for i in coords if allowed is None or i in allowed]
        if not ids:
            raise ValueError("هیچ گره‌ای برای ساخت KD-Tree وجود ندارد")
        self.lat0 = sum(coords[i][0] for i in ids) / len(ids)
        self.tree = KDTree((*project(*coords[i], self.lat0), i) for i in ids)

    def snap(self, lat: float, lon: float):
        return self.tree.nearest(*project(lat, lon, self.lat0))