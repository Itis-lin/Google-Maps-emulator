"""نمودارهای گزارش (بخش ج): همه‌ی اعداد از اجرای واقعی همین فایل می‌آیند.

نمودار ۱: KD-Tree در برابر جستجوی خطی (۱٬۰۰۰ / ۱۰٬۰۰۰ / ۱۰۰٬۰۰۰ نقطه)
نمودار ۲: Dijkstra در برابر A* روی گراف واقعی (گره‌های بازدیدشده و زمان اجرا)

اجرا (از ریشه‌ی پروژه):
    python visualize.py
    python visualize.py --pairs 50 --graph data/map.pkl
    python visualize.py --skip-kdtree        # فقط نمودار الگوریتم‌ها
    python visualize.py --skip-algos         # فقط نمودار KD-Tree

خروجی در پوشه‌ی report/ ذخیره می‌شود.
برچسب‌های نمودار عمداً انگلیسی‌اند، چون matplotlib متن فارسی را راست‌به‌چپ درست نمایش نمی‌دهد.
"""
import argparse
import json
import random
import statistics
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # بدون نیاز به پنجره؛ فقط فایل تصویر می‌سازد
import matplotlib.pyplot as plt  # noqa: E402

from kdtree import KDTree  # noqa: E402

REPORT_DIR = Path("report")
SEED = 42


# ---------------------------------------------------------------- KD-Tree ---
def _linear_nearest(points, qx, qy):
    best_id, best_d2 = None, float("inf")
    for x, y, nid in points:
        d2 = (x - qx) ** 2 + (y - qy) ** 2
        if d2 < best_d2:
            best_id, best_d2 = nid, d2
    return best_id


def bench_kdtree(sizes=(1_000, 10_000, 100_000), queries=200):
    rng = random.Random(SEED)
    rows = []
    for n in sizes:
        pts = [(rng.uniform(0, 10_000), rng.uniform(0, 10_000), i) for i in range(n)]

        t0 = time.perf_counter()
        tree = KDTree(pts)
        build_ms = (time.perf_counter() - t0) * 1000

        qs = [(rng.uniform(0, 10_000), rng.uniform(0, 10_000)) for _ in range(queries)]

        t0 = time.perf_counter()
        kd_res = [tree.nearest(qx, qy)[0] for qx, qy in qs]
        kd_ms = (time.perf_counter() - t0) * 1000 / queries

        # جستجوی خطی روی نقاط بزرگ کند است؛ تعداد پرسش را کم می‌کنیم
        q_lin = max(10, min(queries, 2_000_000 // n))
        t0 = time.perf_counter()
        lin_res = [_linear_nearest(pts, qx, qy) for qx, qy in qs[:q_lin]]
        lin_ms = (time.perf_counter() - t0) * 1000 / q_lin

        # هر دو روش باید جواب یکسان بدهند
        assert kd_res[:q_lin] == lin_res, "KD-Tree and linear search disagree!"

        rows.append({"n": n, "build_ms": build_ms, "kdtree_ms": kd_ms,
                     "linear_ms": lin_ms, "speedup": lin_ms / kd_ms})
        print(f"[kdtree] n={n:>7}  build={build_ms:8.1f} ms  "
              f"kd={kd_ms:8.4f} ms/query  linear={lin_ms:8.4f} ms/query  "
              f"speedup={lin_ms / kd_ms:6.1f}x")
    return rows


def plot_kdtree(rows, out):
    labels = [f"{r['n']:,}" for r in rows]
    xs = range(len(rows))
    w = 0.38
    fig, ax = plt.subplots(figsize=(8, 5))
    b1 = ax.bar([x - w / 2 for x in xs], [r["linear_ms"] for r in rows], w,
                label="Linear search  O(n)", color="#e57373")
    b2 = ax.bar([x + w / 2 for x in xs], [r["kdtree_ms"] for r in rows], w,
                label="KD-Tree  O(log n) avg", color="#4da3e8")
    ax.set_yscale("log")
    ax.set_xticks(list(xs))
    ax.set_xticklabels(labels)
    ax.set_xlabel("Number of points")
    ax.set_ylabel("Time per nearest-neighbour query (ms, log scale)")
    ax.set_title("Nearest-neighbour query: KD-Tree vs linear search")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    for rect, r in zip(b2, rows):
        ax.annotate(f"{r['speedup']:.0f}x faster",
                    (rect.get_x() + rect.get_width() / 2, rect.get_height()),
                    ha="center", va="bottom", fontsize=9, xytext=(0, 3),
                    textcoords="offset points")
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)


# ------------------------------------------------------- Dijkstra vs A* ---
def bench_algorithms(graph_path, pairs=30, repeats=3):
    from src.astar import astar
    from src.dijkstra import dijkstra
    from src.graph import Graph

    graph = Graph.load_pickle(graph_path)
    ids = list(graph.nodes)
    rng = random.Random(SEED)

    results = {"dijkstra": {"visited": [], "ms": []}, "astar": {"visited": [], "ms": []}}
    used, tries = 0, 0
    while used < pairs and tries < pairs * 20:
        tries += 1
        s, g = rng.sample(ids, 2)
        p_d, dist_d, vis_d = dijkstra(graph, s, g)
        if not p_d:
            continue                              # مسیری وجود ندارد
        p_a, dist_a, vis_a = astar(graph, s, g)
        assert abs(dist_d - dist_a) < 1e-6, f"Different distances for {s}->{g}"

        for name, fn, vis in (("dijkstra", dijkstra, vis_d), ("astar", astar, vis_a)):
            times = []
            for _ in range(repeats):
                t0 = time.perf_counter()
                fn(graph, s, g)
                times.append((time.perf_counter() - t0) * 1000)
            results[name]["visited"].append(vis)
            results[name]["ms"].append(min(times))
        used += 1

    if used == 0:
        raise RuntimeError("No reachable node pair found in the graph.")

    summary = {}
    for name, r in results.items():
        summary[name] = {
            "pairs": used,
            "visited_mean": statistics.mean(r["visited"]),
            "visited_median": statistics.median(r["visited"]),
            "ms_mean": statistics.mean(r["ms"]),
            "ms_median": statistics.median(r["ms"]),
        }
        print(f"[algos] {name:<9} pairs={used}  visited mean={summary[name]['visited_mean']:8.1f}  "
              f"time mean={summary[name]['ms_mean']:8.3f} ms")
    ratio = summary["dijkstra"]["visited_mean"] / summary["astar"]["visited_mean"]
    print(f"[algos] A* visited {ratio:.2f}x fewer nodes than Dijkstra (same distances verified)")
    summary["graph_stats"] = graph.get_stats()
    return summary


def plot_algorithms(summary, out):
    names = ["Dijkstra", "A*"]
    keys = ["dijkstra", "astar"]
    colors = ["#e57373", "#4da3e8"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
    for ax, metric, title, unit in (
        (axes[0], "visited_mean", "Visited nodes (mean)", "nodes"),
        (axes[1], "ms_mean", "Running time (mean)", "ms"),
    ):
        vals = [summary[k][metric] for k in keys]
        bars = ax.bar(names, vals, color=colors)
        ax.set_title(title)
        ax.set_ylabel(unit)
        ax.grid(axis="y", alpha=0.3)
        for b, v in zip(bars, vals):
            ax.annotate(f"{v:.1f}", (b.get_x() + b.get_width() / 2, v),
                        ha="center", va="bottom", fontsize=9, xytext=(0, 3),
                        textcoords="offset points")
    n = summary["dijkstra"]["pairs"]
    fig.suptitle(f"Dijkstra vs A*  ({n} random origin/destination pairs)")
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)


# ------------------------------------------------------------------ main ---
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--graph", default="data/map.pkl", help="path to the pickled graph")
    ap.add_argument("--pairs", type=int, default=30, help="random node pairs for Dijkstra/A*")
    ap.add_argument("--skip-kdtree", action="store_true")
    ap.add_argument("--skip-algos", action="store_true")
    args = ap.parse_args()

    REPORT_DIR.mkdir(exist_ok=True)
    all_results = {}

    if not args.skip_kdtree:
        rows = bench_kdtree()
        plot_kdtree(rows, REPORT_DIR / "kdtree_vs_linear.png")
        all_results["kdtree"] = rows

    if not args.skip_algos:
        if not Path(args.graph).exists():
            print(f"Graph file not found: {args.graph}  (run build_data.py first)")
        else:
            summary = bench_algorithms(args.graph, args.pairs)
            plot_algorithms(summary, REPORT_DIR / "dijkstra_vs_astar.png")
            all_results["algorithms"] = summary

    out_json = REPORT_DIR / "benchmark_results.json"
    out_json.write_text(json.dumps(all_results, indent=2), encoding="utf-8")
    print(f"\nSaved charts and {out_json} in '{REPORT_DIR}/'")


if __name__ == "__main__":
    main()