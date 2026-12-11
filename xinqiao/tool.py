"""Campus adapter using DeepTutor's supported BaseTool interface."""
import json
from deeptutor.core.tool_protocol import BaseTool, ToolDefinition, ToolParameter, ToolResult
from . import store


class CampusProjectTool(BaseTool):
    deferred = True

    def get_definition(self):
        return ToolDefinition(name="campus_project", description=(
            "鑫桥学生项目需求中心。create/update 保存需求草稿；view 读取需求、学生确认状态、资料摘要；"
            "source 登记待核验来源；report 导出基于学生已确认需求的思路报告包。"
            "你不能代替学生确认，必须让学生在返回的 review_url 页面点击确认。"), parameters=[
            ToolParameter("action", "string", enum=["create", "view", "update", "source", "report"]),
            ToolParameter("project_id", "string", required=False),
            ToolParameter("brief", "object", "需求字段 title/audience/problem/deliverable/constraints/success。只填已知事实。", required=False),
            ToolParameter("title", "string", required=False),
            ToolParameter("url", "string", required=False),
            ToolParameter("note", "string", required=False),
            ToolParameter("content", "string", "完整 Markdown 思路报告，不能编造数据与引用。", required=False),
        ])

    async def execute(self, **kwargs):
        try:
            action, pid = kwargs.get("action"), kwargs.get("project_id")
            if action == "create":
                data = store.summary(store.create(kwargs.get("brief") or {}))
            elif action == "view":
                data = store.summary(store.load(pid))
            elif action == "update":
                data = store.summary(store.update(pid, kwargs.get("brief") or {}))
            elif action == "source":
                data = store.add_source(pid, kwargs.get("title") or "未命名来源", kwargs.get("url") or "", kwargs.get("note") or "")
            elif action == "report":
                if not kwargs.get("content", "").strip():
                    raise ValueError("请提交基于已确认需求的报告正文")
                data = store.export_report(pid, kwargs["content"], "模型草稿，待学生核验")
            else:
                raise ValueError("不支持的操作")
            return ToolResult(content=json.dumps(data, ensure_ascii=False))
        except (ValueError, OSError) as exc:
            return ToolResult(content=str(exc), success=False)
