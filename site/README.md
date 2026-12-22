# 课程评审小站 · 部署速查

> **本套件是高等教育出版社《智能时代的Python程序设计》教材的配套资源，用于《Python语言程序设计》课程。**

单文件 Python 服务（`app.py`），**零第三方依赖**（Python 3.9+ 标准库：`http.server` + `sqlite3` + `urllib`）。
学生传《项目档案》即出五维成绩单；教师口令进后台按班看分、复核改分、导出 CSV。完整说明见 [`../docs/TEACHER-GUIDE.md`](../docs/TEACHER-GUIDE.md)。

## 本地跑起来

```bash
cd site
cp .env.example .env         # Windows: copy .env.example .env
# 编辑 .env：TEACHER_KEY=你的口令；正式评分填 LLM_BASE_URL / LLM_API_KEY / LLM_MODEL
python app.py                # http://127.0.0.1:8766
```

- 学生入口：<http://127.0.0.1:8766/login>
- 教师后台：<http://127.0.0.1:8766/teacher/login>
- 健康检查：<http://127.0.0.1:8766/healthz>（`{"ok": true, "demo": false}`；`demo: true` 表示当前不调模型）

只想试界面：`DEMO_MODE=1`（或 `LLM_API_KEY` 留空）→ 演示评分，页面标注「演示评分」，**不要用于正式成绩**。
示例档案：`../examples/sample-archive/P4-项目档案.html`（虚构学生苏晓航 / 借阅雷达，演示模式 91 分）。

## 环境变量

| 变量 | 默认 | 说明 |
| --- | --- | --- |
| `HOST` / `PORT` | `0.0.0.0` / `8766` | 监听地址与端口（与另一套课程套件的 8765 错开） |
| `DATA_DIR` | `./data` | SQLite、上传档案、签名密钥；备份它即可 |
| `COURSE_NAME` / `COURSE_ORG` | Python语言程序设计 / 《Python语言程序设计》课程组 | 页眉与页脚 |
| `PASS_LINE` | `60` | 合格线 |
| `TEACHER_KEY` | `change-me-please` | 教师后台口令，**部署前必改** |
| `LLM_BASE_URL` | `https://api.deepseek.com/v1` | OpenAI 兼容接口（程序拼 `/chat/completions`） |
| `LLM_API_KEY` | 空 | 为空则自动演示模式 |
| `LLM_MODEL` | `deepseek-chat` | 模型名 |
| `LLM_TIMEOUT` | `180` | 单次调用超时（秒） |
| `LLM_JSON_MODE` | `1` | 带 `response_format=json_object`；网关返回 400 时自动去掉重试 |
| `DEMO_MODE` | `0` | 设 `1` 强制演示评分 |
| `REPO_URL` | 本仓库 | 首页「项目仓库」链接 |

## Docker

```bash
docker build -t pyp-review-site .
docker run -d --name pyp-review --restart unless-stopped \
  -p 8766:8766 -v /srv/pyp-review-data:/data --env-file .env pyp-review-site
```

`DATA_DIR` 在容器内固定为 `/data`，数据卷挂到 `/data`；`.env` 里的 `DATA_DIR` 在容器里不生效。

## 反向代理（HTTPS）

```nginx
server {
    listen 443 ssl;
    server_name review.example.edu.cn;
    ssl_certificate     /etc/ssl/certs/review.pem;
    ssl_certificate_key /etc/ssl/private/review.key;
    client_max_body_size 10m;
    location / {
        proxy_pass http://127.0.0.1:8766;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_read_timeout 300s;   # 模型评分可能要 1–3 分钟
    }
}
```

## 改评分提示词之后

```bash
python ../scripts/sync_prompt.py     # 从 ../skills/teacher/pyp-p5-eval/references/scoring-prompt.md 生成 system_prompt.txt
# 重启 app.py
```

不要手改 `system_prompt.txt`；`python ../scripts/check_consistency.py` 会检查是否同步。

## 路由一览

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/` | 首页（含教材配套与课程定位说明） |
| GET | `/healthz` | 健康检查（含是否演示模式） |
| GET | `/login` `/me`（`?v=版本`） | 学生登录页 / 成绩单（可看历史版本） |
| POST | `/api/login` `/api/logout` | 学生登录（学号+姓名+班级）/ 退出 |
| POST | `/api/upload` | 上传档案（原始 HTML body，`X-File-Name` 头），同步评分并返回 `{ok, version, total, passed}` |
| GET/POST | `/teacher/login` `/api/teacher/login` `/api/teacher/logout` | 教师登录 / 退出 |
| GET | `/teacher`（`?class=`） | 教师后台：班级统计与列表 |
| GET | `/teacher/report?sid=` | 学生报告（含复核改分表单） |
| POST | `/api/override` | 教师复核改分（`sid, O1..R, reason`） |
| GET | `/teacher/export?class=` | 导出成绩 CSV（UTF-8 带 BOM） |
| GET | `/teacher/raw?sid=` | 下载学生上传的档案原件 |
