"""Seed campus presets once. Never read the original DSH credential store."""
import json
import os
from pathlib import Path
import secrets
import shutil


def prepare(home, api_port=8261, web_port=3783):
    home = Path(home).resolve()
    home.mkdir(parents=True, exist_ok=True)
    os.environ["DEEPTUTOR_HOME"] = str(home)
    os.environ["XINQIAO_API_PORT"] = str(api_port)
    os.environ["XINQIAO_WEB_PORT"] = str(web_port)
    token_path = home / "extension-token"
    if not token_path.exists():
        token_path.write_text(secrets.token_urlsafe(36))
        token_path.chmod(0o600)
    token = token_path.read_text().strip()
    os.environ["XINQIAO_LOCAL_TOKEN"] = token
    dsh_dir = Path("/Applications/DeepSeek Harness.app/Contents/Resources/runtime/cli/bin")
    if dsh_dir.exists():
        os.environ["PATH"] = str(dsh_dir) + os.pathsep + os.environ.get("PATH", "")
    from deeptutor.services.setup.init import init_user_directories
    init_user_directories(home)
    settings = home / "data/user/settings"
    marker = settings / ".xinqiao-seeded"
    if not marker.exists():
        interface = settings / "interface.json"
        data = json.loads(interface.read_text())
        data.update(language="zh", response_language="zh", theme="light", sidebar_description="鑫桥伙伴 · 先聊清需求，再一起行动")
        interface.write_text(json.dumps(data, ensure_ascii=False, indent=2))
        catalog = settings / "model_catalog.json"
        data = json.loads(catalog.read_text())
        data["services"]["llm"] = {
            "active_profile_id": "xq-demo", "active_model_id": "xq-demo-model", "fallbacks": [],
            "profiles": [
                {"id": "xq-demo", "name": "鑫桥 · 本地流程演示（非模型）", "binding": "custom", "api_key": token,
                 "base_url": f"http://127.0.0.1:{api_port}/api/campus/demo/v1", "api_format": "chat_completions", "wire_api": "chat_completions",
                 "models": [{"id": "xq-demo-model", "name": "本地流程演示 · 非真实模型", "model": "campus-demo", "max_tokens": 4096, "context_window": 32768, "capabilities": {"vision": False, "tools": False}}]},
                {"id": "xq-deepseek", "name": "DeepSeek · 请在设置中填写自己的 API Key", "binding": "deepseek",
                 "base_url": "https://api.deepseek.com", "api_key": "", "api_format": "chat_completions",
                 "models": [{"id": "xq-deepseek-model", "name": "DeepSeek", "model": "deepseek-chat", "max_tokens": 8192, "context_window": 65536}]}
            ]}
        data["services"]["search"] = {"active_profile_id": "xq-search", "profiles": [
            {"id": "xq-search", "name": "DuckDuckGo · 免密钥搜索", "provider": "duckduckgo", "api_key": "", "base_url": "", "models": []}]}
        catalog.write_text(json.dumps(data, ensure_ascii=False, indent=2))
        catalog.chmod(0o600)
        (settings / "subagent.json").write_text(json.dumps({"consult_budget": 2, "backends": {
            "deepseek_harness": {"enabled": True, "extra_args": ["--permission-mode", "read-only", "--approval-policy", "never"],
                                  "system_prompt": "你是被咨询的校园项目伙伴。仅处理明确子问题，简洁交付，区分事实和建议，不替学生确认需求，不重复委派。"}}}, ensure_ascii=False, indent=2))
        system = settings / "system.json"
        values = json.loads(system.read_text())
        values.update(backend_port=api_port, frontend_port=web_port, version_check_enabled=False)
        system.write_text(json.dumps(values, ensure_ascii=False, indent=2))
        marker.write_text("xinqiao-campus-team 0.1.0\n")
    # Port overrides and locally rotated demo secrets must follow this launch;
    # never reset which model the student selected.
    catalog_path = settings / "model_catalog.json"
    catalog_data = json.loads(catalog_path.read_text())
    for profile in catalog_data["services"]["llm"].get("profiles", []):
        if profile.get("id") == "xq-demo":
            profile.update(base_url=f"http://127.0.0.1:{api_port}/api/campus/demo/v1", api_key=token)
    catalog_path.write_text(json.dumps(catalog_data, ensure_ascii=False, indent=2))
    catalog_path.chmod(0o600)
    # Never overwrite student-edited prompts during later launches.
    presets = Path(__file__).parent / "presets"
    workspace = home / "data/user/workspace"
    for kind in ("personas", "skills"):
        for source in (presets / kind).glob("*/*md"):
            dest = workspace / kind / source.parent.name / source.name
            if not dest.exists():
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, dest)
    return home
