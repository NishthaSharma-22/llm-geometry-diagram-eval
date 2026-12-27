import pytest

from geostudy import leaks


@pytest.mark.parametrize("label, forbidden", [
    ("$10$", "10"),
    ("10 cm", "10"),
    ("$115^\\circ$", "115"),
    ("$115°$", "115"),
    ("$x = 20$", "x=20"),
    ("$AC = 10$", "10"),
    ("$16\\pi$", "16π"),
    ("$16 \\pi - 32$", "16π-32"),
    ("$50\\sqrt{2}$", "50√2"),
    ("$\\frac{15}{2}$", "15/2"),
    ("4.5 pi", "4.5π"),
    ("25\\text{ cm}^2", "25"),
])
def test_these_labels_are_leaks(label, forbidden):
    assert leaks.is_leak(label, [forbidden])


@pytest.mark.parametrize("label, forbidden", [
    ("$5x - 20$", "20"),
    ("$3x + 40$", "40"),
    ("$x$", "20"),
    ("$?$", "10"),
    ("$110$", "10"),
    ("$A$", "10"),
])
def test_these_labels_are_not_leaks(label, forbidden):
    assert not leaks.is_leak(label, [forbidden])


def test_label_texts_finds_nodes_and_quotes():
    tikz = r"""\begin{tikzpicture}
    \node[above] at (1,2) {$\frac{3}{2}$};
    \draw (0,0) -- (1,1) node[midway, left] {$6$};
    \node (n) at (2,2) [right] {$x$};
    pic["$40^\circ$", draw] {angle = A--B--C};
    \end{tikzpicture}"""
    texts = leaks.label_texts(tikz)
    assert r"$\frac{3}{2}$" in texts
    assert "$6$" in texts
    assert "$x$" in texts
    assert r"$40^\circ$" in texts


def test_find_leaks_returns_the_forbidden_values_shown():
    tikz = r"\begin{tikzpicture}\node at (0,0) {$AC = 10$};\node at (1,1) {$6$};\end{tikzpicture}"
    assert leaks.find_leaks(tikz, ["10", "0.8"]) == ["10"]