# Consolidated Review Report

Target: `desktop-companion/docs/designs/plugin-architecture.md`
Date: 2026-11-20
Mode: Consolidated full review (Stages 5–9)
Reviewers: 10 independent runs across egm-zoom-out, egm-inventive-catalyst, egm-comprehension, egm-design, egm-structural, egm-style, egm-implementation-readiness, egm-codebase-details
Semantic split: FeatureRange 1–394; DetailedRange 395–580

## Executive summary

The direction is viable. The document is not implementation-ready. The blockers are not cosmetic: the plugin UI has no RPC data path, migration has no executor and contradicts itself on ordering, Tauri window labels and custom-protocol assumptions fail on the current version, and the packaging/test plan does not match the repository.

There are also scope findings. The review consistently recommends cutting v1 to: host core + independent webview + sidecar supervision + local zip install + todo board/migration + coach. Full management-surface React rewrite, store signing/revocation, GitHub link installation, iframe sandbox and installer journal are candidates to defer. Several of these conflict with confirmed decisions; they are listed under "Decisions needed" rather than silently removed.

## Blockers

### B1. RPC has no data path and no bound identity

Sources: Stage 5 #1, Stage 7 #1, Stage 8 #1, Stage 9 #1.

The RPC whitelist (`rpc.rs`, `pluginBridge`) covers settings/secret/notify/window/sidecar/log. The todo board needs tasks, media, QR, backup and logs; the coach needs snapshot, insights, send and templates. The design says the host proxies these calls but defines no method. Passing a pluginId into an iframe also does not prove the caller's identity; the panel currently lives in the `pet` window.

Action: add `sidecar.call(endpointId, params)`, routed only to the calling plugin's sidecar, with an endpoint allowlist, schema validation, 1 MB cap, 10 s timeout and per-plugin session token. Validate `event.source`. Do not expose a raw path or arbitrary URL proxy.

### B2. Migration has no executor, and its order is contradictory

Sources: Stage 6 #2, Stage 7 #2/#8, Stage 9 #2.

CUJ1 starts the new sidecar before migration. §5 installs then starts. §7 stops the old service, copies, switches and then starts. §4 says the old service blocks the new sidecar's ports. The old install has a launcher, tray, watchdog and scheduled task with no exit route. The host is forbidden from generic process killing.

Action: define one state machine and owner. Detect → preflight → ask the old launcher to exit → disable old self-start/watchdog and record the original state → verify PID gone and 8766 free → export both SQLite DBs and media → verify → atomic switch → start new sidecar → health check. Add a `legacy_restore` module. Do not start the new sidecar before migration.

### B3. Window labels, custom protocol and capabilities are wrong

Sources: Stage 9 #4/#5.

Tauri window labels allow only alphanumerics, `-`, `/`, `:` and `_`. `plugin-<id>` with `com.desktopcompanion.todo` contains dots and each plugin declares multiple windows, so labels collide and are invalid. On Windows the custom scheme is `http://plugin.localhost`, not `plugin:`. Permissions in `capabilities/default.json` apply to the whole `windows` list, so a second capability file is required for plugin windows.

Action: use an encoded label plus window ID (for example `plugin-<hash>-<windowId>`); use `http://plugin.localhost` in CSP and iframe `src`; create a separate `plugins.json` capability that allows only `plugin_rpc` and basic window commands. Wildcard labels are already supported; remove the "needs spike" note.

### B4. Packaging, Vite and Python entry points do not match the repository

Sources: Stage 9 #6/#7.

A root `todo-plugin.html` outputs `dist/todo-plugin.html`, not `dist/plugin-ui/todo`; shared chunks land in `dist/assets`, so copying only `plugin-ui/<id>` into the zip misses React and CSS. `main.py` requires a subcommand, so `main.py --sidecar` fails at parse time. The manifest expects `bin/noticehub-sidecar.exe`; PyInstaller one-folder outputs `bin/noticehub-sidecar/`. The existing spec loads `web_static` at import time, so disabling HTML routes without decoupling static resources raises `FileNotFoundError`.

Action: define Vite inputs/outputs and a package copy step that includes shared chunks; define the exact sidecar CLI (`sidecar` subcommand, data/log/port/control args, token via stdin); choose one-file vs one-folder and align the manifest; decouple static resource loading before disabling routes; add a `build-sidecars` script and CI step.

### B5. Management endpoint inventory is missing

Sources: Stage 7 #17, Stage 8 #2, Stage 9 #3.

"Keep and complete management JSON endpoints" covers `webapp.py` (~5,159 lines, 80+ routes) and 13 admin page files. There is no v1 endpoint table, and tunnel/pair/update/napcat-install/firewall routes are not removed. P4's exit criterion requires ten React pages before the platform can ship.

Action: create an allowlist table (endpoint, input, output, UI, test), reject everything else at the proxy, remove tunnel/pair/update routes from the sidecar, and split P4a (host/board/migration/status) from P4b (management parity). Decide whether P4b uses a React rewrite or embeds the retained old pages inside the plugin window.

### B6. Existing tests and build baseline will fail

Sources: Stage 9 #8/#18.

`NH/tests/test_routes.py:199-200` asserts GET=62 and POST=42; removing page routes breaks it. The plan claims "124 frontend tests stay green" while deleting/changing plugin tests. Rust tests are 45 passed. The test plan omits `api.test.ts`, `pluginRegistry.test.ts`, `shellApi.test.ts`, `hiddenEntries.test.ts`, and `python -m pytest NH/tests` from the workspace root fails import resolution.

Action: list every test file that must change, replace hard-coded counts with command exit codes, and specify cwd/env for Python tests.

### B7. Host data ownership contradicts itself

Sources: Stage 7 #3, Stage 9 #7.

L122 says the host does not read plugin data; L218/L368 says the host snapshots the data directory before update/rollback. Decide: the host may copy/rename an opaque directory without parsing it, or the plugin owns backup/restore through its own API. Write the boundary and failure behavior.

### B8. Security claims overpromise for sidecars

Sources: Stage 7 #4, Stage 8 #8, Stage 9 #13.

A sidecar runs as the current user and can read coach data, the old `.env`, the ZCode database and DPAPI blobs. DPAPI is user-scoped; per-plugin naming is accidental-access isolation, not a boundary. The old `/api/settings` also writes model keys to `.env` and the Chaoxing cookie to a file; the compatibility layer must intercept these writes. Secret injection is "stdin or env" in some sections and "stdin only" in others.

Action: split the promise into "UI isolation" and "sidecar has full user rights"; state it on the install page. Use stdin only. Intercept legacy secret writes. Update the goal wording.

### B9. Document consistency blockers

Sources: Stage 7 #5/#6/#7, Stage 9 #14/#15.

- Package size: 50 MB vs 40–80 MB Python sidecar. Set one measured threshold or split the download.
- Version axes: four are defined but only three listed. List `schemaVersion`, `engines.pet`, `engines.api`, `data.version`.
- Offline: the catalog is offline-browsable, but first installation needs a package. State it.
- Rollback: "rollback" means version rollback, update rollback and migration rollback with different data outcomes. Add one table (trigger, action, data retained, user-visible result).
- Manifest `manifest.rs` is listed as Create and Modify; remove the duplicate.
- Acceptance criteria such as "usable one by one", "model isolation" and "rollback drill passed" are not testable.

## Major findings

| ID | Finding | Source |
|---|---|---|
| M1 | Sandbox iframe is unproven; independent webview + `plugin_rpc` is the safer default. | Stage 5 #4, Stage 8 #5, Stage 9 #4 |
| M2 | Installer journal/host snapshots are package-manager complexity; staging + pointer + previous version is enough. | Stage 5 #5, Stage 8 #6 |
| M3 | Store signing/revocation serves no third-party publisher in v1; static catalog + SHA-256 + app signature is enough. | Stage 5 #3, Stage 8 #3 |
| M4 | GitHub link installation has no user in v1 and conflicts with pinned tags; local zip is enough. | Stage 5 #7, Stage 8 #4 |
| M5 | Full management React rewrite is the largest work item and not required by the boundary goal; embed retained pages or split to v1.5. | Stage 5 #2, Stage 8 #2 |
| M6 | Coach migration is ~5,831 Rust lines + ~2,115 frontend lines, not a simple move; error codes used by UI must be preserved. | Stage 9 #9 |
| M7 | Legacy data inventory is incomplete: snapshots, napcat, updates, hosting.json, chaoxing.cookie; 165 MB unverified. | Stage 9 #11 |
| M8 | Port/token facts are wrong: default host `0.0.0.0`, fixed OneBot 8765 for NapCat, empty token allowed on loopback. | Stage 9 #12 |
| M9 | DPAPI/ID/localStorage details: `ID_RE` rejects dotted IDs; `tabs.tsx` also uses localStorage; entropy/injection unresolved. | Stage 9 #13 |
| M10 | Settings/window contributions overlap: manifest settings window vs host-rendered form; define one. | Stage 7 #10, Stage 9 #14 |
| M11 | Acceptance criteria need assertions: counts equal, zero secrets in logs, snapshot within N seconds, endpoint tests. | Stage 9 #15 |
| M12 | P2 requires sidecar E2E but supervision is P3; P4/P5 are too large. Split into P2a/P2b, P4a/P4b, P5a/P5b. | Stage 9 #16 |
| M13 | Terminology: 群务台/notice-hub/noticehub/待办; AI 协作复盘/AI 复盘; 应用/桌宠/宿主. Add a glossary. | Stage 6 #1/#7, Stage 7 #24 |
| M14 | Document height: 11 alternatives and 129 file actions; keep a short alternatives table and move the file plan to an implementation doc. | Stage 5 #8, Stage 7 #23 |
| M15 | Rollback loses post-switch data; an append-only operation log could replay the delta, at the cost of a permanent log format. | Stage 5 #13 |
| M16 | Offline revocation: a revoked version can run indefinitely offline; add serial/expiry or an explicit "revocation unknown" state. | Stage 7 #13 |
| M17 | Sidecar teardown may kill NapCat/QQ or leave QQ closed; define job membership and teardown budget. | Stage 7 #14 |
| M18 | After freezing the old install, nothing starts the pet at login; collection stops silently after reboot. | Stage 7 #15 |
| M19 | Manual install hash proves integrity, not publisher identity; pin tag/commit and show author. | Stage 7 #16 |
| M20 | Permissions have no enforcement point; network allowlist vs `connect-src` vs host RPC is undefined. | Stage 7 #9 |
| M21 | Traceability is incomplete; Goal 3/1/6 have no CUJ; "each stage" is defined only in the brief. | Stage 7 #21 |

## Traceability matrix

| Action | Addresses | Document change |
|---|---|---|
| A1 Add `sidecar.call` + session token | B1 | §3 RPC table; §7/§8 data flow; tests |
| A2 Define migration state machine + `legacy_restore` | B2 | CUJ1/6; §7; implementation rows |
| A3 Fix labels, protocol, capability file | B3 | §3 UI; §5 windows; `capabilities` |
| A4 Fix Vite/PyInstaller/CLI | B4 | §5 package; implementation rows; build docs |
| A5 Endpoint allowlist + remove routes | B5 | §7 feature table; proxy rules |
| A6 Update test baseline | B6 | Verification Plan |
| A7 Define host data boundary | B7 | §1 responsibilities; installer |
| A8 Reframe sidecar security claims | B8 | Goals 5/9; §9; install page |
| A9 Fix size/axes/offline/rollback tables | B9 | Goals; NFR; §5/§6 |
| A10 Decide v1 scope: management UI, store, GitHub, iframe, journal | M1–M5 | Goals/Non-Goals; alternatives; stages |
| A11 Add glossary, data layout, acceptance matrix | M11/M13/M14 | New sections; tests |
| A12 Split phases and dependencies | M12 | §7 stages |
| A13 Add data inventory and port/token facts | M7/M8 | §7; migration |
| A14 Fix DPAPI/ID/localStorage migration | M9 | §7/§8; implementation rows |
| A15 Decide rollback delta vs accepted loss | M15 | CUJ6; migration |

## Decisions needed

1. **RPC data path:** add `sidecar.call` (recommended) or load official plugin UI same-origin from the sidecar's loopback page. Keeping both is not viable.
2. **Management UI:** full React rewrite (large, separate project) or embed the retained old pages inside the plugin window and replace incrementally. The latter still removes the browser entry and tray, but reuses old HTML.
3. **Store/GitHub link:** keep the confirmed official store + GitHub link + local file, or cut signing/revocation/GitHub resolution to reduce v1. The review recommends the smaller version; this reopens decision 5.
4. **UI transport:** independent webview + `plugin_rpc` as default; keep iframe only as an optional spike. The current design treats iframe as the main path.
5. **Installer journal/snapshots:** keep for crash consistency or cut to staging + pointer + previous version.
6. **Sidecar trust:** accept and document full-user-rights sidecars, or restrict v1 to UI-only third-party plugins and official sidecars only.
7. **Rollback data:** accept the confirmed loss of post-switch changes, or add an append-only operation log for replay.
8. **Package size:** set one measured threshold (for example 120 MB total) or split the sidecar download.

## Recommended next steps

1. Fix B1–B9 in the design document before writing production code.
2. Run the P0 spikes with explicit go/no-go: WebView2 isolation, sidecar lifecycle, SQLite backup. The review expects independent webview to be the likely outcome.
3. Split P4/P5 and add testable exit criteria.
4. Re-run Stage 9 after the revisions; do not treat this report as approval.
5. Only then start the host kernel and local zip installer.

## Raw reports

- `review/zoom_out_report.md`
- `review/comprehension_report.md`
- `review/critic_report.md`
- `review/intermediate_zoom_out_report.md`
- `review/implementation_readiness_report.md`
