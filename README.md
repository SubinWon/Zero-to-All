# Zero to Tech

个人站点：项目、创意、灵感、心得与作品。

## 技术栈

- **Next.js 16**（App Router，静态导出）
- **React 19**
- **FastAPI**（Python）：后端接口在 `backend/main.py`
- **anime.js 4**：卡片入场动画、结果区数字滚动
- **原生 CSS**：9 个全局样式文件，无 CSS 框架

## 开发

```bash
npm install
npm run dev
```

打开 <http://localhost:3000>。

## 后端

后端使用 FastAPI，代码在 `backend/main.py`，默认运行在 <http://localhost:8000>。

本地已带 `backend/.venv`，直接启动（在 `backend/` 目录下）：

```bash
.venv/Scripts/python -m uvicorn main:app --reload --port 8000
```

macOS / Linux 用 `.venv/bin/python`。在新机器上首次使用需先安装依赖（`pip install fastapi uvicorn`）；不要照抄 `requirements.txt`，该文件里混有不可移植的 `-e git+ssh://...` 行。

接口：

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| `GET` | `/api/profile` | 首页数据 |
| `GET` | `/api/progress` | 开发进度数据 |
| `POST` | `/api/analyze` | 文字实验室分析 |

前端通过 `.env.local` 里的地址访问后端（该文件不入库，需本地创建）：

```bash
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

改完 `.env.local` 要重启 `npm run dev`；静态导出时这个值会被编译进 JS，所以 `npm run build` 前也要确保它在。

后端 CORS 目前只允许 `http://localhost:3000`。用 `127.0.0.1:3000` 或 `npm run preview` 的 4173 端口打开时，浏览器会拦下请求，页面自动退回 `site.js` 的打底数据。

## 构建与部署

```bash
npm run build
```

`next.config.mjs` 里启用了 `output: "export"`，构建产物是纯静态站点，位于 `out/`。把整个 `out/` 目录上传到静态服务器（如 Nginx）即可，不需要 Node 运行环境。

本地预览构建产物：

```bash
npm run preview   # http://localhost:4173
```

Nginx 参考配置：

```nginx
root /var/www/zero-to-all/out;
index index.html;

location /_next/static/ {
  add_header Cache-Control "public, max-age=31536000, immutable";
  try_files $uri =404;
}

location / {
  try_files $uri $uri/ $uri.html /404.html;
}
```

每次部署请整体替换 `out/`，避免残留旧的哈希资源。

## 目录结构

```text
app/                 页面与路由（文件夹即路由）
  layout.jsx         全站骨架：开发提示 + 备案页脚 + 全局样式
  page.jsx           /
  text-lab/page.jsx  /text-lab/
  progress/page.jsx  /progress/
components/          可复用组件
css/                 全局样式（responsive.css 必须最后导入）
data/site.js         页面文案、备案信息、开发进度的静态兜底
backend/main.py      FastAPI 后端：profile / progress / analyze 三个接口
img/                 静态图片
next.config.mjs      静态导出配置
```

## 页面

| 路径 | 说明 |
| --- | --- |
| `/` | 个人主页 |
| `/text-lab/` | 文字实验室 |
| `/progress/` | 开发进度时间线 |

开启 `trailingSlash` 后，子页面地址统一带结尾斜杠。

## 内容维护

网站上的文案、作品信息、备案链接和开发进度都集中在 `data/site.js`：

- `home`：首页内容
- `textLab`：文字实验室标题
- `siteNotice`：顶部开发提示
- `siteFooter`：备案图标文案与链接
- `progress`：开发进度记录（最新在上）

改内容只需要动这一个文件，组件代码不用碰。

注意：`home` 和 `progress` 在后端 `backend/main.py` 里也各有一份（fetch 成功时以后端为准）。改这两块内容时两边要同步，否则页面会显示后端覆盖后的版本。

## 前端完成
