# 01: 确定 release 签名密钥归属

**What to build:** 决定 release 用的 ed25519 私钥由谁保管、放在哪里，并让 release 构建带上对应的 `PET_SIGNING_PUBLIC_KEY`，使官方目录里的包在正式版里显示为已验证。

**Blocked by:** None (can start immediately)

**Status:** ready-for-human

- [ ] 私钥保管位置已定，且不在任何仓库里
- [ ] release 构建注入公钥后，商店里的官方插件显示已验证
- [ ] 用 release 私钥重签 official/ 下的现有包
