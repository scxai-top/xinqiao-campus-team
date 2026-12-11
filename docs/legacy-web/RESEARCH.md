# 开源选择与需求记录

访问日期：2026-12-11。用户要求：几小时内可展示，优先复用成品；先需求讨论，确认后给学生思路，再收集信息和整理文件。保持原委派项目独立。

| 候选 | 实际检查 | 采用决定 |
|---|---|---|
| DeepTutor v1.7.6 | README、pyproject、PersonaService、SkillService、DeepSeekHarnessBackend、BaseTool / ToolRegistry、launcher、model_catalog；已安装官方包并启动 | 主要底座；已经提供 Web、资料、写作、研究与 DSH 入口，减少重新开发 |
| GPT Researcher | README、requirements、frontend 目录；main `38bfe6814ef48dd9b8787b5f851a3c18236848ef` | 研究报告定位较接近，依赖较多；没有完整学生需求确认入口。本次未运行/集成 |
| Chainlit | LICENSE、cookbook 目录（deepseek-r1 / confirm-action 等） | 可作轻量对话底座，但文件资料工作区仍要另建，本次不用 |
| GPT Academic | 许可证元数据、requirements | 有学生文档方向，GPL-3.0，特制 Gradio 与较旧锁定组合会增加紧急适配成本；本次不用 |

## 已核实的底座机制

DeepTutor 源码版本：`9fb92e0e84b9c5bebf684438964a3750c2a4ec5d`，tag v1.7.6。

- `deeptutor/services/persona/service.py`：用户 PERSONA.md 注入系统提示；保存于个人 workspace/personas。
- `deeptutor/services/skill/service.py`：可按需加载技能，也支持 always-on metadata；采用其原接口写校园规则。
- `deeptutor/services/subagent/deepseek_harness.py`：原生 DSH SDK 优先、headless CLI 回退；并未复用原插件的会话控制器。
- `deeptutor/core/tool_protocol.py`、`runtime/registry/tool_registry.py`：BaseTool、按需披露及 deeptutor.tools 扩展入口。
- `deeptutor/runtime/launcher.py`：可从 Python 发行包解析现成 Next.js Web 运行时；新启动器只增加校园 API 包装和本机绑定。

源码路径定位链接：
- https://github.com/HKUDS/DeepTutor/tree/v1.7.6
- https://github.com/assafelovic/gpt-researcher/tree/38bfe6814ef48dd9b8787b5f851a3c18236848ef
- https://github.com/Chainlit/chainlit
- https://github.com/binary-husky/gpt_academic

## 本次设计

不是强行组织多个模型聊天，而是在成熟底座上增加一个可观察的学生决策过程：需求六项卡片、学生页面确认、修改后失效、报告绑定需求版本；资料只复制与分类；来源登记保留待核验；输出同时包含材料和过程。

模板演示负责无密钥展示；真实模型负责语义分析。二者显示、命名和报告标记明确分开。尚未真实运行的模型能力不能通过模板演示“证明”。
