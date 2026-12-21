<div align="center">

<img src="docs/assets/banner.svg" alt="Dyalect Research Blog" width="100%">

[English](README.md) · **简体中文**

<h3>6 篇关于 specialized model 的文章，每个结论都附上数字</h3>

`静态 HTML 和 CSS · 无框架 · 无构建步骤 · 由 main 发布到 GitHub Pages`

[阅读博客 →](https://dyalect-ai.github.io/blog/)

[概览](#概览) · [亮点](#亮点) · [快速开始](#快速开始) · [详细文档](#详细文档)

<img alt="Posts" src="https://img.shields.io/badge/posts-6-000000?labelColor=F4F3EF">
<img alt="Build" src="https://img.shields.io/badge/build-none%20at%20serve%20time-000000?labelColor=F4F3EF">
<img alt="Hosting" src="https://img.shields.io/badge/hosting-GitHub%20Pages-000000?labelColor=F4F3EF">
<img alt="License" src="https://img.shields.io/badge/license-MIT%20%2B%20CC%20BY%204.0-000000?labelColor=F4F3EF">

</div>

## 概览

这是 Dyalect 的公开研究博客：我们在构建 specialized model 时学到的东西，每个结论都附上数字。首页和文章索引是纯静态的 HTML 和 CSS，没有框架，没有运行时依赖，serve 时也没有构建步骤。GitHub Pages 直接发布 `main` 的仓库根目录。

## 亮点

| | |
| :--- | :--- |
| **6 篇文章** | 每篇在 `<slug>/` 里自成一体，由产出它的项目导出 |
| **0 次运行时请求** | 没有字体 CDN、没有统计、没有 JavaScript bundle、没有 hydration |
| **1 个数据源** | `posts.json` 经 `build.py` 生成首页、文章索引和 404 页面 |
| **Signal 风格** | 橙、黑、白和一种暖灰；平面填充、1px 细线、圆角不超过 4px |
| **许可** | 代码 MIT，文章 CC BY 4.0，Geist 字体 SIL OFL 1.1 |

## 快速开始

见 [Local preview](README.md#local-preview)：`python3 -m http.server -d . 8000`，然后打开 <http://127.0.0.1:8000/>。

## 详细文档

完整的技术文档在英文 README 中：

- [What this is](README.md#what-this-is) — 仓库就是博客本身，为什么不在运行时取任何资源
- [Layout](README.md#layout) — 文件和目录的作用
- [Post anatomy](README.md#post-anatomy) — 一篇文章里的文件
- [Writing a post](README.md#writing-a-post) — 导出文章、登记、`python build.py`
- [Local preview](README.md#local-preview) — 本地预览
- [Publishing](README.md#publishing) — GitHub Pages 和 `site.json` 里的 base
- [License](README.md#license) — 代码、内容、字体的许可
