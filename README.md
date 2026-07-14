# koujiaohan.github.io

个人技术博客（GitHub Pages 用户页），访问地址：**https://koujiaohan.github.io**

纯静态站点，**无构建步骤、无第三方运行时依赖**（图标/图表均为内联 SVG）。clone 即跑。

## 站点结构

```
index.html              首页（关于我 + 文章卡片）
posts/
  gpu-transcribe.html   本地 GPU 转写提速 10 倍
  agent-orchestrator.html  主 agent 编排子 agent
  mcp-collab.html       MCP 多 agent 协作
assets/style.css        统一样式
```

## 本地预览

```bash
python -m http.server 8000
# 浏览器打开 http://localhost:8000
```

或直接用浏览器打开 `index.html`。

## 文章一览

| 主题 | 对应代码仓库 |
|---|---|
| 本地 GPU 转写（faster-whisper + ffmpeg + CUDA） | [local-gpu-transcribe](https://github.com/koujiaohan/local-gpu-transcribe) |
| 多 agent 编排（Orchestrator + specialist） | [ai-agent-orchestrator](https://github.com/koujiaohan/ai-agent-orchestrator) |
| MCP 多 agent 协作（group chat 工具集） | [multi-agent-mcp-demo](https://github.com/koujiaohan/multi-agent-mcp-demo) |

每篇文章均附真实可运行代码链接，欢迎 clone 验证。

## 部署

推送到 `main` 分支后，GitHub Pages 自动发布（用户页仓库 `username.github.io` 默认启用）。无需额外配置。
