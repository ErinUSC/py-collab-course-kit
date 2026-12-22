# 更新记录

> **本套件是高等教育出版社《智能时代的Python程序设计》教材的配套资源，用于《Python语言程序设计》课程。**

本套件遵循语义化版本：`主版本.次版本.修订号`。
口径或数据契约（`pyp-evidence-v1`）变更升主/次版本；文案与脚本修复升修订号。

## v1.0.0（2026-12-22）

首个公开版本。由《计算与人工智能概论》课程套件的经验迁移而来，面向"学完 Python 基础知识后的综合实践"。

- **学生 skill（4 个）**：`pyp-p1-problem`（问题定义）、`pyp-p2-design`（方案与数据设计）、`pyp-p3-iterate`（构建·测试·迭代）、`pyp-p4-archive`（档案与反思）。
  - 每阶段 AI 只做执行层，方向、圈选、定稿、理由、反思必须学生本人完成；每层产出后停下等人。
  - 阶段结束原样问 3 个反思问题，答完才生成 HTML。
  - 产出 `py-project/` 工作目录：`P1–P4` 四份 HTML、`evidence.json`（`pyp-evidence-v1`）、`versions/v0.1/`、`versions/v0.2/` 及两份成果预览。
  - P1 先判断数据可得性与合规；P2 必须写数据来源/字段/清洗/合规与分析方案；P3 必须做运行与数据质量检查（退出码、耗时、清洗前后行数、缺失率、异常输入、中文显示）。
  - 支持数据分析与可视化 `data_analysis`、自动化小工具 `tool`、预测与分类小模型 `model` 三种项目形态。
- **教师 skill（1 个）**：`pyp-p5-eval`（过程评审），含 `scripts/parse_archive.py`（解析/校验档案内嵌 JSON）与 `references/scoring-prompt.md`（评分提示词唯一来源）。
- **评分口径 v1**：五维各 20 分（O1 选择与判断 / O2 贡献与共创 / O3 成果完整可用 / O4 证据与迭代 / R 反思），满分 100，合格线 60；O3 < 12 标记「未达验收」；AI 痕迹只作用于 R；每条分数须引用档案原文。
- **课程评审小站**（`site/`）：零第三方依赖（Python 标准库），学生入口（学号+姓名+班级）上传档案即出成绩单，教师后台（口令）按班查看、复核改分、导出 CSV（UTF-8 带 BOM）；支持 OpenAI 兼容模型与 `DEMO_MODE` 演示模式；Dockerfile。默认端口 8766。
- **脚本**：`sync_prompt.py`（同步提示词到站点）、`make_sample_archive.py`（生成示例档案）、`pack_skills.py`（打包 `release/*.zip`）、`install_skills.py`（安装到 `~/.workbuddy/skills/`）、`check_consistency.py`（仓库自检）。
- **文档**：`README.md`、`docs/STUDENT-GUIDE.md`、`docs/TEACHER-GUIDE.md`、`docs/REUSE-GUIDE.md`、`docs/RUBRIC.md`、`site/README.md`、`examples/sample-archive/README.md`，均在显著位置写明教材配套与课程定位。
- **示例**：`examples/sample-archive/P4-项目档案.html`（学生「苏晓航 / 借阅雷达」，66 KB，演示模式 91 分）。
- 许可：MIT。

### 已知限制

- 站点没有「批量重评历史版本」按钮；重评需让学生重传或写脚本调用 `grade_archive`。
- 学生端以学号+姓名+班级识别，不设密码；只适合课程内使用，不适合当作正式身份系统。
- 文档与提示词为中文；未提供英文版与界面国际化。
- 模型评分存在波动，需教师抽样复核；复核改分不删除模型原评语，但只保存最近一次复核值。
- 数据合规由学生在 P1/P2 自述、教师复核把关，程序不自动判定数据来源是否合规。
