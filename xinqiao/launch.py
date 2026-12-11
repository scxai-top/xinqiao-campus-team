"""Supervise unmodified packaged DeepTutor Web + campus API on loopback only."""
import argparse
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import time
from urllib.request import urlopen, getproxies
import webbrowser


def main():
    parser = argparse.ArgumentParser(description="鑫桥伙伴 · 基于 DeepTutor 的学生需求工作台")
    parser.add_argument("--home", default=".local")
    parser.add_argument("--api-port", type=int, default=8261)
    parser.add_argument("--web-port", type=int, default=3783)
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--detach", action="store_true")
    parser.add_argument("--stop", action="store_true")
    args = parser.parse_args()
    home = Path(args.home).resolve()
    state = home / "xinqiao-process.json"
    if args.stop:
        if not state.exists():
            print("没有此项目启动的运行记录。")
            return
        import psutil
        data = json.loads(state.read_text())
        try:
            proc = psutil.Process(data["pid"])
            if abs(proc.create_time() - data["created"]) > 0.1:
                raise RuntimeError("进程编号已复用，没有停止其他程序")
            proc.send_signal(signal.SIGTERM)
            proc.wait(15)
            print("鑫桥伙伴已停止。")
        except psutil.NoSuchProcess:
            print("进程已经退出。")
        return
    home.mkdir(parents=True, exist_ok=True)
    if args.detach:
        command = [sys.executable, "-m", "xinqiao.launch", "--home", str(home), "--api-port", str(args.api_port), "--web-port", str(args.web_port)]
        if args.no_browser:
            command.append("--no-browser")
        with (home / "xinqiao.log").open("ab") as log:
            proc = subprocess.Popen(command, stdout=log, stderr=log, start_new_session=(os.name != "nt"))
        for _ in range(120):
            if proc.poll() is not None:
                raise SystemExit("启动失败，请查看 " + str(home / 'xinqiao.log'))
            try:
                with urlopen(f"http://127.0.0.1:{args.web_port}/api/campus/health", timeout=0.5) as res:
                    if res.status == 200:
                        print(f"已启动，进程 {proc.pid}。地址 http://localhost:{args.web_port}/api/campus")
                        print(f"日志：{home / 'xinqiao.log'}")
                        return
            except OSError:
                time.sleep(0.3)
        raise SystemExit("仍在启动，请查看 " + str(home / 'xinqiao.log'))
    for port in (args.api_port, args.web_port):
        with socket.socket() as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                sock.bind(("127.0.0.1", port))
            except OSError:
                raise SystemExit(f"端口 {port} 已占用，请先关闭本项目或通过 --api-port / --web-port 选择其他端口。")
    from dotenv import load_dotenv
    load_dotenv()
    # macOS system proxy discovery can send loopback requests to a remote proxy.
    # Preserve the existing external proxies; only this process tree bypasses
    # them for local communication. Do not change global OS proxy settings.
    existing_proxies = getproxies()
    for scheme in ("http", "https"):
        if existing_proxies.get(scheme):
            os.environ.setdefault(scheme.upper() + "_PROXY", existing_proxies[scheme])
    bypass = [x for x in os.environ.get("NO_PROXY", os.environ.get("no_proxy", "")).split(",") if x]
    for host in ("127.0.0.1", "localhost", "::1"):
        if host not in bypass:
            bypass.append(host)
    os.environ["NO_PROXY"] = os.environ["no_proxy"] = ",".join(bypass)
    from .bootstrap import prepare
    prepare(home, args.api_port, args.web_port)
    from deeptutor.runtime.launcher import _resolve_frontend
    backend = f"http://127.0.0.1:{args.api_port}"
    frontend = _resolve_frontend(home, args.web_port, api_base=backend, auth_enabled=False)
    env = os.environ.copy()
    env.update(PORT=str(args.web_port), HOSTNAME="127.0.0.1", BACKEND_PORT=str(args.api_port), FRONTEND_PORT=str(args.web_port),
               NEXT_PUBLIC_API_BASE=backend, DEEPTUTOR_API_BASE_URL=backend, NEXT_PUBLIC_AUTH_ENABLED="false", DEEPTUTOR_AUTH_ENABLED="false", PYTHONUNBUFFERED="1")
    children = []
    def stop(*_):
        for child in reversed(children):
            if child.poll() is None:
                child.terminate()
        for child in children:
            try:
                child.wait(8)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
        state.unlink(missing_ok=True)
    def on_signal(*_):
        stop()
        raise SystemExit(0)
    signal.signal(signal.SIGTERM, on_signal)
    signal.signal(signal.SIGINT, on_signal)
    import psutil
    state.write_text(json.dumps({"pid": os.getpid(), "created": psutil.Process().create_time(), "api_port": args.api_port, "web_port": args.web_port}))
    try:
        children.append(subprocess.Popen([sys.executable, "-m", "uvicorn", "xinqiao.app:app", "--host", "127.0.0.1", "--port", str(args.api_port), "--no-access-log"], env=env))
        for _ in range(100):
            if children[0].poll() is not None:
                raise RuntimeError("API 启动失败，查看日志了解原因")
            try:
                with urlopen(backend + "/api/campus/health", timeout=0.5):
                    break
            except OSError:
                time.sleep(0.3)
        else:
            raise RuntimeError("API 未能及时启动")
        children.append(subprocess.Popen(frontend.command, cwd=frontend.cwd, env=env))
        url = f"http://localhost:{args.web_port}/api/campus"
        print("鑫桥伙伴 v0.1.0 · 开源底座 DeepTutor 1.7.6", flush=True)
        print(url, flush=True)
        print("默认本地规则演示。请在设置中配置真实模型；DSH 凭据需由用户在 DSH 中配置。", flush=True)
        if not args.no_browser:
            time.sleep(1)
            webbrowser.open(url)
        while all(p.poll() is None for p in children):
            time.sleep(0.5)
        raise RuntimeError("子进程已退出，请查看日志")
    finally:
        stop()


if __name__ == "__main__":
    main()
