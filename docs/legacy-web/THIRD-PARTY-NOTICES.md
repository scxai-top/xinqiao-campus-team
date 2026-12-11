# 第三方与复用范围

## 实际运行依赖

- **DeepTutor / HKUDS**：Apache-2.0，固定 v1.7.6，源码提交 `9fb92e0e84b9c5bebf684438964a3750c2a4ec5d`。https://github.com/HKUDS/DeepTutor
- 通过官方 Python 包安装其核心、Web、研究、解析、资料库、写作与伙伴模块。UI、聊天、原生 DSH 适配等核心来自 DeepTutor，未把这些能力包装为本项目独立原创。
- 本项目使用其 `BaseTool` 接口注册校园工具，包装原 API app 加入校园路由，并调用固定版本的 `_resolve_frontend` 解析已打包 Web 运行时。后者属于内部接口，因此升级需复验。
- 本仓库不提交底座编译产物、模型权重或依赖源码。实际依赖包在运行环境各自保留许可证；`requirements-lock.txt` 记录本次已解析版本，不替代各包许可证。
- 上游 1.7.6 的完整第三方声明原文保存在 `docs/upstream/DeepTutor-1.7.6-THIRD-PARTY-NOTICES.md`，包括上游自己的借鉴与复用归属，未删除或改署名。
- FastAPI、python-docx、pypdf 等由底座依赖引入，用于扩展路由与文件处理，其权利归各自作者。

## 咨询与研究过的候选，未集成

- GPT Researcher / assafelovic：Apache-2.0。本次阅读依赖和目录以评估资料研究场景，没有复制实现，也没有声称已经集成其研究引擎。
- Chainlit：Apache-2.0。研究过文件与交互入口，未引入运行依赖。
- GPT Academic / binary-husky：GPL-3.0。比较过其依赖和学生文件场景，未引入代码或运行依赖。
- CrewAI、Eigent：早期候选，用于寻找协作机制；本次不声称完成整库源码审计，不把它们列作已集成能力。

## 自有适配

`xinqiao/` 中需求版本与学生确认、资料副本分类、来源登记、报告归档和校园规则是本仓库新增适配。原 DSH 委派插件保持独立，未修改、重装或发布。
