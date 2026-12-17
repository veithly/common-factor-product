# Common Factor Product

Find one integer that is the product of two different values in **each** of several inputs. Matching pairs may differ between inputs. The certificate is exact, uses arbitrary-precision integers, and preserves input order.

    >>> from common_factor_product import common_product
    >>> common_product([[2, 6], [3, 4], [1, 12]])
    ProductCertificate(product=12, pairs=((2, 6), (3, 4), (1, 12)))
    >>> common_product([[1, 3, 7], [2, 4, 5]]) is None
    True
    >>> common_product([[2, 3, 4, 6], [3, 4, 5]], max_product=11) is None
    True

Input factors are positive integers. Duplicates are removed, so repeating a value does not license a square using the same value twice. Assign an inclusive search interval with `min_product` and `max_product`. An empty input or an input with a bank containing fewer than two distinct values returns `None`. Invalid factors or bounds raise `ValueError`.

The implementation uses sorted banks and exact product-range pruning. It starts from the smallest bank and retains only products represented in all banks seen so far instead of materializing all product sets. In the worst case it still visits a quadratic number of pairs in each bank. Product-map cardinality is bounded by the number of distinct products in the smallest bank, and each retained entry stores one pair per processed bank. The output is deterministic but is not necessarily the minimum valid product.

Python 3.10+. No dependencies.

    python -m unittest -q
    python -m doctest README.md common_factor_product.py

MIT license.
