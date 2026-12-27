'''condition 3: send a failing diagram back to the model with the checker's complaints'''

import json

from geostudy import config, evaluate, feedback, llm


def retry_one(pid, model_key, *, raw_dir=None, facts_dir=None, ask=llm.ask, max_retries=None):
    raw_dir = raw_dir if raw_dir is not None else config.RAW_DIR
    facts_dir = facts_dir if facts_dir is not None else config.FACTS_DIR
    max_retries = max_retries if max_retries is not None else config.MAX_RETRIES

    base_txt = raw_dir / "library" / model_key / f"{pid}.txt"
    out_dir = raw_dir / "library_verify" / model_key
    if (out_dir / f"{pid}.txt").exists():
        return "skipped"
    if not base_txt.exists():
        return "no_base"

    key = json.loads((facts_dir / f"{pid}.json").read_text(encoding="utf-8"))
    base_meta = json.loads(base_txt.with_suffix(".json").read_text(encoding="utf-8"))

    # attempt 0 is the saved library reply: no new model call
    reply = base_txt.read_text(encoding="utf-8")
    row = evaluate.evaluate_reply(key, reply)
    history = [{"role": "user", "content": base_meta["prompt"]},
               {"role": "assistant", "content": reply}]
    attempts = [{"reply": reply, "feedback": row["feedback"], "prompt_tokens": 0, "completion_tokens": 0}]
    tokens_in = tokens_out = 0

    for _ in range(max_retries):
        if not row["feedback"]:
            break
        message = feedback.retry_prompt(row["feedback"])
        answer = ask(config.MODELS[model_key], message, history=history)
        history += [{"role": "user", "content": message}, {"role": "assistant", "content": answer.text}]
        reply = answer.text
        row = evaluate.evaluate_reply(key, reply)
        tokens_in += answer.prompt_tokens
        tokens_out += answer.completion_tokens
        attempts.append({"reply": reply, "feedback": row["feedback"],
                         "prompt_tokens": answer.prompt_tokens,
                         "completion_tokens": answer.completion_tokens})

    meta = {
        "problem": pid,
        "model": config.MODELS[model_key],
        "condition": "library_verify",
        "retries": len(attempts) - 1,
        "clean_at_end": not row["feedback"],
        "prompt_tokens": tokens_in,          # retries only; attempt 0 is the saved library reply
        "completion_tokens": tokens_out,
        "attempts": attempts,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{pid}.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    (out_dir / f"{pid}.txt").write_text(reply, encoding="utf-8")     # last: the "finished" marker
    return "done"