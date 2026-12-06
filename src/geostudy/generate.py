import json
from geostudy import config, llm, prompts

def generate_one(problem, model_key, condition, *, ask=llm.ask, out_dir=None):
    out_dir = out_dir if out_dir is not None else config.RAW_DIR
    folder = out_dir / condition / model_key
    txt_path = folder / f"{problem['id']}.txt"
    json_path = folder / f"{problem['id']}.json"
    
    if txt_path.exists():
        return "skipped"

    prompt = prompts.build_prompt(condition, problem["text"])
    model_id = config.MODELS[model_key]
    reply = ask(model_id, prompt)

    folder.mkdir(parents=True, exist_ok=True)
    meta = {
        "problem": problem["id"],
        "model": model_id,
        "condition": condition,
        "prompt": prompt,
        "prompt_tokens": reply.prompt_tokens,
        "completion_tokens": reply.completion_tokens,
    }
    json_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    txt_path.write_text(reply.text, encoding="utf-8")
    return "done"