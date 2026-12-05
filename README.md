# bloom-filter

A Bloom filter in pure Python, sized from a target false-positive rate, using double hashing over BLAKE2b digests.

## What is here

- `bloom/filter.py` - `optimal_params` (the standard m and k formulas), `BloomFilter` with `add`, `in`, `update`, `byte_size`, `fill_ratio` and `theoretical_fp`.
- `tests/test_filter.py` - no false negatives, measured false-positive rate, byte sizing, str/int/bytes keys, bad parameters.
- `demo.py` - measured vs theoretical false-positive rate at 50k keys, throughput, fill growth, a dedupe pass.

## Run it

```
python3 -m pytest -q        # standard library only
python3 demo.py
```

## Real output (`python3 demo.py`, this machine)

```
inserting 50000 keys, measuring false positives on 50000 unseen keys

 target fp       bits  hashes       KB  measured fp   theory
       0.1     239627       3       29       0.1007   0.1007
           insert 0.11s, 462,646 keys/s; lookup 0.11s, 469,492 lookups/s
      0.01     479253       7       59       0.0098   0.0100
           insert 0.15s, 342,347 keys/s; lookup 0.13s, 390,912 lookups/s
     0.001     718880      10       88       0.0012   0.0010
           insert 0.17s, 288,216 keys/s; lookup 0.14s, 350,977 lookups/s

fill ratio growth at target fp=0.01
  after  10000 keys: fill=0.136 theory_fp=0.0000
  after  20000 keys: fill=0.253 theory_fp=0.0001
  after  30000 keys: fill=0.354 theory_fp=0.0007
  after  40000 keys: fill=0.442 theory_fp=0.0033
  after  50000 keys: fill=0.518 theory_fp=0.0100

dedupe pass: 10000/10000 known keys skipped without touching the store
```

Tests: `7 passed in 0.10s`

## What the numbers say

- Measured false-positive rates land on the theory: 0.1007 vs 0.1007, 0.0098 vs 0.0100, 0.0012 vs 0.0010. No false negatives in any test, which is the one guarantee a Bloom filter does give.
- Memory is the point: 50,000 keys at a 1% false-positive rate take 59 KB, about 9.6 bits per key, and lookups run at roughly 390k/s single-threaded.
- The fill-ratio table shows why the sizing formula matters: the filter only reaches its design false-positive rate once it is ~52% full at the intended key count. Inserting well beyond `n_items` degrades it quickly, so a filter needs to be sized for the real key count or rebuilt.

## Limits

- No deletion and no counting variant; `items_added` is just a counter, so `theoretical_fp()` assumes nothing was ever removed.
- Single process, in-memory only, no serialisation.
- `bloom-filter` is a bad fit when the answer must be exact: a positive result still needs a lookup in the real store.
