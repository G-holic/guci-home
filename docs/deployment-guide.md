# guci.new.cd 上线操作文档

> 本文记录把一个本地静态个人主页上线到自定义域名的完整过程。
> 技术组合：纯静态 HTML / CSS / JavaScript + GitHub Pages + Yunamo DNS。
>
> 操作日期：2026-12-21  
> 操作环境：Windows、Git 2.49、GitHub CLI 2.92、Python 3.12  
> 线上地址：[https://guci.new.cd](https://guci.new.cd)  
> 仓库地址：[https://github.com/G-holic/guci-home](https://github.com/G-holic/guci-home)
>
> **证书说明**：GitHub Pages 会在 DNS 生效后自动签发 HTTPS 证书，可能需要等待。证书签发前 `https://` 会报证书错误，可先用 `http://guci.new.cd` 访问；证书出现后按第 7 节开启 Enforce HTTPS。

## 0. 最终架构

```text
浏览器
  │  访问 https://guci.new.cd
  ▼
Yunamo DNS
  │  CNAME  @  →  G-holic.github.io
  ▼
GitHub Pages
  │  部署 G-holic/guci-home 的 main 分支根目录
  ▼
index.html  +  assets/styles.css  +  assets/main.js  +  assets/avatar.jpg
```

这里有两个容易混淆的 `CNAME`：

| 名称 | 在哪里 | 作用 |
| --- | --- | --- |
| `CNAME` 文件 | 代码仓库根目录 | 告诉 GitHub Pages：这个仓库对外使用 `guci.new.cd` 这个域名 |
| DNS 的 CNAME 记录 | 域名服务商（Yunamo） | 告诉公网：访问这个域名时应该去哪里找网站 |

GitHub 会把 `guci.new.cd` 视为 `new.cd` 的自定义子域名，因此官方推荐使用 `CNAME` 记录。Yunamo 的 DNS 记录页面顶部有一个 **「拉平 @ CNAME」** 开关，默认开启；开启时它会直接返回 A / AAAA，关闭时才会由父区发布显式 CNAME。本项目最终关闭了这个开关。

## 1. 上线前检查域名现状

第一步不是改 DNS，而是先确认域名现在是什么状态：

```powershell
Resolve-DnsName -Name guci.new.cd -Type A -ErrorAction SilentlyContinue
Resolve-DnsName -Name new.cd -Type NS -ErrorAction SilentlyContinue
```

本次检查时看到：

- `guci.new.cd` 只有 `SOA` 记录，没有 A、AAAA、CNAME 记录。
- `new.cd` 的 NS 是 `cat.ns.yunamo.com` 和 `dog.ns.yunamo.com`。

这说明域名已经存在、DNS 区域已经创建，但还没有任何记录把它指向网站。只看 `SOA` 时，浏览器访问它会失败，这是正常的起点。

再看一眼自定义域名最终应该指向哪里：

```powershell
Resolve-DnsName -Name G-holic.github.io -Type A -ErrorAction SilentlyContinue
```

GitHub Pages 常用的 A 记录是：

```text
185.199.108.153
185.199.109.153
185.199.110.153
185.199.111.153
```

## 2. 准备网站文件

站点就在当前项目的根目录：

```text
guci-home/
├── index.html                  # 首页
├── 404.html                    # GitHub Pages 自定义 404 页面
├── favicon.svg                 # 站点图标
├── site.webmanifest            # PWA 清单
├── robots.txt
├── sitemap.xml
├── CNAME                       # 内容只有一行：guci.new.cd
├── .nojekyll                   # 关闭 Jekyll，按原样发布静态文件
├── assets/
│   ├── styles.css
│   ├── main.js
│   ├── avatar.jpg
│   ├── og.png                  # 社交分享图
│   ├── apple-touch-icon.png
│   ├── icon-192.png
│   └── icon-512.png
└── docs/
    └── deployment-guide.md      # 本文
```

几个关键设计点：

- **全部本地资源**：没有引用 Google Fonts、第三方 CDN 或外部 JavaScript，国内访问时减少额外依赖。
- **深浅双主题**：`data-theme="dark|light"` 控制主题，选择会写入 `localStorage`。
- **响应式**：桌面端两栏 Hero，窄屏自动变为单栏。
- **相对路径**：首页使用 `assets/...` 这类相对路径，方便在不同部署路径下预览。
- **404 绝对路径**：`404.html` 可能被任意深的路径触发，所以它引用 `/assets/...`、`/favicon.svg`。
- **`CNAME` 文件必须大写**、只能写一个域名、不能带协议和路径。
- **`.nojekyll`**：GitHub Pages 默认会走 Jekyll 处理；纯静态站点直接关掉，避免额外的构建层。

本地预览：

```powershell
cd projects\guci-home
python -m http.server 8000
# 浏览器打开 http://localhost:8000
```

直接双击 `index.html` 也能看，但 404 页面使用根路径，最好用本地 HTTP 服务器验证。

## 3. 登录 GitHub

先看当前登录状态：

```powershell
gh auth status
```

本次一开始显示 `G-holic` 的 token 已失效。重新登录：

```powershell
gh auth login --hostname github.com --git-protocol https --web --clipboard --skip-ssh-key
```

流程是：

1. 命令生成一个一次性 code，并尝试复制到剪贴板。
2. 浏览器打开 <https://github.com/login/device>。
3. 粘贴 code，登录 `G-holic`，点击授权。
4. 回到终端确认登录成功。

登录后再次检查：

```powershell
gh auth status
```

应该看到 `Logged in to github.com account G-holic`，并显示 token 的权限范围。

安全提示：

- 一次性 code 不要发给别人，过期就重新生成。
- 不要把 token 写进仓库、脚本或文档。
- 本机如果使用 Git Credential Manager / keyring，token 通常保存在系统凭据里。

## 4. 创建仓库并推送

进入站点根目录，初始化仓库：

```powershell
cd projects\guci-home
git init -b main
git add -A
git commit -m "Add Guci personal homepage"
```

创建 GitHub 上的公开仓库：

```powershell
gh repo create G-holic/guci-home --public --description "Guci's personal homepage — guci.new.cd"
git remote add origin https://github.com/G-holic/guci-home.git
git push -u origin main
```

为什么必须是 public？GitHub Free 套餐下，GitHub Pages 只对公开仓库开放；私有仓库发布 Pages 需要 GitHub Pro 及以上。

如何验证推上去了：

```powershell
gh repo view G-holic/guci-home --json name,url,visibility
```

也可以直接看 GitHub 页面上的 `main` 分支和最新 commit。

### 4.1 本次遇到的 Git 代理问题

本次机器上 `git config --global` 里配置了：

```text
http.proxy  = http://127.0.0.1:7890
https.proxy = http://127.0.0.1:7890
```

但当时 7890 端口没有进程监听，`git push` 报：

```text
Failed to connect to 127.0.0.1 port 7890
```

排查思路：

```powershell
# 查看 Git 当前代理配置
git config --global --get http.proxy
git config --global --get https.proxy

# 查看本机正在监听的本地端口
Get-NetTCPConnection -State Listen |
  Where-Object { $_.LocalAddress -in @('127.0.0.1','::1') } |
  Select-Object LocalAddress, LocalPort, OwningProcess
```

当时发现 VPN 客户端 `iKuuuVPNCore` 在 `127.0.0.1:12001` 提供了可用的 HTTP 代理，随后用**只对本次命令生效**的方式覆盖配置：

```powershell
git -c http.proxy=http://127.0.0.1:12001 `
    -c https.proxy=http://127.0.0.1:12001 `
    -c http.sslBackend=openssl `
    -c credential.helper= `
    -c "credential.helper=!gh auth git-credential" `
    push -u origin main
```

这里几个参数的作用：

- `-c http.proxy=...` / `-c https.proxy=...`：覆盖全局代理，不修改 `~/.gitconfig`。
- `http.sslBackend=openssl`：改用 Git 自带的 OpenSSL 后端，避免个别 Windows 环境下 schannel 的证书/凭据问题。
- `credential.helper=`：先清空已有 helper。
- `credential.helper=!gh auth git-credential`：让 git 通过 gh 的登录态取凭据。

代理端口因机器和 VPN 客户端而异，换环境后要重新确认；不要把这个端口当成通用配置。如果直连可用，最简单的方案仍是修正或清空全局代理配置。

## 5. 开启 GitHub Pages

可以通过网页设置，也可以走 API。本次使用 API：

```powershell
$body = '{"source":{"branch":"main","path":"/"}}'
$body | gh api repos/G-holic/guci-home/pages --method POST --input -
```

含义是：发布来源为 `main` 分支的根目录 `/`。

查看状态：

```powershell
gh api repos/G-holic/guci-home/pages --jq '{status, cname, html_url, https_enforced}'
gh api repos/G-holic/guci-home/pages/builds/latest --jq '{status, error}'
```

等待 `status` 从 `building` 变成 `built`，通常需要几十秒到几分钟。

仓库里的 `CNAME` 文件内容如下：

```text
guci.new.cd
```

所以 Pages 会自动把自定义域名识别为 `guci.new.cd`。如果仓库里没有这个文件，也可以在页面设置里手动填写：

```text
GitHub → 仓库 → Settings → Pages → Custom domain → guci.new.cd → Save
```

如果同时配置了自定义域名和 `CNAME` 文件，GitHub 在每次构建时都会按 `CNAME` 文件里的域名来对外提供服务。

## 6. 在 Yunamo 配置 DNS

打开 <https://yunamo.com>，登录后进入：

```text
Domains → guci.new.cd → DNS
```

点击添加记录，填写：

| 字段 | 值 |
| --- | --- |
| 类型 / Type | `CNAME` |
| 名称 / Host | `@` |
| 值 / Target | `G-holic.github.io` |
| TTL | 默认（本次面板返回的是 300） |

注意事项：

- `@` 代表 `guci.new.cd` 本身。
- 值必须只有主机名，不能写成 `https://G-holic.github.io` 或 `G-holic.github.io/guci-home`。
- 如果面板里已经有同名的旧 A / CNAME 记录，先删除旧记录，避免冲突。
- 在 **DNS 记录**页面顶部找到 **「拉平 @ CNAME」** 开关，把它**关闭**。该开关默认开启；开启时 Yunamo 返回 A / AAAA，GitHub 可能因此认为自定义子域名没有配置正确的 CNAME，HTTPS 证书也可能迟迟不签发。关闭后等待 1–2 分钟，再查询 CNAME，应该能看到 `guci.new.cd CNAME g-holic.github.io`。
- 如果下拉列表里没有 `CNAME`，可以改用：
  - `ALIAS`，名称 `@`，值 `G-holic.github.io`；
  - 或者 4 条 A 记录：`185.199.108.153`、`185.199.109.153`、`185.199.110.153`、`185.199.111.153`。
- 使用根域 A 记录时可额外添加 AAAA 记录；CNAME / ALIAS 会自动返回目标解析出的 IPv4 / IPv6。
- 不要开启 wildcard（泛解析），否则会增加域名被接管的范围。

### 6.1 验证 DNS

直接查 Yunamo 的权威服务器：

```powershell
Resolve-DnsName -Name guci.new.cd -Type A -Server cat.ns.yunamo.com -DnsOnly
Resolve-DnsName -Name guci.new.cd -Type AAAA -Server cat.ns.yunamo.com -DnsOnly
```

再用本机递归解析器查：

```powershell
Resolve-DnsName -Name guci.new.cd -Type A -DnsOnly
nslookup guci.new.cd
```

本次配置 CNAME 后，权威服务器返回了：

```text
guci.new.cd  A     185.199.108.153
guci.new.cd  A     185.199.109.153
guci.new.cd  A     185.199.110.153
guci.new.cd  A     185.199.111.153
guci.new.cd  AAAA  2606:50c0:8000::153
guci.new.cd  AAAA  2606:50c0:8001::153
guci.new.cd  AAAA  2606:50c0:8002::153
guci.new.cd  AAAA  2606:50c0:8003::153
```

本次关闭「拉平 @ CNAME」后，权威 DNS 返回的是显式 CNAME：

```text
guci.new.cd  CNAME  g-holic.github.io
```

递归解析器再继续查询 `g-holic.github.io`，得到 GitHub Pages 的 A / AAAA 地址。如果拉平开关仍然开启，`-Type CNAME` 查询可能只返回 SOA，`-Type A` 则直接返回 GitHub Pages 的 IP；这两种表现说明的是同一个解析结果，但显式 CNAME 更符合 GitHub Pages 对自定义子域名的要求。

Yunamo 会做域名健康检查。上线后应尽量保持站点可访问；长期打不开可能会导致面板里的健康状态异常。

## 7. HTTPS 证书

DNS 生效后，GitHub Pages 会自动为自定义域名申请 Let's Encrypt 证书。这个过程可能需要几分钟到几小时，GitHub 文档给出的上限是 24 小时。

查看当前状态：

```powershell
gh api repos/G-holic/guci-home/pages --jq '{https_enforced, https_certificate, cname}'
```

在证书还没签发时，可能看到：

```json
{"https_enforced":false,"https_certificate":null,"cname":"guci.new.cd"}
```

这时手动开启强制 HTTPS 会返回：

```text
The certificate does not exist yet
```

所以不要反复调用开启接口，耐心等证书任务完成即可。

证书签发后，开启强制 HTTPS：

```powershell
gh api -X PUT repos/G-holic/guci-home/pages -F https_enforced=true
```

也可以走网页：

```text
Settings → Pages → Enforce HTTPS
```

### 7.1 HTTPS 一直不生效怎么办

按下面顺序排查：

1. 确认 DNS 已经返回 GitHub Pages 的 IP，且从公共解析器能查到。
2. 确认自定义子域名使用的是 `CNAME`，并关闭 Yunamo 的「拉平 @ CNAME」开关；GitHub 对子域名的官方要求是 CNAME。
3. 确认 CAA 记录没有阻止 Let's Encrypt。如果配置了 CAA，至少要允许 `letsencrypt.org`。
4. 确认没有其它仓库占用了同一个自定义域名。
5. 确认 `CNAME` 文件还在、文件名大写、内容正确。
6. 等待超过 24 小时仍无证书时，在 Pages 设置里移除再重新添加自定义域名，触发新的证书任务。
7. 查看 <https://www.githubstatus.com> 是否有 Pages / 证书相关故障。
8. 仍无解时联系 GitHub Support，提供域名、仓库、DNS 解析结果和 `https_certificate` 状态。

本次域名属于 `new.cd` 共享后缀。`new.cd` 目前不在 Public Suffix List 中，从 Let's Encrypt 的角度，证书配额是按 `new.cd` 这个注册域统计的，而不是每个 `xxx.new.cd` 单独统计。如果同一后缀下申请证书的人很多，可能遇到每周配额限制，表现为“DNS 正常但证书一直签发失败”。这不是本地配置问题，重复重试可能不会加快，反而会消耗配额。遇到这种情况可以：

- 耐心等待配额恢复；
- 联系 GitHub Support；
- 或者改用 Yunamo CDN（见 7.2）或 Cloudflare Pages 等托管方式。

### 7.2 备选方案：Yunamo CDN（小黄云 / NodePend）

Yunamo 的域名页有 **「CDN 管理」** 标签。启用 CDN 后，平台会自动为主机名申请证书，但有一些前置条件：

- 对 Yunamo 注册的“平台域名”，CDN 目前只支持 A / AAAA 记录；如果 `@` 是 CNAME，CDN 管理里可能看不到可启用的主机名。
- 使用时要先删除 `@` 的 CNAME，再添加 GitHub Pages 的 4 条 A 记录（`185.199.108.153`、`185.199.109.153`、`185.199.110.153`、`185.199.111.153`），然后到 CDN 管理里为 `@` 开启 CDN。
- 如果 CDN 检查源站时发现 HTTPS 证书无效，会提示“允许 HTTP 回源”或“源站证书无效”。静态站可以确认使用 HTTP 回源：访客仍然通过 HTTPS 访问 CDN，CDN 到 GitHub Pages 之间走 HTTP。
- 开启后等待 CDN 状态变为 **active / 已启用**，证书由 CDN 管理；如果 CDN 或回源失败，可以把 A 记录删掉，恢复 `CNAME @ → G-holic.github.io`。

这条路径与 GitHub Pages 自带的 Let's Encrypt 证书相互独立，适合作为 GitHub 证书长期不签发时的替代方案。本次最终选择了继续等待 GitHub Pages 证书，因此主配置仍然是 CNAME。

## 8. 上线验收

### 8.1 命令行验收

HTTP（HTTPS 证书签发前的过渡方式）：

```powershell
Invoke-WebRequest -Uri http://guci.new.cd/ -UseBasicParsing
```

HTTPS（证书签发后）：

```powershell
Invoke-WebRequest -Uri https://guci.new.cd/ -UseBasicParsing
```

检查 404 页面和静态资源：

```powershell
Invoke-WebRequest -Uri https://guci.new.cd/no-such-page -UseBasicParsing
Invoke-WebRequest -Uri https://guci.new.cd/assets/og.png -UseBasicParsing
```

本次本地与线上都验证过：

- 首页返回 200；
- 不存在的路径返回 404，并渲染自定义 404 页面；
- 样式、脚本、头像、分享图等资源返回 200；
- 浏览器控制台没有 JavaScript 错误；
- 桌面端和 390px 宽度的移动端布局正常；
- 深色 / 浅色主题切换正常；
- 原始 HTML 使用 UTF-8，中文标题与内容显示正常。

### 8.2 浏览器验收

建议用无痕窗口打开 <https://guci.new.cd>，确认：

- 地址栏显示锁形图标，没有证书警告；
- 首页头像、项目卡片、技能标签显示正常；
- 点击 GitHub 链接能打开 `https://github.com/G-holic`；
- 点击“查看项目”能平滑滚动到项目区；
- 右上角主题切换按钮有效；
- 窄屏下没有横向滚动条；
- 随便访问一个不存在的路径，显示 404 页面而不是默认的 GitHub Pages 404。

### 8.3 检查清单

- [ ] `guci.new.cd` 的 DNS 已经解析到 GitHub Pages 的 IP；
- [ ] 仓库 `G-holic/guci-home` 的 Pages 状态是 `built`；
- [ ] `CNAME` 文件仍在仓库根目录；
- [ ] 首页、404、样式、脚本、头像都能打开；
- [ ] 证书签发完成，`https_enforced` 为 `true`；
- [ ] 手机端与深色模式显示正常；
- [ ] 社交分享时能读取 `assets/og.png`。

## 9. 后续更新站点

日常改内容的流程：

```powershell
# 修改 index.html、assets/styles.css 等文件
git status
git add -A
git commit -m "Update content"
git push
```

推送后 GitHub Pages 会自动重新构建。查看构建状态：

```powershell
gh api repos/G-holic/guci-home/pages/builds/latest --jq '{status, error}'
```

等待状态变成 `built`，然后刷新浏览器。HTML 有缓存，必要时按 `Ctrl+F5` 强制刷新。

如果更换域名，需要同步修改这些位置：

```text
CNAME
index.html 里的 canonical、og:url、og:image、twitter:image
robots.txt 里的 Sitemap
sitemap.xml 里的 loc
404.html 里的首页链接（如使用绝对路径）
GitHub Pages 设置里的 Custom domain
域名服务商里的 DNS 记录
```

如果只是改文案、头像或项目，通常只需要改 `index.html` 和 `assets/`，然后 commit + push。

## 10. 常见问题

### Q1：访问 `G-holic.github.io/guci-home/` 被重定向到 `http://guci.new.cd/`，但域名还没配好

这是正常的。只要仓库里有 `CNAME` 文件并设置了自定义域名，GitHub Pages 就会把默认的 `github.io` 地址重定向到自定义域名。先把 DNS 配好即可。

### Q2：浏览器打开域名显示 502

DNS 生效和 GitHub Pages 证书签发期间，偶尔会短暂出现 502 或证书错误。先重试几次；如果持续存在，检查 Pages 构建状态和 DNS 解析结果。

### Q3：`https://guci.new.cd` 提示证书错误，但 `http://` 可以访问

证书还没签发完成。等几分钟到几小时；不要重复重试开启 HTTPS。GitHub 需要先拿到 Let's Encrypt 证书，才能勾选 Enforce HTTPS。

### Q4：`git push` 报连接 127.0.0.1:7890 失败

全局代理配置指向了一个没有运行的代理。有两种处理方式：

```powershell
# 方式一：临时覆盖代理
git -c http.proxy=http://127.0.0.1:12001 -c https.proxy=http://127.0.0.1:12001 push

# 方式二：如果不需要代理，清掉全局代理配置
git config --global --unset http.proxy
git config --global --unset https.proxy
```

具体使用哪个代理端口，以本机实际监听的端口为准。

### Q5：`gh auth status` 显示 token 失效

重新运行：

```powershell
gh auth login --hostname github.com --git-protocol https --web
```

### Q6：提交里暴露了私人邮箱怎么办

Git 提交会记录 `user.name` 和 `user.email`。如果不希望公开真实邮箱，可以在提交前改成 GitHub 提供的 noreply 邮箱：

```powershell
git config --global user.email "你的GitHub用户名@users.noreply.github.com"
```

已经提交的历史需要改写历史才能彻底移除公开邮箱；如果不是特别在意，也可以保持现状。本次提交使用的是本机原有 Git 配置。

### Q7：为什么不用 CNAME 记录直接指向 `G-holic.github.io/guci-home`？

DNS 记录的值只能是主机名，不能带协议、端口或路径。正确写法是：

```text
G-holic.github.io
```

仓库路径由 GitHub Pages 自己处理，不需要写进 DNS。

### Q8：Yunamo 的 `CNAME` 和 `ALIAS` 有什么区别？

- `CNAME`：返回一个别名，把解析工作交给目标域名。GitHub Pages 对自定义子域名推荐 CNAME。
- `ALIAS`：服务商在解析时先查目标域名的 A / AAAA，再把 IP 返回给客户端。它常用于“根域也想指向一个主机名”的场景。
- 本项目的 `guci.new.cd` 在 Yunamo 里是一个独立 DNS 区域，`@` 是区域根；从 GitHub 的角度它又是 `new.cd` 的子域名。因此实际配置时会出现“Yunamo 建议用 ALIAS、GitHub 建议用 CNAME”的张力。
- 最终以 GitHub Pages 的要求为准：面板里使用 `CNAME`，并关闭「拉平 @ CNAME」开关。关闭后权威 DNS 返回显式 CNAME，再由递归解析器解析到 GitHub Pages 的 A / AAAA。

### Q9：DNSSEC 要不要开？

本次上线没有开启 DNSSEC。Yunamo 文档支持 DNSSEC；如需更高安全性，可以在站点稳定后开启，并观察解析是否正常。开启后不要随意更换 NS。

### Q10：域名验证（TXT 记录）是什么？

GitHub 的个人账号设置里可以增加一个 TXT 记录来验证域名所有权，防止别人把你的域名绑定到他的仓库。验证不是上线必需的，但推荐在长期使用时配置。验证记录形如：

```text
_github-pages-challenge-G-holic.guci.new.cd  TXT  "GitHub 提供的 token"
```

token 在 GitHub 个人设置的 Pages 页面里获取，不要把它写到公开仓库。

## 11. 本次操作时间线

```text
0. 检查域名：guci.new.cd 只有 SOA，无 A / CNAME / AAAA
1. 设计并搭建静态个人主页，本地预览、验证桌面与移动端
2. gh auth status 发现 G-holic token 失效 → gh auth login 重新授权
3. git init → commit → gh repo create → 通过 VPN 代理 git push
4. gh api POST /pages，source = main /，构建成功
5. Yunamo 配置 CNAME：@ → G-holic.github.io，并关闭「拉平 @ CNAME」
6. 权威 DNS 返回显式 CNAME，并解析到 GitHub Pages 的 A / AAAA，HTTP 访问成功
7. HTTPS 证书没有立即签发 → 按 GitHub 建议移除并重新添加自定义域名，触发新的证书请求
8. 等待 GitHub Pages 自动签发 HTTPS 证书，完成后开启 Enforce HTTPS
```

本次仓库创建后产生的提交：

```text
1654b49  Add Guci personal homepage
653ed1b  Document Yunamo ALIAS setup and HTTPS provisioning
b87afb5  Add deployment guide and link it from README
13caff1  Document CNAME for GitHub Pages subdomain
af638a2  Delete CNAME（通过 GitHub Pages API 移除自定义域名绑定）
326e214  Create CNAME（重新绑定 guci.new.cd）
68161fc  Document Yunamo CNAME flattening toggle
```

实际验证命令与结果：

```powershell
# 权威 DNS 解析
Resolve-DnsName guci.new.cd -Type A -Server cat.ns.yunamo.com -DnsOnly
# → 185.199.108.153 / 109 / 110 / 111

# GitHub Pages 构建状态
gh api repos/G-holic/guci-home/pages --jq '.status'
# → built

# 证书签发前
gh api repos/G-holic/guci-home/pages --jq '{https_certificate, https_enforced}'
# → {"https_certificate":null,"https_enforced":false}

# 尝试提前开启强制 HTTPS
gh api -X PUT repos/G-holic/guci-home/pages -F https_enforced=true
# → The certificate does not exist yet
```

## 12. 延伸阅读

- [GitHub Pages 自定义域名官方文档](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site)
- [GitHub Pages 自定义域名排错](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/troubleshooting-custom-domains-and-github-pages)
- [GitHub Pages 域名验证](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-github-pages)
- [GitHub Pages 使用 HTTPS](https://docs.github.com/en/pages/getting-started-with-github-pages/securing-your-github-pages-site-with-https)
- [Yunamo 官网](https://yunamo.com/)
- [Yunamo FAQ](https://yunamo.com/pages/faq)
- [Let's Encrypt 速率限制](https://letsencrypt.org/docs/rate-limits/)
- [Public Suffix List](https://publicsuffix.org/)
- [GitHub 服务状态](https://www.githubstatus.com/)

## 13. 一页速查

```text
域名：        guci.new.cd
DNS 托管：    Yunamo（new.cd 的 NS 为 cat/dog.ns.yunamo.com）
DNS 记录：    CNAME  @  →  G-holic.github.io（已关闭「拉平 @ CNAME」）
GitHub 仓库： G-holic/guci-home（public）
Pages 来源：  main 分支，根目录 /
CNAME 文件：  guci.new.cd
首页：        https://guci.new.cd/
404：         https://guci.new.cd/任意不存在的路径
构建状态：    gh api repos/G-holic/guci-home/pages/builds/latest --jq '.status'
证书状态：    gh api repos/G-holic/guci-home/pages --jq '.https_certificate'
强制 HTTPS：  gh api -X PUT repos/G-holic/guci-home/pages -F https_enforced=true
```
