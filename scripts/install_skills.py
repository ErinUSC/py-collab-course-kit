#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把本仓库的 skill 安装到 WorkBuddy 的用户 skill 目录（默认 ~/.workbuddy/skills/）。

用法：
  python scripts/install_skills.py                 # 安装 4 个学生 skill（pyp-p1 … pyp-p4）
  python scripts/install_skills.py --teacher       # 4 个学生 skill + 教师端 pyp-p5-eval
  python scripts/install_skills.py --teacher-only  # 只装教师端 pyp-p5-eval
  python scripts/install_skills.py --target D:/somewhere/skills   # 装到指定目录
  python scripts/install_skills.py --dry-run       # 只看会装到哪里、装哪些，不写文件

说明：本套件与其他课程套件的 skill 前缀、工作目录、数据契约均不同，可以同时装在同一台机器上。
安装完成后请重启 WorkBuddy（或新开一个对话）。
"""
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDENT_SRC = os.path.join(ROOT, "skills", "student")
TEACHER_SRC = os.path.join(ROOT, "skills", "teacher")
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo", ".DS_Store")


def default_target():
    return os.path.join(os.path.expanduser("~"), ".workbuddy", "skills")


def copy_skill(src, target):
    dst = os.path.join(target, os.path.basename(src))
    existed = os.path.isdir(dst)
    shutil.copytree(src, dst, ignore=IGNORE, dirs_exist_ok=True)
    return dst, existed


def main(argv):
    args = [a.lower() for a in argv]
    dry = "--dry-run" in args
    teacher_only = "--teacher-only" in args
    want_student = not teacher_only
    want_teacher = ("--teacher" in args) or teacher_only
    target = default_target()
    for i, a in enumerate(args):
        if a == "--target" and i + 1 < len(argv):
            target = os.path.abspath(argv[i + 1])

    jobs = []
    if want_student:
        jobs.append(STUDENT_SRC)
    if want_teacher:
        jobs.append(TEACHER_SRC)
    if not jobs:
        print("没有要安装的内容。")
        return 1

    todo = []
    for parent in jobs:
        for name in sorted(os.listdir(parent)):
            src = os.path.join(parent, name)
            if os.path.isdir(src) and os.path.exists(os.path.join(src, "SKILL.md")):
                todo.append(src)

    print("目标目录：%s" % target)
    if not todo:
        print("没有找到可安装的 skill（检查 skills/ 目录是否完整）。")
        return 1
    for src in todo:
        dst = os.path.join(target, os.path.basename(src))
        state = "覆盖已有" if os.path.isdir(dst) else "新安装"
        print("  - %s  ->  %s（%s）" % (os.path.basename(src), dst, state))
        if not dry:
            copy_skill(src, target)
    if dry:
        print("（--dry-run：未写入任何文件）")
        return 0
    print("完成，共 %d 个 skill。请重启 WorkBuddy，然后在对话里输入「开始 P1」（教师：用 pyp-p5 评审 <文件夹>）。" % len(todo))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
