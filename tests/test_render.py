import shutil
import pytest
from geostudy import render

needs_latex = pytest.mark.skipif(
    shutil.which("latex") is None or shutil.which("dvisvgm") is None,
    reason="latex and dvisvgm should be installed"
)

GOOD = r"""\begin{tikzpicture}
  \coordinate (A) at (0,3);
  \coordinate (B) at (0,0);
  \coordinate (C) at (4,0);
  \draw (A) -- (B) -- (C) -- cycle;
\end{tikzpicture}"""

BAD = r"\begin{tikzpicture}\draw (0,0) -- ;\end{tikzpicture}"

def test_wrap_contains_the_picture():
    assert "\\begin{document}" in render.wrap(GOOD)
    assert GOOD in render.wrap(GOOD)

@needs_latex
def test_good_tikz_makes_an_svg(tmp_path):
    result = render.render(GOOD, tmp_path, "good")
    assert result.ok
    assert result.svg_path.exists()

@needs_latex
def test_bad_tikz_is_reported_not_raised(tmp_path):
    result = render.render(BAD, tmp_path, "bad")
    assert not result.ok
    assert result.svg_path is None