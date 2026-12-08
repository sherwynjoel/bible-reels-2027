"""Split all 1,189 chapters (Genesis -> Revelation) into 365 days of 2027, balanced by word count.
Usage: python3 make_plan.py <bible_json> <out_plan_json>"""
import json, sys, datetime

bible = json.load(open(sys.argv[1]))
chs = [(bi, ci, len(' '.join(c['en']).split()))
       for bi, bk in enumerate(bible) for ci, c in enumerate(bk['chapters'])]
N, D, MAXC = len(chs), 365, 12
T = sum(w for *_, w in chs) / D
pre = [0]
for *_, w in chs: pre.append(pre[-1] + w)

def cost(i, j):  # day = chapters i..j-1
    w = pre[j] - pre[i]
    books = chs[j - 1][0] - chs[i][0]
    return ((w - T) / T) ** 2 + 0.35 * books  # prefer days that stay inside one book

INF = float('inf')
best = [[INF] * (N + 1) for _ in range(D + 1)]
back = [[0] * (N + 1) for _ in range(D + 1)]
best[0][0] = 0
for d in range(1, D + 1):
    for j in range(d, N - (D - d) + 1):
        for i in range(max(d - 1, j - MAXC), j):
            c = best[d - 1][i] + cost(i, j)
            if c < best[d][j]: best[d][j], back[d][j] = c, i
cuts, j = [], N
for d in range(D, 0, -1):
    i = back[d][j]; cuts.append((i, j)); j = i
cuts.reverse()

def ref(i, j, lang):
    parts, k = [], i
    while k < j:
        bi = chs[k][0]; e = k
        while e < j and chs[e][0] == bi: e += 1
        a, z = chs[k][1] + 1, chs[e - 1][1] + 1
        name = bible[bi][lang]
        one = len(bible[bi]['chapters']) == 1
        parts.append(name if one else f"{name} {a}" if a == z else f"{name} {a}–{z}")
        k = e
    return '; '.join(parts)

start = datetime.date(2027, 1, 1)
plan = [{'day': d + 1, 'date': str(start + datetime.timedelta(d)),
         'weekday': (start + datetime.timedelta(d)).strftime('%a'),
         'reading_en': ref(i, j, 'en'), 'reading_ta': ref(i, j, 'ta'),
         'chapters': [[chs[k][0], chs[k][1]] for k in range(i, j)],
         'words': pre[j] - pre[i]} for d, (i, j) in enumerate(cuts)]

# self-check: every chapter exactly once, in order, 365 days
flat = [tuple(c) for p in plan for c in p['chapters']]
assert flat == [(b, c) for b, c, _ in chs] and len(plan) == 365 and plan[-1]['date'] == '2027-12-31'
json.dump(plan, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1)
ws = [p['words'] for p in plan]
print(f"days={len(plan)} chapters={len(flat)} words/day avg={T:.0f} min={min(ws)} max={max(ws)}")
