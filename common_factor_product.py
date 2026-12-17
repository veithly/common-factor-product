"""Exact multi-bank product intersection for distinct positive integers."""

from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from typing import Iterable, Iterator

Pair = tuple[int, int]


@dataclass(frozen=True)
class ProductCertificate:
    """One product and one ascending, distinct-factor pair per input bank."""

    product: int
    pairs: tuple[Pair, ...]


def _positive_integer(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _pairs(values: tuple[int, ...], low: int, high: int) -> Iterator[tuple[int, Pair]]:
    for i, a in enumerate(values[:-1]):
        left = bisect_left(values, (low+a-1)//a, i+1)
        right = bisect_right(values, high//a, left)
        if high//a < values[i+1]:
            break
        for j in range(left, right):
            b = values[j]
            yield a*b, (a,b)


def common_product(
    banks: Iterable[Iterable[int]], *, min_product: int = 1,
    max_product: int | None = None
) -> ProductCertificate | None:
    """Find a product with a distinct factor pair in every bank, or None.

    Inputs may be one-shot iterables. Repeated values collapse. Bounds are
    inclusive, and integer arithmetic is exact. The result is deterministic,
    but the returned product need not be the smallest.

    >>> common_product([[2, 6], [3, 4]])
    ProductCertificate(product=12, pairs=((2, 6), (3, 4)))
    >>> common_product([[2, 2], [1, 4]]) is None
    True
    """
    if not _positive_integer(min_product) or (
        max_product is not None and not _positive_integer(max_product)
    ):
        raise ValueError("product bounds must be positive integers")
    if max_product is not None and max_product < min_product:
        raise ValueError("the maximum falls below the minimum")

    values = []
    for bank in banks:
        seen: set[int] = set()
        for value in bank:
            if not _positive_integer(value):
                raise ValueError("factor values must be positive integers")
            seen.add(value)
        values.append(tuple(sorted(seen)))
    if not values or any(len(row) < 2 for row in values):
        return None

    low = max(min_product, max(v[0]*v[1] for v in values))
    high = min(v[-1]*v[-2] for v in values)
    if max_product is not None:
        high = min(high,max_product)
    if low > high:
        return None

    order = sorted(range(len(values)), key=lambda i: len(values[i]))
    shared = set(values[order[0]])
    for i in order[1:]:
        shared.intersection_update(values[i])
        if len(shared) < 2:
            break
    immediate = next(_pairs(tuple(sorted(shared)), low, high), None)
    if immediate is not None:
        p,pair = immediate
        return ProductCertificate(p, (pair,)*len(values))

    # Keep only products still alive, and stream the final bank. This limits
    # product-map cardinality to that of the smallest bank.
    seed = order[0]
    last = order[-1]
    if seed == last:
        return None
    candidates = {}
    for p,pair in _pairs(values[seed],low,high):
        candidates.setdefault(p,(pair,))
    for i in order[1:-1]:
        updated = {}
        for p,pair in _pairs(values[i],low,high):
            if p in candidates:
                updated.setdefault(p, candidates[p]+(pair,))
        candidates = updated
        if not candidates:
            return None
    for p,pair in _pairs(values[last],low,high):
        if p in candidates:
            by_index = dict(zip(order,candidates[p]+(pair,)))
            return ProductCertificate(p,tuple(by_index[i] for i in range(len(values))))
    return None
