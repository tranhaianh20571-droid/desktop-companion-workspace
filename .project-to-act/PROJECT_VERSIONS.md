# 项目版本

> 只记录版本状态、兼容性和少量近期发布摘要；工作包与补丁过程保存在发布材料中。

## 当前版本

- 版本号：宿主 debug 构建 `b837f480…`（灯笼鱼版，2026-12-01）
- 发布状态：内部使用中，未走 release 签名
- 兼容性说明：Windows 10/11 x64 + WebView2；插件清单 v1
- 最后更新：2026-12-03
- 已装插件：todo 0.9.58（official，`integrity=ok`）；coach 版本未知（缺 `current.json`，仅剩 2026-11-28 `.bak`）；hello 仅存数据目录
- 生产文件：`成果/桌宠/desktop-companion.exe`（`b837f480`）；旧版 `desktop-companion-coach-ai.exe`（`952d0863`）；替换前备份在 `成果/桌宠/backup/`

## 下一版本计划

- 目标版本：release 构建（版本号未定）
- 计划内容：注入 `PET_SIGNING_PUBLIC_KEY`、重签 `official/` 现有包、收尾 F-008
- 发布条件：B-01 解除且 `desktop-companion` 工作树已提交（B-02）

## 兼容性与迁移政策

- 清单 v1 向后兼容：旧插件不写 `contributes` 新字段时行为不变。
- `lifecycle=pet` 仅限 `source=official` 且 id 在 `src-tauri/official-ids.txt`。
- 旧群务台数据只经一次性迁移（确认词 `MIGRATE`）进入 active 数据目录，旧安装保持冻结可回滚。
- 旧 `notice-hub-source/` 与 `nh-tmp/legacy-frozen/` 不随版本清理删除。

## 版本历史

| 版本号 | 日期 | 状态 | 主要变更摘要 | 兼容性 | 证据 ID | Gate 结果 |
|---|---|---|---|---|---|---|
| exe `b837f480…` | 2026-12-01 | 生产文件 | 灯笼鱼形象；`成果/桌宠/desktop-companion.exe` | 取代 `952d0863…` | E-005 | 未过 release 签名 Gate |
| 宿主仓库 `9c75740` | 未提交后续改动 | 工作树脏 | 灯笼鱼、商店、`official/` 新包（37 处） | — | E-002 | 未提交 |
| todo 0.9.58 | 2026-11-28 | 官方已装 | 清单加菜单图标与「待办管理」设置行；界面/排序同 0.9.57 | previous 0.9.57 | E-005 | integrity=ok |
| coach 0.2.5 | 未记录 | 官方包 | 商店最新可装版本 | 0.1.1→0.2.5 逐版存档 | E-003 | 本机未装成 |
