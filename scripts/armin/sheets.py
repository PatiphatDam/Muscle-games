"""Packs the frames from moves.py into sprite sheets for the games.   python sheets.py <frames dir> [frame height px] [fps]
Writes src/muscle-games/fx/armin/<move>.webp, still.webp and sheets.json (grid, frame count, where the figure stands in a frame)."""
import sys, glob, os, json, math
from PIL import Image
src, H, FPS = sys.argv[1], *map(int, (sys.argv[2:] + ['240', '30'][len(sys.argv) - 2:]))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src/muscle-games/fx/armin'); os.makedirs(out, exist_ok=True)
MOVES = ['hello', 'fidget', 'flex', 'point', 'hop']; STILLS = ['happy', 'wow', 'sad']
load = lambda f: Image.open(f).convert('RGBA')
frames = {m: [load(f) for f in sorted(glob.glob(f'{src}/{m}-*.png'))] for m in MOVES}; frames['still'] = [load(f'{src}/still-{n}.png') for n in STILLS]
solid = lambda im: im.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox()
bs = [solid(i) for f in frames.values() for i in f]; W0, H0 = frames['still'][0].size
assert min(b[0] for b in bs) > 0 and min(b[1] for b in bs) > 0 and max(b[2] for b in bs) < W0 and max(b[3] for b in bs) < H0, 'a move leaves the picture'
box = (min(b[0] for b in bs) - 2, min(b[1] for b in bs) - 2, max(b[2] for b in bs) + 2, max(b[3] for b in bs) + 2)
bw, bh = box[2] - box[0], box[3] - box[1]; h = H; w = round(H * bw / bh); s = solid(frames['still'][0])
info = {'fps': FPS, 'ratio': round(w / h, 4), 'figure': {'x': round((s[0] - box[0]) / bw, 4), 'y': round((s[1] - box[1]) / bh, 4), 'w': round((s[2] - s[0]) / bw, 4), 'h': round((s[3] - s[1]) / bh, 4)}, 'stills': STILLS, 'moves': {}}
for m, fs in frames.items():
    cols = len(fs) if m == 'still' else math.ceil(math.sqrt(len(fs) * h / w)); rows = math.ceil(len(fs) / cols); sheet = Image.new('RGBA', (cols * w, rows * h))
    for i, f in enumerate(fs): sheet.paste(f.crop(box).resize((w, h), Image.LANCZOS), (i % cols * w, i // cols * h))
    p = f'{out}/{m}.webp'; sheet.save(p, quality=45, alpha_quality=50, method=6)
    if m != 'still': info['moves'][m] = {'frames': len(fs), 'cols': cols, 'rows': rows}
    print(m, len(fs), sheet.size, os.path.getsize(p) // 1024, 'KB')
json.dump(info, open(f'{out}/sheets.json', 'w'), indent=1); print(info)
