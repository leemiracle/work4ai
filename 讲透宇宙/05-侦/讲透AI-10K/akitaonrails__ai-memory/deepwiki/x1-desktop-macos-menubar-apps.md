<!-- source: DeepWiki mcp.deepwiki.com · repo akitaonrails/ai-memory · extra page Desktop & macOS Menubar Apps · fetched 2026-11-19 -->

# Desktop & macOS Menubar Apps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companions/ai-memory-macos/README.md](companions/ai-memory-macos/README.md)
- [companions/ai-memory-macos/Sources/AIMemoryMenu/AppModel.swift](companions/ai-memory-macos/Sources/AIMemoryMenu/AppModel.swift)
- [companions/ai-memory-macos/Sources/AIMemoryMenu/MenuBarView.swift](companions/ai-memory-macos/Sources/AIMemoryMenu/MenuBarView.swift)
- [companions/ai-memory-macos/Sources/AIMemoryMenu/SettingsView.swift](companions/ai-memory-macos/Sources/AIMemoryMenu/SettingsView.swift)
- [companions/ai-memory-macos/Sources/AIMemoryMenuCore/LaunchdController.swift](companions/ai-memory-macos/Sources/AIMemoryMenuCore/LaunchdController.swift)
- [companions/ai-memory-macos/Sources/AIMemoryMenuCore/ProcessRunner.swift](companions/ai-memory-macos/Sources/AIMemoryMenuCore/ProcessRunner.swift)
- [companions/ai-memory-macos/Sources/AIMemoryMenuCore/ServerLog.swift](companions/ai-memory-macos/Sources/AIMemoryMenuCore/ServerLog.swift)
- [companions/ai-memory-macos/Sources/AIMemoryMenuCore/TokenStore.swift](companions/ai-memory-macos/Sources/AIMemoryMenuCore/TokenStore.swift)
- [companions/ai-memory-macos/Tests/AIMemoryMenuTests/DataDirTokenTests.swift](companions/ai-memory-macos/Tests/AIMemoryMenuTests/DataDirTokenTests.swift)
- [companions/ai-memory-macos/Tests/AIMemoryMenuTests/LaunchdControllerTests.swift](companions/ai-memory-macos/Tests/AIMemoryMenuTests/LaunchdControllerTests.swift)
- [companions/ai-memory-macos/Tests/AIMemoryMenuTests/ProcessRunnerTests.swift](companions/ai-memory-macos/Tests/AIMemoryMenuTests/ProcessRunnerTests.swift)
- [companions/ai-memory-macos/Tests/AIMemoryMenuTests/ServerLogTests.swift](companions/ai-memory-macos/Tests/AIMemoryMenuTests/ServerLogTests.swift)
- [docs/design-message-decisions.md](docs/design-message-decisions.md)
- [docs/desktop/antigravity.md](docs/desktop/antigravity.md)
- [docs/desktop/capture-and-dedup.md](docs/desktop/capture-and-dedup.md)
- [docs/desktop/chatgpt-desktop.md](docs/desktop/chatgpt-desktop.md)
- [docs/desktop/claude-desktop.md](docs/desktop/claude-desktop.md)
- [docs/desktop/codex-desktop.md](docs/desktop/codex-desktop.md)
- [docs/desktop/cursor.md](docs/desktop/cursor.md)
- [docs/desktop/desktop-landscape.md](docs/desktop/desktop-landscape.md)
- [docs/desktop/extensions.md](docs/desktop/extensions.md)
- [docs/desktop/grok-desktop.md](docs/desktop/grok-desktop.md)
- [docs/desktop/installer-and-coexistence.md](docs/desktop/installer-and-coexistence.md)
- [docs/desktop/plan.md](docs/desktop/plan.md)
- [docs/desktop/verification-2026-10.md](docs/desktop/verification-2026-10.md)
- [docs/desktop/zed.md](docs/desktop/zed.md)
- [docs/macos.md](docs/macos.md)
- [docs/prior-art-implementation-findings.md](docs/prior-art-implementation-findings.md)

</details>



### Purpose & Scope

This leaf page details the desktop companion architectures and multi-harness integration research for `ai-memory`. It covers two principal companion implementations: the Tauri-v2-based cross-platform desktop wrapper (`companions/ai-memory-desktop`) and the Swift-based native macOS menu bar accessory app (`companions/ai-memory-macos`). Additionally, it outlines the desktop harness research, capture topology, and session deduplication strategies derived from RFC #878 and associated analysis documents under `docs/desktop/`.

Sources: [docs/desktop/plan.md:1-129](), [companions/ai-memory-macos/README.md:1-65]()

---

## 1. Tauri Desktop Companion App

The Tauri v2-based desktop companion (`companions/ai-memory-desktop`) provides a cross-platform desktop interface for managing the `ai-memory` daemon without requiring manual CLI operations. 

### Architecture & Components

- **Configuration (`tauri.conf.json`)**: Defines window bindings, CSP restrictions, application identifiers, and Tauri capabilities.
- **Rust Core (`src/lib.rs`)**: Manages lifecycle initialization, inter-process communication (IPC) commands exposed to the web frontend, and server process supervision.
- **Frontend UI (`ui/` assets)**: Bundles static HTML/JS assets or loads the server's local `/web` endpoint (`ai-memory setup --web`) directly within the native window container.
- **Workflows (`.github/workflows/desktop.yml`)**: Automates cross-compilation, asset bundling, code signing placeholders, and release packaging for macOS, Windows, and Linux targets.

The Tauri app enforces server coexistence rules: it checks for an existing active loopback instance (`127.0.0.1:49374`), handles launcher path stability, respects `server_profiles` inheritance, and avoids stomping system `PATH` entries.

Sources: [docs/desktop/plan.md:119-129]()

---

## 2. Swift macOS Menu Bar App

The Swift-based macOS companion (`companions/ai-memory-macos`) is a self-contained accessory application (`.app` bundle) that resides exclusively in the macOS menu bar (without a Dock icon). It packages the compiled `ai-memory` runtime binary, bundles default lifecycle hook configurations, and manages the user's `launchd` service (`com.github.akitaonrails.ai-memory`).

### Core Classes & Implementation

- **`AppModel` (`AppModel.swift`)**: An `@Observable` main-actor class that maintains runtime state, polls server health, tracks `launchd` status (`LaunchdState`), and exposes properties (`headlineVersion`, `statisticLines`) to SwiftUI views [companions/ai-memory-macos/Sources/AIMemoryMenu/AppModel.swift:1-41]().
- **`LaunchdController`**: Manages template rendering, plist writing into `~/Library/LaunchAgents/`, and bootstrap/bootout lifecycle operations via `launchctl` [companions/ai-memory-macos/Sources/AIMemoryMenu/AppModel.swift:142-188]().
- **`TokenStore`**: Protocol implemented by `KeychainTokenStore` for secure storage of API bearer credentials, supplemented by `DataDirToken` for file-backed tokens in the user data directory [companions/ai-memory-macos/Sources/AIMemoryMenu/AppModel.swift:22-39]().
- **`ServerLog` & `StartFailure` (`ServerLog.swift`)**: Tails `~/Library/Logs/ai-memory/stderr.log` (bounded by `maxBytes`) to extract the exact stack trace or error message when daemon startup fails, preventing blind red status indicators [companions/ai-memory-macos/Sources/AIMemoryMenuCore/ServerLog.swift:1-55]().

```mermaid
title "Swift Menu Bar App Health & Launchd Architecture"
graph TD
    subgraph "UI Space"
        AM[AppModel.swift] -->|polls| HC[HealthClient]
        AM -->|queries state| LC[LaunchdController]
    end
    subgraph "Filesystem & Daemon Space"
        LC -->|writes plist| LA["~/Library/LaunchAgents/com.github.akitaonrails.ai-memory.plist"]
        LC -->|executes| BIN["ai-memory binary"]
        BIN -->|writes stderr| SL["~/Library/Logs/ai-memory/stderr.log"]
        AM -->|reads tail via ServerLog.swift| SL
    end
    subgraph "Security"
        AM -->|reads token| TS[KeychainTokenStore / DataDirToken]
    end
```

Sources: [companions/ai-memory-macos/README.md:1-65](), [companions/ai-memory-macos/Sources/AIMemoryMenu/AppModel.swift:1-197](), [companions/ai-memory-macos/Sources/AIMemoryMenuCore/ServerLog.swift:1-55]()

---

## 3. Desktop Harness Research & Capture Plans

Research documented in `docs/desktop/` (reconciling RFC #878) investigates how various desktop coding assistants and IDEs integrate with local event streams and MCP endpoints [docs/desktop/plan.md:1-129]().

### Ecosystem Capture Matrix

| Desktop Surface | Hook Support | Local Transcript / Store | Capture Integration Path |
|---|---|---|---|
| **Claude Desktop (Code Tab)** | Yes (via `~/.claude/settings.json`) | `~/.claude/projects/<cwd>/<uuid>.jsonl` | Zero code; runs underlying Claude Code hooks directly [docs/desktop/desktop-landscape.md:9-10]() |
| **Codex Desktop** | Yes (`~/.codex/hooks.json`) | `~/.codex/sessions/**/rollout-*.jsonl` | `codex app-server` fires trusted hooks automatically [docs/desktop/desktop-landscape.md:10-11]() |
| **Antigravity IDE / CLI** | Yes (`.agents/hooks.json`) | `~/.gemini/antigravity-ide/brain/<id>/` | Maps `PreInvocation`/`PostInvocation`/`Stop` to `/hook` observations [docs/desktop/plan.md:60-64]() |
| **Cursor** | Yes (`~/.cursor/hooks.json` + Claude fallback) | `~/.cursor/projects/<slug>/agent-transcripts/` | Native hooks and automated Claude hook imports [docs/desktop/cursor.md:23-50]() |
| **Claude Desktop (Chat Tab)** | None | Cloud only | Model-discretion explicit MCP tools (`memory_capture_conversation`) [docs/desktop/desktop-landscape.md:9-12]() |

```mermaid
title "Desktop Harness Event Routing to Code Entity Space"
graph TD
    subgraph "Natural Language & Desktop Space"
        CD[Claude Desktop Code Tab]
        CX[Codex Desktop App]
        AG[Antigravity IDE]
        CR[Cursor Composer]
    end

    subgraph "Code Entity Space (ai-memory-hooks / core)"
        CD -->|reads settings.json| HookRouter[crates/ai-memory-hooks/src/router.rs]
        CX -->|codex app-server| HookCmd[crates/ai-memory-cli/src/commands/hook.rs]
        AG -->|workspace hooks| PayloadParser[crates/ai-memory-hooks/src/payload.rs]
        CR -->|claude-compatible import| Sanitizer[ai_memory_core::sanitize]
        
        HookRouter -->|POST /hook| StoreWriter[crates/ai-memory-store/src/ops.rs]
        HookCmd -->|POST /hook| StoreWriter
        PayloadParser -->|POST /hook| StoreWriter
        Sanitizer -->|POST /hook| StoreWriter
    end
```

Sources: [docs/desktop/plan.md:1-129](), [docs/desktop/capture-and-dedup.md:1-121](), [docs/desktop/desktop-landscape.md:1-17](), [docs/desktop/cursor.md:1-128]()

---

## 4. Session Identity & Deduplication

To prevent duplicate session proliferation across multiple surfaces sharing an underlying engine (such as the Claude CLI and Claude Desktop Code tab), `ai-memory` enforces strict session identity rules:

- **Surface Convergence**: Surface variants sharing an underlying session identifier (e.g., Claude Code CLI and Claude Desktop Code tab sharing the same CLI UUID) map to a single logical session using the unified composite key `(agent, session_id)` [docs/desktop/capture-and-dedup.md:118-121]().
- **Scratch Workspace Routing**: Folderless desktop sessions that generate ephemeral scratch directories (`~/.config/Claude/scratch-workspaces/...`) are aggregated or handled via designated project strategies to avoid fragmenting the wiki with excessive one-off project nodes [docs/desktop/capture-and-dedup.md:68-81]().
- **Sanitization Invariant**: Regardless of the originating desktop harness or transport mechanism (stdio, Streamable HTTP, or local file hook), all ingested observation payloads must pass through the sanitization layer before entering `/hook` or `/hook/batch` endpoints, guaranteeing that raw wiki or database bypasses never occur [docs/desktop/capture-and-dedup.md:1-7]().

Sources: [docs/desktop/capture-and-dedup.md:1-121]()

---

