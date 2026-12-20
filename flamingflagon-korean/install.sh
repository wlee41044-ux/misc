#!/data/data/com.termux/files/usr/bin/bash
# 불꽃 술잔(Flaming Flagon) 한글 패치 — Termux 한 줄 설치
#   curl -sL https://raw.githubusercontent.com/wlee41044-ux/misc/main/flamingflagon-korean/install.sh | bash
# 다운로드 폴더에 게임 ZIP(FlamingFlagon-…-pc.zip)만 있으면 된다. 다시 실행하면 최신 번역으로 바뀜.
set -e
DL="$HOME/storage/downloads"
if [ ! -d "$DL" ]; then
  echo "저장소 접근 권한이 필요해요. 뜨는 창에서 '허용'을 누른 뒤 이 명령을 다시 실행해 주세요."
  termux-setup-storage; exit 1
fi
for p in unzip curl tar; do command -v $p >/dev/null || pkg install -y $p; done

GAMEDIR=$(ls -d "$DL"/FlamingFlagon-*-pc 2>/dev/null | sort | tail -1)
if [ -z "$GAMEDIR" ] || [ ! -d "$GAMEDIR/game" ]; then
  GAMEZIP=$(ls "$DL"/FlamingFlagon-*-pc.zip 2>/dev/null | sort | tail -1)
  [ -n "$GAMEZIP" ] || { echo "다운로드 폴더에 게임 ZIP(FlamingFlagon-…-pc.zip)이 없어요."; exit 1; }
  echo "게임 압축 푸는 중… (800MB 정도라 몇 분 걸려요)"
  unzip -q -o "$GAMEZIP" -d "$DL"
  GAMEDIR="$DL/$(basename "$GAMEZIP" .zip)"
fi
[ -d "$GAMEDIR/game" ] || { echo "$GAMEDIR/game 폴더를 못 찾았어요."; exit 1; }

echo "최신 한글 패치 받는 중…"
TMP=$(mktemp -d)
curl -sfL https://codeload.github.com/wlee41044-ux/misc/tar.gz/main | tar xz -C "$TMP" --wildcards '*/flamingflagon-korean/patch/*'
SRC=$(ls -d "$TMP"/*/flamingflagon-korean/patch/game)
rm -rf "$GAMEDIR/game/tl/korean"
cp -r "$SRC"/. "$GAMEDIR/game/"
find "$GAMEDIR/game" \( -name 'korean_patch.rpyc' -o -path '*/tl/korean/*.rpyc' \) -delete 2>/dev/null || true
rm -rf "$TMP"

echo
echo "완료! 게임 폴더: $GAMEDIR"
echo "  · 한글 번역 파일 $(find "$GAMEDIR/game/tl/korean" -name '*.rpy' | wc -l)개 적용"
echo "  · 실행: JoiPlay(렌파이 플러그인)나 드로이드덱에서 이 폴더의 FlamingFlagon.exe"
echo "  · 처음엔 한국어로 켜져요. 아니면 Prefs(환경설정) → Language → 한국어"
