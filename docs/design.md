# E案　タブとサイドバーのある研究者サイト

## 何を先に見せるか

初めて訪れた人が、氏名、所属、専門、実際の研究を順に確認できるようにする。実験の説明には、何を使って何を確かめたかを書く。研究者名と発表先を併記し、論文へ直接リンクする。共同研究のページは堀井のメールアドレスと関連する研究から始める。依頼の条件や手続きは追加しない。

デザイン上の判断は [Apple Human Interface Guidelines](https://developer.apple.com/design/human-interface-guidelines/) に基づく。下のサイズや切り替え幅はこのサイトでの実装値。Appleのアプリ用の寸法をWebの必須条件として扱わない。

| Appleの項目 | 適用内容 |
|---|---|
| [Design principles](https://developer.apple.com/design/human-interface-guidelines/design-principles) | 研究者の情報と各研究の要点を先に置く。機能に関係のないマーク、英語の飾り見出し、全ページ共通の勧誘文は省く。 |
| [Writing](https://developer.apple.com/design/human-interface-guidelines/writing) | 研究固有の情報を書く。操作名には移動先か動作を示す。日本語と英語で説明の長さをそろえる必要はない。 |
| [Layout](https://developer.apple.com/design/human-interface-guidelines/layout) | 余白で内容のまとまりを区別する。説明、著者名、発表先、リンクの順を保つ。幅が足りなければ段組みを解除する。 |
| [Typography](https://developer.apple.com/design/human-interface-guidelines/typography) | OS標準の書体と相対サイズを使う。本文は標準17px、補助は15px、長文は最大44rem。行高は日本語1.76、英語1.55。見出しの太さと上下の間隔で階層を示す。 |
| [Color](https://developer.apple.com/design/human-interface-guidelines/color)・[Accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility) | 青を操作に使い、リンクや現在位置を形・下線・太さでも表す。通常の文字は4.5対1、大きい文字は3対1以上を目安にする。明暗、強制配色、文字拡大、キーボード、動きの抑制に対応する。独立した操作は高さ44 CSS px、アイコン単独なら幅も44 CSS pxを基本とする。 |
| [Tab bars](https://developer.apple.com/design/human-interface-guidelines/tab-bars)・[Sidebars](https://developer.apple.com/design/human-interface-guidelines/sidebars) | 狭い画面ではホーム、研究、業績、連絡先を下部に置く。検索は独立したボタン。広い画面ではすべての移動先を左にまとめる。 |
| [Materials](https://developer.apple.com/design/human-interface-guidelines/materials) | 半透明の効果はナビゲーションに限定する。本文は不透明な面に表示。透明度を下げる設定では不透明にする。 |
| [Segmented controls](https://developer.apple.com/design/human-interface-guidelines/segmented-controls) | 同じ研究紹介の中で3件を手動で切り替える。ラベルは短い名詞とし、選択状態を支援技術に伝える。 |

## 配置と操作

- 幅20rem以上64rem未満は下部ナビゲーションを使う。端末のセーフエリアを確保し、キーボードフォーカスが下部の操作に隠れないようにする。20rem未満ではメニューにまとめる。64rem以上はサイドバーを表示し、75rem以上では研究紹介とお知らせを並べる。
- 外側の余白は幅24rem未満で12、40rem未満で16、75rem未満で32、それ以上で40。本文の外枠は最大66rem。研究の見出しは22または26、写真下の説明は16、著者名は14、下部の短いラベルは11または12。文字を拡大したときは文章や操作名を折り返す。
- タブ切り替えは左右キー、Home、Endに対応し、選択中の研究をURLの末尾に反映する。JavaScriptを無効にした場合と印刷時は3件を順に表示する。研究テーマ一覧には常に全件を表示する。

## 共通仕様と保守

- 余白は4pxを基準にした一つの尺度。0、4、8、12、16、20、24、32、40、48、64、80、96をremに変換し、CSS変数で使用する。画面の安全領域、文字サイズ、アイコン寸法、輪郭線、角丸は別に定める。
- 日英の全ページに `layouts/baseof.html` と `assets/horii/site.css` を適用する。部品は `layouts/_partials/horii/`、検索・メニュー・コピーの動作は `assets/horii/site.js` で共有する。翻訳がないお知らせは他言語の一覧に戻す。
- ホームの研究は `content/{ja,en}/_index.md` の `cases` に書く。写真・図・著者・発表先・論文URL・図の出典を一緒に点検する。共同研究の項目は各言語の `collaboration.md` に、連絡先は `data/authors/me.yaml` に置く。
- 業績は題名・著者・DOIと年、種別を併用して検索する。解除時に入力欄へ戻す。日英とも記事、経歴、研究テーマ、研究費、プロジェクト、タグ、エラー画面に同じ文字と操作の規則を適用する。公開前の検証手順と結果は[レビュー記録](review.md)に残す。

## 使用した資料

- SNSでの共有画像はサイト掲載済みの [NYU CREO Seminar](https://www.takatohorii.jp/blog/nyu-creo-seminar2026-talk/)。記事を更新する場合は日本語・英語の両方で同じスラグと撮影内容を保つ。
- [Yanagida, Miyazawa & Horii, Stay Seated](https://arxiv.org/abs/2608.28090) Fig. 6 から実機のフレームを使用。`assets/horii/seated.jpg`。
- [Nagai, Terasawa & Horii, Emotion as dynamics in embodied predictive processing](https://doi.org/10.1016/j.cobeha.2026.101703) Fig. 2b は既存のお知らせの画像を共用。
- [Obata et al., LiP-LLM](https://arxiv.org/abs/2410.21040) Fig. 2a からシミュレーション環境を使用。`assets/horii/lip-llm.png`。
- 上記3点の論文図は [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。抜粋・表示領域への調整を行い、図の下から著者、出典、ライセンスを確認できるようにした。図を差し替える際は権利とキャプションを併せて更新する。生成したロボット写真や架空の共同研究先は使っていない。
