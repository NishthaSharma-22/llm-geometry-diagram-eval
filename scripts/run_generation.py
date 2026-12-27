import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))

from geostudy import config, generate, llm

PROBLEMS_CSV = config.DATA_DIR / "problems_named.csv"
ID_COLUMN = "ID"
TEXT_COLUMN = "Problem (as a teacher would paste it)"
CONDITIONS_TO_RUN = ["plain", "library"]
STOP_AFTER_FAILURES = 5

def load_problems(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return [{"id": row[ID_COLUMN], "text": row[TEXT_COLUMN]} for row in csv.DictReader(f)]

def token_totals():
    '''add up tokens per model from every saved .json'''
    totals = {}
    for path in config.RAW_DIR.glob("*/*/*.json"):
        meta = json.loads(path.read_text(encoding="utf-8"))
        t = totals.setdefault(meta["model"], [0, 0])
        t[0] += meta["prompt_tokens"]
        t[1] += meta["completion_tokens"]
    return totals

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--models", nargs="+", default=list(config.MODELS))
    parser.add_argument("--conditions", nargs="+", default=CONDITIONS_TO_RUN)
    parser.add_argument("--problems", nargs="+", default=None, help="problem ids, e.g. G5.1 G1.2")
    parser.add_argument("--dry-run", action="store_true", help="list the jobs, call nothing")
    args = parser.parse_args()

    problems = load_problems(PROBLEMS_CSV)
    if args.problems:
        problems = [p for p in problems if p["id"] in args.problems]

    jobs = [(p, m, c) for c in args.conditions for m in args.models for p in problems]
    print(f"{len(jobs)} jobs: {len(problems)} problems x {len(args.models)} models x {len(args.conditions)} conditions")
    if args.dry_run:
        return

    counts = {"done": 0, "skipped": 0, "failed": 0}
    in_a_row = 0
    config.RAW_DIR.mkdir(parents=True, exist_ok=True)
    for i, (p, m, c) in enumerate(jobs, 1):
        try:
            status = generate.generate_one(p, m, c)
            in_a_row = 0
        except llm.LLMError as e:
            status = "failed"
            in_a_row += 1
            print(f"   error: {e}")
            with open(config.RAW_DIR / "failures.log", "a", encoding="utf-8") as f:
                f.write(f"{c}\t{m}\t{p['id']}\t{e}\n")
        counts[status] += 1
        print(f"[{i}/{len(jobs)}] {c} {m} {p['id']}: {status}")
        if in_a_row >= STOP_AFTER_FAILURES:
            print(f"stopping: {in_a_row} failures in a row, see {config.RAW_DIR / 'failures.log'}")
            break

    print(counts)
    for model, (tin, tout) in token_totals().items():
        print(f"{model}: {tin} tokens in, {tout} tokens out (all runs so far)")

if __name__ == "__main__":
    main()