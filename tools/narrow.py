"""扫拆页表里 h<2000 或 w<1500 的行（只看计划里给定册范围）。用法: narrow.py <key> [册,册..]"""
import json, sys
key = sys.argv[1]; only = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None
plan = json.load(open(f'/home/user/work/plan/{key}.json')); bad = []
sp = {}
for no, f, a, b in plan:
    if only and f'{no:02d}' not in only: continue
    sp.setdefault(f, json.load(open(f'/home/user/work/src/splits_{f}.json')))
    for r in sp[f]:
        if a <= r['ia_leaf'] <= b and (r['xywh'][3] < 2000 or r['xywh'][2] < 1500):
            bad.append((f'{no:02d}', f, r['ia_leaf'], r['canvas_seq'][-1], r['xywh']))
for x in bad: print(*x)
print(key, 'narrow rows', len(bad))
