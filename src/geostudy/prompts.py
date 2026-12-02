'''build the full prompt for a prob'''

from geostudy import config

TEMPLATE_FOR = {
    "plain": "plain",
    "library": "library",
    "library_verify": "library_verify",
}

def load_template(condition):
    name = TEMPLATE_FOR[condition]
    return (config.PROMPTS_DIR/ f"{name}.txt").read_text(encoding="utf-8")


def build_prompt(condition, problem_text):
    return load_template(condition).replace("{PROBLEM}", problem_text)