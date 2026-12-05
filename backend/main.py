from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from pypinyin import lazy_pinyin, Style
from snownlp import SnowNLP
import json
from datetime import datetime, timezone

HISTORY_FILE = "history.json"

def load_history():
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []

def save_record(record):
    records = load_history()
    records.append(record)
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

profile = {
    "heroTitle": "关于我(B)",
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
def analyze(req: AnalyzeRequest):
    text = req.text
    score = round(SnowNLP(text).sentiments, 2)
    result = {
        "text": text,
        "score": score,
        "label": score_label(score),
        "pinyin": " ".join(lazy_pinyin(text, style=Style.TONE)),
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),  # ← 新增
    }
    save_record(result)                                                          # ← 存档到文件
    return result

@app.get("/api/history")
def history():
    records = load_history()   # 读出文件里的全部记录
    records.reverse()  # 倒序排列，最新的在最前面
    return records[:5]  # 只返回最近 5 条
