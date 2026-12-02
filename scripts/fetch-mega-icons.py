"""
Download the 124 Mega Stone icons referenced by the developer docs.

Source : https://magickappy.github.io/boundless-black-2/docs/<icon>
Output : public/img/mega/<basename>
"""
import json
import os
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = r"d:\wangzhan\boundlessblack2"
BASE = "https://magickappy.github.io/boundless-black-2/docs/"
OUT = os.path.join(ROOT, "public", "img", "mega")
DATA = os.path.join(ROOT, "data", "mega-evolution.json")

os.makedirs(OUT, exist_ok=True)


def collect_icons():
    entries = json.load(open(DATA, encoding="utf-8"))["entries"]
    icons = []
    seen = set()
    for e in entries:
        ic = e.get("icon")
        if ic and ic not in seen:
            seen.add(ic)
            icons.append(ic)
    return icons


def fetch(icon):
    name = os.path.basename(icon)
    dest = os.path.join(OUT, name)
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return ("cached", name, os.path.getsize(dest))
    url = BASE + icon
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read()
            if len(data) < 100:
                raise ValueError(f"too small ({len(data)} bytes)")
            with open(dest, "wb") as f:
                f.write(data)
            return ("ok", name, len(data))
        except urllib.error.HTTPError as ex:
            if ex.code == 404:
                return ("404", name, 0)
            if attempt == 2:
                return (f"http{ex.code}", name, 0)
        except Exception:
            if attempt == 2:
                return ("error", name, 0)
    return ("error", name, 0)


def main():
    icons = collect_icons()
    print(f"unique icons: {len(icons)}")
    ok = cached = fail = 0
    total = 0
    failures = []
    with ThreadPoolExecutor(max_workers=16) as pool:
        futs = [pool.submit(fetch, ic) for ic in icons]
        for i, f in enumerate(as_completed(futs), 1):
            status, name, size = f.result()
            if status == "ok":
                ok += 1
                total += size
            elif status == "cached":
                cached += 1
                total += size
            else:
                fail += 1
                failures.append((status, name))
            if i % 25 == 0:
                print(f"  ...{i}/{len(icons)}")

    print(f"\ndownloaded: {ok} | cached: {cached} | failed: {fail} | total {total/1024:.1f} KB")
    if failures:
        print("failures:")
        for s, n in failures[:20]:
            print(f"  {s} {n}")


if __name__ == "__main__":
    main()
