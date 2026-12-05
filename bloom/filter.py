"""Bloom filter with double hashing, sized from a target false-positive rate."""
from __future__ import annotations

import hashlib
import math


def optimal_params(n_items: int, fp_rate: float):
    """(m bits, k hashes) for n items at the requested false-positive rate."""
    if n_items <= 0:
        raise ValueError("n_items must be positive")
    if not 0 < fp_rate < 1:
        raise ValueError("fp_rate must be in (0, 1)")
    m = math.ceil(-n_items * math.log(fp_rate) / (math.log(2) ** 2))
    k = max(1, round(m / n_items * math.log(2)))
    return m, k


def _digest(data: bytes, person: bytes) -> int:
    h = hashlib.blake2b(data, digest_size=8, person=person)
    return int.from_bytes(h.digest(), "big")


class BloomFilter:
    def __init__(self, n_items: int, fp_rate: float = 0.01, m: int | None = None,
                 k: int | None = None):
        auto_m, auto_k = optimal_params(n_items, fp_rate)
        self.m = m or auto_m
        self.k = k or auto_k
        self.bits = bytearray((self.m + 7) // 8)
        self.items_added = 0

    # ---------- hashing ----------
    def positions(self, item):
        if isinstance(item, str):
            data = item.encode("utf-8")
        elif isinstance(item, int):
            data = b"i" + str(item).encode("ascii")
        elif isinstance(item, bytes):
            data = item
        else:
            raise TypeError(f"unsupported item type: {type(item)!r}")
        h1 = _digest(data, b"bloom-1")
        h2 = _digest(data, b"bloom-2") | 1  # odd stride, so k steps spread out
        return [(h1 + i * h2) % self.m for i in range(self.k)]

    # ---------- operations ----------
    def add(self, item) -> None:
        for p in self.positions(item):
            self.bits[p >> 3] |= 1 << (p & 7)
        self.items_added += 1

    def __contains__(self, item) -> bool:
        return all(self.bits[p >> 3] & (1 << (p & 7)) for p in self.positions(item))

    def update(self, items) -> None:
        for it in items:
            self.add(it)

    # ---------- introspection ----------
    @property
    def byte_size(self) -> int:
        return len(self.bits)

    @property
    def fill_ratio(self) -> float:
        set_bits = sum(bin(b).count("1") for b in self.bits)
        return set_bits / self.m

    def theoretical_fp(self, n_inserted: int | None = None) -> float:
        n = self.items_added if n_inserted is None else n_inserted
        return (1 - math.exp(-self.k * n / self.m)) ** self.k
