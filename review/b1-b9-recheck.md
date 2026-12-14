# B1–B9 修订复核记录

目标：`desktop-companion/docs/designs/plugin-architecture.md`
复核方式：两路独立复核（实施就绪、代码事实），针对第一轮 egm-review 的 B1–B9。
结论：第一轮修订后仍发现代码级阻断；已按复核意见再次修订。最新稿尚未做第三轮复审。

## 复核发现与处理

| 编号 | 复核发现 | 处理 |
|---|---|---|
| 1 | 只改 `capabilities/*.json` 挡不住 `generate_handler!` 命令；Tauri app 命令默认不检查 ACL | 设计加入 `build.rs` + `AppManifest`、`permissions/app.toml`、`default.json` 显式命令、`plugins.json` 仅 `allow-plugin-rpc`；P0 用恶意 fixture 验证 |
| 2 | 自定义协议不能在 `tauri.conf.json` 注册 | 改为 `lib.rs` 的 `Builder::register_uri_scheme_protocol("plugin", ...)`；Windows URL 为 `http://plugin.localhost` |
| 3 | v1 保留内置复盘，但实施表计划删除/移动 coach 模块和命令，按表执行会编译失败 | v1 保留 coach/ai/templates/llm 和 `open_coach_window`/`open_settings_window`；移动标为 v1.1；只删除 `open_panel` 和 noticehub 宿主命令 |
| 4 | `/api/restore` 不在路由表，且恢复需要先停 sidecar | 删除该端点；恢复改为宿主侧 `restore.rs` helper：停 sidecar、解包、替换、重启、校验 |
| 5 | 管理页实际路径是 `/index.html`，不是 `/management/page.html`；`js/*`、`pair.js` 会 404 或越权轮询 | 增加 `/management/*` 到 sidecar 的路径映射表；plugin 模式不加载 `pair.js`，跳过 selfcheck/tunnel/pair/calendar/update；补 `/api/meta`、`/api/groups/suggest`、`/api/qq/groups/status` |
| 6 | Vite root 下的 `outDir` 会落到插件目录；没有 npm 脚本/复制步骤 | 改为绝对输出 `DC/dist/plugin-ui/todo`；增加 `build:plugin-todo`、`build:sidecar`、`package:todo`；`build-plugin.mjs` 复制到包内 `ui/` |
| 7 | 迁移清单漏 `napcat-profile`、`chaoxing.cookie`、`state.json`、JSONL 等；`.env` 明文复制违反密钥策略 | 明确迁移/不迁移清单；Cookie 和密钥导入 DPAPI，不复制明文；`napcat-profile` 作为登录态迁移 |
| 8 | 旧 localStorage 与插件新 origin 隔离，插件读不到 | v1.1 由宿主读取旧 `coach.sidebar.visibility.v1`、`coach.quiz.history`，通过一次性 RPC 写入插件设置 |
| 9 | sidecar CLI 缺 `--api-only`；PyInstaller 缺 `collect_all`；Cargo 缺 JobObjects/Threading | manifest 参数补 `--api-only`；spec 沿用 `collect_all`；Cargo 增加 windows features；新增 `bootstrap/cli.py` |
| 10 | NFR 仍写 journal/更新前快照；包大小无阈值 | 改为插件自行备份、宿主只切指针；包大小目标 ≤120 MB（实测调整） |
| 11 | 旧 launcher 被计划修改，与“旧安装冻结”矛盾 | launcher 标 Keep，不改；迁移使用现有退出机制；移除 launcher 测试改动 |
| 12 | `shellApi.test.ts` 在 `shellApi.ts` 删除后仍计划修改 | 拆为 `pluginRegistry.test.ts` 修改、`pluginBridge.test.ts` 新建、`shellApi.test.ts` 删除 |

## 仍需 P0 spike 验证

1. AppManifest/权限生成与 `default.json` 级联，确认插件窗口无法调用 `quit_app`、`noticehub_request` 等。
2. `http://plugin.localhost` 协议处理器、management 路径映射、`js/*` 与 API 代理、token/cookie 注入。
3. Vite 独立构建的 outDir/共享 chunk/复制步骤，以及 PyInstaller 产物（PIL/pypdfium2/web_static、`--api-only`、token stdin）。
4. 作业对象 `KILL_ON_JOB_CLOSE`、NapCat 附着/自有进程、10 次启停无孤儿。
5. 真实数据副本迁移：两个 SQLite、WAL、blob、snapshots、napcat-profile、磁盘不足、旧服务拒绝退出、回滚。

## 状态

- 设计已按上述 12 项修订；最新稿未做第三轮复审，未编码。
- P0 spike 未执行；P1 生产实现和 P4b 管理面不应在 spike 通过前开工。
