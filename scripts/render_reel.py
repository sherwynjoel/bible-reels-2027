"""Render one 'living paintings' Bible reel: public-domain Bible art with slow camera moves,
English narration, then the same story in Tamil. 1080x1920 MP4 + Instagram caption.

Usage: python3 render_reel.py --day 1 --root <skill dir> --scripts <dir of dayNNN.json> --art <dir of images>
       --voices <dir> --out <dir> [--engine piper|dummy]   (dummy = silent timing preview)
"""
import argparse, hashlib, json, math, os, re, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

sys.path.insert(0, os.path.dirname(__file__))
from tamil_numbers import spoken as ta_spoken, words as ta_words

W, H, FPS, SR = 1080, 1920, 30, 48000
GOLD, CREAM, SOFT = (233, 199, 126), (250, 245, 232), (214, 204, 186)
GAP, XF, TAIL = 0.45, 0.6, 2.6  # XF = crossfade between paintings
EN_VOICE, TA_VOICE = 'en_US-lessac-high.onnx', 'ta_IN-rasa_female-medium.onnx'

a = argparse.ArgumentParser()
for k in ('root', 'scripts', 'art', 'out'): a.add_argument('--' + k, required=True)
a.add_argument('--day', type=int, required=True)
a.add_argument('--lang', required=True, choices=['en', 'ta'])  # one video per language
a.add_argument('--voices', default='')
a.add_argument('--engine', default='piper', choices=['piper', 'dummy'])
a.add_argument('--kuyil', default='', help='Kuyil Tamil voice folder (code + kuyil-20m); used for Tamil when given')
args = a.parse_args()

ROOT = args.root
bible = json.load(open(f'{ROOT}/data/bible_kjv_tamil_ov.json'))
plan = json.load(open(f'{ROOT}/data/plan_2027.json'))
P = plan[args.day - 1]
S = json.load(open(f'{args.scripts}/day{args.day:03d}.json'))
assert S['day'] == args.day, 'script day does not match its file name'
L = args.lang
WORK = f'{args.out}/.work/day{args.day:03d}'
os.makedirs(WORK, exist_ok=True)


# ---------- scripture lookup (verbatim from KJV / Tamil O.V. data, never typed by hand) ----------
def key_verse(ref):
    m = re.match(r'^(.+?) (\d+):(\d+)(?:[-–](\d+))?$', ref.strip())
    assert m, f'bad key_verse "{ref}" (use e.g. "John 3:16" or "Psalms 23:1-3")'
    bi = next((i for i, b in enumerate(bible) if b['en'].lower() == m[1].lower()), None)
    assert bi is not None, f'unknown book in key_verse: {m[1]}'
    c, v1 = int(m[2]), int(m[3]); v2 = int(m[4] or v1)
    ch = bible[bi]['chapters'][c - 1]
    assert 1 <= v1 <= v2 <= len(ch['en']), f'{ref}: verse out of range'
    assert [bi, c - 1] in P['chapters'], f'{ref} is not in today\'s reading ({P["reading_en"]})'
    en, ta = ' '.join(ch['en'][v1 - 1:v2]), ' '.join(ch['ta'][v1 - 1:v2])
    vr = f'{v1}' if v1 == v2 else f'{v1}–{v2}'
    b = bible[bi]
    return dict(
        en=en, ta=ta, ref_en=f"{b['en']} {c}:{vr}", ref_ta=f"{b['ta']} {c}:{vr}",
        say_en=f"{b['en']} chapter {c}, verse{'s' if v1 != v2 else ''} {v1}{'' if v1 == v2 else f' to {v2}'}. {en}",
        say_ta=f"{b['ta']}, அதிகாரம் {ta_words(c)}, வசனம் {ta_words(v1)}{'' if v1 == v2 else f' முதல் {ta_words(v2)}'}. {ta}")


KV = key_verse(S['key_verse'])


# ---------- hook + call to action (same every day, built from the plan) ----------
def ta_ordinal(n):
    w = ta_words(n)
    return 'முதலாம்' if n == 1 else (w[:-1] + 'ாம்' if w.endswith('ு') else w[:-2] + 'மாம்' if w.endswith('ம்') else w + 'ஆம்')


say_en = P['reading_en'].replace('–', ' to ').replace('; ', ' and ')
say_ta = P['reading_ta'].replace('–', ' முதல் ').replace('; ', ', ')
HOOK = {'en': f"Day {P['day']} of 365. Today: {say_en}.",
        'ta': f"நாள் {P['day']}. இன்றைய வாசிப்பு: {say_ta}."}
CTA = {'en': f"Read {say_en} today, and follow to finish the whole Bible with us in 2027.",
       'ta': f"இன்றே {say_ta} வாசியுங்கள். இந்த ஆண்டு முழு வேதாகமத்தையும் எங்களோடு சேர்ந்து வாசிக்க, இந்தப் பக்கத்தைப் பின்தொடருங்கள்."}
if P['day'] == 365:
    CTA = {'en': 'Read Revelation 20 to 22 today. Together we have read the whole Bible. Praise God!',
           'ta': 'இன்று வெளிப்படுத்தின விசேஷம் 20 முதல் 22 வாசியுங்கள். நாம் ஒன்றாக முழு வேதாகமத்தையும் வாசித்து முடித்தோம். தேவனுக்கே மகிமை!'}


# ---------- text drawing ----------
def font(name, size, axes):
    f = ImageFont.truetype(f'{ROOT}/fonts/{name}', size, layout_engine=ImageFont.Layout.RAQM)
    f.set_variation_by_axes(axes)
    return f


def F(kind, size):
    return {'serif': lambda: font('EBGaramond-VF.ttf', size, [500]),
            'serifb': lambda: font('EBGaramond-VF.ttf', size, [650]),
            'ta': lambda: font('NotoSerifTamil-VF.ttf', size, [500, 100]),
            'tab': lambda: font('NotoSerifTamil-VF.ttf', size, [650, 100])}[kind]()


def wrap(text, f, maxw):
    lines, cur = [], ''
    for w in text.split():
        t = f'{cur} {w}'.strip()
        if f.getlength(t) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur] if cur else lines


def fit(text, kind, size, maxw, max_lines):
    while True:
        f = F(kind, size)
        lines = wrap(text, f, maxw)
        if len(lines) <= max_lines or size <= 30: return f, lines
        size -= 2


def canvas():
    return Image.new('RGBA', (W, H), (0, 0, 0, 0))


def text_block(img, lines, f, cy, fill, spacing=1.38):
    """Centered lines around y=cy with a soft dark shadow; returns bottom y."""
    lh = f.size * spacing
    top = cy - lh * len(lines) / 2
    layer, sh = canvas(), canvas()
    d, ds = ImageDraw.Draw(layer), ImageDraw.Draw(sh)
    for i, ln in enumerate(lines):
        x, y = (W - f.getlength(ln)) / 2, top + i * lh
        ds.text((x, y + 3), ln, font=f, fill=(0, 0, 0, 230))
        d.text((x, y), ln, font=f, fill=fill)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(layer)
    return top + lh * len(lines)


SUB_Y = 930  # subtitles sit between the painting's centre and the storyteller's head


def subtitle(text, lang):
    f, lines = fit(text, 'serif' if lang == 'en' else 'ta', 58 if lang == 'en' else 46, 940, 5)
    img = canvas(); text_block(img, lines, f, SUB_Y, CREAM)
    return img


def title_card():
    img = canvas()
    f, lines = fit(S['title_en'], 'serifb', 84, 940, 2) if L == 'en' else fit(S['title_ta'], 'tab', 68, 940, 2)
    text_block(img, lines, f, 480, CREAM, 1.2)
    return img


def verse_card(lang):
    text, ref = (KV['en'], KV['ref_en']) if lang == 'en' else (KV['ta'], KV['ref_ta'])
    f, lines = fit(text, 'serif' if lang == 'en' else 'ta', 58 if lang == 'en' else 46, 820, 7)
    lh = f.size * 1.4
    box_h = lh * len(lines) + 250
    top = 700 - box_h / 2  # clear of the storyteller's head
    img = canvas(); d = ImageDraw.Draw(img)
    d.rounded_rectangle((70, top, W - 70, top + box_h), 28, fill=(8, 8, 14, 175), outline=GOLD + (210,), width=2)
    fq = F('serifb', 130)
    d.text(((W - fq.getlength('“')) / 2, top + 4), '“', font=fq, fill=GOLD)
    text_block(img, lines, f, top + 120 + lh * len(lines) / 2, CREAM, 1.4)
    fr = F('ta', 34)
    d.text(((W - fr.getlength(ref)) / 2, top + box_h - 78), ref, font=fr, fill=GOLD)
    return img


def outro_card():
    img = canvas()
    if P['day'] == 365:
        text_block(img, ['The whole Bible — finished!' if L == 'en' else 'முழு வேதாகமமும் நிறைவு!'], F('serifb' if L == 'en' else 'tab', 62), 800, CREAM)
        return img
    nxt = plan[P['day']]
    text_block(img, ['TOMORROW' if L == 'en' else 'நாளை'], F('serif' if L == 'en' else 'ta', 40), 720, GOLD)
    f, lines = fit(nxt['reading_' + L], 'serifb' if L == 'en' else 'tab', 76 if L == 'en' else 58, 940, 2)
    text_block(img, lines, f, 830, CREAM, 1.2)
    return img


def badge():  # small "DAY n · reading" pill, top of every frame
    img = canvas(); d = ImageDraw.Draw(img)
    s = f"DAY {P['day']}  ·  {P['reading_en']}" if L == 'en' else f"நாள் {P['day']}  ·  {P['reading_ta']}"
    f, _ = fit(s, 'ta', 30, 860, 1)
    w = f.getlength(s) + 60
    d.rounded_rectangle(((W - w) / 2, 110, (W + w) / 2, 170), 30, fill=(0, 0, 0, 120), outline=GOLD + (150,), width=2)
    d.text(((W - f.getlength(s)) / 2, 121), s, font=f, fill=SOFT)
    return img


# ---------- voice ----------
_voices = {}


def tts(text, lang):
    say = ta_spoken(text) if lang == 'ta' else text
    path = f"{WORK}/{lang}_{hashlib.md5((args.engine + str(lang == 'ta' and bool(args.kuyil)) + say).encode()).hexdigest()[:12]}.wav"
    if os.path.exists(path): return path
    if args.engine == 'dummy':  # rough speaking rate, silent: for layout checks only
        n = int(SR * len(say) * (0.062 if lang == 'en' else 0.052))
        tt_ = np.arange(n) / SR  # quiet syllable-like hum so the storyteller's mouth moves in previews
        hum = 0.2 * np.sin(2 * np.pi * 160 * tt_) * np.abs(np.sin(2 * np.pi * 2.3 * tt_ + len(say)))
        with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((hum * 32767).astype('<i2').tobytes())
        return path
    if lang == 'ta' and args.kuyil:
        if 'kuyil' not in _voices:
            sys.path.insert(0, args.kuyil)
            import torch, synth; torch.set_num_threads(2)
            _voices['kuyil'] = synth.load(f'{args.kuyil}/kuyil-20m')[0]
        y = _voices['kuyil'](say, 'female')
        with wave.open(path, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())
        return path
    from piper import PiperVoice, SynthesisConfig
    model = f"{args.voices}/{EN_VOICE if lang == 'en' else TA_VOICE}"
    assert os.path.exists(model), f'voice file missing: {model}'
    if lang not in _voices: _voices[lang] = PiperVoice.load(model)
    with wave.open(path, 'wb') as w:
        _voices[lang].synthesize_wav(say, w, SynthesisConfig(length_scale=1.06 if lang == 'en' else 1.0))
    return path


def load_audio(path):  # any wav -> mono float32 at SR
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    if r.returncode: sys.exit(r.stderr.decode()[-1000:])
    return np.frombuffer(r.stdout, np.float32)


# ---------- paintings ----------
_art = {}


def painting(name):
    """Load + grade once: black-and-white engravings get a warm duotone, colour paintings a gentle warm grade."""
    if name in _art: return _art[name]
    path = next((f'{args.art}/{name}{e}' for e in ('.jpg', '.jpeg', '.png', '.webp') if os.path.exists(f'{args.art}/{name}{e}')), None)
    assert path, f'painting "{name}" not found in {args.art}'
    im = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    if max(im.size) > 3000: im.thumbnail((3000, 3000), Image.LANCZOS)
    hsv = np.asarray(im.convert('HSV'))
    if hsv[..., 1].mean() < 22:  # engraving
        im = ImageOps.colorize(ImageOps.autocontrast(im.convert('L'), cutoff=1), (14, 9, 6), (252, 236, 205), mid=(140, 100, 62))
    else:
        arr = np.asarray(im).astype(np.float32)
        arr = (arr - 128) * 1.08 + 128 + np.array([8, 2, -8])
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    iw, ih = im.size  # resize once so the camera window is ~1:1 with the frame: no shimmering engraving lines, smaller files
    box_h = ih if iw / ih > W / H else iw * H / W
    k = 2350 / box_h
    if k < 1: im = im.resize((round(iw * k), round(ih * k)), Image.LANCZOS)
    _art[name] = im
    return im


def camera(img, k, p):
    """Ken Burns: a 9:16 window that drifts and zooms across the painting; p in 0..1 -> source box."""
    iw, ih = img.size
    bw, bh = (ih * W / H, ih) if iw / ih > W / H else (iw, iw * H / W)  # largest 9:16 box
    rnd = (k * 7919 + args.day * 104729) % 1000 / 1000
    z0, z1 = (1.0, 0.82) if rnd < 0.5 else (0.82, 1.0)  # zoom in or out
    e = 0.5 - 0.5 * math.cos(math.pi * p)  # ease in-out
    z = z0 + (z1 - z0) * e
    w, h = bw * z, bh * z
    span_x, span_y = iw - w, ih - h
    fx = (0.25 + 0.5 * rnd) if span_x > span_y else 0.5  # wide paintings pan sideways
    dirn = 1 if int(rnd * 10) % 2 else -1
    cx = (iw - w) * min(max(fx + dirn * 0.35 * (e - 0.5), 0), 1)
    cy = (ih - h) * min(max(0.42 + 0.15 * (e - 0.5), 0), 1)
    return img.transform((W, H), Image.EXTENT, (cx, cy, cx + w, cy + h), Image.BILINEAR)


# ---------- timeline: segments of narration, each tied to a painting ----------
def scene_lines(lang):
    sc = S['scenes']
    out = [(sc[0]['img'], HOOK[lang], 'hook')]
    for s in sc:
        if s.get('key'): out.append((s['img'], KV['say_' + lang], 'key')); continue
        for sent in re.split(r'(?<=[.!?])\s+', s[lang].strip()):  # one subtitle + voice clip per sentence
            out.append((s['img'], sent, 'line'))
    out.append((sc[-1]['img'], CTA[lang], 'line'))
    return out


segs, clips, t = [], [], 0.4  # seg: [start, end, img, overlay]
for lang in (L,):
    for img, text, kind in scene_lines(lang):
        au = load_audio(tts(text, lang))
        clips.append((t, au))
        dur = len(au) / SR + (GAP * 2 if kind == 'key' else GAP)
        ov = verse_card(lang) if kind == 'key' else subtitle(text, lang)
        if kind == 'hook':
            ov.alpha_composite(title_card())
        segs.append([t, t + dur, img, ov, kind])
        t += dur
segs.append([t, t + TAIL, S['scenes'][-1]['img'], outro_card(), 'card'])
total = round(t + TAIL, 2)
segs[0][0] = 0
assert total < 180, f'reel is {total:.0f}s; keep it under 3 minutes so Instagram recommends it — shorten the script'

# shots: consecutive segments on the same painting share one continuous camera move
shots = []
for st, en, img, *_ in segs:
    if shots and shots[-1][2] == img: shots[-1][1] = en
    else: shots.append([st, en, img])

# ---------- audio: narration + soft generated pad (no copyrighted music) ----------
n = int(total * SR)
voice = np.zeros(n, np.float32)
for st, au in clips:
    i = int(st * SR); voice[i:i + len(au)] += au[:n - i]
tt = np.arange(n) / SR
pad = sum(np.sin(2 * np.pi * f * tt + k) * (0.6 + 0.4 * np.sin(2 * np.pi * tt / (11 + 3 * k) + k))
          for k, f in enumerate([73.42, 146.83, 220.0, 293.66, 369.99, 440.0]))
pad *= 0.010 * np.clip(tt / 2.5, 0, 1) * np.clip((total - tt) / 2.5, 0, 1)
mix_path = f'{WORK}/mix.f32'
(voice + pad).astype(np.float32).tofile(mix_path)

# ---------- frames ----------
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
vig = np.clip(((x / W - .5) ** 2 * 1.2 + (y / H - .5) ** 2) * 1.6, 0, 1) ** 1.3 * 200  # dark edges
vig = np.maximum(vig, np.exp(-((y - SUB_Y) / 260) ** 2) * 150)  # band behind subtitles
vig = np.maximum(vig, np.clip((y - 1150) / 770, 0, 1) ** 1.2 * 190)  # floor behind the storyteller
vig = np.maximum(vig, np.clip((260 - y) / 260, 0, 1) * 130)  # and behind the top badge
shade = Image.fromarray(np.dstack([np.zeros((H, W, 3), np.uint8), vig.astype(np.uint8)]), 'RGBA')
shade.alpha_composite(badge())
DIM = Image.new('RGBA', (W, H), (0, 0, 0, 120))
ovl = [(st, en, o.crop(o.getbbox()), o.getbbox()[:2], kind) for st, en, _, o, kind in segs]

import narrator  # the storyteller's drawings, made once per skill install
NDIR = f'{ROOT}/assets/narrator'
if not os.path.exists(f'{NDIR}/narrator_open_rest.png'):
    import cairosvg
    os.makedirs(NDIR, exist_ok=True)
    for e_ in narrator.EYES:
        for m_ in narrator.MOUTHS:
            cairosvg.svg2png(bytestring=narrator.svg(e_, m_).encode(), write_to=f'{NDIR}/narrator_{e_}_{m_}.png')
NAR = {(e_, m_): Image.open(f'{NDIR}/narrator_{e_}_{m_}.png').resize((600, 900), Image.LANCZOS)
       for e_ in narrator.EYES for m_ in narrator.MOUTHS}
NX, NY = 60, 1070
spf = SR // FPS
env = np.array([np.sqrt(np.mean(voice[i * spf:(i + 1) * spf] ** 2) + 1e-12) for i in range(int(total * FPS))])
env /= max(env.max(), 1e-3)  # silence stays silent
mouth, hold, cur = [], 0, 'rest'
for i, v in enumerate(env):
    want = 'rest' if v < 0.06 else 'small' if v < 0.22 else ('round' if (i // 5) % 4 == 0 else 'open') if v < 0.5 else 'wide'
    if want != cur and hold <= 0: cur, hold = want, 2  # hold each shape >= 3 frames: no flicker
    hold -= 1; mouth.append(cur)
blinks = set()
bt = 1.2
while bt < total:
    f0 = int(bt * FPS); blinks.update({f0: 'half', f0 + 1: 'closed', f0 + 2: 'closed', f0 + 3: 'half'}.items())
    bt += 2.8 + (int(bt * 977) % 23) / 10
blinks = dict(blinks)

name = f"{P['date']}_Day{P['day']:03d}_{re.sub(r'[^A-Za-z0-9]+', '-', P['reading_en']).strip('-')}_{L.upper()}"
os.makedirs(args.out, exist_ok=True)
out = f'{args.out}/{name}.mp4'
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', mix_path,
                       '-filter_complex', f'[1:a]loudnorm=I=-15:TP=-1.5:LRA=9,aresample={SR}[a]', '-map', '0:v', '-map', '[a]',
                       '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-maxrate', '7M', '-bufsize', '14M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                       '-t', str(total), '-movflags', '+faststart', out], stdin=subprocess.PIPE)


def shot_frame(i, t):
    st, en, img = shots[i]
    lead = XF if i else 0  # each painting starts moving during the crossfade before it
    return camera(painting(img), i, (t - st + lead) / (en - st + lead))


for fi in range(int(total * FPS)):
    t = fi / FPS
    i = next(k for k in range(len(shots)) if t < shots[k][1] or k == len(shots) - 1)
    frame = shot_frame(i, t)
    if i + 1 < len(shots) and t > shots[i][1] - XF:  # crossfade into the next painting
        frame = Image.blend(frame, shot_frame(i + 1, t), (t - (shots[i][1] - XF)) / XF)
    frame = frame.convert('RGBA')
    frame.alpha_composite(shade)
    frame.alpha_composite(NAR[(blinks.get(fi, 'open'), mouth[fi])], (NX + int(4 * math.sin(t * 0.9)), NY + int(5 * math.sin(t * 1.7))))
    for st, en, o, (ox, oy), kind in ovl:
        if st <= t < en:
            if kind in ('card', 'key'): frame.alpha_composite(DIM)
            a_ = min(1, (t - st) / 0.25, (en - t) / 0.25)
            if a_ < 1: o = o.copy(); o.putalpha(o.getchannel('A').point(lambda v: int(v * a_)))
            frame.alpha_composite(o, (ox, oy))
    ff.stdin.write(frame.convert('RGB').tobytes())
ff.stdin.close()
if ff.wait(): sys.exit('ffmpeg failed while encoding')

# ---------- Instagram caption ----------
book = re.sub(r'\s+\d.*$', '', P['reading_en'].split(';')[0]).replace(' ', '')
tags = {'en': f"#Day{P['day']} #{book} #Bible #BibleInAYear #BibleStory #DailyBibleReading #WordOfGod #JesusChrist #Gospel #KJV",
        'ta': f"#Day{P['day']} #TamilBible #TamilChristian #வேதாகமம் #பைபிள் #இயேசு #தினமும்வேதம் #BibleInAYear #Gospel"}[L]
artists = ', '.join(sorted({s.get('artist', '') for s in S['scenes'] if s.get('artist')}))
credits = f"Art: {artists} (public domain)" + ('' if L == 'en' else '\nTamil voice: Kuyil by Zhagaram Labs, IndicTTS (IIT Madras), CC BY 4.0' if args.kuyil else '')
ver = f"📖 {KV['ref_en']} (KJV)\n{KV['en']}" if L == 'en' else f"📖 {KV['ref_ta']}\n{KV['ta']}"
cap = f"{S['caption_' + L]}\n\n{ver}\n\n{credits}\n\n{tags}\n"
open(f'{args.out}/{name}.txt', 'w').write(cap)
print(json.dumps({'video': out, 'caption': f'{args.out}/{name}.txt', 'seconds': total, 'date': P['date'], 'shots': len(shots)}))
