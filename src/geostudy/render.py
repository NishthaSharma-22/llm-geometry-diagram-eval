'''compile tikz code to dvi with latex and then convert to svg w/ dvisvgm'''

import subprocess
from pathlib import Path
from typing import NamedTuple, Optional

PREAMBLE = r"""\documentclass[tikz,border=5pt]{standalone}
\usepackage{amsmath}
\usetikzlibrary{calc,angles,quotes,arrows.meta,positioning}
\begin{document}
"""
POSTAMBLE = "\n\\end{document}\n"

class Render(NamedTuple):
    ok: bool
    svg_path: Optional[Path]
    log: str

def wrap(tikz):
    '''put the model's tikzpicturfes inside a complete latex document'''
    return PREAMBLE + tikz + POSTAMBLE

def render(tikz, out_dir, name, timeout=60):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir/f"{name}.tex").write_text(wrap(tikz), encoding="utf-8")

    try:
        latex = subprocess.run(
            ["latex", "-interaction=nonstopmode", "-halt-on-error", f"{name}.tex"],
            cwd = out_dir, capture_output=True, text=True, timeout=timeout,
        )

    except subprocess.TimeoutExpired:
        return Render(False, None, "latex timed out")
    if latex.returncode != 0 or not (out_dir / f"{name}.dvi").exists():
        return Render(False, None, latex.stdout[-2000:])

    try:
        svg = subprocess.run(
            ["dvisvgm", f"{name}.dvi", "-o", f"{name}.svg"],
            cwd = out_dir, capture_output=True, text=True, timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return Render(False, None, "dvisvgm timed out")
    if svg.returncode != 0 or not (out_dir / f"{name}.svg").exists():
        return Render(False, None, svg.stderr[-2000:])

    for ext in (".aux", ".dvi", ".log"):
        (out_dir/f"{name}{ext}").unlink(missing_ok=True)

    return Render(True, out_dir/ f"{name}.svg", "")



