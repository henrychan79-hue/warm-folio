#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Idempotent builder for warm-folio/mistakes.html — Cross-Chapter Mistake Archive.
Reads demo questions directly from chapters/ch01.html .. ch05.html (17 demo Qs, zero fetch()).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # warm-folio/
CH_DIR = ROOT / "chapters"
OUT_HTML = ROOT / "mistakes.html"

CHAPTER_META = [
    (1, "01", "核心概念与框架", "Foundations", "./chapters/ch01.html"),
    (2, "02", "模型与结构关系", "Core Models", "./chapters/ch02.html"),
    (3, "03", "定量分析工具", "Quantitative Tools", "./chapters/ch03.html"),
    (4, "04", "综合案例拆解", "Case Analysis", "./chapters/ch04.html"),
    (5, "05", "总复习与整合", "Synthesis & Review", "./chapters/ch05.html"),
]


def safe_json_for_script(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def load_demo_bank():
    chapters = []
    questions = []
    for ch, num, title, en, href in CHAPTER_META:
        t = (CH_DIR / f"ch0{ch}.html").read_text(encoding="utf-8")
        m = re.search(r"const QB_DATA = (\[.*?\]);\s*\r?\n", t, re.S)
        if not m:
            raise RuntimeError(f"Missing QB_DATA in chapters/ch0{ch}.html")
        items = json.loads(m.group(1).replace("<\\/script>", "</script>"))
        rq = sum(1 for q in items if q.get("is_revised"))
        rt = sum((str(q.get("stem", "")) + str(q.get("answer", "")) + str(q.get("analysis", ""))).count("【修订】") for q in items)
        chapters.append({"ch": ch, "num": num, "title": title, "en": en, "href": href, "key": f"warmfolio_qb_ch{ch}", "total": len(items), "revQ": rq, "revTags": rt})
        for q in items:
            questions.append({
                "ch": ch, "id": q["id"], "type": q["type"], "stem": q["stem"],
                "options": q.get("options", {}), "answer": q.get("answer", ""),
                "analysis": q.get("analysis", ""), "is_revised": bool(q.get("is_revised")),
            })
    return chapters, questions


def build_html(chapters, questions) -> str:
    total_q = len(questions)
    rev_q = sum(1 for q in questions if q["is_revised"])
    payload = safe_json_for_script({"chapters": chapters, "questions": questions})
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="author" content="Beria">
<meta name="theme-color" content="#F5F0E8">
<link rel="manifest" href="./manifest.json">
<link rel="apple-touch-icon" href="./icons/apple-touch-icon-180.png">
<title>Warm Folio · 跨章错题本</title>
<style>
:root {{
  --canvas: #faf9f5; --surface-soft: #f5f0e8; --hairline: #e6dfd8; --hairline-soft: #ebe6df;
  --ink: #141413; --body-strong: #252523; --body: #3d3d3a; --muted: #6c6a64; --muted-soft: #8e8b82;
  --primary: #cc785c; --primary-active: #a9583e; --primary-tint: rgba(204, 120, 92, 0.08);
  --success: #467353; --error: #9c4242;
  --font-sans: "Microsoft YaHei", "PingFang SC", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  --font-serif: Georgia, "Times New Roman", serif;
  --font-mono: "JetBrains Mono", "Cascadia Code", Consolas, ui-monospace, monospace;
}}
*, *::before, *::after {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--canvas); color: var(--body); font-family: var(--font-sans); font-size: 15px; line-height: 1.78; -webkit-font-smoothing: antialiased; }}
.serif-num {{ font-family: var(--font-serif); font-variant-numeric: lining-nums tabular-nums; }}
.topbar {{ position: sticky; top: 0; z-index: 50; background: rgba(250, 249, 245, 0.94); backdrop-filter: blur(8px); border-bottom: 1px solid var(--hairline); }}
.topbar-inner {{ max-width: 1020px; margin: 0 auto; padding: 12px 24px; display: flex; align-items: center; gap: 12px; overflow-x: auto; }}
.back-index-link {{ font-size: 13px; font-weight: 500; color: var(--muted); text-decoration: none; white-space: nowrap; flex-shrink: 0; padding: 4px 12px 4px 0; border-right: 1px solid var(--hairline); }}
.back-index-link:hover {{ color: var(--primary); }}
.brand {{ font-size: 14.5px; font-weight: 600; color: var(--ink); white-space: nowrap; margin-right: auto; flex-shrink: 0; }}
.brand span {{ font-weight: 400; color: var(--muted); font-size: 13px; }}
.top-actions {{ display: inline-flex; gap: 8px; flex-shrink: 0; }}
.btn-quiet {{ border: 1px solid var(--hairline); background: var(--canvas); color: var(--body-strong); font-family: var(--font-sans); font-size: 12.5px; font-weight: 500; padding: 5px 11px; border-radius: 6px; cursor: pointer; white-space: nowrap; }}
.btn-quiet:hover {{ border-color: var(--primary); color: var(--primary-active); }}
.btn-quiet.danger:hover {{ border-color: var(--error); color: var(--error); }}
.container {{ max-width: 860px; margin: 0 auto; padding: 36px 24px 80px; }}
.hero {{ padding-bottom: 20px; border-bottom: 1px solid var(--hairline); margin-bottom: 20px; }}
.hero h1 {{ margin: 0 0 4px; font-size: 28px; font-weight: 600; color: var(--ink); }}
.hero-en {{ font-family: var(--font-serif); font-style: italic; font-size: 14.5px; color: var(--muted-soft); margin-bottom: 8px; }}
.hero-sub {{ margin: 0; font-size: 13.5px; color: var(--muted); }}
.stats-strip {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 16px; }}
.stat-box {{ background: var(--surface-soft); border: 1px solid var(--hairline); border-radius: 8px; padding: 12px 14px; }}
.stat-label {{ font-size: 12px; color: var(--muted); }}
.stat-val {{ font-family: var(--font-serif); font-variant-numeric: lining-nums tabular-nums; font-size: 24px; color: var(--ink); }}
.stat-box.accent .stat-val {{ color: var(--primary-active); }}
.stat-box.ok .stat-val {{ color: var(--success); }}
.ch-dist {{ display: flex; flex-wrap: wrap; gap: 8px; font-size: 12px; color: var(--muted); margin-bottom: 16px; }}
.ch-dist-item {{ border-bottom: 1px solid var(--hairline); padding: 2px 6px; }}
.ch-dist-item.has-err {{ color: var(--primary-active); border-bottom-color: rgba(204, 120, 92, 0.45); }}
.controls {{ background: var(--surface-soft); border: 1px solid var(--hairline); border-radius: 10px; padding: 14px 16px; margin-bottom: 22px; }}
.ctrl-row {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; }}
.ctrl-row + .ctrl-row {{ margin-top: 10px; padding-top: 10px; border-top: 1px solid var(--hairline); }}
.chip-group {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }}
.chip {{ border: 1px solid var(--hairline); background: var(--canvas); color: var(--body); font-family: var(--font-sans); font-size: 12.2px; padding: 4px 10px; border-radius: 6px; cursor: pointer; white-space: nowrap; }}
.chip.active {{ background: var(--ink); border-color: var(--ink); color: var(--canvas); }}
.chip.chip-rev.active {{ background: var(--success); border-color: var(--success); color: #fff; }}
.chip.chip-mastered.active {{ background: var(--primary); border-color: var(--primary); color: #fff; }}
.search-input {{ flex: 1 1 220px; border: 1px solid var(--hairline); background: var(--canvas); color: var(--ink); font-family: var(--font-sans); font-size: 13px; padding: 6px 11px; border-radius: 6px; }}
.m-card {{ border-bottom: 1px solid var(--hairline); padding: 20px 14px 22px 16px; margin: 0 -14px; border-left: 2px solid transparent; }}
.m-card.is-focused {{ border-left-color: var(--primary); background: rgba(204, 120, 92, 0.04); }}
.m-card.is-mastered {{ opacity: 0.78; }}
.m-head {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 10px; }}
.m-meta {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }}
.m-qid {{ font-family: var(--font-mono); font-size: 12.8px; font-weight: 600; color: var(--ink); }}
.badge {{ display: inline-block; font-size: 11px; padding: 1px 6px; border-radius: 4px; border: 1px solid var(--hairline); background: var(--surface-soft); color: var(--muted); white-space: nowrap; }}
.badge-rev {{ background: transparent; color: var(--success); border-color: rgba(70, 115, 83, 0.35); }}
.badge-err {{ background: transparent; color: var(--error); border-color: rgba(156, 66, 66, 0.35); }}
.badge-flag {{ background: transparent; color: var(--primary-active); border-color: rgba(169, 88, 62, 0.35); }}
.badge-ok {{ background: #f2f7f3; color: var(--success); border-color: rgba(70, 115, 83, 0.35); }}
.m-ch-link {{ font-size: 12px; color: var(--muted); text-decoration: none; }}
.m-ch-link:hover {{ color: var(--primary-active); }}
.streak-pill {{ font-size: 11.5px; color: var(--muted); }}
.streak-pill strong {{ color: var(--primary-active); }}
.m-stem {{ font-size: 15px; color: var(--body-strong); margin-bottom: 12px; }}
.m-opts {{ display: flex; flex-direction: column; gap: 7px; margin-bottom: 12px; }}
.m-opt {{ display: flex; align-items: flex-start; gap: 10px; width: 100%; text-align: left; border: 1px solid var(--hairline); background: #fff; color: var(--body); font-family: var(--font-sans); font-size: 14px; padding: 9px 13px; border-radius: 7px; cursor: pointer; }}
.m-opt:hover:not(:disabled) {{ border-color: var(--primary); background: var(--primary-tint); }}
.m-opt-key {{ font-family: var(--font-mono); font-size: 12.5px; font-weight: 600; color: var(--muted); min-width: 18px; }}
.m-opt.selected {{ border-color: var(--primary); background: var(--primary-tint); }}
.m-opt.correct {{ border-color: var(--success); background: #f2f7f3; color: #1f3d28; }}
.m-opt.wrong {{ border-color: var(--error); background: #fbf3f3; color: #5e2222; }}
.m-actions {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 8px; }}
.btn-primary {{ border: 1px solid var(--primary); background: var(--primary); color: #fff; font-family: var(--font-sans); font-size: 12.8px; padding: 5px 13px; border-radius: 6px; cursor: pointer; }}
.btn-sub {{ border: 1px solid var(--hairline); background: var(--canvas); color: var(--body-strong); font-family: var(--font-sans); font-size: 12.5px; padding: 4px 11px; border-radius: 6px; cursor: pointer; }}
.btn-sub.active-ok {{ background: #f2f7f3; border-color: var(--success); color: var(--success); }}
.btn-sub.active-bad {{ background: rgba(156, 66, 66, 0.08); border-color: var(--error); color: var(--error); }}
.m-feedback {{ display: none; margin-top: 10px; border: 1px solid var(--hairline); border-left: 3px solid var(--muted); background: var(--surface-soft); border-radius: 0 7px 7px 0; padding: 12px 15px; font-size: 13.8px; }}
.m-feedback.show {{ display: block; }}
.m-feedback.ok {{ border-left-color: var(--success); }}
.m-feedback.bad {{ border-left-color: var(--error); }}
.empty-state {{ text-align: center; padding: 54px 20px; background: var(--surface-soft); border: 1px dashed var(--hairline); border-radius: 10px; color: var(--muted); }}
.empty-state a {{ display: inline-block; margin-top: 12px; color: var(--primary-active); text-decoration: none; border-bottom: 1px solid var(--primary); }}
.kbd-hint-bar {{ margin-top: 26px; text-align: center; font-size: 11.5px; color: var(--muted-soft); }}
.kbd-help-pop {{ position: fixed; right: 20px; bottom: 20px; z-index: 90; display: none; width: min(300px, calc(100vw - 40px)); background: rgba(250,249,245,0.96); border: 1px solid var(--hairline); border-radius: 10px; padding: 14px 16px; box-shadow: 0 12px 32px rgba(20,20,19,0.12); font-size: 12.5px; }}
.kbd-help-pop.open {{ display: block; }}
.kbd-row {{ display: flex; justify-content: space-between; padding: 3px 0; border-bottom: 1px solid var(--hairline-soft); }}
.kbd-row:last-child {{ border-bottom: none; }}
kbd {{ font-family: var(--font-mono); font-size: 11px; background: var(--surface-soft); border: 1px solid var(--hairline); border-radius: 3px; padding: 0 5px; }}
.modal-overlay {{ position: fixed; inset: 0; z-index: 100; display: none; align-items: center; justify-content: center; background: rgba(20,20,19,0.36); padding: 18px; }}
.modal-overlay.open {{ display: flex; }}
.modal-card {{ width: min(460px, 100%); background: var(--canvas); border: 1px solid var(--hairline); border-radius: 12px; padding: 20px 22px; }}
.modal-head {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px; }}
.modal-head h3 {{ margin: 0; font-size: 16px; }}
.modal-close {{ border: 1px solid var(--hairline); background: none; width: 28px; height: 28px; border-radius: 50%; cursor: pointer; }}
.backup-section {{ padding: 12px 0; border-top: 1px solid var(--hairline-soft); font-size: 13px; }}
.backup-preview {{ display: none; margin-top: 10px; padding: 10px 12px; background: var(--surface-soft); border: 1px solid var(--hairline); border-radius: 7px; font-size: 12.5px; }}
.backup-preview.show {{ display: block; }}
.toast {{ position: fixed; left: 50%; bottom: 24px; transform: translateX(-50%); z-index: 120; background: #2e2925; color: #faf9f5; font-size: 13px; padding: 8px 16px; border-radius: 7px; opacity: 0; pointer-events: none; transition: opacity 0.2s; }}
.toast.show {{ opacity: 0.94; }}
footer.cf-sig-footer {{ margin-top: 44px; padding-top: 20px; border-top: 1px solid var(--hairline); display: flex; justify-content: space-between; align-items: flex-end; gap: 20px; flex-wrap: wrap; font-size: 12.5px; color: var(--muted); }}
.cf-footer-copy {{ flex: 1 1 360px; }}
.cf-sig {{ font-family: var(--font-serif); font-style: italic; color: var(--muted-soft); pointer-events: none; user-select: none; white-space: nowrap; font-size: 13.5px; opacity: 0.85; margin-left: auto; }}
@media (max-width: 720px) {{
  .stats-strip {{ grid-template-columns: repeat(2, 1fr); }}
  .kbd-hint-bar, .kbd-help-pop {{ display: none !important; }}
}}
@media print {{
  .topbar, .controls, .m-actions, .kbd-hint-bar, .kbd-help-pop, .modal-overlay, .toast {{ display: none !important; }}
  body {{ background: #fff !important; color: #000 !important; }}
  .m-feedback {{ display: block !important; background: #fff !important; }}
  .cf-sig {{ opacity: 1 !important; color: #666 !important; }}
}}
</style>
</head>
<body>
<header class="topbar">
  <div class="topbar-inner">
    <a class="back-index-link" data-wf-back="index" href="./index.html">← 目录</a>
    <div class="brand">Warm Folio · <span>错题本</span></div>
    <div class="top-actions">
      <button type="button" class="btn-quiet" id="btnOpenBackup">导出 / 导入进度</button>
      <button type="button" class="btn-quiet danger" id="btnResetMeta">重置连对状态</button>
    </div>
  </div>
</header>
<main class="container">
  <section class="hero">
    <h1>跨章错题本</h1>
    <div class="hero-en">Mistake Archive</div>
    <p class="hero-sub">实时聚合 5 个示例章（共 <span class="serif-num">{total_q}</span> 题 / <span class="serif-num">{rev_q}</span> 道【修订】题）的答错与待二刷题目。重做<strong>连续答对 2 次</strong>自动移出待复习队列。</p>
  </section>
  <div class="stats-strip">
    <div class="stat-box accent"><div class="stat-label">待消灭错题</div><div class="stat-val" id="stActive">0</div></div>
    <div class="stat-box ok"><div class="stat-label">已攻克移出</div><div class="stat-val" id="stMastered">0</div></div>
    <div class="stat-box"><div class="stat-label">累计记录错题</div><div class="stat-val" id="stTotal">0</div></div>
    <div class="stat-box"><div class="stat-label">已刷题进度</div><div class="stat-val" id="stDone">0 / {total_q}</div></div>
  </div>
  <div class="ch-dist" id="chDist"></div>
  <section class="controls">
    <div class="ctrl-row"><div class="chip-group" id="chFilterBar"></div></div>
    <div class="ctrl-row">
      <div class="chip-group" id="typeFilterBar"></div>
      <div class="chip-group">
        <button type="button" class="chip chip-rev" id="btnOnlyRev">仅看【修订】题</button>
        <button type="button" class="chip chip-mastered" id="btnShowMastered">显示已掌握</button>
      </div>
    </div>
    <div class="ctrl-row">
      <input type="search" class="search-input" id="searchInput" placeholder="检索题干、选项、解析或题号…">
      <button type="button" class="btn-quiet" id="btnClearSearch">清空</button>
    </div>
  </section>
  <div id="mistakeList"></div>
  <div class="kbd-hint-bar" data-wf-ux="kbd-hint">快捷键：A–D / 1–4 作答 · Space 解析 · Enter 提交/下一题 · J/K 或 ↑↓ 切题 · ? 帮助</div>
  <footer class="cf-sig-footer">
    <div class="cf-footer-copy">说明：本页只读读取各章刷题记录（<code>warmfolio_qb_ch1</code>–<code>ch5</code>），连对状态保存在 <code>warmfolio_mistake_meta_v1</code>。</div>
    <span class="cf-sig" data-wf-sig="author">— Beria</span>
  </footer>
</main>
<div class="kbd-help-pop" id="kbdHelpPop" data-wf-ux="kbd-help">
  <div style="display:flex;justify-content:space-between;font-weight:600;margin-bottom:8px;"><span>键盘快捷键</span><button type="button" class="btn-quiet" id="kbdHelpClose" style="padding:1px 6px;font-size:11px;">ESC</button></div>
  <div class="kbd-row"><span>选择选项</span><span><kbd>A</kbd>–<kbd>D</kbd> / <kbd>1</kbd>–<kbd>4</kbd></span></div>
  <div class="kbd-row"><span>展开 / 收起解析</span><span><kbd>Space</kbd></span></div>
  <div class="kbd-row"><span>提交多选 / 下一题</span><span><kbd>Enter</kbd></span></div>
  <div class="kbd-row"><span>上一题 / 下一题</span><span><kbd>K</kbd>/<kbd>J</kbd> · <kbd>↑</kbd>/<kbd>↓</kbd></span></div>
  <div class="kbd-row"><span>开关帮助</span><span><kbd>?</kbd></span></div>
</div>
<div class="modal-overlay" id="backupModal" role="dialog" aria-modal="true">
  <div class="modal-card">
    <div class="modal-head"><h3>导出 / 导入进度</h3><button type="button" class="modal-close" id="backupClose">&times;</button></div>
    <div class="backup-section">
      <strong>导出 JSON 备份</strong><br>
      <p style="margin:4px 0 8px;color:var(--muted);">仅包含 <code>warmfolio_*</code> 键（章节记录、错题连对、模拟考历史、变式统计）。</p>
      <button type="button" class="btn-primary" id="btnExportJson">下载进度 JSON</button>
    </div>
    <div class="backup-section">
      <strong>从 JSON 导入</strong><br>
      <input type="file" id="importFileInput" accept=".json,application/json" style="margin-top:8px;">
      <div id="importErrMsg" style="font-size:12px;color:var(--error);margin-top:6px;"></div>
      <div class="backup-preview" id="importPreview">
        <div id="importSummary"></div>
        <div style="margin:8px 0;">
          <label style="display:block;"><input type="radio" name="importMode" value="merge" checked> 合并保留更高 / 较新进度</label>
          <label style="display:block;"><input type="radio" name="importMode" value="overwrite"> 完全覆盖本地记录</label>
        </div>
        <button type="button" class="btn-primary" id="btnConfirmImport">确认导入</button>
      </div>
    </div>
  </div>
</div>
<div class="toast" id="toast"></div>
<script>
(function () {{
  const BANK = {payload};
  const CHAPTERS = BANK.chapters;
  const QUESTIONS = BANK.questions;
  const TOTAL_Q = QUESTIONS.length;
  const Q_MAP = new Map(); QUESTIONS.forEach(q => Q_MAP.set(q.ch + ":" + q.id, q));
  const META_KEY = "warmfolio_mistake_meta_v1";
  const ALLOWED_KEYS = new Set([
    "warmfolio_index_view", "warmfolio_index_chapter", "warmfolio_exam_date",
    "warmfolio_mistake_meta_v1", "warmfolio_exam_history_v1", "warmfolio_drill_stats_v1",
    "warmfolio_qb_ch1", "warmfolio_qb_ch2", "warmfolio_qb_ch3", "warmfolio_qb_ch4", "warmfolio_qb_ch5"
  ]);
  const TYPE_ORDER = ["单选", "多选", "判断", "简答", "计算"];
  const lsGet = k => {{ try {{ return localStorage.getItem(k); }} catch (e) {{ return null; }} }};
  const lsSet = (k, v) => {{ try {{ localStorage.setItem(k, v); }} catch (e) {{}} }};
  const lsDel = k => {{ try {{ localStorage.removeItem(k); }} catch (e) {{}} }};
  const escHtml = s => String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;").replace(/'/g,"&#39;");
  const fmtText = s => escHtml(s).replace(/\\r?\\n/g, "<br>");
  function loadMeta() {{ try {{ const o = JSON.parse(lsGet(META_KEY) || "null"); if (o && o.items) return o; }} catch (e) {{}} return {{ version: 1, items: {{}} }}; }}
  function saveMeta(m) {{ lsSet(META_KEY, JSON.stringify(m)); }}
  function readCh(ch) {{ try {{ const s = JSON.parse(lsGet("warmfolio_qb_ch" + ch) || "null"); if (s) return {{ answers: s.answers || {{}}, flagged: s.flagged || {{}} }}; }} catch (e) {{}} return {{ answers: {{}}, flagged: {{}} }}; }}
  let tTimer = null;
  function showToast(msg) {{ const el = document.getElementById("toast"); el.textContent = msg; el.classList.add("show"); clearTimeout(tTimer); tTimer = setTimeout(() => el.classList.remove("show"), 2000); }}
  function collectMistakes() {{
    const meta = loadMeta(), list = []; let done = 0;
    CHAPTERS.forEach(c => {{
      const s = readCh(c.ch); done += Object.keys(s.answers).length;
      const ids = new Set();
      Object.keys(s.answers).forEach(k => {{ if (s.answers[k] && s.answers[k].correct === false) ids.add(String(k)); }});
      Object.keys(s.flagged).forEach(k => {{ if (s.flagged[k]) ids.add(String(k)); }});
      Array.from(ids).map(Number).sort((a,b) => a-b).forEach(qid => {{
        const key = c.ch + ":" + qid, q = Q_MAP.get(key); if (!q) return;
        const m = meta.items[key] || {{ streak: 0, mastered: false }};
        list.push({{ key, q, chMeta: c, isWrong: Boolean(s.answers[qid] && s.answers[qid].correct === false), isFlagged: Boolean(s.flagged[qid]), streak: Number(m.streak||0), mastered: Boolean(m.mastered) }});
      }});
    }});
    return {{ list, done }};
  }}
  const urlCh = Number(new URLSearchParams(location.search).get("ch"));
  let filterCh = (urlCh >= 1 && urlCh <= 5) ? urlCh : 0, filterType = "全部", onlyRev = false, showMastered = false, searchQ = "", focusedIdx = 0;
  const retryDraft = {{}}, retryRes = {{}}, ansOpen = {{}};
  function getJudgeLetter(q) {{
    const ans = String(q.answer||"").trim();
    const ent = Object.entries(q.options||{{}});
    if (ent.length === 2) for (const [k,v] of ent) {{ if (ans==="正确" && /对|正确/.test(v)) return k; if (ans==="错误" && /错|错误/.test(v)) return k; }}
    return ans==="正确" ? "A" : "B";
  }}
  function judge(q, chosen) {{
    if (q.type==="判断") return chosen === getJudgeLetter(q);
    if (q.type==="多选") return chosen.split("").sort().join("") === String(q.answer||"").replace(/[^A-K]/gi,"").toUpperCase().split("").sort().join("");
    return String(chosen||"").toUpperCase() === String(q.answer||"").trim().toUpperCase();
  }}
  function recordRetry(key, ok) {{
    const meta = loadMeta(), prev = meta.items[key] || {{ streak: 0, mastered: false }};
    const streak = ok ? Number(prev.streak||0) + 1 : 0;
    const mastered = ok && streak >= 2 ? true : (ok ? Boolean(prev.mastered) : false);
    if (ok && streak >= 2) showToast("连对 2 次，已移出待复习队列");
    meta.items[key] = {{ streak, mastered, lastTs: Date.now(), lastOk: ok }};
    saveMeta(meta);
  }}
  function setMastered(key, val) {{
    const meta = loadMeta();
    meta.items[key] = {{ streak: val ? 2 : 0, mastered: val, lastTs: Date.now(), lastOk: val }};
    saveMeta(meta);
    showToast(val ? "已标为掌握" : "已放回错题本");
  }}
  function render() {{
    const {{ list: all, done }} = collectMistakes();
    const activeAll = all.filter(x => !x.mastered);
    document.getElementById("stActive").textContent = activeAll.length;
    document.getElementById("stMastered").textContent = all.length - activeAll.length;
    document.getElementById("stTotal").textContent = all.length;
    document.getElementById("stDone").textContent = `${{done}} / ${{TOTAL_Q}}`;
    const pool = showMastered ? all : activeAll;
    const chC = {{}}; CHAPTERS.forEach(c => chC[c.ch] = 0); pool.forEach(x => chC[x.q.ch]++);
    document.getElementById("chDist").innerHTML = CHAPTERS.map(c => `<span class="ch-dist-item${{chC[c.ch]?" has-err":""}}">Ch.${{c.num}}：${{chC[c.ch]}}</span>`).join("");
    document.getElementById("chFilterBar").innerHTML = [`<button type="button" class="chip${{filterCh===0?" active":""}}" data-ch="0">全部 (${{pool.length}})</button>`].concat(CHAPTERS.map(c => `<button type="button" class="chip${{filterCh===c.ch?" active":""}}" data-ch="${{c.ch}}">Ch.${{c.num}} (${{chC[c.ch]}})</button>`)).join("");
    document.querySelectorAll("#chFilterBar .chip").forEach(b => b.addEventListener("click", () => {{ filterCh = Number(b.dataset.ch); focusedIdx = 0; render(); }}));
    const tc = {{}}; pool.forEach(x => tc[x.q.type] = (tc[x.q.type]||0) + 1);
    document.getElementById("typeFilterBar").innerHTML = [`<button type="button" class="chip${{filterType==="全部"?" active":""}}" data-type="全部">全部题型</button>`].concat(TYPE_ORDER.filter(t => tc[t]).map(t => `<button type="button" class="chip${{filterType===t?" active":""}}" data-type="${{t}}">${{t}} (${{tc[t]}})</button>`)).join("");
    document.querySelectorAll("#typeFilterBar .chip").forEach(b => b.addEventListener("click", () => {{ filterType = b.dataset.type; focusedIdx = 0; render(); }}));
    document.getElementById("btnOnlyRev").classList.toggle("active", onlyRev);
    document.getElementById("btnShowMastered").classList.toggle("active", showMastered);
    const q = searchQ.trim().toLowerCase();
    const items = all.filter(it => (!showMastered && it.mastered ? false : true) && (filterCh===0 || it.q.ch===filterCh) && (filterType==="全部" || it.q.type===filterType) && (!onlyRev || it.q.is_revised) && (!q || (`Q${{it.q.id}} ${{it.q.stem}} ${{Object.values(it.q.options||{{}}).join(" ")}} ${{it.q.analysis}}`).toLowerCase().includes(q)));
    const listEl = document.getElementById("mistakeList");
    if (!items.length) {{ listEl.innerHTML = `<div class="empty-state"><div>当前没有待复习错题，去示例章节刷一轮试试。</div><a href="./index.html">← 返回总目录</a></div>`; return; }}
    focusedIdx = Math.max(0, Math.min(items.length - 1, focusedIdx));
    listEl.innerHTML = items.map((it, idx) => {{
      const x = it.q, isObj = ["单选","多选","判断"].includes(x.type), res = retryRes[it.key], open = Boolean(ansOpen[it.key] || res), draft = retryDraft[it.key] || new Set();
      let badges = `<span class="m-qid">Ch.${{it.chMeta.num}} · Q${{x.id}}</span><span class="badge">${{escHtml(x.type)}}</span>`;
      if (x.is_revised) badges += `<span class="badge badge-rev">【修订】</span>`;
      badges += it.mastered ? `<span class="badge badge-ok">已掌握</span>` : (it.isWrong ? `<span class="badge badge-err">答错</span>` : `<span class="badge badge-flag">待二刷</span>`);
      let body = "";
      if (isObj) {{
        const cSet = x.type==="判断" ? new Set([getJudgeLetter(x)]) : new Set(String(x.answer).replace(/[^A-K]/gi,"").toUpperCase().split(""));
        const chSet = res ? new Set(res.chosen.split("")) : draft;
        body = `<div class="m-opts">` + Object.entries(x.options||{{}}).map(([k,v]) => {{
          let cls = "m-opt";
          if (res) {{ if (cSet.has(k)) cls += " correct"; else if (chSet.has(k)) cls += " wrong"; }}
          else if (x.type==="多选" && draft.has(k)) cls += " selected";
          return `<button type="button" class="${{cls}}" data-key="${{it.key}}" data-opt="${{escHtml(k)}}"${{res?" disabled":""}}><span class="m-opt-key">${{escHtml(k)}}.</span><span>${{fmtText(v)}}</span></button>`;
        }}).join("") + `</div><div class="m-actions">` +
          (!res && x.type==="多选" ? `<button type="button" class="btn-primary" data-sub="${{it.key}}">提交核对</button>` : "") +
          (res ? `<button type="button" class="btn-sub" data-retry="${{it.key}}">再做一次</button>` : "") +
          `<button type="button" class="btn-sub" data-ans="${{it.key}}">${{open?"收起解析":"展开解析"}}</button>` +
          (it.mastered ? `<button type="button" class="btn-sub" data-rest="${{it.key}}">放回错题本</button>` : `<button type="button" class="btn-sub" data-ok="${{it.key}}">直接标为已掌握</button>`) + `</div>`;
      }} else {{
        body = `<div class="m-actions"><button type="button" class="btn-sub" data-ans="${{it.key}}">${{open?"收起参考答案":"显示参考答案"}}</button><button type="button" class="btn-sub${{it.mastered?" active-ok":""}}" data-ok="${{it.key}}">已掌握</button><button type="button" class="btn-sub${{!it.mastered?" active-bad":""}}" data-rest="${{it.key}}">未掌握</button></div>`;
      }}
      const fbCls = "m-feedback" + (open?" show":"") + (res?(res.ok?" ok":" bad"):"");
      return `<article class="m-card${{idx===focusedIdx?" is-focused":""}}${{it.mastered?" is-mastered":""}}" data-idx="${{idx}}"><div class="m-head"><div class="m-meta">${{badges}}<a class="m-ch-link" href="${{it.chMeta.href}}">回原章 →</a></div><span class="streak-pill">连对 <strong>${{Math.min(2,it.streak)}} / 2</strong></span></div><div class="m-stem">${{fmtText(x.stem)}}</div>${{body}}<div class="${{fbCls}}"><div><strong>参考答案：</strong>${{fmtText(x.answer)}}</div><div>${{fmtText(x.analysis||"")}}</div></div></article>`;
    }}).join("");
    listEl.querySelectorAll(".m-opt:not(:disabled)").forEach(b => b.addEventListener("click", () => {{
      const k = b.dataset.key, o = b.dataset.opt, qObj = Q_MAP.get(k);
      if (qObj.type==="多选") {{ if (!retryDraft[k]) retryDraft[k] = new Set(); if (retryDraft[k].has(o)) retryDraft[k].delete(o); else retryDraft[k].add(o); b.classList.toggle("selected"); }}
      else {{ const ok = judge(qObj, o); retryRes[k] = {{ chosen: o, ok }}; ansOpen[k] = true; recordRetry(k, ok); render(); }}
    }}));
    listEl.querySelectorAll("[data-sub]").forEach(b => b.addEventListener("click", () => {{
      const k = b.dataset.sub, s = retryDraft[k]; if (!s || !s.size) {{ showToast("请先勾选选项"); return; }}
      const ch = Array.from(s).sort().join(""), ok = judge(Q_MAP.get(k), ch); retryRes[k] = {{ chosen: ch, ok }}; ansOpen[k] = true; recordRetry(k, ok); render();
    }}));
    listEl.querySelectorAll("[data-retry]").forEach(b => b.addEventListener("click", () => {{ delete retryRes[b.dataset.retry]; delete retryDraft[b.dataset.retry]; delete ansOpen[b.dataset.retry]; render(); }}));
    listEl.querySelectorAll("[data-ans]").forEach(b => b.addEventListener("click", () => {{ ansOpen[b.dataset.ans] = !ansOpen[b.dataset.ans]; render(); }}));
    listEl.querySelectorAll("[data-ok]").forEach(b => b.addEventListener("click", () => {{ setMastered(b.dataset.ok, true); render(); }}));
    listEl.querySelectorAll("[data-rest]").forEach(b => b.addEventListener("click", () => {{ setMastered(b.dataset.rest, false); render(); }}));
  }}
  document.getElementById("btnOnlyRev").addEventListener("click", () => {{ onlyRev = !onlyRev; render(); }});
  document.getElementById("btnShowMastered").addEventListener("click", () => {{ showMastered = !showMastered; render(); }});
  document.getElementById("searchInput").addEventListener("input", e => {{ searchQ = e.target.value; render(); }});
  document.getElementById("btnClearSearch").addEventListener("click", () => {{ document.getElementById("searchInput").value = ""; searchQ = ""; render(); }});
  document.getElementById("btnResetMeta").addEventListener("click", () => {{ if (confirm("仅重置错题本连对状态，不影响各章原记录，确定？")) {{ lsDel(META_KEY); Object.keys(retryRes).forEach(k=>delete retryRes[k]); render(); }} }});
  const kbdPop = document.getElementById("kbdHelpPop");
  document.getElementById("kbdHelpClose").addEventListener("click", () => kbdPop.classList.remove("open"));
  window.addEventListener("keydown", e => {{
    const tag = (document.activeElement && document.activeElement.tagName || "").toUpperCase();
    if (["INPUT","TEXTAREA","SELECT"].includes(tag) || (document.activeElement && document.activeElement.isContentEditable)) return;
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key==="Escape") {{ kbdPop.classList.remove("open"); document.getElementById("backupModal").classList.remove("open"); return; }}
    if (e.key==="?") {{ e.preventDefault(); kbdPop.classList.toggle("open"); return; }}
    const cards = document.querySelectorAll("#mistakeList .m-card"); if (!cards.length) return;
    const k = e.key.toLowerCase();
    if (k==="j" || e.key==="ArrowDown") {{ e.preventDefault(); focusedIdx = Math.min(cards.length-1, focusedIdx+1); cards.forEach((c,i)=>c.classList.toggle("is-focused",i===focusedIdx)); cards[focusedIdx].scrollIntoView({{behavior:"smooth",block:"center"}}); return; }}
    if (k==="k" || e.key==="ArrowUp") {{ e.preventDefault(); focusedIdx = Math.max(0, focusedIdx-1); cards.forEach((c,i)=>c.classList.toggle("is-focused",i===focusedIdx)); cards[focusedIdx].scrollIntoView({{behavior:"smooth",block:"center"}}); return; }}
    const card = cards[focusedIdx] || cards[0];
    if (e.key===" ") {{ e.preventDefault(); const b = card.querySelector("[data-ans]"); if (b) b.click(); return; }}
    if (e.key==="Enter") {{ e.preventDefault(); const sb = card.querySelector("[data-sub]"); if (sb && card.querySelector(".m-opt.selected")) sb.click(); else if (focusedIdx < cards.length-1) {{ focusedIdx++; cards[focusedIdx].scrollIntoView({{behavior:"smooth",block:"center"}}); }} return; }}
    const l = {{"1":"A","2":"B","3":"C","4":"D"}}[k] || (["a","b","c","d"].includes(k)?k.toUpperCase():null);
    if (l) {{ const opts = Array.from(card.querySelectorAll(".m-opt:not(:disabled)")); const t = opts.length===2 ? (l==="A"?opts[0]:(l==="B"?opts[1]:null)) : opts.find(b=>b.dataset.opt===l); if (t) {{ e.preventDefault(); t.click(); }} }}
  }});
  // Backup modal
  const bm = document.getElementById("backupModal"), fi = document.getElementById("importFileInput"); let pending = null;
  document.getElementById("btnOpenBackup").addEventListener("click", () => {{ document.getElementById("importErrMsg").textContent=""; document.getElementById("importPreview").classList.remove("show"); fi.value=""; pending=null; bm.classList.add("open"); }});
  document.getElementById("backupClose").addEventListener("click", () => bm.classList.remove("open"));
  bm.addEventListener("click", e => {{ if (e.target===bm) bm.classList.remove("open"); }});
  document.getElementById("btnExportJson").addEventListener("click", () => {{
    const data = {{}}; ALLOWED_KEYS.forEach(k => {{ const v = lsGet(k); if (v!==null) data[k] = v; }});
    const url = URL.createObjectURL(new Blob([JSON.stringify({{schemaVersion:1,app:"warm-folio",exportedAt:new Date().toISOString(),data}},null,2)],{{type:"application/json"}}));
    const a = document.createElement("a"); a.href=url; a.download=`warm-folio-progress-${{new Date().toISOString().slice(0,10)}}.json`; document.body.appendChild(a); a.click(); a.remove(); URL.revokeObjectURL(url); showToast("已下载进度 JSON");
  }});
  fi.addEventListener("change", () => {{
    const f = fi.files && fi.files[0]; if (!f) return;
    const r = new FileReader();
    r.onload = () => {{
      try {{
        const o = JSON.parse(String(r.result||""));
        if (!o || !o.data || typeof o.data!=="object") throw new Error("缺少 data 对象");
        if (o.app && o.app!=="warm-folio") throw new Error("非 Warm Folio 备份文件");
        const clean = {{}}; let chC = 0, ansC = 0;
        Object.keys(o.data).forEach(k => {{ if (!ALLOWED_KEYS.has(k)) return; clean[k] = typeof o.data[k]==="string"?o.data[k]:JSON.stringify(o.data[k]); if (k.startsWith("warmfolio_qb_ch")) {{ chC++; try {{ ansC += Object.keys(JSON.parse(clean[k]).answers||{{}}).length; }} catch(e){{}} }} }});
        if (!Object.keys(clean).length) throw new Error("未检测到 warmfolio_* 键");
        pending = clean; document.getElementById("importSummary").textContent = `检测到 ${{chC}} 章、共 ${{ansC}} 条作答`; document.getElementById("importPreview").classList.add("show"); document.getElementById("importErrMsg").textContent="";
      }} catch (err) {{ document.getElementById("importErrMsg").textContent = "校验失败：" + err.message; }}
    }};
    r.readAsText(f, "utf-8");
  }});
  document.getElementById("btnConfirmImport").addEventListener("click", () => {{
    if (!pending) return;
    const mode = document.querySelector('input[name="importMode"]:checked').value;
    if (mode==="overwrite") {{ ALLOWED_KEYS.forEach(k => lsDel(k)); Object.entries(pending).forEach(([k,v]) => lsSet(k,v)); }}
    else Object.entries(pending).forEach(([k,v]) => {{
      if (k.startsWith("warmfolio_qb_ch")) {{ const cur = readCh(k.replace("warmfolio_qb_ch","")); try {{ const inc = JSON.parse(v); lsSet(k, JSON.stringify({{answers:Object.assign({{}},cur.answers,inc.answers||{{}}),flagged:Object.assign({{}},cur.flagged,inc.flagged||{{}})}})); }} catch(e){{}} }}
      else if (k===META_KEY) {{ const cur = loadMeta(); try {{ const inc = JSON.parse(v); const items = Object.assign({{}},cur.items); Object.entries(inc.items||{{}}).forEach(([mk,mv])=>{{ if (!items[mk] || (mv.lastTs||0)>=(items[mk].lastTs||0)) items[mk]=mv; }}); saveMeta({{version:1,items}}); }} catch(e){{}} }}
      else lsSet(k, v);
    }});
    bm.classList.remove("open"); showToast("导入完成"); render();
  }});
  if ("serviceWorker" in navigator && (location.protocol==="https:" || location.hostname==="localhost" || location.hostname==="127.0.0.1")) {{
    window.addEventListener("load", () => navigator.serviceWorker.register("./sw.js").catch(() => {{}}));
  }}
  render();
}})();
</script>
</body>
</html>
"""


def main() -> None:
    chs, qs = load_demo_bank()
    html = build_html(chs, qs)
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Built {OUT_HTML} ({len(html.encode('utf-8')):,} bytes) | {len(qs)} demo Qs")


if __name__ == "__main__":
    main()
