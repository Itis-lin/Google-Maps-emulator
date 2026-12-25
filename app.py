"""بک‌اند Flask: قرارداد API طبق PDF پروژه."""
import math
import time

from flask import Flask, jsonify, request

from kdtree import GeoSnapper
from trie import Trie, normalize

MAX_SNAP_M = 500   # دورتر از این یعنی کلیک خارج از محدوده‌ی داده است


def _error(msg: str, code: int):
    return jsonify(error=msg), code


def _num(data: dict, key: str, lo: float, hi: float) -> float:
    v = data[key]
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise ValueError(f"{key} باید عدد معتبر باشد")
    if not lo <= v <= hi:
        raise ValueError(f"{key} خارج از بازه‌ی مجاز است")
    return float(v)


# --- سازگاری با ساختار گراف الف (Node و Edge) و گراف ساده‌ی تست ---
def _latlon(graph, nid):
    n = graph.nodes[nid]
    return (n.lat, n.lon) if hasattr(n, "lat") else tuple(n)


def _out_ids(graph, u):
    nb = graph.adj.get(u, {})
    return list(nb.keys()) if isinstance(nb, dict) else [v for v, _ in nb]


def _name_items(graph):
    """لیست (نام، node_id) برای Trie.

    گراف الف: هر نام خیابان یک بار می‌آید و به نودی وصل می‌شود که
    نزدیک‌ترین نود به مرکز آن خیابان است (نه اولین نودِ تصادفی).
    """
    if hasattr(graph, "names"):                       # گراف ساده: id -> نام
        return [(name, nid) for nid, name in graph.names.items()]

    by_name = {}
    for nb in graph.adj.values():
        for e in nb.values():
            name = e.name.strip() if isinstance(e.name, str) else ""
            if name:
                by_name.setdefault(name, set()).update((e.u, e.v))

    items = []
    for name, ids in by_name.items():
        pts = [(_latlon(graph, i), i) for i in ids if i in graph.nodes]
        if not pts:
            continue
        clat = sum(p[0][0] for p in pts) / len(pts)
        clon = sum(p[0][1] for p in pts) / len(pts)
        best = min(pts, key=lambda p: (p[0][0] - clat) ** 2 + (p[0][1] - clon) ** 2)[1]
        items.append((name, best))
    return items


def create_app(graph, algorithms: dict) -> Flask:
    app = Flask(__name__, static_folder="static", static_url_path="/static")

    # فقط نودهایی که حداقل یک یال دارند قابل‌دسترسی‌اند
    connected = {u for u in graph.adj if _out_ids(graph, u)}
    connected |= {v for u in graph.adj for v in _out_ids(graph, u)}
    coords = {i: _latlon(graph, i) for i in connected}
    snapper = GeoSnapper(coords) if coords else None

    # هر نام را از ابتدای هر کلمه‌اش هم ثبت می‌کنیم تا «ولیعصر» برای
    # «خیابان ولیعصر» پیدا شود (در تهران نام‌ها با خیابان/بلوار/میدان شروع می‌شوند)
    trie = Trie()
    for name, nid in _name_items(graph):
        if nid not in coords:
            continue
        words = normalize(name).split()
        for i in range(len(words)):
            trie.insert(name, nid, key=" ".join(words[i:]))

    bounds = None
    if coords:
        lats = [p[0] for p in coords.values()]
        lons = [p[1] for p in coords.values()]
        bounds = [[min(lats), min(lons)], [max(lats), max(lons)]]

    @app.get("/")
    def index():
        return app.send_static_file("index.html")

    @app.get("/info")
    def info():
        if snapper is None:
            return _error("گراف بارگذاری نشده است", 503)
        return jsonify(bounds=bounds, node_count=len(coords))

    @app.get("/search")
    def search():
        q = request.args.get("q", "").strip()[:100]
        out = []
        for name, nid in trie.autocomplete(q, 10):
            lat, lon = coords[nid]
            out.append({"id": nid, "name": name, "lat": lat, "lon": lon})
        return jsonify(out)

    @app.post("/route")
    def route():
        if snapper is None:
            return _error("گراف بارگذاری نشده است", 503)

        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return _error("بدنه‌ی درخواست باید JSON معتبر باشد", 400)

        try:
            s_lat = _num(data, "start_lat", -90, 90)
            s_lon = _num(data, "start_lon", -180, 180)
            e_lat = _num(data, "end_lat", -90, 90)
            e_lon = _num(data, "end_lon", -180, 180)
        except KeyError as exc:
            return _error(f"فیلد {exc.args[0]} ارسال نشده است", 400)
        except ValueError as exc:
            return _error(str(exc), 400)

        algo = data.get("algorithm", "astar")
        if algo not in algorithms:
            return _error("الگوریتم نامعتبر است", 400)

        src, d_src = snapper.snap(s_lat, s_lon)
        dst, d_dst = snapper.snap(e_lat, e_lon)
        if d_src > MAX_SNAP_M:
            return _error("مبدأ خارج از محدوده‌ی داده‌ی نقشه است", 400)
        if d_dst > MAX_SNAP_M:
            return _error("مقصد خارج از محدوده‌ی داده‌ی نقشه است", 400)
        if src == dst:
            return _error("مبدأ و مقصد به یک نقطه‌ی شبکه نگاشت شدند؛ نقاط را دورتر از هم انتخاب کنید", 400)

        t0 = time.perf_counter()
        path, dist, visited = algorithms[algo](graph, src, dst)
        ms = (time.perf_counter() - t0) * 1000
        if not path:
            return _error("مسیری بین مبدأ و مقصد وجود ندارد", 404)

        return jsonify(
            coordinates=[list(_latlon(graph, n)) for n in path],   # [[lat, lon], ...]
            distance_m=dist,
            algorithm=algo,
            visited_nodes=visited,
            time_ms=round(ms, 3),
        )

    @app.errorhandler(404)
    def _not_found(_):
        return _error("آدرس یافت نشد", 404)

    @app.errorhandler(405)
    def _bad_method(_):
        return _error("متد مجاز نیست", 405)

    @app.errorhandler(500)
    def _server_error(_):
        return _error("خطای داخلی سرور", 500)

    return app