# 불꽃 술잔(Flaming Flagon) 한글 패치

KulPlant 님의 무료 렌파이(Ren'Py) 게임 「Flaming Flagon」 비공식 팬 한글 패치예요.
**성인(18+) 게임**이에요. 원작: [KulPlant](https://twitter.com/KulPlant) · [Patreon](http://patreon.com/KulPlant/)

> 진행 중이에요. 번역 안 된 대사는 영어로 나와요. 원본 게임 파일은 건드리지 않고 한글 파일만 따로 넣어요.

## 폰(Termux)에서 설치 — 명령 한 줄

1. 게임 ZIP(`FlamingFlagon-1.12.0-pc.zip`)을 폰 **다운로드 폴더**에 받아 둬요.
2. Termux에 아래 한 줄을 붙여 넣어요.

```
curl -sL https://raw.githubusercontent.com/wlee41044-ux/misc/main/flamingflagon-korean/install.sh | bash
```

- 처음엔 게임 ZIP을 푸느라 몇 분 걸려요. 저장소 권한 창이 뜨면 **허용** 후 한 번 더 실행해요.
- 가진 게임이 1.12.0보다 낮으면(예: 1.11.3) itch.io 페이지를 열어 줘요. PC용 ZIP을 받으면 스크립트가 알아서 이어서 풀고, 예전 세이브도 새 폴더로 옮겨요.
- **번역이 업데이트되면 같은 명령을 다시 실행**하면 최신 패치로 바뀌어요.

## 실행

이 게임은 PC용이라 Termux에서 바로 켜지지는 않아요.

- **JoiPlay + 렌파이 플러그인**: 다운로드 폴더의 `FlamingFlagon-1.12.0-pc` 폴더를 게임으로 추가
- **드로이드덱**: `FlamingFlagon.exe` 실행

처음 켜면 한국어로 나와요. 아니면 **Prefs(환경설정) → Language → 한국어**.

## PC에서 설치

`patch/game` 폴더 안의 내용을 게임의 `game` 폴더에 그대로 복사하면 돼요.

## 지우기

게임 `game` 폴더에서 `tl/korean` 폴더, `korean_patch.rpy(.rpyc)`, `NanumGothic-*` 파일을 지우면 원래대로 돌아가요.

## 진행 상황

[`PROGRESS.md`](PROGRESS.md) 참고. 오역·깨짐 제보 환영해요.

## 들어 있는 것

| 경로 | 내용 |
|---|---|
| `patch/game/tl/korean/` | 한국어 번역 (영어 원문은 넣지 않음) |
| `patch/game/korean_patch.rpy` | 한글 글꼴 연결, 설정 화면에 "한국어" 버튼 추가, 첫 실행 언어 한국어 |
| `patch/game/NanumGothic-*.ttf` | 나눔고딕 (SIL OFL, `NanumGothic-OFL.txt`) |
| `install.sh` | Termux 설치 스크립트 |
| `kpatch_split.py` | 게임 ZIP에서 번역에 필요한 대본만 뽑아 작은 ZIP으로 나누는 도구 |
| `work/` | 번역 작업 파일 (번역문 `ko/*.tsv`, 용어집, 빌드 도구). 게임 원문은 올리지 않아요 |

## 저작권

게임과 대본의 저작권은 원작자(KulPlant)에게 있어요. 이 패치는 개인 플레이용 비공식 팬 번역이며, 원작자가 요청하면 내립니다.
