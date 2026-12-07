"""按分册计划把 Commons 文淵閣 djvu 的页范围登记成册页表（R2）。改自汉书 reg_vols.py，参数化。
用法: reg_vols.py <BOOKID> <src目录> <plan.json> <pages.json> [--dry-run] [--only 03,04] --by <名> --title <书名>
src 目录需有: djvu/<NNNN>.djvu、info/<NNNN>.json（Commons imageinfo 的 query 原样）、splits_<NNNN>.json
pages.json: {"0264": 1183, ...}（Commons 册总页数，用于 skip 其它页）
环境: GUJI_DATA_TOKEN 要写令牌（先 --dry-run）。"""
import sys, json, os
from pathlib import Path
from guji_manager.datastore import sources as S
from guji_manager import cli_source as C
BOOK = sys.argv[1]; WS = BOOK
SRC = Path(sys.argv[2]); plan = json.load(open(sys.argv[3])); FILES = {k: int(v) for k, v in json.load(open(sys.argv[4])).items()}
dry = '--dry-run' in sys.argv
only = {int(x) for x in sys.argv[sys.argv.index('--only') + 1].split(',')} if '--only' in sys.argv else None
by = sys.argv[sys.argv.index('--by') + 1] if '--by' in sys.argv else 'WYG'
title = sys.argv[sys.argv.index('--title') + 1] if '--title' in sys.argv else BOOK
info = {}
for n in FILES:
    p = SRC / 'info' / f'{n}.json'
    if not p.exists(): continue
    d = json.load(open(p)); ii = list(d['query']['pages'].values())[0]; im = ii['imageinfo'][0]
    info[n] = {'n': n, 'title': ii['title'], 'url': im['url'].split('?')[0], 'sha1': im['sha1'], 'size': im['size'], 'timestamp': im['timestamp']}
src = C._src()
rec_of = {}
needed = sorted({v[1] for v in plan if (not only or v[0] in only)})
for name in needed:
    rec_of[name] = S.commons_source(SRC / 'djvu' / f'{name}.djvu', info[name])
zips = {}
def zip_of(name):
    if name not in zips:
        z = SRC / f'leaves_{name}.zip'
        if not z.exists(): S.djvu_to_zip(SRC / 'djvu' / f'{name}.djvu', z)
        zips[name] = z
    return zips[name]
for no, name, a, b in plan:
    vol = f'{no:02d}'
    if only and no not in only: continue
    rec = dict(rec_of[name])
    first = min(v[0] for v in plan if v[1] == name)
    if not dry:
        if no == first or 'r2' not in rec_of[name]:
            rec['r2'] = S.store_original(src, BOOK, vol, rec); rec_of[name]['r2'] = rec['r2']
        else:
            rec['r2'] = rec_of[name]['r2']
    rows = [dict(r, vol=vol) for r in json.load(open(SRC / f'splits_{name}.json')) if a <= r['ia_leaf'] <= b]
    skip = set(range(1, FILES[name] + 1)) - set(range(a, b + 1))
    pages, blobs = S.build_from_zip(zip_of(name), splits=C._load_splits(rows, vol), skip=skip)
    print(f'册{vol}: {name} djvu {a}–{b}（{b - a + 1} 页）→ {len(pages)} 个半叶页，{sum(len(x) for x in blobs.values()) / 1e6:.1f} MB', flush=True)
    if dry: continue
    table = S.new_table(BOOK, vol, ws=WS, book=vol, sources=[{'key': 's1', **rec}], pages=pages, decoder='ddjvu')
    try:
        out = S.publish(src, table, blobs, by=by, why=f'《{title}》文淵閣本按卷分冊：第{no}册（Commons {name}冊.djvu 第{a}–{b}页，一页拆四个半叶）')
    except S.TableConflict:
        print(f'  册{vol} 已在 R2，沿用', flush=True); S.write_pointer(src, WS, vol, BOOK, vol); continue
    S.write_pointer(src, WS, vol, BOOK, vol)
    print(f'  ✓ 发布 {BOOK}/{vol} r{out["rev"]:03d}：{out["n_pages"]} 页', flush=True)
