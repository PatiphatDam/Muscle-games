# Armin the cat-bot

The mascot is a Blender 5.3 model; the games show rendered frames of it (`src/muscle-games/fx/armin/*.webp`, played by `fx/Armin.jsx`).

```bash
BLENDER="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
"$BLENDER" -b --factory-startup -P softcat.py -- A <any dir> --save          # build catbot.blend (not in git)
"$BLENDER" -b catbot.blend -P moves.py -- <frames dir> hello 480 30          # once per move, and once for "stills"
python sheets.py <frames dir>                                                # pack all of them for the games
```

- New move: add a function to `CLIPS` in `moves.py` and its name to `MOVES` in `sheets.py`, then import the sheet in `fx/Armin.jsx`.
  It must start and end in the standing pose. All moves share one frame size, so render them all before packing.
- `softcat.py` reuses parts of `build.py`, `concept.py` and `cat.py` (earlier looks), found by their marker comments.
