# py-collab-course-kit ·《Python语言程序设计》AI + Python 真实项目课程套件

> **本套件是高等教育出版社《智能时代的Python程序设计》教材的配套资源，用于《Python语言程序设计》课程。**
> 面向学完 Python 基础知识后的综合实践：用 AI + Python 解决真实问题、做真实数据处理与分析可视化、交付一个能跑的产品。

四个引导 skill 带学生走完 P1–P4，一份《项目档案》让整个过程可评。评价不靠路演，而是**归档即评**：
学生上传 `P4-项目档案.html`，服务端解析档案里内嵌的证据 JSON，按五维各 20 分逐维打分，每条分数都引用档案原文；
成绩直接显示在学生端，教师后台按班查看、复核改分、导出 CSV（可直接导入学习通）。

本套件参考 [OPC](https://opc.zingyfac.cn/archive/skills) 的「skill 引导 + 归档自动评分」思路，
按《Python语言程序设计》课程的教学需要精炼为 **4 个学生 skill + 1 个教师 skill + 1 个课程评审小站**。

---

## 目录

- [这套东西长什么样](#这套东西长什么样)
- [仓库结构](#仓库结构)
- [学生：怎么开始](#学生怎么开始)
- [教师：怎么把评审小站跑起来](#教师怎么把评审小站跑起来)
- [评分口径](#评分口径)
- [工作目录与数据契约](#工作目录与数据契约)
- [与其他课程套件共存 / 复用](#与其他课程套件共存--复用)
- [常见问题](#常见问题)
- [文档索引](#文档索引)
- [许可与致谢](#许可与致谢)

---

## 这套东西长什么样

```
P1 问题定义        P2 方案与数据设计      P3 构建·测试·迭代      P4 档案与反思
pyp-p1-problem  →  pyp-p2-design       →  pyp-p3-iterate     →  pyp-p4-archive  →  评审小站（浏览器打开）
                                                                                       ├─ 学生：成绩单 + 逐维证据
                                                                                       └─ 教师：班级列表 / 复核 / CSV
```

| 阶段 | Skill | 学生做出什么 | 主要产出 |
| --- | --- | --- | --- |
| P1 问题定义 | `pyp-p1-problem` | 10–12 条候选问题 → 圈 3 条 → 选定 1 条 → 3 个问题陈述变体 → 手写定稿；**先判断数据拿不拿得到** | 《问题定义卡》（含数据合规）、`P1-问题定义.html` |
| P2 方案与数据设计 | `pyp-p2-design` | 4–6 条候选方案 → 四维评分选型 → 人机共创 ≥2 轮 → 3 个核心功能 + **数据方案（来源/字段/清洗/合规）+ 分析方案（问题→方法→图）** + 验收标准 + 构建指令 | `P2-方案与数据设计.html`、可复制到新对话的构建指令 |
| P3 构建·测试·迭代 | `pyp-p3-iterate` | 做出 V0.1 → 5 组模拟用户 + ≥2 位真人测试 → **运行与数据质量检查（退出码、耗时、清洗前后行数、异常输入）** → 自己决定改什么 → 出 V0.2 → 改动核对与回归 | `P3-测试与迭代.html`、`versions/v0.1/`、`versions/v0.2/` 及各自成果预览 |
| P4 档案与反思 | `pyp-p4-archive` | 四阶段证据 + 方法总结 + 4F 反思 → 生成整份档案 | `P4-项目档案.html`（≤3MB，自包含，可独立打开） |
| 教师端 | `pyp-p5-eval` | 离线批量评审（可选，与小站后端同一套提示词） | 每生一份评分报告 + 班级汇总 CSV/HTML |

支持三种项目形态：**数据分析与可视化** `data_analysis`、**自动化小工具** `tool`、**预测与分类小模型** `model`。
与《计算与人工智能概论》套件（前缀 `cai-`、工作目录 `ai-project/`、数据契约 `cai-evidence-v1`）**完全隔离，可以同时装在同一台机器上**。

---

## 仓库结构

```
py-collab-course-kit/
├─ README.md                     本文件
├─ LICENSE                       MIT
├─ CHANGELOG.md                  版本记录
├─ skills/
│  ├─ student/
│  │  ├─ pyp-p1-problem/         P1 问题定义（SKILL.md + references/）
│  │  ├─ pyp-p2-design/          P2 方案与数据设计
│  │  ├─ pyp-p3-iterate/         P3 构建·测试·迭代
│  │  └─ pyp-p4-archive/         P4 档案与反思
│  └─ teacher/
│     └─ pyp-p5-eval/            P5 过程评审（不发给学生）
│        ├─ SKILL.md
│        ├─ references/rubric.md          评分口径（与学生版一致）
│        ├─ references/scoring-prompt.md  小站后端的评分系统提示词（单一来源）
│        └─ scripts/parse_archive.py      解析/校验档案内嵌 JSON 的小工具
├─ site/                         课程评审小站（零第三方依赖，Python 标准库，默认 8766 端口）
│  ├─ app.py                     服务端（HTTP + SQLite + 模型调用）
│  ├─ system_prompt.txt          由 scripts/sync_prompt.py 从 scoring-prompt.md 生成
│  ├─ static/style.css
│  ├─ .env.example               配置模板
│  ├─ Dockerfile
│  ├─ requirements.txt           无第三方依赖（说明用）
│  └─ README.md                  部署速查
├─ scripts/
│  ├─ install_skills.py          一键把 skill 安装到 WorkBuddy 用户目录（~/.workbuddy/skills/）
│  ├─ pack_skills.py             打包学生/教师 skill 为 zip 到 release/（含 SHA256SUMS.txt）
│  ├─ sync_prompt.py             从 scoring-prompt.md 同步到 site/system_prompt.txt
│  ├─ make_sample_archive.py     生成示例档案（用于试跑/演示）
│  └─ check_consistency.py       仓库自检（文件齐全 / 共享文档一致 / 提示词同步 / 可编译 / 示例可解析 / 无旧标识残留）
├─ release/                      可直接分发的 zip
│  ├─ pyp-student-skills.zip     学生 4 个 skill（解压到 ~/.workbuddy/skills/ 即可）
│  ├─ pyp-teacher-skills.zip     教师 pyp-p5-eval
│  └─ SHA256SUMS.txt
├─ examples/sample-archive/      示例《项目档案》（虚构学生苏晓航 / 借阅雷达）+ 说明
├─ .github/workflows/check.yml   CI：自检 + 演示评分冒烟
└─ docs/
   ├─ STUDENT-GUIDE.md           学生使用指南
   ├─ TEACHER-GUIDE.md           教师使用指南（部署、复核、导出、离线批量）
   ├─ REUSE-GUIDE.md             复用与改造清单
   └─ RUBRIC.md                  评分口径说明
```

---

## 学生：怎么开始

**1）安装 4 个 skill**（三选一）

- **脚本安装（推荐）**：在仓库根目录执行
  ```bash
  python scripts/install_skills.py            # 默认安装学生 4 个 skill 到 ~/.workbuddy/skills/
  # 教师加装离线评审：python scripts/install_skills.py --teacher
  ```
- **手动复制**：把 `skills/student/` 下的 4 个文件夹（`pyp-p1-problem`、`pyp-p2-design`、`pyp-p3-iterate`、`pyp-p4-archive`）整个复制到 WorkBuddy 的用户 skill 目录：
  - Windows：`C:\Users\<你的用户名>\.workbuddy\skills\`
  - macOS / Linux：`~/.workbuddy/skills/`
  - 目录结构应为 `~/.workbuddy/skills/pyp-p1-problem/SKILL.md`，文件夹名不能改。
- **zip 包**：把 `release/pyp-student-skills.zip` 解压到上面的 `skills/` 目录。

装好后重启 WorkBuddy（或新开一个对话），输入「开始 P1」或 `pyp-p1`。如果 AI 开始问你的方向和 Python 基础，说明装好了。

**2）跟着走四步**

在一个**新建的 WorkBuddy 对话**里依次说：`开始 P1` → `开始 P2` → `开始 P3` → `开始 P4`。
每个 skill 都会先在当前文件夹建 `py-project/` 工作目录，所有成果、数据、代码版本、`evidence.json` 都放在里面。

铁律（skill 里写死了，AI 必须遵守）：

- AI 只做检索、分析、整理、排版、写构建/迭代指令；**方向、圈选、定稿、写理由、写反思必须学生本人来**。
- 每一层产出后 AI 必须停下等人；没有人的输入不得进入下一步。
- 阶段结束前 AI 会**原样**问 3 个反思问题，学生自己回答，AI 不得代写。
- **真实测试不得编造**：≥2 位真人测试必须有原话；运行检查不得编造数字。
- **AI 不在未收到迭代执行结果前声称 V0.2 已存在**，改动必须逐条核对代码与输出。

**3）交作业**

- 在**学习通**提交最终产品（V0.2 代码 + 成果预览 + 数据说明，按老师要求）。
- 在**课程评审小站**（老师给的网址）用「学号 + 姓名 + 班级」进入，上传 `py-project/P4-项目档案.html`。
- 约 1–3 分钟出成绩单：总分 + 五维分数 + 每维评语与档案原文证据 + 改进建议。
- 改了档案可以重交，系统保留每个版本，以最新版本为最终成绩。

详细说明、常见卡点见 [`docs/STUDENT-GUIDE.md`](docs/STUDENT-GUIDE.md)。

---

## 教师：怎么把评审小站跑起来

单文件 Python 服务（`site/app.py`），**只用标准库**（`http.server` + `sqlite3` + `urllib`），不需要 `pip install`，数据落在 `site/data/`。

```bash
cd site
cp .env.example .env        # Windows: copy .env.example .env
# 编辑 .env：至少改 TEACHER_KEY，填 LLM_BASE_URL / LLM_API_KEY / LLM_MODEL
python app.py               # 默认 http://127.0.0.1:8766
```

| 情况 | 怎么配 | 效果 |
| --- | --- | --- |
| 正式评分 | 配 `LLM_API_KEY`（任何 OpenAI 兼容的 `chat/completions` 接口） | 调模型逐维打分，输出评语 + 原文证据 |
| 只想试跑界面 | `DEMO_MODE=1` 或不填 `LLM_API_KEY` | 演示评分：按证据完备度估算，页面标注「演示评分」 |
| 教师后台 | 浏览器打开 `/teacher/login`，输入 `TEACHER_KEY` | 班级筛选、查看报告、复核改分、导出 CSV |
| 学习通 | `/teacher` 页「导出 ×× 成绩 CSV」 | UTF-8 带 BOM 的 CSV：学号、姓名、班级、项目名、形态、O1–O4、R、总分、是否合格、标记、AI 痕迹提示、版本、提交时间、复核说明 |

部署到服务器（Docker 或任意能跑 Python 3.9+ 的机器）见 [`site/README.md`](site/README.md) 与 [`docs/TEACHER-GUIDE.md`](docs/TEACHER-GUIDE.md)。
接口与数据结构、复核改分口径也在那份文档里。

**离线批量评审（不依赖小站）**：把 `skills/teacher/pyp-p5-eval` 安装到自己的 WorkBuddy，把全班的 `P4-项目档案.html` 放在一个文件夹里，对它说「用 pyp-p5 评审这个文件夹」，会产出每生一份评分报告 + 班级汇总。它与小站后端使用同一份评分口径与提示词。

---

## 评分口径

**五维，每维 20 分，满分 100，合格线 60。** 每个阶段都算数，所以五维等权：

| 维度 | 名称 | 看什么（一句话） | 证据主要来自 |
| --- | --- | --- | --- |
| O1 | 选择与判断 | 选题（数据拿不拿得到）、选技术路线、改不改造型有没有你自己的理由 | P1 选定理由、P2 选型、P3 改/不改决策 |
| O2 | 贡献与共创 | 你的点子、你的话、你的改写（含自己写/改的代码片段） | P1 问题陈述定稿、P2 共创轮次与改写痕迹、P3 人的决策 |
| O3 | 成果完整可用 | 四份成果齐全（10）+ 程序跑得通、数据结论有据（10） | P1–P4 报告、V0.1/V0.2 代码与成果预览、运行输出与图表 |
| O4 | 证据与迭代 | V0.1 → 测试 → 改动 → V0.2，有据可查、改动能对上 | P3 测试记录、运行与数据质量检查、决策、改动表、回归清单 |
| R | 反思 | 阶段 3 问（12）+ 4F 结课反思（8） | 每阶段反思回答、P4 方法与 4F |

两条硬规则：

- **O3 < 12 分 → 标记「未达验收」**，即使总分过线也提示教师复核。
- **AI 痕迹提示**（档案里出现明显 AI 代写痕迹）**只影响 R 维度**，不直接扣别的维度，也不自动判不合格。

每个维度打分的 0–20 分档描述、允许的证据引用方式、纪律（不臆测、每维 1–3 条原文证据、不知道就写"未在档案中找到"）见 [`docs/RUBRIC.md`](docs/RUBRIC.md) 与 `skills/teacher/pyp-p5-eval/references/rubric.md`。

---

## 工作目录与数据契约

学生在 WorkBuddy 的同一个项目目录下工作，约定：

```
py-project/
├─ evidence.json                      全部阶段的结构化证据（schema: pyp-evidence-v1）
├─ P1-问题定义.html
├─ P2-方案与数据设计.html
├─ P3-测试与迭代.html
├─ P4-项目档案.html                    交给小站的唯一文件（自包含，≤3MB）
├─ data/raw/  data/clean/              原始数据与清洗后数据
├─ src/                                当前代码（main.py / clean.py / analyze.py / report.py）
├─ outputs/                            图表、表、一页报告
└─ versions/
   ├─ v0.1/  + v0.1-成果预览.html
   └─ v0.2/  + v0.2-成果预览.html
```

`P4-项目档案.html` 里内嵌三段机器可读数据（`<` 转义为 `\u003c`）：

| id | 类型 | 内容 |
| --- | --- | --- |
| `pyp-archive-meta` | `application/json` | 档案元信息：schema `pyp-archive-meta-v1`、学号/姓名/班级、项目名、形态、版本、时间线 |
| `pyp-evidence` | `application/json` | 完整证据：`student`（含 `python_level`）/ `project` / `P1` / `P2` / `P3` / `P4` |
| `pyp-product-v02` | `text/template` | V0.2 成果预览的完整 HTML（小站用 sandbox iframe 预览，教师可核对"能跑"） |

- 解析与校验：`python skills/teacher/pyp-p5-eval/scripts/parse_archive.py <P4-项目档案.html>`，缺件会给出 errors / warnings。
- 字段说明与完整 JSON 骨架：每个学生 skill 的 `references/evidence-spec.md`（四份完全一致）。
- HTML 规范：每个学生 skill 的 `references/html-spec.md`；评分口径：`references/rubric.md`。

改这些文件时请成对修改（4 个学生 skill 的 `references/` 是同一份副本；`site/system_prompt.txt` 由脚本从 `scoring-prompt.md` 生成），细节见 REUSE-GUIDE。

---

## 与其他课程套件共存 / 复用

- 与《计算与人工智能概论》套件（`cai-*`）**可同时安装**：skill 名、工作目录、数据契约 id、cookie 名、端口（8766 vs 8765）全部隔离。
- 其他学校/课程 fork 后最小改造三步：① 改 `site/.env` 的 `COURSE_NAME` / `COURSE_ORG` / `PASS_LINE` / `REPO_URL`；② 换 skill 前缀（目录名 + front matter `name` + 触发词 + 正文互引，搜 `pyp-`）；③ 改评分口径（4+1 份 `rubric.md` → `scoring-prompt.md` → `python scripts/sync_prompt.py` → 重启小站）。
- **保留数据契约 id 不变**（`pyp-evidence-v1`、`pyp-archive-meta-v1`、`pyp-evidence`、`pyp-product-v02`），否则旧档案会解析失败；改 skill 名字不影响旧档案。

完整清单见 [`docs/REUSE-GUIDE.md`](docs/REUSE-GUIDE.md)。

---

## 常见问题

- **一定要装 4 个 skill 吗？** 它们按阶段分工，P2 读 P1 的 `evidence.json`、P3 读 P1/P2、P4 汇总前三者，缺一环 P4 档案会缺证据、对应维度拿不到分。
- **学生没有用 skill、自己做的项目能交吗？** 能交，但没有 `pyp-evidence` 的档案小站会拒收并提示"请确认上传的是 P4 生成的《项目档案》HTML"。
- **评分是模型打的总分吗？** 不是。模型只给五个维度的分与评语、证据，**总分、合格、标记由代码算**。
- **改分会不会丢？** 复核只改分数、追加理由，不删模型原评语；报告、学生端、CSV 同步。
- **小站要数据库吗？** 不用装数据库，`data/review.db` 是 SQLite 文件，备份整个 `site/data/` 即可。
- **端口冲突？** 默认 8766（与 cai 套件 8765 错开）；同机多实例改 `.env` 的 `PORT` 和 `DATA_DIR`。
- **能接学习通吗？** 导出 CSV 即含学号、姓名、班级、总分等列，按学习通成绩导入模板列顺序微调即可。

更多问答见 [`docs/STUDENT-GUIDE.md`](docs/STUDENT-GUIDE.md) 与 [`docs/TEACHER-GUIDE.md`](docs/TEACHER-GUIDE.md)。

---

## 文档索引

| 文档 | 给谁看 | 内容 |
| --- | --- | --- |
| [`docs/STUDENT-GUIDE.md`](docs/STUDENT-GUIDE.md) | 学生 / 助教 | 安装、四阶段流程、产出、上传与重交、卡点排查 |
| [`docs/TEACHER-GUIDE.md`](docs/TEACHER-GUIDE.md) | 任课教师 / 教务 | 部署小站、环境变量、数据与备份、复核、导出、离线批量、安全 |
| [`docs/REUSE-GUIDE.md`](docs/REUSE-GUIDE.md) | 其他学校 / 课程负责人 | 改造清单、文件对应关系、升级注意 |
| [`docs/RUBRIC.md`](docs/RUBRIC.md) | 教师 / 助教 / 学生 | 五维口径、分档、标记规则、复核规则 |
| [`site/README.md`](site/README.md) | 部署者 | 本地运行、Docker、反向代理、健康检查 |
| [`examples/sample-archive/README.md`](examples/sample-archive/README.md) | 所有人 | 示例档案是什么、怎么用来试跑 |

---

## 许可与致谢

- 以 [MIT License](LICENSE) 开源：可自由用于教学、修改、再发布，请保留版权与许可声明。
- 本套件是**高等教育出版社《智能时代的Python程序设计》教材的配套资源，用于《Python语言程序设计》课程**。
- 思路致敬 OPC 的公开 skill 页面（<https://opc.zingyfac.cn/archive/skills>）；skill 文本、评分口径、站点代码均为独立重写，未复制其源码与文案。
- 页脚署名：`《Python语言程序设计》课程组`。
