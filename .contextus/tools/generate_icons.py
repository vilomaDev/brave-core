import subprocess
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, "/private/tmp/claude-501/-Users-diego-vdev-contextus/6b1f4b9c-5641-4744-a867-102a954751e3/scratchpad/icongen")
from soccerball import render_ball, render_mono, render_bg

REPO = Path("/Users/diego/vdev/contextus/browser/brave-core")
TARGETS = Path("/private/tmp/claude-501/-Users-diego-vdev-contextus/6b1f4b9c-5641-4744-a867-102a954751e3/scratchpad/icongen/targets.txt")

_cache = {}


def ball(size):
    if size not in _cache:
        _cache[size] = render_ball(size)
    return _cache[size]


def process_png(path: Path):
    with Image.open(path) as im:
        w, h = im.size
    size = max(w, h)
    name = path.name.lower()
    if "background" in name:
        img = render_bg(size)
    elif "mono" in name:
        img = render_mono(size)
    else:
        img = ball(size)
    if (w, h) != (size, size):
        img = img.resize((w, h), Image.LANCZOS)
    img.save(path)
    return f"png {path} -> {w}x{h}"


def process_ico(path: Path):
    try:
        with Image.open(path) as im:
            sizes = sorted({s[0] for s in getattr(im, "ico").sizes()} | {im.size[0]})
    except Exception:
        sizes = [16, 32, 48, 256]
    if not sizes:
        sizes = [16, 32, 48, 256]
    base = ball(256)
    imgs = [base.resize((s, s), Image.LANCZOS) for s in sizes]
    imgs[-1].save(path, sizes=[(s, s) for s in sizes])
    return f"ico {path} -> sizes {sizes}"


def process_icns(path: Path):
    iconset = path.parent / f"_{path.stem}.iconset"
    iconset.mkdir(exist_ok=True)
    spec = [
        ("icon_16x16.png", 16), ("icon_16x16@2x.png", 32),
        ("icon_32x32.png", 32), ("icon_32x32@2x.png", 64),
        ("icon_128x128.png", 128), ("icon_128x128@2x.png", 256),
        ("icon_256x256.png", 256), ("icon_256x256@2x.png", 512),
        ("icon_512x512.png", 512), ("icon_512x512@2x.png", 1024),
    ]
    for fname, sz in spec:
        ball(sz).save(iconset / fname)
    subprocess.run(
        ["iconutil", "-c", "icns", "-o", str(path), str(iconset)],
        check=True,
    )
    subprocess.run(["rm", "-rf", str(iconset)], check=True)
    return f"icns {path}"


def main():
    lines = [REPO / l.strip() for l in TARGETS.read_text().splitlines() if l.strip()]
    results = []
    for p in lines:
        if not p.exists():
            results.append(f"MISSING {p}")
            continue
        suf = p.suffix.lower()
        if suf == ".png":
            results.append(process_png(p))
        elif suf == ".ico":
            results.append(process_ico(p))
        elif suf == ".icns":
            results.append(process_icns(p))
        else:
            results.append(f"SKIP {p}")
    for r in results:
        print(r)
    print(f"\n{len(results)} files processed")


if __name__ == "__main__":
    main()
