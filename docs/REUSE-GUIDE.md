# 复用与改造指南（给其他学校 / 其他课程）

> **本套件是高等教育出版社《智能时代的Python程序设计》教材的配套资源，用于《Python语言程序设计》课程。**
> 以 MIT 许可开源：可以整包拿去用、改名换校徽、改评分权重、改环节参数，只要保留 `LICENSE` 里的版权与许可声明即可。
> 本文件按「改什么 → 动哪些文件 → 改完怎么验」组织。改完务必跑 `python scripts/check_consistency.py`。

---

## 0. 先决定你要改到哪一层

| 层级 | 你想做的事 | 工作量 | 从哪节看起 |
| --- | --- | --- | --- |
| L0 原样使用 | 课程就叫《Python语言程序设计》，只换部署和口令 | 改 `.env` 即可 | [`TEACHER-GUIDE.md`](TEACHER-GUIDE.md) |
| L1 换品牌 | 换学校/课程名、教材说明、合格线、仓库链接 | 半小时 | 本文第 1 节 |
| L2 调参数 | 候选条数、模拟用户数、人测试条数、共创轮数…… | 1–2 小时 | 第 2 节 |
| L3 改口径 | 调整五个维度的权重或增删维度、改分档描述 | 半天 | 第 3 节 |
| L4 改流程 | 增删阶段、改 `evidence.json` 字段、改内嵌块 id | 数天，风险高 | 第 4 节（含"不建议"清单） |

---

## 1. L1 换品牌（改名字，不改机制）

### 1.1 站点（改 `.env` 即可，无需改代码）

| 变量 | 作用 |
| --- | --- |
| `COURSE_NAME` | 站点标题、页眉里的课程名（当前：`Python语言程序设计`） |
| `COURSE_ORG` | 页脚署名（当前：`《Python语言程序设计》课程组`） |
| `PASS_LINE` | 合格线（默认 60） |
| `REPO_URL` | 首页"项目仓库"链接 |
| `TEACHER_KEY`、`LLM_*`、`HOST`、`PORT`、`DATA_DIR` | 见 TEACHER-GUIDE 第 3 节 |

站点里写死的兜底默认值在 `site/app.py` 的 `CFG = {...}`（只在 `.env` 没配时生效），
`site/app.py` 的 `load_system_prompt()` 兜底提示词与首页说明里也写了教材/课程名——正常不会走到兜底，但改品牌时顺手替换。

### 1.2 教材说明与页脚（学生生成的 HTML）

学生 skill 生成的三份 HTML 与最终档案，页脚和页头信息条是模板里写死的文字，**不跟 `.env` 走**，要改这里：

| 文件 | 改什么 |
| --- | --- |
| `skills/student/pyp-p{1,2,3,4}-*/references/html-spec.md`（4 份，内容相同） | 页脚 `《Python语言程序设计》课程组`；页头 `《Python语言程序设计》 Python 真实项目` 与 `教材配套：高等教育出版社《智能时代的Python程序设计》`；正文开头的教材定位说明 |
| `skills/student/pyp-p{1,2,3,4}-*/SKILL.md`、`skills/teacher/pyp-p5-eval/SKILL.md` | front-matter `description:` 与正文第 0 节的课程名、教材说明、输出文件名规则 |
| `skills/teacher/pyp-p5-eval/references/scoring-prompt.md` | system 提示词首句的"课程 + 教材配套"说明 |
| `scripts/make_sample_archive.py` | 示例档案页头、产品预览页头、页脚的文案 |
| `docs/*.md`、`README.md`、`site/.env.example` | 文档与示例里的课程名、教材名（不影响运行，但保持一致） |

**要点：4 份学生 skill 的 `references/` 内容必须逐字节相同**（它们是同一份共享规范）。改一份后复制到另外三份：

```bash
# 以 rubric.md 为例，在仓库根目录执行（Windows Git Bash / macOS / Linux 均可用）
for d in pyp-p2-design pyp-p3-iterate pyp-p4-archive; do
  cp skills/student/pyp-p1-problem/references/rubric.md skills/student/$d/references/rubric.md
done
# 教师端的 rubric.md 是同一份
cp skills/student/pyp-p1-problem/references/rubric.md skills/teacher/pyp-p5-eval/references/rubric.md
```

改完跑 `python scripts/check_consistency.py`，它会检查四份是否一致、提示词是否已同步、是否残留旧标识。

### 1.3 skill 前缀 `pyp-`（可选）

`pyp-` 只是命名。改成学校前缀（如 `xxpython-p1-problem`）：

1. 改目录名：`skills/student/pyp-p1-problem` → `…`，5 个 skill 同理；`release/` 下 zip 用 `python scripts/pack_skills.py` 重新生成。
2. 每个 `SKILL.md` 的 front-matter `name:` 与触发词、正文里互相引用的名字（搜 `pyp-`）。
3. 重新安装 skill（`python scripts/install_skills.py`）。

**请保留数据契约 id 不变**：`pyp-evidence-v1`、`pyp-archive-meta-v1`、`pyp-evidence`、`pyp-product-v02`、`pyp-score-v1`。它们出现在学生 skill 的 `evidence-spec.md` / `html-spec.md`、教师端 `parse_archive.py`、`site/app.py`（`extract_json_block(..., "pyp-evidence")`、`has_block(..., "pyp-product-v02")`）和 `scripts/make_sample_archive.py`。改它们属于 L4，收益为零、风险很大。

### 1.4 L1 验收

```bash
python scripts/check_consistency.py        # 应全部 [ OK ]
python scripts/sync_prompt.py              # 如果改了 scoring-prompt.md
python scripts/pack_skills.py              # 重新出 zip
```

再按 TEACHER-GUIDE 第 2 节用演示模式上传一次示例档案，看站点页眉页脚是否已是你的课程名。

---

## 2. L2 调参数（流程不变，改"量"）

各阶段的硬性数量要求写在 4 个 `SKILL.md` 的硬约束表（`H1…Hn`）与步骤描述里，`references/evidence-spec.md` 有字段说明，`site/app.py` 的 `validate_evidence()` 与 `demo_score()` 里也有同名阈值（用于提示与演示评分）。**三处要一起改**，否则会出现"skill 要求 12 条、站点提示不足 10 条"的不一致。

| 参数 | 现值 | 出现位置（搜关键词） |
| --- | --- | --- |
| P1 候选问题条数 | 10–12（圈 3） | `pyp-p1-problem/SKILL.md` 的 `H4`；`app.py` `validate_evidence` 的 `p1_candidates < 10` |
| P1 问题陈述变体数 | 3 | `pyp-p1-problem/SKILL.md`；`evidence-spec.md` |
| P2 候选方案数 | 4–6 | `pyp-p2-design/SKILL.md` 的 `H3` |
| P2 四维评分制 | 1–3 分四维 | `pyp-p2-design/SKILL.md`；`evidence-spec.md` 的 `scores` |
| P2 共创轮数 | ≥2 轮 | `pyp-p2-design/SKILL.md` `H4`；`app.py` `p2_co_rounds < 2`；`rubric.md` O2 |
| P2 核心功能数 | 3 个 | `pyp-p2-design/SKILL.md` `H5`；`app.py` `p2_features != 3`；`rubric.md` |
| P2 人改写痕迹 | ≥2 处 | `pyp-p2-design/SKILL.md` `H6`；`app.py` `p2_human_edits < 2` |
| P3 模拟用户数 | 5 组画像 | `pyp-p3-iterate/SKILL.md`；`app.py` `p3_ai_tests < 5` |
| P3 真人测试 | ≥2 条 | `pyp-p3-iterate/SKILL.md` `H3`；`app.py` `p3_human_tests < 2`；`rubric.md` O4 |
| P3 运行检查 | 有真实数字（退出码、耗时、行数） | `pyp-p3-iterate/SKILL.md` `H7`；`app.py` `validate_evidence` 的 `run_checks` 检查；`demo_score` 的 `run_ok` |
| P3 改动条目 | 3–5 条 | `pyp-p3-iterate/SKILL.md` `H6`；`rubric.md` O4 |
| P3 回归清单 | ≥2 条 | `pyp-p3-iterate/SKILL.md`；`app.py` `p3_regression < 2` |
| P4 档案大小 | ≤3MB | `pyp-p4-archive/SKILL.md` `H3`；`app.py` `MAX_UPLOAD = 8MB`（站点硬上限） |
| 阶段反思 | 3 问，原样输出不可跳过 | P1 `H6`；P2、P3 `H8`；P4 `H1`/`H2`（4F 必须人写） |

改完：不需要 sync（除非也动了 `scoring-prompt.md`）；重启小站；`python scripts/check_consistency.py`。

---

## 3. L3 改评分口径（权重 / 维度 / 分档）

评分口径有**三处副本**要保持一致：

1. `skills/student/pyp-p{1..4}-*/references/rubric.md`（4 份相同）与 `skills/teacher/pyp-p5-eval/references/rubric.md`（同一份）——学生 skill 用它知道"往哪努力"，教师端离线评审用它当 rubric；
2. `skills/teacher/pyp-p5-eval/references/scoring-prompt.md` 的 system 提示词代码块——**模型真正读到的指令**，显式写了五维各 20 分与输出 schema；
3. `site/system_prompt.txt`——由 `python scripts/sync_prompt.py` 从第 2 项生成，**不要手改**。

### 3.1 只改描述与分档（权重不变、维度不变）

改第 1、2 处 → `python scripts/sync_prompt.py` → 重启小站。`site/app.py` 不用动。

### 3.2 改权重（仍五维，分不等于 20）

- 改 `rubric.md` 与 `scoring-prompt.md` 里的分值、总分、分档。
- 改 `site/app.py`：
  - 顶部 `DIMS`（页面展示用的名称与一句话说明）、`FORM_LABELS`（三种形态的中文名）；
  - `normalize_result()` 里 0–20 的夹取与 `total` 计算；每维上限不同时要把上限改成按维配置；
  - `demo_score()` 各维的基准分与上限、`effective_result()` 与 `normalize_result()` 里 O3 `< 12` 的"未达验收"阈值；
  - `page_landing` / `page_me` 里"五维各 20 分"文案；别把另一套课程的标识混进来（`scripts/check_consistency.py` 会报旧标识残留）。
- 改教师端 `pyp-p5-eval/SKILL.md` 里的"五维各 20 分"表述、`docs/RUBRIC.md`、`README.md`。
- 复核表单的 `max="20"` 与 `handle_override` 里的 `min(20.0, ...)` 也要跟着改。

### 3.3 增删维度（不推荐）

维度键 `O1,O2,O3,O4,R` 贯穿 `evidence.json` 结构、`normalize_result`、`effective_result`、`DIMS`、`csv_for` 表头、页面循环、`scoring-prompt.md` 的 schema。增一个维度要同时改这些并给 `evidence` 找新证据来源——除非做研究，不建议。**折中**：维度不变，把某一维度拆成两个子项在 `note` 里说明（例如 O3 的"完整 10 + 可用 10"已经是这种设计）。

### 3.4 改完验收

```bash
python scripts/sync_prompt.py
python scripts/check_consistency.py
# 本地起演示模式，传一次示例档案看分数与说明是否合理
```

---

## 4. L4 改流程（高成本，先读再决定）

| 你想改的 | 会牵连的地方 |
| --- | --- |
| 阶段数（例如合并 P1+P2） | 4 个 `SKILL.md` 的上下游读取关系、`evidence.json` 的 `P1…P4` 段、`evidence-spec.md`、`parse_archive.py` 的必填检查、`app.py` 的 `summary_stats/validate_evidence/demo_score/normalize_result`、`rubric.md`、`scoring-prompt.md`、`html-spec.md`（P4 的 9 节）、`make_sample_archive.py`。**建议：保持 4 阶段，改参数（第 2 节）即可。** |
| 加路演 / 答辩 | 本套件明确不做路演；加的话属于新增证据源，需要 `evidence` 新段 + schema 升版 `pyp-evidence-v2`，同时改解析与评分两边的版本判断。 |
| 改交付形态（加网页应用、智能体） | `P2.form` 的取值枚举、`FORM_LABELS`、P2 `SKILL.md` 的形态表、`evidence-spec.md`、`html-spec.md` 的成果预览说明、`make_sample_archive.py`。 |
| 改 `evidence.json` 字段名或路径 | `evidence-spec.md`（4 份）、4 个 `SKILL.md` 里写字段的地方、`parse_archive.py` 的检查、`app.py` 的 `summary_stats`/`demo_score`/`grade_archive` 必填检查、`make_sample_archive.py`。字段名是模型输出证据的依据，**改名等于换 schema**：把 `schema` 升为 `pyp-evidence-v2`，否则旧档案会被当新版误读。 |
| 改内嵌块 id（`pyp-evidence` 等） | `html-spec.md`、`pyp-p4-archive/SKILL.md`、`parse_archive.py`、`app.py`、`make_sample_archive.py`；**不建议**，收益为零。 |
| 换成英文授课 | 所有 SKILL.md、references、提示词与站点文案都是中文；要整套换语言，工作量接近重写文档。 |

---

## 5. 与《计算与人工智能概论》套件共存 / 多课程实例

- **同机共存**：本套件用 `pyp-*` skill、工作目录 `py-project/`、契约 `pyp-evidence-v1`、cookie `pyp_s`/`pyp_t`、默认端口 8766；另一套件用 `cai-*` / `ai-project/` / `cai-evidence-v1` / `cai_s`/`cai_t` / 8765。两套 skill 可以同时装在同一台机器，两个小站可以同时跑（端口和数据目录分开）。
- 同一台服务器想跑两个本套件实例：复制 `site/`，改各自 `.env` 的 `PORT`、`DATA_DIR`、`COURSE_NAME`、`COURSE_ORG`、`TEACHER_KEY`；不要共用 `DATA_DIR`。
- Docker：一个实例一个容器 + 一个 `-v` 数据卷，端口用不同宿主端口映射。
- 两个课程用同一套 skill 没问题（skill 与站点不绑定，靠 `pyp-evidence-v1` 契约对接）；若评分口径不同，各自站点用各自的 `system_prompt.txt` 与 `PASS_LINE` 即可，但学生 skill 里的 `rubric.md` 只有一套——想让学生看到不同口径就复制 `skills/student/` 并改前缀。

---

## 6. 给 fork 者的检查清单

- [ ] `site/.env` 不在 git 里（`.gitignore` 已忽略 `.env`、`site/data/`）
- [ ] `TEACHER_KEY` 已改成强口令，不是 `change-me-please` / `teacher123`
- [ ] 教材与课程定位已按本校情况更新，且 README / docs / 站点首页三处一致
- [ ] `python scripts/check_consistency.py` 全部 `[ OK ]`
- [ ] 改了 `scoring-prompt.md` 后跑过 `python scripts/sync_prompt.py`
- [ ] 4 份学生 `references/` 逐字节相同；教师端 `rubric.md` 与它们相同
- [ ] `release/*.zip` 已重新 `python scripts/pack_skills.py`
- [ ] DEMO 模式上传示例档案能出分；正式模式用真实模型评一次示例档案，人工核对五维证据引用是否逐字出自档案
- [ ] `grep -rn "计算与人工智能概论\|ai-collab-course-kit\|cai-evidence\|ai-project" .` 只在"与另一套件共存"的说明里出现
- [ ] 保留 `LICENSE`（MIT）与原版权声明

---

## 7. 常见改造问答

**Q：只想换校名和教材名，不想改 skill 里的字，行不行？**
站点页眉页脚会变，但学生生成的 HTML 页脚、评分提示词开头仍写《Python语言程序设计》/高等教育出版社教材。能接受就只改 `.env`；要彻底换就按 1.2 改 4 份 `html-spec.md` 与各 `SKILL.md`。

**Q：评分太宽 / 太严怎么办？**
优先改 `scoring-prompt.md`（模型指令），把偏宽的表述写成硬约束（例如"人测试为空时 O4 上限 10 分""运行检查没有数字时 O4 不得进入优档"），再改 `rubric.md` 保持一致；不要先改 `app.py` 的分数计算（总分就是求和，人为改总分会让复核与导出对不上）。

**Q：模型换成本地部署的，怎么配？**
`LLM_BASE_URL=http://127.0.0.1:8000/v1`、`LLM_API_KEY=任意非空`、`LLM_MODEL=你的模型名`；若本地网关不支持 `response_format`，设 `LLM_JSON_MODE=0` 或用默认回退逻辑（400 时自动去掉重试）。

**Q：学生不会配 pandas / matplotlib 怎么办？**
P2 的构建指令里写了"先放 50 行示例数据保证能直接跑通"，P3 把"运行与数据质量检查"作为硬要求。课堂上可统一提供 `requirements.txt` 或用校内镜像源，避免把时间花在装环境上。

**Q：数据库能换 MySQL/Postgres 吗？**
`site/app.py` 的 `db()` 只用了 `sqlite3` 标准接口（`execute/fetchall/commit/close`），表结构简单。替换成别的驱动要改 `db()`、`init_db()` 与占位符风格（`?` → `%s`），并在 `latest_rows` 的 SQL 上注意方言差异。班级规模（几百人）用 SQLite 足够。
