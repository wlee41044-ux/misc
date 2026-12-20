#!/data/data/com.termux/files/usr/bin/bash
# 서고 한글패치(patch-seogo.pages.dev)에서 Flaming Flagon PC 패치(.exe)의 최신판을 받아 게임 폴더에 넣는다.
set -e
DL="${DL:-$HOME/storage/downloads}"
GAMEDIR=$(ls -d "$DL"/FlamingFlagon-*-pc 2>/dev/null | sort | tail -1)
[ -n "$GAMEDIR" ] || { echo "다운로드 폴더에 게임 폴더(FlamingFlagon-…-pc)가 없어요. 게임 ZIP부터 풀어 주세요."; exit 1; }
read -r NAME URL < <(curl -sfL https://patch-seogo.pages.dev/assets/js/data.js | python3 -c '
import sys, json, re
t = sys.stdin.read(); d = json.loads(t[t.index("{"):t.rindex("}")+1])
g = next(x for x in d["games"] if x["slug"] == "flamingflagon")
f = next(x for x in g["files"] if x["platform"] == "PC")
print(f["name"], re.search(r"/d/([\w-]+)", f["url"]).group(1))')
echo "받는 중: $NAME"
curl -sfL "https://drive.usercontent.google.com/download?id=$URL&export=download&confirm=t" -o "$GAMEDIR/$NAME"
echo "완료 → $GAMEDIR/$NAME"
echo "드로이드덱에서 이 exe 를 실행하면 패치가 적용돼요."
