# 共产合作社区官网

- 网站设计：WuBarlynn
- 仓库：`GongChan-Community/GongChan-Community-Page`（public）
- 线上地址（GitHub Pages）：<https://gongchan-community.github.io/GongChan-Community-Page/>

push 到 `main` 后，GitHub Actions 自动检测 GitHub Pages 设置并构建：

- **没有自定义域名**（当前）：项目页子路径构建（`BASE_PATH=/GongChan-Community-Page`，`SITE_URL=https://gongchan-community.github.io/GongChan-Community-Page`），资源走 `/GongChan-Community-Page/assets/...`。
- **设置自定义域名后**：自动切换为根路径构建（`BASE_PATH` 为空，`SITE_URL=https://<自定义域名>`），资源直接走 `/assets/...`，并在 `gh-pages` 根目录写入 `CNAME` 文件。

随后把 `dist/`（含 `.nojekyll`）推送到 `gh-pages` 分支，由 GitHub Pages 发布（Source：`gh-pages` 分支 `/`）。

## 目录

```
content/                 站点内容（site / recruitment / members / gallery JSON）
assets/img/              图片（画廊、成员头像、海报、二维码、OG、favicon 全套）
src/                     site.css 与 app.js 源码
scripts/
  build_site.py            生成 dist/（Python 3，零依赖）
  build_fonts.py           按页面用字下载 WOFF2 子集并自托管（需联网）
.github/workflows/deploy.yml   push main → 构建并推送 gh-pages
docs/01-架构与设计理念.md
```

页面：`/` 首页、`/gallery/` 画廊、`/members/` 成员、`/join/` 加入我们、`404.html`；另有 `robots.txt`、`sitemap.xml`、`_headers`。

## 更新内容

- 成员：`content/members.json`（头像 `assets/img/avatars/<uuid>.png`）
- 画廊：`content/gallery.json`（图片 `assets/img/gallery/`）
- 招新文案：`content/recruitment.json`
- 站点信息：`content/site.json`

改完本地构建：

```bash
python3 scripts/build_site.py && python3 scripts/build_fonts.py
```

然后 push `main`，GitHub Actions 自动发布到 GitHub Pages。

## 设计要点

- 像素合作社风格：纸底 `#F1EBDD`、墨黑 `#171410`、朱红 `#C32B1E`、麦黄 `#EDB53E`、松绿 `#2D5C46`
- 字体：Noto Serif SC / Noto Sans SC / IBM Plex Mono / Space Grotesk，按页面用字子集化并自托管（约 250KB WOFF2）
- 20 幅画廊作品（MIXKINE、86zx、Yugut_、Su_Wai_ai、hc_G 署名）、21 位成员、灯箱键盘/触屏、自绘像素「共」favicon
- 无追踪、无 Cookie、零第三方脚本；页脚署名：`网站设计：WuBarlynn`
