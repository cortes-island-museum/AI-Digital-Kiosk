"""Make small copies of the app's photos for visitors on phones.

Every picture in assets/photos/ and assets/opening-screen/ gets a smaller WebP copy
under assets/phone/, with ".webp" added to its name:

    assets/photos/kayaking.jpg  ->  assets/phone/photos/kayaking.jpg.webp

The originals are never changed; the kiosk and computers keep using them.
GitHub runs this by itself whenever photos change on the main branch
(see .github/workflows/phone-photos.yml), so nobody has to run it by hand.
Only new or changed photos are processed, and copies of deleted photos are removed.
"""
import hashlib
import io
import json
import sys
from pathlib import Path

from PIL import Image, ImageCms, ImageOps

ASSETS = Path(__file__).resolve().parents[2] / 'assets'
OUT = ASSETS / 'phone'
RECORD = OUT / 'made-from.json'   # which original each copy was made from
EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp'}

# Shorter side of each copy, in pixels. Photos fill a box about 300 px wide on a phone,
# and phone screens have 2-3 dots per px. The opening picture fills the whole screen.
SHORT_SIDE = {'photos': 640, 'opening-screen': 1000}
QUALITY = 68


def make_copy(source, target, short_side):
    with Image.open(source) as original:
        profile = original.info.get('icc_profile')
        image = ImageOps.exif_transpose(original)
        has_alpha = image.mode in ('RGBA', 'LA') or 'transparency' in image.info
        if profile:
            try:
                image = ImageCms.profileToProfile(
                    image, ImageCms.ImageCmsProfile(io.BytesIO(profile)),
                    ImageCms.createProfile('sRGB'))
            except ImageCms.PyCMSError:
                pass  # unusable colour profile: keep the colours as stored
        image = image.convert('RGBA' if has_alpha else 'RGB')
    scale = short_side / min(image.size)
    if scale < 1:
        image = image.resize([round(side * scale) for side in image.size], Image.LANCZOS)
    target.parent.mkdir(parents=True, exist_ok=True)
    image.save(target, 'WEBP', quality=QUALITY, method=6, icc_profile=None, exif=b'')


def main():
    old = json.loads(RECORD.read_text()) if RECORD.exists() else {}
    new = {}
    for folder, short_side in SHORT_SIDE.items():
        for source in sorted((ASSETS / folder).iterdir()):
            if source.suffix.lower() not in EXTENSIONS:
                continue
            name = f'{folder}/{source.name}'
            fingerprint = hashlib.sha256(
                f'{short_side}/{QUALITY}/'.encode() + source.read_bytes()).hexdigest()
            target = OUT / f'{name}.webp'
            if old.get(name) != fingerprint or not target.exists():
                try:
                    make_copy(source, target, short_side)
                except Exception as error:
                    # The app shows the original when there is no phone copy.
                    print(f'::warning::Could not make a phone copy of {name}: {error}')
                    target.unlink(missing_ok=True)
                    continue
                print('made', target.relative_to(ASSETS))
            new[name] = fingerprint
    wanted = {OUT / f'{name}.webp' for name in new}
    for copy in OUT.rglob('*.webp'):
        if copy not in wanted:
            copy.unlink()
            print('removed', copy.relative_to(ASSETS))
    OUT.mkdir(exist_ok=True)
    RECORD.write_text(json.dumps(new, indent=1, sort_keys=True) + '\n')


if __name__ == '__main__':
    sys.exit(main())
