import uuid
from fastapi import FastAPI, Request, Response
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from pypinyin import lazy_pinyin, Style
from snownlp import SnowNLP
from datetime import datetime, timezone

from storage import init_db, save_record, get_history

import os
from dotenv import load_dotenv
load_dotenv()                        # ← 读同目录下的 .env
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS").split(",")

init_db()  # ← 启动时初始化数据库（如果不存在就创建）

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
    allow_credentials=True,          # ← 新增：允许跨源请求带上 cookie
)

def get_session_id(request: Request, response: Response) -> str:
    sid = request.cookies.get("session_id")      # 先看有没有纸条
    if not sid:                                  # 第一次来，没有——发一张
        sid = uuid.uuid4().hex                    # 一串随机、不重复的 id
        response.set_cookie(
            "session_id", sid,
            httponly=True, samesite="lax",
            secure=True,                          # ← 新增：只在 HTTPS 上运送
            max_age=60 * 60 * 24 * 30,            # 记 30 天
        )
    return sid

profile = {
    "heroTitle": "关于我",
    "heroSubtitle": "项目，创意，灵感，心得，我的作品",
    "featuredWork": {
        "kicker": "作品",
        "title": "文字实验室",
        "copy": "拼音和情绪，挖掘中文里的细节",
        "linkLabel": "打开作品",
    },
    "identity": {
        "motto": "已识乾坤大，尤怜草木青",
        "learning": "零到全栈",
    },
}

# 开发进度页的数据。结构和 data/site.js 里的 progress 完全一致：
# 前端先用 site.js 打底，fetch 成功后再用这份数据覆盖。
progress = {
    "heroTitle": "开发进度",
    "heroSubtitle": "记录这个网站的开发进度",
    "entries": [
                {
            "date": "2026-12-23",
            "title": "完成前后端同源和 Nginx 反向代理",
            "changes": [
                "把后端委托给 systemd ，取代 nohup 运行",
                "在服务器上用 Nginx 做反向代理，让 8000 端口不再对外",
                "前端切生产，把地址整个删掉，改为相对路径，前后端同源",
            ],
        },
        {
            "date": "2026-12-06",
            "title": "建立会话机制",
            "changes": [
                "数据库新增 session_id 字段，存储每条记录属于哪个会话，并建立索引",
                "使用 python 的 uuid 生成随机会话 id，存到 cookie",
                "前端 fetch 时带上 cookie，后端用 cookie 识别会话，隔离不同用户的记录",
            ],
        },
        {
            "date": "2026-12-05",
            "title": "建立数据库",
            "changes": [
                "使用 python 创建 SQLite 数据库，并初步管理分析记录",
                "页面新增查询分析记录，支持按时间倒序最近 N=5 条",
            ],
        },
        {
            "date": "2026-11-28",
            "title": "正式实现分析功能",
            "changes": [
                "使用 SnowNLP 计算情绪分数，并用 pypinyin 生成拼音",
                "后端新增 /api/analyze 接口，接收文本并返回分析结果",
            ],
        },
        {
            "date": "2026-11-17",
            "title": "开发进度数据后端化",
            "changes": [
                "新增后端接口 GET /api/progress",
                "进度页改为先读静态兜底、再从前端 fetch 后端数据",
            ],
        },
        {
            "date": "2026-11-05",
            "title": "迁移到 Next.js",
            "changes": [
                "改用 Next.js App Router，路由由 app/ 文件夹决定",
                "导航改用 next/link，去掉手写 useRoute",
                "配置静态导出，构建产物输出到 out/",
            ],
        },
        {
            "date": "2026-11-01",
            "title": "新增开发进度页面",
            "changes": [
                "新增 /progress 路由，导航加入「开发进度」入口",
                "用纵向时间线展示开发记录，按日期从新到旧排列",
            ],
        },
        {
            "date": "2026-11-01",
            "title": "全站开发提示与备案页脚",
            "changes": [
                "顶部新增浅红底开发提示条",
                "底部新增公安备案与 ICP 备案链接",
                "两处共用文案统一收进 site.js",
            ],
        },
        {
            "date": "2026-11-01",
            "title": "数据驱动界面",
            "changes": [
                "页面文案集中到 site.js",
                "新增 useRoute，用地址栏决定显示哪一页",
            ],
        },
        {
            "date": "2026-10-31",
            "title": "迁移到 React",
            "changes": ["页面拆分为 React 组件", "Nav 与 PageHeading 两页共用"],
        },
        {
            "date": "2026-10-31",
            "title": "接入 Vite 与 anime.js",
            "changes": ["接入 Vite 构建与开发服务器", "统一用 anime.js 做卡片入场动画"],
        },
        {
            "date": "2026-10-25",
            "title": "完善备案信息",
            "changes": ["新增皖ICP备案链接", "备案图标固定为 20×20"],
        },
        {
            "date": "2026-10-24",
            "title": "开发提示与备案页脚",
            "changes": ["顶部提示条与底部备案区初版"],
        },
        {
            "date": "2026-10-21",
            "title": "本地化 anime.js",
            "changes": ["改用本地 ESM 版本，不再依赖 CDN"],
        },
        {
            "date": "2026-10-20",
            "title": "模块化改造",
            "changes": ["CSS 拆分为多个文件", "JS 拆分为模块，去掉脚本加载顺序依赖"],
        },
        {
            "date": "2026-10-15",
            "title": "项目起步",
            "changes": ["初始文件：静态 HTML + 8 个 CSS 文件"],
        },
    ],
}

class AnalyzeRequest(BaseModel):
    text: str


@app.get("/api/profile")
def get_profile():
    return profile

@app.get("/api/progress")
def get_progress():
    return progress

def score_label(score):
    if score >= 0.6:
        return "偏积极"
    elif score <= 0.4:
        return "偏消极"
    else:
        return "中性"

@app.post("/api/analyze")
def analyze(req: AnalyzeRequest, request: Request, response: Response):
    sid = get_session_id(request, response)
    text = req.text
    score = round(SnowNLP(text).sentiments, 2)
    result = {
        "text": text,
        "score": score,
        "label": score_label(score),
        "pinyin": " ".join(lazy_pinyin(text, style=Style.TONE)),
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    save_record(sid, result)          # 存的时候盖上这个会话的记号
    return result                     # ← 返回体一个字没变，session_id 只走 cookie

@app.get("/api/history")
def history(request: Request, response: Response, limit: int = 10):   # 默认只取最近 10 条
    sid = get_session_id(request, response)
    return get_history(sid, limit)    # 只回这个会话自己的
