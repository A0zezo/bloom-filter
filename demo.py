import time

from bloom import BloomFilter, optimal_params

N = 50_000
print(f"inserting {N} keys, measuring false positives on {N} unseen keys\n")
print(f"{'target fp':>10} {'bits':>10} {'hashes':>7} {'KB':>8} {'measured fp':>12} {'theory':>8}")
for target in (0.1, 0.01, 0.001):
    bf = BloomFilter(N, target)
    t0 = time.perf_counter()
    bf.update(range(N))
    insert_s = time.perf_counter() - t0
    t0 = time.perf_counter()
    fp = sum(1 for i in range(N, 2 * N) if i in bf) / N
    query_s = time.perf_counter() - t0
    m, k = optimal_params(N, target)
    print(f"{target:>10} {m:>10} {k:>7} {bf.byte_size / 1024:>8.0f} {fp:>12.4f} {bf.theoretical_fp():>8.4f}")
    print(f"{'':>10} insert {insert_s:.2f}s, {N / insert_s:,.0f} keys/s; lookup {query_s:.2f}s, {N / query_s:,.0f} lookups/s")

print("\nfill ratio growth at target fp=0.01")
bf = BloomFilter(N, 0.01)
for chunk in range(5):
    bf.update(range(chunk * N // 5, (chunk + 1) * N // 5))
    print(f"  after {(chunk + 1) * N // 5:>6} keys: fill={bf.fill_ratio:.3f} theory_fp={bf.theoretical_fp():.4f}")

# a real use: skip work for keys already seen
seen = BloomFilter(10_000, 0.01)
seen.update([f"doc-{i}" for i in range(10_000)])
skipped = sum(1 for i in range(10_000) if f"doc-{i}" in seen)
print(f"\ndedupe pass: {skipped}/10000 known keys skipped without touching the store")
