---
name: bible-reels-2027
description: Make the daily "Whole Bible in 2027" Instagram reels — separate English and Tamil storytelling videos (living Bible paintings + animated storyteller) from the fixed 365-day Genesis→Revelation plan, a month ahead. Use when the user asks for next month's Bible reels, a day's reel, or to redo one.
---

# Whole Bible in 2027 — daily storytelling reels

Two reels a day (English, Tamil), Jan 1 – Dec 31 2027, all 1,189 chapters in order (`data/plan_2027.json`).
Each reel: public-domain Bible paintings with slow camera moves, the illustrated storyteller at the bottom (mouth follows the
voice), subtitles, the key verse word for word (KJV / Tamil O.V. from `data/bible_kjv_tamil_ov.json`), "Tomorrow" card. Under 3 min.
Free only: no paid tools or generators.

## User's files (Mac, `~/Movies/BibleReels`, connected folder)
`reels/YYYY-MM/` finished videos + captions · `scripts/` scripts written so far · `br_*` downloaded voices/art.
The cloud workspace can't reach Hugging Face or Wikimedia. Download through the Claude built-in browser (fetch → blob → save as `br_<name>`
into Downloads), then copy from Downloads to `~/Movies/BibleReels` with Finder (computer use; needs Claude not full-screen), then
`device_stage_files`.

## Monthly run
1. Setup: `pip install -r requirements.txt`; voices per `voices/README.md` (English Piper, Tamil Kuyil in `vendor/kuyil`).
2. For each day: read the day's chapters, pick paintings (Doré "Doré's English Bible" category, Schnorr "Die Bibel in Bildern by Julius
   Schnorr von Carolsfeld", Tissot), write `scripts_2027/dayNNN.json` (format in README). Avoid nude figures; ask the user before using
   images of God the Father.
3. Render each day twice: `--lang en` and `--lang ta --kuyil vendor/kuyil` (≈3–5 min per video; a few per foreground command).
4. Check frames of one video per language; every day must have `_EN` and `_TA` mp4 + txt.
5. Deliver: `SendUserFile` one sample, `device_commit_files` (by `fileUuid` for files > 25 MB) into `~/Movies/BibleReels/reels/YYYY-MM/`.
   Update the plan Sheet (https://claude.ai/artifact/912QKfPp5xUXwWnPueqyuf): Title, Key verse, Status.
6. Scheduling: Instagram allows ~30 days ahead without a paid plan; needs the user's page and sign-in; each publish/schedule needs their OK.

## Writing rules
- Summary scenes cover every chapter of the day in order; faithful to the text; one gospel line linking the passage to Jesus.
- Key verse: max 3 verses, inside the day's reading (the renderer checks).
- English ≈ 110–140 words. **Tamil: simple everyday Tamil** (படைத்தார், உயிரினங்கள், ஏமாற்றியது, மீறினார்கள்), not archaic O.V. wording;
  keep standard church words (தேவன், கர்த்தர், இயேசு கிறிஸ்து, வேதாகமம், அதிகாரம்). No English words. Numbers glued to a suffix
  (2027-ல்) must be written as words or avoided.
- One sentence per subtitle: the renderer splits scenes at sentence ends.
