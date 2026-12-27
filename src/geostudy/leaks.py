'''find answer leaks - if a diagram shows the ans the prob asks for'''

import re

UNIT = r"(sq)?(cm|mm|km|ft|feet|inches|in|m|units?)(\^2|\^3)?"

def normalize(text):
    t = text.lower().replace("$", "")
    t = re.sub(r"\\(?:text|textbf|mathrm|mathbf|mbox)\{([^{}]*)\}", r"\1", t)
    for _ in range(3):                                  # \frac{a}{b} -> a/b (also nested)
        t = re.sub(r"\\d?frac\{([^{}]*)\}\{([^{}]*)\}", r"\1/\2", t)
    t = re.sub(r"\\sqrt\{([^{}]*)\}", "√\\1", t)
    t = re.sub(r"\\sqrt\s*([0-9a-z])", "√\\1", t)
    t = re.sub(r"sqrt\(([^()]*)\)", "√\\1", t)
    t = t.replace("\\pi", "π")
    t = re.sub(r"(?<![a-z])pi(?![a-z])", "π", t)
    t = re.sub(r"\^\{?\\circ\}?|\\circ|°|degrees?|deg\b", "", t)
    t = t.replace("\\cdot", "*").replace("\\times", "*")
    t = re.sub(r"\\(left|right)|\\[,;!: ]|~", "", t)
    t = re.sub(r"[{}\s]", "", t)
    t = re.sub(r"(?<=[\d)π])" + UNIT + "$", "", t)
    return t


def _balanced(s, i, open_ch, close_ch):
    depth = 0
    for j in range(i, len(s)):
        if s[j] == open_ch:
            depth += 1
        elif s[j] == close_ch:
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
    return None


def label_texts(tikz):
    texts = []
    for m in re.finditer(r"node\b", tikz):
        i = m.end()
        while i < len(tikz):
            while i < len(tikz) and tikz[i].isspace():
                i += 1
            if tikz.startswith("at", i) and not tikz[i + 2:i + 3].isalnum():
                i += 2
            elif i < len(tikz) and tikz[i] == "[":
                got = _balanced(tikz, i, "[", "]")
                if not got:
                    break
                i = got[1]
            elif i < len(tikz) and tikz[i] == "(":
                got = _balanced(tikz, i, "(", ")")
                if not got:
                    break
                i = got[1]
            elif i < len(tikz) and tikz[i] == "{":
                got = _balanced(tikz, i, "{", "}")
                if got:
                    texts.append(got[0])
                break
            else:
                break
    texts += re.findall(r'"([^"]*)"', tikz)
    return texts


def is_leak(label, forbidden):
    a = normalize(label)
    for bad in forbidden:
        b = normalize(bad)
        if a == b or ("=" in a and "=" not in b and a.split("=")[-1] == b):
            return True
    return False


def find_leaks(tikz, forbidden):
    found = []
    for text in label_texts(tikz):
        for bad in forbidden:
            if is_leak(text, [bad]) and bad not in found:
                found.append(bad)
    return found