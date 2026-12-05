# 把当天文章推上 Apropos 档案页

写文章本身还是要做的。这个脚本只负责把已经写好的中英对照章节插入 `apropos.html`，提交并推到 `main`，由 GitHub Pages 上线。不要用它改 `epoch.html` 或 `index.html`。

## 准备一篇文章

写一个 JSON 文件，例如 `incoming/today.json`：

```json
{
  "id": "why-the-title-is-short-kebab",
  "title_en": "Why the English Title Reads Like This",
  "title_zh": "中文标题",
  "date": "2026-12-06",
  "paragraphs": [
    {"en": "First English paragraph.", "zh": "第一段中文。"}
  ]
}
```

- `id` 是章节锚点，小写短横线，全站不能重复。
- `date` 用 `YYYY-MM-DD`。
- 中文必须是定稿，英文从中文译出，不要反向翻译。
- 如果某一段中英句子不是一对一，再加可选的 `pair_map`，键用脚本分配的 id：第 N 章是 `title-zh-N` 和 `cN-pK-zh`，格式与页面里现有的 `pairMap` 相同。句子数已经对齐时不必写。

## 推上线

在仓库根目录：

```bash
scripts/publish.sh incoming/today.json
```

只预览、不改文件：

```bash
python3 scripts/add-article.py --dry-run incoming/today.json
```

脚本会把新章节插到现有文章之上，更新左侧目录，章节号按罗马数字递增，并保留栏宽、对照高亮和现有按钮。然后提交 `apropos.html`，推到 `main`。

推送需要 GitHub 凭据：已登录的 `gh`/`git`，或环境变量 `GH_TOKEN` / `APROPOS_GITHUB_TOKEN`（需要写入本仓库的权限）。
