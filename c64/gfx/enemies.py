"""Build a standalone map index. The adjacent PNG stays editable."""
from pathlib import Path
from html.parser import HTMLParser

folder = Path(__file__).resolve().parent
ram = bytes(0x820) + (folder.parent / 'game.bin').read_bytes()
groups = [
    ('Planter flight', 0xa7f4, 16), ('Planter deploying', 0xa834, 4),
    ('Android on ground', 0xa8c4, 4), ('Android linked', 0xa8d4, 4),
    ('Android freefall', 0xa8e4, 4), ('Nemesite', 0xa844, 16),
    ('Anti Matter', 0xa884, 16), ('Human', 0xa8f4, 4), ('Spore', 0xa7c0, 13),
]
html = ['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dropzone · Enemy tiles</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:960px;background:#10141c;color:#eef2fa;font:16px/1.55 system-ui;padding:4vw}
small,code,summary span,b{font:14px ui-monospace,monospace;color:#79e0cd}
h1{font-size:clamp(32px,6vw,54px);margin:.25em 0;letter-spacing:-.04em}
p{color:#c0cada;max-width:70ch}a{color:#79e0cd}
details{border-top:1px solid #364254}summary{cursor:pointer;padding:18px 0;font-size:19px;font-weight:600}
summary span{float:right;padding-top:6px}
section{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-bottom:24px}
figure{margin:0;text-align:center;background:#1a2230;padding:12px 0;border-radius:6px}
figure:hover,figure:focus{outline:2px solid #79e0cd}article{width:112px;margin:8px auto;display:grid;grid-template-columns:1fr 1fr;background:#000}
i{aspect-ratio:1;background:url(playfield.png);background-size:1600% 1600%;image-rendering:pixelated}
#grid:checked~details i{outline:1px solid #7799bb77}
figcaption{white-space:pre;font:14px/1.5 monospace;color:#cdd8ea}label{display:inline-block;margin:10px 0 22px}
@media(max-width:650px){section{grid-template-columns:repeat(2,1fr)}}
#align:checked~section .flight{translate:var(--offset) 0}
#align:checked~section figure{overflow:hidden}
</style><body><small>DROPZONE &nbsp; / &nbsp; VIC-II &nbsp; / &nbsp; $4800</small>
<h1>Enemy tiles</h1><a href="Hardware.html">Inspect Blunder Storm and NMEYE hardware sprites →</a>
<details><summary>Original VICE legend and awards</summary><img width="640" style="max-width:100%;image-rendering:pixelated" src="../evidence/awards.png" alt="Nine objects with their original title-screen scores"><p>Man and Android show a question mark. An Android normally pays 50, or 550 in freefall. See the <a href="../notes/enemy-identities.md">identification notes</a>.</p></details>
<p>Each pose shows its map address and the four character IDs in screen order. A dot leaves the existing cell untouched. The game reads clockwise from top left. The Spore table contains unused blank entries.</p>
<p>Find an ID in <a href="playfield.png">playfield.png</a> using the first hex digit for the row and the second for the column, counting from zero. Each tile is 4 × 8 pixels. Reload after editing to see every use of the tile.</p>
<input type="checkbox" id="grid"> <label for="grid">Show character boundaries</label>''']
for title,base,count in groups:
    html.append(f'<details open><summary>{title}<span>${base:04X}</span></summary><section>')
    if base==0xa7f4:
        html[-1]=html[-1].removesuffix('<section>').replace('<details open>', '<details open id="planter">')
        html.append("""<p>Read across each row for four horizontal shifts of one multicolour pixel each. Each row down adds two scanlines. Align the columns to see the gap move through the third and fourth scanlines of the Planter itself.</p>
<input id="align" type="checkbox"> <label for="align">Undo horizontal shifts</label><section>""")
    for addr in range(base,base+4*count,4):
        cells=[ram[addr+i] for i in (0,1,3,2)]
        extra=''
        if base==0xa7f4:
            x,y=(addr-base)//4%4,(addr-base)//16
            extra=f' class="flight" style="--offset:{-12.5*x}%"'
            # Check the original ROM-independent RAM image, leaving edited PNGs free to differ.
            def tile(i):
                return ram[0x4800+8*i:0x4808+8*i]
            rows=[a*256+b for j in (0,2) for a,b in zip(tile(cells[j]),tile(cells[j+1]))]
            gap=[0xa2,0x8a,0x2a,0xa8][x]
            shape=[0x14,0xaa,gap,gap,0xaa,0x28,0x69,0x41]
            assert rows==[0]*(2*y)+[v<<(8-2*x) for v in shape]+[0]*(8-2*y)
        html.append(f'<figure tabindex="0"><b>${addr:04X}</b><article{extra}>')
        for t in cells:
            if t:
                html.append(f'<i title="${t:02X} at ${0x4800+t*8:04X}" style="background-position:{t%16*100/15:.6f}% {t//16*100/15:.6f}%"></i>')
            else:
                html.append('<i style="background:none"></i>')
        ids=[f'{t:02X}' if t else ' ·' for t in cells]
        html.append('</article><figcaption>'+'  '.join(ids[:2])+'\n'+'  '.join(ids[2:])+'</figcaption></figure>')
    html.append('</section></details>')
html.append('</body></html>')
page='\n'.join(html)
assert page.count('<figure ')==81 and page.count('<i ')==324
assert '$2C at $4960' in page and '35  36\n38  37' in page
HTMLParser().feed(page)
(folder/'Enemies.html').write_text(page)
