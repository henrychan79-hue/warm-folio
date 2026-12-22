# Warm Folio

A zero-dependency, offline-first static study-note & question-bank template with a warm-stone 3D gallery index, editorial flat-list view, interactive formula modals, and `localStorage`-backed practice tracking.

一套零外部依赖、可离线双击使用的暖石纸感复习站与刷题模板：包含纯 CSS 3D 无限弹簧书列画廊、平铺目录列表视图、双 Tab 离线章节页、`localStorage` 刷题与错题本引擎，以及配套 Python 解析/注入脚本。

> All sample chapters, formulas, and questions in this repository are original demo content.
> 本仓库内所有章节、公式与题目均为自编通用示例，不含任何真实课程资料。

---

## Features / 特性

- **Dual-view index (`index.html`) / 双视图入口**：
  - **Gallery view (画廊)** — pure CSS 3D infinite drum with critically damped spring physics, soft studio radial lighting, subtle inline SVG paper grain, and per-angle directional shading.
  - **List view (列表)** — clean 2-column catalog with instant keyword search, revision/supplement reference tabs, and A4-friendly `@media print` styling.
  - Supports wheel, pointer drag, `↑/↓/Enter` navigation, `/` search, optional exam-date countdown, and `prefers-reduced-motion`.
- **Offline dual-tab chapters (`chapters/ch01.html` – `ch05.html`) / 离线双 Tab 章节页**：
  - Switch cleanly between **Notes (精讲笔记)** and **Question Bank (全量题库)**.
  - `ch01.html` showcases a tree mindmap, formula modal popups, mask-recall toggle (`遮盖公式自测`), and a fixed-axis interactive SVG growth sandbox.
  - Supports single-choice, multi-choice (dynamic option count), true/false, short-answer, and calculation questions with review flagging and quiz/memorize modes.
- **Zero external dependencies & PWA / 零外部依赖与离线 PWA**：no CDN, no web fonts, no bundler — works offline via `file://` or installable as a standalone PWA on GitHub Pages (`/warm-folio/` subpath ready).
- **Mistake archive (`mistakes.html`) / 跨章错题本**：aggregates wrong & flagged questions across chapters with 2-consecutive-correct auto-mastery (`warmfolio_mistake_meta_v1`), filtering, search, keyboard shortcuts, and JSON progress export/import.
- **Mock exam & drill (`exam.html`) / 模拟考与变式练习**：timed exam mode with draft recovery (`warmfolio_exam_draft_v1`), print blank/full sheet, history (`warmfolio_exam_history_v1`), and 5 generic randomized math generators (`warmfolio_drill_stats_v1`).

## Directory Structure / 目录结构

```text
warm-folio/
├── index.html                    # Dual-view 3D gallery & list home
├── mistakes.html                 # Cross-chapter mistake archive (built by script)
├── exam.html                     # Timed mock exam & 5 generic math drills
├── manifest.json                 # PWA manifest (relative ./ scope)
├── sw.js                         # Service Worker (warmfolio-v1, ignoreSearch)
├── icons/
│   ├── icon-192.png
│   ├── icon-512.png
│   └── apple-touch-icon-180.png
├── chapters/
│   ├── ch01.html                 # Full showcase demo chapter
│   └── ch02.html .. ch05.html    # Lightweight interactive demo chapters
├── assets/
│   └── claude-note-theme.css     # Reusable warm-paper editorial stylesheet
├── scripts/
│   ├── parse_qb.py               # Parse Markdown question banks -> JSON
│   ├── inject_qb.py              # Inject dual-tab offline QB engine into HTML
│   ├── build_mistakes.py         # Build offline mistakes.html
│   ├── build_exam.py             # Build offline exam.html
│   ├── add_qb_ux.py              # Idempotent keyboard shortcut enhancer
│   ├── add_signature.py          # Idempotent author meta & colophon injector
│   └── add_back_link.py          # Idempotent topbar back-to-index link injector
├── sample_data/
│   ├── sample_qb.md              # Sample Markdown question bank (5 demo Qs)
│   └── sample_ch1.json           # Parsed JSON produced by parse_qb.py
├── README.md
├── LICENSE
└── .gitignore
```

## Quick Start / 快速替换成自己的笔记

1. **Parse your Markdown question bank / 解析题库 Markdown**：
   ```bash
   python scripts/parse_qb.py \
     --input sample_data/sample_qb.md \
     --output sample_data/sample_ch1.json \
     --chapter 1
   ```
   Or batch-parse a folder:
   ```bash
   python scripts/parse_qb.py --input-dir my_qb_md/ --out-dir parsed_qb/
   ```
2. **Inject the offline question-bank tab / 注入双 Tab 刷题引擎**：
   ```bash
   python scripts/inject_qb.py \
     --chapter 1 \
     --json sample_data/sample_ch1.json \
     --html chapters/ch01.html \
     --storage-prefix warmfolio_qb_ch
   ```
3. **Add back-link & colophon (optional, idempotent) / 批量加返回链接与落款**：
   ```bash
   python scripts/add_back_link.py --root chapters --href ../index.html --glob "*.html"
   python scripts/add_signature.py --root . --author "Your Name"
   ```
4. **Update `index.html`**: edit the `DATA` object (`chapters`, `revisions`, `supplements`) to match your own chapters, storage keys, and links.

## Preview on GitHub Pages / 预览与 PWA 安装

1. Push this folder to a GitHub repository.
2. Go to **Settings → Pages → Build and deployment**.
3. Choose **Deploy from a branch**, select `main` and `/ (root)`, then save.
4. Open the generated URL (`https://<user>.github.io/warm-folio/`). On Chrome/Edge desktop click the **Install** icon in the address bar; on iOS Safari tap **Share → Add to Home Screen** (`apple-touch-icon-180.png`). Service Worker (`sw.js`, cache `warmfolio-v1`) runs only under `https:` / `localhost` / `127.0.0.1` so `file://` stays error-free.

## License

[MIT](./LICENSE) — Copyright (c) 2026 Beria
