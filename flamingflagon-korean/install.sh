#!/data/data/com.termux/files/usr/bin/bash
# 불꽃 술잔(Flaming Flagon) 한글 패치 — Termux 한 줄 설치
#   curl -sL https://raw.githubusercontent.com/wlee41044-ux/misc/main/flamingflagon-korean/install.sh | bash
# 게임이 번역 기준 버전보다 낮으면 itch.io 페이지를 열어 주고, 새 ZIP이 받아지면 알아서 이어 간다.
# 다시 실행하면 최신 번역으로 바뀜.
set -e
DL="$HOME/storage/downloads"
if [ ! -d "$DL" ]; then
  echo "저장소 접근 권한이 필요해요. 뜨는 창에서 '허용'을 누른 뒤 이 명령을 다시 실행해 주세요."
  termux-setup-storage; exit 1
fi
for p in unzip curl tar; do command -v $p >/dev/null || pkg install -y $p; done

PAGE="https://kulplant.itch.io/flaming-flagon"
WANT="1.12.0"   # 번역이 맞춰진 게임 버전
ver() { basename "$1" | sed -E 's/^FlamingFlagon-(.*)-pc(\.zip)?$/\1/'; }
newest() { ls -d "$DL"/FlamingFlagon-*-pc "$DL"/FlamingFlagon-*-pc.zip 2>/dev/null | while read f; do echo "$(ver "$f") $f"; done | sort -V | tail -1; }
older() { [ "$(printf '%s\n%s\n' "$1" "$2" | sort -V | head -1)" = "$1" ] && [ "$1" != "$2" ]; }

HAVE=$(newest | cut -d' ' -f1)
echo "가진 게임 버전: ${HAVE:-없음} (번역 기준: $WANT)"
if [ -z "$HAVE" ] || older "$HAVE" "$WANT"; then
  echo "게임을 $WANT 이상으로 업데이트해야 해요. itch.io 페이지를 열게요."
  echo "  → 'Download' 누르고 PC용 ZIP(FlamingFlagon-…-pc.zip)을 받으세요. 받는 동안 이 창은 그대로 두세요."
  termux-open-url "$PAGE" 2>/dev/null || am start -a android.intent.action.VIEW -d "$PAGE" >/dev/null 2>&1 || echo "  브라우저에서 직접 여세요: $PAGE"
  echo -n "  다운로드 기다리는 중"
  for i in $(seq 1 360); do   # 최대 1시간
    Z=$(ls "$DL"/FlamingFlagon-*-pc.zip 2>/dev/null | while read f; do echo "$(ver "$f") $f"; done | sort -V | tail -1)
    if [ -n "$Z" ] && ! older "${Z%% *}" "$WANT" && unzip -tq "${Z#* }" >/dev/null 2>&1; then echo " 완료!"; break; fi
    echo -n "."; sleep 10
  done
fi

N=$(newest); NV=${N%% *}; NF=${N#* }
[ -n "$N" ] || { echo "게임 ZIP이 없어요. $PAGE 에서 받은 뒤 다시 실행해 주세요."; exit 1; }
if [ -d "${NF%.zip}/game" ]; then GAMEDIR="${NF%.zip}"; else
  OLD=$(ls -d "$DL"/FlamingFlagon-*-pc 2>/dev/null | while read f; do echo "$(ver "$f") $f"; done | sort -V | tail -1 | cut -d' ' -f2-)
  echo "게임 $NV 압축 푸는 중… (몇 분 걸려요)"
  unzip -q -o "$NF" -d "$DL"
  GAMEDIR="$DL/$(basename "$NF" .zip)"
  if [ -n "$OLD" ] && [ -d "$OLD/game/saves" ]; then
    mkdir -p "$GAMEDIR/game/saves"
    for f in "$OLD/game/saves"/*; do [ -e "$GAMEDIR/game/saves/$(basename "$f")" ] || cp -r "$f" "$GAMEDIR/game/saves/"; done
    echo "  예전 버전 세이브를 옮겼어요. 예전 폴더($(basename "$OLD"))와 ZIP은 지워도 돼요."
  fi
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
