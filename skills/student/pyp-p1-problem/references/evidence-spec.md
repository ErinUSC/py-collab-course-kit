# evidence.json 规范（v1）

每个阶段结束时更新 `<workspace>/py-project/evidence.json`。它是过程证据包：**学生端四个 skill 负责往里写，教师端评审和评审小站负责读**。

## 更新规则

1. 先读已有文件（没有则用下方骨架初始化），**只增改本阶段段落与公共字段，不删除其他阶段已有内容**。
2. 顶层 `schema` 固定 `"pyp-evidence-v1"`；`timeline` 的每个阶段时间用 ISO 8601（如 `"2026-12-15T10:30:00+08:00"`，取实际完成时的本地时间）。
3. UTF-8、2 空格缩进。字段值一律**原文照录**人的输入（理由、问题陈述、反思回答、原话），不要改写成书面语。
4. `evidence.json` 是档案的组成部分：P4 生成档案 HTML 时，把它的全文原样内嵌进 `<script type="application/json" id="pyp-evidence">`。

## 骨架

```json
{
  "schema": "pyp-evidence-v1",
  "student": { "name": "", "student_id": "", "class": "", "major": "", "python_level": "" },
  "project": { "name": "", "form": "data_analysis|tool|model", "one_liner": "" },
  "timeline": { "P1": "", "P2": "", "P3": "", "P4": "" },
  "P1": {
    "domain": "",
    "brief": [ { "fact": "", "level": "E1|E2|E3" } ],
    "candidates": [
      { "id": 1, "who": "", "scene": "", "problem": "", "gap": "", "io": "", "data": "公开数据|可采集|需自采", "score": 0, "evidence_level": "E2" }
    ],
    "circled": [1, 2, 3],
    "chosen": { "id": 1, "reason": "" },
    "statement_variants": ["", "", ""],
    "statement_final": "",
    "statement_human_written": true,
    "problem_card": {
      "user": "", "scene": "", "problem": "", "input": "", "output": "",
      "success_criteria": ["", ""], "boundary": "", "data_compliance": ""
    },
    "reflection": [ { "q": "", "a": "" }, { "q": "", "a": "" }, { "q": "", "a": "" } ]
  },
  "P2": {
    "form": "data_analysis|tool|model",
    "candidates": [
      { "id": 1, "name": "", "desc": "", "path": "", "data_need": "", "diff": "" }
    ],
    "scores": [
      { "id": 1, "value": 0, "feasible": 0, "unique": 0, "verifiable": 0 }
    ],
    "selected": { "id": 1, "reason": "" },
    "co_creation": [
      { "round": 1, "human_ideas": [""], "ai_inspired": [""] }
    ],
    "product_name": "",
    "one_liner": "",
    "features": [
      { "name": "", "points": "", "value": "", "innovation": "", "trace": "" }
    ],
    "data_plan": {
      "sources": [""],
      "fields": [ { "name": "", "type": "", "desc": "", "example": "" } ],
      "cleaning": [""],
      "flow": "",
      "compliance": ""
    },
    "analysis_plan": [ { "question": "", "method": "", "output": "" } ],
    "acceptance": [ { "feature": "", "criterion": "" } ],
    "boundary": "",
    "human_edits": [ "" ],
    "ai_review": [ { "issue": "", "adopted": true, "decision": "" } ],
    "build_prompt": "",
    "reflection": [ { "q": "", "a": "" }, { "q": "", "a": "" }, { "q": "", "a": "" } ]
  },
  "P3": {
    "v0_1": { "dir": "versions/v0.1", "preview": "versions/v0.1-成果预览.html", "note": "" },
    "test_tasks": [ { "id": 1, "task": "", "confirmed": true } ],
    "ai_tests": [
      { "persona": "", "task": "", "steps": "", "result": "", "tag": "+|-|?|!", "consistency": "一致|不一致|未标注" }
    ],
    "human_tests": [
      { "tester": "", "action": "", "quote": "", "tag": "+|-|?|!" }
    ],
    "run_checks": [ { "item": "", "result": "", "passed": true } ],
    "issue_stats": [ { "type": "", "count": 0, "ratio": "", "common_need": "" } ],
    "decisions": [ { "issue": "", "impact": "高|中|低", "effort": "高|中|低", "decision": "改|不改", "why": "" } ],
    "ai_reviewed_plans": [ { "issue": "", "plan": "", "human_audit": "同意|调整|换方向" } ],
    "changes": [ { "feedback": "", "v01_issue": "", "v02_change": "", "verified": true } ],
    "iteration_instruction": "",
    "v0_2": { "dir": "versions/v0.2", "preview": "versions/v0.2-成果预览.html", "note": "" },
    "regression": [ { "item": "", "passed": true } ],
    "reflection": [ { "q": "", "a": "" }, { "q": "", "a": "" }, { "q": "", "a": "" } ]
  },
  "P4": {
    "method": "",
    "four_f": { "facts": "", "feelings": "", "findings": "", "future": "" },
    "human_confirmed": true,
    "archive_file": "P4-项目档案.html",
    "size_bytes": 0
  }
}
```

## 字段说明（写的时候看这里）

### 公共
- `student`：P1 收集（含 `python_level`：学过哪些 Python 内容，如"学过变量/循环/函数/文件，没学过 pandas"），后续阶段沿用，不重复问。
- `project.name` / `project.one_liner`：P2 定稿后填；`form` 取 `data_analysis`（数据分析与可视化）/ `tool`（自动化小工具）/ `model`（预测与分类小模型）。
- `timeline`：每个阶段完成时写本阶段时间，不改其他阶段。

### P1
- `brief`：领域速览里的关键事实与数字，每条带证据级。
- `candidates`：10–12 条候选，`score` 为频次+损失+无解（3–9 分）；`io` 写"输入… → 输出…"；`data` 写数据从哪来（公开数据 / 可采集 / 需自采）；`evidence_level` 为 E1/E2/E3。
- `circled`：人圈选的 3 条编号；`chosen.reason` 原文照录人写的理由。
- `statement_variants`：AI 给的 3 个变体；`statement_final`：人自己手写/改写的定稿；`statement_human_written` 必须为 `true`（与变体一字不差时应打回重写）。
- `problem_card`：问题定义卡；`data_compliance` 写数据来源是否合法、是否含个人信息、如何避免（如"图书馆导出的是去标识借阅流水，无姓名学号"）。

### P2
- `form`：技术形态（`data_analysis` / `tool` / `model`）。
- `candidates`：4–6 条候选方案，每条写清 `path`（技术路径，如"pandas 清洗 + matplotlib 图 + HTML 报告""requests + BeautifulSoup 抓公开页面 + csv 汇总"）、`data_need`、`diff`（与别的方案差在哪）。
- `scores`：人对每个候选的四维打分（每维 1–3，0 表示未打）；`selected` 为最终选定与理由原文。
- `co_creation`：至少 2 轮；每轮记录人的点子原文与 AI"受启发"的新想法。
- `features`：恰好 3 个；`trace` 写创新点来源（方案差异 / 人的第几轮点子 / 竞品空白）。
- `data_plan.sources`：真实/公开/模拟 分别注明来源与获取方式；`fields` 给示例值；`cleaning` 为清洗步骤列表（缺失 / 异常 / 重复 / 单位 / 时间格式…）；`flow` 写"原始 → 清洗 → 分析 → 输出"的路径；`compliance` 写授权 / 去标识化 / 网站条款与 robots 的遵守情况。
- `analysis_plan`：2–5 条"分析问题 → 方法/指标 → 图表或输出"，每张图都要回答一个问题。
- `human_edits`：人逐项改写/增删的痕迹（每条一句，原文；含人自己写或改的代码片段）。
- `ai_review`：AI 评审意见与人采纳决定；`build_prompt` 为整段纯文本构建指令（含 Python 版本、库、数据路径、输出路径、要保存为 `versions/v0.1/`）。

### P3
- `test_tasks`：人确认过的 2–3 条测试任务（用哪份数据、跑什么命令、看什么结果）。
- `ai_tests`：≥5 组模拟画像，每条带 `tag`（`+` 好 / `−` 要改 / `?` 疑惑 / `!` 新想法）与人的一致性标注。
- `human_tests`：≥2 条真实测试记录，`quote` 记原话（含报错原文）；不得由 AI 编造。
- `run_checks`：运行与数据质量检查（如"从头跑通 退出码 0""运行 8.4 秒""清洗前 23418 行 → 清洗后 22906 行""缺列/空文件时给出友好报错"），每条有 `result` 与 `passed`。
- `decisions`：每条有 `decision` 与 `why`（人写的理由原文）。
- `changes`：测试反馈 → V0.1 问题 → V0.2 改动，一一对应；`verified` 表示是否用 V0.2 的代码/输出核对过。
- `v0_1` / `v0_2`：版本快照（`dir` 为代码与输出目录，`preview` 为成果预览 HTML），都必须真实存在。
- `regression`：回归验收清单，每条 `passed` 为布尔。

### P4
- `method`、`four_f`：必须是人写的原文（AI 不得代写）；`size_bytes` 为档案 HTML 字节数。
