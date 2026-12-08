#!/usr/bin/env python3
"""FIRST NOTE badge presentation - pure stdlib PNG writer (no Pillow).
Writes 1024x1024 PNG to /output/entry.png (fallback ./entry.png)."""
import math, os, struct, zlib
W=H=1024
TOP=(13,16,48); BOT=(28,20,64); GOLD=(212,175,105); GB=(240,205,130)
GD=(150,122,70); WHITE=(245,242,235); MUTED=(176,174,200)
CARD=(16,19,54); STAFF=(120,116,160)
buf=bytearray(W*H*3)
for y in range(H):
    t=y/(H-1); c=bytes((int(TOP[i]+(BOT[i]-TOP[i])*t) for i in range(3)))
    buf[y*W*3:(y+1)*W*3]=c*W
def px(x,y,c):
    x=int(x); y=int(y)
    if 0<=x<W and 0<=y<H:
        i=(y*W+x)*3; buf[i:i+3]=bytes(c)
def rect(x0,y0,x1,y1,c,fill=False,w=1):
    if fill:
        for y in range(int(y0),int(y1)+1):
            for x in range(int(x0),int(x1)+1): px(x,y,c)
    else:
        for k in range(w):
            rect(x0+k,y0+k,x1-k,y0+k,c,True); rect(x0+k,y1-k,x1-k,y1-k,c,True)
            rect(x0+k,y0+k,x0+k,y1-k,c,True); rect(x1-k,y0+k,x1-k,y1-k,c,True)
def line(x0,y0,x1,y1,c,w=1):
    n=max(abs(x1-x0),abs(y1-y0),1)
    for i in range(int(n)+1):
        x=x0+(x1-x0)*i/n; y=y0+(y1-y0)*i/n
        for dx in range(-w//2,w//2+1):
            for dy in range(-w//2,w//2+1): px(x+dx,y+dy,c)
def ellipse(cx,cy,rx,ry,c,fill=False,w=2):
    for y in range(int(cy-ry-w),int(cy+ry+w)+1):
        for x in range(int(cx-rx-w),int(cx+rx+w)+1):
            d=((x-cx)/rx)**2+((y-cy)/ry)**2
            if fill and d<=1: px(x,y,c)
            elif not fill and abs(math.sqrt(d)-1)*min(rx,ry)<=w/2: px(x,y,c)
# 5x7 bitmap font, rows top->bottom, '#' = on
F={
'A':".###./#...#/#...#/#####/#...#/#...#/#...#",'B':"####./#...#/#...#/####./#...#/#...#/####.",
'C':".####/#..../#..../#..../#..../#..../.####",'D':"####./#...#/#...#/#...#/#...#/#...#/####.",
'E':"#####/#..../#..../####./#..../#..../#####",'F':"#####/#..../#..../####./#..../#..../#....",
'G':".####/#..../#..../#.###/#...#/#...#/.###.",'H':"#...#/#...#/#...#/#####/#...#/#...#/#...#",
'I':"#####/..#../..#../..#../..#../..#../#####",'J':"..###/...#./...#./...#./...#./#..#./.##..",
'K':"#...#/#..#./#.#../##.../#.#../#..#./#...#",'L':"#..../#..../#..../#..../#..../#..../#####",
'M':"#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#",'N':"#...#/##..#/#.#.#/#..##/#...#/#...#/#...#",
'O':".###./#...#/#...#/#...#/#...#/#...#/.###.",'P':"####./#...#/#...#/####./#..../#..../#....",
'Q':".###./#...#/#...#/#...#/#.#.#/#..#./.##.#",'R':"####./#...#/#...#/####./#.#../#..#./#...#",
'S':".####/#..../#..../.###./....#/....#/####.",'T':"#####/..#../..#../..#../..#../..#../..#..",
'U':"#...#/#...#/#...#/#...#/#...#/#...#/.###.",'V':"#...#/#...#/#...#/#...#/#...#/.#.#./..#..",
'W':"#...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#",'X':"#...#/.#.#./..#../..#../..#../.#.#./#...#",
'Y':"#...#/#...#/.#.#./..#../..#../..#../..#..",'Z':"#####/....#/...#./..#../.#.../#..../#####",
'0':".###./#..##/#.#.#/##..#/#...#/#...#/.###.",'1':"..#../.##../..#../..#../..#../..#../#####",
'2':".###./#...#/....#/...#./..#../.#.../#####",'3':"#####/...#./..#../...#./....#/#...#/.###.",
'4':"...#./..##./.#.#./#..#./#####/...#./...#.",'5':"#####/#..../####./....#/....#/#...#/.###.",
'6':".###./#..../#..../####./#...#/#...#/.###.",'7':"#####/....#/...#./..#../..#../..#../..#..",
'8':".###./#...#/#...#/.###./#...#/#...#/.###.",'9':".###./#...#/#...#/.####/....#/....#/.###.",
'-':"...../...../...../#####/...../...../.....",'.':"...../...../...../...../...../.##../.##..",
'@':".###./#...#/#.###/#.#.#/#.###/#..../.####",' ': "...../...../...../...../...../...../.....",
'*':"...../#.#.#/.###./#####/.###./#.#.#/.....",'/':"....#/....#/...#./..#../.#.../#..../#....",
}
def text(cx,y,s,scale,c,tracking=0):
    s=s.upper(); adv=6*scale+tracking; total=adv*len(s)-scale-tracking
    x=cx-total/2
    for ch in s:
        glyph=F.get(ch,F[' ']).split('/')
        for r,row in enumerate(glyph):
            for col,v in enumerate(row):
                if v=='#': rect(x+col*scale,y+r*scale,x+(col+1)*scale-1,y+(r+1)*scale-1,c,True)
        x+=adv
def main():
    # faint staff lines + glow rings
    for y0 in (150,300,700,850):
        for k in range(5): line(0,y0+k*14,W-1,y0+k*14,(35,38,80),2)
    for r in (300,270,235): ellipse(512,380,r,r,(45,42,78),False,18)
    rect(18,18,W-19,H-19,GOLD,False,3); rect(30,30,W-31,H-31,GD,False,1)
    text(512,52,"SYMPHONY PRELUDE",4,GB,8)
    text(512,92,"DETAIL PASSPORT",7,WHITE,2)
    line(312,158,712,158,GOLD,3)
    # stamp
    cx,cy,R=512,380,185
    ellipse(cx,cy,R,R,GOLD,False,6); ellipse(cx,cy,R-14,R-14,GOLD,False,2)
    text(cx,cy-158,"* FIRST NOTE *",3,GB,2)
    text(cx,cy+128,"SYMPHONY PRELUDE",3,GB,1)
    # big note: head + stem + flag
    ellipse(cx-18,cy-62,34,24,GB,True); line(cx+14,cy-70,cx+14,cy-128,GB,7)
    line(cx+14,cy-128,cx+58,cy-108,GB,7); line(cx+58,cy-108,cx+58,cy-82,GB,5)
    text(cx,cy-28,"FIRST NOTE",7,WHITE,2)
    rect(cx-80,cy+36,cx+80,cy+39,GOLD,True)
    text(cx,cy+52,"SOUNDCHECK",4,GB,3)
    text(cx,cy+88,"* EARNED *",3,MUTED,2)
    # details card
    x0,x1,y0,y1=112,912,600,948
    rect(x0,y0,x1,y1,CARD,True); rect(x0,y0,x1,y1,GOLD,False,2); rect(x0+8,y0+8,x1-8,y1-8,GD,False,1)
    text(512,y0+20,"NAME",3,GOLD,4)
    text(512,y0+48,"JOLLY WREN",7,WHITE,2)
    text(512,y0+108,"@JOLLY-WREN-53-5611",3,MUTED,1)
    line(x0+60,y0+142,x1-60,y0+142,GD,1)
    text(512,y0+154,"PRELUDE PASS",3,GOLD,4)
    text(512,y0+182,"NO. 53-5611",6,GB,2)
    line(x0+60,y0+232,x1-60,y0+232,GD,1)
    text(512,y0+244,"MY 8-NOTE MELODY",3,GOLD,3)
    staff_top=y0+272; sx0,sx1=x0+70,x1-70
    for k in range(5): line(sx0,staff_top+k*10,sx1,staff_top+k*10,STAFF,2)
    melody=["C","E","G","A","G","E","D","C"]; steps=[0,2,4,5,4,2,1,0]
    for i,(letter,st) in enumerate(zip(melody,steps)):
        nx=sx0+(i+0.5)*(sx1-sx0)/8; ny=staff_top+40-st*5
        ellipse(nx,ny,13,9,GB,True); line(nx+12,ny-3,nx+12,ny-34,GB,3)
        text(nx,staff_top+50,letter,3,WHITE)
    text(512,962,"FIRST NOTE - DETAIL PASSPORT - SOUNDCHECK",2,MUTED,1)
    # PNG encode (filter 0 per row)
    raw=b''.join(b'\x00'+bytes(buf[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',W,H,8,2,0,0,0))
    png+=chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
    out="/output/entry.png"
    try:
        os.makedirs("/output",exist_ok=True)
        with open(out,"wb") as f: f.write(png)
    except OSError:
        out="entry.png"
        with open(out,"wb") as f: f.write(png)
    print(f"Wrote {out}: {W}x{H} PNG, {len(png)} bytes")
if __name__=="__main__": main()
