"""Generate the app icons for the Guci homepage.

Usage (from the project root):
    python tools/generate_icons.py

Requires Pillow. The generated PNGs live in assets/.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SIZE = 1024
BG = (7, 10, 16)
ACCENT_A = (94, 234, 212)
ACCENT_B = (139, 147, 255)


def lerp(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def diagonal_gradient(size, start, end):
    image = Image.new("RGB", (size, size))
    pixels = image.load()
    for y in range(size):
        for x in range(size):
            pixels[x, y] = lerp(start, end, (x + y) / (2 * (size - 1)))
    return image


def find_font(size):
    candidates = [
        Path("C:/Windows/Fonts/segoeuib.ttf"),
        Path("C:/Windows/Fonts/arialbd.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
        Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default()


def make_icon(size):
    canvas = Image.new("RGB", (size, size), BG)
    draw = ImageDraw.Draw(canvas)

    # Soft corner glows, baked in at high resolution then downscaled.
    glow = Image.new("RGB", (size, size), BG)
    glow_draw = ImageDraw.Draw(glow)
    glow_draw.ellipse(
        (size * 0.42, -size * 0.18, size * 1.2, size * 0.6),
        fill=(22, 52, 62),
    )
    glow_draw.ellipse(
        (-size * 0.25, size * 0.48, size * 0.5, size * 1.25),
        fill=(30, 28, 58),
    )
    canvas = Image.blend(canvas, glow, 0.55)
    draw = ImageDraw.Draw(canvas)

    font_size = int(size * 0.66)
    font = find_font(font_size)
    text = "G"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    x = (size - text_w) / 2 - bbox[0]
    y = (size - text_h) / 2 - bbox[1] - size * 0.01

    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).text((x, y), text, font=font, fill=255)
    gradient = diagonal_gradient(size, ACCENT_A, ACCENT_B)
    canvas.paste(gradient, (0, 0), mask)

    # Small accent dot, echoing the "Guci." wordmark.
    r = size * 0.035
    cx, cy = size * 0.76, size * 0.76
    draw = ImageDraw.Draw(canvas)
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=ACCENT_A)

    return canvas


def main():
    assets = Path(__file__).resolve().parent.parent / "assets"
    assets.mkdir(parents=True, exist_ok=True)

    master = make_icon(SIZE)

    for size, name in [
        (180, "apple-touch-icon.png"),
        (192, "icon-192.png"),
        (512, "icon-512.png"),
    ]:
        master.resize((size, size), Image.LANCZOS).save(assets / name, optimize=True)
        print(f"wrote assets/{name} ({size}x{size})")


if __name__ == "__main__":
    main()
