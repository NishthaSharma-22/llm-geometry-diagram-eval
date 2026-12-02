'''Project settings'''

import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT/".env")


DATA_DIR = ROOT / "data"
FACTS_DIR = DATA_DIR / "facts"
PROMPTS_DIR = ROOT / "prompts"
OUTPUT_DIR = ROOT / "outputs"

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

# todo later:
MODELS = []
TEMPERATURE = 0
CONDITIONS = ["plain", "library", "library_verify"]

TOLERANCES = {
    "length_ratio": 0.03,
    "angle_deg": 1.5,
    "collinear": 0.01,
    "parallel_deg": 1.5,
    "point_units": 0.1,
}