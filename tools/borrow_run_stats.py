"""先行册借库首跑统计（账号B G4 组 12-07）：borrow_run_stats.py <产物册目录> <页钉位jsonl> <册号>
整册／正文页（有页钉位的页）放行率、待审格数与 pending_reason 构成、放行<80% 的页、align_ref 未锚页。"""
import json, sys, os, collections, glob
prod, pins, vol = sys.argv[1:4]
pinned = {json.loads(l)['page'] for l in open(pins) if json.loads(l)['book'] == vol}
def load(step, p):
    f = f'{prod}/{step}/p{p:04d}.json'
    if not os.path.exists(f): return None
    d = json.load(open(f)); return d.get(step, d)
pages = sorted(int(os.path.basename(f)[1:5]) for f in glob.glob(f'{prod}/decide_gate/p*.json'))
allp = sorted(int(os.path.basename(f)[1:5]) for f in glob.glob(f'{prod}/page_survey/p*.json'))
tot = collections.Counter(); body = collections.Counter(); why = collections.Counter(); low = []; noanchor = []; missing = [p for p in allp if p not in pages]
for p in pages:
    g = load('decide_gate', p); m = g['metrics']; n, a = m.get('n_cells', 0), m.get('n_admit', 0)
    tot['cells'] += n; tot['admit'] += a
    if p in pinned: body['cells'] += n; body['admit'] += a; body['pages'] += 1
    if n and a / n < 0.8: low.append((p, a, n))
    ar = load('align_ref', p)
    if ar is not None and not ar.get('anchored'): noanchor.append(p)
    cd = load('char_decide', p)
    for col in (cd or {}).get('columns', []):
        for ch in col['chars']:
            if not ch.get('admit'): why[ch.get('pending_reason') or ('group:'+ch['doubts'][0] if ch.get('doubts') else '—')] += 1
r = lambda c: f"{c['admit']}/{c['cells']}（{100*c['admit']/max(1,c['cells']):.2f}%）"
out = dict(vol=vol, pages=len(allp), gated=len(pages), missing=missing[:20], n_missing=len(missing),
           whole=r(tot), body=r(body), body_pages=body['pages'], pending=tot['cells'] - tot['admit'],
           pending_by_channel=dict(why.most_common(8)), low_pages=low[:30], n_low=len(low), no_anchor=noanchor[:30], n_no_anchor=len(noanchor))
print(json.dumps(out, ensure_ascii=False))
