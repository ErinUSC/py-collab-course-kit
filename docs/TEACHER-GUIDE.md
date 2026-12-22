# 教师使用指南 · 评审小站与离线批量评审

> **本套件是高等教育出版社《智能时代的Python程序设计》教材的配套资源，用于《Python语言程序设计》课程。**
> 面向任课教师 / 助教：把「课程评审小站」跑起来，收档案、看成绩、复核改分、导出学习通；不部署也能用 `pyp-p5-eval` 离线批量评。
> 站点背景、评分口径分别见 [`../README.md`](../README.md) 与 [`RUBRIC.md`](RUBRIC.md)。

---

## 1. 先选一条路

| 你的情况 | 推荐 |
| --- | --- |
| 想让**学生自助上传、当场看到成绩单** | 部署评审小站（第 2–4 节），全学期用 |
| 先自己试一下、给学生演示 | 本地 `DEMO_MODE=1` 跑起来，拿 `examples/sample-archive/P4-项目档案.html` 走一遍（第 2 节） |
| 没有服务器 / 只想期末批量给分 | 在自己的 WorkBuddy 里装 `pyp-p5-eval` 离线评（第 7 节） |

小站的前提条件：一台能跑 **Python 3.9+** 的机器（或 Docker），一个 **OpenAI 兼容的模型接口**（`/chat/completions`）。不需要数据库、不需要 `pip install`。默认端口 **8766**（与《计算与人工智能概论》套件的 8765 错开，可同机共存）。

---

## 2. 本地 5 分钟试跑（演示模式）

```bash
cd site
cp .env.example .env         # Windows: copy .env.example .env
# 编辑 .env：TEACHER_KEY=你自己定的口令；DEMO_MODE=1
python app.py
```

看到启动日志后打开 <http://127.0.0.1:8766>：

1. **学生入口** → 学号 `2026020117`、姓名 `苏晓航`、班级 `2026级软件工程1班` → 进入 → 上传 `examples/sample-archive/P4-项目档案.html` → 等 1–2 秒 → 出现成绩单（演示模式 91 分：O1 17 / O2 17 / O3 20 / O4 20 / R 17，标注「演示评分」）。
2. **教师后台** `/teacher/login` → 输入 `.env` 里的 `TEACHER_KEY` → 看到班级统计与列表（O1–O4、R、总分、结果、标记）→「查看」进报告 → 底部「人工复核改分」→ 回列表、导出 CSV。
3. 再传一次同一份档案：会变成 v2，旧版本保留；列表按最新版本算。

演示模式只用证据"完备度"估算分数，**不能用于正式成绩**。正式评分配置 `LLM_API_KEY` 后把 `DEMO_MODE` 改回 `0`（默认）。

---

## 3. 配置项（`site/.env`）

| 变量 | 默认 | 说明 |
| --- | --- | --- |
| `HOST` | `0.0.0.0` | 监听地址。只在本机用改成 `127.0.0.1` |
| `PORT` | `8766` | 端口（与另一套件的 8765 不冲突） |
| `DATA_DIR` | `./data` | 数据目录：SQLite、上传的档案、签名密钥。**备份就备份这个目录** |
| `COURSE_NAME` | `Python语言程序设计` | 课程名（页面标题、页眉） |
| `COURSE_ORG` | `《Python语言程序设计》课程组` | 页脚署名 |
| `PASS_LINE` | `60` | 合格线；`passed = 总分 >= PASS_LINE` |
| `TEACHER_KEY` | `change-me-please` | 教师后台口令。**部署前务必改成强口令** |
| `LLM_BASE_URL` | `https://api.deepseek.com/v1` | OpenAI 兼容接口的 base url（程序拼 `/chat/completions`） |
| `LLM_API_KEY` | 空 | 模型密钥。为空时自动进入演示模式（页面标注「演示评分」） |
| `LLM_MODEL` | `deepseek-chat` | 模型名。建议选上下文 ≥ 64K、指令跟随好的模型（档案文本可能较长） |
| `LLM_TIMEOUT` | `180` | 单次模型调用超时（秒） |
| `LLM_JSON_MODE` | `1` | 带 `response_format: {"type":"json_object"}`；网关返回 400 时自动去掉该参数重试一次 |
| `DEMO_MODE` | `0` | 设 `1` 强制演示评分（不调模型） |
| `REPO_URL` | 本仓库地址 | 首页「项目仓库」链接 |

配置读取规则：真实环境变量优先于 `.env`；`.env` 不要提交到 git（已在 `.gitignore`）。

启动自检：`curl http://127.0.0.1:8766/healthz` → `{"ok": true, "demo": false}`；`demo: true` 说明当前是演示模式（没配 key 或 `DEMO_MODE=1`）。

---

## 4. 部署到服务器

### 4.1 Docker（推荐）

```bash
cd site
docker build -t pyp-review-site .
docker run -d --name pyp-review --restart unless-stopped \
  -p 8766:8766 \
  -v /srv/pyp-review-data:/data \
  --env-file .env \
  pyp-review-site
```

- 镜像里 `DATA_DIR=/data`，所以用 `-v` 把宿主目录挂到 `/data`，容器重建数据不丢。
- `.env` 里的 `DATA_DIR` 在容器里用不上（会被 `-v` 覆盖），不用改。
- 升级：`git pull` → 重新 build → 停旧容器起新容器（数据在 `/data`）。

### 4.2 直接运行（systemd / 宝塔等均可）

```bash
cd /opt/py-collab-course-kit/site
python3 -m venv .venv && . .venv/bin/activate   # 可选
nohup python3 app.py > site.log 2>&1 &
```

systemd 单元示例（`/etc/systemd/system/pyp-review.service`）：

```ini
[Unit]
Description=pyp review site
After=network.target

[Service]
WorkingDirectory=/opt/py-collab-course-kit/site
ExecStart=/usr/bin/python3 app.py
Restart=always
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
```

### 4.3 配域名与 HTTPS（强烈建议）

学生要用浏览器上传、传学号姓名，**不要长期裸 HTTP 暴露在公网**。Nginx 反代示例：

```nginx
server {
    listen 443 ssl;
    server_name review.example.edu.cn;
    ssl_certificate     /etc/ssl/certs/review.pem;
    ssl_certificate_key /etc/ssl/private/review.key;
    client_max_body_size 10m;          # 要 >= 档案上限 8MB

    location / {
        proxy_pass http://127.0.0.1:8766;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_read_timeout 300s;       # 模型评分可能要 1–3 分钟
    }
}
```

不想自己维护服务器：WorkBuddy 的云服务/应用托管也能跑单端口 HTTP 服务，把 `site/` 整个作为项目、配置好环境变量即可，端口以平台分配为准（`site/app.py` 读 `HOST`/`PORT`）。

### 4.4 网络与防火墙

- 需要能出网访问模型接口（`LLM_BASE_URL`）；学生只需要能访问小站。
- 校内网直接开放 8766 端口也可以，但 `TEACHER_KEY` 一定要改。

---

## 5. 日常使用

### 5.1 开学：把学生带进门

给学生两样东西：**小站网址** + **4 个学生 skill**（推荐发 `release/pyp-student-skills.zip`，或让他们在仓库根目录执行 `python scripts/install_skills.py`）。明确两件事：

- 班级写法要统一（如 `2026级软件工程1班`），否则后台按班筛选/导出会分叉。
- 学生端靠学号+姓名+班级进入，重交保留版本并以最新版为准。

### 5.2 收档案之后：教师后台 `/teacher`

- **统计卡**：已提交学生、已评份数、合格率、平均分、有标记人数（按最新版本、按所选班级）。
- **列表**：学号、姓名、班级、项目、形态、O1–O4、R、总分、结果、标记、版本、查看。默认按总分从高到低；顶部可切班级。
- **报告页** `/teacher/report?sid=学号`：与学生端成绩单一致，多出「下载档案 HTML」（取回学生上传的原件，用于抽检/存证）与「人工复核改分」。
- **标记**：「未达验收」（O3 < 12）、模型给出的其他提示；「AI痕迹提示」在评分卡与 CSV 中单列。

### 5.3 复核改分 `/api/override`

报告页底部表单：只填要改的维度（0–20，步长 0.5），留空不改；**复核理由必填**。

- 改分**不删除**模型原评语：该维评语后追加「（教师复核改为 X 分：理由）」；学生端、报告页同步显示。
- 总分、是否合格、是否「未达验收」按改后的分重算。
- 原始模型分保存在 `scores_json`，复核存 `override_json`；想恢复原分，把该条 `override_json` 清回 `{}` 即可（或让学生重新上传新版本）。
- 建议改分前先核对报告里的"原文证据"和「下载档案 HTML」；改分记录会进 CSV 的「复核说明」列，便于评教留痕。

### 5.4 导出成绩 CSV 并导入学习通

`/teacher` 或 `/teacher/export?class=...`，UTF-8 带 BOM（Excel 直接打开不乱码），列：

```
学号, 姓名, 班级, 项目名, 形态, O1, O2, O3, O4, R, 总分, 是否合格, 标记, AI痕迹提示, 版本, 提交时间, 复核说明
```

- 每个班单独导一份（先切班级再导出），文件名即 `成绩汇总_<班级>.csv`。
- 导入学习通成绩管理时：按学习通模板把 `学号` 对应"学号/帐号"列、`总分` 对应成绩列；不需要的列删掉即可。
- 未提交/未评的学生不会出现在 CSV 里，用学习通名单反查补交。

---

## 6. 数据、备份与隐私

```
site/data/
├─ review.db              SQLite：表 submissions（每次上传一行、每个版本一行）
├─ uploads/<学号>/v<版本>.html   学生原始档案（服务器上的副本）
├─ .secret                会话签名密钥（首次启动自动生成，不要外泄）
```

`submissions` 关键字段：`student_id, name, class_name, project_name, form, version, status, scores_json, total, passed, flags_json, error, override_json, created_at`。

- **备份**：停服或直接拷 `site/data/`（低并发场景拷 SQLite 文件足够）；建议每班收完、期末前各备一次。
- **清理/重置**：停服后删除 `site/data/`，重启自动重建空库（`.secret` 也会重生成，所有人需重新登录）。**删之前先备份**。
- **隐私**：学号、姓名、班级、档案内容存在学校自己的服务器 SQLite 里；正式评分会把**档案文本发给模型接口**（`LLM_BASE_URL` 提供方）。若学校对数据出校有要求，请换成本地部署的模型网关（同一 OpenAI 兼容协议）或只用离线方式在本地评审。不要公开暴露 `site/data/` 目录。
- **安全**：`TEACHER_KEY` 用强口令并定期换；上传大小上限 8MB（代码常量 `MAX_UPLOAD`）；页面输出都做了 HTML 转义；教师/学生会话 cookie 名称为 `pyp_t` / `pyp_s`，与另一套件隔离。

---

## 7. 离线批量评审（不部署小站）

```bash
python scripts/install_skills.py --teacher      # 把 pyp-p5-eval 装进 ~/.workbuddy/skills/
```

1. 把全班的 `P4-项目档案.html` 收在一个文件夹（文件名带学号更好，例：`2026020117_苏晓航.html`）。
2. 在 WorkBuddy 新建对话，工作目录选这个文件夹，说：「用 pyp-p5 评审这个文件夹」。它会逐个用 `scripts/parse_archive.py` 解析内嵌 JSON，再按同一份评分指令打分，产出：
   - `评分报告/{学号}_{姓名}-评分报告.html`
   - `评分报告/json/{学号}_{姓名}.json`（schema `pyp-score-v1`）
   - `班级成绩汇总.csv` 与 `班级成绩汇总.html`
3. 只检查、不评分：`python skills/teacher/pyp-p5-eval/scripts/parse_archive.py 某档案.html`（`--json` 看摘要；解析失败退出码 2）。批量前可先跑一遍挑出坏档案。
4. 离线用的是当前对话里的模型；与小站后端是同一套口径和提示词（`references/scoring-prompt.md`）。两边分数不保证逐分一致（模型本身有波动），以你最终采用的一边为准，不要混算。

---

## 8. 评分质量怎么把关（Python 项目专属提示）

1. **抽样复核**：每班抽 5–8 份，看"模型引用的原文是否真的在档案里、是否支撑这个分"。Python 项目的常见偏差：
   - 报告好看但**没有真实运行证据**（O4 应低）；
   - 图表多但**回答不了 P2 提出的问题**（O3 可用分应低）；
   - 人测试由 AI 编造或只有 1 条（O4 应低）；
   - 反思写的全是"我学会了 pandas"式空话（R 应低）。
2. **看标记**：O3 < 12（未达验收）、AI 痕迹提示优先看；这两类最容易有争议。
3. **改口径**：发现系统性偏宽/偏严，改 `skills/teacher/pyp-p5-eval/references/scoring-prompt.md`（必要时同步 `rubric.md` 与学生 skill 里的同份文件），然后：
   ```bash
   python scripts/sync_prompt.py    # 重新生成 site/system_prompt.txt
   ```
   重启小站生效。**不要手改 `site/system_prompt.txt`**，它下一次同步会被覆盖。
4. **重评**：同一份档案重新上传即新版本重评；想批量重评旧数据目前没有后台按钮，可写脚本读 `uploads/` 从 `grade_archive` 重跑（`app.py` 内函数可直接复用）。
5. **失败处理**：模型调用失败会重试 1 次，仍失败则该版本记为 `status=error`（带原因），不计入成绩、不出现在教师列表与导出里；学生端看到失败提示，重新上传即新版本。常见原因：key 失效、超时（调大 `LLM_TIMEOUT`）、网关不支持 JSON 模式（程序已自动回退重试）。

---

## 9. 常见问题

| 问题 | 处理 |
| --- | --- |
| 学生说上传后没出分 | 看服务日志（终端/`site.log`）；常见是模型超时或 key 用尽，重传即可 |
| 上传提示「未找到 pyp-evidence 段」 | 不是 P4 生成的档案或内嵌块被改坏；让学生重新生成 `P4-项目档案.html` |
| 上传提示「学号不一致」 | 档案里的 `student.student_id` 与登录学号不同，请学生确认上传的是自己的档案 |
| 上传提示「文件过大（上限 8MB）」 | 让学生压缩内嵌图片、减少截图，规范是 ≤3MB |
| 列表里少了某学生 | 他没提交成功，或班级写法不同被筛掉了（切"全部班级"看） |
| 想改课程名/页脚 | `site/.env` 改 `COURSE_NAME`、`COURSE_ORG` 重启；注意学生 skill 生成的 HTML 页脚是固定文本，见 REUSE-GUIDE |
| 忘记教师口令 | 改 `site/.env` 的 `TEACHER_KEY` 重启即可（学生登录态不受影响，教师需重新登录） |
| 换服务器 | 拷整个 `site/`（不含 `data/`）+ 拷 `data/`；保留 `data/.secret`，学生 cookie 才不失效 |
| 两套课程套件同机跑 | 分别用 8765 / 8766 端口、不同 `DATA_DIR`；两套 skill 前缀不同，可同时安装 |

---

## 10. 相关文件

- `site/app.py`：服务端全部逻辑（配置、解析、评分、页面、导出）
- `site/system_prompt.txt`：模型系统提示词（由 `scripts/sync_prompt.py` 生成）
- `skills/teacher/pyp-p5-eval/references/scoring-prompt.md`：评分提示词的**唯一来源**（含输出 schema 与服务端处理规则）
- `skills/teacher/pyp-p5-eval/scripts/parse_archive.py`：档案解析/校验
- `examples/sample-archive/`：示例档案（虚构学生苏晓航《借阅雷达》，试跑用）
