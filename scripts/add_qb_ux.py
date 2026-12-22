#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Idempotent desktop keyboard shortcut enhancer for Warm Folio chapter HTMLs.
Markers: /* wf-qb-ux */ and data-wf-ux="kbd".
"""
from __future__ import annotations

import argparse
from pathlib import Path

UX_CSS = """
/* wf-qb-ux */
#qbList .qb-card {
  padding-left: 14px;
  padding-right: 12px;
  margin-left: -14px;
  margin-right: -12px;
  border-left: 2px solid transparent;
  transition: background 0.14s ease, border-color 0.14s ease;
}
#qbList .qb-card.wf-kbd-focus {
  border-left-color: var(--primary, #cc785c);
  background: rgba(204, 120, 92, 0.035);
}
.wf-kbd-hint {
  margin-top: 22px;
  text-align: center;
  font-size: 11.5px;
  color: var(--muted-soft, #8e8b82);
  letter-spacing: 0.02em;
}
.wf-kbd-pop {
  position: fixed;
  right: 20px;
  bottom: 20px;
  z-index: 95;
  display: none;
  width: min(300px, calc(100vw - 40px));
  background: rgba(250, 249, 245, 0.96);
  backdrop-filter: blur(6px);
  border: 1px solid var(--hairline, #e6dfd8);
  border-radius: 10px;
  padding: 14px 16px;
  box-shadow: 0 12px 32px rgba(20, 20, 19, 0.12);
  font-size: 12.5px;
  color: var(--body, #3d3d3a);
}
.wf-kbd-pop.open { display: block; }
.wf-kbd-pop-title {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
  color: var(--ink, #141413);
  margin-bottom: 8px;
}
.wf-kbd-pop-close {
  border: 1px solid var(--hairline, #e6dfd8);
  background: none;
  color: var(--muted, #6c6a64);
  font-size: 11px;
  border-radius: 4px;
  padding: 1px 6px;
  cursor: pointer;
}
.wf-kbd-row {
  display: flex;
  justify-content: space-between;
  padding: 3px 0;
  border-bottom: 1px solid var(--hairline-soft, #ebe6df);
}
.wf-kbd-row:last-child { border-bottom: none; }
.wf-kbd-pop kbd {
  font-family: var(--font-mono, Consolas, monospace);
  font-size: 11px;
  background: var(--surface-soft, #f5f0e8);
  border: 1px solid var(--hairline, #e6dfd8);
  border-radius: 3px;
  padding: 0 5px;
  color: var(--ink, #141413);
}
@media (max-width: 720px) {
  .wf-kbd-hint, .wf-kbd-pop { display: none !important; }
}
@media print {
  .wf-kbd-hint, .wf-kbd-pop { display: none !important; }
  #qbList .qb-card.wf-kbd-focus { background: none !important; border-left-color: transparent !important; }
}
"""

UX_HINT_HTML = (
    '<div class="wf-kbd-hint" data-wf-ux="kbd-hint">'
    '快捷键：A–D / 1–4 作答 · Space 解析 · Enter 提交/下一题 · J/K 或 ↑↓ 切题 · ? 帮助'
    '</div>'
)

UX_POP_HTML = """<div class="wf-kbd-pop" id="wfKbdPop" data-wf-ux="kbd-help">
  <div class="wf-kbd-pop-title"><span>题库快捷键</span><button type="button" class="wf-kbd-pop-close" id="wfKbdClose">ESC</button></div>
  <div class="wf-kbd-row"><span>选择选项（判断 1/A=对，2/B=错）</span><span><kbd>A</kbd>–<kbd>D</kbd> / <kbd>1</kbd>–<kbd>4</kbd></span></div>
  <div class="wf-kbd-row"><span>展开 / 收起当前题解析</span><span><kbd>Space</kbd></span></div>
  <div class="wf-kbd-row"><span>提交多选 / 跳至下一题</span><span><kbd>Enter</kbd></span></div>
  <div class="wf-kbd-row"><span>上一题 / 下一题</span><span><kbd>K</kbd>/<kbd>J</kbd> · <kbd>↑</kbd>/<kbd>↓</kbd></span></div>
  <div class="wf-kbd-row"><span>开关此帮助</span><span><kbd>?</kbd></span></div>
</div>"""

UX_SCRIPT_HTML = """<script data-wf-ux="kbd">
(function () {
  var listEl = document.getElementById("qbList");
  var popEl = document.getElementById("wfKbdPop");
  var closeBtn = document.getElementById("wfKbdClose");
  if (!listEl) return;

  var focusedId = null;

  function getCards() { return Array.prototype.slice.call(listEl.querySelectorAll(".qb-card")); }
  function applyFocus(scroll) {
    var cards = getCards();
    if (!cards.length) return null;
    var target = focusedId ? cards.find(function (c) { return c.id === focusedId; }) : null;
    if (!target) { target = cards[0]; focusedId = target.id; }
    cards.forEach(function (c) { c.classList.toggle("wf-kbd-focus", c === target); });
    if (scroll) target.scrollIntoView({ behavior: "smooth", block: "center" });
    return target;
  }
  function stepFocus(delta) {
    var cards = getCards();
    if (!cards.length) return;
    var idx = cards.findIndex(function (c) { return c.id === focusedId; });
    idx = idx === -1 ? 0 : Math.max(0, Math.min(cards.length - 1, idx + delta));
    focusedId = cards[idx].id;
    applyFocus(true);
  }

  listEl.addEventListener("pointerdown", function (e) {
    var card = e.target.closest(".qb-card");
    if (!card) return;
    focusedId = card.id;
    applyFocus(false);
  });
  if (typeof MutationObserver === "function") {
    new MutationObserver(function () {
      if (document.body.classList.contains("mode-qb")) applyFocus(false);
    }).observe(listEl, { childList: true });
  }
  if (closeBtn && popEl) closeBtn.addEventListener("click", function () { popEl.classList.remove("open"); });

  window.addEventListener("keydown", function (e) {
    if (!document.body.classList.contains("mode-qb")) return;
    var act = document.activeElement;
    var tag = act && act.tagName ? act.tagName.toUpperCase() : "";
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || (act && act.isContentEditable)) return;
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key === "Escape") { if (popEl && popEl.classList.contains("open")) { popEl.classList.remove("open"); e.preventDefault(); } return; }
    if (e.key === "?") { if (popEl) { e.preventDefault(); popEl.classList.toggle("open"); } return; }

    var card = applyFocus(false);
    if (!card) return;
    var k = e.key.toLowerCase();
    if (k === "j" || e.key === "ArrowDown") { e.preventDefault(); stepFocus(1); return; }
    if (k === "k" || e.key === "ArrowUp") { e.preventDefault(); stepFocus(-1); return; }
    if (e.key === " ") {
      e.preventDefault();
      var subj = card.querySelector("[data-toggle-subj]");
      if (subj) subj.click();
      else { var fb = card.querySelector(".qb-feedback"); if (fb) fb.classList.toggle("show"); }
      return;
    }
    if (e.key === "Enter") {
      e.preventDefault();
      var mBtn = card.querySelector("[data-submit-multi]");
      if (mBtn && card.querySelector(".qb-opt.selected")) mBtn.click();
      else stepFocus(1);
      return;
    }
    var numMap = { "1": "A", "2": "B", "3": "C", "4": "D" };
    var letter = numMap[k] || (["a", "b", "c", "d"].indexOf(k) !== -1 ? k.toUpperCase() : null);
    if (letter) {
      var opts = Array.prototype.slice.call(card.querySelectorAll(".qb-opt:not(:disabled)"));
      if (!opts.length) return;
      var target = opts.length === 2
        ? (letter === "A" ? opts.find(function (b) { return /对|正确/.test(b.textContent); }) || opts[0] : (letter === "B" ? opts.find(function (b) { return /错|错误/.test(b.textContent); }) || opts[1] : null))
        : opts.find(function (b) { return b.dataset.opt === letter; }) || null;
      if (target) { e.preventDefault(); target.click(); }
    }
  });
})();
</script>"""


def patch_file(text: str) -> tuple[str, list[str]]:
    changes: list[str] = []
    if "/* wf-qb-ux */" not in text:
        idx = text.find("</style>")
        if idx == -1:
            raise ValueError("Missing </style>")
        text = text[:idx] + UX_CSS + text[idx:]
        changes.append("css")
    if 'data-wf-ux="kbd-hint"' not in text:
        marker = '<div id="qbList"></div>'
        pos = text.find(marker)
        if pos == -1:
            return text, changes  # skip files without #qbList (e.g., mistakes.html has built-in shortcuts)
        text = text[: pos + len(marker)] + "\n    " + UX_HINT_HTML + text[pos + len(marker) :]
        changes.append("hint")
    if 'data-wf-ux="kbd"' not in text:
        idx = text.rfind("</body>")
        if idx == -1:
            raise ValueError("Missing </body>")
        text = text[:idx] + UX_POP_HTML + "\n" + UX_SCRIPT_HTML + "\n" + text[idx:]
        changes.append("kbd-js")
    return text, changes


def main() -> None:
    ap = argparse.ArgumentParser(description="Inject desktop QB keyboard shortcuts into Warm Folio chapters.")
    ap.add_argument("--root", type=Path, default=Path("chapters"))
    ap.add_argument("--glob", default="*.html")
    args = ap.parse_args()
    for p in sorted(args.root.glob(args.glob)):
        raw = p.read_bytes()
        eol = "\r\n" if b"\r\n" in raw else "\n"
        orig = raw.decode("utf-8").replace("\r\n", "\n")
        updated, changes = patch_file(orig)
        if changes:
            p.write_bytes(updated.replace("\n", eol).encode("utf-8"))
            print(f"[patched] {p.name}: {', '.join(changes)}")
        else:
            print(f"[noop]    {p.name}")


if __name__ == "__main__":
    main()
