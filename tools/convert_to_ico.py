"""
Small helper to convert an image (PNG/JPG) to ICO using Pillow.
Usage:
    python tools\convert_to_ico.py ../image.png ../assets/app_icon.ico

It installs Pillow if missing.
"""
import sys
import os

try:
    from PIL import Image
except Exception:
    print('Pillow not found. Installing...')
    os.system(f'python -m pip install pillow')
    from PIL import Image


def convert(src, dst, sizes=(256, 128, 64, 48, 32, 16)):
    img = Image.open(src).convert('RGBA')
    # Ensure destination directory exists
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    # Pillow can save multiple sizes into an .ico by passing sizes
    img.save(dst, format='ICO', sizes=[(s, s) for s in sizes])
    print(f'Wrote {dst}')


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print('Usage: python tools\\convert_to_ico.py <source_image> <dest_ico>')
        print('Example: python tools\\convert_to_ico.py image.png assets\\app_icon.ico')
        sys.exit(1)
    src = sys.argv[1]
    dst = sys.argv[2]
    if not os.path.exists(src):
        print('Source image not found:', src)
        sys.exit(1)
    convert(src, dst)
