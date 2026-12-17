from itertools import combinations
from random import Random
import unittest

from common_factor_product import ProductCertificate, common_product


class ProductIntersectionTests(unittest.TestCase):
    def test_distinct_factorizations(self):
        self.assertEqual(common_product([[1,42],[2,21],[3,14],[6,7]]),
                         ProductCertificate(42,((1,42),(2,21),(3,14),(6,7))))

    def test_order_and_iterators(self):
        self.assertEqual(common_product(iter(map(iter,([7,2,3],[6,1],[3,2])))),
                         ProductCertificate(6,((2,3),(1,6),(2,3))))

    def test_intersection_fast_path(self):
        self.assertEqual(common_product([[4,5],[1,4,5],[4,5,9]]),
                         ProductCertificate(20,((4,5),)*3))

    def test_duplicates_and_empty(self):
        for banks in ([], [[2]], [[2,2],[1,4]], [[],[1,2]], [[1,2],[2,4]]):
            self.assertIsNone(common_product(banks))

    def test_large_and_product_bounds(self):
        big=10**200
        self.assertEqual(common_product([[1,6*big],[2,3*big],[3,2*big]]).product,6*big)
        self.assertEqual(common_product([[1,2,3,4]], min_product=6,max_product=6).product,6)
        self.assertIsNone(common_product([[1,2,3,4],[2,4]],max_product=7))

    def test_bad_data(self):
        for bad in (-1,0,2.5,False,True,"2",None):
            with self.assertRaises(ValueError):
                common_product([[bad,3]])
            with self.assertRaises(ValueError):
                common_product([[1,3]],min_product=bad)
        with self.assertRaises(ValueError):
            common_product([[1,3]],min_product=6,max_product=5)

    def test_random_against_complete_product_sets(self):
        rng=Random(72239)
        for k in range(2500):
            banks=[[rng.randrange(1,41) for _ in range(rng.randrange(15))]
                   for _ in range(rng.randrange(1,6))]
            low,high=sorted(rng.sample(range(1,1200),2))
            product_sets=[{a*b for a,b in combinations(set(row),2) if low<=a*b<=high}
                          for row in banks]
            expected=set.intersection(*product_sets)
            got=common_product(banks,min_product=low,max_product=high)
            with self.subTest(k=k):
                self.assertEqual(got is None,not expected)
                if got is not None:
                    self.assertIn(got.product,expected)
                    self.assertEqual(len(got.pairs),len(banks))
                    for bank,(a,b) in zip(banks,got.pairs):
                        self.assertLess(a,b)
                        self.assertIn(a,bank)
                        self.assertIn(b,bank)
                        self.assertEqual(a*b,got.product)


if __name__=="__main__":
    unittest.main()
