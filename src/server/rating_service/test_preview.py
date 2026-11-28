import unittest
from preview import preview_delta

class PreviewTests(unittest.TestCase):
    def test_equal_win(self):
        self.assertEqual(preview_delta([1500],[1500],1),(16,-16))
    def test_equal_draw(self):
        self.assertEqual(preview_delta([1500],[1500],.5),(0,0))
    def test_underdog(self):
        self.assertGreater(preview_delta([1200],[1800],1)[0],16)
    def test_favorite(self):
        self.assertLess(preview_delta([1800],[1200],1)[0],16)
    def test_formats(self):
        for n in range(1,5):
            with self.subTest(n=n):
                x,y=preview_delta([1500]*n,[1600]*n,1)
                self.assertEqual(n*x+n*y,0)
    def test_invalid(self):
        for a,b,s in [([],[],1),([1],[1,2],1),([1]*5,[1]*5,1),([float('nan')],[1],1),([1],[1],2)]:
            with self.subTest(a=a,b=b,s=s), self.assertRaises(ValueError):
                preview_delta(a,b,s)

if __name__=='__main__': unittest.main()
