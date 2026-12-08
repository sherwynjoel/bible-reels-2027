"""The storyteller: an original illustrated narrator, drawn as SVG and pre-rendered once into
eye x mouth variants (PNG). render_reel.py picks a variant per frame from the voice's loudness.

python3 narrator.py <out_dir>   -> <out_dir>/narrator_<eyes>_<mouth>.png
"""
import os, sys

SKIN, SKIN_D, HAIR, LIP = '#a86b47', '#8a5436', '#1a1210', '#9a3a3a'
EYES = ('open', 'half', 'closed')
MOUTHS = ('rest', 'small', 'open', 'wide', 'round')


def eyes_svg(state):
    out = []
    for cx in (262, 338):
        if state == 'closed':
            out.append(f'<path d="M{cx-19} 251 Q{cx} 262 {cx+19} 251" stroke="#2a1a12" stroke-width="4" fill="none" stroke-linecap="round"/>')
            continue
        out.append(f'<ellipse cx="{cx}" cy="250" rx="19" ry="12" fill="#fbf6ef"/>'
                   f'<circle cx="{cx+1}" cy="251" r="9.5" fill="#3b2416"/><circle cx="{cx+1}" cy="251" r="5" fill="#120a06"/>'
                   f'<circle cx="{cx+4}" cy="247" r="3" fill="#fff"/>')
        if state == 'half':
            out.append(f'<path d="M{cx-21} 238 L{cx+21} 238 L{cx+21} 251 Q{cx} 247 {cx-21} 251 Z" fill="{SKIN}"/>'
                       f'<path d="M{cx-20} 251 Q{cx} 246 {cx+20} 251" stroke="#2a1a12" stroke-width="3.5" fill="none"/>')
        else:
            out.append(f'<path d="M{cx-21} 250 Q{cx} 233 {cx+21} 248" stroke="#2a1a12" stroke-width="4" fill="none" stroke-linecap="round"/>'
                       f'<path d="M{cx+19 if cx > 300 else cx-19} 248 l{6 if cx > 300 else -6} -5" stroke="#2a1a12" stroke-width="3" stroke-linecap="round"/>')
    return ''.join(out)


def mouth_svg(m):
    if m == 'rest':
        return (f'<path d="M279 317 Q300 330 321 317" stroke="{LIP}" stroke-width="5" fill="none" stroke-linecap="round"/>'
                f'<path d="M286 322 Q300 327 314 322" stroke="#7d2c2c" stroke-width="2" fill="none" opacity=".5"/>')
    rx, ry = {'small': (13, 6), 'open': (16, 12), 'wide': (21, 9), 'round': (10, 11)}[m]
    teeth = '' if m in ('small', 'round') else f'<rect x="{300-rx+4}" y="{319-ry}" width="{2*rx-8}" height="{ry*0.55}" rx="3" fill="#f7f1e8"/>'
    return (f'<ellipse cx="300" cy="320" rx="{rx}" ry="{ry}" fill="#4a1717"/>{teeth}'
            f'<ellipse cx="300" cy="{320+ry*0.55}" rx="{rx*0.55}" ry="{ry*0.35}" fill="#b4504f"/>'
            f'<ellipse cx="300" cy="320" rx="{rx+1}" ry="{ry+1}" fill="none" stroke="{LIP}" stroke-width="4.5"/>')


def svg(eyes, mouth):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 900" width="1200" height="1800">
<defs>
 <linearGradient id="blouse" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8e2335"/><stop offset="1" stop-color="#5e1424"/></linearGradient>
 <linearGradient id="saree" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f6ead0"/><stop offset="1" stop-color="#e3cfa3"/></linearGradient>
 <radialGradient id="face" cx=".45" cy=".4" r=".7"><stop offset="0" stop-color="#b97a53"/><stop offset="1" stop-color="{SKIN}"/></radialGradient>
</defs>
<!-- hair at the back, with a bun -->
<ellipse cx="300" cy="245" rx="112" ry="128" fill="{HAIR}"/>
<circle cx="372" cy="150" r="44" fill="{HAIR}"/><path d="M340 140 q30 -18 62 4" stroke="#3a2a22" stroke-width="3" fill="none"/>
<circle cx="392" cy="128" r="7" fill="#f4f0e6"/><circle cx="404" cy="140" r="6" fill="#f4f0e6"/><circle cx="381" cy="117" r="6" fill="#f4f0e6"/>
<!-- body: blouse, saree pallu over the left shoulder -->
<path d="M70 900 C78 640 120 500 205 462 C240 446 262 432 270 410 L330 410 C338 432 360 446 395 462 C480 500 522 640 530 900 Z" fill="url(#blouse)"/>
<path d="M318 418 C350 440 408 452 452 486 C500 540 512 700 520 900 L260 900 C300 760 330 620 300 470 Z" fill="url(#saree)"/>
<path d="M318 418 C350 440 408 452 452 486" stroke="#c99a2e" stroke-width="10" fill="none"/>
<path d="M300 470 C330 620 300 760 260 900" stroke="#c99a2e" stroke-width="16" fill="none"/>
<path d="M300 470 C330 620 300 760 260 900" stroke="#7b1e2e" stroke-width="5" fill="none" transform="translate(-9 0)"/>
<!-- neck, necklace with a small cross -->
<path d="M268 330 L268 412 Q300 440 332 412 L332 330 Z" fill="{SKIN_D}"/>
<path d="M268 360 Q300 392 332 360 L332 330 L268 330 Z" fill="#7a4a30" opacity=".6"/>
<path d="M262 410 Q300 462 338 410" stroke="#d9b14a" stroke-width="3" fill="none"/>
<rect x="297" y="436" width="6" height="24" rx="2" fill="#e0b84c"/><rect x="290" y="443" width="20" height="6" rx="2" fill="#e0b84c"/>
<!-- open Bible held at the chest -->
<path d="M170 640 L300 668 L430 640 L438 742 L300 770 L162 742 Z" fill="#4a2a1a"/>
<path d="M180 636 L298 660 L298 756 L176 732 Z" fill="#f8f1df"/><path d="M302 660 L420 636 L424 732 L302 756 Z" fill="#f1e7cf"/>
<g stroke="#c9b791" stroke-width="2.5">{''.join(f'<path d="M{192+0} {660+i*14} L286 {682+i*14}"/><path d="M314 {682+i*14} L408 {660+i*14}"/>' for i in range(5))}</g>
<path d="M300 660 L300 770" stroke="#b33a3a" stroke-width="3"/>
<ellipse cx="172" cy="728" rx="30" ry="22" fill="{SKIN}"/><ellipse cx="428" cy="728" rx="30" ry="22" fill="{SKIN}"/>
<path d="M150 722 q22 -12 44 0" stroke="{SKIN_D}" stroke-width="3" fill="none"/><path d="M406 722 q22 -12 44 0" stroke="{SKIN_D}" stroke-width="3" fill="none"/>
<!-- head -->
<ellipse cx="212" cy="262" rx="13" ry="23" fill="{SKIN_D}"/><ellipse cx="388" cy="262" rx="13" ry="23" fill="{SKIN_D}"/>
<circle cx="212" cy="290" r="7" fill="#e0b84c"/><circle cx="388" cy="290" r="7" fill="#e0b84c"/>
<ellipse cx="300" cy="258" rx="88" ry="108" fill="url(#face)"/>
<ellipse cx="248" cy="292" rx="18" ry="10" fill="#c9705a" opacity=".28"/><ellipse cx="352" cy="292" rx="18" ry="10" fill="#c9705a" opacity=".28"/>
<!-- hair in front: middle parting -->
<path d="M300 148 C250 146 214 180 210 250 C222 206 254 178 300 170 C346 178 378 206 390 250 C386 180 350 146 300 148 Z" fill="{HAIR}"/>
<path d="M300 150 L300 172" stroke="#3b2b24" stroke-width="3"/>
<!-- brows, eyes, nose, mouth -->
<path d="M240 222 Q262 210 284 220" stroke="#22150f" stroke-width="6" fill="none" stroke-linecap="round"/>
<path d="M316 220 Q338 210 360 222" stroke="#22150f" stroke-width="6" fill="none" stroke-linecap="round"/>
{eyes_svg(eyes)}
<path d="M300 262 Q296 284 292 291 Q300 297 308 291" stroke="{SKIN_D}" stroke-width="3.5" fill="none" stroke-linecap="round"/>
{mouth_svg(mouth)}
</svg>'''


if __name__ == '__main__':
    import cairosvg
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for e in EYES:
        for m in MOUTHS:
            cairosvg.svg2png(bytestring=svg(e, m).encode(), write_to=f'{out}/narrator_{e}_{m}.png')
    print(f'{len(EYES) * len(MOUTHS)} narrator frames in {out}')
