# 成果 HTML 规范（v1）

适用：P1–P4 每个阶段定稿后生成的**自包含 HTML 报告**（存档、提交、评审解析都用它），以及 V0.1 / V0.2 的**成果预览页**。

> 本套件是高等教育出版社《智能时代的Python程序设计》教材的配套资源，用于《Python语言程序设计》课程。

## 硬性要求

1. **单文件自包含**：样式写在 `<style>` 内；不引用外链 CSS / 字体 / 脚本 / 图标 / 图片（图表用内联 SVG 或 base64 内嵌 PNG；截图需 base64 内嵌）。断网也要能完整打开。
2. **编码**：`<meta charset="UTF-8">` 必须是 `<head>` 里第一个标签。
3. **禁 emoji 与装饰符号**：不出现 😀🐱📊✅ 这类 emoji，也不出现 ★●➜▶① 这类图形/序号符号；序号用 `1. 2. 3.` 或 CSS 色块。
4. **页脚**：页面最底部居中小字：`《Python语言程序设计》课程组`。
5. **页头信息条**：课程名 · 阶段编号 · 姓名 / 学号 / 班级 / 日期。
6. **主题色**：按项目语义派生 **1 个主色 + 1 个强调色**（写在 `:root` 变量里）；浅色背景、深色文字，保证投屏与打印都清楚；禁止黑底金字。
7. **字号**：正文 ≥ 15px，标题 26–34px；行高 ≥ 1.7。
8. **文件大小**：P1–P3 ≤ 1MB；P4 ≤ 3MB；成果预览 ≤ 2MB（截图转 JPEG、宽 ≤ 900px、quality ≤ 60 后再内嵌；图表优先用内联 SVG，体积小、放大不糊）。
9. **打印友好**：全部内容默认可见，不依赖点击才显示（若用了 `<details>` 折叠，打印样式里展开）。
10. **只放成果与过程记录**，不要把整段聊天记录贴进去；代码只贴关键片段（≤30 行/段），完整代码在 `py-project/src/` 里。

## 必备区块（P1–P3 通用）

1. 标题区：阶段名 + 项目名 + 学生信息条
2. 本阶段产出（卡片 / 表格）
3. 过程记录：人的选择、理由、被否掉的选项、人改写的痕迹（原文保留）
4. 反思问答：问题原文 + 人答原文
5. 数据来源（有检索/数据时；写清来源、字段、合规说明）
6. 页脚

## 页面骨架（照此改写，只替换 `{…}` 与 `:root` 色值）

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{阶段} · {项目名} · {姓名}</title>
<style>
:root{
  --ink:#1f2328; --dim:#5b6470; --line:rgba(31,35,40,.14);
  --accent:#1f5f8b; --accent-soft:rgba(31,95,139,.10); --bg:#f6f7f4; --card:#ffffff;
}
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
.grid{display:grid;gap:14px}.g2{grid-template-columns:repeat(2,1fr)}.g3{grid-template-columns:repeat(3,1fr)}
@media(max-width:700px){.g2,.g3{grid-template-columns:1fr}}
table{width:100%;border-collapse:collapse;margin:10px 0;font-size:15px}
th,td{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
th{background:var(--accent-soft);font-weight:600}
.tag{display:inline-block;font-size:12px;padding:1px 8px;border-radius:999px;background:var(--accent-soft);color:var(--accent);margin-right:4px}
.q{font-weight:600;color:var(--accent);margin-top:14px}
.a{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin-top:6px;white-space:pre-wrap}
pre{background:#f2f4f1;border:1px solid var(--line);border-radius:8px;padding:10px 12px;overflow:auto;font-size:13px;line-height:1.55}
.footer{text-align:center;font-size:12px;color:var(--dim);margin-top:56px;padding-top:16px;border-top:1px solid var(--line)}
@media print{body{background:#fff}.page{max-width:none;padding:0}details{display:block}details>*{display:block}}
</style>
</head>
<body>
<div class="page">
  <div class="bar"><span><b>《Python语言程序设计》</b> Python 真实项目</span><span>教材配套：高等教育出版社《智能时代的Python程序设计》</span><span>阶段：P1 问题定义</span><span>姓名：{姓名}</span><span>学号：{学号}</span><span>班级：{班级}</span><span>日期：{YYYY-MM-DD}</span></div>
  <h1>{阶段结论式标题}</h1>
  <p class="sub">{项目名} · {一句话说明}</p>

  <h2>1. 本阶段产出</h2>
  <div class="card">{…卡片/表格…}</div>

  <h2>2. 过程记录</h2>
  <div class="card">{…候选、圈选、理由、改写痕迹…}</div>

  <h2>3. 反思问答</h2>
  <p class="q">1. {问题原文}</p>
  <p class="a">{人答原文}</p>

  <h2>4. 数据来源</h2>
  <div class="card">{…检索来源 / 数据点 / E1-E2-E3 标注 / 数据合规说明；无则写"本阶段未使用外部数据"…}</div>

  <div class="footer">《Python语言程序设计》课程组</div>
</div>
</body>
</html>
```

## 成果预览页（V0.1 / V0.2 各一份）

- 文件：`py-project/versions/v0.1-成果预览.html`、`py-project/versions/v0.2-成果预览.html`。
- 这是 Python 程序**跑出来的东西**的静态快照：把 `outputs/` 里的图表、关键数字、结论、运行命令与示例输出整理成一页（数据报告 / 工具运行样例 / 模型评估报告，按项目形态取其一）。图表优先用**内联 SVG**（Python 里 `matplotlib` 可另存 PNG 再 base64 内嵌；也可用 `svg` 后端或直接手写 SVG）。
- 必须包含：运行方式（`python src/main.py --data data/raw/xxx.csv` 这种可复制的命令）、环境（Python 版本 + 用到的库）、关键数字（数据量、清洗前后行数、核心指标）、图表（≥3 张，每张有标题和一句结论）、结论与建议（≥2 条）。
- 硬性要求同上（自包含、UTF-8 首行、无 emoji、页脚课程组、≤2MB、无外链）。

## P4 档案额外要求

- 档案是**单文件提交物**，须内嵌两段机器可读 JSON（评审小站解析用），放在 `</body>` 前、独立 `<script>` 块：
  ```html
  <script type="application/json" id="pyp-archive-meta">{…meta…}</script>
  <script type="application/json" id="pyp-evidence">{…evidence 全文…}</script>
  ```
  - 必须是合法 JSON；内容里的 `<` 一律写成 `\u003c`（防止 `</script>` 提前闭合），`>` 可写成 `\u003e`。
  - 生成后自查：用脚本或人工确认两段都能被 `JSON.parse` 解析。
- 最终成果预览 V0.2 内嵌为可预览页：放进 `<script type="text/template" id="pyp-product-v02">…</script>`（`versions/v0.2-成果预览.html` 的完整 HTML），用 `iframe srcdoc` 在档案里点"查看最终成果预览"显示；若其中含 `</script>` 字样，同样转义为 `<\/script>`。
- 档案正文固定 9 节：`1. 基本信息` `2. 项目时间线` `3. 最终产品（V0.2 成果预览）` `4. 成果物清单与关键内容` `5. 关键决策记录` `6. 各阶段反思问答` `7. 方法` `8. 个人成长：4F 反思` `9. 证据索引`。
- 头部信息条之外，加"怎么运行最终产品"的说明（Python 版本、依赖安装命令、运行命令、示例数据在哪、预期输出）。
- 交付时提醒：保存为 UTF-8；如打开乱码，用记事本「另存为」选 UTF-8 重存。
