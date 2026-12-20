#!/usr/bin/env python3
# 사용: tool.py export | build | stats
import json, re, os, sys, glob, collections, shutil
W = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(W, "src", "rpa", "resource1.rpa")  # 게임에서 뽑은 대본(저장소에는 안 올림)
LIT = re.compile(r'"(?:[^"\\]|\\.)*"')
U = [u for u in json.load(open(os.path.join(W, "units.json")))
     if u["kind"] == "str" or all(LIT.search(o) for o in u["orig"])]

def file_rank(path):
    p = (path or "").replace("game/", "")
    order = ["script.rpy", "screens.rpy", "scripts/events.rpy", "scripts/events2.rpy", "scripts/events3.rpy"]
    return order.index(p) if p in order else 10

_SRC_CACHE = {}
def true_line(u):
    """영어 원본 대본에서 이 대사가 실제로 있는 줄 번호 (장면 순서대로 번역하려고)."""
    src = u.get("src") or ("", 0)
    p = os.path.join(SRC, (src[0] or "")[5:])
    if p not in _SRC_CACHE:
        _SRC_CACHE[p] = open(p, encoding="utf-8-sig").read().split("\n") if os.path.isfile(p) else []
    lines = _SRC_CACHE[p]
    o = u["orig"][0].strip() if u["kind"] == "say" else None
    if o:
        for i, l in enumerate(lines):
            if l.strip() == o: return i + 1
    return src[1] or 0

def ordered_texts():
    """플레이 순서에 가깝게: 화면 글자 → script → events … 같은 문장은 한 번만."""
    items = []
    for u in U:
        src = u.get("src") or ("", 0)
        key = (0 if u["kind"] == "str" and "common" not in u["tlfile"] else 1 if u["kind"] == "str" else 2,
               file_rank(src[0]), src[0] or "", true_line(u))
        lits = [u["old"]] if u["kind"] == "str" else [l for o in u["orig"] for l in LIT.findall(o)]
        items.append((key, lits))
    items.sort(key=lambda x: x[0])
    seen, out = set(), []
    for _, lits in items:
        for l in lits:
            if l not in seen:
                seen.add(l); out.append(l)
    return out

import hashlib
def H(text):  # 영어 원문 대신 해시로 번역을 저장 (저장소에 원문을 안 올리려고)
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:12]

def load_ko():
    by_hash = {}
    for f in sorted(glob.glob(os.path.join(W, "ko", "*.tsv"))):
        for l in open(f, encoding="utf-8"):
            if "\t" in l:
                k, v = l.rstrip("\n").split("\t", 1)
                by_hash[k] = v
    ko = {}
    for t in ordered_texts():
        h = H(t[1:-1])
        if h in by_hash: ko[t] = by_hash[h]
    return ko

TAG = re.compile(r'\{[^{}]*\}|\[[^\[\]]*\]')
def check(en, ko):
    norm = lambda s: sorted(t.replace("NanumGothic", "GlowSans") for t in TAG.findall(s) if not t.startswith("{font"))
    errs = []
    if norm(en) != norm(ko): errs.append("태그/변수 불일치")
    if re.search(r'(?<!\\)"', ko): errs.append("따옴표 이스케이프 안 됨")
    if ko.endswith("\\") and not ko.endswith("\\\\"): errs.append("끝 역슬래시")
    return errs

def export(n=300):
    """아직 번역 안 된 문장만 장면 순서대로 묶음 파일로 (키 = 해시)."""
    import shutil as _sh
    d = os.path.join(W, "batches"); _sh.rmtree(d, ignore_errors=True); os.makedirs(d)
    ko = load_ko()
    todo = [t for t in ordered_texts() if t not in ko]
    for i in range(0, len(todo), n):
        with open(os.path.join(d, "b%03d.tsv" % (i // n + 1)), "w", encoding="utf-8") as f:
            for t in todo[i:i + n]:
                f.write("%s\t%s\n" % (H(t[1:-1]), t[1:-1]))
    print("남은 문장", len(todo), "묶음", (len(todo) + n - 1) // n)

def build(out):
    ko = load_ko()
    bad = {k: check(k[1:-1], v) for k, v in ko.items()}
    bad = {k: e for k, e in bad.items() if e}
    for k, e in list(bad.items())[:20]: print("  제외:", e, k[:80])
    good = {k: v for k, v in ko.items() if k not in bad}
    tl = os.path.join(out, "game", "tl", "korean")
    if os.path.exists(os.path.join(out, "game")): shutil.rmtree(os.path.join(out, "game"))
    os.makedirs(tl)
    files = collections.defaultdict(list)
    nsay = nstr = 0
    for u in U:
        if u["kind"] == "say":
            lits = [l for o in u["orig"] for l in LIT.findall(o)]
            if not good.get(lits[-1] if lits else None): continue   # 대사 본문이 번역된 것만
            body = []
            for o in u["orig"]:
                t = LIT.sub(lambda m: '"' + good[m.group(0)] + '"' if m.group(0) in good else m.group(0), o)
                body += ["    " + t]   # 영어 원문 주석은 넣지 않음 (배포용)
            hdr = ""
            files[u["tlfile"]].append("%stranslate korean %s:\n\n%s\n" % (hdr, u["id"], "\n".join(body)))
            nsay += 1
    strs = collections.defaultdict(list)
    for u in U:
        if u["kind"] == "str" and u["old"] in good:
            strs[u["tlfile"]].append("    old %s\n    new \"%s\"\n" % (u["old"], good[u["old"]].replace("GlowSans-", "GlowSans-")))
            nstr += 1
    for f, blocks in strs.items():
        files[f].append("translate korean strings:\n\n" + "\n".join(blocks))
    for f, blocks in files.items():
        p = os.path.join(tl, f); os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write("# 한국어 번역 (팬 번역)\n\n" + "\n".join(blocks))
    FONTS = {"NanumGothic-Regular.ttf": "PN_3Rfi-oW3hYwmKDpxS7F_z_g", "NanumGothic-Bold.ttf": "PN_oRfi-oW3hYwmKDpxS7F_LQv37zg",
             "NanumGothic-ExtraBold.ttf": "PN_oRfi-oW3hYwmKDpxS7F_LXv77zg"}
    import urllib.request
    for fn, key in FONTS.items():  # 나눔고딕(OFL) — 없으면 구글 폰트에서 받음
        cache = os.path.join(W, "fonts", fn)
        if not os.path.exists(cache):
            os.makedirs(os.path.dirname(cache), exist_ok=True)
            urllib.request.urlretrieve("https://fonts.gstatic.com/s/nanumgothic/v26/%s.ttf" % key, cache)
        shutil.copy(cache, os.path.join(out, "game", fn))
    for x in glob.glob(os.path.join(W, "extra", "*")):
        shutil.copy(x, os.path.join(out, "game", os.path.basename(x)))
    print("대사 %d / 화면글자 %d 적용, 검사 탈락 %d" % (nsay, nstr, len(bad)))

def stats():
    texts = ordered_texts(); ko = load_ko()
    print("번역 %d / %d (%.1f%%)" % (len(ko), len(texts), 100 * len(ko) / len(texts)))

if __name__ == "__main__":
    {"export": export, "stats": stats}.get(sys.argv[1], lambda: build(sys.argv[2] if len(sys.argv) > 2 else os.path.join(W, "..", "patch")))()
