#!/usr/bin/env python3
"""Rebuild index.html from index.template.html by scanning Assets/.

Each sub-folder of Assets/ becomes a gallery category (the folder name is the
tab label). Add, remove or move photos, then run:   python3 build.py
"""
import hashlib, html, os, re, urllib.parse

ASSETS = "Assets"
EXTS = (".jpg", ".jpeg", ".png", ".webp", ".avif")

# Optional: hide screenshot bars. Key = file name, value = visible aspect ratio (width/height).
CROPS = {
    "photo_2026-12-22_17-18-04_21669.jpg": "720/336",
    "photo_2026-12-22_17-18-04_21676.jpg": "720/336",
    "photo_2026-12-22_18-49-25_54.jpg": "720/336",
    "photo_2026-12-22_18-50-15_116.jpg": "720/336",
    "photo_2026-12-22_17-18-04_21674.jpg": "1280/678",
}
# Optional: tab order (folder names). Folders not listed come after, alphabetically.
ORDER = ["event and convention signage", "windows", "wallpaper", "commercial vehicles", "airplanes", "billboards", "others"]
# Optional: custom tab labels. Otherwise the folder name is title-cased ("and" -> "&").
LABELS = {"airplanes": "Aircraft", "wallpaper": "Wall Graphics"}

def label(folder):
    if folder in LABELS: return LABELS[folder]
    return " ".join(w if w == "&" else w.capitalize() for w in folder.replace(" and ", " & ").split())

def slug(folder): return re.sub(r"[^a-z0-9]+", "-", folder.lower()).strip("-")

folders = [d for d in os.listdir(ASSETS) if os.path.isdir(os.path.join(ASSETS, d)) and not d.startswith(".")]
folders.sort(key=lambda d: (ORDER.index(d) if d in ORDER else len(ORDER), d.lower()))

seen, cats, n = set(), [], 0
for fol in folders:
    items = []
    for f in sorted(os.listdir(os.path.join(ASSETS, fol))):
        if not f.lower().endswith(EXTS) or f.startswith("."): continue
        path = f"{ASSETS}/{fol}/{f}"
        h = hashlib.md5(open(path, "rb").read()).hexdigest()
        if h in seen: print("skipped duplicate:", path); continue
        seen.add(h); items.append((path, f))
    if items: cats.append((fol, items))

buttons = []
for fol, items in cats:
    for path, f in items:
        n += 1
        ar = CROPS.get(f)
        a = f' data-ar="{ar}"' if ar else ""
        st = f' style="aspect-ratio:{ar};object-fit:cover"' if ar else ""
        alt = html.escape(f"{label(fol)} vinyl installation photo {n}")
        buttons.append(f'    <button type="button" data-cat="{slug(fol)}"{a} aria-label="View photo {n}"><img src="{urllib.parse.quote(path)}" alt="{alt}" loading="lazy"{st}></button>')

chips = [f'<button class="chip" data-f="all" aria-pressed="true">All <span>{n}</span></button>']
for fol, items in cats:
    chips.append(f'<button class="chip" data-f="{slug(fol)}" aria-pressed="false">{html.escape(label(fol))} <span>{len(items)}</span></button>')
filters = '<div class="filters" role="group" aria-label="Filter by category">' + "".join(chips) + "</div>"

out = open("index.template.html").read().replace("<!--FILTERS-->", filters).replace("<!--GALLERY-->", "\n".join(buttons))
open("index.html", "w").write(out)
print(f"Built index.html: {n} photos in {len(cats)} categories ->", ", ".join(f"{label(f)} ({len(i)})" for f, i in cats))
