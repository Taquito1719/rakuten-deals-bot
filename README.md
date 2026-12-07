# 楽天お得情報 自動投稿ボット

楽天市場のランキングと価格を1日4回自動でチェックして、お得な商品を【PR】表記つきでXに投稿します。商品リンクをまとめたページ(GitHub Pages)も自動で更新されます。

## しくみ

1. GitHub Actions が毎日 8時・12時・19時・22時(日本時間)に起動する
2. 楽天ランキングAPIで、設定したジャンル(総合・家電・PC周辺機器・日用品・食品)の人気商品を取る
3. 価格を `data/history.json` に記録し、次の順で投稿する商品を選ぶ
   - 直近30日の最高値から10%以上の値下がり
   - ポイント5倍以上
   - ランキング上位
4. 同じ商品は7日間投稿しない
5. `docs/index.html`(アフィリエイトリンク付きのまとめページ)を更新し、Xに1件投稿する

投稿にはリンクを入れず、「プロフィールのリンクから」とまとめページに誘導します。X APIはURL付きの投稿が1回0.2ドル(約30円)、URLなしだと0.015ドル(約2円)なので、この方が約13分の1の費用で済みます。

## 費用

| 項目 | 費用 |
|---|---|
| 楽天API・楽天アフィリエイト | 無料 |
| GitHub(公開リポジトリならActionsも無料) | 無料 |
| X API(1日4投稿×30日=120投稿) | 約1.8ドル/月(約280円) |

X APIだけは前払いのクレジットが必要です。初めて購入すると20ドル分のボーナスが付くので、最低額の購入で数か月はもちます。

## まさきさんがやること(1回だけ、30〜40分ほど)

### 1. GitHub
1. github.com でアカウントを作る
2. このフォルダの中身で公開リポジトリ `rakuten-deals-bot` を作る(明日 Claude Code に頼めば代わりにやってくれます)
3. Settings → Pages → 「Deploy from a branch」→ `main` ブランチの `/docs` を選ぶ
4. まとめページのURL(`https://あなたの名前.github.io/rakuten-deals-bot/`)を控える

### 2. 楽天
1. 楽天アフィリエイトに登録し、アフィリエイトIDを控える
2. 楽天ウェブサービスの Developer Dashboard でアプリを新規登録する
   - 種類は **Webアプリケーション型**(GitHub Actionsは決まったIPを持たないため)
   - 許可するサイトに、手順1-4のURL(`https://あなたの名前.github.io`)を入れる
3. 発行される **applicationId** と **accessKey** を、画面のコピー機能で全文控える

### 3. X
1. ボット用のXアカウントを新しく作る(プロフィールにまとめページのURLを貼り、「楽天のお得情報を自動で紹介しています/PRを含みます」と書く)
2. console.x.com で開発者アカウントとアプリを作る
3. Billing で **支出上限(Spending limit)を5ドルなどに設定** してから、クレジットを購入する
4. アプリの権限を「Read and write」にして、Keys and tokens で次の4つを発行・控える
   - API Key / API Key Secret / Access Token / Access Token Secret
   (権限を変えたあとに Access Token を発行し直すこと。先に発行したものは読み取り専用のままになる)

### 4. GitHubに鍵を登録
リポジトリの Settings → Secrets and variables → Actions → New repository secret で、次の8つを登録する。

| 名前 | 中身 |
|---|---|
| RAKUTEN_APP_ID | 楽天の applicationId |
| RAKUTEN_ACCESS_KEY | 楽天の accessKey |
| RAKUTEN_AFFILIATE_ID | 楽天のアフィリエイトID |
| RAKUTEN_ORIGIN | `https://あなたの名前.github.io` |
| X_API_KEY | XのAPI Key |
| X_API_SECRET | XのAPI Key Secret |
| X_ACCESS_TOKEN | XのAccess Token |
| X_ACCESS_SECRET | XのAccess Token Secret |

### 5. 試運転
Actions タブ → deals-bot → Run workflow(dry_run は `1` のまま)。ログに投稿文が出ればOK。問題なければ `0` で実行すると本当に投稿され、以降は自動で動きます。

## ルールまわり

- 投稿とページの両方に【PR】を表示(ステマ規制対応)
- 「使ってみた」などの体験談は書かず、価格・ポイント倍率・ランキング順位・レビュー件数など、楽天のデータで確かめられる事実だけを載せる
- 値下がり率は「当アカウント調べ・直近30日の最高値との比較」と明記(二重価格表示にならないように)
- X APIのセルフサーブでは、いいね・フォロー・他人への自動返信はできないので、ボットは投稿だけを行う

## 設定の変え方

`config.json` で、ジャンル、1回の投稿数、値下がりの基準(%)、ポイント倍率の基準、同じ商品を投稿しない日数、ハッシュタグを変えられます。

## 今後やること

- Amazonアソシエイトを追加:Amazonの商品APIは、先にアソシエイト経由の売上実績がないと使えないため、楽天で売上が立ってから追加する
- 投稿の反応を見て、ジャンルと投稿時間を調整する
- Instagram・TikTok への展開は、Xで回り始めてから検討する

## テスト

```
python3 tests/make_fixture.py 1 && python3 tests/make_fixture.py 2
python3 tests/run_test.py
```
ネットにつながず、模擬データで「1日目に記録→2日目に25%値下がり→最優先で選ばれる」流れを確かめます。
