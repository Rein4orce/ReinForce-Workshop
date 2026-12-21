"""ReinForce Workshop • one static DMM listing, standard library only."""
import argparse
import hashlib
import json
import re
import shutil
import struct
import subprocess
import sys
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from urllib.parse import quote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
REPO = "Rein4orce/ReinForce-Workshop"
GITHUB = "https://github.com"
RAW = "https://raw.githubusercontent.com"
DOWNLOADS = [GITHUB, "https://release-assets.githubusercontent.com"]
BASE = f"{RAW}/{REPO}/main/"
SOURCE = "reinforce-workshop"
MOD = "exorcist-calico"
TITLE = "Exorcist — Calico"
META = f"mods/{MOD}.json"
HISTORY = "mods/history.json"
INDEX = "catalog.json"
DESC = "dmm-source.json"
MIB = 1024**2
INNER = MOD + ".vpk"
FIXTURES = {
    "0ef66746810e2611130e9407a078daeb9657f3716fe5f952bc555276b2af7c5a",
    "47c5044e34c623e365a0304945e2779b75489a258f7304a155d8d712238ed30f",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(stream, limit=2048 * MIB - 1):
    h = hashlib.sha256()
    size = 0
    while block := stream.read(MIB):
        size += len(block)
        require(size <= limit, "File exceeds byte limit")
        h.update(block)
    return size, h.hexdigest()


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "Duplicate JSON key")
    return obj


def decode(data):
    require(len(data) <= 10 * MIB, "JSON exceeds 10 MiB")
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique)


def read(path):
    return decode(path.read_bytes())


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()


def save(path, obj):
    data = encode(obj)
    require(len(data) <= 10 * MIB, "JSON exceeds 10 MiB")
    tmp = path.with_suffix(".json.tmp")
    with tmp.open("xb") as f:
        f.write(data)
    tmp.replace(path)


def key(version):
    require(re.fullmatch(r"(?:0|[1-9][0-9]{0,8})(?:\.(?:0|[1-9][0-9]{0,8})){2}", version),
            "Use MAJOR.MINOR.PATCH with no leading zeroes")
    return tuple(map(int, version.split(".")))


def links():
    url = BASE + DESC
    print(url)
    for action in ("add", "install"):
        suffix = "" if action == "add" else f"&source={quote(SOURCE)}&listing={quote(MOD)}"
        print(f"deadlock-mod-manager://sources/{action}?url={quote(url, safe='')}{suffix}")


def descriptor():
    expected = dict(format="dmm-source", protocolVersion="1.0", sourceId=SOURCE,
                    name="ReinForce Workshop", gameId="deadlock",
                    catalog=dict(kind="static", indexUrl="./catalog.json"),
                    networkOrigins=dict(api=[RAW], downloads=DOWNLOADS.copy(), media=[RAW]),
                    capabilities=dict(releaseHistory=True))
    actual = read(ROOT / DESC)
    require(actual == expected and actual['capabilities']['releaseHistory'] is True,
            "Unexpected descriptor or changed trust boundary")
    return expected


def raster(name, data):
    suffix = Path(name).suffix
    signatures = {".png": (b"\x89PNG\r\n\x1a\n",), ".jpg": (b"\xff\xd8\xff",),
                  ".jpeg": (b"\xff\xd8\xff",), ".gif": (b"GIF87a", b"GIF89a"), ".webp": (b"RIFF",)}
    require(len(data) <= 2 * MIB and data.startswith(signatures[suffix])
            and (suffix != ".webp" or data[8:12] == b"WEBP"), "Bad raster signature or size")
    return "image/" + ("jpeg" if suffix == ".jpg" else suffix[1:])


def metadata():
    m = read(ROOT / META)
    fixed = dict(id=MOD, title=TITLE, author="ReinForce", hero="calico", contentType="skins",
                 descriptionFormat="markdown", homepageUrl=f"{GITHUB}/{REPO}")
    require(all(m.get(k) == v for k, v in fixed.items()) and set(m) <= set(fixed) | {"description", "images", "isNsfw"},
            "Unexpected listing fields or identity")
    require(m["description"].strip() and len(m["description"].encode()) <= 512 * 1024, "Bad description")
    require("isNsfw" not in m or type(m["isNsfw"]) is bool, "Use a boolean isNsfw or omit it")
    images = m["images"]
    require(isinstance(images, list) and len(images) <= 4 and len(set(images)) == len(images),
            "Use up to four different images")
    for name in images:
        require(re.fullmatch(rf"images/{MOD}/[a-z0-9_-]+\.(png|jpe?g|gif|webp)", name),
                "Use a relative, lowercase image path")
        path = ROOT / name
        require(path.resolve().is_relative_to(ROOT) and path.stat().st_size <= 2 * MIB, "Bad image path/size")
        raster(name, path.read_bytes())
    return m


def release(version, fmt, size, sha, notes):
    key(version)
    require(fmt in ("zip", "vpk") and type(size) is int and 0 < size < 2048 * MIB, "Bad asset type/size")
    require(re.fullmatch("[0-9a-f]{64}", sha), "Invalid SHA-256")
    require(notes.strip() and len(notes.encode()) <= 65536, "Use 1–65536 bytes of plain text notes")
    # Preserve the original tag format of pre-1.0 test stages.
    tag = f"{MOD}-v{version}" if version.startswith("0.") else f"v{version}"
    filename = f"{MOD}.{fmt}"
    url = f"{GITHUB}/{REPO}/releases/download/{tag}/{filename}"
    artifact = dict(id="main", filename=filename, format=fmt, download=dict(url=url),
                    size=size, hashes=dict(sha256=sha))
    return dict(id=tag, contentRevision="sha256-" + sha, version=version, changelog=notes,
                artifacts=[artifact], installation=dict(mode="manual"))


def check_history(doc):
    records = doc["items"]
    require(isinstance(records, list) and len(records) <= 500 and doc == dict(items=records, nextCursor=None),
            "Invalid history page")
    prev = None
    for item in records:
        a = item["artifacts"][0]
        expected = release(item["version"], a["format"], a["size"], a["hashes"]["sha256"], item["changelog"])
        require(item == expected, "Unexpected release, hash, revision, URL or installation")
        if prev:
            require(key(prev["version"]) > key(item["version"]), "Versions must descend strictly")
            require(prev["contentRevision"] != item["contentRevision"], "Same bytes, edit metadata instead")
        prev = item
    require(len(encode(doc)) <= 10 * MIB, "History exceeds one JSON response")
    return records


def catalog(meta, history):
    item = dict(meta, availability="unavailable")
    if history:
        item.update(availability="available", release=history[0], releaseHistoryUrl="./" + HISTORY)
    snapshot = hashlib.sha256(encode(item)).hexdigest()
    return dict(snapshotId=snapshot, items=[item])


def validate(directory=None, *, compare_meta=True):
    directory = directory or ROOT
    descriptor()
    records = check_history(read(directory / HISTORY))
    doc = read(directory / INDEX)
    if compare_meta:
        meta = metadata()
    else:
        meta = {k: v for k, v in doc["items"][0].items()
                if k not in ("availability", "release", "releaseHistoryUrl")}
    require(doc == catalog(meta, records), "Catalog differs from metadata/history or has an invalid snapshot")
    return records


def check_vpk(f, size):
    magic, version, tree = struct.unpack("<III", f.read(12))
    require(magic == 0x55AA1234 and version in (1, 2), "Expected Valve VPK v1/v2")
    header = 12 if version == 1 else 28
    require(0 < tree <= size - header, "Invalid VPK tree size")
    payload = size - header - tree
    if version == 2:
        sections = struct.unpack("<IIII", f.read(16))
        require(sum(sections) == payload, "Incomplete VPK v2")
        payload = sections[0]
    # Reject multipart packs: the workshop distributes one self-contained file.
    require(tree <= 64 * MIB, "VPK directory too large for this tool")
    data = f.read(tree)
    pos = entries = 0

    def name():
        nonlocal pos
        end = data.index(b"\0", pos)
        value = data[pos:end]
        pos = end + 1
        return value

    while name():
        while name():
            while name():
                _, preload, archive, offset, length, end = struct.unpack_from("<IHHIIH", data, pos)
                require(end == 65535 and archive == 0x7fff and offset + length <= payload,
                        "External VPK part or invalid data range")
                pos += 18 + preload
                entries += 1
    require(entries and pos == tree, "Bad VPK directory")
    f.seek(0)


def pack(vpk, target, expected):
    size = vpk.stat().st_size
    require(vpk.suffix.lower() == ".vpk" and 0 < size <= 16 * 1024 * MIB, "Select a standalone .vpk")
    with vpk.open("rb") as src:
        check_vpk(src, size)
        if target.suffix == ".zip":
            info = zipfile.ZipInfo(INNER, (2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            with zipfile.ZipFile(target, "x") as z, z.open(info, "w", force_zip64=size >= 2**31 - 1) as out:
                shutil.copyfileobj(src, out, MIB)
        else:
            require(size < 2048 * MIB, "VPK too large for a direct release")
            with target.open("xb") as out:
                shutil.copyfileobj(src, out, MIB)
    evidence = inspect_asset(target)
    require(evidence[2] == expected, "Packaged VPK differs from selected SHA-256")
    return evidence


def inspect_asset(path):
    with path.open("rb") as f:
        size, sha = digest(f)
        if path.suffix == ".vpk":
            f.seek(0)
            check_vpk(f, size)
            return size, sha, sha
    limit = min(16 * 1024 * MIB, max(256 * MIB, size * 100))
    with zipfile.ZipFile(path) as z:
        require(z.namelist() == [INNER] and z.getinfo(INNER).file_size <= limit, "Unexpected ZIP layout/size")
        with z.open(INNER) as f:
            check_vpk(f, z.getinfo(INNER).file_size)
            _, inner = digest(f, limit)
    return size, sha, inner


def stage_dir(version):
    key(version)
    return ROOT / ".work" / version


def prepare(version, vpk, expected, fmt, notes):
    records = validate(compare_meta=False)
    m = metadata()
    if records:
        require(key(version) > key(records[0]["version"]), "Version must increase")
    folder = stage_dir(version)
    require(re.fullmatch("[0-9a-f]{64}", expected), "Expected approved VPK SHA-256")
    require(fmt in ("zip", "vpk"), "Unsupported format")
    require(notes.strip() and len(notes.encode()) <= 65536, "Bad changelog")
    if folder.exists():
        raise FileExistsError("Stage exists. Preserve it and select a fresh version.")
    folder.mkdir(parents=True, exist_ok=False)
    asset = folder / f"{MOD}.{fmt}"
    size, sha, inner = pack(vpk, asset, expected)
    current = release(version, fmt, size, sha, notes)
    records = [current, *records]
    doc = dict(items=records, nextCursor=None)
    check_history(doc)
    (folder / "mods").mkdir()
    save(folder / HISTORY, doc)
    save(folder / INDEX, catalog(m, records))
    (folder / "notes.txt").write_bytes(notes.encode())
    print(asset, size, sha, "VPK", inner)
    return folder


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def fetch(url, *, asset=None):
    """Public GET, no cookies, credentials, implicit redirects or signed URL logging."""
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect)
    for count in range(6):
        parts = urlsplit(url)
        origin = f"{parts.scheme}://{parts.netloc}"
        require(origin in (DOWNLOADS if asset else [RAW]), "Undeclared HTTP origin")
        try:
            result = opener.open(url, timeout=60)
        except urllib.error.HTTPError as error:
            with error:
                print(origin, error.code)
                location = error.headers.get("Location")
                require(asset and error.code in (301, 302, 303, 307, 308) and location and count < 5,
                        "HTTP failure or forbidden redirect")
                url = urljoin(url, location)
            continue
        with result:
            print(origin, result.status)
            require(result.status == 200, "Expected HTTP 200")
            if asset:
                require(digest(result, asset["size"]) == (asset["size"], asset["hashes"]["sha256"]),
                        "Remote artifact size or SHA-256 mismatch")
                return
            return result.headers.get_content_type(), result.read(10 * MIB + 1)


def verify_asset(current):
    a = current["artifacts"][0]
    fetch(a["download"]["url"], asset=a)


def verify_raw():
    records = validate()
    for name in (DESC, INDEX, HISTORY):
        _, data = fetch(BASE + name)
        require(decode(data) == read(ROOT / name), "Remote JSON differs: " + name)
    for name in metadata()["images"]:
        mime, data = fetch(BASE + name)
        require(raster(name, data) == mime and data == (ROOT / name).read_bytes(), "Remote image mismatch")
    if records:
        verify_asset(records[0])


def candidate(version, approved=None):
    folder = stage_dir(version)
    records = validate(folder)
    require(records and records[0]["version"] == version, "Incorrect stage version")
    require(records[1:] == validate(compare_meta=False), "Outdated stage, check previous history")
    current = records[0]
    a = current["artifacts"][0]
    path = folder / a["filename"]
    size, sha, inner = inspect_asset(path)
    require((size, sha) == (a["size"], a["hashes"]["sha256"]), "Local asset differs from catalog")
    require((folder / "notes.txt").read_bytes() == current["changelog"].encode(), "Changelog changed")
    if approved is not None:
        require(sha == approved and inner not in FIXTURES, "Approval mismatch or demonstration fixture")
        require(type(metadata().get("isNsfw")) is bool, "Classify isNsfw before publication")
    return current, path


def create_release(version, approved):
    current, path = candidate(version, approved)
    subprocess.run(["gh", "release", "create", current["id"], str(path), "--repo", REPO,
                    "--target", "main", "--title", f"{TITLE} {version}",
                    "--notes-file", str(path.parent / "notes.txt")], cwd=ROOT, check=True)


def promote(version, approved):
    current, path = candidate(version, approved)
    verify_asset(current)
    # Recheck the stage after a potentially long anonymous download.
    require(candidate(version, approved)[0] == current, "Stage changed during download")
    save(ROOT / HISTORY, read(path.parent / HISTORY))
    save(ROOT / INDEX, read(path.parent / INDEX))
    validate()


def refresh():
    records = validate(compare_meta=False)
    save(ROOT / INDEX, catalog(metadata(), records))
    validate()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True, encoding="utf-8").strip()


def push(approved_commit):
    records = validate()
    require(records and type(metadata().get("isNsfw")) is bool, "No classified release")
    require(git("branch", "--show-current") == "main" and not git("status", "--porcelain"),
            "Review and commit changes on clean main first")
    require(git("rev-parse", "HEAD") == approved_commit, "Commit approval mismatch")
    remote = f"{GITHUB}/{REPO}.git"
    require(git("remote", "get-url", "--push", "origin") == remote, "Unexpected push URL")
    parent = git("ls-remote", remote, "refs/heads/main").split()[0]
    require(git("show", "-s", "--format=%P", "HEAD") == parent, "Expected one commit above public main")
    allowed = {DESC, INDEX, HISTORY, META, ".gitattributes", ".gitignore", "README.md",
               "tools/README.md", "tools/workshop.py", "tools/manual.py", "tools/test_workshop.py", f"images/{MOD}/.gitkeep",
               *metadata()["images"]}
    changed = set(git("diff", "--no-renames", "--name-only", parent, approved_commit).splitlines())
    require(changed <= allowed, "Unexpected files in publication commit")
    for name in changed:
        require(int(git("cat-file", "-s", f"{approved_commit}:{name}")) <= 10 * MIB, "Oversized Git blob")
    verify_asset(records[0])
    subprocess.run(["git", "-c", "push.followTags=false", "push", remote,
                    approved_commit + ":refs/heads/main"], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="cmd", required=True)
    for cmd in ("links", "refresh", "verify-live"):
        commands.add_parser(cmd)
    commands.add_parser("validate").add_argument("--stage")
    prep = commands.add_parser("prepare")
    prep.add_argument("version")
    prep.add_argument("--vpk", required=True, type=Path)
    prep.add_argument("--sha256", required=True)
    prep.add_argument("--format", choices=("zip", "vpk"), default="zip")
    prep.add_argument("--notes", required=True, type=Path)
    for cmd in ("create-release", "promote"):
        part = commands.add_parser(cmd)
        part.add_argument("version")
        part.add_argument("--approve-asset-sha256", required=True)
    commands.add_parser("push").add_argument("--approve-commit", required=True)
    args = parser.parse_args()
    match args.cmd:
        case "links":
            links()
        case "validate":
            if args.stage:
                candidate(args.stage)
            else:
                validate()
        case "prepare":
            prepare(args.version, args.vpk, args.sha256.lower(), args.format,
                    args.notes.read_text(encoding="utf-8-sig").strip())
            links()
        case "create-release":
            create_release(args.version, args.approve_asset_sha256.lower())
        case "promote":
            promote(args.version, args.approve_asset_sha256.lower())
        case "refresh":
            refresh()
        case "push":
            push(args.approve_commit)
        case "verify-live":
            verify_raw()
    print("OK", args.cmd)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, IndexError, AttributeError, OSError, struct.error,
            zipfile.BadZipFile, subprocess.CalledProcessError) as error:
        print("STOP:", type(error).__name__, str(error) if isinstance(error, (ValueError, OSError, KeyError)) else "",
              file=sys.stderr)
        sys.exit(1)
