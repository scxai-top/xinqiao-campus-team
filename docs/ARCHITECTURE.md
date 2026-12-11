# DSH 原生插件架构

```text
DSH 当前主对话（原有模型、原有账号与权限）
  ├─ campus-partner Skill：需求讨论与协作规则
  ├─ campus_project 工具：当前对话项目的读写与导出
  └─ 既有 harness_session：需要时咨询其他 CLI，不复制执行器

DSH 原生 UI 插槽
  ├─ 左侧「鑫桥伙伴」
  └─ 对话标题栏「校园项目」
          ↓ 既有 DSH Connection，所有者认证
      /api/local-harness-campus
          ↓
CampusStore：Profile/data/xinqiao-campus-partner/<项目ID>
  ├─ project.json：需求版本、确认、来源、报告与过程
  ├─ files/<随机ID>：主动导入的原文件副本
  └─ exports/<随机ID>.zip：报告与资料快照
```

原生包无独立 HTTP listener、无 Python、无第二模型 API、无假模型。不依赖原委派主插件才能启动，但协作时复用已有委派能力。

## 每层维护范围

- `index.js`：DSH tools/systemPrompt/skills/connection 注册与生命周期；原生 Agent 身份、当前 Session 权限、所有者请求校验。不直接操作 CLI。
- `store.js`：单进程串行写入、原子项目记录替换、稳定创建请求去重、版本检查、学生确认与报告约束。
- `documents.js`：复用 npm 库解析 DOCX、导出 Word 和 ZIP。PDF 只保存副本，不假装解析。
- `client.js`：使用 DSH React / slots / layout 实现原生面板与标题栏按钮；不另建网站。
- `skills/`：每次最多两个需求问题、资料不可信、来源核验、最少必要委派和报告规则；可独立维护。

确认只能通过 DSH 所有者面板进行；模型 action enum 无 confirm，且项目绑定真实 exec.agent.session。模型 report 必须携带当前 revision，修改需求使旧确认失效。这个约束不涵盖模型在通用聊天里输出任意文本，不能声称是全工具权限沙箱。

DSH 当前 AgentRegistry 提供 `list()`，原生列表据此解析真实已打开主对话，再过滤外部 Harness 和 subagent，不依赖其他宿主的 roots() 假设。

文件只导入副本、不执行用户提供的任意文件路径；来源网址限制 HTTP(S) 且不含登录凭据。导出有序文件名与随机前缀，原报告和过程快照留存。文件摘录传给模型时有长度与数量上限，避免反复塞入全量文件。

数据库、多租户服务、OCR、自动来源真伪判定与全 CLI 真实验收不在本版范围。升级不改变 DSH 主模型、凭据、原委派安装或逻辑。
