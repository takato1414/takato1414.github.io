# 堀井隆斗 個人サイト / Hugo 版

ページ上部の「研究業績」から一覧を開けます。スマートフォンではメニュー内にあります。日本語は /、英語は /en/ で表示します。

今回の試作については [設計](docs/design.md) と [確認記録](docs/review.md) を参照してください。

## 業績の更新

[共通台帳の更新方法](catalog/README.md) に従い、公開サイトの共通台帳で編集します。日英の業績一覧、年別集計、主要論文、要旨、研究テーマの関連文献、受賞歴、印刷用の経歴・業績をビルド時に作成します。publications.bib による旧テーマの自動取り込みはこの版では使いません。

- /publications/ と /en/publications/ でキーワード、種別、年、主要論文の条件を組み合わせられます。条件を絞ると CSV と BibTeX は該当分だけを出力します。受賞歴 CSV と印刷用 CV には各言語の全件が入ります。
- /exports/counts-ja.html と /exports/counts-en.html では種別と年ごとの掲載件数を確認でき、数字から対象の一覧に移動できます。
- JavaScript が無効な場合も、一覧、全文献の CSV と BibTeX、各文献の書誌、印刷用ページを利用できます。
- 業績以外の原稿は content/ja と content/en にあります。画像と本文を持つ論文のディレクトリでは work に台帳の ID を指定します。generated/、static/exports/、data/library.json は毎回生成されます。

## 手元での確認

Git LFS と Python 3.12 を用意してください。初回は仮想環境を作ります。

~~~sh
git lfs pull
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r catalog/requirements.txt
python3 -m unittest discover -s catalog
~~~

Hugo Extended 0.159.2 を使用します。テーマの追加や Node.js のインストールは不要です。テンプレートは layouts/_partials/horii、スタイルは assets/horii にあります。

~~~sh
python3 scripts/prepare.py
hugo --minify
python3 scripts/check_site.py public
python3 -m http.server 4321 --directory public
~~~

Node.js があれば最初の3行を npm run build で実行できます。

ブラウザで http://localhost:4321/ を開きます。ビルド前に原稿と業績を読み込むため、元のファイルを変更したときは再度ビルドしてください。別のチェックアウトにある台帳の確認には、ビルド前に環境変数 CATALOG_DIR でその catalog ディレクトリを指定します。

公開用の main とは独立した比較用ブランチです。現行の URL と照合するには、scripts/check_site.py の最後に --previous と旧出力先を指定します。検査対象は HTML の基本構造、画像の代替テキストの有無、内部のページ・ファイル・フラグメントです。外部リンクの生存確認は含みません。
