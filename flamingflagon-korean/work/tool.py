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

def ordered_texts():
    """플레이 순서에 가깝게: 화면 글자 → script → events … 같은 문장은 한 번만."""
    items = []
    for u in U:
        src = u.get("src") or ("", 0)
        key = (0 if u["kind"] == "str" and "common" not in u["tlfile"] else 1 if u["kind"] == "str" else 2,
               file_rank(src[0]), src[0] or "", src[1] or 0)
        lits = [u["old"]] if u["kind"] == "str" else [l for o in u["orig"] for l in LIT.findall(o)]
        items.append((key, lits))
    items.sort(key=lambda x: x[0])
    seen, out = set(), []
    for _, lits in items:
        for l in lits:
            if l not in seen:
                seen.add(l); out.append(l)
    return out

def load_ko():
    ko = {}
    for f in sorted(glob.glob(os.path.join(W, "ko", "*.tsv"))):
        b = os.path.basename(f)[:-4]
        src = dict(l.rstrip("\n").split("\t", 1) for l in open(os.path.join(W, "batches", b + ".tsv"), encoding="utf-8") if "\t" in l)
        for l in open(f, encoding="utf-8"):
            if "\t" not in l: continue
            k, v = l.rstrip("\n").split("\t", 1)
            if k in src: ko['"' + src[k] + '"'] = v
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
    os.makedirs(os.path.join(W, "batches"), exist_ok=True)
    texts = ordered_texts()
    for i in range(0, len(texts), n):
        with open(os.path.join(W, "batches", "%03d.tsv" % (i // n + 1)), "w", encoding="utf-8") as f:
            for j, t in enumerate(texts[i:i + n]):
                f.write("%d\t%s\n" % (i + j, t[1:-1]))
    print("문장", len(texts), "묶음", (len(texts) + n - 1) // n)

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
