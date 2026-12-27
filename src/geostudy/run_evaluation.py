import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from geostudy import config, results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--render", action="store_true",
                        help="also compile every diagram to SVG (slow: about 1-2 s each)")
    args = parser.parse_args()

    render_root = config.OUTPUT_DIR / "svg" if args.render else None
    rows = results.evaluate_folder(config.RAW_DIR, config.FACTS_DIR, render_root=render_root)
    out = config.OUTPUT_DIR / "results" / "results.csv"
    results.write_csv(rows, out)
    print(f"{len(rows)} replies evaluated -> {out}")

    print(f"{'condition':<16}{'model':<10}{'n':>4}{'tikz':>7}{'points':>8}{'facts':>7}{'leak':>6}{'render':>8}")
    for s in results.summarize(rows):
        print(f"{s['condition']:<16}{s['model']:<10}{s['n']:>4}"
              f"{s['has_tikz']:>7.0%}{s['points_ok']:>8.0%}{s['all_facts']:>7.0%}"
              f"{s['leaked']:>6.0%}{s['rendered']:>8.0%}")


if __name__ == "__main__":
    main()