#!/usr/bin/env python3
"""
Idempotent publication-style author meta & colophon injector for Warm Folio.
Uses markers /* wf-sig-author */ and data-wf-sig="author" so repeated runs are no-ops.

Usage:
  python scripts/add_signature.py --root . --author "Beria" --index index.html --glob "chapters/*.html"
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path


def build_base_css() -> str:
    return """/* wf-sig-author */
.cf-sig {
  font-family: Georgia, "Times New Roman", serif;
  font-style: italic;
  font-weight: 400;
  letter-spacing: 0.04em;
  color: var(--muted-soft, #8e8b82);
  pointer-events: none;
  user-select: none;
  white-space: nowrap;
}"""


def build_chapter_css() -> str:
    return (
        "\n"
        + build_base_css()
        + """
footer.cf-sig-footer {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: 20px;
  flex-wrap: wrap;
}
footer.cf-sig-footer .cf-footer-copy { flex: 1 1 380px; min-width: 0; }
.cf-sig-colophon { font-size: 13.5px; opacity: 0.85; margin-left: auto; line-height: 1.85; }
@media print {
  footer.cf-sig-footer { display: flex !important; justify-content: space-between; align-items: flex-end; gap: 20px; }
  .cf-sig-colophon { display: inline !important; opacity: 1 !important; color: #666666 !important; }
}
"""
    )


def insert_meta(text: str, author: str) -> tuple[str, bool]:
    if re.search(r'<meta[^>]*name=["\']author["\'][^>]*>', text, re.I):
        return text, False
    idx = text.find("</head>")
    if idx == -1:
        raise ValueError("Missing </head>")
    return text[:idx] + f'<meta name="author" content="{author}">\n' + text[idx:], True


def patch_chapter(text: str, author: str) -> tuple[str, list[str]]:
    changes: list[str] = []
    text, c = insert_meta(text, author)
    if c:
        changes.append("meta")
    if "/* wf-sig-author */" not in text and "/* cf-sig-beria */" not in text:
        idx = text.find("</style>")
        if idx == -1:
            raise ValueError("Missing </style>")
        text = text[:idx] + build_chapter_css() + text[idx:]
        changes.append("css")
    if 'data-wf-sig="author"' not in text and 'data-cf-sig="beria"' not in text:
        script_pos = text.find("<script")
        area = text[:script_pos] if script_pos != -1 else text
        matches = list(re.finditer(r"<footer>(.*?)</footer>", area, re.S))
        if not matches:
            raise ValueError("Missing <footer>")
        m = matches[-1]
        rep = (
            '<footer class="cf-sig-footer">\n'
            f'    <div class="cf-footer-copy">{m.group(1).strip()}</div>\n'
            f'    <span class="cf-sig cf-sig-colophon" data-wf-sig="author">— {author}</span>\n'
            "  </footer>"
        )
        text = text[: m.start()] + rep + text[m.end() :]
        changes.append("footer-sig")
    return text, changes


def main() -> None:
    ap = argparse.ArgumentParser(description="Add idempotent author meta and colophon signature to HTML files.")
    ap.add_argument("--root", type=Path, default=Path("."), help="Project root directory")
    ap.add_argument("--author", default="Beria", help="Author name")
    ap.add_argument("--glob", default="chapters/*.html", help="Chapter HTML glob relative to --root")
    args = ap.parse_args()

    files = sorted(args.root.glob(args.glob))
    if not files:
        print(f"No files matched {args.glob} under {args.root}")
        return
    for p in files:
        raw = p.read_bytes()
        eol = "\r\n" if b"\r\n" in raw else "\n"
        orig = raw.decode("utf-8").replace("\r\n", "\n")
        updated, changes = patch_chapter(orig, args.author)
        if changes:
            p.write_bytes(updated.replace("\n", eol).encode("utf-8"))
            print(f"[patched] {p}: {', '.join(changes)}")
        else:
            print(f"[noop]    {p}: already signed")


if __name__ == "__main__":
    main()
