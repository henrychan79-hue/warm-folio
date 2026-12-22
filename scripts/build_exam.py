#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Idempotent builder for warm-folio/exam.html — Demo Mock Exam & 5 Generic Math Drills.
Zero fetch(), zero external deps, zero original course content.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # warm-folio/
CH_DIR = ROOT / "chapters"
OUT_HTML = ROOT / "exam.html"

CHAPTER_META = [
    (1, "01", "核心概念与框架", "./chapters/ch01.html"),
    (2, "02", "模型与结构关系", "./chapters/ch02.html"),
    (3, "03", "定量分析工具", "./chapters/ch03.html"),
    (4, "04", "综合案例拆解", "./chapters/ch04.html"),
    (5, "05", "总复习与整合", "./chapters/ch05.html"),
]


def safe_json(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def load_bank():
    chs, qs = [], []
    for ch, num, title, href in CHAPTER_META:
        t = (CH_DIR / f"ch0{ch}.html").read_text(encoding="utf-8")
        items = json.loads(re.search(r"const QB_DATA = (\[.*?\]);\s*\r?\n", t, re.S).group(1).replace("<\\/script>", "</script>"))
        chs.append({"ch": ch, "num": num, "title": title, "href": href, "key": f"warmfolio_qb_ch{ch}", "total": len(items)})
        for q in items:
            qs.append({"ch": ch, "id": q["id"], "type": q["type"], "stem": q["stem"], "options": q.get("options", {}), "answer": q.get("answer", ""), "analysis": q.get("analysis", ""), "is_revised": bool(q.get("is_revised"))})
    return chs, qs


def build_html(chs, qs) -> str:
    payload = safe_json({"chapters": chs, "questions": qs})
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="author" content="Beria">
<meta name="theme-color" content="#F5F0E8">
<link rel="manifest" href="./manifest.json">
<link rel="apple-touch-icon" href="./icons/apple-touch-icon-180.png">
<title>Warm Folio · 模拟考与变式练习</title>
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
body {{ margin: 0; background: var(--canvas); color: var(--body); font-family: var(--font-sans); font-size: 15px; line-height: 1.78; }}
.serif-num {{ font-family: var(--font-serif); font-variant-numeric: lining-nums tabular-nums; }}
.topbar {{ position: sticky; top: 0; z-index: 50; background: rgba(250,249,245,0.94); backdrop-filter: blur(8px); border-bottom: 1px solid var(--hairline); }}
.topbar-inner {{ max-width: 1020px; margin: 0 auto; padding: 11px 24px; display: flex; align-items: center; gap: 12px; overflow-x: auto; }}
.back-index-link {{ font-size: 13px; color: var(--muted); text-decoration: none; white-space: nowrap; flex-shrink: 0; padding: 4px 12px 4px 0; border-right: 1px solid var(--hairline); }}
.back-index-link:hover {{ color: var(--primary); }}
.brand {{ font-size: 14.5px; font-weight: 600; color: var(--ink); white-space: nowrap; margin-right: auto; }}
.brand span {{ font-weight: 400; color: var(--muted); font-size: 13px; }}
.tab-switch {{ display: inline-flex; background: var(--surface-soft); border: 1px solid var(--hairline); border-radius: 8px; padding: 2px; gap: 2px; flex-shrink: 0; }}
.tab-btn {{ border: none; background: transparent; color: var(--muted); font-family: var(--font-sans); font-size: 13px; padding: 5px 12px; border-radius: 6px; cursor: pointer; white-space: nowrap; }}
.tab-btn.active {{ background: var(--canvas); color: var(--ink); font-weight: 600; }}
.nav-err-link {{ font-size: 12.8px; color: var(--muted); text-decoration: none; white-space: nowrap; }}
.nav-err-link:hover {{ color: var(--primary); }}
.container {{ max-width: 860px; margin: 0 auto; padding: 34px 24px 80px; }}
.hero {{ padding-bottom: 18px; border-bottom: 1px solid var(--hairline); margin-bottom: 22px; }}
.hero h1 {{ margin: 0 0 4px; font-size: 27px; font-weight: 600; color: var(--ink); }}
.hero-en {{ font-family: var(--font-serif); font-style: italic; font-size: 14px; color: var(--muted-soft); margin-bottom: 8px; }}
.hero-sub {{ margin: 0; font-size: 13.5px; color: var(--muted); }}
.panel {{ display: none; }} .panel.active {{ display: block; }}
.card {{ background: var(--surface-soft); border: 1px solid var(--hairline); border-radius: 10px; padding: 18px 20px; margin-bottom: 18px; }}
.card-white {{ background: #fff; border: 1px solid var(--hairline); border-radius: 10px; padding: 18px 20px; margin-bottom: 16px; }}
.chip-group {{ display: flex; flex-wrap: wrap; gap: 7px; align-items: center; }}
.chip {{ border: 1px solid var(--hairline); background: var(--canvas); color: var(--body); font-family: var(--font-sans); font-size: 12.5px; padding: 5px 11px; border-radius: 6px; cursor: pointer; }}
.chip.active {{ background: var(--ink); border-color: var(--ink); color: var(--canvas); }}
.btn-primary {{ border: 1px solid var(--primary); background: var(--primary); color: #fff; font-family: var(--font-sans); font-size: 13px; padding: 7px 16px; border-radius: 7px; cursor: pointer; }}
.btn-sub {{ border: 1px solid var(--hairline); background: var(--canvas); color: var(--body-strong); font-family: var(--font-sans); font-size: 12.5px; padding: 5px 11px; border-radius: 6px; cursor: pointer; }}
.btn-sub.active-ok {{ background: #f2f7f3; border-color: var(--success); color: var(--success); }}
.btn-sub.active-bad {{ background: rgba(156,66,66,0.08); border-color: var(--error); color: var(--error); }}
.btn-danger:hover {{ border-color: var(--error); color: var(--error); }}
.badge {{ display: inline-block; font-size: 11px; padding: 1px 6px; border-radius: 4px; border: 1px solid var(--hairline); background: var(--surface-soft); color: var(--muted); }}
.badge-var {{ background: transparent; color: var(--primary-active); border-color: rgba(204,120,92,0.45); }}
.badge-ok {{ background: #f2f7f3; color: var(--success); border-color: rgba(70,115,83,0.35); }}
.badge-bad {{ background: #fbf3f3; color: var(--error); border-color: rgba(156,66,66,0.35); }}
.exam-bar {{ position: sticky; top: 54px; z-index: 30; background: rgba(245,240,232,0.96); border: 1px solid var(--hairline); border-radius: 9px; padding: 10px 14px; margin-bottom: 14px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }}
.timer {{ font-family: var(--font-serif); font-variant-numeric: lining-nums tabular-nums; font-size: 20px; color: var(--ink); }}
.timer.urgent {{ color: var(--primary-active); font-weight: 700; }}
.q-grid {{ display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 14px; }}
.q-nav {{ width: 32px; height: 30px; border: 1px solid var(--hairline); background: var(--canvas); color: var(--muted); border-radius: 5px; cursor: pointer; font-family: var(--font-mono); font-size: 12px; }}
.q-nav.answered {{ background: #efe9de; color: var(--ink); }}
.q-nav.current {{ border-color: var(--primary); color: var(--primary-active); font-weight: 700; }}
.q-stem {{ font-size: 15.2px; color: var(--body-strong); margin: 10px 0 14px; }}
.opt-list {{ display: flex; flex-direction: column; gap: 8px; margin-bottom: 12px; }}
.opt-btn {{ display: flex; gap: 10px; width: 100%; text-align: left; border: 1px solid var(--hairline); background: #fff; color: var(--body); font-family: var(--font-sans); font-size: 14px; padding: 10px 13px; border-radius: 7px; cursor: pointer; }}
.opt-btn.selected {{ border-color: var(--primary); background: var(--primary-tint); }}
.drill-input, .sel-input {{ border: 1px solid var(--hairline); background: var(--canvas); color: var(--ink); font-family: var(--font-mono); font-size: 14px; padding: 7px 11px; border-radius: 7px; }}
.sel-input {{ font-family: var(--font-sans); }}
.draft-area {{ width: 100%; min-height: 86px; border: 1px solid var(--hairline); border-radius: 7px; padding: 10px; font-family: var(--font-sans); font-size: 14px; }}
.ans-box {{ margin-top: 12px; border: 1px solid var(--hairline); border-left: 3px solid var(--muted); background: var(--surface-soft); border-radius: 0 7px 7px 0; padding: 11px 14px; font-size: 13.8px; }}
.ans-box.ok {{ border-left-color: var(--success); }} .ans-box.bad {{ border-left-color: var(--error); }}
.hint-box {{ display: none; margin-top: 10px; padding: 10px 14px; background: var(--surface-soft); border-left: 2px solid var(--primary); border-radius: 0 6px 6px 0; font-size: 13.5px; }}
.hint-box.show {{ display: block; }}
.metrics {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 14px; }}
.m-box {{ background: var(--surface-soft); border: 1px solid var(--hairline); border-radius: 8px; padding: 12px; }}
.m-val {{ font-family: var(--font-serif); font-variant-numeric: lining-nums tabular-nums; font-size: 24px; color: var(--ink); }}
.hist-table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
.hist-table th, .hist-table td {{ text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--hairline-soft); }}
footer.cf-sig-footer {{ margin-top: 44px; padding-top: 20px; border-top: 1px solid var(--hairline); display: flex; justify-content: space-between; align-items: flex-end; gap: 20px; flex-wrap: wrap; font-size: 12.5px; color: var(--muted); }}
.cf-sig {{ font-family: var(--font-serif); font-style: italic; color: var(--muted-soft); pointer-events: none; user-select: none; white-space: nowrap; font-size: 13.5px; opacity: 0.85; margin-left: auto; }}
.toast {{ position: fixed; left: 50%; bottom: 24px; transform: translateX(-50%); z-index: 120; background: #2e2925; color: #faf9f5; font-size: 13px; padding: 8px 16px; border-radius: 7px; opacity: 0; pointer-events: none; transition: opacity 0.2s; }}
.toast.show {{ opacity: 0.94; }}
#printSheet {{ display: none; }}
@media (max-width: 720px) {{ .metrics {{ grid-template-columns: repeat(2, 1fr); }} }}
@media print {{
  .topbar, .panel, .toast {{ display: none !important; }}
  body {{ background: #fff !important; color: #000 !important; }}
  #printSheet {{ display: block !important; }}
  body.print-blank .p-ans {{ display: none !important; }}
  .cf-sig {{ opacity: 1 !important; color: #666 !important; }}
}}
</style>
</head>
<body>
<header class="topbar">
  <div class="topbar-inner">
    <a class="back-index-link" data-wf-back="index" href="./index.html">← 目录</a>
    <div class="brand">Warm Folio · <span>模拟考</span></div>
    <div class="tab-switch">
      <button type="button" class="tab-btn active" id="tabExam">限时模拟卷</button>
      <button type="button" class="tab-btn" id="tabDrill">变式计算</button>
    </div>
    <a class="nav-err-link" href="./mistakes.html">错题本</a>
  </div>
</header>
<main class="container">
  <section class="hero">
    <h1>模拟考与变式练习</h1>
    <div class="hero-en">Mock Exam &amp; Drill</div>
    <p class="hero-sub">内嵌 5 个示例章（共 <span class="serif-num">{len(qs)}</span> 题）与 <span class="serif-num">5</span> 组通用数学生成器，离线可用。</p>
  </section>

  <section class="panel active" id="panelExam">
    <div id="draftBanner" class="card" style="display:none;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">
      <span id="draftTxt">检测到未完成的模拟卷草稿。</span>
      <div class="chip-group"><button type="button" class="btn-primary" id="btnRestore">继续答题</button><button type="button" class="btn-sub btn-danger" id="btnDiscard">放弃草稿</button></div>
    </div>
    <div id="examSetup">
      <div class="card">
        <div style="font-size:13px;font-weight:600;margin-bottom:8px;">组卷题量与时长</div>
        <div class="chip-group" id="presetBar" style="margin-bottom:12px;">
          <button type="button" class="chip active" data-n="10" data-m="15">10 题 / 15 分钟</button>
          <button type="button" class="chip" data-n="17" data-m="25">全集 17 题 / 25 分钟</button>
          <button type="button" class="chip" data-n="10" data-m="0">不限时</button>
        </div>
        <div style="font-size:13px;margin-bottom:14px;">混入变式题：<input type="number" id="mixVar" min="0" max="5" value="2" class="drill-input" style="width:64px;padding:4px 8px;"> 题（0–5）</div>
        <button type="button" class="btn-primary" id="btnStart">开始组卷</button>
      </div>
      <div class="card-white">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
          <strong style="font-size:13.5px;">历史记录</strong>
          <button type="button" class="btn-sub btn-danger" id="btnClearHist" style="font-size:12px;">清空</button>
        </div>
        <div id="histWrap"></div>
      </div>
    </div>
    <div id="examRun" style="display:none;">
      <div class="exam-bar">
        <span class="timer" id="examTimer">15:00</span>
        <div class="chip-group">
          <button type="button" class="btn-sub" id="btnPrintBlank">打印空白卷</button>
          <button type="button" class="btn-sub" id="btnQuit">退出存草稿</button>
          <button type="button" class="btn-primary" id="btnSubmit">交卷</button>
        </div>
      </div>
      <div class="q-grid" id="qGrid"></div>
      <div class="card-white" id="qCard"></div>
      <div style="display:flex;justify-content:space-between;">
        <button type="button" class="btn-sub" id="btnPrev">← 上一题</button>
        <button type="button" class="btn-sub" id="btnNext">下一题 →</button>
      </div>
    </div>
    <div id="examRes" style="display:none;">
      <div class="card">
        <div class="metrics">
          <div class="m-box"><div style="font-size:12px;color:var(--muted);">总分</div><div class="m-val" id="resScore">0</div></div>
          <div class="m-box"><div style="font-size:12px;color:var(--muted);">正确率</div><div class="m-val" id="resAcc">0%</div></div>
          <div class="m-box"><div style="font-size:12px;color:var(--muted);">用时</div><div class="m-val" id="resTime">00:00</div></div>
          <div class="m-box"><div style="font-size:12px;color:var(--muted);">同步错题</div><div class="m-val" id="resSync">0</div></div>
        </div>
        <div class="chip-group">
          <button type="button" class="btn-sub" id="btnPrintBlank2">打印空白卷</button>
          <button type="button" class="btn-sub" id="btnPrintFull">打印含解析</button>
          <a class="btn-sub" href="./mistakes.html" style="text-decoration:none;">去错题本 →</a>
          <button type="button" class="btn-primary" id="btnAgain">再组一卷</button>
        </div>
      </div>
      <div id="resList"></div>
    </div>
  </section>

  <section class="panel" id="panelDrill">
    <div class="card">
      <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px;margin-bottom:10px;font-size:13px;">
        <span>累计练习：<strong id="drTot">0</strong> · 答对：<strong id="drOk">0</strong> · 正确率：<strong id="drAcc">—</strong></span>
        <button type="button" class="btn-sub btn-danger" id="btnResetDr" style="font-size:12px;padding:3px 8px;">重置统计</button>
      </div>
      <select id="genSel" class="sel-input"></select>
    </div>
    <div class="card-white">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <span class="badge badge-var" id="drName">复利增长终值</span>
        <button type="button" class="btn-sub" id="btnNewDr">换一组数字</button>
      </div>
      <div class="q-stem" id="drStem"></div>
      <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;">
        <input type="text" inputmode="decimal" class="drill-input" id="drIn" placeholder="输入数值（回车核对）">
        <span id="drUnit" style="font-size:13px;color:var(--muted);"></span>
        <button type="button" class="btn-primary" id="btnCheckDr">核对</button>
      </div>
      <div id="drFb"></div>
      <div class="chip-group" style="margin-top:12px;">
        <button type="button" class="btn-sub" id="btnShowF">公式提示</button>
        <button type="button" class="btn-sub" id="btnShowD">推导过程</button>
      </div>
      <div class="hint-box" id="drFBox"></div>
      <div class="hint-box" id="drDBox"></div>
    </div>
  </section>

  <div id="printSheet"></div>
  <footer class="cf-sig-footer">
    <div class="cf-footer-copy">说明：草稿、历史与变式统计分别存 <code>warmfolio_exam_draft_v1</code>、<code>warmfolio_exam_history_v1</code>、<code>warmfolio_drill_stats_v1</code>。</div>
    <span class="cf-sig" data-wf-sig="author">— Beria</span>
  </footer>
</main>
<div class="toast" id="toast"></div>
<script>
(function () {{
  const BANK = {payload};
  const QUESTIONS = BANK.questions;
  const DRAFT_KEY = "warmfolio_exam_draft_v1";
  const HIST_KEY = "warmfolio_exam_history_v1";
  const DRILL_KEY = "warmfolio_drill_stats_v1";
  const lsGet = k => {{ try {{ return localStorage.getItem(k); }} catch (e) {{ return null; }} }};
  const lsSet = (k, v) => {{ try {{ localStorage.setItem(k, v); }} catch (e) {{}} }};
  const lsDel = k => {{ try {{ localStorage.removeItem(k); }} catch (e) {{}} }};
  const esc = s => String(s==null?"":s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
  const r2 = x => Math.round((x + Number.EPSILON) * 100) / 100;
  const pick = a => a[Math.floor(Math.random() * a.length)];
  const fmtSec = s => String(Math.floor(s/60)).padStart(2,"0") + ":" + String(Math.floor(s%60)).padStart(2,"0");
  function showToast(m) {{ const el = document.getElementById("toast"); el.textContent=m; el.classList.add("show"); setTimeout(()=>el.classList.remove("show"),2000); }}
  function tolOk(v, t, a, r) {{ return Number.isFinite(v) && Math.abs(v - t) <= Math.max(a, r * Math.abs(t)); }}

  // 5 Generic Math Generators ONLY
  const GENERATORS = [
    {{ id: "wf_compound", name: "复利增长终值", unit: "", absTol: 0.05, relTol: 0.002, formula: "y_t = y_0 × (1 + r)^t",
      gen() {{ const y0 = pick([100,200,500,1000]), rp = pick([5,8,10,12]), t = pick([2,3,4,5]), ans = r2(y0*Math.pow(1+rp/100,t));
        return {{ stem: `初始值 y₀ = ${{y0}}，每期复合增长率 ${{rp}}%，共 ${{t}} 期。求期末值 y_t（保留 2 位小数）。`, answer: ans, steps: `${{y0}} × (1 + ${{rp/100}})^${{t}} = ${{ans.toFixed(2)}}` }}; }} }},
    {{ id: "wf_present", name: "现值折现", unit: "", absTol: 0.05, relTol: 0.002, formula: "y_0 = y_t / (1 + r)^t",
      gen() {{ const yt = pick([500,800,1000,1200]), rp = pick([4,5,8,10]), t = pick([2,3,4]), ans = r2(yt/Math.pow(1+rp/100,t));
        return {{ stem: `未来第 ${{t}} 期末数值为 ${{yt}}，每期折现率 ${{rp}}%。求折算至初始期的值 y₀（保留 2 位小数）。`, answer: ans, steps: `${{yt}} / (1 + ${{rp/100}})^${{t}} = ${{ans.toFixed(2)}}` }}; }} }},
    {{ id: "wf_breakeven", name: "盈亏平衡量", unit: "件", absTol: 0.1, relTol: 0.002, formula: "Q* = F / (P − V)",
      gen() {{ const f = pick([6000,9000,12000,15000]), p = pick([50,60,80,100]), v = pick([20,25,30,40]), ans = r2(f/(p-v));
        return {{ stem: `固定成本 F = ${{f}}，单位售价 P = ${{p}}，单位变动成本 V = ${{v}}。求盈亏平衡销量 Q*（件，保留 2 位小数）。`, answer: ans, steps: `${{f}} / (${{p}} − ${{v}}) = ${{ans.toFixed(2)}} 件` }}; }} }},
    {{ id: "wf_weighted_avg", name: "加权平均值", unit: "分", absTol: 0.05, relTol: 0.002, formula: "x̄_w = w₁·x₁ + w₂·x₂ (w₁ + w₂ = 1)",
      gen() {{ const w1 = pick([0.2,0.3,0.4,0.6]), w2 = r2(1-w1), x1 = pick([70,75,80,85,90]), x2 = pick([72,78,82,88,92]), ans = r2(w1*x1+w2*x2);
        return {{ stem: `两项评估得分分别为 ${{x1}}（权重 ${{w1}}）与 ${{x2}}（权重 ${{w2}}）。求加权平均分（保留 2 位小数）。`, answer: ans, steps: `${{w1}}×${{x1}} + ${{w2}}×${{x2}} = ${{ans.toFixed(2)}} 分` }}; }} }},
    {{ id: "wf_cagr", name: "年均复合增长率 CAGR", unit: "%", absTol: 0.05, relTol: 0.003, formula: "CAGR = (V_end / V_0)^(1/n) − 1",
      gen() {{ const v0 = pick([100,200,500]), mult = pick([1.21,1.331,1.44,1.728]), n = mult===1.21||mult===1.44 ? 2 : 3, ve = r2(v0*mult), ans = r2((Math.pow(ve/v0,1/n)-1)*100);
        return {{ stem: `某指标从初始值 ${{v0}} 经 ${{n}} 期增长至 ${{ve}}。求年均复合增长率 CAGR（%，保留 2 位小数，仅填数字）。`, answer: ans, steps: `(${{ve}} / ${{v0}})^(1/${{n}}) − 1 = ${{ans.toFixed(2)}}%` }}; }} }},
  ];
  const GEN_MAP = new Map(); GENERATORS.forEach(g => GEN_MAP.set(g.id, g));

  // Tabs
  const tabExam = document.getElementById("tabExam"), tabDrill = document.getElementById("tabDrill");
  const panelExam = document.getElementById("panelExam"), panelDrill = document.getElementById("panelDrill");
  tabExam.addEventListener("click", () => {{ tabExam.classList.add("active"); tabDrill.classList.remove("active"); panelExam.classList.add("active"); panelDrill.classList.remove("active"); }});
  tabDrill.addEventListener("click", () => {{ tabDrill.classList.add("active"); tabExam.classList.remove("active"); panelDrill.classList.add("active"); panelExam.classList.remove("active"); }});

  // Tab 1 Exam
  let pN = 10, pM = 15, sess = null, timer = null;
  document.querySelectorAll("#presetBar .chip").forEach(b => b.addEventListener("click", () => {{ document.querySelectorAll("#presetBar .chip").forEach(x=>x.classList.remove("active")); b.classList.add("active"); pN=Number(b.dataset.n); pM=Number(b.dataset.m); }}));
  const saveDraft = () => {{ if (sess && !sess.submitted) lsSet(DRAFT_KEY, JSON.stringify(sess)); }};
  const stopT = () => {{ if (timer) {{ clearInterval(timer); timer = null; }} }};
  function checkDraft() {{
    const raw = lsGet(DRAFT_KEY), b = document.getElementById("draftBanner");
    if (!raw) {{ b.style.display="none"; return; }}
    try {{ const d = JSON.parse(raw); b.style.display = d && d.items ? "flex" : "none"; }} catch (e) {{ b.style.display="none"; }}
  }}
  document.getElementById("btnRestore").addEventListener("click", () => {{ try {{ sess = JSON.parse(lsGet(DRAFT_KEY)); document.getElementById("draftBanner").style.display="none"; startUI(); }} catch(e){{}} }});
  document.getElementById("btnDiscard").addEventListener("click", () => {{ lsDel(DRAFT_KEY); document.getElementById("draftBanner").style.display="none"; }});

  function startUI() {{
    document.getElementById("examSetup").style.display="none"; document.getElementById("examRes").style.display="none"; document.getElementById("examRun").style.display="block";
    renderRun(); stopT();
    const tick = () => {{
      const el = document.getElementById("examTimer");
      if (sess.limitSec > 0) {{ const rem = Math.max(0, sess.limitSec - sess.elapsedSec); el.textContent = "剩余 " + fmtSec(rem); el.classList.toggle("urgent", rem < 300); if (rem===0 && !sess.submitted) submit(); }}
      else {{ el.textContent = "用时 " + fmtSec(sess.elapsedSec); el.classList.remove("urgent"); }}
    }};
    tick();
    timer = setInterval(() => {{ sess.elapsedSec++; tick(); if (sess.elapsedSec%5===0) saveDraft(); }}, 1000);
  }}
  function renderRun() {{
    document.getElementById("qGrid").innerHTML = sess.items.map((_,i) => `<button type="button" class="q-nav${{sess.answers[i]!=null?" answered":""}}${{i===sess.cur?" current":""}}" data-i="${{i}}">${{i+1}}</button>`).join("");
    document.querySelectorAll(".q-nav").forEach(b => b.addEventListener("click", () => {{ sess.cur = Number(b.dataset.i); saveDraft(); renderRun(); }}));
    const it = sess.items[sess.cur], ans = sess.answers[sess.cur];
    let body = "";
    if (it.kind==="var") body = `<input type="text" inputmode="decimal" class="drill-input" id="exV" value="${{esc(ans||"")}}"> ${{esc(it.unit)}}`;
    else if (["单选","判断","多选"].includes(it.type)) {{
      const sel = new Set(Array.isArray(ans)?ans:(ans?[ans]:[]));
      body = `<div class="opt-list">` + Object.entries(it.options||{{}}).map(([k,v]) => `<button type="button" class="opt-btn${{sel.has(k)?" selected":""}}" data-o="${{k}}"><strong>${{k}}.</strong><span>${{esc(v)}}</span></button>`).join("") + `</div>`;
    }} else body = `<textarea class="draft-area" id="exS" placeholder="记录解题要点…">${{esc(ans&&ans.draft||"")}}</textarea>`;
    document.getElementById("qCard").innerHTML = `<div style="font-size:12px;color:var(--muted);">第 ${{sess.cur+1}} / ${{sess.items.length}} 题 · Ch.0${{it.ch}} · ${{esc(it.kind==="var"?"变式":it.type)}}</div><div class="q-stem">${{esc(it.stem)}}</div>${{body}}`;
    document.querySelectorAll("#qCard .opt-btn").forEach(b => b.addEventListener("click", () => {{
      if (it.type==="多选") {{ const s = new Set(Array.isArray(sess.answers[sess.cur])?sess.answers[sess.cur]:[]); s.has(b.dataset.o)?s.delete(b.dataset.o):s.add(b.dataset.o); sess.answers[sess.cur]=Array.from(s).sort(); }}
      else sess.answers[sess.cur] = b.dataset.o;
      saveDraft(); renderRun();
    }}));
    const ev = document.getElementById("exV"); if (ev) ev.addEventListener("input", () => {{ sess.answers[sess.cur]=ev.value; saveDraft(); }});
    const es = document.getElementById("exS"); if (es) es.addEventListener("input", () => {{ sess.answers[sess.cur]={{draft:es.value}}; saveDraft(); }});
  }}
  document.getElementById("btnStart").addEventListener("click", () => {{
    const mv = Math.max(0, Math.min(5, Number(document.getElementById("mixVar").value)||0));
    const orig = QUESTIONS.slice().sort(()=>Math.random()-0.5).slice(0, Math.max(1, pN-mv)).map(q=>Object.assign({{kind:"orig"}},q));
    const vars = Array.from({{length:mv}}, (_,i) => {{ const g = pick(GENERATORS), ins = g.gen(); return {{kind:"var",ch:1,id:"V"+(i+1),type:"变式",unit:g.unit,absTol:g.absTol,relTol:g.relTol,stem:ins.stem,answer:ins.answer,analysis:ins.steps}}; }});
    sess = {{ items: orig.concat(vars), answers: {{}}, cur: 0, limitSec: pM*60, elapsedSec: 0, submitted: false }};
    saveDraft(); startUI();
  }});
  document.getElementById("btnPrev").addEventListener("click", () => {{ if (sess && sess.cur>0) {{ sess.cur--; saveDraft(); renderRun(); }} }});
  document.getElementById("btnNext").addEventListener("click", () => {{ if (sess && sess.cur<sess.items.length-1) {{ sess.cur++; saveDraft(); renderRun(); }} }});
  document.getElementById("btnQuit").addEventListener("click", () => {{ stopT(); saveDraft(); document.getElementById("examRun").style.display="none"; document.getElementById("examSetup").style.display="block"; checkDraft(); showToast("草稿已保存"); }});

  function submit() {{
    stopT(); sess.submitted = true; lsDel(DRAFT_KEY);
    let gCnt=0, okCnt=0, synced=0;
    const rows = sess.items.map((it,i) => {{
      const a = sess.answers[i]; let ok = null;
      if (it.kind==="var") {{ gCnt++; ok = tolOk(parseFloat(a), it.answer, it.absTol, it.relTol); if (ok) okCnt++; }}
      else if (["单选","判断","多选"].includes(it.type)) {{
        gCnt++;
        const exp = it.type==="多选" ? String(it.answer).split("").sort().join("") : (it.type==="判断" ? (it.answer==="正确"?"A":"B") : it.answer);
        const usr = Array.isArray(a) ? a.sort().join("") : (a||"");
        ok = usr===exp && usr!==""; if (ok) okCnt++;
        if (!ok) {{
          const k = "warmfolio_qb_ch" + it.ch; let st = {{answers:{{}},flagged:{{}}}};
          try {{ st = JSON.parse(lsGet(k)||"null") || st; }} catch(e){{}}
          st.answers[it.id] = {{chosen:usr,correct:false}}; st.flagged[it.id] = true; lsSet(k, JSON.stringify(st)); synced++;
        }}
      }}
      return {{ it, ok }};
    }});
    const score = gCnt ? Math.round(okCnt/gCnt*100) : 0;
    let hist = []; try {{ hist = JSON.parse(lsGet(HIST_KEY)||"[]"); }} catch(e){{}}
    hist.unshift({{ date: new Date().toLocaleString("zh-CN",{{hour12:false}}), score, total: sess.items.length, elapsedSec: sess.elapsedSec, synced }});
    lsSet(HIST_KEY, JSON.stringify(hist.slice(0, 20)));
    document.getElementById("resScore").textContent = score;
    document.getElementById("resAcc").textContent = score + "%";
    document.getElementById("resTime").textContent = fmtSec(sess.elapsedSec);
    document.getElementById("resSync").textContent = synced;
    document.getElementById("resList").innerHTML = rows.map((r,i) => `<div class="card-white"><strong>${{i+1}}. [Ch.0${{r.it.ch}}]</strong> ${{esc(r.it.stem)}}<div class="ans-box ${{r.ok===true?"ok":(r.ok===false?"bad":"")}}">参考答案：${{esc(r.it.answer)}} ${{esc(r.it.unit||"")}}<br>${{esc(r.it.analysis||"")}}</div></div>`).join("");
    document.getElementById("examRun").style.display="none"; document.getElementById("examRes").style.display="block"; renderHist();
  }}
  document.getElementById("btnSubmit").addEventListener("click", submit);
  document.getElementById("btnAgain").addEventListener("click", () => {{ document.getElementById("examRes").style.display="none"; document.getElementById("examSetup").style.display="block"; checkDraft(); }});
  function renderHist() {{
    let hist = []; try {{ hist = JSON.parse(lsGet(HIST_KEY)||"[]"); }} catch(e){{}}
    document.getElementById("histWrap").innerHTML = hist.length ? `<table class="hist-table"><thead><tr><th>时间</th><th>得分</th><th>题数</th><th>用时</th></tr></thead><tbody>` + hist.map(h=>`<tr><td>${{esc(h.date)}}</td><td class="serif-num"><strong>${{h.score}}</strong> 分</td><td>${{h.total}}</td><td class="serif-num">${{fmtSec(h.elapsedSec||0)}}</td></tr>`).join("") + `</tbody></table>` : `<span style="font-size:13px;color:var(--muted);">暂无历史记录。</span>`;
  }}
  document.getElementById("btnClearHist").addEventListener("click", () => {{ if (confirm("确定清空模拟考历史？")) {{ lsDel(HIST_KEY); renderHist(); }} }});
  function doPrint(mode) {{
    if (!sess) return;
    document.getElementById("printSheet").innerHTML = `<h2>Warm Folio 模拟卷（${{mode==="blank"?"空白卷":"含解析"}}）</h2>` + sess.items.map((it,i)=>`<div style="border-bottom:1px solid #ddd;padding:10px 0;"><strong>${{i+1}}.</strong> ${{esc(it.stem)}}<div class="p-ans">答案：${{esc(it.answer)}}<br>${{esc(it.analysis||"")}}</div></div>`).join("");
    document.body.className = mode==="blank" ? "print-blank" : "print-full";
    window.print();
  }}
  document.getElementById("btnPrintBlank").addEventListener("click", () => doPrint("blank"));
  document.getElementById("btnPrintBlank2").addEventListener("click", () => doPrint("blank"));
  document.getElementById("btnPrintFull").addEventListener("click", () => doPrint("full"));

  // Tab 2 Drill
  const sel = document.getElementById("genSel");
  sel.innerHTML = GENERATORS.map(g => `<option value="${{g.id}}">${{g.name}}</option>`).join("");
  let curDr = null;
  function loadDs() {{ try {{ return JSON.parse(lsGet(DRILL_KEY)||"null") || {{total:0,correct:0}}; }} catch(e) {{ return {{total:0,correct:0}}; }} }}
  function updDs() {{ const s = loadDs(); document.getElementById("drTot").textContent=s.total; document.getElementById("drOk").textContent=s.correct; document.getElementById("drAcc").textContent=s.total?Math.round(s.correct/s.total*100)+"%":"—"; }}
  function roll() {{
    const g = GEN_MAP.get(sel.value) || GENERATORS[0]; curDr = {{ g, ins: g.gen(), done: false }};
    document.getElementById("drName").textContent = g.name; document.getElementById("drStem").textContent = curDr.ins.stem;
    document.getElementById("drUnit").textContent = g.unit; document.getElementById("drIn").value = ""; document.getElementById("drFb").innerHTML = "";
    document.getElementById("drFBox").classList.remove("show"); document.getElementById("drFBox").textContent = "公式：" + g.formula;
    document.getElementById("drDBox").classList.remove("show"); document.getElementById("drDBox").textContent = "推导：" + curDr.ins.steps;
    updDs();
  }}
  function checkDr() {{
    const v = parseFloat(document.getElementById("drIn").value); if (!Number.isFinite(v)) {{ showToast("请输入数字"); return; }}
    const ok = tolOk(v, curDr.ins.answer, curDr.g.absTol, curDr.g.relTol);
    document.getElementById("drFb").innerHTML = `<div class="ans-box ${{ok?"ok":"bad"}}"><strong>${{ok?"回答正确":"再检查一下"}}</strong> · 参考答案：${{curDr.ins.answer}} ${{curDr.g.unit}}</div>`;
    if (!curDr.done) {{ curDr.done=true; const s = loadDs(); s.total++; if (ok) s.correct++; lsSet(DRILL_KEY, JSON.stringify(s)); updDs(); }}
  }}
  sel.addEventListener("change", roll);
  document.getElementById("btnNewDr").addEventListener("click", roll);
  document.getElementById("btnCheckDr").addEventListener("click", checkDr);
  document.getElementById("drIn").addEventListener("keydown", e => {{ if (e.key==="Enter") {{ e.preventDefault(); checkDr(); }} }});
  document.getElementById("btnShowF").addEventListener("click", () => document.getElementById("drFBox").classList.toggle("show"));
  document.getElementById("btnShowD").addEventListener("click", () => document.getElementById("drDBox").classList.toggle("show"));
  document.getElementById("btnResetDr").addEventListener("click", () => {{ if (confirm("确定重置变式统计？")) {{ lsDel(DRILL_KEY); updDs(); }} }});

  if ("serviceWorker" in navigator && (location.protocol==="https:" || location.hostname==="localhost" || location.hostname==="127.0.0.1")) {{
    window.addEventListener("load", () => navigator.serviceWorker.register("./sw.js").catch(() => {{}}));
  }}
  checkDraft(); renderHist(); roll();
}})();
</script>
</body>
</html>
"""


def main() -> None:
    chs, qs = load_bank()
    html = build_html(chs, qs)
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Built {OUT_HTML} ({len(html.encode('utf-8')):,} bytes) | {len(qs)} demo Qs | 5 generic generators")


if __name__ == "__main__":
    main()
