"""楽天ウェブサービス(2026年移行後の openapi.rakuten.co.jp)からランキングを取る。"""
import json
import os
import time

import requests

RANKING_URL = os.environ.get(
    "RAKUTEN_RANKING_URL",
    "https://openapi.rakuten.co.jp/ichibaranking/api/IchibaItem/Ranking/20220601",
)


def _normalize(raw, genre_name):
    """APIの1商品を、ボット内で使う形にそろえる。"""
    images = raw.get("mediumImageUrls") or []
    image = ""
    if images:
        first = images[0]
        image = first.get("imageUrl", "") if isinstance(first, dict) else first
    return {
        "code": raw.get("itemCode", ""),
        "name": raw.get("itemName", ""),
        "price": int(raw.get("itemPrice") or 0),
        "url": raw.get("affiliateUrl") or raw.get("itemUrl", ""),
        "image": image,
        "shop": raw.get("shopName", ""),
        "rank": int(raw.get("rank") or 999),
        "point_rate": int(raw.get("pointRate") or 1),
        "review_avg": float(raw.get("reviewAverage") or 0),
        "review_count": int(raw.get("reviewCount") or 0),
        "genre": genre_name,
    }


def fetch_ranking(genre_id, genre_name):
    """1ジャンル分のランキング(最大30件)を返す。"""
    fixture = os.environ.get("RAKUTEN_FIXTURE")
    if fixture:  # テスト用: ネットに出ずにファイルから読む
        with open(fixture, encoding="utf-8") as f:
            data = json.load(f)
        return [_normalize(i, genre_name) for i in data["Items"]]

    params = {
        "applicationId": os.environ["RAKUTEN_APP_ID"],
        "affiliateId": os.environ.get("RAKUTEN_AFFILIATE_ID", ""),
        "format": "json",
        "formatVersion": 2,
    }
    if genre_id and genre_id != "0":
        params["genreId"] = genre_id
    headers = {
        "accessKey": os.environ["RAKUTEN_ACCESS_KEY"],
        # アプリ登録で許可したサイト(GitHub PagesのURL)を名乗る
        "Origin": os.environ.get("RAKUTEN_ORIGIN", ""),
        "Referer": os.environ.get("RAKUTEN_ORIGIN", ""),
    }
    for attempt in range(3):
        res = requests.get(RANKING_URL, params=params, headers=headers, timeout=20)
        if res.status_code == 429 and attempt < 2:
            time.sleep(3 * (attempt + 1))
            continue
        if res.status_code != 200:
            raise RuntimeError(f"楽天API {res.status_code}: {res.text[:300]}")
        return [_normalize(i, genre_name) for i in res.json().get("Items", [])]
    return []


def fetch_all(genres):
    items = {}
    for g in genres:
        try:
            for it in fetch_ranking(g["id"], g["name"]):
                if it["code"] and it["code"] not in items:
                    items[it["code"]] = it
        except Exception as e:  # 1ジャンル失敗しても他は続ける
            print(f"[warn] {g['name']} の取得に失敗: {e}")
        time.sleep(1.5)  # 流量制限よけ
    return list(items.values())
