# 03: 替换生产 exe

**What to build:** 用新版宿主替换「成果/桌宠」里的旧 sidebar-hide 版生产 exe，并把桌面快捷方式从 debug 构建切过去。

**Blocked by:** 01, 02

**Status:** resolved

- [x] 旧 exe 已备份并记录哈希（`成果/桌宠/backup/`，`952d0863…`）
- [x] 新 exe 哈希已记录（`b837f480…`），桌面快捷方式指向 `成果/桌宠/desktop-companion.exe`
- [x] 待办侧车在新 exe 下正常启动（插件进程 0.9.58 在跑）；复盘插件仍需在商店里装一次确认

## Comments

- 2026-12-01：用与验证时完全相同的 debug 构建替换（字节一致），所以官方目录仍读源码 `desktop-companion/official/`。真正的 release 构建要等 01（签名密钥归属）和 02（安装形态下 `official/` 落点）解决后再做一次替换。
