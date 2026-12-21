# guci.new.cd

Guci 的个人主页，一个零依赖、纯静态的单页站点。深色 / 浅色双主题、移动端适配、本地资源、无外部 CDN 依赖。

线上地址：[https://guci.new.cd](https://guci.new.cd)

> 完整的部署过程、GitHub Pages 设置、Yunamo DNS 配置和排错记录见
> [docs/deployment-guide.md](docs/deployment-guide.md)。

## 本地预览

在项目目录下启动任意静态服务器即可：

```bash
python -m http.server 8000
# 打开 http://localhost:8000
```

直接双击 `index.html` 也能查看，但 404 页面和站点图标使用根路径，建议用本地服务器预览。

## 目录结构

```text
.
├── index.html                  # 主页
├── 404.html                    # GitHub Pages 404 页面
├── favicon.svg                 # 站点图标
├── site.webmanifest            # PWA 清单
├── robots.txt
├── sitemap.xml
├── CNAME                       # 自定义域名（GitHub Pages）
├── .nojekyll                   # 关闭 Jekyll，按原样发布
├── assets/
│   ├── styles.css              # 全部样式与主题变量
│   ├── main.js                 # 主题切换、滚动动画、卡片光晕
│   ├── avatar.jpg              # 头像
│   ├── og.png                  # 社交分享图（1200×630）
│   ├── apple-touch-icon.png
│   ├── icon-192.png
│   └── icon-512.png
├── docs/
│   └── deployment-guide.md     # 完整上线操作文档
└── tools/
    ├── generate_icons.py       # 生成 PNG 图标
    └── og.html                 # 分享图源文件
```

## 内容修改

- **头像**：替换 `assets/avatar.jpg`，建议使用 1:1 的正方形图片。
- **文案与项目**：直接编辑 `index.html` 中对应段落；项目卡片在 `#projects` 区域，每张卡片是一个指向 GitHub 仓库的 `<a>`。
- **技能标签**：编辑 `#about` 下的 `.skills-grid`。
- **配色**：在 `assets/styles.css` 顶部的 `:root[data-theme="dark"]` 与 `:root[data-theme="light"]` 中调整变量。
- **重新生成图标**：

  ```bash
  python tools/generate_icons.py
  ```

- **重新生成分享图**：用浏览器打开 `tools/og.html`，以 1200×630 视口截图，保存为 `assets/og.png`。页面自带的 OG 标签指向这个文件。

> 当前页面中的简介、技能和项目列表来自 Guci 的 GitHub 公开资料（2026-12 采集）。公开仓库数量、头像或项目信息变化后，记得同步更新。

## 部署到 GitHub Pages

1. 仓库根目录保持本项目的文件结构（`index.html` 在根目录）。
2. 在 GitHub 仓库 **Settings → Pages** 中，将 **Source** 设为 `Deploy from a branch`，分支选择 `main`，目录选择 `/ (root)`。
3. 等待 Pages 构建完成，站点会先出现在 `https://<用户名>.github.io/<仓库名>/`。
4. 在 **Custom domain** 填写 `guci.new.cd` 并保存。仓库里的 `CNAME` 文件会让该设置持久化。
5. 在域名服务商处配置解析。本项目当前使用 Yunamo，配置的是：

   | 类型 | 主机记录 | 值 |
   | --- | --- | --- |
   | CNAME | `@` | `G-holic.github.io` |

   在 GitHub 看来，`guci.new.cd` 是 `new.cd` 的子域名，官方推荐使用 CNAME。Yunamo 的 **DNS 记录**页面顶部有一个 **「拉平 @ CNAME」** 开关，默认开启，请把它关闭，让 GitHub 能查到显式 CNAME。如果服务商只能提供 ALIAS 而没有 CNAME，可以改用：

   - `ALIAS` / `@` / `G-holic.github.io`；
   - 或 4 条 `A` 记录（`@` 分别指向 `185.199.108.153`、`185.199.109.153`、`185.199.110.153`、`185.199.111.153`）。

6. 等待 GitHub Pages 检测到 DNS 并签发 HTTPS 证书（通常几分钟到几小时）。在 **Settings → Pages** 勾选 **Enforce HTTPS**。
7. 打开 `https://guci.new.cd` 验证。

### Yunamo 的注意事项

当前域名的 DNS 由 Yunamo 托管。Yunamo 的 DNS 面板用 `@` 表示域名本身，本项目实际使用的是：

```text
类型: CNAME    名称: @    值: G-holic.github.io
```

Yunamo 在 DNS 记录页面顶部提供 **「拉平 @ CNAME」** 开关（默认开启）。本项目已经把该开关关闭，因此权威 DNS 查询会返回显式 CNAME，再继续解析到 GitHub Pages 的 A / AAAA 记录。配置完成后可用以下命令检查：

```bash
nslookup guci.new.cd
```

### HTTPS 证书

GitHub Pages 会在 DNS 生效后自动申请 Let's Encrypt 证书，通常几分钟到一小时。证书签发前，`https://guci.new.cd` 可能显示证书错误，这属于正常等待过程；可以先通过 `http://guci.new.cd` 访问。

若长时间（超过 24 小时）仍未签发，可以检查：

- 自定义子域名是否已经使用 CNAME（并尽量关闭拉平）；
- CAA 记录是否允许 `letsencrypt.org`；
- 是否在 Pages 设置中移除并重新添加自定义域名，以触发新的证书任务；
- GitHub Pages 状态页是否有故障；
- `new.cd` 属于共享后缀且不在 Public Suffix List 中时，Let's Encrypt 的证书配额可能被同后缀用户共享，需要等待配额恢复，或改用 Cloudflare Pages 等托管方式。

## 说明

- 站点没有构建步骤，也没有第三方依赖，文件改完推送即可生效。
- 头像、简介和项目内容归 Guci 所有；页面代码可自由参考。
