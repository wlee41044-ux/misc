#!/usr/bin/env python3
# 게임 ZIP 에서 한글 패치에 필요한 텍스트 파일만 뽑아 작은 ZIP 여러 개로 나눈다.
# 사용법 (Termux):  python kpatch_split.py <게임.zip> [조각크기MB, 기본 20]
import io, os, pickle, re, sys, zipfile, zlib

LIMIT_MB = float(sys.argv[2]) if len(sys.argv) > 2 else 20.0
LIMIT = int(LIMIT_MB * 1024 * 1024)

# 렌파이 대사·화면·설정 / 쯔꾸르 MV·MZ 데이터 / 흔한 텍스트 데이터
RENPY_TXT = (".rpy",)
RENPY_BIN = (".rpyc",)
GENERIC = (".json", ".csv", ".txt", ".xml", ".yaml", ".yml", ".ini", ".tsv", ".po", ".lua", ".ks", ".tjs")
SKIP_DIRS = ("/renpy/", "/lib/", "/python-packages/", "/cache/", "/saves/", "/__pycache__/")
SKIP_BIG = 30 * 1024 * 1024  # 이보다 큰 텍스트 파일은 데이터 덤프일 가능성이 커서 건너뜀


def skip(name):
    n = "/" + name.replace("\\", "/").lower()
    return any(d in n for d in SKIP_DIRS)


class NoGlobals(pickle.Unpickler):  # .rpa 목록은 기본 자료형뿐 — 코드 실행 차단
    SAFE = {("_codecs", "encode"), ("builtins", "bytes"), ("__builtin__", "bytes"),
            ("builtins", "set"), ("__builtin__", "set"), ("builtins", "frozenset")}

    def find_class(self, module, name):
        if (module, name) in self.SAFE:
            return super().find_class(module, name)
        raise pickle.UnpicklingError("blocked: %s.%s" % (module, name))


def rpa_entries(f):
    """Ren'Py 아카이브(.rpa) 안의 (이름, offset, 길이, prefix) 목록."""
    head = f.readline().decode("latin-1").split()
    if not head or not head[0].startswith("RPA-"):
        return []
    offset = int(head[1], 16)
    key = 0
    if head[0] == "RPA-3.0":
        for k in head[2:]:
            key ^= int(k, 16)
    f.seek(offset)
    index = NoGlobals(io.BytesIO(zlib.decompress(f.read())), encoding="bytes").load()
    out = []
    for name, parts in index.items():
        if isinstance(name, bytes):
            name = name.decode("utf-8", "replace")
        p = parts[0]
        off, ln = p[0] ^ key, p[1] ^ key
        pre = p[2] if len(p) > 2 else b""
        if isinstance(pre, str):
            pre = pre.encode("latin-1")
        out.append((name, off, ln, pre))
    return out


def main():
    if len(sys.argv) < 2:
        print("사용법: python kpatch_split.py <게임.zip> [조각크기MB]")
        sys.exit(1)
    src = sys.argv[1]
    base = os.path.splitext(os.path.basename(src))[0]
    outdir = os.path.join(os.path.dirname(os.path.abspath(src)), base + "_한글패치용")
    os.makedirs(outdir, exist_ok=True)

    z = zipfile.ZipFile(src)
    names = [i for i in z.infolist() if not i.is_dir()]
    low = [i.filename.lower() for i in names]

    engine = "기타"
    if any(n.endswith((".rpy", ".rpyc", ".rpa")) for n in low):
        engine = "렌파이(Ren'Py)"
    elif any(re.search(r"(^|/)(www/)?data/(map\d+|system|commonevents)\.json$", n) for n in low):
        engine = "쯔꾸르 MV/MZ"
    elif any("_data/" in n for n in low):
        engine = "유니티(Unity)"
    print("엔진 추정:", engine)

    picked = {}  # 경로 -> bytes

    if engine.startswith("렌파이"):
        have_rpy = {i.filename[:-4] for i in names if i.filename.lower().endswith(".rpy")}
        for i in names:
            n = i.filename.lower()
            if skip(i.filename):
                continue
            if n.endswith(RENPY_TXT) or (n.endswith(RENPY_BIN) and i.filename[:-5] not in have_rpy):
                picked[i.filename] = z.read(i)
        # .rpa 아카이브 안의 대본만 꺼냄 (그림·소리는 건드리지 않음)
        for i in names:
            if not i.filename.lower().endswith(".rpa") or skip(i.filename):
                continue
            # 큰 아카이브(그림 수백 MB)도 메모리에 다 안 올리고 앞으로만 읽어 나감
            try:
                with z.open(i) as f:
                    ents = rpa_entries(f)
            except Exception as e:
                print("  %s 읽기 실패: %s" % (i.filename, e))
                continue
            names_in = {e[0].lower() for e in ents}
            want = []
            for name, off, ln, pre in ents:
                ln_ = name.lower()
                if ln_.endswith(RENPY_BIN) and name[:-1].lower() in names_in:
                    continue  # 같은 이름 .rpy 가 있으면 .rpyc 는 생략
                if ln_.endswith(RENPY_TXT) or ln_.endswith(RENPY_BIN):
                    want.append((off, ln, pre, name))
            with z.open(i) as f:
                for off, ln, pre, name in sorted(want):
                    f.seek(off)
                    picked["rpa/" + os.path.basename(i.filename) + "/" + name] = pre + f.read(ln - len(pre))
            print("  %s: 대본 %d개 꺼냄" % (i.filename, len(want)))
    else:
        for i in names:
            if skip(i.filename) or i.file_size > SKIP_BIG:
                continue
            n = i.filename.lower()
            if engine.startswith("유니티") and not n.endswith((".json", ".csv", ".txt", ".xml")):
                continue
            if n.endswith(GENERIC):
                picked[i.filename] = z.read(i)

    if not picked:
        print("텍스트 파일을 못 찾았어요. 파일 목록 일부:")
        for i in names[:40]:
            print("  ", i.filename)
        sys.exit(2)

    rpyc = [p for p in picked if p.lower().endswith(".rpyc")]
    total = sum(len(v) for v in picked.values())
    print("뽑은 파일 %d개, 합계 %.1f MB" % (len(picked), total / 1048576))
    if rpyc:
        print("※ .rpyc(컴파일된 대본) %d개 포함 — 클로드 코드에서 풀어서(unrpyc) 번역해야 해요." % len(rpyc))
    if engine.startswith("유니티"):
        print("※ 유니티는 대사가 .assets 안에 들어 있는 경우가 많아요. 0개거나 적으면 알려 주세요.")

    # 크기 순서가 아니라 경로 순서로 묶어서 같은 폴더 파일이 같은 조각에 가게 함
    parts, cur, size = [], [], 0
    for path in sorted(picked):
        b = len(picked[path])
        if cur and size + b > LIMIT * 0.95:  # 압축 전 기준, 여유 5%
            parts.append(cur)
            cur, size = [], 0
        cur.append(path)
        size += b
    if cur:
        parts.append(cur)

    for k, group in enumerate(parts, 1):
        out = os.path.join(outdir, "%s_part%02d_of%02d.zip" % (base, k, len(parts)))
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as w:
            for path in group:
                w.writestr(path, picked[path])
        mb = os.path.getsize(out) / 1048576
        print("  %s  (%d개, %.1f MB)%s" % (os.path.basename(out), len(group), mb,
              "  ← 파일 하나가 커서 제한 초과, 이 조각만 따로 말해 주세요" if mb > LIMIT_MB else ""))
    print("완료 → " + outdir)


if __name__ == "__main__":
    main()
