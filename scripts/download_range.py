"""Range-parallel downloader for large files on slow connections.

Usage: python download_range.py <url> <output> <total_bytes> [threads]
"""
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

url, out, total = sys.argv[1], sys.argv[2], int(sys.argv[3])
threads = int(sys.argv[4]) if len(sys.argv) > 4 else 16
chunk = (total + threads - 1) // threads


def fetch(i):
    start = i * chunk
    end = min(start + chunk, total) - 1
    for _ in range(8):
        try:
            req = urllib.request.Request(
                url,
                headers={"Range": f"bytes={start}-{end}", "User-Agent": "Mozilla/5.0"},
            )
            with urllib.request.urlopen(req, timeout=180) as r:
                data = r.read()
            if len(data) == end - start + 1:
                return i, data
        except Exception:
            pass
    return i, None


parts = {}
with ThreadPoolExecutor(max_workers=threads) as ex:
    for i, data in ex.map(fetch, range(threads)):
        parts[i] = data
        print(f"  chunk {i + 1}/{threads}: {'ok' if data else 'FAIL'}")

if any(v is None for v in parts.values()):
    print("FAILED: some chunks missing")
    sys.exit(1)

with open(out, "wb") as f:
    for i in range(threads):
        f.write(parts[i])
print(f"OK {out} {total:,} bytes")
