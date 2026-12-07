"""版框只抓到半边（宽 <0.75 页宽、高正常）的块：x 范围用邻页同半中位数（按页宽归一）替换，再重出拆页表。
用法: fix_width.py <册NNNN> <页,页..>（改 src/diag/NNNN.json，原件已在 .orig）"""
import json, sys, subprocess, statistics as st
v, pages = sys.argv[1], {int(x) for x in sys.argv[2].split(',')}
S = '/home/user/work/src'; p = f'{S}/diag/{v}.json'
d = json.load(open(p)); byp = {x['page']: x for x in d}
good = lambda x, b: b and (b[1] - b[0]) / x['W'] > 0.75
fixed = []
for x in d:
    if x['page'] not in pages: continue
    for i in (0, 1):
        b = x['blocks'][i]
        if b and not good(x, b):
            nb = [(byp[q]['blocks'][i][0] / byp[q]['W'], byp[q]['blocks'][i][1] / byp[q]['W']) for q in range(x['page'] - 12, x['page'] + 13) if q in byp and q != x['page'] and good(byp[q], byp[q]['blocks'][i])]
            x['blocks'][i] = [int(st.median(n[0] for n in nb) * x['W']), int(st.median(n[1] for n in nb) * x['W']), b[2], b[3]]; fixed.append((x['page'], i))
json.dump(d, open(p, 'w'))
subprocess.run(['python3', 'mk_splits.py', f'{S}/djvu/{v}.djvu', v, p, '', f'{S}/splits_{v}.json', f'{S}/splitrep_{v}.json'], check=True, stdout=subprocess.DEVNULL)
print(v, 'fixed', fixed)
