"""Offline release rehearsal. --fetch downloads small pinned upstream test inputs once."""
import contextlib
import hashlib
import io
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.error
import zipfile
from pathlib import Path
from unittest.mock import patch

import workshop as w
import manual

PIN = "410aa30a97ccce5b1712cc6e6b8c2fce9fb4af10"
BASE = f"{w.RAW}/deadlock-mod-manager/deadlock-mod-manager/{PIN}/examples/mod-source/"
CACHE = w.ROOT / ".work/fixtures"
FILES = {
    "files/example.vpk": "0ef66746810e2611130e9407a078daeb9657f3716fe5f952bc555276b2af7c5a",
    "files/example-choices.zip": "502a21f9d8bed27a7c7654285199d436058472eadf5fd45244c0a6d2df329f69",
    "check.mjs": "2602fee2147a553651e1cd8d446a1318e7d0912d3a3583399f06f523dd3ac1eb",
}


def fixtures(fetch=False):
    for name, sha in FILES.items():
        path = CACHE / Path(name).name
        if not path.exists() and fetch:
            _, data = w.fetch(BASE + name)
            w.require(hashlib.sha256(data).hexdigest() == sha, "Upstream fixture mismatch")
            CACHE.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as f:
                f.write(data)
        w.require(path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == sha,
                  "Missing or damaged fixture, use --fetch")


class Workshop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixtures()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=CACHE)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "mods").mkdir()
        shutil.copyfile(w.ROOT / w.DESC, self.root / w.DESC)
        meta = w.metadata()
        meta.update(images=[], isNsfw=False, description="Harmless text fixture")
        self.enterContext(patch.object(w, "ROOT", self.root))
        w.save(self.root / w.META, meta)
        w.save(self.root / w.HISTORY, dict(items=[], nextCursor=None))
        w.save(self.root / w.INDEX, w.catalog(meta, []))
        self.vpk = CACHE / "example.vpk"
        self.sha = FILES["files/example.vpk"]
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))

    def build(self, fmt="zip"):
        return w.prepare("1.0.0", self.vpk, self.sha, fmt, "Demo")

    def manual_build(self):
        manual.prepare("1.0.0", self.vpk, self.sha, "Initial release")
        item, asset = manual.inspect("1.0.0")
        return item, asset, item["artifacts"][0]["hashes"]["sha256"]

    def test_manual_is_separate_and_blocks_demo(self):
        before = [(self.root / p).read_bytes() for p in (w.DESC, w.INDEX, w.HISTORY, w.META)]
        item, asset, sha = self.manual_build()
        self.assertEqual(w.inspect_asset(asset)[2], self.sha)
        self.assertEqual(item["id"], "v1.0.0")
        self.assertTrue(item["artifacts"][0]["download"]["url"].endswith(
            "/download/v1.0.0/exorcist-calico.zip"))
        self.assertEqual((asset.parent / "SHA256SUMS.txt").read_text().splitlines(),
                         [f"{sha}  exorcist-calico.zip", f"{self.sha}  exorcist-calico.vpk"])
        notes = (asset.parent / "release.md").read_text(encoding="utf-8")
        self.assertIn(sha, notes)
        self.assertIn("#manual-installation", notes)
        with patch.object(w.subprocess, "run") as run, patch.object(w, "verify_asset") as network:
            for fn in (manual.publish, manual.verify):
                with self.assertRaisesRegex(ValueError, "demonstration"):
                    fn("1.0.0", sha)
            run.assert_not_called()
            network.assert_not_called()
        self.assertEqual(before, [(self.root / p).read_bytes() for p in (w.DESC, w.INDEX, w.HISTORY, w.META)])

    def test_manual_notes_and_checksum(self):
        with self.assertRaises(ValueError):
            manual.prepare("1.0.0", self.vpk, "0" * 64, "First")
        self.assertFalse(manual.folder("1.0.0").exists())
        _, asset, sha = self.manual_build()
        with self.assertRaisesRegex(ValueError, "Approval mismatch"):
            manual.inspect("1.0.0", "0" * 64)
        (asset.parent / "release.md").write_bytes(b"edited")
        with self.assertRaisesRegex(ValueError, "notes mismatch"):
            manual.inspect("1.0.0")

    def test_checksum_file_tampering(self):
        _, asset, sha = self.manual_build()
        (asset.parent / "SHA256SUMS.txt").write_bytes(b"edited")
        with self.assertRaisesRegex(ValueError, "Checksum file mismatch"):
            manual.inspect("1.0.0", sha)

    def test_manual_publication_and_updates_mocked(self):
        item, asset, sha = self.manual_build()
        commit = "a" * 40
        with patch.object(w, "FIXTURES", set()), patch.object(w, "verify_asset") as get, \
                patch.object(manual.shutil, "which", return_value="gh"), \
                patch.object(w.subprocess, "check_output", return_value="Rein4orce"), \
                patch.object(w.subprocess, "run") as run, patch.object(w, "git") as git:
            refs = commit + "\trefs/heads/main"
            git.side_effect = [refs + "\n" + commit + "\trefs/tags/" + item["id"], "main", commit, ""]
            with self.assertRaisesRegex(ValueError, "tags"):
                manual.publish("1.0.0", sha)
            run.assert_not_called()
            git.side_effect = [refs, "main", commit, ""]
            manual.publish("1.0.0", sha)
            self.assertEqual(run.call_args.args[0][:5], ["gh", "release", "create", item["id"], str(asset)])
            self.assertIn(str(asset.parent / "SHA256SUMS.txt"), run.call_args.args[0])
            self.assertIn("--latest", run.call_args.args[0])
            self.assertIn("Exorcist — Calico Skin v1.0.0", run.call_args.args[0])
            get.side_effect = ValueError("unavailable")
            with self.assertRaisesRegex(ValueError, "unavailable"):
                manual.verify("1.0.0", sha)
            self.assertEqual(manual.previous(), [])
            get.side_effect = None
            manual.verify("1.0.0", sha)
            manual.verify("1.0.0", sha)
            self.assertEqual(manual.previous(), [item])
            with self.assertRaisesRegex(ValueError, "increase"):
                manual.prepare("0.9.9", self.vpk, self.sha, "Old")
            with self.assertRaisesRegex(ValueError, "Same ZIP"):
                manual.prepare("1.0.1", self.vpk, self.sha, "No change")
            with zipfile.ZipFile(CACHE / "example-choices.zip") as z:
                new = z.read("base/notice.vpk")
            update = self.root / "update.vpk"
            update.write_bytes(new)
            manual.prepare("1.0.1", update, hashlib.sha256(new).hexdigest(), "New version")
            latest, _ = manual.inspect("1.0.1")
            manual.verify("1.0.1", latest["artifacts"][0]["hashes"]["sha256"])
            self.assertEqual(manual.previous(), [latest, item])
            self.assertEqual(w.validate(), [])

    def test_upstream_relative_mirror(self):
        folder = self.build()
        current, asset = w.candidate("1.0.0")
        # Upstream check.mjs accepts relative paths and linked details only.
        mirror = self.root / "mirror"
        mirror.mkdir()
        shutil.copyfile(self.root / w.DESC, mirror / w.DESC)
        shutil.copyfile(asset, mirror / asset.name)
        doc = w.read(folder / w.INDEX)
        item = doc["items"][0]
        item["release"]["artifacts"][0]["download"]["url"] = "./" + asset.name
        item.pop("releaseHistoryUrl")
        w.save(mirror / "detail.json", item)
        doc["items"] = [dict(id=w.MOD, title=w.TITLE, availability="available", detailUrl="./detail.json")]
        w.save(mirror / w.INDEX, doc)
        result = subprocess.check_output(["node", str(CACHE / "check.mjs"), str(mirror)])
        self.assertEqual(w.decode(result)["artifacts"], 1)

    def test_deterministic_zip_and_direct(self):
        folder = self.build()
        asset = folder / (w.MOD + ".zip")
        self.assertEqual(w.inspect_asset(asset)[2], self.sha)
        w.pack(self.vpk, self.root / "copy.zip", self.sha)
        self.assertEqual(asset.read_bytes(), (self.root / "copy.zip").read_bytes())
        self.assertEqual(w.pack(self.vpk, self.root / "direct.vpk", self.sha), (141, self.sha, self.sha))
        with self.assertRaises(FileExistsError):
            self.build()

    def test_update_metadata_and_version(self):
        self.build()
        first, asset = w.candidate("1.0.0")
        approved = first["artifacts"][0]["hashes"]["sha256"]
        with patch.object(w, "FIXTURES", set()), patch.object(w, "verify_asset") as get:
            get.side_effect = ValueError("unavailable")
            with self.assertRaises(ValueError):
                w.promote("1.0.0", approved)
            self.assertEqual(w.validate(self.root), [])
            get.side_effect = None
            w.promote("1.0.0", approved)
        snap = w.read(self.root / w.INDEX)["snapshotId"]
        meta = w.metadata()
        meta["description"] += " [Twitch](https://www.twitch.tv/)"
        w.save(self.root / w.META, meta)
        w.refresh()
        self.assertNotEqual(w.read(self.root / w.INDEX)["snapshotId"], snap)
        self.assertEqual(w.validate(self.root), [first])
        with self.assertRaisesRegex(ValueError, "Version"):
            w.prepare("0.9.9", self.vpk, self.sha, "zip", "Older")
        with self.assertRaisesRegex(ValueError, "Same bytes"):
            w.prepare("1.0.1", self.vpk, self.sha, "zip", "No change")
        with zipfile.ZipFile(CACHE / "example-choices.zip") as z:
            data = z.read("base/notice.vpk")
        second = self.root / "second.vpk"
        second.write_bytes(data)
        vpk_sha = hashlib.sha256(data).hexdigest()
        self.assertIn(vpk_sha, w.FIXTURES)
        folder = w.prepare("1.1.0", second, vpk_sha, "zip", "Update")
        latest, _ = w.candidate("1.1.0")
        self.assertNotEqual(first["contentRevision"], latest["contentRevision"])
        self.assertEqual(w.validate(folder), [latest, first])
        self.assertEqual(first["artifacts"][0]["filename"], latest["artifacts"][0]["filename"])

    def test_fixture_cannot_publish(self):
        self.build("vpk")
        with patch.object(w.subprocess, "run") as run, patch.object(w, "verify_asset") as network:
            for fn in (w.create_release, w.promote):
                with self.assertRaisesRegex(ValueError, "demonstration"):
                    fn("1.0.0", self.sha)
            run.assert_not_called()
            network.assert_not_called()

    def test_tampering(self):
        folder = self.build()
        current, asset = w.candidate("1.0.0")
        doc = w.read(folder / w.INDEX)
        for key, value in (("id", "other"), ("distribution", "Free"), ("releaseUrl", "/extra")):
            item = doc["items"][0]
            prev = item.get(key)
            item[key] = value
            w.save(folder / w.INDEX, doc)
            with self.assertRaises(ValueError):
                w.validate(folder)
            item.pop(key)
            if prev is not None:
                item[key] = prev
        w.save(folder / w.INDEX, doc)
        with asset.open("ab") as f:
            f.write(b"altered")
        with self.assertRaises(ValueError):
            w.candidate("1.0.0")

    def test_redirect_policy(self):
        asset = dict(size=141, hashes=dict(sha256=self.sha))
        def redirect(to):
            return urllib.error.HTTPError("url", 302, "", {"Location": to}, io.BytesIO())
        with patch.object(w.urllib.request, "build_opener") as build:
            op = build.return_value.open
            op.side_effect = redirect("https://example.org/blocked")
            with self.assertRaises(ValueError):
                w.fetch(w.GITHUB, asset=asset)
            self.assertEqual(op.call_count, 1)
            with self.assertRaises(ValueError):
                w.fetch(w.BASE + w.DESC)
            op.side_effect = [redirect(w.DOWNLOADS[1] + "/file")] * 6
            with self.assertRaises(ValueError):
                w.fetch(w.GITHUB, asset=asset)
            body = io.BytesIO(self.vpk.read_bytes())
            body.status = 200
            op.side_effect = [redirect(w.DOWNLOADS[1] + "/file"), body]
            w.fetch(w.GITHUB, asset=asset)
            body = io.BytesIO(b"x" * 141)
            body.status = 200
            op.side_effect = [body]
            with self.assertRaisesRegex(ValueError, "mismatch"):
                w.fetch(w.GITHUB, asset=asset)

    def test_metadata_and_media(self):
        meta = w.metadata()
        for images in (["https://example.org/x.png"], ["../outside.png"], ["no"] * 5):
            w.save(self.root / w.META, dict(meta, images=images))
            with self.assertRaises(ValueError):
                w.metadata()
        with self.assertRaises(ValueError):
            w.raster("a.jpg", b"<!DOCTYPE html>")
        with self.assertRaises(ValueError):
            w.decode(b'{"id":"a","id":"b"}')

    def test_publication_order_with_mocked_io(self):
        self.build()
        current, _ = w.candidate("1.0.0")
        sha = current["artifacts"][0]["hashes"]["sha256"]
        commit, parent = "c" * 40, "a" * 40
        remote = f"{w.GITHUB}/{w.REPO}.git"
        with patch.object(w, "FIXTURES", set()), patch.object(w, "git") as git, \
                patch.object(w, "verify_asset") as verify, patch.object(w.subprocess, "run") as run:
            w.create_release("1.0.0", sha)
            self.assertEqual(run.call_args.args[0][:4], ["gh", "release", "create", current["id"]])
            w.promote("1.0.0", sha)
            run.reset_mock()
            checks = ["main", "", commit, remote, parent, parent, w.INDEX, "2000"]
            git.side_effect = checks
            verify.side_effect = ValueError("unavailable")
            with self.assertRaisesRegex(ValueError, "unavailable"):
                w.push(commit)
            run.assert_not_called()
            git.side_effect = checks[:6] + ["extra.vpk"]
            with self.assertRaisesRegex(ValueError, "Unexpected files"):
                w.push(commit)
            run.assert_not_called()
            git.side_effect = checks
            verify.side_effect = None
            w.push(commit)
            self.assertEqual(run.call_args.args[0][-2:], [remote, commit + ":refs/heads/main"])

    def test_multipart_and_invalid_vpk(self):
        data = bytearray(self.vpk.read_bytes())
        pos = data.index(b"\xff\x7f")
        data[pos:pos+2] = b"\x00\x00"
        with self.assertRaisesRegex(ValueError, "External"):
            w.check_vpk(io.BytesIO(data), len(data))
        with self.assertRaises(ValueError):
            w.check_vpk(io.BytesIO(bytes(20)), 20)

    def test_guardrails(self):
        for version in ("1.0", "../../", "1.2.03", "1.2.3-beta"):
            with self.assertRaises(ValueError):
                w.stage_dir(version)
        with self.assertRaises(ValueError):
            w.pack(self.vpk, self.root / "bad.zip", "0" * 64)
        with self.assertRaises(ValueError):
            w.release("1.0.0", "vpk", 2048 * w.MIB, self.sha, "Demo")
        desc = w.descriptor()
        desc["networkOrigins"]["downloads"].append("https://example.org")
        w.save(self.root / w.DESC, desc)
        with self.assertRaises(ValueError):
            w.descriptor()


if __name__ == "__main__":
    if "--fetch" in sys.argv:
        sys.argv.remove("--fetch")
        fixtures(True)
    unittest.main(verbosity=2)
