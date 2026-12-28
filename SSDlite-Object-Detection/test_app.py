import unittest
from pathlib import Path
from app import detect

class DetectionTests(unittest.TestCase):
    def test_sample(self):
        result=detect(Path(__file__).with_name('sample.jpg').read_bytes())
        self.assertTrue(any(o['label']=='dog' and o['score']>.4 for o in result['objects']))
        for obj in result['objects']:
            self.assertTrue(all(0<=v<=1 for v in obj['box']))

    def test_invalid_image(self):
        with self.assertRaises(OSError):
            detect(b'not an image')

if __name__=='__main__':
    unittest.main()
