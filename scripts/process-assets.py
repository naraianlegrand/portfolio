"""Convert portfolio assets to web-ready WebP (sRGB, no EXIF/ICC), so photos never leak GPS or other metadata.

Usage (from the repo root): python scripts/process-assets.py ../portfolio-assets .
Requires Pillow (pip install pillow). Add a block below for each new asset; re-running is safe and reproduces the same files.
"""
import sys
from pathlib import Path
from PIL import Image, ImageChops

src, repo = Path(sys.argv[1]), Path(sys.argv[2])
images, assets = repo / 'public/images', repo / 'public/assets'


def clean(im):
    # Fresh RGB copy: drops EXIF, XMP and ICC.
    return Image.frombytes('RGB', im.size, im.convert('RGB').tobytes())


def save(im, path, q=82):
    im.save(path, 'WEBP', quality=q, method=6)
    print(path.name, im.size, path.stat().st_size // 1024, 'KB')


def content_bbox(im, bg=(255, 255, 255), tol=30):
    diff = ImageChops.difference(im, Image.new('RGB', im.size, bg)).convert('L').point(lambda p: 255 if p > tol else 0)
    return diff.getbbox()


def tile(im, height, pad, bg=(255, 255, 255), square=False):
    """Trim white margins, then centre the logo on a padded white tile."""
    im = im.crop(content_bbox(im))
    inner_h = height - 2 * pad
    w = round(im.width * inner_h / im.height)
    im = im.resize((w, inner_h), Image.LANCZOS)
    tw = height if square else w + 2 * pad
    if square and w > tw - 2 * pad:  # wide logo in a square tile: fit by width instead
        im = im.resize((tw - 2 * pad, round(im.height * (tw - 2 * pad) / im.width)), Image.LANCZOS)
    out = Image.new('RGB', (tw, height), bg)
    out.paste(im, ((tw - im.width) // 2, (height - im.height) // 2))
    return out


# Film poster (portrait 731x915): native + 480w.
poster = clean(Image.open(src / 'IIM shortfilm Poster award.jpeg'))
# Source is a screenshot: cover the Instagram avatar icon (bottom left) with background from beside it,
# then trim the 2px side borders and the strip of the next post at the bottom.
poster.paste(poster.crop((52, 864, 92, 900)), (8, 864))
poster = poster.crop((2, 0, 729, 908))
save(poster, images / 'film-poster-727.webp')
save(poster.resize((480, round(poster.height * 480 / poster.width)), Image.LANCZOS), images / 'film-poster-480.webp')

# Cloud Tech repo screenshot: drop GitHub's cut-off Symbols panel (right of the code border at x=1444), 1400w like the other repo shots.
cloud = clean(Image.open(src / 'Cloud_Tech_Repo_SS.png')).crop((0, 0, 1452, 832))
save(cloud.resize((1400, round(cloud.height * 1400 / cloud.width)), Image.LANCZOS), assets / 'cloudtech-repo.webp')

# IBM logo: square white tile like the AWS badge (128px, shown at 64px).
save(tile(clean(Image.open(src / 'ibm_logo_for_certs.jpg')), 128, 22, square=True), assets / 'ibm-logo.webp', q=90)

# IELTS: already a red square; 96px (shown at 48px).
save(clean(Image.open(src / 'IELTS Logo.jpeg')).resize((96, 96), Image.LANCZOS), assets / 'ielts-logo.webp', q=90)

# MIFI: keep the full ministry signature on a white tile, 96px tall (shown at 48px).
mifi = Image.open(src / 'mifi_logo.png').convert('RGBA')
flat = Image.new('RGB', mifi.size, (255, 255, 255))
flat.paste(mifi, mask=mifi.split()[3])
save(tile(flat, 96, 10), assets / 'mifi-logo.webp', q=90)

# Databricks Fundamentals badge (transparent PNG, off-centre in its canvas): square white tile, 128px (shown at 64px).
db = Image.open(src / 'Databricks_Certification.png').convert('RGBA')
flat = Image.new('RGB', db.size, (255, 255, 255))
flat.paste(db, mask=db.split()[3])
save(tile(flat, 128, 8, square=True), assets / 'databricks-fundamentals-badge.webp', q=90)

# New-cert toast animation: animated WebP, 320w, metadata stripped, loops like the source GIF.
gif = Image.open(src / 'Celebration.gif')
frames, durations = [], []
for i in range(gif.n_frames):
    gif.seek(i)
    f = clean(gif)
    frames.append(f.resize((320, round(f.height * 320 / f.width)), Image.LANCZOS))
    durations.append(gif.info.get('duration', 60))
out = assets / 'celebration.webp'
frames[0].save(out, 'WEBP', save_all=True, append_images=frames[1:], duration=durations, loop=0, quality=70, method=6)
print(out.name, frames[0].size, len(frames), 'frames', out.stat().st_size // 1024, 'KB')

# HUKUM — Tiger's Timer (side project, Dec 2026): screenshots of the live site (1440x900 captures), 1400w.
# Sources in portfolio-assets/hukum-timer/ (captured with real audio loaded, nothing personal on screen).
for name, out in [('final-minute.png', 'hukum-final-minute.webp'), ('remix-drawer.png', 'hukum-remix-drawer.webp')]:
    shot = clean(Image.open(src / 'hukum-timer' / name))
    save(shot.resize((1400, round(shot.height * 1400 / shot.width)), Image.LANCZOS), assets / out)

# New-project toast: animated WebP from new-activity.gif, same treatment as celebration.webp.
gif = Image.open(src / 'new-activity.gif')
frames, durations = [], []
for i in range(gif.n_frames):
    gif.seek(i)
    f = clean(gif)
    frames.append(f.resize((320, round(f.height * 320 / f.width)), Image.LANCZOS))
    durations.append(gif.info.get('duration', 60))
out = assets / 'new-activity.webp'
frames[0].save(out, 'WEBP', save_all=True, append_images=frames[1:], duration=durations, loop=0, quality=70, method=6)
print(out.name, frames[0].size, len(frames), 'frames', out.stat().st_size // 1024, 'KB')

# Reduced-motion still for the toast: the HUKUM share card as a 128px tile (shown at 64px).
save(clean(Image.open(src / 'hukum-timer' / 'share-1080x1080.png')).resize((128, 128), Image.LANCZOS), assets / 'hukum-timer-tile.webp', q=90)
