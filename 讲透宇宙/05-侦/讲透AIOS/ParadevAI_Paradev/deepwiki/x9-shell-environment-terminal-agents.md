<!-- source: DeepWiki mcp.deepwiki.com · repo ParadevAI/Paradev · extra page Shell Environment & Terminal Agents · fetched 2026-11-16 -->

# Shell Environment & Terminal Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/docs/EXTERNAL_FILES.md](apps/desktop/docs/EXTERNAL_FILES.md)
- [apps/desktop/src/lib/trpc/routers/notifications.ts](apps/desktop/src/lib/trpc/routers/notifications.ts)
- [apps/desktop/src/main/lib/app-environment.ts](apps/desktop/src/main/lib/app-environment.ts)
- [apps/desktop/src/main/lib/notifications/map-event-type.ts](apps/desktop/src/main/lib/notifications/map-event-type.ts)
- [apps/desktop/src/main/lib/notifications/notification-manager.test.ts](apps/desktop/src/main/lib/notifications/notification-manager.test.ts)
- [apps/desktop/src/main/lib/notifications/notification-manager.ts](apps/desktop/src/main/lib/notifications/notification-manager.ts)
- [apps/desktop/src/main/lib/notifications/resolve-pane-id.test.ts](apps/desktop/src/main/lib/notifications/resolve-pane-id.test.ts)
- [apps/desktop/src/main/lib/notifications/resolve-pane-id.ts](apps/desktop/src/main/lib/notifications/resolve-pane-id.ts)
- [apps/desktop/src/main/lib/notifications/server.test.ts](apps/desktop/src/main/lib/notifications/server.test.ts)
- [apps/desktop/src/main/lib/notifications/server.ts](apps/desktop/src/main/lib/notifications/server.ts)
- [apps/desktop/src/main/lib/terminal/env.test.ts](apps/desktop/src/main/lib/terminal/env.test.ts)
- [apps/desktop/src/main/lib/terminal/env.ts](apps/desktop/src/main/lib/terminal/env.ts)
- [apps/desktop/src/renderer/stores/index.ts](apps/desktop/src/renderer/stores/index.ts)
- [apps/desktop/src/renderer/stores/tabs/useAgentHookListener.ts](apps/desktop/src/renderer/stores/tabs/useAgentHookListener.ts)
- [apps/desktop/src/renderer/stores/tabs/utils/resolve-notification-target.test.ts](apps/desktop/src/renderer/stores/tabs/utils/resolve-notification-target.test.ts)
- [apps/desktop/src/renderer/stores/tabs/utils/resolve-notification-target.ts](apps/desktop/src/renderer/stores/tabs/utils/resolve-notification-target.ts)
- [apps/desktop/src/shared/notification-types.ts](apps/desktop/src/shared/notification-types.ts)
- [apps/docs/content/docs/supported-agents.mdx](apps/docs/content/docs/supported-agents.mdx)
- [packages/agent-setup/src/agent-setup-targets.ts](packages/agent-setup/src/agent-setup-targets.ts)
- [packages/agent-setup/src/agent-setup.ts](packages/agent-setup/src/agent-setup.ts)
- [packages/agent-setup/src/agent-wrappers-agy.test.ts](packages/agent-setup/src/agent-wrappers-agy.test.ts)
- [packages/agent-setup/src/agent-wrappers-agy.ts](packages/agent-setup/src/agent-wrappers-agy.ts)
- [packages/agent-setup/src/agent-wrappers-amp.ts](packages/agent-setup/src/agent-wrappers-amp.ts)
- [packages/agent-setup/src/agent-wrappers-claude-codex-opencode.ts](packages/agent-setup/src/agent-wrappers-claude-codex-opencode.ts)
- [packages/agent-setup/src/agent-wrappers-common.ts](packages/agent-setup/src/agent-wrappers-common.ts)
- [packages/agent-setup/src/agent-wrappers-copilot.ts](packages/agent-setup/src/agent-wrappers-copilot.ts)
- [packages/agent-setup/src/agent-wrappers-cursor.ts](packages/agent-setup/src/agent-wrappers-cursor.ts)
- [packages/agent-setup/src/agent-wrappers-droid.ts](packages/agent-setup/src/agent-wrappers-droid.ts)
- [packages/agent-setup/src/agent-wrappers-gemini.ts](packages/agent-setup/src/agent-wrappers-gemini.ts)
- [packages/agent-setup/src/agent-wrappers-grok.ts](packages/agent-setup/src/agent-wrappers-grok.ts)
- [packages/agent-setup/src/agent-wrappers-kimi.ts](packages/agent-setup/src/agent-wrappers-kimi.ts)
- [packages/agent-setup/src/agent-wrappers-mastra.ts](packages/agent-setup/src/agent-wrappers-mastra.ts)
- [packages/agent-setup/src/agent-wrappers-omp.ts](packages/agent-setup/src/agent-wrappers-omp.ts)
- [packages/agent-setup/src/agent-wrappers-pi.ts](packages/agent-setup/src/agent-wrappers-pi.ts)
- [packages/agent-setup/src/agent-wrappers-vibe.ts](packages/agent-setup/src/agent-wrappers-vibe.ts)
- [packages/agent-setup/src/agent-wrappers.test.ts](packages/agent-setup/src/agent-wrappers.test.ts)
- [packages/agent-setup/src/agent-wrappers.ts](packages/agent-setup/src/agent-wrappers.ts)
- [packages/agent-setup/src/codex-working-status.test.ts](packages/agent-setup/src/codex-working-status.test.ts)
- [packages/agent-setup/src/notify-hook.test.ts](packages/agent-setup/src/notify-hook.test.ts)
- [packages/agent-setup/src/notify-hook.ts](packages/agent-setup/src/notify-hook.ts)
- [packages/agent-setup/src/paths.ts](packages/agent-setup/src/paths.ts)
- [packages/agent-setup/templates/codex-wrapper-exec.template.sh](packages/agent-setup/templates/codex-wrapper-exec.template.sh)
- [packages/agent-setup/templates/copilot-hook.template.sh](packages/agent-setup/templates/copilot-hook.template.sh)
- [packages/agent-setup/templates/cursor-hook.template.sh](packages/agent-setup/templates/cursor-hook.template.sh)
- [packages/agent-setup/templates/gemini-hook.template.sh](packages/agent-setup/templates/gemini-hook.template.sh)
- [packages/agent-setup/templates/notify-hook.template.sh](packages/agent-setup/templates/notify-hook.template.sh)
- [packages/agent-setup/templates/opencode-plugin.template.js](packages/agent-setup/templates/opencode-plugin.template.js)
- [packages/agent-setup/templates/opencode-tui-plugin.template.js](packages/agent-setup/templates/opencode-tui-plugin.template.js)
- [packages/host-service/src/daemon/manifest.test.ts](packages/host-service/src/daemon/manifest.test.ts)
- [packages/host-service/src/daemon/manifest.ts](packages/host-service/src/daemon/manifest.ts)
- [packages/host-service/src/terminal/clean-shell-env.test.ts](packages/host-service/src/terminal/clean-shell-env.test.ts)
- [packages/host-service/src/terminal/clean-shell-env.ts](packages/host-service/src/terminal/clean-shell-env.ts)
- [packages/host-service/src/terminal/env.sandbox.test.ts](packages/host-service/src/terminal/env.sandbox.test.ts)
- [packages/host-service/src/terminal/env.test.ts](packages/host-service/src/terminal/env.test.ts)
- [packages/host-service/src/terminal/env.ts](packages/host-service/src/terminal/env.ts)
- [packages/host-service/src/terminal/shell-launch.ts](packages/host-service/src/terminal/shell-launch.ts)
- [packages/host-service/src/terminal/user-shell.ts](packages/host-service/src/terminal/user-shell.ts)
- [packages/host-service/src/trpc/error-diagnostics.ts](packages/host-service/src/trpc/error-diagnostics.ts)
- [packages/host-service/src/trpc/router/git/utils/spawn-failure-diagnostics.test.ts](packages/host-service/src/trpc/router/git/utils/spawn-failure-diagnostics.test.ts)
- [packages/host-service/src/trpc/router/git/utils/spawn-failure-diagnostics.ts](packages/host-service/src/trpc/router/git/utils/spawn-failure-diagnostics.ts)
- [packages/host-service/test/integration/terminal.integration.test.ts](packages/host-service/test/integration/terminal.integration.test.ts)
- [packages/pty-daemon/src/process-tree.test.ts](packages/pty-daemon/src/process-tree.test.ts)
- [packages/pty-daemon/src/process-tree.ts](packages/pty-daemon/src/process-tree.ts)
- [packages/shared/src/terminal-wheel-handler/terminal-wheel-handler.ts](packages/shared/src/terminal-wheel-handler/terminal-wheel-handler.ts)
- [plans/20260709-term-program-vscode-migration.md](plans/20260709-term-program-vscode-migration.md)
- [plans/agent-hook-url-frozen-port.md](plans/agent-hook-url-frozen-port.md)

</details>



This page details section 3.2.3, **Shell Environment & Terminal Agents**. It covers login-shell environment capture, clean shell environment creation, `TERM_PROGRAM` handling, terminal agent bindings, agent wrapper scripts, and notification hooks.

---

## Purpose and Scope

The terminal subsystem in Paradev operates inside isolated worktrees managed by the local `host-service` daemon. To provide users with a fully-configured terminal experience identical to their native login shell—while preventing environment pollution, secret leaks, and conflicting global states—the subsystem performs:
1. **Asynchronous Login-Shell Environment Probing**: Capturing the user's login environment safely without blocking server startup [packages/host-service/src/terminal/env.ts]().
2. **Strict Environment Sanitization**: Stripping application secrets, Node/Electron runtime variables, and build-time keys from terminal sessions [packages/host-service/src/terminal/env.test.ts]().
3. **Terminal Program Identification (`TERM_PROGRAM`)**: Ensuring agents and subprocesses correctly identify the runtime container [plans/20260709-term-program-vscode-migration.md]().
4. **Terminal Agent Bindings & Wrappers**: Generating environment-scoped binary wrappers (`amp`, `claude`, `codex`, `droid`, `opencode`) under `~/.superset[-{workspace}]/bin` [apps/desktop/docs/EXTERNAL_FILES.md]().
5. **Notification Hooks**: Intercepting agent lifecycle events (`Start`, `Stop`, `PermissionRequest`, `Failed`) via localized shell scripts and plugins, routing them through local HTTP notification servers to update UI pane indicators [apps/desktop/src/main/lib/notifications/server.ts]().

---

## 1. Login-Shell Environment Capture & Clean Shell Env

Rather than inheriting `process.env` directly from the Electron desktop app or the raw `host-service` daemon, terminal sessions are seeded from a preserved shell snapshot resolved at startup.

### Implementation Details

* **Background Resolution**: To prevent slow login shells (e.g., heavy `zsh` initialization scripts with `gitstatus` or `powerlevel10k`) from blocking server availability, `host-service` starts shell environment resolution asynchronously (`startTerminalBaseEnvResolution`) [packages/host-service/src/terminal/env.ts](). PTY creation awaits `waitForTerminalBaseEnv()`, ensuring terminals receive the snapshot without delaying HTTP server binding [packages/host-service/src/terminal/env.ts]().
* **Minimal Bootstrap Environment**: The probe spawns a clean shell using `buildMinimalEnv()` with a strict allowlist (`SHELL_BOOTSTRAP_KEYS`) containing essential variables (`PATH`, `HOME`, `USER`, `SHELL`, `TERM`, `LANG`, `LC_ALL`, `SSH_AUTH_SOCK`, proxy settings, and system certificate paths) [packages/host-service/src/terminal/clean-shell-env.ts]().
* **Runtime Stripping**: `stripTerminalRuntimeEnv()` purges sensitive host-service tokens, development runners, Node/Electron control keys (`ELECTRON_RUN_AS_NODE`), refresh tokens, and build-time prefixes (`VITE_*`, `HOST_*`) before the snapshot reaches any PTY session [packages/host-service/src/terminal/env.test.ts]().

```
+---------------------------------------+
|  Host-Service Startup (serve.ts)      |
+---------------------------------------+
                   |
                   v
+---------------------------------------+
| startTerminalBaseEnvResolution()      | ---> Non-blocking async spawn
+---------------------------------------+      (executes: login shell -i -l -c)
                   |
                   v
+---------------------------------------+
| buildMinimalEnv() & parseEnvOutput()  | ---> Filters via SHELL_BOOTSTRAP_KEYS
+---------------------------------------+
                   |
                   v
+---------------------------------------+
| stripTerminalRuntimeEnv()             | ---> Strips secrets & runtime flags
+---------------------------------------+
                   |
                   v
+---------------------------------------+
| PTY Creation: waitForTerminalBaseEnv()| ---> Seeds Terminal Session Environment
+---------------------------------------+
```

Sources:
- `packages/host-service/src/terminal/env.ts`
- `packages/host-service/src/terminal/clean-shell-env.ts`
- `packages/host-service/src/terminal/env.test.ts`

---

## 2. TERM_PROGRAM Handling

Subprocesses and AI coding agents inside Paradev terminals inspect `TERM_PROGRAM` and related identity environment variables to adjust their output formatting, interactive prompts, and integration hooks.

* **Identity Mapping**: Constants defined in `@superset/shared/constants` (`TERMINAL_IDENTITY_ENV_KEYS`) regulate how terminals present themselves to underlying CLI tooling [packages/host-service/src/terminal/env.ts]().
* **Platform Adaptations**: On macOS, path augmentation (`augmentPathForMacOS`) guarantees standard binary directories (`/opt/homebrew/bin`, `/usr/local/bin`) are present regardless of GUI launcher inheritance limitations [packages/host-service/src/terminal/clean-shell-env.ts]().

Sources:
- `packages/host-service/src/terminal/env.ts`
- `packages/host-service/src/terminal/clean-shell-env.ts`
- `plans/20260709-term-program-vscode-migration.md`

---

## 3. Terminal Agent Bindings & Wrappers

To integrate AI coding assistants seamlessly into user terminals without forcing global edits, Paradev generates environment-scoped wrapper scripts and hook configurations inside workspace-specific directories (`~/.superset[-{workspace}]/`) [apps/desktop/docs/EXTERNAL_FILES.md]().

### External File Layout

| Path / File | Purpose |
| :--- | :--- |
| `~/.superset[-{workspace}]/bin/amp` | Wrapper for Amp CLI preserving terminal context [apps/desktop/docs/EXTERNAL_FILES.md]() |
| `~/.superset[-{workspace}]/bin/claude` | Wrapper for Claude Code CLI injecting notification hooks [apps/desktop/docs/EXTERNAL_FILES.md]() |
| `~/.superset[-{workspace}]/bin/codex` | Wrapper for Codex CLI enabling native hooks and session logging [apps/desktop/docs/EXTERNAL_FILES.md]() |
| `~/.superset[-{workspace}]/bin/droid` | Wrapper for Factory Droid CLI preserving hook integration [apps/desktop/docs/EXTERNAL_FILES.md]() |
| `~/.superset[-{workspace}]/bin/opencode` | Wrapper for OpenCode CLI setting `OPENCODE_CONFIG_DIR` [apps/desktop/docs/EXTERNAL_FILES.md]() |
| `~/.superset[-{workspace}]/hooks/notify.sh` | Core notification shell script invoked by agents [apps/desktop/docs/EXTERNAL_FILES.md]() |

* **PATH Integration**: Shell integration scripts (`init.zsh` and `init.bash`) prepend `~/.superset[-{workspace}]/bin` to `PATH` non-destructively during interactive startup [apps/desktop/docs/EXTERNAL_FILES.md]().
* **Global Settings Merging**: For tools that require global user configuration files (such as Claude Code's `~/.claude/settings.json` or Codex's `~/.codex/hooks.json`), Paradev merges managed hook definitions while preserving user-defined entries [packages/agent-setup/src/agent-wrappers-claude-codex-opencode.ts]().

Sources:
- `apps/desktop/docs/EXTERNAL_FILES.md`
- `packages/agent-setup/src/agent-wrappers-claude-codex-opencode.ts`
- `packages/agent-setup/src/agent-wrappers.test.ts`

---

## 4. Agent Wrappers & Notification Hooks

Agent activity (such as starting a turn, requesting file permissions, asking questions, or completing execution) is communicated back to the desktop application via local HTTP webhook notifications.

### Data Flow & Execution Sequence

```
+-----------------------------------+
| AI Coding Agent (e.g. Claude Code)|
+-----------------------------------+
                  |
                  | Triggers Lifecycle Event (Stop / PermissionRequest / Start)
                  v
+-----------------------------------+
| ~/.superset/hooks/notify.sh       | ---> Formats JSON payload with session & pane metadata
+-----------------------------------+
                  |
                  | HTTP GET /hook/complete?eventType=...&paneId=...
                  v
+-----------------------------------+
| apps/desktop/src/main/lib/        |
| notifications/server.ts           | ---> Validates environment & protocol version
+-----------------------------------+
                  |
                  | Emits via notificationsEmitter
                  v
+-----------------------------------+
| apps/desktop/src/lib/trpc/        |
| routers/notifications.ts          | ---> Broadcasts via tRPC subscription (useSubscription)
+-----------------------------------+
                  |
                  | Received by Renderer Hook Listener
                  v
+-----------------------------------+
| useAgentHookListener.ts           | ---> Updates pane status indicators ("working",
+-----------------------------------+      "permission", "review", "idle")
```

### Key Functions and Modules

* **Notification Server (`server.ts`)**: An Express-based local hook server listening for GET/POST requests at `/hook/complete` [apps/desktop/src/main/lib/notifications/server.ts](). It validates client environments (`SERVER_ENV`), checks hook protocol versions (`HOOK_PROTOCOL_VERSION`), and maps raw events via `mapEventType()` [apps/desktop/src/main/lib/notifications/server.ts]().
* **Event Mapping (`map-event-type.ts`)**: Normalizes disparate tool hooks (e.g., Claude's `SessionStart`/`Stop`, Codex's `session_start`/`stop`, and Gemini's `BeforeAgent`/`AfterAgent`) into unified Superset lifecycle states (`Start`, `Stop`, `PermissionRequest`) [apps/desktop/src/main/lib/notifications/server.test.ts]().
* **Renderer Integration (`useAgentHookListener.ts`)**: A React hook utilizing tRPC subscriptions (`electronTrpc.notifications.subscribe`) to listen for lifecycle broadcasts and update the Mosaic/Tabs Zustand store (`useTabsStore`) status indicators for each terminal pane [apps/desktop/src/renderer/stores/tabs/useAgentHookListener.ts]().

Sources:
- `apps/desktop/src/main/lib/notifications/server.ts`
- `apps/desktop/src/main/lib/notifications/server.test.ts`
- `apps/desktop/src/lib/trpc/routers/notifications.ts`
- `apps/desktop/src/renderer/stores/tabs/useAgentHookListener.ts`

---

