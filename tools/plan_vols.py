"""按殆知阁 roll（卷）边界给一部书分册。输出 vols_plan.json：[[册号, Commons册, djvu起, djvu止], ...]（同汉书口径）。
规则：不跨 Commons 册；目标每册约 TARGET 个 djvu 页；只在新「卷N」开头处切（卷N考證并给前一卷）；
书包含 djvu 范围由 segments 的 book 名决定（不录附书）。
用法: plan_vols.py <jsonl目录> <书名> <冊号,冊号..> <out.json> [target=40]"""
import json, sys, re
src, name, vols, out = sys.argv[1:5]
TARGET = int(sys.argv[5]) if len(sys.argv) > 5 else 40
STOP = sys.argv[6] if len(sys.argv) > 6 else None  # 从第一个 roll 名以此开头的页起不录（如附于书末的释音）
plan = []; no = 0
for v in vols.split(','):
    recs = [json.loads(l) for l in open(f'{src}/{v}.jsonl', encoding='utf-8')]
    recs = [r for r in recs if r['book']['name'] == name]
    pages = {}
    for r in recs: pages.setdefault(r['djvu'], r.get('roll', {}) and r['roll']['name'] if r.get('roll') else None)
    # 每个 djvu 页首个出现的 roll 名；一页可含两个卷（卷末与下一卷首），用「页上出现的最后一个 roll」判断下页是否新卷
    first_roll = {}; last_roll = {}
    for r in recs:
        n = r['roll']['name'] if r.get('roll') else None
        first_roll.setdefault(r['djvu'], n); last_roll[r['djvu']] = n
    ds = sorted(first_roll)
    if STOP:
        stops = [p for p in ds if (first_roll[p] or '').startswith(STOP)]
        if stops: ds = [p for p in ds if p < stops[0]]
    lo, hi = ds[0], ds[-1]
    # 候选切点：djvu 页 p，使 p 的 first_roll 是新「卷N」(非考證，且与 p-1 的 last_roll 不同)
    def is_main(n): return bool(n) and not any(n.endswith(x) for x in ('考證', '考证', '攷證', '跋語')) and not n.startswith('[')
    cuts = [p for p in ds[1:] if first_roll[p] != last_roll.get(p - 1) and is_main(first_roll[p])]
    start = lo
    while start <= hi:
        end_target = start + TARGET - 1
        if end_target >= hi - TARGET // 3: end = hi  # 尾巴并入
        else:
            # 取最接近 end_target+1 的切点 c（册从 c 起），册止于 c-1
            cand = [c for c in cuts if c > start + TARGET // 2 and c <= start + TARGET * 3 // 2]
            c = min(cand, key=lambda c: abs(c - (end_target + 1))) if cand else end_target + 1
            end = c - 1
        no += 1; plan.append([no, v, start, end]); start = end + 1
json.dump(plan, open(out, 'w'))
print(name, len(plan), '册；页数', [b - a + 1 for _, _, a, b in plan][:12], '...')
