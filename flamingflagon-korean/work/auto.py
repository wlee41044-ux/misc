# 태그 사이 글자가 모두 사전에 있으면 자동 번역
import re, json, os
W = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(W, "phrases.json"), encoding="utf-8"))
def auto(s):
    parts = re.split(r'(\{[^{}]*\}|\[[^\[\]]*\]|\\n)', s)
    out = []
    for p in parts:
        if p == "" or re.fullmatch(r'\{[^{}]*\}|\[[^\[\]]*\]|\\n', p) or re.fullmatch(r'[\s\d/?&\-:.()]*', p):
            out.append(p); continue
        k = p.strip()
        if k not in D: return None
        out.append(p.replace(k, D[k]))
    return "".join(out)
