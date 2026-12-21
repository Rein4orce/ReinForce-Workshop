"""GitHub Releases only. No DMM enrollment, catalog promotion or Git push."""
import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
import struct
from pathlib import Path

import workshop as w


def root():
    return w.ROOT / ".work" / "manual"


def previous():
    path = root() / "history.json"
    return w.check_history(w.read(path)) if path.exists() else []


def folder(version):
    w.key(version)
    return root() / version


def notes_for(item):
    a = item["artifacts"][0]
    return (
        f"{item['changelog']}\n\n"
        f"Download **{a['filename']}** under **Assets**. "
        f"[Install, update or remove the skin]({w.GITHUB}/{w.REPO}#manual-installation).\n\n"
        f"ZIP size: {a['size']:,} bytes  \n"
        f"SHA-256: `{a['hashes']['sha256']}`\n"
    ).encode()


def checksums(item, inner):
    asset = item["artifacts"][0]
    return (f"{asset['hashes']['sha256']}  {asset['filename']}\n"
            f"{inner}  {w.INNER}\n").encode("ascii")


def check_version(item):
    old = previous()
    if old:
        w.require(w.key(item["version"]) > w.key(old[0]["version"]), "Version already released or older")
        w.require(item["contentRevision"] != old[0]["contentRevision"], "Same ZIP as last release")


def prepare(version, vpk, expected, notes):
    dest = folder(version)
    w.require(not dest.exists(), "Stage exists. Inspect it before preparing another version")
    w.require(re.fullmatch("[0-9a-f]{64}", expected), "Expected approved VPK SHA-256")
    w.require(notes.strip() and len(notes.encode()) <= 65536, "Check the release notes")
    old = previous()
    if old:
        w.require(w.key(version) > w.key(old[0]["version"]), "Version must increase")
    root().mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root()) as tmp:
        stage = Path(tmp) / version
        stage.mkdir()
        size, sha, inner = w.pack(vpk, stage / (w.MOD + ".zip"), expected)
        item = w.release(version, "zip", size, sha, notes)
        check_version(item)
        w.save(stage / "release.json", item)
        (stage / "release.md").write_bytes(notes_for(item))
        (stage / "SHA256SUMS.txt").write_bytes(checksums(item, inner))
        stage.rename(dest)
    print("Release folder", dest)
    print("ZIP", size, sha, "VPK", inner)
    if inner in w.FIXTURES:
        print("TEST ONLY. Publication blocked.")


def inspect(version, approved=None):
    stage = folder(version)
    item = w.read(stage / "release.json")
    path = stage / (w.MOD + ".zip")
    size, sha, inner = w.inspect_asset(path)
    w.require(item == w.release(version, "zip", size, sha, item["changelog"]), "Release mismatch")
    w.require((stage / "release.md").read_bytes() == notes_for(item), "Release notes mismatch")
    w.require((stage / "SHA256SUMS.txt").read_bytes() == checksums(item, inner), "Checksum file mismatch")
    if approved is not None:
        w.require(approved == sha and inner not in w.FIXTURES, "Approval mismatch or demonstration fixture")
    return item, path


def publish(version, approved):
    item, asset = inspect(version, approved)
    check_version(item)
    w.require(shutil.which("gh"), "GitHub CLI not found. Use GitHub Releases in the browser")
    # gh has a separate account store. Verify its active account before writing.
    account = subprocess.check_output(["gh", "api", "--hostname", "github.com", "user", "--jq", ".login"],
                                      text=True).strip()
    w.require(account == w.REPO.split("/")[0], "Unexpected GitHub CLI account")
    remote = f"{w.GITHUB}/{w.REPO}.git"
    refs = w.git("ls-remote", "--refs", remote, "refs/heads/main", "refs/tags/v*", f"refs/tags/{w.MOD}-v*")
    refs = {ref: commit for commit, ref in (line.split() for line in refs.splitlines())}
    target = refs["refs/heads/main"]
    w.require(w.git("branch", "--show-current") == "main" and w.git("rev-parse", "HEAD") == target
              and not w.git("status", "--porcelain"), "Public main must match the clean reviewed checkout")
    for ref in refs:
        if ref.startswith("refs/tags/"):
            previous_tag = ref.removeprefix("refs/tags/").removeprefix(f"{w.MOD}-")
            w.require(w.key(previous_tag.removeprefix("v")) < w.key(version), "Check existing release tags")
    subprocess.run(["gh", "release", "create", item["id"], str(asset),
                    str(asset.parent / "SHA256SUMS.txt"), "--latest",
                    "--repo", "github.com/" + w.REPO, "--target", target,
                    "--title", f"{w.TITLE} Skin v{version}", "--notes-file", str(asset.parent / "release.md")],
                   cwd=w.ROOT, check=True)


def verify(version, approved):
    item, _ = inspect(version, approved)
    old = previous()
    if not old or old[0] != item:
        check_version(item)
    w.verify_asset(item)
    if old and old[0] == item:
        return
    w.require(previous() == old, "Concurrent history change")
    doc = dict(items=[item, *old], nextCursor=None)
    w.check_history(doc)
    w.save(root() / "history.json", doc)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="cmd", required=True)
    for name in ("prepare", "check", "publish", "verify"):
        part = commands.add_parser(name)
        part.add_argument("version")
        if name == "prepare":
            part.add_argument("--vpk", required=True, type=Path)
            part.add_argument("--sha256", required=True)
            part.add_argument("--notes", required=True, type=Path)
        elif name != "check":
            part.add_argument("--approve-asset-sha256", required=True)
    args = parser.parse_args()
    if args.cmd == "prepare":
        prepare(args.version, args.vpk, args.sha256.lower(),
                args.notes.read_text(encoding="utf-8-sig").strip())
    elif args.cmd == "check":
        item, _ = inspect(args.version)
        print(item["id"], item["artifacts"][0]["size"], item["artifacts"][0]["hashes"]["sha256"])
    elif args.cmd == "publish":
        publish(args.version, args.approve_asset_sha256.lower())
    else:
        verify(args.version, args.approve_asset_sha256.lower())
    print("OK", args.cmd)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, IndexError, AttributeError, OSError, struct.error,
            zipfile.BadZipFile, subprocess.CalledProcessError) as error:
        print("STOP:", type(error).__name__, str(error) if isinstance(error, (ValueError, OSError)) else "",
              file=sys.stderr)
        sys.exit(1)
