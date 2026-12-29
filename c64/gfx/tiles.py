"""Convert VIC-II character data to row-major editable PNGs and back."""
from pathlib import Path

# (source address, byte count) -> (PNG stem, tile columns, tile height, bits/pixel)
SHEETS = {
    (0xab00,1280): ("title_logo",40,32,2),
    (0x30de,16): ("nmeye_gaze",4,4,1),
    (0x4280,384): ("ui_font",16,8,1),
    (0x4800,2048): ("playfield",16,8,2),
    (0xb000,80): ("score_digits",10,8,1),
    (0xb590,624): ("scanner",26,24,2),
}
TERRAIN = (0x6000,8192)

def planar(data, columns, height, reverse=False):
    """Each source column stores height consecutive bytes, one per scanline."""
    stride = columns * height
    if len(data) % stride:
        raise ValueError("Partial tile row")
    out = bytearray(len(data))
    for base in range(0,len(data),stride):
        for row in range(height):
            for col in range(columns):
                tile = base+col*height+row
                line = base+row*columns+col
                if reverse:
                    out[tile] = data[line]
                else:
                    out[line] = data[tile]
    return bytes(out)

def convert_table(key, source, dest, action, export, encode):
    if key in SHEETS:
        stem,cols,height,bits = SHEETS[key]
        size=f"{cols*8//bits}x{len(source)//cols}"
        if action=="export":
            export(dest/(stem+".png"),planar(source,cols,height),size,bits)
            return
        raw=encode(Path("gfx")/(stem+".png"),size,len(source),bits)
        return planar(raw,cols,height,True)
    if key!=TERRAIN:
        raise ValueError(key)
    # The four VIC character banks show consecutive eight-line bands.
    if action=="export":
        world,tail=bytearray(),bytearray()
        for off in range(0,8192,2048):
            bank=source[off:off+2048]
            if bank[1664:1984]!=bank[:320]:
                raise ValueError("Unexpected world seam in game.bin")
            world.extend(planar(bank[:1664],208,8))
            tail.extend(planar(bank[1984:],8,8))
        export(dest/"terrain.png",world,"832x32")
        export(dest/"terrain_tail.png",tail,"32x32")
        return
    world=planar(encode(Path("gfx/terrain.png"),"832x32",6656),208,8,True)
    tail=planar(encode(Path("gfx/terrain_tail.png"),"32x32",256),8,8,True)
    banks=bytearray()
    for band in range(4):
        pixels=world[band*1664:(band+1)*1664]
        banks.extend(pixels+pixels[:320]+tail[band*64:(band+1)*64])
    return bytes(banks)
