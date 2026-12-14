# 02: 按插件的 DPAPI 密钥库

**What to build:** 每个插件的密钥用 DPAPI 加密存放，侧车只通过 stdin 拿到密钥，不落盘明文、不进日志。

**Blocked by:** None (can start immediately)

**Status:** needs-triage

- [ ] 插件密钥以 DPAPI 密文保存
- [ ] 侧车只从 stdin 接收密钥
- [ ] 日志里搜不到明文密钥
