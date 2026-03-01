#!/usr/bin/env python3
"""
Generate placeholder PWA icons for EcoSaksham.
Requires: pip install Pillow
"""
import os

try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

SIZES = [72, 96, 128, 144, 152, 192, 512]
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "static", "icons")
os.makedirs(OUTPUT_DIR, exist_ok=True)

def generate_icon(size):
    bg_color   = (46, 125, 50)    # eco-green
    text_color = (255, 255, 255)

    img  = Image.new("RGB", (size, size), bg_color)
    draw = ImageDraw.Draw(img)

    # Circle
    margin = size // 8
    draw.ellipse([margin, margin, size - margin, size - margin],
                 fill=(56, 142, 60), outline=(255, 255, 255), width=max(1, size // 40))

    # Text "♻"
    font_size = size // 2
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", font_size)
    except Exception:
        font = ImageFont.load_default()

    text = "E"   # Simple placeholder
    bbox = draw.textbbox((0, 0), text, font=font)
    tw   = bbox[2] - bbox[0]
    th   = bbox[3] - bbox[1]
    draw.text(((size - tw) / 2, (size - th) / 2 - size//20), text, fill=text_color, font=font)

    path = os.path.join(OUTPUT_DIR, f"icon-{size}.png")
    img.save(path, "PNG")
    print(f"  Created {path}")

if __name__ == "__main__":
    if not HAS_PIL:
        print("Pillow not installed. Creating empty placeholder icons...")
        # Create tiny 1x1 valid PNG as placeholder
        MINIMAL_PNG = (
            b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01'
            b'\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00'
            b'\x0cIDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x05\x18\xd8N'
            b'\x00\x00\x00\x00IEND\xaeB`\x82'
        )
        for size in SIZES:
            path = os.path.join(OUTPUT_DIR, f"icon-{size}.png")
            with open(path, "wb") as f:
                f.write(MINIMAL_PNG)
            print(f"  Placeholder {path}")
    else:
        print("Generating EcoSaksham PWA icons...")
        for size in SIZES:
            generate_icon(size)

    print("\nDone! Icons created in static/icons/")
    print("Replace with your actual branded icons before production deployment.")
