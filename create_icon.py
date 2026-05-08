from PIL import Image, ImageDraw
import os

ICON_PATH = os.path.join(os.path.dirname(__file__), "icon.ico")


def create_icon():
    if os.path.exists(ICON_PATH):
        return ICON_PATH

    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    draw.rectangle([4, 4, 59, 59], fill=(0, 200, 100, 255), outline=(0, 160, 80, 255), width=2)

    draw.rectangle([14, 20, 20, 46], fill=(0, 0, 0, 180))
    draw.rectangle([26, 14, 32, 46], fill=(0, 0, 0, 180))
    draw.rectangle([38, 8, 44, 46], fill=(0, 0, 0, 180))
    draw.rectangle([50, 24, 56, 46], fill=(0, 0, 0, 180))

    sizes = [256, 128, 64, 48, 32, 16]
    img.save(ICON_PATH, format="ICO", sizes=[(s, s) for s in sizes])
    return ICON_PATH


if __name__ == "__main__":
    create_icon()
    print(f"Icon created: {ICON_PATH}")
