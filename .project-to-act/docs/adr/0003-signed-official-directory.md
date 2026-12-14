# 官方商店扫描签名目录，而不是把包编进宿主

2026-11-27 起，商店扫描 `official/` 下的 zip 加同名 ed25519 `.sig`，验签通过才能作为官方插件一键安装；`lifecycle=pet` 还要求插件 id 在 `official-ids.txt` 白名单里且逐文件完整性校验通过。这样换包不用重编宿主。release 构建必须提供 `PET_SIGNING_PUBLIC_KEY`，否则所有官方包都显示未验证。

## Considered Options

- 编译期 `include_bytes!` 内嵌插件包：每次换包都要重编宿主，已经放弃，`src-tauri/resources/` 里的旧包只留作历史证据。
