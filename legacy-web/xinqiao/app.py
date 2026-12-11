"""Add a small campus extension to the unmodified DeepTutor API and Web app."""
import hashlib
import html
import json
import os
from pathlib import Path
import re
import secrets
import time
from urllib.parse import quote, urlsplit

from fastapi import HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse, StreamingResponse
from deeptutor.api.main import app
from . import store

PORT = int(os.environ.get("XINQIAO_API_PORT", "8261"))
WEB_PORT = int(os.environ.get("XINQIAO_WEB_PORT", "3783"))
TOKEN = os.environ["XINQIAO_LOCAL_TOKEN"]
ASSETS = Path(__file__).parent / "assets"
e = lambda s: html.escape(str(s), quote=True)


@app.middleware("http")
async def local_extension_guard(request, call_next):
    if request.url.path.startswith("/api/campus"):
        if (urlsplit("//" + request.headers.get("host", "")).hostname or "") not in {"localhost", "127.0.0.1", "::1", "testserver"}:
            return JSONResponse({"detail": "校园扩展只接受本机请求"}, status_code=403)
        if request.method == "POST" and "/demo/v1/" not in request.url.path:
            origin = request.headers.get("origin", "")
            allowed = {f"http://{host}:{port}" for host in ("localhost", "127.0.0.1") for port in (PORT, WEB_PORT)}
            if origin not in allowed:
                return JSONResponse({"detail": "请求来源不正确，请从本机需求中心操作"}, status_code=403)
    return await call_next(request)


def frame(title, body):
    return HTMLResponse(f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} · 鑫桥伙伴</title>
    <link rel="stylesheet" href="/api/campus/assets/campus.css"></head><body>
    <header><a class="brand" href="/api/campus"><span class="mark">桥</span>鑫桥伙伴 <small>Campus Team / 0.1</small></a>
    <nav><a href="/api/campus">需求中心</a><a href="/chat">与伙伴讨论 ↗</a><a href="/space">资料工作区 ↗</a><a href="/settings">模型设置 ↗</a></nav></header>
    <main>{body}</main><footer>校园适配：单蔡鑫 · 底座：DeepTutor 1.7.6 / Apache 2.0 · 模型与开源依赖保留各自权利<br>
    本机单人初版。资料保存在本机；选择云端模型后，输入及相关资料会发送给该模型服务。</footer></body></html>''')


def token_input():
    return f'<input type="hidden" name="token" value="{e(TOKEN)}">'


def demo_selected():
    path = Path(os.environ["DEEPTUTOR_HOME"]) / "data/user/settings/model_catalog.json"
    catalog = json.loads(path.read_text())
    return catalog["services"]["llm"].get("active_profile_id") == "xq-demo"


def check_token(form):
    if not secrets.compare_digest(str(form.get("token", "")), TOKEN):
        raise ValueError("页面会话已变化，请刷新后重试")


def err(exc):
    return frame("需要处理", f'<section class="card"><span class="eyebrow">尚未执行</span><h1>请先处理这一步</h1><p>{e(exc)}</p><a class="button" href="javascript:history.back()">返回修改</a></section>')


@app.get("/api/campus/assets/{name}")
def asset(name: str):
    if name != "campus.css":
        raise HTTPException(404)
    return FileResponse(ASSETS / name, media_type="text/css")


@app.get("/api/campus", response_class=HTMLResponse)
def home():
    cards = []
    for path in sorted(store.root().glob("*/project.json"), key=lambda p: p.stat().st_mtime, reverse=True):
        p = json.loads(path.read_text())
        status = "需求已确认" if store.is_confirmed(p) else "等待讨论与确认"
        cards.append(f'<a class="card project" href="/api/campus/projects/{p["id"]}/review"><span class="pill">{status}</span><h3>{e(p["brief"]["title"] or "未命名项目")}</h3><p>{e(p["brief"]["problem"][:100] or "从一个还不完整的想法开始。")}</p><div class="meta">需求 v{p["revision"]} · {len(p["files"])} 份文件 · {len(p["sources"])} 条来源 <span>继续 →</span></div></a>')
    mode = "本地流程演示 · 非真实模型" if demo_selected() else "已选择真实模型 · 请确认凭据有效"
    return frame("学生创新实践工作台", f'''
    <div class="heading"><div><span class="eyebrow">学生是队长，AI 是伙伴</span><h1>先把想法聊清楚，<br>再一起把事情做好。</h1><p class="lead">从模糊需求出发，获得有依据的思路、整理好的资料和可以继续修改的报告。</p></div><div class="status"><i></i>{mode}<br><small>真实模式可在 DeepTutor 模型设置中配置；不自动切换或偷偷付费。</small></div></div>
    <section class="flow"><article><b>01</b><h3>需求讨论</h3><p>每次只讨论关键问题，不急着生成报告。</p></article><article><b>02</b><h3>学生确认</h3><p>六项需求卡片，确认前禁止导出报告。</p></article><article><b>03</b><h3>收集与整理</h3><p>文件保留原件，信息保留来源与待核验状态。</p></article><article><b>04</b><h3>思路与交付</h3><p>导出 Word、Markdown 与过程记录，学生审阅。</p></article></section>
    <div class="columns"><section class="card"><span class="eyebrow">开始一个新项目</span><h2>你想解决什么问题？</h2>
    <form method="post" action="/api/campus/create">{token_input()}<label>一句话描述你的想法<input name="title" required maxlength="200" placeholder="例如：让社团活动的报名和通知更清楚"></label><button type="submit">创建需求草稿 →</button></form><p class="hint">也可以先进入讨论，再把确认的内容填写到需求卡片。</p></section>
    <section class="card"><span class="eyebrow">复用成熟的开源能力</span><h2>你的资料与伙伴都在这里</h2><div class="links"><a href="/chat">需求对话与文件问答 <span>↗</span></a><a href="/space">资料库 / 文件工作区 <span>↗</span></a><a href="/chat">信息收集（聊天中选择研究模式） <span>↗</span></a><a href="/co-writer">写作与笔记 <span>↗</span></a><a href="/agents">伙伴 / DSH 连接 <span>↗</span></a></div><p class="hint">这些界面和核心能力由 DeepTutor 提供；鑫桥加入校园需求确认和可追溯交付。</p></section></div>
    <div class="section-heading"><h2>我的项目</h2><span>{len(cards)} 个本地项目</span></div><section class="grid">{''.join(cards) or '<div class="empty">还没有项目。写下一个想法，或点击下面的示例开始。</div>'}</section>
    <form method="post" action="/api/campus/sample">{token_input()}<button class="secondary">建立一个校园活动示例（明确标记为示例）</button></form>''')


@app.post("/api/campus/create")
async def create(request: Request):
    f = await request.form()
    try:
        check_token(f)
        title = str(f.get("title", "")).strip()
        if not title:
            raise ValueError("请先填写一个想法")
        p = store.create({"title": title})
        return RedirectResponse(f'/api/campus/projects/{p["id"]}/review', 303)
    except ValueError as ex:
        return err(ex)


@app.post("/api/campus/sample")
async def sample(request: Request):
    f = await request.form()
    try:
        check_token(f)
        p = store.create({"title": "示例：校园旧书交换日", "audience": "希望交换闲置教材与课外书的本校学生（示例设定）",
            "problem": "活动信息分散，学生不知道交换时间、地点和规则；这是演示假设，尚未调研。",
            "deliverable": "一页活动构想、需求清单、资料分类与可编辑思路报告",
            "constraints": "三人团队、一周准备；不采集学号或个人联系方式；均为演示设定。",
            "success": "一名同学能根据说明理解时间、地点、参与步骤；实际效果由后续试用验证。"})
        store.add_source(p["id"], "示例资料说明", "", "此项目为流程演示，不包含真实校方批准、活动成果、访谈或调查数据。")
        return RedirectResponse(f'/api/campus/projects/{p["id"]}/review', 303)
    except ValueError as ex:
        return err(ex)


@app.get("/api/campus/projects/{pid}/review", response_class=HTMLResponse)
def review(pid: str):
    try:
        p = store.load(pid)
        fields = ''.join(f'<label>{label}<textarea name="{key}" rows="3" required maxlength="4000" placeholder="还不清楚可以先与伙伴讨论，再回来填写">{e(p["brief"][key])}</textarea></label>' for key, label in store.FIELDS.items())
        file_rows = ''.join(f'<li><span class="pill">{e(f["category"])}</span> {e(f["filename"])} <small>{f["size"]//1024} KB · {"已提取文字" if f["text"].strip() else "无可提取文字 / 需人工阅读"}{" · 文字已截断" if f.get("text_truncated") else ""}</small></li>' for f in p["files"])
        source_rows = ''.join(f'<li><strong>[{s["id"]}] {e(s["title"])}</strong> <span class="pill">{e(s["status"])}</span><p>{e(s["note"][:500])}</p>{f"<a href={e(quote(s['url'], safe=':/?=&%#'))} rel=noreferrer target=_blank>查看原始链接 ↗</a>" if s["url"] else ""}</li>' for s in p["sources"])
        report_rows = ''.join(f'<li><a class="button secondary" href="{e(r["download_url"])}">下载报告包 · 需求 v{r["revision"]}</a><small> {e(r["mode"])}{(" · 旧需求版本，仅供留档" if r["revision"] != p["revision"] else "")}</small></li>' for r in reversed(p["reports"]))
        status = "学生已确认，可以生成思路报告" if store.is_confirmed(p) else "先讨论、再确认。当前不能生成报告。"
        discussion = f"我正在讨论鑫桥项目 {pid}。请先用 campus_project view 读取已有需求，再每次最多问我 2 个关键问题。没有学生在需求中心的确认，不要生成报告。"
        return frame(p["brief"]["title"], f'''
        <div class="section-heading"><div><span class="eyebrow">需求先行 / 项目 {pid}</span><h1>{e(p['brief']['title'] or '我的项目')}</h1><p>{status} · 当前需求 v{p['revision']}</p></div><a class="button secondary" href="/chat">打开讨论伙伴 ↗</a></div>
        <details class="card"><summary>复制这段话到讨论伙伴，可关联当前项目</summary><pre>{e(discussion)}</pre><p class="hint">真实模型可调用需求工具。演示模型只展示固定讨论流程，不宣称理解或研究了资料。</p></details>
        <section class="card"><h2>六项需求卡片</h2><p class="hint">所有内容都可以修改。保存修改后，旧确认自动失效；已导出旧报告保留并标注版本。</p>
        <form method="post" action="/api/campus/projects/{pid}/save">{token_input()}<input type="hidden" name="revision" value="{p['revision']}"><div class="field-grid">{fields}</div><button>保存需求修改</button></form>
        <form method="post" action="/api/campus/projects/{pid}/confirm">{token_input()}<input type="hidden" name="revision" value="{p['revision']}"><p class="hint">请先保存修改并检查六项内容。以下确认只针对页面已保存的版本。</p><button class="secondary">我已阅读并确认保存的第 {p['revision']} 版需求</button></form></section>
        <div class="columns"><section class="card"><h2>资料副本与分类</h2><p class="hint">只处理你主动导入的副本，不移动或删除原文件。支持 TXT、MD、CSV、DOCX、PDF，单文件 10 MB。</p><form method="post" enctype="multipart/form-data" action="/api/campus/projects/{pid}/files">{token_input()}<label>选择文件<input type="file" name="file" required accept=".txt,.md,.csv,.docx,.pdf"></label><label>归档分类<select name="category"><option>需求附件</option><option>参考资料</option><option>数据记录</option><option>草稿</option></select></label><button class="secondary">导入并整理副本</button></form><ul>{file_rows or '<li class="hint">还没有资料文件</li>'}</ul></section>
        <section class="card"><h2>收集信息，保留依据</h2><p class="hint">用底座的研究/搜索功能发现资料，再登记来源。收录不代表核验通过。</p><a href="/chat">进入聊天，在模式菜单选择研究 ↗</a><form method="post" action="/api/campus/projects/{pid}/sources">{token_input()}<label>来源标题<input name="title" required maxlength="500"></label><label>原文网址（可选）<input name="url" type="url" maxlength="2000"></label><label>摘录或待核验事项<textarea name="note" maxlength="8000" rows="3" required></textarea></label><button class="secondary">登记来源</button></form><ul>{source_rows or '<li class="hint">暂无来源，不声称已完成研究</li>'}</ul></section></div>
        <section class="card"><span class="eyebrow">交付由你决定</span><h2>带走思路和过程，而不只是一段聊天</h2><p>报告包含 Word、Markdown、需求版本、过程记录和已导入资料副本。</p><form method="post" action="/api/campus/projects/{pid}/export">{token_input()}<button {'' if store.is_confirmed(p) else 'disabled'}>生成本地模板报告包（非模型生成）</button></form><p class="hint">真实模型模式：在聊天中让伙伴读取本项目并调用 campus_project report 导出。模板报告明确标注生成方式，不伪造调研。</p><ul>{report_rows}</ul></section>
        <details class="card"><summary>查看过程记录</summary><ul>{''.join(f'<li><small>{e(x["at"])}</small> {e(x["action"])}</li>' for x in p['events'])}</ul></details>''')
    except (ValueError, OSError) as ex:
        return err(ex)


@app.post("/api/campus/projects/{pid}/{action}")
async def mutation(pid: str, action: str, request: Request):
    try:
        # Reject oversized requests before reading multipart data.
        if int(request.headers.get("content-length", "0")) > 11 * 1024 * 1024:
            raise ValueError("上传超过大小限制")
        f = await request.form(max_part_size=11 * 1024 * 1024)
        check_token(f)
        if action == "save":
            store.update(pid, {k: f.get(k, "") for k in store.FIELDS}, int(f["revision"]))
        elif action == "confirm":
            store.confirm(pid, int(f["revision"]))
        elif action == "sources":
            store.add_source(pid, str(f.get("title", "")), str(f.get("url", "")), str(f.get("note", "")))
        elif action == "files":
            upload = f.get("file")
            if not upload or not hasattr(upload, "read"):
                raise ValueError("请选择文件")
            data = await upload.read(10 * 1024 * 1024 + 1)
            store.import_file(pid, upload.filename or "file", data, str(f.get("category", "需求附件")))
        elif action == "export":
            store.export_report(pid)
        else:
            raise ValueError("不支持的操作")
        return RedirectResponse(f"/api/campus/projects/{pid}/review", 303)
    except (ValueError, OSError, KeyError) as ex:
        return err(ex)


@app.get("/api/campus/projects/{pid}/reports/{rid}.zip")
def report_download(pid: str, rid: str):
    if not re.fullmatch(r"[a-f0-9]{16}", rid):
        raise HTTPException(404)
    p = store.load(pid)
    if not any(r["id"] == rid for r in p["reports"]):
        raise HTTPException(404)
    return FileResponse(store.project_dir(pid) / "reports" / (rid + ".zip"), media_type="application/zip", filename="xinqiao-project-report.zip")


@app.get("/api/campus/health")
def health():
    return {"name": "鑫桥伙伴", "version": "0.1.0", "base": "DeepTutor 1.7.6", "mode": "demo" if demo_selected() else "real-selected-not-verified", "local_only": True}


@app.get("/api/campus/demo/v1/models")
def models():
    return {"object": "list", "data": [{"id": "campus-demo", "object": "model", "owned_by": "local-demo-no-llm"}]}


@app.post("/api/campus/demo/v1/chat/completions")
async def demo(request: Request):
    if not secrets.compare_digest(request.headers.get("authorization", ""), "Bearer " + TOKEN):
        raise HTTPException(401)
    data = await request.json()
    msgs = data.get("messages") or []
    users = [m for m in msgs if m.get("role") == "user"]
    last = str(users[-1].get("content", "")) if users else ""
    marker = "> **本地流程演示 / 非真实模型**：以下由固定规则生成，不代表真实 AI 理解或资料研究。\n\n"
    ids = re.findall(r"(?<![a-f0-9])[a-f0-9]{16}(?![a-f0-9])", last)
    p = None
    if ids:
        try:
            p = store.load(ids[-1])
        except (ValueError, OSError):
            pass
    if p:
        body = f"我看到了项目 **{p['brief']['title']}**。\n\n"
        body += "当前已确认需求，可以开始整理思路。" if store.is_confirmed(p) else "当前需求还没有由学生确认。我们先补齐信息：\n\n1. 你最想帮助哪一类学生，解决哪一个具体困难？\n2. 在现有时间和资源内，希望先交付什么？"
        body += f"\n\n[打开六项需求卡片，保存并由你确认](/api/campus/projects/{p['id']}/review)。确认前不会生成报告。"
        if store.is_confirmed(p):
            body += "\n\n可在需求卡片底部导出本地模板报告包；真实模型需先在设置中配置。"
    elif not any(m.get("role") == "assistant" and "本地流程演示 / 非真实模型" in str(m.get("content", "")) for m in msgs):
        body = "先不急着写报告。我们先把需求聊清楚：\n\n1. 这个想法主要帮助谁，在哪种情境下使用？\n2. 你观察到了什么具体困难，有没有一个例子？\n\n你可以先按真实情况回答，不确定的部分保留为待确认。"
    else:
        body = "接下来再确认两件事：\n\n1. 你现在有多少时间、哪些资源或材料？\n2. 你希望最后拿到什么，怎样判断它有帮助？\n\n请把已讨论的内容整理进[需求中心](/api/campus)，由你确认后再导出思路报告。也可以先上传资料，保留原始文件和来源。"
    content = marker + body
    cid = "demo-" + secrets.token_hex(8)
    if not data.get("stream"):
        return {"id": cid, "object": "chat.completion", "created": int(time.time()), "model": "campus-demo", "choices": [{"index": 0, "message": {"role": "assistant", "content": content}, "finish_reason": "stop"}]}
    async def chunks():
        for segment in [content[i:i+45] for i in range(0, len(content), 45)]:
            item = {"id": cid, "object": "chat.completion.chunk", "created": int(time.time()), "model": "campus-demo", "choices": [{"index": 0, "delta": {"content": segment}, "finish_reason": None}]}
            yield "data: " + json.dumps(item, ensure_ascii=False) + "\n\n"
        yield "data: " + json.dumps({"id": cid, "object": "chat.completion.chunk", "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]}) + "\n\n"
        yield "data: [DONE]\n\n"
    return StreamingResponse(chunks(), media_type="text/event-stream")
