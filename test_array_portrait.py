import unittest
import struct
import zlib
from array_portrait import portrait, png, W, H

class PortraitTests(unittest.TestCase):
    def test_pixels(self):
        p=portrait()
        self.assertEqual(len(p),H)
        self.assertTrue(all(len(r)==W for r in p))
        self.assertTrue(all(len(c)==3 and all(0<=v<=255 for v in c) for r in p for c in r))
        self.assertGreater(len(set(c for r in p for c in r)),50)
    def test_png(self):
        p=portrait()
        data=png(p)
        self.assertEqual(data[:8],bytes.fromhex("89504e470d0a1a0a"))
        self.assertEqual(struct.unpack(">II",data[16:24]),(W,H))
        n=struct.unpack(">I",data[33:37])[0]
        self.assertEqual(data[37:41],b"IDAT")
        raw=zlib.decompress(data[41:41+n])
        self.assertEqual(raw,b"".join(bytes([0])+bytes(v for c in r for v in c) for r in p))
if __name__=="__main__":
    unittest.main()
