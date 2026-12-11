# 鑫桥校园协作：委派工作台

**安装在 DeepSeek Harness 里的委派协作工作台。当前主 AI 拆解任务，真正调动其他 AI 独立研究、质疑与补充，再回收观点并说明取舍；学生决定下一步。**

当前版本：**0.3.0-preview.1 原生插件**。早期 `v0.1.0-preview.1` 是已停止采用的独立网页尝试，**请不要下载旧版来安装 DSH**。Python 网页源码移入 `legacy-web/`，只留作 Git 历史回退；当前安装包没有 DeepTutor、Python、假模型或独立 HTTP 服务器。

作者及开发者：单蔡鑫，3239004397@qq.com。

项目：https://github.com/scxai-top/xinqiao-campus-team

## 下载哪一个

前往 Releases，选择 **DSH 原生插件 v0.3.0-preview.1**，下载 `xinqiao-dsh-campus-0.3.0-preview.1.zip`，解压。

- macOS：双击 `install-macos.command`，脚本调用本机官方 DSH CLI。保存输入并重启 DSH 后，左侧可见「校园协作」。
- Windows：需要官方 `dsh` 已在 PATH，运行解压后的 `install-windows.ps1`。跨平台源码与脚本已提供，**Windows 尚未真机验收**。
- 熟悉 CLI 的用户可直接下载 `local-dsh-campus-partner-0.3.0-preview.1.tgz` 安装：

```sh
dsh plugin --profile desktop add /绝对路径/local-dsh-campus-partner-0.3.0-preview.1.tgz --offline --ignore-scripts --config.auto-install-peers=false
```

插件兼容声明：DSH >=0.2.2-rc.1 <0.3.0。初版实测 macOS Apple Silicon。离线安装包包含解析与导出依赖，不需要安装其他模型 CLI。

## 怎么用

1. 在 DSH 主对话说：“创建校园协作项目，帮助我们分析社团资料交接的需求。”主模型保持原选择。
2. 点击标题栏「校园协作」进入工作台，填写本轮团队目标，点击 **让主 AI 发起真实协作**。
3. 请求进入绑定的原生主对话；主 AI 读取需求，调用 `campus_collaboration plan` 保存分工，再原样调用返回的原 `harness_session delegate` 参数执行。**保存计划不等于已经执行**。
4. 面板首位查看每个角色、选用 CLI、独立问题、实际子对话、执行状态和回收观点；可随时打开 **原委派管理** 查看连接、任务、待处理权限。没有可用连接时会如实报错，不伪造团队。
5. 对有实质分歧的观点，主 AI 可用 `depends_on` 发起第二轮针对性质疑。最后 `conclude` 逐项写明采纳、保留或不采纳及原因。
6. 需求、资料和来源用于支持协作。学生确认当前需求后，主 AI 根据已回收的协作结论保存可编辑报告，导出 Word、Markdown、资料和完整协作台账。

需求没有填完也可先讨论和委派，不让六项表单阻挡思路探索。每轮 1–4 个任务，每个需求版本最多三轮；通常先派两个独立角色，必要时再加一轮复核。首轮与后轮使用相同 CLI 的不同真实子对话也可，但不将其说成不同模型。

## 和原委派插件的关系

**原委派是执行核心，校园协作是围绕真实任务的项目层。** 原来的鑫桥委派主插件继续独立，本版不改它的代码、连接、CLI 适配器和安装版本。

- `campus_project`：需求版本、学生确认、资料来源、报告与导出。
- `campus_collaboration`：保存角色分工和讨论依赖，将原生请求与项目关联，记录主 AI 的分歧处理与取舍。
- `harness_session`：唯一的实际委派执行链路，继续负责原生 Session、权限、审批、请求去重、等待、取消和通知。

工作台按钮向已有主对话发送原生请求，不直接替代主 AI，也不创建第二执行器。实际委派仍经过原工具流水线；校园层观察它的真实结果，只有精确 requestId、原生 turn/end 与输出核对通过才标记完成。结果未知先 `list/read` 回收，禁止换 ID 重派。面板显示原运行时状态，不把“受理”当成“完成”。

没有已安装并登录的可用 CLI 时，多 AI 协作不能执行；仍能使用主模型讨论和资料整理，但明确标为普通单 AI 工作。插件不会自动下载 CLI。

本版已在实际 macOS DSH 完成 **DeepSeek-V4.1-Flash 主持 → 两个真实 Codex/GPT-6.2-Sol 子对话 → 原生终态回读 → 保存取舍结论**。面板按钮、原委派管理入口和实际子对话入口均已亲自操作核对。测试使用合成场景，不代表学生真实收益。

## 已实现与边界

| 能力 | 当前情况 |
|---|---|
| 需求讨论 | 直接使用 DSH 模型及原生问题卡片，真实验收已通过 |
| 学生确认 | 需求版本校验、六项必填、面板确认、修改失效；只约束校园报告工具 |
| 文件整理 | 用户主动导入副本、四类归档、SHA-256 去重，不移动原件 |
| 文档阅读 | TXT/MD/CSV/DOCX 文字摘录；最多返回必要片段，超长明确标记 |
| PDF | **只归档，未实现 PDF 解析与 OCR**。可另用 DSH 原生附件阅读，不能声称插件已读完 |
| 信息收集 | 用当前 DSH 实际可用的搜索/网页工具；登记来源一律待学生核验，不能自动判真 |
| 报告 | 当前模型真实草稿，可编辑、版本绑定，导出 ZIP 实测成功 |
| 多 AI 协作 | 角色分工、实际委派关联、回收观点、针对性质疑和明确取舍；复用原委派执行器 |

初版每文件 5 MB、每项目 30 MB / 40 份附件，最多 100 条来源、20 份报告、200 个项目。数据在当前 DSH Profile 的 `data/xinqiao-campus-partner/`，与原委派数据分开。

所有者面板可管理本机项目，模型工具只访问当前主对话绑定的项目；只读对话拒绝校园写入。这个确认是需求流程约束，不是对 DSH 所有通用工具或模型文本的权限沙箱。报告草稿、检索结果仍需学生核验，不宣称已验证学生实际收益或参赛资格。

## 开发与回退

```sh
npm ci --prefix dsh-plugin --ignore-scripts --no-audit --no-fund
npm test
npm run pack
```

运行与构建使用 Node.js 22+。主代码只在 `dsh-plugin/`，数据和构建包不进入 Git。源码、第三方声明、原生架构和验收范围均在当前仓库；`legacy-web/` 与 `docs/legacy-web/` 是旧方案，**不进入原生插件包**。

卸载当前插件（保留当前 Profile 的校园数据，不动原委派）：

```sh
dsh plugin --profile desktop remove @local/dsh-campus-partner --offline --ignore-scripts --config.auto-install-peers=false
```

保存输入并重启 DSH。版权与修改部分 Apache-2.0，依赖保留各自许可，见 NOTICE、LICENSE、THIRD-PARTY-NOTICES.md。不能删除应保留的第三方声明后宣称全部从零开发。
