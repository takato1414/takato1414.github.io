# 研究業績の更新方法

公開サイトの業績と受賞歴は main のこのフォルダで管理します。日英の一覧、主要論文、論文の個別ページ、研究テーマの関連文献、経歴ページの受賞歴をビルド時に生成します。過去のデザイン検討用ブランチを更新する必要はありません。

## 1件追加する

1. [records](records) から該当するファイルを開きます。原著論文は journal-papers、国際会議は international-proceedings、国内会議は domestic-proceedings、招待講演は invited-talks、解説・総説は review-articles、書籍は books、プレプリントは preprints です。
2. 同じ年の先頭に1件分を追加します。サイトではファイルに記入した順番を保ちます。CSVなどの書き出しは種別の中で年の新しい順です。IDは半角英小文字・数字・ハイフンで決めます。既存のIDは変えません。
3. 著者名は原著の順に並べます。DOIは識別子だけを doi 欄に書きます。DOIのない業績には url または arxiv を使えます。開催地、月、巻号、ページなどは details に記入します。{year} は年に置き換わります。
4. visibility で掲載先を選びます。both は日英、ja と en は片方の一覧、research は研究紹介の参考文献だけに使います。en 欄では英語版で異なる項目だけを指定できます。ja の業績でも en 欄と topics の両方があれば英語の研究紹介に引用します。どの設定も公開可能な情報だけを記入してください。

以下は登録済みの招待講演の例です。

~~~yaml
- id: talk-2026-001
  year: 2026
  authors:
  - Takato Horii
  title: 'Sliding the Human–Robot Boundary: From Cybernetic Avatars to Physical AI'
  venue: Humanoids 2026 Workshop on Designing the Human-Robot Boundary
  details: Santa Clara, CA, USA, December 7, {year}.
  url: /blog/humanoids2026-hrb-workshop/
  visibility: both
~~~

## ほかのページとの関係

- 主要論文に載せるときは featured を true にします。topics に研究テーマのディレクトリ名と表示順を指定すると、該当する研究紹介に文献を掲載します。要旨ページの本文とタグは page の日英欄に書きます。例は [LiP-LLM](records/journal-papers.yaml) です。
- 雑誌論文を国際会議でも発表した場合、会議側に presentation_of で元のIDを指定すると、題名、著者、論文リンクを共有できます。例は [lip-llm-icra2025](records/international-proceedings.yaml) です。会議発表を別の査読論文として出力しないよう、BibTeXでは misc とします。
- 受賞は [awards.yaml](awards.yaml) に一度登録します。任意の work 欄に業績IDを入れると業績にも賞名を表示します。受賞日は文字列（例 '2026.12'）で指定します。
- トップページには、要旨ページを持ち featured が true の論文のうち、従来どおり日付の新しい4件を表示します。既存ページの work は ID を参照します。新しい要旨は page に date、掲載言語ごとの abstract と tags を設定します。画像は content/ja/publications/または content/en/publications/ の下に ID と同名のフォルダを作り、featured.jpg として置けます。
- topics のキーは研究テーマのディレクトリ名、値は1から始まる表示順です。同じテーマ内で重複しない数字を指定します。英語版だけ誌名や表題が異なるときは en 欄で指定します。従来の大文字表記や引用の短縮形を保つための title_case や style は、新規登録時には省略できます。
- 研究費、職歴、お知らせの本文は従来の編集先に残ります。業績の一覧やダウンロード用ファイルを直接書き換える必要はありません。

## 登録前の確認と書き出し

リポジトリの直下で Python 3.12 を使います。最初に仮想環境を有効にしてから実行してください。

~~~sh
python3 -m pip install -r catalog/requirements.txt
python3 catalog/library.py check
python3 -m unittest discover -s catalog
python3 catalog/hugo.py
~~~

BibTeXがあるときは以下のコマンドでYAML案を作れます。ファイルは自動変更されません。著者順、誌名、年、種別、DOIを確認し、出力先のコメントに従って追記します。たとえば国内会議は --section domestic-proceedings を指定します。

~~~sh
python3 catalog/library.py import-bib new.bib --visibility both
~~~

同じID、同じDOI、大文字小文字や記号の違いだけの同年・同種別・同会場の題名、参照先のない受賞などは検査で止めます。外部データベースの自動巡回や書誌情報の正誤判定は行いません。BibTeXは既存の書誌から作るため、投稿時には巻号やページ、著者名表記もご確認ください。

## サイトへの反映

リポジトリ直下で `pnpm dev` を実行すると、台帳を検査してからプレビューを起動します。編集中は別のターミナルで `pnpm run catalog` を実行すると、台帳や研究紹介の新しい内容を読み込めます。業績を含むページの生成先は generated/content です。Hugo がこのディレクトリから原稿を読み込み、それ以外の本文と画像は従来の content から読み込みます。

公開前の確認には `pnpm build` を使います。main への反映時は GitHub Actions が同じ処理を行います。自動生成した Markdown や、旧テーマ用の publications.bib はコミットしません。

## 手元で書誌データが必要なとき

`python3 catalog/library.py export /tmp/horii-exports` で各言語の業績の CSV・BibTeX・JSON、受賞歴の CSV、年別集計の CSV・HTML を出力できます。これらは公開サイトには追加されません。件数は各言語の一覧に基づき、同じ研究の論文と学会発表を別々に数えます。
