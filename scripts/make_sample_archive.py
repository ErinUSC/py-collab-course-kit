#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成一份符合 pyp-evidence-v1 的示例《项目档案》HTML（虚构学生：苏晓航 / 借阅雷达）。

用途：教师试跑评审小站（演示模式或正式模式）、给学生看"一份合格档案长什么样"、改口径后的回归验证。

用法：python scripts/make_sample_archive.py
输出：examples/sample-archive/P4-项目档案.html
"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "examples", "sample-archive", "P4-项目档案.html")
COURSE = "智能时代的Python程序设计"
ORG = "《Python语言程序设计》课程组"

# --------------------------------------------------------------------------
# 一、证据包（pyp-evidence-v1）
# --------------------------------------------------------------------------
EVIDENCE = {
    "schema": "pyp-evidence-v1",
    "student": {"name": "苏晓航", "student_id": "2026020117", "class": "2026级软件工程1班",
                "major": "软件工程", "python_level": "学过变量、循环、函数、列表字典、文件读写；没系统学过 pandas，matplotlib 只照着画过一张折线图"},
    "project": {"name": "借阅雷达", "form": "data_analysis",
                "one_liner": "用 Python 清洗 2.3 万条借阅记录，找出高需求低库存和长期零借阅的书，生成一页能照着执行的采购建议。"},
    "timeline": {"P1": "2026-11-03T16:20:00+08:00", "P2": "2026-11-10T20:05:00+08:00",
                 "P3": "2026-11-24T21:40:00+08:00", "P4": "2026-12-01T19:15:00+08:00"},
    "P1": {
        "domain": "图书馆借阅数据",
        "brief": [
            {"fact": "我所在的学校图书馆有纸质藏书约 60 万册，年借阅量约 18 万册次（图书馆网站公开数据）", "level": "E1"},
            {"fact": "同学里常见抱怨是“想借的书要么被借光、要么馆里根本没有”，期末前两周最明显", "level": "E2"},
            {"fact": "图书馆每学期会导出一次去标识的借阅流水，但没人拿它做过分析，采购主要靠老师推荐", "level": "E2"},
            {"fact": "常见数据分析课程案例多用手写的零售/电影数据，真实校园数据很少被用来做决策", "level": "E2"},
            {"fact": "一条借阅记录至少包含：图书条码、书名、分类、借阅日期、归还日期、读者类型（不含姓名学号）", "level": "E1"},
        ],
        "candidates": [
            {"id": 1, "who": "同学", "scene": "食堂中午排队", "problem": "12:00 下课高峰 4 个窗口平均等 9 分钟，不知道哪个窗口最快", "gap": "只能走到跟前看", "io": "输入窗口排队流水 → 输出各窗口分时等待表", "data": "可采集", "score": 7, "evidence_level": "E3"},
            {"id": 2, "who": "同学", "scene": "快递站取件", "problem": "取件码短信堆在一起，找不到哪个没取", "gap": "短信没有汇总", "io": "输入取件短信文本 → 输出待取清单", "data": "需自采", "score": 6, "evidence_level": "E3"},
            {"id": 3, "who": "同学", "scene": "期末复习找座位", "problem": "教学楼空教室看不出来，来回跑三栋楼", "gap": "课表分散在各系统", "io": "输入课表 → 输出晚间空教室表", "data": "公开数据", "score": 7, "evidence_level": "E2"},
            {"id": 4, "who": "学生", "scene": "校园卡消费", "problem": "一个月钱花哪了说不清", "gap": "账单只有流水没有分类", "io": "输入消费流水 → 输出分类占比图", "data": "可采集", "score": 6, "evidence_level": "E3"},
            {"id": 5, "who": "同学", "scene": "买二手教材", "problem": "不知道原价和二手价差多少，怕被坑", "gap": "群消息刷屏没有比价", "io": "输入群消息 → 输出比价表", "data": "可采集", "score": 5, "evidence_level": "E3"},
            {"id": 6, "who": "图书馆采购老师", "scene": "每学期采购前", "problem": "不知道哪些书借得凶但册数少、哪些书一年没人借，采购靠感觉", "gap": "借阅流水导出了但没人分析", "io": "输入去标识借阅流水 → 输出高需求低库存清单与零借阅清单", "data": "可采集", "score": 8, "evidence_level": "E1"},
            {"id": 7, "who": "同学", "scene": "选课", "problem": "不知道哪些课给分高、作业多", "gap": "没有公开汇总", "io": "输入问卷 → 输出课程画像", "data": "需自采", "score": 6, "evidence_level": "E3"},
            {"id": 8, "who": "同学", "scene": "作息安排", "problem": "熬夜后不知道自己一周到底睡了几小时", "gap": "手机屏幕时间不等于睡眠", "io": "输入打卡记录 → 输出周报", "data": "需自采", "score": 5, "evidence_level": "E3"},
            {"id": 9, "who": "社团负责人", "scene": "活动报名", "problem": "报名表 200 条，不知道哪个时段来的人最多", "gap": "在线表格只能看原始行", "io": "输入报名表 → 输出时段分布图", "data": "可采集", "score": 6, "evidence_level": "E2"},
            {"id": 10, "who": "同学", "scene": "运动打卡", "problem": "跑步记录分散在三个 App 里，期末体育打卡数不清", "gap": "没有合并", "io": "输入截图/导出文件 → 输出打卡汇总", "data": "需自采", "score": 5, "evidence_level": "E3"},
        ],
        "circled": [3, 6, 9],
        "chosen": {"id": 6, "reason": "第 6 条的数据是图书馆勤工的同学能帮我申请导出的去标识流水，字段清楚、量也够（两万多条）；而且采购老师真的会看这份清单，做出来不是自娱自乐。第 3 条虽然离我近，但课表数据分散，一周内拿不全。"},
        "statement_variants": [
            "我们如何帮助图书馆采购老师，在每学期采购前，用借阅流水找出“借得凶但册数少”的书，形成一份加购清单？",
            "我们如何用图书馆导出的去标识借阅流水，在采购前找出高需求低库存的书和长期零借阅的书，生成一份一页纸的采购建议？",
            "我们如何用 Python 清洗两万多条借阅记录，输出 12 本高需求低库存图书清单，使采购老师能在 10 分钟内看懂并照着下单？",
        ],
        "statement_final": "我想用图书馆导出的借阅流水（两万多条、没有姓名学号），帮采购老师在每次采购前找出借得最多但馆里册数最少的书，以及一年没人借过的书，做成一页带图和清单的建议，让老师十分钟内能决定买什么、停什么。",
        "statement_human_written": True,
        "problem_card": {
            "user": "图书馆负责纸质书采购的老师（以及想借书的同学）",
            "scene": "每学期一次的书目采购与旧书下架前",
            "problem": "采购缺少数据依据：借得凶的书册数不够、长期没人借的书还占着架位",
            "input": "图书馆导出的去标识借阅流水 CSV（约 2.3 万行，含图书条码、书名、分类、借阅日期、归还日期、读者类型）",
            "output": "清洗脚本 + 一页《采购建议》报告（4 张图 + 12 本加购清单 + 零借阅清单）+ 可复现的命令行程序",
            "success_criteria": ["脚本在 3 分钟内从头跑通，退出码 0", "清洗后缺失率低于 5%，报告写明清洗前后行数", "至少 4 张图，每张有标题和一句结论", "给出 3 条能照着做的建议（加购 / 下架 / 倾斜）"],
            "boundary": "不做实时更新、不预测具体某个人会不会借、不抓图书馆网站任何需要登录的页面",
            "data_compliance": "流水由图书馆勤工同学按流程申请导出，已去掉姓名、学号、学院，只保留读者类型；只在本地分析，不公开原始数据。",
        },
        "reflection": [
            {"q": "你最初想做的方向是什么？调研和筛选之后，你对“能用 Python 解决的真问题”的理解发生了什么变化？", "a": "一开始想做食堂排队，觉得大家都关心。查了一圈发现要自己采集排队数据，一周根本采不够。后来想明白：真问题不是“大家抱怨的问题”，而是“我拿得到数据、能用代码验证的问题”。"},
            {"q": "选定这条问题时，你最看重哪一点？为什么？", "a": "最看重数据真的能拿到。第 6 条有勤工同学能帮我按流程导出，字段也清楚；而且采购老师会看，不是做完就扔。"},
            {"q": "在 AI 帮你调研和分析的过程中，有什么判断是你自己做的、AI 替代不了的？", "a": "AI 列了十几条，第一条就是食堂排队，看起来很热。是我自己把它否掉的，因为我知道没人会帮我连续数两周窗口。选借阅数据也是我拍的板。"},
        ],
    },
    "P2": {
        "form": "data_analysis",
        "candidates": [
            {"id": 1, "name": "纯 pandas 清洗 + matplotlib 出图 + 手写 HTML 报告", "desc": "读 CSV、清洗、按分类汇总、画图、把数字填进一页报告", "path": "pandas + matplotlib + 标准库 html", "data_need": "借阅流水 CSV 一份", "diff": "最常规、最稳，适合我现在的水平"},
            {"id": 2, "name": "只用一个 Jupyter Notebook 做完", "desc": "所有代码在 notebook 里，边写边看图", "path": "jupyter + pandas + matplotlib", "data_need": "同上", "diff": "交互方便，但同学没法一条命令复现"},
            {"id": 3, "name": "抓豆瓣评分一起分析", "desc": "爬豆瓣图书评分和借阅数据合并，看“高分书是不是也借得多”", "path": "requests + BeautifulSoup + pandas", "data_need": "借阅流水 + 豆瓣页面", "diff": "多一个评分维度，但要抓页面、有反爬和条款风险"},
            {"id": 4, "name": "聚类图书做推荐", "desc": "按借阅特征把书分成几群，给每群起名字", "path": "scikit-learn KMeans + pandas", "data_need": "借阅流水（需要按书聚合）", "diff": "有“模型感”，但对采购建议帮助不大"},
            {"id": 5, "name": "Streamlit 交互看板", "desc": "做一个能筛选分类的网页看板", "path": "streamlit + pandas + plotly", "data_need": "同上", "diff": "交互好，但部署和截图麻烦，老师未必点开"},
            {"id": 6, "name": "命令行工具 + 一页 HTML 报告（选定）", "desc": "python src/main.py --data 路径 一条命令出图、出表、出报告", "path": "pandas + matplotlib + 标准库 csv/html", "data_need": "借阅流水 CSV + 一份图书分类对照表", "diff": "可复现、交付轻、报告老师直接能看"},
        ],
        "scores": [
            {"id": 1, "value": 3, "feasible": 3, "unique": 2, "verifiable": 3},
            {"id": 2, "value": 2, "feasible": 3, "unique": 1, "verifiable": 2},
            {"id": 3, "value": 3, "feasible": 2, "unique": 3, "verifiable": 2},
            {"id": 4, "value": 2, "feasible": 2, "unique": 2, "verifiable": 2},
            {"id": 5, "value": 3, "feasible": 2, "unique": 2, "verifiable": 2},
            {"id": 6, "value": 3, "feasible": 3, "unique": 3, "verifiable": 3},
        ],
        "selected": {"id": 6, "reason": "它和第 1 条其实是一路人，但我把交付方式改成了“一条命令 + 一页报告”：老师不用装环境，看报告就行；我也能用同一份数据反复跑。没选第 3 条是因为爬豆瓣有条款风险，而且我爬虫只照着写过一次。"},
        "co_creation": [
            {"round": 1, "human_ideas": ["能不能不只给加购清单，再给一个“可以下架或调拨”的清单？图书馆书架也紧张。", "报告里想放一张“借阅次数 ÷ 馆藏册数”的排行，这个比值高才说明册数不够。"],
             "ai_inspired": ["受你的启发，我有一个新想法：把每本书算一个“供需比 = 借阅次数 ÷ 馆藏册数”，按比值排序，前 12 本进加购清单；同时把“超过 12 个月零借阅”的书单列出来作为下架候选。", "报告可以分成两页半：一页图、一页清单，老师只要看第一页就知道结论。"]},
            {"round": 2, "human_ideas": ["清洗时如果遇到“馆藏册数 = 0”的记录怎么算？是不是要单独标出来？", "想让报告第一行就写清楚数据是哪天导出的、一共多少条，不然不知道新不新。"],
             "ai_inspired": ["受你的启发，我有一个新想法：把馆藏为 0 的记录单独计数、不参与比值计算，并在报告开头放一个“数据说明”小块：导出日期、原始行数、清洗后行数、剔除原因。"]},
        ],
        "product_name": "借阅雷达",
        "one_liner": "用 Python 清洗 2.3 万条借阅记录，找出高需求低库存和长期零借阅的书，生成一页能照着执行的采购建议。",
        "features": [
            {"name": "清洗与对账", "points": "读入原始 CSV → 去重、补缺失、统一分类名、剔除馆藏为 0 → 输出清洗后 CSV 与清洗日志（前后行数、剔除原因）", "value": "后面所有数字都靠这一步，清洗说不清结论就没人信", "innovation": "每一步剔除都写进日志并打印在终端", "trace": "人的第 2 轮点子（数据说明块）"},
            {"name": "供需比排行", "points": "按书聚合借阅次数，算 借阅次数 ÷ 馆藏册数，输出高需求低库存 Top 12 与零借阅超 12 个月清单", "value": "直接回答“该买什么、该停什么”", "innovation": "用供需比而不是单看借阅次数，避免“借得多是因为册数多”的误判", "trace": "人的第 1 轮点子"},
            {"name": "一页报告与图表", "points": "生成 4 张图（分类借阅量 Top 6、供需比 Top 6 对比、月度借阅趋势、零借阅分布）+ 一页 HTML 报告，含 3 条建议", "value": "采购老师 10 分钟能看完并做决定", "innovation": "每张图下面强制写一句结论；报告可直接打印", "trace": "方案差异（命令行 + 静态报告）"},
        ],
        "data_plan": {
            "sources": ["图书馆借阅流水 CSV（勤工同学按流程申请导出，去标识，2025-09-01 至 2026-10-31，共 23,418 行）", "图书馆公开的《中图法》分类简表（网页上可查，用于统一分类名）", "样本外验证：随机抽 30 行请勤工同学人工核对书名与分类（模拟抽查，结果记在 P3）"],
            "fields": [
                {"name": "book_id", "type": "字符串", "desc": "图书条码（唯一）", "example": "B102394"},
                {"name": "title", "type": "字符串", "desc": "书名", "example": "数据科学导论"},
                {"name": "category", "type": "字符串", "desc": "分类名（可能有别名）", "example": "计算机 / 计算机技术 / TP3"},
                {"name": "borrow_date", "type": "日期", "desc": "借出日期", "example": "2026-03-14"},
                {"name": "return_date", "type": "日期", "desc": "归还日期，空表示未还", "example": "2026-04-02"},
                {"name": "reader_type", "type": "字符串", "desc": "读者类型（本科生/研究生/教师）", "example": "本科生"},
                {"name": "copies", "type": "整数", "desc": "该书馆藏册数（来自馆藏表，按 book_id 合并）", "example": "12"},
            ],
            "cleaning": ["去重：完全相同的（book_id, borrow_date, reader_type）只留一条", "缺失：return_date 为空视为“在借”，保留；category 为空按书名关键词补，补不上归“未分类”", "别名统一：计算机 / 计算机技术 / TP3 统一为“计算机”等 4 组", "异常：借期超过 180 天的记录标为“疑似未还”，不参与趋势图但参与计数", "剔除：copies = 0 的 88 行单独计数，不参与供需比"],
            "flow": "data/raw/borrow.csv → src/clean.py → data/clean/borrow_clean.csv（+ clean_log.json）→ src/analyze.py → outputs/figures/*.png + outputs/采购建议.csv → src/report.py → outputs/report.html",
            "compliance": "数据由图书馆按流程导出，已去姓名、学号、学院，只保留读者类型；仅本地分析，不公开原始流水；报告只放聚合结果与书名，不放任何个人信息。",
        },
        "analysis_plan": [
            {"question": "各类图书的借阅量差距有多大？", "method": "按统一后的 category 计数，取 Top 6", "output": "横向柱状图“分类借阅量 Top 6”"},
            {"question": "哪些书借得凶但馆里册数少？", "method": "按书聚合借阅次数 ÷ 馆藏册数，取 Top 12", "output": "成对柱状图“借阅次数 vs 馆藏册数 Top 6” + CSV 清单"},
            {"question": "借阅量有没有学期波动？", "method": "按 borrow_date 按月计数", "output": "折线图“月度借阅趋势（2025-09 至 2026-10）”"},
            {"question": "有多少书长期没人借？", "method": "最近一次借阅日期早于 2025-10-31 或从未借出，按分类计数", "output": "柱状图“零借阅超 12 个月图书分布” + 清单"},
        ],
        "acceptance": [
            {"feature": "清洗与对账", "criterion": "脚本 3 分钟内跑完，退出码 0；终端打印清洗前后行数与每类剔除数"},
            {"feature": "清洗与对账", "criterion": "清洗后缺失率 < 5%，且报告里写明前后行数"},
            {"feature": "一页报告与图表", "criterion": "至少 4 张图，每张有标题和一句结论"},
            {"feature": "供需比排行", "criterion": "输出 12 本加购清单和 3 条能照着做的建议"},
        ],
        "boundary": "不做实时更新；不预测个人借阅行为；不抓需要登录的页面；不做交互式看板。",
        "human_edits": ["把 AI 初稿里的“借阅次数 Top 12”改成了“供需比 Top 12”，理由写进了共创第 1 轮", "给报告开头加了“数据说明”块（导出日期 / 原始行数 / 清洗后行数），AI 原来没写", "把 AI 写的“建议加大采购力度”改成具体数字：“供需比大于 10 的 12 本，按每本加购 5 册估算，约 60 册”"],
        "ai_review": [
            {"issue": "借阅流水里 category 有 4 组别名，不统一会让分类图失真", "adopted": True, "decision": "采纳，清洗步骤里加别名统一"},
            {"issue": "return_date 为空的记录直接删掉会低估在借的书", "adopted": True, "decision": "采纳，改为标记“在借”保留"},
            {"issue": "要不要顺手做一个预测下学期借阅量的模型", "adopted": False, "decision": "不采纳，数据只有一年，预测不可靠，而且采购老师要的是清单不是预测"},
        ],
        "build_prompt": "请帮我用 Python 做一个“借阅雷达”数据分析小项目，要求如下：\n1. 环境：Python 3.10+，只用 pandas、matplotlib 和标准库；不要联网。\n2. 输入：data/raw/borrow.csv，列为 book_id,title,category,borrow_date,return_date,reader_type,copies；先放一份 50 行的示例数据（覆盖 6 个分类、含 2 组别名、2 条重复、1 条 copies=0）保证能直接跑通。\n3. 清洗（src/clean.py）：去重；return_date 为空标记为“在借”保留；category 别名统一（计算机/计算机技术/TP3 → 计算机 等 4 组）；借期超过 180 天标记“疑似未还”；copies=0 的单独计数不参与比值；输出 data/clean/borrow_clean.csv 与 data/clean/clean_log.json，并在终端打印清洗前后行数与各类剔除数。\n4. 分析（src/analyze.py）：按分类统计借阅量取 Top 6；按书聚合借阅次数，算 供需比=借阅次数/馆藏册数，取 Top 12；按月统计借阅量；统计最近一次借阅早于 2025-10-31 或从未借出的书；图表保存到 outputs/figures/（PNG，150 dpi，中文正常显示），清单保存到 outputs/采购建议.csv。\n5. 报告（src/report.py）：生成 outputs/report.html，一页，包含数据说明块、4 张图（每张有标题和一句结论）、12 本加购清单、零借阅清单、3 条建议。\n6. 入口：python src/main.py --data data/raw/borrow.csv 一次跑完以上全部步骤。\n7. 交付：代码放 src/；跑完后把 src/、data/clean/、outputs/ 复制一份到 versions/v0.1/；并把图表与结论整理成 versions/v0.1-成果预览.html（单文件、内联 SVG 或内嵌 PNG、无外链、无 emoji、≤2MB）。\n8. 验收：脚本 3 分钟内跑完退出码 0；终端打印清洗前后行数；至少 4 张图；报告含 3 条建议。",
        "reflection": [
            {"q": "四维评分里，哪一项你给分最犹豫？为什么？", "a": "独特性最犹豫。方案 6 和方案 1 都是 pandas 加画图，我给方案 6 打了 3 分是因为交付方式不一样，其实心里有点虚。"},
            {"q": "两轮共创里，你提的点子中哪一个最后真的进了方案？它是怎么来的？", "a": "供需比。是我自己整理数据的时候想到的：光看借阅次数，借得多的书可能只是册数多。我就提了能不能算一个比值，后来真成了第二个功能。"},
            {"q": "如果只用一句话向同学介绍你的项目，你会怎么说？这个说法和你最初想的一样吗？", "a": "“用 Python 把图书馆两万条借阅记录变成一页采购建议。”比一开始想的“帮图书馆买书”具体多了，一开始连数据是什么都不知道。"},
        ],
    },
    "P3": {
        "v0_1": {"dir": "versions/v0.1", "preview": "versions/v0.1-成果预览.html", "note": "V0.1 只有 2 张图、没有零借阅清单，报告里也没写清洗前后行数"},
        "test_tasks": [
            {"id": 1, "task": "用 data/raw/borrow.csv 原样跑 python src/main.py --data data/raw/borrow.csv，看终端是否报错、outputs/ 是否生成 4 张图与 report.html", "confirmed": True},
            {"id": 2, "task": "打开 outputs/report.html，不看代码，找“最该加购的书是哪几本”和“数据从哪来”，记下花了几分钟", "confirmed": True},
        ],
        "ai_tests": [
            {"persona": "第一次看报告的同班同学", "task": "任务 2", "steps": "打开 report.html，先看最上面的数字，再往下找图", "result": "很快找到“Top 12”清单；但问“数据是哪天的”时翻了半天，报告里没有", "tag": "?", "consistency": "一致"},
            {"persona": "图书馆采购老师（模拟）", "task": "任务 2", "steps": "先看结论，再看清单，最后看清洗说明", "result": "认为“供需比”有说服力；但清单只有书名，没有馆藏册数，下单前还要自己查", "tag": "-", "consistency": "一致"},
            {"persona": "学过一点数据的助教", "task": "任务 1", "steps": "读代码，看 clean.py 的去重逻辑，跑一遍", "result": "指出 return_date 为空的 412 条被直接删掉了，会低估在借的书；run 完终端只打印“done”", "tag": "-", "consistency": "一致"},
            {"persona": "想照着复现的学弟", "task": "任务 1", "steps": "在自己电脑上装 pandas、matplotlib，复制命令运行", "result": "能跑，但图表里中文全是方框，报告里没写怎么解决", "tag": "-", "consistency": "未标注"},
            {"persona": "想看“该停哪些书”的馆员", "task": "任务 2", "steps": "在报告里找零借阅的书", "result": "没找到零借阅清单，V0.1 里只有一张分类图", "tag": "!", "consistency": "一致"},
        ],
        "human_tests": [
            {"tester": "室友小林（同班，没做过数据分析）", "action": "任务 2：打开 report.html 找最该加购的书", "quote": "“十二本倒是看到了，但数据是哪天导出的？我哪知道这数新不新。”", "tag": "?"},
            {"tester": "图书馆勤工的小周", "action": "任务 1：跑命令，然后看清单", "quote": "“跑是跑起来了，终端就打了个 done，行数一个没打。清单里没有馆藏册数，我下单还得回去查。”", "tag": "-"},
        ],
        "run_checks": [
            {"item": "从头跑通", "result": "python src/main.py --data data/raw/borrow.csv 退出码 0，耗时 8.4 秒（V0.1：7.9 秒）", "passed": True},
            {"item": "清洗前后行数", "result": "23,418 → 22,906（去重 312、别名统一 0 行增减、copies=0 剔除 88、疑似未还 112 保留并标记）", "passed": True},
            {"item": "清洗后缺失率", "result": "category 缺失 0.31%，return_date 空 1.76%（均为在借，按规则保留），合计 < 5%", "passed": True},
            {"item": "中文显示", "result": "V0.1 图表中文为方框；V0.2 设置 rcParams 字体后正常（用 30 行样本目视检查）", "passed": True},
            {"item": "异常输入：缺列", "result": "V0.1 直接抛 KeyError 堆栈；V0.2 提示“缺少列：copies”，退出码 1", "passed": True},
        ],
        "issue_stats": [
            {"type": "+", "count": 3, "ratio": "27%", "common_need": "供需比排行有说服力、报告能直接看"},
            {"type": "-", "count": 4, "ratio": "36%", "common_need": "清单缺馆藏册数、清洗过程不可见、中文乱码、空值处理"},
            {"type": "?", "count": 2, "ratio": "18%", "common_need": "不知道数据是哪天导出的"},
            {"type": "!", "count": 2, "ratio": "18%", "common_need": "想要零借阅清单"},
        ],
        "decisions": [
            {"issue": "报告里没有写数据导出日期与清洗前后行数", "impact": "中", "effort": "低", "decision": "改", "why": "两个人都在问数据新不新，加一个数据说明块只要改报告模板几行字，很划算。"},
            {"issue": "加购清单缺馆藏册数，下单还要回去查", "impact": "高", "effort": "低", "decision": "改", "why": "采购老师是要照着下单的，清单里没有册数就得多一道手工活，等于没帮上忙。"},
            {"issue": "return_date 为空被直接删掉", "impact": "高", "effort": "中", "decision": "改", "why": "把在借的书删掉会让借阅次数偏少，结论就不准了，这是数据错误不是美观问题。"},
            {"issue": "中文图表显示为方框", "impact": "中", "effort": "低", "decision": "改", "why": "图是给老师看的，方框等于没图。"},
            {"issue": "要不要做一个可以筛选分类的交互看板", "impact": "低", "effort": "高", "decision": "不改", "why": "老师看的是静态报告，交互看板要额外部署，这次时间不够，也不是最要紧的问题。"},
        ],
        "ai_reviewed_plans": [
            {"issue": "数据说明块 + 清单加馆藏册数列", "plan": "report.py 开头加“数据说明”卡片（导出日期、原始行数、清洗后行数、剔除原因）；采购建议.csv 增加 copies 列并渲染到报告表格", "human_audit": "同意"},
            {"issue": "空 return_date 保留并标记在借", "plan": "clean.py 不再 dropna(return_date)，改为新增列 status=在借/已还；趋势图只统计已还记录", "human_audit": "调整"},
            {"issue": "中文显示与异常输入提示", "plan": "main.py 开头统一设置 matplotlib 中文字体与负号；读入 CSV 后先检查必需列，缺列给出中文提示并退出码 1", "human_audit": "同意"},
        ],
        "changes": [
            {"feedback": "室友与采购老师模拟都问“数据是哪天导出的”", "v01_issue": "V0.1 的 report.html 没有数据说明块", "v02_change": "V0.2 报告开头新增“数据说明”卡片：导出日期 2026-10-31、原始 23,418 行、清洗后 22,906 行、剔除原因", "verified": True},
            {"feedback": "清单没有馆藏册数，下单要回去查", "v01_issue": "V0.1 的 采购建议.csv 只有 book_id,title,borrow_count,ratio 四列", "v02_change": "V0.2 增加 copies 列，报告表格显示“借阅次数 / 馆藏册数 / 供需比”三列", "verified": True},
            {"feedback": "助教指出空 return_date 被删、中文乱码、缺列报错不友好", "v01_issue": "V0.1 clean.py 第 23 行 dropna(subset=['return_date'])，未设中文字体，缺列直接抛 KeyError", "v02_change": "V0.2 clean.py 改为标记 status=在借；main.py 设 rcParams 中文字体；读入后检查必需列并给中文提示", "verified": True},
        ],
        "iteration_instruction": "请在当前项目上做以下修改，改完后把 src/、data/clean/、outputs/ 复制到 versions/v0.2/，并重新生成 versions/v0.2-成果预览.html：\n1. 修改 src/clean.py：不要删除 return_date 为空的记录，新增列 status（在借/已还），清洗日志里记“在借 N 条”。\n2. 修改 src/report.py：报告开头新增“数据说明”卡片（导出日期、原始行数、清洗后行数、每类剔除数）；加购清单表格增加“馆藏册数”和“供需比”两列。\n3. 修改 src/main.py：开头设置 matplotlib 中文字体；读入 CSV 后先检查必需列，缺列时打印“缺少列：xxx”并以退出码 1 结束。\n4. 重新运行并把 outputs/采购建议.csv、outputs/report.html、outputs/figures/ 同步更新。",
        "v0_2": {"dir": "versions/v0.2", "preview": "versions/v0.2-成果预览.html", "note": "V0.2：4 张图、清单含馆藏册数与供需比、数据说明块、缺列中文提示"},
        "regression": [
            {"item": "python src/main.py --data data/raw/borrow.csv 退出码 0，耗时 8.4 秒", "passed": True},
            {"item": "清洗后 22,906 行，缺失率 2.07% < 5%", "passed": True},
            {"item": "4 张图齐全，每张有标题与一句结论；中文显示正常", "passed": True},
            {"item": "报告含 3 条建议与 12 本加购清单（含馆藏册数、供需比）", "passed": True},
            {"item": "缺列输入：提示“缺少列：copies”，退出码 1", "passed": True},
        ],
        "reflection": [
            {"q": "测试里哪一条反馈最出乎你的意料？它来自 AI 模拟还是真实测试？", "a": "室友问“数据是哪天导出的”最出乎意料，来自真实测试。我自己做的时候根本没想过要看日期，以为图出来就行了。"},
            {"q": "在“改 / 不改”的决定里，哪一条最难？你最后怎么权衡的？", "a": "交互看板最难取舍。看起来最酷，但老师看的是静态报告，做出来大概率没人用。最后决定不改，把时间留给清洗的 bug。"},
            {"q": "从 V0.1 到 V0.2，你认为最关键的一处改动是什么？为什么？", "a": "把空归还日期从删掉改成标“在借”。这是数据错误，不改的话借阅次数是偏低的，后面所有排行都不可信。"},
        ],
    },
    "P4": {
        "method": "这个项目做下来我记住三句话。第一，先看数据长什么样再想怎么分析：我一开始想画五张图，打开 CSV 才发现分类名有四种写法，光统一就改了一下午。第二，清洗的每一步都要留痕：前后多少行、剔了什么都打印出来，不然别人问一句“这数怎么来的”我就答不上。第三，改不改让看报告的人说了算：室友问的那句“数据是哪天导出的”比我自己的十个想法都值钱。写代码上也有收获：先把最小的一步跑通再往上加，路径写成参数不要写死，中间结果存成文件方便回头查。",
        "four_f": {
            "facts": "我做了 P1 选题（从 10 条里圈了 3 条选借阅数据）、P2 方案与数据设计（6 个候选、四维打分、两轮共创定了供需比）、P3 测试迭代（5 组模拟测试、2 位真人、5 项运行检查、改了 4 条不改 1 条），最后写出清洗、分析、报告三个脚本和 V0.2 报告。",
            "feelings": "最开始拿到两万多行 CSV 有点发怵，怕自己写不出来。第一次跑通看到四张图出来的时候特别有成就感，在宿舍喊了一声。最受挫的是中文全变方框，查了半小时才知道要设字体。",
            "findings": "发现“能借到数据”比“问题听起来有意思”重要得多；也发现 AI 写的代码能跑，但它不知道我们图书馆的分类名有别名，这些得我自己看数据才发现。对用户的新认识是：老师要的不是图，是能照着下单的清单。",
            "future": "以后做数据类的东西我会先花半小时看数据字典和样本，再动手写代码。这学期学完 pandas，寒假想把清洗日志做成一个可配置的检查清单，还想试试用同样的方法分析一下食堂的消费流水。",
        },
        "human_confirmed": True,
        "archive_file": "P4-项目档案.html",
        "size_bytes": 0,
    },
}

META = {"schema": "pyp-archive-meta-v1", "student": EVIDENCE["student"], "project": EVIDENCE["project"],
        "timeline": EVIDENCE["timeline"]}

# --------------------------------------------------------------------------
# 二、V0.2 成果预览页（内嵌进档案）
# --------------------------------------------------------------------------
PRODUCT_V02 = """<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>借阅雷达 · V0.2 成果预览</title>
<style>
:root{--ink:#1f2328;--dim:#5b6470;--line:rgba(31,35,40,.14);--accent:#1f5f8b;--accent-soft:rgba(31,95,139,.10);--warm:#b8763e;--bg:#f6f7f4;--card:#fff}
*{margin:0;padding:0;box-sizing:border-box}
body{background:var(--bg);color:var(--ink);font:15px/1.7 "Microsoft YaHei","PingFang SC","Noto Sans SC",system-ui,sans-serif}
.page{max-width:900px;margin:0 auto;padding:26px 22px 40px}
.bar{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:12px;color:var(--dim);padding-bottom:10px;border-bottom:1px solid var(--line)}
.bar b{color:var(--accent)}
h1{font-size:26px;line-height:1.3;margin:16px 0 4px}
.sub{color:var(--dim);font-size:14px}
h2{font-size:18px;margin:24px 0 8px;padding-left:10px;border-left:4px solid var(--accent)}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;margin:10px 0}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:12px 0}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.kpi b{display:block;font-size:24px;color:var(--accent);line-height:1.2}
.kpi span{font-size:12px;color:var(--dim)}
pre{background:#eef2f6;border:1px solid var(--line);border-radius:8px;padding:10px 12px;font-size:13px;overflow:auto}
table{width:100%;border-collapse:collapse;font-size:13.5px;margin:8px 0}
th,td{border:1px solid var(--line);padding:6px 8px;text-align:left}
th{background:var(--accent-soft)}
.note{font-size:13px;color:var(--dim)}
.fig{margin:10px 0 16px}
.fig .cap{font-size:13.5px;margin-top:4px}
.fig .cap b{color:var(--accent)}
ol{padding-left:20px}
.footer{text-align:center;font-size:12px;color:var(--dim);margin-top:30px;padding-top:12px;border-top:1px solid var(--line)}
</style>
</head>
<body>
<div class="page">
  <div class="bar"><span><b>《Python语言程序设计》</b> Python 真实项目</span><span>教材配套：高等教育出版社《智能时代的Python程序设计》</span><span>V0.2 成果预览</span><span>苏晓航 / 2026020117 / 2026级软件工程1班</span><span>2026-11-24</span></div>
  <h1>借阅雷达：23,418 条借阅记录里，找出最该加购的 12 本书</h1>
  <p class="sub">数据：图书馆去标识借阅流水（2025-09-01 至 2026-10-31）· 由 python src/main.py 生成</p>

  <h2>怎么运行</h2>
  <div class="card">
<pre>python -m pip install pandas matplotlib
python src/main.py --data data/raw/borrow.csv</pre>
    <p class="note">环境：Python 3.11，pandas 2.2，matplotlib 3.8。运行约 8.4 秒，输出 4 张图、采购建议.csv 与本页 report.html。</p>
  </div>

  <h2>数据说明</h2>
  <div class="card">
    <p>导出日期 2026-10-31 · 原始 23,418 行 → 清洗后 22,906 行（去重 312 行；copies=0 剔除 88 行；疑似未还 112 行保留并标记；在借 412 条保留并标记 status=在借）· 清洗后缺失率 2.07%</p>
  </div>

  <div class="kpis">
    <div class="kpi"><b>23,418</b><span>借阅记录（原始）</span></div>
    <div class="kpi"><b>1,204</b><span>涉及图书（种）</span></div>
    <div class="kpi"><b>12</b><span>高需求低库存（供需比 &gt; 10）</span></div>
    <div class="kpi"><b>37</b><span>零借阅超 12 个月（种）</span></div>
  </div>

  <h2>图 1 分类借阅量 Top 6</h2>
  <div class="fig">
    <svg viewBox="0 0 680 236" width="100%" role="img" aria-label="分类借阅量 Top 6 横向柱状图">
      <rect x="0" y="0" width="680" height="236" fill="#ffffff"/>
      <text x="105" y="16" font-size="12" fill="#5b6470" text-anchor="end">计算机</text>
      <rect x="112" y="6" width="420" height="16" fill="#1f5f8b"/><text x="538" y="19" font-size="12" fill="#1f2328">6,842</text>
      <text x="105" y="50" font-size="12" fill="#5b6470" text-anchor="end">文学</text>
      <rect x="112" y="40" width="326" height="16" fill="#1f5f8b"/><text x="444" y="53" font-size="12" fill="#1f2328">5,310</text>
      <text x="105" y="84" font-size="12" fill="#5b6470" text-anchor="end">经济管理</text>
      <rect x="112" y="74" width="240" height="16" fill="#1f5f8b"/><text x="358" y="87" font-size="12" fill="#1f2328">3,905</text>
      <text x="105" y="118" font-size="12" fill="#5b6470" text-anchor="end">外语</text>
      <rect x="112" y="108" width="170" height="16" fill="#1f5f8b"/><text x="288" y="121" font-size="12" fill="#1f2328">2,764</text>
      <text x="105" y="152" font-size="12" fill="#5b6470" text-anchor="end">数学</text>
      <rect x="112" y="142" width="129" height="16" fill="#1f5f8b"/><text x="247" y="155" font-size="12" fill="#1f2328">2,108</text>
      <text x="105" y="186" font-size="12" fill="#5b6470" text-anchor="end">历史地理</text>
      <rect x="112" y="176" width="91" height="16" fill="#1f5f8b"/><text x="209" y="189" font-size="12" fill="#1f2328">1,476</text>
      <text x="112" y="220" font-size="11.5" fill="#5b6470">横轴：借阅次数（次）</text>
    </svg>
    <p class="cap"><b>结论：</b>计算机类借阅量 6,842 次排第一，占全部借阅的 29.9%，是采购最该倾斜的方向。</p>
  </div>

  <h2>图 2 高需求低库存 Top 6：借阅次数 vs 馆藏册数</h2>
  <div class="fig">
    <svg viewBox="0 0 680 300" width="100%" role="img" aria-label="借阅次数与馆藏册数成对柱状图">
      <rect x="0" y="0" width="680" height="300" fill="#ffffff"/>
      <rect x="150" y="4" width="10" height="10" fill="#1f5f8b"/><text x="164" y="13" font-size="11.5" fill="#5b6470">借阅次数</text>
      <rect x="240" y="4" width="10" height="10" fill="#b8763e"/><text x="254" y="13" font-size="11.5" fill="#5b6470">馆藏册数</text>
      <text x="140" y="44" font-size="12" fill="#1f2328" text-anchor="end">数据科学导论</text>
      <rect x="146" y="32" width="420" height="12" fill="#1f5f8b"/><text x="572" y="42" font-size="11.5">214</text>
      <rect x="146" y="46" width="24" height="10" fill="#b8763e"/><text x="176" y="55" font-size="11.5">12</text>
      <text x="140" y="88" font-size="12" fill="#1f2328" text-anchor="end">Python 数据分析</text>
      <rect x="146" y="76" width="389" height="12" fill="#1f5f8b"/><text x="541" y="86" font-size="11.5">198</text>
      <rect x="146" y="90" width="29" height="10" fill="#b8763e"/><text x="181" y="99" font-size="11.5">15</text>
      <text x="140" y="132" font-size="12" fill="#1f2328" text-anchor="end">考研数学复习全书</text>
      <rect x="146" y="120" width="367" height="12" fill="#1f5f8b"/><text x="519" y="130" font-size="11.5">187</text>
      <rect x="146" y="134" width="39" height="10" fill="#b8763e"/><text x="191" y="143" font-size="11.5">20</text>
      <text x="140" y="176" font-size="12" fill="#1f2328" text-anchor="end">人工智能：现代方法</text>
      <rect x="146" y="164" width="324" height="12" fill="#1f5f8b"/><text x="476" y="174" font-size="11.5">165</text>
      <rect x="146" y="178" width="18" height="10" fill="#b8763e"/><text x="170" y="187" font-size="11.5">9</text>
      <text x="140" y="220" font-size="12" fill="#1f2328" text-anchor="end">深度学习入门</text>
      <rect x="146" y="208" width="298" height="12" fill="#1f5f8b"/><text x="450" y="218" font-size="11.5">152</text>
      <rect x="146" y="222" width="22" height="10" fill="#b8763e"/><text x="174" y="231" font-size="11.5">11</text>
      <text x="140" y="264" font-size="12" fill="#1f2328" text-anchor="end">经济学原理</text>
      <rect x="146" y="252" width="277" height="12" fill="#1f5f8b"/><text x="429" y="262" font-size="11.5">141</text>
      <rect x="146" y="266" width="35" height="10" fill="#b8763e"/><text x="187" y="275" font-size="11.5">18</text>
    </svg>
    <p class="cap"><b>结论：</b>《数据科学导论》一年被借 214 次，馆里只有 12 册（供需比 17.8），是最该加购的一本。</p>
  </div>

  <h2>加购清单 Top 6（完整 12 本见 outputs/采购建议.csv）</h2>
  <table>
    <tr><th>排名</th><th>书名</th><th>分类</th><th>借阅次数</th><th>馆藏册数</th><th>供需比</th></tr>
    <tr><td>1</td><td>数据科学导论</td><td>计算机</td><td>214</td><td>12</td><td>17.8</td></tr>
    <tr><td>2</td><td>Python 数据分析</td><td>计算机</td><td>198</td><td>15</td><td>13.2</td></tr>
    <tr><td>3</td><td>考研数学复习全书</td><td>数学</td><td>187</td><td>20</td><td>9.4</td></tr>
    <tr><td>4</td><td>人工智能：现代方法</td><td>计算机</td><td>165</td><td>9</td><td>18.3</td></tr>
    <tr><td>5</td><td>深度学习入门</td><td>计算机</td><td>152</td><td>11</td><td>13.8</td></tr>
    <tr><td>6</td><td>经济学原理</td><td>经济管理</td><td>141</td><td>18</td><td>7.8</td></tr>
  </table>

  <h2>三条建议</h2>
  <div class="card">
    <ol>
      <li>供需比大于 10 的 12 本图书优先加购，按每本 5 册估算约 60 册；其中《数据科学导论》《人工智能：现代方法》《深度学习入门》供需比最高，建议各加 8 册。</li>
      <li>零借阅超过 12 个月的 37 种图书（清单见 outputs/采购建议.csv 的“零借阅”表）建议下架或调拨到分馆，腾出书架。</li>
      <li>计算机类借阅占 29.9%，下学期新书采购预算向计算机类倾斜，重点补数据科学与人工智能方向。</li>
    </ol>
  </div>

  <div class="footer">《Python语言程序设计》课程组</div>
</div>
</body>
</html>
"""


# --------------------------------------------------------------------------
# 三、档案 HTML 生成
# --------------------------------------------------------------------------
def esc(s):
    return (str(s if s is not None else "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def jblock(obj):
    """JSON 放进 <script> 块：< 转义为 \\u003c，防止提前闭合。"""
    return json.dumps(obj, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e")


def table(headers, rows):
    h = "".join("<th>%s</th>" % esc(x) for x in headers)
    body = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % esc(c) for c in r) for r in rows)
    return "<table><thead><tr>%s</tr></thead><tbody>%s</tbody></table>" % (h, body)


def qa_list(items):
    out = []
    for i, it in enumerate(items, 1):
        out.append('<p class="q">%d. %s</p><p class="a">%s</p>' % (i, esc(it["q"]), esc(it["a"])))
    return "".join(out)


def build():
    ev = EVIDENCE
    p1, p2, p3, p4 = ev["P1"], ev["P2"], ev["P3"], ev["P4"]
    st = ev["student"]
    pj = ev["project"]
    FORM_CN = {"data_analysis": "数据分析与可视化", "tool": "自动化小工具", "model": "预测与分类小模型"}
    size_placeholder = "<!--SIZE-->"

    # 1 基本信息
    s1 = '<div class="card">' + table(["项", "内容"], [
        ["姓名", st["name"]], ["学号", st["student_id"]], ["班级", st["class"]], ["专业", st["major"]],
        ["项目名", pj["name"]], ["形态", "%s（%s）" % (FORM_CN.get(pj["form"], pj["form"]), pj["form"])],
        ["一句话主张", pj["one_liner"]], ["Python 基础", st["python_level"]], ["完成日期", ev["timeline"]["P4"][:10]],
    ]) + "</div>"

    # 2 时间线
    s2 = '<div class="card">' + table(["阶段", "完成时间", "产出"], [
        ["P1 问题定义", ev["timeline"]["P1"].replace("T", " ")[:16], "问题定义卡、候选问题 10 条、问题陈述定稿"],
        ["P2 方案与数据设计", ev["timeline"]["P2"].replace("T", " ")[:16], "候选方案 6 个、四维评分、数据与分析方案、构建指令"],
        ["P3 构建·测试·迭代", ev["timeline"]["P3"].replace("T", " ")[:16], "V0.1 → 模拟测试 5 组 + 真人 2 位 → V0.2、回归清单"],
        ["P4 档案与反思", ev["timeline"]["P4"].replace("T", " ")[:16], "《项目档案》HTML（本文件）"],
    ]) + "</div>"

    # 3 最终产品
    s3 = ('<div class="card"><p>V0.2 成果预览已内嵌在本档案里，点下面的按钮展开（约 10 秒）。也可以直接打开 '
          '<code>versions/v0.2-成果预览.html</code>。</p>'
          '<p><button class="btn" type="button" id="runBtn" onclick="togglePreview()">查看最终成果预览</button></p>'
          '<div id="pvWrap" style="display:none;margin-top:12px;border:1px solid var(--line);border-radius:10px;overflow:hidden">'
          '<iframe id="pvFrame" title="V0.2 成果预览" style="width:100%;height:760px;border:0;background:#fff"></iframe></div>'
          '<h3>怎么运行最终产品</h3>'
          '<pre>python -m pip install pandas matplotlib\npython src/main.py --data data/raw/borrow.csv</pre>'
          '<p class="note">环境：Python 3.11，pandas 2.2，matplotlib 3.8；示例数据：<code>data/raw/borrow.csv</code>（真实流水已去标识，示例含 50 行同结构样本）；'
          '预期输出：终端打印清洗前后行数，<code>outputs/figures/</code> 4 张图、<code>outputs/采购建议.csv</code>、<code>outputs/report.html</code>。</p></div>')

    # 4 成果物清单与关键内容
    pc = p1["problem_card"]
    p1_card = ('<div class="card"><h3>P1 问题定义</h3>' + table(["字段", "内容"], [
        ["目标用户", pc["user"]], ["使用场景", pc["scene"]], ["核心问题", pc["problem"]],
        ["输入数据", pc["input"]], ["输出成果", pc["output"]],
        ["成功标准", "；".join(pc["success_criteria"])], ["边界", pc["boundary"]], ["数据合规", pc["data_compliance"]],
    ]) + '<p class="q">选定理由（人写）</p><p class="a">%s</p>' % esc(p1["chosen"]["reason"]) +
        '<p class="q">问题陈述定稿（人写）</p><p class="a">%s</p></div>' % esc(p1["statement_final"]))

    feat_rows = [[f["name"], f["points"], f["value"], f["innovation"], f["trace"]] for f in p2["features"]]
    dp = p2["data_plan"]
    p2_card = ('<div class="card"><h3>P2 方案与数据设计</h3><p><b>%s</b> · %s</p>' % (esc(p2["product_name"]), esc(p2["one_liner"])) +
               "<p>核心功能：</p>" + table(["功能", "做什么", "价值", "创新点", "来源"], feat_rows) +
               "<p>数据来源：</p><ul>" + "".join("<li>%s</li>" % esc(x) for x in dp["sources"]) + "</ul>" +
               "<p>清洗步骤：</p><ol>" + "".join("<li>%s</li>" % esc(x) for x in dp["cleaning"]) + "</ol>" +
               "<p>数据流程：<code>%s</code></p>" % esc(dp["flow"]) +
               "<p>合规：%s</p>" % esc(dp["compliance"]) +
               "<p>分析方案：</p>" + table(["分析问题", "方法/指标", "图表或输出"],
                                        [[a["question"], a["method"], a["output"]] for a in p2["analysis_plan"]]) +
               '<p class="q">选型理由（人写）</p><p class="a">%s</p>' % esc(p2["selected"]["reason"]) +
               '<p class="q">人改写痕迹</p><ul>' + "".join("<li>%s</li>" % esc(x) for x in p2["human_edits"]) + "</ul></div>")

    rc_rows = [[c["item"], c["result"], "通过" if c["passed"] else "未通过"] for c in p3["run_checks"]]
    dec_rows = [[d["issue"], d["impact"], d["effort"], d["decision"], d["why"]] for d in p3["decisions"]]
    chg_rows = [[c["feedback"], c["v01_issue"], c["v02_change"], "已核对属实" if c["verified"] else "未核对"] for c in p3["changes"]]
    reg_rows = [[r["item"], "通过" if r["passed"] else "未通过"] for r in p3["regression"]]
    p3_card = ('<div class="card"><h3>P3 测试与迭代</h3>'
               "<p>版本：V0.1 → <code>%s</code>（%s）；V0.2 → <code>%s</code>（%s）</p>" % (
                   esc(p3["v0_1"]["dir"]), esc(p3["v0_1"]["note"]), esc(p3["v0_2"]["dir"]), esc(p3["v0_2"]["note"])) +
               "<p>运行与数据质量检查：</p>" + table(["检查项", "结果", "是否通过"], rc_rows) +
               "<p>改 / 不改决策（理由为人写原文）：</p>" + table(["问题", "影响", "成本", "决定", "理由"], dec_rows) +
               "<p>发现→改动对照表：</p>" + table(["来自哪条反馈", "V0.1 的问题", "V0.2 的改动", "核对"], chg_rows) +
               "<p>回归验收：</p>" + table(["验收项", "结果"], reg_rows) + "</div>")

    files_rows = [
        ["src/main.py", "入口：参数解析、调用 clean / analyze / report、设置中文字体、缺列检查"],
        ["src/clean.py", "清洗：去重、别名统一、在借标记、copies=0 剔除、写清洗日志"],
        ["src/analyze.py", "统计与画图：分类 Top 6、供需比 Top 12、月度趋势、零借阅"],
        ["src/report.py", "生成 outputs/report.html（一页报告）"],
        ["data/raw/borrow.csv", "原始借阅流水（去标识）"],
        ["data/clean/borrow_clean.csv", "清洗后 22,906 行；clean_log.json 为清洗日志"],
        ["outputs/figures/", "4 张图（PNG，150 dpi）"],
        ["outputs/采购建议.csv", "加购 Top 12 + 零借阅 37 种清单"],
        ["versions/v0.1/、versions/v0.2/", "两个版本的代码与输出快照；各带一份成果预览 HTML"],
    ]
    s4 = p1_card + p2_card + p3_card + '<div class="card"><h3>代码 / 数据 / 输出清单</h3>' + table(["文件或目录", "说明"], files_rows) + "</div>"

    # 5 关键决策记录
    co_rows = []
    for c in p2["co_creation"]:
        co_rows.append([c["round"], "；".join(c["human_ideas"]), "；".join(c["ai_inspired"])])
    s5 = ('<div class="card">' + table(["决策点", "选择", "人写的理由"], [
        ["选题", "借阅数据（候选第 6 条）", p1["chosen"]["reason"]],
        ["方案", "命令行工具 + 一页 HTML 报告（候选第 6 个）", p2["selected"]["reason"]],
    ]) + "<p>共创记录：</p>" + table(["轮次", "人的点子（原文）", "AI 受启发的新想法"], co_rows) +
        "<p>AI 评审意见与人决定：</p>" + table(["AI 提出的问题", "是否采纳", "人的决定"],
                                          [[r["issue"], "采纳" if r["adopted"] else "不采纳", r["decision"]] for r in p2["ai_review"]]) +
        "<p>改 / 不改：</p>" + table(["问题", "决定", "人写的理由"], [[d["issue"], d["decision"], d["why"]] for d in p3["decisions"]]) + "</div>")

    # 6 各阶段反思
    s6 = ('<div class="card"><h3>P1 反思</h3>' + qa_list(p1["reflection"]) +
          '<h3>P2 反思</h3>' + qa_list(p2["reflection"]) + '<h3>P3 反思</h3>' + qa_list(p3["reflection"]) + "</div>")

    # 7 方法 / 8 4F
    s7 = '<div class="card"><p class="a">%s</p></div>' % esc(p4["method"])
    ff = p4["four_f"]
    s8 = ('<div class="card">' + table(["维度", "人写的原文"], [
        ["Facts 事实", ff["facts"]], ["Feelings 感受", ff["feelings"]],
        ["Findings 发现", ff["findings"]], ["Future 未来", ff["future"]],
    ]) + "</div>")

    # 9 证据索引
    s9 = ('<div class="card"><p>本档案在 <code>&lt;/body&gt;</code> 前内嵌了三段机器可读数据，供课程评审小站解析：</p>' + table(["块 id", "类型", "内容"], [
        ["pyp-archive-meta", "application/json", "档案元信息（pyp-archive-meta-v1）：学生、项目、时间线"],
        ["pyp-evidence", "application/json", "完整证据（pyp-evidence-v1）：P1–P4 全部字段"],
        ["pyp-product-v02", "text/template", "V0.2 成果预览的完整 HTML（上方按钮用 iframe srcdoc 显示）"],
    ]) + "<p class=\"note\">档案大小：%s</p></div>" % size_placeholder)

    CSS = """
:root{--ink:#1f2328;--dim:#5b6470;--line:rgba(31,35,40,.14);--accent:#1f5f8b;--accent-soft:rgba(31,95,139,.10);--bg:#f6f7f4;--card:#fff}
*{margin:0;padding:0;box-sizing:border-box}
body{background:var(--bg);color:var(--ink);font:16px/1.75 "Microsoft YaHei","PingFang SC","Noto Sans SC",system-ui,sans-serif}
.page{max-width:960px;margin:0 auto;padding:40px 28px 64px}
.bar{display:flex;flex-wrap:wrap;gap:10px 22px;font-size:13px;color:var(--dim);padding-bottom:14px;border-bottom:1px solid var(--line)}
.bar b{color:var(--accent)}
h1{font-size:32px;line-height:1.25;margin:26px 0 6px}
.sub{color:var(--dim);font-size:15px}
h2{font-size:22px;margin:36px 0 12px;padding-left:12px;border-left:4px solid var(--accent)}
h3{font-size:17px;margin:20px 0 8px}
p{margin:6px 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px 20px;margin:12px 0}
table{width:100%;border-collapse:collapse;margin:10px 0;font-size:15px}
th,td{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
th{background:var(--accent-soft);font-weight:600}
.q{font-weight:600;color:var(--accent);margin-top:14px}
.a{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin-top:6px;white-space:pre-wrap}
pre{background:#eef2f6;border:1px solid var(--line);border-radius:8px;padding:10px 12px;overflow:auto;font-size:13.5px;line-height:1.6}
code{font-family:Consolas,"Courier New",monospace;font-size:14px;background:#eef2f6;padding:1px 5px;border-radius:4px}
ul,ol{padding-left:22px}
.btn{background:var(--accent);color:#fff;border:0;border-radius:8px;padding:9px 18px;font-size:15px;cursor:pointer}
.note{color:var(--dim);font-size:14px}
.footer{text-align:center;font-size:12px;color:var(--dim);margin-top:56px;padding-top:16px;border-top:1px solid var(--line)}
@media print{body{background:#fff}.page{max-width:none;padding:0}}
"""

    JS = """
function togglePreview(){
  var w=document.getElementById('pvWrap'),f=document.getElementById('pvFrame'),b=document.getElementById('runBtn');
  if(w.style.display==='none'){f.srcdoc=document.getElementById('pyp-product-v02').textContent;w.style.display='block';b.textContent='收起最终成果预览';}
  else{w.style.display='none';b.textContent='查看最终成果预览';}
}
"""

    html = (
        '<!DOCTYPE html>\n<html lang="zh">\n<head>\n<meta charset="UTF-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<title>P4 项目档案 · 借阅雷达 · 苏晓航</title>\n<style>' + CSS + '</style>\n</head>\n<body>\n<div class="page">\n'
        '<div class="bar"><span><b>《Python语言程序设计》</b> Python 真实项目</span><span>教材配套：高等教育出版社《智能时代的Python程序设计》</span><span>阶段：P4 档案与反思</span>'
        '<span>姓名：苏晓航</span><span>学号：2026020117</span><span>班级：2026级软件工程1班</span><span>日期：2026-12-01</span></div>\n'
        '<h1>借阅雷达：一份能让采购老师照着下单的项目档案</h1>\n'
        '<p class="sub">借阅雷达 · ' + esc(pj["one_liner"]) + '</p>\n'
        '<h2>1. 基本信息</h2>\n' + s1 + '\n'
        '<h2>2. 项目时间线</h2>\n' + s2 + '\n'
        '<h2>3. 最终产品（V0.2 成果预览）</h2>\n' + s3 + '\n'
        '<h2>4. 成果物清单与关键内容</h2>\n' + s4 + '\n'
        '<h2>5. 关键决策记录</h2>\n' + s5 + '\n'
        '<h2>6. 各阶段反思问答</h2>\n' + s6 + '\n'
        '<h2>7. 方法</h2>\n' + s7 + '\n'
        '<h2>8. 个人成长：4F 反思</h2>\n' + s8 + '\n'
        '<h2>9. 证据索引</h2>\n' + s9 + '\n'
        '<div class="footer">' + ORG + '</div>\n</div>\n'
        '<script type="application/json" id="pyp-archive-meta">' + jblock(META) + '</script>\n'
        '<script type="application/json" id="pyp-evidence">' + jblock(ev) + '</script>\n'
        '<script type="text/template" id="pyp-product-v02">' + PRODUCT_V02.replace("</script>", "<\\/script>") + '</script>\n'
        '<script>' + JS + '</script>\n</body>\n</html>\n'
    )
    # 回填 size_bytes（先按占位符算一遍大小，再迭代一次稳定）
    size = len(html.encode("utf-8")) + 10
    for _ in range(3):
        html2 = html.replace(size_placeholder, "{:,} 字节（{:.1f} KB）".format(size, size / 1024.0))
        size = len(html2.encode("utf-8"))
    ev["P4"]["size_bytes"] = size
    html = html.replace(size_placeholder, "{:,} 字节（{:.1f} KB）".format(size, size / 1024.0))
    # 大小变了以后重新嵌入 evidence，保持 size_bytes 与文件实际字节数一致（允许极小误差，再迭代一次）
    for _ in range(3):
        html = html.replace('<script type="application/json" id="pyp-evidence">' + jblock(ev) + '</script>',
                            '<script type="application/json" id="pyp-evidence">' + jblock(ev) + '</script>')
        real = len(html.encode("utf-8"))
        if real == ev["P4"]["size_bytes"]:
            break
        ev["P4"]["size_bytes"] = real
        html = html.replace("{:,} 字节（{:.1f} KB）".format(size, size / 1024.0),
                            "{:,} 字节（{:.1f} KB）".format(real, real / 1024.0))
        size = real
    # 最终把含正确 size_bytes 的 evidence 写回
    import re
    html = re.sub(r'(<script type="application/json" id="pyp-evidence">).*?(</script>)',
                  lambda m: m.group(1) + jblock(ev) + m.group(2), html, count=1, flags=re.S)
    ev["P4"]["size_bytes"] = len(html.encode("utf-8"))
    html = re.sub(r'(<script type="application/json" id="pyp-evidence">).*?(</script>)',
                  lambda m: m.group(1) + jblock(ev) + m.group(2), html, count=1, flags=re.S)
    return html


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    html = build()
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    size = os.path.getsize(OUT)
    print("已生成示例档案：%s（%.1f KB，%d 字节）" % (OUT, size / 1024.0, size))
    print("P4.size_bytes = %d" % EVIDENCE["P4"]["size_bytes"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
