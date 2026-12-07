import json, sys
day = int(sys.argv[1])
items = []
names = ["【公式】ワイヤレスイヤホン Bluetooth5.3 ノイズキャンセリング 最大40時間再生 防水 IPX5 マイク付き",
         "炭酸水 500ml×48本 送料無料 強炭酸 天然水仕立て",
         "トイレットペーパー ダブル 12ロール×8パック まとめ買い",
         "モバイルバッテリー 20000mAh PD20W 急速充電"]
base = [5980, 2380, 4280, 3990]
for i,(n,p) in enumerate(zip(names, base)):
    price = int(p*0.75) if (day==2 and i==0) else p
    items.append({"rank": i+1, "itemName": n, "itemPrice": price, "itemCode": f"shop:{i}",
                  "itemUrl": f"https://item.rakuten.co.jp/shop/{i}/", "affiliateUrl": f"https://hb.afl.rakuten.co.jp/x/{i}",
                  "mediumImageUrls": [f"https://thumbnail.image.rakuten.co.jp/{i}.jpg"], "shopName": "テスト店",
                  "pointRate": 10 if i==3 else 1, "reviewAverage": 4.4, "reviewCount": 1234 if i!=2 else 3})
json.dump({"Items": items}, open(f"tests/fixture_day{day}.json","w"), ensure_ascii=False)
