# このプロジェクトについて(Claude Code向け)

持ち主はプログラミング未経験。説明は日本語で、専門用語を避けて短く。手を動かすのはアカウント作成・鍵の登録だけにしたい、という希望。

## 目的
資金ほぼゼロで、楽天アフィリエイトの紹介をXに自動投稿して小遣いを稼ぐ。体験談の捏造はしない。【PR】表記は必須。

## 構成
- `bot/rakuten.py` 楽天ランキングAPI(2026年移行後: openapi.rakuten.co.jp、applicationId+accessKeyヘッダ+Originヘッダ)
- `bot/main.py` 価格記録 → 値下がり/ポイント/ランキングで選ぶ → `docs/index.html` 生成 → 投稿
- `bot/x_client.py` X API v2 POST /2/tweets(OAuth 1.0a)
- `.github/workflows/run.yml` 1日4回実行し、`data/` と `docs/` をコミット
- 投稿にURLを入れない理由: X APIはURL付き投稿が0.2ドル、URLなしは0.015ドル(2026年11月時点)

## 状態(2026-12-07 更新)
- 済: 楽天アフィリエイト登録(IDはまだ未確認)、Xのボット用アカウント作成(表示名「お得ウォッチ」予定、変更がうまくいかず保留)
- GitHubアカウント: Taquito1719(Macでgh認証済み)。Pages URLは https://taquito1719.github.io/rakuten-deals-bot/ になる想定
- 次: GitHubに公開リポジトリ作成→Pages有効化→URLをチャットに渡す→楽天APIアプリ登録(Webアプリ型、許可サイトにPagesのURL)
- 公開前に秘密情報が入っていないか確認すること(鍵はすべてGitHub Secretsに入れる設計で、リポジトリには入っていない)

## 状態(2026-12-03)
- コードと模擬データのテストは完了(`python3 tests/run_test.py`)
- 本物のAPIではまだ未検証。楽天のランキングAPIのURL(`/ichibaranking/api/IchibaItem/Ranking/20220601`)は外部資料ベースなので、最初の実行で404なら公式ドキュメントで現行のパスと版を確認する
- 次にやること: GitHubリポジトリ作成 → Pages有効化 → 楽天・Xの登録 → Secrets登録 → dry_run=1で試運転
- 後でやること: Amazon追加(売上実績ができてから)
