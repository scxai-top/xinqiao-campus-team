"""Local project records; confirmation belongs to the student, not a model."""
import hashlib
import io
import json
import os
from pathlib import Path
import re
import secrets
import threading
from datetime import datetime, timezone
from zipfile import ZipFile

FIELDS = {
    "title": "项目名称", "audience": "为谁解决问题", "problem": "具体问题与场景",
    "deliverable": "希望得到什么", "constraints": "时间、资源与限制", "success": "怎样算完成",
}
LOCK = threading.RLock()


def root():
    path = Path(os.environ["DEEPTUTOR_HOME"]) / "data/user/workspace/campus-projects"
    path.mkdir(parents=True, exist_ok=True)
    return path


def project_dir(pid):
    if not re.fullmatch(r"[a-f0-9]{16}", str(pid)):
        raise ValueError("项目编号不正确")
    path = root() / pid
    if not path.is_dir():
        raise ValueError("项目不存在")
    return path


def now():
    return datetime.now(timezone.utc).isoformat()


def save(p):
    path = project_dir(p["id"]) / "project.json"
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(p, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def load(pid):
    return json.loads((project_dir(pid) / "project.json").read_text(encoding="utf-8"))


def digest(brief):
    return hashlib.sha256(json.dumps(brief, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def create(brief):
    with LOCK:
        pid = secrets.token_hex(8)
        (root() / pid).mkdir()
        p = {"id": pid, "brief": {k: str(brief.get(k, ""))[:4000].strip() for k in FIELDS},
             "revision": 1, "confirmed": None, "sources": [], "files": [], "reports": [],
             "events": [{"at": now(), "action": "创建需求草稿"}], "created_at": now()}
        save(p)
        return p


def update(pid, brief, expected_revision=None):
    with LOCK:
        p = load(pid)
        if expected_revision is not None and expected_revision != p["revision"]:
            raise ValueError("需求已被另一处更新，请刷新后再保存")
        merged = {**p["brief"], **{k: str(v).strip()[:4000] for k, v in brief.items() if k in FIELDS}}
        if merged != p["brief"]:
            p["brief"] = merged
            p["revision"] += 1
            p["confirmed"] = None
            p["events"].append({"at": now(), "action": "需求修改，原确认已失效"})
            save(p)
        return p


def confirm(pid, revision):
    with LOCK:
        p = load(pid)
        if revision != p["revision"]:
            raise ValueError("需求已变化，请重新阅读当前版本后再确认")
        missing = [v for k, v in FIELDS.items() if not p["brief"].get(k, "").strip()]
        if missing:
            raise ValueError("请先补充：" + "、".join(missing))
        p["confirmed"] = {"revision": revision, "digest": digest(p["brief"]), "at": now(), "by": "student"}
        p["events"].append({"at": now(), "action": f"学生确认需求第 {revision} 版"})
        save(p)
        return p


def is_confirmed(p):
    return bool(p.get("confirmed") and p["confirmed"]["digest"] == digest(p["brief"]))


def summary(p):
    # Only send compact, relevant extracts to the model; originals remain on disk.
    files = [{**f, "text": f["text"][:3000], "text_truncated": f.get("text_truncated", False) or len(f["text"]) > 3000} for f in p["files"][:12]]
    return {**p, "files": files, "files_omitted": max(0, len(p["files"]) - len(files)),
            "events": p["events"][-12:], "is_confirmed": is_confirmed(p),
            "review_url": f"/api/campus/projects/{p['id']}/review"}


def add_source(pid, title, url, note):
    from urllib.parse import urlsplit
    if not title.strip() or not note.strip():
        raise ValueError("请填写来源标题和摘录或待核验说明")
    if url:
        u = urlsplit(url)
        if u.scheme not in {"http", "https"} or not u.hostname or u.username or u.password:
            raise ValueError("来源网址须为不含登录凭据的 HTTP(S) 链接")
    with LOCK:
        p = load(pid)
        source = {"id": f"S{len(p['sources'])+1}", "title": title.strip()[:500], "url": url[:2000],
                  "note": note[:8000], "status": "待学生核验", "at": now()}
        p["sources"].append(source)
        p["events"].append({"at": now(), "action": f"收录来源 {source['id']}；尚未核验"})
        save(p)
        return source


def import_file(pid, filename, payload, category="需求附件"):
    if not payload or len(payload) > 10 * 1024 * 1024:
        raise ValueError("文件须大于 0 且不超过 10 MB")
    suffix = Path(filename).suffix.lower()
    if suffix not in {".txt", ".md", ".csv", ".docx", ".pdf"}:
        raise ValueError("支持 TXT、Markdown、CSV、DOCX、PDF")
    if category not in {"需求附件", "参考资料", "数据记录", "草稿"}:
        raise ValueError("文件分类不正确")
    text = ""
    if suffix in {".txt", ".md", ".csv"}:
        text = payload.decode("utf-8-sig", errors="replace")
    elif suffix == ".docx":
        from docx import Document
        with ZipFile(io.BytesIO(payload)) as z:
            if len(z.infolist()) > 1000 or sum(x.file_size for x in z.infolist()) > 40 * 1024 * 1024:
                raise ValueError("DOCX 解压后过大")
        d = Document(io.BytesIO(payload))
        text = "\n".join([x.text for x in d.paragraphs] + [" | ".join(c.text for c in row.cells) for t in d.tables for row in t.rows])
    elif suffix == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(io.BytesIO(payload))
        if len(reader.pages) > 100:
            raise ValueError("初版最多处理 100 页 PDF")
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    with LOCK:
        p = load(pid)
        if sum(x["size"] for x in p["files"]) + len(payload) > 40 * 1024 * 1024:
            raise ValueError("单项目附件总量最多 40 MB")
        sha = hashlib.sha256(payload).hexdigest()
        if any(f["sha256"] == sha for f in p["files"]):
            raise ValueError("此文件已导入，未重复占用空间")
        fid = secrets.token_hex(8)
        base = project_dir(pid) / "files"
        base.mkdir(exist_ok=True)
        (base / (fid + suffix)).write_bytes(payload)
        extracted = text[:80000]
        record = {"id": fid, "filename": Path(filename.replace("\\", "/")).name[:200], "suffix": suffix,
                  "sha256": sha, "size": len(payload), "category": category, "text": extracted,
                  "text_truncated": len(text) > len(extracted), "at": now()}
        p["files"].append(record)
        p["events"].append({"at": now(), "action": f"导入副本：{record['filename']} → {category}"})
        save(p)
        return record


def demo_report(p):
    b = p["brief"]
    return "\n\n".join([
        f"# {b['title']} 思路报告",
        "> 本文由本地规则模板生成，用于展示流程，不代表真实模型研究结果。",
        "## 1. 已确认的需求\n" + "\n".join(f"- **{label}**：{b[k]}" for k, label in FIELDS.items()),
        "## 2. 可以先尝试的方向\n"
        "1. 先用一个可观察的小场景验证问题，不急于做完整平台。\n"
        "2. 准备最小原型，让目标学生实际走一遍任务，记录卡点。\n"
        "3. 对照完成标准复盘，再决定增加哪些功能。以上是建议，尚未经过实际调研。",
        "## 3. 下一步资料收集\n"
        "- 收集与场景直接相关的校方要求或原始通知，保留标题、来源、日期。\n"
        "- 准备 3–5 个访谈问题，由学生自行访谈并记录真实回答。\n"
        "- 将已有文件按需求附件、参考资料、数据记录、草稿整理，保留原件。",
        "## 4. 已收录来源\n" + ("\n".join(f"- [{s['id']}] {s['title']} {s['url']}（{s['status']}）\n  {s['note']}" for s in p["sources"]) or "暂无来源，不能声称已完成资料研究。"),
        "## 5. 文件清单\n" + ("\n".join(f"- {f['category']} / {f['filename']}" for f in p["files"]) or "尚未导入附件。"),
        "## 6. 待学生决定\n- 优先验证哪个方向？\n- 哪些事实仍缺证据？\n- 何时完成第一次试用？",
        f"需求版本：{p['revision']}；学生确认：{p['confirmed']['at']}。\n"
        "本工具提供思路与材料草稿，学生保留选题、事实核验与最终提交责任。",
    ])


def export_report(pid, content=None, mode="demo"):
    with LOCK:
        p = load(pid)
        if not is_confirmed(p):
            raise ValueError("需求尚未由学生确认，请先打开需求确认页。当前不可生成正式材料。")
        body = str(content or demo_report(p))[:100000]
        # Keep provenance in every output, including model-authored Markdown.
        if content:
            cited = set(re.findall(r"\[(S\d+)\]", body))
            known = {s["id"] for s in p["sources"]}
            if cited - known:
                raise ValueError("报告包含未登记的来源编号：" + "、".join(sorted(cited - known)))
            body = f"> 基于学生确认的需求 v{p['revision']}；生成方式：{mode}。资料来源与事实仍需学生核验。\n\n" + body
        from .report_docx import build_docx
        word = build_docx(body, p, mode)
        rid = secrets.token_hex(8)
        base = project_dir(pid) / "reports"
        base.mkdir(exist_ok=True)
        archive_path = base / (rid + ".zip")
        with ZipFile(archive_path, "w") as z:
            z.writestr("01-思路报告.md", body)
            z.writestr("02-思路报告.docx", word)
            z.writestr("03-需求与过程记录.json", json.dumps(p, ensure_ascii=False, indent=2))
            for f in p["files"]:
                # Generated prefix prevents duplicate filenames and archive traversal.
                z.write(project_dir(pid) / "files" / (f["id"] + f["suffix"]), f"资料副本/{f['category']}/{f['id']}-{f['filename']}")
        report = {"id": rid, "revision": p["revision"], "at": now(), "mode": mode,
                  "download_url": f"/api/campus/projects/{pid}/reports/{rid}.zip"}
        p["reports"].append(report)
        p["events"].append({"at": now(), "action": f"生成思路报告包（{mode}），基于需求第 {p['revision']} 版"})
        save(p)
        return report
