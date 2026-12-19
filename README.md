# MY-TOOLS-WEB · Smart Tool Hub

22 个免费在线计算器合集（房贷、贷款、信用卡还款、复利、个税、BMI、年龄、日期差、单位换算等），纯静态 HTML + CSS + JS，无后端依赖。

**在线访问：** <https://cjh326.github.io/MY-TOOLS-WEB/>

## 目录结构

- `index.html` — 首页，全部工具导航
- `<tool-name>/index.html` — 每个计算器一个独立页面（含嵌套的长尾页面，如 `mortgage-calculator/30-year-fixed-100k/`）
- `assets/` — 样式、脚本、图标、分享图
- `site.webmanifest`、`robots.txt`、`sitemap.xml`、`404.html`

## 部署说明

站点原按根路径部署设计（站内链接为 `/xxx/`）。为适配 GitHub Pages 项目子路径
`https://cjh326.github.io/MY-TOOLS-WEB/`，站内所有链接、图标与 manifest 路径已统一加上
`/MY-TOOLS-WEB/` 前缀；`canonical`、`og:url`、JSON-LD 中的站点地址仍指向正式域名
<https://www.toolifyhub.site/>，避免与正式站点重复收录。

## 官网

官网：[比格网络 · 外贸网站建设](https://sz-xhg.com)
外贸网站建设 / 品牌官网设计 / 外贸独立站开发 / Google SEO 优化