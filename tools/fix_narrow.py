"""版框检测失败（块明显偏矮）的页：用邻近页同半（上/下开）版框按页尺寸归一后的中位数替换，再重出拆页表。
用法: fix_narrow.py <册NNNN>（改 src/diag/NNNN.json，原件 .orig；重跑 mk_splits）"""
import json, sys, os, shutil, subprocess, statistics as st
v = sys.argv[1]; S = '/home/user/work/src'; p = f'{S}/diag/{v}.json'
if not os.path.exists(p + '.orig'): shutil.copy(p, p + '.orig')
d = json.load(open(p + '.orig')); byp = {x['page']: x for x in d}
def norm(x, b): return [b[0] / x['W'], b[1] / x['W'], b[2] / x['H'], b[3] / x['H']]
def good(x, b): return b and (b[3] - b[2]) / x['H'] > 0.38 and (b[1] - b[0]) / x['W'] > 0.75
fixed = []
for x in d:
    for i in (0, 1):
        b = x['blocks'][i]
        if b and not good(x, b) and (b[3] - b[2]) / x['H'] < 0.33:
            nb = [norm(byp[q], byp[q]['blocks'][i]) for q in range(x['page'] - 12, x['page'] + 13) if q in byp and q != x['page'] and good(byp[q], byp[q]['blocks'][i])]
            if len(nb) >= 4:
                m = [st.median(n[k] for n in nb) for k in range(4)]
                x['blocks'][i] = [int(m[0] * x['W']), int(m[1] * x['W']), int(m[2] * x['H']), int(m[3] * x['H'])]; fixed.append((x['page'], i))
json.dump(d, open(p, 'w'))
subprocess.run(['python3', 'mk_splits.py', f'{S}/djvu/{v}.djvu', v, p, '', f'{S}/splits_{v}.json', f'{S}/splitrep_{v}.json'], cwd='/home/user/work/tools', check=True, stdout=subprocess.DEVNULL)
json.dump(fixed, open(f'{S}/fixed_{v}.json', 'w')); print(v, 'fixed', len(fixed))
