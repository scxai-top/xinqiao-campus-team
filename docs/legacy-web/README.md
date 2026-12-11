# 鑫桥伙伴 · 学生需求与实践工作台

**先和学生聊清需求，再帮助学生寻找思路、收集信息、整理文件与形成报告。**

这是一款基于 **DeepTutor 1.7.6** 的校园场景适配初版，而非重新开发整套聊天、资料库和研究系统。DeepTutor 提供成熟 Web 界面与主要 AI 能力；本仓库增加需求确认、文件副本分类、来源登记、报告包导出及校园协作规则。原 DSH 委派插件不受修改。

作者 / 开发者：单蔡鑫，3239004397@qq.com

源码：https://github.com/scxai-top/xinqiao-campus-team

许可证：Apache-2.0；保留 [NOTICE](NOTICE) 与 [第三方说明](THIRD-PARTY-NOTICES.md)。

## 先运行

需要 Python **3.12–3.14**、Node.js **20+** 和 uv。推荐 Python 3.12。macOS 本机已安装运行依赖；其他电脑首次安装需联网下载开源底座及依赖。

```sh
git clone https://github.com/scxai-top/xinqiao-campus-team.git
cd xinqiao-campus-team
uv venv --python 3.12
uv pip install --python .venv/bin/python -r requirements-lock.txt
uv pip install --python .venv/bin/python --no-deps -e .
.venv/bin/python -m xinqiao.launch
```

Windows 把 Python 路径换成 `.venv\Scripts\python.exe`，完成安装后双击 `start.bat`；macOS 可双击 `start.command`。Windows 启动脚本已提供，尚未在 Windows 真机验收。

也可直接执行 `uv pip install --python .venv/bin/python -e .` 安装声明依赖；底座版本固定为 1.7.6，间接依赖会按当时版本解析。已验证环境的版本保存在 `requirements-lock.txt`。

默认入口：**http://localhost:3783/api/campus**。两个服务均绑定 `127.0.0.1`，仅供本机单人使用。

```sh
# 后台启动（确认前后端都可访问后才报告成功）
.venv/bin/python -m xinqiao.launch --detach --no-browser
# 停止本项目启动的进程；不停止原 DSH
.venv/bin/python -m xinqiao.launch --stop
```

## 真实模型与本地演示要分清

首次启动默认选择 **“本地流程演示 · 非真实模型”**。它是明确标注的固定规则响应，用于在没有密钥时演示讨论、人工确认、资料归档与导出；不会进行真正的语义推理、联网研究或多模型协作，也不消耗模型 token。

真实使用：在底座的 **设置 → 语言模型 / 提供商** 中，配置你自己的 DeepSeek 或其他支持的模型，并选择为当前模型。校园规则会作为 always-on skill 注入；`campus_project` 工具按需加载。真实模型调用需要有效密钥和网络，本次未使用真实 DeepSeek API 完成验收，不承诺首次配置即成功。

DSH 伙伴：复用底座原有 `DeepSeekHarnessBackend`，支持 Python SDK 与 `dsh --profile headless`。macOS 启动器会把官方 DSH App 内 CLI 加入本项目进程的 PATH；其他平台需用户将 dsh 安装到 PATH。默认咨询预算 2 次，CLI 只读、不自动批准写操作。**本机 headless 入口检查返回 MISSING_CREDENTIAL；需用户自行在 DSH 配置该入口凭据。** 不复制或读取原桌面插件密钥，不改变原对话使用的模型。

注意：该桥接是 DeepTutor 原生 DSH 咨询接口，不是把原插件的 `harness_session` 控制器复制进新项目，也没有声称二者会话能直接互通。DSH 的 SDK 路径可能采用 SDK 自己的权限行为；未实测的接入不能当成只读保障。

## 五分钟演示

1. 打开首页，说明底座来源与“学生先确认需求”的特色。
2. 点击“建立校园活动示例”，展示六项需求卡片；此时导出按钮不可用。
3. 进入讨论伙伴，发送一个校园项目想法；演示模式会清楚标注固定流程，并先提两个问题。回到需求中心，补充或修改六项内容、保存。
4. 由演示者阅读后点击确认。导入一份自备 TXT/MD/DOCX/PDF/CSV，选分类；登记一条来源，展示“待学生核验”。原文件不移动。
5. 点击生成本地模板报告包，下载 ZIP：含可编辑 Word、Markdown、需求与过程记录及资料副本。修改需求后再次保存，原确认失效，旧报告保留版本标记。

真实模型配置完成后，聊天中粘贴需求页给出的项目关联语句，伙伴可读取项目、更新草稿、收录来源并导出模型撰写的报告。导出工具拒绝未经学生确认的项目。

## 初版能力与边界

| 能力 | 本仓库实现 / 复用范围 |
|---|---|
| 需求讨论 | 复用 DeepTutor 对话；增加校园引导规则，每次最多两个关键问题；真实效果仍依赖模型遵守规则 |
| 需求确认 | 后端执行：六项必填、版本校验、学生页面确认、变更失效；模型工具不提供确认操作 |
| 资料整理 | 导入副本、分类、SHA-256 去重、提取文字；不执行电脑全盘文件移动或删除 |
| 信息收集 | 复用 DeepTutor 搜索、网页、研究模式；新增来源登记。网络和提供商可能需要配置 |
| 思路报告 | 经确认后导出 DOCX + MD + JSON + 文件副本；本地模板与模型草稿分别标记 |
| AI 协作 | 复用底座 DSH 等伙伴机制，增加简短任务与咨询预算规则；真实 DSH 认证未联通 |
| 保存与回退 | 数据存在 `.local/`，源代码用 Git；没有自动上传个人资料 |

这是本机初版，**不作为多人服务部署**。扩展项目按本机单人范围存储，尚未适配底座多账号隔离；开启底座多账号并不自动使本扩展支持多租户。通用聊天/写作仍由底座提供，校园确认门槛只约束本扩展的报告导出工具，不是对所有模型输出的权限沙箱。

PDF 扫描件可能无法提取文字；超过 100 页 PDF 拒绝导入；单文件 10 MB、项目附件 40 MB；文字截断会记录。初版未实现 OCR、复杂批量文件重命名、全自动可信信息验证。后续增加功能应作为独立适配模块维护。

## 开发与验证

```sh
.venv/bin/python -m unittest discover -s tests -v
```

架构见 [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)，开源选择证据见 [docs/RESEARCH.md](docs/RESEARCH.md)，比赛演示与表述见 [docs/DEMO.md](docs/DEMO.md)。不把模板响应、模拟用例或静态阅读当成真实模型验收。
