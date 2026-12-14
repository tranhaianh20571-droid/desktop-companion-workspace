# 01: 侧车异常退出后自动退避重启

**What to build:** 常驻侧车崩溃时宿主按退避间隔自动重启，连续失败达到上限后停止并在界面提示。

**Blocked by:** None (can start immediately)

**Status:** needs-triage

- [ ] 杀掉侧车进程后它被自动拉起
- [ ] 连续失败超过上限后不再重启，并有提示
