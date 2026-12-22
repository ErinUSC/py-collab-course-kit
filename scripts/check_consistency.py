#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""仓库自检：文件齐全、共享文档一致、提示词已同步、示例档案可解析、代码可编译、无旧套件残留标识。

用法：python scripts/check_consistency.py
退出码 0 = 全部通过；1 = 有失败项（并在输出里标明怎么修）。
"""
import hashlib
import io
import os
import py_compile
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDENT = ["pyp-p1-problem", "pyp-p2-design", "pyp-p3-iterate", "pyp-p4-archive"]
TEACHER = "pyp-p5-eval"
SHARED = ["rubric.md", "html-spec.md", "evidence-spec.md"]
FAILS = []


def ok(msg):
    print("[ OK ] " + msg)


def fail(msg, fix=""):
    FAILS.append(msg)
    print("[FAIL] " + msg + (("  ->  " + fix) if fix else ""))


def md5(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def check_files():
    need = ["README.md", "LICENSE", "site/app.py", "site/static/style.css", "site/system_prompt.txt",
            "site/.env.example", "site/Dockerfile", "examples/sample-archive/P4-项目档案.html",
            "skills/teacher/%s/SKILL.md" % TEACHER, "skills/teacher/%s/references/scoring-prompt.md" % TEACHER,
            "skills/teacher/%s/scripts/parse_archive.py" % TEACHER]
    for s in STUDENT:
        need.append("skills/student/%s/SKILL.md" % s)
        for r in SHARED:
            need.append("skills/student/%s/references/%s" % (s, r))
    missing = [p for p in need if not os.path.exists(os.path.join(ROOT, p))]
    if missing:
        fail("缺少文件：" + "、".join(missing))
    else:
        ok("必需文件齐全（%d 个）" % len(need))


def check_shared():
    for r in SHARED:
        hashes = [md5(os.path.join(ROOT, "skills", "student", s, "references", r)) for s in STUDENT]
        if len(set(hashes)) == 1:
            ok("学生 skill 的 references/%s 四份一致" % r)
        else:
            fail("references/%s 在 4 个学生 skill 里不一致" % r, "把修改同步到 4 份（它们应逐字节相同）")
    a = md5(os.path.join(ROOT, "skills", "student", STUDENT[0], "references", "rubric.md"))
    b = md5(os.path.join(ROOT, "skills", "teacher", TEACHER, "references", "rubric.md"))
    if a == b:
        ok("教师端 references/rubric.md 与学生版一致")
    else:
        fail("教师端 references/rubric.md 与学生版不一致", "同步两份 rubric.md")


def check_prompt():
    src = os.path.join(ROOT, "skills", "teacher", TEACHER, "references", "scoring-prompt.md")
    dst = os.path.join(ROOT, "site", "system_prompt.txt")
    with io.open(src, "r", encoding="utf-8") as f:
        md = f.read()
    m = re.search(r"##\s*1\.\s*system\s*提示词.*?```text\s*\n(.*?)\n```", md, re.S)
    if not m:
        fail("scoring-prompt.md 里找不到「## 1. system 提示词」的 text 代码块")
        return
    expect = m.group(1).strip() + "\n"
    with io.open(dst, "r", encoding="utf-8") as f:
        got = f.read()
    if expect == got:
        ok("site/system_prompt.txt 与 scoring-prompt.md 同步（%d 字符）" % len(got))
    else:
        fail("site/system_prompt.txt 落后于 scoring-prompt.md", "运行 python scripts/sync_prompt.py")
    for key in ("O1", "O2", "O3", "O4", "4F", "Python"):
        if key not in got:
            fail("system_prompt.txt 里没有出现 %s" % key)
    if len(got) < 400:
        fail("system_prompt.txt 过短（%d 字符），像是没同步成功" % len(got))


def check_no_leftover():
    """防止从其他课程套件复制时把旧标识带进来。"""
    bad_words = ["cai-evidence", "cai-product", "cai-archive", "cai-p1", "cai-p5", "ai-collab-course-kit",
                 "ai-project/", "计算与人工智能概论"]
    skip_dirs = {".git", "release", "__pycache__", "docs", "examples"}
    hits = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in skip_dirs]
        for fn in filenames:
            if not fn.endswith((".py", ".md", ".txt", ".example", ".css", ".yml", ".json")):
                continue
            if fn in ("README.md", "CHANGELOG.md", "LICENSE"):
                continue  # 文档里提到其他套件属正常
            p = os.path.join(dirpath, fn)
            if os.path.abspath(p) == os.path.abspath(__file__):
                continue
            try:
                with io.open(p, "r", encoding="utf-8") as f:
                    t = f.read()
            except Exception:  # noqa: BLE001
                continue
            for w in bad_words:
                if w in t:
                    hits.append("%s 含 %s" % (os.path.relpath(p, ROOT), w))
    if hits:
        fail("代码/技能文件里有旧套件残留标识：" + "；".join(hits[:6]), "逐处改成 pyp 套件的标识")
    else:
        ok("代码与技能文件无旧套件残留标识")


def check_compile():
    targets = ["site/app.py", "scripts/sync_prompt.py", "scripts/make_sample_archive.py",
               "scripts/pack_skills.py", "scripts/install_skills.py", "scripts/check_consistency.py",
               "skills/teacher/%s/scripts/parse_archive.py" % TEACHER]
    bad = []
    tmp = tempfile.mkdtemp(prefix="pyp_check_")
    for t in targets:
        p = os.path.join(ROOT, t)
        if not os.path.exists(p):
            continue
        try:
            py_compile.compile(p, cfile=os.path.join(tmp, t.replace("/", "_") + "c"), doraise=True)
        except Exception as exc:  # noqa: BLE001
            bad.append("%s（%s）" % (t, str(exc)[:80]))
    if bad:
        fail("以下文件编译失败：" + "；".join(bad))
    else:
        ok("Python 文件编译通过（%d 个）" % len(targets))


def check_sample():
    sample = os.path.join(ROOT, "examples", "sample-archive", "P4-项目档案.html")
    tool = os.path.join(ROOT, "skills", "teacher", TEACHER, "scripts", "parse_archive.py")
    if not os.path.exists(sample):
        fail("缺少示例档案 examples/sample-archive/P4-项目档案.html",
             "运行 python scripts/make_sample_archive.py")
        return
    size = os.path.getsize(sample)
    if size > 3 * 1024 * 1024:
        fail("示例档案超过 3MB（%d 字节）" % size)
    r = subprocess.run([sys.executable, tool, sample], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out = r.stdout.decode("utf-8", "replace") if r.stdout else ""
    if r.returncode == 0 and "errors): 无" in out and "warnings): 无" in out:
        ok("示例档案可被 parse_archive.py 解析（%.1f KB，无 errors、无 warnings）" % (size / 1024.0))
    else:
        fail("示例档案解析不通过：" + out.strip()[-300:], "运行 python scripts/make_sample_archive.py 重新生成")


def main():
    check_files()
    check_shared()
    check_prompt()
    check_no_leftover()
    check_compile()
    check_sample()
    print("")
    if FAILS:
        print("共 %d 项未通过。" % len(FAILS))
        return 1
    print("全部通过。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
