# 鑫桥伙伴：DSH 原生校园协作插件

**安装在 DeepSeek Harness 里面。使用当前 DSH 对话模型，先和学生讨论需求，再帮助找思路、整理资料与生成报告。**

当前版本：**0.2.0-preview.2 原生插件**。早期 `v0.1.0-preview.1` 是已停止采用的独立网页尝试，**请不要下载旧版来安装 DSH**。Python 网页源码移入 `legacy-web/`，只留作 Git 历史回退；当前安装包没有 DeepTutor、Python、假模型或独立 HTTP 服务器。

作者及开发者：单蔡鑫，3239004397@qq.com。

项目：https://github.com/scxai-top/xinqiao-campus-team

## 下载哪一个

前往 Releases，选择 **DSH 原生插件 v0.2.0-preview.2**，下载 `xinqiao-dsh-campus-0.2.0-preview.2.zip`，解压。

- macOS：双击 `install-macos.command`，脚本调用本机官方 DSH CLI。保存输入并重启 DSH 后，左侧可见「鑫桥伙伴」。
- Windows：需要官方 `dsh` 已在 PATH，运行解压后的 `install-windows.ps1`。跨平台源码与脚本已提供，**Windows 尚未真机验收**。
- 熟悉 CLI 的用户可直接下载 `local-dsh-campus-partner-0.2.0-preview.2.tgz` 安装：

```sh
dsh plugin --profile desktop add /绝对路径/local-dsh-campus-partner-0.2.0-preview.2.tgz --offline --ignore-scripts --config.auto-install-peers=false
```

插件兼容声明：DSH >=0.2.2-rc.1 <0.3.0。初版实测 macOS Apple Silicon。离线安装包包含解析与导出依赖，不需要安装其他模型 CLI。

## 怎么用

1. 在 DSH 新建或打开一个 **DeepSeek 主对话**，保持原有模型。
2. 对它说：**“请用鑫桥伙伴和我讨论校园项目需求，每次最多问两个关键问题，并保存需求草稿。”**
3. 点对话右上角「校园项目」，或左侧「鑫桥伙伴」，查看六项需求卡片。学生检查保存的内容后亲自确认；模型不能代确认。
4. 在面板导入资料副本、选择分类、登记来源。原 DSH 对话用 `campus_project view` 读取相关摘录；搜索收集使用 DSH 当前真实可用工具。
5. 确认后让原对话比较思路、撰写草稿，通过 `campus_project report` 保存，再 `export`。面板下载 ZIP，含 **Word、Markdown、需求过程 JSON、资料副本**。
6. 修改需求后，旧确认失效。旧报告保留版本标记，不冒充最新结果。

这次已在实际 DSH 桌面用当前 **DeepSeek-V4.1-Flash** 完成合成场景验收：真实调用技能和校园工具、两个问题卡片、草稿写回、面板确认、上传示例文件、来源登记、模型报告、导出及系统保存对话框下载。没有使用固定规则回复冒充模型结果，也没有修改或读取模型凭据。

## 和原委派插件的关系

原来的鑫桥委派主插件保持独立，安装包与逻辑不改。校园插件只注册自己的 `campus_project` 工具、`campus-partner` 技能与面板。

需要其他模型解决独立子问题时，主对话沿用已有 `harness_session`。校园插件不复制 CLI 适配器、不另外启动 headless DSH、不改变主模型。没有可用 CLI 时可直接用当前主模型完成校园需求流程。

子任务只交付相关需求摘要和必要资料，复用稳定请求ID，不盲重试；这些规则由校园技能补充，真正受理、权限、生命周期和回读继续归现有委派运行时。本次没有重复测试所有外部 CLI，不把校园报告通过说成全 CLI 验收。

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
| 其他模型咨询 | 复用已安装委派插件，不新增一套执行器；本轮未重新验收所有 CLI |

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
