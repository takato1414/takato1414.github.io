---
title: "Humanoids 2026のワークショップで招待講演を行い、Best Poster Awardを受賞しました"
date: 2026-12-07
tags:
  - 講演
  - 国際会議
  - 受賞
---

2026年12月7日（月）、米国カリフォルニア州サンタクララで開催された **Humanoids 2026** のワークショップ「Designing the Human-Robot Boundary: From Human Guidance to Robot Autonomy in Real-World Deployment」で、招待講演を行い、パネルディスカッションに参加しました。共同研究者とともに発表したポスター2件のうち、衝突リスクの予測に基づいてロボットの動作を修正する研究が、同ワークショップの **Best Poster Award** を受賞しました。

<!--more-->

## 招待講演

**Sliding the Human–Robot Boundary: From Cybernetic Avatars to Physical AI**

ロボットの身体を、いつ、誰が動かすのか。一つの作業の中でも、人が直接操作したい場面と、ロボットに任せたい場面があります。講演では、ムーンショット型研究開発事業で取り組んできたサイバネティック・アバターの研究を出発点に、遠隔操作から協調制御、人の監督下での自律動作、完全自律までを取り上げました。状況に応じて人とロボットの役割の境界を動かすには、ロボットにどのような能力が必要でしょうか。

例えば、脳信号を使った移動ロボットの操作では、ロボットが操作者の目的地を推定し、その確信度に応じて操作を支援する度合いを変えます。さらに、ロボットが自ら動作の失敗を予測する仕組みや、作業が今どこまで進んでいるかを人に伝えるための研究を紹介しました。

## ポスター発表

### ロボット自身が衝突を予測して動作を修正する（Best Poster Award）

**Inference-Time Correction of Flow Matching Policies via Collision Risk Prediction**

Takato Horii, Sizhe Li, Tatsuya Aoki

ロボットが物にぶつかった失敗例を含む動作の記録から、衝突リスクを予測するモデルを学習しました。リスクが高いときだけ、Flow Matching方策が動作を生成する途中で、衝突を避ける方向に修正を加えます。もとの方策の再学習は必要ありません。作業を進める動きをできるだけ保つため、もとの方策が示す方向と直交する成分だけを修正に使いました。

### 人が手を添えて動作の直し方を教える

**Toward Few-Shot Adaptation of Foundation Robot Policies through Physical Human Correction**

Yusuke Yamada, Kazuki Miyazawa, Takato Horii

こちらは、人がロボットの身体を直接動かして、動作のどこをどう直すかを教える研究です。物を運ぶヒューマノイドの前に、学習時にはなかった障害物がある場面を扱いました。人が数回手を添えて教えた動作を、補助方策が学習します。教示した区間のうち、補助方策の予測の不確かさが小さいところだけ、もとの視覚・言語・行動モデル（VLA）から補助方策に切り替えます。

[当日のプログラム](https://human-robot-boundary.github.io/humanoids2026/)と、授賞式の写真を掲載した[MIRAIヒューマノイドの活動報告](https://mirai-humanoid.jp/news/2026-12-09-humanoids2026/)もご覧ください。
