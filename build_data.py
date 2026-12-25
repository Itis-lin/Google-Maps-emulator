"""ساخت گراف جاده‌های تهران و ذخیره در data/map.pkl (فقط یک بار لازم است).

مثال‌ها:
    python build_data.py                              # مرکز تهران، شعاع ۳۰۰۰ متر
    python build_data.py --radius 2000                # منطقه‌ی کوچک‌تر
    python build_data.py --lat 35.6997 --lon 51.3380  # اطراف برج آزادی (تقریبی)

بعد از اجرا به total_nodes نگاه کنید: زیر حدود ۳۰ هزار مناسب است.
اگر بیشتر بود، --radius را کمتر کنید.
"""
import argparse
from pathlib import Path

from src.osm_parser import build_graph_from_point

# مرکز تقریبی تهران؛ مختصات‌ها را روی نقشه چک کنید
TEHRAN_CENTER = (35.6892, 51.3890)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lat", type=float, default=TEHRAN_CENTER[0])
    ap.add_argument("--lon", type=float, default=TEHRAN_CENTER[1])
    ap.add_argument("--radius", type=float, default=3000, help="نیم‌ضلع مربع، به متر")
    ap.add_argument("--out", default="data/map.pkl")
    args = ap.parse_args()

    print(f"Downloading roads around ({args.lat}, {args.lon}), half-size {args.radius:.0f} m ...")
    graph, _ = build_graph_from_point((args.lat, args.lon), args.radius)

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    graph.save_pickle(args.out)
    print(graph.get_stats())
    print(f"Saved to {args.out}")


if __name__ == "__main__":
    main()