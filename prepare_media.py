from pathlib import Path
import shutil, subprocess
from PIL import Image, ImageOps, ImageDraw
from pillow_heif import register_heif_opener

register_heif_opener()
root = Path(__file__).resolve().parent.parent
site = root / 'site'
images = site / 'assets/images'
video = site / 'assets/video'
files = site / 'assets/files'
for folder in (images, video, files): folder.mkdir(parents=True, exist_ok=True)
base = 'WhatsApp Image 2026-12-08 at 16.08.45'
photos = {'hero-sunset': f'{base} (2).jpeg', 'facade-symmetry': f'{base} (4).jpeg', 'facade-steps': f'{base} (5).jpeg', 'facade-entrance': f'{base} (6).jpeg', 'facade-yard': f'{base} (3).jpeg', 'facade-corner': f'{base} (7).jpeg', 'street-spruce': f'{base}.jpeg', 'street-parking': 'IMG_9597.HEIC', 'plan-floor1': 'plan-floor1.png'}
for name, source in photos.items():
    with Image.open(root / source) as image:
        image = ImageOps.exif_transpose(image).convert('RGB')
        limit = 2400 if name == 'plan-floor1' else 1920
        image.thumbnail((limit, limit), Image.Resampling.LANCZOS)
        image.save(images / f'{name}.webp', 'WEBP', quality=90 if name == 'plan-floor1' else 82, method=6)
shutil.copy2(root / 'plan-floor1.png', images / 'plan-floor1.png')
shutil.copy2(root / '1.pdf', files / 'plan-floor1.pdf')
logo = root / 'logo-biss.png'
if logo.exists(): shutil.copy2(logo, images / logo.name)
for size, name in ((64, 'favicon.png'), (180, 'apple-touch-icon.png')):
    canvas = Image.new('RGB', (size, size), '#0e0e0e')
    if logo.exists():
        with Image.open(logo) as image:
            image = image.convert('RGBA'); image.thumbnail((int(size*.85), int(size*.85)))
            canvas.paste(image, ((size-image.width)//2, (size-image.height)//2), image)
    else:
        draw = ImageDraw.Draw(canvas); draw.text((size*.32, size*.2), 'B', fill='#c9a25c', stroke_width=max(1,size//80))
    canvas.save(images / name)
ffmpeg = shutil.which('ffmpeg')
if ffmpeg:
    for number in range(9577, 9582):
        source = root / f'IMG_{number}.MP4'; target = video / f'drone-{number}.mp4'
        subprocess.run([ffmpeg, '-y', '-i', str(source), '-an', '-vf', 'scale=720:-2', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '28', '-movflags', '+faststart', str(target)], check=True)
        subprocess.run([ffmpeg, '-y', '-i', str(source), '-frames:v', '1', '-vf', 'scale=720:-2', '-c:v', 'libwebp', '-quality', '80', str(video / f'drone-{number}.webp')], check=True)
    (site / 'js/video-data.js').write_text('const VIDEO_NUMBERS = [9577,9578,9579,9580,9581];\n', encoding='utf-8')
else: print('ffmpeg не найден: видео пропущено.')
