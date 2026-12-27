'''evaluate every saved reply, write the results table, summarise it'''

import csv
import json

from geostudy import evaluate

FIELDS = ["condition", "model", "problem", "has_tikz", "points_ok", "facts_passed",
          "facts_total", "all_facts", "failed_facts", "leaked", "rendered",
          "retries",
          "prompt_tokens", "completion_tokens"]


def evaluate_folder(raw_dir, facts_dir, *, render_root=None):
    '''one row per saved reply: raw_dir/<condition>/<model>/<problem>.txt'''
    rows = []
    for txt in sorted(raw_dir.glob("*/*/*.txt")):
        condition, model, pid = txt.parent.parent.name, txt.parent.name, txt.stem
        key = json.loads((facts_dir / f"{pid}.json").read_text(encoding="utf-8"))
        render_dir = render_root / condition / model if render_root is not None else None
        row = evaluate.evaluate_reply(key, txt.read_text(encoding="utf-8"),
                                      render_dir=render_dir, name=pid)
        meta_path = txt.with_suffix(".json")
        meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
        row.update(condition=condition, model=model,
                   retries=meta.get("retries", 0),
                   prompt_tokens=meta.get("prompt_tokens", 0),
                   completion_tokens=meta.get("completion_tokens", 0))
        rows.append(row)
    return rows


def write_csv(rows, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            out = dict(row)
            out["failed_facts"] = ";".join(row["failed_facts"])
            out["leaked"] = ";".join(row["leaked"])
            writer.writerow(out)


def summarize(rows):
    '''per (condition, model): how many replies, and what share did each thing'''
    groups = {}
    for row in rows:
        groups.setdefault((row["condition"], row["model"]), []).append(row)
    summary = []
    for (condition, model), rs in sorted(groups.items()):
        n = len(rs)
        summary.append({
            "condition": condition,
            "model": model,
            "n": n,
            "has_tikz": sum(r["has_tikz"] for r in rs) / n,
            "points_ok": sum(r["points_ok"] for r in rs) / n,
            "all_facts": sum(r["all_facts"] for r in rs) / n,
            "leaked": sum(bool(r["leaked"]) for r in rs) / n,
            "rendered": sum(r["rendered"] is True for r in rs) / n,
        })
    return summary