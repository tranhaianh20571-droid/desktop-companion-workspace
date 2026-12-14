# 项目总览

> 当前项目方向与边界的紧凑视图。详细设计和过程材料保存在项目正常文档中，此处只记录短摘要与引用。

## 基本信息

- 项目名称：桌宠工作区（desktop-companion workspace）
- 项目 ID：desktop-companion-workspace
- 项目负责人：用户（单人维护）
- 风险等级：中（涉及生产 exe、签名密钥、本机常驻进程）
- 当前阶段：维护与迭代（宿主插件化已完成，形象迭代进行中）
- 当前状态：进行中
- 最后更新：2026-12-03

## 项目目标

- 以「纯插件宿主」形态提供本机常驻桌宠：宿主只管原生能力，业务由插件与侧车承载。
- 用待办插件取代旧群务台服务，采集 QQ / 钉钉 / 微信 / 学习通消息并生成待办。
- 交付可回滚的签名插件商店与可复现的生产 exe。

## 范围

### 包含

- 宿主 `desktop-companion/`（Tauri 2 + React 19 + TypeScript）。
- 待办插件 `G:\有趣的小项目\desktop-companion-todo-plugin\`；复盘插件 `G:\有趣的小项目\desktop-companion-coach-plugin\`（均为工作区外的独立仓库）。
- 官方签名目录 `desktop-companion/official/`、生产 exe `成果/桌宠/`。
- 旧群务台源码 `notice-hub-source/` 与其冻结数据，用于回滚与对照。

### 非目标

- 不把业务逻辑继续堆进宿主（见 `desktop-companion` 的宿主边界门禁 `scripts/check-host-boundary.mjs`）。
- 不恢复旧 `QQ-Notice-Hub.exe` / `noticehub.exe` 服务（会与插件采集器争 8765）。
- 不在仓库内保存签名私钥、令牌、群号明文或原始消息。

## 技术路线与关键约束

- 宿主：Tauri 2，插件 UI 跑独立 webview；侧车由 Job Object + stdin 令牌 + health check 监管。
- 插件契约：清单 v1 + 签名 zip（ed25519）；`lifecycle=pet` 仅限 `source=official` 且 id 在 `src-tauri/official-ids.txt`。
- 运行平台：仅 Windows 10/11 x64 + WebView2；透明窗、DPI、屏幕边缘行为以实际 exe 为准。
- 决策记录在 `.project-to-act/docs/adr/0001`–`0005`；术语以 `GLOSSARY.md` 为准；工作区级约定以根 `AGENTS.md` 为准。

权威入口（只从这里进入，不复制内容）：

| 材料 | 位置 | 用途 |
|---|---|---|
| 工作区约定 | `AGENTS.md` | 目录、构建、边界、已知坑 |
| 术语 | `GLOSSARY.md` | 领域名词与禁用别名 |
| 决策 | `.project-to-act/docs/adr/` | 五个已采纳架构决策 |
| 任务与进度 | `.project-to-act/PROJECT_PROGRESS.md` | 当前任务、阻塞与历史（原 `.scratch` 事项已归档） |
| 详细文档 | `.project-to-act/docs/` | ADR、设计依据；索引见其 `README.md` |
| 插件契约 | `desktop-companion/docs/plugins/` | 清单、RPC、侧车、打包、安全 |
| 真实迁移证据 | `desktop-companion/spikes/P4A-REAL-3-REPORT.md` | 采集/迁移实测 |

## 数据与安全边界

- 数据分类：本机个人消息数据（敏感）。
- 插件 active 数据在 `%APPDATA%\com.desktopcompanion.pet\plugins\com.desktopcompanion.todo\`；旧安装冻结在 `C:\Users\34292\AppData\Local\Programs\notice-hub-v1.1.0`。
- 签名私钥在本机仓库外 `C:\Users\34292\.desktop-companion\signing-key.json`；release 需 `PET_SIGNING_PUBLIC_KEY`。
- 治理文档只记路径、哈希、计数与脱敏摘要。

## 当前焦点

- 下一里程碑：release 构建可用（注入 `PET_SIGNING_PUBLIC_KEY` 后官方包显示已验证）。
- 当前工作重点：把主仓库未提交的灯笼鱼改动收尾入库（T-01）；推进待办驱动的表情与灯（T-04）。
- 主要阻塞：release 签名公钥缺失（T-02 / B-01）。

## 路线变更记录

| 决定 ID | 日期 | 决定摘要 | 原因与影响 | 证据 ID | 确认来源 |
|---|---|---|---|---|---|
| D-001 | 2026-11-27 | 复盘功能从宿主完全移除，迁至独立插件仓库 | 宿主保持纯插件宿主；16 个命令与模型设置移除 | E-006 | 根 AGENTS.md |
| D-002 | 2026-12-01 | 主形象由卡通鲸鱼改为深海军蓝灯笼鱼 | 表情改由宿主交互驱动（闲置 60 秒犯困） | E-007 | 根 AGENTS.md |
| D-003 | 2026-12-03 | 退役 `.scratch` 本地 issue，任务状态统一由 PTA 台账维护 | 单一治理源；事项正文归档保留 | E-012 | 用户 |
| D-004 | 2026-12-03 | 详细文档（ADR、设计依据）迁入 `.project-to-act/docs/`，旧群务台资料归档 | 文档集中且有索引；旧服务文档不再现行 | E-012 | 用户 |
