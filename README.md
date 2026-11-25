# koujiaohan.github.io

个人技术博客（GitHub Pages 用户页）：**https://koujiaohan.github.io**

纯静态站点，零第三方依赖。**数据驱动 + 一键构建**：所有项目集中在一处配置，改完跑一条命令，首页/配图/文章页全部自动拼装好。

---

## 加一个新项目（拼图式，3 步）

整个站点的"积木"是 `data/projects.json` 里的一个对象 + 一份正文片段。加项目就是拼一块新积木：

### 1. 在 `data/projects.json` 的 `projects` 数组里复制一个对象

```jsonc
{
  "id": "my-new-project",        // 唯一英文 id，决定正文文件名和文章 URL
  "no": "11",                    // 显示序号
  "cat": "ai",                   // 分类：ai / embed / data / flow（对应筛选按钮）
  "tag": "多 Agent",             // 卡片上显示的分类标签
  "title": "标题",
  "desc": "卡片摘要一两句",
  "date": "2026-11",
  "read": "约 7 分钟",
  "img": "p-my-new-project.svg", // 配图文件名（构建时自动生成）
  "sections": ["章节一", "章节二"],  // 目录标题，顺序要和正文里的 h2 一致
  "metrics": [
    {"n": "10×", "l": "提速"},{"n": "5ms", "l": "延迟"},
    {"n": "0", "l": "成本"}
  ],                              // 配图底部的 3 个关键数字
  "art": {
    "kind": "funnel",            // 配图模板类型（见下表）
    "main": "#4f46e5",           // 主色（也用于该卡片的分类色）
    "c1": "#eef2ff",             // 背景渐变起色
    "c2": "#e0e7ff",             // 背景渐变止色
    "badge": "Python / 新项目"   // 配图顶部小标题
  }
}
```

### 2. 写正文片段 `data/posts/my-new-project.html`

只放 `<article>` 里的内容，不要写导航/页脚/目录（模板会自动加）：

```html
<h1>我的新项目：一句话讲清价值</h1>
<div class="meta"><span>2026-11 · 分类 · 副标题</span><span>约 7 分钟</span></div>
<p class="lead">导语，第一眼要讲清项目解决什么问题。</p>
<div class="metrics"> ... 关键数字卡 ... </div>
<h2>第一个章节</h2>
<p>正文……</p>
<h2>第二个章节</h2>
<p>正文……</p>
```

`<h2>` 的数量和顺序，要和 JSON 里的 `sections` 一一对应（目录从那里生成）。

### 3. 构建

```bash
python build.py
```

自动生成：`index.html`、10 篇（现在是 11 篇）文章页、`assets/img/p-*.svg` 配图、`assets/app.js`。然后提交推送即可：

```bash
git add -A && git commit -m "blog: 新增 xx 项目" && git push
```

---

## 配图模板类型（`art.kind`）

| kind | 画面 |
|---|---|
| `wave` | 设备俯视图 + 示波器波形（硬件/调试） |
| `funnel` | 多来源 → 漏斗筛选 → 打分条（数据/筛选） |
| `gate` | 写稿 → 草稿箱 → 人工闸门 → 发布（工作流/边界） |
| `network` | 素材堆 → 处理芯片 → 关联网络（知识库/图谱） |
| `loop` | 循环箭头 + 常驻窗口 + 验收盾（自愈/守护） |
| `hub-orch` | 中心调度 + 三个角色 + 打回环（Agent 编排） |
| `hub-mcp` | 中心总线 + 三个 Agent + 统一接口（MCP/协作） |
| `film` | 代码窗 → 帧格 → 播放器（视频/渲染） |
| `queue` | 多写者 → 队列 → 单写者 → 仓库（并发/队列） |
| `asr` | 波形 → 推理芯片 → 文字稿（转写/推理） |

现有 10 张图各用一种模板 + 不同配色，零重复。新项目如果和某类相似，直接复用对应 kind 并换个主色即可；也可以照着 `build.py` 里的 `art_*` 函数加一种新图形。

---

## 目录结构

```
build.py                 构建脚本（核心：数据 → 全站）
data/
  projects.json          唯一数据源（站点信息 + 分类 + 所有项目）
  posts/{id}.html         每篇正文片段
index.html               生成物 · 首页
posts/{id}.html          生成物 · 文章页
assets/
  style.css              设计系统（分类色 + 动效 + 深浅主题）
  app.js                 生成物 · 全站交互（筛选/主题/进度/进场/目录高亮）
  img/                   生成物 · 每项目专属 SVG 配图
```

> 注意：`index.html`、`posts/*.html`、`assets/app.js`、`assets/img/p-*.svg` 都是生成物，**不要手改**——改了下次 `build.py` 会覆盖。要改内容就改 `data/`。

## 本地预览

```bash
python -m http.server 8000
# http://localhost:8000
```

## 设计说明

- **分类色贯穿**：AI=紫、嵌入式=青、数据=蓝、自动化=橙（每篇还可有自己的主色），标签/编号/光晕/箭头/头图描边都跟着走。
- **动效**：hero 依次淡入、卡片错峰上浮、头图进场、光晕跟随鼠标、数字滚动、目录高亮、主题按钮切换；全部尊重 `prefers-reduced-motion`。
- **深浅双主题**：点击导航右侧 ◐ 切换，选择存 localStorage。
- 推送到 `main` 后 GitHub Pages 自动发布。
