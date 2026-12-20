# 모든 언어 tl 파일을 합쳐서 번역 단위 목록(units.json)을 만든다.
import re, glob, json, os, collections
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src", "rpa", "resource1.rpa")
langs = ["simplified_chinese","japanese","italian","spanish","french","hungarian","vietnamese","brazilian_portuguese","russian"]
says = collections.OrderedDict()   # id -> dict
strs = collections.OrderedDict()   # old -> dict
BLOCK = r'^(# (game/[^\n]*):(\d+)\n)?translate {L} (\w+):\n(.*?)(?=^# game/|^translate |\Z)'
for L in langs:
    for f in sorted(glob.glob(f"{SRC}/tl/{L}/**/*.rpy", recursive=True)):
        rel = os.path.relpath(f, f"{SRC}/tl/{L}")
        t = open(f, encoding="utf-8-sig").read()
        for m in re.finditer(BLOCK.replace("{L}", L), t, re.S | re.M):
            _, srcfile, line, ident, body = m.groups()
            if ident == "strings":
                cur = None
                for l in body.split("\n"):
                    mm = re.match(r'\s*# (game/\S+):(\d+)', l)
                    if mm: cur = (mm.group(1), int(mm.group(2))); continue
                    mm = re.match(r'\s*old (".*")\s*$', l)
                    if mm:
                        old = mm.group(1)
                        if old not in strs:
                            strs[old] = {"kind": "str", "old": old, "tlfile": rel, "src": cur}
                continue
            if ident in ("python", "style"): continue
            if ident in says: continue
            lines = [l for l in body.split("\n") if l.strip()]
            orig = [l.strip()[2:] for l in lines if l.strip().startswith("# ")]
            if not orig: continue          # 원문 주석 없는 블록은 다른 언어에서 찾음
            says[ident] = {"kind": "say", "id": ident, "orig": orig, "tlfile": rel,
                           "src": (srcfile, int(line)) if srcfile else None}
# 원문 주석 없는 id 목록(어느 언어에도 원문이 없는 것) 확인
missing = set()
for L in langs:
    for f in glob.glob(f"{SRC}/tl/{L}/**/*.rpy", recursive=True):
        for i in re.findall(rf'^translate {L} (\w+):', open(f, encoding="utf-8-sig").read(), re.M):
            if i not in ("strings","python","style") and i not in says: missing.add(i)
units = list(says.values()) + list(strs.values())
json.dump(units, open(os.path.join(os.path.dirname(__file__), "units.json"), "w"), ensure_ascii=False, indent=0)
print("say", len(says), "strings", len(strs), "원문없음", len(missing))
print(collections.Counter(len(u["orig"]) for u in says.values()))

# 원문 주석 없는 블록: 블록 머리의 "# game/파일:줄" 로 영어 원본 대본에서 직접 가져옴
rec = 0
for L in langs:
    for f in glob.glob(f"{SRC}/tl/{L}/**/*.rpy", recursive=True):
        rel = os.path.relpath(f, f"{SRC}/tl/{L}")
        t = open(f, encoding="utf-8-sig").read()
        for m in re.finditer(rf'^# (game/\S+):(\d+)\ntranslate {L} (\w+):', t, re.M):
            sf, ln, i = m.group(1), int(m.group(2)), m.group(3)
            if i in missing and i not in says:
                p = os.path.join(SRC, sf[5:])
                if os.path.exists(p):
                    src_line = open(p, encoding="utf-8-sig").read().split("\n")[ln-1].strip()
                    says[i] = {"kind": "say", "id": i, "orig": [src_line], "tlfile": rel, "src": (sf, ln), "recovered": True}
                    rec += 1
units = list(says.values()) + list(strs.values())
json.dump(units, open(os.path.join(os.path.dirname(__file__), "units.json"), "w"), ensure_ascii=False, indent=0)
print("복구", rec, "최종 say", len(says))
print([u["orig"] for u in says.values() if u.get("recovered")][:5])
