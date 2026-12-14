# AGENTS.md

工作区：`G:\有趣的小项目\桌宠`。本文件只写工作区特有事实；代理清理、`tavily-hikari` 搜索、`imagegen` 等全局规则仍以 `~/.zcode/AGENTS.md` 为准。

## 项目与当前状态

- 主线：群务台 `notice-hub`（Python 3.12 + SQLite）采集 QQ / 钉钉 / 微信 / 学习通消息，生成待办。
- 当前焦点：桌宠 `desktop-companion`（Tauri 2 + React 19 + TypeScript）作为**纯插件宿主**；待办插件 0.9.58 + 复盘插件 0.1.1，均从 `official/` 签名目录安装。
- 复盘已从宿主完全删除（2026-11-27）：`src/coach/`、`coach*.rs`、`llm.rs`、`templates.rs` 与 16 个命令、模型设置窗口、菜单硬编码入口均已移除；`npm test` 前置的 `scripts/check-host-boundary.mjs` 必须 0 命中。复盘源码与打包在独立仓库 `desktop-companion-coach-plugin`（与宿主工作区并列）。复盘插件本机安装目录缺 `current.json`（2026-11-28 后只剩 `.bak`），状态与处理见 `.project-to-act/PROJECT_PROGRESS.md` 的 B-03；`official/` 里最新可装包是 0.2.5。
- 旧群务台服务已停止，数据已迁移到待办插件的 active 数据目录；采集由桌宠 sidecar 内的 collector 接管，OneBot 监听 `127.0.0.1:8765`，旧网页 `8766` 关闭。
- 不要随手启动旧 `QQ-Notice-Hub.exe` / `noticehub.exe`：会与插件 collector 争 8765。只有明确回滚时才启动旧服务。
- 待办插件当前 0.9.58（官方包，`lifecycle=pet`），previous 0.9.57。0.9.58 只改清单：菜单图标 `ui/icon.svg`、设置页声明「待办管理」一行（`ui/icon-management.svg`）；界面、排序与采集逻辑同 0.9.57。弹层 232×462，首屏 4 条；待办面板整块浅蓝渐变、外框 4px 近方角，宿主右键菜单同为 4px；进度环按“剩余待办 /（待办+已完成）”显示，详情操作为小号磨砂图标按钮，忽略居左、完成居右，聚焦或悬停显示文字；已完成卡片右键菜单含删除，右键菜单收窄并在头部带关闭按钮；待办弹层、设置、待办管理、插件商店、复盘/模型设置加很淡鲸鱼蓝底、少量气泡与幻影光团；宿主右键菜单、设置、插件商店、AI 复盘与待办管理页已套毛玻璃皮肤（CSS 近似，不模糊桌面）。0.9.57 起排序由严格集合校验改为重排合并，`pinned` 组过滤已完成/忽略/过期，弹层重新可见/获得焦点时静默刷新。生产 exe 已换成灯笼鱼版：`成果/桌宠/desktop-companion.exe`（debug 构建，`b837f480…`），桌面快捷方式「桌面伙伴」指向它；旧 `desktop-companion-coach-ai.exe`（`952d0863…`）留在同目录并备份在 `backup/`。release 构建仍缺 `PET_SIGNING_PUBLIC_KEY`，见 `.project-to-act/PROJECT_PROGRESS.md` 的 T-02 / B-01。
- 桌宠主形象（2026-12-01）为深海军蓝小灯笼鱼：`src/pet/mood.ts` 管五个表情（待机/犯困/提醒/夸奖/催促）与灯位，表情只由宿主交互驱动（说话按台词主题换表情，闲置 60 秒犯困）；菜单/设置头像用「头 + 灯」标记 `sprites/lanternfish/mark.png`，托盘与应用图标用带浅色描边的标记。素材从 `原型/2026-12-01-灯笼鱼桌宠-v1/assets/` 经 `nh-tmp/pet-concept-d/export-host-assets.py` 导出。
- 清单 v1 贡献点：插件可用 `contributes.menu.icon` 自定义菜单图标、用 `contributes.settings[]`（`label`/`icon`/`window`/`order`）在设置页加行并点击打开指定窗口；图标为包内 png/svg、不超过 64 KiB，是图片所以不随悬停变色；两者均可选，旧插件不写时行为不变。`settings.window` 必须指向本插件已声明的窗口，否则拒绝安装。菜单与设置浮层按“超出基线的行数”撑高（菜单基线 3 行、设置基线 1 条插件行），`set_pet_surface` 因此多了 `extraRows` 参数。设置页不再硬编码任何插件入口，新增插件入口一律走清单。
- 签名商店（2026-11-27）：商店扫描 `desktop-companion/official/*.zip` + 同名 `.sig`（ed25519，小写 hex，对 zip 原始字节签名），验签通过才可一键安装；debug 优先读源码 `official/`，安装形态读 `resource_dir/official`。目录里可留同一插件的多个签名版本作存档，但商店按插件 id 只列最新一版，比已安装版本旧的包不出现（2026-11-28，`plugin_store::newest_entries`），更新后不会残留旧版本卡片。安装先 staging 校验再停旧进程，记录逐文件清单后原子切 `current.json`；`lifecycle=pet` 需 id 命中 `src-tauri/official-ids.txt` 且 `integrity=ok`。开发签名密钥在本机 `C:\Users\34292\.desktop-companion\signing-key.json`（仓库外）；release 需 `PET_SIGNING_PUBLIC_KEY`，否则全部验签失败。契约文档在 `desktop-companion/docs/plugins/`。

## 目录

- `desktop-companion/src/`：React 前端。`pet/` 桌宠与右键菜单，`panel/` 同窗面板，`shell/` IPC/配置，`plugins/` 内置待办组件，`pluginStore/` 商店。
- `desktop-companion/src-tauri/src/`：原生宿主。`plugin_host/registry/sidecar/store/signature` 负责插件、安装、侧车、商店与验签；`window/surface` 负责窗口；`noticehub` 是受控 HTTP 代理。
- 待办插件源码已拆到工作区外：`G:\有趣的小项目\desktop-companion-todo-plugin\`（独立 git 仓库，远程 `tranhaianh20571-droid/desktop-companion-todo-plugin`，公开）。改插件去那里，打包用 `python build.py`，产出在该目录的 `dist/`。`desktop-companion/spikes/plugins/todo-real/` 是拆分前的旧副本，不再维护，仅作历史参考。
- 复盘插件源码：`G:\有趣的小项目\desktop-companion-coach-plugin\`（独立 git 仓库，Cargo workspace + Vite 多页 UI；`python build.py` 产出 `dist/coach-<version>.zip`）。
- `desktop-companion/official/`：官方投放目录（zip + `.sig`），`scripts/sign-packages.mjs` 签名/校验；`src-tauri/official-ids.txt` 是 `lifecycle=pet` 白名单。
- `desktop-companion/docs/plugins/`：对外插件契约（清单、RPC、侧车、打包、安全）。
- `desktop-companion/spikes/*.md`：P0–P4 阶段报告与真实迁移报告，是证据，不要当草稿删。
- `desktop-companion/nh-tmp/`：临时脚本、插件构建产物、迁移证据。`legacy-frozen/` 是旧库冷备份，保留。`src-tauri/resources/` 保留内嵌的 0.9.57、上一版 0.9.56、0.9.55，以及 `P4A-REAL-3-REPORT.md` 按路径引用的 0.8.0；其余历史包在 `nh-tmp/`，已被取代的 0.5.0–0.9.55 移入 `desktop-companion/nh-tmp/_archive/`，索引见其 `INDEX.md`（仅在查找历史时检索，日常列出/搜索排除 `_archive/`）。
- `notice-hub-source/`：群务台源码，独立 git 仓库；其 `AGENTS.md` 在该目录内优先于本文件。
- `原型/`：可交互 HTML 设计稿，原地迭代；被替代的旧稿直接删除，需要时从 git 历史找回。新 UI 规则见 `原型/README.md`。
- `成果/桌宠/`：历史生产 exe；`installers/`：群务台与 NapCat 安装包。
- `GLOSSARY.md`：领域术语；`.project-to-act/`：治理台账与详细文档（ADR 在其 `docs/adr/`）；`review/`：评审结论；`_archive/`：历史归档（索引 `_archive/INDEX.md`，只在查找历史时检索）。

## 构建与测试

前端（`desktop-companion/`）：

```bash
npm test                 # Vitest 全量
npm run build            # tsc --noEmit + vite build
npx vitest run src/pet/PetView.test.tsx   # 聚焦用例
```

Rust / Tauri（Windows，推荐脚本；不要直接用裸 `cargo`）：

```cmd
src-tauri\scripts\windows-cargo.cmd check
src-tauri\scripts\windows-cargo.cmd test --lib
src-tauri\scripts\windows-cargo.cmd build
```

- 脚本会自动选 MSVC x64 并优先 Windows SDK `10.0.22621.0`；Git Bash 调用时加 `MSYS_NO_PATHCONV=1`。
- 也可用 `nh-tmp\check.bat` / `test.bat` / `build.bat`，它们会把 `TEMP`/`TMP` 指向仓库内 `nh-tmp`。
- Rust 测试基线：52 passed、0 ignored（2026-11-28 商店去重 +2；复盘 24 条测试已迁插件）；前端 122 passed（2026-12-03 复跑，含新增 mood/灯笼鱼用例；删掉复盘 25 条后为 119）。

群务台（`notice-hub-source/`，详见其 `AGENTS.md`）：

```bat
.venv\Scripts\python.exe -m unittest tests.test_<module>
```

- 只跑指定模块，同一组连跑两次都绿才算过；全量 `discover` 只在明确需要门禁时跑。
- 跑之前确认没有别的 Python 在跑；`TEMP`/`TMP` 指到仓库内可写目录，避免 `PermissionError` 假红。

插件包（在 `G:\有趣的小项目\desktop-companion-todo-plugin\` 里执行）：

```bash
python build.py                                   # 版本取自 plugin.json，输出 dist/todo-real-<version>.zip
python build.py --find-links <wheel目录>           # 离线打包，不访问网络
python 桌宠/desktop-companion/nh-tmp/install_plugin_060.py <zip>   # 本地安装，会改 AppData 插件目录，只在明确要求时用
```

- 第三方依赖由 `build.py` 在打包时按 `requirements.txt` 装进 `runtime/_vendor/`，不入库；打包需要 Python 3.11+ 和网络（或 `--find-links`）。
- `pillow` 是 sidecar 启动必需依赖，不是可选的；旧脚本 `nh-tmp/build-todo-real.py` 没有带它，只靠本机 Python 恰好装有，已停用。
- 运行时 `runtime/noticehub` 来自 ExpertKT/notice-hub（PolyForm Noncommercial），改动它的文件后要更新该仓库的 `NOTICE.md`。

改插件版本时：待办包要放回 `official/` 并用 `SIGNING_KEY=... node scripts/sign-packages.mjs` 重签；复盘包在插件仓库 `python build.py` 后复制进 `official/` 再签。商店不再有编译期版本常量或 `include_bytes!` 内嵌包（`src-tauri/resources/` 只作历史证据保留）。

## 架构边界

- 宿主只做原生能力：窗口、托盘、拖动、点击穿透、插件安装/回滚、RPC、sidecar 监管。业务逻辑放插件或 sidecar，不要继续往宿主堆插件专属命令。
- 外部插件 UI 必须跑在独立 webview；不要把下载插件的 React 渲染进桌宠 webview，也不要直接暴露 Tauri 命令。
- 清单 v1 的 `sidecar.lifecycle`：`window` 为默认，`pet` 表示随桌宠常驻；目前只有 `source=official` 的包允许 `pet`。
- sidecar 监管：Job Object `KILL_ON_JOB_CLOSE`、stdin 令牌、HTTP 健康检查 `X-Token`、`shutdown` 优雅退出、10 秒宽限。不要绕过这些直接 kill。
- 待办写入只走 `noticehub.application.tasks.apply_task_action`；状态是 `candidate/open/done/dismissed/expired`，`today/week/later` 只是截止时间视图。
- 迁移是一次性切换：确认词 `MIGRATE`，预检要求 8765/8766 空闲，冷快照 → active 副本 → 计数/媒体校验 → 指针切换。不要直接复制运行中的 SQLite/WAL，也不要写旧库。
- 插件 active 数据在 `%APPDATA%\com.desktopcompanion.pet\plugins\com.desktopcompanion.todo\`；旧安装在 `C:\Users\34292\AppData\Local\Programs\notice-hub-v1.1.0`，保持冻结用于回滚。
- 仅支持 Windows 10/11 x64 + WebView2；桌宠的透明窗、DPI、屏幕边缘行为都以实际 exe 为准。

## 数据与安全

- 插件包只放代码，绝不放用户数据；迁移只在本机复制。
- 密钥只在旧安装 `.env` 或 AppData；不要写日志、提交、issue 或报告。文档与 issue 里不出现令牌、群号明文、原始消息。
- 替换生产 exe 必须先备份并校验哈希；未经明确要求不要覆盖 `成果/桌宠/desktop-companion-coach-ai.exe`。
- 不删 `nh-tmp/legacy-frozen/`、当前生产 exe/回退备份、报告引用的证据图、当前/上一版插件包。

## 已知坑

- 插件窗口白屏：同步 Tauri command 在 WebView2 的 IPC 回调里创建 `WebviewWindow`，会把新控制器留成顶层 `about:blank`，窗口只有空 WRY 壳。`plugin_open_window` 必须保持 async + `spawn_blocking`；`plugin_host::schedule_ready_check` 会检查 `Chrome_RenderWidgetHostHWND` 并在 1.5 秒后销毁重建一次（日志 `%LOCALAPPDATA%\com.desktopcompanion.pet\plugin-window.log`）。不要改回同步命令或删 watchdog。
- sidecar 以 `python.exe` 启动时必须设置 `CREATE_NO_WINDOW`（`plugin_sidecar.rs` 的 `creation_flags`），否则桌宠启动或点击待办会弹终端窗口；不要去掉这个标志。
- 插件窗口最小化再恢复会黑屏，是 WebView2 合成表面问题；宿主在 `lib.rs` 的 `minimized_plugin_windows` 恢复到非零尺寸时 `reload()` 一次，不要删。兜底可按 F5。
- 桌宠运行时会锁住 `target/debug/desktop-companion.exe`；重新编译前先退出桌宠（托盘退出）。
- 官方目录在 debug 下优先读源码 `desktop-companion/official/`；`tauri build` 会把 `official/` 复制到 `target/debug/official`，改包后若看到旧列表先确认读的是源码目录。
- 装新包/重装前先停侧车并关窗口；Windows 会锁住 `versions/<v>/bin` 下的 exe，硬替换会失败。安装器已先 staging 再停旧进程，但手工脚本仍要遵守。
- 开发签名公钥只编译进 debug；release 未设 `PET_SIGNING_PUBLIC_KEY` 时所有官方包都会显示未验证，这是预期不是 bug。
- NapCat/QQ 要用 `nh-tmp/restart-qq-napcat.ps1` 的 `napimain.exe` + `napiloader.dll` + `nativeLoader.cjs` 方式启动；不要用旧 Python 服务恢复 QQ。
- 钉钉读取器首次密钥扫描约 2 分钟，WAL 首次回放几百帧；日志短时间不动不一定是卡死。
- 迁移已应用后 8765 由 collector 持有，`migration.status` 的 `legacyStopped` 不能只看 8765；preflight 会报 `applied`。
- `Get-NetTCPConnection` 偶尔看不到监听；以 HTTP 健康检查、实际事件和进程归属为准。
- `node_modules`、`target`、`_vendor` 很大，不要整目录扫描或全文搜索。

## 文档与治理

- 根目录是只管文档与配置的 git 仓库；`desktop-companion/`、`notice-hub-source/` 和两个插件仓库各自独立提交，不进根仓库。
- 开工前先读 `GLOSSARY.md`，并看 `.project-to-act/docs/adr/` 里与本次改动相关的决策；与 ADR 冲突时明确指出，不要默默推翻。
- 待做事项与进度统一由 `.project-to-act/PROJECT_PROGRESS.md` 维护（原先的 `.scratch/` 本地 issue 已退场）；完成以 git 提交为准。
- 当前状态、版本与验收以 `.project-to-act/` 五份台账为准（`PROJECT_OVERVIEW.md` 先读；详细文档在 `.project-to-act/docs/`，索引见其 `README.md`）。
- 设计依据：`desktop-companion/docs/designs/plugin-architecture.md`、`concepts_brief.md`；评审结论：`review/consolidated_review_report.md`、`review/b1-b9-recheck.md`。
- 最新真实迁移/采集证据：`desktop-companion/spikes/P4A-REAL-3-REPORT.md`。
- 文档分工：决策 → `.project-to-act/docs/adr/`；术语 → `GLOSSARY.md`；任务与当前状态 → `.project-to-act/PROJECT_*.md`；跨项目方案稿与设计依据 → `.project-to-act/docs/designs/`；桌宠正式设计 → `desktop-companion/docs/designs/`；设计稿 → `原型/`；历史材料 → `_archive/`。
