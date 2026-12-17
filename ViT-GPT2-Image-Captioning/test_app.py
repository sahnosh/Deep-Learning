import unittest
from pathlib import Path
from app import caption

class CaptionTest(unittest.TestCase):
    def test_sample(self):
        description=caption(Path("dog.jpg").read_bytes())
        print(description)
        self.assertIn('dog',description.lower())

    def test_invalid(self):
        with self.assertRaises(OSError):
            caption(b'Not an image')

    @unittest.skipUnless(Path('tests/cats.png').exists(),'optional COCO example')
    def test_second_photo(self):
        description=caption(Path("tests/cats.png").read_bytes())
        print(description)
        self.assertIn('cat',description.lower())

if __name__=='__main__':
    unittest.main()
