# Whole Bible in 2027 — daily Bible story reels (English + Tamil)

One Instagram reel per language per day, Jan 1 – Dec 31 2027, covering all 1,189 chapters from Genesis to Revelation.

Each reel (1080×1920, under 3 minutes) is a **living painting** story: classic public-domain Bible art moves slowly behind an
illustrated **storyteller** (a Tamil woman in a saree holding an open Bible) whose mouth, blinks and sway follow the voice.
Subtitles, a key-verse card (KJV / Tamil O.V., word for word from the data file) and a "Tomorrow" card are added.
English and Tamil are **separate videos**.

Everything is free: open voices, public-domain text and art, generated music, no paid services.

## Status (8 Dec 2026)

| Part | State |
|---|---|
| 365-day plan (`data/plan_2027.json`, `plan/Bible_2027_Plan.xlsx`) | done — every chapter once, in order, balanced by word count |
| Renderer (`scripts/render_reel.py`) | done — paintings, storyteller, subtitles, verse card, one video per language |
| Day 1 English video | done |
| Day 1 Tamil video | script rewritten in simple Tamil; waiting for the Kuyil Tamil voice files |
| Days 2–31 scripts (`scripts_2027/`) | text written in the older format (`en` / `ta` lists); still need paintings per scene and the simpler Tamil wording |

## Run it

```bash
pip install -r requirements.txt
# English voice (Piper):   voices/en_US-lessac-high.onnx            (download, see voices/README.md)
# Tamil voice (Kuyil):     git clone https://github.com/zhagaramlabs/kuyil vendor/kuyil
#                          + kuyil-20m files into vendor/kuyil/kuyil-20m (see voices/README.md)

python3 scripts/render_reel.py --day 1 --lang en --root . --scripts scripts_2027 --art art --voices voices --out out
python3 scripts/render_reel.py --day 1 --lang ta --root . --scripts scripts_2027 --art art --voices voices --out out --kuyil vendor/kuyil
```

Add `--engine dummy` for a quick silent layout preview. Output: `out/YYYY-MM-DD_DayNNN_<Reading>_EN.mp4` + `.txt` caption.

Paintings: `scripts/fetch_art.py catalog …` lists Wikimedia Commons categories; `fetch_art.py get …` downloads chosen images into `art/`.

## Script format (`scripts_2027/dayNNN.json`)

```json
{"day": 1, "title_en": "...", "title_ta": "...", "key_verse": "Genesis 1:1",
 "scenes": [{"img": "dore_001", "artist": "Gustave Doré", "en": "...", "ta": "..."},
            {"img": "dore_001", "key": true}, ...],
 "caption_en": "...", "caption_ta": "..."}
```
The hook ("Day N of 365…") and the call to action are added automatically from the plan. The key verse must lie inside the day's reading.

## Folders

- `scripts/` — `render_reel.py` (the reel), `narrator.py` (storyteller drawing), `tamil_numbers.py`, `make_plan.py`, `fetch_art.py`
- `data/` — KJV + Tamil O.V. (1871) Bible text, the 2027 plan
- `scripts_2027/` — daily scripts
- `art/` — paintings used so far · `fonts/` — EB Garamond, Noto Serif Tamil, Cinzel · `voices/` — voice settings (models not stored: too large)
- `SKILL.md` — instructions for Claude to make each month's reels

## Credits and licences

- Bible text: King James Version and Tamil Bible O.V. (BSI 1871) — public domain. Data from github.com/thiagobodruk/bible and github.com/godlytalias/Bible-Database.
- Art: Gustave Doré, Julius Schnorr von Carolsfeld (public domain, via Wikimedia Commons).
- English voice: Piper `en_US-lessac-high` (rhasspy/piper-voices). Tamil voice: Kuyil by Zhagaram Labs, trained on IndicTTS (IIT Madras), CC BY 4.0 — credit it in Tamil captions (the renderer does).
- Fonts: SIL Open Font License (Google Fonts).
- Storyteller character and code: original work for this project.
