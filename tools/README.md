# 本书工具（文渊阁开书；12-04 WYG 批量开书脚本，12-07 账号B 补全书登记与借库首跑）

脚本里路径写死 /home/user/work（src/、plan/、dzg/），复用时改。全书登记顺序：
1. `plan_vols.py <dzg目录> <书名> <Commons册,..> <out.json> 40` → `vols_plan.json`（[册号, Commons册, djvu起, djvu止]，按殆知阁卷界约 40 djvu 页一册）
2. `detect.py`（版框）→ `mk_splits.py`（拆页表）→ `narrow.py` 扫 h<2000／w<1500 → `fix_narrow.py`（框塌成窄条，按本册中位框补高）、`fix_width.py`（框只抓到半边，按中位补宽）→ `viewsplit.py` 看图核
3. `reg_vols.py <书id> src vols_plan.json pages.json --only … --by … --title …`（先 `--dry-run`；写令牌）登记 R2 页表；再 `guji source pagemeta <书id> <册> --src-sizes <djvused 每页宽高> --why …` 补页面范围旁车
4. `make_page_pins.py` 出全书页钉位；cv `scripts/shiji_dzg_layout.py` 出格位表；册 yaml 写 `corpus: 1`；`guji db push`
5. 借库首跑：`borrow_run.sh <册>`（本机沙箱，不存包不回库），统计 `borrow_run_stats.py`
