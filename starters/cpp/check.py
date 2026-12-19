"""KINETIK Arena packaging and static validation. Standard library only."""
import json
import os
import re
import stat
import sys
import tempfile
import zipfile
from pathlib import Path

MAX_ZIP = 64 * 1024 * 1024
MAX_TOTAL = 256 * 1024 * 1024
MAX_FILES = 2048
RESERVED = {"con", "prn", "aux", "nul"} | {f"{name}{i}" for name in ("com","lpt") for i in range(1,10)}


def safe_name(raw):
    name = raw[:-1] if raw.endswith("/") else raw
    parts = name.split("/")
    if len(parts) > 20 or len(name) > 230 or not all(
        re.fullmatch(r"[A-Za-z0-9_+~-][A-Za-z0-9_.+~-]{0,150}", p)
        and not p.endswith(".") and p.split(".")[0].lower() not in RESERVED for p in parts
    ):
        raise ValueError(f"非法路径 / Unsafe path / Ungültiger Pfad {raw[:240]!r}")
    return name


def read_manifest(data):
    if len(data)>4096:
        raise ValueError("arena.json > 4096 bytes")
    m = json.loads(data.decode("utf-8-sig"))
    if not isinstance(m,dict) or set(m) != {"api","language"} or type(m["api"]) is not int or m["api"]!=1 or m["language"] not in ("python","cpp"):
        raise ValueError('arena.json must contain {"api":1,"language":"python"} or {"api":1,"language":"cpp"}')
    return m["language"]


def check_zip(path, extract=None, *, built=False):
    """Only stream regular files into a fresh, private, trusted directory if requested."""
    limit = MAX_TOTAL if built else MAX_ZIP
    count_limit = 8192 if built else MAX_FILES
    if Path(path).stat().st_size > limit:
        raise ValueError(f"压缩包过大 / ZIP too large / ZIP zu groß (max {limit>>20} MiB)")
    # Bound the number of central headers before the stdlib allocates its entry list.
    headers = 0
    with open(path, "rb") as f:
        carry = b""
        for chunk in iter(lambda: f.read(1024*1024), b""):
            b = carry + chunk
            headers += b.count(b"PK\x01\x02")
            carry = b[-3:]
            if headers > count_limit*2:
                raise ValueError("Too many ZIP headers")
    names, files, dirs = set(), set(), set()
    total = 0
    with zipfile.ZipFile(path) as z:
        if len(z.infolist()) > count_limit:
            raise ValueError(f"Too many ZIP entries (max {count_limit})")
        for info in z.infolist():
            name = safe_name(info.orig_filename)
            key = name.lower()
            mode = stat.S_IFMT(info.external_attr >> 16)
            if mode not in (0,stat.S_IFDIR if info.is_dir() else stat.S_IFREG):
                raise ValueError(f"Symlinks and special files are forbidden: {name}")
            if key in names or (not info.is_dir() and key in dirs):
                raise ValueError(f"Duplicate or conflicting path: {name}")
            names.add(key)
            for d in Path(key).parents:
                parent = d.as_posix()
                if parent in files:
                    raise ValueError(f"File used as directory: {parent}")
                dirs.add(parent)
            if info.flag_bits & 1 or info.compress_type not in (zipfile.ZIP_DEFLATED,zipfile.ZIP_STORED):
                raise ValueError(f"Use a plain ZIP (deflate or store): {name}")
            if info.is_dir():
                if info.file_size:
                    raise ValueError("Nonempty directory entry")
                dirs.add(key)
                continue
            if built and not (name.startswith("deps/") or name in ("bin/attack","bin/defend")):
                raise ValueError("Invalid build path")
            if not built and key.split("/")[0] in ("deps","bin"):
                raise ValueError("Reserved build directories: deps, bin")
            files.add(key)
            total += info.file_size
            if total > MAX_TOTAL:
                raise ValueError("解压后超过 256 MiB / Expanded size exceeds 256 MiB / Entpackt über 256 MiB")
            if name == "arena.json" and info.file_size > 4096:
                raise ValueError("arena.json > 4096 bytes")
            dst = None
            if extract is not None:
                entry = Path(extract)/name
                entry.parent.mkdir(parents=True, exist_ok=True)
                dst = entry.open("xb")
            try:
                with z.open(info) as src:
                    size = 0
                    for data in iter(lambda: src.read(256*1024), b""):
                        size += len(data)
                        if size > info.file_size:
                            raise ValueError(f"Wrong size: {name}")
                        if dst:
                            dst.write(data)
                    if size != info.file_size:
                        raise ValueError(f"Truncated ZIP entry: {name}")
            finally:
                if dst:
                    dst.close()
                    entry.chmod(0o755 if built and name.startswith("bin/") else 0o644)
        if built:
            return
        if "arena.json" not in z.namelist():
            raise ValueError("请直接压缩文件，根目录缺少 arena.json / Put arena.json at ZIP root / arena.json fehlt im ZIP-Stammverzeichnis")
        lang = read_manifest(z.read("arena.json"))
        for role in ("attack","defend"):
            filename = role+(".py" if lang=="python" else ".cpp")
            if filename not in z.namelist() or not z.getinfo(filename).file_size:
                raise ValueError(f"缺少有效入口 / Missing or empty entry / Fehlender oder leerer Einstieg: {filename}")
        return lang


def pack(folder, output):
    folder = Path(folder).resolve()
    output = Path(output).resolve()
    if folder == output.parent or folder in output.parents:
        raise ValueError("Place the ZIP outside the source folder")
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        archive = Path(tmp)/"team.zip"
        with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
            for file in sorted(folder.rglob("*")):
                rel = file.relative_to(folder)
                if any(p.startswith(".") or p=="__pycache__" for p in rel.parts):
                    continue
                if file.is_symlink():
                    raise ValueError(f"Symlink: {rel}")
                if file.is_file() and file.suffix not in (".pyc",".pyo"):
                    z.write(file, rel.as_posix())
        lang = check_zip(archive)
        os.replace(archive,output)
    return lang


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    try:
        output = root.parent/"team.zip"
        print(pack(root,output), "ZIP OK", output)
        print("仅结构检查 / Structure only / Nur Strukturprüfung")
    except Exception as e:
        sys.exit(f"ERROR {e}")
