"""Exercise cross-platform build steps without a game disk or emulator."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest

ROOT = Path(__file__).resolve().parent


class PortableBuild(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="gazm portable ")
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)

    def python(self, name, *args):
        subprocess.run([sys.executable, "-X", "utf8", ROOT/name, *args], cwd=self.work, check=True)

    def test_atari_sector_order(self):
        disk = bytearray(16+720*128)
        disk[:6] = bytes.fromhex("96 02 80 16 80 00")
        disk[16:22] = bytes.fromhex("00 8c 00 2a 10 2a")
        disk[16+0x50:16+0x55] = bytes.fromhex("a9 96 8d 4f 2a")
        disk[16+0x69:16+0x6e] = bytes.fromhex("a9 bf 8d 0a 03")
        for i in range(12,720):
            disk[16+i*128:16+(i+1)*128] = bytes([i%256])*128
        (self.work/"original.atr").write_bytes(disk)
        self.python("atari/extract.py")
        expected = b"".join(bytes([i%256])*128 for i in [*range(12,140),*range(190,340)])
        self.assertEqual((self.work/"game.bin").read_bytes(), expected)

    def test_6502_launch_and_packing(self):
        for name in ("launch.toml","launch.gazm","loader.toml","loader.gazm",
                     "main.gazm","gazm.toml","runs.txt","project.toml"):
            shutil.copyfile(ROOT/"c64"/name, self.work/name)
        # Fill the synthetic RAM with zeros except for the loader's escape sites.
        image = bytearray(0xb6e0)
        for address in (0x9e4,0xc00,0x1ec0,0x1ec4,0x1ee3,0x1ee7,0x2890,0x438f,
                        0x5564,0x92e5,0x92ec,0x92fe,0x93c7):
            image[address-0x820] = 0x7b
        (self.work/"game.bin").write_bytes(image)
        (self.work/"tail.bin").write_bytes(bytes(4353))
        (self.work/"gfx").mkdir()
        (self.work/"gfx/.raw-assets").touch()
        self.python("c64/gfx/sprites.py","build","chunks")
        tables = tomllib.loads((self.work/"project.toml").read_text(encoding="utf-8"))["tables"]
        for t in tables:
            if t.get("incbin"):
                start = t["start"]-0x820
                self.assertEqual((self.work/"chunks"/(t["name"]+".bin")).read_bytes(),
                                 image[start:start+t["length"]])
        (self.work/"modules.gazm").write_bytes(b'    org $0820\n    incbin "game.bin"\n')
        gazm = os.environ.get("GAZM",str(ROOT.parent/"gazm-next/target/release"/
                                         ("gazm.exe" if os.name=="nt" else "gazm")))
        for config in ("gazm.toml","launch.toml","loader.toml"):
            if config=="loader.toml":
                self.python("c64/pack.py")
            subprocess.run([gazm,"build",config],cwd=self.work,check=True)
        self.assertEqual((self.work/"rebuilt.bin").read_bytes(),image)
        self.assertEqual((self.work/"Dropzone.prg").read_bytes()[33:],image)
        self.assertEqual((self.work/"rebuilt-disk.prg").stat().st_size,44916)


if __name__=="__main__":
    unittest.main()
