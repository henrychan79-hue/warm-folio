#!/usr/bin/env python3
"""
Idempotent topbar back-to-index link injector for Warm Folio chapter HTML files.
Uses markers /* wf-back-index */ (CSS) and data-wf-back="index" (HTML).

Usage:
  python scripts/add_back_link.py --root chapters --glob "*.html" --href ../index.html --label "← 目录"
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

BACK_LINK_CSS = """
/* wf-back-index */
.topbar-inner { gap: 12px; }
.topbar-inner .brand { margin-right: auto; flex-shrink: 0; white-space: nowrap; }
.back-index-link {
  display: inline-flex;
  align-items: center;
  font-size: 13px;
  font-weight: 500;
  color: var(--muted);
  text-decoration: none;
  white-space: nowrap;
  flex-shrink: 0;
  padding: 4px 12px 4px 0;
  border-right: 1px solid var(--hairline);
  transition: color 0.16s ease;
}
.back-index-link:hover { color: var(--primary); }
.topbar .nav-links { gap: 1px; }
.topbar .nav-links a { padding: 5px 6px; }
@media (max-width: 720px) {
  .topbar-inner { gap: 8px; padding: 10px 12px; }
  .topbar-inner .brand { font-size: 12.5px; }
  .back-index-link { font-size: 12px; padding: 3px 8px 3px 0; }
}
@media print {
  .back-index-link { display: none !important; }
}
"""


def patch_chapter(text: str, href: str, label: str) -> tuple[str, list[str]]:
    changes: list[str] = []
    if "/* wf-back-index */" not in text and "/* cf-back-index */" not in text:
        idx = text.find("</style>")
        if idx == -1:
            raise ValueError("Missing </style>")
        text = text[:idx] + BACK_LINK_CSS + text[idx:]
        changes.append("css")
    if 'data-wf-back="index"' not in text and 'data-cf-back="index"' not in text:
        m = re.search(r'(<div class="topbar-inner">\s*\n)(\s*)', text)
        if not m:
            raise ValueError('Missing <div class="topbar-inner">')
        indent = m.group(2)
        link = f'<a class="back-index-link" data-wf-back="index" href="{href}" title="返回总目录">{label}</a>'
        text = text[: m.end()] + f"{link}\n{indent}" + text[m.end() :]
        changes.append("back-link")
    return text, changes


def main() -> None:
    ap = argparse.ArgumentParser(description="Inject an idempotent back-to-index link into chapter topbars.")
    ap.add_argument("--root", type=Path, default=Path("chapters"), help="Directory containing chapter HTML files")
    ap.add_argument("--glob", default="*.html", help="Filename glob pattern")
    ap.add_argument("--href", default="../index.html", help="Relative link to index.html")
    ap.add_argument("--label", default="← 目录", help="Visible link label")
    args = ap.parse_args()

    files = sorted(args.root.glob(args.glob))
    if not files:
        print(f"No files matched {args.glob} under {args.root}")
        return
    for p in files:
        raw = p.read_bytes()
        eol = "\r\n" if b"\r\n" in raw else "\n"
        orig = raw.decode("utf-8").replace("\r\n", "\n")
        updated, changes = patch_chapter(orig, args.href, args.label)
        if changes:
            p.write_bytes(updated.replace("\n", eol).encode("utf-8"))
            print(f"[patched] {p}: {', '.join(changes)}")
        else:
            print(f"[noop]    {p}: already has back link")


if __name__ == "__main__":
    main()
