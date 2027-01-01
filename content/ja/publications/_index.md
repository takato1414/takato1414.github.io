---
title: '業績詳細'
date: 2026-05-05
type: landing

design:
  spacing: '3rem'

sections:
  - block: markdown
    id: pub-style
    content:
      title: ''
      text: |
        <style>
        /* 業績詳細ページのみ：本文を全幅に拡張し、密度を上げる */
        body main,
        body main > *,
        body main section,
        body main article,
        body main article.prose,
        body main .prose,
        body main [class*="prose"],
        body main [class*="max-w-"],
        body main .container,
        body main .mx-auto,
        body main [class*="max-w-prose"],
        body main [class*="max-w-3xl"],
        body main [class*="max-w-4xl"],
        body main [class*="max-w-5xl"],
        body main [class*="max-w-6xl"],
        body main [class*="max-w-7xl"],
        body main [class*="max-w-screen"] {
          max-width: 100% !important;
          width: auto !important;
        }
        /* セクション内側にだけ程よい余白を残す */
        body main .prose {
          padding-left: clamp(1rem, 4vw, 4rem);
          padding-right: clamp(1rem, 4vw, 4rem);
        }
        body main .prose ol,
        body main .prose ul {
          max-width: 100% !important;
          padding-left: 2.5rem;
          margin: 0;
        }
        body main .prose ol li,
        body main .prose ul li {
          margin-top: 0.2rem;
          margin-bottom: 0.2rem;
          padding-left: 0.25rem;
          font-size: 0.9rem;
          line-height: 1.55;
        }
        body main .prose ol li::marker {
          font-weight: 600;
          opacity: 0.7;
        }
        body main .prose h2 {
          margin-top: 0.5em;
          margin-bottom: 0.6em;
          padding-bottom: 0.3em;
          border-bottom: 1px solid currentColor;
        }
        body main .prose h3 {
          font-size: 1rem;
          margin-top: 1em;
          margin-bottom: 0.4em;
          opacity: 0.75;
          font-weight: 600;
        }
        </style>

  - block: markdown
    id: journal-papers
    content:
      title: 原著論文
      text: ""

  - block: markdown
    id: review-articles
    content:
      title: 解説・総説・Editorial
      text: ""

  - block: markdown
    id: books
    content:
      title: 書籍
      text: ""

  - block: markdown
    id: invited-talks
    content:
      title: 招待講演
      text: ""

  - block: markdown
    id: international-proceedings
    content:
      title: 国際会議
      text: ""

  - block: markdown
    id: preprints
    content:
      title: プレプリント
      text: ""

  - block: markdown
    id: domestic-proceedings
    content:
      title: 国内会議
      text: ""
---
