#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Python 真实项目 · 课程评审小站（零第三方依赖，Python 3.9+ 标准库）

功能：
  学生端  学号+姓名+班级登录 → 上传 P4-项目档案.html → 服务端解析内嵌 evidence →
          调用 OpenAI 兼容模型按课程 rubric 打分（五维各 20 分）→ 即时显示评分卡（可重交、保留版本）
  教师端  口令登录 → 按班级看列表与统计 → 查看任一学生报告 → 人工复核改分 → 导出班级成绩 CSV

启动：
  cp .env.example .env   # 填 LLM_API_KEY、TEACHER_KEY 等
  python app.py
"""
import base64
import csv
import hashlib
import hmac
import io
import json
import os
import re
import secrets
import sqlite3
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from html import escape as esc
from html.parser import HTMLParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, urlparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CST = timezone(timedelta(hours=8))

DIMS = [
    ("O1", "选择与判断", "选题、选技术路线、改不改的理由"),
    ("O2", "贡献与共创", "你的点子、你的话、你的改动"),
    ("O3", "成果完整可用", "四份成果齐全 + 程序跑得通、结论有据"),
    ("O4", "证据与迭代", "V0.1 → 测试 → 改动 → V0.2 有据可查"),
    ("R", "反思", "阶段 3 问 + 4F 结课反思"),
]
DIM_KEYS = [d[0] for d in DIMS]
FORM_LABELS = {"data_analysis": "数据分析与可视化", "tool": "自动化小工具", "model": "预测与分类小模型"}


def form_label(v):
    v = str(v or "").strip()
    return FORM_LABELS.get(v, v)
MAX_UPLOAD = 8 * 1024 * 1024


# --------------------------------------------------------------------------
# 配置
# --------------------------------------------------------------------------
def load_dotenv(path):
    if not os.path.exists(path):
        return
    with io.open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k, v = k.strip(), v.strip().strip('"').strip("'")
            if k and k not in os.environ:
                os.environ[k] = v


load_dotenv(os.path.join(BASE_DIR, ".env"))


def env(name, default=""):
    return os.environ.get(name, default).strip()


CFG = {
    "HOST": env("HOST", "0.0.0.0"),
    "PORT": int(env("PORT", "8766") or "8766"),
    "DATA_DIR": env("DATA_DIR", os.path.join(BASE_DIR, "data")),
    "COURSE_NAME": env("COURSE_NAME", "Python语言程序设计"),
    "COURSE_ORG": env("COURSE_ORG", "《Python语言程序设计》课程组"),
    "PASS_LINE": float(env("PASS_LINE", "60") or "60"),
    "TEACHER_KEY": env("TEACHER_KEY", "change-me-please"),
    "LLM_BASE_URL": env("LLM_BASE_URL", "https://api.deepseek.com/v1"),
    "LLM_API_KEY": env("LLM_API_KEY", ""),
    "LLM_MODEL": env("LLM_MODEL", "deepseek-chat"),
    "LLM_TIMEOUT": int(env("LLM_TIMEOUT", "180") or "180"),
    "LLM_JSON_MODE": env("LLM_JSON_MODE", "1") not in ("0", "false", "no"),
    "DEMO_MODE": env("DEMO_MODE", "") in ("1", "true", "yes"),
    "REPO_URL": env("REPO_URL", "https://github.com/ErinUSC/py-collab-course-kit"),
}
DATA_DIR = CFG["DATA_DIR"]
UPLOAD_DIR = os.path.join(DATA_DIR, "uploads")
DB_PATH = os.path.join(DATA_DIR, "review.db")
PROMPT_PATH = os.path.join(BASE_DIR, "system_prompt.txt")


def _secret():
    os.makedirs(DATA_DIR, exist_ok=True)
    p = os.path.join(DATA_DIR, ".secret")
    if os.path.exists(p):
        with io.open(p, "r", encoding="utf-8") as f:
            s = f.read().strip()
        if s:
            return s
    s = secrets.token_hex(32)
    with io.open(p, "w", encoding="utf-8") as f:
        f.write(s)
    return s


SECRET = _secret().encode("utf-8")


def now_iso():
    return datetime.now(CST).strftime("%Y-%m-%dT%H:%M:%S+08:00")


def now_text():
    return datetime.now(CST).strftime("%Y-%m-%d %H:%M")


# --------------------------------------------------------------------------
# 数据库
# --------------------------------------------------------------------------
def db():
    conn = sqlite3.connect(DB_PATH, timeout=30)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    conn = db()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS submissions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                name TEXT NOT NULL,
                class_name TEXT NOT NULL,
                project_name TEXT DEFAULT '',
                form TEXT DEFAULT '',
                filename TEXT DEFAULT '',
                size_bytes INTEGER DEFAULT 0,
                version INTEGER NOT NULL,
                status TEXT NOT NULL,
                scores_json TEXT DEFAULT '{}',
                total REAL,
                passed INTEGER,
                flags_json TEXT DEFAULT '[]',
                error TEXT DEFAULT '',
                override_json TEXT DEFAULT '{}',
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_sub_student ON submissions(student_id, version)")
        conn.commit()
    finally:
        conn.close()


# --------------------------------------------------------------------------
# 会话（HMAC 签名 cookie）
# --------------------------------------------------------------------------
def sign(text):
    return base64.urlsafe_b64encode(text.encode("utf-8")).decode("ascii").rstrip("=") + "." + \
        hmac.new(SECRET, text.encode("utf-8"), hashlib.sha256).hexdigest()[:32]


def unsign(token):
    if not token or "." not in token:
        return None
    body, sig = token.rsplit(".", 1)
    try:
        pad = "=" * (-len(body) % 4)
        text = base64.urlsafe_b64decode(body + pad).decode("utf-8")
    except Exception:
        return None
    expect = hmac.new(SECRET, text.encode("utf-8"), hashlib.sha256).hexdigest()[:32]
    if not hmac.compare_digest(expect, sig):
        return None
    return text


def make_student_token(sid, name, cls):
    return sign(json.dumps({"sid": sid, "name": name, "cls": cls}, ensure_ascii=False))


def parse_student_token(token):
    text = unsign(token)
    if not text:
        return None
    try:
        v = json.loads(text)
        if v.get("sid") and v.get("name"):
            return v
    except Exception:
        return None
    return None


def make_teacher_token():
    return sign("teacher:" + secrets.token_hex(8))


def is_teacher(token):
    text = unsign(token)
    return bool(text and text.startswith("teacher:"))


# --------------------------------------------------------------------------
# 档案解析
# --------------------------------------------------------------------------
def extract_json_block(html_text, block_id):
    pat = r'<script\b[^>]*\bid\s*=\s*["\']' + re.escape(block_id) + r'["\'][^>]*>(.*?)</script>'
    m = re.search(pat, html_text, re.S | re.I)
    if not m:
        return None, "未找到 %s 段" % block_id
    raw = m.group(1).strip()
    try:
        obj = json.loads(raw)
    except Exception as exc:  # noqa: BLE001
        return None, "%s JSON 解析失败：%s" % (block_id, str(exc)[:120])
    if not isinstance(obj, dict):
        return None, "%s 不是 JSON 对象" % block_id
    return obj, ""


def has_block(html_text, block_id):
    pat = r'<script\b[^>]*\bid\s*=\s*["\']' + re.escape(block_id) + r'["\'][^>]*>'
    return re.search(pat, html_text, re.S | re.I) is not None


class _Text(HTMLParser):
    BLOCK = {"p", "div", "section", "article", "li", "tr", "table", "br", "hr", "h1", "h2", "h3", "h4", "h5", "dt", "dd", "blockquote", "pre"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self.skip += 1
        elif tag in self.BLOCK:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript") and self.skip > 0:
            self.skip -= 1
        elif tag in self.BLOCK:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def clip_middle(text, limit):
    """过长文本保留头尾（档案末尾是 P4 方法与 4F 反思，不能截掉）。"""
    if len(text) <= limit:
        return text
    head = int(limit * 0.65)
    tail = limit - head
    return text[:head] + "\n……（中间部分过长，已省略约 %d 字）……\n" % (len(text) - limit) + text[-tail:]


def html_to_text(html_text, limit=120000):
    p = _Text()
    try:
        p.feed(html_text)
    except Exception:  # noqa: BLE001
        pass
    text = "".join(p.parts)
    lines = [re.sub(r"[ \t\u3000]+", " ", ln).strip() for ln in text.splitlines()]
    lines = [ln for ln in lines if ln]
    out = "\n".join(lines)
    return clip_middle(out, limit)


def summary_stats(ev):
    p1 = ev.get("P1") or {}
    p2 = ev.get("P2") or {}
    p3 = ev.get("P3") or {}
    p4 = ev.get("P4") or {}
    ff = p4.get("four_f") or {}
    return {
        "p1_candidates": len(p1.get("candidates") or []),
        "p1_has_reason": bool((p1.get("chosen") or {}).get("reason")),
        "p1_human_written": bool(p1.get("statement_human_written")),
        "p2_candidates": len(p2.get("candidates") or []),
        "p2_co_rounds": len(p2.get("co_creation") or []),
        "p2_features": len(p2.get("features") or []),
        "p2_human_edits": len(p2.get("human_edits") or []),
        "p3_ai_tests": len(p3.get("ai_tests") or []),
        "p3_human_tests": len(p3.get("human_tests") or []),
        "p3_decisions": len(p3.get("decisions") or []),
        "p3_changes": len(p3.get("changes") or []),
        "p3_verified": sum(1 for c in (p3.get("changes") or []) if c.get("verified")),
        "p3_regression": len(p3.get("regression") or []),
        "p4_method_len": len((p4.get("method") or "").strip()),
        "p4_4f_ok": all(bool((ff.get(k) or "").strip()) for k in ("facts", "feelings", "findings", "future")),
    }


def validate_evidence(ev, html_text):
    """返回缺件/警告列表（用于提示，不阻断评分；致命问题单独返回）。"""
    errors, warnings = [], []
    if ev.get("schema") != "pyp-evidence-v1":
        errors.append("evidence.schema 不是 pyp-evidence-v1")
    for path, label in ((("student", "name"), "student.name"), (("student", "student_id"), "student.student_id"),
                        (("project", "name"), "project.name")):
        cur = ev
        for k in path:
            cur = cur.get(k) if isinstance(cur, dict) else None
        if not str(cur or "").strip():
            errors.append("缺少必填字段 " + label)
    st = summary_stats(ev)
    if not (ev.get("P1") or {}).get("statement_final"):
        errors.append("P1.statement_final 为空")
    if not st["p1_human_written"]:
        warnings.append("问题陈述可能未由人改写")
    if st["p1_candidates"] < 10:
        warnings.append("P1 候选问题不足 10 条（%d）" % st["p1_candidates"])
    if st["p2_co_rounds"] < 2:
        warnings.append("P2 共创少于 2 轮（%d）" % st["p2_co_rounds"])
    if st["p2_features"] != 3:
        warnings.append("P2 核心功能不是 3 个（%d）" % st["p2_features"])
    if st["p3_ai_tests"] < 5:
        warnings.append("P3 AI 模拟测试不足 5 组（%d）" % st["p3_ai_tests"])
    if st["p3_human_tests"] < 2:
        warnings.append("P3 真实测试不足 2 条（%d）" % st["p3_human_tests"])
    dp = (ev.get("P2") or {}).get("data_plan") or {}
    if not (dp.get("sources") or []):
        warnings.append("P2 数据方案缺少数据来源")
    if not (dp.get("cleaning") or []):
        warnings.append("P2 数据方案缺少清洗步骤")
    if not ((ev.get("P2") or {}).get("analysis_plan") or []):
        warnings.append("P2 缺少分析方案")
    if not ((ev.get("P3") or {}).get("run_checks") or []):
        warnings.append("P3 缺少运行与数据质量检查")
    if not has_block(html_text, "pyp-product-v02"):
        warnings.append("档案里没有最终产品预览（pyp-product-v02 缺失）")
    if not st["p4_4f_ok"]:
        warnings.append("4F 反思不齐全")
    return errors, warnings


# --------------------------------------------------------------------------
# 打分：模型调用 / 演示模式
# --------------------------------------------------------------------------
def load_system_prompt():
    if os.path.exists(PROMPT_PATH):
        with io.open(PROMPT_PATH, "r", encoding="utf-8") as f:
            return f.read().strip()
    return ("你是《Python语言程序设计》课程的 Python 真实项目评审员（高等教育出版社《智能时代的Python程序设计》教材配套资源）。按五维各 20 分（O1 选择与判断 / O2 贡献与共创 / "
            "O3 成果完整可用 / O4 证据与迭代 / R 反思）评分，每维给出 score、note、evidence（逐字引用档案原文），"
            "并输出 strengths、improvements、ai_trace、flags、summary。只输出 JSON。")


def _http_post_json(url, payload, headers, timeout):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def call_llm(archive_text, evidence):
    base = CFG["LLM_BASE_URL"].rstrip("/")
    url = base + "/chat/completions"
    ev_json = json.dumps(evidence, ensure_ascii=False)
    if len(ev_json) > 60000:
        ev_json = ev_json[:45000] + "\n……（evidence 过长，中间省略）……\n" + ev_json[-15000:]
    user_msg = ("请评审下面这份《项目档案》。\n\n=== 档案正文（由 HTML 去除标签后的文本） ===\n"
                + archive_text + "\n\n=== evidence JSON ===\n"
                + ev_json)
    payload = {
        "model": CFG["LLM_MODEL"],
        "messages": [{"role": "system", "content": load_system_prompt()},
                     {"role": "user", "content": user_msg}],
        "temperature": 0.1,
    }
    if CFG["LLM_JSON_MODE"]:
        payload["response_format"] = {"type": "json_object"}
    headers = {"Content-Type": "application/json", "Authorization": "Bearer " + CFG["LLM_API_KEY"]}
    try:
        data = _http_post_json(url, payload, headers, CFG["LLM_TIMEOUT"])
    except urllib.error.HTTPError as exc:
        body = ""
        try:
            body = exc.read().decode("utf-8", "replace")[:300]
        except Exception:  # noqa: BLE001
            pass
        if CFG["LLM_JSON_MODE"] and exc.code == 400 and "response_format" in (body or ""):
            payload.pop("response_format", None)
            data = _http_post_json(url, payload, headers, CFG["LLM_TIMEOUT"])
        else:
            raise RuntimeError("模型接口返回 %s：%s" % (exc.code, body or exc.reason))
    try:
        return data["choices"][0]["message"]["content"]
    except Exception as exc:  # noqa: BLE001
        raise RuntimeError("模型返回格式异常：%s" % str(exc)[:120])


def parse_model_json(text):
    if isinstance(text, dict):
        return text
    s = (text or "").strip()
    if s.startswith("```"):
        s = re.sub(r"^```[a-zA-Z]*\s*", "", s)
        s = re.sub(r"\s*```$", "", s)
    try:
        return json.loads(s)
    except Exception:
        pass
    i, j = s.find("{"), s.rfind("}")
    if i >= 0 and j > i:
        return json.loads(s[i:j + 1])
    raise ValueError("模型输出不是合法 JSON")


def _as_list(v):
    if isinstance(v, list):
        return [str(x).strip() for x in v if str(x).strip()]
    if isinstance(v, str) and v.strip():
        return [v.strip()]
    return []


def normalize_result(raw):
    """把模型/演示的输出整理成统一结构，并由代码计算 total / passed / flags。"""
    if not isinstance(raw, dict):
        raise ValueError("评分结果不是 JSON 对象")
    dims = {}
    for k in DIM_KEYS:
        d = raw.get(k)
        if not isinstance(d, dict):
            raise ValueError("缺少维度 " + k)
        try:
            sc = float(d.get("score"))
        except Exception as exc:  # noqa: BLE001
            raise ValueError("维度 %s 的 score 不是数字" % k) from exc
        sc = max(0.0, min(20.0, sc))
        dims[k] = {
            "score": round(sc * 2) / 2.0,
            "note": str(d.get("note") or "").strip()[:200],
            "evidence": _as_list(d.get("evidence"))[:3] or ["档案中未见相关记录"],
        }
    total = int(round(sum(dims[k]["score"] for k in DIM_KEYS)))
    passed = total >= CFG["PASS_LINE"]
    flags = _as_list(raw.get("flags"))
    if dims["O3"]["score"] < 12 and "未达验收" not in flags:
        flags.insert(0, "未达验收")
    trace_in = raw.get("ai_trace") if isinstance(raw.get("ai_trace"), dict) else {}
    ai_trace = {
        "flag": bool(trace_in.get("flag")),
        "note": str(trace_in.get("note") or "").strip()[:200],
        "evidence": _as_list(trace_in.get("evidence"))[:2],
    }
    return {
        "dims": dims,
        "total": total,
        "passed": passed,
        "strengths": _as_list(raw.get("strengths"))[:3],
        "improvements": _as_list(raw.get("improvements"))[: (3 if not passed else 2)],
        "ai_trace": ai_trace,
        "flags": flags,
        "summary": str(raw.get("summary") or "").strip()[:300],
        "demo": bool(raw.get("demo")),
    }


def demo_score(ev, html_text):
    """演示评分：不调用模型，按证据完备度给分，仅用于本地试跑界面与流程。"""
    st = summary_stats(ev)
    p1, p2, p3, p4 = (ev.get(k) or {} for k in ("P1", "P2", "P3", "P4"))

    def clip(x):
        return max(0.0, min(20.0, round(x * 2) / 2.0))

    o1 = 5 + (3 if st["p1_has_reason"] else 0) + (3 if len((p1.get("chosen") or {}).get("reason") or "") >= 20 else 0) \
        + (2 if (p2.get("selected") or {}).get("reason") else 0) + (2 if st["p3_decisions"] >= 3 else 0) \
        + (2 if any(len(d.get("why") or "") >= 10 for d in (p3.get("decisions") or [])) else 0)
    o2 = 6 + (3 if st["p1_human_written"] else 0) + (2 if st["p2_co_rounds"] >= 2 else 0) \
        + (2 if st["p2_human_edits"] >= 2 else 0) + (2 if st["p2_features"] == 3 else 0) \
        + (2 if len(p1.get("statement_final") or "") >= 15 else 0)
    complete = sum(1 for f in ("P1", "P2", "P3", "P4") if ev.get(f))
    dp = p2.get("data_plan") or {}
    run_ok = sum(1 for c in (p3.get("run_checks") or []) if c.get("passed"))
    o3 = 4 + (2 if complete == 4 else 0) + (4 if has_block(html_text, "pyp-product-v02") else 0) \
        + (4 if st["p4_4f_ok"] else 0) + (2 if st["p3_regression"] >= 2 else 0) + (2 if st["p2_features"] == 3 else 0) \
        + (2 if (dp.get("sources") and dp.get("cleaning") and p2.get("analysis_plan")) else 0)
    o4 = 5 + (2 if st["p3_ai_tests"] >= 5 else 0) + (3 if st["p3_human_tests"] >= 2 else 0) \
        + (3 if st["p3_changes"] >= 2 and st["p3_verified"] == st["p3_changes"] else (1 if st["p3_changes"] >= 1 else 0)) \
        + (3 if st["p3_regression"] >= 2 else 0) + (2 if st["p3_decisions"] >= 3 else 0) \
        + (3 if run_ok >= 2 else (1 if run_ok >= 1 else 0))
    refl = p1.get("reflection") or []
    refl_ok = sum(1 for r in refl if len((r.get("a") or "").strip()) >= 8)
    o4f = sum(2 for k in ("facts", "feelings", "findings", "future") if len(((p4.get("four_f") or {}).get(k) or "").strip()) >= 12)
    r = 2 + (3 if refl_ok >= 3 else (1 if refl_ok >= 1 else 0)) * 2 + o4f
    if len((p4.get("method") or "").strip()) >= 30:
        r += 1
    dims = {
        "O1": {"score": clip(o1), "note": "演示评分：按选题/方案/决策理由的完备度估算。",
               "evidence": [("选定理由：" + ((p1.get("chosen") or {}).get("reason") or "（缺）"))[:120]]},
        "O2": {"score": clip(o2), "note": "演示评分：按问题陈述改写、共创轮次、改写痕迹估算。",
               "evidence": [("问题陈述定稿：" + (p1.get("statement_final") or "（缺）"))[:120]]},
        "O3": {"score": clip(o3), "note": "演示评分：按四份成果、产品预览、4F 是否齐全估算。",
               "evidence": [("P4 方法：" + ((p4.get("method") or "（缺）")[:120]))]},
        "O4": {"score": clip(o4), "note": "演示评分：按测试条数、决策与改动核对、回归清单估算。",
               "evidence": [("P3 改动：" + str(st["p3_changes"]) + " 条，已核对 " + str(st["p3_verified"]) + " 条")]},
        "R": {"score": clip(r), "note": "演示评分：按阶段反思回答与 4F 四维完整度估算。",
              "evidence": [("P4 4F 齐全：" + ("是" if st["p4_4f_ok"] else "否"))]},
    }
    return normalize_result({
        "O1": dims["O1"], "O2": dims["O2"], "O3": dims["O3"], "O4": dims["O4"], "R": dims["R"],
        "strengths": ["演示模式：未调用大模型，分数只反映证据完备度，仅用于界面与流程试跑。"],
        "improvements": ["在生产环境配置 LLM_API_KEY 后重跑，得到真实评语与原文证据。"],
        "ai_trace": {"flag": False, "note": "", "evidence": []},
        "flags": [], "summary": "演示评分（DEMO_MODE=1）。", "demo": True,
    })


def grade_archive(html_text):
    """返回 (result_dict, error_str)。"""
    evidence, err = extract_json_block(html_text, "pyp-evidence")
    if err:
        return None, "档案解析失败：" + err
    if evidence.get("schema") != "pyp-evidence-v1":
        return None, "档案解析失败：pyp-evidence 的 schema 不是 pyp-evidence-v1"
    for path, label in ((("student", "name"), "姓名"), (("student", "student_id"), "学号"), (("project", "name"), "项目名")):
        cur = evidence
        for k in path:
            cur = cur.get(k) if isinstance(cur, dict) else None
        if not str(cur or "").strip():
            return None, "档案缺少必填信息：" + label
    if CFG["DEMO_MODE"] or not CFG["LLM_API_KEY"]:
        return demo_score(evidence, html_text), ""
    text = html_to_text(html_text)
    last_err = None
    for attempt in range(2):
        try:
            content = call_llm(text, evidence)
            raw = parse_model_json(content)
            return normalize_result(raw), ""
        except Exception as exc:  # noqa: BLE001
            last_err = exc
            time.sleep(1.0 + attempt)
    return None, "打分失败：" + str(last_err)[:200]


# --------------------------------------------------------------------------
# 读取与有效分
# --------------------------------------------------------------------------
def effective_result(row):
    raw = json.loads(row["scores_json"] or "{}")
    ov = json.loads(row["override_json"] or "{}")
    dims = {}
    for k in DIM_KEYS:
        d = dict((raw.get("dims") or {}).get(k) or {"score": 0, "note": "", "evidence": []})
        s = ov.get(k)
        if isinstance(s, (int, float)) and 0 <= float(s) <= 20:
            d["score"] = round(float(s) * 2) / 2.0
            if (ov.get("reason") or "").strip():
                d["note"] = (d.get("note") or "") + "（教师复核改为 %.1f 分：%s）" % (d["score"], ov.get("reason").strip()[:80])
        dims[k] = d
    total = int(round(sum(float(dims[k]["score"]) for k in DIM_KEYS)))
    passed = total >= CFG["PASS_LINE"]
    flags = [f for f in (raw.get("flags") or []) if f != "未达验收"]
    if float(dims["O3"]["score"]) < 12:
        flags.insert(0, "未达验收")
    return {
        "dims": dims,
        "total": total,
        "passed": passed,
        "strengths": raw.get("strengths") or [],
        "improvements": raw.get("improvements") or [],
        "ai_trace": raw.get("ai_trace") or {"flag": False, "note": "", "evidence": []},
        "flags": flags,
        "summary": raw.get("summary") or "",
        "demo": bool(raw.get("demo")),
        "has_override": any(isinstance(ov.get(k), (int, float)) for k in DIM_KEYS),
    }


def latest_rows(class_name=None):
    conn = db()
    try:
        rows = conn.execute(
            "SELECT s.* FROM submissions s JOIN (SELECT student_id, MAX(version) mv FROM submissions GROUP BY student_id) t "
            "ON s.student_id = t.student_id AND s.version = t.mv ORDER BY s.created_at DESC"
        ).fetchall()
    finally:
        conn.close()
    out = [r for r in rows if r["status"] == "scored"]
    if class_name:
        out = [r for r in out if (r["class_name"] or "") == class_name]
    return out


def all_classes():
    conn = db()
    try:
        rows = conn.execute("SELECT DISTINCT class_name FROM submissions WHERE class_name <> '' ORDER BY class_name").fetchall()
    finally:
        conn.close()
    return [r["class_name"] for r in rows]


def student_rows(sid):
    conn = db()
    try:
        return conn.execute("SELECT * FROM submissions WHERE student_id = ? ORDER BY version DESC", (sid,)).fetchall()
    finally:
        conn.close()


# --------------------------------------------------------------------------
# 模板（HTML 片段）
# --------------------------------------------------------------------------
def e(x):
    return esc(str(x or ""), quote=True)


def fmt_score(v):
    v = float(v)
    return ("%.1f" % v).rstrip("0").rstrip(".")


def badge(text, kind="neutral"):
    return '<span class="badge %s">%s</span>' % (kind, e(text))


def page(title, body, nav="", footer=None, extra_head=""):
    footer = footer or CFG["COURSE_ORG"]
    nav_html = ""
    if nav:
        nav_html = '<header class="topbar"><div class="wrap bar-in"><a class="brand" href="/">%s<span>Python 真实项目 · 评审小站</span></a><nav class="nav">%s</nav></div></header>' % (
            e(CFG["COURSE_NAME"]), nav)
    return (
        "<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"UTF-8\">"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
        "<title>" + e(title) + "</title><link rel=\"stylesheet\" href=\"/static/style.css\">" + extra_head +
        "</head><body>" + nav_html + "<main class=\"wrap\">" + body + "</main>"
        "<footer class=\"foot\"><div class=\"wrap\">" + e(footer) + " · 本套件以 MIT 许可开源，欢迎其他学校复用</div></footer>"
        "</body></html>"
    )


def scorecard_html(res, show_override_hint=False):
    """评分卡：总分 + 五维 + 亮点/建议 + AI 痕迹。"""
    total = res["total"]
    passed = res["passed"]
    status_cls = "ok" if passed else "bad"
    status_txt = "合格" if passed else "未合格"
    flags_html = "".join(badge(f, "warn") for f in (res.get("flags") or []))
    demo_html = badge("演示模式评分", "info") if res.get("demo") else ""
    out = []
    out.append('<section class="result-head card">')
    out.append('<div class="total-box %s"><div class="total-num">%d</div><div class="total-sub">/ 100 分</div></div>' % (status_cls, total))
    out.append('<div class="result-meta"><div class="result-title">%s %s %s</div>' % (badge(status_txt, status_cls), flags_html, demo_html))
    if res.get("summary"):
        out.append('<p class="summary">%s</p>' % e(res["summary"]))
    out.append('<p class="hint">合格线 %s 分 · 五维各 20 分 · 每条分数均引用档案原文作证据</p>' % fmt_score(CFG["PASS_LINE"]))
    out.append('</div></section>')

    out.append('<section class="dims">')
    for key, name, desc in DIMS:
        d = res["dims"][key]
        pct = max(0, min(100, float(d["score"]) / 20.0 * 100))
        evs = "".join('<li class="quote">%s</li>' % e(x) for x in (d.get("evidence") or []))
        trace = ""
        if key == "R" and (res.get("ai_trace") or {}).get("flag"):
            at = res["ai_trace"]
            trace = '<div class="trace"><b>AI 痕迹提示（只作用于反思）</b><p>%s</p>%s</div>' % (
                e(at.get("note")), "".join('<p class="quote">%s</p>' % e(x) for x in (at.get("evidence") or [])))
        out.append(
            '<article class="card dim-card"><div class="dim-top"><span class="dim-code">%s</span><span class="dim-name">%s</span>'
            '<span class="dim-score">%s<small> / 20</small></span></div>'
            '<div class="meter"><i style="width:%s%%"></i></div>'
            '<p class="dim-desc">%s</p>'
            '<p class="dim-note">%s</p>%s<ul class="evs">%s</ul></article>'
            % (key, e(name), fmt_score(d["score"]), pct, e(desc), e(d.get("note")), trace, evs)
        )
    out.append('</section>')

    if res.get("strengths") or res.get("improvements"):
        out.append('<section class="grid2">')
        if res.get("strengths"):
            out.append('<div class="card"><h3>亮点</h3><ul class="plain">' + "".join("<li>%s</li>" % e(s) for s in res["strengths"]) + '</ul></div>')
        if res.get("improvements"):
            title = "下一步怎么改" if not passed else "还可以更好"
            out.append('<div class="card"><h3>%s</h3><ul class="plain">' % title + "".join("<li>%s</li>" % e(s) for s in res["improvements"]) + '</ul></div>')
        out.append('</section>')
    return "".join(out)


# --------------------------------------------------------------------------
# 页面
# --------------------------------------------------------------------------
def page_landing():
    steps = [
        ("P1", "问题定义", "从身边的现象收敛成一个可计算、可验证的真问题，动手写定《问题定义卡》。"),
        ("P2", "方案与数据设计", "候选方案 → 四维评分选型 → 人机共创 → 3 个核心功能 + 数据方案 + 构建指令。"),
        ("P3", "构建 · 测试 · 迭代", "做出 V0.1 → AI 模拟测试 + 真实测试 → 你决定改什么 → 出 V0.2 并回归验收。"),
        ("P4", "档案与反思", "四阶段成果收拢成一份《项目档案》HTML，附方法与 4F 反思，上传后自动评分。"),
    ]
    step_html = "".join('<article class="card step"><div class="step-code">%s</div><h3>%s</h3><p>%s</p></article>' % (c, e(t), e(d)) for c, t, d in steps)
    rub_html = "".join('<div class="card rub"><div class="dim-top"><span class="dim-code">%s</span><span class="dim-name">%s</span><span class="dim-score">20<small> 分</small></span></div><p class="dim-desc">%s</p></div>' % (k, e(n), e(d)) for k, n, d in DIMS)
    body = (
        '<section class="hero"><div class="hero-badge">Python 真实项目 · 课程套件</div>'
        '<h1>从真实问题，到一个能跑的作品，<br>再到一份可评的档案。</h1>'
        '<p class="lead">四个引导 skill 带学生走完 P1–P4，一份《项目档案》让整个过程可评。'
        '学生上传档案即出评分卡，教师后台按班看分、复核、导出。</p>'
        '<div class="cta"><a class="btn primary" href="/login">学生入口</a><a class="btn" href="/teacher/login">教师后台</a></div>'
        '<p class="hint">高等教育出版社《智能时代的Python程序设计》教材配套资源 · 用于《Python语言程序设计》课程</p><p class="hint">评分口径：五维各 20 分，满分 100，合格线 ' + fmt_score(CFG["PASS_LINE"]) + ' 分</p></section>'
        '<section><h2>四步走完一个项目</h2><div class="grid4">' + step_html + '</div></section>'
        '<section><h2>怎么评：五个维度，每个阶段都算数</h2><div class="grid5">' + rub_html + '</div>'
        '<section class="card note-card"><h3>怎么开始</h3>'
        '<p><b>学生</b>：在 WorkBuddy 里安装 <code>skills/student/</code> 下的 4 个 skill，说“开始 P1”，按引导走完 P1–P4，'
        '把生成的 <code>P4-项目档案.html</code> 上传到本页“学生入口”。</p>'
        '<p><b>教师</b>：按仓库 <code>site/.env.example</code> 配好模型与口令后 <code>python app.py</code>，'
        '具体见仓库 <code>docs/TEACHER-GUIDE.md</code>；其他学校复用见 <code>docs/REUSE-GUIDE.md</code>。</p>'
        '<p><a class="link" href="' + e(CFG["REPO_URL"]) + '" target="_blank" rel="noopener">项目仓库（GitHub）</a></p></section>'
    )
    nav = '<a href="/login">学生入口</a><a href="/teacher/login">教师后台</a>'
    return page("Python 真实项目 · 课程评审小站", body, nav=nav)


def page_login(error=""):
    body = (
        '<section class="card narrow">'
        '<h1 class="h-sm">学生入口</h1>'
        '<p class="sub">用 学号 + 姓名 + 班级 进入，第一次进入即建立你的档案页。</p>'
        + ('<div class="alert bad">%s</div>' % e(error) if error else "") +
        '<form method="post" action="/api/login" class="form">'
        '<label>学号<input name="student_id" required maxlength="32" autocomplete="off" placeholder="如 2026010123"></label>'
        '<label>姓名<input name="name" required maxlength="40" autocomplete="off" placeholder="你的真实姓名"></label>'
        '<label>班级<input name="class_name" required maxlength="60" autocomplete="off" placeholder="如 2026级计科1班"></label>'
        '<button class="btn primary wide" type="submit">进入</button></form>'
        '<p class="hint">教师请走 <a class="link" href="/teacher/login">教师后台</a>。</p></section>'
    )
    return page("学生入口", body, nav='<a href="/teacher/login">教师后台</a>')


def page_me(student, rows, selected=None):
    nav = '<span class="who">%s · %s · %s</span><form method="post" action="/api/logout" class="inline"><button class="link-btn" type="submit">退出</button></form>' % (
        e(student["name"]), e(student["sid"]), e(student["cls"]))
    body = []
    body.append('<section class="card stu-head"><div><div class="eyebrow">学生入口</div>'
                '<h1 class="h-sm">' + e(student["name"]) + ' 的项目档案</h1>'
                '<p class="sub">学号 ' + e(student["sid"]) + ' · ' + e(student["cls"]) + '</p></div>'
                '<div class="stu-stat">' + ('<span class="big">%d</span><span class="sub">最新总分</span>' % selected["res"]["total"] if selected else '<span class="big">—</span><span class="sub">尚未提交</span>') + '</div></section>')

    # 上传区
    upload_title = "上传《项目档案》" if not rows else "修改后可以重交（新增版本，旧版本保留）"
    body.append(
        '<section class="card upload-card"><h3>' + upload_title + '</h3>'
        '<p class="sub">把 P4 生成的 <code>py-project/P4-项目档案.html</code> 上传到这里。上传后系统解析证据并按五维各 20 分自动评分，约 1–3 分钟，请勿关闭页面。</p>'
        '<div class="drop" id="drop"><input type="file" id="file" accept=".html,.htm" hidden>'
        '<button class="btn primary" type="button" id="pick">选择档案 HTML</button>'
        '<span class="drop-hint" id="fname">未选择文件</span></div>'
        '<div class="progress" id="prog" hidden><i id="progbar"></i></div>'
        '<p class="status" id="status"></p>'
        '<p class="hint">档案上限 8MB；最终成绩以最新一次提交为准。</p></section>')

    if selected:
        r = selected["res"]
        meta_bits = []
        if selected.get("project_name"):
            meta_bits.append("项目：" + selected["project_name"])
        meta_bits.append("版本：v%d" % selected["version"])
        meta_bits.append("提交时间：" + selected["created_at"].replace("T", " ")[:16])
        body.append('<section class="subbar"><b>本次评分</b><span class="sub">' + " · ".join(e(x) for x in meta_bits) + '</span></section>')
        body.append(scorecard_html(r))
        body.append('<section class="card"><p class="hint">总分 = 五维之和（满分 100，合格线 %s）。对分数有疑问请联系任课教师复核；修改档案后可重新上传，系统按新版本重新评分。</p></section>' % fmt_score(CFG["PASS_LINE"]))

    # 历史版本
    if len(rows) > 1:
        trs = []
        for r in rows:
            cur = (selected and r["id"] == selected["id"])
            link = "/me?v=%d" % r["version"]
            trs.append('<tr%s><td>v%d</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td><a class="link" href="%s">查看</a></td></tr>' % (
                ' class="cur"' if cur else '', r["version"], e(r["created_at"].replace("T", " ")[:16]),
                ("%d" % r["total"]) if r["total"] is not None else "—",
                badge("合格", "ok") if r["status"] == "scored" and r["passed"] else (badge("未合格", "bad") if r["status"] == "scored" else badge(r["status"], "warn")),
                ("最新" if r["version"] == rows[0]["version"] else "历史"), link))
        body.append('<section class="card"><h3>提交历史</h3><table class="tb"><thead><tr><th>版本</th><th>提交时间</th><th>总分</th><th>结果</th><th>状态</th><th></th></tr></thead><tbody>' + "".join(trs) + '</tbody></table></section>')

    js = r"""
(function(){
  var drop=document.getElementById('drop'), file=document.getElementById('file'), pick=document.getElementById('pick'),
      fname=document.getElementById('fname'), status=document.getElementById('status'),
      prog=document.getElementById('prog'), bar=document.getElementById('progbar');
  if(!file) return;
  function show(f){ fname.textContent=f.name+' · '+(f.size/1024/1024).toFixed(2)+' MB'; }
  pick.addEventListener('click', function(){ file.click(); });
  drop.addEventListener('dragover', function(ev){ ev.preventDefault(); drop.classList.add('over'); });
  drop.addEventListener('dragleave', function(){ drop.classList.remove('over'); });
  drop.addEventListener('drop', function(ev){ ev.preventDefault(); drop.classList.remove('over'); if(ev.dataTransfer.files.length){ start(ev.dataTransfer.files[0]); } });
  file.addEventListener('change', function(){ if(file.files.length){ start(file.files[0]); } });
  function start(f){
    if(!/\.(html?|HTML?)$/.test(f.name)){ status.textContent='请选择 .html 格式的《项目档案》文件。'; status.className='status bad'; return; }
    if(f.size > 8*1024*1024){ status.textContent='文件超过 8MB，请压缩截图后再上传（档案要求不超过 3MB）。'; status.className='status bad'; return; }
    show(f);
    status.textContent='正在上传并评分，请稍候（约 1–3 分钟，请不要关闭或刷新页面）…'; status.className='status';
    prog.hidden=false; bar.style.width='4%';
    var t0=Date.now();
    var timer=setInterval(function(){
      var s=Math.floor((Date.now()-t0)/1000);
      var pct=Math.min(92, 4 + s*1.6);
      bar.style.width=pct+'%';
      status.textContent='AI 正在逐维评分…已用时 '+s+' 秒（通常 1–3 分钟，请勿关闭页面）';
    }, 1000);
    fetch('/api/upload',{method:'POST',headers:{'Content-Type':'text/html; charset=utf-8','X-File-Name':encodeURIComponent(f.name)},body:f})
      .then(function(r){ return r.json().then(function(j){ return {ok:r.ok, j:j}; }); })
      .then(function(res){
        clearInterval(timer);
        if(res.ok && res.j.ok){ bar.style.width='100%'; status.textContent='评分完成，正在打开评分卡…'; setTimeout(function(){ location.href=res.j.redirect||'/me'; }, 500); }
        else { status.textContent='提交未成功：'+(res.j && res.j.error ? res.j.error : '请稍后重试'); status.className='status bad'; prog.hidden=true; }
      })
      .catch(function(err){ clearInterval(timer); status.textContent='网络或服务异常：'+err; status.className='status bad'; prog.hidden=true; });
  }
})();
"""
    return page("我的项目档案 · " + student["name"], "".join(body), nav=nav, extra_head="") .replace("</body>", "<script>" + js + "</script></body>")


def page_teacher_login(error=""):
    body = (
        '<section class="card narrow"><h1 class="h-sm">教师后台</h1>'
        '<p class="sub">输入教师口令进入；可按班级查看学生、复核改分、导出成绩。</p>'
        + ('<div class="alert bad">%s</div>' % e(error) if error else "") +
        '<form method="post" action="/api/teacher/login" class="form">'
        '<label>教师口令<input type="password" name="key" required autocomplete="off" placeholder="TEACHER_KEY"></label>'
        '<button class="btn primary wide" type="submit">进入后台</button></form>'
        '<p class="hint">学生入口在 <a class="link" href="/login">这里</a>。</p></section>'
    )
    return page("教师后台", body)


def page_teacher(rows, cls, classes):
    opts = '<option value="">全部班级</option>' + "".join(
        '<option value="%s"%s>%s</option>' % (e(c), ' selected' if c == cls else '', e(c)) for c in classes)
    # stats
    n = len(rows)
    passed = sum(1 for r in rows if r["eff"]["passed"])
    avg = round(sum(r["eff"]["total"] for r in rows) / n, 1) if n else 0
    warn = sum(1 for r in rows if r["eff"]["flags"])
    stats = (
        '<section class="stats">'
        '<div class="card stat"><span class="stat-num">%d</span><span class="stat-lab">已提交学生</span></div>'
        '<div class="card stat"><span class="stat-num">%d</span><span class="stat-lab">已评份数</span></div>'
        '<div class="card stat"><span class="stat-num">%s%%</span><span class="stat-lab">合格率</span></div>'
        '<div class="card stat"><span class="stat-num">%s</span><span class="stat-lab">平均分</span></div>'
        '<div class="card stat"><span class="stat-num">%d</span><span class="stat-lab">有标记人数</span></div>'
        '</section>' % (n, n, ("%.0f" % (passed * 100.0 / n) if n else "0"), (fmt_score(avg) if n else "—"), warn))
    trs = []
    for r in rows:
        eff = r["eff"]
        trs.append(
            '<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td><b>%d</b></td>'
            '<td>%s</td><td>%s</td><td class="muted">v%d</td><td><a class="link" href="/teacher/report?sid=%s">查看</a></td></tr>' % (
                e(r["student_id"]), e(r["name"]), e(r["class_name"]), e(r["project_name"] or "—"), e(form_label(r["form"]) or "—"),
                fmt_score(eff["dims"]["O1"]["score"]), fmt_score(eff["dims"]["O2"]["score"]), fmt_score(eff["dims"]["O3"]["score"]),
                fmt_score(eff["dims"]["O4"]["score"]), fmt_score(eff["dims"]["R"]["score"]), eff["total"],
                badge("合格", "ok") if eff["passed"] else badge("未合格", "bad"),
                ("".join(badge(f, "warn") for f in eff["flags"]) if eff["flags"] else '<span class="muted">—</span>'),
                r["version"], e(r["student_id"])))
    table = ('<table class="tb"><thead><tr><th>学号</th><th>姓名</th><th>班级</th><th>项目</th><th>形态</th>'
             '<th>O1</th><th>O2</th><th>O3</th><th>O4</th><th>R</th><th>总分</th><th>结果</th><th>标记</th><th>版本</th><th></th></tr></thead>'
             '<tbody>' + ("".join(trs) if trs else '<tr><td colspan="15" class="muted">暂无已评数据</td></tr>') + '</tbody></table>')
    export_q = ("?class=" + quote(cls)) if cls else ""
    body = (
        '<section class="card stu-head"><div><div class="eyebrow">教师后台</div><h1 class="h-sm">班级成绩</h1>'
        '<p class="sub">按最新一次提交计算；可筛选班级、查看报告、复核改分、导出 CSV（可直接导入学习通）。</p></div>'
        '<div class="head-actions"><a class="btn" href="/teacher/export' + export_q + '">导出' + (e(cls) + " " if cls else "全部 ") + '成绩 CSV</a></div></section>'
        + stats +
        '<section class="card"><form method="get" action="/teacher" class="filter">'
        '<label>班级 <select name="class" onchange="this.form.submit()">' + opts + '</select></label>'
        '<noscript><button class="btn" type="submit">筛选</button></noscript>'
        '<span class="sub">共 %d 人</span></form>' % n + table + '</section>'
    )
    nav = ('<span class="who">教师后台</span><form method="post" action="/api/teacher/logout" class="inline">'
           '<button class="link-btn" type="submit">退出</button></form>')
    return page("教师后台 · 班级成绩", body, nav=nav)


def page_teacher_report(row):
    eff = row["eff"]
    ov = json.loads(row["override_json"] or "{}")
    info = ('<section class="card stu-head"><div><div class="eyebrow">学生报告</div><h1 class="h-sm">%s <span class="muted">（%s）</span></h1>'
            '<p class="sub">%s · %s · 版本 v%d · 提交时间 %s</p></div>'
            '<div class="head-actions"><a class="btn" href="/teacher/raw?sid=%s">下载档案 HTML</a><a class="btn" href="/teacher">返回列表</a></div></section>'
            % (e(row["name"]), e(row["student_id"]), e(row["class_name"]), e(row["project_name"] or "—"), row["version"],
               e(row["created_at"].replace("T", " ")[:16]), e(row["student_id"])))
    inputs = "".join(
        '<label>%s %s <input type="number" name="%s" min="0" max="20" step="0.5" placeholder="%s" value="%s"></label>' % (
            k, e(n), k, fmt_score(eff["dims"][k]["score"]), (fmt_score(ov.get(k)) if isinstance(ov.get(k), (int, float)) else ""))
        for k, n, _ in DIMS)
    override = ('<section class="card"><h3>人工复核改分</h3>'
                '<p class="sub">只填要改的维度，留空表示不改；填写理由后保存。复核后的分数会用于学生页与导出成绩。</p>'
                '<form method="post" action="/api/override" class="form form-grid"><input type="hidden" name="sid" value="%s">%s'
                '<label class="full">复核理由<textarea name="reason" rows="2" placeholder="为什么改分（必填，会显示在报告里）"></textarea></label>'
                '<button class="btn primary" type="submit">保存复核</button></form></section>' % (e(row["student_id"]), inputs))
    return page("学生报告 · " + row["name"], info + scorecard_html(eff) + override,
                nav='<span class="who">教师后台</span><a class="link-nav" href="/teacher">班级成绩</a>')


def page_error(title, msg):
    return page(title, '<section class="card narrow"><h1 class="h-sm">%s</h1><p class="sub">%s</p><p><a class="link" href="/">回到首页</a></p></section>' % (e(title), e(msg)))


def csv_for(rows):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["学号", "姓名", "班级", "项目名", "形态", "O1", "O2", "O3", "O4", "R", "总分", "是否合格", "标记", "AI痕迹提示", "版本", "提交时间", "复核说明"])
    for r in rows:
        eff = r["eff"]
        trace = "有提示" if (eff.get("ai_trace") or {}).get("flag") else ""
        ov = json.loads(r["override_json"] or "{}")
        ov_note = ("改分：" + "，".join("%s=%s" % (k, fmt_score(ov[k])) for k in DIM_KEYS if isinstance(ov.get(k), (int, float))) + "；" + (ov.get("reason") or "")) if eff.get("has_override") else ""
        w.writerow([r["student_id"], r["name"], r["class_name"], r["project_name"] or "", form_label(r["form"]),
                    fmt_score(eff["dims"]["O1"]["score"]), fmt_score(eff["dims"]["O2"]["score"]), fmt_score(eff["dims"]["O3"]["score"]),
                    fmt_score(eff["dims"]["O4"]["score"]), fmt_score(eff["dims"]["R"]["score"]), eff["total"],
                    "是" if eff["passed"] else "否", "；".join(eff["flags"]), trace, "v%d" % r["version"],
                    r["created_at"].replace("T", " ")[:16], ov_note])
    return ("\ufeff" + buf.getvalue()).encode("utf-8")


# --------------------------------------------------------------------------
# HTTP 处理
# --------------------------------------------------------------------------
def read_cookie(handler, name):
    raw = handler.headers.get("Cookie", "")
    for part in raw.split(";"):
        if "=" in part:
            k, v = part.strip().split("=", 1)
            if k == name:
                return v
    return ""


def current_student(handler):
    return parse_student_token(read_cookie(handler, "pyp_s"))


def current_teacher(handler):
    return is_teacher(read_cookie(handler, "pyp_t"))


class Handler(BaseHTTPRequestHandler):
    server_version = "PYPReview/1.0"

    def log_message(self, fmt, *args):
        sys.stderr.write("[%s] %s\n" % (time.strftime("%H:%M:%S"), fmt % args))

    # ---- 基础 ----
    def send_html(self, html_text, status=200, headers=None):
        data = html_text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (headers or []):
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, obj, status=200, headers=None):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        for k, v in (headers or []):
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def redirect(self, loc, headers=None):
        self.send_response(302)
        self.send_header("Location", loc)
        for k, v in (headers or []):
            self.send_header(k, v)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def read_body(self, limit=MAX_UPLOAD):
        try:
            length = int(self.headers.get("Content-Length", "0") or "0")
        except ValueError:
            length = 0
        if length <= 0:
            return b""
        if length > limit:
            raise ValueError("too_large")
        return self.rfile.read(length)

    # ---- GET ----
    def do_GET(self):
        parsed = urlparse(self.path)
        path, qs = parsed.path, parse_qs(parsed.query)
        try:
            if path == "/":
                return self.send_html(page_landing())
            if path == "/healthz":
                return self.send_json({"ok": True, "demo": CFG["DEMO_MODE"] or not CFG["LLM_API_KEY"]})
            if path == "/static/style.css":
                with io.open(os.path.join(BASE_DIR, "static", "style.css"), "r", encoding="utf-8") as f:
                    css = f.read().encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/css; charset=utf-8")
                self.send_header("Content-Length", str(len(css)))
                self.end_headers()
                self.wfile.write(css)
                return
            if path == "/login":
                if current_student(self):
                    return self.redirect("/me")
                return self.send_html(page_login())
            if path == "/me":
                stu = current_student(self)
                if not stu:
                    return self.redirect("/login")
                rows = student_rows(stu["sid"])
                selected = None
                version = qs.get("v", [""])[0]
                for r in rows:
                    if r["status"] == "scored" and (not version or str(r["version"]) == version):
                        selected = {"res": effective_result(r), "id": r["id"], "project_name": r["project_name"],
                                    "version": r["version"], "created_at": r["created_at"]}
                        break
                return self.send_html(page_me(stu, rows, selected=selected))
            if path == "/teacher/login":
                if current_teacher(self):
                    return self.redirect("/teacher")
                return self.send_html(page_teacher_login())
            if path == "/teacher":
                if not current_teacher(self):
                    return self.redirect("/teacher/login")
                cls = qs.get("class", [""])[0]
                classes = all_classes()
                rows = []
                for r in latest_rows(cls):
                    rr = dict(r)
                    rr["eff"] = effective_result(r)
                    rows.append(rr)
                rows.sort(key=lambda x: -x["eff"]["total"])
                return self.send_html(page_teacher(rows, cls, classes))
            if path == "/teacher/report":
                if not current_teacher(self):
                    return self.redirect("/teacher/login")
                sid = qs.get("sid", [""])[0]
                rows = student_rows(sid)
                if not rows:
                    return self.send_html(page_error("未找到学生", "没有找到学号 " + sid + " 的提交。"), status=404)
                row = dict(rows[0])
                row["eff"] = effective_result(rows[0])
                return self.send_html(page_teacher_report(row))
            if path == "/teacher/export":
                if not current_teacher(self):
                    return self.redirect("/teacher/login")
                cls = qs.get("class", [""])[0]
                rows = []
                for r in latest_rows(cls):
                    rr = dict(r)
                    rr["eff"] = effective_result(r)
                    rows.append(rr)
                rows.sort(key=lambda x: (-x["eff"]["total"], x["student_id"]))
                data = csv_for(rows)
                fname = ("成绩汇总_" + (cls or "全部班级") + ".csv")
                self.send_response(200)
                self.send_header("Content-Type", "text/csv; charset=utf-8")
                self.send_header("Content-Disposition", "attachment; filename*=UTF-8''" + quote(fname))
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            if path == "/teacher/raw":
                if not current_teacher(self):
                    return self.redirect("/teacher/login")
                sid = qs.get("sid", [""])[0]
                rows = student_rows(sid)
                if not rows:
                    return self.send_html(page_error("未找到档案", "没有找到该学生的提交。"), status=404)
                r = rows[0]
                fpath = os.path.join(UPLOAD_DIR, sid, "v%d.html" % r["version"])
                if not os.path.exists(fpath):
                    return self.send_html(page_error("档案文件不存在", "服务器上没有找到对应的上传文件。"), status=404)
                with io.open(fpath, "rb") as f:
                    data = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "application/octet-stream")
                self.send_header("Content-Disposition", "attachment; filename*=UTF-8''" + quote("P4-项目档案_" + sid + "_v%d.html" % r["version"]))
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            return self.send_html(page_error("404", "页面不存在。"), status=404)
        except Exception as exc:  # noqa: BLE001
            sys.stderr.write("GET error %s: %s\n" % (path, exc))
            return self.send_html(page_error("出错了", "服务处理请求时出错，请稍后重试。"), status=500)

    # ---- POST ----
    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            if path == "/api/login":
                raw = self.read_body(4096).decode("utf-8", "replace")
                form = parse_qs(raw)
                sid = (form.get("student_id", [""])[0] or "").strip()[:32]
                name = (form.get("name", [""])[0] or "").strip()[:40]
                cls = (form.get("class_name", [""])[0] or "").strip()[:60]
                if not sid or not name or not cls:
                    return self.send_html(page_login("学号、姓名、班级都要填。"), status=400)
                tok = make_student_token(sid, name, cls)
                return self.redirect("/me", [("Set-Cookie", "pyp_s=%s; Path=/; Max-Age=%d; HttpOnly; SameSite=Lax" % (tok, 30 * 24 * 3600))])
            if path == "/api/logout":
                return self.redirect("/", [("Set-Cookie", "pyp_s=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax")])
            if path == "/api/teacher/login":
                raw = self.read_body(4096).decode("utf-8", "replace")
                form = parse_qs(raw)
                key = (form.get("key", [""])[0] or "").strip()
                if not hmac.compare_digest(key, CFG["TEACHER_KEY"]):
                    return self.send_html(page_teacher_login("口令不正确。"), status=401)
                tok = make_teacher_token()
                return self.redirect("/teacher", [("Set-Cookie", "pyp_t=%s; Path=/; Max-Age=%d; HttpOnly; SameSite=Lax" % (tok, 7 * 24 * 3600))])
            if path == "/api/teacher/logout":
                return self.redirect("/teacher/login", [("Set-Cookie", "pyp_t=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax")])
            if path == "/api/upload":
                return self.handle_upload()
            if path == "/api/override":
                if not current_teacher(self):
                    return self.send_json({"ok": False, "error": "未登录教师后台"}, 401)
                # 可能为 application/x-www-form-urlencoded
                raw = self.read_body(65536).decode("utf-8", "replace")
                form = parse_qs(raw)
                sid = (form.get("sid", [""])[0] or "").strip()
                reason = (form.get("reason", [""])[0] or "").strip()[:200]
                rows = student_rows(sid)
                if not rows:
                    return self.send_json({"ok": False, "error": "未找到该学生"}, 404)
                if not reason:
                    return self.send_json({"ok": False, "error": "请填写复核理由"}, 400)
                ov = {}
                for k in DIM_KEYS:
                    v = (form.get(k, [""])[0] or "").strip()
                    if v != "":
                        try:
                            fv = float(v)
                        except ValueError:
                            return self.send_json({"ok": False, "error": "分数不是数字：" + k}, 400)
                        ov[k] = max(0.0, min(20.0, fv))
                if not ov:
                    return self.send_json({"ok": False, "error": "至少改一个维度"}, 400)
                ov["reason"] = reason
                conn = db()
                try:
                    conn.execute("UPDATE submissions SET override_json = ? WHERE id = ?", (json.dumps(ov, ensure_ascii=False), rows[0]["id"]))
                    conn.commit()
                finally:
                    conn.close()
                return self.send_json({"ok": True, "redirect": "/teacher/report?sid=" + quote(sid)})
            return self.send_json({"ok": False, "error": "接口不存在"}, 404)
        except Exception as exc:  # noqa: BLE001
            sys.stderr.write("POST error %s: %s\n" % (path, exc))
            if path.startswith("/api/"):
                return self.send_json({"ok": False, "error": "服务处理失败，请稍后重试"}, 500)
            return self.send_html(page_error("出错了", "服务处理请求时出错，请稍后重试。"), status=500)

    def handle_upload(self):
        stu = current_student(self)
        if not stu:
            return self.send_json({"ok": False, "error": "请先登录（学号 + 姓名 + 班级）"}, 401)
        try:
            body = self.read_body(MAX_UPLOAD)
        except ValueError:
            return self.send_json({"ok": False, "error": "文件过大（上限 8MB）"}, 413)
        if not body:
            return self.send_json({"ok": False, "error": "没有收到文件内容"}, 400)
        try:
            text = body.decode("utf-8", "replace")
        except Exception:  # noqa: BLE001
            return self.send_json({"ok": False, "error": "文件编码无法读取，请保存为 UTF-8"}, 400)
        if "<html" not in text[:4000].lower() and "<!doctype" not in text[:2000].lower():
            return self.send_json({"ok": False, "error": "请上传《项目档案》HTML 文件（P4-项目档案.html）"}, 400)
        fname = urllib.parse.unquote(self.headers.get("X-File-Name", "archive.html"))[:120]
        evidence, perr = extract_json_block(text, "pyp-evidence")
        if perr:
            return self.send_json({"ok": False, "error": "档案解析失败：" + perr + "（请确认上传的是 P4 生成的《项目档案》HTML）"}, 400)
        if evidence.get("schema") != "pyp-evidence-v1":
            return self.send_json({"ok": False, "error": "档案解析失败：内嵌 evidence 的 schema 不是 pyp-evidence-v1"}, 400)
        sid = student_def = stu["sid"]
        name = stu["name"]
        cls = stu["cls"]
        ev_student = evidence.get("student") or {}
        # 以登录信息为准，但若登录信息与档案不一致，记录档案中的真实姓名/学号供教师核对
        if ev_student.get("student_id") and str(ev_student.get("student_id")) != sid:
            return self.send_json({"ok": False, "error": "档案里的学号（%s）与当前登录学号（%s）不一致，请确认上传的是自己的档案。" % (ev_student.get("student_id"), sid)}, 400)
        project = evidence.get("project") or {}
        pname = str(project.get("name") or "")[:80]
        form_val = str(project.get("form") or "")[:40]

        os.makedirs(os.path.join(UPLOAD_DIR, sid), exist_ok=True)
        conn = db()
        try:
            row = conn.execute("SELECT COALESCE(MAX(version), 0) AS mv FROM submissions WHERE student_id = ?", (sid,)).fetchone()
            version = int(row["mv"]) + 1
        finally:
            conn.close()
        fpath = os.path.join(UPLOAD_DIR, sid, "v%d.html" % version)
        with io.open(fpath, "w", encoding="utf-8") as f:
            f.write(text)

        result, gerr = grade_archive(text)
        created = now_iso()
        conn = db()
        try:
            if result:
                conn.execute(
                    "INSERT INTO submissions (student_id, name, class_name, project_name, form, filename, size_bytes, version, status, scores_json, total, passed, flags_json, error, created_at) "
                    "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (sid, name, cls, pname, form_val, fname, len(body), version, "scored",
                     json.dumps(result, ensure_ascii=False), result["total"], 1 if result["passed"] else 0,
                     json.dumps(result["flags"], ensure_ascii=False), "", created))
            else:
                conn.execute(
                    "INSERT INTO submissions (student_id, name, class_name, project_name, form, filename, size_bytes, version, status, error, created_at) "
                    "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (sid, name, cls, pname, form_val, fname, len(body), version, "error", gerr[:500], created))
            conn.commit()
        finally:
            conn.close()
        if not result:
            return self.send_json({"ok": False, "error": gerr or "评分失败，请稍后重试"}, 502)
        return self.send_json({"ok": True, "redirect": "/me", "version": version, "total": result["total"], "passed": result["passed"]})


# --------------------------------------------------------------------------
def main():
    init_db()
    if CFG["DEMO_MODE"] or not CFG["LLM_API_KEY"]:
        sys.stderr.write("[提示] 未配置 LLM_API_KEY 或 DEMO_MODE=1：当前为演示评分模式，仅用于试跑界面。\n")
    if CFG["TEACHER_KEY"] == "teacher123":
        sys.stderr.write("[提示] 正在使用默认教师口令 teacher123，部署前请在 .env 修改 TEACHER_KEY。\n")
    srv = ThreadingHTTPServer((CFG["HOST"], CFG["PORT"]), Handler)
    sys.stderr.write("评审小站已启动： http://127.0.0.1:%d  数据目录：%s\n" % (CFG["PORT"], DATA_DIR))
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    import urllib.parse  # noqa: E402  (handle_upload 里用到)
    main()
