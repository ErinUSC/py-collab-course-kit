#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 skills/teacher/pyp-p5-eval/references/scoring-prompt.md 里的「system 提示词」代码块
同步到 site/system_prompt.txt，保证评审小站与教师端 P5 skill 用的是同一份提示词。

用法：python scripts/sync_prompt.py
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "skills", "teacher", "pyp-p5-eval", "references", "scoring-prompt.md")
DST = os.path.join(ROOT, "site", "system_prompt.txt")


def main():
    with io.open(SRC, "r", encoding="utf-8") as f:
        md = f.read()
    m = re.search(r"##\s*1\.\s*system\s*提示词.*?```text\s*\n(.*?)\n```", md, re.S)
    if not m:
        print("未在 scoring-prompt.md 中找到 system 提示词代码块")
        return 1
    prompt = m.group(1).strip() + "\n"
    with io.open(DST, "w", encoding="utf-8", newline="\n") as f:
        f.write(prompt)
    print("已写入 %s（%d 字符）" % (DST, len(prompt)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
