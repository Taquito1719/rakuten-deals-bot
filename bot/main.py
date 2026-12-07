"""1回分の実行: 楽天ランキング取得 → 価格を記録 → お得な商品を選ぶ → ページ更新 → Xに投稿。

環境変数 DRY_RUN=1 のときはXに投稿せず、投稿文を表示するだけ。
"""
import html
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from bot import rakuten

ROOT = Path(__file__).resolve().parent.parent
JST = timezone(timedelta(hours=9))
HISTORY = ROOT / "data" / "history.json"
PAGE = ROOT / "docs" / "index.html"


def load_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def update_history(history, items, today, keep_days):
    """商品ごとに日付と価格を記録し、古い記録は捨てる。"""
    cutoff = (datetime.fromisoformat(today) - timedelta(days=keep_days)).date().isoformat()
    for it in items:
        h = history.setdefault(it["code"], {"prices": [], "last_posted": None})
        h["name"] = it["name"]
        prices = [p for p in h["prices"] if p[0] >= cutoff and p[0] != today]
        prices.append([today, it["price"]])
        h["prices"] = prices
    for code in list(history):  # 長く見かけない商品は消す
        if not history[code]["prices"] or history[code]["prices"][-1][0] < cutoff:
            del history[code]


def classify(item, hist, cfg):
    """お得の種類と点数を決める。嘘にならないよう、データで確かめられる事実だけを使う。"""
    past = [p[1] for p in hist["prices"][:-1]]
    if past:
        high = max(past)
        drop = (high - item["price"]) / high * 100 if high else 0
        if drop >= cfg["min_drop_pct"]:
            item["kind"] = "drop"
            item["was"] = high
            item["drop_pct"] = round(drop)
            return 300 + drop
    if item["point_rate"] >= cfg["min_point_rate"]:
        item["kind"] = "point"
        return 200 + item["point_rate"]
    item["kind"] = "rank"
    return 100 - item["rank"]


def pick(items, history, cfg, today):
    cool = (datetime.fromisoformat(today) - timedelta(days=cfg["cooldown_days"])).date().isoformat()
    scored = []
    for it in items:
        if it["price"] <= 0:
            continue
        hist = history[it["code"]]
        it["score"] = classify(it, hist, cfg)
        it["can_post"] = not (hist["last_posted"] and hist["last_posted"] >= cool)
        scored.append(it)
    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored


def weighted_len(text):
    """Xの文字数(日本語は2、英数字は1として数える)。"""
    return sum(1 if ord(c) < 0x1100 else 2 for c in text)


def shorten(name, limit):
    name = name.replace("【", "[").replace("】", "]").strip()
    out = ""
    for c in name:
        if weighted_len(out + c) > limit:
            return out + "…"
        out += c
    return out


def build_post(item, cfg):
    yen = lambda n: f"{n:,}円"
    if item["kind"] == "drop":
        head = "📉楽天で値下がり中"
        detail = f"{yen(item['was'])}→{yen(item['price'])}(-{item['drop_pct']}%)\n※当アカウント調べ・直近30日の最高値との比較"
    elif item["kind"] == "point":
        head = f"💰ポイント{item['point_rate']}倍"
        detail = f"{yen(item['price'])}(ポイント{item['point_rate']}倍・期間限定の場合あり)"
    else:
        head = f"🏆楽天{item['genre']}ランキング{item['rank']}位"
        detail = yen(item["price"])
    if item["review_count"] >= 10:
        detail += f"\n★{item['review_avg']:.1f}({item['review_count']:,}件のレビュー)"
    tags = " ".join(cfg["hashtags"])
    link = item["url"] if cfg["include_link_in_post"] else "🔗プロフィールのリンクから"
    fixed = f"【PR】{head}\n\n\n{detail}\n\n{link} {tags}"
    room = 270 - weighted_len(fixed) - (23 if cfg["include_link_in_post"] else 0)
    name = shorten(item["name"], max(room, 30))
    return f"【PR】{head}\n\n{name}\n{detail}\n\n{link} {tags}"


def build_page(items, cfg, now):
    e = html.escape
    cards = []
    for it in items[: cfg["page_items"]]:
        if it["kind"] == "drop":
            badge = f"<span class='b drop'>-{it['drop_pct']}% 値下がり</span>"
            price = f"<s>{it['was']:,}円</s> <b>{it['price']:,}円</b>"
        elif it["kind"] == "point":
            badge = f"<span class='b pt'>ポイント{it['point_rate']}倍</span>"
            price = f"<b>{it['price']:,}円</b>"
        else:
            badge = f"<span class='b rk'>{e(it['genre'])} {it['rank']}位</span>"
            price = f"<b>{it['price']:,}円</b>"
        img = f"<img src='{e(it['image'])}' alt='' loading='lazy'>" if it["image"] else ""
        cards.append(
            f"<a class='card' href='{e(it['url'])}' rel='sponsored noopener' target='_blank'>{img}"
            f"<div>{badge}<p class='n'>{e(it['name'][:80])}</p><p class='p'>{price}</p>"
            f"<p class='s'>{e(it['shop'])}</p></div></a>"
        )
    return f"""<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>楽天お得情報まとめ</title>
<style>
:root{{--bg:#fafaf7;--fg:#1d1d1b;--mut:#6b6b66;--card:#fff;--line:#e6e4dc}}
@media (prefers-color-scheme:dark){{:root{{--bg:#151514;--fg:#eceae4;--mut:#9a988f;--card:#1f1f1d;--line:#33322e}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font-family:system-ui,-apple-system,"Hiragino Sans",sans-serif}}
main{{max-width:720px;margin:0 auto;padding:20px 16px 48px}}
h1{{font-size:22px;margin:8px 0 4px}} .note{{color:var(--mut);font-size:13px;line-height:1.6}}
.card{{display:flex;gap:12px;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px;margin:12px 0;color:inherit;text-decoration:none}}
.card img{{width:96px;height:96px;object-fit:contain;border-radius:8px;background:#fff;flex:none}}
.n{{margin:6px 0;font-size:14px;line-height:1.45}} .p{{margin:0;font-size:16px}} .p s{{color:var(--mut);font-size:13px}}
.s{{margin:4px 0 0;color:var(--mut);font-size:12px}}
.b{{font-size:12px;padding:2px 8px;border-radius:99px;color:#fff}} .drop{{background:#c2410c}} .pt{{background:#b45309}} .rk{{background:#4d5b3d}}
</style></head><body><main>
<p class="note">【PR】このページには楽天アフィリエイトのリンクが含まれています。リンクから購入されると運営者に報酬が入ります。</p>
<h1>楽天お得情報まとめ</h1>
<p class="note">楽天市場のランキングと価格を自動で確認して掲載しています。価格・ポイントは{now}時点のもので、変わっている場合があります。購入前に商品ページでご確認ください。値下がり率は当サイトが記録した直近30日の最高値との比較です。</p>
{''.join(cards)}
</main></body></html>
"""


def main():
    cfg = load_json(ROOT / "config.json", {})
    now = datetime.now(JST)
    today = now.date().isoformat()
    dry = os.environ.get("DRY_RUN") == "1"

    items = rakuten.fetch_all(cfg["genres"])
    print(f"取得: {len(items)}件")
    if not items:
        return

    history = load_json(HISTORY, {})
    update_history(history, items, today, cfg["history_days"])
    ranked = pick(items, history, cfg, today)

    PAGE.parent.mkdir(exist_ok=True)
    PAGE.write_text(build_page(ranked, cfg, now.strftime("%Y/%m/%d %H:%M")), encoding="utf-8")

    to_post = [it for it in ranked if it["can_post"]][: cfg["posts_per_run"]]
    for it in to_post:
        text = build_post(it, cfg)
        print("----- 投稿文 -----\n" + text + f"\n(重み付き文字数 {weighted_len(text)}/280)")
        if dry:
            continue
        from bot import x_client
        try:
            print("投稿ID:", x_client.post(text))
            history[it["code"]]["last_posted"] = today
        except Exception as e:
            print(f"[error] 投稿に失敗: {e}")

    HISTORY.parent.mkdir(exist_ok=True)
    HISTORY.write_text(json.dumps(history, ensure_ascii=False, indent=0), encoding="utf-8")


if __name__ == "__main__":
    main()
