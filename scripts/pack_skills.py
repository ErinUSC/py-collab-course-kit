#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 skill 打包成可直接分发的 zip。

用法：
  python scripts/pack_skills.py            # 生成 release/pyp-student-skills.zip 与 release/pyp-teacher-skills.zip
  python scripts/pack_skills.py --student  # 只打学生包
  python scripts/pack_skills.py --teacher  # 只打教师包

zip 内部顶层就是 skill 文件夹（pyp-p1-problem/…），解压到 ~/.workbuddy/skills/ 即可使用。
"""
import hashlib
import os
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "release")
STUDENT_SRC = os.path.join(ROOT, "skills", "student")
TEACHER_SRC = os.path.join(ROOT, "skills", "teacher")
SKIP_DIRS = {"__pycache__", ".git"}
SKIP_EXT = {".pyc", ".pyo"}


def add_dir(zf, src_dir, arc_root):
    n = 0
    for dirpath, dirnames, filenames in os.walk(src_dir):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in sorted(filenames):
            if os.path.splitext(fn)[1] in SKIP_EXT:
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, src_dir).replace("\\", "/")
            zf.write(full, arc_root + "/" + rel)
            n += 1
    return n


def build(src_parent, names, out_name):
    os.makedirs(DIST, exist_ok=True)
    out = os.path.join(DIST, out_name)
    total = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in names:
            total += add_dir(zf, os.path.join(src_parent, name), name)
    return out, total


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main(argv):
    args = set(a.lower() for a in argv)
    want_student = ("--teacher" not in args) or ("--student" in args)
    want_teacher = ("--student" not in args) or ("--teacher" in args)
    jobs = []
    if want_student:
        names = sorted(d for d in os.listdir(STUDENT_SRC) if os.path.isdir(os.path.join(STUDENT_SRC, d)))
        jobs.append((STUDENT_SRC, names, "pyp-student-skills.zip"))
    if want_teacher:
        names = sorted(d for d in os.listdir(TEACHER_SRC) if os.path.isdir(os.path.join(TEACHER_SRC, d)))
        jobs.append((TEACHER_SRC, names, "pyp-teacher-skills.zip"))

    lines = []
    for src_parent, names, out_name in jobs:
        out, n = build(src_parent, names, out_name)
        digest = sha256(out)
        size = os.path.getsize(out)
        lines.append("%s  %s" % (digest, out_name))
        print("已生成 %s" % os.path.relpath(out, ROOT))
        print("  包含 %d 个 skill：%s；文件 %d 个；%.1f KB" % (len(names), "、".join(names), n, size / 1024.0))
        print("  sha256 %s" % digest)
    if lines:
        with open(os.path.join(DIST, "SHA256SUMS.txt"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
        print("校验值已写入 release/SHA256SUMS.txt")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
