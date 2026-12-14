# 治理文档索引

> 本目录只放需要长期保留的详细文档（决策、设计依据、运行手册）。当前状态看上一级五份台账；这里按需读取，不整目录加载。

## 文档索引

| 文档 | 内容 | 何时读 |
|---|---|---|
| `adr/0001-self-built-tauri-host.md` | 自建 Tauri 宿主而非复用现成框架的决策 | 讨论宿主技术栈或重写宿主前 |
| `adr/0002-pure-plugin-host.md` | 宿主只做原生能力的边界决策 | 往宿主加功能前；判断某逻辑该不该进宿主 |
| `adr/0003-signed-official-directory.md` | 官方目录 + ed25519 签名验签方案 | 改插件安装、签名、商店逻辑前 |
| `adr/0004-one-shot-migration-to-plugin.md` | 旧群务台一次性迁移到插件 active 数据目录 | 涉及迁移、回滚、旧数据时 |
| `adr/0005-napcat-framework-for-qq.md` | QQ 走 NapCat Framework 而非旧 Shell 引擎 | 改 QQ 采集、NapCat 启停前 |
| `designs/rich-media-concepts-brief.md` | 待办原文富媒体（图片/表情包/链接）概念简报与七视角审查 | 做带媒体待办、取图或原文展示前 |
| `designs/rich-media-design-draft.md` | 富媒体展示设计草案（技术方案未定稿） | 同上；与实现对照时注意草案状态 |

## 本目录外的权威材料

| 材料 | 位置 | 说明 |
|---|---|---|
| 工作区约定 | `../../AGENTS.md` | 目录、构建、边界、已知坑 |
| 术语 | `../../GLOSSARY.md` | 领域名词与禁用别名 |
| 当前状态/版本/验收 | `../PROJECT_*.md` | 五份台账 |
| 插件契约 | `../../desktop-companion/docs/plugins/` | 清单、RPC、侧车、打包、安全 |
| 桌宠正式设计 | `../../desktop-companion/docs/designs/` | 宿主侧设计 |
| 评审结论 | `../../review/` | P0–P4 评审与复核 |
| 迁移/采集证据 | `../../desktop-companion/spikes/P4A-REAL-3-REPORT.md` | 真实迁移实测 |
| 历史归档 | `../../_archive/INDEX.md` | 仅在查找历史时检索 |

## 维护规则

- 新增、改名、删除本文档时，同一次改动里更新上表。
- 一个文档只在这里出现一次；台账只写路径与结论，不复制正文。
- 历史材料不进本目录，进 `_archive/` 并登记索引。
