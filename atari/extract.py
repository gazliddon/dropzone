from pathlib import Path
from hashlib import sha256
disk = Path("original.atr").read_bytes()
assert len(disk)==16+720*128 and disk[:6]==bytes.fromhex("96 02 80 16 80 00")
def sectors(first, count):
    return disk[16+(first-1)*128:16+(first-1+count)*128]
boot = sectors(1,140)
assert boot[:6]==bytes.fromhex("00 8c 00 2a 10 2a")
assert boot[0x50:0x55]==bytes.fromhex("a9 96 8d 4f 2a")
assert boot[0x69:0x6e]==bytes.fromhex("a9 bf 8d 0a 03")
game = boot[0x600:] + sectors(191,150)
assert len(game)==0xbb00-0x3000
Path("game.bin").write_bytes(game)
for name, data in (("disk",disk),("image",game)):
    print(name,sha256(data).hexdigest())
