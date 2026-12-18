"""Procedural RGB portrait; no external assets or dependencies."""
import math
import struct
import zlib
from pathlib import Path

W, H = 160, 192

def portrait():
    pixels = []
    for y in range(H):
        row = []
        for x in range(W):
            X, Y = x-80, y-83
            c = (24+y//8, 48+y//5, 67+y//5)
            if (X/72)**2+((Y-112)/48)**2 < 1:
                c = (35, 70, 99)
            if abs(X)<17 and 25<Y<76:
                c = (170, 105, 76)
            if (X/47)**2+((Y+4)/59)**2 < 1:
                c = (43, 29, 30)
            if (X/39)**2+(Y/48)**2 < 1:
                light = int(20*(1-X/40)-0.18*abs(Y))
                c = (min(255,205+light), 139+light, 105+light)
            if (X/44)**2+((Y+29)/30)**2 < 1 and Y < -18 + 0.22*X:
                c = (48+int(9*math.sin(x/4)), 31, 29)
            for eye in (-16,16):
                if ((X-eye)/9)**2+((Y+8)/3)**2 < 1:
                    c = (239,222,204)
                if ((X-eye)/3)**2+((Y+8)/3)**2 < 1:
                    c = (52,36,29)
                if abs(X-eye)<9 and -17<Y<-14:
                    c = (75,43,35)
            if abs(X-2)<3 and -4<Y<12:
                c = (185,113,83)
            if (X/11)**2+((Y-23)/3)**2 < 1:
                c = (129,64,61)
            if Y>76 and abs(X)<(Y-76)*0.65:
                c = (225,228,220)
            row.append(c)
        pixels.append(row)
    return pixels

def png(pixels):
    h,w=len(pixels),len(pixels[0])
    def chunk(kind,data):
        return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
    raw=b"".join(bytes([0])+bytes(v for p in row for v in p) for row in pixels)
    return bytes.fromhex("89504e470d0a1a0a")+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(raw))+chunk(b"IEND",b"")

if __name__ == "__main__":
    Path("portrait.png").write_bytes(png(portrait()))
