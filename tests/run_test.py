"""2日分の模擬データで通しテスト。1日目は記録、2日目にイヤホンが25%値下がり→最優先で選ばれるはず。"""
import json, os, sys
from datetime import datetime
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bot import main as m
cfg = json.load(open("config.json"))
cfg["genres"] = [{"id": "0", "name": "総合"}]
hist = {}
for day, date in [(1, "2026-12-01"), (2, "2026-12-02")]:
    os.environ["RAKUTEN_FIXTURE"] = f"tests/fixture_day{day}.json"
    items = m.rakuten.fetch_ranking("0", "総合")
    m.update_history(hist, items, date, 30)
    ranked = m.pick(items, hist, cfg, date)
    print(f"== {date} 1位: {ranked[0]['kind']} {ranked[0]['name'][:15]}")
assert ranked[0]["kind"] == "drop" and ranked[0]["drop_pct"] == 25, ranked[0]
assert ranked[1]["kind"] == "point"
for it in ranked[:3]:
    t = m.build_post(it, cfg); n = m.weighted_len(t)
    assert t.startswith("【PR】") and n <= 280, (n, t)
    print(t, f"\n[{n}/280]\n")
cfg["include_link_in_post"] = True
t = m.build_post(ranked[0], cfg); assert "https://hb.afl" in t and m.weighted_len(t) <= 280
page = m.build_page(ranked, cfg, "2026/12/02 12:00")
assert "【PR】" in page and "rel='sponsored" in page and "<s>5,980円</s>" in page
open("docs/preview.html","w").write(page)
print("ALL OK")
