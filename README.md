# arthur1573.github.io

个人技术笔记站点。纯静态文件，没有构建步骤，仓库根目录即站点根目录。

内容全部是手写的静态文件：HTML 页面、TXT 原始笔记，加上少量配套脚本与站点配置文件（`robots.txt`、`sitemap.xml`、`favicon.ico`、`_redirects`）。

## 站点入口

| 地址 | 后端 |
|---|---|
| https://arthur1573.github.io/ | GitHub Pages |
| https://zhaoyatao.com/ | Cloudflare Pages 项目 `html` |

两个入口发布的是同一份内容。

## 目录约定

- `index.html` — 首页，按主题分组列出全部笔记
- `*.html` — 带排版的笔记页，每页自带 `<!DOCTYPE html>`、`charset`、`viewport`
- `*.txt` — 原始笔记，内容多为终端输出与配置片段，方便直接复制
- `search.html` — 站内搜索页，纯前端匹配，数据来自 `search-index.json`
- `search-index.json` — 搜索索引（标题、分组、日期、正文摘要），由脚本生成
- `build_search_index.py` — 从 `index.html` 目录结构重新生成索引
- `build_sitemap.py` — 从 `index.html` 目录结构生成 `sitemap.xml`
- `404.html` — 找不到页面时返回的页面，含常用入口
- `favicon.ico` — 站点图标
- `robots.txt` — 允许全站抓取，指向 `sitemap.xml`
- `sitemap.xml` — 24 条页面地址，URL 为无后缀形式
- `*.py` / `*.c` — 与笔记配套的小脚本

## URL 规范

站内链接统一写成 `foo.html`，在两个入口都能直接打开。Cloudflare Pages 会把 `foo.html` 308 到无后缀的 `foo`，因此对外暴露的规范地址是无后缀形式：

- 每个页面带 `<link rel="canonical">`，指向 `https://zhaoyatao.com/<page>`（首页为 `/`）
- `sitemap.xml` 只列无后缀地址
- 改内容后跑 `python3 build_sitemap.py` 刷新

## 分支

| 分支 | 用途 |
|---|---|
| `0.3` | 当前主线，默认分支，也是 GitHub Pages 与 Cloudflare Pages 的生产分支 |
| `0.2` | 上一版主线（站内搜索、P0/P1 修复完成时的状态），只留历史 |
| `0.1` | `main` 的完整快照（旧版站点），用于回退 |
| `main` | 已停更，内容与 `0.1` 相同 |

回退到旧版内容（保留历史，可再切回）：

```bash
git checkout 0.3
git revert <要抵消的提交>
git push
```

## 部署

两条链路都从 `0.3` 出发，push 即上线：

1. **GitHub Pages** — `.github/workflows/static.yml` 把仓库根目录整包上传，触发分支只有 `0.3`（`github-pages` 环境的允许分支也需包含 `0.3`）。
2. **Cloudflare Pages** — 项目 `html`（`html-d9h.pages.dev`）绑定本仓库，`production_branch` 为 `0.3`，自定义域名 `zhaoyatao.com`、`www.zhaoyatao.com`。

没有构建命令，也没有输出目录，发布的就是仓库根目录原样内容，因此 `.github/`、`*.txt` 也会一并公开。

## 本地预览

```bash
python3 -m http.server 8000
```

## 新增一篇笔记

1. 新建 `foo.txt` 写内容；需要排版时再包一层 `foo.html`
2. 在 `index.html` 对应分组的列表里加一条 `li`
3. 在仓库根目录跑 `python3 build_search_index.py` 与 `python3 build_sitemap.py`
4. push 到 `0.3`，两条链路自动发布

## 说明

- 页面之间不做构建期依赖，单页可直接打开，样式全部内联，无外部 CSS 依赖。
- 仓库内容不含统计代码；Cloudflare 侧会在响应里注入 Pages Web Analytics 信标与 Rocket Loader 脚本，这部分不在仓库中，也不影响本地打开。
