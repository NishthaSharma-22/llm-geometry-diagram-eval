from geostudy import extract

def test_extracts_simple_points():
    tikz = r"""
    \begin{tikzpicture}
      \coordinate (A) at (0,3);
      \coordinate (B) at (0,0);
      \coordinate (C) at (4,0);
    \end{tikzpicture}
    """
    assert extract.extract_pts(tikz) == {"A": (0.0, 3.0), "B": (0.0, 0.0), "C": (4.0, 0.0)}

def test_handles_spaces_negatives_and_decimals():
    tikz = r"\coordinate(P) at ( -1.5 , 2 );"
    assert extract.extract_pts(tikz) == {"P": (-1.5, 2.0)}


def test_ignores_lines_that_are_not_coordinates():
    tikz = r"\draw (0,0) -- (1,1); \node at (2,2) {hi};"
    assert extract.extract_pts(tikz) == {}


def test_calculated_coordinate_is_not_extracted():
    tikz = r"\coordinate (C) at (2*cos(30), 2);"
    assert extract.extract_pts(tikz) == {} 

def test_get_tikz_strips_fence_and_chatter():
    reply = "Here you go:\n```latex\n\\begin{tikzpicture}\n\\draw (0,0)--(1,1);\n\\end{tikzpicture}\n```\nHope it helps!"
    assert extract.get_tikz(reply).startswith("\\begin{tikzpicture}")
    assert extract.get_tikz(reply).endswith("\\end{tikzpicture}")

def test_get_tikz_returns_none_when_missing():
    assert extract.get_tikz("sorry, that cant be drawn") is None


    
