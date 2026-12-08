"""Public-domain Bible art from Wikimedia Commons.

  python3 fetch_art.py catalog <out.json> "Category:A" "Category:B" ...   # list every file in those categories
  python3 fetch_art.py get <catalog.json> <art_dir> <id> [<id> ...]      # download chosen images (2000 px wide)
"""
import json, os, re, sys, time, urllib.parse, urllib.request

API = 'https://commons.wikimedia.org/w/api.php'
UA = {'User-Agent': 'BibleReels2027/1.0 (personal non-commercial gospel reels)'}  # Commons asks every client for one


def api(**q):
    q.update(format='json', formatversion=2)
    with urllib.request.urlopen(urllib.request.Request(API + '?' + urllib.parse.urlencode(q), headers=UA), timeout=60) as r:
        return json.load(r)


def members(cat):
    out, cont = [], {}
    while True:
        r = api(action='query', list='categorymembers', cmtitle=cat, cmtype='file', cmlimit=500, **cont)
        out += [m['title'] for m in r['query']['categorymembers']]
        if 'continue' not in r: return out
        cont = {'cmcontinue': r['continue']['cmcontinue']}


def catalog(out, cats):
    items = []
    for cat in cats:
        prefix = re.sub(r'[^a-z]', '', cat.split(':', 1)[1].lower())[:12]
        files = sorted(members(cat))
        assert files, f'no files in {cat}'
        for i, f in enumerate(files, 1):
            title = re.sub(r'\.(jpe?g|png|tiff?)$', '', f.split(':', 1)[1], flags=re.I)
            items.append({'id': f'{prefix}_{i:03d}', 'file': f, 'title': title, 'category': cat})
        print(f'{cat}: {len(files)} files', file=sys.stderr)
    json.dump(items, open(out, 'w'), ensure_ascii=False, indent=0)


def get(cat_path, art_dir, ids):
    cat = {c['id']: c for c in json.load(open(cat_path))}
    os.makedirs(art_dir, exist_ok=True)
    need = [i for i in ids if not any(os.path.exists(f'{art_dir}/{i}{e}') for e in ('.jpg', '.png'))]
    for k in range(0, len(need), 40):
        chunk = need[k:k + 40]
        r = api(action='query', titles='|'.join(cat[i]['file'] for i in chunk), prop='imageinfo', iiprop='url', iiurlwidth=2000)
        urls = {p['title']: p['imageinfo'][0].get('thumburl') or p['imageinfo'][0]['url'] for p in r['query']['pages'] if 'imageinfo' in p}
        for i in chunk:
            u = urls.get(cat[i]['file'].replace('_', ' ')) or urls.get(cat[i]['file'])
            assert u, f'no url for {i} ({cat[i]["file"]})'
            ext = '.png' if u.lower().endswith('.png') else '.jpg'
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120) as resp:
                open(f'{art_dir}/{i}{ext}', 'wb').write(resp.read())
            time.sleep(0.2)  # be polite to Commons
    print(f'{len(need)} downloaded, {len(ids) - len(need)} already there', file=sys.stderr)


if __name__ == '__main__':
    if sys.argv[1] == 'catalog': catalog(sys.argv[2], sys.argv[3:])
    else: get(sys.argv[2], sys.argv[3], sys.argv[4:])
