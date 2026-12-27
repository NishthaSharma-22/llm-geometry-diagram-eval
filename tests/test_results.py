import csv
import json

from geostudy import config, results

GOOD = r"""```latex
\begin{tikzpicture}
\coordinate (A) at (0,3);
\coordinate (B) at (0,0);
\coordinate (C) at (4,0);
\draw (A) -- (B) -- (C) -- cycle;
\end{tikzpicture}
```"""


def make_raw(tmp_path):
    good = tmp_path / "plain" / "gpt"
    good.mkdir(parents=True)
    (good / "G5.1.txt").write_text(GOOD, encoding="utf-8")
    (good / "G5.1.json").write_text(json.dumps({"prompt_tokens": 10, "completion_tokens": 20}), encoding="utf-8")
    bad = tmp_path / "plain" / "opus"
    bad.mkdir(parents=True)
    (bad / "G5.1.txt").write_text("Sorry, I can't draw that.", encoding="utf-8")
    (tmp_path / "failures.log").write_text("plain\tgemini\tG5.1\tboom\n", encoding="utf-8")
    return tmp_path


def test_evaluate_folder_one_row_per_reply_and_ignores_the_log(tmp_path):
    rows = results.evaluate_folder(make_raw(tmp_path), config.FACTS_DIR)
    assert len(rows) == 2
    by_model = {r["model"]: r for r in rows}
    assert by_model["gpt"]["all_facts"] and by_model["gpt"]["prompt_tokens"] == 10
    assert not by_model["opus"]["has_tikz"] and by_model["opus"]["completion_tokens"] == 0
    assert by_model["gpt"]["condition"] == "plain"


def test_write_csv_has_header_and_one_line_per_row(tmp_path):
    rows = results.evaluate_folder(make_raw(tmp_path / "raw"), config.FACTS_DIR)
    out = tmp_path / "out" / "results.csv"
    results.write_csv(rows, out)
    lines = list(csv.DictReader(open(out, encoding="utf-8")))
    assert len(lines) == 2
    assert set(lines[0]) == set(results.FIELDS)


def test_summarize_gives_shares_per_condition_and_model(tmp_path):
    rows = results.evaluate_folder(make_raw(tmp_path), config.FACTS_DIR)
    summary = {(s["condition"], s["model"]): s for s in results.summarize(rows)}
    assert summary[("plain", "gpt")]["all_facts"] == 1.0
    assert summary[("plain", "opus")]["all_facts"] == 0.0
    assert summary[("plain", "opus")]["n"] == 1

def test_retries_column_comes_from_the_json(tmp_path):
    folder = tmp_path / "library_verify" / "gpt"
    folder.mkdir(parents=True)
    (folder / "G5.1.txt").write_text(
        "\\begin{tikzpicture}\n\\coordinate (A) at (0,3);\n\\coordinate (B) at (0,0);\n\\coordinate (C) at (4,0);\n\\end{tikzpicture}",
        encoding="utf-8")
    (folder / "G5.1.json").write_text(json.dumps({"retries": 2, "prompt_tokens": 5, "completion_tokens": 9}), encoding="utf-8")
    rows = results.evaluate_folder(tmp_path, config.FACTS_DIR)
    assert rows[0]["retries"] == 2 and rows[0]["completion_tokens"] == 9