# 堀井隆斗 個人サイトの設計案　A案　プロフィールと所属研究室

## 最初の一分で伝えたいこと

関心を持って訪れた人に、堀井隆斗がどこで何を研究しているかを伝え、気になった実験を一つ選んでもらう。論文名を知っている人は常設の「業績」から、企業の方は「共同研究」から入れるようにする。

顔写真と氏名、所属、研究概要をまとめる。共同研究者が研究室や外部の業績情報を確かめられるよう、二つの所属研究室、researchmap、Google Scholarにリンクする。

## 根拠と採用した原則

判断の基準は [Apple HIG](https://developer.apple.com/design/human-interface-guidelines/) の [アクセシビリティ](https://developer.apple.com/design/human-interface-guidelines/accessibility)、[レイアウト](https://developer.apple.com/design/human-interface-guidelines/layout)、[文字](https://developer.apple.com/design/human-interface-guidelines/typography)、[ボタン](https://developer.apple.com/design/human-interface-guidelines/buttons)。内容の重要度と読み順を一致させる。利用者の文字サイズ、コントラスト、動きの設定を尊重し、指とキーボードの双方で操作できるようにする。Webでの検証には [WCAG 2.2](https://www.w3.org/TR/WCAG22/) を用いる。以下の寸法はこのサイト用に定めた値である。

| 参照先 | サイトへの適用 |
|---|---|
| [Material 3](https://m3.material.io/foundations/layout/layout-overview/overview)・[アクセシビリティ](https://m3.material.io/foundations/overview/principles) | 端末名に依存せず、使える幅で配置と情報の優先順を決める。 |
| [Fluent 2](https://fluent2.microsoft.design/layout)・[アクセシビリティ](https://fluent2.microsoft.design/accessibility) | タイトルと本文の左端、ラベルと操作部の対応を固定。文字とアイコンで状態が分かるようにする。 |
| [Carbon](https://carbondesignsystem.com/elements/spacing/overview/)・[2x Grid](https://carbondesignsystem.com/elements/2x-grid/overview/) | 余白は一つの段階表から選ぶ。同じ役割の繰り返しと、話題が変わる箇所の間隔に差をつける。 |
| [Atlassian](https://atlassian.design/foundations/spacing/)・[Grid](https://atlassian.design/foundations/grid/) | 8を基準に余白を命名。幅が変わっても個々の値は固定し、選ぶ段階を変える。 |
| [Ant Design](https://ant.design/docs/spec/alignment/)・[Layout](https://ant.design/docs/spec/layout/) | 業績、年表、研究費は行の先頭と日付をそろえる。表の罫線、色、囲みを絞る。 |

研究者サイトでは [Sergey Levine](https://people.eecs.berkeley.edu/~svlevine/) の所属と研究方針から研究室や論文に進む構成、[Chelsea Finn](https://ai.stanford.edu/~cbfinn/) の研究の問いと講演、[Deepak Pathak](https://deepakpathak.com/) の業績への近道を参考にした。各サイトの閲覧数は非公開のため比較に用いていない。

## 共通仕様

- 全画面の変数は `assets/horii/site.css` に置く。余白は 0、4、8、12、16、24、32、40、48、64、80、96 のみ。8pxの半単位を含む一つの尺度をremで表す。枠線、アイコン寸法、文字間隔、操作対象の最小寸法は余白と分ける。カードごとの独自の余白やインラインのスタイルは置かない。
- 基準16pxで本文16、リード18、補助14、短い欧文の分類12、項目名20・24、節見出し28・36、ページ見出し36・48、氏名48・64を使う。本文の行高は和文1.85、英文1.65。見出しは1.15〜1.5。本文は最大44rem。日本語の禁則と英語の長い題名・DOIの折り返しを優先する。
- 見出しは明朝・セリフ、本文と操作はシステムのサンセリフ。生成りの背景とえんじ色のリンクを使い、太さの異なる罫線で節と項目を分ける。色のみで意味を伝えない。通常文字4.5対1以上、大文字・操作部の視認に必要な境界は3対1以上。OSのダークモードと強制配色に対応。
- 独立したナビゲーション、ボタン、入力欄は原則44 CSS px以上の操作高を確保。アイコン単独の操作は幅も44以上とし、読み上げ名を付ける。文中のリンクは下線で識別する。フォーカスは輪郭線で示す。自動送り、動画の自動再生、視差効果は使わない。

| ビューポート幅 | 基本列数 | 左右の余白 | 列間 | 節の上下 | 主な配置 |
|---|---:|---:|---:|---:|---|
| 40rem未満 | 4 | 16 | 16 | 40 | 顔写真と氏名を並べ、紹介文と所属研究室を縦に配置。 |
| 40rem以上、64rem未満 | 8 | 32 | 24 | 48 | 2段まで。ナビは開閉式。 |
| 64rem以上 | 12 | 48 | 32 | 64 | 本文の外枠は最大1200px。プロフィールは3列・6列・3列。研究紹介とお知らせは7列・5列。 |

## ページと操作

1. ヘッダーとフッターを全言語で共有。スキップリンク、ページ内の見出し、メニュー、検索、言語選択、共同研究への経路を一貫させる。未翻訳の詳細からは移動先を明記して翻訳先の一覧へ戻す。
2. ホーム、研究テーマ、進行中・終了済みの研究、業績、経歴、ニュース、タグ、エラー画面で同じ基準を使う。論文、プロジェクト、記事の詳細は一つの読書用レイアウトにまとめる。更新に伴う並び替えや件数表示はコンテンツから導出する。
3. 業績では種別と年、題名・著者・DOIを併用できる。該当件数を読み上げ、0件時に条件を戻せるようにする。元の節へのリンクを維持。印刷時は全件を読みやすく表示する。
4. 共同研究のページでは、具体的な研究計画がなくても連絡できることを伝える。研究テーマの例と関連する成果、連絡先を示す。メールアプリに渡す前に内容を確認できるようにし、フォームからの自動送信や個人情報の保存は行わない。
5. 写真と図は既存の資料から出典が分かるものを選択。図は内容を伝える代替テキストを記す。検索窓はEscで閉じ、呼び出し元に戻る。JavaScriptなしでも本文と連絡先、リンクを利用できるようにする。

確認時は320pxから広い画面、200%拡大相当、日本語・英語、明暗、TabとEsc、絞り込み解除、印刷、内部リンク、下書き除外、旧URLの維持を検査する。結果と未確認事項は同じブランチのレビュー記録に残す。

幅は画面内で実際に使える領域に対して CSS コンテナクエリで判定する。75rem以上ではナビゲーションの文字と間隔を一段広げる。20remを下回る拡大表示では操作と日付も折り返す。対応していないブラウザでは一段組みで本文を表示する。業績は書誌単位で走査できるよう最大64rem、通常の記事は44remに制限する。幅の狭い一覧では装飾用のサムネイルを省き、タイトル・種別・日付を残す。

## 構成と文章

顔写真には経歴ページと同じ写真を使う。所属は経歴ページと同じ日英のデータを参照する。スマホではプロフィールの直後に共同研究へのリンクを置き、研究室や業績データベースをその下に続ける。研究紹介の図は本文の横に小さく配置し、研究テーマのページには大きく載せる。

自己紹介は、人の発達とロボットの技能学習に分けて書く。研究紹介には、手法や実験で分かったことを具体的に記す。企業や研究機関からの問い合わせには、所属と氏名、関心のある内容を簡潔に書いてもらう。メールの送信は読者自身が行う。

## 使用した資料

- 共有時の画像に使う講演写真はサイト掲載済みの [NYU CREO Seminar](https://www.takatohorii.jp/blog/nyu-creo-seminar2026-talk/)。記事を更新する場合は日本語・英語の両方で同じスラグと撮影内容を保つ。
- [Yanagida, Miyazawa & Horii, Stay Seated](https://arxiv.org/abs/2608.28090) Fig. 6 から実機のフレームを使用。`assets/horii/seated.jpg`。
- [Nagai, Terasawa & Horii, Emotion as dynamics in embodied predictive processing](https://doi.org/10.1016/j.cobeha.2026.101703) Fig. 2b は既存のお知らせの画像を共用。
- [Obata et al., LiP-LLM](https://arxiv.org/abs/2410.21040) Fig. 2a からシミュレーション環境を使用。`assets/horii/lip-llm.png`。
- 上記3点の論文図は [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。抜粋・表示領域への調整を行い、図の下から著者、出典、ライセンスを確認できるようにした。図を差し替える際は権利とキャプションを併せて更新する。生成したロボット写真や架空の共同研究先は使っていない。

## 保守

- 入口は `layouts/baseof.html`。ナビ、フッター、記事、各種一覧は `layouts/_partials/horii/` に集約する。スタイルと動作は `assets/horii/` に置き、ビルド時に圧縮し内容の指紋をファイル名に付ける。旧テーマのブロック設定は描画に使わない。
- 見出し・研究例は日英の `content/{ja,en}/_index.md`、共同研究の案内と各研究テーマの例は `collaboration.md` に記す。業績は各言語の `publications/_index.md`、経歴は `data/authors/me.yaml` と英語差分、受賞・研究費は各言語の `experience.md` が原稿となる。
- 研究の詳細図は表題だけが見える状態から必要に応じて開く。ニュース記事では画像を表示する。既存の図の説明は `data/figure_alt.yaml` にまとめ、新規の図には記事の `image_alt` を使える。記事へ移動する一覧のサムネイルはリンク名を重複させない。
- 欧文誌、国内発表などで日英の収録範囲は異なる。翻訳のない日本語のお知らせは英語の一覧へ誘導し、未翻訳の本文を自動生成しない。日英で原稿を共有できる場合は同じスラグを用いる。研究一覧を変更するときは所属タグと見出しの対応を確認する。
