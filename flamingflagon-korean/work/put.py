# 사용: python3 put.py b001  < 번역(줄번호<TAB>한국어)   → ko/b001.tsv (해시 키)
# 번역을 안 준 줄은 사전(auto)으로 채워 보고, 그래도 없으면 빠진 줄 번호를 알려 준다.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from auto import auto
b = sys.argv[1]
W = os.path.dirname(os.path.abspath(__file__))
rows = [l.rstrip("\n").split("\t", 1) for l in open(os.path.join(W, "batches", b + ".tsv"), encoding="utf-8")]
given = {}
for l in sys.stdin.read().split("\n"):
    if "\t" in l:
        n, v = l.split("\t", 1)
        given[int(n)] = v
out, missing = [], []
for i, (h, t) in enumerate(rows, 1):
    v = given.get(i) or auto(t)
    if v is None: missing.append(i); continue
    out.append(h + "\t" + v)
open(os.path.join(W, "ko", b + ".tsv"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print("저장 %d줄, 빠짐 %s" % (len(out), missing[:40] if missing else "없음"))
