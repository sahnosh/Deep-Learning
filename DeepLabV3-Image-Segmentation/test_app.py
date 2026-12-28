import base64, io, unittest
from pathlib import Path
from PIL import Image
from app import segment

class SegmentationTests(unittest.TestCase):
    def test_sample(self):
        result=segment(Path(__file__).with_name('sample.jpg').read_bytes())
        self.assertTrue(any(c['name']=='dog' for c in result['classes']))
        with Image.open(io.BytesIO(base64.b64decode(result['mask']))) as mask:
            self.assertEqual(mask.mode,'RGBA')
            self.assertLessEqual(max(mask.size),768)

    def test_invalid(self):
        with self.assertRaises(OSError):
            segment(b'not an image')

if __name__=='__main__':
    unittest.main()
