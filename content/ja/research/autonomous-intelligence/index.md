---
title: ロボット学習を基盤とした自律知能
summary: 人の実演や言葉による指示をもとに、ロボットが動作を学習し、作業の手順を計画する方法を研究しています。
tags:
  - research-theme
type: landing

design:
  spacing: '3rem'

sections:
  - block: markdown
    id: theme-intro
    content:
      title: ''
      text: |
        例えば、ロボットに「机を片付けて」と指示するとき、机の上の物をどの順に、どこへ移すかまでは指定しません。ロボットは目の前の物を認識し、指示の内容に応じて作業の手順を決める必要があります。

        私たちは、大規模言語モデルや視覚言語モデルを使って作業の手順を計画する方法と、模倣学習や強化学習によって個々の動作を獲得する方法を研究しています。人や複数のロボットで作業を分担する際には、それぞれが実行できる動作や作業の順序も考慮します。
  - block: collection
    content:
      title: 知識や概念の学習
      filters:
        folders:
          - research
        tag: concept-learning
    design:
      view: article-grid
      columns: 3
      show_date: false
      show_read_time: false
      show_read_more: false
  - block: collection
    content:
      title: 運動技能の学習
      filters:
        folders:
          - research
        tag: motor-skill-learning
    design:
      view: article-grid
      columns: 3
      show_date: false
      show_read_time: false
      show_read_more: false
  - block: collection
    content:
      title: 行動計画・複数ロボット協調
      filters:
        folders:
          - research
        tag: action-planning
    design:
      view: article-grid
      columns: 3
      show_date: false
      show_read_time: false
      show_read_more: false
  - block: collection
    content:
      title: ヒューマンロボットインタラクション
      filters:
        folders:
          - research
        tag: hri
    design:
      view: article-grid
      columns: 3
      show_date: false
      show_read_time: false
      show_read_more: false
---
