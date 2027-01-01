---
title: 'Publications'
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
        /* Publications page only: expand body to full width and increase density */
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
      title: Journal Papers
      text: ""

  - block: markdown
    id: review-articles
    content:
      title: Editorials
      text: ""

  - block: markdown
    id: books
    content:
      title: Books
      text: ""

  - block: markdown
    id: invited-talks
    content:
      title: Invited Talks
      text: ""

  - block: markdown
    id: international-proceedings
    content:
      title: International Conferences
      text: ""

  - block: markdown
    id: preprints
    content:
      title: Preprints
      text: ""
---
