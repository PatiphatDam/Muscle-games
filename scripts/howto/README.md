# How-to-play pictures

The card Armin shows before each game (`components/HowTo.jsx`, words in `games/howto.js`) uses short recordings of the real games.
Record again after a game's look changes, with the dev server on port 5175:

```bash
for g in balloon memory conveyor diameter; do node record.mjs $g <empty dir>; done   # needs Chrome
python clips.py <that dir>                                                           # needs Pillow; writes games/howto/*.webp
```
