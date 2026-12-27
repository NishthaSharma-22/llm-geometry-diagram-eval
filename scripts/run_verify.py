'''condition 3: retry every failing library diagram, using the checker's feedback'''

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from geostudy import config, llm, retry

STOP_AFTER_FAILURES = 5


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--models", nargs="+", default=None)
    parser.add_argument("--problems", nargs="+", default=None)
    args = parser.parse_args()

    bases = sorted(config.RAW_DIR.glob("library/*/*.txt"))
    jobs = [(b.stem, b.parent.name) for b in bases
            if (not args.models or b.parent.name in args.models)
            and (not args.problems or b.stem in args.problems)]
    print(f"{len(jobs)} diagrams to check")

    counts = {"done": 0, "skipped": 0, "no_base": 0, "failed": 0}
    in_a_row = 0
    for i, (pid, model) in enumerate(jobs, 1):
        try:
            status = retry.retry_one(pid, model)
            in_a_row = 0
        except llm.LLMError as e:
            status = "failed"
            in_a_row += 1
            print(f"   error: {e}")
            with open(config.RAW_DIR / "failures.log", "a", encoding="utf-8") as f:
                f.write(f"library_verify\t{model}\t{pid}\t{e}\n")
        counts[status] += 1
        print(f"[{i}/{len(jobs)}] {model} {pid}: {status}")
        if in_a_row >= STOP_AFTER_FAILURES:
            print("stopping: too many failures in a row, see failures.log")
            break
    print(counts)


if __name__ == "__main__":
    main()