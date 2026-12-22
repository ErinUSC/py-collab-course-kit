#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pyp-p5-eval 辅助脚本：从 P4-项目档案.html 中提取 pyp-archive-meta / pyp-evidence 两段 JSON，
做基础完整性校验，并打印一份摘要（供评审 skill 与评审小站复用）。

用法:
  python parse_archive.py <档案.html> [--json]
  python parse_archive.py <档案.html> --out <目录>   # 另存 meta.json / evidence.json 到目录

退出码: 0 = 成功解析且无致命错误; 2 = 无法解析（缺 JSON 段或 JSON 非法）
"""
import argparse
import json
import os
import re
import sys

EVIDENCE_ID = "pyp-evidence"
META_ID = "pyp-archive-meta"
PRODUCT_ID = "pyp-product-v02"
SCHEMA = "pyp-evidence-v1"


def extract_block(html: str, block_id: str):
    pat = r'<script\b[^>]*\bid\s*=\s*["\']' + re.escape(block_id) + r'["\'][^>]*>(.*?)</script>'
    m = re.search(pat, html, re.S | re.I)
    if not m:
        return None
    raw = m.group(1).strip()
    try:
        return json.loads(raw)
    except Exception as exc:  # noqa: BLE001
        raise ValueError("%s JSON 解析失败: %s" % (block_id, exc)) from exc


def has_block(html: str, block_id: str) -> bool:
    pat = r'<script\b[^>]*\bid\s*=\s*["\']' + re.escape(block_id) + r'["\'][^>]*>'
    return re.search(pat, html, re.S | re.I) is not None


def deep_get(obj, path, default=None):
    cur = obj
    for key in path.split("."):
        if isinstance(cur, dict) and key in cur:
            cur = cur[key]
        else:
            return default
    return cur


def check(ev: dict, html: str):
    """返回 (errors, warnings)。errors 为致命缺件，warnings 为可评但需注意的缺陷。"""
    errors, warnings = [], []
    if ev.get("schema") != SCHEMA:
        errors.append("evidence.schema 不是 %s" % SCHEMA)
    for key in ("student.name", "student.student_id", "project.name"):
        val = deep_get(ev, key)
        if not str(val or "").strip():
            errors.append("缺少必填字段 %s" % key)

    p1 = ev.get("P1") or {}
    p2 = ev.get("P2") or {}
    p3 = ev.get("P3") or {}
    p4 = ev.get("P4") or {}

    if not p1.get("statement_final"):
        errors.append("P1.statement_final 为空")
    if not p1.get("statement_human_written"):
        warnings.append("P1.statement_human_written 不为 true（问题陈述可能未由人改写）")
    if len(p1.get("candidates") or []) < 10:
        warnings.append("P1 候选问题不足 10 条（实际 %d）" % len(p1.get("candidates") or []))
    if not p1.get("chosen") or not (p1.get("chosen") or {}).get("reason"):
        warnings.append("P1 缺少人写的选定理由")

    co = p2.get("co_creation") or []
    if len(co) < 2:
        warnings.append("P2 共创少于 2 轮（实际 %d）" % len(co))
    if len(p2.get("features") or []) != 3:
        warnings.append("P2 核心功能不是 3 个（实际 %d）" % len(p2.get("features") or []))
    if not p2.get("build_prompt"):
        warnings.append("P2 缺少 build_prompt")
    dp = p2.get("data_plan") or {}
    if not (dp.get("sources") or []):
        warnings.append("P2 数据方案缺少数据来源（data_plan.sources）")
    if not (dp.get("cleaning") or []):
        warnings.append("P2 数据方案缺少清洗步骤（data_plan.cleaning）")
    if not (p2.get("analysis_plan") or []):
        warnings.append("P2 缺少分析方案（analysis_plan）")

    if len(p3.get("ai_tests") or []) < 5:
        warnings.append("P3 AI 模拟测试不足 5 组（实际 %d）" % len(p3.get("ai_tests") or []))
    if len(p3.get("human_tests") or []) < 2:
        warnings.append("P3 人测试不足 2 条（实际 %d）" % len(p3.get("human_tests") or []))
    rc = p3.get("run_checks") or []
    if not rc:
        warnings.append("P3 缺少运行与数据质量检查（run_checks）")
    elif not any(c.get("passed") for c in rc):
        warnings.append("P3 运行与数据质量检查没有任何一项通过")
    v1 = p3.get("v0_1") or {}
    v2 = p3.get("v0_2") or {}
    if not (v1.get("dir") or v1.get("file")) or not (v2.get("dir") or v2.get("file")):
        warnings.append("P3 缺少 v0_1 / v0_2 快照记录")
    dec = p3.get("decisions") or []
    if not dec:
        warnings.append("P3 缺少改/不改决策")
    if dec and not any((d.get("decision") == "改") for d in dec):
        warnings.append("P3 没有任何进入“改”的决策")
    if not (p3.get("changes") or []):
        warnings.append("P3 缺少发现→改动对照表")

    if not (p4.get("method") or "").strip():
        warnings.append("P4 缺少方法")
    ff = p4.get("four_f") or {}
    for k in ("facts", "feelings", "findings", "future"):
        if not (ff.get(k) or "").strip():
            warnings.append("P4 4F 缺维度：%s" % k)
    if not has_block(html, PRODUCT_ID):
        warnings.append("档案中未找到 %s（最终成果预览缺失）" % PRODUCT_ID)
    if not has_block(html, META_ID):
        warnings.append("档案中未找到 %s" % META_ID)
    return errors, warnings


def summary(meta: dict, ev: dict, html: str, size: int):
    p1, p2, p3, p4 = (ev.get(k) or {} for k in ("P1", "P2", "P3", "P4"))
    student = ev.get("student") or {}
    project = ev.get("project") or {}
    rc = p3.get("run_checks") or []
    dp = p2.get("data_plan") or {}
    lines = [
        "文件大小: %d 字节 (%.2f MB)" % (size, size / 1024.0 / 1024.0),
        "学生: %s / %s / %s" % (student.get("name", ""), student.get("student_id", ""), student.get("class", "")),
        "项目: %s [%s] %s" % (project.get("name", ""), project.get("form", ""), project.get("one_liner", "")),
        "时间线: " + json.dumps(ev.get("timeline") or {}, ensure_ascii=False),
        "P1: 候选 %d 条 | 圈选 %s | 定稿陈述: %s" % (
            len(p1.get("candidates") or []), p1.get("circled"), (p1.get("statement_final") or "")[:40]),
        "P2: 候选 %d 个 | 功能 %d 个 | 共创 %d 轮 | 人改写 %d 条 | 数据来源 %d 条 | 分析项 %d 条" % (
            len(p2.get("candidates") or []), len(p2.get("features") or []),
            len(p2.get("co_creation") or []), len(p2.get("human_edits") or []),
            len(dp.get("sources") or []), len(p2.get("analysis_plan") or [])),
        "P3: AI测试 %d 组 | 人测试 %d 条 | 运行检查 %d 条(通过 %d) | 决策 %d 条(改 %d) | 改动 %d 条(已核对 %d) | 回归 %d 条" % (
            len(p3.get("ai_tests") or []), len(p3.get("human_tests") or []),
            len(rc), sum(1 for c in rc if c.get("passed")),
            len(p3.get("decisions") or []),
            sum(1 for d in (p3.get("decisions") or []) if d.get("decision") == "改"),
            len(p3.get("changes") or []),
            sum(1 for c in (p3.get("changes") or []) if c.get("verified")),
            len(p3.get("regression") or [])),
        "P4: 方法 %d 字 | 4F 四维齐备: %s" % (
            len((p4.get("method") or "")),
            all((p4.get("four_f") or {}).get(k) for k in ("facts", "feelings", "findings", "future"))),
    ]
    if meta:
        lines.insert(1, "meta.schema: %s" % meta.get("schema", ""))
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="提取并校验 P4 项目档案内嵌 JSON")
    ap.add_argument("archive", help="P4-项目档案.html 路径")
    ap.add_argument("--out", help="把 meta.json / evidence.json 另存到该目录")
    ap.add_argument("--json", action="store_true", help="以 JSON 输出摘要")
    args = ap.parse_args()

    with open(args.archive, "r", encoding="utf-8", errors="replace") as f:
        html = f.read()
    size = os.path.getsize(args.archive)

    try:
        meta = extract_block(html, META_ID)
        ev = extract_block(html, EVIDENCE_ID)
    except ValueError as exc:
        print("[无法解析] %s" % exc)
        return 2
    if not ev:
        print("[无法解析] 缺少 %s 段" % EVIDENCE_ID)
        return 2

    errors, warnings = check(ev, html)
    if args.out:
        os.makedirs(args.out, exist_ok=True)
        with open(os.path.join(args.out, "meta.json"), "w", encoding="utf-8") as f:
            json.dump(meta or {}, f, ensure_ascii=False, indent=2)
        with open(os.path.join(args.out, "evidence.json"), "w", encoding="utf-8") as f:
            json.dump(ev, f, ensure_ascii=False, indent=2)

    result = {
        "archive": os.path.abspath(args.archive),
        "size_bytes": size,
        "meta": meta,
        "summary": summary(meta, ev, html, size),
        "errors": errors,
        "warnings": warnings,
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(result["summary"])
        print("致命缺件 (errors): %s" % ("无" if not errors else ""))
        for e in errors:
            print("  - " + e)
        print("需注意 (warnings): %s" % ("无" if not warnings else ""))
        for w in warnings:
            print("  - " + w)
    return 0 if not errors else 2


if __name__ == "__main__":
    sys.exit(main())
