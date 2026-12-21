#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generic Markdown Question Bank Parser for Warm Folio.
Parses structured Markdown question banks into clean JSON arrays with QA checks.

Usage (single file):
  python scripts/parse_qb.py --input sample_data/sample_qb.md --output sample_data/sample_ch1.json --chapter 1

Usage (batch directory):
  python scripts/parse_qb.py --input-dir my_qb_md --out-dir parsed_qb --pattern "*.md"
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path

TYPE_NORM = {
    "单选题": "单选",
    "单选": "单选",
    "多选题": "多选",
    "多选": "多选",
    "判断题": "判断",
    "判断": "判断",
    "简答题": "简答",
    "简答": "简答",
    "计算题": "计算",
    "计算": "计算",
}

HEADER_RE = re.compile(
    r"^(?:#+\s*)?[一二三四五六七八九十]+[\.．、]\s*(单选题|多选题|判断题|简答题|计算题|单选|多选|判断|简答|计算)"
)
Q_START_RE = re.compile(r"^(\d+)\s*[\.．、]\s*(.*)$")
INLINE_TYPE_RE = re.compile(
    r"^[（(]\s*(单选题|多选题|判断题|简答题|计算题|单选|多选|判断|简答|计算)\s*[）)]\s*(.*)$"
)
OPT_LINE_RE = re.compile(r"^([A-K])\s*[\.．、]\s*(.*)$")
INLINE_OPT_SPLIT_RE = re.compile(r"(?:^|\s+)([A-K])\s*[\.．、]\s*")


def normalize_answer(qtype: str, raw_ans: str) -> str:
    s = raw_ans.strip()
    if not s:
        return ""
    if qtype == "判断":
        if "对" in s or "正确" in s or re.fullmatch(r"A", s, re.I):
            return "正确"
        if "错" in s or "错误" in s or re.fullmatch(r"B", s, re.I):
            return "错误"
        return s
    if qtype == "多选":
        letters = sorted(set(re.findall(r"[A-K]", s.upper())))
        if letters and re.fullmatch(r"[A-Ka-k、,，\s]+", s):
            return "".join(letters)
        return s
    if qtype == "单选":
        m = re.match(r"^\s*([A-K])\s*$", s, re.I)
        return m.group(1).upper() if m else s
    return s


def infer_type(explicit_type, section_type, options: dict, raw_ans: str) -> str:
    if explicit_type:
        return TYPE_NORM.get(explicit_type, explicit_type)
    if not options:
        if section_type in ("计算", "简答", "判断"):
            return section_type
        return "简答"
    if len(options) == 2:
        vals = "".join(options.values())
        if "对" in vals and "错" in vals:
            return "判断"
    if raw_ans and re.fullmatch(r"[A-Ka-k、,，\s]+", raw_ans.strip()):
        letters = re.findall(r"[A-K]", raw_ans.upper())
        if len(letters) > 1:
            return "多选"
    if section_type:
        return section_type
    return "单选"


def parse_file(path: Path, label: str = "file") -> tuple[list[dict], list[str]]:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    warnings: list[str] = []

    raw_items = []
    cur = None
    section_type = None

    for lineno, raw_line in enumerate(lines, 1):
        line = raw_line.strip()
        if not line:
            continue

        hm = HEADER_RE.match(line)
        if hm:
            section_type = TYPE_NORM.get(hm.group(1), hm.group(1))
            continue

        qm = Q_START_RE.match(line)
        if qm:
            if cur is not None:
                raw_items.append(cur)
            cur = {
                "id": int(qm.group(1)),
                "section_type": section_type,
                "start_line": lineno,
                "first_rest": qm.group(2).strip(),
                "body_lines": [],
            }
            continue

        if cur is None:
            warnings.append(f"{label} L{lineno}: leading line before Q1: {line[:60]}")
            continue

        cur["body_lines"].append((lineno, line))

    if cur is not None:
        raw_items.append(cur)

    parsed: list[dict] = []
    for item in raw_items:
        qid = item["id"]
        first = item["first_rest"]
        explicit_type = None
        tm = INLINE_TYPE_RE.match(first)
        if tm:
            explicit_type = tm.group(1)
            first = tm.group(2).strip()

        stem_lines = [first] if first else []
        options: dict[str, str] = {}
        ans_lines: list[str] = []
        ana_lines: list[str] = []
        mode = "stem"
        raw_block_text = item["first_rest"] + "\n" + "\n".join(l for _, l in item["body_lines"])

        for lineno, line in item["body_lines"]:
            if line.startswith("【答案】"):
                mode = "answer"
                rest = line[len("【答案】"):].strip()
                if rest:
                    ans_lines.append(rest)
                continue
            if line.startswith("【解析】"):
                mode = "analysis"
                rest = line[len("【解析】"):].strip()
                if rest:
                    ana_lines.append(rest)
                continue

            if mode == "answer":
                ans_lines.append(line)
                continue
            if mode == "analysis":
                ana_lines.append(line)
                continue

            om = OPT_LINE_RE.match(line)
            if om:
                key, val = om.group(1), om.group(2).strip()
                if re.search(r"\s+[B-K]\s*[\.．、]", val):
                    parts = INLINE_OPT_SPLIT_RE.split(line)
                    if len(parts) >= 5 and len(parts) % 2 == 1:
                        for idx in range(1, len(parts), 2):
                            options[parts[idx]] = parts[idx + 1].strip()
                    else:
                        options[key] = val
                else:
                    options[key] = val
                mode = "options"
                continue

            if mode == "options":
                if options:
                    last_key = list(options.keys())[-1]
                    options[last_key] = (options[last_key] + " " + line).strip()
                    warnings.append(f"{label} L{lineno} (Q{qid}): continued option {last_key}")
                else:
                    stem_lines.append(line)
            else:
                stem_lines.append(line)

        raw_ans = "\n".join(ans_lines).strip()
        raw_ana = "\n".join(ana_lines).strip()
        qtype = infer_type(explicit_type, item["section_type"], options, raw_ans)
        norm_ans = normalize_answer(qtype, raw_ans)
        is_rev = "【修订】" in raw_block_text

        parsed.append({
            "id": qid,
            "type": qtype,
            "stem": "\n".join(stem_lines).strip(),
            "options": options,
            "answer": norm_ans,
            "analysis": raw_ana,
            "is_revised": is_rev,
        })

    return parsed, warnings


def print_summary(label: str, items: list[dict], warnings: list[str]) -> None:
    t_cnt = Counter(x["type"] for x in items)
    t_str = " / ".join(f"{k}:{t_cnt[k]}" for k in ("单选", "多选", "判断", "简答", "计算") if t_cnt.get(k))
    rev_q = sum(1 for x in items if x["is_revised"])
    rev_tags = sum((x["stem"] + x["answer"] + x["analysis"]).count("【修订】") for x in items)
    missing_ans = [x["id"] for x in items if not x["answer"]]
    missing_ana = [x["id"] for x in items if not x["analysis"]]
    print(f"[{label}] {len(items)} Qs | revised: {rev_q} Qs / {rev_tags} tags | {t_str}")
    if missing_ans:
        print(f"  WARN missing answer: {missing_ans}")
    if missing_ana:
        print(f"  WARN missing analysis: {missing_ana}")
    for w in warnings:
        print(f"  WARN {w}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Parse Markdown question banks into JSON.")
    ap.add_argument("--input", type=Path, help="Single input Markdown file")
    ap.add_argument("--output", type=Path, help="Output JSON file (with --input)")
    ap.add_argument("--chapter", default="1", help="Chapter label for summary logs")
    ap.add_argument("--input-dir", type=Path, help="Directory of Markdown files (batch mode)")
    ap.add_argument("--out-dir", type=Path, help="Output directory (batch mode)")
    ap.add_argument("--pattern", default="*.md", help="Glob pattern for batch mode (default: *.md)")
    args = ap.parse_args()

    if args.input:
        out_path = args.output or args.input.with_suffix(".json")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        items, warns = parse_file(args.input, label=f"Ch{args.chapter}")
        out_path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
        print_summary(f"Ch{args.chapter} -> {out_path.name}", items, warns)
        return

    if args.input_dir:
        out_dir = args.out_dir or (args.input_dir / "parsed_qb")
        out_dir.mkdir(parents=True, exist_ok=True)
        files = sorted(args.input_dir.glob(args.pattern))
        if not files:
            raise SystemExit(f"No files matched {args.pattern} in {args.input_dir}")
        for idx, src in enumerate(files, 1):
            items, warns = parse_file(src, label=src.name)
            dst = out_dir / f"ch{idx}.json"
            dst.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
            print_summary(f"{src.name} -> {dst.name}", items, warns)
        return

    ap.error("Provide either --input or --input-dir.")


if __name__ == "__main__":
    main()
