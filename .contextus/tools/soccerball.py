"""Generate a flat vector-style soccer ball icon and render it at arbitrary sizes."""
import math
from PIL import Image, ImageDraw

WHITE = (255, 255, 255, 255)
BLACK = (20, 20, 22, 255)
GREEN_BG = (0, 92, 64, 255)  # nod to Contextus navy-green palette, background layer only


def regular_polygon(cx, cy, r, sides, rotation_deg):
    pts = []
    for i in range(sides):
        a = math.radians(rotation_deg + i * 360 / sides)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def render_ball(size, padding_frac=0.06, transparent=True):
    """Render soccer ball at `size`x`size` px. Returns RGBA Image."""
    S = 2048  # master render resolution, downsampled at the end for AA
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    cx = cy = S / 2
    pad = S * padding_frac
    R = S / 2 - pad

    # ball body
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=WHITE, outline=BLACK, width=int(S * 0.012))

    # circular clip mask for everything drawn after
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse([cx - R, cy - R, cx + R, cy + R], fill=255)

    pattern = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pattern)

    # central pentagon (point-up)
    r1 = R * 0.22
    central = regular_polygon(cx, cy, r1, 5, -90)
    pd.polygon(central, fill=BLACK)

    # 5 surrounding pentagons, one per edge of the central pentagon, spaced
    # so they don't overlap each other or the center -- seam lines below
    # visually bridge the gaps, matching the classic flat soccer-ball icon.
    r2 = r1 * 0.85
    dist = r1 * 3.15
    surround_centers = []
    for i in range(5):
        edge_a = central[i]
        edge_b = central[(i + 1) % 5]
        mx, my = (edge_a[0] + edge_b[0]) / 2, (edge_a[1] + edge_b[1]) / 2
        ang = math.degrees(math.atan2(my - cy, mx - cx))
        px = cx + dist * math.cos(math.radians(ang))
        py = cy + dist * math.sin(math.radians(ang))
        surround_centers.append((px, py, ang))
        poly = regular_polygon(px, py, r2, 5, ang + 90)
        pd.polygon(poly, fill=BLACK)

    # thin seam lines: center pentagon vertices -> nearest surrounding
    # pentagon -> onward to the rim
    seam_w = max(2, int(S * 0.006))
    for px, py, ang in surround_centers:
        rx = cx + R * 0.985 * math.cos(math.radians(ang))
        ry = cy + R * 0.985 * math.sin(math.radians(ang))
        pd.line([px, py, rx, ry], fill=BLACK, width=seam_w)
        pd.line([cx, cy, px, py], fill=BLACK, width=seam_w)

    pattern.putalpha(Image.composite(pattern.split()[3], Image.new("L", (S, S), 0), mask))
    img = Image.alpha_composite(img, pattern)

    if not transparent:
        bg = Image.new("RGBA", (S, S), WHITE)
        img = Image.alpha_composite(bg, img)

    img = img.resize((size, size), Image.LANCZOS)
    return img


def render_mono(size):
    """Flat black silhouette on transparent bg, for the mono tray icon."""
    ball = render_ball(size)
    alpha = ball.split()[3]
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    black = Image.new("RGBA", (size, size), BLACK)
    out = Image.composite(black, out, alpha)
    return out


def render_bg(size):
    return Image.new("RGBA", (size, size), GREEN_BG)


if __name__ == "__main__":
    render_ball(1024).save("/tmp/preview_ball.png")
    print("wrote preview")
