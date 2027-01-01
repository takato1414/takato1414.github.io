# 研究業績の更新方法

業績と受賞歴の編集先は [publications/catalog の catalog](https://github.com/takato1414/takato1414.github.io/tree/publications/catalog/catalog) です。サイトのデザインが変わっても、このフォルダを引き継ぎます。編集は論文や発表ごとに一度で済みます。

## 1件追加する

1. [records](records) から該当するファイルを開きます。原著論文は journal-papers、国際会議は international-proceedings、国内会議は domestic-proceedings、招待講演は invited-talks、解説・総説は review-articles、書籍は books、プレプリントは preprints です。
2. 同じ年の先頭に1件分を追加します。年は新しい順、同じ年はファイル内の順で表示します。IDは半角英小文字・数字・ハイフンで決めます。既存のIDは変えません。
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
- ホームの研究事例から論文を参照する場合は、各言語の content 下の _index.md にある cases の work でIDを指定します。図版の出典に使った版は出版版と異なる場合があります。
- 研究費、職歴、お知らせの本文は従来の編集先に残ります。業績の一覧やダウンロード用ファイルを直接書き換える必要はありません。

## 登録前の確認と書き出し

リポジトリの直下で Python 3.12 を使います。最初に仮想環境を有効にしてから実行してください。

~~~sh
python3 -m pip install -r catalog/requirements.txt
python3 catalog/library.py check
python3 -m unittest discover -s catalog
python3 catalog/library.py export /tmp/horii-exports
~~~

BibTeXがあるときは以下のコマンドでYAML案を作れます。ファイルは自動変更されません。著者順、誌名、年、種別、DOIを確認し、出力先のコメントに従って追記します。たとえば国内会議は --section domestic-proceedings を指定します。

~~~sh
python3 catalog/library.py import-bib new.bib --visibility both
~~~

同じID、同じDOI、大文字小文字や記号の違いだけの同年・同種別・同会場の題名、参照先のない受賞などは検査で止めます。外部データベースの自動巡回や書誌情報の正誤判定は行いません。BibTeXは既存の書誌から作るため、投稿時には巻号やページ、著者名表記もご確認ください。

各言語について業績のCSV・BibTeX・JSON、受賞歴のCSV、年別集計のHTML・CSVを作ります。集計はその言語の一覧に載せた件数です。論文と発表は別に数えます。HTMLのリンクと印刷用スタイルはサイト側で提供します。

## デザインへの反映

台帳の修正を publications/catalog にコミットしたあと、採用するデザインのブランチで以下を実行し、取り込んだ内容を確認してからビルドします。両方を比較する期間は両方で実行します。台帳の変更が他のブランチや公開サイトへ即時に配信されることはありません。

~~~sh
git fetch origin
git merge origin/publications/catalog
npm run build
~~~

比較中に同じ台帳を使って試すには、別の作業ディレクトリに置いた catalog を CATALOG_DIR で指定できます。コマンド本体は各サイトに取り込まれた版を使います。採用後に管理先を main に一本化する場合にも、catalog 以下の構成は共通です。

現行の Hugo のように sections で一覧を記述するサイトには、次のコマンドで日英の業績一覧と経歴の4ファイルを別の新規ディレクトリに書き出せます。既存のソースを上書きしません。差分をレビューしてから適用します。旧構成では研究テーマと個別ページはこのコマンドの対象外です。

~~~sh
python3 catalog/legacy.py . /tmp/horii-hugo-review
~~~
