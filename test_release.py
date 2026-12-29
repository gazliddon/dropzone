"""Check release installation without network access or real game images."""
from common import release
from hashlib import sha256
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile


class InstallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="mock releases ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.cache = self.root/"tools"
        self.archive = self.root/"tools.zip"
        with zipfile.ZipFile(self.archive, "w") as z:
            z.writestr("test.exe", b"tool")
            z.writestr("../../unlisted", b"ignored")
        self.package = dict(folder="tools-v1/host", archive=self.archive.name,
                            files={"test.exe": sha256(b"tool").hexdigest()},
                            sha256=sha256(self.archive.read_bytes()).hexdigest())

    def test_cached_and_offline(self):
        folder = release.install_package(self.package, self.cache, self.root)
        self.assertEqual([p.name for p in folder.iterdir()], ["test.exe"])
        with patch.object(release, "fetch", side_effect=AssertionError):
            self.assertEqual(release.install_package(self.package, self.cache), folder)
            (folder/"test.exe").write_bytes(b"modified")
            with self.assertRaisesRegex(SystemExit, "SHA-256"):
                release.install_package(self.package, self.cache)

    def test_bad_archive(self):
        self.archive.write_bytes(b"bad")
        with self.assertRaisesRegex(SystemExit, "SHA-256"):
            release.install_package(self.package, self.cache, self.root)
        self.assertFalse((self.cache/self.package["folder"]).exists())

    def test_wrong_member(self):
        self.package["files"]["test.exe"] = "0"*64
        with self.assertRaisesRegex(SystemExit, "SHA-256"):
            release.install_package(self.package, self.cache, self.root)
        self.assertFalse((self.cache/self.package["folder"]).exists())

    def test_unknown_platform(self):
        with patch.object(release.platform, "machine", return_value="other"):
            with self.assertRaisesRegex(SystemExit, "No prebuilt"):
                release.target()


if __name__ == "__main__":
    unittest.main()
