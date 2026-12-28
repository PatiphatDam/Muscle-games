"""Cuts the recordings of record.mjs into the how-to-play card's looping pictures. Usage: python clips.py <recordings folder>
Writes src/muscle-games/games/howto/<clip>.webp (15 pictures a second) and <clip>-still.webp (shown with reduced motion)."""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src/muscle-games/games/howto')
SIDE, SIZE, MS = 332, 460, 66  # the square cut out of the 390 px page, its size in the file, ms per picture
# clip: (recording, its mark, the part of the page it starts at, px below that part's top, which moment makes the still)
CLIPS = {
    'balloon-tap': ('balloon', 'tap0', '.mg-balloon-game__clue', 0, 0.55),
    'balloon-ice': ('balloon', 'ice', '.mg-sky', 1, 0.55),
    'balloon-fire': ('balloon', 'bomb', '.mg-sky', 28, 0.6),
    'balloon-atp': ('balloon', 'atp', '.mg-sky', 172, 0.42),
    'memory-pic': ('memory', 'pic', '.mg-cork', 0, 0.8),
    'memory-fact': ('memory', 'fact', '.mg-cork', 0, 0.9),
    'memory-wrong': ('memory', 'wrong', '.mg-cork', 0, 0.6),
    'conveyor-read': ('conveyor', 'read', '.mg-factory', -9, 0.9),
    'conveyor-press': ('conveyor', 'press', '.mg-factory', -9, 0.6),
    'conveyor-fall': ('conveyor', 'fall', '.mg-factory', -71, 0.5),
    'diameter-clue': ('diameter', 'clue', '.mg-zp__clue', 0, 0.8),
    'diameter-drag': ('diameter', 'drag', '.mg-zp__stage', 44, 0.45),
    'diameter-wrong': ('diameter', 'wrong', '.mg-zp__stage', 44, 0.45),
}


def cut(name):
    game, mark, part, down, still = CLIPS[name]
    log = json.load(open(f'{SRC}/{game}/log.json', encoding='utf8'))
    at = {m[0]: m for m in log['marks']}
    start, end = at[mark + ' start'], at[mark + ' end']
    x, y = end[2][part][:2]
    y += down
    n = int((end[1] - start[1]) / MS)
    pics = []
    for i in range(n):
        t = start[1] + i * MS
        im = Image.open(f"{SRC}/{game}/{min(log['frames'], key=lambda f: abs(f[1] - t))[0]}").convert('RGB')
        k = im.width / 390
        pics.append(im.crop([round(v * k) for v in (x, y, x + SIDE, y + SIDE)]).resize((SIZE, SIZE), Image.LANCZOS))
    file = f'{OUT}/{name}.webp'
    pics[0].save(file, 'WEBP', save_all=True, append_images=pics[1:], duration=[MS] * (n - 1) + [900], loop=0, quality=48, method=4)
    pics[int(n * still)].save(f'{OUT}/{name}-still.webp', 'WEBP', quality=70)
    return name, im.width, n, os.path.getsize(file) // 1024


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with ProcessPoolExecutor(6) as pool:
        for row in pool.map(cut, CLIPS):
            print(*row)
