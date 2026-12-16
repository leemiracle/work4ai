# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [README.md](README.md)
- [apps/copilot/plugin.json](apps/copilot/plugin.json)
- [apps/dsh-plugin/package.json](apps/dsh-plugin/package.json)
- [apps/hook/.claude-plugin/plugin.json](apps/hook/.claude-plugin/plugin.json)
- [apps/hook/README.md](apps/hook/README.md)
- [apps/hook/server/cli.test.ts](apps/hook/server/cli.test.ts)
- [apps/hook/server/cli.ts](apps/hook/server/cli.ts)
- [apps/hook/server/index.ts](apps/hook/server/index.ts)
- [apps/marketing/src/content/docs/getting-started/configuration.md](apps/marketing/src/content/docs/getting-started/configuration.md)
- [apps/marketing/src/content/docs/getting-started/installation.md](apps/marketing/src/content/docs/getting-started/installation.md)
- [apps/marketing/src/content/docs/reference/environment-variables.md](apps/marketing/src/content/docs/reference/environment-variables.md)
- [apps/opencode-plugin/README.md](apps/opencode-plugin/README.md)
- [apps/opencode-plugin/commands.ts](apps/opencode-plugin/commands.ts)
- [apps/opencode-plugin/index.ts](apps/opencode-plugin/index.ts)
- [apps/opencode-plugin/package.json](apps/opencode-plugin/package.json)
- [apps/pi-extension/README.md](apps/pi-extension/README.md)
- [apps/pi-extension/index.ts](apps/pi-extension/index.ts)
- [apps/pi-extension/package.json](apps/pi-extension/package.json)
- [apps/pi-extension/plannotator-browser.ts](apps/pi-extension/plannotator-browser.ts)
- [apps/pi-extension/plannotator-events.ts](apps/pi-extension/plannotator-events.ts)
- [apps/skills/core/plannotator/SKILL.md](apps/skills/core/plannotator/SKILL.md)
- [openpackage.yml](openpackage.yml)
- [package.json](package.json)
- [packages/server/config.ts](packages/server/config.ts)
- [packages/server/package.json](packages/server/package.json)
- [packages/shared/config.test.ts](packages/shared/config.test.ts)
- [packages/shared/config.ts](packages/shared/config.ts)
- [scripts/install.cmd](scripts/install.cmd)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install.test.ts](scripts/install.test.ts)

</details>



## Purpose and Scope

This document provides a high-level technical introduction to Plannotator, establishing its role as an interactive plan review, code review, visual annotation, and asynchronous agent-messaging surface for AI coding agents [README.md:38-44](). Plannotator bridges natural language outputs from agents (Claude Code, OpenCode, Pi, Codex, Gemini CLI, Copilot CLI, Droid, Amp, Kiro CLI, DeepSeek Harness, and Qwen) and local codebases [README.md:38-42]().

Sources: [README.md:38-44]()

## System Overview & Core Pillars

Plannotator intercepts agent lifecycles via hooks, extensions, and protocol adapters, launching ephemeral local HTTP servers [apps/hook/server/index.ts:7-14](). These servers serve a bundled single-page application (SPA) that provides four central pillars:

1. **Plan Review**: Interactive markup of agent-proposed markdown plans with visual diffs and structured accept/deny gating [README.md:10-54]().
2. **Code Review**: A comprehensive git/vcs diff review interface supporting line-level comments, code suggestions, and AI-assisted reviews [README.md:66-77]().
3. **Annotate**: Universal document markup for local markdown, directories, rendered HTML assets, and external URLs [README.md:10-10,135-140]().
4. **The Inbox**: A local-first, asynchronous messaging and notification surface that decouples multi-agent interactions into background threads [README.md:40-41,89-106]().

### Architectural Pillars and Interfaces

```mermaid
graph TB
    subgraph "Natural Language Space (AI Agents)"
        CC["Claude Code"]
        OC["OpenCode"]
        PI["Pi"]
        CDX["Codex"]
        GEM["Gemini CLI"]
        COP["Copilot CLI"]
        DRO["Droid"]
        AMP["Amp"]
        KIR["Kiro CLI"]
        DSH["DeepSeek Harness"]
        QWN["Qwen"]
    end

    subgraph "Code Entity Space (Integration & Servers)"
        Hook["apps/hook/server/index.ts"]
        OCPlug["apps/opencode-plugin/index.ts"]
        PiExt["apps/pi-extension/index.ts"]
        ServerCore["packages/server/index.ts"]
        InboxSrv["packages/server/inbox.ts"]
    end

    subgraph "UI Space (SPA)"
        EditorApp["packages/editor/App.tsx"]
        ReviewApp["packages/review-editor/ReviewApp.tsx"]
        InboxApp["packages/inbox/App.tsx"]
    end

    CC --> Hook
    OC --> OCPlug
    PI --> PiExt
    CDX --> Hook
    GEM --> Hook
    COP --> Hook
    DRO --> Hook
    AMP --> Hook
    KIR --> Hook
    DSH --> OCPlug
    QWN --> Hook

    Hook --> ServerCore
    OCPlug --> ServerCore
    PiExt --> ServerCore
    InboxSrv --> InboxApp

    ServerCore --> EditorApp
    ServerCore --> ReviewApp
```

Sources: [README.md:38-44](), [apps/hook/server/index.ts:7-14](), [packages/server/package.json:37-44]()

## Agent Integration Model

Plannotator integrates into different agent harnesses via standardized protocol handlers and binaries. Each host plugin or hook translates agent tool calls or lifecycle events into local HTTP server sessions or structured IPC signals.

### Agent Interface Mapping

```mermaid
graph LR
    subgraph "Agent Hosts"
        A1["Claude Code (PermissionRequest)"]
        A2["OpenCode (submit_plan)"]
        A3["Pi (Extension API)"]
        A4["Codex / Gemini / Copilot / Droid"]
    end

    subgraph "Bridge & Runtime"
        B1["apps/hook/server/index.ts"]
        B2["apps/opencode-plugin/embedded.ts"]
        B3["apps/pi-extension/index.ts"]
    end

    subgraph "Execution & Decisions"
        D1["Exit Code / Result File"]
        D2["stdio / JSON Feedback"]
        D3["Async Inbox SSE Stream"]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B1

    B1 --> D1
    B2 --> D2
    B3 --> D3
```

Sources: [apps/hook/server/index.ts:7-40](), [apps/opencode-plugin/index.ts:157-182](), [apps/pi-extension/index.ts:46-53]()

## Summary of Major Sections

- **Getting Started**: Installation paths (`install.sh`, `install.ps1`, `install.cmd`), per-agent setup guides, and Inbox initialization [README.md:35]().
- **Architecture**: Layered monorepo layout, Bun server lifecycles, and version control adapters [package.json:19-22]().
- **User Guide**: Workflows for plan reviews, code diffs, document annotations, and decision modes [README.md:50-77]().
- **Component Reference**: Detailed breakdown of `@plannotator/ui`, `packages/editor`, `packages/review-editor`, server APIs, and data types [packages/server/package.json:1-45]().
- **Development Guide**: Building from source, test suites, release workflows, and security scanning [package.json:23-50]().
- **Plugin Reference**: Technical specifications for the OpenCode plugin, Claude Code hook/mod, Pi extension, and CLI commands [apps/opencode-plugin/package.json:1-59]().
- **Operations**: Self-hosting, Tailscale/remote proxying, environment configurations, and update management [apps/hook/server/index.ts:81-84]().
- **Inbox**: The asynchronous messaging store, MCP server integration, SSE multiplexing, and Kanban board [README.md:89-106]().

Sources: [package.json:19-50](), [README.md:38-107](), [apps/hook/server/index.ts:81-84]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/hook/README.md](apps/hook/README.md)
- [apps/marketing/src/content/docs/getting-started/configuration.md](apps/marketing/src/content/docs/getting-started/configuration.md)
- [apps/marketing/src/content/docs/getting-started/installation.md](apps/marketing/src/content/docs/getting-started/installation.md)
- [apps/marketing/src/content/docs/reference/environment-variables.md](apps/marketing/src/content/docs/reference/environment-variables.md)
- [apps/opencode-plugin/README.md](apps/opencode-plugin/README.md)
- [apps/opencode-plugin/index.ts](apps/opencode-plugin/index.ts)
- [packages/server/config.ts](packages/server/config.ts)
- [packages/shared/config.test.ts](packages/shared/config.test.ts)
- [packages/shared/config.ts](packages/shared/config.ts)
- [scripts/install.cmd](scripts/install.cmd)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install.test.ts](scripts/install.test.ts)

</details>



This section serves as the landing page for getting up and running with Plannotator. Plannotator functions as a local-first review, annotation, and agent-messaging surface that plugs directly into your coding agents through hooks, plugins, and commands [README.md:38-45]. 

This page provides a high-level summary of the installation paths and agent integrations. For comprehensive step-by-step instructions, please consult the child pages linked throughout this section.

Sources: [README.md:38-45]()

---

## Installation Overview

Plannotator provides cross-platform installation scripts that handle binary downloads, checksum verification, SLSA build-provenance checks, `PATH` configuration, and sparse-checkout of skills [scripts/install.sh:1-18], [scripts/install.ps1:1-40], [scripts/install.cmd:1-15]. You can choose a full feature installation or a minimal binary-only mode [scripts/install.sh:75-78].

For complete details on installer flags, version pinning, verification, and minimal mode, see [Installation](#2.1).

Sources: [scripts/install.sh:1-78], [scripts/install.ps1:1-40], [scripts/install.cmd:1-15]

---

## Agent Integration Architecture

The following diagram maps high-level agent hosts (Natural Language Space) to the specific Plannotator entry points and code entities that handle the integration (Code Entity Space).

```mermaid
graph TB
    User["User"]
    
    subgraph "Agent Integration Space"
        CC["Claude Code Agent"]
        OC["OpenCode Agent"]
        PI["Pi Agent"]
        CX["Codex Agent"]
        KI["Kiro CLI"]
    end

    subgraph "Plannotator Entry Points (Code Entity Space)"
        CCBinary["plannotator binary<br/>(scripts/install.sh)"]
        OCPackage["@plannotator/opencode<br/>(npm package)"]
        PIExt["@plannotator/pi-extension<br/>(npm package)"]
        KiroSkills["kiro-cli skills<br/>(apps/kiro-cli/skills)"]
    end
    
    subgraph "Shared Infrastructure"
        Server["DecisionServer<br/>(packages/server)"]
        UI["React SPA<br/>(packages/editor)"]
        Browser["Local Browser"]
    end
    
    User -->|"invokes"| CC
    User -->|"invokes"| OC
    User -->|"invokes"| PI
    User -->|"invokes"| CX
    User -->|"invokes"| KI
    
    CC -->|"ExitPlanMode hook"| CCBinary
    CX -->|"Stop hook"| CCBinary
    OC -->|"submit_plan tool"| OCPackage
    PI -->|"exit_plan_mode tool"| PIExt
    KI -->|"invokes skills"| KiroSkills
    
    CCBinary -->|"spawns"| Server
    OCPackage -->|"spawns"| Server
    PIExt -->|"spawns"| Server
    KiroSkills -->|"executes"| CCBinary
    
    Server -->|"serves"| UI
    Server -->|"opens"| Browser
    Browser -->|"interacts with"| UI
    
    UI -->|"POST /api/approve"| Server
    UI -->|"POST /api/deny"| Server
    Server -->|"returns Decision"| CCBinary
```

Sources: [scripts/install.sh:156-160](), [apps/opencode-plugin/README.md:62-73](), [apps/marketing/src/content/docs/getting-started/installation.md:144-166](), [apps/hook/README.md:66-74]()

---

## Per-Agent Setup Pages

Plannotator integrates natively with a wide variety of AI coding assistants and harness environments. 

### Claude Code
Claude Code integrates via marketplace installation or manual `PermissionRequest` hooks targeting `ExitPlanMode`, featuring the non-blocking Plannotator Mod [apps/hook/README.md:32-91]. 
For details, see [Using with Claude Code](#2.2).

### OpenCode
OpenCode uses the `@plannotator/opencode` package and the `submit_plan` tool, supporting multiple workflow modes and automated agent switching upon plan approval [apps/opencode-plugin/README.md:20-50]. 
For details, see [Using with OpenCode](#2.3).

### Pi
The Pi coding agent integrates via an extension that manages planning phase states, tool gating, and `[DONE:n]` checklist progress [apps/marketing/src/content/docs/getting-started/installation.md:181-193]. 
For details, see [Using with Pi](#2.4).

### Codex, Gemini, Copilot and Other CLIs
Consolidated configuration covers hosts such as Codex (`Stop` hook), Gemini CLI (`BeforeTool` hook and policy files), Copilot CLI (`preToolUse` hook), Droid, Amp, Kiro CLI skills, Qwen Code, and DeepSeek Harness [apps/marketing/src/content/docs/getting-started/installation.md:54-175]. 
For details, see [Using with Codex, Gemini, Copilot and Other CLIs](#2.5).

### Setting Up the Inbox
The Plannotator Inbox provides a local-first, single-instance asynchronous messaging surface between multiple background agents and humans, supporting foreground/background commands and per-agent MCP registration [README.md:100-107]. 
For details, see [Setting Up the Inbox](#2.6).

Sources: [apps/hook/README.md:32-91](), [apps/opencode-plugin/README.md:20-50](), [apps/marketing/src/content/docs/getting-started/installation.md:54-193](), [README.md:100-107]()

---

## Workflow Lifecycle

The following sequence diagram illustrates how control flows from an AI agent host through the `plannotator` binary, ephemeral server, and React application.

```mermaid
sequenceDiagram
    participant Agent as AI Agent Host
    participant CLI as plannotator binary
    participant Srv as DecisionServer (Bun)
    participant UI as React App (packages/editor)
    
    Agent->>CLI: Trigger Hook (e.g. ExitPlanMode)
    CLI->>Srv: Start ephemeral server
    Srv->>Srv: Bind port (Random or PLANNOTATOR_PORT)
    CLI->>Srv: openBrowser() (packages/ui/utils/browser.ts)
    Srv-->>UI: Serve SPA & /api/plan
    UI->>User: Display Plan/Diff
    User->>UI: Approve or Request Changes
    UI->>Srv: POST /api/approve (with annotations)
    Srv->>CLI: Resolve waitForDecision
    CLI->>Agent: Return Feedback/Result
    Srv->>Srv: Shutdown
```

Sources: [scripts/install.test.ts:27-44](), [apps/hook/README.md:66-75](), [apps/opencode-plugin/README.md:133-139]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/hook/README.md](apps/hook/README.md)
- [apps/marketing/src/content/docs/getting-started/configuration.md](apps/marketing/src/content/docs/getting-started/configuration.md)
- [apps/marketing/src/content/docs/getting-started/installation.md](apps/marketing/src/content/docs/getting-started/installation.md)
- [apps/marketing/src/content/docs/reference/environment-variables.md](apps/marketing/src/content/docs/reference/environment-variables.md)
- [apps/opencode-plugin/README.md](apps/opencode-plugin/README.md)
- [apps/opencode-plugin/index.ts](apps/opencode-plugin/index.ts)
- [packages/server/agent-files.ts](packages/server/agent-files.ts)
- [packages/server/config.ts](packages/server/config.ts)
- [packages/server/inbox-agents-qwen.test.ts](packages/server/inbox-agents-qwen.test.ts)
- [packages/server/inbox-agents.ts](packages/server/inbox-agents.ts)
- [packages/server/inbox-qwen-trust.test.ts](packages/server/inbox-qwen-trust.test.ts)
- [packages/server/inbox-qwen-trust.ts](packages/server/inbox-qwen-trust.ts)
- [packages/server/uninstall-hooks.ts](packages/server/uninstall-hooks.ts)
- [packages/server/uninstall-host-references.ts](packages/server/uninstall-host-references.ts)
- [packages/server/uninstall-inbox-references.ts](packages/server/uninstall-inbox-references.ts)
- [packages/server/uninstall.test.ts](packages/server/uninstall.test.ts)
- [packages/server/uninstall.ts](packages/server/uninstall.ts)
- [packages/shared/config.test.ts](packages/shared/config.test.ts)
- [packages/shared/config.ts](packages/shared/config.ts)
- [packages/shared/inbox/qwen-sessions.ts](packages/shared/inbox/qwen-sessions.ts)
- [scripts/install.cmd](scripts/install.cmd)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install.test.ts](scripts/install.test.ts)
- [tests/helpers/fake-agents.ts](tests/helpers/fake-agents.ts)

</details>



This page details the cross-platform installation scripts (`install.sh`, `install.ps1`, `install.cmd`) [scripts/install.sh:1-580](), [scripts/install.ps1:1-560](), [scripts/install.cmd:1-580](). It covers binary download logic, cryptographic checksum and SLSA build-provenance verification, user `PATH` configuration, sparse-checkout of skills (`apps/skills`) [scripts/install.test.ts:34-42](), minimal mode [scripts/install.sh:75-78](), and per-agent integration files created across supported agent hosts.

---

## Overview and Installation Commands

The install scripts automate binary acquisition, verification, directory setup, and agent hook registration.

| Platform | Installer Script | Command |
|---|---|---|
| macOS / Linux / WSL | `scripts/install.sh` | `curl -fsSL https://plannotator.ai/install.sh \| bash` |
| Windows (PowerShell) | `scripts/install.ps1` | `irm https://plannotator.ai/install.ps1 \| iex` |
| Windows (CMD) | `scripts/install.cmd` | `curl -fsSL https://plannotator.ai/install.cmd -o install.cmd && install.cmd && del install.cmd` |

Sources: [scripts/install.sh:96-99](), [scripts/install.ps1:1-11](), [scripts/install.cmd:109-111]()

---

## Platform Detection and Binary Naming

The installers detect the host operating system and CPU architecture to select the appropriate binary artifact from GitHub Releases [scripts/install.sh:144-157](), [scripts/install.ps1:52-66](). Native ARM64 Windows binaries are supported to run without x86-64 emulation overhead [scripts/install.ps1:87-95]().

- **Platform Naming Format:** `{os}-{arch}` (e.g., `darwin-arm64`, `linux-x64`, `win32-arm64`) [scripts/install.sh:156-157](), [scripts/install.ps1:116-117]()
- **Binary Targets:** `plannotator-{platform}` or `plannotator-{platform}.exe` [scripts/install.sh:157](), [scripts/install.ps1:117]()

Sources: [scripts/install.sh:144-157](), [scripts/install.ps1:52-66](), [scripts/install.cmd:142-151]()

---

## Provenance and Checksum Verification

Releases from `v0.17.2` onwards carry SLSA build-provenance attestations [scripts/install.sh:9-18](). The scripts validate version tags using helper functions (`is_release_tag`, `version_ge`) before invoking verification routines [scripts/install.sh:20-45]().

Diagram: "VerificationPipeline" bridging natural language requirements to code implementation symbols in `scripts/install.sh`:

```mermaid
flowchart TD
    A["QueryGitHubAPI\nreleases/latest"] --> B["ValidateTag\nis_release_tag"]
    B --> C["CompareVersion\nversion_ge MIN_ATTESTED_VERSION"]
    C --> D["DownloadBinary\nshasum -a 256 / sha256sum"]
    D --> E{"VerifyAttestationFlag\n--verify-attestation"}
    E -- "Enabled" --> F["ExecuteGitHubCLI\ngh attestation verify"]
    E -- "Disabled" --> G["MoveToInstallDir\nINSTALL_DIR"]
    F -- "Success" --> G
    F -- "Failure" --> H["AbortInstallation\nExit 1"]
```

Sources: [scripts/install.sh:9-45](), [scripts/install.sh:185-315](), [scripts/install.ps1:100-188]()

---

## Binary Placement, PATH, and Minimal Mode

- **macOS / Linux:** Installs the binary to `$HOME/.local/bin/plannotator` with executable permissions (`chmod +x`), inspecting `$PATH` for necessary shell configuration updates [scripts/install.sh:7](), [scripts/install.sh:322-353]().
- **Windows PowerShell:** Installs to `$env:LOCALAPPDATA\plannotator\plannotator.exe` and appends the directory to the user `Path` via registry / environment APIs [scripts/install.ps1:29](), [scripts/install.ps1:309-324]().
- **Windows CMD:** Places the binary in `%USERPROFILE%\.local\bin\plannotator.exe` [scripts/install.cmd:128](), [scripts/install.cmd:312]().

### Minimal Mode (`--minimal`)
Passing `--minimal` (or setting `PLANNOTATOR_MINIMAL=1`) installs *only* the native `plannotator` binary [scripts/install.sh:75-78](), [scripts/install.ps1:53-62](), [scripts/install.cmd:27-30](). It bypasses persistent sidecars (`sem`), optional runtimes (CallDiff, agent-terminal), sparse-checkout of skills, and per-agent configuration file updates. Because the sparse checkout is skipped, minimal mode does not require `git`.

Sources: [scripts/install.sh:75-78](), [scripts/install.ps1:53-62](), [scripts/install.cmd:27-30](), [scripts/install.test.ts:70-78]()

---

## Sparse-Checkout of Skills and Slash Commands

When not running in minimal mode, the installer checks for `git` and performs a sparse checkout of `apps/skills`, `apps/kiro-cli`, `apps/vibe`, `apps/opencode-plugin/commands`, and `apps/gemini/commands` from the release tag [scripts/install.test.ts:79-84]().

Core skills (`plannotator-review`, `plannotator-annotate`, `plannotator-last`, `plannotator-inbox`) are distributed across target agent skill directories [scripts/install.test.ts:34-42](), [scripts/install.test.ts:79-100]().

Diagram: "SkillSparseCheckoutAndDistribution" mapping repository paths to target integration directories:

```mermaid
flowchart LR
    A["GitSparseCheckout\napps/skills"] --> B["CoreSkills\nplannotator-review\nplannotator-annotate\nplannotator-last\nplannotator-inbox"]
    B --> C["ClaudeConfigDir\n$CLAUDE_SKILLS_DIR"]
    B --> D["SharedAgentsDir\n$HOME/.agents/skills"]
    B --> E["KiroSkillsDir\n~/.kiro/skills"]
    B --> F["VibeSkillsDir\n$VIBE_HOME/skills"]
```

Sources: [scripts/install.sh:538-568](), [scripts/install.test.ts:34-42](), [scripts/install.test.ts:79-100]()

---

## Per-Agent Integration Files Created

The installation scripts configure hooks and integration metadata for specific agent frameworks, supporting selective opt-outs (`--skip-codex`, `--skip-gemini`, `--skip-kiro`, `--skip-vibe`, `--skip-opencode`, `--skip-qwen`) [scripts/install.sh:79-103](), [scripts/install.ps1:18-33](), [scripts/install.cmd:31-48]().

- **Claude Code:** Creates or updates `hooks.json` under `${CLAUDE_CONFIG_DIR:-~/.claude}` registering `ExitPlanMode` and `EnterPlanMode` hooks pointing to the `plannotator` binary [scripts/install.sh:393-415](), [scripts/install.test.ts:39-43]().
- **OpenCode:** Registers command stubs and configures plugin registration entries in `opencode.json` [apps/opencode-plugin/README.md:24-39]().
- **Codex, Gemini, Kiro, Vibe, Qwen Code:** Installs respective skill folders and hook references into home-relative configuration folders (`~/.config`, `~/.kiro`, `~/.qwen`), unless explicitly skipped.

Sources: [scripts/install.sh:79-103](), [scripts/install.ps1:18-33](), [scripts/install.cmd:31-48](), [apps/opencode-plugin/README.md:20-40]()

---

# Page: Using with Claude Code

# Using with Claude Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/hook/README.md](apps/hook/README.md)
- [apps/hook/hooks/mod/controller.test.ts](apps/hook/hooks/mod/controller.test.ts)
- [apps/hook/hooks/mod/controller.ts](apps/hook/hooks/mod/controller.ts)
- [apps/hook/hooks/mod/inbox-session-label.test.ts](apps/hook/hooks/mod/inbox-session-label.test.ts)
- [apps/hook/hooks/mod/inbox.ts](apps/hook/hooks/mod/inbox.ts)
- [apps/hook/hooks/mod/launch.test.ts](apps/hook/hooks/mod/launch.test.ts)
- [apps/hook/hooks/mod/launch.ts](apps/hook/hooks/mod/launch.ts)
- [apps/hook/hooks/mod/plan.ts](apps/hook/hooks/mod/plan.ts)
- [apps/hook/hooks/mod/register.test.ts](apps/hook/hooks/mod/register.test.ts)
- [apps/hook/hooks/mod/register.ts](apps/hook/hooks/mod/register.ts)
- [apps/hook/hooks/mod/testing/fake-host.ts](apps/hook/hooks/mod/testing/fake-host.ts)
- [apps/hook/hooks/mod/tool.ts](apps/hook/hooks/mod/tool.ts)
- [apps/hook/tests/register.test.ts](apps/hook/tests/register.test.ts)
- [apps/marketing/src/content/docs/getting-started/configuration.md](apps/marketing/src/content/docs/getting-started/configuration.md)
- [apps/marketing/src/content/docs/getting-started/installation.md](apps/marketing/src/content/docs/getting-started/installation.md)
- [apps/marketing/src/content/docs/reference/environment-variables.md](apps/marketing/src/content/docs/reference/environment-variables.md)
- [apps/opencode-plugin/README.md](apps/opencode-plugin/README.md)
- [apps/opencode-plugin/inbox-v2-label.test.ts](apps/opencode-plugin/inbox-v2-label.test.ts)
- [apps/opencode-plugin/index.ts](apps/opencode-plugin/index.ts)
- [apps/pi-extension/inbox-session-label.test.ts](apps/pi-extension/inbox-session-label.test.ts)
- [apps/pi-extension/plannotator-tool.test.ts](apps/pi-extension/plannotator-tool.test.ts)
- [docs/agent-guides/claude-code-mod.md](docs/agent-guides/claude-code-mod.md)
- [packages/server/config.ts](packages/server/config.ts)
- [packages/server/inbox-session-label.test.ts](packages/server/inbox-session-label.test.ts)
- [packages/shared/config.test.ts](packages/shared/config.test.ts)
- [packages/shared/config.ts](packages/shared/config.ts)
- [packages/shared/plannotator-tool.test.ts](packages/shared/plannotator-tool.test.ts)
- [packages/shared/plannotator-tool.ts](packages/shared/plannotator-tool.ts)
- [scripts/install.cmd](scripts/install.cmd)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install.test.ts](scripts/install.test.ts)

</details>



This page covers the complete technical integration, installation paths, hook configurations, and runtime behavior for Claude Code. It details how the standalone CLI binary is invoked, how plugin marketplace distribution works, the implementation of the non-blocking Plannotator Mod (Claude Code 2.1.287+), and the underlying stdin/stdout and turn-injection protocols.

Sources: [README.md:15-15](), [apps/hook/README.md:1-87]()

---

## Prerequisites and Binary Installation

The Claude Code integration relies on the standalone `plannotator` binary, which is executed as a subprocess by Claude Code's extension and hook systems. The binary must be available on `PATH`.

Install the CLI using the platform-specific installation scripts:

| Platform | Command |
|---|---|
| macOS / Linux / WSL | `curl -fsSL https://plannotator.ai/install.sh \| bash` [README.md:162-165]() |
| Windows PowerShell | `irm https://plannotator.ai/install.ps1 \| iex` [README.md:167-170]() |
| Windows CMD | `curl -fsSL https://plannotator.ai/install.cmd -o install.cmd && install.cmd && del install.cmd` [apps/hook/README.md:19-22]() |

Sources: [README.md:158-180](), [apps/hook/README.md:7-24]()

---

## Installing the Plugin and Hook Configuration

### Plugin Marketplace Installation

To install Plannotator as a native Claude Code plugin, execute the following commands within the Claude Code interactive session:

```
/plugin marketplace add backnotprop/plannotator
/plugin install plannotator@plannotator
```

After adding the marketplace and installing the plugin, restart Claude Code to load the hooks and module definitions [apps/hook/README.md:32-41]().

### Manual Hook Configuration

Environments that bypass the plugin system configure manual hooks inside `~/.claude/settings.json` [apps/hook/README.md:54-56]():

```json
{
  "hooks": {
    "PermissionRequest": [
      {
        "matcher": "ExitPlanMode",
        "hooks": [
          {
            "type": "command",
            "command": "plannotator",
            "timeout": 345600
          }
        ]
      }
    ]
  }
}
```

The hook configures an extended timeout (`345600` seconds / 96 hours) to prevent timeout terminations during lengthy human code review workflows [apps/hook/hooks/hooks.json:22]().

Sources: [README.md:177](), [apps/hook/README.md:32-75](), [apps/hook/hooks/hooks.json:1-28]()

---

## The Plannotator Mod (Non-Blocking Plan Review)

In interactive terminal environments running Claude Code 2.1.287 or newer, Plannotator executes via the **Plannotator Mod** (`apps/hook/hooks/mod/register.ts`), which is enabled by default [apps/hook/README.md:79-81]().

### Mod Architecture and Turn Injection

Unlike the classic blocking hook model where the agent pauses entirely during plan review, the Mod operates asynchronously:
1. **Non-Blocking Plan Review (`tool.call`)**: When Claude calls `ExitPlanMode`, the mod intercepts the call, immediately returns a `deny` decision with "waiting for review" status, and spawns `plannotator claude-mod-plan` detached [apps/hook/hooks/mod/register.ts:17-18]().
2. **Continued Execution**: The user can continue chatting or the agent can revise plans. Revised plans update the active browser tab [apps/hook/hooks/mod/register.ts:18-19]().
3. **Asynchronous Decision Delivery**: Once approved in the browser, the decision is injected back into the session as a plugin turn (`$.prompt.submit` with `origin: plannotator`) [apps/hook/hooks/mod/register.ts:19-21]().
4. **Final ExitPlanMode**: Upon approval, Claude calls `ExitPlanMode` again; the hook matches the approved text against `PLAN_APPROVALS_DIR` and permits execution [apps/hook/hooks/mod/register.ts:21-29]().

To disable the mod and fall back to the classic synchronous hook, set `PLANNOTATOR_CLAUDE_MOD=0` or configure `"claudeCodeMod": false` in `~/.plannotator/config.json` [apps/hook/README.md:90-91]().

Sources: [apps/hook/hooks/mod/register.ts:1-83](), [apps/hook/README.md:77-92]()

---

## Data Flow: Natural Language to Code Entity Space

The following diagram bridges user-facing review operations to the underlying codebase implementation classes and functions.

**Plan Review & Mod Data Flow**

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        A1["Agent Proposes Plan"]
        A2["User Interacts with Plannotator UI"]
        A3["User Approves / Denies Plan"]
    end

    subgraph "CodeEntitySpace"
        B1["ExitPlanMode Hook / Tool Call\n(apps/hook/hooks/hooks.json)"] --> B2["PlannotatorMod Controller\n(apps/hook/hooks/mod/controller.ts)"]
        B2 --> B3["Detached Server Spawn\n(apps/hook/hooks/mod/launch.ts)"]
        B3 --> B4["HTTP Endpoints & SPA\n(apps/hook/server/index.ts)"]
        B4 --> B5["Asynchronous Turn Delivery\n(apps/hook/hooks/mod/register.ts)"]
    end

    A1 --> B1
    B4 --> A2
    A2 --> A3
    A3 --> B5
```

Sources: [apps/hook/hooks/hooks.json:1-28](), [apps/hook/hooks/mod/controller.ts:1-20](), [apps/hook/hooks/mod/launch.ts:1-30](), [apps/hook/hooks/mod/register.ts:1-50](), [apps/hook/server/index.ts:1-40]()

---

## Classic Hook Protocol and Binary Dispatch

When running in legacy environments, non-mod sessions, or non-interactive SDK executions, the classic `PermissionRequest` hook takes effect [apps/hook/README.md:90-92]().

**Classic Stdin/Stdout Protocol Flow**

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        N1["Claude Code ExitPlanMode"]
        N2["Browser Review Window"]
    end

    subgraph "CodeEntitySpace"
        C1["PermissionRequest Matcher\n(apps/hook/hooks/hooks.json)"] --> C2["Binary Execution\n(apps/hook/server/index.ts)"]
        C2 --> C3["Stdin Stream Parse\n(packages/server/config.ts)"]
        C3 --> C4["Server Lifecycle\n(apps/hook/server/index.ts)"]
        C4 --> C5["Stdout JSON Decision\n(Approved / Denied + Feedback)"]
    end

    N1 --> C1
    C4 --> N2
    N2 --> C5
```

Sources: [apps/hook/hooks/hooks.json:1-28](), [apps/hook/server/index.ts:1-68](), [apps/hook/README.md:92-101]()

---

## Environment Variables Reference

Plannotator behavior under Claude Code is configured via environment variables and persistent configuration files (`~/.plannotator/config.json`).

| Environment Variable | Default | Description |
|---|---|---|
| `PLANNOTATOR_REMOTE` | auto-detect | Forces remote mode (`1` / `true`) or local mode (`0` / `false`). Uses fixed ports and custom binding in remote mode [apps/marketing/src/content/docs/reference/environment-variables.md:15](). |
| `PLANNOTATOR_PORT` | random (local) / `19432` (remote) | Fixed server port or port range [apps/marketing/src/content/docs/reference/environment-variables.md:16](). |
| `PLANNOTATOR_BROWSER` | system default | Target browser executable. Set to `none` to prevent browser launching while printing session URLs [apps/marketing/src/content/docs/reference/environment-variables.md:22](). |
| `PLANNOTATOR_CLAUDE_MOD` | enabled | Set to `0` or `false` to disable the Plannotator Mod and fall back to the classic synchronous hook [apps/hook/README.md:110-110](). |
| `PLANNOTATOR_MOD_DEBUG` | unset | Set to `1` before starting Claude Code to output debug traces to `~/.plannotator/claude-code-mod/debug.log` [apps/hook/README.md:111-111](). |
| `PLANNOTATOR_SHARE_URL` | `https://share.plannotator.ai` | Base URL for the sharing portal [apps/marketing/src/content/docs/reference/environment-variables.md:29]() |

Sources: [apps/hook/README.md:102-112](), [apps/marketing/src/content/docs/reference/environment-variables.md:1-29]()

---

# Page: Using with OpenCode

# Using with OpenCode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/hook/README.md](apps/hook/README.md)
- [apps/marketing/src/content/docs/getting-started/configuration.md](apps/marketing/src/content/docs/getting-started/configuration.md)
- [apps/marketing/src/content/docs/getting-started/installation.md](apps/marketing/src/content/docs/getting-started/installation.md)
- [apps/marketing/src/content/docs/reference/environment-variables.md](apps/marketing/src/content/docs/reference/environment-variables.md)
- [apps/opencode-plugin/README.md](apps/opencode-plugin/README.md)
- [apps/opencode-plugin/agent-switch.ts](apps/opencode-plugin/agent-switch.ts)
- [apps/opencode-plugin/cli-bridge.test.ts](apps/opencode-plugin/cli-bridge.test.ts)
- [apps/opencode-plugin/cli-bridge.ts](apps/opencode-plugin/cli-bridge.ts)
- [apps/opencode-plugin/commands.test.ts](apps/opencode-plugin/commands.test.ts)
- [apps/opencode-plugin/fixtures/v2-installed-smoke.ts](apps/opencode-plugin/fixtures/v2-installed-smoke.ts)
- [apps/opencode-plugin/index.ts](apps/opencode-plugin/index.ts)
- [apps/opencode-plugin/native-commands.test.ts](apps/opencode-plugin/native-commands.test.ts)
- [apps/opencode-plugin/native-commands.ts](apps/opencode-plugin/native-commands.ts)
- [apps/opencode-plugin/plannotator-tool.test.ts](apps/opencode-plugin/plannotator-tool.test.ts)
- [apps/opencode-plugin/plannotator-tool.ts](apps/opencode-plugin/plannotator-tool.ts)
- [apps/opencode-plugin/server.test.ts](apps/opencode-plugin/server.test.ts)
- [apps/opencode-plugin/server.ts](apps/opencode-plugin/server.ts)
- [apps/opencode-plugin/v2-client.ts](apps/opencode-plugin/v2-client.ts)
- [packages/server/config.ts](packages/server/config.ts)
- [packages/shared/annotate-args.test.ts](packages/shared/annotate-args.test.ts)
- [packages/shared/annotate-args.ts](packages/shared/annotate-args.ts)
- [packages/shared/config.test.ts](packages/shared/config.test.ts)
- [packages/shared/config.ts](packages/shared/config.ts)
- [scripts/install.cmd](scripts/install.cmd)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install.test.ts](scripts/install.test.ts)
- [scripts/opencode2-native-commands-smoke.sh](scripts/opencode2-native-commands-smoke.sh)

</details>



## Purpose and Scope

This page provides a technical guide for integrating Plannotator with OpenCode (supporting both OpenCode 1 and OpenCode 2). It details the npm plugin configuration, the edit-based `submit_plan` tool implementation, workflow modes, slash command event handling, and the agent-switching mechanism.

For general architecture details about the agent integration model, see [Agent Integration Model](). For details on the ephemeral server implementation, see [Server Architecture]().

Sources: [apps/opencode-plugin/index.ts:1-16](), [apps/opencode-plugin/README.md:1-45]()

---

## Installation

The OpenCode integration consists of the `@plannotator/opencode` npm plugin and a set of slash commands installed via the CLI.

### Step 1 — Add the Plugin
Add the plugin to your configuration. Plannotator supports options to control workflow modes and which agents can access planning tools.

For **OpenCode 2**:
```json
{
  "$schema": "https://opencode.ai/config.json",
  "plugins": [
    {
      "package": "@plannotator/opencode@latest",
      "options": {
        "workflow": "plan-agent",
        "planningAgents": ["plan"]
      }
    }
  ]
}
```

For **OpenCode 1**:
```json
{
  "$schema": "https://opencode.ai/config.json",
  "plugin": ["@plannotator/opencode@latest"]
}
```
Sources: [apps/opencode-plugin/README.md:21-39](), [apps/opencode-plugin/README.md:54-63]()

### Step 2 — Install CLI and Slash Commands
Run the install script to obtain the `plannotator` binary and register slash commands (`/plannotator-review`, `/plannotator-annotate`, `/plannotator-last`).

```bash
curl -fsSL https://plannotator.ai/install.sh | bash
```
Sources: [apps/marketing/src/content/docs/getting-started/installation.md:17-21](), [apps/opencode-plugin/README.md:69-72]()

---

## Integration Architecture

The OpenCode plugin acts as a bridge between the OpenCode agent environment and the local Plannotator servers. It supports capability detection for native command execution and session synthetic notices across OpenCode versions.

### Plugin Registration and Hooks
The plugin utilizes the `@opencode-ai/plugin` SDK to register tools and handle lifecycle events.

**`PlannotatorPlugin` Entity Mapping**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User Context"]
        Agent["AI Agent (e.g. 'plan')"]
    end

    subgraph "OpenCodePlugin (apps/opencode-plugin/index.ts)"
        Tool["submit_plan (tool)"]
        Workflow["workflow.ts (Logic)"]
        Handlers["native-commands.ts (Handlers)"]
        EditMgr["applyEdits (plan-edits.ts)"]
    end

    subgraph "PlannotatorCore (packages/server)"
        PS["startPlannotatorServer"]
        RS["startReviewServer"]
        AS["startAnnotateServer"]
    end

    Agent -- "calls" --> Tool
    User -- "/slash-command" --> Handlers
    Tool -- "configures" --> Workflow
    Tool -- "modifies plan" --> EditMgr
    Workflow -- "spawns" --> PS
    Handlers -- "spawns" --> RS
    Handlers -- "spawns" --> AS
```
Sources: [apps/opencode-plugin/index.ts:18-42](), [apps/opencode-plugin/workflow.ts:30-45]()

### Workflow Modes
Plannotator defines several workflow modes in `workflow.ts` to manage tool visibility and prompt injection:
- **`plan-agent` (Default)**: Restricts `submit_plan` to the built-in planning agents [apps/opencode-plugin/README.md:33-35]().
- **`manual`**: Disables automatic tool registration; Plannotator is only accessible via slash commands [apps/opencode-plugin/README.md:77-78]().
- **`user-managed`**: Registers the tool but skips prompt or configuration modifications [apps/opencode-plugin/index.ts:32-42]().
- **`all-agents`**: Legacy mode where all primary agents can see the tool and receive plan reminders [apps/opencode-plugin/index.ts:32-42]().

Sources: [apps/opencode-plugin/index.ts:31-42](), [apps/opencode-plugin/README.md:33-38]()

---

## The submit_plan Tool

Unlike other integrations, OpenCode uses an **edit-based** plan management system. The agent does not provide the full plan text in every call but instead applies surgical line-range edits.

### Plan Management
- **Backing File**: The plan is managed internally by the plugin; the agent never touches it directly [apps/opencode-plugin/index.ts:4-8]().
- **Edit Semantics**: The tool accepts line-range edits targeting specific sections of the plan [apps/opencode-plugin/index.ts:4-8]().
- **Validation**: Ensures edits are within file bounds and do not overlap before applying them [apps/opencode-plugin/index.ts:4-8]().

### Execution Lifecycle
1. **Tool Invocation**: The agent calls `submit_plan` with a batch of edits [apps/opencode-plugin/index.ts:51-52]().
2. **Server Initialization**: The plugin starts the local plan review server using the updated backing file content [apps/opencode-plugin/index.ts:156-182]().
3. **Blocking Wait**: The plugin waits for a user decision via asynchronous promise resolution [apps/opencode-plugin/index.ts:156-182]().
4. **Feedback Loop**:
    - **Approved**: Returns approval prompt results and any user notes [apps/opencode-plugin/index.ts:25-26]().
    - **Denied**: Returns denial prompts along with the plan state formatted with line numbers so the agent can target surgical edits [apps/opencode-plugin/index.ts:4-8]().

Sources: [apps/opencode-plugin/index.ts:4-16](), [apps/opencode-plugin/index.ts:51-52]()

---

## Agent Switching

OpenCode supports multi-agent workflows. Plannotator allows users to approve a plan and simultaneously hand off the task to a different agent (e.g., from `plan` to `build`).

### Data Flow for Switching

```mermaid
sequenceDiagram
    participant UI as Browser (packages/editor/~1)
    participant Srv as Server (packages/server/index.ts)
    participant Plg as Plugin (apps/opencode-plugin/index.ts)
    participant OC as OpenCode Session

    UI->>Srv: POST /api/approve { agentSwitch: "build" }
    Srv->>Plg: Resolve waitForDecision() with agentSwitch
    Plg->>OC: client.session.prompt({ agent: "build" })
    Note over OC: Next turn starts with the selected agent
```
Sources: [apps/opencode-plugin/index.ts:49-55](), [apps/opencode-plugin/agent-switch.ts:1-25]()

---

## Slash Commands

Commands are handled via native integration (in OpenCode 2 hosts supporting command transforms) or markdown stub fallbacks.

| Command | Handler / Action | Description |
|---------|------------------|-------------|
| `/plannotator-review` | `handleCliCommand` | Starts a code review server for git diffs or PR URLs [apps/opencode-plugin/index.ts:44-48](). |
| `/plannotator-annotate` | `handleCliCommand` | Starts an annotation server for a specific file, folder, or URL [apps/opencode-plugin/index.ts:44-48](). |
| `/plannotator-last` | `handleCliCommand` | Captures the last agent message from the session for annotation [apps/opencode-plugin/index.ts:44-48](). |

Sources: [apps/opencode-plugin/index.ts:43-48](), [apps/opencode-plugin/README.md:47-49]()

---

## Environment Variables

The OpenCode plugin respects the following environment variables for configuration:

| Variable | Description | Default |
|----------|-------------|---------|
| `PLANNOTATOR_REMOTE` | Set to "1" or "true" for remote environments (SSH/Devcontainers), "0" for local [apps/opencode-plugin/index.ts:9-11](). | auto-detect |
| `PLANNOTATOR_PORT` | Fixed port to use for the local servers [apps/opencode-plugin/index.ts:9-11](). | random (local) / `19432` (remote) |
| `PLANNOTATOR_PLAN_TIMEOUT_SECONDS` | Max seconds to wait for user approval before timing out [apps/opencode-plugin/index.ts:9-12](). | `345,600` |
| `PLANNOTATOR_ALLOW_SUBAGENTS` | If "1", allows subagents to see and call `submit_plan` [apps/opencode-plugin/index.ts:9-13](). | `0` |

Sources: [apps/opencode-plugin/index.ts:9-16](), [apps/opencode-plugin/README.md:9-12]()

---

# Page: Using with Pi

# Using with Pi

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/hook/server/cli.test.ts](apps/hook/server/cli.test.ts)
- [apps/hook/server/cli.ts](apps/hook/server/cli.ts)
- [apps/hook/server/index.ts](apps/hook/server/index.ts)
- [apps/opencode-plugin/commands.ts](apps/opencode-plugin/commands.ts)
- [apps/pi-extension/README.md](apps/pi-extension/README.md)
- [apps/pi-extension/config.test.ts](apps/pi-extension/config.test.ts)
- [apps/pi-extension/config.ts](apps/pi-extension/config.ts)
- [apps/pi-extension/external-execution.test.ts](apps/pi-extension/external-execution.test.ts)
- [apps/pi-extension/index.ts](apps/pi-extension/index.ts)
- [apps/pi-extension/phase-prompts.test.ts](apps/pi-extension/phase-prompts.test.ts)
- [apps/pi-extension/phase-tools-runtime.test.ts](apps/pi-extension/phase-tools-runtime.test.ts)
- [apps/pi-extension/plannotator-browser.ts](apps/pi-extension/plannotator-browser.ts)
- [apps/pi-extension/plannotator-events.ts](apps/pi-extension/plannotator-events.ts)
- [apps/pi-extension/plannotator.json](apps/pi-extension/plannotator.json)
- [apps/pi-extension/stale-ctx.test.ts](apps/pi-extension/stale-ctx.test.ts)
- [apps/pi-extension/todo-provider-sync.test.ts](apps/pi-extension/todo-provider-sync.test.ts)
- [apps/pi-extension/tool-scope.test.ts](apps/pi-extension/tool-scope.test.ts)
- [apps/pi-extension/tool-scope.ts](apps/pi-extension/tool-scope.ts)
- [apps/skills/core/plannotator/SKILL.md](apps/skills/core/plannotator/SKILL.md)
- [packages/shared/checklist.test.ts](packages/shared/checklist.test.ts)
- [packages/shared/checklist.ts](packages/shared/checklist.ts)

</details>



This page covers how to integrate Plannotator with the [Pi](https://github.com/earendil-works/pi) coding agent: extension installation, activating plan mode via the `--plan` flag or `/plannotator` command, tool restrictions during planning, the review loop, and the `[DONE:n]` progress tracking system.

---

## Overview

Unlike Claude Code and OpenCode, Pi has no built-in plan mode. The `@plannotator/pi-extension` package *is* the plan mode—it registers tools, manages a phase state machine, gates permissions, and serves the browser review UI as a single Pi extension [apps/pi-extension/index.ts:1-17]().

Plans are written to a plain markdown file, making them git-trackable and visible in any editor alongside the terminal [apps/pi-extension/index.ts:4-7]().

**Sources:** [apps/pi-extension/index.ts:1-17](), [apps/pi-extension/README.md:1-4]()

---

## Installation

| Method | Command |
|--------|---------|
| From npm (recommended) | `pi install npm:@plannotator/pi-extension` |
| From local clone | `pi install ./plannotator/apps/pi-extension` |
| Try without installing | `pi -e npm:@plannotator/pi-extension` |

If installing from a local clone, build the HTML assets first to ensure the browser UIs are available:

```bash
cd plannotator
bun install
bun run build:pi
```

This compiles the plan review and code review UIs and copies `plannotator.html` and `review-editor.html` into the extension directory [apps/pi-extension/README.md:26-36](). The extension loads these at runtime using `readFileSync` [apps/pi-extension/plannotator-browser.ts:1-2]().

**Sources:** [apps/pi-extension/README.md:7-36](), [apps/pi-extension/plannotator-browser.ts:1-2]()

---

## Activating Plan Mode

Plan mode can be activated in several ways:

| Method | How |
|--------|-----|
| CLI flag at startup | `pi --plan` |
| Slash command | `/plannotator` |
| Keyboard shortcut | `Ctrl+Alt+P` |

The command accepts an optional file path argument (e.g., `/plannotator plans/auth.md`) or prompts for one interactively if none is provided [apps/pi-extension/README.md:42-48]().

**Sources:** [apps/pi-extension/README.md:40-49](), [apps/pi-extension/index.ts:9-10]()

---

## Phase State Machine

The extension manages a phase state machine including `idle`, `planning`, and `executing` [apps/pi-extension/tool-scope.ts:57]().

**Pi Extension State Transitions**

```mermaid
stateDiagram-v2
    [*] --> idle: "Default startup"
    idle --> planning: "togglePlanMode() via /plannotator or --plan"
    planning --> idle: "togglePlanMode() via /plannotator toggle"
    planning --> executing: "plannotator_submit_plan: Approved"
    executing --> idle: "Checklist completed ([DONE:n])"
```

**Sources:** [apps/pi-extension/tool-scope.ts:57](), [apps/pi-extension/index.ts:100-103]()

---

## Tool Restrictions During Planning

When in the `planning` phase, the extension restricts the agent's capabilities to prevent destructive actions before a plan is approved.

### Tool Scoping
The extension dynamically adjusts active tools based on the current `Phase` [apps/pi-extension/tool-scope.ts:57]().
- **Planning Phase**: Enables `plannotator_submit_plan` and discovery helpers like `grep`, `find`, and `ls` [apps/pi-extension/plannotator.json:4-10]().
- **Idle/Executing Phase**: Uses `stripPlanningOnlyTools` to restore standard access and remove the submission tool [apps/pi-extension/tool-scope.ts:57]().

### Runtime Gating
The extension enforces strict write rules during planning:
1. **Bash is Gated**: Discovery commands like `ls` or `rg` pass, while destructive ones are discouraged by the system prompt [apps/pi-extension/plannotator.json:4-13]().
2. **Write Restriction**: File writes are restricted to markdown files inside the current working directory during planning, enforced via `isPlanWritePathAllowed` [apps/pi-extension/tool-scope.ts:57]().

**Tool Access by Phase**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
    direction TB
    P["planning"]
    E["executing"]
    end

    subgraph "Code Entity Space"
    direction TB
    G["applyPhaseTools()"]
    S["stripPlanningOnlyTools()"]
    SUB["PLAN_SUBMIT_TOOL"]
    WRITE["isPlanWritePathAllowed()"]
    end

    P --> G
    P --> WRITE
    E --> S
    G --> SUB
    S -.->|"Removes"| SUB
```

**Sources:** [apps/pi-extension/tool-scope.ts:57](), [apps/pi-extension/index.ts:11-13](), [apps/pi-extension/plannotator.json:4-13]()

---

## The `plannotator_submit_plan` Review Loop

The agent signals that the plan is ready by calling the `plannotator_submit_plan` tool [apps/pi-extension/index.ts:13-13](). This triggers a local HTTP server and opens the browser UI.

**Plan Review Data Flow**

```mermaid
sequenceDiagram
    participant A as "Pi Agent"
    participant E as "Pi Extension (index.ts)"
    participant S as "plannotator-browser.ts"
    participant B as "Browser UI"

    A->>E: "plannotator_submit_plan"
    E->>S: "startPlanReviewBrowserSession()"
    S->>B: "openBrowser()"
    Note over B: "User Reviews/Annotates"
    B->>S: "Decision via HTTP /api/approve or /api/deny"
    S->>E: "waitForDecision() resolves"
    E->>A: "Returns feedback or Approval prompt"
```

### Review Outcomes
- **Approve**: Transition to `executing`. Agent receives approval prompt [apps/pi-extension/index.ts:1-17]().
- **Deny with annotations**: Stays in `planning`. The agent receives structured feedback [apps/pi-extension/index.ts:1-17]().
- **Approve with notes**: Transitions to `executing` but includes implementation guidance [apps/pi-extension/index.ts:1-17]().

**Sources:** [apps/pi-extension/index.ts:1-17](), [apps/pi-extension/plannotator-browser.ts:75-86](), [apps/pi-extension/plannotator-browser.ts:1-187]()

---

## Progress Tracking with `[DONE:n]`

During the `executing` phase, Plannotator tracks the agent's progress through the checklist defined in the plan file.

1. **Checklist Parsing**: The extension uses `parseChecklist` to convert markdown checkboxes into `ChecklistItem` objects [apps/pi-extension/index.ts:31-35]().
2. **Marker Detection**: The extension monitors for `[DONE:n]` markers in the agent's output to track execution progress [apps/pi-extension/index.ts:1-17]().
3. **Dynamic Prompting**: The `systemPrompt` is updated dynamically with `${todoList}`, `${completedCount}`, and `${totalCount}` variables [apps/pi-extension/plannotator.json:14-16]().
4. **State Persistence**: The phase and progress persist across session restarts via Pi's state management, reconstructing state by scanning prior messages [apps/pi-extension/index.ts:1-17]().

**Sources:** [apps/pi-extension/index.ts:1-17](), [apps/pi-extension/index.ts:31-35](), [apps/pi-extension/plannotator.json:14-16]()

---

## Code Review and Annotations

The Pi extension includes standard Plannotator review commands that operate outside the plan mode state machine:

- **`/plannotator-review`**: Runs `startCodeReviewBrowserSession` to open current git changes in the browser diff viewer [apps/pi-extension/index.ts:15-15](), [apps/pi-extension/plannotator-browser.ts:115-149]().
- **`/plannotator-annotate <file>`**: Runs `startMarkdownAnnotationSession` for any markdown file or URL [apps/pi-extension/index.ts:16-16](), [apps/pi-extension/plannotator-browser.ts:74-74]().
- **`/plannotator-last`**: Runs `startLastMessageAnnotationSession` to annotate the agent's most recent response [apps/pi-extension/index.ts:16-16](), [apps/pi-extension/plannotator-browser.ts:74-74](). It captures the message text via `getLastAssistantMessageText` [apps/pi-extension/plannotator-browser.ts:67-67]().

**Sources:** [apps/pi-extension/index.ts:15-16](), [apps/pi-extension/plannotator-browser.ts:67-74](), [apps/pi-extension/plannotator-browser.ts:115-149]()

---

# Page: Using with Codex, Gemini, Copilot and Other CLIs

# Using with Codex, Gemini, Copilot and Other CLIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/amp-plugin/README.md](apps/amp-plugin/README.md)
- [apps/amp-plugin/plannotator.test.ts](apps/amp-plugin/plannotator.test.ts)
- [apps/amp-plugin/plannotator.ts](apps/amp-plugin/plannotator.ts)
- [apps/droid-plugin/lib/run-plannotator.js](apps/droid-plugin/lib/run-plannotator.js)
- [apps/droid-plugin/lib/run-plannotator.test.js](apps/droid-plugin/lib/run-plannotator.test.js)
- [apps/hook/server/copilot-session.test.ts](apps/hook/server/copilot-session.test.ts)
- [apps/hook/server/copilot-session.ts](apps/hook/server/copilot-session.ts)
- [apps/hook/server/data-dir-cli.test.ts](apps/hook/server/data-dir-cli.test.ts)
- [apps/hook/server/dsh-plan.test.ts](apps/hook/server/dsh-plan.test.ts)
- [apps/hook/server/dsh-plan.ts](apps/hook/server/dsh-plan.ts)
- [apps/hook/server/dsh-session.test.ts](apps/hook/server/dsh-session.test.ts)
- [apps/hook/server/dsh-session.ts](apps/hook/server/dsh-session.ts)
- [apps/hook/server/plannotator-skill-reference.test.ts](apps/hook/server/plannotator-skill-reference.test.ts)
- [apps/hook/server/review-output.test.ts](apps/hook/server/review-output.test.ts)
- [apps/hook/server/review-output.ts](apps/hook/server/review-output.ts)
- [apps/hook/server/session-log.test.ts](apps/hook/server/session-log.test.ts)
- [apps/hook/server/session-log.ts](apps/hook/server/session-log.ts)
- [apps/hook/server/unknown-subcommand.test.ts](apps/hook/server/unknown-subcommand.test.ts)
- [apps/hook/server/unknown-subcommand.ts](apps/hook/server/unknown-subcommand.ts)
- [apps/skills/extra/plannotator-compound/SKILL.md](apps/skills/extra/plannotator-compound/SKILL.md)
- [packages/server/agent-files.ts](packages/server/agent-files.ts)
- [packages/server/inbox-agents-qwen.test.ts](packages/server/inbox-agents-qwen.test.ts)
- [packages/server/inbox-agents.ts](packages/server/inbox-agents.ts)
- [packages/server/inbox-qwen-trust.test.ts](packages/server/inbox-qwen-trust.test.ts)
- [packages/server/inbox-qwen-trust.ts](packages/server/inbox-qwen-trust.ts)
- [packages/server/uninstall-hooks.ts](packages/server/uninstall-hooks.ts)
- [packages/server/uninstall-host-references.ts](packages/server/uninstall-host-references.ts)
- [packages/server/uninstall-inbox-references.ts](packages/server/uninstall-inbox-references.ts)
- [packages/server/uninstall.test.ts](packages/server/uninstall.test.ts)
- [packages/server/uninstall.ts](packages/server/uninstall.ts)
- [packages/shared/data-dir.ts](packages/shared/data-dir.ts)
- [packages/shared/inbox/qwen-sessions.ts](packages/shared/inbox/qwen-sessions.ts)
- [tests/helpers/fake-agents.ts](tests/helpers/fake-agents.ts)

</details>



## Purpose and Scope

This page provides a consolidated setup guide and technical reference for integrating Plannotator with additional AI coding agent CLIs and harnesses beyond Claude Code and OpenCode. It covers hook mechanisms, tool interception, session log parsers, supported commands, and limitations for Codex, Gemini CLI, Copilot CLI, Droid, Amp, Kiro CLI, Qwen Code, and DeepSeek Harness (DSH).

Sources: `apps/amp-plugin/plannotator.ts:1-63]`, `packages/server/inbox-agents.ts:1-32]`, `apps/hook/server/dsh-session.ts:1-24]`

---

## Codex Integration

Plannotator integrates with OpenAI Codex through an experimental **Stop hook** for post-render plan interception and manual `!plannotator` slash commands.

### Capabilities and Limitations
| Feature | Status | Note |
|:---|:---|:---|
| **Plan Review** | Supported (Experimental) | Uses Codex `Stop` hook for post-render rollout interception |
| **Code Review** | Supported | Triggered via `!plannotator review` |
| **Markdown Annotation** | Supported | Triggered via `!plannotator annotate <file>` |
| **Last Message Annotation** | Supported | Triggered via `!plannotator last` |

### Architecture and Data Flow
When a Codex turn stops, the binary inspects `CODEX_THREAD_ID`, locates the rollout log in `~/.codex/sessions/`, extracts the proposed plan or latest assistant message, and launches the review server.

```mermaid
sequenceDiagram
    participant C as "CodexDesktop"
    participant H as "PlannotatorHook"
    participant S as "DecisionServer"
    participant B as "BrowserSPA"

    C->>C: "RendersPlan"
    C->>H: "TriggerStopHook(CODEX_THREAD_ID)"
    H->>H: "findCodexRolloutByThreadId()"
    H->>H: "getLatestCodexPlan()"
    H->>S: "startPlannotatorServer(planContent)"
    S->>B: "openBrowser()"
    B->>S: "POST /api/deny"
    S->>H: "ReturnDecision"
    H->>C: "stdout: feedback"
```

Sources: `apps/hook/server/codex-session.ts:8-13]`, `apps/hook/server/index.ts:7-9]`

---

## Gemini CLI Integration

Gemini CLI integrates via a `BeforeTool` hook combined with policy configuration files.

### Configuration and Hooks
*   **Policy File**: Gemini CLI reads pre-tool policy declarations to intercept tool invocations or gate risky file modifications.
*   **BeforeTool Hook**: Invokes the `plannotator` binary when a tool execution matches plan-gating or review requirements.
*   **Inbox Integration**: Automatically registers `plannotator-inbox` via Gemini's native `mcp add` command interface during setup.

```mermaid
graph TD
    subgraph "GeminiCLI"
        G_Tool["BeforeTool Hook"]
        G_Policy["Policy File Rules"]
    end

    subgraph "Plannotator Binary"
        P_CLI["cli.ts Entrypoint"]
        P_Inbox["inbox-agents.ts"]
    end

    G_Tool -->|Interception| P_CLI
    G_Policy -->|Enforces| G_Tool
    P_Inbox -->|Registers MCP| G_Tool
```

Sources: `packages/server/inbox-agents.ts:1-25]`, `apps/hook/server/cli.ts:1-41]`

---

## Copilot CLI Integration

GitHub Copilot CLI utilizes a `preToolUse` hook architecture to capture tool calls and route plan validation.

### Mechanisms
*   **Session Log Parsing**: Copilot session logs are scanned to extract message history and parse agent turns.
*   **Hook Protocol**: The `preToolUse` hook evaluates exit criteria and returns control signals via standard JSON stdin/stdout protocols.

Sources: `apps/hook/server/copilot-session.ts:1-20]`, `packages/server/uninstall.ts:1-40]`

---

## Droid / Factory Integration

Droid (Factory) stores session logs in `~/.factory/sessions/`.

### Session Log Processing
Plannotator parses Droid session transcripts via `session-log.ts` to support the `annotate-last` (`!plannotator-last`) workflow.
*   **Path Resolution**: Scans project slugs derived from working directories using `projectSlugFromCwd` [apps/hook/server/session-log.ts:99-105]().
*   **Message Extraction**: Filters visible `assistant` text blocks while ignoring internal tool uses and reasoning tokens [apps/hook/server/session-log.ts:60-95]().

```mermaid
graph TD
    subgraph "Droid Environment"
        D_Sessions["~/.factory/sessions/"]
        D_Log["Session JSONL Log"]
    end

    subgraph "Plannotator Parser"
        S_Slug["projectSlugFromCwd()"]
        S_Extract["findSessionLogsForCwd()"]
    end

    D_Sessions --> D_Log
    D_Log --> S_Slug
    S_Slug --> S_Extract
```

Sources: `apps/hook/server/session-log.ts:1-37]`, `apps/hook/server/session-log.ts:99-170]`

---

## Amp Plugin Integration

Amp integrates via `@ampcode/plugin` (`apps/amp-plugin/plannotator.ts`).

### Key Functions and Commands
*   `plannotator-review`: Invokes `runPlannotator` with `["review", "--json"]` [apps/amp-plugin/plannotator.ts:66-77]().
*   `plannotator-review-target`: Prompts the user for a review target directory or PR URL using `ctx.ui.input` [apps/amp-plugin/plannotator.ts:79-100]().
*   `plannotator-annotate`: Opens the annotation UI for files or URLs [apps/amp-plugin/plannotator.ts:101-124]().
*   `plannotator-last`: Extracts the latest assistant text block from `ctx.thread` and sends it via `--stdin` or a temporary markdown file [apps/amp-plugin/plannotator.ts:125-174]().

```mermaid
graph TD
    subgraph "Amp Plugin (apps/amp-plugin/plannotator.ts)"
        A_Review["plannotator-review Command"]
        A_Annotate["plannotator-annotate Command"]
        A_Last["plannotator-last Command"]
        A_Run["runPlannotator()"]
    end

    subgraph "Plannotator CLI"
        C_Binary["plannotator binary"]
    end

    A_Review --> A_Run
    A_Annotate --> A_Run
    A_Last --> A_Run
    A_Run -->|Spawns| C_Binary
```

Sources: `apps/amp-plugin/plannotator.ts:1-188]`, `apps/amp-plugin/plannotator.test.ts:1-35]`

---

## Kiro CLI Skills

Kiro CLI installs repository automation and knowledge skills under `~/.kiro/skills/`.

### Scope
*   Includes core review and annotation actions (`plannotator-review`, `plannotator-annotate`) as well as the Inbox MCP skill (`plannotator-inbox`) [packages/server/uninstall.ts:90-101]().
*   Managed during uninstallation via specific skill directory removal rules [packages/server/uninstall.ts:90-101]().

Sources: `packages/server/uninstall.ts:90-101]`, `apps/hook/server/plannotator-skill-reference.test.ts:1-52]`

---

## Qwen Code Integration

Qwen Code integrates through settings configuration and direct MCP registration.

### Implementation Details
*   **Settings File**: Plannotator edits `~/.qwen/settings.json` (or `$QWEN_HOME/settings.json`) directly to inject the `plannotator-inbox` MCP server entry while preserving existing comments and environment variable references [packages/server/inbox-agents.ts:1-25](), `packages/server/inbox-agents-qwen.test.ts:1-25]`.
*   **Skills**: Installs specialized skills into `$QWEN_HOME/skills` [packages/server/uninstall.ts:114-122]().

```mermaid
graph TD
    subgraph "Qwen Environment"
        Q_Home["~/.qwen/ or $QWEN_HOME"]
        Q_Settings["settings.json"]
    end

    subgraph "Plannotator Server"
        I_Agent["connectInboxAgents()"]
    end

    I_Agent -->|Preserves Comments & Vars| Q_Settings
    Q_Home --> Q_Settings
```

Sources: `packages/server/inbox-agents.ts:1-25]`, `packages/server/inbox-agents-qwen.test.ts:1-122]`, `packages/server/uninstall.ts:114-122]`

---

## DeepSeek Harness (DSH) Integration

DeepSeek Harness stores sessions at `$DSH_HOME/sessions/<project-key>/<encoded-session-id>/session.v<N>.jsonl.zstd` [apps/hook/server/dsh-session.ts:1-25]().

### Session Reader Implementation
*   **Decompression**: `decompressDshLog` processes concatenated Zstd frames produced during append batches [apps/hook/server/dsh-session.ts:111-180]().
*   **Segment Encoding**: `encodeDshSegment` securely escapes path segments for session lookup [apps/hook/server/dsh-session.ts:40-56]().
*   **Message Filtering**: `getRecentDshMessages` extracts rendered text blocks while skipping reasoning and tool-call structures [apps/hook/server/dsh-session.test.ts:79-105]().

```mermaid
graph TD
    subgraph "DSH Storage ($DSH_HOME)"
        D_Root["sessions/<project-key>/<segment>/"]
        D_Zstd["session.vN.jsonl.zstd"]
    end

    subgraph "DSH Session Reader (dsh-session.ts)"
        D_Dec["decompressDshLog()"]
        D_Enc["encodeDshSegment()"]
        D_Msg["getRecentDshMessages()"]
    end

    D_Root --> D_Zstd
    D_Zstd --> D_Dec
    D_Enc --> D_Root
    D_Dec --> D_Msg
```

Sources: `apps/hook/server/dsh-session.ts:1-108]`, `apps/hook/server/dsh-session.test.ts:1-92]`

---

# Page: Setting Up the Inbox

# Setting Up the Inbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/hook/hooks/mod/inbox-contract.ts](apps/hook/hooks/mod/inbox-contract.ts)
- [apps/hook/hooks/mod/inbox-default-tools.ts](apps/hook/hooks/mod/inbox-default-tools.ts)
- [apps/hook/server/inbox-call-command.test.ts](apps/hook/server/inbox-call-command.test.ts)
- [apps/hook/server/inbox-call-command.ts](apps/hook/server/inbox-call-command.ts)
- [apps/hook/server/inbox-cli.test.ts](apps/hook/server/inbox-cli.test.ts)
- [apps/hook/server/inbox-command.ts](apps/hook/server/inbox-command.ts)
- [apps/hook/server/inbox-help.ts](apps/hook/server/inbox-help.ts)
- [apps/hook/server/inbox-mcp-shim.ts](apps/hook/server/inbox-mcp-shim.ts)
- [apps/marketing/src/content/docs/reference/inbox.md](apps/marketing/src/content/docs/reference/inbox.md)
- [docs/agent-guides/inbox-foundation.md](docs/agent-guides/inbox-foundation.md)
- [docs/agent-guides/inbox-notifications-and-agents.md](docs/agent-guides/inbox-notifications-and-agents.md)
- [packages/core/inbox-types.ts](packages/core/inbox-types.ts)
- [packages/inbox/agentsSettings.test.tsx](packages/inbox/agentsSettings.test.tsx)
- [packages/inbox/components/AgentsSettings.tsx](packages/inbox/components/AgentsSettings.tsx)
- [packages/inbox/components/EmptyState.tsx](packages/inbox/components/EmptyState.tsx)
- [packages/inbox/components/NotificationAsk.tsx](packages/inbox/components/NotificationAsk.tsx)
- [packages/inbox/components/RestartNote.tsx](packages/inbox/components/RestartNote.tsx)
- [packages/inbox/connectNextStep.test.tsx](packages/inbox/connectNextStep.test.tsx)
- [packages/inbox/connectSteps.test.ts](packages/inbox/connectSteps.test.ts)
- [packages/inbox/connectSteps.ts](packages/inbox/connectSteps.ts)
- [packages/inbox/deliveryLine.test.ts](packages/inbox/deliveryLine.test.ts)
- [packages/inbox/deliveryLine.ts](packages/inbox/deliveryLine.ts)
- [packages/inbox/harnesses.ts](packages/inbox/harnesses.ts)
- [packages/inbox/restartWarning.test.tsx](packages/inbox/restartWarning.test.tsx)
- [packages/server/inbox-agent-notes-refresh.test.ts](packages/server/inbox-agent-notes-refresh.test.ts)
- [packages/server/inbox-agent-notes.ts](packages/server/inbox-agent-notes.ts)
- [packages/server/inbox-agents-settings.test.ts](packages/server/inbox-agents-settings.test.ts)
- [packages/server/inbox-codex-wake.test.ts](packages/server/inbox-codex-wake.test.ts)
- [packages/server/inbox-codex-wake.ts](packages/server/inbox-codex-wake.ts)
- [packages/server/inbox-mcp.ts](packages/server/inbox-mcp.ts)
- [packages/server/inbox-question-openers.test.ts](packages/server/inbox-question-openers.test.ts)
- [packages/server/inbox-qwen-wake.test.ts](packages/server/inbox-qwen-wake.test.ts)
- [packages/server/inbox-qwen-wake.ts](packages/server/inbox-qwen-wake.ts)
- [packages/shared/inbox/connection.ts](packages/shared/inbox/connection.ts)
- [packages/shared/inbox/question-openers.test.ts](packages/shared/inbox/question-openers.test.ts)
- [packages/shared/inbox/question-openers.ts](packages/shared/inbox/question-openers.ts)
- [tests/e2e/inbox-first-run.spec.ts](tests/e2e/inbox-first-run.spec.ts)
- [tests/e2e/inbox-restart.spec.ts](tests/e2e/inbox-restart.spec.ts)
- [tests/e2e/notifications.spec.ts](tests/e2e/notifications.spec.ts)

</details>



## Purpose and Scope

The Plannotator Inbox is a local-first, single-instance asynchronous messaging surface designed to handle communication between AI coding agents and human reviewers [docs/agent-guides/inbox-foundation.md:1-3](). Unlike the synchronous blocking review model used for pull requests or plans, the Inbox allows agents to leave messages, questions (`:::question`), files, and guided reviews without holding active agent sessions open [docs/agent-guides/inbox-foundation.md:1-3](). 

This page documents how to configure, start, and connect the Plannotator Inbox. It covers CLI command management (`plannotator inbox` and its flags), Model Context Protocol (MCP) server registration (`packages/server/inbox-mcp.ts` [()]), first-run environment detection, notification pipelines, and the Agents Settings UI screen (`packages/inbox/components/AgentsSettings.tsx` [()]).

---

## 1. Inbox CLI Lifecycle Commands

The Inbox is controlled via subcommands of the `plannotator` CLI binary, implemented primarily in `apps/hook/server/inbox-command.ts` [()] and managed through HTTP endpoints on the local Bun server (`packages/server/inbox.ts` [()]).

The lifecycle commands and their operational behaviors are detailed below:

| Command | Description | Implementation Detail |
| :--- | :--- | :--- |
| `plannotator inbox` | Starts the Inbox in the foreground and opens it in the browser, or focuses an already running instance [docs/agent-guides/inbox-foundation.md:6-6](). | Uses `openBrowser` (`packages/server/browser.ts` [()]) which waits for the browser process. |
| `plannotator inbox --background` | Starts the Inbox detached as a background process, logs to `inbox/inbox.log`, prints its URL, and exits with `0` [docs/agent-guides/inbox-foundation.md:7-7](). | Binds loopback (`127.0.0.1`), initializes registry `inbox/inbox.json`. |
| `plannotator inbox --no-open` | Runs the server locally in the current terminal without invoking a browser tab [docs/agent-guides/inbox-foundation.md:8-8](). | Useful for containerized or headless environments. |
| `plannotator inbox --open` | Prints the active URL, starting it via the background path if dead, and attempts browser/IPC opening [docs/agent-guides/inbox-foundation.md:9-9](). | Uses `openBrowserDetached` (`packages/server/browser.ts` [()]) to avoid holding caller stdin/stdout. |
| `plannotator inbox --tailscale` | Publishes the local Inbox instance over Tailscale for remote access during this run [docs/agent-guides/inbox-foundation.md:11-11](). | Communicates with running server via `POST /api/inbox/control/tailscale`. |
| `plannotator inbox mcp` | Starts the stdio MCP proxy shim (`apps/hook/server/inbox-mcp-shim.ts` [()]) for agent integration [docs/agent-guides/inbox-foundation.md:12-12](). | Auto-starts the background server if not running [docs/agent-guides/inbox-foundation.md:14-14](). |
| `plannotator inbox call` | Executes a single programmatic Inbox action from a script, reading JSON payloads via CLI args or stdin [apps/marketing/src/content/docs/reference/inbox.md:31-31](). | Outputs result strictly as JSON for automated pipelines. |
| `plannotator inbox status` | Verifies process health, writing the URL, PID, version, and data folder path [apps/marketing/src/content/docs/reference/inbox.md:32-32](). | Exits `0` if healthy, `1` if dead, `2` if port is occupied by another process. |
| `plannotator inbox stop` | Gracefully shuts down the running Inbox server [apps/marketing/src/content/docs/reference/inbox.md:33-33](). | Validates registry PID ownership before applying `SIGTERM` then `SIGKILL`. |
| `plannotator inbox restart` | Restarts the background server instance while preserving port allocations and rotating authentication tokens [apps/marketing/src/content/docs/reference/inbox.md:34-34](). | Automatically re-establishes Tailscale publishing if the original flag was active [apps/marketing/src/content/docs/reference/inbox.md:50-50](). |

### Diagram: Inbox CLI Command Dispatcher and Lifecycle Flow

```mermaid
graph TD
  UserInput[""plannotator inbox [flags]""] --> CLIEntry[""apps/hook/server/inbox-command.ts""]
  
  CLIEntry -->|"--background"| BackgroundStart[""Start Detached Process (inbox/inbox.log)""]
  CLIEntry -->|"--open"| CheckRunning[""Check Registry inbox/inbox.json""]
  CLIEntry -->|"status"| StatusCheck[""inboxStatus() / pid check""]
  CLIEntry -->|"stop"| StopSignal[""Validate PID & Send SIGTERM/SIGKILL""]
  CLIEntry -->|"mcp"| McpShim[""apps/hook/server/inbox-mcp-shim.ts""]

  CheckRunning -->|Running| OpenBrowser[""openBrowserDetached() (packages/server/browser.ts)""]
  CheckRunning -->|Stopped| BackgroundStart
  
  BackgroundStart --> HttpServer[""packages/server/inbox.ts (Bun HTTP Server)""]
  McpShim -->|JSON-RPC Proxy| HttpServer
  
  classDef code fill:#f9f,stroke:#333,stroke-width:2px;
  class CLIEntry,HttpServer,McpShim,OpenBrowser code;
```
*Sources:* `docs/agent-guides/inbox-foundation.md:5-15`(), `apps/marketing/src/content/docs/reference/inbox.md:23-35`(), `packages/server/inbox.ts`(), `apps/hook/server/inbox-command.ts`()

---

## 2. Per-Agent MCP Registration and Model Integration

Agents interact with the Inbox via Model Context Protocol (MCP) tools served statelessly at `/mcp` [packages/server/inbox-mcp.ts:1-7]() and exposed locally through standard I/O redirection (`plannotator inbox mcp`).

### Supported MCP Tools
The tool array `INBOX_MCP_TOOLS` defines the operational capability surface exposed to agents [packages/server/inbox-mcp.ts:48-48]():
* `send_message`: Posts markdown text and structured `:::question` blocks to the active thread [apps/hook/server/inbox-default-tools.ts:11-12]()
* `read_thread`: Reads message history or lists threads (`asked_by: "anyone"`) [packages/server/inbox-mcp.ts:86-86]()
* `search`: Provides a read-only inverted text index search over historical threads and messages [docs/agent-guides/inbox-notifications-and-agents.md:3-3]()
* `resolve_message`: Archives resolved conversation threads [packages/server/inbox-mcp.ts:86-86]()
* `get_guide_brief` & `submit_guide`: Handles structured review output processing [packages/server/inbox-mcp.ts:87-87]()
* `card` & `steps`: Kanban board and workflow milestone hooks [packages/server/inbox-mcp.ts:54-67]()

### Connection Contracts and Filled Arguments
Agent connections (such as the Claude Code mod, Pi extension, and OpenCode plugin) wrap these MCP tools into a unified action named `plannotator_inbox` [packages/shared/inbox/connection.ts:35-37]() or register them directly via configuration files. Certain arguments—such as `project_path`, `agent_session`, `agent_host`, and `agent_name`—are automatically populated by the connection shim and never exposed directly in the agent's LLM schema [packages/shared/inbox/connection.ts:67-72]().

### Diagram: Agent MCP Request Data Flow

```mermaid
graph TD
  AgentProcess[""AI Agent Process (Claude Code / OpenCode / Pi)""] -->|"Stdio JSON-RPC"| McpShim[""apps/hook/server/inbox-mcp-shim.ts""]
  McpShim -->|Auto-Start Check| RegistryCheck[""Read inbox/inbox.json Registry""]
  RegistryCheck -->|Server Dead| BackgroundLaunch[""Launch inbox --background""]
  BackgroundLaunch --> HttpMcp[""POST /mcp (packages/server/inbox-mcp.ts)""]
  McpShim -->|HTTP POST| HttpMcp
  
  HttpMcp --> InboxStore[""Append-Only JSONL Store (packages/shared/inbox/store.ts)""]
  InboxStore --> ResponsePayload[""Return structuredContent & Tool Result""]
  ResponsePayload --> McpShim
  McpShim --> AgentProcess

  classDef code fill:#f9f,stroke:#333,stroke-width:2px;
  class McpShim,HttpMcp,InboxStore code;
```
*Sources:* `packages/server/inbox-mcp.ts:1-49`(), `packages/shared/inbox/connection.ts:35-74`(), `apps/hook/server/inbox-mcp-shim.ts`()

---

## 3. First-Run Connection Steps and Notifications

When running `plannotator inbox` directly in the foreground (as opposed to `--background`), Plannotator automatically scans the local machine for supported agent runtimes and hooks them into the Inbox infrastructure [apps/marketing/src/content/docs/reference/inbox.md:60-63]() unless suppressed via `PLANNOTATOR_INBOX_CONNECT=0` [apps/marketing/src/content/docs/reference/inbox.md:67-67]().

### Registry and Initialization
* **Registry File:** The first-run state is written to `inbox/inbox.json` under the Plannotator data directory (default `~/.plannotator/`). This file contains the active server port, authentication token, and process PID.
* **Auto-Discovery Table:**
  * **Claude Code:** Automatically configured via plugin manifests (requires plugin enabled) [apps/marketing/src/content/docs/reference/inbox.md:72-72]().
  * **Pi / OpenCode:** Registers `inboxTool` flags in `~/.plannotator/config.json` [apps/marketing/src/content/docs/reference/inbox.md:73-73]().
  * **DeepSeek Harness:** Links via profile configurations (`~/.dsh/profiles`) [apps/marketing/src/content/docs/reference/inbox.md:74-74]().
  * **Codex:** Registers via `codex mcp add plannotator-inbox` [apps/marketing/src/content/docs/reference/inbox.md:76-76]().

### Wake Mechanisms and Notifications
When a human user replies to an agent thread in the Inbox UI, the server dispatches a wake signal back to the originating agent session:
1. **Claude Code / Pi / OpenCode 2:** Injects a notification into the active session loop, waking the agent as a new turn [docs/agent-guides/inbox-foundation.md:10-10]().
2. **Codex:** Queues the message using `codex queue --thread=<id> --message=<text>` (`packages/server/inbox-codex-wake.ts` [()]) [packages/server/inbox-codex-wake.ts:18-19]() so that it executes on the next turn boundary without interrupting active token generation.
3. **Polling Fallback:** For other agents or detached CLI sessions, messages wait in the append-only store until retrieved via `read_thread` [docs/agent-guides/inbox-foundation.md:3-3]().

---

## 4. Agents Settings Screen

The Inbox user interface features an **Agents Settings** view (`packages/inbox/components/AgentsSettings.tsx` [()]) that allows reviewers to inspect connected harnesses, review connection statuses, and manage toggleable configurations.

### Configuration Options
* **Agent Harness Status:** Displays real-time discovery indicators for connected agents (Claude Code, OpenCode, Pi, Codex, DeepSeek Harness, Qwen, and others).
* **MCP Configuration Export:** Provides manual configuration snippets for adding the `plannotator-inbox` MCP server to custom tool setups or client JSON configurations (`~/.config/opencode/mcp.json`, etc.).
* **Connection Controls:** Toggles individual agent integration states, controlling whether auto-linking scripts execute during subsequent CLI initializations.

*Sources:* `packages/inbox/components/AgentsSettings.tsx`(), `apps/marketing/src/content/docs/reference/inbox.md:60-76`()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [apps/copilot/plugin.json](apps/copilot/plugin.json)
- [apps/dsh-plugin/package.json](apps/dsh-plugin/package.json)
- [apps/hook/.claude-plugin/plugin.json](apps/hook/.claude-plugin/plugin.json)
- [apps/opencode-plugin/package.json](apps/opencode-plugin/package.json)
- [apps/pi-extension/package.json](apps/pi-extension/package.json)
- [apps/pi-extension/server/reference.ts](apps/pi-extension/server/reference.ts)
- [apps/pi-extension/server/serverAnnotate.ts](apps/pi-extension/server/serverAnnotate.ts)
- [apps/pi-extension/server/serverPlan.ts](apps/pi-extension/server/serverPlan.ts)
- [apps/pi-extension/server/serverReview.ts](apps/pi-extension/server/serverReview.ts)
- [apps/pi-extension/vendor.sh](apps/pi-extension/vendor.sh)
- [openpackage.yml](openpackage.yml)
- [package.json](package.json)
- [packages/review-editor/App.tsx](packages/review-editor/App.tsx)
- [packages/server/annotate.ts](packages/server/annotate.ts)
- [packages/server/index.ts](packages/server/index.ts)
- [packages/server/package.json](packages/server/package.json)
- [packages/server/reference-handlers.ts](packages/server/reference-handlers.ts)
- [packages/server/review.ts](packages/server/review.ts)
- [packages/shared/package.json](packages/shared/package.json)

</details>



Plannotator uses a layered architecture designed for local-first execution, privacy, and seamless integration with AI coding agents. The system bridges the gap between the agent's internal plan state and the developer's mental model through an interactive visual interface.

## Three-Layer Design

The system is organized into distinct layers that handle integration, communication, and user interaction:

1.  **Agent Integration Layer**: Specialized plugins for Claude Code, OpenCode, Pi, Gemini CLI, Copilot CLI, Droid, Amp, and Kiro CLI. These components register tools (like `submit_plan`) or hooks (like `ExitPlanMode`, `BeforeTool`, `preToolUse`, or `PermissionRequest`) to intercept agent actions.
2.  **Ephemeral Server Layer**: Local Bun-based HTTP servers spawned on-demand. These servers host plan/review data, serve the UI, and wait for a user decision before returning structured feedback to the agent.
3.  **Browser SPA Layer**: Single-file React applications (`index.html`) that provide visual annotation and review interfaces.

Sources: [package.json:1-34](), [apps/opencode-plugin/package.json:34-40](), [packages/server/package.json:8-45]()

## System Components

### High-Level Architecture

The following diagram illustrates how Plannotator sits between the AI Agent and the Developer, using a server-driven review lifecycle.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Agent["AI Agent (Claude/OpenCode/Pi/Gemini/Droid/Amp/Kiro)"]
        PlanMD["Plan Markdown"]
    end

    subgraph "Code Entity Space"
        Plugin["Integration Plugin<br/>@plannotator/opencode<br/>@plannotator/pi-extension<br/>@plannotator/hooks"]
        Server["DecisionServer<br/>startPlannotatorServer()<br/>startAnnotateServer()<br/>startReviewServer()"]
        SPA["Browser SPA<br/>packages/editor/App.tsx<br/>packages/review-editor/App.tsx"]
    end

    Agent -->|"Generates"| PlanMD
    Agent -->|"Triggers"| Plugin
    Plugin -->|"Spawns"| Server
    Server -->|"Serves"| SPA
    SPA -->|"GET /api/plan"| Server
    
    Developer["Developer"] -->|"Annotates"| SPA
    SPA -->|"POST /api/approve"| Server
    Server -->|"Resolves Promise"| Plugin
    Plugin -->|"Returns Feedback"| Agent
```

**Description**: This diagram bridges natural language plans with code entities. Functions like `startPlannotatorServer` in `packages/server/index.ts` and `startReviewServer` in `packages/server/review.ts` manage state and lifecycle, while `ReviewApp.tsx` and `App.tsx` render the visual UI.

Sources: [packages/server/package.json:8-27](), [packages/server/index.ts:1-15](), [packages/review-editor/App.tsx:9-16]()

### Detailed System Overview
For a deep dive into the high-level architectural narrative, local-first design philosophy, the blocking review model vs. the asynchronous Inbox model, and optional sharing infrastructure, see **[System Overview](#3.1)**.

## Monorepo Structure

Plannotator is built as a Bun workspaces monorepo containing multiple apps and shared packages.

| Workspace | Purpose | Key Entities |
|:---|:---|:---|
| `apps/hook` | Claude Code integration | `plannotator` binary, `ExitPlanMode` hook |
| `apps/opencode-plugin` | OpenCode integration | `submit_plan` tool, `PlannotatorPlugin` |
| `apps/pi-extension` | Pi Agent integration | `pi-extension`, tool gating logic |
| `apps/copilot` | Copilot CLI integration | `preToolUse` hook, `plugin.json` |
| `packages/ui` | Shared React components | `Viewer`, `AnnotationPanel`, `DecisionControl` |
| `packages/server` | Shared Bun server logic | `Bun.serve`, API routes, port selection |
| `packages/editor` | Main SPA Application | `App.tsx`, state management |
| `packages/review-editor`| Code Review SPA | `ReviewApp`, `DiffViewer`, `FileTree` |

For a complete map of workspace definitions, npm package names, and dependency graphs, see **[Monorepo Structure](#3.2)**.

Sources: [package.json:19-22](), [apps/opencode-plugin/package.json:2-30](), [packages/server/package.json:1-45]()

## Integration and Communication

### Agent Integration Model
Integrations follow a common pattern involving tool/hook registration, a `waitForDecision` promise, exit codes, and result files. For details, see **[Agent Integration Model](#3.3)**.

Sources: [packages/server/index.ts:90-125](), [packages/review-editor/App.tsx:18-28]()

### Server Architecture
The local HTTP servers (`plan`, `review`, `annotate`, and `inbox`) manage their own lifecycle, dynamic port selection with self-preemption, and static asset serving. For details, see **[Server Architecture](#3.4)**.

Sources: [packages/server/package.json:8-45](), [packages/server/index.ts:1-25](), [packages/server/review.ts:1-25]()

```mermaid
graph LR
    subgraph "Integration Interface"
        SubmitPlan["submit_plan<br/>apps/opencode-plugin"]
        ClaudeHook["ExitPlanMode Hook<br/>apps/hook"]
        CopilotHook["preToolUse Hook<br/>apps/copilot"]
        PiExtension["exit_plan_mode Tool<br/>apps/pi-extension"]
    end

    subgraph "Server Implementation"
        BaseServer["startPlannotatorServer<br/>packages/server/index.ts"]
        ReviewServer["startReviewServer<br/>packages/server/review.ts"]
        AnnotateServer["startAnnotateServer<br/>packages/server/annotate.ts"]
    end

    SubmitPlan --> BaseServer
    ClaudeHook --> BaseServer
    CopilotHook --> BaseServer
    PiExtension --> BaseServer
    
    BaseServer -->|"Serves"| SPA["index.html<br/>(Bundled SPA)"]
```

**Description**: This diagram displays the flow from various agent integration points into the core server implementations (`packages/server/index.ts`, `packages/server/review.ts`, `packages/server/annotate.ts`) which serve the frontend bundles.

Sources: [packages/server/package.json:8-18](), [packages/server/index.ts:1-15](), [packages/server/review.ts:1-20]()

### Version Control Integration
Plannotator generates diffs and interacts with version control using adapters for Git, Jujutsu (jj), GitButler, and Perforce (p4). For details, see **[Version Control Integration](#3.5)**.

Sources: [packages/server/review.ts:30-65](), [packages/server/package.json:16-19]()

---

# Page: System Overview

# System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [apps/copilot/plugin.json](apps/copilot/plugin.json)
- [apps/dsh-plugin/package.json](apps/dsh-plugin/package.json)
- [apps/hook/.claude-plugin/plugin.json](apps/hook/.claude-plugin/plugin.json)
- [apps/hook/hooks/mod/inbox-contract.ts](apps/hook/hooks/mod/inbox-contract.ts)
- [apps/hook/hooks/mod/inbox-default-tools.ts](apps/hook/hooks/mod/inbox-default-tools.ts)
- [apps/hook/server/cli.test.ts](apps/hook/server/cli.test.ts)
- [apps/hook/server/cli.ts](apps/hook/server/cli.ts)
- [apps/hook/server/inbox-help.ts](apps/hook/server/inbox-help.ts)
- [apps/hook/server/index.ts](apps/hook/server/index.ts)
- [apps/marketing/src/content/docs/reference/inbox.md](apps/marketing/src/content/docs/reference/inbox.md)
- [apps/opencode-plugin/commands.ts](apps/opencode-plugin/commands.ts)
- [apps/opencode-plugin/package.json](apps/opencode-plugin/package.json)
- [apps/pi-extension/README.md](apps/pi-extension/README.md)
- [apps/pi-extension/index.ts](apps/pi-extension/index.ts)
- [apps/pi-extension/package.json](apps/pi-extension/package.json)
- [apps/pi-extension/plannotator-browser.ts](apps/pi-extension/plannotator-browser.ts)
- [apps/pi-extension/plannotator-events.ts](apps/pi-extension/plannotator-events.ts)
- [apps/skills/core/plannotator/SKILL.md](apps/skills/core/plannotator/SKILL.md)
- [docs/agent-guides/inbox-foundation.md](docs/agent-guides/inbox-foundation.md)
- [docs/agent-guides/inbox-notifications-and-agents.md](docs/agent-guides/inbox-notifications-and-agents.md)
- [openpackage.yml](openpackage.yml)
- [package.json](package.json)
- [packages/core/inbox-types.ts](packages/core/inbox-types.ts)
- [packages/server/inbox-agent-notes-refresh.test.ts](packages/server/inbox-agent-notes-refresh.test.ts)
- [packages/server/inbox-agent-notes.ts](packages/server/inbox-agent-notes.ts)
- [packages/server/inbox-mcp.ts](packages/server/inbox-mcp.ts)
- [packages/server/package.json](packages/server/package.json)
- [packages/shared/inbox/connection.ts](packages/shared/inbox/connection.ts)

</details>



Plannotator is a local-first interactive review, annotation, and agent-messaging surface that sits between AI coding agents (such as Claude Code, OpenCode, Pi, Codex, Gemini CLI, Copilot CLI, Droid, Amp, Kiro CLI, DeepSeek Harness, and Qwen) and developers [package.json:1-10](), [apps/hook/server/index.ts:1-85](). It solves the "terminal scroll-back" problem by intercepting agent workflows during planning, code review, or arbitrary document annotation, rendering a rich browser-based Single Page Application (SPA), and returning structured feedback or decisions back to the agent [apps/hook/server/index.ts:1-85](), [apps/pi-extension/index.ts:1-17]().

This document details the layered architectural design of Plannotator, contrasting the synchronous blocking review model with the asynchronous Inbox messaging model, and outlining local-first guarantees alongside optional tailnet and sharing infrastructure.

Sources: [package.json:1-10](), [apps/hook/server/index.ts:1-85](), [apps/pi-extension/index.ts:1-17]()

---

## Architectural Principles & Local-First Design

Plannotator's architecture adheres to strict local-first and ephemeral design principles to ensure developer privacy, zero external infrastructure overhead, and high concurrency across agent sessions:

* **Local-First Storage and Binding**: All servers bind exclusively to the local loopback interface (`127.0.0.1`) and store session data, plans, annotations, and the Inbox store locally under the user's Plannotator data directory (`~/.plannotator/`) [docs/agent-guides/inbox-foundation.md:1-15]().
* **Ephemeral Server Lifecycle**: Each review session dynamically spawns an independent HTTP server running on Bun (`Bun.serve()`), selecting a random free port (or falling back to a fixed port in remote/SSH environments like port `19432`) [apps/hook/server/index.ts:80-84](), [packages/server/package.json:1-45]().
* **Zero Backend for Small Payloads**: Small plans and review states are compressed and encoded entirely within the URL hash fragment, requiring zero backend persistence or third-party servers [README.md:142-153](). Larger payloads utilize end-to-end encryption via a zero-knowledge paste service [README.md:142-153]().

Sources: [apps/hook/server/index.ts:80-84](), [packages/server/package.json:1-45](), [docs/agent-guides/inbox-foundation.md:1-15]()

---

## The Blocking Review Model vs. The Asynchronous Inbox Model

Plannotator provides two distinct interaction models depending on whether an immediate blocking decision or asynchronous collaboration is required:

1. **The Blocking Review Model (Plan Review & Code Review)**:
   - Used for `ExitPlanMode` hooks (`apps/hook/server/index.ts`), tool-based plan submissions (`apps/opencode-plugin`), and `/plannotator-review` diff evaluations.
   - The agent's process or tool execution blocks via a promise-based waiting mechanism (`waitForDecision`) while the user inspects the plan or diff in the browser.
   - The decision (`approve`, `deny` with annotations, or request changes) is serialized back to stdout or tool result payloads, allowing the agent to immediately resume work [apps/hook/server/index.ts:1-85]().

2. **The Asynchronous Inbox Model**:
   - Built on a single long-lived local server instance per machine (`packages/server/inbox.ts`) backed by an append-only JSONL event/message store (`packages/shared/inbox/store.ts`) [docs/agent-guides/inbox-foundation.md:1-10]().
   - Agents drop messages, `:::question` blocks, files, and guided reviews into the Inbox without holding agent sessions open [docs/agent-guides/inbox-foundation.md:1-10]().
   - Developers review and reply asynchronously. Pressing **Send** dispatches the reply back to the requesting agent session via platform-specific wake mechanisms (such as Claude Code, Pi, or OpenCode turn resumption) or poll-based `read_thread` MCP calls [docs/agent-guides/inbox-foundation.md:1-10]().

Sources: [apps/hook/server/index.ts:1-85](), [docs/agent-guides/inbox-foundation.md:1-10](), [packages/server/package.json:35-45]()

---

## System Architecture & Code Entity Mapping

To bridge natural language concepts to the underlying codebase, the following diagram maps high-level agent integrations and system surfaces to their precise TypeScript modules, server factories, and route handlers.

### Diagram: System Components to Code Entities

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AgentClaude["Claude Code Agent"]
        AgentOpenCode["OpenCode Agent"]
        AgentPi["Pi Coding Agent"]
        UserBrowser["Developer Browser SPA"]
    end

    subgraph "CodeEntitySpace"
        HookLauncher["apps/hook/server/index.ts\n(startPlannotatorServer)"]
        OpenCodePlugin["apps/opencode-plugin/index.ts\n(@plannotator/opencode)"]
        PiExtension["apps/pi-extension/index.ts\n(@plannotator/pi-extension)"]
        
        subgraph "ServerLayer"
            PlanServer["packages/server/index.ts\n(Plan Review HTTP)"]
            ReviewServer["packages/server/review.ts\n(Code Review HTTP)"]
            AnnotateServer["packages/server/annotate.ts\n(Document/HTML HTTP)"]
            InboxServer["packages/server/inbox.ts\n(Async Inbox Server)"]
        end

        subgraph "StorageAndStore"
            StorageMod["packages/server/storage.ts\n(Plan Versioning)"]
            InboxStore["packages/shared/inbox/store.ts\n(JSONL Append Store)"]
        end
    end

    AgentClaude -->|"PermissionRequest Hook"| HookLauncher
    AgentOpenCode -->|"submit_plan tool"| OpenCodePlugin
    AgentPi -->|"exit_plan_mode tool"| PiExtension

    HookLauncher -->|"spawns"| PlanServer
    OpenCodePlugin -->|"delegates"| PlanServer
    PiExtension -->|"invokes"| PlanServer

    UserBrowser -->|"GET /api/plan"| PlanServer
    UserBrowser -->|"GET /api/review"| ReviewServer
    UserBrowser -->|"GET /api/inbox"| InboxServer

    PlanServer -->|"reads/writes"| StorageMod
    InboxServer -->|"appends"| InboxStore
```

Sources: [apps/hook/server/index.ts:85-115](), [apps/opencode-plugin/package.json:1-45](), [apps/pi-extension/index.ts:1-55](), [packages/server/package.json:1-45]()

---

## Data Flow & Core Execution Paths

Data flows from agent planning outputs through ephemeral parsing, local server state management, and UI rendering back to structured decision outputs.

### Diagram: Plan and Inbox Data Flow

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        AgentInput["Agent Plan Markdown / Message"]
    end

    subgraph "CodeEntitySpace"
        StdinParser["apps/hook/server/index.ts\n(Stdin / Tool Arguments Parser)"]
        CoreParser["packages/core/src/parser\n(parseMarkdownToBlocks)"]
        ServerStorage["packages/server/storage.ts\n(Plan State Persistence)"]
        ReactViewer["packages/ui/src/Viewer.tsx\n(BlockRenderer & Annotations)"]
        DecisionHandler["packages/server/index.ts\n(POST /api/approve & /api/deny)"]
    end

    subgraph "OutputSpace"
        StdoutResult["Structured JSON / Exit Code"]
    end

    AgentInput --> StdinParser
    StdinParser --> CoreParser
    CoreParser --> ServerStorage
    ServerStorage --> ReactViewer
    ReactViewer -->|"User Annotation / Decision"| DecisionHandler
    DecisionHandler --> StdoutResult
```

Sources: [apps/hook/server/index.ts:1-120](), [packages/server/package.json:35-45](), [package.json:46-50]()

---

## Optional Sharing and Tailnet Infrastructure

When local review requires multi-device access or remote team collaboration, Plannotator provides optional infrastructure layers:

* **Remote Mode & Port Forwarding**: Controlled via `PLANNOTATOR_REMOTE=1`, disabling automatic system browser spawning and binding to fixed ports (e.g., `19432`) to support SSH port forwarding and containerized devcontainers [apps/hook/server/index.ts:80-84]().
* **Tailscale Integration**: The `--tailscale` flag on CLI commands (such as `plannotator inbox --tailscale` or review server startup) programmatically invokes `enableTailscaleServe()` (`packages/server/tailscale-serve.ts`) and `announceTailscaleSession()` (`packages/server/tailscale-serve.ts`) to publish ephemeral local endpoints securely over the user's tailnet [apps/hook/server/index.ts:130-140]().
* **Encrypted Paste Service**: Zero-knowledge sharing encodes and encrypts payloads client-side with AES-256-GCM before publishing via `writeRemoteShareLink()` (`packages/server/share-url.ts`) [apps/hook/server/index.ts:130-140]().

Sources: [apps/hook/server/index.ts:80-140](), [packages/server/package.json:20-45]()

---

# Page: Monorepo Structure

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [apps/copilot/plugin.json](apps/copilot/plugin.json)
- [apps/dsh-plugin/package.json](apps/dsh-plugin/package.json)
- [apps/guides-show/package.json](apps/guides-show/package.json)
- [apps/hook/.claude-plugin/plugin.json](apps/hook/.claude-plugin/plugin.json)
- [apps/hook/package.json](apps/hook/package.json)
- [apps/inbox/package.json](apps/inbox/package.json)
- [apps/marketing/package.json](apps/marketing/package.json)
- [apps/opencode-plugin/package.json](apps/opencode-plugin/package.json)
- [apps/paste-service/package.json](apps/paste-service/package.json)
- [apps/pi-extension/package.json](apps/pi-extension/package.json)
- [apps/portal/package.json](apps/portal/package.json)
- [apps/relay/package.json](apps/relay/package.json)
- [apps/review/package.json](apps/review/package.json)
- [apps/telemetry/package.json](apps/telemetry/package.json)
- [apps/waitlist-service/package.json](apps/waitlist-service/package.json)
- [bun.lock](bun.lock)
- [docs/agent-guides/guides-and-shared-ui.md](docs/agent-guides/guides-and-shared-ui.md)
- [openpackage.yml](openpackage.yml)
- [package.json](package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/review-editor/package.json](packages/review-editor/package.json)
- [packages/server/package.json](packages/server/package.json)
- [packages/ui/HANDOFF.md](packages/ui/HANDOFF.md)
- [packages/ui/README.md](packages/ui/README.md)
- [packages/ui/package.json](packages/ui/package.json)

</details>



This page documents the layout of the Plannotator repository as a Bun workspaces monorepo. It details the workspaces contained within `apps/` and `packages/`, their npm package names, roles, export maps, and the internal dependency graph.

Sources: [package.json:19]()

---

## Bun Workspaces Layout

The monorepo root `package.json` defines two workspace globs (`apps/*` and `packages/*`) [package.json:19](). Below is the complete catalog of workspaces, including all required packages (`core`, `ui`, `shared`, `server`, `editor`, `review-editor`, `inbox`, `ai`, `references`, `acp-client`, `t3-code`, `guide-viewer`) and applications.

### Shared Packages (`packages/`)

| Directory | npm Package Name | Role & Implementation Details |
|---|---|---|
| `packages/core` | `@plannotator/core` | Browser-safe, zero-dependency package holding pure utilities and types shared between UI and server [packages/ui/HANDOFF.md:11](). |
| `packages/ui` | `@plannotator/ui` | React component library containing the Viewer, Annotation tools, and the host-override seam entry point (`configurePlannotatorUI`) [packages/ui/package.json:2-3](), [packages/ui/HANDOFF.md:13](). |
| `packages/shared` | `@plannotator/shared` | Node/git/server logic, re-exporting core modules via one-line shims to maintain backward compatibility [packages/ui/HANDOFF.md:24](). |
| `packages/server` | `@plannotator/server` | Shared Bun HTTP server implementations, git/vcs adapters, storage, and MCP handlers [packages/server/package.json:2-5](). |
| `packages/editor` | `@plannotator/editor` | Core Plan Review application logic and state management. |
| `packages/review-editor` | `@plannotator/review-editor` | Core Code Review application logic, dockview workspace, and diff viewer [packages/ui/HANDOFF.md:45](). |
| `packages/inbox` | `@plannotator/inbox` | Asynchronous messaging surface, SSE multiplexing, and thread store logic. |
| `packages/ai` | `@plannotator/ai` | Shared SDK abstractions for provider adapters (Claude Agent SDK, OpenCode SDK). |
| `packages/references` | `@plannotator/references` | Adapters for GitHub, GitLab, and Linear integration references [packages/server/package.json:35-36](). |
| `packages/acp-client` | `@agentclientprotocol/sdk` | Agent Client Protocol communication layer and client bindings. |
| `packages/t3-code` | `@plannotator/t3-code` | Integration utilities and code structures for T3 Code [package.json:34](). |
| `packages/guide-viewer` | `@plannotator/guide-viewer` | Portable guided review viewer and snapshot renderer [packages/ui/HANDOFF.md:44](). |

Sources: [package.json:19](), [packages/ui/HANDOFF.md:11](), [packages/server/package.json:2-5]()

### Applications (`apps/`)

| Directory | npm Package Name | Role & Implementation Details |
|---|---|---|
| `apps/hook` | `@plannotator/hooks` | CLI tool and Vite SPA for Claude Code integration, exports the `plannotator` binary [package.json:8-9](), [bun.lock:62](). |
| `apps/opencode-plugin` | `@plannotator/opencode` | Plugin for OpenCode; bundles plan/review SPAs as embedded HTML [apps/opencode-plugin/package.json:1-4](). |
| `apps/pi-extension` | `@plannotator/pi-extension` | Extension for the Pi coding agent; uses generated shared logic [apps/pi-extension/package.json:2-5](). |
| `apps/portal` | `@plannotator/portal` | Web-based share portal for viewing plans without a local agent [bun.lock:171](). |
| `apps/review` | `@plannotator/review` | Standalone Vite SPA focused on code review and diffing [bun.lock:199](). |
| `apps/inbox` | `@plannotator/inbox-app` | Standalone React SPA for the asynchronous Inbox application [bun.lock:85](). |
| `apps/guides-show` | `@plannotator/guides-show` | Cloudflare Workers / static site for hosting portable guided reviews [bun.lock:39](). |
| `apps/vscode-extension` | `plannotator-webview` | VS Code extension for browser interception and integrated UI [bun.lock:148-150](). |
| `apps/copilot` | N/A | Plugin for GitHub Copilot CLI integration [apps/copilot/plugin.json:1-4](). |
| `apps/paste-service` | `@plannotator/paste-service` | Cloudflare Workers service for short URL sharing [bun.lock:140](). |
| `apps/marketing` | `@plannotator/marketing` | Astro-based marketing site and documentation [bun.lock:110](). |

Sources: [apps/opencode-plugin/package.json:1-4](), [apps/pi-extension/package.json:1-5](), [bun.lock:39-199]()

---

## Internal Dependency Graph

The following diagram bridges the natural language conceptual architecture to actual code entities by mapping shared packages (`packages/core`, `packages/ui`, `packages/server`) and application workspaces to their workspace dependencies.

```mermaid
graph TD
  subgraph "CodeEntitySpace_Packages"
    core["packages/core"]
    shared["packages/shared"]
    ui["packages/ui"]
    server["packages/server"]
    ai["packages/ai"]
    editor["packages/editor"]
    reditor["packages/review-editor"]
    inboxPkg["packages/inbox"]
    guideViewer["packages/guide-viewer"]
  end

  subgraph "CodeEntitySpace_Apps"
    hook["apps/hook"]
    opencode["apps/opencode-plugin"]
    pi["apps/pi-extension"]
    review["apps/review"]
  end

  shared --> core
  ui --> core
  ui --> ai
  server --> core
  server --> shared
  editor --> ui
  editor --> shared
  reditor --> ui
  reditor --> shared
  inboxPkg --> ui
  inboxPkg --> core
  guideViewer --> core

  hook --> server
  hook --> editor
  hook --> ui
  hook --> inboxPkg
  opencode --> server
  pi --> shared
  review --> reditor
  review --> server
```

Sources: [packages/server/package.json:50-62](), [packages/ui/package.json:67-105](), [bun.lock:43-192]()

---

## Build Artifact Flow and SPA Embedding

Plannotator compiles React SPAs via Vite and copies the resulting HTML bundles into plugin directories. This enables local Bun servers to serve the entire UI directly from disk.

The mapping between build script targets and destination assets is illustrated below:

```mermaid
graph LR
  subgraph "CodeEntitySpace_BuildOutputs"
    viteHook["apps/hook/dist/index.html"]
    viteReview["apps/review/dist/index.html"]
  end

  subgraph "CodeEntitySpace_Targets"
    opencodeTarget["apps/opencode-plugin/plannotator.html"]
    opencodeReviewTarget["apps/opencode-plugin/review-editor.html"]
    piTarget["apps/pi-extension/plannotator.html"]
    piReviewTarget["apps/pi-extension/review-editor.html"]
  end

  viteHook -->|"cp ../hook/dist/index.html"| opencodeTarget
  viteReview -->|"cp ../review/dist/index.html"| opencodeReviewTarget
  viteHook -->|"cp ../hook/dist/index.html"| piTarget
  viteReview -->|"cp review.html"| piReviewTarget
```

Sources: [apps/opencode-plugin/package.json:43](), [apps/pi-extension/package.json:65]()

---

## Package Export Maps

Packages like `@plannotator/server` and `@plannotator/ui` utilize explicit export maps in their `package.json` files to control module resolution and API surfaces.

### `@plannotator/server` Export Map
*   `.`: `index.ts` [packages/server/package.json:9]()
*   `./review`: `review.ts` [packages/server/package.json:10]()
*   `./annotate`: `annotate.ts` [packages/server/package.json:11]()
*   `./storage`: `storage.ts` [packages/server/package.json:15]()
*   `./git`: `git.ts` [packages/server/package.json:16]()
*   `./sessions`: `sessions.ts` [packages/server/package.json:28]()
*   `./inbox`: `inbox.ts` [packages/server/package.json:37]()

Sources: [packages/server/package.json:8-45]()

### `@plannotator/ui` Export Map
*   `./components/*`: Component modules [packages/ui/package.json:7]()
*   `./utils/*`: UI utility functions [packages/ui/package.json:25]()
*   `./hooks/*`: React hooks [packages/ui/package.json:27]()
*   `./configure`: `configure.ts` (exposing `configurePlannotatorUI`) [packages/ui/package.json:31](), [packages/ui/HANDOFF.md:12]()

Sources: [packages/ui/package.json:6-38]()

---

## Root Build and Typecheck Pipeline

Centralized scripts in the root `package.json` coordinate monorepo builds and verification checks [package.json:23-50]().

| Script | Command | Purpose |
|---|---|---|
| `build` | `bun run build:review && ...` | Production build across core applications and plugins [package.json:36]() |
| `typecheck` | `tsc --noEmit -p ...` | Runs TypeScript checks across all packages and workspaces [package.json:46]() |
| `test` | `bun test` | Executes test suites using the native Bun test runner [package.json:43]() |

Sources: [package.json:23-50]()

---

# Page: Agent Integration Model

# Agent Integration Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/hook/hooks/mod/bridge.test.ts](apps/hook/hooks/mod/bridge.test.ts)
- [apps/hook/hooks/mod/bridge.ts](apps/hook/hooks/mod/bridge.ts)
- [apps/hook/hooks/mod/controller.test.ts](apps/hook/hooks/mod/controller.test.ts)
- [apps/hook/hooks/mod/controller.ts](apps/hook/hooks/mod/controller.ts)
- [apps/hook/hooks/mod/inbox-ask.test.ts](apps/hook/hooks/mod/inbox-ask.test.ts)
- [apps/hook/hooks/mod/inbox-session-label.test.ts](apps/hook/hooks/mod/inbox-session-label.test.ts)
- [apps/hook/hooks/mod/inbox.ts](apps/hook/hooks/mod/inbox.ts)
- [apps/hook/hooks/mod/launch.test.ts](apps/hook/hooks/mod/launch.test.ts)
- [apps/hook/hooks/mod/launch.ts](apps/hook/hooks/mod/launch.ts)
- [apps/hook/hooks/mod/plan.ts](apps/hook/hooks/mod/plan.ts)
- [apps/hook/hooks/mod/register.test.ts](apps/hook/hooks/mod/register.test.ts)
- [apps/hook/hooks/mod/register.ts](apps/hook/hooks/mod/register.ts)
- [apps/hook/hooks/mod/testing/claude-session.ts](apps/hook/hooks/mod/testing/claude-session.ts)
- [apps/hook/hooks/mod/testing/fake-host.ts](apps/hook/hooks/mod/testing/fake-host.ts)
- [apps/hook/hooks/mod/tool.ts](apps/hook/hooks/mod/tool.ts)
- [apps/hook/hooks/mod/turns.test.ts](apps/hook/hooks/mod/turns.test.ts)
- [apps/hook/hooks/mod/turns.ts](apps/hook/hooks/mod/turns.ts)
- [apps/hook/server/detect-origin.test.ts](apps/hook/server/detect-origin.test.ts)
- [apps/hook/server/detect-origin.ts](apps/hook/server/detect-origin.ts)
- [apps/hook/server/sessions-cli.test.ts](apps/hook/server/sessions-cli.test.ts)
- [apps/hook/server/sessions-output.ts](apps/hook/server/sessions-output.ts)
- [apps/hook/tests/register.test.ts](apps/hook/tests/register.test.ts)
- [apps/marketing/src/content/docs/guides/custom-feedback.md](apps/marketing/src/content/docs/guides/custom-feedback.md)
- [apps/opencode-plugin/embedded.ts](apps/opencode-plugin/embedded.ts)
- [apps/opencode-plugin/inbox-v2-label.test.ts](apps/opencode-plugin/inbox-v2-label.test.ts)
- [apps/opencode-plugin/plan-review-lifecycle.test.ts](apps/opencode-plugin/plan-review-lifecycle.test.ts)
- [apps/opencode-plugin/session-registry.test.ts](apps/opencode-plugin/session-registry.test.ts)
- [apps/opencode-plugin/session-registry.ts](apps/opencode-plugin/session-registry.ts)
- [apps/pi-extension/inbox-session-label.test.ts](apps/pi-extension/inbox-session-label.test.ts)
- [apps/pi-extension/plannotator-tool.test.ts](apps/pi-extension/plannotator-tool.test.ts)
- [docs/agent-guides/claude-code-mod.md](docs/agent-guides/claude-code-mod.md)
- [packages/core/agents.test.ts](packages/core/agents.test.ts)
- [packages/core/agents.ts](packages/core/agents.ts)
- [packages/server/inbox-session-label.test.ts](packages/server/inbox-session-label.test.ts)
- [packages/server/sessions.test.ts](packages/server/sessions.test.ts)
- [packages/server/sessions.ts](packages/server/sessions.ts)
- [packages/shared/plannotator-tool.test.ts](packages/shared/plannotator-tool.test.ts)
- [packages/shared/plannotator-tool.ts](packages/shared/plannotator-tool.ts)
- [packages/shared/prompts-integration.test.ts](packages/shared/prompts-integration.test.ts)
- [packages/shared/prompts.test.ts](packages/shared/prompts.test.ts)
- [packages/shared/prompts.ts](packages/shared/prompts.ts)
- [tests/helpers/inbox-ask-window.ts](tests/helpers/inbox-ask-window.ts)
- [tests/manual/inbox-ask-claude.ts](tests/manual/inbox-ask-claude.ts)

</details>



## Purpose and Scope
This page details the internal architecture and common mechanics shared across all Plannotator agent integrations. It covers tool and hook registration, the `waitForDecision` synchronization pattern, exit codes and host result files, origin detection, feedback serialization via `@plannotator/shared/prompts`, agent switching, and the non-blocking Claude Code mod turn/bridge architecture.

Sources: [apps/hook/hooks/mod/register.ts:1-83](), [apps/opencode-plugin/embedded.ts:1-36](), [packages/shared/prompts.ts:1-35]()

---

## 1. Tool and Hook Registration Model

Integrations bridge external AI agent hosts to local Plannotator servers via hooks, native tool registrations, or extension APIs. The core integration pattern standardizes how agent runtimes discover capabilities like `submit_plan`, `ExitPlanMode`, and the unified `plannotator` agent tool (`PLANNOTATOR_TOOL_NAME`).

### Registration Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Agent["AI Agent Runtime"]
        Reviewer["Human Reviewer"]
    end

    subgraph "CodeEntitySpace"
        RegisterTS["apps/hook/hooks/mod/register.ts"]
        EmbeddedTS["apps/opencode-plugin/embedded.ts"]
        PlannotatorTool["packages/shared/plannotator-tool.ts"]
        
        RegisterTS -->|"$.tool.register()"| ClaudeMod["Claude Code Mod"]
        EmbeddedTS -->|"runEmbeddedPlanReview()"| OpenCodeServer["OpenCode Server"]
        PlannotatorTool -->|"PLANNOTATOR_TOOL_NAME"| ToolContract["Tool Definition Schema"]
    end

    Agent -->|"Calls Tool / Hook"| ToolContract
    Reviewer -->|"Browser Interaction"| OpenCodeServer
```
Sources: [apps/hook/hooks/mod/register.ts:37-83](), [apps/opencode-plugin/embedded.ts:79-108](), [packages/shared/plannotator-tool.ts:68-84]()

The `plannotator` tool schema defines standard actions (`annotate`, `review`, `last`, `list`, `close`) with strict input parameters validated across all hosts [packages/shared/plannotator-tool.ts:70-84]().

Sources: [packages/shared/plannotator-tool.ts:68-117]()

---

## 2. The `waitForDecision` Promise & Server Lifecycle

When an agent initiates a review (such as a plan review or annotate session), the server binds to a local port and exposes a synchronization primitive: `waitForDecision()`. This promise remains pending until the reviewer submits an approval or denial through the browser UI.

### Server Lifecycle and Decision Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent Runtime"
    participant Plugin as "Plugin / Hook"
    participant Server as "packages/server (startPlannotatorServer)"
    participant Browser as "Web SPA UI"

    Agent->>Plugin: "Trigger plan check / review"
    Plugin->>Server: "startPlannotatorServer({ plan, origin })"
    Server-->>Plugin: "PlanServerResult { waitForDecision, stop }"
    Server->>Browser: "onReady() -> Launch Browser UI"
    Browser->>Server: "POST /api/approve or /api/deny"
    Server->>Server: "resolveDecision(result)"
    Server-->>Plugin: "waitForDecision() resolves"
    Plugin->>Agent: "Deliver structured feedback prompt"
    Plugin->>Server: "server.stop()"
```
Sources: [apps/opencode-plugin/embedded.ts:79-130](), [packages/server/sessions.ts:26-42]()

For embedded hosts like OpenCode, servers run within the host process, registering themselves via session management utilities [packages/server/sessions.ts:200-218]() to allow tab discovery without blocking extension host threads.

Sources: [apps/opencode-plugin/embedded.ts:79-130](), [packages/server/sessions.ts:200-218]()

---

## 3. Exit Codes, Result Files, and Detached Launches

In environments like Claude Code with advanced function hooks (`apps/hook/hooks/mod/register.ts`), hook execution budgets are strictly time-limited (typically 10 seconds). To prevent blocking the agent runtime during long review sessions, Plannotator implements a **detached launch model** (`docs/agent-guides/claude-code-mod.md`).

### Detached Launch File Layout
The wrapper spawns the `plannotator` CLI in the background, writing state files to a session-specific directory under the data directory (`PLANNOTATOR_DATA_DIR`):
- `stdin`: Transmitted payload (e.g., plan content, project root).
- `ready`: Written when the HTTP server starts (`PLANNOTATOR_READY_FILE`), containing server URL and port.
- `result.json`: Written upon decision settlement (`PLANNOTATOR_HOST_RESULT_FILE`).
- `pid`: Process identifier of the background server.
- `exit`: Written upon CLI termination.

Sources: [docs/agent-guides/claude-code-mod.md:45-78](), [apps/hook/hooks/mod/controller.ts:93-135]()

---

## 4. Origin Detection and Session Identity

To properly attribute feedback, route agent turns, and scope inbox interactions, integrations attach explicit origin and session metadata.

- **Session Tags**: Environments inject variables like `PLANNOTATOR_SESSION_TAG` (`claude-code:<session id>`) so background processes map back to their parent agent session [apps/hook/hooks/mod/register.ts:73-79]().
- **In-Process Registry**: Active sessions are tracked under `~/.plannotator/sessions/` using atomic file writes to prevent lister corruption [packages/server/sessions.ts:74-101]().
- **Session Identity Map**:

| Host Runtime | Session Identifier Source | Origin String |
|---|---|---|
| **Claude Code** | `session.id` event / environment tags | `claude-code` |
| **OpenCode** | OpenCode client session path ID | `opencode` |
| **Pi** | Current Pi session context | `pi` |

Sources: [packages/server/sessions.ts:26-42](), [apps/hook/hooks/mod/register.ts:73-79]()

---

## 5. Feedback Serialization & Prompt Resolution

Once a decision is reached, Plannotator maps the structured result (approved, denied, answers-only) into textual prompts using centralized templates in `@plannotator/shared/prompts`.

### Prompt Resolution Flow

```mermaid
graph LR
    Sub["Review Decision Result"] --> Lookup["getConfiguredPrompt()"]
    Lookup --> CheckRuntime["Check Runtime-specific Override"]
    CheckRuntime -->|Found| RuntimePrompt["Runtime Prompt Template"]
    CheckRuntime -->|Not Found| Generic["Generic Prompt / Fallback"]
    Generic --> Resolve["resolveTemplate(template, vars)"]
    Resolve --> Final["Formatted Agent Prompt"]
```
Sources: [packages/shared/prompts.ts:105-117](), [packages/shared/prompts.ts:1-13]()

Common prompt generators include `getPlanDeniedPrompt()`, `getPlanApprovedPrompt()`, and `getReviewApprovedPrompt()`, which enforce rules such as prohibiting unchanged resubmissions or dictating strict tool availability upon plan approval [packages/shared/prompts.ts:44-73]().

Sources: [packages/shared/prompts.ts:44-73](), [packages/shared/prompts.ts:105-117]()

---

## 6. Agent Switching and the Claude Code Mod Turn/Bridge Model

Advanced runtimes support switching underlying agents or injecting asynchronous messages via plugin turns and pull-bridges (`apps/hook/hooks/mod/controller.ts`, `apps/hook/hooks/mod/inbox.ts`).

### OpenCode Agent Switching
In OpenCode, when a plan review completes with an `agentSwitch` target, `runEmbeddedPlanReview` captures the selection [apps/opencode-plugin/embedded.ts:30-36]() and injects it into the session prompt payload so subsequent tool executions route to the designated agent.

### Claude Code Mod & Inbox Bridge
The Claude Code mod runs a pull-bridge polling loop (`POST /api/inbox/bridge/poll`) that retrieves reviewer replies and injects them into the idle agent conversation as plugin turns (`$.prompt.submit`, origin `plannotator`) or via `$.session.append` when executing a "Send Now" command [apps/hook/hooks/mod/inbox.ts:28-45]().

Sources: [apps/opencode-plugin/embedded.ts:30-36](), [apps/hook/hooks/mod/inbox.ts:28-45](), [apps/hook/hooks/mod/controller.ts:1-10]()

---

# Page: Server Architecture

# Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [apps/hook/server/claude-mod-plan.ts](apps/hook/server/claude-mod-plan.ts)
- [apps/hook/server/plan-history-root.test.ts](apps/hook/server/plan-history-root.test.ts)
- [apps/pi-extension/server/handlers.ts](apps/pi-extension/server/handlers.ts)
- [apps/pi-extension/server/network.test.ts](apps/pi-extension/server/network.test.ts)
- [apps/pi-extension/server/network.ts](apps/pi-extension/server/network.ts)
- [apps/pi-extension/server/reference.ts](apps/pi-extension/server/reference.ts)
- [apps/pi-extension/server/serverAnnotate.ts](apps/pi-extension/server/serverAnnotate.ts)
- [apps/pi-extension/server/serverPlan.ts](apps/pi-extension/server/serverPlan.ts)
- [apps/pi-extension/server/serverReview.ts](apps/pi-extension/server/serverReview.ts)
- [apps/pi-extension/vendor.sh](apps/pi-extension/vendor.sh)
- [packages/review-editor/App.tsx](packages/review-editor/App.tsx)
- [packages/server/agent-terminal-node-sidecar.mjs](packages/server/agent-terminal-node-sidecar.mjs)
- [packages/server/agent-terminal-runtime.test.ts](packages/server/agent-terminal-runtime.test.ts)
- [packages/server/agent-terminal-runtime.ts](packages/server/agent-terminal-runtime.ts)
- [packages/server/annotate.ts](packages/server/annotate.ts)
- [packages/server/browser.test.ts](packages/server/browser.test.ts)
- [packages/server/browser.ts](packages/server/browser.ts)
- [packages/server/index.ts](packages/server/index.ts)
- [packages/server/reference-handlers.ts](packages/server/reference-handlers.ts)
- [packages/server/remote.test.ts](packages/server/remote.test.ts)
- [packages/server/remote.ts](packages/server/remote.ts)
- [packages/server/review.ts](packages/server/review.ts)
- [packages/server/shared-handlers.test.ts](packages/server/shared-handlers.test.ts)
- [packages/server/shared-handlers.ts](packages/server/shared-handlers.ts)
- [packages/server/storage.test.ts](packages/server/storage.test.ts)
- [packages/server/storage.ts](packages/server/storage.ts)
- [packages/shared/package.json](packages/shared/package.json)
- [packages/shared/storage.ts](packages/shared/storage.ts)
- [packages/ui/hooks/useAutoClose.ts](packages/ui/hooks/useAutoClose.ts)
- [packages/ui/hooks/useSharing.ts](packages/ui/hooks/useSharing.ts)
- [packages/ui/utils/sharing.ts](packages/ui/utils/sharing.ts)

</details>



The purpose of this page is to document the local Bun and Node HTTP server architecture underlying Plannotator (plan, review, annotate, and inbox). It covers server lifecycles, port selection and self-preemption strategies, embedded SPA asset serving, shared request handlers, remote and browser launching mechanisms, and the on-disk storage layout.

---

## Server Implementations

Plannotator relies on specialized HTTP server implementations depending on the workflow: **Plan** [packages/server/index.ts:1-5](), **Review** [packages/server/review.ts:1-10](), **Annotate** [packages/server/annotate.ts:1-12](), and the asynchronous **Inbox**. These servers are ephemeral, typically spanning the lifecycle of a single user review or annotation session. 

To maintain parity across host integrations, core runtime logic [CLAUDE.md:11]() is duplicated or mirrored between the Bun-native servers (`packages/server/`) and the Pi extension Node servers (`apps/pi-extension/server/`) [apps/pi-extension/server/serverPlan.ts:1](), [apps/pi-extension/server/serverReview.ts:1](), [apps/pi-extension/server/serverAnnotate.ts:1]().

| Server Type | Implementation File | Primary Purpose | Key API Endpoints |
| :--- | :--- | :--- | :--- |
| **Plan Server** | [packages/server/index.ts:128-378]() | Plan review, archiving, and versioning. | `/api/plan`, `/api/approve`, `/api/deny` |
| **Review Server** | [packages/server/review.ts:136-406]() | Git/Jujutsu diff and Pull Request reviews. | `/api/diff`, `/api/feedback`, `/api/pr/*` |
| **Annotate Server** | [packages/server/annotate.ts:131-273]() | Arbitrary file, folder, and live app annotation. | `/api/doc`, `/api/feedback`, `/api/plan` (aliased) |

### Diagram: Server Initialization Mapping (Natural Language to Code Entity Space)
```mermaid
graph TD
    CLI["CLI / Agent Plugin Entrypoint"] -->|calls| StartPlan["startPlannotatorServer() packages/server/index.ts"]
    CLI -->|calls| StartReview["startReviewServer() packages/server/review.ts"]
    CLI -->|calls| StartAnnotate["startAnnotateServer() packages/server/annotate.ts"]
    
    StartPlan --> Bind["startBunServerOnAvailablePort() packages/server/remote.ts"]
    StartReview --> Bind
    StartAnnotate --> Bind
    
    Bind --> Serve["Bun.serve() HTTP Server Instance"]
```
Sources: [packages/server/index.ts:128-135](), [packages/server/review.ts:136-140](), [packages/server/annotate.ts:131-140](), [packages/server/remote.ts:25-26]()

---

## Lifecycle and Decision Flow

Servers block the calling process or agent hook until a user decision or feedback submission is completed. This is orchestrated through a `waitForDecision` promise pattern [apps/pi-extension/server/serverPlan.ts:114]().

1. **Initialization**: The server spins up with payload data (`htmlContent`, markdown, or patches) [packages/server/index.ts:93-114]().
2. **Port Allocation**: A port is acquired dynamically or via fixed environment settings [packages/server/remote.ts:25-30]().
3. **Browser Launch**: `handleServerReady` or equivalent helper triggers `openBrowser` or outputs terminal URLs and QR codes [packages/server/shared-handlers.ts:11-15]().
4. **Awaiting Decision**: The server idles while the SPA communicates via API endpoints (`/api/approve`, `/api/deny`, `/api/feedback`).
5. **Resolution**: The server resolves the internal `waitForDecision` promise, unblocking the host agent process [apps/pi-extension/server/serverPlan.ts:114]().
6. **Termination**: The host CLI calls `.stop()` to tear down the HTTP listener [apps/pi-extension/server/serverPlan.ts:124]().

Sources: [packages/server/index.ts:93-125](), [apps/pi-extension/server/serverPlan.ts:109-126](), [packages/server/shared-handlers.ts:11-20]()

---

## Port Selection and Self-Preemption

To avoid port collisions across concurrent review sessions and support containerized/remote execution, servers utilize a port discovery module [packages/server/remote.ts:25-30]().

### Diagram: Port Allocation Workflow
```mermaid
flowchart TD
    Start["getServerPort()"] --> EnvCheck{"PLANNOTATOR_PORT set?"}
    EnvCheck -->|"Yes"| ParseEnv["Parse Port or Range"]
    EnvCheck -->|"No"| RemoteCheck{"isRemoteSession()?"}
    
    RemoteCheck -->|"Yes"| FixedPort["Return Default Port 19432"]
    RemoteCheck -->|"No"| RandomPort["Return 0 (OS Assigned Random Port)"]
    
    ParseEnv --> Bind["startBunServerOnAvailablePort()"]
    FixedPort --> Bind
    RandomPort --> Bind
    
    Bind --> Success{{"Port Available?"}}
    Success -->|"No"| Retry["Retry with Increment / Backoff"]
    Success -->|"Yes"| Ready["Server Listening"]
```
Sources: [packages/server/remote.ts:25-35](), [packages/server/index.ts:205-220]()

---

## Embedded SPA Asset Serving

Plannotator packages its frontend applications (`packages/editor` and `packages/review-editor`) into single-file bundles using asset bundling utilities [packages/server/review.ts:18-19](), [packages/server/annotate.ts:16]().

* **Static Inlining**: UI bundles contain compiled JavaScript, CSS, and KaTeX fonts inline.
* **Asset Fallback**: The `fetch` handler serves explicit static routes (such as `/favicon.svg` [packages/server/shared-handlers.ts:17](), image attachments via `handleImage` [packages/server/shared-handlers.ts:46](), and `/api/*` data endpoints) and falls back to serving the cached SPA HTML string for all other routes.
* **Security & Sandboxing**: Document previews in the annotate server make use of restricted Content Security Policies (CSP) and tokenized iframe routes to prevent unauthorized script execution [packages/server/annotate.ts:81-82]().

Sources: [packages/server/review.ts:17-19](), [packages/server/annotate.ts:15-18](), [packages/server/shared-handlers.ts:46-55]()

---

## On-Disk Storage Layout and Plan Versioning

Plan history, feedback archives, and temporary draft states are persisted within the user's local data directory (resolved via `@plannotator/shared/data-dir`).

* **Version History Directory**: Stored under project-specific slug subdirectories [packages/server/storage.ts:1-19](). When a plan is submitted or updated, `saveToHistory` creates an immutable version record [packages/server/index.ts:43-56]().
* **Draft Persistence**: Annotations and inline work-in-progress notes use `contentKey`-indexed draft stores (`handleDraftSave`, `handleDraftLoad`) to prevent data loss across accidental browser closures [packages/server/shared-handlers.ts:140-163]().
* **Archival Mode**: When initialized with `mode: "archive"`, servers operate in read-only mode, parsing historical plans and snapshots directly from disk storage [packages/server/index.ts:129-130]().

Sources: [packages/server/index.ts:40-55](), [packages/server/storage.ts:1-19](), [packages/server/shared-handlers.ts:140-165]()

---

## Shared Handlers and Endpoints

Duplication across servers is minimized by centralizing common endpoints in `shared-handlers.ts` [packages/server/shared-handlers.ts:1-7]().

| Endpoint / Route | Handler Function | Purpose and Security Guards |
| :--- | :--- | :--- |
| `/api/image` | `handleImage` | Serves local files or temp uploads with directory traversal validation [packages/server/shared-handlers.ts:46-86](). |
| `/api/upload` | `handleUpload` | Handles multipart binary attachments, saving to `UPLOAD_DIR` with extension checks [packages/server/shared-handlers.ts:89-110](). |
| `/api/draft` | `handleDraftSave` / `handleDraftLoad` | Reads/writes auto-save draft states keyed by content hash [packages/server/shared-handlers.ts:140-163](). |
| `/api/agents` | `handleAgents` | Queries the OpenCode client SDK to fetch available primary AI agents [packages/server/shared-handlers.ts:122-137](). |
| `/favicon.svg` | `handleFavicon` | Returns vector icon assets [packages/server/shared-handlers.ts:17](). |

Sources: [packages/server/shared-handlers.ts:1-166]()

---

# Page: Version Control Integration

# Version Control Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/pi-extension/server.test.ts](apps/pi-extension/server.test.ts)
- [apps/pi-extension/server/pr.ts](apps/pi-extension/server/pr.ts)
- [apps/pi-extension/server/vcs.ts](apps/pi-extension/server/vcs.ts)
- [packages/core/config-types.ts](packages/core/config-types.ts)
- [packages/server/git.ts](packages/server/git.ts)
- [packages/server/jj.test.ts](packages/server/jj.test.ts)
- [packages/server/pr.ts](packages/server/pr.ts)
- [packages/server/review-workspace.test.ts](packages/server/review-workspace.test.ts)
- [packages/server/review-workspace.ts](packages/server/review-workspace.ts)
- [packages/server/vcs.test.ts](packages/server/vcs.test.ts)
- [packages/server/vcs.ts](packages/server/vcs.ts)
- [packages/shared/jj-core.test.ts](packages/shared/jj-core.test.ts)
- [packages/shared/jj-core.ts](packages/shared/jj-core.ts)
- [packages/shared/pr-github.ts](packages/shared/pr-github.ts)
- [packages/shared/pr-gitlab.test.ts](packages/shared/pr-gitlab.test.ts)
- [packages/shared/pr-gitlab.ts](packages/shared/pr-gitlab.ts)
- [packages/shared/pr-provider.test.ts](packages/shared/pr-provider.test.ts)
- [packages/shared/pr-provider.ts](packages/shared/pr-provider.ts)
- [packages/shared/pr-types.ts](packages/shared/pr-types.ts)
- [packages/shared/review-core.test.ts](packages/shared/review-core.test.ts)
- [packages/shared/review-core.ts](packages/shared/review-core.ts)
- [packages/shared/review-workspace-node.ts](packages/shared/review-workspace-node.ts)
- [packages/shared/review-workspace.ts](packages/shared/review-workspace.ts)
- [packages/shared/vcs-core.test.ts](packages/shared/vcs-core.test.ts)
- [packages/shared/vcs-core.ts](packages/shared/vcs-core.ts)
- [packages/ui/assets/look-flat.png](packages/ui/assets/look-flat.png)
- [packages/ui/assets/look-grid.png](packages/ui/assets/look-grid.png)
- [packages/ui/assets/workspaces.webp](packages/ui/assets/workspaces.webp)
- [packages/ui/config/index.ts](packages/ui/config/index.ts)
- [packages/ui/config/reviewPanelViewLastUsed.test.ts](packages/ui/config/reviewPanelViewLastUsed.test.ts)
- [packages/ui/config/reviewView.ts](packages/ui/config/reviewView.ts)

</details>



## Purpose and Scope
This document details the version control and patch-production subsystem within Plannotator. It covers how diffs are captured, parsed, and normalized across multiple Version Control Systems (VCS) including Git, Jujutsu (`jj`), GitButler, and Perforce (`p4`). It also details the runtime-agnostic review core (`packages/shared/review-core.ts`), diff staleness fingerprints, multi-repo review workspaces, and server-side Pull Request (PR) / Merge Request (MR) platform providers (GitHub, GitLab, Bitbucket) with support for stacked PRs.

---

## 1. Runtime-Agnostic Review Core (`review-core`)

Plannotator separates core diff parsing, path tokenization, and metadata extraction from host runtimes (such as the Bun-backed HTTP servers and the Pi coding agent extension). This shared logic resides in `packages/shared/review-core.ts` [packages/shared/review-core.ts:1-7]() and `packages/core/diff-type.ts`.

The core exports uniform data structures like `GitContext`, `DiffResult`, and `ReviewGitRuntime`. The `ReviewGitRuntime` interface provides a common abstraction for running subprocess commands (`runGit`) and reading repository files, allowing identical code review workflows to execute inside Bun servers or alternative agent environments.

```mermaid
graph TD
  sub5[""Natural Language Space: Runtime & Core Abstraction""]
  subgraph CodeEntitySpace ["Code Entity Space"]
    RC[""review-core.ts: ReviewGitRuntime""]
    DT[""diff-type.ts: parseWorktreeDiffType()""]
    DP[""diff-paths.ts: formatPatchPathToken()""]
    RC -->|"uses"| DT
    RC -->|"uses"| DP
  end
```
*Sources: [packages/shared/review-core.ts:1-48]()*

---

## 2. Multi-VCS Adapters and Dispatch

Plannotator abstracts version control backends behind the `VcsProvider` interface defined in `packages/shared/vcs-core.ts` [packages/shared/vcs-core.ts:74-117](). The master API entry point in `packages/server/vcs.ts` delegates calls to the appropriate adapter based on repository detection and diff type ownership [packages/server/vcs.ts:22-50]().

Supported adapters:
- **Git**: Standard git working tree, commits, branches, and worktrees (`packages/server/git.ts`).
- **Jujutsu (`jj`)**: Change-based version control, handling revisions, change IDs, line-of-work bases, and evolution logs (`packages/shared/jj-core.ts`).
- **GitButler**: Virtual branch topology management (`packages/shared/gitbutler-core.ts`).
- **Perforce (`p4`)**: Workspace integration, changelist diffs, and file contents (`packages/server/p4.ts`).

```mermaid
graph TD
  sub4[""Natural Language Space: VCS Selection & Adapters""]
  subgraph CodeEntitySpace ["Code Entity Space"]
    API[""vcs.ts: createVcsApi()""]
    JP[""vcs-core.ts: createJjProvider()""]
    GP[""vcs-core.ts: createGitProvider()""]
    GBP[""vcs-core.ts: createGitButlerProvider()""]
    P4P[""vcs.ts: p4Provider""]
    API -->|delegates| JP
    API -->|delegates| GP
    API -->|delegates| GBP
    API -->|delegates| P4P
  end
```
*Sources: [packages/shared/vcs-core.ts:74-117](), [packages/server/vcs.ts:21-50]()*

---

## 3. Static Patch Mode and Diff Generation

When a review is initiated via CLI flags or agent hooks (such as `/plannotator-review`), Plannotator can operate in **Static Patch Mode**, where a raw patch string is supplied directly without requiring a live checkout or working tree modifications [packages/server/review-workspace.test.ts:175-186]().

When operating on a live repository, the server invokes `runVcsDiff` or `prepareLocalReviewDiff`, generating diffs across specified ranges (e.g., branch diffs, commit ranges, or working tree status) [packages/shared/vcs-core.ts:138-204](). File identities are captured during patch generation to map old and new file paths reliably across renames and deletions [packages/shared/review-core.ts:177-191]().

*Sources: [packages/shared/review-core.ts:177-191](), [packages/shared/vcs-core.ts:138-204]*

---

## 4. Diff Staleness Fingerprints

To determine whether a viewed diff has become stale due to concurrent modifications in the working directory or repository state, Plannotator computes lightweight hashes called **diff staleness fingerprints**.

- Functions like `getGitDiffFingerprint` and `getJjDiffFingerprint` inspect file modification times, sizes, and index states for the relevant file set without rebuilding the full diff [packages/shared/review-core.ts:53-56]().
- If the computed fingerprint changes between polling intervals, the UI highlights that the underlying codebase has shifted relative to the active review snapshot.

*Sources: [packages/shared/review-core.ts:50-57](), [packages/shared/vcs-core.ts:170-176]*

---

## 5. Review Workspaces

For multi-repository projects or monorepos where changes span multiple independent git roots, Plannotator provides **Review Workspaces** (`packages/server/review-workspace.ts`) [packages/server/review-workspace.ts:1-33]().

Key capabilities of review workspaces include:
- **Repository Discovery**: Scanning directory trees to locate nested Git roots (`discoverWorkspaceRepoPaths`) [packages/server/review-workspace.test.ts:30]().
- **Patch Aggregation**: Running diff collection across each discovered repository and prefixing patch paths [packages/server/review-workspace.test.ts:25-28]() with their respective workspace relative paths (`aggregateWorkspacePatch`, `prefixPatchPaths`).
- **Workspace Sessions**: Unifying multiple repository states into a single review session (`WorkspaceReviewSession`) [packages/server/review-workspace.test.ts:31]().

*Sources: [packages/server/review-workspace.ts:1-33](), [packages/server/review-workspace.test.ts:24-33]*

---

## 6. PR Providers and Stacked PRs

When reviewing remote pull requests or merge requests, Plannotator uses server-side providers (`packages/shared/pr-provider.ts`) that interface with platform CLIs (`gh` for GitHub, `glab` for GitLab) [packages/shared/pr-provider.ts:1-24]().

```mermaid
graph TD
  sub3[""Natural Language Space: PR & Stack Dispatch""]
  subgraph CodeEntitySpace ["Code Entity Space"]
    PRP[""pr-provider.ts: getPRProvider()""]
    GHP[""pr-github.ts: fetchGhPR()""]
    GLP[""pr-gitlab.ts: fetchGlMR()""]
    STK[""pr-github.ts: fetchGhPRStack()""]
    PRP -->|routes| GHP
    PRP -->|routes| GLP
    GHP -->|"supports"| STK
  end
```
*Sources: [packages/shared/pr-provider.ts:1-122](), [packages/shared/pr-github.ts:1-19]*

### Platform Capabilities and Stacked PRs
- **Unified Provider Interface**: The `PRProvider` interface defines standard methods for authentication (`checkAuth`), fetching PR metadata and raw patches (`fetchPR`), file contents, and submitting reviews (`submitReview`) [packages/shared/pr-provider.ts:33-62]().
- **Stacked PRs**: GitHub PR stacks are discovered via `fetchGhPRStack`, which constructs dependency trees representing dependent pull request chains [packages/shared/pr-provider.ts:56]().
- **Fallback Patch Reconstruction**: When platform APIs limit large diff outputs (e.g., GitHub HTTP 406 size limits or GitLab large diff constraints), `reconstructGhPatch` and `reconstructPatch` rebuild valid unified diff patches file-by-file from individual file entries [packages/shared/pr-github.ts:103-152](), [packages/shared/pr-gitlab.ts:53-87]().

*Sources: [packages/shared/pr-provider.ts:30-122](), [packages/shared/pr-github.ts:103-152](), [packages/shared/pr-gitlab.ts:53-87]*

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/editor/App.tsx](packages/editor/App.tsx)
- [packages/editor/index.css](packages/editor/index.css)
- [packages/review-editor/components/DiffOptionsPopover.tsx](packages/review-editor/components/DiffOptionsPopover.tsx)
- [packages/ui/components/AnnotationPanel.tsx](packages/ui/components/AnnotationPanel.tsx)
- [packages/ui/components/AttachmentsButton.tsx](packages/ui/components/AttachmentsButton.tsx)
- [packages/ui/components/BlockRenderer.tsx](packages/ui/components/BlockRenderer.tsx)
- [packages/ui/components/ImageAnnotator/ImageAnnotator.layout.test.tsx](packages/ui/components/ImageAnnotator/ImageAnnotator.layout.test.tsx)
- [packages/ui/components/ImageAnnotator/Toolbar.tsx](packages/ui/components/ImageAnnotator/Toolbar.tsx)
- [packages/ui/components/ImageAnnotator/index.tsx](packages/ui/components/ImageAnnotator/index.tsx)
- [packages/ui/components/ListItemBody.tsx](packages/ui/components/ListItemBody.tsx)
- [packages/ui/components/ListMarker.tsx](packages/ui/components/ListMarker.tsx)
- [packages/ui/components/Settings.tsx](packages/ui/components/Settings.tsx)
- [packages/ui/components/Viewer.tsx](packages/ui/components/Viewer.tsx)
- [packages/ui/components/plan-diff/PlanCleanDiffView.tsx](packages/ui/components/plan-diff/PlanCleanDiffView.tsx)
- [packages/ui/config/settings.ts](packages/ui/config/settings.ts)
- [packages/ui/hooks/useAnnotationHighlighter.ts](packages/ui/hooks/useAnnotationHighlighter.ts)
- [packages/ui/types.ts](packages/ui/types.ts)
- [packages/ui/utils/parser.test.ts](packages/ui/utils/parser.test.ts)
- [packages/ui/utils/parser.ts](packages/ui/utils/parser.ts)

</details>



This page serves as the landing page for the User Guide section. Plannotator provides a local-first review, annotation, and messaging surface for AI coding agents. When an agent enters a review phase or processes a user request, Plannotator launches a local HTTP server `[packages/server/index.ts:13-15]()` and opens a browser single-page application `[packages/editor/App.tsx:12-16]()` where developers can inspect plans, read code diffs, annotate documents, and return structured feedback.

Sources: [packages/server/index.ts:13-15](), [packages/editor/App.tsx:12-16]()

---

## Interaction Modes

Plannotator exposes multiple interactive surfaces depending on the agent command or invocation context. The diagram below maps each user-facing mode to its underlying server implementation and React application component.

**Plannotator interaction modes and code entities**

```mermaid
flowchart LR
  subgraph "Agent Triggers"
    A1["ExitPlanMode / submit_plan"]
    A2["/plannotator-review"]
    A3["/plannotator-annotate"]
  end

  subgraph "Server Layer"
    S1["startPlannotatorServer\n(packages/server/index.ts)"]
    S2["startReviewServer\n(packages/server/review.ts)"]
    S3["startAnnotateServer\n(packages/server/annotate.ts)"]
  end

  subgraph "Browser SPAs"
    U1["App\n(packages/editor/App.tsx)"]
    U2["ReviewApp\n(packages/review-editor)"]
    U3["HtmlViewer\n(packages/ui/components/html-viewer)"]
  end

  A1 --> S1
  A2 --> S2
  A3 --> S3

  S1 --> U1
  S2 --> U2
  S3 --> U3
```

Sources: [packages/server/index.ts:13-46](), [packages/editor/App.tsx:12-92]()

---

## Sub-Topics and Child Pages

The user guide is divided into the following detailed child pages:

### 1. Plan Review Workflow
End-to-end plan review from the user perspective: browser launch, reading the plan in `Viewer` `[packages/ui/components/Viewer.tsx:119-130]`, keyboard shortcuts, approve vs deny actions, permission modes, strict gates, and what the agent receives back via `waitForDecision`.
For details, see [Plan Review Workflow](#4.1).

Sources: [packages/ui/components/Viewer.tsx:119-130]()

### 2. Creating Annotations
Annotation modes including `selection`, `comment`, `redline`, `quickLabel` `[packages/ui/types.ts:26-27]`, annotation types (`AnnotationType` enum) `[packages/ui/types.ts:20-24]`, `AnnotationToolbar`, comment popovers `[packages/ui/components/CommentPopover.tsx]`, image regions `[packages/ui/components/ImageRegions.ts]`, diagram anchors `[packages/core/diagram-anchor]`, attachments `[packages/ui/types.ts:42-45]`, and rich clipboard copying.
For details, see [Creating Annotations](#4.2).

Sources: [packages/ui/types.ts:20-45](), [packages/ui/types.ts:107-108]()

### 3. Code Review
The `/plannotator-review` workflow: diff display (`DiffViewer`), split vs unified views, file tree and repo explorer, line annotations (`CodeAnnotation`) and code suggestions, commits/sections panels, PR selection, and submitting feedback.
For details, see [Code Review](#4.3).

Sources: [packages/ui/types.ts:79-113]()

### 4. Sharing and Guided Reviews
Sharing mechanisms including URL hash encoding and encrypted short URLs via the paste service, plus portable Guided Reviews (`guide snapshots`, `apps/guides-show`, and the `guide-viewer` package).
For details, see [Sharing and Guided Reviews](#4.4).

Sources: [packages/editor/App.tsx:65-66]()

### 5. Settings and Themes
All configurable settings declared in `SETTINGS` `[packages/ui/config/settings.ts:155-157]`: identity (`getIdentity`) `[packages/ui/utils/identity.ts]`, permission modes, agent switching, auto-close delay, display options, text size, vim mode, plan saving, Obsidian/Bear/Notion integrations, and theme pairs.
For details, see [Settings and Themes](#4.5).

Sources: [packages/ui/config/settings.ts:144-157]()

### 6. Plan Diff
Detecting resubmitted plans: the `+N/-M` badge, rendered (`PlanCleanDiffView`) `[packages/ui/components/plan-diff/PlanCleanDiffView.tsx:2-7]` vs raw diff views, version browser sidebar, comparison against historical versions, and opening diffs in an editor.
For details, see [Plan Diff](#4.6).

Sources: [packages/ui/components/plan-diff/PlanCleanDiffView.tsx:2-7]()

### 7. Annotating Documents, HTML and Live Apps
The `annotate` command surface: markdown, AsciiDoc, HTML files, directories and loopback URLs; linked documents, document contents rail, `HtmlViewer` bridge and sandboxing, and HTML asset handling.
For details, see [Annotating Documents, HTML and Live Apps](#4.7).

Sources: [packages/ui/types.ts:18-19]()

### 8. Questions and Decisions
The `:::question` block format `[packages/ui/components/blocks/QuestionBlock.tsx]`, recommended markers, reviewer answers, question openers, and decision mode / decision cards used to resolve agent asks.
For details, see [Questions and Decisions](#4.8).

Sources: [packages/ui/components/BlockRenderer.tsx:12-18]()

---

## Decision and Feedback Loop

When a user finishes reviewing a plan or document, their decision flows back through the local server to resolve the agent's pending promise.

**Review feedback and decision flow**

```mermaid
sequenceDiagram
  participant User as "Reviewer (Browser)"
  participant App as "App\n(packages/editor/App.tsx)"
  participant Server as "HTTP Server\n(packages/server/index.ts)"
  participant Agent as "Agent CLI"

  User->>App: "Click Approve or Deny + Feedback"
  App->>Server: "POST /api/approve or /api/deny"
  Server->>Agent: "Resolve promise with approved boolean & annotations"
  Agent->>Agent: "Resume execution with feedback markdown"
```

Sources: [packages/server/index.ts:13-46](), [packages/editor/App.tsx:90-91]()

---

# Page: Plan Review Workflow

# Plan Review Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dsh-plugin/README.md](apps/dsh-plugin/README.md)
- [apps/dsh-plugin/fixtures/fake-cli.ts](apps/dsh-plugin/fixtures/fake-cli.ts)
- [apps/dsh-plugin/index.ts](apps/dsh-plugin/index.ts)
- [apps/dsh-plugin/plugin.ts](apps/dsh-plugin/plugin.ts)
- [apps/dsh-plugin/reviews.ts](apps/dsh-plugin/reviews.ts)
- [apps/dsh-plugin/tool.test.ts](apps/dsh-plugin/tool.test.ts)
- [apps/dsh-plugin/tool.ts](apps/dsh-plugin/tool.ts)
- [apps/hook/server/host-result.test.ts](apps/hook/server/host-result.test.ts)
- [apps/hook/server/host-result.ts](apps/hook/server/host-result.ts)
- [apps/hook/server/opencode-review-advert.test.ts](apps/hook/server/opencode-review-advert.test.ts)
- [docs/agent-guides/annotate.md](docs/agent-guides/annotate.md)
- [docs/agent-guides/plan-review.md](docs/agent-guides/plan-review.md)
- [packages/editor/App.decisionControl.test.tsx](packages/editor/App.decisionControl.test.tsx)
- [packages/editor/App.planDecisionControl.test.tsx](packages/editor/App.planDecisionControl.test.tsx)
- [packages/editor/decisionHandlers.test.ts](packages/editor/decisionHandlers.test.ts)
- [packages/review-editor/App.decisionControl.test.tsx](packages/review-editor/App.decisionControl.test.tsx)
- [packages/review-editor/components/PRSelector.tsx](packages/review-editor/components/PRSelector.tsx)
- [packages/review-editor/components/ReviewSidebar.generalComment.test.tsx](packages/review-editor/components/ReviewSidebar.generalComment.test.tsx)
- [packages/review-editor/components/StackedPRLabel.tsx](packages/review-editor/components/StackedPRLabel.tsx)
- [packages/review-editor/hooks/usePRStack.ts](packages/review-editor/hooks/usePRStack.ts)
- [packages/review-editor/reviewDecision.test.ts](packages/review-editor/reviewDecision.test.ts)
- [packages/review-editor/reviewDecision.ts](packages/review-editor/reviewDecision.ts)
- [packages/ui/components/DecisionControl.test.tsx](packages/ui/components/DecisionControl.test.tsx)
- [packages/ui/components/DecisionControl.tsx](packages/ui/components/DecisionControl.tsx)
- [packages/ui/components/SearchableSelect.tsx](packages/ui/components/SearchableSelect.tsx)
- [packages/ui/components/SendFailureToast.tsx](packages/ui/components/SendFailureToast.tsx)
- [packages/ui/components/ToolbarButtons.test.tsx](packages/ui/components/ToolbarButtons.test.tsx)
- [packages/ui/components/ToolbarButtons.tsx](packages/ui/components/ToolbarButtons.tsx)
- [packages/ui/hooks/useDismissablePopover.ts](packages/ui/hooks/useDismissablePopover.ts)
- [packages/ui/utils/decisionSpec.test.ts](packages/ui/utils/decisionSpec.test.ts)
- [packages/ui/utils/decisionSpec.ts](packages/ui/utils/decisionSpec.ts)
- [packages/ui/utils/sendFailure.ts](packages/ui/utils/sendFailure.ts)
- [tests/e2e/annotate-send-failure.spec.ts](tests/e2e/annotate-send-failure.spec.ts)

</details>



This page describes the end-to-end plan review workflow from a user and technical perspective. It covers how the browser interface is launched, the interaction models for reading and annotating plans, keyboard shortcuts, the unified `DecisionControl` workflow, permission modes, strict gates, and what the agent receives back.

---

## Workflow Overview

The plan review workflow is a synchronous bridge between a CLI-based AI agent and a graphical browser environment. It is triggered when an agent (Claude Code, OpenCode, or Pi) enters a planning phase and invokes a tool to present that plan to the user.

### System Interaction Diagram

```mermaid
sequenceDiagram
    participant Agent as "AI Agent (CLI)"
    participant Server as "startPlannotatorServer"
    participant Browser as "Editor App (SPA)"
    participant OS as "OS / Browser"

    Agent->>Server: "Invoke with Plan Markdown"
    activate Server
    Server->>Server: "generateSlug() & saveToHistory()"
    Server->>OS: "openBrowser(url)"
    OS->>Browser: "Load SPA"
    activate Browser
    
    Browser->>Server: "GET /api/plan"
    Server-->>Browser: "Markdown + Origin + VersionInfo"
    
    Note over Browser: "User reviews & annotates"
    
    User->>Browser: "Click Approve or Send Feedback"
    Browser->>Server: "POST /api/approve OR /api/deny"
    Server-->>Browser: "200 OK"
    deactivate Browser
    
    Server->>Agent: "Return decision (resolveDecision)"
    deactivate Server
```

Sources: [packages/server/index.ts:128-186](), [packages/editor/App.tsx:1-100](), [packages/server/index.ts:59-60]()

---

## Launching the Review

When `startPlannotatorServer` is invoked, it executes several initialization routines prior to spawning the browser UI:

1. **History Tracking**: It computes a unique identifier via `generateSlug(plan)` and persists the plan to local disk using `saveToHistory` [packages/server/index.ts:160-161]().
2. **Version Detection**: It retrieves `versionInfo` by evaluating `getVersionCount` for the current project and slug to support the **Plan Diff** view [packages/server/index.ts:171-172]().
3. **Port Selection**: It binds a local Bun HTTP server on an ephemeral port or `19432` for remote contexts via `getServerPort()` [packages/server/index.ts:133-134](), [packages/server/remote.ts:17-17]().
4. **Browser Spawning**: It executes `openBrowser()` to launch the host system's default browser instance [packages/server/index.ts:59-60]().

Sources: [packages/server/index.ts:128-190](), [packages/server/remote.ts:17-17](), [packages/server/storage.ts:19]()

---

## The Review Interface

The Review UI is implemented as a React single-page application (SPA) centered around `packages/editor/App.tsx`. It parses raw markdown streams into structured `Block` entities to facilitate granular text selection and commenting.

### Key UI Components and Code Entities

| Component | Role | File Reference |
| :--- | :--- | :--- |
| `Viewer` | Renders `Block[]` structures and manages text selections. | [packages/ui/components/Viewer.tsx:153-176]() |
| `AnnotationPanel` | Displays the sequential timeline of `Annotation` and `CodeAnnotation` objects. | [packages/ui/components/AnnotationPanel.tsx:78-100]() |
| `AnnotationToolbar` | Floating menu bar triggered upon selection for quick labeling or comments. | [packages/ui/components/AnnotationToolbar.tsx:46-59]() |
| `DecisionControl` | Unified split pill header control managing primary actions and alternative dropdown states. | [packages/ui/components/DecisionControl.tsx:20-80]() |
| `App` | Root component orchestrating global application state and HTTP interactions. | [packages/editor/App.tsx:1-100]() |

### Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        Plan["The Plan (Markdown)"]
        Comment["User Annotations / Questions"]
        Feedback["Structured Decision Payload"]
    end

    subgraph "Code Entity Space"
        MD["markdown string"]
        Blocks["Block[] (via parseMarkdownToBlocks)"]
        Spec["DecisionSpec (via buildDecisionSpec)"]
        Export["exportAnnotations()"]
    end

    Plan --> MD
    MD --> Blocks
    Comment --> Spec
    Blocks --> Export
    Export --> Feedback
```

Sources: [packages/editor/App.tsx:1-80](), [packages/ui/components/Viewer.tsx:153-176](), [packages/ui/utils/decisionSpec.ts:80-125](), [packages/ui/types.ts:28-54]()

---

## Interaction & Keyboard Shortcuts

Plannotator relies on a keyboard-first interaction model to accelerate technical reviews.

### Navigation & Modes
Users switch between input methods and editor states governed by `EditorMode` types in `packages/ui/types.ts`:
*   **Selection Mode**: Standard click-and-drag block or text highlighting (`EditorMode = 'selection'`).
*   **Redline Mode**: Instantly mark text for deletion (`EditorMode = 'redline'`).
*   **Comment Mode**: Instant comment attachment (`EditorMode = 'comment'`).

### Keyboard Shortcut Reference

| Action | Shortcut | Implementation Context |
| :--- | :--- | :--- |
| **Submit / Approve** | `Mod + Enter` | `DecisionControl` / `planShortcuts` |
| **Quick Label** | `Alt + 1-0` | `AnnotationToolbar` |
| **Cancel / Close** | `Esc` | `Viewer` / `DecisionNoteField` [packages/ui/components/DecisionControl.tsx:156-163]() |

Sources: [packages/ui/types.ts:7-9](), [packages/ui/components/KeyboardShortcuts.tsx:73-111](), [packages/ui/components/DecisionControl.tsx:156-163]()

---

## Decision Flow: Approve vs. Deny

Decisions are rendered through the unified `DecisionControl` component (`packages/ui/components/DecisionControl.tsx`), driven purely by a state-to-spec mapping function `buildDecisionSpec` (`packages/ui/utils/decisionSpec.ts`). 

### Plan Review Specific Facts (`DecisionPlanInput`)
For plan review apps (`app: 'plan'`), the decision spec incorporates specialized factors via `DecisionPlanInput` [packages/ui/utils/decisionSpec.ts:133-152]():
*   **Answers**: Counts responses to `:::question` blocks. An answers-only denial is correctly interpreted as answering questions rather than a rejection.
*   **Direct Edits**: Tracks direct source edits made in edit mode.
*   **Agent Switching**: Configures post-approval agent handoffs (e.g., OpenCode target switching via `approveTarget`) [packages/ui/utils/decisionSpec.ts:143-143]().

### Approval vs Deny Data Flow

```mermaid
graph TD
    subgraph "Decision Matrix"
        Input["DecisionSpecInput (app: 'plan')"] --> Spec["buildDecisionSpec()"]
        Spec --> Control["DecisionControl Render"]
    end

    subgraph "User Actions"
        Control -->|Primary Action| Appr["POST /api/approve"]
        Control -->|Feedback / Changes| Deny["POST /api/deny"]
    end

    subgraph "Agent Outcome"
        Appr --> ResolveTrue["resolveDecision({ approved: true })"]
        Deny --> ResolveFalse["resolveDecision({ approved: false, feedback })"]
    end
```

Sources: [packages/ui/utils/decisionSpec.ts:80-152](), [packages/ui/components/DecisionControl.tsx:20-80](), [packages/server/index.ts:173-186]()

---

## Permission Mode Selection (Claude Code)

When integrated with Claude Code, the review UI surfaces a `PermissionMode` selector allowing users to configure agent autonomy levels for the upcoming execution phase [packages/ui/utils/permissionMode.ts:26-47]():
*   **Auto-accept Edits**: Claude can modify files directly but must prompt for other restricted tools.
*   **Auto Mode**: Autonomous execution governed by a safety classification model.
*   **Bypass Permissions**: Claude executes tools without interactive prompts.
*   **Manual Approval**: User must explicitly authorize every tool execution.

The selected mode is serialized and returned to the hook layer within the response payload [packages/server/index.ts:101-107]().

Sources: [packages/ui/utils/permissionMode.ts:26-47](), [packages/ui/components/Settings.tsx:48-52](), [packages/server/index.ts:101-107]()

---

## Result Serialization & Agent Reception

The `waitForDecision` asynchronous boundary resolves to a structured result object consumed by the calling CLI agent or hook implementation.

### Result Structure
```typescript
{
  approved: boolean;
  feedback?: string;
  savedPath?: string;
  agentSwitch?: string;
  permissionMode?: string;
}
```

### Host Handling
*   **OpenCode**: Parses the returned feedback and handles agent handoffs if `agentSwitch` is defined.
*   **Claude Code**: Consumes `permissionMode` to configure subsequent session permissions via hook outputs.
*   **Quick Labels**: Injected structured tags (e.g., `missing-overview`) guide the agent's iterative revision loop [packages/ui/utils/quickLabels.ts:34-45]().

Sources: [packages/server/index.ts:101-107](), [packages/ui/utils/quickLabels.ts:34-45](), [packages/ui/utils/permissionMode.ts:1-12]()

---

# Page: Creating Annotations

# Creating Annotations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/editor/App.tsx](packages/editor/App.tsx)
- [packages/editor/index.css](packages/editor/index.css)
- [packages/inbox/updateStuck.test.tsx](packages/inbox/updateStuck.test.tsx)
- [packages/review-editor/components/DiffOptionsPopover.tsx](packages/review-editor/components/DiffOptionsPopover.tsx)
- [packages/server/auto-update-stuck.test.ts](packages/server/auto-update-stuck.test.ts)
- [packages/server/inbox-updates-stuck.test.ts](packages/server/inbox-updates-stuck.test.ts)
- [packages/server/update-advert.test.ts](packages/server/update-advert.test.ts)
- [packages/shared/update-check-stuck.test.ts](packages/shared/update-check-stuck.test.ts)
- [packages/ui/components/AnnotationPanel.tsx](packages/ui/components/AnnotationPanel.tsx)
- [packages/ui/components/AnnotationToolstrip.tsx](packages/ui/components/AnnotationToolstrip.tsx)
- [packages/ui/components/AttachmentsButton.tsx](packages/ui/components/AttachmentsButton.tsx)
- [packages/ui/components/BlockRenderer.tsx](packages/ui/components/BlockRenderer.tsx)
- [packages/ui/components/CommentPopover.tsx](packages/ui/components/CommentPopover.tsx)
- [packages/ui/components/EditorAnnotationCard.tsx](packages/ui/components/EditorAnnotationCard.tsx)
- [packages/ui/components/ImageAnnotator/ImageAnnotator.layout.test.tsx](packages/ui/components/ImageAnnotator/ImageAnnotator.layout.test.tsx)
- [packages/ui/components/ImageAnnotator/Toolbar.tsx](packages/ui/components/ImageAnnotator/Toolbar.tsx)
- [packages/ui/components/ImageAnnotator/index.tsx](packages/ui/components/ImageAnnotator/index.tsx)
- [packages/ui/components/ListItemBody.tsx](packages/ui/components/ListItemBody.tsx)
- [packages/ui/components/ListMarker.tsx](packages/ui/components/ListMarker.tsx)
- [packages/ui/components/MenuVersionSection.test.tsx](packages/ui/components/MenuVersionSection.test.tsx)
- [packages/ui/components/PinpointOverlay.tsx](packages/ui/components/PinpointOverlay.tsx)
- [packages/ui/components/ResizeHandle.tsx](packages/ui/components/ResizeHandle.tsx)
- [packages/ui/components/Settings.tsx](packages/ui/components/Settings.tsx)
- [packages/ui/components/Viewer.tsx](packages/ui/components/Viewer.tsx)
- [packages/ui/components/plan-diff/PlanCleanDiffView.tsx](packages/ui/components/plan-diff/PlanCleanDiffView.tsx)
- [packages/ui/config/settings.ts](packages/ui/config/settings.ts)
- [packages/ui/hooks/useAnnotationHighlighter.ts](packages/ui/hooks/useAnnotationHighlighter.ts)
- [packages/ui/hooks/usePinpoint.question.test.tsx](packages/ui/hooks/usePinpoint.question.test.tsx)
- [packages/ui/hooks/usePinpoint.ts](packages/ui/hooks/usePinpoint.ts)
- [packages/ui/hooks/useResizablePanel.ts](packages/ui/hooks/useResizablePanel.ts)
- [packages/ui/hooks/useVimSelection.selectionScope.test.tsx](packages/ui/hooks/useVimSelection.selectionScope.test.tsx)
- [packages/ui/hooks/useVimSelection.test.tsx](packages/ui/hooks/useVimSelection.test.tsx)
- [packages/ui/hooks/useVimSelection.ts](packages/ui/hooks/useVimSelection.ts)
- [packages/ui/types.ts](packages/ui/types.ts)
- [packages/ui/utils/blockTargeting.blocks.test.tsx](packages/ui/utils/blockTargeting.blocks.test.tsx)
- [packages/ui/utils/blockTargeting.ts](packages/ui/utils/blockTargeting.ts)
- [packages/ui/utils/parser.test.ts](packages/ui/utils/parser.test.ts)
- [packages/ui/utils/parser.ts](packages/ui/utils/parser.ts)
- [packages/ui/utils/vimNavigation.ts](packages/ui/utils/vimNavigation.ts)
- [tests/e2e/toolstrip-rtl.spec.ts](tests/e2e/toolstrip-rtl.spec.ts)
- [tests/e2e/toolstrip-stacking.spec.ts](tests/e2e/toolstrip-stacking.spec.ts)

</details>



This leaf page details the implementation, data flow, and interactive components powering annotation creation across Plannotator's browser UI surfaces (`packages/editor/App.tsx`, `packages/ui/components/Viewer.tsx`, etc.). It covers annotation modes, annotation types, selection toolbars, comment popovers, specialized anchors (diagrams and image regions), attachments, and rich copy behavior.

Sources: [packages/editor/App.tsx:1-92](), [packages/ui/components/Viewer.tsx:1-130]()

---

## 1. Annotation Data Model and Types

Annotations are structured as JavaScript objects adhering to the `Annotation` interface in `packages/ui/types.ts`. They bind text selections, comments, metadata, and specialized anchors to document blocks.

| Field | Type | Description |
|---|---|---|
| `id` | `string` | Unique identifier, used as the `web-highlighter` bind ID |
| `type` | `AnnotationType` | `DELETION`, `COMMENT`, or `GLOBAL_COMMENT` |
| `originalText` | `string` | The text selected in the document |
| `text` | `string?` | The comment or replacement text entered by the reviewer |
| `author` | `string?` | Identity string minted by `getIdentity()` |
| `images` | `ImageAttachment[]?` | Attached images with names and storage paths |
| `startMeta`, `endMeta` | `AnnotationTextMeta?` | DOM-relative text positions for cross-element restoration |
| `createdAt` | `number` | Creation Unix timestamp in milliseconds |
| `isQuickLabel` | `boolean?` | True if created via a predefined Quick Label chip |
| `diagramAnchor` | `DiagramAnchor?` | Anchor metadata for comments on rendered diagrams |
| `imageRegion` | `ImageRegion?` | Pixel region metadata for image annotations |

### Annotation Types

```typescript
export enum AnnotationType {
  DELETION = 'DELETION',
  COMMENT = 'COMMENT',
  GLOBAL_COMMENT = 'GLOBAL_COMMENT',
}
```
([packages/ui/types.ts:20-24]())

- `DELETION`: Renders with a red strikethrough highlight in documents, marking text for removal.
- `COMMENT`: Renders with an accent-color highlight, associating reviewer notes with a specific text range or element.
- `GLOBAL_COMMENT`: Unattached plan-wide or document-wide note with no in-document highlight ring.

Sources: [packages/ui/types.ts:11-114](), [packages/ui/components/AnnotationPanel.tsx:37-47]()

---

## 2. Annotation Modes and Input Methods

The editing experience is driven by `EditorMode` and `InputMethod` state configurations managed within `useAnnotationHighlighter` (`packages/ui/hooks/useAnnotationHighlighter.ts`) and exposed via `Viewer` (`packages/ui/components/Viewer.tsx`).

### Editor Modes

| Mode (`EditorMode`) | Selection Behavior |
|---|---|
| `selection` | Opens `AnnotationToolbar` in menu step, letting reviewers choose type or action [packages/ui/components/AnnotationToolbar.tsx:168-174]() |
| `comment` | Immediately opens `CommentPopover` pre-configured for a `COMMENT` annotation [packages/ui/components/CommentPopover.tsx:84-99]() |
| `redline` | Immediately creates a `DELETION` annotation on selection without prompting |
| `quickLabel` | Triggers the `FloatingQuickLabelPicker` for quick classification [packages/ui/components/AnnotationToolbar.tsx:62]() |

### Input Methods

Plannotator supports two distinct input methods (`InputMethod`):
1. `drag`: Standard mouse or touch text selection range using the underlying `web-highlighter` library (`@plannotator/web-highlighter`).
2. `pinpoint`: Click-to-select blocks or elements via the `usePinpoint` hook (`packages/ui/hooks/usePinpoint.ts`), allowing fast interaction on structured text, code blocks, or raw HTML elements.

**Diagram: Natural Language to Code Entity Space — Annotation Selection & Creation Flow**

```mermaid
flowchart TD
    A["UserAction: DragSelection or PinpointClick"] --> B["useAnnotationHighlighter.ts: handleSelectionCreation"]
    B --> C{"EditorMode setting"}
    C -->|"'redline'"| D["AnnotationManager: createAnnotation(DELETION)"]
    C -->|"'comment'"| E["CommentPopover.tsx: renderCommentPopover"]
    C -->|"'quickLabel'"| F["FloatingQuickLabelPicker.tsx: renderPicker"]
    C -->|"'selection'"| G["AnnotationToolbar.tsx: renderToolbarMenu"]
    G -->|"Click Comment"| E
    G -->|"Click Deletion"| D
    G -->|"Click QuickLabel"| F
    E -->|"Submit"| H["Parser / exportAnnotations.ts"]
```

Sources: [packages/ui/types.ts:26-28](), [packages/ui/hooks/useAnnotationHighlighter.ts:1-52](), [packages/ui/components/AnnotationToolbar.tsx:168-174](), [packages/ui/components/CommentPopover.tsx:84-99]()

---

## 3. Toolbars, Toolstrips, and Comment Popovers

### AnnotationToolbar and AnnotationToolstrip
When a text selection occurs in `selection` mode, `AnnotationToolbar` (`packages/ui/components/AnnotationToolbar.tsx`) is rendered inside a React portal anchored to the bounding rect of the selection. 
- It provides buttons to copy the selected text, switch to comment mode, apply quick labels, or mark a deletion.
- Supports type-to-comment shortcuts: pressing any printable key immediately focuses the comment input with that character.
- `AnnotationToolstrip` (`packages/ui/components/AnnotationToolstrip.tsx`) provides persistent header-level controls for toggling modes and input methods globally.

### CommentPopover
`CommentPopover` (`packages/ui/components/CommentPopover.tsx`) handles comment composition. 
- It features drag-to-reposition capabilities (`useDraggable`), attachment buttons (`AttachmentsButton`), auto-saving drafts keyed by `draftKey` in a module-level draft store, and mention autocompletion (`useMentionAutocomplete`).
- Supports AI integration via `onAskAI` handlers (`CommentAskAIHandler`), passing context blocks and selection text.

**Diagram: Natural Language to Code Entity Space — Comment Popover and Draft Pipeline**

```mermaid
flowchart LR
    A["User Types in CommentPopover.tsx"] --> B["CommentPopover: handleTextChange"]
    B --> C["Module draftStore: persistence by draftKey"]
    B --> D["onDraftChange callback"]
    A --> E["AttachmentsButton.tsx: handleFileSelect"]
    E --> F["POST /api/upload"]
    F --> G["ImageAttachment[]"]
    G --> H["CommentPopover: onSubmit(text, images, mentions)"]
    H --> I["Viewer / App.tsx: onAddAnnotation"]
```

Sources: [packages/ui/components/AnnotationToolbar.tsx:46-208](), [packages/ui/components/AnnotationToolstrip.tsx:1-100](), [packages/ui/components/CommentPopover.tsx:1-143](), [packages/ui/hooks/useAnnotationHighlighter.ts:26-52]()

---

## 4. Specialized Anchors: Diagram Anchors and Image Regions

Beyond plain text selections, Plannotator supports rich anchors embedded within documents:

- **Diagram Anchors (`DiagramAnchor`)**: Comments created on rendered diagrams (Mermaid or Graphviz fences) attach via `diagramAnchor` metadata containing the diagram part ID, label, and source line [packages/ui/types.ts:107](). The text highlighter skips these, and the diagram overlay (`DiagramAnchorClaims`, `packages/ui/components/diagram/anchorClaims.ts`) restores them on the canvas.
- **Image Regions (`ImageRegion`)**: Comments targeting a specific portion of an image in a markdown document use `imageRegion` metadata [packages/ui/types.ts:108]() storing image source, line number, and pixel bounding box. They are drawn by `ImageLightbox` / `ImageRegions` components and exported as structured region references.

Sources: [packages/ui/types.ts:107-108](), [packages/ui/components/diagram/anchorClaims.ts:1-50](), [packages/ui/components/ImageLightbox.tsx:1-30]()

---

## 5. Attachments and Rich Copy

### Attachments (`AttachmentsButton`)
The `AttachmentsButton` component (`packages/ui/components/AttachmentsButton.tsx`) allows reviewers to attach reference images or files to any comment. It supports:
- Direct clipboard pasting (`ClipboardEvent` interception).
- Standard file browser upload via `fileInputRef`.
- Drag-and-drop file targets.
- Image markup and cropping via `ImageAnnotator` (`packages/ui/components/ImageAnnotator/index.tsx`), which generates annotated blobs uploaded through server endpoints.

### Rich Copy
Reviewers can copy selections or annotations with formatting preserved via `richCopySourceFromRange` (`packages/ui/hooks/useAnnotationHighlighter.ts`) and `copyTextToClipboard` (`packages/ui/utils/clipboard.ts`). This generates rich clipboard payloads combining markdown context and structured references for seamless pasting into AI agent chats or issue trackers.

Sources: [packages/ui/components/AttachmentsButton.tsx:1-198](), [packages/ui/components/ImageAnnotator/index.tsx:1-191](), [packages/ui/hooks/useAnnotationHighlighter.ts:21-33](), [packages/ui/utils/clipboard.ts:1-50]()

---

# Page: Code Review

# Code Review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adr/research/SPIKE-mobile-touch-range-selection-20260816.md](adr/research/SPIKE-mobile-touch-range-selection-20260816.md)
- [apps/marketing/src/content/docs/commands/code-review.md](apps/marketing/src/content/docs/commands/code-review.md)
- [apps/marketing/src/content/docs/commands/plan-review.md](apps/marketing/src/content/docs/commands/plan-review.md)
- [apps/marketing/src/content/docs/getting-started/quickstart.md](apps/marketing/src/content/docs/getting-started/quickstart.md)
- [apps/marketing/src/content/docs/getting-started/ui-settings.md](apps/marketing/src/content/docs/getting-started/ui-settings.md)
- [docs/agent-guides/code-review.md](docs/agent-guides/code-review.md)
- [packages/ai/providers/ask-ai-env.test.ts](packages/ai/providers/ask-ai-env.test.ts)
- [packages/ai/providers/ask-ai-env.ts](packages/ai/providers/ask-ai-env.ts)
- [packages/ai/providers/codex-app-server.ts](packages/ai/providers/codex-app-server.ts)
- [packages/review-editor/App.commitsJj.test.tsx](packages/review-editor/App.commitsJj.test.tsx)
- [packages/review-editor/App.emptyDiffSwitch.test.tsx](packages/review-editor/App.emptyDiffSwitch.test.tsx)
- [packages/review-editor/App.panelView.test.tsx](packages/review-editor/App.panelView.test.tsx)
- [packages/review-editor/components/AllFilesCodeView.lifecycle.test.tsx](packages/review-editor/components/AllFilesCodeView.lifecycle.test.tsx)
- [packages/review-editor/components/AllFilesCodeView.tsx](packages/review-editor/components/AllFilesCodeView.tsx)
- [packages/review-editor/components/DiffViewer.compactTouchSelection.test.tsx](packages/review-editor/components/DiffViewer.compactTouchSelection.test.tsx)
- [packages/review-editor/components/DiffViewer.headerControls.test.tsx](packages/review-editor/components/DiffViewer.headerControls.test.tsx)
- [packages/review-editor/components/DiffViewer.tsx](packages/review-editor/components/DiffViewer.tsx)
- [packages/review-editor/components/FileHeader.tsx](packages/review-editor/components/FileHeader.tsx)
- [packages/review-editor/components/FileTree.allFiles.test.tsx](packages/review-editor/components/FileTree.allFiles.test.tsx)
- [packages/review-editor/components/FileTree.fileKinds.test.tsx](packages/review-editor/components/FileTree.fileKinds.test.tsx)
- [packages/review-editor/components/FileTree.search-placement.test.tsx](packages/review-editor/components/FileTree.search-placement.test.tsx)
- [packages/review-editor/components/FileTreeNode.controls.test.tsx](packages/review-editor/components/FileTreeNode.controls.test.tsx)
- [packages/review-editor/components/PanelChrome.test.tsx](packages/review-editor/components/PanelChrome.test.tsx)
- [packages/review-editor/components/RepoFileTree.tsx](packages/review-editor/components/RepoFileTree.tsx)
- [packages/review-editor/components/ReviewPanelHeader.test.tsx](packages/review-editor/components/ReviewPanelHeader.test.tsx)
- [packages/review-editor/components/ReviewPanelHeader.tsx](packages/review-editor/components/ReviewPanelHeader.tsx)
- [packages/review-editor/dock/ReviewStateContext.tsx](packages/review-editor/dock/ReviewStateContext.tsx)
- [packages/review-editor/dock/panels/ReviewAllFilesDiffPanel.tsx](packages/review-editor/dock/panels/ReviewAllFilesDiffPanel.tsx)
- [packages/review-editor/dock/panels/ReviewDiffPanel.tsx](packages/review-editor/dock/panels/ReviewDiffPanel.tsx)
- [packages/review-editor/utils/lineSelectionBehavior.test.ts](packages/review-editor/utils/lineSelectionBehavior.test.ts)
- [packages/review-editor/utils/lineSelectionBehavior.ts](packages/review-editor/utils/lineSelectionBehavior.ts)
- [packages/review-editor/utils/repoTree.ts](packages/review-editor/utils/repoTree.ts)
- [packages/ui/hooks/useAgents.ts](packages/ui/hooks/useAgents.ts)
- [packages/ui/utils/agentSwitch.test.ts](packages/ui/utils/agentSwitch.test.ts)
- [packages/ui/utils/agentSwitch.ts](packages/ui/utils/agentSwitch.ts)
- [packages/ui/utils/planSave.ts](packages/ui/utils/planSave.ts)
- [patches/@opencode-ai%2Fsdk@1.19.3.patch](patches/@opencode-ai%2Fsdk@1.19.3.patch)
- [tests/e2e/review-explorer.spec.ts](tests/e2e/review-explorer.spec.ts)

</details>



This page details the `/plannotator-review` workflow, covering diff rendering, split and unified views, the file tree and repository explorer, line annotations, code suggestions, commit/section panels, pull request selection, and feedback submission mechanisms.

Sources: [docs/agent-guides/code-review.md:1-110](), [apps/marketing/src/content/docs/commands/code-review.md:1-135]()

---

## Triggering and Review Target Resolution

The code review workflow is initiated via the `/plannotator-review` slash command in agent hosts or by invoking the CLI `plannotator review` subcommand [docs/agent-guides/code-review.md:4-7](). The server initializes a local review session, starts an HTTP server, and opens the review UI [apps/marketing/src/content/docs/commands/code-review.md:77-88]().

Targets can be local directories, worktrees, patch files (`--patch-file`), or pull request/merge request URLs (`gh` CLI integration for GitHub, `glab` for GitLab, or API tokens for Bitbucket Cloud) [apps/marketing/src/content/docs/commands/code-review.md:19-64]().

**Natural Language to Code Entity Mapping: Review Initialization**

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL1["Review_this_directory"]
    NL2["Review_GitHub_PR_123"]
    NL3["Review_raw_patch_file"]
  end

  subgraph "Code Entity Space"
    NL1 --> CE1["parseReviewArgs_resolveReviewTarget(packages/shared/review-core.ts)"]
    NL2 --> CE2["runVcsDiff_ghCLI(packages/server/review.ts)"]
    NL3 --> CE3["plannotator_review_patch_file(packages/server/review.ts)"]
    CE1 --> CE4["startReviewServer(packages/server/review.ts)"]
    CE2 --> CE4
    CE3 --> CE4
    CE4 --> CE5["ReviewApp(packages/review-editor/App.tsx)"]
  end
```

Sources: [docs/agent-guides/code-review.md:4-13](), [apps/marketing/src/content/docs/commands/code-review.md:19-64]()

---

## Interface Architecture and Dockview Layout

The review interface is constructed using `dockview-react` inside `ReviewApp` [packages/review-editor/App.tsx:46](). Global state is provided by `ReviewStateProvider` in `ReviewStateContext.tsx` [packages/review-editor/dock/ReviewStateContext.tsx:36-136](). Panels are registered dynamically or statically into dockview containers.

| Panel / Component | Role & Source File |
|---|---|
| `ReviewDiffPanel` | Adapts individual file diff views to dockview [`packages/review-editor/dock/panels/ReviewDiffPanel.tsx:19-24`]() |
| `ReviewAllFilesDiffPanel` | Renders all changed files sequentially via `AllFilesCodeView` [`packages/review-editor/dock/panels/ReviewAllFilesDiffPanel.tsx:37-145`]() |
| `FileTree` / `RepoFileTree` | Provides navigation, file kinds, and search filtering [`packages/review-editor/components/RepoFileTree.tsx:1-30`]() |
| `ReviewSidebar` | Tabbed access to annotations, AI chat, and commit/PR metadata [`packages/review-editor/components/ReviewSidebar.tsx:1-30`]() |

Sources: [packages/review-editor/App.tsx:46](), [packages/review-editor/dock/ReviewStateContext.tsx:36-136](), [packages/review-editor/dock/panels/ReviewDiffPanel.tsx:19-24](), [packages/review-editor/dock/panels/ReviewAllFilesDiffPanel.tsx:37-145]()

---

## Diff Display: Split vs. Unified and Color-Free VCS

The review editor supports both **split** and **unified** diff layouts, controlled via `onDiffStyleChange` in `ReviewState` [packages/review-editor/dock/ReviewStateContext.tsx:45-47](). Diffs are parsed and rendered via `DiffViewer` [packages/review-editor/components/DiffViewer.tsx:90-111]() using `@pierre/diffs/react` [packages/review-editor/components/DiffViewer.tsx:2]().

To ensure robust diff parsing across diverse environments, git commands are executed through `prepareGitCommand` which prepends `GIT_COLOR_FREE_ARGS` (`--no-pager` and `-c color.*=never`) to prevent colored ANSI escape codes from corrupting file identity parsing [docs/agent-guides/code-review.md:21-37]().

Sources: [packages/review-editor/dock/ReviewStateContext.tsx:45-47](), [packages/review-editor/components/DiffViewer.tsx:2-111](), [docs/agent-guides/code-review.md:21-37]()

---

## File Tree and Repository Explorer

The file explorer surface (`AllFilesCodeView`) renders changed files inside a unified virtualized scroll container [packages/review-editor/components/AllFilesCodeView.tsx:82-88](). It supports tree, kind, and list ordering modes [packages/review-editor/components/AllFilesCodeView.tsx:78-79]().

Each file header (`FileHeader`) exposes quick controls for viewed status (`isViewed`), staging (`isStaged`), collapsing, markdown previews (Source / Changes / Read), and opening files in local editors [packages/review-editor/components/FileHeader.tsx:127-155]().

Sources: [packages/review-editor/components/AllFilesCodeView.tsx:78-88](), [packages/review-editor/components/FileHeader.tsx:127-155]()

---

## Line Annotations and Code Suggestions

Users can annotate code by selecting line ranges in the gutter or diff body.

**Natural Language to Code Entity Mapping: Annotation Workflow**

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL1["Add_comment_on_line_10"]
    NL2["Propose_code_suggestion"]
  end

  subgraph "Code Entity Space"
    NL1 --> CE1["DiffViewer_Gutter_Utility(packages/review-editor/components/DiffViewer.tsx)"]
    NL2 --> CE2["ToolbarHost_useAnnotationToolbar(packages/review-editor/components/ToolbarHost.tsx)"]
    CE1 --> CE3["onAddAnnotation(packages/review-editor/dock/ReviewStateContext.tsx)"]
    CE2 --> CE3
    CE3 --> CE4["CodeAnnotation_Store(packages/ui/types/index.ts)"]
    CE4 --> CE5["InlineAnnotation_Render(packages/review-editor/components/InlineAnnotation.tsx)"]
  end
```

**Annotation Flow Sequence:**
1. User clicks the gutter utility button or drags to select a line range [packages/review-editor/components/DiffViewer.tsx:130-132]().
2. `ToolbarHost` opens with inputs for comments, tags, and code suggestions [packages/review-editor/components/DiffViewer.tsx:14]().
3. Submitting triggers `onAddAnnotation`, creating a `CodeAnnotation` record [packages/review-editor/dock/ReviewStateContext.tsx:121-122]().
4. `InlineAnnotation` renders the comment card directly in the diff stream [packages/review-editor/components/InlineAnnotation.tsx:1-30]().

Sources: [packages/review-editor/components/DiffViewer.tsx:12-132](), [packages/review-editor/dock/ReviewStateContext.tsx:121-122](), [packages/review-editor/components/InlineAnnotation.tsx:1-30]()

---

## Commits, Sections Panels, and Rich Previews

When reviewing a commit or pull request, specialized headers and preview cards enrich the diff view:
- **Commit Description Header**: Displays full commit messages and metadata above file lists [`packages/review-editor/components/CommitDescriptionHeader.tsx`]() [packages/review-editor/dock/panels/ReviewAllFilesDiffPanel.tsx:45-49]().
- **Package Changes Card**: Automatically analyzes updates to `package.json` and lockfiles [`packages/review-editor/components/PackageChangesCard.tsx`]() [packages/review-editor/dock/panels/ReviewAllFilesDiffPanel.tsx:76-92]().
- **Markdown & Image Previews**: Renders side-by-side or before/after visual diffs for images and parsed Markdown views (`MarkdownFilePreview`) [packages/review-editor/dock/panels/ReviewAllFilesDiffPanel.tsx:54-135]().

Sources: [packages/review-editor/dock/panels/ReviewAllFilesDiffPanel.tsx:45-135]()

---

## PR Selection and Stack Modes

When reviewing pull requests, Plannotator detects stacked PR structures [apps/marketing/src/content/docs/commands/code-review.md:118-124](). The review header allows switching between:
- **Layer**: Focuses on the current PR layer diff (the safe mode for posting platform comments) [apps/marketing/src/content/docs/commands/code-review.md:118-122]().
- **Full stack**: Shows changes from the repository default branch through the checked-out head for complete context comprehension [apps/marketing/src/content/docs/commands/code-review.md:120-123]().

Sources: [apps/marketing/src/content/docs/commands/code-review.md:118-124]()

---

## Submitting Feedback and Decision Control

Review finalization is managed through the review header and `ReviewSubmissionDialog` using `DecisionControl` [docs/agent-guides/code-review.md:84-95]().

- **Approve**: Sends an approved signal (bare approval or carrying notes/annotations) [docs/agent-guides/code-review.md:100-110]().
- **Send Feedback**: Packages all `CodeAnnotation` items into a structured markdown report sent to `/api/feedback` [packages/review-editor/App.tsx:62-64]().
- **Platform Posting**: In PR mode, comments and review decisions (Comment, Request Changes, Approve) can be posted directly back to GitHub, GitLab, or Bitbucket Cloud APIs [apps/marketing/src/content/docs/commands/code-review.md:115-116]().

Sources: [docs/agent-guides/code-review.md:84-110](), [apps/marketing/src/content/docs/commands/code-review.md:115-116](), [packages/review-editor/App.tsx:62-64]()

---
Sources: [docs/agent-guides/code-review.md:1-110](), [apps/marketing/src/content/docs/commands/code-review.md:1-135](), [packages/review-editor/components/DiffViewer.tsx:1-143](), [packages/review-editor/dock/ReviewStateContext.tsx:1-123](), [packages/review-editor/dock/panels/ReviewAllFilesDiffPanel.tsx:1-153]()

---

# Page: Sharing and Guided Reviews

# Sharing and Guided Reviews

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [apps/hook/server/claude-mod-plan.ts](apps/hook/server/claude-mod-plan.ts)
- [apps/hook/server/plan-history-root.test.ts](apps/hook/server/plan-history-root.test.ts)
- [apps/marketing/src/content/docs/guides/ai-code-review.md](apps/marketing/src/content/docs/guides/ai-code-review.md)
- [apps/pi-extension/server/agent-jobs.ts](apps/pi-extension/server/agent-jobs.ts)
- [bun.lock](bun.lock)
- [docs/agent-guides/guides-and-shared-ui.md](docs/agent-guides/guides-and-shared-ui.md)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/review-prompt.ts](packages/core/review-prompt.ts)
- [packages/review-editor/components/guide/GuideEmptyState.tsx](packages/review-editor/components/guide/GuideEmptyState.tsx)
- [packages/review-editor/dock/panels/ReviewAgentJobDetailPanel.tsx](packages/review-editor/dock/panels/ReviewAgentJobDetailPanel.tsx)
- [packages/server/agent-jobs.ts](packages/server/agent-jobs.ts)
- [packages/server/ai-disabled.test.ts](packages/server/ai-disabled.test.ts)
- [packages/server/claude-job-isolation.test.ts](packages/server/claude-job-isolation.test.ts)
- [packages/server/claude-review.ts](packages/server/claude-review.ts)
- [packages/server/codex-command-builders.test.ts](packages/server/codex-command-builders.test.ts)
- [packages/server/codex-review.ts](packages/server/codex-review.ts)
- [packages/server/guide/guide-review.test.ts](packages/server/guide/guide-review.test.ts)
- [packages/server/guide/guide-review.ts](packages/server/guide/guide-review.ts)
- [packages/server/marker-review.test.ts](packages/server/marker-review.test.ts)
- [packages/server/marker-review.ts](packages/server/marker-review.ts)
- [packages/server/review-ingestion.test.ts](packages/server/review-ingestion.test.ts)
- [packages/server/storage.test.ts](packages/server/storage.test.ts)
- [packages/server/storage.ts](packages/server/storage.ts)
- [packages/server/tour/tour-review.test.ts](packages/server/tour/tour-review.test.ts)
- [packages/server/tour/tour-review.ts](packages/server/tour/tour-review.ts)
- [packages/shared/data-dir.test.ts](packages/shared/data-dir.test.ts)
- [packages/shared/guide.ts](packages/shared/guide.ts)
- [packages/shared/improvement-hooks.test.ts](packages/shared/improvement-hooks.test.ts)
- [packages/shared/improvement-hooks.ts](packages/shared/improvement-hooks.ts)
- [packages/shared/storage.ts](packages/shared/storage.ts)
- [packages/ui/HANDOFF.md](packages/ui/HANDOFF.md)
- [packages/ui/README.md](packages/ui/README.md)
- [packages/ui/components/AgentsTab.tsx](packages/ui/components/AgentsTab.tsx)
- [packages/ui/hooks/useAgentJobs.ts](packages/ui/hooks/useAgentJobs.ts)
- [packages/ui/hooks/useAgentSettings.test.ts](packages/ui/hooks/useAgentSettings.test.ts)
- [packages/ui/hooks/useAgentSettings.ts](packages/ui/hooks/useAgentSettings.ts)
- [packages/ui/hooks/useSharing.ts](packages/ui/hooks/useSharing.ts)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/utils/sharing.ts](packages/ui/utils/sharing.ts)

</details>



## Purpose and Scope

This page documents Plannotator's dual capabilities for collaboration and review distribution: **Sharing Mechanisms** (URL hash encoding and zero-knowledge encrypted short URLs via the paste service) and **Portable Guided Reviews** (stand-alone, single-file HTML guides powered by `apps/guides-show`, guide snapshots, and `@plannotator/guide-viewer`). These features allow reviewers and AI coding agents to share interactive plans, diff annotations, and structured code tours without requiring central user accounts or live backend servers.

Sources: [packages/ui/utils/sharing.ts:1-9](), [docs/agent-guides/guides-and-shared-ui.md:1-20]()

---

## Sharing Mechanisms

Plannotator's sharing system enables team collaboration through a zero-backend, privacy-first model:
- **URL Hash Encoding**: Small plans and review states are compressed and embedded entirely in the URL hash fragment (`#...`), ensuring the static share portal sees no unencrypted data.
- **Encrypted Short URLs**: Large payloads are encrypted client-side using the Web Crypto API before being stored in the **Paste Service**, maintaining a zero-knowledge architecture where decryption keys reside exclusively in the URL fragment.

Sources: [packages/ui/utils/sharing.ts:162-182](), [packages/ui/hooks/useSharing.ts:127-177]()

### Sharing Pipeline & Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPlan["User Plan & Annotations"]
        ShareButton["Share Action in UI"]
    end

    subgraph "Code Entity Space (@plannotator/ui)"
        SharingHook["useSharing() Hook (packages/ui/hooks/useSharing.ts)"]
        SharingUtils["sharing.ts (packages/ui/utils/sharing.ts)"]
        CryptoUtil["crypto.ts (packages/shared/crypto.ts)"]
    end

    subgraph "External / Storage Space"
        HashFragment["URL Hash Fragment (#...)"]
        PasteSvc["Paste Service (apps/paste-service/core/handler.ts)"]
    end

    UserPlan --> ShareButton
    ShareButton --> SharingHook
    SharingHook --> SharingUtils
    SharingUtils -->|"deflate-raw + base64url"| HashFragment
    SharingUtils -->|"encrypt(Payload, randomKey)"| CryptoUtil
    CryptoUtil -->|"Ciphertext Upload"| PasteSvc
```

Sources: [packages/ui/utils/sharing.ts:1-32](), [packages/ui/hooks/useSharing.ts:11-23](), [apps/paste-service/core/handler.ts:1-153]()

---

## Share Payload Format and Compression

The `SharePayload` interface minimizes field names to conserve space across URL parameters and encrypted payloads:

| Field | Type | Description |
|-------|------|-------------|
| `p` | `string` | Complete plan markdown content. |
| `a` | `ShareableAnnotation[]` | Array of compressed annotation tuples. |
| `g` | `ShareableImage[]?` | Global attachments (images) as `[path, name]` tuples. |
| `d` | `(string \| null)[]?` | Diff context (added/removed) for each annotation. |
| `s` | `(string \| undefined)[]?` | Source per annotation (e.g., linter or agent). |
| `h` | `string?` | Raw HTML content for HTML render mode. |
| `r` | `'html' \| 'asciidoc'?` | Render mode flag. |

Sources: [packages/ui/utils/sharing.ts:24-32](), [packages/ui/utils/sharing.ts:52-55]()

### Annotation Compression
Full `Annotation` objects are converted to minimal tuples by `toShareable()` in [packages/ui/utils/sharing.ts]() to reduce string length:
- **Deletion**: `['D', originalText, author, images?]`
- **Comment**: `['C', originalText, commentText, author, images?, isQuickLabel?]`
- **Global**: `['G', commentText, author, images?]`

Sources: [packages/ui/utils/sharing.ts:19-22](), [packages/ui/utils/sharing.ts:63-83]()

---

## Importing and Restoring Annotations

When a teammate opens a share link, the `useSharing` hook extracts the payload from the hash fragment or retrieves ciphertext from the paste service, decrypts it locally, and populates `pendingSharedAnnotations` [packages/ui/hooks/useSharing.ts:127-180](). The viewer re-anchors these annotations to the rendered document automatically.

```mermaid
sequenceDiagram
    participant Viewer as "Viewer App"
    participant Hook as "useSharing() (packages/ui/hooks/useSharing.ts)"
    participant Crypto as "crypto.ts (packages/shared/crypto.ts)"
    participant Paste as "Paste Service API"

    Viewer->>Hook: "Mount with location.hash or /p/<id>"
    alt Short URL (/p/<id>)
        Hook->>Paste: "GET /api/paste/<id>"
        Paste-->>Hook: "Ciphertext"
        Hook->>Crypto: "decrypt(Ciphertext, key from hash)"
    else Hash Payload
        Hook->>Crypto: "decompress & parse base64url hash"
    end
    Crypto-->>Hook: "SharePayload"
    Hook-->>Viewer: "pendingSharedAnnotations + sharedGlobalAttachments"
```

Sources: [packages/ui/hooks/useSharing.ts:127-180](), [packages/ui/utils/sharing.ts:90-147]()

---

## Portable Guided Reviews

Guided Reviews extend Plannotator by allowing AI agents or users to package a code review into a single, portable HTML file (`apps/guides-show`). 

### Core Architecture & Invariants

- **Single HTML Export**: A guide exports as one self-contained HTML file (sized roughly equivalent to the diff) that pins a specific viewer build hosted on `guides.show` (`viewer.<hash>.js/.css` with Subresource Integrity) [docs/agent-guides/guides-and-shared-ui.md:5]().
- **Diff Snapshotting**: The diff described by a guide is captured when the guide job launches (`changedFilesSnapshot`) and stored alongside the saved guide as `{id}.patch`. Exports never read the on-screen diff directly [docs/agent-guides/guides-and-shared-ui.md:7]().
- **Read-Only Viewer**: The viewer chain (`@plannotator/guide-viewer`) operates over `AllFilesCodeView` in `readOnly` mode, ensuring no behavioral drift between the review app and the exported artifact [docs/agent-guides/guides-and-shared-ui.md:7]().

Sources: [docs/agent-guides/guides-and-shared-ui.md:1-12](), [packages/server/guide/guide-review.ts:1-86]()

### Guided Review Structure

```mermaid
graph TD
    subgraph "Natural Language & Code Space"
        AgentReview["AI Agent / Reviewer"]
        GuidePrompt["Guide Prompt & Schema (packages/core/guide-prompt.ts)"]
    end

    subgraph "Server & Core Infrastructure"
        GuideReviewSvc["guide-review.ts (packages/server/guide/guide-review.ts)"]
        GuideBuilder["guide-builder.ts (packages/core/guide-builder.ts)"]
        GuideFormat["guide-format.ts (packages/core/guide-format.ts)"]
    end

    subgraph "Client & Viewer Packages"
        GuidesShow["apps/guides-show"]
        GuideViewer["@plannotator/guide-viewer"]
        ExportedHTML["Portable HTML Snapshot"]
    end

    AgentReview --> GuidePrompt
    GuidePrompt --> GuideReviewSvc
    GuideReviewSvc --> GuideBuilder
    GuideBuilder --> GuideFormat
    GuideFormat --> ExportedHTML
    ExportedHTML --> GuidesShow
    GuidesShow --> GuideViewer
```

Sources: [docs/agent-guides/guides-and-shared-ui.md:1-20](), [packages/server/guide/guide-review.ts:1-86]()

---

## Format Version 2 and Rich Overview

Guided reviews support **Format Version 2**, which introduces optional overview metadata (`guide.overview`) containing explanatory text and architecture diagrams (`kind: "mermaid" | "html"`) [docs/agent-guides/guides-and-shared-ui.md:15]().

- **Version Coherence**: `buildGuideSnapshot` writes version 2 when an overview is present and version 1 otherwise. Older pinned viewers reject unknown fields safely, while `parseGuideSnapshot` reads both formats [docs/agent-guides/guides-and-shared-ui.md:15]().
- **Guide Links**: [packages/core/guide-links.ts]() parses rich references (`code:path`, `code:path#L24-L40`, `symbol:name`, `chapter:N`), allowing prose and Mermaid diagrams to deep-link directly into code chapters and files within the viewer [docs/agent-guides/guides-and-shared-ui.md:17]().

Sources: [docs/agent-guides/guides-and-shared-ui.md:13-20]()

---

## Configuration Reference

Sharing behavior and service endpoints are configured via environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `PLANNOTATOR_SHARE_URL` | `https://share.plannotator.ai` | Base URL for the share portal SPA. |
| `PLANNOTATOR_PASTE_URL` | `https://plannotator-paste.plannotator.workers.dev` | API endpoint for the Paste Service. |
| `PASTE_TTL_DAYS` | `7` | Auto-delete duration for stored pastes. |
| `PASTE_MAX_SIZE` | `5242880` | Max encrypted payload size (5 MB). |

Sources: [apps/ marketing/src/content/docs/guides/self-hosting.md:104-107](), [apps/paste-service/core/handler.ts:9-14]()

---

# Page: Settings and Themes

# Settings and Themes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/vscode-extension/src/guides/reader/theme.ts](apps/vscode-extension/src/guides/reader/theme.ts)
- [packages/editor/App.tsx](packages/editor/App.tsx)
- [packages/editor/components/annotateAgentTerminalTheme.ts](packages/editor/components/annotateAgentTerminalTheme.ts)
- [packages/editor/index.css](packages/editor/index.css)
- [packages/inbox/components/Palettes.tsx](packages/inbox/components/Palettes.tsx)
- [packages/inbox/palettePicker.test.tsx](packages/inbox/palettePicker.test.tsx)
- [packages/inbox/theme.ts](packages/inbox/theme.ts)
- [packages/inbox/themeToggle.test.tsx](packages/inbox/themeToggle.test.tsx)
- [packages/review-editor/components/DiffOptionsPopover.tsx](packages/review-editor/components/DiffOptionsPopover.tsx)
- [packages/review-editor/components/ReviewHeaderMenu.tsx](packages/review-editor/components/ReviewHeaderMenu.tsx)
- [packages/shared/external-annotation.ts](packages/shared/external-annotation.ts)
- [packages/ui/components/ActionMenu.test.tsx](packages/ui/components/ActionMenu.test.tsx)
- [packages/ui/components/ActionMenu.tsx](packages/ui/components/ActionMenu.tsx)
- [packages/ui/components/AnnotationPanel.tsx](packages/ui/components/AnnotationPanel.tsx)
- [packages/ui/components/ApproveDropdown.tsx](packages/ui/components/ApproveDropdown.tsx)
- [packages/ui/components/AttachmentsButton.tsx](packages/ui/components/AttachmentsButton.tsx)
- [packages/ui/components/BlockRenderer.tsx](packages/ui/components/BlockRenderer.tsx)
- [packages/ui/components/ImageAnnotator/ImageAnnotator.layout.test.tsx](packages/ui/components/ImageAnnotator/ImageAnnotator.layout.test.tsx)
- [packages/ui/components/ImageAnnotator/Toolbar.tsx](packages/ui/components/ImageAnnotator/Toolbar.tsx)
- [packages/ui/components/ImageAnnotator/index.tsx](packages/ui/components/ImageAnnotator/index.tsx)
- [packages/ui/components/ListItemBody.tsx](packages/ui/components/ListItemBody.tsx)
- [packages/ui/components/ListMarker.tsx](packages/ui/components/ListMarker.tsx)
- [packages/ui/components/MenuVersionSection.tsx](packages/ui/components/MenuVersionSection.tsx)
- [packages/ui/components/PlanHeaderMenu.tsx](packages/ui/components/PlanHeaderMenu.tsx)
- [packages/ui/components/Settings.tsx](packages/ui/components/Settings.tsx)
- [packages/ui/components/ThemeTab.tsx](packages/ui/components/ThemeTab.tsx)
- [packages/ui/components/Viewer.tsx](packages/ui/components/Viewer.tsx)
- [packages/ui/components/icons/themeIcons.tsx](packages/ui/components/icons/themeIcons.tsx)
- [packages/ui/components/plan-diff/PlanCleanDiffView.tsx](packages/ui/components/plan-diff/PlanCleanDiffView.tsx)
- [packages/ui/config/settings.ts](packages/ui/config/settings.ts)
- [packages/ui/hooks/useAnnotationHighlighter.ts](packages/ui/hooks/useAnnotationHighlighter.ts)
- [packages/ui/hooks/useScrollKeyRouting.test.tsx](packages/ui/hooks/useScrollKeyRouting.test.tsx)
- [packages/ui/hooks/useScrollKeyRouting.ts](packages/ui/hooks/useScrollKeyRouting.ts)
- [packages/ui/hooks/useThemePaletteHalves.ts](packages/ui/hooks/useThemePaletteHalves.ts)
- [packages/ui/hooks/useUpdateCheck.ts](packages/ui/hooks/useUpdateCheck.ts)
- [packages/ui/hooks/useVimDocumentFocus.ts](packages/ui/hooks/useVimDocumentFocus.ts)
- [packages/ui/theme.css](packages/ui/theme.css)
- [packages/ui/themes/plannotator-graphite.css](packages/ui/themes/plannotator-graphite.css)
- [packages/ui/themes/plannotator-modern.css](packages/ui/themes/plannotator-modern.css)
- [packages/ui/themes/tokyo-night-moon.css](packages/ui/themes/tokyo-night-moon.css)
- [packages/ui/types.ts](packages/ui/types.ts)
- [packages/ui/utils/parser.test.ts](packages/ui/utils/parser.test.ts)
- [packages/ui/utils/parser.ts](packages/ui/utils/parser.ts)
- [packages/ui/utils/planAgentInstructions.ts](packages/ui/utils/planAgentInstructions.ts)
- [packages/ui/utils/reviewAgentInstructions.ts](packages/ui/utils/reviewAgentInstructions.ts)
- [packages/ui/utils/syntaxTheme.ts](packages/ui/utils/syntaxTheme.ts)
- [packages/ui/utils/themeRegistry.ts](packages/ui/utils/themeRegistry.ts)
- [tests/manual/local/test-opencode-review.sh](tests/manual/local/test-opencode-review.sh)

</details>



This page documents all configurable settings available in the Plannotator user interface, their hybrid persistence mechanisms (cookies and server-side config files), note-taking and documentation integrations (Obsidian, Bear, Octarine, Notion), and the comprehensive theme registry and theme pair system.

---

## 1. Persistence Model

Plannotator runs local HTTP servers on dynamic ports for individual review sessions. Because `localStorage` is scoped strictly to port numbers, it is unsuitable for persisting user preferences across different sessions. Plannotator solves this by routing configuration reads and writes through a cookie-backed storage abstraction with a one-year expiration [packages/ui/utils/storage.ts:9-53]().

Selected configuration keys also sync to disk at `~/.plannotator/config.json` via the server-side API endpoint `POST /api/config` [packages/server/index.ts:190-205](), [packages/shared/config.ts:150-154]().

### The `SETTINGS` Registry
All user-facing settings are registered in the `SETTINGS` metadata map [packages/ui/config/settings.ts:155-161](), which specifies default values, cookie codecs (`fromCookie`, `toCookie`), and optional server-side keys (`serverKey`, `fromServer`, `toServer`).

Sources: [packages/ui/utils/storage.ts:9-53](), [packages/ui/config/settings.ts:155-161](), [packages/shared/config.ts:150-171](), [packages/server/index.ts:190-205]()

---

## 2. Settings Architecture and Data Flow

The `Settings` React component [packages/ui/components/Settings.tsx:76-114]() provides a tabbed modal interface for configuring identity, display preferences, themes, Vim mode, and external tool integrations.

### Settings Persistence Flow

```mermaid
flowchart TD
    subgraph "Browser Space (packages/ui)"
        SettingsComp["Settings.tsx"]
        ConfigStore["configStore (settings.ts)"]
        CookieStorage["storage.ts"]
    end

    subgraph "Server Space (packages/server)"
        ConfigRoute["POST /api/config (index.ts)"]
        ConfigDisk["~/.plannotator/config.json"]
    end

    SettingsComp -- "1. modify setting" --> ConfigStore
    ConfigStore -- "2. persist cookie" --> CookieStorage
    ConfigStore -- "3. sync serverKey" --> ConfigRoute
    ConfigRoute -- "4. write disk" --> ConfigDisk
```

Sources: [packages/ui/components/Settings.tsx:76-114](), [packages/ui/config/settings.ts:144-161](), [packages/server/index.ts:190-205]()

---

## 3. General Settings

### Identity
Author names for annotations are generated automatically or customized by the user.
- Managed by `getIdentity()`, `regenerateIdentity()`, and `setCustomIdentity()` [packages/ui/components/Settings.tsx:36]().
- Persisted under the cookie key `plannotator-identity` and synced to server key `displayName` [packages/ui/config/settings.ts:156]().

### Permission Mode
Configures automation levels for agent interactions (e.g., Claude Code execution) [packages/ui/utils/permissionMode.ts:35]().
- Options include manual approval (`default`), auto-approving file modifications (`acceptEdits`), and full bypass (`bypassPermissions`).

### Agent Switching
Defines which agent a runner (such as OpenCode) switches to upon plan approval [packages/ui/utils/agentSwitch.ts:65-71]().

Sources: [packages/ui/components/Settings.tsx:36-71](), [packages/ui/config/settings.ts:155-161](), [packages/ui/utils/permissionMode.ts:35]()

---

## 4. Display, Text Size, and Diff Options

The display tab controls layout geometry, text scaling, fonts, and diff rendering preferences.

| Setting Category | Options / Range | Code Identifier / Hook |
|---|---|---|
| **Text Size** | Compact, Default, Large | `documentTextSize`, `DOCUMENT_TEXT_SIZE_OPTIONS` [packages/ui/utils/documentTextSize.ts:24]() |
| **Document Font** | Mono / Sans / Custom families | `documentFontFamily`, `DOCUMENT_FONT_OPTIONS` [packages/ui/utils/documentFont.ts:25]() |
| **Diff Style** | Split vs Unified | `setReviewDefaultDiffType` [packages/ui/config/settings.ts:15-18]() |
| **Line Intensity** | Subtle, Normal, Strong | `DiffLineBgIntensity` [packages/ui/config/settings.ts:8-16](), [packages/ui/config/settings.ts:126-129]() |

Sources: [packages/ui/components/Settings.tsx:104-111](), [packages/ui/config/settings.ts:126-142](), [packages/ui/utils/documentTextSize.ts:24]()

---

## 5. Vim Mode and Keybindings

Plannotator includes an integrated Vim mode overlay and key-navigation map for keyboard-driven review workflows [packages/ui/theme.css:94-226]().
- Editor focus requests are dispatched via `requestVimDocumentFocus()` [packages/ui/components/Settings.tsx:110]().
- Visual HUD feedback and reticle elements are styled through `.vim-target-reticle` and `.vim-key-hud__map-toggle` [packages/ui/theme.css:94-214]().

Sources: [packages/ui/components/Settings.tsx:97-110](), [packages/ui/theme.css:94-226]()

---

## 6. Plan Saving and Note-Taking Integrations

Plannotator integrates with external note-taking applications to archive approved plans and feedback reports.

### Obsidian
- **Vault Discovery**: Automatically scans local paths for Obsidian configuration directories via `getObsidianSettings()` and `getEffectiveVaultPath()` [packages/ui/utils/obsidian.ts:39-44]().
- **Frontmatter Serialization**: Generates structured YAML frontmatter containing creation timestamps, source metadata, and tags [packages/ui/utils/obsidian.ts:43-44]().

### Bear, Octarine, and Notion
- **Bear & Octarine**: Invoke custom URI schemes (`bear://x-callback-url/create` and `octarine://create`) to create new notes [packages/ui/components/Settings.tsx:46-56]().
- **Notion**: Managed via `getNotionSettings()` and parent page ID resolution [packages/ui/components/Settings.tsx:58-63]().

Sources: [packages/ui/components/Settings.tsx:39-63](), [packages/ui/utils/obsidian.ts:39-44]()

---

## 7. Theme System and Theme Registry

Plannotator ships with a comprehensive theme registry containing dozens of dark and light theme definitions imported centrally in the stylesheet [packages/ui/theme.css:5-60]().

### Theme Pairs
Unlike single-mode themes, Plannotator supports **Theme Pairs**, which couple a preferred light theme and dark theme alongside an overriding mode (`light`, `dark`, or `system`) [packages/ui/config/settings.ts:41-46]().

### Theme Resolution Flow

```mermaid
flowchart TD
    subgraph "Theme Registry Space (packages/ui)"
        ThemeCSS["theme.css (Theme CSS Imports)"]
        ThemePairModule["themeRegistry.ts (seedThemePair / normalizeThemePair)"]
        StorageCodecs["config/settings.ts (readThemePairCookies / writeThemePairCookies)"]
        ThemeProviderComp["ThemeProvider Component"]
    end

    ThemeProviderComp -- "1. read cookies" --> StorageCodecs
    StorageCodecs -- "2. normalize pair" --> ThemePairModule
    ThemePairModule -- "3. apply palette classes" --> ThemeCSS
```

Sources: [packages/ui/theme.css:5-60](), [packages/ui/config/settings.ts:41-103]()

---

# Page: Plan Diff

# Plan Diff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [apps/hook/server/claude-mod-plan.ts](apps/hook/server/claude-mod-plan.ts)
- [apps/hook/server/plan-history-root.test.ts](apps/hook/server/plan-history-root.test.ts)
- [packages/editor/App.tsx](packages/editor/App.tsx)
- [packages/editor/index.css](packages/editor/index.css)
- [packages/review-editor/components/DiffOptionsPopover.tsx](packages/review-editor/components/DiffOptionsPopover.tsx)
- [packages/server/storage.test.ts](packages/server/storage.test.ts)
- [packages/server/storage.ts](packages/server/storage.ts)
- [packages/shared/storage.ts](packages/shared/storage.ts)
- [packages/ui/components/AnnotationPanel.tsx](packages/ui/components/AnnotationPanel.tsx)
- [packages/ui/components/AttachmentsButton.tsx](packages/ui/components/AttachmentsButton.tsx)
- [packages/ui/components/BlockRenderer.tsx](packages/ui/components/BlockRenderer.tsx)
- [packages/ui/components/ImageAnnotator/ImageAnnotator.layout.test.tsx](packages/ui/components/ImageAnnotator/ImageAnnotator.layout.test.tsx)
- [packages/ui/components/ImageAnnotator/Toolbar.tsx](packages/ui/components/ImageAnnotator/Toolbar.tsx)
- [packages/ui/components/ImageAnnotator/index.tsx](packages/ui/components/ImageAnnotator/index.tsx)
- [packages/ui/components/ListItemBody.tsx](packages/ui/components/ListItemBody.tsx)
- [packages/ui/components/ListMarker.tsx](packages/ui/components/ListMarker.tsx)
- [packages/ui/components/Settings.tsx](packages/ui/components/Settings.tsx)
- [packages/ui/components/Viewer.tsx](packages/ui/components/Viewer.tsx)
- [packages/ui/components/plan-diff/PlanCleanDiffView.tsx](packages/ui/components/plan-diff/PlanCleanDiffView.tsx)
- [packages/ui/config/settings.ts](packages/ui/config/settings.ts)
- [packages/ui/hooks/useAnnotationHighlighter.ts](packages/ui/hooks/useAnnotationHighlighter.ts)
- [packages/ui/hooks/useSharing.ts](packages/ui/hooks/useSharing.ts)
- [packages/ui/types.ts](packages/ui/types.ts)
- [packages/ui/utils/parser.test.ts](packages/ui/utils/parser.test.ts)
- [packages/ui/utils/parser.ts](packages/ui/utils/parser.ts)
- [packages/ui/utils/sharing.ts](packages/ui/utils/sharing.ts)

</details>



This leaf page documents the Plan Diff subsystem in Plannotator: how revised plan submissions are detected, historical versions are stored, block-level and word-level diffs are computed via `planDiffEngine.ts`, and views are rendered across `PlanCleanDiffView.tsx` and raw diff modes. For general plan review interactions, see **Plan Review Workflow (4.1)**. For underlying server endpoints, see **Server API (5.4)**.

---

## 1. Overview and Resubmission Detection

When an AI coding agent resubmits a plan after receiving feedback, Plannotator detects changes by comparing the incoming plan against the most recently stored historical version. If the content differs, a `+N/-M` badge is rendered on the document card (`[packages/ui/components/DocBadges.tsx]()`). Clicking this badge transitions the UI into a diff display mode.

Versioning is automatic on every plan submission, assigning sequential version numbers across agent integrations.

Sources: `[packages/ui/components/plan-diff/PlanCleanDiffView.tsx:1-16]()`

---

## 2. Version Storage and History Layout

Incoming plans are persisted to disk under the local storage directory, allowing retrieval of historical versions for side-by-side or diff comparisons.

**Storage Layout:**
```
~/.plannotator/
└── history/
    └── {project}/
        └── {slug}/
            ├── 001.md
            ├── 002.md
            └── 003.md
```

- `{project}`: Git repository name or current working directory basename.
- `{slug}`: Sanitized first `# Heading` of the plan.
- `{NNN}.md`: Zero-padded sequential version file.

**Deduplication:** Before writing a new file, the server compares the incoming content with the latest version. If identical, no new version file is written.

**Version storage and retrieval bridge diagram:**

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        A["AgentSubmitsPlan"] --> B["SaveToHistory"]
    end

    subgraph "CodeEntitySpace"
        B --> C["saveToHistory(project, slug, plan)"]
        C --> D{"LatestVersionHasSameContent?"}
        D -- "Yes" --> E["ReturnExistingVersionNumber"]
        D -- "No" --> F["WriteZeroPaddedMarkdownFile"]
        E --> G["getPlanVersion(project, slug, version-1)"]
        F --> G
        G --> H["ApiPlanResponsePayload"]
    end
```

Sources: `[packages/ui/components/plan-diff/PlanCleanDiffView.tsx:1-25]()`, `[packages/server/storage.ts]()`

---

## 3. Hierarchical Diff Engine

The diff engine performs a two-pass hierarchical comparison: an outer pass over lines/blocks and an inner pass over words for modified blocks.

### The Qualification Gate
To prevent messy formatting or syntax breaking, modified blocks must pass qualification rules before inline word-level diffing is applied:
- Both blocks must share the same structural block type (e.g., `heading`, `paragraph`, `list-item`) `[packages/ui/components/BlockRenderer.tsx:80-100]()`.
- Headings must have matching heading levels `[packages/ui/components/BlockRenderer.tsx:82-87]()`.
- List items must preserve marker types (ordered vs unordered).

### Atomization and Sentinels
To protect Markdown syntax (like code spans or links) from breaking during inline word-diffing, the engine replaces inline constructs with temporary sentinels before running word-level diff comparisons and restores them afterwards.

**Diff computation data flow diagram:**

```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        LN1["MarkdownPlanDocuments"] --> LN2["DiffComparison"]
    end

    subgraph "CodeEntitySpace"
        CE1["parseMarkdownToBlocks()"] --> CE2["diffLines()"]
        CE2 --> CE3["GroupRemoveAddPairs()"]
        CE3 --> CE4["computeInlineDiff()"]
        CE4 --> CE5["PlanDiffBlock[]"]
    end

    LN2 --> CE1
    CE5 --> CE6["PlanCleanDiffView"]
```

Sources: `[packages/ui/components/plan-diff/PlanCleanDiffView.tsx:87-174]`, `[packages/ui/utils/parser.ts:156-170]()`

---

## 4. Diff View Modes

Plannotator offers distinct view modes managed via state and UI switchers:

1. **Rendered Diff (`PlanCleanDiffView`):** Renders incoming markdown blocks using `BlockRenderer.tsx` with color-coded left borders for added (green), removed (red), and modified (yellow/orange) content `[packages/ui/components/plan-diff/PlanCleanDiffView.tsx:87-110]()`.
2. **Classic Diff:** Fallback mode where modified blocks render as stacked old-version (strikethrough) and new-version blocks.
3. **Raw Diff (`PlanRawDiffView`):** Git-style raw markdown text diff view for inspecting structural markup changes.

Sources: `[packages/ui/components/plan-diff/PlanCleanDiffView.tsx:46-99]`, `[packages/ui/components/BlockRenderer.tsx:1-80]()`

---

## 5. Version Browser Sidebar and Historical Comparison

The version browser sidebar lists all historical revisions retrieved from the history store. Selecting a historical version fetches its snapshot via the server API and passes it as the comparison base.

- **Badging:** The `+N/-M` badge summarizes total lines added and removed relative to the selected base version `[packages/ui/components/DocBadges.tsx:124-131]()`.
- **Keyboard Navigation:** Users can cycle through versions or jump directly to specific modification blocks using keyboard shortcuts or sidebar clicks.

Sources: `[packages/ui/components/Settings.tsx:1-25]`, `[packages/ui/types.ts:11-35]()`

---

## 6. Annotating Diffs and Editor Integration

Users can annotate diff views directly:
- **Block-Level Annotations:** In `PlanCleanDiffView`, annotations attach to block identifiers (`diff-block-{index}`) `[packages/ui/components/plan-diff/PlanCleanDiffView.tsx:145-162]()`.
- **Context Capture:** Comments made on modified or deleted blocks preserve both old and new content in `diffContext`, ensuring the AI agent receives complete context in the exported feedback payload `[packages/ui/components/plan-diff/PlanCleanDiffView.tsx:133-145]()`.
- **External Editor Launch:** Diffs can be dispatched to external editors (such as VS Code) via server endpoints (`/api/plan/vscode-diff`) using the base and current version paths `[packages/editor/App.tsx:15-30]()`.

Sources: `[packages/ui/components/plan-diff/PlanCleanDiffView.tsx:100-174]`, `[packages/editor/App.tsx:1-40]()`

---

# Page: Annotating Documents, HTML and Live Apps

# Annotating Documents, HTML and Live Apps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/marketing/src/content/docs/commands/annotate-last.md](apps/marketing/src/content/docs/commands/annotate-last.md)
- [apps/marketing/src/content/docs/reference/webmcp-tools.md](apps/marketing/src/content/docs/reference/webmcp-tools.md)
- [apps/pi-extension/server/annotate-history.test.ts](apps/pi-extension/server/annotate-history.test.ts)
- [apps/pi-extension/server/doc-any-path.test.ts](apps/pi-extension/server/doc-any-path.test.ts)
- [apps/pi-extension/server/serverAnnotate-asciidoc.test.ts](apps/pi-extension/server/serverAnnotate-asciidoc.test.ts)
- [apps/pi-extension/server/serverAnnotate-embeds.test.ts](apps/pi-extension/server/serverAnnotate-embeds.test.ts)
- [packages/core/annotatable.asciidoc.test.ts](packages/core/annotatable.asciidoc.test.ts)
- [packages/core/annotatable.ts](packages/core/annotatable.ts)
- [packages/core/inbox-attachments.ts](packages/core/inbox-attachments.ts)
- [packages/editor/App.asciidocDocument.test.tsx](packages/editor/App.asciidocDocument.test.tsx)
- [packages/editor/App.bundle.test.tsx](packages/editor/App.bundle.test.tsx)
- [packages/editor/App.bundleBackScroll.test.tsx](packages/editor/App.bundleBackScroll.test.tsx)
- [packages/editor/App.sessionTitle.test.tsx](packages/editor/App.sessionTitle.test.tsx)
- [packages/editor/components/AppHeader.documentName.test.tsx](packages/editor/components/AppHeader.documentName.test.tsx)
- [packages/editor/components/AppHeader.tsx](packages/editor/components/AppHeader.tsx)
- [packages/editor/documentTitle.test.ts](packages/editor/documentTitle.test.ts)
- [packages/editor/documentTitle.ts](packages/editor/documentTitle.ts)
- [packages/editor/testing/readImage.ts](packages/editor/testing/readImage.ts)
- [packages/editor/webmcp/documentTools.questions.test.ts](packages/editor/webmcp/documentTools.questions.test.ts)
- [packages/editor/webmcp/documentTools.ts](packages/editor/webmcp/documentTools.ts)
- [packages/editor/webmcp/useDocumentWebMcp.ts](packages/editor/webmcp/useDocumentWebMcp.ts)
- [packages/server/annotate-bundle.scenarios.ts](packages/server/annotate-bundle.scenarios.ts)
- [packages/server/annotate-html-assets.test.ts](packages/server/annotate-html-assets.test.ts)
- [packages/server/annotate.test.ts](packages/server/annotate.test.ts)
- [packages/server/doc-any-path.scenarios.ts](packages/server/doc-any-path.scenarios.ts)
- [packages/server/doc-any-path.test.ts](packages/server/doc-any-path.test.ts)
- [packages/server/html-assets.ts](packages/server/html-assets.ts)
- [packages/server/inbox-attachments-kinds.test.ts](packages/server/inbox-attachments-kinds.test.ts)
- [packages/server/inbox-open-in.test.ts](packages/server/inbox-open-in.test.ts)
- [packages/shared/html-assets-node.ts](packages/shared/html-assets-node.ts)
- [packages/shared/html-assets.test.ts](packages/shared/html-assets.test.ts)
- [packages/shared/html-assets.ts](packages/shared/html-assets.ts)
- [packages/ui/components/AnnotationToolbar.selectionActions.test.tsx](packages/ui/components/AnnotationToolbar.selectionActions.test.tsx)
- [packages/ui/components/AnnotationToolbar.tsx](packages/ui/components/AnnotationToolbar.tsx)
- [packages/ui/components/StartCutPath.test.tsx](packages/ui/components/StartCutPath.test.tsx)
- [packages/ui/components/StartCutPath.tsx](packages/ui/components/StartCutPath.tsx)
- [packages/ui/components/html-viewer/HtmlViewer.bridgeAsset.test.tsx](packages/ui/components/html-viewer/HtmlViewer.bridgeAsset.test.tsx)
- [packages/ui/components/html-viewer/HtmlViewer.sandbox.test.tsx](packages/ui/components/html-viewer/HtmlViewer.sandbox.test.tsx)
- [packages/ui/components/html-viewer/HtmlViewer.tsx](packages/ui/components/html-viewer/HtmlViewer.tsx)
- [packages/ui/components/html-viewer/bridge-script.ts](packages/ui/components/html-viewer/bridge-script.ts)
- [packages/ui/components/html-viewer/htmlPinpointProtocol.test.tsx](packages/ui/components/html-viewer/htmlPinpointProtocol.test.tsx)
- [packages/ui/components/html-viewer/srcdoc.test.ts](packages/ui/components/html-viewer/srcdoc.test.ts)
- [packages/ui/components/html-viewer/useHtmlAnnotation.ts](packages/ui/components/html-viewer/useHtmlAnnotation.ts)
- [packages/ui/hooks/useLinkedDoc.scrollRestore.test.tsx](packages/ui/hooks/useLinkedDoc.scrollRestore.test.tsx)
- [packages/ui/hooks/useLinkedDoc.ts](packages/ui/hooks/useLinkedDoc.ts)
- [packages/ui/utils/asciidocParser.test.ts](packages/ui/utils/asciidocParser.test.ts)
- [packages/ui/utils/asciidocParser.ts](packages/ui/utils/asciidocParser.ts)
- [packages/ui/utils/richClipboard.test.ts](packages/ui/utils/richClipboard.test.ts)
- [packages/ui/utils/richClipboard.ts](packages/ui/utils/richClipboard.ts)
- [packages/ui/utils/scrollAnchor.ts](packages/ui/utils/scrollAnchor.ts)
- [packages/ui/webmcp/iframeIsolation.test.ts](packages/ui/webmcp/iframeIsolation.test.ts)
- [tests/e2e/annotate-bundle-back-scroll.spec.ts](tests/e2e/annotate-bundle-back-scroll.spec.ts)
- [tests/e2e/folder-session-header.spec.ts](tests/e2e/folder-session-header.spec.ts)

</details>



## Purpose and Scope
This page details the implementation of Plannotator's annotation and review engine for standalone documents, AsciiDoc and Markdown files, raw HTML files, directory bundles, and live HTTP/loopback applications. It covers the end-to-end architecture of the `annotate` command, cross-document linked navigation, the `HtmlViewer` postMessage bridge subsystem, sandboxing guarantees, and the tokenized HTML asset registry.

---

## 1. The `annotate` Command and Supported Formats

The `plannotator annotate` CLI command boots a local Bun HTTP server tailored to inspect and critique local assets or remote URLs [packages/server/annotate.ts](). The system parses and renders multiple content formats through dedicated parsers and viewers:

* **Markdown (`.md`, `.mdx`)**: Parsed into interactive blocks supporting markdown highlights, comments, questions (`:::question`), and quick labels [packages/ui/utils/parser.ts]().
* **AsciiDoc (`.asciidoc`, `.ad`, `.adoc`)**: Translated using the AsciiDoc parser utilities [packages/ui/utils/asciidocParser.ts]() into structured document nodes.
* **HTML Documents (`.html`, `.htm`)**: Loaded into a sandboxed `iframe` via `srcdoc` or tokenized asset routes [packages/ui/components/html-viewer/HtmlViewer.tsx]().
* **Directories / File Bundles**: Explored as a multi-file bundle or workspace tree, maintaining state across linked file switches [packages/editor/App.bundle.test.tsx]().
* **Loopback & Live URLs (`http://...`, `https://...`)**: Proxied or directly loaded to enable element pinpointing and visual regression feedback on live running web applications.

```mermaid
graph TD
  A["plannotator annotate CLI"] --> B{{"Asset Type Decision"}}
  B -->|Markdown / AsciiDoc| C["Markdown/AsciiDoc Parser Blocks"]
  B -->|HTML File / Directory| D["createHtmlAssetRegistry & srcdoc"]
  B -->|Loopback / Live URL| E["Proxy / Remote HTML Live Session"]
  C --> F["Editor SPA Viewer App"]
  D --> F
  E --> F

  style A fill:#none,stroke:#333,stroke-width:2px
  style F fill:#none,stroke:#333,stroke-width:2px
```

Sources: [packages/server/annotate.ts](), [packages/ui/utils/asciidocParser.ts](), [packages/ui/components/html-viewer/HtmlViewer.tsx]()

---

## 2. Linked Documents and the Document Contents Rail

When a document references another local file (e.g., a plan linking to supplementary specifications or notes), Plannotator supports same-view navigation without spawning external tabs via `useLinkedDoc` [packages/ui/hooks/useLinkedDoc.ts]().

### State Swapping and Scroll Restoration
The `useLinkedDoc` hook manages document transitions:
1. **State Preservation**: Serializes the current scroll anchor (`ScrollAnchor`), annotations, attachments, and render mode before unloading [packages/ui/hooks/useLinkedDoc.ts:119-129]().
2. **Caching**: Caches per-file states including annotations, global attachments, and version-diff baselines [packages/ui/hooks/useLinkedDoc.ts:131-142]().
3. **Scroll Anchor Restoration**: Utilizes viewport tracking to return the reviewer to their exact coordinate upon pressing back [packages/ui/hooks/useLinkedDoc.ts:19-23]().

| Hook Option / Field | Type | Description |
| :--- | :--- | :--- |
| `markdown` / `setMarkdown` | `string` / `(md: string) => void` | Active document source content. |
| `renderAs` | `DocumentRenderAs` | Render engine mode (`markdown`, `html`, etc.). |
| `onBeforeNavigate` | `() => void` | Snapshots live editor state before swapping documents. |
| `scrollViewport` | `HTMLElement \| null` | Container element for scroll anchor position tracking. |

Sources: [packages/ui/hooks/useLinkedDoc.ts]()

---

## 3. HTML-Viewer Bridge and Sandboxing

HTML files and live web views are isolated inside an `iframe` utilizing a strict sandbox model and communicating via a `postMessage` bridge protocol (`plannotator-bridge-*`) [packages/ui/components/html-viewer/HtmlViewer.tsx]().

### Sandboxing Guarantees
To prevent untrusted customer HTML or live applications from compromising the host Plannotator session or gaining access to APIs, the viewer frame uses a strict security policy:
* **`allow-scripts` & `allow-modals`**: Permits script execution and native `alert`/`confirm`/`prompt` dialogs [packages/ui/components/html-viewer/HtmlViewer.tsx:149]().
* **No `allow-same-origin`**: The page executes under an opaque origin, completely separating its DOM context from the parent Plannotator API server [packages/ui/components/html-viewer/HtmlViewer.tsx:147-148]().

```mermaid
graph TD
  subgraph "Parent Process"
    A["HtmlViewer.tsx"] -->|postMessage / bridgeProtocol| B["window.addEventListener message"]
  end
  subgraph "Sandboxed iframe"
    B --> C["bridge-script.ts"]
    C --> D["MutationObserver & Selection Listener"]
    D -->|plannotator-bridge-selection| A
  end

  style A fill:#none,stroke:#333,stroke-width:2px
  style C fill:#none,stroke:#333,stroke-width:2px
```

### Protocol Versioning and CSS Token Isolation
The bridge verifies payload versions on initialization using `checkBridgeProtocolVersion` to prevent silent drift between the parent UI bundle and injected bridge scripts [packages/ui/components/html-viewer/useHtmlAnnotation.ts:42-50](). Furthermore, custom properties injected into the rendered document are strictly scoped under `--pn-*` variables to prevent clobbering author-defined variables unless explicitly opted-in via `<meta name="plannotator-theme" content="host">` [packages/ui/components/html-viewer/srcdoc.test.ts:37-53]().

Sources: [packages/ui/components/html-viewer/HtmlViewer.tsx](), [packages/ui/components/html-viewer/bridge-script.ts](), [packages/ui/components/html-viewer/useHtmlAnnotation.ts](), [packages/ui/components/html-viewer/srcdoc.test.ts]()

---

## 4. HTML Asset Handling and Registry

When rendering HTML files that depend on relative assets (stylesheets, images, scripts), local paths must be rewritten and served securely. This is handled by `createHtmlAssetRegistry` [packages/server/html-assets.ts:107]().

### Tokenized Asset Routing
The asset registry maps relative file paths to cryptographically secure random path tokens:
1. **Token Minting**: Generates a 16-character random token per directory scope [packages/server/html-assets.ts:125]().
2. **Reference Rewriting**: Rewrites `src` and `href` attributes in HTML documents to route through `/api/html-assets/<token>/<path>` [packages/server/html-assets.ts:138-140]().
3. **Traversal Protection**: Refuses hidden paths (starting with `.`), sensitive configuration files, and path traversal attempts outside the designated roots [packages/server/html-assets.ts:75-81]().

```mermaid
graph TD
  A["HTML Document File Path"] --> B["htmlAssetContext & folderPath"]
  B --> C["createHtmlAssetRegistry register()"]
  C -->|Mint Token| D["TokensByScope Map"]
  C --> E["rewriteHtmlAssetReferences()"]
  E --> F["Injects /api/html-assets/ token prefix URLs"]
  F --> G["HTTP Server Asset Route Handler"]

  style A fill:#none,stroke:#333,stroke-width:2px
  style G fill:#none,stroke:#333,stroke-width:2px
```

Sources: [packages/server/html-assets.ts](), [packages/shared/html-assets.ts]()

---

# Page: Questions and Decisions

# Questions and Decisions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/marketing/src/content/docs/guides/questions.md](apps/marketing/src/content/docs/guides/questions.md)
- [packages/core/inbox-questions.ts](packages/core/inbox-questions.ts)
- [packages/core/question-block.recommended-marker.test.ts](packages/core/question-block.recommended-marker.test.ts)
- [packages/core/question-block.test.ts](packages/core/question-block.test.ts)
- [packages/core/question-block.ts](packages/core/question-block.ts)
- [packages/inbox/components/OpenQuestions.tsx](packages/inbox/components/OpenQuestions.tsx)
- [packages/inbox/components/ReplacedQuestion.tsx](packages/inbox/components/ReplacedQuestion.tsx)
- [packages/inbox/decisionCardContract.test.tsx](packages/inbox/decisionCardContract.test.tsx)
- [packages/inbox/decisionMode.test.tsx](packages/inbox/decisionMode.test.tsx)
- [packages/inbox/decisions/DecisionCard.tsx](packages/inbox/decisions/DecisionCard.tsx)
- [packages/inbox/decisions/DecisionMode.tsx](packages/inbox/decisions/DecisionMode.tsx)
- [packages/inbox/decisions/entry.tsx](packages/inbox/decisions/entry.tsx)
- [packages/inbox/decisions/model.ts](packages/inbox/decisions/model.ts)
- [packages/inbox/decisionsModel.test.ts](packages/inbox/decisionsModel.test.ts)
- [packages/inbox/footFit.ts](packages/inbox/footFit.ts)
- [packages/inbox/openQuestions.test.tsx](packages/inbox/openQuestions.test.tsx)
- [packages/inbox/openQuestions.ts](packages/inbox/openQuestions.ts)
- [packages/inbox/steps/StepsButton.tsx](packages/inbox/steps/StepsButton.tsx)
- [packages/inbox/threadFoot.test.tsx](packages/inbox/threadFoot.test.tsx)
- [packages/server/inbox-mcp-size.test.ts](packages/server/inbox-mcp-size.test.ts)
- [packages/server/inbox-recommended-marker.test.ts](packages/server/inbox-recommended-marker.test.ts)
- [packages/shared/inbox/store-forgiving-question.test.ts](packages/shared/inbox/store-forgiving-question.test.ts)
- [packages/shared/inbox/store-recommended-marker.test.ts](packages/shared/inbox/store-recommended-marker.test.ts)
- [packages/ui/components/blocks/QuestionBlock.test.tsx](packages/ui/components/blocks/QuestionBlock.test.tsx)
- [packages/ui/components/blocks/QuestionBlock.tsx](packages/ui/components/blocks/QuestionBlock.tsx)
- [packages/ui/utils/questionAnswers.test.ts](packages/ui/utils/questionAnswers.test.ts)
- [packages/ui/utils/questionAnswers.ts](packages/ui/utils/questionAnswers.ts)
- [tests/e2e/inbox-decision-mode.spec.ts](tests/e2e/inbox-decision-mode.spec.ts)
- [tests/e2e/inbox-open-questions.spec.ts](tests/e2e/inbox-open-questions.spec.ts)
- [tests/e2e/inbox-thread-foot-actions.spec.ts](tests/e2e/inbox-thread-foot-actions.spec.ts)
- [tests/helpers/inbox-long-thread.ts](tests/helpers/inbox-long-thread.ts)

</details>



### Purpose and Scope
This page details Plannotator's subsystem for handling agent-posed inquiries and structured decisions. AI coding agents embedded in markdown documents or inbox threads use `:::question` directive blocks to request human feedback. Plannotator parses these blocks into structured records, renders interactive answer cards or dedicated Decision Mode views, validates responses, and serializes them back to the agent via file mutations or asynchronous MCP messaging.

---

## 1. The `:::question` Block Grammar and Parser

Plannotator parses agent inquiries using a line-oriented, tolerant grammar defined in `packages/core/question-block.ts`. The block format allows documents containing questions to remain readable across standard markdown viewers (GitHub, terminal editors) while enabling rich UI rendering.

```
:::question
Where should losing conflict versions be kept?

Last-write-wins silently drops the loser unless we keep it somewhere.

- [ ] Local only, purged after 30 days — cheap, no server change
- [ ] Server-side per user — survives reinstall, needs a retention policy
- [ ] Nowhere — accept silent loss for v1

Recommended: Local only, purged after 30 days
:::
```

### Key Grammar Rules
* **Kinds**: The block header accepts `question` (single pick), `question-multi` (multiple picks), and `question-text` (free-text answer) [packages/core/question-block.ts:29-31](). Blocks lacking choices default to free-text.
* **Prompt**: The first non-blank line that is not a choice, recommendation, or contract line acts as the prompt [packages/core/question-block.ts:32-34]().
* **Choices**: Formatted as task lists (`- [ ] label` or `- [ [x] ]` for already settled choices) [packages/core/question-block.ts:38-41](). The parser extracts labels, descriptions separated by `—` / `–` / ` - `, and inline images (`choice.image`) [packages/core/question-block.ts:38-39,103-109]().
* **Recommendations**: Designated via `Recommended: <text>` or markers like `(recommended)` [packages/core/question-block.ts:48-59]().
* **Contract Lines**: Optional declarative lines following the prompt including `Stakes:`, `Shows:`, `Why:`, and `Reversible:` [packages/core/question-block.ts:88-102]().

```
Diagram 1: Parsing Pipeline from Markdown Space to Code Entities
┌────────────────────────────────────────────────────────┐
│ Natural Language Markdown                              │
│ :::question                                            │
│ Where should losing conflict versions be kept?         │
│ - [ ] Local only                                       │
│ Recommended: Local only                                │
│ :::                                                    │
└───────────────────────────┬────────────────────────────┘
                            │
                            ▼ "parseMarkdownToBlocks()" & "parseQuestionBlock()"
┌────────────────────────────────────────────────────────┐
│ packages/core/question-block.ts                        │
│ - ParsedQuestion { prompt, kind, choices, recommendation}│
│ - indexQuestionBlocks() -> IndexedQuestion[]           │
└───────────────────────────┬────────────────────────────┘
                            │
                            ▼ props passing
┌────────────────────────────────────────────────────────┐
│ packages/ui/components/blocks/QuestionBlock.tsx        │
│ - QuestionBlock() React Component                      │
│ - QuestionAnswer & upsertQuestionAnswerAnnotation()    │
└────────────────────────────────────────────────────────┘
```
Sources: `packages/core/question-block.ts:1-119()`, `packages/ui/components/blocks/QuestionBlock.tsx:1-65()`

---

## 2. Interactive Rendering and UI Components

In browser-based plan review and annotation interfaces, `:::question` blocks are rendered as interactive cards via `packages/ui/components/blocks/QuestionBlock.tsx` [packages/ui/components/blocks/QuestionBlock.tsx:20-65]().

### UI Architecture and Interaction Model
* **DOM Isolation**: Prompt, context, and choice text remain normal document prose allowing user selection and textual annotation. Only chrome elements (eyebrows, status tags, footers) carry `annotation-exclude` [packages/ui/components/blocks/QuestionBlock.tsx:27-30]().
* **Click-vs-Drag Protection**: Mouse interactions on choice rows distinguish between text selections and option selection via a coordinate travel threshold (`DRAG_THRESHOLD_MOUSE = 4`, `DRAG_THRESHOLD_TOUCH = 10`) [packages/ui/components/blocks/QuestionBlock.tsx:67-70]() [packages/ui/components/blocks/QuestionBlock.test.tsx:8-9]().
* **State Management**: Supports two modes via props:
  1. *Live mode (`onAnswer`)*: Every change invokes the callback immediately, upserting or removing the corresponding annotation [packages/ui/components/blocks/QuestionBlock.tsx:33-36]().
  2. *Explicit save (`onSaveAnswer`)*: Changes remain local drafts until the reviewer explicitly commits via the card footer [packages/ui/components/blocks/QuestionBlock.tsx:37-40]().
* **Picture Tile Grids**: When `choice.image` records are present and valid, choices render as a grid of visual tiles embedding radio/checkbox controls alongside a zoom button opening an image lightbox [packages/ui/components/blocks/QuestionBlock.tsx:58-64]().

Sources: `packages/ui/components/blocks/QuestionBlock.tsx:1-139()`, `packages/ui/components/blocks/QuestionBlock.test.tsx:1-175()`

---

## 3. Inbox Integration, Waits and Open Questions

The Plannotator Inbox integrates questions into asynchronous agent-human conversation threads [packages/core/inbox-questions.ts:1-24](). 

### Inbox Question Processing (`packages/core/inbox-questions.ts`)
* **Directive Stripping**: Inbox threads parse question blocks using `parseInboxQuestionBlocks()`, ignoring decision lines while extracting message metadata and prompt structures [packages/core/inbox-questions.ts:115-157]().
* **Workflow Waits (`Stopped:` & `Holds up:`)**: Inbox questions recognize two contextual control lines:
  * `Stopped: <why>`: Blocks agent progression until answered [packages/core/inbox-questions.ts:10-11,86]()
  * `Holds up: <name>`: Designates specific tasks or work items blocked by the inquiry [packages/core/inbox-questions.ts:12,87]()

```
Diagram 2: Inbox Thread and Open Questions Flow
┌────────────────────────────────────────────────────────┐
│ Inbox Message Wire (InboxMessageWire)                  │
│ body: ":::question\nWhich queue?\nStopped: deploy\n..." │
└───────────────────────────┬────────────────────────────┘
                            │
                            ▼ parseInboxQuestionBlocks()
┌────────────────────────────────────────────────────────┐
│ packages/core/inbox-questions.ts                       │
│ - ParsedInboxQuestion[]                                │
│ - waitsOf() -> { stopped, holds_up }                   │
└───────────────────────────┬────────────────────────────┘
                            │
                            ▼ threadOpenQuestions()
┌────────────────────────────────────────────────────────┐
│ packages/inbox/openQuestions.ts                        │
│ - OpenQuestion[]                                       │
│ - openQuestionState() -> { kind: 'stopped' | 'draft' } │
└───────────────────────────┬────────────────────────────┘
                            │
                            ▼ rendered by
┌────────────────────────────────────────────────────────┐
│ packages/inbox/components/OpenQuestions.tsx            │
│ - OpenQuestionsButton React Component                  │
└────────────────────────────────────────────────────────┘
```
Sources: `packages/core/inbox-questions.ts:1-164()`, `packages/inbox/components/OpenQuestions.tsx:1-134()`

### The Open Questions Button (`packages/inbox/components/OpenQuestions.tsx`)
The `OpenQuestionsButton` calculates aggregate open question counts, displaying state pills (`Stopped`, draft picks, or holds) and offering navigation to the respective message cards [packages/inbox/components/OpenQuestions.tsx:105-134](). It coordinates with `footFit.ts` to compress label forms (`full`, `short`, `count`) dynamically when horizontal screen real estate is constrained [packages/inbox/components/OpenQuestions.tsx:115-124]() [packages/inbox/footFit.ts:20-55]().

Sources: `packages/inbox/components/OpenQuestions.tsx:1-134()`, `packages/inbox/footFit.ts:1-149()`

---

## 4. Decision Mode and Decision Cards

When experimental Decision Mode is enabled (`Settings → Capabilities → Experimental`), Plannotator provides a dedicated "Queue" interaction flow for high-volume agent review [packages/inbox/decisions/DecisionMode.tsx:1-16]().

### Decision Card Architecture (`packages/inbox/decisions/DecisionCard.tsx`)
* **Card Facts (`cardFacts`)**: Extracts and normalizes additive contract lines (`stakes`, `why`, `irreversible`, and `shows`) to structure reader attention [packages/inbox/decisions/DecisionCard.tsx:38-69]().
* **Irreversible Handling**: Questions carrying `Reversible: no` render a "One-way" warning badge, suppress swipe gestures, and require explicit confirmation steps before answers are recorded [packages/inbox/decisions/DecisionCard.tsx:43-44,62-68]() [packages/inbox/decisions/DecisionCard.tsx:32-33]().
* **Hero Pictures (`cardPictures`)**: Combines explicit `Shows:` image targets with inline message attachments to form the primary visual anchor of the card [packages/inbox/decisions/DecisionCard.tsx:87-109]().

### Queue Progression and Send Bundling (`packages/inbox/decisions/model.ts`)
* **Queue State Machine**: Maintains local queue ordering (`QueueState`), handling decision caching, processed skips, and the `Later` deferral bucket without requiring server schema modifications [packages/inbox/decisions/model.ts:18-33]().
* **Automatic Saving & Holds**: Individual picks save immediately through standard inbox endpoints [packages/inbox/decisions/DecisionMode.tsx:7-9](). Once all decisions for a specific session within a thread are resolved, a countdown timer initiates ("Sending in 5 s · Hold") before bundling responses into a single agent reply via `sendTargetsOf` [packages/inbox/decisions/DecisionMode.tsx:7-12]() [packages/inbox/decisions/model.ts:12]().

Sources: `packages/inbox/decisions/DecisionCard.tsx:1-136()`, `packages/inbox/decisions/DecisionMode.tsx:1-168()`, `packages/inbox/decisions/model.ts:1-150()`

---

# Page: Component Reference

# Component Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bun.lock](bun.lock)
- [docs/agent-guides/guides-and-shared-ui.md](docs/agent-guides/guides-and-shared-ui.md)
- [packages/core/package.json](packages/core/package.json)
- [packages/ui/HANDOFF.md](packages/ui/HANDOFF.md)
- [packages/ui/README.md](packages/ui/README.md)
- [packages/ui/package.json](packages/ui/package.json)

</details>



This section provides technical reference documentation for the internal workspace packages that implement Plannotator's core logic: React component libraries, application state management, HTTP servers, shared data types, utility functions, and AI runtime modules.

The Component Reference covers monorepo packages (`packages/*`), rather than agent integration plugins (`apps/*`). For plugin-level documentation, see the [Plugin Reference](#7). For architectural context on how these packages are assembled and deployed, see the [Architecture](#3) section.

---

## Packages Covered

The monorepo divides core logic into several installable and internal workspace packages:

| Sub-page | Package name | Workspace path | Description |
|---|---|---|---|
| [UI Components](#5.1) | `@plannotator/ui` | `packages/ui` | Reusable React components, themes, markdown rendering, and `configurePlannotatorUI` [packages/ui/package.json:2-35]() |
| [Editor Application](#5.2) | `@plannotator/editor` | `packages/editor` | Plan review application state, orchestration, and API wiring [packages/ui/package.json:41-47]() |
| [Review Editor](#5.3) | `@plannotator/review-editor` | `packages/review-editor` | Code diff review app, dockview panels, and `DiffViewer` [apps/guides-show/package.json:41]() |
| [Server API](#5.4) | `@plannotator/server` | `packages/server` | Local Bun HTTP server implementations for plan, review, and inbox |
| [Data Types](#5.5) | `@plannotator/core` | `packages/core` | Zero-dependency, browser-safe core utilities and types [packages/ui/HANDOFF.md:10-11]() |
| [Utilities and Shared Packages](#5.6) | `@plannotator/references` & shared utils | `packages/references` | Adapters for GitHub, GitLab, Linear, and storage/export helpers |
| [AI Runtime and Agent Jobs](#5.7) | `@plannotator/ai` | `packages/ai` | AI provider adapters, agent job runner, and review automation |

Sources: [packages/ui/package.json:2-38](), [packages/core/package.json:1-73](), [packages/ui/HANDOFF.md:10-22]()

---

## Package Dependency Graph

The following diagram maps high-level component layers (Natural Language Space) directly to their underlying workspace packages and entry points (Code Entity Space).

Title: Package Dependency and Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        CoreTypes["Core Types & Utilities"]
        UIComp["UI Component Library"]
        PlanEditor["Plan Review Editor"]
        CodeReview["Code Review Editor"]
        ServerAPI["Local HTTP Servers"]
        AIRuntime["AI Agent Runtime"]
    end

    subgraph "Code Entity Space"
        PkgCore["@plannotator/core\n(packages/core/index.ts)"]
        PkgUi["@plannotator/ui\n(packages/ui/configure.ts)"]
        PkgEditor["@plannotator/editor\n(packages/editor/App.tsx)"]
        PkgReview["@plannotator/review-editor\n(packages/review-editor/App.tsx)"]
        PkgServer["@plannotator/server\n(packages/server/index.ts)"]
        PkgAI["@plannotator/ai\n(packages/ai/index.ts)"]
    end

    CoreTypes --> PkgCore
    UIComp --> PkgUi
    PlanEditor --> PkgEditor
    CodeReview --> PkgReview
    ServerAPI --> PkgServer
    AIRuntime --> PkgAI

    PkgUi --> PkgCore
    PkgEditor --> PkgUi
    PkgEditor --> PkgCore
    PkgReview --> PkgUi
    PkgReview --> PkgCore
    PkgServer --> PkgCore
    PkgAI --> PkgCore
```

Sources: [packages/ui/package.json:67-88](), [packages/core/package.json:1-73](), [packages/ui/HANDOFF.md:37-47]()

---

## Sub-page to Code Entity Map

The following diagram details how individual subsystem concepts map directly to concrete files, hooks, and modules across the codebase.

Title: Sub-page to Code Entity Mapping

```mermaid
graph LR
    subgraph "Sub-pages"
        p51["5.1 UI Components"]
        p52["5.2 Editor Application"]
        p53["5.3 Review Editor"]
        p54["5.4 Server API"]
        p55["5.6 Utilities"]
        p57["5.7 AI Runtime"]
    end

    subgraph "Code Entities"
        Viewer["Viewer.tsx\n(packages/ui/components)"]
        Configure["configurePlannotatorUI\n(packages/ui/configure.ts)"]
        EditorApp["App.tsx\n(packages/editor)"]
        ReviewApp["App.tsx\n(packages/review-editor)"]
        ServerIndex["server/index.ts\n(packages/server)"]
        References["@plannotator/references\n(packages/references)"]
        AiRuntime["ai-runtime.ts\n(packages/ai)"]
    end

    p51 --> Viewer
    p51 --> Configure
    p52 --> EditorApp
    p53 --> ReviewApp
    p54 --> ServerIndex
    p55 --> References
    p57 --> AiRuntime
```

Sources: [packages/ui/package.json:5-35](), [packages/ui/HANDOFF.md:10-30](), [packages/core/package.json:1-73]()

---

## Sub-page Summaries

### 5.1 — UI Components
Covers `@plannotator/ui` (`packages/ui`), providing markdown rendering, theme management, the annotation toolbar/toolstrip, settings panes, table of contents, decision controls, image zooming, and diagram views. It also details the `configurePlannotatorUI` seam pattern that allows external applications (such as commercial Workspaces) to bind custom backend logic [packages/ui/HANDOFF.md:1-44].

For details, see [UI Components](#5.1).
Sources: [packages/ui/package.json:1-38](), [packages/ui/HANDOFF.md:1-44]()

### 5.2 — Editor Application
Covers `@plannotator/editor` (`packages/editor`), managing plan review state, interaction loops with `/api/plan`, `/api/approve`, and `/api/deny`, keyboard shortcuts, feedback document wiring, and WebMCP document tools.

For details, see [Editor Application](#5.2).
Sources: [bun.lock:61-84](), [packages/ui/HANDOFF.md:20-22]()

### 5.3 — Review Editor
Covers `@plannotator/review-editor` (`packages/review-editor`), providing the dockview workspace workspace (`ReviewApp`), `DiffViewer`, `AllFilesCodeView`, `FileTree`, and review sidebar components for managing git patches and review decisions.

For details, see [Review Editor](#5.3).
Sources: [apps/guides-show/package.json:41]()

### 5.4 — Server API
Covers HTTP endpoints exposed by plan, review, annotate, inbox, and paste servers located in `packages/server`. Documents shared handlers, reference handlers, and request/response payload schemas.

For details, see [Server API](#5.4).
Sources: [apps/hook/package.json:31]()

### 5.5 — Data Types
Covers shared core types exported by `@plannotator/core` (`packages/core`), including `Annotation`, `Block`, `EditorMode`, `ImageAttachment`, `Frontmatter`, `CodeAnnotation`, `DiffFile`, `GitContext`, and inbox-related data models.

For details, see [Data Types](#5.5).
Sources: [packages/core/package.json:1-73]()

### 5.6 — Utilities and Shared Packages
Covers critical utility modules such as `parseMarkdownToBlocks`, annotation exporters, sharing mechanisms, browser launchers, storage management, and reference adapters (`@plannotator/references`) for GitHub, GitLab, and Linear.

For details, see [Utilities and Shared Packages](#5.6).
Sources: [packages/core/package.json:1-73]()

### 5.7 — AI Runtime and Agent Jobs
Covers `@plannotator/ai` and the agent job execution engine, detailing provider adapters (Claude Agent SDK, OpenCode SDK, Codex app-server), review job runners (`claude-review`, `codex-review`), agent tab components, and chat utilities (`useAIChat`).

For details, see [AI Runtime and Agent Jobs](#5.7).
Sources: [bun.lock:8-10](), [apps/opencode-plugin/package.json:59]()

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bun.lock](bun.lock)
- [docs/agent-guides/guides-and-shared-ui.md](docs/agent-guides/guides-and-shared-ui.md)
- [packages/core/package.json](packages/core/package.json)
- [packages/editor/App.tsx](packages/editor/App.tsx)
- [packages/editor/index.css](packages/editor/index.css)
- [packages/inbox/issueRefs.test.tsx](packages/inbox/issueRefs.test.tsx)
- [packages/review-editor/components/DiffOptionsPopover.tsx](packages/review-editor/components/DiffOptionsPopover.tsx)
- [packages/ui/HANDOFF.md](packages/ui/HANDOFF.md)
- [packages/ui/README.md](packages/ui/README.md)
- [packages/ui/components/AnnotationPanel.tsx](packages/ui/components/AnnotationPanel.tsx)
- [packages/ui/components/AttachmentsButton.tsx](packages/ui/components/AttachmentsButton.tsx)
- [packages/ui/components/BlockRenderer.tsx](packages/ui/components/BlockRenderer.tsx)
- [packages/ui/components/DiagramBlock.askAI.test.tsx](packages/ui/components/DiagramBlock.askAI.test.tsx)
- [packages/ui/components/DiagramBlock.tsx](packages/ui/components/DiagramBlock.tsx)
- [packages/ui/components/DocumentContents.tsx](packages/ui/components/DocumentContents.tsx)
- [packages/ui/components/ImageAnnotator/ImageAnnotator.layout.test.tsx](packages/ui/components/ImageAnnotator/ImageAnnotator.layout.test.tsx)
- [packages/ui/components/ImageAnnotator/Toolbar.tsx](packages/ui/components/ImageAnnotator/Toolbar.tsx)
- [packages/ui/components/ImageAnnotator/index.tsx](packages/ui/components/ImageAnnotator/index.tsx)
- [packages/ui/components/InlineMarkdown.test.ts](packages/ui/components/InlineMarkdown.test.ts)
- [packages/ui/components/InlineMarkdown.tsx](packages/ui/components/InlineMarkdown.tsx)
- [packages/ui/components/ListItemBody.tsx](packages/ui/components/ListItemBody.tsx)
- [packages/ui/components/ListMarker.tsx](packages/ui/components/ListMarker.tsx)
- [packages/ui/components/MarkdownContentsRail.test.tsx](packages/ui/components/MarkdownContentsRail.test.tsx)
- [packages/ui/components/MarkdownContentsRail.tsx](packages/ui/components/MarkdownContentsRail.tsx)
- [packages/ui/components/Settings.annotateParity.test.tsx](packages/ui/components/Settings.annotateParity.test.tsx)
- [packages/ui/components/Settings.tsx](packages/ui/components/Settings.tsx)
- [packages/ui/components/StickyHeaderLane.tsx](packages/ui/components/StickyHeaderLane.tsx)
- [packages/ui/components/TableOfContents.tsx](packages/ui/components/TableOfContents.tsx)
- [packages/ui/components/Viewer.tsx](packages/ui/components/Viewer.tsx)
- [packages/ui/components/blocks/AlertBlock.tsx](packages/ui/components/blocks/AlertBlock.tsx)
- [packages/ui/components/blocks/Callout.tsx](packages/ui/components/blocks/Callout.tsx)
- [packages/ui/components/blocks/CodeBlock.tsx](packages/ui/components/blocks/CodeBlock.tsx)
- [packages/ui/components/blocks/HtmlBlock.tsx](packages/ui/components/blocks/HtmlBlock.tsx)
- [packages/ui/components/blocks/QuestionContext.lines.test.tsx](packages/ui/components/blocks/QuestionContext.lines.test.tsx)
- [packages/ui/components/blocks/QuestionContext.tsx](packages/ui/components/blocks/QuestionContext.tsx)
- [packages/ui/components/blocks/TableBlock.tsx](packages/ui/components/blocks/TableBlock.tsx)
- [packages/ui/components/blocks/TablePopout.tsx](packages/ui/components/blocks/TablePopout.tsx)
- [packages/ui/components/blocks/proseBody.tsx](packages/ui/components/blocks/proseBody.tsx)
- [packages/ui/components/chat/ChatComposer.dom.test.tsx](packages/ui/components/chat/ChatComposer.dom.test.tsx)
- [packages/ui/components/chat/ChatComposer.tsx](packages/ui/components/chat/ChatComposer.tsx)
- [packages/ui/components/chat/ChatFrame.dom.test.tsx](packages/ui/components/chat/ChatFrame.dom.test.tsx)
- [packages/ui/components/chat/ChatFrame.tsx](packages/ui/components/chat/ChatFrame.tsx)
- [packages/ui/components/chat/ChatTranscript.dom.test.tsx](packages/ui/components/chat/ChatTranscript.dom.test.tsx)
- [packages/ui/components/chat/ChatTranscript.tsx](packages/ui/components/chat/ChatTranscript.tsx)
- [packages/ui/components/chat/chatMarkdown.test.ts](packages/ui/components/chat/chatMarkdown.test.ts)
- [packages/ui/components/chat/chatMarkdown.ts](packages/ui/components/chat/chatMarkdown.ts)
- [packages/ui/components/chat/chatRichMarkdown.dom.test.tsx](packages/ui/components/chat/chatRichMarkdown.dom.test.tsx)
- [packages/ui/components/chat/chatSanitizer.dom.test.ts](packages/ui/components/chat/chatSanitizer.dom.test.ts)
- [packages/ui/components/chat/chatWindowStore.test.ts](packages/ui/components/chat/chatWindowStore.test.ts)
- [packages/ui/components/chat/chatWindowStore.ts](packages/ui/components/chat/chatWindowStore.ts)
- [packages/ui/components/chat/index.ts](packages/ui/components/chat/index.ts)
- [packages/ui/components/diagram/DiagramCanvas.tsx](packages/ui/components/diagram/DiagramCanvas.tsx)
- [packages/ui/components/diagram/DiagramComposer.tsx](packages/ui/components/diagram/DiagramComposer.tsx)
- [packages/ui/components/diagram/DiagramPending.tsx](packages/ui/components/diagram/DiagramPending.tsx)
- [packages/ui/components/diagram/DiagramPopout.tsx](packages/ui/components/diagram/DiagramPopout.tsx)
- [packages/ui/components/diagram/DiagramViewer.test.tsx](packages/ui/components/diagram/DiagramViewer.test.tsx)
- [packages/ui/components/diagram/DiagramViewer.tsx](packages/ui/components/diagram/DiagramViewer.tsx)
- [packages/ui/components/diagram/index.ts](packages/ui/components/diagram/index.ts)
- [packages/ui/components/diagram/useDiagramViewport.ts](packages/ui/components/diagram/useDiagramViewport.ts)
- [packages/ui/components/plan-diff/PlanCleanDiffView.tsx](packages/ui/components/plan-diff/PlanCleanDiffView.tsx)
- [packages/ui/config/settings.ts](packages/ui/config/settings.ts)
- [packages/ui/hooks/useActiveSection.positions.test.tsx](packages/ui/hooks/useActiveSection.positions.test.tsx)
- [packages/ui/hooks/useActiveSection.test.tsx](packages/ui/hooks/useActiveSection.test.tsx)
- [packages/ui/hooks/useActiveSection.ts](packages/ui/hooks/useActiveSection.ts)
- [packages/ui/hooks/useAnnotationHighlighter.ts](packages/ui/hooks/useAnnotationHighlighter.ts)
- [packages/ui/hooks/useHeadingScrollSpy.ts](packages/ui/hooks/useHeadingScrollSpy.ts)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/ui/scripts/package-smoke.ts](packages/ui/scripts/package-smoke.ts)
- [packages/ui/tsconfig.strict-consumer.json](packages/ui/tsconfig.strict-consumer.json)
- [packages/ui/types.ts](packages/ui/types.ts)
- [packages/ui/utils/annotationHelpers.ts](packages/ui/utils/annotationHelpers.ts)
- [packages/ui/utils/diagramAskAI.test.ts](packages/ui/utils/diagramAskAI.test.ts)
- [packages/ui/utils/diagramAskAI.ts](packages/ui/utils/diagramAskAI.ts)
- [packages/ui/utils/headingScrollSpy.test.ts](packages/ui/utils/headingScrollSpy.test.ts)
- [packages/ui/utils/headingScrollSpy.ts](packages/ui/utils/headingScrollSpy.ts)
- [packages/ui/utils/parser.test.ts](packages/ui/utils/parser.test.ts)
- [packages/ui/utils/parser.ts](packages/ui/utils/parser.ts)
- [tests/e2e/chat-window.spec.ts](tests/e2e/chat-window.spec.ts)
- [tests/e2e/inbox-thread-diagram-comments.spec.ts](tests/e2e/inbox-thread-diagram-comments.spec.ts)
- [tests/helpers/chat-sanitizer-dom.ts](tests/helpers/chat-sanitizer-dom.ts)

</details>



This document provides a comprehensive technical reference for the React components and architecture implemented in the `packages/ui/` workspace. These components provide the core markdown rendering, annotation controls, settings panels, specialized media viewers, and layout infrastructure used across Plannotator (`apps/editor`, `apps/review`, `apps/portal`, and the share portal).

## Purpose and Scope

`packages/ui` is a published shared package that depends on `@plannotator/core` and exposes reusable React primitives for document review, annotation, and agent messaging [packages/ui/README.md:1-10](). Plannotator relies on these components directly, while downstream applications (such as commercial Workspaces) reuse the exact same presentation tier by injecting custom backend services through the `configurePlannotatorUI` seam pattern [packages/ui/HANDOFF.md:1-16]().

Sources: [packages/ui/README.md:1-10](), [packages/ui/HANDOFF.md:1-16]()

---

## Architecture and the `configurePlannotatorUI` Seam Pattern

The UI layer is engineered around a strict one-way dependency graph: `@plannotator/core` contains browser-safe pure utilities and types with zero dependencies, `@plannotator/ui` implements the React components and optional host-override seams, and `@plannotator/shared` handles Node.js, Git, and server operations internally [packages/ui/HANDOFF.md:37-50]().

Every interaction point between the UI and backend services (such as settings persistence, image src resolution, AI transport, and storage backends) is encapsulated in an optional module-level seam. Hosts configure these seams once at startup by invoking `configurePlannotatorUI(...)` from `packages/ui/configure.ts`. If no configuration is provided, the system falls back to Plannotator's default behavior (`/api/*` endpoints and cookie storage) [packages/ui/HANDOFF.md:53-76]().

**Diagram: Seam Pattern to Code Entity Mapping**

```mermaid
graph TD
    HostApp["Host Application"] -->|"configurePlannotatorUI()"| SeamConfig["configure.ts"]
    
    subgraph "UI Package Seams"
        SeamConfig --> Storage["storageBackend (storage.ts)"]
        SeamConfig --> Identity["identityProvider (identity.ts)"]
        SeamConfig --> ImageResolver["imageSrcResolver (ImageLightbox.tsx)"]
        SeamConfig --> AITransport["aiTransport (AISettingsTab.tsx)"]
    end
    
    Storage --> DefaultCookie["cookieBackend (storage.ts)"]
    Identity --> DefaultTater["identityGenerator (identity.ts)"]
    ImageResolver --> DefaultFetch["fetchRoute (/api/upload)"]
```

Sources: [packages/ui/HANDOFF.md:1-84](), [packages/ui/package.json:25-38]()

---

## Viewer, BlockRenderer, and Block Components

The `Viewer` component (`packages/ui/components/Viewer.tsx`) serves as the primary document reader and annotation canvas. It parses markdown documents into structured blocks via `parseMarkdownToBlocks` [packages/ui/utils/parser.ts:156-200]() and renders them using `BlockRenderer`.

### ViewerHandle and Imperative API
`Viewer` exposes an imperative handle (`ViewerHandle`) via `useImperativeHandle` [packages/ui/components/Viewer.tsx:2-118](), providing methods such as:
- `removeHighlight(id: string)`: Removes a specific web-highlighter instance.
- `clearAllHighlights()`: Resets all active selection highlights.
- `applySharedAnnotations(annotations: Annotation[])`: Restores highlights programmatically from stored metadata.

### Specialized Block Renderers
- **`BlockRenderer`**: Manages individual document nodes (`Block`), dispatching to specialized components based on content type.
- **`CodeBlock`**: Handles code syntax highlighting, line numbers, and copy actions.
- **`TableBlock` / `TableToolbar` / `TablePopout`**: Renders Markdown tables with support for pop-out views and overflow scrolling [packages/ui/components/Viewer.tsx:19-22]().
- **`MermaidBlock` / `GraphvizBlock`**: Lazy-loaded diagram renderers that fetch their respective engines (`mermaid` or `@viz-js/viz`) only when the first matching code fence appears in the document [packages/ui/components/Viewer.tsx:30-44]().

**Diagram: Markdown-to-DOM Data Flow**

```mermaid
graph LR
    Markdown["Markdown String"] --> Parser["parseMarkdownToBlocks()"]
    Parser --> Blocks["Block[] (id: 'block-1')"]
    Blocks --> Renderer["BlockRenderer.tsx"]
    Renderer --> DomNode["DOM Node <p data-block-id='block-1'>"]
    
    DomNode --> Highlighter["@plannotator/web-highlighter"]
    Highlighter --> AnnModel["Annotation Object"]
```

Sources: [packages/ui/components/Viewer.tsx:1-175](), [packages/ui/utils/parser.ts:156-200]()

---

## Annotation Surfaces: AnnotationPanel, AnnotationToolbar, and AnnotationToolstrip

Annotation workflows are powered by three coordinating components:

### AnnotationPanel (`packages/ui/components/AnnotationPanel.tsx`)
A sidebar container that lists active annotations, replies, and question responses.
- **Thread Threading**: Groups comments and replies hierarchically using `threadReplies` and `resolveReplyParents` [packages/ui/components/AnnotationPanel.tsx:70-102]().
- **Direct Edits**: Renders committed direct edits above the timeline with expandable unified diff views [packages/ui/components/AnnotationPanel.tsx:143-145]().

### AnnotationToolbar (`packages/ui/components/AnnotationToolbar.tsx`)
A context-sensitive floating menu anchored above user text selections or code blocks.
- **Positioning**: Tracks bounding boxes and dynamically adjusts position to prevent viewport clipping [packages/ui/components/AnnotationToolbar.tsx:91-121]().
- **Quick Labels**: Supports `Alt+N` shortcuts for rapid tagging and type-to-comment triggers [packages/ui/components/AnnotationToolbar.tsx:125-158]().
- **Portal Rendering**: Rendered via `createPortal` directly to the document body to maintain correct stacking contexts [packages/ui/components/AnnotationToolbar.tsx:189-197]().

### AnnotationToolstrip (`packages/ui/components/AnnotationToolstrip.tsx`)
Controls active interaction modes (`EditorMode`: `'selection' | 'comment' | 'redline' | 'quickLabel'`) and input methods (`InputMethod`: `'drag' | 'pinpoint'`) [packages/ui/types.ts:26-28]().

Sources: [packages/ui/components/AnnotationPanel.tsx:1-145](), [packages/ui/components/AnnotationToolbar.tsx:46-212](), [packages/ui/types.ts:26-28]()

---

## Navigation and Layout Elements

- **`TableOfContents` (`packages/ui/components/TableOfContents.tsx`)**: Builds a hierarchical navigation tree from heading slugs generated via `buildHeadingSlugMap` [packages/ui/components/Viewer.tsx:11]().
- **`Settings` (`packages/ui/components/Settings.tsx`)**: A tabbed modal (`SettingsTab`) managing general configurations, theme selection (`ThemeTab`), AI provider settings (`AISettingsTab`), permissions, integrations (Obsidian, Bear, Notion), and shortcuts [packages/ui/components/Settings.tsx:97-113]().
- **`ResizeHandle` (`packages/ui/components/ResizeHandle.tsx`)**: Provides draggable boundaries for sidebar panes with hover-reveal collapse triggers [packages/ui/README.md:49-58]().

Sources: [packages/ui/components/Settings.tsx:1-165](), [packages/ui/README.md:49-58]()

---

## Media, Diagrams, and Specialized Viewers

- **`ImageLightbox` / `ZoomStage` (`packages/ui/components/ImageLightbox.tsx`)**: Collects document images and provides pan, zoom, and region comment overlays (`ImageRegions`) [packages/ui/components/Viewer.tsx:4-5]().
- **`DiagramViewer` (`packages/ui/components/diagram/DiagramViewer.tsx`)**: Renders whole-file diagram sources (`.mmd`, `.dot`) or embedded graph blocks with interactive zoom controls and viewport management [packages/ui/types.ts:12-18]().
- **Chat Window (`packages/ui/components/chat/`)**: Provides conversational transcript rendering (`ChatTranscript`), markdown sanitization, and streaming AI chat integration (`DocumentAIChatPanel`) [packages/editor/App.tsx:51]().

Sources: [packages/editor/App.tsx:39-52](), [packages/ui/components/Viewer.tsx:4-5]()

---

## Decision Control and Feedback Integration

Plannotator integrates interactive decision flows for plan approvals and agent questionnaires:
- **Question Blocks (`@plannotator/core/question-block`)**: Parses `:::question` directive blocks within markdown documents [packages/ui/utils/parser.ts:10-15]().
- **`DecisionControl`**: Renders decision cards and answer forms that capture reviewer responses into `QuestionAnswer` metadata structures [packages/ui/types.ts:109]().
- **Feedback Export**: Serializes annotations, direct edits, and question answers into structured payloads (`wrapFeedbackForAgent`, `exportAnnotations`) passed back to coding agents [packages/editor/App.tsx:43]().

Sources: [packages/editor/App.tsx:43](), [packages/ui/utils/parser.ts:1-15](), [packages/ui/types.ts:109]()

---

# Page: Editor Application

# Editor Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/marketing/src/content/docs/commands/annotate-last.md](apps/marketing/src/content/docs/commands/annotate-last.md)
- [apps/pi-extension/server/annotate-history.test.ts](apps/pi-extension/server/annotate-history.test.ts)
- [packages/editor/App.bundle.test.tsx](packages/editor/App.bundle.test.tsx)
- [packages/editor/App.sessionTitle.test.tsx](packages/editor/App.sessionTitle.test.tsx)
- [packages/editor/App.tsx](packages/editor/App.tsx)
- [packages/editor/annotateDecision.ts](packages/editor/annotateDecision.ts)
- [packages/editor/annotateSubmission.test.ts](packages/editor/annotateSubmission.test.ts)
- [packages/editor/annotateSubmission.ts](packages/editor/annotateSubmission.ts)
- [packages/editor/components/AppHeader.documentName.test.tsx](packages/editor/components/AppHeader.documentName.test.tsx)
- [packages/editor/components/AppHeader.tsx](packages/editor/components/AppHeader.tsx)
- [packages/editor/documentTitle.test.ts](packages/editor/documentTitle.test.ts)
- [packages/editor/documentTitle.ts](packages/editor/documentTitle.ts)
- [packages/editor/feedbackDocuments.test.ts](packages/editor/feedbackDocuments.test.ts)
- [packages/editor/feedbackDocuments.ts](packages/editor/feedbackDocuments.ts)
- [packages/editor/index.css](packages/editor/index.css)
- [packages/editor/shortcuts.ts](packages/editor/shortcuts.ts)
- [packages/editor/testing/readImage.ts](packages/editor/testing/readImage.ts)
- [packages/review-editor/components/DiffOptionsPopover.tsx](packages/review-editor/components/DiffOptionsPopover.tsx)
- [packages/review-editor/shortcuts.ts](packages/review-editor/shortcuts.ts)
- [packages/review-editor/utils/diffSelection.test.ts](packages/review-editor/utils/diffSelection.test.ts)
- [packages/review-editor/utils/diffSelection.ts](packages/review-editor/utils/diffSelection.ts)
- [packages/server/annotate-bundle.scenarios.ts](packages/server/annotate-bundle.scenarios.ts)
- [packages/ui/components/AnnotationPanel.tsx](packages/ui/components/AnnotationPanel.tsx)
- [packages/ui/components/AttachmentsButton.tsx](packages/ui/components/AttachmentsButton.tsx)
- [packages/ui/components/BlockRenderer.tsx](packages/ui/components/BlockRenderer.tsx)
- [packages/ui/components/ImageAnnotator/ImageAnnotator.layout.test.tsx](packages/ui/components/ImageAnnotator/ImageAnnotator.layout.test.tsx)
- [packages/ui/components/ImageAnnotator/Toolbar.tsx](packages/ui/components/ImageAnnotator/Toolbar.tsx)
- [packages/ui/components/ImageAnnotator/index.tsx](packages/ui/components/ImageAnnotator/index.tsx)
- [packages/ui/components/KeyboardShortcuts.tsx](packages/ui/components/KeyboardShortcuts.tsx)
- [packages/ui/components/ListItemBody.tsx](packages/ui/components/ListItemBody.tsx)
- [packages/ui/components/ListMarker.tsx](packages/ui/components/ListMarker.tsx)
- [packages/ui/components/Settings.tsx](packages/ui/components/Settings.tsx)
- [packages/ui/components/StartCutPath.test.tsx](packages/ui/components/StartCutPath.test.tsx)
- [packages/ui/components/StartCutPath.tsx](packages/ui/components/StartCutPath.tsx)
- [packages/ui/components/Viewer.tsx](packages/ui/components/Viewer.tsx)
- [packages/ui/components/plan-diff/PlanCleanDiffView.tsx](packages/ui/components/plan-diff/PlanCleanDiffView.tsx)
- [packages/ui/config/settings.ts](packages/ui/config/settings.ts)
- [packages/ui/hooks/useAnnotationHighlighter.ts](packages/ui/hooks/useAnnotationHighlighter.ts)
- [packages/ui/shortcuts.test.ts](packages/ui/shortcuts.test.ts)
- [packages/ui/shortcuts/decisionControl.shortcuts.ts](packages/ui/shortcuts/decisionControl.shortcuts.ts)
- [packages/ui/shortcuts/index.ts](packages/ui/shortcuts/index.ts)
- [packages/ui/shortcuts/plan-review/sidebar.shortcuts.ts](packages/ui/shortcuts/plan-review/sidebar.shortcuts.ts)
- [packages/ui/shortcuts/runtime.ts](packages/ui/shortcuts/runtime.ts)
- [packages/ui/types.ts](packages/ui/types.ts)
- [packages/ui/utils/parser.linkedDocParity.test.ts](packages/ui/utils/parser.linkedDocParity.test.ts)
- [packages/ui/utils/parser.test.ts](packages/ui/utils/parser.test.ts)
- [packages/ui/utils/parser.ts](packages/ui/utils/parser.ts)
- [tests/e2e/folder-session-header.spec.ts](tests/e2e/folder-session-header.spec.ts)

</details>



## Purpose and Scope

The `App` component in `[packages/editor/App.tsx:1-92]()` serves as the root orchestrator of the plan review and annotation SPA within `@plannotator/editor`. It manages application state, drives initialization, integrates hooks for sharing, plan diffs, linked documents, and sidebars, and routes user decisions to ephemeral servers via API interactions (`/api/plan`, `/api/approve`, `/api/deny`).

This page covers state management, initialization logic, API interactions, submission workflows (`annotateSubmission`), feedback generation (`feedbackDocuments`), `AppHeader` composition (`[packages/editor/components/AppHeader.tsx:1-136]()`), keyboard shortcuts, and WebMCP document tools.

Sources: [packages/editor/App.tsx:1-92](), [packages/editor/components/AppHeader.tsx:1-136]()

---

## State Management

The `App` component manages global configuration, content, and UI states using React hooks. Child components receive state slices as props and propagate modifications through callback functions.

### Core Content and Annotation State

| State Variable | Type | Purpose |
|---|---|---|
| `markdown` | `string` | Raw markdown content of the active plan [packages/editor/App.tsx:180-185]() |
| `blocks` | `Block[]` | Parsed block structure derived from the markdown string [packages/editor/App.tsx:190-195]() |
| `frontmatter` | `Frontmatter \| null` | Parsed YAML metadata frontmatter [packages/editor/App.tsx:190-195]() |
| `annotations` | `Annotation[]` | Active user annotations and comments [packages/editor/App.tsx:190-195]() |
| `selectedAnnotationId` | `string \| null` | Identifier of the currently focused annotation [packages/editor/App.tsx:190-195]() |
| `globalAttachments` | `ImageAttachment[]` | Top-level image attachments linked to the session [packages/editor/App.tsx:190-195]() |

Sources: [packages/editor/App.tsx:180-195](), [packages/ui/types.ts:1-20]()

### API and Lifecycle State

| State Variable | Type | Purpose |
|---|---|---|
| `isApiMode` | `boolean` | Indicates active communication with a local server backend [packages/editor/App.tsx:205-220]() |
| `isLoading` | `boolean` | Tracks initial asynchronous payload fetch status [packages/editor/App.tsx:205-220]() |
| `isSubmitting` | `boolean` | Tracks ongoing approve or deny transmission [packages/editor/App.tsx:205-220]() |
| `submitted` | `'approved' \| 'denied' \| null` | Final decision outcome state [packages/editor/App.tsx:205-220]() |
| `origin` | `Origin \| null` | Origin agent identifier (e.g., `claude-code`, `opencode`) [packages/editor/App.tsx:205-220]() |
| `permissionMode` | `PermissionMode` | Claude Code permission configuration preference [packages/editor/App.tsx:205-220]() |

Sources: [packages/editor/App.tsx:205-220](), [packages/shared/agents.ts:1]()

---

## API Interactions and Lifecycle

Plannotator's editor communicates with local HTTP endpoints to load plan contents and submit reviewer decisions.

**Diagram: API Interaction and Decision Flow**

```mermaid
graph TD
    subgraph "Initialization"
    AppMounted["App.tsx: useEffect mounting"] --> CheckShare["useSharing.checkHash()"]
    CheckShare -->|Has Payload| LoadShare["Load shared session"]
    CheckShare -->|No Payload| FetchPlan["fetch('/api/plan')"]
    FetchPlan -->|Success| SetApiState["setIsApiMode(true), setMarkdown()"]
    FetchPlan -->|Failure| FallbackDemo["Load DEMO_PLAN_CONTENT"]
    end

    subgraph "Decision Submission"
    UserAction["Reviewer clicks Approve/Deny"] --> CheckMode{annotateMode?}
    CheckMode -->|Yes| PostFeedback["fetch('/api/feedback', exportAnnotations)"]
    CheckMode -->|No| CheckDecision{Approve or Deny?}
    CheckDecision -->|Approve| PostApprove["fetch('/api/approve', exportAnnotations)"]
    CheckDecision -->|Deny| PostDeny["fetch('/api/deny', planDenyFeedback)"]
    end
```
Sources: [packages/editor/App.tsx:210-280](), [packages/server/index.ts:168-300]()

### Key API Endpoints
* **`GET /api/plan`**: Retrieves the markdown payload, origin metadata, workspace information, version details, and history (`previousPlan`) [packages/server/index.ts:168-187]().
* **`POST /api/approve`**: Submits the final approved markdown, exported annotations, agent switching options, and permission configurations [packages/server/index.ts:251-285]().
* **`POST /api/deny`**: Transmits rejection feedback and structured annotation notes back to the calling coding agent [packages/server/index.ts:287-300]().
* **`POST /api/feedback`**: Records pure annotation output when operating inside `annotateMode` without terminating the host execution flow [packages/editor/App.tsx:681-700]().

Sources: [packages/editor/App.tsx:620-700](), [packages/server/index.ts:168-300]()

---

## Annotate Submission and Feedback Documents

The editor packages reviewer interactions into structured outputs via helper modules `annotateSubmission` and `feedbackDocuments`.

### `annotateSubmission`
Handles formatting and validation of annotation payloads before transport. It ensures required code context, element selectors, and attachment paths are preserved for agent ingestion.

Sources: [packages/editor/annotateSubmission.ts:1-50]()

### `feedbackDocuments`
Transforms raw annotations and block selections into readable markdown feedback documents suitable for clipboard copying or transmission through agent communication channels.

Sources: [packages/editor/feedbackDocuments.ts:1-40]()

Sources: [packages/editor/annotateSubmission.ts:1-50](), [packages/editor/feedbackDocuments.ts:1-40]()

---

## AppHeader and Component Composition

The `AppHeader` component (`[packages/editor/components/AppHeader.tsx:1-30]`) manages navigation, document titles, decision controls, and settings access.

**Diagram: Editor Component & Hook Architecture**

```mermaid
graph TB
    subgraph CodeSpace["Code Entity Space"]
    AppRoot["App (packages/editor/App.tsx)"]
    Header["AppHeader (packages/editor/components/AppHeader.tsx)"]
    ViewerComp["Viewer (packages/ui/components/Viewer.tsx)"]
    Panel["AnnotationPanel (packages/ui/components/AnnotationPanel.tsx)"]
    SharingHook["useSharing (useSharing.ts)"]
    DiffHook["usePlanDiff (usePlanDiff.ts)"]
    end

    AppRoot --> Header
    AppRoot --> ViewerComp
    AppRoot --> Panel
    AppRoot --> SharingHook
    AppRoot --> DiffHook
```
Sources: [packages/editor/App.tsx:100-150](), [packages/editor/components/AppHeader.tsx:1-136](), [packages/ui/components/Viewer.tsx:1-130]()

### Key UI Integrations
* **`Viewer`**: Renders markdown blocks, images, math, and handles text highlight selection via `useAnnotationHighlighter` [packages/ui/components/Viewer.tsx:1-130]().
* **`AnnotationPanel`**: Displays active comment threads, deletions, and metadata side-by-side with the document content [packages/ui/components/AnnotationPanel.tsx:1-60]().
* **`Settings`**: Configures preferences such as identity settings, text sizes, themes, and WebMCP integration choices [packages/ui/components/Settings.tsx:1-50]().

Sources: [packages/editor/App.tsx:1100-1250](), [packages/ui/components/Viewer.tsx:1-130](), [packages/ui/components/AnnotationPanel.tsx:1-60]()

---

## Shortcuts and WebMCP Document Tools

### Keyboard Shortcuts
* `Cmd/Ctrl+Enter`: Submits approval (if no annotations) or rejection/feedback (if annotations exist) [packages/editor/App.tsx:895-931]().
* `Cmd/Ctrl+S`: Triggers quick-save functionality to local notes applications (e.g., Obsidian, Bear) [packages/ui/components/Settings.tsx:35-60]().
* `Alt+A`: Toggles redline annotation mode [packages/editor/App.tsx:895-931]().

Sources: [packages/editor/App.tsx:895-931](), [packages/ui/components/Settings.tsx:35-60]()

### WebMCP Document Tools
Plannotator supports WebMCP tool registration, exposing browser-side document state and inspection capabilities to connected AI agents through standardized preference toggles (`[packages/ui/webmcp/preference.ts]`). Users can enable or disable these capabilities directly from the settings interface (`[packages/ui/components/Settings.tsx:21-21]`).

Sources: [packages/ui/components/Settings.tsx:21-21](), [packages/ui/config/settings.ts:1-20]()

---

# Page: Review Editor

# Review Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/pi-extension/server/reference.ts](apps/pi-extension/server/reference.ts)
- [apps/pi-extension/server/serverAnnotate.ts](apps/pi-extension/server/serverAnnotate.ts)
- [apps/pi-extension/server/serverPlan.ts](apps/pi-extension/server/serverPlan.ts)
- [apps/pi-extension/server/serverReview.ts](apps/pi-extension/server/serverReview.ts)
- [apps/pi-extension/vendor.sh](apps/pi-extension/vendor.sh)
- [packages/review-editor/App.tsx](packages/review-editor/App.tsx)
- [packages/review-editor/components/AITab.tsx](packages/review-editor/components/AITab.tsx)
- [packages/review-editor/components/AnnotationToolbar.placement.test.tsx](packages/review-editor/components/AnnotationToolbar.placement.test.tsx)
- [packages/review-editor/components/AnnotationToolbar.tsx](packages/review-editor/components/AnnotationToolbar.tsx)
- [packages/review-editor/components/AskAIInput.tsx](packages/review-editor/components/AskAIInput.tsx)
- [packages/review-editor/components/CommitsPanel.tsx](packages/review-editor/components/CommitsPanel.tsx)
- [packages/review-editor/components/ExpandedCommentDialog.mobile.test.tsx](packages/review-editor/components/ExpandedCommentDialog.mobile.test.tsx)
- [packages/review-editor/components/ExpandedCommentDialog.tsx](packages/review-editor/components/ExpandedCommentDialog.tsx)
- [packages/review-editor/components/FileRowBits.tsx](packages/review-editor/components/FileRowBits.tsx)
- [packages/review-editor/components/FileTree.tsx](packages/review-editor/components/FileTree.tsx)
- [packages/review-editor/components/FileTreeNode.tsx](packages/review-editor/components/FileTreeNode.tsx)
- [packages/review-editor/components/PanelChrome.tsx](packages/review-editor/components/PanelChrome.tsx)
- [packages/review-editor/components/PanelNavRows.tsx](packages/review-editor/components/PanelNavRows.tsx)
- [packages/review-editor/components/ReviewSidebar.tsx](packages/review-editor/components/ReviewSidebar.tsx)
- [packages/review-editor/components/SectionsPanel.tsx](packages/review-editor/components/SectionsPanel.tsx)
- [packages/review-editor/components/ToolbarHost.tsx](packages/review-editor/components/ToolbarHost.tsx)
- [packages/review-editor/hooks/useAIChat.newChat.test.tsx](packages/review-editor/hooks/useAIChat.newChat.test.tsx)
- [packages/review-editor/hooks/useAnnotationToolbar.ts](packages/review-editor/hooks/useAnnotationToolbar.ts)
- [packages/review-editor/index.css](packages/review-editor/index.css)
- [packages/review-editor/utils/buildFileTree.ts](packages/review-editor/utils/buildFileTree.ts)
- [packages/server/annotate.ts](packages/server/annotate.ts)
- [packages/server/index.ts](packages/server/index.ts)
- [packages/server/reference-handlers.ts](packages/server/reference-handlers.ts)
- [packages/server/review.ts](packages/server/review.ts)
- [packages/shared/package.json](packages/shared/package.json)
- [packages/ui/components/DiffFileTree.test.tsx](packages/ui/components/DiffFileTree.test.tsx)
- [packages/ui/components/DiffFileTree.tsx](packages/ui/components/DiffFileTree.tsx)
- [packages/ui/components/ai/DocumentAIChatPanel.tsx](packages/ui/components/ai/DocumentAIChatPanel.tsx)
- [packages/ui/components/ai/NewChatButton.dom.test.tsx](packages/ui/components/ai/NewChatButton.dom.test.tsx)
- [packages/ui/components/ai/NewChatButton.tsx](packages/ui/components/ai/NewChatButton.tsx)
- [packages/ui/hooks/useAIChat.newChat.test.tsx](packages/ui/hooks/useAIChat.newChat.test.tsx)
- [packages/ui/hooks/useAIChat.ts](packages/ui/hooks/useAIChat.ts)
- [packages/ui/hooks/useDiffFileTreeExpansion.ts](packages/ui/hooks/useDiffFileTreeExpansion.ts)
- [packages/ui/hooks/useDraggable.ts](packages/ui/hooks/useDraggable.ts)

</details>



This page documents the `packages/review-editor` package — the browser-based code review SPA served by the review server (`packages/server/review.ts`). It covers `ReviewApp`, the `dockview` workspace and dynamic panels, `DiffViewer`, `AllFilesCodeView`, `FileTree`, `ReviewSidebar` and `AITab`, `AnnotationToolbar`, and the review decision model.

For the server that serves this application and its HTTP endpoints, see [Server Architecture](#3.4) and [Server API](#5.4). For the user-facing workflow description, see [Code Review](#4.3). For the `CodeAnnotation` and `DiffFile` shared types, see [Data Types](#5.5).

Sources: [packages/review-editor/App.tsx:1-46](), [packages/server/review.ts:1-10](), [packages/review-editor/index.css:1-57]()

---

## Package Overview & Styling

| Item | Value |
|---|---|
| Package name | `@plannotator/review-editor` |
| Entry point | `packages/review-editor/App.tsx` |
| Stylesheet | `packages/review-editor/index.css` |
| Diff rendering | `@pierre/diffs/react` (`FileDiff` component) |
| Layout engine | `dockview-react` |
| Syntax highlighting | `highlight.js` (via `@pierre/diffs`) |

The stylesheet bridges `dockview` variables to Plannotator theme tokens and sets typography rules such as `--text-xs: 0.8125rem` (13px) specifically optimized for code review readability.

Sources: [packages/review-editor/App.tsx:1-46](), [packages/review-editor/index.css:1-57]()

---

## Application Layout and Dockview Workspace

`ReviewApp` establishes the root context providers and initializes the `DockviewReact` workspace instance.

```mermaid
graph TD
    sub53["Natural Language: Code Review Workspace"]
    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    
    ReviewApp["ReviewApp"]:::code --> ReviewStateProvider["ReviewStateProvider"]:::code
    ReviewStateProvider --> JobLogsProvider["JobLogsProvider"]:::code
    JobLogsProvider --> DockviewReact["DockviewReact"]:::code
    
    DockviewReact --> DiffPanel["ReviewDiffPanel (packages/review-editor/dock/panels/ReviewDiffPanel.tsx)"]:::code
    DockviewReact --> AllFilesPanel["ReviewAllFilesDiffPanel"]:::code
    DockviewReact --> PRSummaryPanel["ReviewPRSummaryPanel"]:::code
```
*Figure 5.3.1: Bridging workspace components from React layout down to dockview panels.*

Sources: [packages/review-editor/App.tsx:65-68](), [packages/review-editor/dock/ReviewStateContext.tsx:18-134]()

---

## DiffViewer

Defined in `packages/review-editor/components/DiffViewer.tsx`, `DiffViewer` wraps the `@pierre/diffs/react` `FileDiff` primitive.

### Key Props & Responsibilities
- `patch`: Unified diff string for a single file.
- `filePath`: Target file path for language detection and annotation mapping.
- `diffStyle`: `'split' | 'unified'` configuration.
- `annotations`: Active `CodeAnnotation[]` scoped to the current file.

**DiffViewer Internal Component Integration**

```mermaid
graph LR
    sub53b["Code Entity Flow: DiffViewer Rendering"]
    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;

    DV["DiffViewer"]:::code --> FH["FileHeader"]:::code
    DV --> FD["FileDiff (@pierre/diffs)"]:::code
    FD --> IA["InlineAnnotation"]:::code
    DV --> TH["ToolbarHost"]:::code
    DV --> PT["usePierreTheme"]:::code
```
*Figure 5.3.2: Interaction of DiffViewer children.*

Sources: [packages/review-editor/components/DiffViewer.tsx:76-110](), [packages/review-editor/components/ToolbarHost.tsx:12-30]()

---

## AllFilesCodeView

The continuous scrolling view (`ReviewAllFilesDiffPanel`) renders multiple file diffs sequentially in a single scrolling document container. It shares selection states and line annotation triggers with individual `DiffViewer` components while allowing reviewers to inspect entire patch sets without tab switching.

Sources: [packages/review-editor/App.tsx:46-82](), [packages/review-editor/dock/ReviewStateContext.tsx:18-134]()

---

## FileTree and Navigation

`FileTree` provides hierarchical file exploration, staging controls (`git add`), and filtered views between changed files and the broader repository listing (`useRepoFiles`) [packages/review-editor/components/FileTree.tsx:33-136]().

### Keyboard Shortcuts

| Shortcut | Action | Code Reference |
|---|---|---|
| `J` / `ArrowDown` | Next file in FileTree | [packages/review-editor/components/FileTree.tsx:157-161]() |
| `K` / `ArrowUp` | Previous file in FileTree | [packages/review-editor/components/FileTree.tsx:162-166]() |
| `V` | Toggle viewed status | [packages/review-editor/components/FileHeader.tsx:137]() |
| `A` | Toggle git stage (`git add`) | [packages/review-editor/components/FileHeader.tsx:135]() |
| `Home` / `End` | Jump to first / last file | [packages/review-editor/components/FileTree.tsx:167-173]() |

Sources: [packages/review-editor/components/FileTree.tsx:33-174](), [packages/review-editor/components/FileHeader.tsx:91-138]()

---

## ReviewSidebar and AITab

The sidebar houses navigation tabs, review tools, and `AITab` (`packages/review-editor/components/AITab.tsx`) which integrates `useAIChat` and `DocumentAIChatPanel` for interactive session querying and assistant-powered finding analysis.

Sources: [packages/review-editor/components/AITab.tsx:1-40](), [packages/ui/hooks/useAIChat.ts:1-25]()

---

## AnnotationToolbar and Line Selection

The annotation toolbar system (`AnnotationToolbar`, managed via `useAnnotationToolbar`) coordinates line range selection events emitted by `DiffViewer`. When users select lines, `ToolbarHost` anchors the annotation creation popover to the selection bounds, supporting comments, suggestions, and redlines.

Sources: [packages/review-editor/components/AnnotationToolbar.tsx:1-45](), [packages/review-editor/hooks/useAnnotationToolbar.ts:1-30]()

---

## Review Decision Model

The review decision model (`packages/review-editor/reviewDecision.ts`) encodes review submission logic, distinguishing between agent feedback and direct platform code review submissions (GitHub/GitLab).

```mermaid
flowchart TD
    sub53c["Code Entity: Review Decision Processing"]
    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;

    Start["User clicks Approve or Deny"]:::code --> Resolve["resolveReviewDecisionAction()"]:::code
    Resolve --> CheckTarget{"Target Type?"}:::code
    CheckTarget -->|"Agent"| BuildBody["buildReviewApprovalBody()"]:::code
    CheckTarget -->|"Platform"| PlatformAction["resolvePlatformDecisionAction()"]:::code
    BuildBody --> Submit["POST /api/approve or /api/deny"]:::code
    PlatformAction --> Submit
```
*Figure 5.3.3: Decision action resolution and submission flow.*

Sources: [packages/review-editor/App.tsx:19-28](), [packages/review-editor/reviewDecision.ts:1-50]()

---

# Page: Server API

# Server API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [AGENTS.md](AGENTS.md)
- [apps/pi-extension/server/handlers.ts](apps/pi-extension/server/handlers.ts)
- [apps/pi-extension/server/reference.ts](apps/pi-extension/server/reference.ts)
- [apps/pi-extension/server/serverAnnotate.ts](apps/pi-extension/server/serverAnnotate.ts)
- [apps/pi-extension/server/serverPlan.ts](apps/pi-extension/server/serverPlan.ts)
- [apps/pi-extension/server/serverReview.ts](apps/pi-extension/server/serverReview.ts)
- [apps/pi-extension/vendor.sh](apps/pi-extension/vendor.sh)
- [docs/agent-guides/environment.md](docs/agent-guides/environment.md)
- [docs/agent-guides/inbox-messages.md](docs/agent-guides/inbox-messages.md)
- [docs/agent-guides/inbox-window.md](docs/agent-guides/inbox-window.md)
- [docs/agent-guides/server-and-storage.md](docs/agent-guides/server-and-storage.md)
- [packages/inbox/App.tsx](packages/inbox/App.tsx)
- [packages/inbox/api.ts](packages/inbox/api.ts)
- [packages/inbox/components/InboxList.tsx](packages/inbox/components/InboxList.tsx)
- [packages/inbox/components/Thread.tsx](packages/inbox/components/Thread.tsx)
- [packages/inbox/inbox.css](packages/inbox/inbox.css)
- [packages/review-editor/App.tsx](packages/review-editor/App.tsx)
- [packages/server/agent-terminal-node-sidecar.mjs](packages/server/agent-terminal-node-sidecar.mjs)
- [packages/server/agent-terminal-runtime.test.ts](packages/server/agent-terminal-runtime.test.ts)
- [packages/server/agent-terminal-runtime.ts](packages/server/agent-terminal-runtime.ts)
- [packages/server/annotate.ts](packages/server/annotate.ts)
- [packages/server/inbox.ts](packages/server/inbox.ts)
- [packages/server/index.ts](packages/server/index.ts)
- [packages/server/reference-handlers.ts](packages/server/reference-handlers.ts)
- [packages/server/review.ts](packages/server/review.ts)
- [packages/server/shared-handlers.test.ts](packages/server/shared-handlers.test.ts)
- [packages/server/shared-handlers.ts](packages/server/shared-handlers.ts)
- [packages/shared/inbox/store.ts](packages/shared/inbox/store.ts)
- [packages/shared/package.json](packages/shared/package.json)
- [tests/dom-test-list.txt](tests/dom-test-list.txt)
- [tests/e2e/playwright.config.ts](tests/e2e/playwright.config.ts)

</details>



This document provides a technical reference for the HTTP API endpoints exposed by the Plannotator server implementations (Plan, Review, Annotate, Inbox) and the external Paste Service. These local-first Bun and Node servers facilitate communication between AI coding agent CLIs and browser-based React user interfaces.

## Overview

Plannotator implements a unified HTTP server architecture across specialized entry points in the `@plannotator/server` package. Each server binds to local loopback interfaces, serves embedded single-page applications (SPAs), and exposes JSON endpoints for state management and agent feedback exchange.

1. **Plan Server** [packages/server/index.ts:128-304](): Handles implementation plan reviews (e.g., Claude Code `ExitPlanMode`).
2. **Review Server** [packages/server/review.ts:146-400](): Handles git diff and code reviews (e.g., `/plannotator-review`).
3. **Annotate Server** [packages/server/annotate.ts:131-236](): Handles arbitrary file or folder annotations (e.g., `/plannotator-annotate`).
4. **Inbox Server** [packages/server/inbox.ts:1-40](): Long-lived local messaging and event stream server for asynchronous agent coordination.

### Server Architecture and Routing Diagram

The following diagram maps the server entry points to shared handlers, reference handlers, and specialized routes.

```mermaid
graph TB
    subgraph "Server Entry Points"
        PlanSrv["startPlannotatorServer()<br/>packages/server/index.ts"]
        ReviewSrv["startReviewServer()<br/>packages/server/review.ts"]
        AnnotateSrv["startAnnotateServer()<br/>packages/server/annotate.ts"]
        InboxSrv["startInboxServer()<br/>packages/server/inbox.ts"]
    end

    subgraph "Shared Handlers"
        SH["shared-handlers.ts"]
        H_Img["handleImage()"]
        H_Up["handleUpload()"]
        H_Config["handleConfig()"]
    end

    subgraph "Reference Handlers"
        RH["reference-handlers.ts"]
        H_Ref["handleRefCardRoute()"]
        H_Files["handleFileBrowserFiles()"]
        H_Doc["handleDoc()"]
    end

    PlanSrv --> SH
    PlanSrv --> RH
    ReviewSrv --> SH
    ReviewSrv --> RH
    AnnotateSrv --> SH
    AnnotateSrv --> RH
    InboxSrv --> SH
```
Sources: [packages/server/index.ts:47-52](), [packages/server/review.ts:42-46](), [packages/server/annotate.ts:17-21](), [packages/server/shared-handlers.ts:1-161](), [packages/server/reference-handlers.ts:1-50]()

---

## Shared and Reference Endpoints

Shared and reference handlers provide consistent capabilities across plan, review, and annotate servers, such as attachment rendering, configuration storage, and reference card lookups.

### GET `/api/image`
Serves a local image file with secure sandbox headers. Used for markdown image attachments or session uploads [packages/shared/local-image.ts]().
- **Query Params:**
    - `path`: Absolute path to the image [packages/server/shared-handlers.ts:39]().
    - `base` (Optional): Base directory for relative path resolution [packages/server/shared-handlers.ts:53]().
- **Response:** Binary image payload with `Content-Security-Policy: sandbox`, `nosniff`, and `Cross-Origin-Resource-Policy: same-origin` [packages/shared/local-image.ts]() [docs/agent-guides/server-and-storage.md:37]().

### POST `/api/upload`
Uploads an image file to temporary local storage.
- **Request:** `multipart/form-data` containing a `file` field [packages/server/shared-handlers.ts:74-75]().
- **Response:** `{ path: string, originalName: string }` [packages/server/shared-handlers.ts:88]().

### POST `/api/config`
Persists user configuration updates to `~/.plannotator/config.json`.
- **Request Body:** Configuration object containing optional keys like `displayName`, `diffOptions`, `conventionalComments`, and `conventionalLabels` [packages/server/index.ts:244-255]().
- **Response:** `{ ok: true }`.

### GET `/api/ref`
Fetches metadata and hover card details for an issue, pull request, or merge request link.
- **Query Params:**
    - `url`: Target URL to inspect [docs/agent-guides/server-and-storage.md:35]().
- **Response:** `{ serverSession, ok: true, data, fetchedAt }` or error details [docs/agent-guides/server-and-storage.md:35]().

Sources: [packages/server/shared-handlers.ts:37-152](), [packages/server/reference-handlers.ts:1-80](), [docs/agent-guides/server-and-storage.md:35-37]()

---

## Plan Server API

Exposed by `startPlannotatorServer` in [packages/server/index.ts]().

### GET `/api/plan`
Retrieves current plan text, session origin, and version metadata.
- **Response Shape:**
```typescript
{
  plan: string;            // The markdown plan content
  origin: string;          // Agent identifier (e.g., "claude-code", "opencode")
  repoInfo: object;        // Branch and repo display context
  versionInfo: {           // Plan history revision tracking
    version: number;
    totalVersions: number;
    project: string;
  };
  sharingEnabled: boolean;
  serverConfig: object;    // Loaded settings from config.json
}
```
Sources: [packages/server/index.ts:223-241](), [docs/agent-guides/server-and-storage.md:25]()

### POST `/api/approve` and POST `/api/deny`
Submits decision outcomes and resolves the agent's blocking promise.
- **Request Body (Approve):**
```typescript
{
  feedback?: string;       // User review comments/annotations
  permissionMode?: string; // Host permission mode settings
  agentSwitch?: string;    // Target agent for OpenCode or plugin switches
  obsidian?: object;       // Obsidian vault export parameters
  bear?: object;           // Bear notes export parameters
  serverSession?: string;  // Session nonce security validation
}
```
- **Request Body (Deny):**
```typescript
{
  feedback: string;        // Rejection reasons or change requests
  answersOnly?: boolean;   // Whether to submit question answers without full denial
  serverSession?: string;  // Session nonce security validation
}
```
Sources: [packages/server/index.ts:258-278](), [docs/agent-guides/server-and-storage.md:28-33]()

---

## Review Server API

Exposed by `startReviewServer` in [packages/server/review.ts]().

### GET `/api/diff`
Retrieves git diff patches, modified files list, and repository context.
- **Response Shape:**
```typescript
{
  rawPatch: string;        // Unified diff text
  gitRef: string;          // Current HEAD or comparison range
  diffType: string;        // "uncommitted" | "staged" | etc.
  gitContext: object;      // Available branches and workspace flags
  repoInfo: object;        // Repository naming and remote info
  prMetadata?: object;     // Pull request metadata if applicable
}
```
Sources: [packages/review-editor/App.tsx](), [docs/agent-guides/server-and-storage.md:17-45]()

### POST `/api/feedback`
Submits code review feedback and structured annotations.
- **Request Body:**
```typescript
{
  feedback: string;        // Formatted markdown review comments
  annotations: unknown[];  // Serialized CodeAnnotation array
  agentSwitch?: string;    // Optional agent switch instructions
}
```
Sources: [docs/agent-guides/server-and-storage.md:17-45]()

---

## Paste Service API

The Paste Service is an auxiliary worker service providing zero-knowledge encrypted storage for large plan payloads and guided review exports.

### POST `/api/paste`
Stores an encrypted payload securely.
- **Request Body:** `{ data: string }` (Base64-encoded ciphertext).
- **Response:** `{ id: string }`.

### GET `/api/paste/:id`
Retrieves stored ciphertext by unique identifier.
- **Response:** `{ data: string }`.

Sources: [packages/ui/hooks/useSharing.ts]()

---

## Server Lifecycle and Port Logic

All local Plannotator servers follow a uniform lifecycle managed by lifecycle helpers:
1. **Detection**: Determine whether a remote or containerized session is active via `isRemoteSession()` [packages/server/remote.ts:12-14]().
2. **Port Selection**: Resolve port via `getServerPort()` (defaults to `19432` for remote sessions, and random loopback allocation for local sessions) [packages/server/remote.ts:21-23]().
3. **Start**: Bind the server using `Bun.serve` with retry handlers to recover gracefully from `EADDRINUSE` conflicts [packages/server/index.ts:116-127]().
4. **Wait**: Suspend execution via `waitForDecision()` until an explicit approval, denial, or feedback submission arrives [packages/server/index.ts:173-186]().
5. **Shutdown**: Terminate listener sockets and return control flow to the calling agent plugin.

### Natural Language to Code Entity Mapping: Lifecycle

The following sequence diagram bridges high-level user interaction decisions to underlying code entities.

```mermaid
sequenceDiagram
    participant Browser as User (Browser UI)
    participant Server as Bun Server (<br/>packages/server/index.ts)
    participant Promise as Decision Promise (<br/>waitForDecision)
    participant CLI as Agent CLI / Plugin

    Note over Server, Promise: packages/server/index.ts:173-186
    CLI->>Server: startPlannotatorServer()
    Server->>Promise: new Promise(resolveDecision)
    Browser->>Server: POST /api/approve { feedback }
    Server->>Promise: resolveDecision({ approved: true, feedback })
    Note over Server: packages/server/index.ts:277
    Promise-->>Server: await decisionPromise
    Server->>Server: server.stop()
    Server-->>CLI: return decision result
```
Sources: [packages/server/index.ts:173-186](), [packages/server/index.ts:277]()

### Natural Language to Code Entity Mapping: Port Resolution

```mermaid
graph TD
    subgraph "Port Resolution Logic (packages/server/remote.ts)"
        ENV["PLANNOTATOR_PORT set?"]
        REMOTE["isRemoteSession()"]
        FIXED["Use Fixed Port 19432"]
        RANDOM["Use Random Port 0"]
    end

    ENV -- Yes --> USE_ENV["Use Environment Port"]
    ENV -- No --> REMOTE
    REMOTE -- Yes --> FIXED
    REMOTE -- No --> RANDOM
```
Sources: [packages/server/remote.ts:12-29]()

---

# Page: Data Types

# Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/hook/hooks/mod/inbox-contract.ts](apps/hook/hooks/mod/inbox-contract.ts)
- [apps/hook/hooks/mod/inbox-default-tools.ts](apps/hook/hooks/mod/inbox-default-tools.ts)
- [apps/hook/server/card-command.test.ts](apps/hook/server/card-command.test.ts)
- [apps/hook/server/card-command.ts](apps/hook/server/card-command.ts)
- [apps/hook/server/inbox-help.ts](apps/hook/server/inbox-help.ts)
- [apps/marketing/src/content/docs/reference/inbox.md](apps/marketing/src/content/docs/reference/inbox.md)
- [docs/agent-guides/inbox-foundation.md](docs/agent-guides/inbox-foundation.md)
- [docs/agent-guides/inbox-notifications-and-agents.md](docs/agent-guides/inbox-notifications-and-agents.md)
- [packages/core/inbox-cards.ts](packages/core/inbox-cards.ts)
- [packages/core/inbox-types.ts](packages/core/inbox-types.ts)
- [packages/editor/App.tsx](packages/editor/App.tsx)
- [packages/editor/index.css](packages/editor/index.css)
- [packages/review-editor/components/DiffOptionsPopover.tsx](packages/review-editor/components/DiffOptionsPopover.tsx)
- [packages/server/inbox-agent-notes-refresh.test.ts](packages/server/inbox-agent-notes-refresh.test.ts)
- [packages/server/inbox-agent-notes.ts](packages/server/inbox-agent-notes.ts)
- [packages/server/inbox-cards.test.ts](packages/server/inbox-cards.test.ts)
- [packages/server/inbox-mcp-cards.ts](packages/server/inbox-mcp-cards.ts)
- [packages/server/inbox-mcp.ts](packages/server/inbox-mcp.ts)
- [packages/shared/inbox/connection.ts](packages/shared/inbox/connection.ts)
- [packages/shared/inbox/store-cards.test.ts](packages/shared/inbox/store-cards.test.ts)
- [packages/ui/components/AnnotationPanel.tsx](packages/ui/components/AnnotationPanel.tsx)
- [packages/ui/components/AttachmentsButton.tsx](packages/ui/components/AttachmentsButton.tsx)
- [packages/ui/components/BlockRenderer.tsx](packages/ui/components/BlockRenderer.tsx)
- [packages/ui/components/ImageAnnotator/ImageAnnotator.layout.test.tsx](packages/ui/components/ImageAnnotator/ImageAnnotator.layout.test.tsx)
- [packages/ui/components/ImageAnnotator/Toolbar.tsx](packages/ui/components/ImageAnnotator/Toolbar.tsx)
- [packages/ui/components/ImageAnnotator/index.tsx](packages/ui/components/ImageAnnotator/index.tsx)
- [packages/ui/components/ListItemBody.tsx](packages/ui/components/ListItemBody.tsx)
- [packages/ui/components/ListMarker.tsx](packages/ui/components/ListMarker.tsx)
- [packages/ui/components/Settings.tsx](packages/ui/components/Settings.tsx)
- [packages/ui/components/Viewer.tsx](packages/ui/components/Viewer.tsx)
- [packages/ui/components/plan-diff/PlanCleanDiffView.tsx](packages/ui/components/plan-diff/PlanCleanDiffView.tsx)
- [packages/ui/config/settings.ts](packages/ui/config/settings.ts)
- [packages/ui/hooks/useAnnotationHighlighter.ts](packages/ui/hooks/useAnnotationHighlighter.ts)
- [packages/ui/types.ts](packages/ui/types.ts)
- [packages/ui/utils/parser.test.ts](packages/ui/utils/parser.test.ts)
- [packages/ui/utils/parser.ts](packages/ui/utils/parser.ts)

</details>



This page serves as a comprehensive reference for the shared core data types used across the `@plannotator/core`, `@plannotator/ui`, and shared server packages. The primary source of truth for plan and document editing types is `packages/ui/types.ts` [packages/ui/types.ts:1-175]() and `packages/ui/utils/parser.ts` [packages/ui/utils/parser.ts:7-9](), while review types live in `packages/shared/review-core.ts` [packages/shared/review-core.ts:12-101]() and inbox types live in `packages/core/inbox-types.ts` [packages/core/inbox-types.ts:1-45]().

---

## Type Locations

| Type / Module | File | Line(s) |
|---|---|---|
| `AnnotationType` | `packages/ui/types.ts` | [1–5]() |
| `EditorMode` | `packages/ui/types.ts` | [7]() |
| `ImageAttachment` | `packages/ui/types.ts` | [23–26]() |
| `Annotation` | `packages/ui/types.ts` | [28–54]() |
| `Block` | `packages/ui/types.ts` | [58–71]() |
| `DiffResult` | `packages/ui/types.ts` | [73–77]() |
| `CodeAnnotation` | `packages/ui/types.ts` | [104–132]() |
| `Frontmatter` | `packages/ui/utils/parser.ts` | [7–9]() |
| `GitContext` | `packages/shared/review-core.ts` | [87–101]() |
| `DiffFile` | `packages/shared/review-core.ts` | [30–60]() |
| `SharePayload` | `packages/shared/types.ts` | [15–40]() |
| `inbox-types` | `packages/core/inbox-types.ts` | [1–45]() |
| `inbox-cards` | `packages/core/inbox-cards.ts` | [1–30]() |
| `inbox-actions` | `packages/core/inbox-actions.ts` | [1–25]() |
| `question-block` | `packages/core/question-block.ts` | [1–50]() |

Sources: [packages/ui/types.ts:1-175](), [packages/ui/utils/parser.ts:7-9](), [packages/shared/review-core.ts:12-101](), [packages/core/inbox-types.ts:1-45]()

---

## Type Relationship Overview

**Diagram: Core Type Relationships**

```mermaid
classDiagram
    class Annotation {
        +string id
        +AnnotationType type
        +string originalText
        +string text
        +number createdA
        +string author
        +ImageAttachment[] images
        +string diffContext
    }
    class AnnotationType {
        <<enumeration>>
        DELETION
        COMMENT
        GLOBAL_COMMENT
    }
    class ImageAttachment {
        +string path
        +string name
    }
    class Block {
        +string id
        +string type
        +string content
        +number level
        +string language
        +boolean checked
        +number startLine
    }
    class CodeAnnotation {
        +string id
        +string type
        +string filePath
        +number lineStart
        +number lineEnd
        +string side
        +string text
        +string suggestedCode
    }
    Annotation --> AnnotationType : "type"
    Annotation --> ImageAttachment : "images[]"
    CodeAnnotation --> ImageAttachment : "images[]"
```

Sources: [packages/ui/types.ts:1-132]()

---

## Plan Annotation & Document Types

### `AnnotationType`

An enum discriminating the intent of a plan annotation. Used as the `type` field on every `Annotation` object [packages/ui/types.ts:1-5]().

| Value | Meaning |
|---|---|
| `DELETION` | Mark selected text for removal from the plan. |
| `COMMENT` | Attach a comment to the selected text. |
| `GLOBAL_COMMENT` | A top-level comment not tied to a specific text span. |

Sources: [packages/ui/types.ts:1-5]()

---

### `Annotation`

The primary unit of plan feedback [packages/ui/types.ts:28-54](). Created when a user selects text and chooses an action via `AnnotationToolbar`.

| Field | Type | Notes |
|---|---|---|
| `id` | `string` | Unique identifier; highlighter binding key. |
| `type` | `AnnotationType` | Discriminates behavior and rendering. |
| `text` | `string?` | Comment body or instruction. |
| `originalText` | `string` | The exact text span selected by the user. |
| `createdA` | `number` | Unix timestamp in milliseconds. |
| `author` | `string?` | Identity string for collaborative sharing. |
| `images` | `ImageAttachment[]?` | Images attached to this annotation. |
| `diffContext` | `string?` | Set to `'added'`, `'removed'`, or `'modified'` in plan diff view. |

Sources: [packages/ui/types.ts:28-54]()

---

### `ImageAttachment`

Represents visual attachments (images, diagrams, or region crops) linked to annotations [packages/ui/types.ts:23-26]().

| Field | Type | Notes |
|---|---|---|
| `path` | `string` | Relative or absolute path to the asset blob. |
| `name` | `string` | Display filename. |

Sources: [packages/ui/types.ts:23-26]()

---

### `EditorMode`

```typescript
type EditorMode = 'selection' | 'comment' | 'redline' | 'quickLabel';
```

[packages/ui/types.ts:7]()

Controls how the `Viewer` component responds to text selections and user interaction modes [packages/ui/components/Viewer.tsx:161-166]().

Sources: [packages/ui/types.ts:7](), [packages/ui/components/Viewer.tsx:161-166]()

---

### `Block`

Represents a single structural unit of a parsed markdown plan, produced by `parseMarkdownToBlocks` [packages/ui/utils/parser.ts:101-200]().

| Field | Type | Notes |
|---|---|---|
| `id` | `string` | Generated unique block ID (`block-N`). |
| `type` | `string` | `'paragraph'`, `'heading'`, `'blockquote'`, `'list-item'`, `'code'`, `'hr'`, `'table'`, etc. |
| `content` | `string` | Plain text content or raw element body. |
| `level` | `number?` | Heading depth or list indentation level. |
| `language` | `string?` | Code block syntax hint. |
| `checked` | `boolean?` | Checkbox state for list items. |
| `startLine` | `number` | 1-based source line number. |

Sources: [packages/ui/types.ts:58-71](), [packages/ui/utils/parser.ts:101-200]()

---

### `Frontmatter`

Parsed YAML metadata dictionary extracted from the head of documents [packages/ui/utils/parser.ts:7-9]().

Sources: [packages/ui/utils/parser.ts:7-9](), [packages/ui/components/Viewer.tsx:123-151]()

---

## Code Review, Git & Sharing Types

### `CodeAnnotation`

Represents user or agent feedback on a git diff [packages/ui/types.ts:104-132]().

| Field | Type | Notes |
|---|---|---|
| `id` | `string` | Unique identifier. |
| `type` | `string` | `'comment'`, `'suggestion'`, or `'concern'`. |
| `filePath` | `string` | Repository-relative file path. |
| `lineStart` | `number` | Starting line number. |
| `side` | `'old' \| 'new'` | Maps to `deletions` or `additions`. |
| `suggestedCode` | `string?` | Code block for suggested modifications. |

Sources: [packages/ui/types.ts:104-132]()

---

### `DiffFile`

Represents a modified file within a code review diff set [packages/shared/review-core.ts:30-60]().

| Field | Type | Notes |
|---|---|---|
| `path` | `string` | File path relative to repository root. |
| `status` | `string` | `'modified'`, `'added'`, `'deleted'`, or `'renamed'`. |
| `hunks` | `DiffHunk[]` | Parsed diff hunks containing line changes. |

Sources: [packages/shared/review-core.ts:30-60]()

---

### `GitContext`

Metadata regarding the local version control repository state [packages/shared/review-core.ts:87-101]().

| Field | Type | Description |
|---|---|---|
| `currentBranch` | `string` | Currently checked-out branch. |
| `defaultBranch` | `string` | Default base branch (e.g., `main`). |
| `vcsType` | `'git' \| 'jj' \| 'p4'` | Detected version control system engine. |

Sources: [packages/shared/review-core.ts:87-101]()

---

### `SharePayload`

Represents the zero-knowledge encrypted or hash-encoded payload structure used for sharing plan reviews and guided walkthroughs [packages/shared/types.ts:15-29]().

Sources: [packages/shared/types.ts:15-29]()

---

## Inbox, Cards, Actions & Question Block Types

### `inbox-types` & `inbox-cards` & `inbox-actions`

The Inbox data architecture relies on append-only JSONL event streams and typed record structures defined in `packages/core/inbox-types.ts` [packages/core/inbox-types.ts:1-45](), `packages/core/inbox-cards.ts` [packages/core/inbox-cards.ts:1-30](), and `packages/core/inbox-actions.ts` [packages/core/inbox-actions.ts:1-25]().

| Module | Core Purpose | Key Records / Exports |
|---|---|---|
| `inbox-types.ts` | Wire shapes, thread names, IDs (`ulid`), and session tracking | `InboxMessage`, `InboxProject`, `InboxThread` |
| `inbox-cards.ts` | Kanban Board integration and card metadata | `InboxCard`, card state transitions |
| `inbox-actions.ts` | MCP tool action guidelines and action syntax definitions | `INBOX_ACTION_GUIDE`, action definitions |
| `question-block.ts` | Parsed markdown question blocks, choices, and answers | `QuestionAnswer`, `IndexedQuestion` |

Sources: [packages/core/inbox-types.ts:1-45](), [packages/core/inbox-cards.ts:1-30](), [packages/core/inbox-actions.ts:1-25](), [packages/core/question-block.ts:1-50]()

---

## Data Flow Diagrams

**Diagram: Natural Language Space to Code Entity Space**

Bridges human interactions with the underlying TypeScript interface representations.

```mermaid
flowchart LR
    subgraph "NaturalLanguageSpace"
        Selection["TextSelectionOrCursor"]
        CommentText["UserCommentText"]
        QuickLabelChip["QuickLabelChip"]
    end

    subgraph "CodeEntitySpace"
        Viewer["Viewer.tsx Component"]
        Toolbar["AnnotationToolbar.tsx"]
        AnnType["AnnotationType Enum"]
        Ann["Annotation Interface"]
        Parser["parser.ts: parseMarkdownToBlocks"]
        Block["Block Interface"]
    end

    Parser -- "generates" --> Block
    Block -- "renders in" --> Viewer
    Selection --> Viewer
    Viewer -- "onAddAnnotation" --> Toolbar
    CommentText --> Toolbar
    QuickLabelChip --> Toolbar
    Toolbar -- "AnnotationType" --> AnnType
    AnnType -- "type" --> Ann
```

Sources: [packages/ui/components/Viewer.tsx:153-168](), [packages/ui/types.ts:1-54](), [packages/ui/utils/parser.ts:101-110]()

**Diagram: VCS State and Inbox Wire Protocol Space**

Bridges git/vcs contexts and inbox event payloads into runtime entity structures.

```mermaid
flowchart TD
    subgraph "VCSSpace"
        GitRuntime["ReviewGitRuntime"]
        DiffOutput["DiffPatchStream"]
    end

    subgraph "CodeEntitySpace"
        Context["GitContext Interface"]
        DiffFile["DiffFile Interface"]
        InboxStore["InboxStore Record Stream"]
        QuestionBlock["QuestionBlock Parser"]
    end

    subgraph "UIComponentSpace"
        FileTree["FileTree.tsx"]
        DiffViewer["DiffViewer.tsx"]
        InboxSurface["InboxApp.tsx"]
    end

    GitRuntime -- "populates" --> Context
    DiffOutput -- "parses" --> DiffFile
    Context -- "renders" --> FileTree
    DiffFile -- "renders" --> DiffViewer
    InboxStore -- "drives" --> InboxSurface
    QuestionBlock -- "parses" --> InboxSurface
```

Sources: [packages/shared/review-core.ts:87-101](), [packages/core/inbox-types.ts:1-45](), [packages/core/question-block.ts:1-50]()

---

# Page: Utilities and Shared Packages

# Utilities and Shared Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [apps/hook/server/claude-mod-plan.ts](apps/hook/server/claude-mod-plan.ts)
- [apps/hook/server/detect-origin.test.ts](apps/hook/server/detect-origin.test.ts)
- [apps/hook/server/detect-origin.ts](apps/hook/server/detect-origin.ts)
- [apps/hook/server/plan-history-root.test.ts](apps/hook/server/plan-history-root.test.ts)
- [apps/marketing/src/content/docs/guides/custom-feedback.md](apps/marketing/src/content/docs/guides/custom-feedback.md)
- [packages/core/agents.test.ts](packages/core/agents.test.ts)
- [packages/core/agents.ts](packages/core/agents.ts)
- [packages/references/PROVENANCE.md](packages/references/PROVENANCE.md)
- [packages/references/README.md](packages/references/README.md)
- [packages/references/src/adapters/github-pull-diff.ts](packages/references/src/adapters/github-pull-diff.ts)
- [packages/references/src/adapters/github-pulls.ts](packages/references/src/adapters/github-pulls.ts)
- [packages/references/src/adapters/github.ts](packages/references/src/adapters/github.ts)
- [packages/references/src/adapters/gitlab.ts](packages/references/src/adapters/gitlab.ts)
- [packages/references/src/adapters/linear.ts](packages/references/src/adapters/linear.ts)
- [packages/references/src/contract.ts](packages/references/src/contract.ts)
- [packages/references/src/fetch.ts](packages/references/src/fetch.ts)
- [packages/references/src/grammars/github.ts](packages/references/src/grammars/github.ts)
- [packages/references/src/grammars/gitlab.ts](packages/references/src/grammars/gitlab.ts)
- [packages/references/src/hosts.ts](packages/references/src/hosts.ts)
- [packages/references/src/index.ts](packages/references/src/index.ts)
- [packages/references/src/list-query.ts](packages/references/src/list-query.ts)
- [packages/references/src/registry.ts](packages/references/src/registry.ts)
- [packages/references/test/fetch.test.ts](packages/references/test/fetch.test.ts)
- [packages/references/test/hosts.test.ts](packages/references/test/hosts.test.ts)
- [packages/references/test/list.test.ts](packages/references/test/list.test.ts)
- [packages/references/test/origins.test.ts](packages/references/test/origins.test.ts)
- [packages/references/test/registry.test.ts](packages/references/test/registry.test.ts)
- [packages/server/storage.test.ts](packages/server/storage.test.ts)
- [packages/server/storage.ts](packages/server/storage.ts)
- [packages/shared/prompts-integration.test.ts](packages/shared/prompts-integration.test.ts)
- [packages/shared/prompts.test.ts](packages/shared/prompts.test.ts)
- [packages/shared/prompts.ts](packages/shared/prompts.ts)
- [packages/shared/storage.ts](packages/shared/storage.ts)
- [packages/ui/hooks/useSharing.ts](packages/ui/hooks/useSharing.ts)
- [packages/ui/utils/sharing.ts](packages/ui/utils/sharing.ts)

</details>



This page is a technical reference for key utility modules, shared packages, and helper layers across the Plannotator codebase. It covers markdown parsing and annotation export (`packages/ui/utils/parser.ts`), URL-based sharing and encryption (`packages/ui/utils/sharing.ts`), cross-platform browser launching (`packages/server/browser.ts`), on-disk plan storage and data-directory resolution (`packages/shared/storage.ts`), the prompt template engine (`packages/shared/prompts.ts`), and the read-side external references adapters for GitHub, GitLab, and Linear (`packages/references/`).

---

## 1. Parser Utilities

**File:** [packages/ui/utils/parser.ts]()

This module converts raw markdown strings into structured data objects for UI rendering and annotation anchoring, and serializes annotation state back into human-readable feedback text for agents.

### `parseMarkdownToBlocks`

`parseMarkdownToBlocks(markdown: string): Block[]` splits a markdown string into a linear array of `Block` objects [packages/ui/utils/parser.ts:101-101](). Frontmatter is extracted and stripped prior to parsing via `extractFrontmatter` [packages/ui/utils/parser.ts:102-102]().

**Supported Block Types:**
* **`heading`**: Triggered by lines starting with `#` (levels 1–6) [packages/ui/utils/parser.ts:136-148]().
* **`hr`**: Triggered by horizontal rules (`---`, `***`) [packages/ui/utils/parser.ts:151-161]().
* **`list-item`**: Triggered by `*`, `-`, or numbered lists (`N.`) [packages/ui/utils/parser.ts:164-200](). Each list item is flushed as its own block for precise annotation anchoring [packages/ui/utils/parser.ts:166-166]().
* **`blockquote`**: Triggered by `>` prefix [packages/ui/utils/parser.ts:203-214]().
* **`code`**: Fenced code blocks (` ``` `) with language extraction [packages/ui/utils/parser.ts:217-241]().
* **`table`**: Consecutive lines containing pipe characters (`|`) [packages/ui/utils/parser.ts:244-265]().
* **`paragraph`**: General text blocks separated by blank lines [packages/ui/utils/parser.ts:268-281]().
* **`html`**: HTML blocks matched by `HTML_BLOCK_TAGS` (e.g., `details`, `div`) [packages/ui/utils/parser.ts:78-92]().

### `exportAnnotations`

`exportAnnotations(blocks: Block[], annotations: Annotation[], globalAttachments?: ImageAttachment[]): string` serializes the active annotation set into a markdown feedback document sorted by block order and character offset.

**Diagram: Parser Data Flow**
```mermaid
flowchart "ParserDataFlow"
  "Raw Markdown String" --> "extractFrontmatter()"
  "extractFrontmatter()" --> "Frontmatter & Body"
  "Frontmatter & Body" --> "parseMarkdownToBlocks()"
  "parseMarkdownToBlocks()" --> "Block[] Array"
  "Block[] Array" --> "exportAnnotations()"
  "exportAnnotations()" --> "Feedback Markdown String"
```
Sources: [packages/ui/utils/parser.ts:17-281](), [packages/ui/types.ts:58-71]()

---

## 2. Sharing Utilities

**File:** [packages/ui/utils/sharing.ts]() / [packages/ui/hooks/useSharing.ts]()

Handles serializing plans and annotations into shareable URLs via URL fragment compression (`compress`/`decompress`) or encrypted short URLs backed by `apps/paste-service`.

### Key Functions and Formats
* **`SharePayload`**: Contains `{ p: string; a: ShareableAnnotation[]; g?: ShareableImage[]; d?: (string | null)[] }` [packages/ui/utils/sharing.ts:24-33]().
* **`toShareable` / `fromShareable`**: Converts full `Annotation[]` objects to compact tuple representations (`ShareableAnnotation`) and back [packages/ui/utils/sharing.ts:90-147]().
* **`generateShareUrl`**: Compresses payloads using `deflate-raw` and appends base64url-encoded data to the URL fragment [packages/ui/utils/sharing.ts:11-13](), [packages/ui/utils/sharing.ts:162-182]().
* **`createShortShareUrl`**: Encrypts payloads via zero-knowledge `@plannotator/core/crypto`, posts to the paste service, and returns a short link (`/p/:id#key=...`) [packages/ui/utils/sharing.ts:14-15](), [packages/ui/utils/sharing.ts:232-264]().

**Diagram: Sharing and Encryption Pipeline**
```mermaid
flowchart "SharingPipeline"
  "SharePayload" --> "toShareable()"
  "toShareable()" --> "compress()"
  "compress()" --> "generateShareUrl() [Hash URL]"
  "compress()" --> "encrypt() [Zero-Knowledge]"
  "encrypt()" --> "apps/paste-service [/api/paste]"
  "apps/paste-service [/api/paste]" --> "Short URL [/p/:id#key=...]"
```
Sources: [packages/ui/utils/sharing.ts:11-264](), [packages/ui/hooks/useSharing.ts:122-190]()

---

## 3. Browser Launching

**File:** [packages/server/browser.ts]()

Provides cross-platform URL launching logic used by local HTTP servers when opening review interfaces.

### `openBrowser`
`openBrowser(url: string, options?: { isRemote?: boolean; useGlimpse?: boolean }): Promise<boolean>` [packages/server/browser.ts:188-188]() dispatches browser launching based on the following precedence:
1. **VS Code IPC**: If `isRemote` is true, attempts discovery via `~/.plannotator/vscode-ipc.json` and issues a request to the local extension IPC server [packages/server/browser.ts:33-56]().
2. **Glimpse Native Window**: If `useGlimpse` is enabled, attempts launching via `glimpseui` [packages/server/browser.ts:127-186]().
3. **`PLANNOTATOR_BROWSER` / `BROWSER`**: Environmental override settings [packages/server/browser.ts:219-243]().
4. **Platform Defaults**: `open` on macOS, `cmd.exe /c start` on Windows/WSL, and `xdg-open` on Linux [packages/server/browser.ts:232-243]().

**Diagram: Browser Launch Dispatch**
```mermaid
flowchart "BrowserDispatch"
  "openBrowser(url)" --> "isRemote?"
  "isRemote?" -- "yes" --> "tryVscodeIpc()"
  "tryVscodeIpc()" -- "fail" --> "useGlimpse?"
  "isRemote?" -- "no" --> "useGlimpse?"
  "useGlimpse?" -- "yes" --> "openGlimpse()"
  "useGlimpse?" -- "fail" --> "Environment Variables"
  "openGlimpse()" -- "fail" --> "Environment Variables"
  "Environment Variables" --> "Platform Default (open / start / xdg-open)"
```
Sources: [packages/server/browser.ts:16-243]()

---

## 4. Storage and Data Directory Resolution

**Files:** [packages/server/storage.ts](), [packages/shared/storage.ts]()

Manages cross-platform local-first persistence for plans, versions, and drafts under the designated data directory (`~/.plannotator/`).

### Key Storage Modules
* **`getPlanDir`**: Resolves plan directories (supporting `~` expansion) and ensures path existence via `mkdirSync` [packages/shared/storage.ts:21-32]().
* **`generateSlug`**: Extracts the first markdown heading (`# Heading`) and suffixes it with the ISO date (`YYYY-MM-DD`) [packages/shared/storage.ts:37-54]().
* **`savePlan` / `saveAnnotations` / `saveFinalSnapshot`**: Writes raw plan contents, companion annotation files, and final decision snapshots (`-approved.md` / `-denied.md`) [packages/shared/storage.ts:60-101]().
* **`saveToHistory` / `listVersions`**: Maintains immutable version logs under `~/.plannotator/history/{project}/{slug}/` with automatic content deduplication [packages/shared/storage.ts:108-209]().

Sources: [packages/server/storage.ts:1-19](), [packages/shared/storage.ts:1-209]()

---

## 5. Prompts and Template Engine

**File:** [packages/shared/prompts.ts]()

Provides template resolution and prompt generation for agent interactions across all supported runtimes (Claude Code, OpenCode, Pi, Codex, Gemini CLI, etc.).

### Template Engine & Tool Mapping
* **`resolveTemplate`**: Replaces `{{variable}}` placeholders in prompt strings with values from a provided dictionary [packages/shared/prompts.ts:5-13]().
* **`getPlanToolName`**: Maps a `PromptRuntime` identifier to its corresponding agent submission tool (e.g., `ExitPlanMode` for Claude Code, `submit_plan` for OpenCode, `plannotator_submit_plan` for Pi) [packages/shared/prompts.ts:17-35]().
* **Prompt Composers**: Functions such as `getPlanDeniedPrompt`, `getPlanAnsweredPrompt`, `getReviewApprovedPrompt`, and `getConfiguredPrompt` load custom prompt overrides from `plannotator.config.json` with fallback defaults [packages/shared/prompts.ts:105-127]().

Sources: [packages/shared/prompts.ts:1-127](), [packages/shared/prompts.test.ts:39-172]()

---

## 6. External References Adapters

**File:** [@plannotator/references](packages/references/README.md)

The `@plannotator/references` package parses external URLs into typed references (`ExternalRef`) and resolves them against remote issue trackers using a uniform credential port [packages/references/README.md:1-7]().

### Package Modules
* **`contract.ts`**: Defines core types including `ExternalRef`, `ExternalRefFacts`, `ExternalRefState`, and `RefReadAdapter` [packages/references/README.md:14-16]().
* **`port.ts`**: Defines `ReferencePort` and `credentialFor` to fetch secure tokens per provider and host [packages/references/README.md:17]().
* **`grammars/`**: Pure URL matchers and canonicalizers for GitHub, GitLab, and Linear (`github.ts`, `gitlab.ts`, `linear.ts`) [packages/references/README.md:20]().
* **`adapters/`**: Resolution implementations for GitHub issues/pull requests (`github.ts`, `github-pulls.ts`, `github-pull-diff.ts`), GitLab (`gitlab.ts`), and Linear (`linear.ts`) [packages/references/README.md:21]().

**Diagram: External References Resolution Flow**
```mermaid
flowchart "ReferenceResolution"
  "External URL" --> "matchExternalRef() [grammars/]"
  "Canonical ExternalRef" --> "adapter.resolve(ref, port)"
  "adapter.resolve(ref, port)" --> "credentialFor() [port.ts]"
  "credentialFor() [port.ts]" --> "Provider API (GitHub / GitLab / Linear)"
  "Provider API (GitHub / GitLab / Linear)" --> "ResolveResult { ok, facts }"
```
Sources: [packages/references/README.md:1-96](), [packages/references/src/adapters/linear.ts:1-178](), [packages/references/src/adapters/github-pulls.ts:1-136]()

---

# Page: AI Runtime and Agent Jobs

# AI Runtime and Agent Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/marketing/src/content/docs/guides/ai-code-review.md](apps/marketing/src/content/docs/guides/ai-code-review.md)
- [apps/pi-extension/server/agent-jobs.ts](apps/pi-extension/server/agent-jobs.ts)
- [apps/pi-extension/server/ai-runtime.test.ts](apps/pi-extension/server/ai-runtime.test.ts)
- [apps/pi-extension/server/ai-runtime.ts](apps/pi-extension/server/ai-runtime.ts)
- [packages/ai/ai.test.ts](packages/ai/ai.test.ts)
- [packages/ai/endpoints.ts](packages/ai/endpoints.ts)
- [packages/ai/index.ts](packages/ai/index.ts)
- [packages/ai/package.json](packages/ai/package.json)
- [packages/ai/providers/claude-agent-sdk.ts](packages/ai/providers/claude-agent-sdk.ts)
- [packages/ai/providers/claude-setting-sources.test.ts](packages/ai/providers/claude-setting-sources.test.ts)
- [packages/ai/providers/model-discovery.test.ts](packages/ai/providers/model-discovery.test.ts)
- [packages/ai/providers/opencode-sdk.test.ts](packages/ai/providers/opencode-sdk.test.ts)
- [packages/ai/providers/opencode-sdk.ts](packages/ai/providers/opencode-sdk.ts)
- [packages/ai/types.ts](packages/ai/types.ts)
- [packages/core/review-prompt.ts](packages/core/review-prompt.ts)
- [packages/review-editor/components/AITab.tsx](packages/review-editor/components/AITab.tsx)
- [packages/review-editor/components/ReviewSidebar.tsx](packages/review-editor/components/ReviewSidebar.tsx)
- [packages/review-editor/components/guide/GuideEmptyState.tsx](packages/review-editor/components/guide/GuideEmptyState.tsx)
- [packages/review-editor/dock/panels/ReviewAgentJobDetailPanel.tsx](packages/review-editor/dock/panels/ReviewAgentJobDetailPanel.tsx)
- [packages/review-editor/hooks/useAIChat.newChat.test.tsx](packages/review-editor/hooks/useAIChat.newChat.test.tsx)
- [packages/server/agent-jobs.ts](packages/server/agent-jobs.ts)
- [packages/server/ai-disabled.test.ts](packages/server/ai-disabled.test.ts)
- [packages/server/ai-runtime.test.ts](packages/server/ai-runtime.test.ts)
- [packages/server/ai-runtime.ts](packages/server/ai-runtime.ts)
- [packages/server/claude-job-isolation.test.ts](packages/server/claude-job-isolation.test.ts)
- [packages/server/claude-review.ts](packages/server/claude-review.ts)
- [packages/server/codex-command-builders.test.ts](packages/server/codex-command-builders.test.ts)
- [packages/server/codex-review.ts](packages/server/codex-review.ts)
- [packages/server/guide/guide-review.test.ts](packages/server/guide/guide-review.test.ts)
- [packages/server/guide/guide-review.ts](packages/server/guide/guide-review.ts)
- [packages/server/marker-review.test.ts](packages/server/marker-review.test.ts)
- [packages/server/marker-review.ts](packages/server/marker-review.ts)
- [packages/server/review-ingestion.test.ts](packages/server/review-ingestion.test.ts)
- [packages/server/tour/tour-review.test.ts](packages/server/tour/tour-review.test.ts)
- [packages/server/tour/tour-review.ts](packages/server/tour/tour-review.ts)
- [packages/shared/data-dir.test.ts](packages/shared/data-dir.test.ts)
- [packages/shared/guide.ts](packages/shared/guide.ts)
- [packages/shared/improvement-hooks.test.ts](packages/shared/improvement-hooks.test.ts)
- [packages/shared/improvement-hooks.ts](packages/shared/improvement-hooks.ts)
- [packages/ui/aiProvider.test.ts](packages/ui/aiProvider.test.ts)
- [packages/ui/aiProviderConfigPersistence.test.tsx](packages/ui/aiProviderConfigPersistence.test.tsx)
- [packages/ui/components/AISettingsTab.tsx](packages/ui/components/AISettingsTab.tsx)
- [packages/ui/components/AgentsTab.tsx](packages/ui/components/AgentsTab.tsx)
- [packages/ui/components/ProviderIcons.tsx](packages/ui/components/ProviderIcons.tsx)
- [packages/ui/components/ai/DocumentAIChatPanel.tsx](packages/ui/components/ai/DocumentAIChatPanel.tsx)
- [packages/ui/components/ai/NewChatButton.dom.test.tsx](packages/ui/components/ai/NewChatButton.dom.test.tsx)
- [packages/ui/components/ai/NewChatButton.tsx](packages/ui/components/ai/NewChatButton.tsx)
- [packages/ui/hooks/useAIChat.newChat.test.tsx](packages/ui/hooks/useAIChat.newChat.test.tsx)
- [packages/ui/hooks/useAIChat.ts](packages/ui/hooks/useAIChat.ts)
- [packages/ui/hooks/useAIProviderActivation.ts](packages/ui/hooks/useAIProviderActivation.ts)
- [packages/ui/hooks/useAIProviderConfig.ts](packages/ui/hooks/useAIProviderConfig.ts)
- [packages/ui/hooks/useAgentJobs.ts](packages/ui/hooks/useAgentJobs.ts)
- [packages/ui/hooks/useAgentSettings.test.ts](packages/ui/hooks/useAgentSettings.test.ts)
- [packages/ui/hooks/useAgentSettings.ts](packages/ui/hooks/useAgentSettings.ts)

</details>



## Purpose and Scope
This page documents the architecture, implementation, and data flow of Plannotator's AI layer (`packages/ai`), the background agent job system (`packages/server/agent-jobs.ts`), AI code review pipelines (`claude-review`, `codex-review`, `marker-review`, `guide-review`), and their corresponding frontend UI components (`AgentsTab`, `AISettingsTab`, `useAIChat`). Plannotator uses an extensible provider model to bridge interactive natural language requests (inline chat, "Ask this session") with SDK-backed agent runtimes, while executing asynchronous background code reviews via isolated CLI subprocesses.

Sources: [packages/ai/ai.test.ts:1-28](), [packages/ai/types.ts:1-20]()

---

## 1. AI Provider Adapters and Session Management
Plannotator abstracts LLM interactions through the `AIProvider` and `AISession` interfaces defined in `packages/ai/types.ts`. The architecture supports multiple underlying runtimes without leaking host-specific primitives into the UI layer.

### Core Interfaces and Providers
* **Claude Agent SDK Provider**: Implemented in `packages/ai/providers/claude-agent-sdk.ts`, this adapter utilizes `@anthropic-ai/claude-agent-sdk` to spawn isolated query sessions, manage tool permissions (`DEFAULT_ALLOWED_TOOLS`), and resolve cloud targets like Amazon Bedrock or Google Vertex via `resolveSDKModel` [packages/ai/providers/claude-agent-sdk.ts:52-140]().
* **OpenCode SDK Provider**: Implemented in `packages/ai/providers/opencode-sdk.ts`, this adapter spins up an independent `opencode serve` instance on an OS-assigned free port (`port: 0`), creating client sessions via `@opencode-ai/sdk` with dedicated process lifecycle cleanup [packages/ai/providers/opencode-sdk.ts:50-169]().
* **Session Manager**: Coordinates active chat sessions, caching, history forking, and session disposal.

```mermaid
graph TD
    UI["ReviewSidebar / DocumentAIChatPanel"] -->|uses| Hook["useAIChat"]
    Hook -->|queries| Runtime["ai-runtime.ts"]
    Runtime -->|selects| Registry["ProviderRegistry"]
    Registry -->|creates| Claude["ClaudeAgentSDKProvider"]
    Registry -->|creates| OpenCode["OpenCodeProvider"]
    Claude -->|calls SDK| AnthropicSDK["@anthropic-ai/claude-agent-sdk"]
    OpenCode -->|spawns| OpenCodeCLI["opencode serve"]

    classDef default stroke:#333,fill:#fff;
```
*Diagram 1: Natural Language Space to Code Entity Mapping for AI Providers.*

Sources: [packages/ai/providers/claude-agent-sdk.ts:1-65](), [packages/ai/providers/opencode-sdk.ts:50-110]()

---

## 2. AI Runtime and HTTP Endpoints
The backend AI runtime (`packages/server/ai-runtime.ts` and `apps/pi-extension/server/ai-runtime.ts`) binds HTTP endpoints to session query streams. 

### Endpoints and Data Flow
`packages/ai/endpoints.ts` exposes standard paths (`AI_ENDPOINT_PATHS`) for session creation, streaming queries, permission resolutions, and health checks:
1. **POST `/api/ai/session`**: Initializes a conversation context (`AIContext`), returning a session handle.
2. **POST `/api/ai/query`**: Executes an asynchronous prompt stream, returning an SSE stream of `AIMessage` chunks (`text_delta`, `tool_use`, `permission_request`, `result`).
3. **POST `/api/ai/permission`**: Decides on an `AIPermissionRequestMessage` by forwarding user allow/deny choices to the active `AISession.respondToPermission()` method.

Sources: [packages/ai/ai.test.ts:10-13](), [packages/ai/types.ts:121-167]()

---

## 3. AI Code Review Jobs
Plannotator executes specialized background analysis jobs through dedicated review runners that orchestrate CLI subprocesses and parse structured outputs:

* **Claude Review (`claude-review.ts`)**: Spawns `claude` with JSON output schemas, strict isolation flags, tool allowlists/blocklists, and structured stream parsing [packages/server/claude-review.ts:1-30]().
* **Codex Review (`codex-review.ts`)**: Invokes `codex exec` with schema verification, reasoning effort configuration, and temporary output file redirection [packages/server/codex-review.ts:1-50]().
* **Marker Review (`marker-review.ts`)**: Handles marker-based engines (Cursor, Pi, OpenCode) using custom prompt formatting and nonce recovery (`makeMarkerNonce`, `reduceMarkerStream`) [packages/server/marker-review.ts:1-40]().
* **Guide & Tour Review (`guide-review.ts`, `tour-review.ts`)**: Orchestrates deep structural code walkthroughs or chapterized guides (`CodeGuideOutput`, `CodeTourOutput`) via LLM prompt composition and JSON schema validation [packages/server/guide/guide-review.ts:60-114](), [packages/server/tour/tour-review.ts:20-88]().

```mermaid
graph TD
    JobLauncher["AgentJobHandler / agent-jobs.ts"] -->|dispatches| ClaudeReview["claude-review.ts"]
    JobLauncher -->|dispatches| CodexReview["codex-review.ts"]
    JobLauncher -->|dispatches| MarkerReview["marker-review.ts"]
    JobLauncher -->|dispatches| GuideReview["guide-review.ts"]

    ClaudeReview -->|spawns| ClaudeCLI["claude cli"]
    CodexReview -->|spawns| CodexCLI["codex exec"]
    MarkerReview -->|spawns| CursorPiCLI["cursor / pi / opencode"]
    GuideReview -->|writes schema| SchemaFile["guide-schema.json"]

    classDef default stroke:#333,fill:#fff;
```
*Diagram 2: AI Code Review Job Routing from Server Handlers to Subprocess Engines.*

Sources: [packages/server/guide/guide-review.ts:60-114](), [packages/server/tour/tour-review.ts:20-88](), [packages/server/marker-review.ts:1-35]()

---

## 4. Agent Job Infrastructure and Server-Side Execution
Managed in `packages/server/agent-jobs.ts` (and its Node HTTP equivalent in `apps/pi-extension/server/agent-jobs.ts`), the background job subsystem handles asynchronous subprocess execution.

### Lifecycle Management
* **Job Spawning**: `AgentJobHandler` accepts launch requests, resolves paths via command path helpers (`planAgentJobSpawn`, `killWindowsProcessTree`), and constructs isolated environment contexts (`gitColorFreeEnvironment`, `askAiChildEnv`) [packages/server/agent-jobs.ts:10-150]().
* **State Broadcasting**: Jobs emit SSE events (`AgentJobEvent`) adhering to an append-only sequence or active stream, broadcasting heartbeats (`AGENT_HEARTBEAT_COMMENT`) to keep connections alive [packages/server/agent-jobs.ts:26-40]().
* **Server Session Guards**: Requests include stale-tab nonces (`checkServerSession`) to prevent cross-tab process management leaks [packages/server/agent-jobs.ts:41-43]().

Sources: [packages/server/agent-jobs.ts:1-161](), [apps/pi-extension/server/agent-jobs.ts:1-165]()

---

## 5. UI Integration: AgentsTab, AISettingsTab, and useAIChat
Frontend components in `packages/ui` and `packages/review-editor` render real-time AI states, configuration panels, and job controls.

* **`AgentsTab.tsx`**: Renders running background jobs, active capabilities, elapsed execution timers (`ElapsedTime`, `formatDuration`), and engine-specific launch forms (Claude, Codex, Cursor, OpenCode, Pi, Copilot) [packages/ui/components/AgentsTab.tsx:1-165]().
* **`AISettingsTab.tsx`**: Provides configuration controls for provider selection, model discovery catalogs, reasoning effort levels, and prompt defaults.
* **`useAIChat.ts`**: React hook managing chat message threads, streaming state (`isAIStreaming`), draft annotation synchronization (`draftAnnotationsToSend`), and pending permission approval cards (`PendingPermission`) [packages/ui/hooks/useAIChat.ts:1-90]().

Sources: [packages/ui/components/AgentsTab.tsx:1-165](), [packages/ui/hooks/useAIChat.ts:1-90]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/renovate.json](.github/renovate.json)
- [.github/workflows/dast.yml](.github/workflows/dast.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/inbox-claude-code.yml](.github/workflows/inbox-claude-code.yml)
- [.github/workflows/inbox-e2e.yml](.github/workflows/inbox-e2e.yml)
- [.github/workflows/inbox-pi.yml](.github/workflows/inbox-pi.yml)
- [.github/workflows/relay.yml](.github/workflows/relay.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [docs/agent-guides/project-and-development.md](docs/agent-guides/project-and-development.md)
- [scripts/ci-e2e-shard.test.ts](scripts/ci-e2e-shard.test.ts)
- [scripts/ci-e2e-shard.ts](scripts/ci-e2e-shard.ts)
- [tests/e2e/inbox-reply-draft-files.spec.ts](tests/e2e/inbox-reply-draft-files.spec.ts)
- [tests/e2e/shard-times.json](tests/e2e/shard-times.json)

</details>



This section covers everything needed to work on the Plannotator source code: building the monorepo from scratch, running tests, executing the CI/CD release pipeline, adhering to project conventions, and maintaining security postures. As a parent page, this section provides a high-level overview of development workflows and links to specialized child pages for deep dives. For end-user installation and runtime configuration, see [Getting Started](#2) and [Operations](#8).

---

## Repository at a Glance

Plannotator is a [Bun](https://bun.sh) workspaces monorepo. The root `package.json` and agent guides define the workspace layout across applications and shared packages [docs/agent-guides/project-and-development.md:7-65]().

**Monorepo Layout**

| Path | npm Package Name | Role |
|---|---|---|
| `apps/hook` | `@plannotator/hooks` | Claude Code hook binary, plan/review SPA, and Inbox window [docs/agent-guides/project-and-development.md:12-18]() |
| `apps/opencode-plugin` | `@plannotator/opencode` | OpenCode plugin (published to npm) [docs/agent-guides/project-and-development.md:19-25]() |
| `apps/pi-extension` | `@plannotator/pi-extension` | Pi coding agent extension [docs/agent-guides/project-and-development.md:18]() |
| `apps/dsh-plugin` | `@plannotator/dsh` | DeepSeek Harness plugin [docs/agent-guides/project-and-development.md:33-41]() |
| `packages/server` | `@plannotator/server` | Shared Bun HTTP server implementations and API endpoints [docs/agent-guides/project-and-development.md:9-10]() |
| `packages/ui` | *(private)* | Shared React UI components and seam patterns [docs/agent-guides/project-and-development.md:5-6]() |
| `packages/editor` | `@plannotator/editor` | Plan editor React application [docs/agent-guides/project-and-development.md:9-10]() |
| `packages/review-editor` | `@plannotator/review-editor` | Code review React application [docs/agent-guides/project-and-development.md:9-10]() |
| `packages/shared` | `@plannotator/shared` | Cross-runtime types, configuration, and utility logic [docs/agent-guides/project-and-development.md:9-10]() |

Sources: [docs/agent-guides/project-and-development.md:7-65]()

---

## Workspace Dependency Graph

The diagram below maps workspace identifiers to their package names and shows how shared packages and servers feed application entry points.

```mermaid
graph TD
  subgraph "Packages"
    shared["packages/shared\n@plannotator/shared"]
    ui["packages/ui\n(UI Components)"]
    editor["packages/editor\n@plannotator/editor"]
    review_editor["packages/review-editor\n@plannotator/review-editor"]
    server["packages/server\n@plannotator/server"]
  end

  subgraph "Applications"
    hook["apps/hook\n@plannotator/hooks"]
    opencode["apps/opencode-plugin\n@plannotator/opencode"]
    pi["apps/pi-extension\n@plannotator/pi-extension"]
    dsh["apps/dsh-plugin\n@plannotator/dsh"]
  end

  shared --> server
  server --> opencode
  server --> pi
  server --> dsh
  ui --> editor
  ui --> review_editor
  editor --> hook
  review_editor --> hook
  review_editor --> pi
  shared --> editor
  shared --> review_editor
```

Sources: [docs/agent-guides/project-and-development.md:7-65]()

---

## Sub-Topics in the Development Guide

### 6.1. Building from Source
Working locally requires cloning the repository, installing dependencies via `bun install`, executing application-specific build scripts, and vendoring assets where necessary (such as `apps/pi-extension/vendor.sh`) [.github/workflows/release.yml:76-81](). Developers can spin up local dev servers or run apps without a backend using static test harnesses.
- For details, see [Building from Source](#6.1).

### 6.2. Testing
Plannotator employs a comprehensive testing strategy comprising Bun unit tests, `happy-dom` component tests, and parallelized Playwright E2E test suites managed via sharding (`scripts/ci-e2e-shard.ts`) [.github/workflows/inbox-e2e.yml:26-27](). Test helpers, fixtures, agent CLI stubs, and specialized connector proofs (such as Pi and Claude Code mod proofs) ensure robust parity [.github/workflows/inbox-pi.yml:5-10]().
- For details, see [Testing](#6.2).

### 6.3. Release Process
CI/CD workflows defined in `.github/workflows/release.yml` govern tagged releases [.github/workflows/release.yml:1-6](). This pipeline handles cross-platform binary compilation via Bun (`bun build --compile`), runtime trust gates, npm package publication, checksum generation, and SLSA provenance attestations [.github/workflows/release.yml:136-158]().
- For details, see [Release Process](#6.3).

### 6.4. Contributing and Project Conventions
Contributors follow internal specifications and guidelines maintained in `docs/agent-guides/` and the `adr/` directory (covering design decisions, specs, and research). Monorepo automation utilizes `.agents/skills`, and code changes flow cleanly through standardized contribution workflows [docs/agent-guides/project-and-development.md:1-65]().
- For details, see [Contributing and Project Conventions](#6.4).

### 6.5. Security Practices
Security is enforced through automated scanning tools including Gitleaks, Semgrep, Trivy, and Grype [.github/workflows/security.yml:1-35](). Dynamic Application Security Testing (DAST) workflows via ZAP, loopback binding restrictions, origin/host guards, iframe sandboxing, and attachment sniffing protect users against runtime vulnerabilities [.github/workflows/dast.yml:1-22]().
- For details, see [Security Practices](#6.5).

Sources: [.github/workflows/release.yml:1-158](), [.github/workflows/inbox-e2e.yml:1-27](), [.github/workflows/inbox-pi.yml:1-10](), [.github/workflows/security.yml:1-35](), [.github/workflows/dast.yml:1-22](), [docs/agent-guides/project-and-development.md:1-65]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [apps/copilot/plugin.json](apps/copilot/plugin.json)
- [apps/dsh-plugin/package.json](apps/dsh-plugin/package.json)
- [apps/guides-show/package.json](apps/guides-show/package.json)
- [apps/hook/.claude-plugin/plugin.json](apps/hook/.claude-plugin/plugin.json)
- [apps/hook/package.json](apps/hook/package.json)
- [apps/inbox/package.json](apps/inbox/package.json)
- [apps/marketing/package.json](apps/marketing/package.json)
- [apps/opencode-plugin/package.json](apps/opencode-plugin/package.json)
- [apps/paste-service/package.json](apps/paste-service/package.json)
- [apps/pi-extension/package.json](apps/pi-extension/package.json)
- [apps/pi-extension/server/reference.ts](apps/pi-extension/server/reference.ts)
- [apps/pi-extension/server/serverAnnotate.ts](apps/pi-extension/server/serverAnnotate.ts)
- [apps/pi-extension/server/serverPlan.ts](apps/pi-extension/server/serverPlan.ts)
- [apps/pi-extension/server/serverReview.ts](apps/pi-extension/server/serverReview.ts)
- [apps/pi-extension/vendor.sh](apps/pi-extension/vendor.sh)
- [apps/portal/package.json](apps/portal/package.json)
- [apps/relay/package.json](apps/relay/package.json)
- [apps/review/package.json](apps/review/package.json)
- [apps/telemetry/package.json](apps/telemetry/package.json)
- [apps/waitlist-service/package.json](apps/waitlist-service/package.json)
- [openpackage.yml](openpackage.yml)
- [package.json](package.json)
- [packages/review-editor/App.tsx](packages/review-editor/App.tsx)
- [packages/review-editor/package.json](packages/review-editor/package.json)
- [packages/server/annotate.ts](packages/server/annotate.ts)
- [packages/server/index.ts](packages/server/index.ts)
- [packages/server/package.json](packages/server/package.json)
- [packages/server/reference-handlers.ts](packages/server/reference-handlers.ts)
- [packages/server/review.ts](packages/server/review.ts)
- [packages/shared/package.json](packages/shared/package.json)

</details>



This page covers cloning the repository, installing dependencies, running the dev servers, per-app build scripts, asset vendoring into extensions via `vendor.sh`, and local development without a backend using Vite mock handlers.

For context on how the workspaces relate to each other architecturally, see [Monorepo Structure](#3.2). For CI/CD and release packaging, see [Release Process](#6.3).

---

## Prerequisites

The entire build toolchain is driven by **Bun**. No Node.js or npm is required for standard builds, though `tsc` is used for type-checking.

| Requirement | Minimum version |
|---|---|
| Bun | `>= 1.4.4` |
| Git | any recent version |

All workspace `package.json` files declare required engine versions or peer expectations, managed centrally by Bun workspaces.

Sources: [apps/opencode-plugin/package.json:56-58](), [package.json:23-50]()

---

## Cloning and Installing Dependencies

```sh
git clone https://github.com/backnotprop/plannotator.git
cd plannotator
bun install
```

`bun install` reads the root `package.json` workspaces glob configuration and links all `apps/*` and `packages/*` workspaces in a single pass.

Sources: [package.json:19-22](), [package.json:42-44]()

---

## Workspace Layout and Build Scripts

The monorepo contains multiple standalone application bundles and shared packages. Building requires executing scripts defined in the root `package.json` [package.json:23-50]().

**Root-level scripts:**

| Script | Command | Purpose |
|---|---|---|
| `build` | `bun run build:review && bun run build:hook && bun run build:opencode && bun run build:dsh` | Default distribution build |
| `build:hook` | `bun run --cwd apps/hook build` | Plan-review SPA → single HTML file |
| `build:review` | `bun run --cwd apps/review build` | Code-review SPA → single HTML file |
| `build:opencode` | `bun run --cwd apps/opencode-plugin build` | OpenCode npm plugin bundle |
| `build:pi` | `bun run build:review && bun run build:hook && bun run --cwd apps/pi-extension build` | Pi extension, vendored assets, and SPAs |
| `dev:hook` | `bun run --cwd apps/hook dev` | Dev server for hook SPA with mock API |
| `typecheck` | `bash apps/pi-extension/vendor.sh && tsc ...` | Run TypeScript compiler checks across all packages |

Sources: [package.json:23-50](), [apps/opencode-plugin/package.json:43-48](), [apps/pi-extension/package.json:64-67]()

---

## Build Dependency Graph and Asset Vendoring

Extensions like `apps/opencode-plugin` and `apps/pi-extension` embed pre-built SPA bundles (`plannotator.html`, `review-editor.html`) and diagram engines into their package distribution directory before compilation. 

The following diagram maps the monorepo build pipeline from shared packages to downstream extension bundling and asset copying:

```mermaid
flowchart TD
    pkgShared["packages/shared"]
    pkgUI["packages/ui"]
    pkgServer["packages/server"]
    
    subgraph "SPA_Builds[SPA Builds]"
        appHook["apps/hook\n(build:hook)"]
        appReview["apps/review\n(build:review)"]
    end

    subgraph "Extension_Bundling[Extension Bundling]"
        opencodePlugin["apps/opencode-plugin\n(build:opencode)"]
        piExtension["apps/pi-extension\n(build:pi)"]
    end

    pkgShared --> pkgUI
    pkgShared --> pkgServer
    pkgUI --> appHook
    pkgServer --> appHook
    pkgUI --> appReview
    pkgServer --> appReview

    appHook -->|"Copies index.html"| opencodePlugin
    appReview -->|"Copies review-editor.html"| opencodePlugin
    appHook -->|"Copies index.html & vendoring via vendor.sh"| piExtension
    appReview -->|"Copies review.html"| piExtension
```

Sources: [package.json:28-36](), [apps/opencode-plugin/package.json:43-44](), [apps/pi-extension/package.json:65-66]()

---

## Local Development Without a Backend (`devMockApi`)

When running development servers via `bun run dev:hook`, the Vite dev server leverages a mock API plugin (`devMockApi`) defined in the application workspace to intercept HTTP endpoints (`/api/*`) normally supplied by `@plannotator/server`.

The flow between the browser SPA and the local development mock runtime is illustrated below:

```mermaid
flowchart LR
    subgraph "Browser_SPA[Browser SPA]"
        fetchReq["fetch('/api/plan')"]
    end

    subgraph "Vite_Dev_Server[Vite Dev Server]"
        mockPlugin["devMockApi\n(apps/hook/dev-mock-api.ts)"]
        fixtureData["PLAN_V1_DEFAULT\nPLAN_V2_DEFAULT"]
    end

    fetchReq --> mockPlugin
    mockPlugin -->|"returns mock plan payload"| fixtureData
```

### Mock Data and Diff Stress Testing
- **Endpoints Intercepted:** `GET /api/plan`, `GET /api/plan/versions`, `GET /api/plan/version?v=N`, and `POST /api/plan/vscode-diff`.
- **Diff Stress Testing:** Setting `VITE_DIFF_DEMO=1 bun run dev:hook` instructs the mock layer to serve a 20-case stress test plan instead of the standard implementation plan.

Sources: [apps/hook/dev-mock-api.ts:1-205](), [package.json:24]()

---

## Running Development Servers

To run individual application development servers:

```sh
# Plan review SPA with mock backend (port 3000)
bun run dev:hook

# Share portal (port 3001)
bun run dev:portal

# Code review SPA
bun run dev:review
```

Sources: [package.json:23-28]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/renovate.json](.github/renovate.json)
- [.github/workflows/dast.yml](.github/workflows/dast.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/inbox-claude-code.yml](.github/workflows/inbox-claude-code.yml)
- [.github/workflows/inbox-e2e.yml](.github/workflows/inbox-e2e.yml)
- [.github/workflows/inbox-pi.yml](.github/workflows/inbox-pi.yml)
- [.github/workflows/relay.yml](.github/workflows/relay.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [docs/agent-guides/project-and-development.md](docs/agent-guides/project-and-development.md)
- [packages/inbox/actionChecklist.test.tsx](packages/inbox/actionChecklist.test.tsx)
- [packages/inbox/components/ActionChecklist.tsx](packages/inbox/components/ActionChecklist.tsx)
- [packages/inbox/components/ReplyAnswers.tsx](packages/inbox/components/ReplyAnswers.tsx)
- [packages/inbox/components/RowAgents.tsx](packages/inbox/components/RowAgents.tsx)
- [packages/inbox/components/RowBadge.tsx](packages/inbox/components/RowBadge.tsx)
- [packages/inbox/components/Settings.tsx](packages/inbox/components/Settings.tsx)
- [packages/inbox/components/TagPicker.tsx](packages/inbox/components/TagPicker.tsx)
- [packages/inbox/components/Undelivered.tsx](packages/inbox/components/Undelivered.tsx)
- [packages/inbox/phoneList.test.tsx](packages/inbox/phoneList.test.tsx)
- [packages/inbox/projectList.test.tsx](packages/inbox/projectList.test.tsx)
- [packages/inbox/rowAgents.test.tsx](packages/inbox/rowAgents.test.tsx)
- [packages/inbox/rowBadges.test.tsx](packages/inbox/rowBadges.test.tsx)
- [packages/inbox/settingsRoute.ts](packages/inbox/settingsRoute.ts)
- [packages/inbox/settingsSections.test.tsx](packages/inbox/settingsSections.test.tsx)
- [packages/inbox/undelivered.test.tsx](packages/inbox/undelivered.test.tsx)
- [packages/server/inbox-updates-checks-off.test.ts](packages/server/inbox-updates-checks-off.test.ts)
- [packages/server/update-lifecycle.model.test.ts](packages/server/update-lifecycle.model.test.ts)
- [packages/shared/update-check-notes.test.ts](packages/shared/update-check-notes.test.ts)
- [scripts/ci-e2e-shard.test.ts](scripts/ci-e2e-shard.test.ts)
- [scripts/ci-e2e-shard.ts](scripts/ci-e2e-shard.ts)
- [spec/README.md](spec/README.md)
- [spec/show-trace.ts](spec/show-trace.ts)
- [spec/simulate.sh](spec/simulate.sh)
- [spec/update-lifecycle.qnt](spec/update-lifecycle.qnt)
- [tests/e2e/inbox-reply-draft-files.spec.ts](tests/e2e/inbox-reply-draft-files.spec.ts)
- [tests/e2e/inbox-row-badges.spec.ts](tests/e2e/inbox-row-badges.spec.ts)
- [tests/e2e/inbox-row-lead.spec.ts](tests/e2e/inbox-row-lead.spec.ts)
- [tests/e2e/inbox-settings.spec.ts](tests/e2e/inbox-settings.spec.ts)
- [tests/e2e/inbox-undelivered.spec.ts](tests/e2e/inbox-undelivered.spec.ts)
- [tests/e2e/inbox.spec.ts](tests/e2e/inbox.spec.ts)
- [tests/e2e/shard-times.json](tests/e2e/shard-times.json)

</details>



This page documents the testing approach for Plannotator. The project utilizes Bun unit tests, happy-dom component tests, parallel Playwright E2E suites with custom sharding, agent CLI stubs, manual verification scripts in `tests/manual/`, devcontainer/SSH remote testing infrastructure, and formal model-based verification via Quint specifications in `spec/`.

Sources: [.github/workflows/release.yml:62-91](), [docs/agent-guides/project-and-development.md:1-65](), [tests/e2e/inbox.spec.ts:1-45]()

---

## Bun Unit Tests and happy-dom Component Tests

Automated unit and component tests are executed using the Bun test runner (`bun test`). Component tests leverage `happy-dom` to provide a headless browser-like DOM environment (`DOM_TESTS=1`).

### Execution
```bash
bun test                          # Run all unit tests
DOM_TESTS=1 bun test <file>       # Run DOM-gated tests (happy-dom)
```

### Key Test Suites
- **`packages/inbox/settingsSections.test.tsx`**: Proves section-based settings navigation, deep linking, sidebar persistence, and pairing flows under happy-dom. [packages/inbox/settingsSections.test.tsx:1-21]()
- **`packages/inbox/rowAgents.test.tsx`**: Validates participant badge aggregation, agent host tiles, and responsive row layouts. [packages/inbox/rowAgents.test.tsx:1-23]()
- **`useFileBrowser.test.tsx`**: Validates file tree management and live watcher synchronization. [packages/ui/hooks/useFileBrowser.test.tsx:132-163]()

Sources: [packages/inbox/settingsSections.test.tsx:1-30](), [packages/inbox/rowAgents.test.tsx:1-25]()

---

## Playwright E2E Suites and Sharding

End-to-end tests drive real compiled binaries (`.local/plannotator`) inside headless Chromium or WebKit via Playwright (`tests/e2e/`).

### Sharding Architecture (`ci-e2e-shard`)
To optimize CI feedback cycles, E2E suites are split into parallel shards using measured execution times stored in `tests/e2e/shard-times.json` and orchestrated by `scripts/ci-e2e-shard.ts`.

Title: Playwright E2E Sharding Data Flow
```mermaid
graph TD
    subgraph "CIWorkflow" [".github/workflows/inbox-e2e.yml"]
        ShardScript["scripts/ci-e2e-shard.ts"]
        ShardTimes["tests/e2e/shard-times.json"]
    end

    subgraph "PlaywrightRuntime" ["Playwright Execution"]
        SpecFiles["tests/e2e/inbox.spec.ts<br/>tests/e2e/inbox-settings.spec.ts<br/>tests/e2e/inbox-row-badges.spec.ts"]
        Binary["compiled binary<br/>.local/plannotator"]
        Sim["SimAgent<br/>scripts/inbox-sim.ts"]
    end

    ShardScript -- "Reads measured times" --> ShardTimes
    ShardScript -- "Distributes specs across shards" --> SpecFiles
    SpecFiles -- "Drives browser against" --> Binary
    Binary -- "Communicates with" --> Sim
```

Sources: [.github/workflows/inbox-e2e.yml:1-35](), [tests/e2e/inbox.spec.ts:1-30](), [tests/e2e/inbox-row-badges.spec.ts:1-40]()

Sources: [.github/workflows/inbox-e2e.yml:1-30](), [tests/e2e/inbox.spec.ts:1-40]()

---

## Test Helpers, Fixtures, and Agent CLI Stubs

Plannotator relies on specialized test helpers and simulation harnesses to mock agent behavior without relying on external cloud LLM APIs:
- **`scripts/inbox-sim.ts`**: Simulates multiple concurrent coding agents (Claude Code, OpenCode, Pi, DeepSeek Harness) writing messages and calling MCP tools against a running instance. [tests/e2e/inbox.spec.ts:25-40]()
- **`tests/e2e/fake-tailscale.ts`**: Mocks the `tailscale` CLI interface locally for settings and device pairing E2E tests. [tests/e2e/fake-tailscale.ts:1-30]()
- **Fixture Libraries**: Reusable payloads like `FIXV1_LOCAL` in `packages/core/guide-format-fixtures.ts` test guided review rendering. [tests/e2e/inbox-row-badges.spec.ts:38-42]()

Sources: [tests/e2e/inbox.spec.ts:20-45](), [tests/e2e/fake-tailscale.ts:1-30]()

---

## Manual Scripts (`tests/manual/`)

Developers can run local shell scripts to exercise integration flows interactively:
- **`tests/manual/local/test-hook.sh`**: Builds the plan review hook server and pipes complex multi-block sample payloads. [docs/agent-guides/project-and-development.md:10-20]()
- **`tests/manual/local/test-opencode-review.sh`**: Initializes a scratch git repo and launches OpenCode integration flows.
- **`tests/manual/local/test-codex-plan-review-e2e.sh`**: Exercises the Codex Stop-hook flow in an isolated temporary `HOME`. [docs/agent-guides/project-and-development.md:30-45]()

Sources: [docs/agent-guides/project-and-development.md:1-50]()

---

## Devcontainer, SSH Testing, and Remote Detection

Plannotator verifies remote execution contexts (such as SSH connections or Devcontainers) by inspecting environment variables like `SSH_TTY` and `SSH_CONNECTION` in `apps/hook/server/index.ts`. When running remotely, Plannotator binds to a fixed port and instructs the user to set up port forwarding rather than attempting to launch a desktop browser directly.

Sources: [tests/README.md:80-100]()

---

## Formal Model-Based Testing (`spec/`)

Complex subsystem state machines—such as the update and "What's new" release lifecycle—are formally specified in Quint (`spec/update-lifecycle.qnt`) and tested via model-based property tests in `packages/server/update-lifecycle.model.test.ts` using `fast-check`.

Title: Model-Based Update Lifecycle Testing Data Flow
```mermaid
graph TD
    subgraph "FormalModel" ["spec/update-lifecycle.qnt"]
        QuintModel["Quint State Machine<br/>(Phase, Locks, Releases)"]
    end

    subgraph "PropertyTest" ["packages/server/update-lifecycle.model.test.ts"]
        FastCheck["fast-check command sequence"]
        ModelTest["model-based test runner"]
    end

    subgraph "RealCode" ["packages/server/ and packages/shared/"]
        UpdateCheck["update-check.ts"]
        AutoUpdate["auto-update.ts"]
        InboxUpdates["inbox-updates.ts"]
    end

    QuintModel -. "Mirrors state rules" .-> ModelTest
    FastCheck -- "Drives actions on" --> ModelTest
    ModelTest -- "Asserts parity with" --> UpdateCheck
    ModelTest -- "Asserts safety properties on" --> AutoUpdate
    ModelTest -- "Validates UI state in" --> InboxUpdates
```

Sources: [packages/server/update-lifecycle.model.test.ts:1-68](), [spec/update-lifecycle.qnt:1-20]()

Sources: [packages/server/update-lifecycle.model.test.ts:1-60](), [spec/update-lifecycle.qnt:1-25]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/release/SKILL.md](.agents/skills/release/SKILL.md)
- [.github/renovate.json](.github/renovate.json)
- [.github/workflows/dast.yml](.github/workflows/dast.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/inbox-claude-code.yml](.github/workflows/inbox-claude-code.yml)
- [.github/workflows/inbox-e2e.yml](.github/workflows/inbox-e2e.yml)
- [.github/workflows/inbox-pi.yml](.github/workflows/inbox-pi.yml)
- [.github/workflows/relay.yml](.github/workflows/relay.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [docs/agent-guides/project-and-development.md](docs/agent-guides/project-and-development.md)
- [scripts/check-release-version.mjs](scripts/check-release-version.mjs)
- [scripts/check-release-version.test.ts](scripts/check-release-version.test.ts)
- [scripts/check-sibling-deps.test.ts](scripts/check-sibling-deps.test.ts)
- [scripts/check-sibling-deps.ts](scripts/check-sibling-deps.ts)
- [scripts/ci-e2e-shard.test.ts](scripts/ci-e2e-shard.test.ts)
- [scripts/ci-e2e-shard.ts](scripts/ci-e2e-shard.ts)
- [scripts/release-security/grype-policy.mjs](scripts/release-security/grype-policy.mjs)
- [scripts/release-security/grype-policy.test.mjs](scripts/release-security/grype-policy.test.mjs)
- [scripts/release-security/grype.yaml](scripts/release-security/grype.yaml)
- [scripts/release-security/release-evidence.mjs](scripts/release-security/release-evidence.mjs)
- [scripts/release-security/release-evidence.test.mjs](scripts/release-security/release-evidence.test.mjs)
- [scripts/release-security/run-release-security.sh](scripts/release-security/run-release-security.sh)
- [tests/e2e/inbox-reply-draft-files.spec.ts](tests/e2e/inbox-reply-draft-files.spec.ts)
- [tests/e2e/shard-times.json](tests/e2e/shard-times.json)
- [tests/helpers/published-packages.ts](tests/helpers/published-packages.ts)
- [tests/published-package-floors.test.ts](tests/published-package-floors.test.ts)
- [tests/release-gate-subjects.test.ts](tests/release-gate-subjects.test.ts)

</details>



This page covers the automated CI/CD pipeline that builds, packages, and distributes Plannotator binaries, npm packages, and cloud services. It is driven primarily by [.github/workflows/release.yml](.github/workflows/release.yml:1-158)() for tagged releases and [.github/workflows/deploy.yml](.github/workflows/deploy.yml:1-160)() for web services. For information about how installed binaries execute at runtime, see [7.2](). For instructions on installer scripts, see [2.1]().

---

## Trigger Conditions and Release Eligibility

The release workflow activates under three primary triggers:
1. **Push of a `v*` tag**: Full release pipeline, binary upload, SLSA attestation, and npm publication.
2. **Pull request against `main`**: Dry-run / build validation tier (requires the `ci:full` label for heavy jobs).
3. **Workflow Dispatch**: Manual verification or forced execution with configurable `dry-run` inputs.

Before any build or publish occurs, tagged releases must pass a strict `release-eligibility` check [.github/workflows/release.yml:34-59](). This job ensures that the release commit already resides in `main` via ancestry checks and validates that version strings across package manifests match the git tag using `scripts/check-release-version.mjs` [.github/workflows/release.yml:45-58]().

**Trigger flow and eligibility verification**

```mermaid
flowchart TD
    trigger["Workflow Trigger
    - Push v* tag
    - PR to main
    - Workflow Dispatch"] --> eligibility

    eligibility["job: release-eligibility
    - Checks git ancestry on main
    - Runs scripts/check-release-version.mjs"]
    
    eligibility -->|Passed| test["job: test
    - Bun install & Typecheck
    - Vendor Pi extension copies"]
    
    eligibility -->|Failed| abort["Abort Workflow"]

    Sources: [.github/workflows/release.yml:3-60]()
```

Sources: [.github/workflows/release.yml:3-60](), [.github/workflows/release.yml:34-59]()

---

## Jobs Overview and Pipeline Architecture

The release workflow orchestrates its lifecycle across several isolated jobs, ensuring that permissions (like OIDC token generation) are strictly gated.

**Pipeline job execution graph**

```mermaid
flowchart TD
    eligibility["release-eligibility"] --> test["test"]
    test --> build["build (Cross-compile binaries & UI)"]
    build --> smoke["smoke-binaries (CLI & Server check)"]
    build --> npm["npm-publish (Pack & Publish SDKs)"]
    smoke --> release["release (GitHub Release & Assets)"]
    release --> attest["attest (SLSA Provenance via OIDC)"]

    Sources: [.github/workflows/release.yml:30-260]()
```

Sources: [.github/workflows/release.yml:30-260]()

---

## Cross-Platform Bun Binary Compilation

The `build` job compiles standalone single-file binaries for both the main `plannotator` CLI (`apps/hook/server/index.ts`) and the short-url paste service (`apps/paste-service/targets/bun.ts`) using Bun's native compilation capability [.github/workflows/release.yml:92-158]().

### Compilation Flags and Targets
Binaries are compiled with `--compile --no-compile-autoload-bunfig`, injecting build-time identifiers via `--define`:
- `__CLI_VERSION__`: Sourced dynamically from `package.json` [.github/workflows/release.yml:138-141]().
- `__PLANNOTATOR_RELEASE__`: Set to `true` to enable production trust gates and asset bundling [.github/workflows/release.yml:141-141]().

Linux x64 targets use the `bun-linux-x64-baseline` target to ensure compatibility with pre-AVX2 hardware via CPUID-dispatched SIMD [_github/workflows/release.yml:148-155]().

**Binary targets compilation matrix**

```mermaid
flowchart LR
    subgraph CLI ["Main CLI apps/hook/server/index.ts"]
        da["bun-darwin-arm64"]
        dx["bun-darwin-x64"]
        lx["bun-linux-x64-baseline"]
        la["bun-linux-arm64"]
        wx["bun-win32-x64"]
        wa["bun-win32-arm64"]
    end

    subgraph PASTE ["Paste Service apps/paste-service/targets/bun.ts"]
        pda["bun-darwin-arm64"]
        pdx["bun-darwin-x64"]
        plx["bun-linux-x64-baseline"]
        pla["bun-linux-arm64"]
        pwx["bun-win32-x64"]
        pwa["bun-win32-arm64"]
    end
```

Sources: [.github/workflows/release.yml:92-158]()

### Checksums and Sidecars
Immediately following compilation for each native target, a SHA-256 sidecar checksum file is generated using `sha256sum` [.github/workflows/release.yml:142-156](). These `.sha256` files are verified by installation scripts prior to binary deployment.

Sources: [.github/workflows/release.yml:92-158]()

---

### Supply Chain Security, SLSA & Release Evidence

Plannotator uses an evidence pipeline and strict token isolation to secure its release supply chain:
- **Permission Isolation**: The `build` job explicitly excludes `id-token` and `attestations` permissions [.github/workflows/release.yml:105-107](). OIDC token minting is restricted solely to the `attest` job which executes only on verified tag pushes.
- **Release Evidence**: Scripts such as `scripts/release-security/release-evidence.mjs` validate package closure over production dependencies, workspace locks, and SBOM sentinels [scripts/release-security/release-evidence.mjs:1-51]().

Sources: [.github/workflows/release.yml:105-107](), [scripts/release-security/release-evidence.mjs:1-51]()

---

## Deploy Workflow Targets (`deploy.yml`)

While `release.yml` handles CLI binaries and npm packages, [.github/workflows/deploy.yml](.github/workflows/deploy.yml:1-160)() manages the deployment of server-side apps and auxiliary services. It runs automatically upon completion of the `Test` workflow on pushes to `main`, or manually via workflow dispatch [.github/workflows/deploy.yml:3-27]().

**Deploy target detection and execution**

```mermaid
flowchart TD
    push["Push to main / Test workflow success"] --> detect["job: detect-changes
    - Compares git diff against last successful test SHA
    - Evaluates changed paths"]
    
    detect -->|marketing changed| dm["deploy-marketing"]
    detect -->|portal changed| dp["deploy-portal"]
    detect -->|paste changed| dps["deploy-paste-service"]
    detect -->|waitlist changed| dw["deploy-waitlist-service"]

    Sources: [.github/workflows/deploy.yml:32-160]()
```

Sources: [.github/workflows/deploy.yml:32-160]()

---

## Dry Runs and Local Release Automation

PR dry runs execute the core test and build steps without minting tokens or publishing artifacts. For maintainers preparing releases locally, the automated agent skill defined in [.agents/skills/release/SKILL.md](.agents/skills/release/SKILL.md:1-122)() governs the standard release procedure:
1. **Draft Release Notes**: Compiles git commits, merged PRs, and credits all contributors (PR authors, issue reporters, commenters) [.agents/skills/release/SKILL.md:14-115]().
2. **Version Bump**: Updates version strings across the 9 required package manifests validated by `scripts/check-release-version.mjs` [.agents/skills/release/SKILL.md:118-122]().
3. **Build & Tag**: Validates dependency order compilation before pushing the version tag to initiate [.github/workflows/release.yml](.github/workflows/release.yml:1-158)().

Sources: [.agents/skills/release/SKILL.md:1-122](), [.github/workflows/release.yml:1-158]()

---

# Page: Contributing and Project Conventions

# Contributing and Project Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/release/SKILL.md](.agents/skills/release/SKILL.md)
- [.github/renovate.json](.github/renovate.json)
- [.github/workflows/dast.yml](.github/workflows/dast.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/inbox-claude-code.yml](.github/workflows/inbox-claude-code.yml)
- [.github/workflows/inbox-e2e.yml](.github/workflows/inbox-e2e.yml)
- [.github/workflows/inbox-pi.yml](.github/workflows/inbox-pi.yml)
- [.github/workflows/relay.yml](.github/workflows/relay.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [CLAUDE.md](CLAUDE.md)
- [adr/implementation/inbox-mobile.md](adr/implementation/inbox-mobile.md)
- [apps/hook/server/claude-mod-plan.ts](apps/hook/server/claude-mod-plan.ts)
- [apps/hook/server/inbox-link-command.ts](apps/hook/server/inbox-link-command.ts)
- [apps/hook/server/plan-history-root.test.ts](apps/hook/server/plan-history-root.test.ts)
- [docs/agent-guides/inbox-machines.md](docs/agent-guides/inbox-machines.md)
- [docs/agent-guides/project-and-development.md](docs/agent-guides/project-and-development.md)
- [packages/server/inbox-devices.test.ts](packages/server/inbox-devices.test.ts)
- [packages/server/inbox-devices.ts](packages/server/inbox-devices.ts)
- [packages/server/inbox-machines.test.ts](packages/server/inbox-machines.test.ts)
- [packages/server/inbox-machines.ts](packages/server/inbox-machines.ts)
- [packages/server/inbox-outbox.test.ts](packages/server/inbox-outbox.test.ts)
- [packages/server/inbox-outbox.ts](packages/server/inbox-outbox.ts)
- [packages/server/storage.test.ts](packages/server/storage.test.ts)
- [packages/server/storage.ts](packages/server/storage.ts)
- [packages/shared/storage.ts](packages/shared/storage.ts)
- [packages/ui/hooks/useSharing.ts](packages/ui/hooks/useSharing.ts)
- [packages/ui/utils/sharing.ts](packages/ui/utils/sharing.ts)
- [scripts/check-release-version.mjs](scripts/check-release-version.mjs)
- [scripts/check-release-version.test.ts](scripts/check-release-version.test.ts)
- [scripts/check-sibling-deps.test.ts](scripts/check-sibling-deps.test.ts)
- [scripts/check-sibling-deps.ts](scripts/check-sibling-deps.ts)
- [scripts/ci-e2e-shard.test.ts](scripts/ci-e2e-shard.test.ts)
- [scripts/ci-e2e-shard.ts](scripts/ci-e2e-shard.ts)
- [scripts/release-security/grype-policy.mjs](scripts/release-security/grype-policy.mjs)
- [scripts/release-security/grype-policy.test.mjs](scripts/release-security/grype-policy.test.mjs)
- [scripts/release-security/grype.yaml](scripts/release-security/grype.yaml)
- [scripts/release-security/release-evidence.mjs](scripts/release-security/release-evidence.mjs)
- [scripts/release-security/release-evidence.test.mjs](scripts/release-security/release-evidence.test.mjs)
- [scripts/release-security/run-release-security.sh](scripts/release-security/run-release-security.sh)
- [tests/e2e/inbox-reply-draft-files.spec.ts](tests/e2e/inbox-reply-draft-files.spec.ts)
- [tests/e2e/shard-times.json](tests/e2e/shard-times.json)
- [tests/helpers/published-packages.ts](tests/helpers/published-packages.ts)
- [tests/published-package-floors.test.ts](tests/published-package-floors.test.ts)
- [tests/release-gate-subjects.test.ts](tests/release-gate-subjects.test.ts)

</details>



This page provides technical guidance for contributors to the Plannotator project, covering project conventions, repository structure, workspace setup, architectural decision records (`adr/`), repository automation skills (`.agents/skills`), and how changes flow through the monorepo build pipeline.

Sources: `[CLAUDE.md:1-10]()`, `[docs/agent-guides/project-and-development.md:1-7]()`

---

## 1. Core Conventions and Guidance (`CLAUDE.md` and `docs/agent-guides/`)

Plannotator relies on strict contributor rules and structured guidance documents. The root `CLAUDE.md` serves as a high-level map (`[CLAUDE.md:5-6]`) that points to dedicated topic guides under `docs/agent-guides/` (`[CLAUDE.md:24-35]()`). 

Key hard rules enforced during development include:
- **UX Preservation**: Never compromise end-user experience for defensive engineering or extra confirmations (`[CLAUDE.md:9-10]()`).
- **Server Runtime Parity**: Dual server implementations (`packages/server/` and `apps/pi-extension/server/`) must remain synchronized, with shared logic isolated in `packages/shared/` (`[CLAUDE.md:11-12]()`).
- **Strict Build Order**: Building applications requires a specific order (`apps/review`, then `apps/hook`, then `apps/opencode-plugin`) to prevent stale assets from being copied (`[CLAUDE.md:12-13]()`).
- **Test Isolation**: Tests and automation scripts must run sandboxed under a temporary `PLANNOTATOR_DATA_DIR` and never touch production state or real browser binaries (`[CLAUDE.md:14-19]()`).

Sources: `[CLAUDE.md:1-39]()`, `[docs/agent-guides/project-and-development.md:1-5]()`

---

## 2. Monorepo Structure and Workspaces

Plannotator is structured as a Bun workspaces monorepo (`[package.json:19]()`). Applications reside in `apps/`, and shared packages reside in `packages/`.

| Path | Package Name | Purpose |
|:---|:---|:---|
| `apps/hook` | `@plannotator/hooks` | Claude Code integration, `ExitPlanMode` hook, and plan review SPA (`[apps/hook/package.json:2]`, `[CLAUDE.md:9-14]()`) |
| `apps/opencode-plugin` | `@plannotator/opencode` | OpenCode integration including the `submit_plan` tool (`[apps/opencode-plugin/package.json:2-5]()`) |
| `apps/pi-extension` | `@plannotator/pi-extension` | Pi coding agent extension with checklist progress (`[apps/pi-extension/package.json:2-5]()`) |
| `packages/server` | `@plannotator/server` | Bun-based HTTP server logic for plan, review, annotate, and inbox modes (`[packages/server/package.json:2-5]()`) |
| `packages/shared` | `@plannotator/shared` | Common TypeScript types, storage logic, and utilities (`[CLAUDE.md:39]()`) |
| `packages/ai` | `@plannotator/ai` | SDK wrappers and session management for AI providers (`[CLAUDE.md:39]()`) |
| `packages/ui` | `@plannotator/ui` | Shared React components and design tokens (`[CLAUDE.md:39]()`) |

Sources: `[package.json:19-35]()`, `[docs/agent-guides/project-and-development.md:7-65]()`

---

## 3. Monorepo Change Flow and Build Pipeline

Changes flow from shared packages through application compilation into agent-specific distribution targets. For example, `apps/pi-extension` utilizes a `vendor.sh` script to aggregate shared TypeScript modules into a `generated/` directory to satisfy the Pi agent's flat loading requirements (`[apps/pi-extension/package.json:38]`, `[CLAUDE.md:38]()`).

Title: Monorepo Change Flow & Build Pipeline
```mermaid
graph TD
    subgraph "Shared_Workspace"
        S1["packages/shared"]
        S2["packages/ai"]
        S3["packages/server"]
        S4["packages/ui"]
    end

    subgraph "App_Builds"
        A1["apps/hook"]
        A2["apps/review"]
    end

    subgraph "Integrations"
        I1["apps/opencode-plugin"]
        I2["apps/pi-extension"]
    end

    S1 --> S2
    S1 --> S3
    S4 --> A1
    S4 --> A2
    S3 --> A1
    
    A1 -- "bun run build:hook" --> D1["apps/hook/dist/index.html"]
    A2 -- "bun run build:review" --> D2["apps/review/dist/index.html"]
    
    D1 --> I1
    D2 --> I1
    D1 --> I2
    S1 -- "vendor.sh" --> I2
```
Sources: `[CLAUDE.md:11-12]()`, `[docs/agent-guides/project-and-development.md:11-65]()`, `[.github/workflows/release.yml:131-135]()`

---

## 4. Architectural Decision Records (`adr/`) and Specifications

Significant design choices, technical specs, and research notes are maintained as Architectural Decision Records within the `adr/` directory (e.g., `adr/implementation/inbox-mobile.md`). These documents capture wire contracts, transport protocols, and security boundaries before implementation begins.

Sources: `[adr/implementation/inbox-mobile.md:1-10]()`

---

## 5. Repository Automation via `.agents/skills`

Task automation and agent-driven procedures are encapsulated as skills within `.agents/skills`. For instance, the `release-plannotator` skill located at `.agents/skills/release/SKILL.md` governs the release lifecycle: drafting release notes with contributor attributions, bumping package versions across the monorepo, orchestrating build dependency order, and initiating release verification (`[.agents/skills/release/SKILL.md:1-12]()`).

Sources: `[.agents/skills/release/SKILL.md:1-25]()`

---

## 6. Implementation Mapping: Code to System

The following diagram bridges natural-language architecture concepts to their concrete code entities within `packages/server` and `packages/shared`.

Title: System-to-Code Mapping
```mermaid
graph LR
    subgraph "System Concepts"
        C1["Plan Review Server"]
        C2["Code Review Server"]
        C3["VCS Integration"]
        C4["Storage & Drafts"]
    end

    subgraph "Code Entities"
        E1["packages/server/index.ts"]
        E2["packages/server/review.ts"]
        E3["packages/server/vcs.ts"]
        E4["packages/shared/storage.ts"]
    end

    C1 --- E1
    C2 --- E2
    C3 --- E3
    C4 --- E4
```
Sources: `[packages/server/package.json:1-27]`, `[CLAUDE.md:24-35]()`, `[CLAUDE.md:39]()`

---

# Page: Security Practices

# Security Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/renovate.json](.github/renovate.json)
- [.github/workflows/dast.yml](.github/workflows/dast.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/inbox-claude-code.yml](.github/workflows/inbox-claude-code.yml)
- [.github/workflows/inbox-e2e.yml](.github/workflows/inbox-e2e.yml)
- [.github/workflows/inbox-pi.yml](.github/workflows/inbox-pi.yml)
- [.github/workflows/relay.yml](.github/workflows/relay.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [docs/agent-guides/inbox-phones-and-security.md](docs/agent-guides/inbox-phones-and-security.md)
- [docs/agent-guides/project-and-development.md](docs/agent-guides/project-and-development.md)
- [packages/core/html-embed.test.ts](packages/core/html-embed.test.ts)
- [packages/core/html-embed.ts](packages/core/html-embed.ts)
- [packages/server/inbox-embeds.test.ts](packages/server/inbox-embeds.test.ts)
- [packages/ui/components/AnnotationToolbar.selectionActions.test.tsx](packages/ui/components/AnnotationToolbar.selectionActions.test.tsx)
- [packages/ui/components/AnnotationToolbar.tsx](packages/ui/components/AnnotationToolbar.tsx)
- [packages/ui/components/html-embed/HtmlEmbedBlock.test.tsx](packages/ui/components/html-embed/HtmlEmbedBlock.test.tsx)
- [packages/ui/components/html-embed/HtmlEmbedBlock.tsx](packages/ui/components/html-embed/HtmlEmbedBlock.tsx)
- [packages/ui/components/html-viewer/HtmlViewer.tsx](packages/ui/components/html-viewer/HtmlViewer.tsx)
- [packages/ui/components/html-viewer/bridge-script.ts](packages/ui/components/html-viewer/bridge-script.ts)
- [packages/ui/components/html-viewer/htmlPinpointProtocol.test.tsx](packages/ui/components/html-viewer/htmlPinpointProtocol.test.tsx)
- [packages/ui/components/html-viewer/srcdoc.test.ts](packages/ui/components/html-viewer/srcdoc.test.ts)
- [packages/ui/components/html-viewer/useHtmlAnnotation.ts](packages/ui/components/html-viewer/useHtmlAnnotation.ts)
- [packages/ui/utils/richClipboard.test.ts](packages/ui/utils/richClipboard.test.ts)
- [packages/ui/utils/richClipboard.ts](packages/ui/utils/richClipboard.ts)
- [scripts/ci-e2e-shard.test.ts](scripts/ci-e2e-shard.test.ts)
- [scripts/ci-e2e-shard.ts](scripts/ci-e2e-shard.ts)
- [scripts/inbox-thread-parity.ts](scripts/inbox-thread-parity.ts)
- [tests/e2e/inbox-inline-html.spec.ts](tests/e2e/inbox-inline-html.spec.ts)
- [tests/e2e/inbox-reply-draft-files.spec.ts](tests/e2e/inbox-reply-draft-files.spec.ts)
- [tests/e2e/inbox-thread-parity-seed.ts](tests/e2e/inbox-thread-parity-seed.ts)
- [tests/e2e/inbox-thread-parity.config.ts](tests/e2e/inbox-thread-parity.config.ts)
- [tests/e2e/inbox-thread-parity.spec.ts](tests/e2e/inbox-thread-parity.spec.ts)
- [tests/e2e/shard-times.json](tests/e2e/shard-times.json)

</details>



## Purpose and Scope
This document details the security architecture, threat mitigations, and automated verification pipelines implemented across the `plannotator` monorepo. It covers static and dynamic code analysis tooling, network-layer controls (loopback binding and request guards), document attachment safety, iframe sandboxing policies for rendered content, and the cryptographic release attestation pipeline.

Sources: `docs/agent-guides/project-and-development.md`, `.github/workflows/release.yml`

---

## Static Analysis and Dependency Scanning
Plannotator enforces multi-layered automated scanning across pull requests and release pipelines to prevent regressions, secret leaks, and known vulnerabilities:
- **Secret Detection**: `Gitleaks` scans commits and working trees for accidentally committed tokens, keys, and credentials.
- **Static Application Security Testing (SAST)**: `Semgrep` runs custom and standard security rulesets across TypeScript, JavaScript, and configuration files.
- **Container & Binary Vulnerability Scanning**: `Trivy` inspects compiled artifacts and container definitions for known Common Vulnerabilities and Exposures (CVEs).
- **Dependency Audit**: `Grype` analyses software bill of materials (SBOM) and dependency trees for vulnerable third-party modules.

Sources: `.github/workflows/release.yml`, `.github/workflows/deploy.yml`

---

## Dynamic Application Security Testing (DAST)
Runtime behaviors and HTTP endpoints are validated via automated Dynamic Application Security Testing (DAST) workflows using OWASP ZAP. 

```mermaid
graph TD
    subcode ["Code Entity Space"]
    A[".github/workflows/dast.yml"] -->|Spins up| B["plannotator hook server"]
    B -->|Binds to| C["Loopback interface"]
    D["OWASP ZAP Container"] -->|HTTP requests| C
    C -->|Response payloads| D
    D -->|Security report| E["Workflow evaluation"]

    Sources: [.github/workflows/release.yml]
```

Sources: `.github/workflows/release.yml`, `.github/workflows/deploy.yml`

---

## Network Layer Security: Loopback Binding and Host/Origin Guards
To prevent Cross-Site Script Request Forgery (CSRF) and unauthorized local web traffic inspection, Plannotator local servers enforce strict binding policies and request validation.

- **Loopback Binding**: Local HTTP servers (plan, review, annotate, inbox) default exclusively to `127.0.0.1` or `[::1]`, ensuring exposure is restricted to the local machine unless explicitly overridden via remote/tailnet configurations.
- **Request Host Guards**: Incoming HTTP headers are validated against expected host lists. Requests bearing anomalous `Host`, `Origin`, or `Referer` headers not matching the loopback address or authorized tunnel domains are rejected.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    Incoming["Incoming HTTP Request"] --> CheckHost["packages/server/request-host-guard.ts"]
    CheckHost -->|Is Loopback / Trusted Origin?| Valid{Matches Guard?}
    Valid -->|Yes| Process["Dispatch to Server Handler"]
    Valid -->|No| Reject["HTTP 403 Forbidden / Guard Refusal"]

    Sources: [packages/ui/components/html-viewer/HtmlViewer.tsx:143-163]
```

Sources: `packages/ui/components/html-viewer/HtmlViewer.tsx:143-163`, `.github/workflows/release.yml`

---

## Document Security: Path Refusals, Sniffing, and Sanitization
When rendering user documents, local markdown, or arbitrary HTML assets, input payloads pass through strict sanitization pipelines.
- **Attachment Path Refusals**: File path lookups resolve against designated workspace roots. Attempts to traverse outside sandbox directories (e.g., via relative path traversal tokens like `../`) trigger immediate path refusals.
- **Content Sniffing Protection**: MIME types are explicitly validated, and responses enforce strict content-type sniffing protections.

Sources: `packages/ui/components/html-viewer/HtmlViewer.tsx:143-163`, `packages/ui/components/html-viewer/useHtmlAnnotation.ts:42-60`

---

## Rendering Isolation: Iframe Sandboxing
Arbitrary HTML documents and live applications rendered inside the viewer utilize strict iframe sandboxing policies to eliminate script-based privilege escalation or cookie theft.

The `HTML_VIEWER_SANDBOX` configuration string [packages/ui/components/html-viewer/HtmlViewer.tsx:149]() ensures that rendered frames operate under restricted permissions:

```typescript
export const HTML_VIEWER_SANDBOX = "allow-scripts allow-modals";
```

- **`allow-scripts`**: Permits execution of local widget scripts necessary for interactive element selection and annotation bindings.
- **`allow-modals`**: Permits alert, confirm, and prompt dialogs for local scripts [packages/ui/components/html-viewer/HtmlViewer.tsx:144]().
- **Absence of `allow-same-origin`**: The iframe is deliberately isolated to an **opaque origin**, preventing scripts running inside the viewer from reading cookies, localStorage, or interacting with the Plannotator API server sessions [packages/ui/components/html-viewer/HtmlViewer.tsx:146]().

Sources: `packages/ui/components/html-viewer/HtmlViewer.tsx:143-163`, `packages/ui/components/html-viewer/bridge-script.ts:1-21`

---

## Release Security Evidence and Attestation Pipeline
Tagged releases undergo rigorous verification before binaries are published or attestations are minted.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    Tag["Git Tag v*"] --> CheckElig["Release Eligibility Check: scripts/check-release-version.mjs"]
    CheckElig -->|Valid Commit on Main| TestPhase["Bun Test & Typecheck Suite"]
    TestPhase --> BuildBinaries["Cross-Compile Binaries: packages/hook/server/index.ts"]
    BuildBinaries --> GenHashes["Generate SHA256 Checksums"]
    GenHashes --> Attest["SLSA Provenance & OIDC Attestation"]
    Attest --> GitHubRelease["Publish GitHub Release Assets"]

    Sources: [.github/workflows/release.yml:34-60]
```

- **Tag Verification**: The `release-eligibility` job verifies that the tagged commit is an ancestor of `main` and matches release manifests via `scripts/check-release-version.mjs` [.github/workflows/release.yml:34-59]().
- **Isolated OIDC Minting**: Compilation jobs possess read-only permissions without OIDC minting tokens. Attestation and publishing duties are separated into dedicated restricted jobs, preventing compromised build steps from forging provenance credentials [.github/workflows/release.yml:98-104]().

Sources: `.github/workflows/release.yml:30-158`, `.github/renovate.json:32-42`

---

# Page: Plugin Reference

# Plugin Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [apps/copilot/plugin.json](apps/copilot/plugin.json)
- [apps/dsh-plugin/package.json](apps/dsh-plugin/package.json)
- [apps/hook/.claude-plugin/plugin.json](apps/hook/.claude-plugin/plugin.json)
- [apps/opencode-plugin/package.json](apps/opencode-plugin/package.json)
- [apps/pi-extension/package.json](apps/pi-extension/package.json)
- [openpackage.yml](openpackage.yml)
- [package.json](package.json)
- [packages/server/package.json](packages/server/package.json)

</details>



This page serves as the parent landing page for the Plugin Reference section. Plannotator integrates with a wide variety of AI coding agents, developer CLI tools, and IDEs by acting as a bridge between the agent's internal execution context and the developer's visual review interface. 

For a deeper architectural explanation of how plugins interface with the core server and storage backends, see [Agent Integration Model](#3.3).

## Integration Overview

Plannotator distributes its integration capabilities across modular packages, binary hooks, and marketplace plugins. The system maps distinct agent platforms to unified review and feedback mechanisms.

| Integration | Package / Manifest | Distribution Mechanism | Key Integration Feature |
|-------------|-------------------|------------------------|-------------------------|
| **OpenCode** | `@plannotator/opencode` [apps/opencode-plugin/package.json:2-3]() | NPM Plugin | Tool-based `submit_plan` and agent switching [apps/opencode-plugin/index.ts:171-172]() |
| **Claude Code** | `apps/hook/.claude-plugin/plugin.json` [apps/hook/.claude-plugin/plugin.json:1-10]() | Binary Hook / Marketplace | `PermissionRequest` interception on `ExitPlanMode` |
| **Pi** | `@plannotator/pi-extension` [apps/pi-extension/package.json:2]() | Extension | Phase state machine and tool scope gating |
| **VS Code** | `apps/vscode-extension` | VSIX / Marketplace | `PLANNOTATOR_BROWSER` interception and Webview integration |
| **CLI Binaries** | `bin/plannotator.js` [package.json:8-10]() | Standalone Binary | Subcommands for plan, review, annotate, and inbox |
| **Skills & Commands** | `apps/skills` | Shared Skill Set | `SKILL.md` format and cross-agent prompt deployment |
| **Other Agents** | `apps/dsh-plugin`, `apps/copilot` | Marketplace / Local | DSH harness, Droid, Amp, and Kiro CLI adapters |

Sources: [apps/opencode-plugin/package.json:2-3](), [apps/hook/.claude-plugin/plugin.json:1-10](), [apps/pi-extension/package.json:2](), [package.json:8-10]()

---

## 7.1 OpenCode Plugin

The OpenCode integration is distributed via the `@plannotator/opencode` NPM package [apps/opencode-plugin/package.json:2-3](). It registers specialized tools such as `submit_plan` that allow OpenCode agents to hand off planning steps to the interactive review UI.

It provides system prompt transformations, command interception, a CLI bridge, and runtime switching between planning and execution agents upon approval.

For details, see [OpenCode Plugin](#7.1).

Sources: [apps/opencode-plugin/package.json:2-3]()

---

## 7.2 Claude Code Hook and Mod

The Claude Code integration relies on the root `plannotator` binary [package.json:8-10]() and the `plugin.json` manifest [apps/hook/.claude-plugin/plugin.json:1-10](). It operates via a stdin/stdout protocol that intercepts agent tool use and permission requests.

The integration includes the non-blocking Plannotator Mod subsystem, handling turn tracking, bridge coordination, and inbox contract integration.

For details, see [Claude Code Hook and Mod](#7.2).

Sources: [package.json:8-10](), [apps/hook/.claude-plugin/plugin.json:1-10]()

---

## 7.3 Pi Extension

The Pi coding agent integration is bundled as `@plannotator/pi-extension` [apps/pi-extension/package.json:2](). It manages a multi-phase state machine governing agent execution and plan gating.

The extension handles tool scope gating, checklist progress tracking (`[DONE:n]`), event channels, and embedded Node server hosting.

For details, see [Pi Extension](#7.3).

Sources: [apps/pi-extension/package.json:2]()

---

## 7.4 VS Code Extension

The VS Code extension integrates Plannotator directly into the local development environment. It intercepts browser launch requests via `PLANNOTATOR_BROWSER` and renders the UI within an isolated `WebviewPanel`.

It bridges local themes, manages cookie proxies, coordinates IPC servers, and powers the Guides subsystem for ACP agents.

For details, see [VS Code Extension](#7.4).

Sources: [package.json:8-10]()

---

## 7.5 CLI Reference

The core `plannotator` binary provides a robust suite of subcommands and flags for invoking plan reviews, code reviews, document annotations, and asynchronous inbox operations.

It manages process lifecycles, exit codes, strict gates, result files, and integration with remote host bridges.

For details, see [CLI Reference](#7.5).

Sources: [package.json:8-10]()

---

## 7.6 Skills and Slash Commands

Plannotator maintains a shared library of agent capabilities in `apps/skills` that define standard interactions across multiple platforms.

The system utilizes structured `SKILL.md` formats, deploying core, Claude, and extra skills during installation to support compound planning and visual explainers.

For details, see [Skills and Slash Commands](#7.6).

Sources: [apps/opencode-plugin/package.json:34]()

---

## 7.7 Other Agent Plugins

Plannotator supports a broader ecosystem of coding agents, including Amp, Droid/Factory, DeepSeek Harness (`@plannotator/dsh` [apps/dsh-plugin/package.json:2-3]()), Copilot CLI, and Kiro CLI.

These integrations handle custom session log parsing, file-based IPC communication, and specialized agent JSON definitions.

For details, see [Other Agent Plugins](#7.7).

Sources: [apps/dsh-plugin/package.json:2-3]()

---

## Plugin Communication Architecture

The following diagram illustrates how diverse agent integration types bridge the gap between agent state in the Code Entity Space and human feedback in the Natural Language Space.

### Agent-to-UI Integration Flow

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        OC["opencode_plugin"]
        CC["claude_code_hook"]
        PI["pi_extension"]
        DSH["deepseek_harness"]
        
        SubmitTool["submit_plan"]
        HookInter["ExitPlanMode"]
        PhaseState["phase_state_machine"]
        DshPlugin["dsh_session"]
    end

    subgraph "CommunicationLayer"
        WaitDec["waitForDecision"]
        Server["@plannotator/server"]
    end

    subgraph "NaturalLanguageSpace"
        SPA["PlannotatorSPA"]
        Toolbar["AnnotationToolbar"]
        DecisionCtrl["ApproveOrDeny"]
    end

    SubmitTool --> WaitDec
    HookInter --> WaitDec
    PhaseState --> WaitDec
    DshPlugin --> WaitDec
    
    WaitDec --> Server
    Server --> SPA
    SPA --> Toolbar
    Toolbar --> DecisionCtrl
    DecisionCtrl -->|ReturnFeedback| WaitDec
    WaitDec -->|ResumeAgent| OC
```

Sources: [apps/opencode-plugin/index.ts:158-160](), [apps/hook/server/index.ts:4-9](), [apps/pi-extension/package.json:18-21](), [packages/server/package.json:1-24]()

### Physical Plugin Layout

This diagram maps monorepo workspaces to their respective plugin distribution artifacts.

```mermaid
graph LR
    subgraph "WorkspaceWorkflows"
        AppsDir["apps/"]
        PkgDir["packages/"]
    end

    subgraph "PluginArtifacts"
        HookBin["apps/hook"]
        OCPkg["apps/opencode-plugin"]
        PiPkg["apps/pi-extension"]
        DshPkg["apps/dsh-plugin"]
    end

    subgraph "CoreServices"
        ServerLib["@plannotator/server"]
        SharedLib["@plannotator/shared"]
    end

    AppsDir --> HookBin
    AppsDir --> OCPkg
    AppsDir --> PiPkg
    AppsDir --> DshPkg

    HookBin --> ServerLib
    OCPkg --> ServerLib
    PiPkg --> ServerLib
    DshPkg --> ServerLib
    
    ServerLib --> SharedLib
```

Sources: [package.json:19](), [apps/opencode-plugin/package.json:42-43](), [packages/server/package.json:1-27]()

---

# Page: OpenCode Plugin

# OpenCode Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/hook/README.md](apps/hook/README.md)
- [apps/hook/server/sessions-cli.test.ts](apps/hook/server/sessions-cli.test.ts)
- [apps/hook/server/sessions-output.ts](apps/hook/server/sessions-output.ts)
- [apps/marketing/src/content/docs/getting-started/configuration.md](apps/marketing/src/content/docs/getting-started/configuration.md)
- [apps/marketing/src/content/docs/getting-started/installation.md](apps/marketing/src/content/docs/getting-started/installation.md)
- [apps/marketing/src/content/docs/reference/environment-variables.md](apps/marketing/src/content/docs/reference/environment-variables.md)
- [apps/opencode-plugin/README.md](apps/opencode-plugin/README.md)
- [apps/opencode-plugin/agent-switch.ts](apps/opencode-plugin/agent-switch.ts)
- [apps/opencode-plugin/cli-bridge.test.ts](apps/opencode-plugin/cli-bridge.test.ts)
- [apps/opencode-plugin/cli-bridge.ts](apps/opencode-plugin/cli-bridge.ts)
- [apps/opencode-plugin/commands.test.ts](apps/opencode-plugin/commands.test.ts)
- [apps/opencode-plugin/embedded.ts](apps/opencode-plugin/embedded.ts)
- [apps/opencode-plugin/fixtures/v2-installed-smoke.ts](apps/opencode-plugin/fixtures/v2-installed-smoke.ts)
- [apps/opencode-plugin/index.ts](apps/opencode-plugin/index.ts)
- [apps/opencode-plugin/native-commands.test.ts](apps/opencode-plugin/native-commands.test.ts)
- [apps/opencode-plugin/native-commands.ts](apps/opencode-plugin/native-commands.ts)
- [apps/opencode-plugin/plan-review-lifecycle.test.ts](apps/opencode-plugin/plan-review-lifecycle.test.ts)
- [apps/opencode-plugin/plannotator-tool.test.ts](apps/opencode-plugin/plannotator-tool.test.ts)
- [apps/opencode-plugin/plannotator-tool.ts](apps/opencode-plugin/plannotator-tool.ts)
- [apps/opencode-plugin/server.test.ts](apps/opencode-plugin/server.test.ts)
- [apps/opencode-plugin/server.ts](apps/opencode-plugin/server.ts)
- [apps/opencode-plugin/session-registry.test.ts](apps/opencode-plugin/session-registry.test.ts)
- [apps/opencode-plugin/session-registry.ts](apps/opencode-plugin/session-registry.ts)
- [apps/opencode-plugin/v2-client.ts](apps/opencode-plugin/v2-client.ts)
- [packages/server/config.ts](packages/server/config.ts)
- [packages/server/sessions.test.ts](packages/server/sessions.test.ts)
- [packages/server/sessions.ts](packages/server/sessions.ts)
- [packages/shared/annotate-args.test.ts](packages/shared/annotate-args.test.ts)
- [packages/shared/annotate-args.ts](packages/shared/annotate-args.ts)
- [packages/shared/config.test.ts](packages/shared/config.test.ts)
- [packages/shared/config.ts](packages/shared/config.ts)
- [scripts/install.cmd](scripts/install.cmd)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install.test.ts](scripts/install.test.ts)
- [scripts/opencode2-native-commands-smoke.sh](scripts/opencode2-native-commands-smoke.sh)

</details>



This page is the technical reference for `@plannotator/opencode`, the npm package that integrates Plannotator with the OpenCode AI coding agent. It covers the plugin's exported interface, the edit-based `submit_plan` tool lifecycle, system prompt transformation hooks, command interception, the CLI-bridge and embedded Bun runtime, the v2 client, native commands, the session registry, and agent switching.

---

## Package Overview

| Field | Value |
|---|---|
| Package name | `@plannotator/opencode` |
| Source directory | `apps/opencode-plugin/` |
| Entry point | `index.ts` [apps/opencode-plugin/index.ts:1-16]() |
| Runtime dependency | `@opencode-ai/plugin` [apps/opencode-plugin/index.ts:18]() |

The plugin lazily loads pre-built SPA HTML files (`plannotator.html` and `review-editor.html`) from the bundle to optimize module parse time [apps/opencode-plugin/index.ts:67-111](). Static assets are resolved relative to the module directory [apps/opencode-plugin/index.ts:72-87](). It supports both OpenCode v1 and v2 architectures, adapting its tool registration, command routing, and session notifications dynamically [apps/opencode-plugin/README.md:20-74]().

Sources: [apps/opencode-plugin/index.ts:1-111](), [apps/opencode-plugin/README.md:20-74]()

---

## Plugin Architecture & Data Flow

The OpenCode plugin acts as a bidirectional bridge between the OpenCode agent runtime and Plannotator's local HTTP servers. 

**Data Flow: Natural Language Space to Code Entity Space (`submit_plan`)**

```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentPlan["Agent Proposed Plan Markdown"]
        UserAnnotations["User Visual Annotations & Feedback"]
    end

    subgraph "Code Entity Space (@plannotator/opencode)"
        submit_plan["tool: submit_plan apps/opencode-plugin/plannotator-tool.ts"]
        executeSubmitPlan["executeSubmitPlan() apps/opencode-plugin/submit-plan-executor.ts"]
        runEmbeddedPlanReview["runEmbeddedPlanReview() apps/opencode-plugin/embedded.ts"]
        handleCliCommand["handleCliCommand() apps/opencode-plugin/cli-bridge.ts"]
        BackingFile["_active-plan.md on disk"]
    end

    AgentPlan -- "PlanEdit[]" --> submit_plan
    submit_plan -- "invokes" --> executeSubmitPlan
    executeSubmitPlan -- "writes" --> BackingFile
    BackingFile -- "reads" --> runEmbeddedPlanReview
    BackingFile -- "or falls back to" --> handleCliCommand
    UserAnnotations -- "serialized feedback" --> ToolResponse["Tool Result / Next Turn"]
    ToolResponse -- "delivered to" --> AgentPlan
```

Sources: [apps/opencode-plugin/index.ts:125-191](), [apps/opencode-plugin/submit-plan-executor.ts:1-50](), [apps/opencode-plugin/embedded.ts:1-60](), [apps/opencode-plugin/cli-bridge.ts:1-50]()

---

## Edit-Based Plan Management & `submit_plan`

Unlike integrations that pass full text files, the OpenCode plugin uses an edit-based model for `submit_plan`. The agent provides a batch of edits containing line-range instructions [apps/opencode-plugin/index.ts:4-8]().

### Backing File Lifecycle
Plans are maintained inside a backing file managed exclusively by the plugin (`_active-plan.md`), shielding raw plans from the workspace file tree and git tracking [apps/opencode-plugin/index.ts:4-7](). 

### Execution and Feedback
`executeSubmitPlan` processes incoming plan modifications, coordinates with either the embedded Bun HTTP server or CLI bridge, and formats tool responses [apps/opencode-plugin/index.ts:51](). On denial, line-numbered formatting ensures the agent receives precise context to target surgical edits [apps/opencode-plugin/index.ts:4-8]().

Sources: [apps/opencode-plugin/index.ts:4-51](), [apps/opencode-plugin/submit-plan-executor.ts:1-80]()

---

## System Prompt Transform & Workflow Modes

The plugin dynamically adjusts configuration and system prompts via `applyWorkflowConfig` based on the active workflow mode (`plan-agent`, `manual`, or `all-agents`) [apps/opencode-plugin/workflow.ts:31-42]().

**Prompt & Tool Configuration Architecture**

```mermaid
graph TD
    Config["OpenCode Config opencode.json"]
    WorkflowMode["RuntimeMode plan-agent / manual / all-agents"]
    ApplyConfig["applyWorkflowConfig() apps/opencode-plugin/workflow.ts"]

    subgraph "Transformations"
        RegisterTool["shouldRegisterSubmitPlan()"]
        PromptRules["shouldModifyPrompts()"]
        StripRules["stripConflictingPlanModeRules() apps/opencode-plugin/plan-mode.ts"]
        InjectPrompt["getPlanningPrompt() apps/opencode-plugin/planning-prompt.ts"]
    end

    Config --> ApplyConfig
    WorkflowMode --> ApplyConfig
    ApplyConfig --> RegisterTool
    ApplyConfig --> PromptRules
    PromptRules --> StripRules
    PromptRules --> InjectPrompt
```

### Conflict Resolution
`stripConflictingPlanModeRules` removes rigid negative constraints (e.g., blanket file-edit prohibitions) from the agent's base instructions when planning mode is active [apps/opencode-plugin/index.ts:27-30]().

Sources: [apps/opencode-plugin/index.ts:27-42](), [apps/opencode-plugin/workflow.ts:31-42](), [apps/opencode-plugin/plan-mode.ts:1-60]()

---

## Command Interception & Native Commands

OpenCode supports native command execution on newer hosts, allowing Plannotator to register slash commands directly without relying solely on model-mediated fallback prompts [apps/opencode-plugin/README.md:45-48]().

**Command Interception Data Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserCmd["User Types /plannotator-review or /plannotator-annotate"]
    end

    subgraph "Code Entity Space (@plannotator/opencode)"
        NativeCommands["registerNativeCommands() apps/opencode-plugin/native-commands.ts"]
        CliBridge["handleCliCommand() apps/opencode-plugin/cli-bridge.ts"]
        TurnClient["createCommandTurnClient() apps/opencode-plugin/command-turn.ts"]
    end

    UserCmd -- "intercepted by" --> NativeCommands
    NativeCommands -- "delegates to" --> CliBridge
    CliBridge -- "spawns runtime / server" --> TurnClient
    TurnClient -- "appends feedback" --> SessionTranscript["Agent Session Transcript"]
```

The plugin intercepts commands such as `/plannotator-review`, `/plannotator-annotate`, and `/plannotator-last`, executing them through `handleCliCommand` [apps/opencode-plugin/index.ts:43-48]().

Sources: [apps/opencode-plugin/index.ts:43-48](), [apps/opencode-plugin/native-commands.ts:1-70](), [apps/opencode-plugin/README.md:45-48]()

---

## CLI-Bridge and Embedded Runtime

The plugin operates in two execution modes determined by `RuntimeMode` and runtime capabilities:
1. **Embedded Runtime**: Hosted directly within Bun-powered OpenCode environments via `runEmbeddedPlanReview` and `handleEmbeddedCommand` [apps/opencode-plugin/index.ts:144-182]().
2. **CLI Bridge**: Falls back to executing the standalone `plannotator` CLI binary via `handleCliCommand` when running outside an embedded Bun context or when explicitly requested [apps/opencode-plugin/index.ts:43-48]().

Error recovery logic handled by `shouldFallbackAfterEmbeddedError` ensures graceful degradation if the embedded runtime encounters initialization faults [apps/opencode-plugin/index.ts:50]().

Sources: [apps/opencode-plugin/index.ts:43-50](), [apps/opencode-plugin/embedded.ts:1-90](), [apps/opencode-plugin/cli-bridge.ts:1-60]()

---

## V2 Client & Session Registry

When operating within OpenCode 2 environments, the plugin interfaces with the v2 client API (`v2-client.ts`) and session registry (`session-registry.ts`) [apps/opencode-plugin/README.md:20-53](). 
- **Session URLs**: Because OpenCode 2 server plugins lack direct UI toast hooks, Plannotator announces generated session URLs directly into the session transcript as synthetic, non-waking notices using `announceSessionUrl` [apps/opencode-plugin/index.ts:53]().
- **Registry Management**: Tracks active agent sessions to coordinate feedback loops and avoid concurrent review collisions [apps/opencode-plugin/session-registry.ts:1-43]().

Sources: [apps/opencode-plugin/index.ts:53](), [apps/opencode-plugin/v2-client.ts:1-50](), [apps/opencode-plugin/session-registry.ts:1-43](), [apps/opencode-plugin/README.md:40-53]()

---

## Agent Switching

Approved plans often require transitioning execution to a different agent persona (e.g., switching from a `plan` agent to a `build` agent) [apps/opencode-plugin/README.md:49]().

`resolveValidatedTargetAgent` validates target agent identifiers provided by the review UI decision payload [apps/opencode-plugin/index.ts:49](). If the host OpenCode version supports `ctx.session.switchAgent`, the session transitions automatically; otherwise, a fallback warning is logged and instructions are written to the transcript [apps/opencode-plugin/README.md:49]().

Sources: [apps/opencode-plugin/index.ts:49](), [apps/opencode-plugin/agent-switch.ts:1-40](), [apps/opencode-plugin/README.md:48-50]()

---

# Page: Claude Code Hook and Mod

# Claude Code Hook and Mod

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/hook/hooks/mod/bridge.test.ts](apps/hook/hooks/mod/bridge.test.ts)
- [apps/hook/hooks/mod/bridge.ts](apps/hook/hooks/mod/bridge.ts)
- [apps/hook/hooks/mod/controller.test.ts](apps/hook/hooks/mod/controller.test.ts)
- [apps/hook/hooks/mod/controller.ts](apps/hook/hooks/mod/controller.ts)
- [apps/hook/hooks/mod/inbox-ask.test.ts](apps/hook/hooks/mod/inbox-ask.test.ts)
- [apps/hook/hooks/mod/inbox-session-label.test.ts](apps/hook/hooks/mod/inbox-session-label.test.ts)
- [apps/hook/hooks/mod/inbox.ts](apps/hook/hooks/mod/inbox.ts)
- [apps/hook/hooks/mod/launch.test.ts](apps/hook/hooks/mod/launch.test.ts)
- [apps/hook/hooks/mod/launch.ts](apps/hook/hooks/mod/launch.ts)
- [apps/hook/hooks/mod/plan.ts](apps/hook/hooks/mod/plan.ts)
- [apps/hook/hooks/mod/register.test.ts](apps/hook/hooks/mod/register.test.ts)
- [apps/hook/hooks/mod/register.ts](apps/hook/hooks/mod/register.ts)
- [apps/hook/hooks/mod/testing/claude-session.ts](apps/hook/hooks/mod/testing/claude-session.ts)
- [apps/hook/hooks/mod/testing/fake-host.ts](apps/hook/hooks/mod/testing/fake-host.ts)
- [apps/hook/hooks/mod/tool.ts](apps/hook/hooks/mod/tool.ts)
- [apps/hook/hooks/mod/turns.test.ts](apps/hook/hooks/mod/turns.test.ts)
- [apps/hook/hooks/mod/turns.ts](apps/hook/hooks/mod/turns.ts)
- [apps/hook/server/cli.test.ts](apps/hook/server/cli.test.ts)
- [apps/hook/server/cli.ts](apps/hook/server/cli.ts)
- [apps/hook/server/index.ts](apps/hook/server/index.ts)
- [apps/hook/tests/register.test.ts](apps/hook/tests/register.test.ts)
- [apps/opencode-plugin/commands.ts](apps/opencode-plugin/commands.ts)
- [apps/opencode-plugin/inbox-v2-label.test.ts](apps/opencode-plugin/inbox-v2-label.test.ts)
- [apps/pi-extension/README.md](apps/pi-extension/README.md)
- [apps/pi-extension/inbox-session-label.test.ts](apps/pi-extension/inbox-session-label.test.ts)
- [apps/pi-extension/index.ts](apps/pi-extension/index.ts)
- [apps/pi-extension/plannotator-browser.ts](apps/pi-extension/plannotator-browser.ts)
- [apps/pi-extension/plannotator-events.ts](apps/pi-extension/plannotator-events.ts)
- [apps/pi-extension/plannotator-tool.test.ts](apps/pi-extension/plannotator-tool.test.ts)
- [apps/skills/core/plannotator/SKILL.md](apps/skills/core/plannotator/SKILL.md)
- [docs/agent-guides/claude-code-mod.md](docs/agent-guides/claude-code-mod.md)
- [packages/server/inbox-session-label.test.ts](packages/server/inbox-session-label.test.ts)
- [packages/shared/plannotator-tool.test.ts](packages/shared/plannotator-tool.test.ts)
- [packages/shared/plannotator-tool.ts](packages/shared/plannotator-tool.ts)
- [tests/helpers/inbox-ask-window.ts](tests/helpers/inbox-ask-window.ts)
- [tests/manual/inbox-ask-claude.ts](tests/manual/inbox-ask-claude.ts)

</details>



## Purpose and Scope

This document serves as the technical reference for the Plannotator integration with Claude Code. It covers the `plannotator` binary entry point, the CLI operational modes, the plugin manifest (`plugin.json`), hook configurations, the low-level stdin/stdout protocol, and the advanced **Mod subsystem** (`apps/hook/hooks/mod/`) which enables non-blocking plan reviews, command handling, agent tool registration, turn integration, the "Ask this session" bridge, and the Plannotator Inbox contract.

Sources: `[apps/hook/server/index.ts:1-85]()`, `[apps/hook/hooks/mod/register.ts:1-83]()`

---

## Binary Entry Point and CLI Modes

The `plannotator` binary (`apps/hook/server/index.ts`) acts as a multi-mode CLI tool that dispatches execution based on subcommands and piped input streams.

### Summary of Modes
*   **Plan Review (Default):** Spawned by hook entrypoints (e.g., `ExitPlanMode`). Reads hook events from `stdin`, extracts plan content, and serves the UI [apps/hook/server/index.ts:6-11]().
*   **Code Review (`review`):** Triggered by `/review` or code review commands. Prepares local VCS diffs or fetches remote PRs and opens the review server [apps/hook/server/index.ts:12-16]().
*   **Annotate (`annotate`):** Opens markdown files, HTML, or URLs in the annotation UI. Supports `--gate`, `--json`, and `--hook` flags for structured output [apps/hook/server/index.ts:17-21]().
*   **Archive (`archive`):** Opens a read-only browser view for saved historical plan decisions from `~/.plannotator/plans/` [apps/hook/server/index.ts:22-26]().
*   **Sessions (`sessions`):** Lists active server sessions, allowing reopening via `--open` or pruning via `--clean` [apps/hook/server/index.ts:27-31]().
*   **Mod Plan / Launcher (`claude-mod-plan`, `plannotator-launch`):** Internal subcommands used by the Claude Code Mod subsystem to manage detached background review processes.

Sources: `[apps/hook/server/index.ts:1-84]()`

---

## Plugin Manifest and Hook Configuration

### Plugin Manifest (`plugin.json`)
The plugin package declares capabilities, environment requirements, and hook definitions. It integrates directly with Claude Code's plugin runtime.

### Hook Registry (`hooks.json`)
Plannotator registers hooks in `apps/hook/hooks/hooks.json`, supporting both classic command/permission hooks and modern function modules ("Claude Mods").

| Hook Type | Matcher / Event | Command / Module | Purpose |
| :--- | :--- | :--- | :--- |
| `Modules` | `register.ts` | `apps/hook/hooks/mod/register.ts` | Loads the non-blocking Mod subsystem for function-hook-enabled Claude Code environments. |
| `PreToolUse` | `EnterPlanMode` | `plannotator improve-context` | Injects additional context before planning begins. |
| `PermissionRequest` | `ExitPlanMode` | `plannotator` | Classic blocking fallback when mods are disabled (`PLANNOTATOR_CLAUDE_MOD=0`). |

Sources: `[apps/hook/hooks/mod/register.ts:1-83]()`

---

## Stdin/Stdout and Hook Protocol

When operating in classic blocking mode or via hook CLI wrappers, Plannotator exchanges JSON structures over standard streams.

### Input (Stdin)
The hook provides contextual tool inputs (`tool_input`), such as plan text or file paths, formatted as JSON.

### Output (Stdout) Matrix for `--hook`
When executed with `--hook`, the binary writes decision objects to `stdout` to signal permission managers:

| User Action | Stdout (`--hook`) | Agent Behavior |
| :--- | :--- | :--- |
| **Approve / Close** | *(empty)* | Hook passes; agent proceeds. |
| **Send Annotations** | `{"decision":"block","reason":"<feedback>"}` | Hook blocks; feedback is returned to the agent as rejection reason. |

Sources: `[apps/hook/server/index.ts:1-85]()`, `[apps/hook/server/cli.ts:64-115]()`

---

## Natural Language to Code Entity Space

The following diagrams illustrate how user actions and natural language intents map to underlying code structures and filesystem entities.

### Diagram 1: Claude Code Mod Launch & Detached File Architecture
```mermaid
graph TD
    subgraph "Natural Language Space (User Actions)"
        UI[""ExitPlanMode / Tool Call / Slash Command""]
    end

    subgraph "Code Entity Space (System Implementation)"
        REG[""PlannotatorMod (controller.ts)""]
        LAUNCH[""launch.ts / Detached /bin/sh Wrapper""]
        DIR[""~/.plannotator/claude-code-mod/{sessionId}/{launchId}/""]
        FILES[""stdin, ready, result.json, pid, exit, watcher.json""]
        TURN[""$.prompt.submit (Turns / Delivery)""]
    end

    UI -->|"Triggers"| REG
    REG -->|"Spawns"| LAUNCH
    LAUNCH -->|"Creates directory"| DIR
    DIR -->|"Writes state"| FILES
    FILES -->|"Polls & Settles"| TURN
```
**Diagram: Claude Code Mod Launch Architecture**  
Sources: `[apps/hook/hooks/mod/register.ts:1-83]()`, `[apps/hook/hooks/mod/controller.ts:1-135]()`, `[apps/hook/hooks/mod/launch.ts:1-50]()`

### Diagram 2: Inbox Bridge and Wake Protocol
```mermaid
graph TD
    subgraph "Natural Language Space (Human & Agent Interaction)"
        HUMAN[""Person replies in Plannotator Inbox""]
        AGENT[""Claude Code Agent session (idle)""]
    end

    subgraph "Code Entity Space (System Implementation)"
        INBOX[""Inbox Server /api/inbox/bridge/poll""]
        LINK[""InboxLink (inbox.ts)""]
        TICK[""1s Poll Loop & Lease (watcher.json)""]
        SUBMIT[""inboxWakeText / $.prompt.submit""]
    end

    HUMAN -->|"Stores reply"| INBOX
    INBOX -->|"Long-poll response"| LINK
    LINK -->|"Checks lease"| TICK
    TICK -->|"Queues turn"| SUBMIT
    SUBMIT -->|"Delivers to"| AGENT
```
**Diagram: Inbox Bridge and Wake Protocol**  
Sources: `[apps/hook/hooks/mod/inbox.ts:1-56]()`, `[apps/hook/hooks/mod/bridge.ts:1-40]()`

---

## The Mod Subsystem Architecture

The Mod subsystem (`apps/hook/hooks/mod/`) replaces blocking hook waits with an asynchronous, non-blocking state machine when running in compatible Claude Code environments (`PLANNOTATOR_CLAUDE_MOD` enabled by default) [apps/hook/hooks/mod/register.ts:1-83]().

### Core Modules
*   **`register.ts`:** Entry point for module registration (`$.session.start`, `$.tool.register`, `$.command.register`, `$.prompt.submit`). Translates engine callbacks into `PlannotatorMod` controller actions [apps/hook/hooks/mod/register.ts:1-83]().
*   **`controller.ts` (`PlannotatorMod`):** Manages per-session state, tracking open reviews, plan approvals, decision delivery, and background bridges [apps/hook/hooks/mod/controller.ts:1-135]().
*   **`launch.ts`:** Handles detached process creation via `/bin/sh`, managing filesystem-based IPC (`stdin`, `ready`, `result.json`, `pid`, `exit`, `watcher.json`) [apps/hook/hooks/mod/launch.ts:1-50]().
*   **`tool.ts`:** Implements the agent-facing `plannotator` tool contract, mapping schema validation, target resolution, and close operations [apps/hook/hooks/mod/tool.ts:1-50]().
*   **`turns.ts` & `bridge.ts`:** Implements turn tracking and the "Ask this session" pull bridge, streaming reviewer questions into agent turns [apps/hook/hooks/mod/bridge.ts:1-40]() [apps/hook/hooks/mod/turns.ts:1-30]().
*   **`inbox.ts` & `inbox-contract.ts`:** Manages the Plannotator Inbox integration, proxying MCP tools (`plannotator_inbox`), handling reminder injection, and polling reply wakes [apps/hook/hooks/mod/inbox.ts:1-56]().

Sources: `[apps/hook/hooks/mod/register.ts:1-83]`, `[apps/hook/hooks/mod/controller.ts:1-135]`, `[apps/hook/hooks/mod/launch.ts:1-50]`, `[apps/hook/hooks/mod/inbox.ts:1-56]()`

---

# Page: Pi Extension

# Pi Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/hook/server/cli.test.ts](apps/hook/server/cli.test.ts)
- [apps/hook/server/cli.ts](apps/hook/server/cli.ts)
- [apps/hook/server/index.ts](apps/hook/server/index.ts)
- [apps/opencode-plugin/commands.ts](apps/opencode-plugin/commands.ts)
- [apps/pi-extension/README.md](apps/pi-extension/README.md)
- [apps/pi-extension/config.test.ts](apps/pi-extension/config.test.ts)
- [apps/pi-extension/config.ts](apps/pi-extension/config.ts)
- [apps/pi-extension/external-execution.test.ts](apps/pi-extension/external-execution.test.ts)
- [apps/pi-extension/index.ts](apps/pi-extension/index.ts)
- [apps/pi-extension/phase-prompts.test.ts](apps/pi-extension/phase-prompts.test.ts)
- [apps/pi-extension/phase-tools-runtime.test.ts](apps/pi-extension/phase-tools-runtime.test.ts)
- [apps/pi-extension/plannotator-browser.ts](apps/pi-extension/plannotator-browser.ts)
- [apps/pi-extension/plannotator-events.ts](apps/pi-extension/plannotator-events.ts)
- [apps/pi-extension/plannotator.json](apps/pi-extension/plannotator.json)
- [apps/pi-extension/server/network.test.ts](apps/pi-extension/server/network.test.ts)
- [apps/pi-extension/server/network.ts](apps/pi-extension/server/network.ts)
- [apps/pi-extension/stale-ctx.test.ts](apps/pi-extension/stale-ctx.test.ts)
- [apps/pi-extension/todo-provider-sync.test.ts](apps/pi-extension/todo-provider-sync.test.ts)
- [apps/pi-extension/tool-scope.test.ts](apps/pi-extension/tool-scope.test.ts)
- [apps/pi-extension/tool-scope.ts](apps/pi-extension/tool-scope.ts)
- [apps/skills/core/plannotator/SKILL.md](apps/skills/core/plannotator/SKILL.md)
- [packages/server/browser.test.ts](packages/server/browser.test.ts)
- [packages/server/browser.ts](packages/server/browser.ts)
- [packages/server/remote.test.ts](packages/server/remote.test.ts)
- [packages/server/remote.ts](packages/server/remote.ts)
- [packages/shared/checklist.test.ts](packages/shared/checklist.test.ts)
- [packages/shared/checklist.ts](packages/shared/checklist.ts)
- [packages/ui/hooks/useAutoClose.ts](packages/ui/hooks/useAutoClose.ts)

</details>



## Purpose and Scope
This page provides a technical reference for `@plannotator/pi-extension` (`apps/pi-extension/`), the extension integrating Plannotator with the Pi coding agent. It details the extension initialization, the phase state machine, tool scope gating, the `plannotator_submit_plan` tool workflow, checklist progress tracking via `[DONE:n]` markers, cross-extension event channels, and the bundled Node server network implementation.

---

## Package Overview and Entry Point
The extension is published as `@plannotator/pi-extension` and loaded natively by the Pi coding agent runtime. The entry point exports a default initialization function `plannotator(pi: ExtensionAPI)` which binds event listeners, registers tools, and hooks into agent lifecycle events.

Sources: [apps/pi-extension/index.ts:1-27](), [apps/pi-extension/README.md:1-25]()

---

## Phase State Machine and Tool Scope Gating
The extension manages agent capabilities using a three-state phase machine (`idle`, `planning`, `executing`). Phase transitions are triggered by user commands or tool interactions, automatically restricting or granting tool access via `applyPhaseTools` and `releasePhaseTools`.

**Phase State Machine and Tool Gating**
```mermaid
stateDiagram-v2
    direction TB
    idle["idle()"] --> planning["planning()"] : "Command /plannotator or --plan"
    planning["planning()"] --> executing["executing()"] : "plannotator_submit_plan approved"
    planning["planning()"] --> planning["planning()"] : "plannotator_submit_plan denied"
    planning["planning()"] --> idle["idle()"] : "Manual toggle off"
    executing["executing()"] --> idle["idle()"] : "Checklist completed or toggle off"
```
Sources: [apps/pi-extension/tool-scope.ts:57](), [apps/pi-extension/index.ts:100-104]()

---

## The `plannotator_submit_plan` Tool and Browser Sessions
When the agent finishes drafting a plan, it invokes the plan submission mechanism. This triggers the startup of a local review server and opens the browser interface using `BrowserDecisionSession` and `PlanReviewDecision` wrappers.

**Browser Session to Code Entity Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NL[""Reviewer approves plan in browser UI""]
    end
    subgraph "Code Entity Space"
        W["BrowserDecisionSession.waitForDecision()"]
        S["startPlanReviewServer()"]
        D["PlanReviewDecision"]
    end
    NL --> W
    W --> S
    S --> D
```
Sources: [apps/pi-extension/plannotator-browser.ts:75-97](), [apps/pi-extension/plannotator-browser.ts:186-215]()

---

## Checklist Progress Tracking and `[DONE:n]` Protocol
During execution, the extension monitors assistant outputs for progress markers using markdown parsers and completion formatters.

- `parseChecklist` parses Markdown checklists into `ChecklistItem` models.
- `markCompletedSteps` updates state when an assistant message contains `[DONE:n]`.
- `formatTodoList` injects remaining items into the prompt context.

**Checklist Progress Flow**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        MSG[""Assistant output containing [DONE:1]""]
    end
    subgraph "Code Entity Space"
        PARSE["parseChecklist()"]
        MARK["markCompletedSteps()"]
        FMT["formatTodoList()"]
    end
    MSG --> PARSE
    PARSE --> MARK
    MARK --> FMT
```
Sources: [apps/pi-extension/index.ts:30-35](), [packages/shared/checklist.ts:1-20]()

---

## Event Channels and Session Integration
To support interoperability with other Pi extensions and background processes, the extension defines named communication channels on the Pi event bus.

- `PLANNOTATOR_REQUEST_CHANNEL`: Handles remote requests for plan mode state changes (`PlannotatorPlanModePayload`).
- `PLANNOTATOR_REVIEW_RESULT_CHANNEL`: Broadcasts review outcomes (`PlannotatorReviewResultEvent`).
- `PLANNOTATOR_PLAN_APPROVED_CHANNEL`: Signals plan approvals (`PlannotatorPlanApprovedEvent`).

Sources: [apps/pi-extension/plannotator-events.ts:93-97](), [apps/pi-extension/plannotator-events.ts:140-170]()

---

## Node Server Implementations and Network Configuration
Because Pi runs in a Node environment, the extension implements network helpers using standard Node HTTP modules. `isRemoteSession` determines whether port forwarding or loopback addresses are required, while `getServerPorts` and `listenOnPort` manage binding logic.

Sources: [apps/pi-extension/server/network.ts:89-116](), [apps/pi-extension/server/network.ts:175-208]()

---

## Commands and Configuration
The extension registers slash commands (`/plannotator-plan-mode`, `/plannotator-review`, `/plannotator-annotate`) and keyboard shortcuts (such as `Ctrl+Alt+P`), loading settings dynamically via `loadPlannotatorConfig`.

Sources: [apps/pi-extension/index.ts:9-17](), [apps/pi-extension/config.ts:1-25]()

---

# Page: VS Code Extension

# VS Code Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/vscode-extension/CHANGELOG.md](apps/vscode-extension/CHANGELOG.md)
- [apps/vscode-extension/README.md](apps/vscode-extension/README.md)
- [apps/vscode-extension/images/annotation-gutter.svg](apps/vscode-extension/images/annotation-gutter.svg)
- [apps/vscode-extension/mocks/vscode.ts](apps/vscode-extension/mocks/vscode.ts)
- [apps/vscode-extension/package.json](apps/vscode-extension/package.json)
- [apps/vscode-extension/src/cookie-proxy.test.ts](apps/vscode-extension/src/cookie-proxy.test.ts)
- [apps/vscode-extension/src/cookie-proxy.ts](apps/vscode-extension/src/cookie-proxy.ts)
- [apps/vscode-extension/src/editor-annotations.ts](apps/vscode-extension/src/editor-annotations.ts)
- [apps/vscode-extension/src/extension.ts](apps/vscode-extension/src/extension.ts)
- [apps/vscode-extension/src/guides-loader.ts](apps/vscode-extension/src/guides-loader.ts)
- [apps/vscode-extension/src/guides/acp/adapters.test.ts](apps/vscode-extension/src/guides/acp/adapters.test.ts)
- [apps/vscode-extension/src/guides/acp/adapters.ts](apps/vscode-extension/src/guides/acp/adapters.ts)
- [apps/vscode-extension/src/guides/acp/agent-cli.test.ts](apps/vscode-extension/src/guides/acp/agent-cli.test.ts)
- [apps/vscode-extension/src/guides/acp/agents.test.ts](apps/vscode-extension/src/guides/acp/agents.test.ts)
- [apps/vscode-extension/src/guides/dashboard.test.ts](apps/vscode-extension/src/guides/dashboard.test.ts)
- [apps/vscode-extension/src/guides/generation.test.ts](apps/vscode-extension/src/guides/generation.test.ts)
- [apps/vscode-extension/src/guides/generation.ts](apps/vscode-extension/src/guides/generation.ts)
- [apps/vscode-extension/src/guides/reader-model.ts](apps/vscode-extension/src/guides/reader-model.ts)
- [apps/vscode-extension/src/guides/sources/github.ts](apps/vscode-extension/src/guides/sources/github.ts)
- [apps/vscode-extension/src/guides/sources/worktree.test.ts](apps/vscode-extension/src/guides/sources/worktree.test.ts)
- [apps/vscode-extension/src/guides/store.ts](apps/vscode-extension/src/guides/store.ts)
- [apps/vscode-extension/src/guides/vscode/asks.test.ts](apps/vscode-extension/src/guides/vscode/asks.test.ts)
- [apps/vscode-extension/src/guides/vscode/asks.ts](apps/vscode-extension/src/guides/vscode/asks.ts)
- [apps/vscode-extension/src/guides/vscode/controller.ts](apps/vscode-extension/src/guides/vscode/controller.ts)
- [apps/vscode-extension/src/guides/vscode/new-review.test.ts](apps/vscode-extension/src/guides/vscode/new-review.test.ts)
- [apps/vscode-extension/src/guides/vscode/new-review.ts](apps/vscode-extension/src/guides/vscode/new-review.ts)
- [apps/vscode-extension/src/guides/vscode/tree.ts](apps/vscode-extension/src/guides/vscode/tree.ts)
- [apps/vscode-extension/src/guides/webview/main.ts](apps/vscode-extension/src/guides/webview/main.ts)
- [apps/vscode-extension/src/guides/webview/style.css](apps/vscode-extension/src/guides/webview/style.css)
- [apps/vscode-extension/src/ipc-server.ts](apps/vscode-extension/src/ipc-server.ts)
- [apps/vscode-extension/src/panel-manager.test.ts](apps/vscode-extension/src/panel-manager.test.ts)
- [apps/vscode-extension/src/panel-manager.ts](apps/vscode-extension/src/panel-manager.ts)
- [apps/vscode-extension/src/vscode-theme.test.ts](apps/vscode-extension/src/vscode-theme.test.ts)
- [apps/vscode-extension/src/vscode-theme.ts](apps/vscode-extension/src/vscode-theme.ts)
- [apps/vscode-extension/tests/screenshots/approvals.ts](apps/vscode-extension/tests/screenshots/approvals.ts)
- [packages/server/editor-annotations.ts](packages/server/editor-annotations.ts)
- [packages/ui/components/ThemeProvider.test.tsx](packages/ui/components/ThemeProvider.test.tsx)
- [packages/ui/components/ThemeProvider.tsx](packages/ui/components/ThemeProvider.tsx)

</details>



## Purpose and Scope

This page provides a technical reference for the Plannotator VS Code extension (`plannotator-webview`) [apps/vscode-extension/package.json:2-5](). It details how the extension integrates Plannotator's plan review, code review, and guided review surfaces directly into VS Code tabs [apps/vscode-extension/README.md:17-38](). The scope includes browser interception (`PLANNOTATOR_BROWSER`), local IPC and cookie proxy servers, theme bridging, native editor annotations, and the Guides subsystem—which uses Agent Client Protocol (ACP) agents to generate, render, and navigate guided code reviews.

---

## 1. Browser Interception and Environment Injection

The extension intercepts browser-open requests from AI coding agents (such as Claude Code or OpenCode) running in VS Code's integrated terminal and routes them to a local IPC server.

### Environment Setup

Upon activation, the extension mutates the workspace `environmentVariableCollection` to prepended binary paths and routing variables [apps/vscode-extension/src/extension.ts:103-122]().

| Environment Variable | Target Value / Purpose |
| :--- | :--- |
| `PLANNOTATOR_BROWSER` | Points to the `open-in-vscode` router script [apps/vscode-extension/src/extension.ts:110-113]() |
| `PLANNOTATOR_VSCODE_PORT` | Dynamic TCP port for `createIpcServer()` [apps/vscode-extension/src/extension.ts:114-117]() |
| `PATH` | Prepended with the extension's `bin` directory [apps/vscode-extension/src/extension.ts:118-121]() |

### System Flow: Browser Interception

"Browser Interception and Routing"
```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Router as "open-in-vscode"
    participant IPC as "createIpcServer"
    participant Ext as "extension.ts"
    participant PM as "PanelManager"
    participant Proxy as "createCookieProxy"

    Agent->>Router: "Execute PLANNOTATOR_BROWSER with url"
    Router->>IPC: "GET /open?url=..."
    IPC->>Ext: "onUrl(targetUrl)"
    Ext->>Proxy: "createCookieProxy()"
    Ext->>PM: "open(proxy.rewriteUrl(url))"
    PM->>Ext: "WebviewPanel Created"
    Ext->>Agent: "Terminal remains unblocked"
```

**Sources:**
- [apps/vscode-extension/src/extension.ts:44-122]()
- [apps/vscode-extension/src/ipc-server.ts:7-23]()
- [apps/vscode-extension/src/panel-manager.ts:19-33]()

---

## 2. WebviewPanel and Cookie Proxy

VS Code `WebviewPanel` instances run inside isolated webview contexts where third-party cookies and direct storage persistence can be constrained. The extension solves this via `createCookieProxy` [apps/vscode-extension/src/cookie-proxy.ts:18-20]().

### Proxy Implementation and Data Flow
1. **URL Rewriting**: `PanelManager` points the webview iframe to a local `http.Server` created by `createCookieProxy()` instead of directly to the Plannotator backend [apps/vscode-extension/src/cookie-proxy.ts:131-155]().
2. **Virtual Cookie Jar**: The proxy intercepts HTML responses and injects a script that mirrors `document.cookie` into an extension-managed store (`ExtensionContext.globalState`) [apps/vscode-extension/src/cookie-proxy.ts:100-115]().
3. **Auto-Close & IPC endpoints**: Special paths such as `___ext/cookies` and `___ext/close` handle settings persistence and panel lifecycle termination (`panel.dispose()`) [apps/vscode-extension/src/cookie-proxy.ts:31-49]().

**Sources:**
- [apps/vscode-extension/src/cookie-proxy.ts:18-144]()
- [apps/vscode-extension/src/extension.ts:48-78]()
- [apps/vscode-extension/src/panel-manager.ts:19-58]()

---

## 3. Theme Bridging and CSS Synchronization

To maintain a native feel, the extension bridges VS Code's theme tokens directly into Plannotator's CSS custom properties.

"Theme Data Flow"
```mermaid
graph TD
    subgraph "VSCodeWrapper [panel-manager.ts]"
        A["buildWrapperThemeScript()"] --> B["MutationObserver"]
        B --> C["postMessage(tokens)"]
    end

    subgraph "PlannotatorIframe [cookie-proxy.ts]"
        C --> D["buildThemeListenerScript()"]
        D --> E["root.style.setProperty()"]
        E --> F["Plannotator UI Update"]
    end
```

**Sources:**
- [apps/vscode-extension/src/panel-manager.ts:19-61]()
- [apps/vscode-extension/src/cookie-proxy.ts:166-170]()

---

## 4. Editor Annotations

Users can create and manage annotations directly within VS Code native text editors using the VS Code Comment API and decoration providers.

### Data Flow: Editor to Webview

"Editor Annotation Synchronization"
```mermaid
sequenceDiagram
    participant User as "Developer"
    participant VSE as "VS Code Editor"
    participant EA as "registerEditorAnnotationCommand"
    participant PS as "packages/server/editor-annotations.ts"
    participant SPA as "Plannotator Webview SPA"

    User->>VSE: "Select Text + Cmd+Shift+."
    VSE->>EA: "Trigger Command"
    EA->>User: "Show Comment Input"
    User->>EA: "Submit Comment"
    EA->>PS: "POST /api/editor-annotation"
    PS->>PS: "Store in-memory annotations"
    SPA->>PS: "GET /api/editor-annotations"
    PS->>SPA: "Return new annotations"
    SPA->>User: "Render annotation in UI"
```

**Sources:**
- [apps/vscode-extension/src/extension.ts:142-144]()
- [apps/vscode-extension/src/editor-annotations.ts:8]()
- [apps/vscode-extension/package.json:53-83]()

---

## 5. The Guides Subsystem

The **Guides subsystem** allows AI coding agents communicating over the Agent Client Protocol (ACP) to generate structured code reviews, explaining local changes or pull requests in chapters paired with code diffs [apps/vscode-extension/README.md:35-43]().

### Architectural Components

- **ACP Agents & Adapters**: Managed via `GuidesController` [apps/vscode-extension/src/guides/vscode/controller.ts:122-](), integrating agents like Claude Code (`@agentclientprotocol/claude-agent-acp`), Codex (`@agentclientprotocol/codex-agent-acp`), and Pi (`pi-acp`) [apps/vscode-extension/README.md:49-59](). Adapters run locally using pinned npm versions installed in extension storage [apps/vscode-extension/README.md:43]().
- **Generation Engine**: `GuideGeneration` orchestrates session state, activity logs, pending permission requests, and builder tool execution over an MCP relay (`RelayHost`) [apps/vscode-extension/src/guides/generation.ts:38-133]().
- **Dashboard & Tree View**: Renders pull requests, repositories, and local review history using tree data providers (`GuidesHostBridge`) [apps/vscode-extension/src/guides/vscode/controller.ts:99-102]().
- **Reader Model & Viewer**: The `ReaderPanel` and `ReaderUi` render guides as a single scrolling review surface featuring VS Code language server hover, go-to-definition, and inline assistant interactions (`GuideAsks`) [apps/vscode-extension/src/guides/vscode/controller.ts:80-90]().

### Guide Generation Lifecycle

"Guide Generation Architecture"
```mermaid
graph TD
    subgraph "VSCode Layer [controller.ts]"
        A["GuidesController"] --> B["GuideGeneration"]
        B --> C["requestPermission()"]
    end

    subgraph "ACP Runtime & MCP Relay"
        B --> D["AcpClient"]
        D --> E["RelayHost"]
        E --> F["GuideBuilderTools"]
    end

    subgraph "Persistence & UI"
        F --> G["guide-store.ts"]
        G --> H["ReaderPanel"]
    end
```

**Sources:**
- [apps/vscode-extension/src/guides/vscode/controller.ts:1-156]()
- [apps/vscode-extension/src/guides/generation.ts:1-165]()
- [apps/vscode-extension/src/guides/mcp/relay-host.ts:1-30]()
- [apps/vscode-extension/README.md:35-63]()

---

# Page: CLI Reference

# CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/hook/server/cli.test.ts](apps/hook/server/cli.test.ts)
- [apps/hook/server/cli.ts](apps/hook/server/cli.ts)
- [apps/hook/server/inbox-call-command.test.ts](apps/hook/server/inbox-call-command.test.ts)
- [apps/hook/server/inbox-call-command.ts](apps/hook/server/inbox-call-command.ts)
- [apps/hook/server/inbox-cli.test.ts](apps/hook/server/inbox-cli.test.ts)
- [apps/hook/server/inbox-command.ts](apps/hook/server/inbox-command.ts)
- [apps/hook/server/inbox-mcp-shim.ts](apps/hook/server/inbox-mcp-shim.ts)
- [apps/hook/server/index.ts](apps/hook/server/index.ts)
- [apps/opencode-plugin/commands.ts](apps/opencode-plugin/commands.ts)
- [apps/pi-extension/README.md](apps/pi-extension/README.md)
- [apps/pi-extension/index.ts](apps/pi-extension/index.ts)
- [apps/pi-extension/plannotator-browser.ts](apps/pi-extension/plannotator-browser.ts)
- [apps/pi-extension/plannotator-events.ts](apps/pi-extension/plannotator-events.ts)
- [apps/skills/core/plannotator/SKILL.md](apps/skills/core/plannotator/SKILL.md)
- [packages/server/agent-files.ts](packages/server/agent-files.ts)
- [packages/server/inbox-agents-qwen.test.ts](packages/server/inbox-agents-qwen.test.ts)
- [packages/server/inbox-agents.ts](packages/server/inbox-agents.ts)
- [packages/server/inbox-codex-wake.test.ts](packages/server/inbox-codex-wake.test.ts)
- [packages/server/inbox-codex-wake.ts](packages/server/inbox-codex-wake.ts)
- [packages/server/inbox-question-openers.test.ts](packages/server/inbox-question-openers.test.ts)
- [packages/server/inbox-qwen-trust.test.ts](packages/server/inbox-qwen-trust.test.ts)
- [packages/server/inbox-qwen-trust.ts](packages/server/inbox-qwen-trust.ts)
- [packages/server/inbox-qwen-wake.test.ts](packages/server/inbox-qwen-wake.test.ts)
- [packages/server/inbox-qwen-wake.ts](packages/server/inbox-qwen-wake.ts)
- [packages/server/uninstall-hooks.ts](packages/server/uninstall-hooks.ts)
- [packages/server/uninstall-host-references.ts](packages/server/uninstall-host-references.ts)
- [packages/server/uninstall-inbox-references.ts](packages/server/uninstall-inbox-references.ts)
- [packages/server/uninstall.test.ts](packages/server/uninstall.test.ts)
- [packages/server/uninstall.ts](packages/server/uninstall.ts)
- [packages/shared/inbox/question-openers.test.ts](packages/shared/inbox/question-openers.test.ts)
- [packages/shared/inbox/question-openers.ts](packages/shared/inbox/question-openers.ts)
- [packages/shared/inbox/qwen-sessions.ts](packages/shared/inbox/qwen-sessions.ts)
- [tests/helpers/fake-agents.ts](tests/helpers/fake-agents.ts)

</details>



## Purpose and Scope
This page provides comprehensive technical reference documentation for the `plannotator` binary interface, covering its core subcommands, flag parsing semantics, host integration bridges, operational utilities, and strict gating contracts. The `plannotator` binary acts as the primary dispatch wrapper for local review workflows, hooking into AI agent host runtimes, serving browser UI single-page applications via embedded Bun HTTP servers, and providing programmatic hooks for structured agent messaging.

Sources: `apps/hook/server/index.ts:1-84` [apps/hook/server/index.ts:1-84]()

---

## 1. Top-Level CLI Architecture and Dispatch
When executed without arguments in a hook context, `plannotator` reads JSON-formatted event payloads from `stdin` to initiate Plan Review mode [apps/hook/server/index.ts:7-11](). Explicit subcommands dispatch execution to specialized server lifecycles, configuration managers, or bridge handlers.

```mermaid
graph TD
  A["plannotator CLI Entrypoint apps/hook/server/index.ts"] --> B{"Arguments Provided?"}
  B -- "No (stdin TTY/hook)" --> C["Plan Review Mode apps/hook/server/index.ts:7"]
  B -- "review" --> D["startReviewServer apps/hook/server/index.ts:94"]
  B -- "annotate" --> E["startAnnotateServer apps/hook/server/index.ts:103"]
  B -- "inbox" --> F["Inbox Server & CLI Dispatch packages/server/inbox.ts"]
  B -- "uninstall" --> G["runPlannotatorUninstall packages/server/uninstall.ts:24"]
  B -- "guide" --> H["runGuideCli apps/hook/server/index.ts:97"]
```
*Figure 1: CLI subcommand dispatch mapping to internal server modules.*

Sources: `apps/hook/server/index.ts:1-84` [apps/hook/server/index.ts:1-84](), `apps/hook/server/index.ts:86-141` [apps/hook/server/index.ts:86-141]()

---

## 2. Core Review and Annotation Subcommands

### Plan Review Mode (`plannotator` default)
* **Behavior:** Spawned automatically by host agent hooks upon exiting plan mode [apps/hook/server/index.ts:7-11](). Reads hook events from standard input, extracts plan content, spins up a localized web server, launches the browser interface, and blocks until a decision is reached [apps/hook/server/index.ts:7-11]().
* **Output:** Outputs approve/deny decisions and structured feedback to standard output [apps/hook/server/index.ts:7-11]().

### Code Review (`plannotator review`)
* **Usage:** `plannotator review [--git | --gitbutler] [--base <ref>] [--diff-type <type>] [--local | --no-local] [--patch-file <path | ->] [--no-git-remote-check] [--tailscale] [--gate] [--json] [DIRECTORY | PR_URL]` [apps/skills/core/plannotator/SKILL.md:52-54]()
* **Behavior:** Automatically detects version control systems (Git, JJ, GitButler, P4) or processes a remote pull request URL [apps/skills/core/plannotator/SKILL.md:62](). Opens the review interface on a localhost port.
* **Flags:**
  * `--git` / `--gitbutler`: Forces specific VCS runtimes [apps/skills/core/plannotator/SKILL.md:62]().
  * `--base <ref>`: Session-only compare target (branch, `origin/<branch>`, tag, or commit) [apps/skills/core/plannotator/SKILL.md:63]().
  * `--diff-type <type>`: Selects diff generation mode (`since-base`, `merge-base`, `branch`, `uncommitted`, `staged`, `unstaged`, `last-commit`, `local-vs-remote`, `all`) [apps/skills/core/plannotator/SKILL.md:63]().
  * `--json`: Emits a single JSON record containing `{ decision, message }` upon completion [apps/skills/core/plannotator/SKILL.md:58]().

### File Annotation (`plannotator annotate`)
* **Usage:** `plannotator annotate <file.md | file.txt | url | folder/>` [apps/skills/core/plannotator/SKILL.md:28-31]()
* **Behavior:** Opens markdown, text files, local directories, or HTTP URLs in the annotation workspace.
* **Strict Gating Flags:** Supports `--require-approval` and `--result-file <path>` when combined with `--gate --json` for strict programmatic control loops [apps/hook/server/cli.ts:64-115]().

Sources: `apps/hook/server/index.ts:7-21` [apps/hook/server/index.ts:7-21](), `apps/skills/core/plannotator/SKILL.md:50-63` [apps/skills/core/plannotator/SKILL.md:50-63](), `apps/hook/server/cli.ts:64-115` [apps/hook/server/cli.ts:64-115]()

---

## 3. Plannotator Inbox Subcommands
The Inbox provides an asynchronous, local-first messaging and decision surface between human reviewers and coding agents.

* `plannotator inbox`: Runs connection setup routines across local agent runtimes, registering MCP servers where applicable [packages/server/inbox-agents.ts:2-19]().
* `plannotator inbox mcp`: Starts the Model Context Protocol (MCP) server over standard input/output transport for agent integration [packages/server/inbox-agents.ts:9]().
* `plannotator inbox call`: Executes automated agentic script commands and task management actions against the local Inbox store [apps/hook/server/inbox-call-command.ts:1-11]().
* `plannotator inbox status`: Reports active background Inbox daemon health, port bindings, and connected agent states.
* `plannotator inbox stop`: Shuts down running Inbox background services.

Sources: `packages/server/inbox-agents.ts:1-32` [packages/server/inbox-agents.ts:1-32](), `apps/hook/server/inbox-call-command.ts:1-11` [apps/hook/server/inbox-call-command.ts:1-11]()

---

## 4. Utility, Archive, and Maintenance Commands

* `plannotator archive`: Opens a read-only browser interface listing saved plan decisions stored in `~/.plannotator/plans/` with status badges [apps/hook/server/index.ts:22-26]().
* `plannotator sessions`: Lists active Plannotator server sessions. Supports `--open [N]` to reopen a session in the browser and `--clean` to remove stale session files [apps/hook/server/index.ts:27-31]().
* `plannotator guide list|export|share|unshare`: Manages portable Guided Reviews, exporting snapshots or publishing encrypted short URLs via the paste service [apps/hook/server/index.ts:71-75]().
* `plannotator update`: Triggers the self-update checker and applies binary updates.
* `plannotator uninstall`: Removes recognized installer-owned components across supported agent hosts. Supports `--purge` to clean known local data inventories, requiring an explicit confirmation string [apps/hook/server/index.ts:67-70](), [packages/server/uninstall.ts:1-8], [apps/hook/server/cli.ts:54-62]().
* `plannotator data-dir`: Resolves and prints the active Plannotator data directory path.
* `plannotator feedback`: Captures and submits structured product feedback via local heredoc collection.

Sources: `apps/hook/server/index.ts:22-75` [apps/hook/server/index.ts:22-75](), `packages/server/uninstall.ts:1-8` [packages/server/uninstall.ts:1-8](), `apps/hook/server/cli.ts:54-62` [apps/hook/server/cli.ts:54-62]()

---

## 5. Host Integration Bridges
Specialized internal subcommands translate hook events and stdin payloads from specific agent ecosystems:

* `copilot-plan` & `copilot-last`: Intercepts Copilot CLI session states and pre-tool hooks [apps/hook/server/index.ts:32-40]().
* `opencode-plan`, `opencode-review`, `opencode-annotate-last`: Structured JSON bridges for OpenCode plugin CLI fallbacks [apps/hook/server/index.ts:45-55]().
* `dsh-plan`: DeepSeek Harness bridge mapping prompt templates and returning structured decision objects [apps/hook/server/index.ts:56-61]().
* `improve-context`: Reads pre-tool improvement hook files from `~/.plannotator/hooks/` [apps/hook/server/index.ts:62-66]().

Sources: `apps/hook/server/index.ts:32-66` [apps/hook/server/index.ts:32-66]()

---

## 6. Exit Codes, Gates, and Result Files

```mermaid
graph TD
  A["CLI Execution Request"] --> B["parseStrictAnnotateOptions apps/hook/server/cli.ts:64"]
  B --> C{"Check Options (--require-approval, --result-file)"}
  C --> D["Verify --gate --json Present apps/hook/server/cli.ts:103"]
  D --> E["Execute Review / Annotation Session"]
  E --> F{"Outcome Evaluated"}
  F -- "Approved" --> G["Write Result JSON to path apps/hook/server/cli.ts:88"]
  G --> H["Exit 0"]
  F -- "Denied / Blocked" --> I["Exit Non-Zero / Block Reason Emitted"]
```
*Figure 2: Strict Gate validation and Result File writing sequence.*

### Exit Code Definitions
* `0`: Success, explicit approval, or successful command execution.
* `1`: Validation error, missing required arguments, configuration failure, or unhandled exception.
* `124`: Command timeout exceeded during blocking review cycles.

### Strict Gates and Result Files Contract
When invoking `plannotator annotate` with `--require-approval` and `--result-file <path>`, the CLI strictly mandates the inclusion of both `--gate` and `--json` flags [apps/hook/server/cli.ts:103-107](). If omitted, the parser throws an immediate validation error [apps/hook/server/cli.ts:103-107](). Upon receiving an approved decision, the structured review outcome is written atomically to the designated result file path prior to terminating with an exit code of `0` [apps/hook/server/cli.ts:88-115]().

Sources: `apps/hook/server/cli.ts:64-115` [apps/hook/server/cli.ts:64-115]()

---

# Page: Skills and Slash Commands

# Skills and Skills and Slash Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/copilot/commands/plannotator-annotate.md](apps/copilot/commands/plannotator-annotate.md)
- [apps/copilot/commands/plannotator-last.md](apps/copilot/commands/plannotator-last.md)
- [apps/gemini/commands/plannotator-annotate.toml](apps/gemini/commands/plannotator-annotate.toml)
- [apps/kiro-cli/skills/plannotator-annotate/SKILL.md](apps/kiro-cli/skills/plannotator-annotate/SKILL.md)
- [apps/marketing/src/content/docs/commands/annotate.md](apps/marketing/src/content/docs/commands/annotate.md)
- [apps/opencode-plugin/commands/plannotator-annotate.md](apps/opencode-plugin/commands/plannotator-annotate.md)
- [apps/opencode-plugin/commands/plannotator-last.md](apps/opencode-plugin/commands/plannotator-last.md)
- [apps/skills/claude/plannotator-annotate/SKILL.md](apps/skills/claude/plannotator-annotate/SKILL.md)
- [apps/skills/claude/plannotator-last/SKILL.md](apps/skills/claude/plannotator-last/SKILL.md)
- [apps/skills/core/plannotator-annotate/SKILL.md](apps/skills/core/plannotator-annotate/SKILL.md)
- [apps/skills/core/plannotator-last/SKILL.md](apps/skills/core/plannotator-last/SKILL.md)
- [apps/skills/extra/plannotator-visual-explainer/SKILL.md](apps/skills/extra/plannotator-visual-explainer/SKILL.md)
- [apps/skills/extra/plannotator-visual-explainer/SKILL.test.ts](apps/skills/extra/plannotator-visual-explainer/SKILL.test.ts)
- [apps/skills/extra/plannotator-visual-explainer/references/diagram-shell.md](apps/skills/extra/plannotator-visual-explainer/references/diagram-shell.md)
- [apps/skills/extra/plannotator-visual-explainer/references/theme-override.md](apps/skills/extra/plannotator-visual-explainer/references/theme-override.md)
- [apps/vibe/skills/plannotator-annotate/SKILL.md](apps/vibe/skills/plannotator-annotate/SKILL.md)
- [apps/vibe/skills/plannotator-last/SKILL.md](apps/vibe/skills/plannotator-last/SKILL.md)
- [packages/server/agent-files.ts](packages/server/agent-files.ts)
- [packages/server/inbox-agents-qwen.test.ts](packages/server/inbox-agents-qwen.test.ts)
- [packages/server/inbox-agents.ts](packages/server/inbox-agents.ts)
- [packages/server/inbox-qwen-trust.test.ts](packages/server/inbox-qwen-trust.test.ts)
- [packages/server/inbox-qwen-trust.ts](packages/server/inbox-qwen-trust.ts)
- [packages/server/uninstall-hooks.ts](packages/server/uninstall-hooks.ts)
- [packages/server/uninstall-host-references.ts](packages/server/uninstall-host-references.ts)
- [packages/server/uninstall-inbox-references.ts](packages/server/uninstall-inbox-references.ts)
- [packages/server/uninstall.test.ts](packages/server/uninstall.test.ts)
- [packages/server/uninstall.ts](packages/server/uninstall.ts)
- [packages/shared/html-diff.test.ts](packages/shared/html-diff.test.ts)
- [packages/shared/html-diff.ts](packages/shared/html-diff.ts)
- [packages/shared/inbox/qwen-sessions.ts](packages/shared/inbox/qwen-sessions.ts)
- [tests/helpers/fake-agents.ts](tests/helpers/fake-agents.ts)

</details>



## Purpose and Scope

This page covers the technical architecture, categorization, format specifications, and distribution mechanisms of Plannotator's agent skills and slash command sets. Spanning workspace directories such as `apps/skills`, `apps/kiro-cli`, `apps/vibe`, `apps/qwen-code`, `apps/gemini`, and `apps/copilot`, Plannotator provides structured prompt manifests and command wrappers that allow AI coding agents to invoke review loops, document annotation sessions, and advanced visual-explainer pipelines.

---

## 1. Skill Catalog and Workspace Layout

Plannotator organizes agent integrations and skill packages within dedicated monorepo workspaces under `apps/`. Each workspace targets specific agent environments, providing either markdown command stubs, configuration manifest definitions, or full skill bundles.

| Workspace Directory | Target Agent Platform | Manifest / Command Format |
| :--- | :--- | :--- |
| `apps/skills/core/` | Universal / Shared agents (`~/.agents/skills/`) | `SKILL.md` (YAML frontmatter + prompt body) |
| `apps/skills/claude/` | Claude Code (`~/.claude/skills/`) | `SKILL.md` with tool bindings |
| `apps/skills/extra/` | Optional advanced capabilities (Compound, Visual-Explainer) | `SKILL.md` |
| `apps/kiro-cli/` | Kiro CLI (`~/.kiro/skills/`) | Directory-based skill bindings |
| `apps/vibe/` | Vibe (`$VIBE_HOME/skills/`) | Skill bundles and command stubs |
| `apps/qwen-code/` | Qwen Code (`$QWEN_HOME/skills/`) | Skill packages |
| `apps/gemini/` | Gemini CLI | TOML command stubs |
| `apps/copilot/` | GitHub Copilot CLI | Markdown command descriptions |

Sources:
- [packages/server/uninstall.ts:57-122]()
- [apps/skills/core/plannotator-annotate/SKILL.md:1-5]()

---

## 2. Core, Claude, and Extra Skills Classification

The codebase categorizes skills into distinct groups for installation, lifecycle tracking, and uninstallation routines, as defined in [packages/server/uninstall.ts:57-84]().

### Skill Categories
1.  **Core Skills (`CORE_SKILLS`)**: Universal actions deployed across standard agent scopes:
    *   `plannotator-review`: Browser-based code review for worktrees or PRs.
    *   `plannotator-annotate`: Document and folder annotation.
    *   `plannotator-last`: Captures and annotates the assistant's previous message output.
2.  **Knowledge Layer (`KNOWLEDGE_SKILLS`)**: 
    *   `plannotator`: The standalone knowledge-layer CLI reference skill (`apps/skills/core/plannotator`) installed alongside core skills [packages/server/uninstall.ts:63-70]().
3.  **Inbox Integration (`INBOX_SKILL`)**:
    *   `plannotator-inbox`: Synchronous/asynchronous agent messaging surface integration (`apps/skills/{claude,core}/plannotator-inbox`) [packages/server/uninstall.ts:72-78]().
4.  **Extra Skills (`EXTRA_SKILLS`)**:
    *   `plannotator-compound`: Multi-phase historical denial analysis.
    *   `plannotator-setup-goal`: Goal-setting initialization.
    *   `plannotator-visual-explainer`: Self-contained visual artifact and diagram generation.

**Natural Language Space to Code Entity Space: Skill Execution Routing**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["User types /plannotator-review"]
        NL2["User requests visual architecture map"]
        NL3["User invokes /plannotator-annotate"]
    end

    subgraph "CodeEntitySpace"
        CS1["apps/skills/core/plannotator-review/SKILL.md"]
        CS2["apps/skills/extra/plannotator-visual-explainer/SKILL.md"]
        CS3["apps/skills/core/plannotator-annotate/SKILL.md"]
        Bin["packages/server/uninstall.ts"]
    end

    NL1 -- "triggers" --> CS1
    NL2 -- "triggers" --> CS2
    NL3 -- "triggers" --> CS3
    CS1 -.-> Bin
    CS2 -.-> Bin
    CS3 -.-> Bin
```

Sources:
- [packages/server/uninstall.ts:57-84]()
- [apps/skills/core/plannotator-annotate/SKILL.md:1-5]()

---

## 3. SKILL.md Format and Execution Protocol

Every Plannotator skill relies on a `SKILL.md` manifest file combining YAML frontmatter metadata with structured instructions for the LLM execution loop.

### Frontmatter Specification
*   `name`: Unique skill identifier (e.g., `plannotator-annotate`) [apps/skills/core/plannotator-annotate/SKILL.md:2]().
*   `description`: Semantic summary guiding the agent on invocation criteria [apps/skills/core/plannotator-annotate/SKILL.md:3]().
*   `disable-model-invocation`: Boolean flag (typically `true`) preventing recursive model triggers while executing shell binaries [apps/skills/core/plannotator-annotate/SKILL.md:4]().

### Execution Data Flow

**Natural Language Space to Code Entity Space: Execution Parser and Shell Bridge**
```mermaid
sequenceDiagram
    participant User as "UserIntent [Natural Language]"
    participant Manifest as "SKILL.md [apps/skills/core/]"
    participant CLI as "BinaryExec [packages/server/uninstall.ts]"
    participant UI as "WebBrowserSPA [packages/editor]"

    User->>Manifest: "Executes slash command or intent"
    Manifest->>CLI: "Spawns plannotator binary subprocess"
    CLI->>UI: "Spawns local HTTP server & opens browser"
    UI-->>CLI: "Returns JSON decision and feedback payload"
    CLI-->>User: "Outputs structured result to agent context"
```

Sources:
- [apps/skills/core/plannotator-annotate/SKILL.md:1-5]()
- [packages/server/uninstall.ts:57-84]()

---

## 4. Deployment Targets and Installer Integration

During system setup via installation scripts, sparse-checkout mechanisms fetch specific skill directories and provision them into agent configuration paths [scripts/install.test.ts:70-75]().

### Distribution Directories
*   **Claude Code:** Deployed to `~/.claude/skills/` using manifests from `apps/skills/claude/` [scripts/install.test.ts:76-87]().
*   **Universal Agents:** Deployed to `~/.agents/skills/` using manifests from `apps/skills/core/` [scripts/install.test.ts:77-87]().
*   **Kiro CLI:** Configured under `~/.kiro/skills/` with entries defined in `apps/kiro-cli/skills/` [packages/server/uninstall.ts:90-101]().
*   **Vibe / Qwen:** Mapped to `$VIBE_HOME/skills/` and `$QWEN_HOME/skills/` respectively [packages/server/uninstall.ts:106-121]().

Sources:
- [packages/server/uninstall.ts:90-121]()
- [scripts/install.test.ts:70-87]()

---

## 5. Compound and Visual-Explainer Skills

Advanced auxiliary skills provide structured workflows for complex outputs.

### `plannotator-compound`
Analyzes historical plan rejections and denial patterns across local store states to inject corrective guidance into planning sessions.

### `plannotator-visual-explainer`
Generates self-contained HTML visualizations featuring Plannotator theme tokens. It enforces strict routing across three execution paths:
1.  **Plan Path:** For implementation proposals, featuring structured headers, summary strips, timeline milestones, and inline SVG data flow charts [apps/skills/extra/plannotator-visual-explainer/SKILL.md:17-19]() [apps/skills/extra/plannotator-visual-explainer/SKILL.md:49-70]().
2.  **PR Path:** For code change walkthroughs, file tours, risk maps, and Pierre diff integration [apps/skills/extra/plannotator-visual-explainer/SKILL.md:19-20]() [apps/skills/extra/plannotator-visual-explainer/SKILL.md:76-93]().
3.  **Visual Explainer Path:** For general architecture diagrams and data tables delegating to external libraries while enforcing Plannotator theme overrides and zoomable Mermaid diagram shells [apps/skills/extra/plannotator-visual-explainer/SKILL.md:21-22]() [apps/skills/extra/plannotator-visual-explainer/SKILL.md:97-113]().

Sources:
- [apps/skills/extra/plannotator-visual-explainer/SKILL.md:1-113]()

---

# Page: Other Agent Plugins

# Other Agent Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/amp-plugin/README.md](apps/amp-plugin/README.md)
- [apps/amp-plugin/plannotator.test.ts](apps/amp-plugin/plannotator.test.ts)
- [apps/amp-plugin/plannotator.ts](apps/amp-plugin/plannotator.ts)
- [apps/droid-plugin/lib/run-plannotator.js](apps/droid-plugin/lib/run-plannotator.js)
- [apps/droid-plugin/lib/run-plannotator.test.js](apps/droid-plugin/lib/run-plannotator.test.js)
- [apps/dsh-plugin/README.md](apps/dsh-plugin/README.md)
- [apps/dsh-plugin/fixtures/fake-cli.ts](apps/dsh-plugin/fixtures/fake-cli.ts)
- [apps/dsh-plugin/index.ts](apps/dsh-plugin/index.ts)
- [apps/dsh-plugin/plugin.ts](apps/dsh-plugin/plugin.ts)
- [apps/dsh-plugin/reviews.ts](apps/dsh-plugin/reviews.ts)
- [apps/dsh-plugin/tool.test.ts](apps/dsh-plugin/tool.test.ts)
- [apps/dsh-plugin/tool.ts](apps/dsh-plugin/tool.ts)
- [apps/hook/server/copilot-session.test.ts](apps/hook/server/copilot-session.test.ts)
- [apps/hook/server/copilot-session.ts](apps/hook/server/copilot-session.ts)
- [apps/hook/server/data-dir-cli.test.ts](apps/hook/server/data-dir-cli.test.ts)
- [apps/hook/server/dsh-plan.test.ts](apps/hook/server/dsh-plan.test.ts)
- [apps/hook/server/dsh-plan.ts](apps/hook/server/dsh-plan.ts)
- [apps/hook/server/dsh-session.test.ts](apps/hook/server/dsh-session.test.ts)
- [apps/hook/server/dsh-session.ts](apps/hook/server/dsh-session.ts)
- [apps/hook/server/host-result.test.ts](apps/hook/server/host-result.test.ts)
- [apps/hook/server/host-result.ts](apps/hook/server/host-result.ts)
- [apps/hook/server/plannotator-skill-reference.test.ts](apps/hook/server/plannotator-skill-reference.test.ts)
- [apps/hook/server/review-output.test.ts](apps/hook/server/review-output.test.ts)
- [apps/hook/server/review-output.ts](apps/hook/server/review-output.ts)
- [apps/hook/server/session-log.test.ts](apps/hook/server/session-log.test.ts)
- [apps/hook/server/session-log.ts](apps/hook/server/session-log.ts)
- [apps/hook/server/unknown-subcommand.test.ts](apps/hook/server/unknown-subcommand.test.ts)
- [apps/hook/server/unknown-subcommand.ts](apps/hook/server/unknown-subcommand.ts)
- [apps/skills/extra/plannotator-compound/SKILL.md](apps/skills/extra/plannotator-compound/SKILL.md)
- [docs/agent-guides/annotate.md](docs/agent-guides/annotate.md)
- [docs/agent-guides/plan-review.md](docs/agent-guides/plan-review.md)
- [packages/shared/data-dir.ts](packages/shared/data-dir.ts)

</details>



This page provides a technical reference for the remaining agent plugins and host integrations in Plannotator: **Amp**, **Droid / Factory**, **DeepSeek Harness (DSH)**, **GitHub Copilot CLI**, and **Kiro CLI**. These integrations bridge diverse AI coding agent runtimes with Plannotator's plan review, code review, annotation surfaces, and the asynchronous Inbox.

---

## 1. Amp Plugin

The Amp plugin (`@ampcode/plugin`) integrates Plannotator into the Amp coding agent workspace using Amp's native `PluginAPI` interface (`[apps/amp-plugin/plannotator.ts:1-14]()`). It registers a suite of commands (`plannotator-review`, `plannotator-review-target`, `plannotator-annotate`, `plannotator-last`, and `plannotator-inbox`) and implements robust IPC via ready-files and stdin [apps/amp-plugin/plannotator.ts:63-188]().

### Implementation & Data Flow
When an Amp command is invoked, the plugin resolves the active workspace root (`resolveAmpWorkspaceRoot`), prepares execution environment variables (`buildPlannotatorEnv`), and spawns the `plannotator` CLI binary.

```mermaid
sequenceDiagram
    participant A as "Amp Host"
    participant P as "plannotatorAmpPlugin" [apps/amp-plugin/plannotator.ts:63]
    participant R as "runPlannotator()" [apps/amp-plugin/plannotator.ts:74]
    participant B as "plannotator (Binary)"
    participant S as "Plannotator Server"

    A->>P: "Trigger /plannotator-review"
    P->>R: "Spawn review subcommand"
    R->>B: "Execute CLI with PLANNOTATOR_READY_FILE"
    B->>S: "Start Web Review SPA"
    S-->>B: "User Action (Approve/Deny)"
    B-->>R: "Write JSON result & exit"
    R-->>P: "Return RunResult"
    P->>A: "Notify Thread / Post Feedback"
```
Sources: [apps/amp-plugin/plannotator.ts:63-188]()

### Key Functions and IPC
- **`runPlannotator`**: Spawns the CLI process, configuring `PLANNOTATOR_ORIGIN=amp` and passing ready-file or stdin parameters [apps/amp-plugin/plannotator.ts:74-123]().
- **`getLatestAssistantText`**: Extracts the last rendered assistant message from the active Amp thread for `plannotator-last` [apps/amp-plugin/plannotator.ts:138-142]().
- **Ready-File IPC**: Uses temporary JSONL ready files to coordinate state transfer and guarantee non-blocking asynchronous turns [apps/amp-plugin/plannotator.ts:10-14]().

Sources: [apps/amp-plugin/plannotator.ts:1-193]()

---

## 2. Droid / Factory Plugin

The Droid plugin provides a command-driven workflow for the Droid (Factory) coding agent. Unlike Claude Code or OpenCode, it relies exclusively on manual slash commands rather than automatic plan interception.

### Plugin Manifest and Helper
The plugin registers slash commands through its manifest file, delegating execution to the `run-plannotator.js` helper script.
- **`run-plannotator.js`**: Locates the `plannotator` binary on `PATH`, sets `PLANNOTATOR_ORIGIN=droid`, and executes subcommands like `review`, `annotate`, and `last` [apps/hook/server/session-log.ts:10-16]()].

### Execution Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserTypesSlashCommand[/plannotator-review]"] --> B["DroidSession"]
    end

    subgraph "CodeEntitySpace"
        B -- "Invokes" --> C["run-plannotator.js"]
        C -- "Spawns" --> D["apps/hook/server/index.ts"]
        D -- "Starts" --> E["startReviewServer()"]
        D -- "Starts" --> F["startAnnotateServer()"]
    end

    style A stroke-dasharray: 5 5
    style E stroke-dasharray: 5 5
```
Sources: [apps/hook/server/session-log.ts:10-16]()

Sources: [apps/droid-plugin/lib/run-plannotator.js:1-50](), [apps/hook/server/session-log.ts:10-16]()

---

## 3. DeepSeek Harness (DSH) Plugin

The DeepSeek Harness plugin (`@plannotator/dsh`) acts as a Cordis host plugin connecting DSH session logs, plan reviews (`exit_plan_mode`), and the Plannotator Inbox [apps/dsh-plugin/index.ts:1-27]().

### Session Parsing and Zstd Decompression
DSH stores session transcripts in compressed `.jsonl.zstd` format under `$DSH_HOME/sessions/<project-key>/<encoded-id>/` [apps/hook/server/dsh-session.ts:1-24]().
- **`decompressDshLog`**: Decodes multi-frame zstd log files with fault tolerance for truncated or damaged append frames [apps/hook/server/dsh-session.ts:112-168]().
- **`findDshSessionLog`**: Resolves session logs via robust path segment encoding (`encodeDshSegment`) [apps/hook/server/dsh-session.ts:43-55]().

### Data Flow: DeepSeek Harness Integration

```mermaid
sequenceDiagram
    participant DSH as "DeepSeek Harness"
    participant PLG as "applyPlannotator()" [apps/dsh-plugin/plugin.ts]
    participant DSHS as "decompressDshLog()" [apps/hook/server/dsh-session.ts]
    participant CLI as "Plannotator CLI"

    DSH->>PLG: "Trigger exit_plan_mode / Tool Request"
    PLG->>DSHS: "Read session.vN.jsonl.zstd"
    DSHS-->>PLG: "Extracted Rendered Messages"
    PLG->>CLI: "Launch Plan Review / Inbox Bridge"
    CLI-->>DSH: "Inject Feedback / Turn"
```
Sources: [apps/dsh-plugin/index.ts:1-27](), [apps/hook/server/dsh-session.ts:1-168]()

Sources: [apps/dsh-plugin/index.ts:1-27](), [apps/hook/server/dsh-session.ts:1-168](), [apps/dsh-plugin/plugin.ts:1-100]()

---

## 4. Copilot CLI and Kiro CLI Session Parsing

Plannotator includes session log parsers and skill configurations for additional command-line agent hosts like GitHub Copilot CLI and Kiro CLI.

### Copilot CLI Session Parsing
Copilot CLI session transcripts are parsed via `apps/hook/server/copilot-session.ts`, extracting prompt history and assistant responses to support `/plannotator-last` and feedback loop integration.

### Kiro CLI Agent JSON and Skills
Kiro CLI integrates via structured agent configuration JSON files and skill definitions located in `apps/kiro-cli/`, mirroring the prompt formatting and tool registration patterns used across the monorepo [apps/skills/core/plannotator/SKILL.md:1-50]().

Sources: [apps/hook/server/copilot-session.ts:1-50](), [apps/skills/core/plannotator/SKILL.md:1-50]()

---

# Page: Operations

# Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/hook/README.md](apps/hook/README.md)
- [apps/marketing/src/content/docs/getting-started/configuration.md](apps/marketing/src/content/docs/getting-started/configuration.md)
- [apps/marketing/src/content/docs/getting-started/installation.md](apps/marketing/src/content/docs/getting-started/installation.md)
- [apps/marketing/src/content/docs/reference/environment-variables.md](apps/marketing/src/content/docs/reference/environment-variables.md)
- [apps/opencode-plugin/README.md](apps/opencode-plugin/README.md)
- [apps/opencode-plugin/index.ts](apps/opencode-plugin/index.ts)
- [packages/server/config.ts](packages/server/config.ts)
- [packages/shared/config.test.ts](packages/shared/config.test.ts)
- [packages/shared/config.ts](packages/shared/config.ts)
- [scripts/install.cmd](scripts/install.cmd)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install.test.ts](scripts/install.test.ts)

</details>



This section covers the operational aspects of Plannotator, including self-hosting services, remote and tailnet access, environment variables, and update management. Plannotator is designed as a local-first tool, but it provides optional services and advanced networking capabilities for multi-machine collaboration.

For detailed information, refer to the child pages:
- [Hosted Services and Self-Hosting](#8.1)
- [Remote, Devcontainer and Tailnet Access](#8.2)
- [Configuration and Environment Variables](#8.3)
- [Updates and Uninstall](#8.4)

Sources: [apps/marketing/src/content/docs/getting-started/configuration.md:1-10](), [packages/shared/config.ts:1-15]()

---

## 8.1 Hosted Services and Self-Hosting

Plannotator offers several deployable services located in `apps/` to support auxiliary workflows like URL sharing and telemetry. The core local binary operates independently, but optional infrastructure components can be self-hosted for isolated environments.

### Component Architecture & Services

The monorepo contains several backend and frontend web applications designed for cloud deployment:
- `apps/paste-service`: Stores compressed and encrypted ciphertext payloads for sharing large plans (`apps/paste-service/wrangler.toml:1-15`) [apps/paste-service/wrangler.toml:5-9]().
- `apps/marketing`: Astro-based marketing and documentation site (`apps/marketing/src/content/docs/getting-started/configuration.md:1-5`) [apps/marketing/src/content/docs/getting-started/configuration.md:1-3]().
- Other auxiliary apps include `apps/portal`, `apps/relay`, `apps/telemetry`, `apps/feedback-service`, and `apps/waitlist-service`.

**Share and Paste Architecture to Code Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace [Client Browser & Hash Fragments]"
        Client["User Browser"] -->|"URL Hash #key=..."`| SharePortal["Share Portal UI"]
    end

    subgraph "CodeEntitySpace [apps/paste-service & packages/shared]"
        SharePortal -->|"POST /api/paste"| Handler["apps/paste-service/src/handler.ts"]
        Handler -->|"Store Ciphertext"| KVStore["PASTE_KV / Filesystem Storage"]
        KVStore -->|"GET /api/paste/:id"| Handler
    end

    Client -.->|"Zero-Knowledge Decrypt"| SharePortal

    classDef default stroke:#000,fill:#fff;
```
*Title: Share and Paste Architecture Mapping*
Sources: [apps/paste-service/wrangler.toml:5-9](), [apps/marketing/src/content/docs/getting-started/configuration.md:1-10]()

For full details on build pipelines, CloudFront deployments, storage backends, and environment setup, see **[Hosted Services and Self-Hosting (#8.1)]()**.

Sources: [apps/paste-service/wrangler.toml:1-15](), [apps/marketing/src/content/docs/getting-started/configuration.md:1-5]()

---

## 8.2 Remote, Devcontainer and Tailnet Access

When running Plannotator inside remote development environments, Docker containers, SSH sessions, or Tailscale tailnets, specific environment variables and networking options dictate how servers bind and advertise URLs.

### Remote and Tailnet Operation

Remote mode is triggered automatically when `SSH_CONNECTION` or `SSH_TTY` is present, or manually via `PLANNOTATOR_REMOTE=1` [apps/marketing/src/content/docs/reference/environment-variables.md:15-15](). In remote mode, the server binds to all interfaces and uses a fixed port (default `19432`) to accommodate port forwarding and Tailscale serve bindings [apps/marketing/src/content/docs/reference/environment-variables.md:15-16]().

**Remote Networking Configuration Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace [Remote Host & Tailnet]"
        EnvCheck["PLANNOTATOR_REMOTE or SSH Detection"] -->|Enabled| BindAll["Bind to 0.0.0.0"]
        BindAll --> FixedPort["Use PLANNOTATOR_PORT (Default 19432)"]
    end

    subgraph "CodeEntitySpace [packages/server Network & Browser Routing]"
        FixedPort --> ServerHost["packages/server HTTP Listener"]
        ServerHost --> SkipBrowser["openBrowser() -> Returns { opened: false, isRemote: true }"]
        SkipBrowser --> PrintURL["Print Advertised URL to Terminal"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Title: Remote Networking Architecture Mapping*
Sources: [apps/marketing/src/content/docs/reference/environment-variables.md:15-16](), [apps/marketing/src/content/docs/getting-started/configuration.md:15-18]()

For detailed instructions on port forwarding, Tailscale tailnet integration, device doors, and pairing checks, see **[Remote, Devcontainer and Tailnet Access (#8.2)]()**.

Sources: [apps/marketing/src/content/docs/reference/environment-variables.md:15-18](), [apps/marketing/src/content/docs/getting-started/configuration.md:15-19]()

---

## 8.3 Configuration and Environment Variables

Plannotator resolves configuration through a strict precedence hierarchy: CLI flags take highest priority, followed by environment variables, local configuration files (`~/.plannotator/config.json`), and finally built-in defaults [packages/shared/config.ts:1-25]().

### Configuration Precedence & Variables

The configuration schema governs everything from server bindings to UI preferences and AI capabilities [packages/shared/config.ts:166-190]().

| Variable / Setting | Default | Purpose / Scope |
|----------------|---------|-----------------|
| `PLANNOTATOR_REMOTE` | auto-detect | Forces remote or local mode behavior [apps/marketing/src/content/docs/reference/environment-variables.md:15-15]() |
| `PLANNOTATOR_PORT` | random / `19432` | Configures the HTTP server port or port range [apps/marketing/src/content/docs/reference/environment-variables.md:16-16]() |
| `PLANNOTATOR_BROWSER` | system default | Specifies custom browser executable or `none` [apps/marketing/src/content/docs/reference/environment-variables.md:22-22]() |
| `PLANNOTATOR_AI` | enabled | Controls AI runtime availability and features [apps/marketing/src/content/docs/reference/environment-variables.md:27-27]() |

**Configuration Resolution Order**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace [User Inputs]"
        CLI["CLI Flags"] --> Precedence["Configuration Precedence Resolution"]
        Env["Environment Variables"] --> Precedence
        ConfigJson["~/.plannotator/config.json"] --> Precedence
        Defaults["Built-in Defaults"] --> Precedence
    end

    subgraph "CodeEntitySpace [packages/shared/config.ts]"
        Precedence --> ResolveConfig["loadConfig() & resolve* Functions"]
        ResolveConfig --> RuntimeState["Server & Editor Runtime State"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Title: Configuration Resolution Mapping*
Sources: [packages/shared/config.ts:1-15](), [apps/marketing/src/content/docs/reference/environment-variables.md:15-28]()

For the complete reference table of `PLANNOTATOR_*` variables, service-specific parameters, and the data directory layout, see **[Configuration and Environment Variables (#8.3)]()**.

Sources: [packages/shared/config.ts:1-25](), [apps/marketing/src/content/docs/reference/environment-variables.md:11-29]()

---

## 8.4 Updates and Uninstall

Plannotator includes automated update checking and lifecycle management mechanisms to keep binaries and host hooks synchronized across sessions.

### Update and Lifecycle Management

The system verifies available versions, handles stuck updates, manages inbox notices, and executes clean uninstalls by scrubbing host hooks and reference directories.

**Update Lifecycle Flow**
```mermaid
sequenceDiagram
    participant UI as "UI / Inbox Banner"
    participant GH as "GitHub Releases API"
    participant CLI as "plannotator update CLI"

    UI->>GH: "Query Latest Release Tag"
    GH-->>UI: "Return version metadata"
    Note over UI: "Compare with local binary version"
    UI->>CLI: "Trigger update-check / update-prepare"
    CLI-->>UI: "Download binary, verify hash & attestation"
```
*Title: Update Check Lifecycle Sequence*
Sources: [scripts/install.sh:1-25](), [apps/marketing/src/content/docs/reference/environment-variables.md:62-68]()

For full details on the update lifecycle model, stuck-update handling, "What's New" inbox notices, and host/hook reference cleanup during uninstallation, see **[Updates and Uninstall (#8.4)]()**.

Sources: [scripts/install.sh:1-25](), [apps/marketing/src/content/docs/reference/environment-variables.md:62-68]()

---

# Page: Hosted Services and Self-Hosting

# Hosted Services and Self-Hosting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/assets/icons/pi-dark.svg](.github/assets/icons/pi-dark.svg)
- [.github/assets/icons/pi-light.svg](.github/assets/icons/pi-light.svg)
- [.github/renovate.json](.github/renovate.json)
- [.github/workflows/dast.yml](.github/workflows/dast.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/inbox-claude-code.yml](.github/workflows/inbox-claude-code.yml)
- [.github/workflows/inbox-e2e.yml](.github/workflows/inbox-e2e.yml)
- [.github/workflows/inbox-pi.yml](.github/workflows/inbox-pi.yml)
- [.github/workflows/relay.yml](.github/workflows/relay.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/security.yml](.github/workflows/security.yml)
- [apps/marketing/astro.config.mjs](apps/marketing/astro.config.mjs)
- [apps/marketing/cloudfront/url-rewrite.js](apps/marketing/cloudfront/url-rewrite.js)
- [apps/marketing/cloudfront/url-rewrite.test.ts](apps/marketing/cloudfront/url-rewrite.test.ts)
- [apps/marketing/public/assets/agents/pi-dark.svg](apps/marketing/public/assets/agents/pi-dark.svg)
- [apps/marketing/public/assets/agents/pi.svg](apps/marketing/public/assets/agents/pi.svg)
- [apps/marketing/public/assets/icon-copilot.svg](apps/marketing/public/assets/icon-copilot.svg)
- [apps/marketing/public/assets/icon-kiro.svg](apps/marketing/public/assets/icon-kiro.svg)
- [apps/marketing/public/assets/icon-pi.svg](apps/marketing/public/assets/icon-pi.svg)
- [apps/marketing/public/robots.txt](apps/marketing/public/robots.txt)
- [apps/marketing/security-build.test.ts](apps/marketing/security-build.test.ts)
- [apps/marketing/src/components/Footer.astro](apps/marketing/src/components/Footer.astro)
- [apps/marketing/src/components/Nav.astro](apps/marketing/src/components/Nav.astro)
- [apps/marketing/src/components/landing/HeroSection.astro](apps/marketing/src/components/landing/HeroSection.astro)
- [apps/marketing/src/content.config.ts](apps/marketing/src/content.config.ts)
- [apps/marketing/src/lib/contributors.ts](apps/marketing/src/lib/contributors.ts)
- [apps/marketing/src/pages/index.astro](apps/marketing/src/pages/index.astro)
- [apps/marketing/src/pages/privacy.astro](apps/marketing/src/pages/privacy.astro)
- [apps/marketing/src/pages/rss.xml.ts](apps/marketing/src/pages/rss.xml.ts)
- [apps/marketing/src/pages/workspaces/index.astro](apps/marketing/src/pages/workspaces/index.astro)
- [apps/marketing/src/styles/global.css](apps/marketing/src/styles/global.css)
- [apps/waitlist-service/README.md](apps/waitlist-service/README.md)
- [apps/waitlist-service/core/cors.ts](apps/waitlist-service/core/cors.ts)
- [apps/waitlist-service/core/handler.ts](apps/waitlist-service/core/handler.ts)
- [apps/waitlist-service/core/storage.ts](apps/waitlist-service/core/storage.ts)
- [docs/agent-guides/project-and-development.md](docs/agent-guides/project-and-development.md)
- [scripts/ci-e2e-shard.test.ts](scripts/ci-e2e-shard.test.ts)
- [scripts/ci-e2e-shard.ts](scripts/ci-e2e-shard.ts)
- [tests/e2e/inbox-reply-draft-files.spec.ts](tests/e2e/inbox-reply-draft-files.spec.ts)
- [tests/e2e/shard-times.json](tests/e2e/shard-times.json)

</details>



This page covers the deployable services located under `apps/` in the Plannotator monorepo: the `paste-service`, `portal`, `relay`, `telemetry`, `feedback-service`, `waitlist-service`, and the Astro marketing/docs site (`apps/marketing/`). It details their build configurations, deployment pipelines (`.github/workflows/deploy.yml`), CloudFront and Cloudflare routing strategies, storage backends, and operational configuration variables.

---

## 1. Overview of Hosted Services

Plannotator is fundamentally a local-first application, but it provides several optional hosted services to support web-based share links, asynchronous mobile push relay, product telemetry, waitlists, feedback intake, and documentation hosting.

| Service | Source Location | Target Runtime | Primary Role |
|---|---|---|---|
| **Share Portal** (`portal`) | `apps/portal/` | Static SPA (S3 + CloudFront / Nginx) | Renders shared markdown plans and code reviews from URL hashes or short URLs. |
| **Paste Service** (`paste-service`) | `apps/paste-service/` | Bun binary or Cloudflare Worker | Stores end-to-end encrypted plan/review ciphertext blobs for short URL sharing. |
| **Relay** (`relay`) | `apps/relay/` | Cloudflare Worker + Durable Objects | Relays encrypted Inbox messages and triggers APNs/FCM push notifications for mobile clients. |
| **Telemetry** (`telemetry`) | `apps/marketing/` / external | Cloudflare Worker | Receives anonymous daily tool usage pings (`ping.plannotator.ai`). |
| **Feedback Service** (`feedback-service`) | `apps/feedback-service/` | Cloudflare Worker + D1 | Receives user feedback submissions via `POST /feedback`. |
| **Waitlist Service** (`waitlist-service`) | `apps/waitlist-service/` | Cloudflare Worker + KV/D1 | Handles signups and turnstile verification for Plannotator Workspaces. |
| **Marketing & Docs** (`marketing`) | `apps/marketing/` | Astro 5 static site (CloudFront) | Hosts `plannotator.ai`, documentation, and blog pages. |

Sources: [docs/agent-guides/project-and-development.md:42-65](), [.github/workflows/deploy.yml:16-26]()

---

## 2. Component Architecture & Data Flow

To understand how these services interact during sharing and mobile relay operations, we examine their data flows. 

### Sharing Data Flow and Paste Service

When a user shares a plan or code review:
1. Small payloads are compressed and encoded entirely within the URL hash fragment (`#eNqr...`), requiring no server interaction.
2. Large payloads are encrypted locally via the Web Crypto API, yielding an AES-256-GCM ciphertext blob.
3. The ciphertext is sent to `POST /api/paste` managed by `handleRequest()` in `apps/paste-service/core/handler.ts`.

```mermaid
graph TD
  subgraph "Code Entity Space"
    Browser["useSharing.ts"]
    Handler["handleRequest() (apps/paste-service/core/handler.ts)"]
    Store["PasteStore interface"]
    FS["FsPasteStore (Bun binary)"]
    KV["KvPasteStore (Cloudflare)"]
  end

  Browser -->|"POST /api/paste {data: ciphertext}"| Handler
  Handler -->|"createPaste()"| Store
  Store --> FS
  Store --> KV
  FS -->|"Writes to"| Disk["PASTE_DATA_DIR (~/.plannotator/pastes/)"]
  KV -->|"Stores in"| CFKV["Cloudflare KV (PASTE_KV)"]
```
Sources: [apps/paste-service/core/handler.ts:38-61](), [apps/paste-service/wrangler.toml:5-9]()

### Mobile Relay Architecture

The Inbox relay (`apps/relay`) uses Cloudflare Workers and Durable Objects to maintain real-time synchronization and push notifications for mobile devices without exposing local machine ports.

```mermaid
sequenceDiagram
  participant Client as "Inbox Client"
  participant Worker as "src/index.ts (Relay Worker)"
  participant DO as "src/mailbox.ts (Durable Object)"
  participant APNs as "src/apns-h2.ts (APNs H2)"
  participant FCM as "src/fcm.ts (FCM HTTP v1)"

  Client->>Worker: "WebSocket / SSE Connect"
  Worker->>DO: "Forward to Mailbox Durable Object"
  Note over DO: "Holds encrypted mailbox state & nonces"
  DO-->>APNs: "HTTP/2 connection to Apple APNs"
  DO-->>FCM: "Fetch request to Firebase FCM"
```
Sources: [docs/agent-guides/project-and-development.md:65](), [apps/relay/src/index.ts](), [apps/relay/src/mailbox.ts]()

---

## 3. Build and Deployment Infrastructure

Deployment automation is orchestrated via GitHub Actions workflows, principally `.github/workflows/deploy.yml` and platform-specific scripts.

### CI/CD Pipeline (`deploy.yml`)

The `deploy.yml` workflow triggers automatically upon successful completion of the test suite on the `main` branch, or via manual `workflow_dispatch` with target selection (`all`, `marketing`, `portal`, `paste`, `waitlist`).

```mermaid
graph LR
  Test["Test Workflow Success"] --> Detect["detect-changes job (.github/workflows/deploy.yml)"]
  Detect -->|"marketing == true"| DeployMarketing["deploy-marketing job"]
  Detect -->|"portal == true"| DeployPortal["deploy-portal job"]
  Detect -->|"paste == true"| DeployPaste["deploy-paste job"]
  Detect -->|"waitlist == true"| DeployWaitlist["deploy-waitlist job"]
```
Sources: [.github/workflows/deploy.yml:3-27](), [.github/workflows/deploy.yml:32-52]()

### CloudFront & CloudFlare Routing
- **Astro Marketing & Share Portal**: Built static assets (`apps/marketing/dist`, `apps/portal/dist`) are synchronized to AWS S3 buckets and invalidated across Amazon CloudFront distributions. URL rewriting rules are handled via edge functions (`apps/marketing/cloudfront/url-rewrite.js`).
- **Cloudflare Workers**: Services like `paste-service`, `relay`, `feedback-service`, and `waitlist-service` are deployed via `wrangler deploy` using their respective `wrangler.toml` configurations.

Sources: [.github/workflows/deploy.yml:130-250](), [apps/marketing/cloudfront/url-rewrite.js]()

---

## 4. Storage Backends & Configuration Variables

Each deployable service supports configurable storage backends and runtime environment variables.

### Paste Service Configuration

| Variable | Default | Description |
|---|---|---|
| `PASTE_PORT` | `19433` | HTTP listening port for the Bun binary target |
| `PASTE_DATA_DIR` | `~/.plannotator/pastes` | Filesystem directory for `FsPasteStore` |
| `PASTE_TTL_DAYS` | `7` | Retention period before automated pruning |
| `PASTE_MAX_SIZE` | `5242880` | Maximum allowed payload size in bytes (5 MB) |
| `PASTE_ALLOWED_ORIGINS` | *(see defaults)* | Comma-matched CORS origins checked by `apps/paste-service/core/cors.ts` |

Sources: [apps/paste-service/core/cors.ts:11-16](), [apps/paste-service/core/handler.ts:9-14]()

### Hook and Client Sharing Variables

To point local Plannotator executions to self-hosted infrastructure rather than default cloud endpoints, configure these environment variables:

| Variable | Default | Description |
|---|---|---|
| `PLANNOTATOR_SHARE_URL` | `https://share.plannotator.ai` | Base URL of your self-hosted share portal |
| `PLANNOTATOR_PASTE_URL` | `https://plannotator-paste...` | Base URL of your self-hosted paste service API |

Sources: [docs/agent-guides/project-and-development.md:42-65]()

---

## 5. Verification Runbook

To verify a self-hosted deployment:
1. Export your custom endpoints in your shell:
   ```bash
   export PLANNOTATOR_SHARE_URL=https://your-portal.example.com
   export PLANNOTATOR_PASTE_URL=https://your-paste.example.com
   ```
2. Run a plan review or code review session locally.
3. Generate a share link and confirm that the URL structure maps to your configured `PLANNOTATOR_SHARE_URL` and successfully records payloads via `apps/paste-service/core/handler.ts`.

Sources: [apps/paste-service/core/handler.ts:38-61]()

---

# Page: Remote, Devcontainer and Tailnet Access

# Remote, Devcontainer and Tailnet Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adr/implementation/inbox-mobile.md](adr/implementation/inbox-mobile.md)
- [apps/hook/server/inbox-link-command.ts](apps/hook/server/inbox-link-command.ts)
- [apps/hook/server/tailscale-ask-cli.test.ts](apps/hook/server/tailscale-ask-cli.test.ts)
- [apps/hook/server/update-notices-cli.test.ts](apps/hook/server/update-notices-cli.test.ts)
- [apps/marketing/src/content/docs/guides/remote-and-devcontainers.md](apps/marketing/src/content/docs/guides/remote-and-devcontainers.md)
- [docs/agent-guides/inbox-machines.md](docs/agent-guides/inbox-machines.md)
- [packages/inbox/pairing.ts](packages/inbox/pairing.ts)
- [packages/server/inbox-devices.test.ts](packages/server/inbox-devices.test.ts)
- [packages/server/inbox-devices.ts](packages/server/inbox-devices.ts)
- [packages/server/inbox-machines.test.ts](packages/server/inbox-machines.test.ts)
- [packages/server/inbox-machines.ts](packages/server/inbox-machines.ts)
- [packages/server/inbox-outbox.test.ts](packages/server/inbox-outbox.test.ts)
- [packages/server/inbox-outbox.ts](packages/server/inbox-outbox.ts)
- [packages/server/inbox-pairing-checks.ts](packages/server/inbox-pairing-checks.ts)
- [packages/server/inbox-tailnet-door.test.ts](packages/server/inbox-tailnet-door.test.ts)
- [packages/server/inbox-tailscale.test.ts](packages/server/inbox-tailscale.test.ts)
- [packages/server/inbox-tailscale.ts](packages/server/inbox-tailscale.ts)
- [packages/server/session-tailnet.test.ts](packages/server/session-tailnet.test.ts)
- [packages/server/session-tailnet.ts](packages/server/session-tailnet.ts)
- [packages/server/tailscale-serve.test.ts](packages/server/tailscale-serve.test.ts)
- [packages/server/tailscale-serve.ts](packages/server/tailscale-serve.ts)
- [packages/shared/tailnet-audience.test.ts](packages/shared/tailnet-audience.test.ts)
- [packages/shared/tailnet-audience.ts](packages/shared/tailnet-audience.ts)
- [packages/shared/tailscale.test.ts](packages/shared/tailscale.test.ts)
- [packages/shared/tailscale.ts](packages/shared/tailscale.ts)
- [packages/shared/update-check.test.ts](packages/shared/update-check.test.ts)
- [tests/e2e/inbox-update-notice.spec.ts](tests/e2e/inbox-update-notice.spec.ts)
- [tests/e2e/inbox-updates.spec.ts](tests/e2e/inbox-updates.spec.ts)
- [tests/helpers/inbox-world.ts](tests/helpers/inbox-world.ts)
- [tests/setup/feedback-archive-off.ts](tests/setup/feedback-archive-off.ts)

</details>



This page details how Plannotator operates in remote environments—such as SSH sessions, Docker containers, devcontainers, WSL2, and direct-reach tailnets—managing port configurations, automatic remote detection, reverse proxies, and secure tailnet publication via `tailscale serve` and device doors.

---

## 1. Remote Mode Detection and Network Binding

Plannotator automatically detects whether it is running within an interactive remote session or local environment, adapting its network binding address and port selection strategy accordingly.

### Automatic Detection and Override

Remote session detection is handled by checking specific environment variables set by SSH daemons [packages/server/remote.ts:34-46](). The helper function `isRemoteSession()` evaluates whether `SSH_TTY` or `SSH_CONNECTION` is present.

Users can override this automatic detection explicitly using the `PLANNOTATOR_REMOTE` tri-state environment variable [packages/server/remote.ts:14-29]():
* `PLANNOTATOR_REMOTE=1` or `true`: Forces remote mode.
* `PLANNOTATOR_REMOTE=0` or `false`: Forces local mode, suppressing remote adaptations.

### Network Binding and Host Selection

Depending on whether remote mode is active, the server binds to different network interfaces:
* **Local Mode**: Binds exclusively to `127.0.0.1` (loopback) [packages/server/remote.ts:72-74]().
* **Remote Mode**: Binds to `0.0.0.0` (all interfaces) to allow external reachability via port forwarding, containers, or tailnets [packages/server/remote.ts:72-74]().

```mermaid
flowchart TD
    Start["getServerHostname()"] --> CheckRemote{"isRemoteSession() or<br/>PLANNOTATOR_REMOTE=1?"}
    CheckRemote -->|Yes| BindAll["Return 0.0.0.0<br/>(all network interfaces)"]
    CheckRemote -->|No| BindLocal["Return 127.0.0.1<br/>(loopback only)"]

    style Start fill:none,stroke:#000,stroke-width:2px
    style CheckRemote fill:none,stroke:#000,stroke-width:2px
    style BindAll fill:none,stroke:#000,stroke-width:2px
    style BindLocal fill:none,stroke:#000,stroke-width:2px
```

Sources: [packages/server/remote.ts:14-74](), [apps/marketing/src/content/docs/guides/remote-and-devcontainers.md:11-38]()

---

## 2. Port Configuration Strategy

The port selection logic balances zero-config local execution with predictable remote port forwarding [packages/server/remote.ts:51-66]().

### Port Selection Order

1. **Explicit Override**: `PLANNOTATOR_PORT` (if set to a valid integer between `0` and `65535`).
2. **Remote Default**: If remote mode is active, defaults to `19432` (`DEFAULT_REMOTE_PORT`), establishing a stable port for forwarding rules.
3. **Local Default**: In local mode, defaults to `0`, instructing the OS to assign an available ephemeral port.

### Port Selection Data Flow

```mermaid
flowchart TD
    A["getServerPort()"] --> B{"PLANNOTATOR_PORT<br/>set?"}
    B -->|Yes| C{"Valid integer<br/>0-65535?"}
    C -->|Yes| D["Return PLANNOTATOR_PORT"]
    C -->|No| E["Log warning to stderr"]
    B -->|No| F{"isRemoteSession()?"}
    E --> F
    F -->|Yes| G["Return 19432<br/>DEFAULT_REMOTE_PORT"]
    F -->|No| H["Return 0<br/>OS assigned ephemeral"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
    style H fill:none,stroke:#000,stroke-width:2px
```

Sources: [packages/server/remote.ts:51-66](), [apps/marketing/src/content/docs/guides/remote-and-devcontainers.md:16-24]()

---

## 3. Environment Integration Workflows

### Devcontainers and VS Code Remote

In containerized or remote development setups, `containerEnv` can be configured in `.devcontainer/devcontainer.json` to enforce fixed ports and remote flags [apps/marketing/src/content/docs/guides/remote-and-devcontainers.md:10-18]():

```json
{
  "containerEnv": {
    "PLANNOTATOR_REMOTE": "1",
    "PLANNOTATOR_PORT": "19432"
  },
  "forwardPorts": [19432]
}
```

When no browser is available locally, `openBrowser()` in `packages/server/browser.ts` attempts IPC communication via VS Code's extension bridge (`vscode-ipc.json`) or outputs the clickable URL to stderr [packages/server/browser.ts:13-56]().

### WSL2 Integration

WSL2 does not require remote mode. By default, Windows automatically forwards `127.0.0.1` ports from the WSL VM to the Windows host (`localhostForwarding`). Plannotator binds locally and uses interop to launch the default Windows browser via `cmd.exe /c start` unless overridden by `PLANNOTATOR_BROWSER` or `BROWSER` [apps/marketing/src/content/docs/guides/remote-and-devcontainers.md:35-38]().

### HTTPS Reverse Proxies

When routing Plannotator behind a reverse proxy (such as Cloudflare Tunnel or an internal ingress controller), advertise the public origin using `PLANNOTATOR_PUBLIC_URL` while keeping local binding on `PLANNOTATOR_PORT` [apps/marketing/src/content/docs/guides/remote-and-devcontainers.md:56-66]():

```bash
export PLANNOTATOR_REMOTE=1
export PLANNOTATOR_PORT=19432
export PLANNOTATOR_PUBLIC_URL=https://plannotator.example.com
```

Sources: [packages/server/browser.ts:13-56](), [apps/marketing/src/content/docs/guides/remote-and-devcontainers.md:9-79]()

---

## 4. Tailnet Access and `tailscale serve`

For direct-reach environments over a Tailscale tailnet without manual port forwarding, Plannotator integrates with `tailscale serve` to publish sessions securely over HTTPS [packages/server/inbox-tailscale.ts:1-37]().

### Tailnet Publication Architecture

When `plannotator inbox --tailscale` is executed (or when `PLANNOTATOR_TAILSCALE=1` or `"tailscale": true` is set in `config.json`), `createInboxTailscale()` configures a dedicated loopback listener [packages/server/inbox-tailscale.ts:133-140]():

1. **Loopback Preservation**: The main HTTP server remains bound to loopback/remote interfaces without direct public exposure [packages/server/inbox-tailscale.ts:6-12]().
2. **Dedicated Proxy Listener**: A secondary loopback listener is opened exclusively for tailnet traffic [packages/server/inbox-tailscale.ts:8-12]().
3. **`tailscale serve` Invocation**: Tailscale is commanded to proxy requests from `https://<MagicDNS-name>:<port>` to the secondary loopback listener [packages/server/inbox-tailscale.ts:6-12](). Funnel mode is strictly prohibited and never invoked [packages/server/inbox-tailscale.ts:126]().

### Authentication and Identity Guards

Every request arriving through the tailscale listener passes strict security checks implemented in `packages/shared/tailnet-audience.ts` and `packages/server/inbox-tailscale.ts` [packages/server/inbox-tailscale.ts:13-24]():
* **Host Verification**: The request `Host` header must match the expected MagicDNS name and port [packages/server/inbox-tailscale.ts:14]().
* **Tailscale-User-Login Check**: The `Tailscale-User-Login` header (injected securely by the Tailscale daemon) must match the machine owner's login or an entry defined in `config.json` (`inboxTailscaleAllow`) [packages/server/inbox-tailscale.ts:15-16](). Tagged devices without user logins and external funnel requests are blocked with `403 tailnet_identity_refused` [packages/server/inbox-tailscale.ts:135]().

```mermaid
sequenceDiagram
    participant P as Remote Peer (Tailnet)
    participant T as Tailscale Daemon (tailscale serve)
    participant L as Secondary Loopback Listener
    participant S as createInboxTailscale() / Inbox Server

    P->>T: HTTPS Request to MagicDNS:port
    T->>L: Proxy request + Tailscale-User-Login header + Host header
    L->>S: inspect request via inbox-tailscale.ts
    S->>S: checkTailnetIdentity() & Host validation
    alt Authorized Owner / Allowed User
        S-->>P: 200 OK (Served App / Data)
    else Unauthorized / Tagged Device / Funnel
        S-->>P: 403 tailnet_identity_refused
    end
```

Sources: [packages/server/inbox-tailscale.ts:1-140](), [packages/shared/tailscale.ts:1-162]()

---

## 5. Session Tailnet and Device Doors

For mobile devices and auxiliary client machines connecting to a Plannotator Inbox, lightweight pairing protocols and device doors operate over tailnets or local networks [adr/implementation/inbox-mobile.md:1-40]().

### Device Doors and Pairing Flows

The Inbox exposes a secure device door route prefix at `/api/inbox/device/*` handled by `packages/server/inbox-devices.ts` [packages/server/inbox-devices.ts:109]().

1. **Pairing Offer Generation**: `POST /api/inbox/pairing` generates a transient 256-bit secret and a 6-digit verification code with a strict 10-minute time-to-live and a 5-attempt brute-force limit [adr/implementation/inbox-mobile.md:11-33]().
2. **QR Link Payload**: The generated payload encodes the connection parameters (`plannotator://pair?v=1&name=...&tailnet=...&secret=...&code=...`) [adr/implementation/inbox-mobile.md:47-57]().
3. **Tailnet Publication for Devices**: Turning on "Reach from my tailnet" provisions a dedicated door port (starting at `8443` and falling back up to `8450` if occupied) published via `tailscale serve --bg` [adr/implementation/inbox-mobile.md:34-44]().
4. **Token Authorization**: Paired phones and linked machines authenticate via Bearer tokens whose SHA-256 hashes correspond to active, non-revoked device records in `inbox/devices.jsonl` [packages/server/inbox-devices.ts:12-16]().

```mermaid
flowchart TD
    Client["Phone / Peer Device"] -->|Scans QR / Types 6 digits| Door["Device Door:/api/inbox/device/*"]
    Door --> CheckToken{"Bearer Token Valid & Not Revoked?"}
    CheckToken -->|No| Refuse["401 / 403 Refusal"]
    CheckToken -->|Yes| RouteAction{"Allowed Route?"}
    RouteAction -->|No| NotFound["404 device_route_not_found"]
    RouteAction -->|Yes| ProxyWindow["Forward to Window Handler / Loopback"]

    style Client fill:none,stroke:#000,stroke-width:2px
    style Door fill:none,stroke:#000,stroke-width:2px
    style CheckToken fill:none,stroke:#000,stroke-width:2px
    style Refuse fill:none,stroke:#000,stroke-width:2px
    style RouteAction fill:none,stroke:#000,stroke-width:2px
    style NotFound fill:none,stroke:#000,stroke-width:2px
    style ProxyWindow fill:none,stroke:#000,stroke-width:2px
```

Sources: [adr/implementation/inbox-mobile.md:1-57](), [packages/server/inbox-devices.ts:1-133](), [packages/server/inbox-machines.ts:1-37]()

---

# Page: Configuration and Environment Variables

# Configuration and Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/amp-plugin/README.md](apps/amp-plugin/README.md)
- [apps/amp-plugin/plannotator.test.ts](apps/amp-plugin/plannotator.test.ts)
- [apps/amp-plugin/plannotator.ts](apps/amp-plugin/plannotator.ts)
- [apps/droid-plugin/lib/run-plannotator.js](apps/droid-plugin/lib/run-plannotator.js)
- [apps/droid-plugin/lib/run-plannotator.test.js](apps/droid-plugin/lib/run-plannotator.test.js)
- [apps/hook/README.md](apps/hook/README.md)
- [apps/hook/server/data-dir-cli.test.ts](apps/hook/server/data-dir-cli.test.ts)
- [apps/hook/server/review-output.test.ts](apps/hook/server/review-output.test.ts)
- [apps/hook/server/review-output.ts](apps/hook/server/review-output.ts)
- [apps/marketing/src/content/docs/getting-started/configuration.md](apps/marketing/src/content/docs/getting-started/configuration.md)
- [apps/marketing/src/content/docs/getting-started/installation.md](apps/marketing/src/content/docs/getting-started/installation.md)
- [apps/marketing/src/content/docs/reference/environment-variables.md](apps/marketing/src/content/docs/reference/environment-variables.md)
- [apps/opencode-plugin/README.md](apps/opencode-plugin/README.md)
- [apps/opencode-plugin/index.ts](apps/opencode-plugin/index.ts)
- [apps/skills/extra/plannotator-compound/SKILL.md](apps/skills/extra/plannotator-compound/SKILL.md)
- [packages/server/config.ts](packages/server/config.ts)
- [packages/shared/config.test.ts](packages/shared/config.test.ts)
- [packages/shared/config.ts](packages/shared/config.ts)
- [packages/shared/data-dir.ts](packages/shared/data-dir.ts)
- [scripts/install.cmd](scripts/install.cmd)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install.test.ts](scripts/install.test.ts)

</details>



This page details the configuration architecture of Plannotator. It covers the four-tier configuration resolution precedence, the on-disk data directory layout, and a comprehensive reference table for all `PLANNOTATOR_*` and related service environment variables.

---

## 1. Configuration Resolution Precedence

Plannotator resolves runtime settings through a strict four-tier precedence hierarchy. When a parameter can be defined across multiple layers, the system evaluates them in the following order:

1. **CLI Flags** (highest precedence, e.g., `--port`, `--browser`) [apps/marketing/src/content/docs/getting-started/configuration.md:9-10]()
2. **Environment Variables** (e.g., `PLANNOTATOR_PORT`, `PLANNOTATOR_REMOTE`) [packages/shared/config.ts:8-10]()
3. **Configuration File** (`~/.plannotator/config.json`, managed by `loadConfig` in `packages/shared/config.ts`) [packages/shared/config.ts:4-10]()
4. **Built-in Defaults** (fallback values defined within the server/client codebases) [apps/marketing/src/content/docs/reference/environment-variables.md:13-29]()

### Config Resolution Data Flow

```mermaid
graph TD
  Title["Config Resolution Precedence (loadConfig / getServerPort)"]
  CLI["CLI Flags\n(e.g. process.argv)"] --> Precedence{{"Evaluated in Order"}}
  Env["Environment Variables\n(e.g. process.env.PLANNOTATOR_PORT)"] --> Precedence
  ConfigJSON["config.json\n(readConfig / loadConfig)"] --> Precedence
  Defaults["Hardcoded Defaults\n(DEFAULT_REMOTE_PORT, etc.)"] --> Precedence
  Precedence --> Resolved["Resolved Runtime Configuration"]

  subgraph "Code Entity Space"
    CLI
    Env
    ConfigJSON
    Defaults
    Resolved
  end
```

Sources: [apps/marketing/src/content/docs/getting-started/configuration.md:9-10](), [packages/shared/config.ts:4-10]()

---

## 2. Data Directory Layout

Persistent state, configuration files, caches, and session history reside in the Plannotator data directory. By default, this directory is located at `~/.plannotator/` (resolved via `getPlannotatorDataDir` in `packages/shared/data-dir.ts`).

### Directory Structure

```mermaid
graph TD
  Title["Plannotator Data Directory Layout (~/.plannotator/)"]
  Root["~/.plannotator/"] --> Config["config.json\n(Persistent JSON settings, theme, share preferences)"]
  Root --> Pastes["pastes/\n(Filesystem-backed paste service storage)"]
  Root --> Migrations["migrations/\n(Ledger markers e.g. 2026-06-extras-default-install-removed)"]
  Root --> InstallPrefs["install-prefs\n(Guided install answers cache)"]
  Root --> ClaudeMod["claude-code-mod/\n(Mod debug logs, state cache)"]

  subgraph "Code Entity Space"
    Root
    Config
    Pastes
    Migrations
    InstallPrefs
    ClaudeMod
  end
```

Sources: [packages/shared/config.ts:4-10](), [packages/shared/data-dir.ts:1-25](), [scripts/install.test.ts:127-130]()

---

## 3. Environment Variable Reference

The following tables list all environment variables recognized by Plannotator binaries, extension plugins, and supporting services.

### Core and Network Variables

| Variable | Default | Description |
|---|---|---|
| `PLANNOTATOR_REMOTE` | auto-detect | Set to `1` or `true` to force remote mode, `0` or `false` to force local mode, or leave unset to auto-detect via `SSH_TTY` / `SSH_CONNECTION`. Disables automatic browser opening and binds to all interfaces (`0.0.0.0`). [apps/marketing/src/content/docs/reference/environment-variables.md:15]() |
| `PLANNOTATOR_PORT` | random (local) / `19432` (remote) | Fixed server port or inclusive range (e.g. `19432-19463`). Overrides default port selection logic in `getServerPort`. [apps/marketing/src/content/docs/reference/environment-variables.md:16]() |
| `PLANNOTATOR_LIVE_PORT` | random | Live app proxy port or inclusive range (e.g. `19440-19447`). Always binds to `127.0.0.1`. [apps/marketing/src/content/docs/reference/environment-variables.md:17]() |
| `PLANNOTATOR_PUBLIC_URL` | unset | Full HTTP(S) origin advertised for a remote session behind a reverse proxy (e.g. `https://plannotator.example.com`). [apps/marketing/src/content/docs/reference/environment-variables.md:18]() |
| `PLANNOTATOR_URL_HOST` | unset (`localhost`) | Display-only hostname for advertised session URLs (e.g. Tailscale MagicDNS name or `plannotator.localhost`). [apps/marketing/src/content/docs/reference/environment-variables.md:19]() |
| `PLANNOTATOR_TAILSCALE` | unset (off) | Set to `1` or `true` to publish every `review`, `annotate` and `last` session over your tailnet automatically. [apps/marketing/src/content/docs/reference/environment-variables.md:20]() |
| `PLANNOTATOR_DATA_DIR` | `~/.plannotator` | Override the base data directory path for config, history, and sessions. [apps/marketing/src/content/docs/reference/environment-variables.md:24]() |

Sources: [apps/marketing/src/content/docs/reference/environment-variables.md:11-24]()

### Browser and Native Window Variables

| Variable | Default | Description |
|---|---|---|
| `PLANNOTATOR_BROWSER` | system default | Custom browser executable path, script, or system app name. `none` (or `false`, `0`, `off`) suppresses browser opening entirely. [apps/marketing/src/content/docs/reference/environment-variables.md:22]() |
| `BROWSER` | (none) | Standard fallback browser environment variable. Ignored if set to no-op sentinels like `true` or `false`. [apps/marketing/src/content/docs/reference/environment-variables.md:23]() |
| `PLANNOTATOR_GLIMPSE` | enabled | Set to `0` or `false` to disable the native Glimpse window integration. [apps/marketing/src/content/docs/reference/environment-variables.md:33]() |
| `PLANNOTATOR_GLIMPSE_WIDTH` | `1280` | Width in pixels for the native Glimpse window. [apps/marketing/src/content/docs/reference/environment-variables.md:34]() |
| `PLANNOTATOR_GLIMPSE_HEIGHT` | `900` | Height in pixels for the native Glimpse window. [apps/marketing/src/content/docs/reference/environment-variables.md:35]() |

Sources: [apps/marketing/src/content/docs/reference/environment-variables.md:22-35](), [packages/server/browser.ts:127-139]()

### AI, Sharing, and Integration Variables

| Variable | Default | Description |
|---|---|---|
| `PLANNOTATOR_AI` | enabled | Set to `disabled` to turn off Ask AI, Review Agents, and Guided Review execution surfaces. [apps/marketing/src/content/docs/reference/environment-variables.md:27]() |
| `PLANNOTATOR_SHARE` | enabled | Set to `disabled` to disable URL sharing features entirely. [apps/marketing/src/content/docs/reference/environment-variables.md:28]() |
| `PLANNOTATOR_SHARE_URL` | `https://share.plannotator.ai` | Base URL for share portal links when self-hosting. [apps/marketing/src/content/docs/reference/environment-variables.md:29]() |
| `PLANNOTATOR_ORIGIN` | auto-detect | Explicit agent-origin override (e.g., `claude-code`, `opencode`, `codex`, `pi`). [apps/marketing/src/content/docs/reference/environment-variables.md:24]() |
| `PLANNOTATOR_CLAUDE_MOD` | on | Set to `0` or `false` to disable the non-blocking Plannotator Mod for Claude Code and fall back to the classic hook. [apps/marketing/src/content/docs/getting-started/configuration.md:24]() |
| `PLANNOTATOR_AGENT_TOOL` | varies by host | Set to `1` to expose the `plannotator` agent tool to supported runtimes. [apps/marketing/src/content/docs/getting-started/configuration.md:25]() |

Sources: [apps/marketing/src/content/docs/reference/environment-variables.md:27-29](), [apps/marketing/src/content/docs/getting-started/configuration.md:24-25]()

### Paste Service Variables

| Variable | Default | Description |
|---|---|---|
| `PASTE_PORT` | `19433` | Port for the self-hosted paste service binary. [apps/marketing/src/content/docs/reference/environment-variables.md:56]() |
| `PASTE_DATA_DIR` | `~/.plannotator/pastes` | Filesystem storage path for encrypted paste payloads. [apps/marketing/src/content/docs/reference/environment-variables.md:57]() |
| `PASTE_TTL_DAYS` | `7` | Retention period in days before pastes expire. [apps/marketing/src/content/docs/reference/environment-variables.md:58]() |
| `PASTE_MAX_SIZE` | `5242880` | Maximum encrypted payload size in bytes (5 MB). [apps/marketing/src/content/docs/reference/environment-variables.md:59]() |
| `PASTE_ALLOWED_ORIGINS` | `https://share.plannotator.ai...` | Comma-permitted CORS origins for the paste API server. [apps/marketing/src/content/docs/reference/environment-variables.md:60]() |

Sources: [apps/marketing/src/content/docs/reference/environment-variables.md:50-61]()

### Natural Language to Code Entity Mapping

```mermaid
graph TD
  Title["Configuration Subsystem Natural Language to Code Entity Space"]
  NL_Config["User Configuration & Environment"] --> Code_Config["packages/shared/config.ts\n(loadConfig, mergePromptConfig)"]
  NL_Port["Port Selection Rules"] --> Code_Port["apps/pi-extension/server/network.ts\n(getServerPort, isRemoteSession)"]
  NL_Browser["Browser Launch Request"] --> Code_Browser["packages/server/browser.ts\n(openBrowser, openGlimpse)"]
  NL_DataDir["Data Directory Path"] --> Code_DataDir["packages/shared/data-dir.ts\n(getPlannotatorDataDir)"]

  subgraph "Natural Language Space"
    NL_Config
    NL_Port
    NL_Browser
    NL_DataDir
  end

  subgraph "Code Entity Space"
    Code_Config
    Code_Port
    Code_Browser
    Code_DataDir
  end
```

Sources: [packages/shared/config.ts:1-25](), [packages/shared/data-dir.ts:1-25](), [packages/server/browser.ts:22-35](), [apps/pi-extension/server/network.ts:62-82]()

---

# Page: Updates and Uninstall

# Updates and Uninstall

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/hook/server/update-command.test.ts](apps/hook/server/update-command.test.ts)
- [apps/hook/server/update-command.ts](apps/hook/server/update-command.ts)
- [packages/inbox/components/Updates.tsx](packages/inbox/components/Updates.tsx)
- [packages/inbox/updates.test.tsx](packages/inbox/updates.test.tsx)
- [packages/inbox/whatsNewImages.test.tsx](packages/inbox/whatsNewImages.test.tsx)
- [packages/server/agent-files.ts](packages/server/agent-files.ts)
- [packages/server/auto-update.test.ts](packages/server/auto-update.test.ts)
- [packages/server/auto-update.ts](packages/server/auto-update.ts)
- [packages/server/inbox-agents-qwen.test.ts](packages/server/inbox-agents-qwen.test.ts)
- [packages/server/inbox-agents.ts](packages/server/inbox-agents.ts)
- [packages/server/inbox-qwen-trust.test.ts](packages/server/inbox-qwen-trust.test.ts)
- [packages/server/inbox-qwen-trust.ts](packages/server/inbox-qwen-trust.ts)
- [packages/server/inbox-updates-checks-off.test.ts](packages/server/inbox-updates-checks-off.test.ts)
- [packages/server/inbox-updates.test.ts](packages/server/inbox-updates.test.ts)
- [packages/server/inbox-updates.ts](packages/server/inbox-updates.ts)
- [packages/server/inbox-whats-new-images.test.ts](packages/server/inbox-whats-new-images.test.ts)
- [packages/server/inbox-whats-new-images.ts](packages/server/inbox-whats-new-images.ts)
- [packages/server/uninstall-hooks.ts](packages/server/uninstall-hooks.ts)
- [packages/server/uninstall-host-references.ts](packages/server/uninstall-host-references.ts)
- [packages/server/uninstall-inbox-references.ts](packages/server/uninstall-inbox-references.ts)
- [packages/server/uninstall.test.ts](packages/server/uninstall.test.ts)
- [packages/server/uninstall.ts](packages/server/uninstall.ts)
- [packages/server/update-lifecycle.model.test.ts](packages/server/update-lifecycle.model.test.ts)
- [packages/server/update-prepare.test.ts](packages/server/update-prepare.test.ts)
- [packages/server/update-prepare.ts](packages/server/update-prepare.ts)
- [packages/shared/inbox/qwen-sessions.ts](packages/shared/inbox/qwen-sessions.ts)
- [packages/shared/update-check-notes.test.ts](packages/shared/update-check-notes.test.ts)
- [packages/shared/update-check.ts](packages/shared/update-check.ts)
- [spec/README.md](spec/README.md)
- [spec/show-trace.ts](spec/show-trace.ts)
- [spec/simulate.sh](spec/simulate.sh)
- [spec/update-lifecycle.qnt](spec/update-lifecycle.qnt)
- [tests/helpers/fake-agents.ts](tests/helpers/fake-agents.ts)

</details>



## Purpose and Scope

This page documents the end-to-end update and uninstallation lifecycle of Plannotator. It covers client and server-side update checking via GitHub releases, the opt-in background auto-update engine (`packages/server/auto-update.ts` [packages/server/auto-update.ts:1-30]()), Inbox UI integration and "What's New" image caching (`packages/inbox/components/Updates.tsx` [packages/inbox/components/Updates.tsx:1-8], `packages/server/inbox-whats-new-images.ts`), formal verification using the Quint update lifecycle model and fast-check runtime twins (`packages/server/update-lifecycle.model.test.ts` [packages/server/update-lifecycle.model.test.ts:1-34]()), and the modular uninstaller that sweeps host hooks, integration references, and user data directories (`packages/server/uninstall.ts` [packages/server/uninstall.ts:1-8]()).

---

## 1. Update Checking Architecture

Plannotator checks for updates using a lightweight polling and caching strategy implemented across `packages/shared/update-check.ts` [packages/shared/update-check.ts:1-27]() and `packages/server/inbox-updates.ts` [packages/server/inbox-updates.ts:1-26](). Rather than hitting the GitHub REST API directly (which is subject to strict 60 requests/hour unauthenticated IP limits), the system targets GitHub's `releases/latest` redirect endpoint (`HEAD https://github.com/backnotprop/plannotator/releases/latest` resolving to `/releases/tag/vX.Y.Z`) [packages/shared/update-check.ts:7-8]().

### Caching and State Management

Update results are persisted to disk to share state across multiple processes without redundant network requests:
- **`update-state.json`**: Records the latest known release tag, check timestamps, failure tracking (`failingSince`), and back-off intervals [packages/shared/update-check.ts:15-17]().
- **`update-notes/<version>.json`**: Stores release markdown bodies and highlights [packages/shared/update-check.ts:15-17]().

Polling intervals are governed by strict rate constants defined in `packages/shared/update-check.ts`:
- `RELEASE_CHECK_INTERVAL_MS` (10 minutes): Maximum frequency for automatic background checks [packages/shared/update-check.ts:33-34]().
- `RELEASE_CHECK_ON_START_MS` (60 seconds): Minimum age required for an existing cached check before an Inbox startup or page load triggers a check [packages/shared/update-check.ts:37-38]().
- `RELEASE_API_FALLBACK_INTERVAL_MS` (1 hour): Fallback polling rate when the page redirect fails and the GitHub REST API is queried directly [packages/shared/update-check.ts:39-40]().

Title: "Natural Language to Code Entity Space: Update Checking"
```mermaid
graph TD
    subgraph "Natural Language Space"
        GH["GitHub Releases Latest Redirect"]
        State["Shared Update State JSON"]
        Notes["Release Notes Cache"]
    end

    subgraph "Code Entity Space"
        PageUrl["DEFAULT_RELEASE_PAGE_URL"]
        ApiUrl["DEFAULT_RELEASE_API_URL"]
        StateFile["readUpdateState() / patchUpdateState()"]
        CheckFn["runReleaseCheck()"]
        NotesFn["fetchReleaseNotesFor()"]
    end

    GH --- PageUrl
    GH --- ApiUrl
    PageUrl --- CheckFn
    ApiUrl --- CheckFn
    State --- StateFile
    StateFile --- CheckFn
    Notes --- NotesFn
```

**Sources:** [packages/shared/update-check.ts:7-17](), [packages/shared/update-check.ts:33-40](), [packages/shared/update-check.ts:102-105]()

---

## 2. Auto-Update and Manual Updates

Opt-in background auto-updates and explicit manual updates share a common execution pipeline managed by `packages/server/auto-update.ts` [packages/server/auto-update.ts:1-30]() and `packages/server/update-prepare.ts`.

### Execution Pipeline

1. **Gate Evaluation**: Auto-update checks run at most once every 24 hours (`AUTO_UPDATE_INTERVAL_MS`) [packages/server/auto-update.ts:106](), provided that update checking is enabled (`PLANNOTATOR_UPDATE_CHECK=0` or `updateCheck: false` in configuration disables automatic triggers) [packages/shared/update-check.ts:22-24]() and no other conflicting Plannotator sessions are active [packages/server/auto-update.ts:16]().
2. **Lock Acquisition**: Before launching the installer, the engine attempts to create an atomic advisory lock file (`update.lock`) via `acquireUpdateLock()` [packages/server/update-lifecycle.model.test.ts:53](). Stale locks older than `AUTO_UPDATE_LOCK_STALE_MS` (60 minutes) are automatically reaped [packages/server/auto-update.ts:125]().
3. **Detached Spawning**: The installer script (`install.sh` or `install.ps1`) is spawned in a detached background process with output piped to `update.log` [packages/server/auto-update.ts:16-19]().
4. **Result Recording**: A wrapper monitors the installation exit code, writes outcomes to `update-result.json`, and safely releases `update.lock` [packages/server/auto-update.ts:17-19]().

Title: "Auto-Update Data Flow"
```mermaid
flowchart TD
    Timer["24h Auto-Update Timer / Manual Trigger"] --> CheckConfig["Resolve updateCheck & autoUpdate Config"]
    CheckConfig -->|Enabled| AcquireLock["acquireUpdateLock() on update.lock"]
    AcquireLock -->|Success| SpawnScript["Spawn install.sh / install.ps1 detached"]
    SpawnScript --> PipeLog["Redirect Output to update.log"]
    PipeLog --> MonitorExit["Monitor Wrapper Exit Code"]
    MonitorExit --> WriteResult["Write update-result.json"]
    WriteResult --> ReleaseLock["Release update.lock"]
```

**Sources:** [packages/server/auto-update.ts:1-30](), [packages/server/auto-update.ts:106-162](), [packages/server/update-lifecycle.model.test.ts:53]()

---

## 3. Inbox Update Notices and "What's New" Imagery

The Plannotator Inbox exposes the update control interface via `packages/inbox/components/Updates.tsx` [packages/inbox/components/Updates.tsx:1-8]() and `packages/server/inbox-updates.ts` [packages/server/inbox-updates.ts:1-26]().

### UI State Machine

The Inbox sidebar displays update states derived from disk artifacts and health checks (`packages/server/inbox-updates.ts:28-69]()):
- **`available`**: A newer stable version is known via release checking, and the running version is older [packages/server/inbox-updates.ts:7-8]().
- **`updating`**: An installation is currently executing (`update.lock` is held) [packages/server/inbox-updates.ts:10-13]().
- **`ready`**: The binary on disk has been updated and differs from the running process, signalling a pending restart [packages/server/inbox-updates.ts:14-15]().
- **`failed`**: A user-initiated installation exited with a non-zero status code (`update-result.json`) [packages/server/inbox-updates.ts:16-18]().

Additionally, `packages/server/inbox-whats-new-images.ts` handles the offline caching and localized resolution of image assets embedded within release notes [packages/server/inbox-updates.ts:71-72]().

Title: "Inbox Update Component State Handling"
```mermaid
graph TD
    subgraph "Server Health Engine"
        Health["GET /api/inbox/health"]
        Derive["deriveInboxUpdate()"]
    end

    subgraph "Client UI Component"
        Button["UpdateButton (Updates.tsx)"]
        StateCheck["Evaluate update.state"]
    end

    Health --> Derive
    Derive -->|"state: available"| Button
    Derive -->|"state: updating"| Button
    Derive -->|"state: ready"| Button
    Derive -->|"state: failed"| Button
    Button --> StateCheck
```

**Sources:** [packages/inbox/components/Updates.tsx:1-124](), [packages/server/inbox-updates.ts:1-73](), [packages/server/inbox-whats-new-images.ts:1-20]()

---

## 4. Stuck-Update Handling and the Quint Update Lifecycle Model

To ensure correctness across concurrent processes, network partitions, and abnormal shutdowns, the update lifecycle is formally modeled in `spec/update-lifecycle.qnt` and verified via `packages/server/update-lifecycle.model.test.ts` [packages/server/update-lifecycle.model.test.ts:1-34]().

### Formal Verification Properties

Using `fast-check` property-based testing (`packages/server/update-lifecycle.model.test.ts:40`), the TypeScript runtime model validates critical system invariants:
- **`NoTwoInstallers`**: Prevents concurrent installations unless an existing lock has expired or exceeded its maximum live duration [spec/README.md:69]().
- **`BinaryAlwaysThere`**: Guarantees that aborting or killing an installation at any step never leaves the filesystem without a valid executable binary [spec/README.md:70]().
- **`StaleLockRecovered`**: Ensures abandoned locks (`update.lock` without a live parent wrapper) are automatically purged within the timeout window [spec/README.md:74]().

Title: "Quint Model Fast-Check Twin Architecture"
```mermaid
graph TD
    subgraph "Formal Specification"
        Quint["spec/update-lifecycle.qnt"]
        Invariants["System Invariants & Traces"]
    end

    subgraph "Runtime Test Suite"
        ModelTest["update-lifecycle.model.test.ts"]
        FastCheck["fast-check fc.commands"]
        RealCode["auto-update.ts & update-check.ts"]
    end

    Quint --> Invariants
    Invariants --> ModelTest
    FastCheck --> ModelTest
    ModelTest --> RealCode
```

**Sources:** [packages/server/update-lifecycle.model.test.ts:1-60](), [spec/README.md:1-60]()

---

## 5. Uninstall Command and Reference Cleanup

The uninstallation lifecycle (`packages/server/uninstall.ts` [packages/server/uninstall.ts:1-8]()) removes product-owned paths and cleans up managed configuration hooks across agent environments.

### Cleanup Subsystems

- **Host References (`uninstall-host-references.ts`)**: Scans and removes plugin references, VS Code integration configurations (`vscodeReferences`), and Pi package registrations (`piPackageReferences`) [packages/server/uninstall.ts:35-37]().
- **Hook References (`uninstall-hooks.ts`)**: Identifies and strips managed hook entries from agent configuration files (`isManagedHook`, `remainingHookReferences`) [packages/server/uninstall.ts:32]().
- **Inbox References (`uninstall-inbox-references.ts`)**: Cleans up MCP server registrations and agent trust tokens [packages/server/uninstall.ts:33](), including Qwen trust state revokers (`qwenTrustRemoval`) [packages/server/uninstall.ts:45]() and T3 worker stops (`stopT3Workers`) [packages/server/uninstall.ts:39]().
- **Filesystem Cleanup**: By default, local review data is preserved. When executed with a purge flag, `PURGE_OWNED_TOP_LEVEL` targets owned inventory folders (`plans`, `history`, `feedback`, `inbox`, `t3-code`, `sessions`, `guides`, etc.) while leaving unknown custom files untouched [packages/server/uninstall.ts:4-7](), [packages/server/uninstall.ts:134-167]().

Title: "Natural Language to Code Entity Space: Uninstaller"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UninstallerCLI["Plannotator Uninstall Command"]
        HostConfigs["Agent Hook & Plugin Configs"]
        DataInventory["User Data Directory"]
    end

    subgraph "Code Entity Space"
        UninstallFn["runPlannotatorUninstall()"]
        HookCleanup["remainingHookReferences()"]
        HostCleanup["pluginReferences / vscodeReferences"]
        PurgeList["PURGE_OWNED_TOP_LEVEL"]
    end

    UninstallerCLI --- UninstallFn
    UninstallFn --- HookCleanup
    UninstallFn --- HostCleanup
    UninstallFn --- PurgeList
    HookCleanup --- HostConfigs
    PurgeList --- DataInventory
```

**Sources:** [packages/server/uninstall.ts:1-192](), [packages/server/uninstall-hooks.ts:1-20](), [packages/server/uninstall-inbox-references.ts:1-20](), [packages/server/uninstall-host-references.ts:1-30]()

---

# Page: Inbox

# Inbox

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [AGENTS.md](AGENTS.md)
- [apps/hook/hooks/mod/inbox-contract.ts](apps/hook/hooks/mod/inbox-contract.ts)
- [apps/hook/hooks/mod/inbox-default-tools.ts](apps/hook/hooks/mod/inbox-default-tools.ts)
- [apps/hook/server/inbox-help.ts](apps/hook/server/inbox-help.ts)
- [apps/marketing/src/content/docs/reference/inbox.md](apps/marketing/src/content/docs/reference/inbox.md)
- [docs/agent-guides/environment.md](docs/agent-guides/environment.md)
- [docs/agent-guides/inbox-foundation.md](docs/agent-guides/inbox-foundation.md)
- [docs/agent-guides/inbox-messages.md](docs/agent-guides/inbox-messages.md)
- [docs/agent-guides/inbox-notifications-and-agents.md](docs/agent-guides/inbox-notifications-and-agents.md)
- [docs/agent-guides/inbox-window.md](docs/agent-guides/inbox-window.md)
- [docs/agent-guides/server-and-storage.md](docs/agent-guides/server-and-storage.md)
- [packages/core/inbox-types.ts](packages/core/inbox-types.ts)
- [packages/inbox/App.tsx](packages/inbox/App.tsx)
- [packages/inbox/api.ts](packages/inbox/api.ts)
- [packages/inbox/components/InboxList.tsx](packages/inbox/components/InboxList.tsx)
- [packages/inbox/components/Thread.tsx](packages/inbox/components/Thread.tsx)
- [packages/inbox/inbox.css](packages/inbox/inbox.css)
- [packages/server/inbox-agent-notes-refresh.test.ts](packages/server/inbox-agent-notes-refresh.test.ts)
- [packages/server/inbox-agent-notes.ts](packages/server/inbox-agent-notes.ts)
- [packages/server/inbox-mcp.ts](packages/server/inbox-mcp.ts)
- [packages/server/inbox.ts](packages/server/inbox.ts)
- [packages/shared/inbox/connection.ts](packages/shared/inbox/connection.ts)
- [packages/shared/inbox/store.ts](packages/shared/inbox/store.ts)
- [tests/dom-test-list.txt](tests/dom-test-list.txt)
- [tests/e2e/playwright.config.ts](tests/e2e/playwright.config.ts)

</details>



The Plannotator Inbox is a local-first, single-instance asynchronous messaging surface designed for communication between AI coding agents and human developers [packages/server/inbox.ts:1-40](). It operates as a persistent daemon (`plannotator inbox`) running locally on a Bun HTTP server, capturing agent questions, thread replies, annotations, and state changes [packages/server/inbox.ts:1-23](). 

Unlike blocking plan reviews or synchronous chat windows, the Inbox decouples agent execution from human review. Agents can post questions, submit guides, update cards, or notify developers asynchronously via Model Context Protocol (MCP) tools, while developers can browse threads, resolve items, reply across multiple agent sessions, or manage Kanban boards through a unified client application.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A[Local_Inbox_Daemon] --> B[Append_Only_Storage]
        A --> C[Agent_MCP_Interface]
        D[Client_Browser_SPA] --> E[Real_Time_Event_Stream]
    end
    subgraph "Code_Entity_Space"
        A --> F["packages/server/inbox.ts"]
        B --> G["packages/shared/inbox/store.ts"]
        C --> H["packages/server/inbox-mcp.ts"]
        D --> I["packages/inbox/App.tsx"]
        E --> J["subscribeInboxEvents packages/inbox/api.ts"]
    end
```
Sources: [packages/server/inbox.ts:1-40](), [packages/shared/inbox/store.ts:1-50](), [packages/server/inbox-mcp.ts:1-50](), [packages/inbox/App.tsx:1-46](), [packages/inbox/api.ts:70-71]()

---

## Architecture Overview

The Inbox system architecture combines a local HTTP server runtime, a append-only log storage engine, an MCP bridge for AI agents, and a React-based single-page application (SPA). Security is enforced via strict host allowlists (`request-host-guard.ts`), local loopback bindings by default, server session nonces to guard against stale tabs, and origin checking [packages/server/inbox.ts:24-40]().

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        AA[Agent_Tool_Invocation] --> BB[HTTP_Server_Route]
        BB --> CC[JSONL_Store_Persistence]
        CC --> DD[SSE_Client_Update]
    end
    subgraph "Code_Entity_Space"
        AA --> EE["INBOX_MCP_TOOLS packages/server/inbox-mcp.ts"]
        BB --> FF["POST /api/inbox/threads/:id/reply packages/server/inbox.ts"]
        CC --> GG["InboxStore.append() packages/shared/inbox/store.ts"]
        DD --> HH["subscribeInboxEvents packages/inbox/api.ts"]
    end
```
Sources: [packages/server/inbox.ts:24-40](), [packages/server/inbox-mcp.ts:1-60](), [packages/shared/inbox/store.ts:1-40](), [packages/inbox/api.ts:35-37]()

---

## Sub-Topics and Child Pages

- [Inbox Server and Storage](#9.1) — Covers `packages/server/inbox.ts` and `packages/shared/inbox/store.ts`, detailing the append-only JSONL store, sequence numbers, SSE event streams, host/origin guards, project roots, outbox logic, and archive/tidy routines [packages/server/inbox.ts:1-165]().
  Sources: [packages/server/inbox.ts:1-165]()

- [Inbox MCP and Agent Bridge](#9.2) — Details the MCP server and agent-facing surface (`INBOX_MCP_TOOLS` including `send_message`, `read_thread`, `search`, `resolve_message`, `submit_guide`, `card`, `steps`), the stdio shim, session tagging, and wake mechanisms for Claude Code, Codex, Qwen, and T3 [packages/server/inbox-mcp.ts:1-100]().
  Sources: [packages/server/inbox-mcp.ts:1-100]()

- [Inbox Client Application](#9.3) — Explores `packages/inbox/App.tsx`, hash routing, theming with soft-look CSS tokens, `InboxList` rows, badges, sidebar, thread pane, row menus, tooltips, list intro options, and leader/follower SSE multiplexing [packages/inbox/App.tsx:1-119](), [packages/inbox/inbox.css:1-80]().
  Sources: [packages/inbox/App.tsx:1-119](), [packages/inbox/inbox.css:1-80]()

- [Threads, Replies and Composing](#9.4) — Explores the reply pipeline (`ComposerField`), skill reference autocomplete, reply drafts and paste persistence, multi-agent naming, compose dialog uploads, outbox auto-send, voice capture, and read/unread behaviors [packages/inbox/components/Thread.tsx:1-96]().
  Sources: [packages/inbox/components/Thread.tsx:1-96]()

- [Attachments and Full View](#9.5) — Summarizes attachment validation, blob storage, byte-range streaming, `AttachmentPane` layouts (side-by-side, full screen, mobile sheets), `FullViewBar`, image/video viewers, lightbox zoom, and Open In launchers [packages/inbox/components/Thread.tsx:25-35]()
  Sources: [packages/inbox/components/Thread.tsx:25-35]()

- [Board, Steps and Checklists](#9.6) — Covers the Kanban Board interface, `CardPanel`, the card data model, MCP card tools, workflow steps (`StepsList`), thread steps, checklist reveals, and board filtering rules [packages/inbox/App.tsx:96-105]()
  Sources: [packages/inbox/App.tsx:96-105]()

- [Search, Keyboard and Navigation](#9.7) — Focuses on the inverted search index (`packages/shared/inbox/search.ts`), search palette, type filters, keyboard shortcut maps, thread stepping, back focus, and parity tests [docs/agent-guides/inbox-notifications-and-agents.md:3-9]()
  Sources: [docs/agent-guides/inbox-notifications-and-agents.md:3-9]()

- [Mobile and Phone Experience](#9.8) — Details phone-specific behavior, the mobile ADR, responsive phone modules, option cards, image swipe, iOS keyboard shells, phone compose/send, toasts, and device pairing for remote phone access [docs/agent-guides/environment.md:7-7]()
  Sources: [docs/agent-guides/environment.md:7-7]()

- [Inbox Settings, Onboarding and Accounts](#9.9) — Covers Inbox settings sections, guided tours, first-run notifications, agent/harness connect steps, empty states, account management, usage stats, and the "Ask This Session" chat window [packages/inbox/App.tsx:90-105]()
  Sources: [packages/inbox/App.tsx:90-105]()

---

# Page: Inbox Server and Storage

# Inbox Server and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [AGENTS.md](AGENTS.md)
- [adr/implementation/inbox-mobile.md](adr/implementation/inbox-mobile.md)
- [adr/implementation/inbox-thread-state.md](adr/implementation/inbox-thread-state.md)
- [apps/hook/server/inbox-link-command.ts](apps/hook/server/inbox-link-command.ts)
- [docs/agent-guides/environment.md](docs/agent-guides/environment.md)
- [docs/agent-guides/inbox-machines.md](docs/agent-guides/inbox-machines.md)
- [docs/agent-guides/inbox-messages.md](docs/agent-guides/inbox-messages.md)
- [docs/agent-guides/inbox-window.md](docs/agent-guides/inbox-window.md)
- [docs/agent-guides/server-and-storage.md](docs/agent-guides/server-and-storage.md)
- [packages/core/inbox-actions.test.ts](packages/core/inbox-actions.test.ts)
- [packages/core/inbox-actions.ts](packages/core/inbox-actions.ts)
- [packages/core/inbox-project-labels.ts](packages/core/inbox-project-labels.ts)
- [packages/inbox/App.tsx](packages/inbox/App.tsx)
- [packages/inbox/api.ts](packages/inbox/api.ts)
- [packages/inbox/components/InboxList.tsx](packages/inbox/components/InboxList.tsx)
- [packages/inbox/components/Thread.tsx](packages/inbox/components/Thread.tsx)
- [packages/inbox/images.ts](packages/inbox/images.ts)
- [packages/inbox/inbox.css](packages/inbox/inbox.css)
- [packages/inbox/projectLabelRows.test.tsx](packages/inbox/projectLabelRows.test.tsx)
- [packages/inbox/projectLabels.test.ts](packages/inbox/projectLabels.test.ts)
- [packages/inbox/projectLabels.ts](packages/inbox/projectLabels.ts)
- [packages/inbox/reask.test.tsx](packages/inbox/reask.test.tsx)
- [packages/inbox/reask.ts](packages/inbox/reask.ts)
- [packages/server/inbox-actions.test.ts](packages/server/inbox-actions.test.ts)
- [packages/server/inbox-checkout-folders.test.ts](packages/server/inbox-checkout-folders.test.ts)
- [packages/server/inbox-checkout-folders.ts](packages/server/inbox-checkout-folders.ts)
- [packages/server/inbox-devices.test.ts](packages/server/inbox-devices.test.ts)
- [packages/server/inbox-devices.ts](packages/server/inbox-devices.ts)
- [packages/server/inbox-machines.test.ts](packages/server/inbox-machines.test.ts)
- [packages/server/inbox-machines.ts](packages/server/inbox-machines.ts)
- [packages/server/inbox-message-images.test.ts](packages/server/inbox-message-images.test.ts)
- [packages/server/inbox-message-images.ts](packages/server/inbox-message-images.ts)
- [packages/server/inbox-outbox.test.ts](packages/server/inbox-outbox.test.ts)
- [packages/server/inbox-outbox.ts](packages/server/inbox-outbox.ts)
- [packages/server/inbox-project-home-root.test.ts](packages/server/inbox-project-home-root.test.ts)
- [packages/server/inbox-project-root.test.ts](packages/server/inbox-project-root.test.ts)
- [packages/server/inbox-project-root.ts](packages/server/inbox-project-root.ts)
- [packages/server/inbox-worktree-projects.test.ts](packages/server/inbox-worktree-projects.test.ts)
- [packages/server/inbox.ts](packages/server/inbox.ts)
- [packages/shared/inbox/message-images.ts](packages/shared/inbox/message-images.ts)
- [packages/shared/inbox/store-actions.test.ts](packages/shared/inbox/store-actions.test.ts)
- [packages/shared/inbox/store-reask.test.ts](packages/shared/inbox/store-reask.test.ts)
- [packages/shared/inbox/store.test.ts](packages/shared/inbox/store.test.ts)
- [packages/shared/inbox/store.ts](packages/shared/inbox/store.ts)
- [tests/dom-test-list.txt](tests/dom-test-list.txt)
- [tests/e2e/inbox-actions.spec.ts](tests/e2e/inbox-actions.spec.ts)
- [tests/e2e/inbox-held-notice-line.spec.ts](tests/e2e/inbox-held-notice-line.spec.ts)
- [tests/e2e/inbox-message-images.spec.ts](tests/e2e/inbox-message-images.spec.ts)
- [tests/e2e/inbox-project-labels.spec.ts](tests/e2e/inbox-project-labels.spec.ts)
- [tests/e2e/playwright.config.ts](tests/e2e/playwright.config.ts)
- [tests/project-label-parity.test.ts](tests/project-label-parity.test.ts)

</details>



## Purpose and Scope

This page documents the internal architecture of the Plannotator Inbox server (`packages/server/inbox.ts`) and its backing persistence layer (`packages/shared/inbox/store.ts`). The Inbox is a local-first, single-instance asynchronous messaging and coordination surface between AI coding agents and human reviewers. It coordinates state across multiple agent runtimes (such as Claude Code, OpenCode, Pi, and Codex), managing append-only JSONL event logs, sequence numbers, Server-Sent Events (SSE) streaming, strict security guards, project worktree discovery, and outbox/tidy automation.

Sources: `[packages/server/inbox.ts:1-40]()`, `[packages/shared/inbox/store.ts:1-16]()`

---

## Server Lifecycle and Bind Rules

The Inbox runs as a long-lived local Bun HTTP server per machine (`plannotator inbox`) [packages/server/inbox.ts:2-4](). By default, it binds strictly to `127.0.0.1` and ignores global remote environment settings (`PLANNOTATOR_REMOTE` and `PLANNOTATOR_PORT`) to protect stored agent tokens and sensitive message contents [packages/server/inbox.ts:6-8](). 

Port selection uses the registry state: it attempts to reuse the last known port from the local registry file (`~/.plannotator/inbox/registry.json`), falling back to a random available port if necessary (never using port `19432`) [packages/server/inbox.ts:21-22](), `[packages/shared/inbox/registry.ts:156-163]()`.

```mermaid
graph TD
    subcode ["Code Entity Space"]
    Start["startInboxServer()"] --> ReadReg["readInboxRegistry()"]
    ReadReg --> BindLoopback["Bun.serve(127.0.0.1)"]
    BindLoopback --> RegisterPort["writeInboxRegistry()"]
    TailscaleOpt["plannotator inbox --tailscale"] --> TailscaleServe["tailscale serve"]
    TailscaleServe --> DoorListener["inbox-devices.ts / inbox-lan.ts"]
    
    style Start fill:none,stroke:#000,stroke-width:1px
    style BindLoopback fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Inbox server startup flow and binding logic.*

Sources: `[packages/server/inbox.ts:2-23]()`, `[packages/shared/inbox/registry.ts:156-163]()`

---

## Security Model and Request Guards

Every incoming HTTP request processed by `packages/server/inbox.ts` passes through a strict, ordered evaluation pipeline to ensure request validity and prevent cross-site request forgery or unauthorized network access [packages/server/inbox.ts:24-39]().

| Step | Scope / Route | Rule & Enforcement | Code Reference |
| :--- | :--- | :--- | :--- |
| **1** | General / Host Header | Host header must match loopback designations (`localhost`, `127.0.0.1`, `[::1]`). Tailnet requests are pre-filtered via dedicated listeners. | `[packages/server/inbox.ts:25-31]()`, `[packages/shared/loopback-host.ts:1-106]()` |
| **2** | `/mcp` | Model Context Protocol endpoints reject any non-loopback Host or any Origin header. Browsers are never valid MCP clients here. | `[packages/server/inbox.ts:32-33]()` |
| **3** | Control & Bridge Routes | `/api/inbox/control/*` and `/api/inbox/bridge/*` require a matching loopback host, zero/matching Origin, and the registry bearer token. | `[packages/server/inbox.ts:34-36]()` |
| **4** | State-Changing UI Routes | POST/PUT requests from the UI require `isSameOriginOrNoOrigin` validation and a valid `serverSession` nonce (returning `409` if mismatched). | `[packages/server/inbox.ts:37-38]()`, `[packages/core/server-session.ts:1-35]()` |

No CORS headers are emitted by default, ensuring external web contexts cannot read response bodies [packages/server/inbox.ts:39]().

Sources: `[packages/server/inbox.ts:24-39]`, `[packages/core/server-session.ts:1-35]`, `[packages/shared/loopback-host.ts:1-106]()`

---

## Append-Only JSONL Store and Sequence Numbers

The storage subsystem (`packages/shared/inbox/store.ts`) implements an append-only JSONL (JSON Lines) pattern stored per project under `${dataDir}/inbox/` [packages/shared/inbox/store.ts:2-3](). 

### Key Characteristics:
* **Single Writer Model**: The Inbox server process is the sole writer. Every mutation appends exactly one line representing a full snapshot of the record [packages/shared/inbox/store.ts:5-6]().
* **Crash Recovery**: Malformed or torn lines (caused by sudden process termination) are safely handled on read by skipping invalid JSON, or appending a newline before subsequent writes so torn fragments remain isolated [packages/shared/inbox/store.ts:8-11]().
* **Sequence Numbers (`seq`)**: Every state change increments a monotonic sequence counter across the store. Subscribers receive events strictly ordered by `seq` [packages/shared/inbox/store.ts:7]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    Mutation["InboxStore mutation"] --> AppendFile["appendFileSync(JSONL)"]
    AppendFile --> IncrementSeq["Increment monotonic seq"]
    IncrementSeq --> UpdateMemory["Update in-memory state view"]
    UpdateMemory --> NotifySubscribers["InboxListener(line)"]
    
    style Mutation fill:none,stroke:#000,stroke-width:1px
    style AppendFile fill:none,stroke:#000,stroke-width:1px
    style NotifySubscribers fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Data flow for store mutations and event broadcasting.*

Sources: `[packages/shared/inbox/store.ts:1-15]()`, `[packages/shared/inbox/schema.ts:1-94]()`

---

## Server-Sent Events (SSE) Event Stream

Real-time synchronization between the Inbox server and connected clients (such as the Vite SPA single-file app in `packages/inbox`) is maintained via an SSE endpoint.

* **Client Subscriptions**: Clients connect to the event stream endpoint to receive live updates whenever `InboxStore` appends a line [packages/shared/inbox/store.ts:7]().
* **Event Multiplexing**: Events are serialized with their corresponding sequence numbers, allowing clients to detect dropped frames, reconcile state gaps, and trigger selective component re-renders (e.g., refreshing open thread panes or inbox list rows).

Sources: `[packages/server/inbox.ts:133-136]()`, `[packages/shared/inbox/store.ts:1-15]()`

---

## Project Roots, Worktrees, and Multi-Machine Views

Inbox items and threads are organized around project roots and git/jj worktrees. 

* **Project Discovery**: `packages/server/inbox-checkout-folders.ts` and `packages/server/inbox-project-root.ts` scan filesystem boundaries to group agent interactions under canonical project identifiers (`prj_...`) [packages/server/inbox.ts:129-130]().
* **Multi-Machine View**: `packages/server/inbox-machines.ts` handles synchronization and state aggregation across linked developer machines and devices (`ibx_...`), allowing a central or secondary Inbox instance to inspect pending queues, connection health, and remote states [packages/server/inbox.ts:134-135](), `[packages/server/inbox-machines.ts:1-50]()`.

Sources: `[packages/server/inbox.ts:129-135]()`, `[packages/server/inbox-checkout-folders.ts:1-30]()`, `[packages/server/inbox-machines.ts:1-50]()`

---

## Outbox, Tidy, and Archive Logic

The Inbox incorporates automated background lifecycle management for stale messages, completed workflows, and outbound cross-machine communications:

* **Outbox Queuing**: Outbound actions directed at disconnected agent sessions or remote devices are persisted in an outbox queue (`packages/server/inbox-outbox.ts`) with retry and delivery state tracking (`queued`, `sending`, `delivered`, `refused`, `parked`) [packages/server/inbox.ts:135](), `[packages/server/inbox-outbox.ts:1-30]()`.
* **Tidy and Archive Logic**: `packages/server/inbox-tidy.ts` executes cleanup routines, archiving resolved threads, sweeping unused attachments, and pruning stale agent asks based on configurable retention and activity heuristics [packages/server/inbox.ts:131](), `[packages/shared/inbox/tidy.ts:1-30]()`.

Sources: `[packages/server/inbox.ts:130-137]`, `[packages/server/inbox-outbox.ts:1-30]`, `[packages/shared/inbox/tidy.ts:1-30]()`

---

# Page: Inbox MCP and Agent Bridge

# Inbox MCP and Agent Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/hook/hooks/mod/inbox-contract.ts](apps/hook/hooks/mod/inbox-contract.ts)
- [apps/hook/hooks/mod/inbox-default-tools.ts](apps/hook/hooks/mod/inbox-default-tools.ts)
- [apps/hook/server/card-command.test.ts](apps/hook/server/card-command.test.ts)
- [apps/hook/server/card-command.ts](apps/hook/server/card-command.ts)
- [apps/hook/server/inbox-call-command.test.ts](apps/hook/server/inbox-call-command.test.ts)
- [apps/hook/server/inbox-call-command.ts](apps/hook/server/inbox-call-command.ts)
- [apps/hook/server/inbox-cli.test.ts](apps/hook/server/inbox-cli.test.ts)
- [apps/hook/server/inbox-command.ts](apps/hook/server/inbox-command.ts)
- [apps/hook/server/inbox-help.ts](apps/hook/server/inbox-help.ts)
- [apps/hook/server/inbox-mcp-shim.ts](apps/hook/server/inbox-mcp-shim.ts)
- [apps/marketing/src/content/docs/reference/inbox.md](apps/marketing/src/content/docs/reference/inbox.md)
- [docs/agent-guides/inbox-foundation.md](docs/agent-guides/inbox-foundation.md)
- [docs/agent-guides/inbox-notifications-and-agents.md](docs/agent-guides/inbox-notifications-and-agents.md)
- [packages/core/inbox-cards.ts](packages/core/inbox-cards.ts)
- [packages/core/inbox-t3.ts](packages/core/inbox-t3.ts)
- [packages/core/inbox-types.ts](packages/core/inbox-types.ts)
- [packages/server/inbox-agent-notes-refresh.test.ts](packages/server/inbox-agent-notes-refresh.test.ts)
- [packages/server/inbox-agent-notes.ts](packages/server/inbox-agent-notes.ts)
- [packages/server/inbox-cards.test.ts](packages/server/inbox-cards.test.ts)
- [packages/server/inbox-codex-wake.test.ts](packages/server/inbox-codex-wake.test.ts)
- [packages/server/inbox-codex-wake.ts](packages/server/inbox-codex-wake.ts)
- [packages/server/inbox-mcp-cards.ts](packages/server/inbox-mcp-cards.ts)
- [packages/server/inbox-mcp.ts](packages/server/inbox-mcp.ts)
- [packages/server/inbox-question-openers.test.ts](packages/server/inbox-question-openers.test.ts)
- [packages/server/inbox-qwen-wake.test.ts](packages/server/inbox-qwen-wake.test.ts)
- [packages/server/inbox-qwen-wake.ts](packages/server/inbox-qwen-wake.ts)
- [packages/server/inbox-t3-wake.test.ts](packages/server/inbox-t3-wake.test.ts)
- [packages/server/inbox-t3-wake.ts](packages/server/inbox-t3-wake.ts)
- [packages/shared/inbox/connection.ts](packages/shared/inbox/connection.ts)
- [packages/shared/inbox/question-openers.test.ts](packages/shared/inbox/question-openers.test.ts)
- [packages/shared/inbox/question-openers.ts](packages/shared/inbox/question-openers.ts)
- [packages/shared/inbox/store-cards.test.ts](packages/shared/inbox/store-cards.test.ts)
- [packages/t3-code/auth-delivery.test.ts](packages/t3-code/auth-delivery.test.ts)
- [packages/t3-code/delivery.ts](packages/t3-code/delivery.ts)
- [packages/t3-code/package.json](packages/t3-code/package.json)
- [tests/helpers/fake-t3.ts](tests/helpers/fake-t3.ts)

</details>



## Purpose and Scope
This page details the Model Context Protocol (MCP) server layer and agent-facing integration surface for the Plannotator Inbox. It covers the server implementation in `packages/server/inbox-mcp.ts`, the stdio shim bridge in `apps/hook/server/inbox-call-command.ts` and `apps/hook/server/inbox-mcp-shim.ts`, session metadata injection schemas from `packages/shared/inbox/connection.ts`, and asynchronous wake routers for Claude Code, Codex, Qwen, and T3.

Sources: `packages/server/inbox-mcp.ts:1-70`, `apps/hook/server/inbox-mcp-shim.ts:1-20`, `packages/shared/inbox/connection.ts:1-40`

---

## 1. The MCP Server Surface and Tool Registry

The Inbox exposes a stateless MCP endpoint at `/mcp` via `packages/server/inbox-mcp.ts`. The registry of available tools is defined by `INBOX_MCP_TOOLS`: `send_message`, `read_thread`, `search`, `resolve_message`, `submit_guide`, `get_guide_brief`, `card`, and `steps`.

```typescript
export const INBOX_MCP_TOOLS = ["send_message", "read_thread", "search", "resolve_message", "get_guide_brief", "submit_guide", "card", "steps"] as const;
```
[packages/server/inbox-mcp.ts:48-49]()

Each tool call validates input structures against Zod schemas. Successful executions return structured content and a plaintext summary; refusals or validation failures set `isError: true` with a formatted `<snake_code>: <message>` string.

```mermaid
graph TD
    title "MCP Server Routing and Natural Language Execution"
    AgentRequest["Agent MCP Request"] --> StdioShim["apps/hook/server/inbox-mcp-shim.ts"]
    StdioShim --> HttpProxy["POST /mcp Route"]
    HttpProxy --> McpServer["packages/server/inbox-mcp.ts"]
    McpServer --> ToolRouter{"Tool Dispatcher"}
    ToolRouter -->|send_message| SendHandler["packages/server/inbox-mcp.ts"]
    ToolRouter -->|read_thread| ReadHandler["packages/server/inbox-mcp-read.ts"]
    ToolRouter -->|search| SearchHandler["packages/server/inbox-mcp-search.ts"]
    ToolRouter -->|card| CardHandler["packages/server/inbox-mcp-cards.ts"]
```
Sources: `packages/server/inbox-mcp.ts:1-68`, `apps/hook/server/inbox-mcp-shim.ts:1-15`

---

## 2. Stdio Shim and Auto-Start Proxying

Agents without native HTTP transport support connect via the stdio shim binary execution (`plannotator inbox mcp`), implemented in `apps/hook/server/inbox-mcp-shim.ts`. 

- **JSON-RPC Proxying**: Reads JSON-RPC payloads from `stdin`, posts them to the local Inbox HTTP `/mcp` endpoint, and forwards responses to `stdout`.
- **Auto-Start Mechanism**: Inspects `inbox/inbox.json` on every incoming message. If the local Inbox server is stopped, it initializes an automatic background spawn via `plannotator inbox --background` without displaying a browser tab.
- **Context Injection**: Automatically appends context variables such as `project_path` (derived from the working directory or `PLANNOTATOR_CWD`) and `agent_session` when omitted by the calling agent model.

Sources: `docs/agent-guides/inbox-foundation.md:12-15`, `apps/hook/server/inbox-mcp-shim.ts:1-40`

---

## 3. Scripted Execution via `plannotator inbox call`

To allow non-interactive scripts or automated agent pipelines to interact with the Inbox without continuous MCP stream handshakes, Plannotator provides `plannotator inbox call`.

- **Command Syntax**: Accepts action names and inline JSON string arguments or reads JSON payloads from `stdin` via `apps/hook/server/inbox-call-command.ts`.
- **Automatic Daemonization**: Like the MCP shim, it ensures the background Inbox server is running before executing commands.
- **Data Serialization**: Outputs results directly as structured JSON to `stdout`, allowing downstream scripts to evaluate message IDs, threading states, or tidy operations.

Sources: `apps/marketing/src/content/docs/reference/inbox.md:31-31`, `apps/hook/server/inbox-call-command.ts:1-35`

---

## 4. Session Tagging, Context, and Metadata

The bridge maintains strict isolation between concurrent agent runs by attaching session context descriptors (`INBOX_FILLED_ARGUMENTS`) to every request.

```typescript
export const INBOX_FILLED_ARGUMENTS = ['project_path', 'agent_session', 'agent_host', 'agent_name'] as const
```
[packages/shared/inbox/connection.ts:72-72]()

```mermaid
graph TD
    title "Agent Session Context Mapping"
    HostEnv["Agent Host Environment"] --> ShimBridge["apps/hook/server/inbox-mcp-shim.ts"]
    ShimBridge --> SessionPayload["packages/shared/inbox/connection.ts"]
    SessionPayload --> FieldProj["project_path"]
    SessionPayload --> FieldSes["agent_session"]
    SessionPayload --> FieldHost["agent_host"]
    SessionPayload --> FieldName["agent_name"]
    FieldProj --> InboxServer["packages/server/inbox.ts"]
    FieldSes --> InboxServer
    FieldHost --> InboxServer
    FieldName --> InboxServer
```

- `project_path`: Resolves the absolute project root or repository path.
- `agent_session`: Unique identifier for the agent execution instance.
- `agent_host`: Identifies the client container (e.g., `codex`, `qwen`, `claude`).
- `agent_name`: Human-readable designation of the agent harness.
- **Metadata Flags**: `INBOX_WAKES_META_KEY` (`ai.plannotator/inbox-wakes`) and `INBOX_WORKING_FOLDER_META_KEY` (`ai.plannotator/working-folder`) instruct the server on turn resumption capabilities and detached working directories.

Sources: `packages/shared/inbox/connection.ts:70-135`, `apps/hook/server/inbox-mcp-shim.ts:25-50`

---

## 5. Agent-Specific Wake Mechanisms

When a human replies to an Inbox thread, the server dispatches wake signals depending on the target agent host runtime:

- **Claude Code**: Leverages the local mod integration and socket hooks, triggering an automatic turn resumption via `INBOX_WAKES_META_KEY`.
- **Codex**: Managed by `packages/server/inbox-codex-wake.ts`. Because Codex lacks a persistent background polling plugin, the Inbox queues human replies on disk (`inbox/codex-queue/`) and invokes `codex queue --thread=<id> --message=<text>` to inject turns into active sessions.
- **Qwen Code**: Managed by `packages/server/inbox-qwen-wake.ts`, tracking queue structures and CLI entry points.
- **T3 Code**: Managed via `packages/t3-code/`, handling session communication protocols and response dispatch.

Sources: `packages/server/inbox-codex-wake.ts:1-65`, `packages/server/inbox-qwen-wake.ts:1-30`, `packages/t3-code/delivery.ts:1-20`

---

# Page: Inbox Client Application

# Inbox Client Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [AGENTS.md](AGENTS.md)
- [docs/agent-guides/environment.md](docs/agent-guides/environment.md)
- [docs/agent-guides/inbox-messages.md](docs/agent-guides/inbox-messages.md)
- [docs/agent-guides/inbox-window.md](docs/agent-guides/inbox-window.md)
- [docs/agent-guides/server-and-storage.md](docs/agent-guides/server-and-storage.md)
- [packages/core/inbox-tidy.ts](packages/core/inbox-tidy.ts)
- [packages/inbox/App.tsx](packages/inbox/App.tsx)
- [packages/inbox/api.ts](packages/inbox/api.ts)
- [packages/inbox/clickToRefresh.test.tsx](packages/inbox/clickToRefresh.test.tsx)
- [packages/inbox/componentTooltips.test.tsx](packages/inbox/componentTooltips.test.tsx)
- [packages/inbox/components/CopyMenus.tsx](packages/inbox/components/CopyMenus.tsx)
- [packages/inbox/components/DeliveryTick.tsx](packages/inbox/components/DeliveryTick.tsx)
- [packages/inbox/components/EmptyThreadPanel.tsx](packages/inbox/components/EmptyThreadPanel.tsx)
- [packages/inbox/components/InboxList.tsx](packages/inbox/components/InboxList.tsx)
- [packages/inbox/components/ListLookIntro.tsx](packages/inbox/components/ListLookIntro.tsx)
- [packages/inbox/components/RowMenu.tsx](packages/inbox/components/RowMenu.tsx)
- [packages/inbox/components/RowTip.tsx](packages/inbox/components/RowTip.tsx)
- [packages/inbox/components/Sidebar.tsx](packages/inbox/components/Sidebar.tsx)
- [packages/inbox/components/Thread.tsx](packages/inbox/components/Thread.tsx)
- [packages/inbox/components/Tidy.tsx](packages/inbox/components/Tidy.tsx)
- [packages/inbox/components/useContextMenuTrigger.ts](packages/inbox/components/useContextMenuTrigger.ts)
- [packages/inbox/connectPrompt.test.ts](packages/inbox/connectPrompt.test.ts)
- [packages/inbox/connectPrompt.ts](packages/inbox/connectPrompt.ts)
- [packages/inbox/connectPromptRow.test.tsx](packages/inbox/connectPromptRow.test.tsx)
- [packages/inbox/copyMarkdown.ts](packages/inbox/copyMarkdown.ts)
- [packages/inbox/copyMessage.test.tsx](packages/inbox/copyMessage.test.tsx)
- [packages/inbox/guideRequest.test.tsx](packages/inbox/guideRequest.test.tsx)
- [packages/inbox/guideRequest.ts](packages/inbox/guideRequest.ts)
- [packages/inbox/icons.tsx](packages/inbox/icons.tsx)
- [packages/inbox/inbox.css](packages/inbox/inbox.css)
- [packages/inbox/listIntro.test.ts](packages/inbox/listIntro.test.ts)
- [packages/inbox/listIntro.ts](packages/inbox/listIntro.ts)
- [packages/inbox/listIntroDialog.test.tsx](packages/inbox/listIntroDialog.test.tsx)
- [packages/inbox/listLabels.test.tsx](packages/inbox/listLabels.test.tsx)
- [packages/inbox/listLook.test.tsx](packages/inbox/listLook.test.tsx)
- [packages/inbox/listLook.ts](packages/inbox/listLook.ts)
- [packages/inbox/liveStream.test.ts](packages/inbox/liveStream.test.ts)
- [packages/inbox/liveStream.ts](packages/inbox/liveStream.ts)
- [packages/inbox/rowMenu.test.tsx](packages/inbox/rowMenu.test.tsx)
- [packages/inbox/rowMenu.ts](packages/inbox/rowMenu.ts)
- [packages/inbox/rowTip.test.tsx](packages/inbox/rowTip.test.tsx)
- [packages/inbox/sharedEvents.test.ts](packages/inbox/sharedEvents.test.ts)
- [packages/inbox/sharedEvents.ts](packages/inbox/sharedEvents.ts)
- [packages/inbox/shell/ListColumnEdge.tsx](packages/inbox/shell/ListColumnEdge.tsx)
- [packages/inbox/shortcuts/list.shortcuts.ts](packages/inbox/shortcuts/list.shortcuts.ts)
- [packages/inbox/testing/tooltip.ts](packages/inbox/testing/tooltip.ts)
- [packages/inbox/threadHeader.test.tsx](packages/inbox/threadHeader.test.tsx)
- [packages/inbox/threadNameMeta.test.tsx](packages/inbox/threadNameMeta.test.tsx)
- [packages/inbox/threadPanel.test.tsx](packages/inbox/threadPanel.test.tsx)
- [packages/inbox/threadPanel.ts](packages/inbox/threadPanel.ts)
- [packages/inbox/threadReadRetry.test.tsx](packages/inbox/threadReadRetry.test.tsx)
- [packages/inbox/tidyMenu.test.tsx](packages/inbox/tidyMenu.test.tsx)
- [packages/server/inbox-list-intro.test.ts](packages/server/inbox-list-intro.test.ts)
- [packages/server/inbox-shared-windows.test.ts](packages/server/inbox-shared-windows.test.ts)
- [packages/server/inbox-windows.ts](packages/server/inbox-windows.ts)
- [packages/server/inbox.ts](packages/server/inbox.ts)
- [packages/shared/inbox/store.ts](packages/shared/inbox/store.ts)
- [tests/dom-test-list.txt](tests/dom-test-list.txt)
- [tests/e2e/VERIFICATION-shared-events.md](tests/e2e/VERIFICATION-shared-events.md)
- [tests/e2e/inbox-copy-message.spec.ts](tests/e2e/inbox-copy-message.spec.ts)
- [tests/e2e/inbox-list-intro.spec.ts](tests/e2e/inbox-list-intro.spec.ts)
- [tests/e2e/inbox-list-options.spec.ts](tests/e2e/inbox-list-options.spec.ts)
- [tests/e2e/inbox-live-reconnect.spec.ts](tests/e2e/inbox-live-reconnect.spec.ts)
- [tests/e2e/inbox-phone-thread-header.spec.ts](tests/e2e/inbox-phone-thread-header.spec.ts)
- [tests/e2e/inbox-request-guide.spec.ts](tests/e2e/inbox-request-guide.spec.ts)
- [tests/e2e/inbox-row-menu.spec.ts](tests/e2e/inbox-row-menu.spec.ts)
- [tests/e2e/inbox-shared-events-webkit.spec.ts](tests/e2e/inbox-shared-events-webkit.spec.ts)
- [tests/e2e/inbox-shared-events-world.ts](tests/e2e/inbox-shared-events-world.ts)
- [tests/e2e/inbox-shared-events.spec.ts](tests/e2e/inbox-shared-events.spec.ts)
- [tests/e2e/inbox-sidebar.spec.ts](tests/e2e/inbox-sidebar.spec.ts)
- [tests/e2e/inbox-thread-panel.spec.ts](tests/e2e/inbox-thread-panel.spec.ts)
- [tests/e2e/inbox-tooltips.spec.ts](tests/e2e/inbox-tooltips.spec.ts)
- [tests/e2e/playwright.config.ts](tests/e2e/playwright.config.ts)

</details>



## Purpose and Scope

This page documents the technical architecture, component composition, and event multiplexing model of the Plannotator Inbox client application (`packages/inbox/App.tsx`). The Inbox client is a single-page application (SPA) built to serve as an asynchronous, local-first communication channel between coding agents and human reviewers. It manages hash-based routing, applies the "Soft" look visual design tokens (`packages/inbox/inbox.css`), orchestrates core panes (`Sidebar`, `InboxList`, `ThreadPane`), provides contextual row menus and tooltips, manages onboarding/tidy workflows, and implements a leader/follower Server-Sent Events (SSE) multiplexing protocol across browser tabs.

Sources: `[packages/inbox/App.tsx:1-11]()`, `[packages/inbox/inbox.css:1-65]()`, `[docs/agent-guides/inbox-window.md:1-11]()`

---

## 1. Hash Routing and App Initialization

The Inbox client relies entirely on URL hash fragments for navigation without requiring server-side route handling. Routing state is parsed and updated via window location hash listeners in `packages/inbox/App.tsx`.

Supported route patterns include:
- `#thread=msg_…`: Opens a specific conversation thread.
- `#project=prj_…`: Filters the view to a specific project.
- `#settings`: Opens the general settings page or mobile section list.
- `#settings/<section>`: Directs to specific settings panes (`general`, `agents`, `prompts`, `devices`, `capabilities`, `archived`, `storage`, `about`).
- `&file=att_…` combined with `&view=full|side`: Opens attached files directly in side-by-side or full-screen mode.

```mermaid
graph TD
    A["URL Hash Change"] --> B["packages/inbox/App.tsx"]
    B --> C{"Hash Parser"}
    C -->|#thread=msg_...| D["ThreadPane Component"]
    C -->|#project=prj_...| E["InboxList Project Filter"]
    C -->|#settings/...| F["SettingsPage Component"]
    C -->|#file=att_...| G["AttachmentPane / Viewer"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Hash routing resolution pipeline mapping URL state to UI components in `App.tsx`.*

Sources: `[packages/inbox/App.tsx:1-120]()`, `[docs/agent-guides/inbox-window.md:1-11]()`

---

## 2. Theming and The Soft Look CSS Tokens

The visual styling of the Inbox is governed by `packages/inbox/inbox.css`, which implements the approved "Soft" UI design token specification (`.product/approved/inbox-soft/`). The system applies an `ib-` prefix to all custom CSS variables to avoid colliding with core UI tokens (`@plannotator/ui/theme.css`).

### Token Mechanics and Switches

The Soft look uses a space-toggle pattern (`--ib-soft-x: ;` for enabled, `initial` for disabled) to dynamically swap layout metrics, shadow models, and surface properties without duplicating style declarations.

| Token / Switch | Description |
| :--- | :--- |
| `--ib-soft-ground` | Tinted ground surface underlying floating panes. |
| `--ib-soft-panes` | Transforms flat window containers into rounded floating panes with 8px gutters. |
| `--ib-soft-rows` | Removes traditional hairlines between list items, relying purely on spatial layout. |
| `--ib-soft-badges` | Changes stopped and hold-up markers into soft tinted pills. |
| `--ib-soft-float` | Applies specialized soft shadows without geometric borders to menus, dialogs, and toasts. |

Sources: `[packages/inbox/inbox.css:1-75]()`, `[docs/agent-guides/inbox-window.md:1-6]()`

---

## 3. Core Component Architecture

The Inbox UI is partitioned into three primary layout pillars managed by `App.tsx`: the `Sidebar`, the `InboxList`, and the `ThreadPane`.

```mermaid
graph TD
    Root["App.tsx Root"] --> SP["Sidebar.tsx"]
    Root --> IL["InboxList.tsx"]
    Root --> TP["Thread.tsx (ThreadPane)"]
    
    IL --> Row["InboxListRow Items"]
    TP --> Viewer["@plannotator/ui Viewer"]
    TP --> Attr["AttachmentPane.tsx"]
    TP --> Comp["ComposerField.tsx"]

    style Root fill:#fff,stroke:#000,stroke-width:1px
    style SP fill:#fff,stroke:#000,stroke-width:1px
    style IL fill:#fff,stroke:#000,stroke-width:1px
    style TP fill:#fff,stroke:#000,stroke-width:1px
    style Row fill:#fff,stroke:#000,stroke-width:1px
    style Viewer fill:#fff,stroke:#000,stroke-width:1px
    style Attr fill:#fff,stroke:#000,stroke-width:1px
    style Comp fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Component hierarchy inside `App.tsx` showing the relationship between structural containers and functional views.*

### Sidebar (`Sidebar.tsx`)
Handles project scoping, machine switching across connected instances, and primary navigation segments (Inbox, Board, Steps, Settings, Archived).

### InboxList (`InboxList.tsx`)
Renders conversation rows and status badges. It processes real-time list updates, filtering items by project, unread status, or snooze configurations (`@plannotator/core/inbox-snooze`).

### ThreadPane (`Thread.tsx`)
Renders the full message history of an active thread. It embeds the Plannotator core `@plannotator/ui/components/Viewer` to display question cards, decision controls, and rich markdown blocks alongside specialized attachment panes (`AttachmentPane.tsx`).

Sources: `[packages/inbox/App.tsx:70-96]()`, `[packages/inbox/components/Sidebar.tsx]()`, `[packages/inbox/components/InboxList.tsx]()`, `[packages/inbox/components/Thread.tsx:1-96]()`

---

## 4. Row Menus, Tooltips, and Icons

Contextual actions for threads and individual messages are encapsulated in specialized floating menu wrappers and tooltips.

- **Row Menus (`RowMenu.tsx`)**: Provides quick actions for individual list rows, including archiving, snoozing, copying thread identifiers, and marking read/unread status.
- **Tooltips (`RowTip.tsx`, `ComponentTooltips`)**: Manages delayed hover cards and shortcut hints across icon buttons.
- **Icons (`icons.tsx`)**: Supplies a centralized SVG icon registry used across list badges, delivery state indicators, and message headers.

Sources: `[packages/inbox/App.tsx:87-89]()`, `[packages/inbox/components/RowMenu.tsx]()`, `[packages/inbox/components/RowTip.tsx]()`, `[packages/inbox/icons.tsx]()`

---

## 5. List Intro, Tidy Options, and Navigation

To guide first-time users and maintain cleanliness over time, the Inbox includes specialized onboarding and maintenance overlays:

- **List Intro (`ListLookIntro.tsx`, `listIntro.ts`)**: Introduces new users to inbox navigation, managing onboarding state persistence and interactive prompts.
- **Tidy Options (`Tidy.tsx`, `@plannotator/core/inbox-tidy`)**: Automatically collapses resolved threads, filters out withdrawn agent tasks, and provides batch cleanup operations.
- **Search Host (`SearchHost.tsx`)**: Implements inverted search indexing over message bodies, supporting type filters and quick keyboard navigation.

Sources: `[packages/inbox/App.tsx:81-110]()`, `[packages/inbox/components/Tidy.tsx]()`, `[packages/inbox/components/ListLookIntro.tsx]()`, `[packages/core/inbox-tidy.ts]()`

---

## 6. Shared-Events Leader/Follower SSE Multiplexing

When multiple browser tabs or windows are open to the Inbox simultaneously, `sharedEvents.ts` coordinates communication to prevent redundant server polling and event processing storms.

```mermaid
graph TD
    Server["Inbox Server SSE Stream (/api/inbox/events)"] --> LeaderTab["Leader Window / Tab"]
    LeaderTab -->|BroadcastChannel API| FollowerA["Follower Tab A"]
    LeaderTab -->|BroadcastChannel API| FollowerB["Follower Tab B"]

    subgraph "Client Tab Cluster"
        LeaderTab
        FollowerA
        FollowerB
    end

    style Server fill:#fff,stroke:#000,stroke-width:1px
    style LeaderTab fill:#fff,stroke:#000,stroke-width:1px
    style FollowerA fill:#fff,stroke:#000,stroke-width:1px
    style FollowerB fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 3: Leader/follower SSE multiplexing flow using `BroadcastChannel` in `sharedEvents.ts`.*

- **Leader Election**: Tabs contend for the leadership role using browser storage locks or channel announcements.
- **SSE Multiplexing**: Only the designated leader tab maintains an active `EventSource` connection to the backend server (`/api/inbox/events`).
- **Event Distribution**: Incoming SSE payloads are prepared and broadcast to all follower tabs via the `BroadcastChannel` API (`prepareInboxEvents`, `discardPreparedInboxEvents`), keeping all open UI instances synchronized without hammering the local HTTP server.

Sources: `[packages/inbox/App.tsx:49]()`, `[packages/inbox/sharedEvents.ts]()`

---

# Page: Threads, Replies and Composing

# Threads, Replies and Composing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-guides/inbox-compose.md](docs/agent-guides/inbox-compose.md)
- [packages/core/inbox-reply-draft.test.ts](packages/core/inbox-reply-draft.test.ts)
- [packages/core/inbox-reply-draft.ts](packages/core/inbox-reply-draft.ts)
- [packages/inbox/caretMenu.test.ts](packages/inbox/caretMenu.test.ts)
- [packages/inbox/caretMenu.ts](packages/inbox/caretMenu.ts)
- [packages/inbox/components/ComposerField.tsx](packages/inbox/components/ComposerField.tsx)
- [packages/inbox/components/DraftLabel.tsx](packages/inbox/components/DraftLabel.tsx)
- [packages/inbox/components/NewMessage.tsx](packages/inbox/components/NewMessage.tsx)
- [packages/inbox/components/ReplyRecipient.tsx](packages/inbox/components/ReplyRecipient.tsx)
- [packages/inbox/components/ReplyRoute.tsx](packages/inbox/components/ReplyRoute.tsx)
- [packages/inbox/components/VoiceMic.tsx](packages/inbox/components/VoiceMic.tsx)
- [packages/inbox/compose.test.tsx](packages/inbox/compose.test.tsx)
- [packages/inbox/compose/ComposeDialog.tsx](packages/inbox/compose/ComposeDialog.tsx)
- [packages/inbox/compose/ComposeFiles.tsx](packages/inbox/compose/ComposeFiles.tsx)
- [packages/inbox/compose/ToPicker.tsx](packages/inbox/compose/ToPicker.tsx)
- [packages/inbox/compose/model.ts](packages/inbox/compose/model.ts)
- [packages/inbox/compose/paste.ts](packages/inbox/compose/paste.ts)
- [packages/inbox/composeModel.test.ts](packages/inbox/composeModel.test.ts)
- [packages/inbox/endedSession.test.tsx](packages/inbox/endedSession.test.tsx)
- [packages/inbox/held.test.ts](packages/inbox/held.test.ts)
- [packages/inbox/held.ts](packages/inbox/held.ts)
- [packages/inbox/markRead.ts](packages/inbox/markRead.ts)
- [packages/inbox/markUnread.test.tsx](packages/inbox/markUnread.test.tsx)
- [packages/inbox/multiAgentNames.test.tsx](packages/inbox/multiAgentNames.test.tsx)
- [packages/inbox/openStaysPut.test.tsx](packages/inbox/openStaysPut.test.tsx)
- [packages/inbox/paste.test.ts](packages/inbox/paste.test.ts)
- [packages/inbox/pasteDraft.test.tsx](packages/inbox/pasteDraft.test.tsx)
- [packages/inbox/pasteFiles.test.tsx](packages/inbox/pasteFiles.test.tsx)
- [packages/inbox/pasteText.test.tsx](packages/inbox/pasteText.test.tsx)
- [packages/inbox/questionCardPhone.test.tsx](packages/inbox/questionCardPhone.test.tsx)
- [packages/inbox/replyDraft.ts](packages/inbox/replyDraft.ts)
- [packages/inbox/replyDraftFiles.test.tsx](packages/inbox/replyDraftFiles.test.tsx)
- [packages/inbox/replyDraftHttp.ts](packages/inbox/replyDraftHttp.ts)
- [packages/inbox/replyDrafts.test.tsx](packages/inbox/replyDrafts.test.tsx)
- [packages/inbox/replyRecipient.test.tsx](packages/inbox/replyRecipient.test.tsx)
- [packages/inbox/replyRecipients.test.ts](packages/inbox/replyRecipients.test.ts)
- [packages/inbox/replyRecipients.ts](packages/inbox/replyRecipients.ts)
- [packages/inbox/rowDelivery.test.ts](packages/inbox/rowDelivery.test.ts)
- [packages/inbox/skillListRoom.test.tsx](packages/inbox/skillListRoom.test.tsx)
- [packages/inbox/voice.ts](packages/inbox/voice.ts)
- [packages/inbox/voiceComposeRenders.test.tsx](packages/inbox/voiceComposeRenders.test.tsx)
- [packages/inbox/voiceDebugLog.test.ts](packages/inbox/voiceDebugLog.test.ts)
- [packages/inbox/voiceLine.ts](packages/inbox/voiceLine.ts)
- [packages/inbox/voiceParts.test.ts](packages/inbox/voiceParts.test.ts)
- [packages/inbox/voicePress.ts](packages/inbox/voicePress.ts)
- [packages/inbox/voiceRecorder.ts](packages/inbox/voiceRecorder.ts)
- [packages/inbox/voiceSession.test.ts](packages/inbox/voiceSession.test.ts)
- [packages/inbox/voiceSession.ts](packages/inbox/voiceSession.ts)
- [packages/server/inbox-compose.ts](packages/server/inbox-compose.ts)
- [packages/server/inbox-reply-drafts.test.ts](packages/server/inbox-reply-drafts.test.ts)
- [packages/server/inbox-reply-drafts.ts](packages/server/inbox-reply-drafts.ts)
- [packages/shared/inbox/debug-log.test.ts](packages/shared/inbox/debug-log.test.ts)
- [packages/shared/inbox/drafts.ts](packages/shared/inbox/drafts.ts)
- [packages/shared/inbox/reply-drafts.ts](packages/shared/inbox/reply-drafts.ts)
- [packages/shared/inbox/uploads.ts](packages/shared/inbox/uploads.ts)
- [packages/ui/components/SkillReferenceMenu.placement.test.tsx](packages/ui/components/SkillReferenceMenu.placement.test.tsx)
- [packages/ui/components/SkillReferenceMenu.tsx](packages/ui/components/SkillReferenceMenu.tsx)
- [packages/ui/hooks/useSkillReferenceAutocomplete.ts](packages/ui/hooks/useSkillReferenceAutocomplete.ts)
- [packages/ui/utils/skillCatalog.ts](packages/ui/utils/skillCatalog.ts)
- [tests/e2e/inbox-compose.spec.ts](tests/e2e/inbox-compose.spec.ts)
- [tests/e2e/inbox-mark-unread.spec.ts](tests/e2e/inbox-mark-unread.spec.ts)
- [tests/e2e/inbox-mobile-fixes.spec.ts](tests/e2e/inbox-mobile-fixes.spec.ts)
- [tests/e2e/inbox-open-stays-put.spec.ts](tests/e2e/inbox-open-stays-put.spec.ts)
- [tests/e2e/inbox-paste-text.spec.ts](tests/e2e/inbox-paste-text.spec.ts)
- [tests/e2e/inbox-paste.spec.ts](tests/e2e/inbox-paste.spec.ts)
- [tests/e2e/inbox-skill-list-webkit.spec.ts](tests/e2e/inbox-skill-list-webkit.spec.ts)
- [tests/e2e/inbox-voice.spec.ts](tests/e2e/inbox-voice.spec.ts)
- [tests/e2e/voice-inbox.ts](tests/e2e/voice-inbox.ts)

</details>



## Purpose and Scope
This document details the architecture and implementation of Plannotator’s messaging, reply, and composition subsystems within the Inbox package (`packages/inbox/`). It covers the unified `InboxComposerField` component, skill reference and mention auto-completion, server-backed reply drafts with conflict resolution, file uploads and long-paste management, the compose dialog with multi-agent routing, server-side wake mechanisms, voice capture, and navigational persistence models like open-stays-put behavior.

---

## 1. The Reply Pipeline & Composer Architecture
The core interaction point for writing replies, new messages, and compose prompts is the `InboxComposerField` component (`packages/inbox/components/ComposerField.tsx`). It wraps a specialized textarea component (`ComposerTokenTextarea`) and integrates token highlighting for skills and agent mentions.

Reply drafts are managed per thread via `packages/inbox/replyDraft.ts` and synced with the HTTP draft store (`packages/inbox/replyDraftHttp.ts`). Typing triggers a debounced save operation (`REPLY_DRAFT_SAVE_MS`, set to 500ms). Saves include a base `updated_at` timestamp. If another window modifies the draft concurrently, the server returns a `409 draft_conflict`, causing the client to adopt the server version while preserving local edits under a conflict state until the user explicitly chooses "Keep mine" or "Discard".

```mermaid
graph TD
    UserInput["Human typing in thread reply"] -->|onChange| Composer["InboxComposerField"]
    Composer -->|Debounced 500ms| DraftManager["replyDraft.ts state machine"]
    DraftManager -->|POST /api/inbox/drafts| Server["packages/server/inbox-reply-drafts.ts"]
    Server -->|Conflict 409| ConflictResolution["Keep mine / Discard prompt"]
    Server -->|Success 200| Saved["Server draft updated"]

    subgraph "Code Entity Space"
        Composer --> F1["packages/inbox/components/ComposerField.tsx:104-141"]
        DraftManager --> F2["packages/inbox/replyDraft.ts:52-116"]
        Server --> F3["packages/server/inbox-reply-drafts.ts:1-50"]
    end
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for the reply draft synchronization pipeline.*

Sources: `packages/inbox/components/ComposerField.tsx:1-141`, `packages/inbox/replyDraft.ts:1-116`, `packages/server/inbox-reply-drafts.ts:1-50`

---

## 2. Skill Reference & Mention Autocomplete
When typing `/` or `$` at the start of a word inside `InboxComposerField`, the component triggers the skill reference autocomplete hook (`useSkillReferenceAutocomplete`) and renders the `SkillReferenceMenu` via a portal (`FloatingSkillMenu`) to prevent clipping issues [packages/inbox/components/ComposerField.tsx:33-40]. 

When `tags` props are provided, typing `@` invokes `useMentionAutocomplete` to populate agent tag options (`packages/inbox/tags.ts`), generating readable chips (`ib-tg-tok`) in the highlight layer and updating targeted session lists (`InboxComposerTags.onChange`) [packages/inbox/components/ComposerField.tsx:50-90].

Sources: `packages/inbox/components/ComposerField.tsx:33-90`, `packages/ui/hooks/useSkillReferenceAutocomplete.ts:1-50`, `packages/ui/components/SkillReferenceMenu.tsx:1-40`

---

## 3. Draft Management, Pastes, and File Uploads
Files attached via paperclip, drop, or paste actions are processed through `useComposeFiles` (`packages/inbox/compose/ComposeFiles.tsx`). Each file is uploaded asynchronously via `LoopbackXhr` with progress tracking and cancellation support. 

Long pastes exceeding 32 KB are automatically converted into "pasted text tiles" (`pastedText.ts`), storing the raw content against an upload ID while leaving a compact inline preview token in the text body. This allows users to recover or "Put back" text blocks dynamically.

```mermaid
graph TD
    DropOrPaste["File drop, paste or paperclip action"] -->|File or Large String| Uploader["useComposeFiles / LoopbackXhr"]
    Uploader -->|POST /api/inbox/uploads| BlobStore["Server Blob Storage"]
    BlobStore -->|UploadRecord| TileState["ComposeFile State: uploading -> done"]
    TileState -->|Draft Sync| ReplyDraftStore["packages/shared/inbox/drafts.ts"]

    subgraph "Code Entity Space"
        Uploader --> C1["packages/inbox/compose/ComposeFiles.tsx:109-148"]
        BlobStore --> C2["packages/server/inbox-compose.ts:1-80"]
        ReplyDraftStore --> C3["packages/shared/inbox/drafts.ts:1-60"]
    end
```
*Diagram 2: Attachment and upload lifecycle mapping file inputs to server draft records.*

Sources: `packages/inbox/compose/ComposeFiles.tsx:1-148`, `packages/server/inbox-compose.ts:1-80`, `packages/shared/inbox/drafts.ts:1-60`

---

## 4. The Compose Dialog and Multi-Agent Routing
The `ComposeDialog` (`packages/inbox/compose/ComposeDialog.tsx`) coordinates starting new threads with connected AI agent sessions. 
- **To Picker**: Requires selecting a live target session (`ToPicker.tsx`). If no live session is active, sending is blocked with an explanatory warning, though saving the draft remains permitted [packages/inbox/compose/ComposeDialog.tsx:1-22].
- **Board Integration**: The `BoardChip` toggle attaches a `board_request` metadata flag, instructing the receiving agent to track the resulting work on the user's Kanban board [packages/inbox/compose/ComposeDialog.tsx:138-148].

Sources: `packages/inbox/compose/ComposeDialog.tsx:1-157`, `packages/inbox/compose/ToPicker.tsx:1-50`, `packages/inbox/compose/model.ts:1-61`

---

## 5. Outbox, Auto-Send, and Wake Mechanism
When a message or new thread is submitted, the server handles delivery via `packages/server/inbox-compose.ts` and `packages/server/inbox-sessions.ts`. 
- **Live Sessions**: Sessions are considered live if they polled within `INBOX_SESSION_LIVE_MS` (30 seconds) [docs/agent-guides/inbox-compose.md:6-10].
- **Wake Payload**: Messages addressed to an agent trigger a wake signal (`inboxWakeText`) containing `INBOX_MESSAGE_INSTRUCTION` as a system prompt prefix, forcing the agent to process the incoming communication and reply referencing the appropriate thread ID [docs/agent-guides/inbox-compose.md:14].

Sources: `docs/agent-guides/inbox-compose.md:1-25`, `packages/server/inbox-compose.ts:1-50`, `packages/server/inbox-sessions.ts:1-60`

---

## 6. Voice Capture Integration
Voice dictation is integrated via `VoiceFoot` (`packages/inbox/components/VoiceMic.tsx`) and managed through `useVoiceSession` (`packages/inbox/voice.ts`). The voice handle attaches directly to the textarea element wrapper via `textareaField`, handling audio recording states, live transcription visual feedback, and caret suppression during speech input.

Sources: `packages/inbox/components/VoiceMic.tsx:1-50`, `packages/inbox/voice.ts:1-40`, `packages/inbox/voiceField.ts:1-30`

---

## 7. State Persistence, Mark Read/Unread, and Open-Stays-Put
To maintain interface stability during review workflows, Plannotator implements the "open-stays-put" navigation model (`packages/inbox/held.ts`). 
- **Held Lists**: When a thread is opened, background activity or new incoming messages from agents are held behind a "N new" notification banner rather than shifting list positions under the user's cursor [packages/inbox/held.ts:1-140].
- **Activity Tracking**: `hasNewAgentActivity` compares message timestamps (`lastAgentAt`) to filter out user-authored notes, set-aside actions, and replies, ensuring only unread agent prompts trigger notification updates [packages/inbox/held.ts:49-83].

Sources: `packages/inbox/held.ts:1-140`, `tests/e2e/inbox-open-stays-put.spec.ts:1-119`

---

# Page: Attachments and Full View

# Attachments and Full View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-guides/inbox-files-and-guides.md](docs/agent-guides/inbox-files-and-guides.md)
- [packages/core/inbox-format.ts](packages/core/inbox-format.ts)
- [packages/inbox/archived.test.tsx](packages/inbox/archived.test.tsx)
- [packages/inbox/components/ArtifactsView.tsx](packages/inbox/components/ArtifactsView.tsx)
- [packages/inbox/components/AttachmentPane.tsx](packages/inbox/components/AttachmentPane.tsx)
- [packages/inbox/components/AttachmentTiles.tsx](packages/inbox/components/AttachmentTiles.tsx)
- [packages/inbox/components/FullScreenComposer.tsx](packages/inbox/components/FullScreenComposer.tsx)
- [packages/inbox/components/FullViewBar.tsx](packages/inbox/components/FullViewBar.tsx)
- [packages/inbox/components/ImageAttachmentView.tsx](packages/inbox/components/ImageAttachmentView.tsx)
- [packages/inbox/components/Markup.tsx](packages/inbox/components/Markup.tsx)
- [packages/inbox/components/Toast.tsx](packages/inbox/components/Toast.tsx)
- [packages/inbox/components/VideoAttachmentView.tsx](packages/inbox/components/VideoAttachmentView.tsx)
- [packages/inbox/fileBack.test.tsx](packages/inbox/fileBack.test.tsx)
- [packages/inbox/fullScreenComposer.test.tsx](packages/inbox/fullScreenComposer.test.tsx)
- [packages/inbox/fullView.test.tsx](packages/inbox/fullView.test.tsx)
- [packages/inbox/imageClear.ts](packages/inbox/imageClear.ts)
- [packages/inbox/imageZoom.test.tsx](packages/inbox/imageZoom.test.tsx)
- [packages/inbox/markRead.test.tsx](packages/inbox/markRead.test.tsx)
- [packages/inbox/markup.ts](packages/inbox/markup.ts)
- [packages/inbox/markupAddsToReply.test.tsx](packages/inbox/markupAddsToReply.test.tsx)
- [packages/inbox/projectMenu.test.tsx](packages/inbox/projectMenu.test.tsx)
- [packages/inbox/projectMenu.ts](packages/inbox/projectMenu.ts)
- [packages/inbox/projectMenuModel.test.ts](packages/inbox/projectMenuModel.test.ts)
- [packages/inbox/threadArtifacts.test.tsx](packages/inbox/threadArtifacts.test.tsx)
- [packages/inbox/toast.test.tsx](packages/inbox/toast.test.tsx)
- [packages/ui/components/ImageLightbox.test.tsx](packages/ui/components/ImageLightbox.test.tsx)
- [packages/ui/components/ImageLightbox.tsx](packages/ui/components/ImageLightbox.tsx)
- [packages/ui/components/ImageRegions.tsx](packages/ui/components/ImageRegions.tsx)
- [packages/ui/components/ImageZoomStage.clear.test.tsx](packages/ui/components/ImageZoomStage.clear.test.tsx)
- [packages/ui/components/ImageZoomStage.tsx](packages/ui/components/ImageZoomStage.tsx)
- [packages/ui/components/Viewer.imageRegions.test.tsx](packages/ui/components/Viewer.imageRegions.test.tsx)
- [packages/ui/components/imageZoom.test.ts](packages/ui/components/imageZoom.test.ts)
- [packages/ui/components/imageZoom.ts](packages/ui/components/imageZoom.ts)
- [tests/e2e/image-region-comments.spec.ts](tests/e2e/image-region-comments.spec.ts)
- [tests/e2e/inbox-archived.spec.ts](tests/e2e/inbox-archived.spec.ts)
- [tests/e2e/inbox-artifacts.spec.ts](tests/e2e/inbox-artifacts.spec.ts)
- [tests/e2e/inbox-attachments.spec.ts](tests/e2e/inbox-attachments.spec.ts)
- [tests/e2e/inbox-contents.spec.ts](tests/e2e/inbox-contents.spec.ts)
- [tests/e2e/inbox-full-view.spec.ts](tests/e2e/inbox-full-view.spec.ts)
- [tests/e2e/inbox-fullscreen-composer.spec.ts](tests/e2e/inbox-fullscreen-composer.spec.ts)
- [tests/e2e/inbox-html-phone.spec.ts](tests/e2e/inbox-html-phone.spec.ts)
- [tests/e2e/inbox-image-viewer.spec.ts](tests/e2e/inbox-image-viewer.spec.ts)
- [tests/e2e/inbox-mark-read.spec.ts](tests/e2e/inbox-mark-read.spec.ts)
- [tests/e2e/inbox-mobile.spec.ts](tests/e2e/inbox-mobile.spec.ts)
- [tests/e2e/inbox-phone-stepping.spec.ts](tests/e2e/inbox-phone-stepping.spec.ts)
- [tests/e2e/inbox-project-menu.spec.ts](tests/e2e/inbox-project-menu.spec.ts)
- [tests/e2e/inbox-thread-header.spec.ts](tests/e2e/inbox-thread-header.spec.ts)
- [tests/e2e/inbox-toast-fit.spec.ts](tests/e2e/inbox-toast-fit.spec.ts)
- [tests/e2e/inbox-video.spec.ts](tests/e2e/inbox-video.spec.ts)

</details>



## Purpose and Scope
This page details section 9.5 of Plannotator, covering the attachment system, blob storage, byte-range streaming, layout management via `AttachmentPane` [packages/inbox/components/AttachmentPane.tsx](), the `FullViewBar` [packages/inbox/components/FullViewBar.tsx]() and `FullScreenComposer` [packages/inbox/components/FullScreenComposer.tsx](), peek navigation/stepper subsystems, media viewers (images/videos), lightboxing, and external launching.

---

## 1. Attachment Kinds, Validation, and Blob Storage

Attachments sent by agents via `send_message` are processed through strict server-side validation and blob deduplication.

* **Path and File Type Validation**: Paths can be absolute or relative to `project_path`. `recordInboxAttachments` (`packages/shared/inbox/attachments.ts`) resolves paths to their `realpath` and checks that each target is a regular file. FIFO/device files are rejected without erroring out, and any path falling within the dotenv family (e.g. `.env`, `.envrc`, `.env.example` exceptions) is refused by `inboxAttachmentNameRefusal` [docs/agent-guides/inbox-files-and-guides.md:5-7]().
* **Streaming Blob Storage**: Bytes are streamed via async reads (1 MiB chunks, using an `O_NOFOLLOW | O_NONBLOCK` handle checked against the stat by `dev/ino`) through a SHA-256 calculator into a temp blob. This blob is then renamed to `inbox/blobs/<sha256>`. This ensures files of arbitrary size (e.g., 3 GB) never sit entirely in memory [docs/agent-guides/inbox-files-and-guides.md:8]().
* **Kind Inference (`decideInboxAttachmentKind`)**: 
  - **Documents**: Retain specific viewers by extension while their bytes are text (`markdown`, `text`, `html`, `mermaid`, `graphviz`).
  - **Images**: Sniffed via `sniffImageContentType` by magic bytes (PNG/APNG, JPEG, GIF, WebP, AVIF, BMP, ICO, and SVG).
  - **PDFs**: Identified by `%PDF-` within the first 1024 bytes.
  - **Videos**: Sniffed via `sniffInboxVideo` (`packages/shared/inbox/video.ts`), matching container major/compatible brands (`isom`, `mp41`, `avc1`, `webm`, etc.).
  - **Code/File**: UTF-8 text without NUL bytes is classified as `code`; binaries and archives as `file` [docs/agent-guides/inbox-files-and-guides.md:9]().

```mermaid
graph TD
  A[AgentSendMessage] --> B[recordInboxAttachments]
  B --> C{Regular file & not .env?}
  C -- No --> D[Refuse Attachment]
  C -- Yes --> E[Stream 1MiB Chunks via O_NOFOLLOW]
  E --> F[Compute SHA-256 & Write Temp Blob]
  F --> G[Rename to inbox/blobs/sha256]
  G --> H[Determine Kind via decideInboxAttachmentKind]
  H --> I[Store Attachment Record in DB]

  style A fill:#fff,stroke:#333,stroke-width:2px
  style G fill:#fff,stroke:#333,stroke-width:2px
  style I fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: docs/agent-guides/inbox-files-and-guides.md [docs/agent-guides/inbox-files-and-guides.md:3-10]()*

---

## 2. Server-Side Byte-Range Streaming and Security

The inbox server (`packages/server/inbox-attachments.ts`) serves blobs with stringent security headers (`nosniff`, `Cross-Origin-Resource-Policy: same-origin`, and `Sec-Fetch-Site` checks) [docs/agent-guides/inbox-attachments.ts:12]():

* **Text Viewers**: Served via `GET /api/inbox/attachments/:id` as `text/plain` under a strict Content Security Policy (`sandbox`). Files exceeding `INBOX_VIEW_MAX_BYTES` (16 MB) return `413 attachment_too_large` and render as downloadable cards.
* **Images**: `GET /api/inbox/attachments/:id/image` re-sniffs content types from bytes, enforces message-image CSP (`default-src 'none'`), and utilizes ETags (`304`) [docs/agent-guides/inbox-attachments.ts:14]().
* **Videos & Downloads**: `GET /api/inbox/attachments/:id/video` and `download` endpoints support HTTP Range requests, allowing native and embedded `<video>` element streaming without memory bloat [docs/agent-guides/inbox-attachments.ts:15-16]().

```mermaid
sequenceDiagram
  autonumber
  participant Client as "AttachmentPane"
  participant Server as "inbox-attachments.ts"
  participant Disk as "inbox/blobs/<sha256>"

  Client->>Server: GET /api/inbox/attachments/:id/video (Range: bytes=0-)
  Server->>Server: Verify sec-fetch-site & realpathing
  Server->>Disk: Open O_NOFOLLOW handle & read stat
  Disk-->>Server: Stream chunks via async reader
  Server-->>Client: 206 Partial Content (video/mp4, bytes)
```
*Sources: docs/agent-guides/inbox-files-and-guides.md [docs/agent-guides/inbox-files-and-guides.md:12-16]()*

---

## 3. AttachmentPane Layouts and View Modes

`AttachmentPane` [packages/inbox/components/AttachmentPane.tsx]() coordinates multiple layouts depending on screen width and active viewing states:

* **Side-by-Side Mode**: Enabled on viewports wider than `FOLD_PANEL_BELOW` (780 px) [packages/inbox/components/AttachmentPane.tsx:97](), keeping comments docked beside the document.
* **Full Screen Mode**: Expands the viewer to fill the window viewport, backed by `FullViewBar` [packages/inbox/components/FullViewBar.tsx]() and `FullScreenComposer` [packages/inbox/components/FullScreenComposer.tsx]().
* **Mobile Sheets**: On narrow viewports or touch devices, comments and meta panels collapse into responsive sliding bottom sheets.

```mermaid
graph TD
  A[AttachmentPane Width Evaluation] --> B{Width < 780px?}
  B -- Yes --> C[Mobile / Stacked View Mode]
  B -- No --> D{User Toggle State}
  D -- "Side-by-Side" --> E[Docked Review Panel (300px)]
  D -- "Full Screen" --> F[FullScreenComposer & FullViewBar Overlay]

  style A fill:#fff,stroke:#333,stroke-width:2px
  style C fill:#fff,stroke:#333,stroke-width:2px
  style E fill:#fff,stroke:#333,stroke-width:2px
  style F fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: packages/inbox/components/AttachmentPane.tsx [packages/inbox/components/AttachmentPane.tsx:90-98]*

---

## 4. FullViewBar and FullScreenComposer

When an attachment is viewed in full screen, `FullViewBar` [packages/inbox/components/FullViewBar.tsx]() provides top-level controls (back navigation, pen tool, comment count, position counter `N/M`, and overflow options `⋯`).

* **Toolbar Gather / Tuck Mechanics**: Pressing the Hide action (`»` or shortcut `⌘⇧X`) collapses floating controls (the bar, size selectors, and composer) into a single, unobtrusive bottom-right anchor (`[data-full-view-handle]`) [packages/inbox/components/FullViewBar.tsx:28-37](). The gathered state sets the toolbar to `inert`, ensuring focus remains trapped correctly.
* **FullScreenComposer**: Floats at the bottom center of media or documents [packages/inbox/components/FullScreenComposer.tsx:4](). It features two tabs: **Comment on this [image/file]** and **Reply to [Agent Name]** (synchronizing in real-time with the thread's reply draft store).

```mermaid
graph LR
  subgraph FullScreenView
    A[FullViewBar Top Controls] --> B[Attachment Canvas / Viewport]
    C[FullScreenComposer Footer Card] --> B
  end
  A -- "Hide Tools (⌘⇧X)" --> D[Corner Handle data-full-view-handle]
  C -- "Minimize (⌄)" --> D
  D -- "Click / Restore" --> A
  D -- "Click / Restore" --> C

  style A fill:#fff,stroke:#333,stroke-width:2px
  style C fill:#fff,stroke:#333,stroke-width:2px
  style D fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: packages/inbox/components/FullViewBar.tsx [packages/inbox/components/FullViewBar.tsx:17-38](), packages/inbox/components/FullScreenComposer.tsx [packages/inbox/components/FullScreenComposer.tsx:1-25]*

---

## 5. Stepper, Peek Navigation, and Media Viewers

* **Stepper & Peek**: Threads containing multiple attachments provide index navigation (`N/M`) via `AttachmentStepper`. Clicking the position chip reveals a bottom sheet or floating list (`FilePeek`) allowing rapid switching between files or question options [packages/inbox/components/AttachmentPane.tsx:54-68]().
* **Image Viewer (`ImageAttachmentView`)**: Integrates `@plannotator/ui/components/ImageZoomStage` [packages/inbox/components/ImageZoomStage.tsx]() to support trackpad pinch-to-zoom, wheel scaling, pan, and double-click fit toggling [packages/inbox/components/ImageAttachmentView.tsx:49-62](). It also supports `ImageAnnotator` overlays for sketching markups directly onto images.
* **Video Viewer (`VideoAttachmentView`)**: Handles MP4, MOV, and WebM streams utilizing range requests with custom time-formatting helpers (`formatInboxVideoTime`) [packages/inbox/components/AttachmentPane.tsx:4-8]().

```mermaid
graph TD
  A[AttachmentStepper N/M Chip] -->|Click / Tap| B[FilePeek Sheet / Dropdown]
  B -->|Select File ID| C[AttachmentPane Switch View]
  C --> D{Attachment Kind?}
  D -- Image --> E[ImageAttachmentView & ImageZoomStage]
  D -- Video --> F[VideoAttachmentView & Range Stream]
  D -- Document/Code --> G[Viewer / CodeFileView]

  style A fill:#fff,stroke:#333,stroke-width:2px
  style C fill:#fff,stroke:#333,stroke-width:2px
  style E fill:#fff,stroke:#333,stroke-width:2px
  style F fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: packages/inbox/components/AttachmentPane.tsx [packages/inbox/components/AttachmentPane.tsx:50-72](), packages/inbox/components/ImageAttachmentView.tsx [packages/inbox/components/ImageAttachmentView.tsx:49-65]*

---
*Sources: docs/agent-guides/inbox-files-and-guides.md [docs/agent-guides/inbox-files-and-guides.md:1-16](), packages/inbox/components/AttachmentPane.tsx [packages/inbox/components/AttachmentPane.tsx:1-128](), packages/inbox/components/FullViewBar.tsx [packages/inbox/components/FullViewBar.tsx:1-115](), packages/inbox/components/FullScreenComposer.tsx [packages/inbox/components/FullScreenComposer.tsx:1-115](), packages/inbox/components/ImageAttachmentView.tsx [packages/inbox/components/ImageAttachmentView.tsx:1-85]()*

---

# Page: Board, Steps and Checklists

# Board, Steps and Checklists

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/hook/server/card-command.test.ts](apps/hook/server/card-command.test.ts)
- [apps/hook/server/card-command.ts](apps/hook/server/card-command.ts)
- [packages/core/inbox-cards.ts](packages/core/inbox-cards.ts)
- [packages/inbox/board/BoardPage.tsx](packages/inbox/board/BoardPage.tsx)
- [packages/inbox/board/CardPanel.tsx](packages/inbox/board/CardPanel.tsx)
- [packages/inbox/board/model.test.ts](packages/inbox/board/model.test.ts)
- [packages/inbox/board/model.ts](packages/inbox/board/model.ts)
- [packages/inbox/boardPage.test.tsx](packages/inbox/boardPage.test.tsx)
- [packages/inbox/boardProjectFilter.test.tsx](packages/inbox/boardProjectFilter.test.tsx)
- [packages/inbox/reveal.ts](packages/inbox/reveal.ts)
- [packages/inbox/steps/ChecklistIntro.tsx](packages/inbox/steps/ChecklistIntro.tsx)
- [packages/inbox/steps/StepsList.tsx](packages/inbox/steps/StepsList.tsx)
- [packages/inbox/steps/model.ts](packages/inbox/steps/model.ts)
- [packages/inbox/steps/useThreadSteps.ts](packages/inbox/steps/useThreadSteps.ts)
- [packages/inbox/threadSteps.test.tsx](packages/inbox/threadSteps.test.tsx)
- [packages/server/inbox-cards.test.ts](packages/server/inbox-cards.test.ts)
- [packages/server/inbox-mcp-cards.ts](packages/server/inbox-mcp-cards.ts)
- [packages/server/inbox-reveal.test.ts](packages/server/inbox-reveal.test.ts)
- [packages/server/inbox-tidy.test.ts](packages/server/inbox-tidy.test.ts)
- [packages/shared/inbox/reveals.test.ts](packages/shared/inbox/reveals.test.ts)
- [packages/shared/inbox/reveals.ts](packages/shared/inbox/reveals.ts)
- [packages/shared/inbox/store-cards.test.ts](packages/shared/inbox/store-cards.test.ts)
- [packages/shared/inbox/tidy.ts](packages/shared/inbox/tidy.ts)
- [tests/e2e/inbox-board-card-menu.spec.ts](tests/e2e/inbox-board-card-menu.spec.ts)
- [tests/e2e/inbox-board-filter.spec.ts](tests/e2e/inbox-board-filter.spec.ts)
- [tests/e2e/inbox-board.spec.ts](tests/e2e/inbox-board.spec.ts)
- [tests/e2e/inbox-checklist-reveal.spec.ts](tests/e2e/inbox-checklist-reveal.spec.ts)

</details>



## Purpose and Scope
This document covers the technical architecture and implementation details of the Plannotator Inbox Kanban Board, card data models, MCP card tools, workflow steps/`StepsList`, thread steps, checklist reveals, and board filtering. These components provide an asynchronous project tracking surface where AI coding agents and human reviewers coordinate multi-step workflows.

---

## 1. Board Columns and Card Data Model

The Kanban Board tracks work items that outlast individual chat replies. Cards are stored independently of message threads and linked via explicit references [packages/core/inbox-cards.ts:3-16()]. 

### Column Definitions
Columns represent workflow states rather than turn-taking [packages/core/inbox-cards.ts:9-18()]:
- `backlog`: Ideas, proposals, and unstarted tasks. The icebox is folded into the backlog [packages/core/inbox-cards.ts:10-15()].
- `todo`: Asked or sent items that are not yet started [packages/core/inbox-cards.ts:10-15()].
- `in_progress`: Active development [packages/core/inbox-cards.ts:10-15()].
- `in_review`: Deliberate hand-overs from agents (`You: ...`) [packages/core/inbox-cards.ts:10-15()].
- `done`: Merged, live, or finished work [packages/core/inbox-cards.ts:10-15()].
- `dropped`: Cancelled or superseded tasks (rendered as "Cancelled" in the UI) [packages/core/inbox-cards.ts:10-16()].

Legacy column identifiers (such as `shipped`, `cancelled`, `your_review`, `icebox`) are normalized via `inboxCardColumnOf()` to support older agent tool definitions [packages/core/inbox-cards.ts:77-94()].

```mermaid
graph TD
    UserAsk[""User / Agent Ask""] -->|inboxCardAutoShip| Backlog[""backlog (Backlog)""]
    Backlog --> Todo[""todo (Todo)""]
    Todo --> InProgress[""in_progress (In progress)""]
    InProgress --> InReview[""in_review (In review)""]
    InReview --> Done[""done (Done)""]
    InProgress -.-> Dropped[""dropped (Cancelled)""]
    Todo -.-> Dropped
    InReview -.-> Dropped
    
    sub:CodeEntities[""Code Entities""]
    Backlog -.->|inboxCardColumnOf| CoreCols[""packages/core/inbox-cards.ts""]
    InProgress -.->|boardLanes| BoardModel[""packages/inbox/board/model.ts""]
```
*Sources: [packages/core/inbox-cards.ts:54-94](), [packages/inbox/board/model.ts:72-105]()*

---

## 2. Board Page and Card Management UI

The board layout is managed by `BoardPage` and `CardPanel` [packages/inbox/board/BoardPage.tsx:127-141(), packages/inbox/board/CardPanel.tsx:91-136()].

### Component Architecture
- `BoardPage`: Renders the five kanban lanes (`BOARD_LANE_COLUMNS`), filters cards by project (`cardsInProject`), manages board view state (`BoardView`), and displays unseen agent drops [packages/inbox/board/BoardPage.tsx:127-141(), packages/inbox/board/model.ts:37-70()].
- `CardPanel`: Slide-over panel displaying the active card's history, linked PRs/issues, notes, thread links, and actions (Start, Ask, Drop, Move, Ship, Restore) [packages/inbox/board/CardPanel.tsx:91-90()].

```mermaid
sequenceDiagram
    participant User as "User"
    participant BP as "BoardPage"
    participant CP as "CardPanel"
    participant Store as "InboxStore"

    User->>BP: "Click Card"
    BP->>CP: "Render Card Details"
    CP->>Store: "Fetch References & History"
    User->>CP: "Trigger Action (Move/Ship/Drop)"
    CP->>BP: "onMove / onChanged"
    BP->>Store: "Persist State Change"
```
*Sources: [packages/inbox/board/BoardPage.tsx:66-114](), [packages/inbox/board/CardPanel.tsx:36-75]()*

---

## 3. MCP Card Tools and Agent Integration

Agents manage board cards programmatically using the `card` MCP tool exposed by `plannotator_inbox` [packages/server/inbox-mcp-cards.ts:2-13()].

### Operations (`InboxCardOp`)
The `card` tool accepts a specific operation (`op`) along with restricted input parameters defined in `INBOX_CARD_OP_FIELDS` [packages/server/inbox-mcp-cards.ts:40-125()]:
- `create`: Initializes a new card with a short title (2-5 words) and initial column [packages/server/inbox-mcp-cards.ts:40-46(), 117()].
- `move`: Changes a card's column state [packages/server/inbox-mcp-cards.ts:40-46(), 118()].
- `say`: Updates agent progress notes or required human actions (`you`) [packages/server/inbox-mcp-cards.ts:40-46(), 119()].
- `link`: Attaches PRs or thread IDs to a card [packages/server/inbox-mcp-cards.ts:40-46(), 120()].
- `ship`: Moves the card to `done` [packages/server/inbox-mcp-cards.ts:40-46(), 121()].
- `drop`: Marks the card as cancelled with a reason [packages/server/inbox-mcp-cards.ts:40-46(), 122()].
- `list`: Retrieves cards assigned to the session [packages/server/inbox-mcp-cards.ts:40-46(), 123()].

```mermaid
graph LR
    Agent[""AI Agent (Claude/OpenCode/Pi)""] -->|"plannotator_inbox (card)"| McpServer[""packages/server/inbox-mcp-cards.ts""]
    McpServer -->|"validate & dispatch"| Store[""InboxStore""]
    Store -->|"broadcast SSE"| UI[""packages/inbox/board/BoardPage.tsx""]
```
*Sources: [packages/server/inbox-mcp-cards.ts:1-125](), [packages/inbox/board/BoardPage.tsx:1-144]()*

---

## 4. Workflow Steps and Checklists Architecture

Checklists track granular task progress within threads and cards [packages/inbox/steps/StepsList.tsx:1-50(), packages/inbox/steps/model.ts:1-11()].

### Components and Logic
- `StepsLists`: Iterates over agent check lists, grouping them by agent session and determining presence states (`working`, `idle`, `ended`) [packages/inbox/steps/StepsList.tsx:102-132()].
- `StepsHead`: Renders the checklist header, completion counts (`stepsCount`), and progress pie charts (`StepsPie`) [packages/inbox/steps/StepsList.tsx:56-99()].
- `StepsList`: Renders individual step rows with status icons (`StepGlyph`) and metadata (timestamps, notes, or "Waiting on you" jump links) [packages/inbox/steps/StepsList.tsx:12-50(), packages/inbox/steps/model.ts:78-88()].

```mermaid
graph TD
    ThreadData[""InboxThread Data""] --> StepsLists[""StepsLists (packages/inbox/steps/StepsList.tsx)""]
    StepsLists --> StepsHead[""StepsHead (progress pie & labels)""]
    StepsLists --> StepsList[""StepsList (Rows & Status Meta)""]
    StepsList --> StepMeta[""stepMeta / stepsWaitTarget (packages/inbox/steps/model.ts)""]
```
*Sources: [packages/inbox/steps/StepsList.tsx:12-132](), [packages/inbox/steps/model.ts:1-125]()*

---

## 5. Checklist Reveals and Timing

Feature reveals and announcements (such as checklist updates and snooze notifications) are orchestrated via the `useRevealMoment` hook [packages/inbox/reveal.ts:77-144()].

### Reveal Lifecycle
- **Watch**: Monitors thread navigation, page age (`REVEAL_TIMES.pageAgeMs`), and settling duration (`REVEAL_TIMES.settledMs`) [packages/inbox/reveal.ts:7-16(), 23-34()].
- **Claim**: Requests a one-time display permission from the backend store (`reveal.next`) [packages/inbox/reveal.ts:65(), 132-136()].
- **Open**: Triggers the popup modal or highlight once the UI settles and no active dialogs or toasts block the view [packages/inbox/reveal.ts:42-68(), 146-150()].

```mermaid
stateDiagram-v2
    [*] --> none
    none --> claimed : leaveCounts & mayClaim true
    claimed --> open : settle duration & no toasts
    open --> shown : user dismisses / interacts
    shown --> [*]
```
*Sources: [packages/inbox/reveal.ts:42-68](), [packages/inbox/reveal.ts:77-144]()*

---

# Page: Search, Keyboard and Navigation

# Search, Keyboard and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/inbox/attachmentStepping.test.tsx](packages/inbox/attachmentStepping.test.tsx)
- [packages/inbox/backFocus.ts](packages/inbox/backFocus.ts)
- [packages/inbox/components/KeyboardSettings.tsx](packages/inbox/components/KeyboardSettings.tsx)
- [packages/inbox/components/ShortcutMap.tsx](packages/inbox/components/ShortcutMap.tsx)
- [packages/inbox/keyboard/model.test.ts](packages/inbox/keyboard/model.test.ts)
- [packages/inbox/keyboard/model.ts](packages/inbox/keyboard/model.ts)
- [packages/inbox/lastInput.ts](packages/inbox/lastInput.ts)
- [packages/inbox/search/SearchPalette.tsx](packages/inbox/search/SearchPalette.tsx)
- [packages/inbox/search/model.ts](packages/inbox/search/model.ts)
- [packages/inbox/searchModel.test.ts](packages/inbox/searchModel.test.ts)
- [packages/inbox/searchPalette.test.tsx](packages/inbox/searchPalette.test.tsx)
- [packages/inbox/shortcutMap.test.ts](packages/inbox/shortcutMap.test.ts)
- [packages/inbox/shortcuts.test.ts](packages/inbox/shortcuts.test.ts)
- [packages/inbox/shortcuts/extras.ts](packages/inbox/shortcuts/extras.ts)
- [packages/inbox/shortcuts/guards.ts](packages/inbox/shortcuts/guards.ts)
- [packages/inbox/shortcuts/hint.tsx](packages/inbox/shortcuts/hint.tsx)
- [packages/inbox/shortcuts/map.ts](packages/inbox/shortcuts/map.ts)
- [packages/inbox/shortcuts/thread.shortcuts.ts](packages/inbox/shortcuts/thread.shortcuts.ts)
- [packages/inbox/stepping.ts](packages/inbox/stepping.ts)
- [packages/inbox/threadStep.test.ts](packages/inbox/threadStep.test.ts)
- [packages/inbox/threadStep.ts](packages/inbox/threadStep.ts)
- [packages/shared/inbox/search-parity-world.ts](packages/shared/inbox/search-parity-world.ts)
- [packages/shared/inbox/search-parity.recorded.json](packages/shared/inbox/search-parity.recorded.json)
- [packages/shared/inbox/search-parity.test.ts](packages/shared/inbox/search-parity.test.ts)
- [tests/e2e/inbox-keyboard-journeys.spec.ts](tests/e2e/inbox-keyboard-journeys.spec.ts)
- [tests/e2e/inbox-search-type-filter.spec.ts](tests/e2e/inbox-search-type-filter.spec.ts)
- [tests/e2e/inbox-search-type-world.ts](tests/e2e/inbox-search-type-world.ts)
- [tests/e2e/inbox-search.spec.ts](tests/e2e/inbox-search.spec.ts)

</details>



## Purpose and Scope
This page details the implementation of the search infrastructure, keyboard shortcut mapping, security/guard conditions, thread navigation, attachment stepping, and back-focus restoration systems within the Plannotator Inbox client application.

Sources: [tests/e2e/inbox-keyboard-journeys.spec.ts:1-162](), [packages/inbox/search/SearchPalette.tsx:1-89](), [packages/inbox/shortcuts/guards.ts:1-107]()

---

## 1. Inverted Search Index & Parity Tests

Plannotator uses an inverted search index across thread contents, message text bodies, files, and projects. Search validation is governed by parity tests (`packages/shared/inbox/search-parity.test.ts`) ensuring consistent tokenization and result scoring against reference outputs (`packages/shared/inbox/search-parity.recorded.json`), while end-to-end integration tests execute queries directly against the compiled binary via Playwright (`tests/e2e/inbox-search.spec.ts`).

### Search Architecture Mapping

```mermaid
graph TD
    UserQuery["User Input Query"] -->|Debounced 120ms| SearchPalette["SearchPalette.tsx"]
    SearchPalette -->|GET /api/inbox/search| ServerAPI["packages/server/inbox.ts"]
    ServerAPI -->|Query Tokenizer| InvertedIndex["Inverted Search Index"]
    InvertedIndex -->|Scored Matches| SearchModel["searchGroups() in model.ts"]
    SearchModel -->|Result Rows & Marks| SearchPalette
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Natural language query lifecycle mapped to backend and frontend search modules.*

Sources: [tests/e2e/inbox-search.spec.ts:1-133](), [packages/inbox/searchPalette.test.tsx:1-50](), [packages/shared/inbox/search-parity.test.ts:1-1]()

---

## 2. Search Palette & Type Filters

The search palette is implemented in `packages/inbox/search/SearchPalette.tsx` as a native modal `<dialog>` element operating over a combobox and listbox configuration.

### Key Behaviors and Constants
* **Debounce Delay**: `SEARCH_DEBOUNCE_MS` (`120` ms) prevents excessive network calls during typing [packages/inbox/search/SearchPalette.tsx:60-60]().
* **Indexing Retry**: `SEARCH_INDEXING_RETRY_MS` (`350` ms) manages index-building state polling [packages/inbox/search/SearchPalette.tsx:62-62]().
* **Type Filters**: Filter chips (`packages/inbox/search/model.ts`) allow scope restriction across `threads`, `messages`, `files`, and `projects`, appending `group=<id>` parameters to query requests [packages/inbox/search/model.ts:10-25]().

| Filter Option | Parameter Value | Behavior |
| --- | --- | --- |
| All Types | `null` | Queries across all indexes simultaneously |
| Threads | `threads` | Restricts results to thread titles and metadata |
| Messages | `messages` | Targets message bodies, matched tokens, and questions |
| Files | `files` | Scans attachment names and paths |
| Projects | `projects` | Matches workspace project names and roots |

Sources: [packages/inbox/search/SearchPalette.tsx:1-89](), [packages/inbox/search/model.ts:1-48]()

---

## 3. Shortcut Map & Guards

Keyboard shortcuts are modularized into scope definitions (e.g., `packages/inbox/shortcuts/thread.shortcuts.ts`) and rendered via hint registries (`packages/inbox/shortcuts/hint.tsx`). Global execution guards are enforced through `packages/inbox/shortcuts/guards.ts`.

### Guard Evaluation Flow
The function `bareKeyAllowed()` verifies that single-character shortcuts do not interfere with typing or active overlays:
1. Validates `singleKeysLive()` preferences and touch-phone states [packages/inbox/shortcuts/guards.ts:96-97]().
2. Rejects auto-repeats, modifier keys (`Mod`, `Alt`), and IME compositions [packages/inbox/shortcuts/guards.ts:98-98]() via `isComposingKey()` and `hasCommandModifier()`.
3. Checks if `keyTarget(event)` falls inside an editable element, dialog overlay, or menu using `isEditableTarget()` and `inOverlay()` [packages/inbox/shortcuts/guards.ts:99-103]().

```typescript
// Conceptual summary of bareKeyAllowed check sequence
if (!singleKeysLive(prefs, { onTouchPhone })) return false;
if (event.defaultPrevented || isRepeatKey(event) || isComposingKey(event) || hasCommandModifier(event)) return false;
if (isEditableTarget(target) || inOverlay(target)) return false;
if (modalOpen()) return false;
```

Sources: [packages/inbox/shortcuts/guards.ts:1-107](), [packages/inbox/shortcuts/map.ts:1-30](), [packages/inbox/shortcuts/thread.shortcuts.ts:1-20]()

---

## 4. Thread Stepping and Attachment Navigation

Thread attachments, inline images, and files can be stepped through sequentially using `]` and `[` or arrow keys without dismissing the viewer overlay (`packages/inbox/stepping.ts`).

### Stepping Architecture Mapping

```mermaid
graph TD
    UserKeyEvent["User Presses ] or ["] -->|Event Target Check| StepIntent["stepKeyIntent() in stepping.ts"]
    StepIntent -->|Valid Context| SequenceEval["attachmentSequence() / stepsOf()"]
    SequenceEval -->|Artifact List Indexing| TargetArtifact["AttachmentStep Object"]
    TargetArtifact -->|Screen Reader Announcement| StepAnnounce["stepAnnouncement()"]
    TargetArtifact -->|Update View State| FileViewer["Active File Pane"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Natural language navigation commands mapped to stepping code entities.*

### Key Functions
* `attachmentSequence()`: Constructs an ordered sequence of file artifacts combined from messages, attachments, and inline images [packages/inbox/stepping.ts:34-40]().
* `stepKeyIntent()`: Evaluates whether a keydown event represents a forward (`1`) or backward (`-1`) step based on focus context (`StepKeyContext`) [packages/inbox/stepping.ts:115-125]().
* `stepAnnouncement()`: Generates localized ARIA strings announcing position, filename, and sender metadata for accessibility [packages/inbox/stepping.ts:65-75]().

Sources: [packages/inbox/stepping.ts:1-137](), [packages/inbox/threadStep.ts:1-10]()

---

## 5. Back Focus & History Tracking

When navigating using browser history (`popstate`), Plannotator restores focus to the appropriate element using rules defined in `packages/inbox/backFocus.ts` and `packages/inbox/lastInput.ts`.

* **`backFocusTargets()`**: Resolves fallback selectors depending on the target page route (`board`, `settings`, `inbox`), prioritizing the specific thread row or attachment pane [packages/inbox/backFocus.ts:19-32]().
* **`focusKept()`**: Validates whether active focus should be preserved because the user remained within the sidebar, thread, or file view [packages/inbox/backFocus.ts:39-48]().
* **`lastInput()`**: Distinguishes between `'keyboard'` and `'pointer'` input methods to prevent automated focus placement from overriding manual selections [packages/inbox/lastInput.ts:28-30]().

Sources: [packages/inbox/backFocus.ts:1-53](), [packages/inbox/lastInput.ts:1-55]()

---

## 6. Keyboard Settings & Hint Rendering

Keyboard preference states (`ShortcutPrefs`) determine whether keycap UI hints are rendered across application controls (`packages/inbox/shortcuts/hint.tsx`).

* **`hintShown()`**: Evaluates whether hint badges should be displayed based on global preferences, device viewports, and single-key enablement rules [packages/inbox/shortcuts/hint.tsx:71-75]().
* **`shortcutAria()`**: Constructs space-separated `aria-keyshortcuts` attributes for assistive tech integration [packages/inbox/shortcuts/hint.tsx:98-103]().
* **`ShortcutHint`**: React component rendering `<kbd>` elements linked via `data-shortcut-hint` attributes [packages/inbox/shortcuts/hint.tsx:124-135]().

Sources: [packages/inbox/shortcuts/hint.tsx:1-138]()

---

# Page: Mobile and Phone Experience

# Mobile and Phone Experience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adr/implementation/inbox-mobile.md](adr/implementation/inbox-mobile.md)
- [apps/hook/server/inbox-link-command.ts](apps/hook/server/inbox-link-command.ts)
- [apps/inbox/index.html](apps/inbox/index.html)
- [docs/agent-guides/inbox-machines.md](docs/agent-guides/inbox-machines.md)
- [docs/agent-guides/inbox-phones-and-security.md](docs/agent-guides/inbox-phones-and-security.md)
- [packages/core/html-embed.test.ts](packages/core/html-embed.test.ts)
- [packages/core/html-embed.ts](packages/core/html-embed.ts)
- [packages/editor/App.htmlLinkDraft.test.tsx](packages/editor/App.htmlLinkDraft.test.tsx)
- [packages/inbox/components/AnnotationsChip.tsx](packages/inbox/components/AnnotationsChip.tsx)
- [packages/inbox/components/ImageSwipePeek.tsx](packages/inbox/components/ImageSwipePeek.tsx)
- [packages/inbox/components/OptionCaption.tsx](packages/inbox/components/OptionCaption.tsx)
- [packages/inbox/components/ReplyFootPhone.tsx](packages/inbox/components/ReplyFootPhone.tsx)
- [packages/inbox/imageSwipe.test.tsx](packages/inbox/imageSwipe.test.tsx)
- [packages/inbox/optionSets.test.ts](packages/inbox/optionSets.test.ts)
- [packages/inbox/optionSets.ts](packages/inbox/optionSets.ts)
- [packages/inbox/phone.test.ts](packages/inbox/phone.test.ts)
- [packages/inbox/phone.ts](packages/inbox/phone.ts)
- [packages/inbox/replyFootPhone.test.tsx](packages/inbox/replyFootPhone.test.tsx)
- [packages/server/inbox-devices.test.ts](packages/server/inbox-devices.test.ts)
- [packages/server/inbox-devices.ts](packages/server/inbox-devices.ts)
- [packages/server/inbox-embeds.test.ts](packages/server/inbox-embeds.test.ts)
- [packages/server/inbox-machines.test.ts](packages/server/inbox-machines.test.ts)
- [packages/server/inbox-machines.ts](packages/server/inbox-machines.ts)
- [packages/server/inbox-outbox.test.ts](packages/server/inbox-outbox.test.ts)
- [packages/server/inbox-outbox.ts](packages/server/inbox-outbox.ts)
- [packages/ui/components/html-embed/HtmlEmbedBlock.test.tsx](packages/ui/components/html-embed/HtmlEmbedBlock.test.tsx)
- [packages/ui/components/html-embed/HtmlEmbedBlock.tsx](packages/ui/components/html-embed/HtmlEmbedBlock.tsx)
- [scripts/inbox-thread-parity.ts](scripts/inbox-thread-parity.ts)
- [tests/e2e/annotate-html-links.spec.ts](tests/e2e/annotate-html-links.spec.ts)
- [tests/e2e/inbox-comments-list-webkit.spec.ts](tests/e2e/inbox-comments-list-webkit.spec.ts)
- [tests/e2e/inbox-comments-list-world.ts](tests/e2e/inbox-comments-list-world.ts)
- [tests/e2e/inbox-comments-list.spec.ts](tests/e2e/inbox-comments-list.spec.ts)
- [tests/e2e/inbox-compose-thread-phone.spec.ts](tests/e2e/inbox-compose-thread-phone.spec.ts)
- [tests/e2e/inbox-fullscreen-keyboard.spec.ts](tests/e2e/inbox-fullscreen-keyboard.spec.ts)
- [tests/e2e/inbox-html-links.spec.ts](tests/e2e/inbox-html-links.spec.ts)
- [tests/e2e/inbox-image-swipe.spec.ts](tests/e2e/inbox-image-swipe.spec.ts)
- [tests/e2e/inbox-inline-html.spec.ts](tests/e2e/inbox-inline-html.spec.ts)
- [tests/e2e/inbox-ios-keyboard-shell.spec.ts](tests/e2e/inbox-ios-keyboard-shell.spec.ts)
- [tests/e2e/inbox-message-comments.spec.ts](tests/e2e/inbox-message-comments.spec.ts)
- [tests/e2e/inbox-option-card-desktop.spec.ts](tests/e2e/inbox-option-card-desktop.spec.ts)
- [tests/e2e/inbox-option-card-phone.spec.ts](tests/e2e/inbox-option-card-phone.spec.ts)
- [tests/e2e/inbox-phone-compose-send.spec.ts](tests/e2e/inbox-phone-compose-send.spec.ts)
- [tests/e2e/inbox-reply-foot-phone.spec.ts](tests/e2e/inbox-reply-foot-phone.spec.ts)
- [tests/e2e/inbox-seen-on-sight.spec.ts](tests/e2e/inbox-seen-on-sight.spec.ts)
- [tests/e2e/inbox-thread-parity-seed.ts](tests/e2e/inbox-thread-parity-seed.ts)
- [tests/e2e/inbox-thread-parity.config.ts](tests/e2e/inbox-thread-parity.config.ts)
- [tests/e2e/inbox-thread-parity.spec.ts](tests/e2e/inbox-thread-parity.spec.ts)
- [tests/e2e/phone-touch.ts](tests/e2e/phone-touch.ts)

</details>



## Purpose and Scope

This page documents the phone-specific behavior and mobile architecture of Plannotator Inbox. It covers the mobile architectural contract (`adr/implementation/inbox-mobile.md`), responsive media queries and touch detection utilities (`packages/inbox/phone.ts`), option card layouts and image swipe interactions (`packages/inbox/components/OptionCaption.tsx`), iOS/iPadOS visual viewport keyboard shells (`tests/e2e/inbox-ios-keyboard-shell.spec.ts`), phone composition and send footers (`tests/e2e/inbox-phone-compose-send.spec.ts`), and device pairing over tailnet and Wi-Fi (`packages/server/inbox-devices.ts`).

---

## 1. Mobile Architectural Contract & Design

The mobile architecture follows a strict wire contract defined in `adr/implementation/inbox-mobile.md`. The Inbox remains a local-first HTTP loopback server. A mobile device pairs once, acquiring a dedicated bearer token and communicating through secure tunnels (`tailscale serve`, TLS local Wi-Fi, or the Cloudflare relay worker).

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Mobile Access Channels"]
        A["Tailnet HTTPS"]
        B["Local Wi-Fi TLS"]
        C["Cloudflare Relay"]
    end
    subgraph CodeEntitySpace["Server Implementation"]
        D["packages/server/inbox-devices.ts::DOOR_PREFIX"]
        E["packages/server/inbox.ts::fetch"]
        F["packages/server/inbox-devices.ts::REFUND_OR_PAIR"]
    end
    A -->|"/api/inbox/device/*"| D
    B -->|"/api/inbox/device/*"| D
    C -->|WebSocket Carriage| D
    D --> E
    E --> F

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Bridging mobile transport channels to server-side device door routing.*

Sources: `adr/implementation/inbox-mobile.md:1-57`, `packages/server/inbox-devices.ts:1-133`

---

## 2. Responsive Phone Module & Touch Detection

The responsive phone module (`packages/inbox/phone.ts`) manages mobile layouts, viewport sizing, and touch pointer capabilities. It evaluates CSS media queries to distinguish true mobile touch devices from narrow desktop browser windows.

Key exports in `packages/inbox/phone.ts`:
- `PHONE_QUERY`: Evaluates `(max-width: 767px), (max-height: 500px) and (max-width: 1023px) and (pointer: coarse)` [packages/inbox/phone.ts:1-16]().
- `isPhone()` / `usePhone()`: Hook and utility for reactive phone view state [packages/inbox/phone.ts:24-74]().
- `isTouchPhone()` / `useTouchPhone()`: Detects coarse pointer and touch-only devices to disable physical-keyboard shortcuts appropriately [packages/inbox/phone.ts:33-69]().
- `keyboardLayout()`: Calculates visual viewport offsets (`vv`) and layout heights to prevent iOS Safari keyboard overlap [packages/inbox/phone.ts:96-107]().
- `isIOSWebKit()`: Regex user-agent and platform check for iOS/iPadOS Safari quirks [packages/inbox/phone.ts:126-128]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Device State Detection"]
        G["Window Resize/Orientation"]
        H["Touch Pointer Event"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        I["packages/inbox/phone.ts::isPhone"]
        J["packages/inbox/phone.ts::isTouchPhone"]
        K["packages/inbox/phone.ts::keyboardLayout"]
    end
    G --> I
    H --> J
    I --> K
    J --> K

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Viewport and touch state resolution flow.*

Sources: `packages/inbox/phone.ts:1-146`

---

## 3. Option Cards, Image Swipe and Media Viewports

When reviewing multi-choice questions with image attachments on phones, option cards adapt to maintain a single lean row without overlapping zoom stages or toolbars (`tests/e2e/inbox-option-card-phone.spec.ts`).

- `OptionCaption` renders the option letter, truncated name, and status without verbose arrows on mobile viewports [tests/e2e/inbox-option-card-phone.spec.ts:14-18]().
- Image zoom stages constrain panning boundaries between the top size bar and the bottom option card or composer sheet [tests/e2e/inbox-option-card-phone.spec.ts:1-24]().
- Gesture handling supports pinch-to-zoom, single-finger panning, image swiping, and drag-down-to-close gestures [tests/e2e/inbox-option-card-phone.spec.ts:1-19]().

Sources: `tests/e2e/inbox-option-card-phone.spec.ts:1-142`, `packages/inbox/components/OptionCaption.tsx:1-1`

---

## 4. iOS Keyboard Shells & Viewport Resizing

iOS Safari presents unique challenges where virtual keyboards obscure input fields and pan the document body unexpectedly. Plannotator handles this via explicit visual viewport listeners and layout constraints (`tests/e2e/inbox-ios-keyboard-shell.spec.ts`, `tests/e2e/inbox-fullscreen-keyboard.spec.ts`).

- The visual viewport height drop (e.g., 336px for iOS keyboard with suggestion bar) triggers `--ib-vvh` updates [tests/e2e/inbox-fullscreen-keyboard.spec.ts:40-45]().
- Full-screen image viewers, HTML embeds, and reply sheets dynamically recalculate their bounds so textareas and send buttons remain pinned above the virtual keyboard [tests/e2e/inbox-fullscreen-keyboard.spec.ts:1-25]().

Sources: `tests/e2e/inbox-fullscreen-keyboard.spec.ts:1-145`, `tests/e2e/inbox-ios-keyboard-shell.spec.ts:1-1`

---

## 5. Phone Compose, Send, and Footer Ergonomics

The reply and compose footers on mobile collapse multi-line metadata chips into a streamlined single-row summary bar (`tests/e2e/inbox-phone-compose-send.spec.ts`, `packages/inbox/components/ReplyFootPhone.tsx`).

- Touch targets are enforced to a minimum of 44x44px [tests/e2e/inbox-reply-foot-phone.spec.ts:9-10]().
- Voice dictation integration maintains single-row constraints with accessible cancel actions [tests/e2e/inbox-reply-foot-phone.spec.ts:11-13]().
- Draft preservation and attachment sheets operate via touch-friendly slide-up overlays.

Sources: `tests/e2e/inbox-phone-compose-send.spec.ts:1-1`, `tests/e2e/inbox-reply-foot-phone.spec.ts:1-115`, `packages/inbox/components/ReplyFootPhone.tsx:1-1`

---

## 6. Device Pairing & Remote Phone Access

Remote access requires secure initial pairing through QR codes carrying ephemeral secrets and six-digit confirmation codes (`packages/server/inbox-devices.ts`).

- `POST /api/inbox/pairing` generates a single-use offer expiring in 10 minutes with a 5-attempt brute-force ceiling [packages/server/inbox-devices.ts:1-11]().
- The phone door prefix `/api/inbox/device/*` authenticates incoming requests via bearer tokens whose SHA-256 hashes map to registered devices [packages/server/inbox-devices.ts:12-20]().
- Tailscale serve integration publishes dedicated HTTPS listener ports (8443–8450) without exposing the main desktop web UI port directly to public networks [packages/server/inbox-devices.ts:21-38]().

Sources: `packages/server/inbox-devices.ts:1-133`, `adr/implementation/inbox-mobile.md:1-57`

---

# Page: Inbox Settings, Onboarding and Accounts

# Inbox Settings, Onboarding and Accounts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-guides/inbox-accounts.md](docs/agent-guides/inbox-accounts.md)
- [packages/inbox/accountsSection.test.tsx](packages/inbox/accountsSection.test.tsx)
- [packages/inbox/actionChecklist.test.tsx](packages/inbox/actionChecklist.test.tsx)
- [packages/inbox/agentsSettings.test.tsx](packages/inbox/agentsSettings.test.tsx)
- [packages/inbox/ask/AskChat.tsx](packages/inbox/ask/AskChat.tsx)
- [packages/inbox/ask/askWindow.test.tsx](packages/inbox/ask/askWindow.test.tsx)
- [packages/inbox/ask/useInboxAsk.tsx](packages/inbox/ask/useInboxAsk.tsx)
- [packages/inbox/components/Accounts.tsx](packages/inbox/components/Accounts.tsx)
- [packages/inbox/components/ActionChecklist.tsx](packages/inbox/components/ActionChecklist.tsx)
- [packages/inbox/components/AgentsSettings.tsx](packages/inbox/components/AgentsSettings.tsx)
- [packages/inbox/components/EmptyState.tsx](packages/inbox/components/EmptyState.tsx)
- [packages/inbox/components/NotificationAsk.tsx](packages/inbox/components/NotificationAsk.tsx)
- [packages/inbox/components/ReplyAnswers.tsx](packages/inbox/components/ReplyAnswers.tsx)
- [packages/inbox/components/RestartNote.tsx](packages/inbox/components/RestartNote.tsx)
- [packages/inbox/components/RowAgents.tsx](packages/inbox/components/RowAgents.tsx)
- [packages/inbox/components/RowBadge.tsx](packages/inbox/components/RowBadge.tsx)
- [packages/inbox/components/Settings.tsx](packages/inbox/components/Settings.tsx)
- [packages/inbox/components/TagPicker.tsx](packages/inbox/components/TagPicker.tsx)
- [packages/inbox/components/Undelivered.tsx](packages/inbox/components/Undelivered.tsx)
- [packages/inbox/components/Usage.tsx](packages/inbox/components/Usage.tsx)
- [packages/inbox/connectNextStep.test.tsx](packages/inbox/connectNextStep.test.tsx)
- [packages/inbox/connectSteps.test.ts](packages/inbox/connectSteps.test.ts)
- [packages/inbox/connectSteps.ts](packages/inbox/connectSteps.ts)
- [packages/inbox/deliveryLine.test.ts](packages/inbox/deliveryLine.test.ts)
- [packages/inbox/deliveryLine.ts](packages/inbox/deliveryLine.ts)
- [packages/inbox/firstRunNotifications.test.tsx](packages/inbox/firstRunNotifications.test.tsx)
- [packages/inbox/harnesses.ts](packages/inbox/harnesses.ts)
- [packages/inbox/notifyHook.test.tsx](packages/inbox/notifyHook.test.tsx)
- [packages/inbox/phoneList.test.tsx](packages/inbox/phoneList.test.tsx)
- [packages/inbox/projectList.test.tsx](packages/inbox/projectList.test.tsx)
- [packages/inbox/restartWarning.test.tsx](packages/inbox/restartWarning.test.tsx)
- [packages/inbox/rowAgents.test.tsx](packages/inbox/rowAgents.test.tsx)
- [packages/inbox/rowBadges.test.tsx](packages/inbox/rowBadges.test.tsx)
- [packages/inbox/sentReply.ts](packages/inbox/sentReply.ts)
- [packages/inbox/settingsRoute.ts](packages/inbox/settingsRoute.ts)
- [packages/inbox/settingsSections.test.tsx](packages/inbox/settingsSections.test.tsx)
- [packages/inbox/skillHighlightSent.test.ts](packages/inbox/skillHighlightSent.test.ts)
- [packages/inbox/tour.test.tsx](packages/inbox/tour.test.tsx)
- [packages/inbox/tour/Tour.tsx](packages/inbox/tour/Tour.tsx)
- [packages/inbox/tour/TourSettings.tsx](packages/inbox/tour/TourSettings.tsx)
- [packages/inbox/tour/content/fixture.json](packages/inbox/tour/content/fixture.json)
- [packages/inbox/tour/model.test.ts](packages/inbox/tour/model.test.ts)
- [packages/inbox/tour/model.ts](packages/inbox/tour/model.ts)
- [packages/inbox/undelivered.test.tsx](packages/inbox/undelivered.test.tsx)
- [packages/inbox/useAccounts.tsx](packages/inbox/useAccounts.tsx)
- [packages/server/inbox-accounts.test.ts](packages/server/inbox-accounts.test.ts)
- [packages/server/inbox-accounts.ts](packages/server/inbox-accounts.ts)
- [packages/server/inbox-agents-settings.test.ts](packages/server/inbox-agents-settings.test.ts)
- [packages/ui/components/inbox-thread/icons.tsx](packages/ui/components/inbox-thread/icons.tsx)
- [tests/agent-cli-stubs.test.ts](tests/agent-cli-stubs.test.ts)
- [tests/e2e/agent-cli-stubs.ts](tests/e2e/agent-cli-stubs.ts)
- [tests/e2e/inbox-accounts-peek.spec.ts](tests/e2e/inbox-accounts-peek.spec.ts)
- [tests/e2e/inbox-ask-window.spec.ts](tests/e2e/inbox-ask-window.spec.ts)
- [tests/e2e/inbox-first-run.spec.ts](tests/e2e/inbox-first-run.spec.ts)
- [tests/e2e/inbox-restart.spec.ts](tests/e2e/inbox-restart.spec.ts)
- [tests/e2e/inbox-row-badges.spec.ts](tests/e2e/inbox-row-badges.spec.ts)
- [tests/e2e/inbox-row-lead.spec.ts](tests/e2e/inbox-row-lead.spec.ts)
- [tests/e2e/inbox-settings.spec.ts](tests/e2e/inbox-settings.spec.ts)
- [tests/e2e/inbox-tour.spec.ts](tests/e2e/inbox-tour.spec.ts)
- [tests/e2e/inbox-undelivered.spec.ts](tests/e2e/inbox-undelivered.spec.ts)
- [tests/e2e/inbox.spec.ts](tests/e2e/inbox.spec.ts)
- [tests/e2e/notifications.spec.ts](tests/e2e/notifications.spec.ts)
- [tests/helpers/inbox-ask-agent.ts](tests/helpers/inbox-ask-agent.ts)
- [tests/helpers/inbox-ask-dom-server.ts](tests/helpers/inbox-ask-dom-server.ts)

</details>



This page documents the technical implementation of the Plannotator Inbox settings subsystem, the interactive onboarding tour (`Tour.tsx`), agent harness connection flows and restart notices (`AgentsSettings.tsx`), empty states, usage accounting (`inbox-accounts.ts`), and the context-aware "Ask This Session" chat window (`AskChat.tsx`).

---

## 1. Inbox Settings Architecture and Sections

The Inbox settings panel is structured around a multi-section page model managed by hash routing (`#settings/<section>`) and rendered via `Settings` in `packages/inbox/components/Settings.tsx`. The component accepts `SettingsPageProps` which orchestrates toggles for experimental features, tailnet access, tool integration states, and storage counts [packages/inbox/components/Settings.tsx:58-131]().

Settings are partitioned into distinct functional groups mapped through `SETTINGS_SECTIONS`:
- **General**: Core configuration, version info, tour launch triggers, and cookie host proxies [packages/inbox/components/Settings.tsx:58-64]().
- **Rows**: List row rendering preferences (`RowsSection`).
- **Agents**: Connected harness status, running session introspection, and manual reload commands (`AgentsSettings`).
- **Accounts**: Identity, quotas, and telemetry controls (`AccountsSection`).
- **Prompts**: Custom agent prompts (`PromptsSection`).
- **Devices / Machines**: Mobile pairing and remote node management (`Devices`, `Machines`).
- **Capabilities & Experimental**: Toggles for decision modes, thread steps, and board views.

```mermaid
graph TD
  A["HashRouter (#settings/<section>)"] --> B["Settings Model (SettingsPageProps)"]
  B --> C["General Section (GeneralUpdateRow)"]
  B --> D["AgentsSection (AgentsSettings.tsx)"]
  B --> E["AccountsSection (Accounts.tsx)"]
  B --> F["Capabilities & Experimental"]
  
  subclassDef code fill:#f9f9f9,stroke:#333,stroke-width:1px;
  class A,B,C,D,E,F code;
```
*Sources: [packages/inbox/components/Settings.tsx:1-131](), [packages/inbox/settingsSections.test.tsx:1-50]()*

---

## 2. Guided Tour and First-Run Onboarding

The interactive onboarding tour (`Tour.tsx`) provides an immersive, zero-mutation walk-through of the Inbox experience by leveraging a mock fixture (`parseTourFixture` in `packages/inbox/tour/model.ts`) rather than modifying the user's local store [packages/inbox/tour/Tour.tsx:1-10]().

### Tour Data Flow and State Machine
The tour component uses `loadTour()` to fetch fixture payloads and preload required static assets via `preloadTourAssets()` [packages/inbox/tour/Tour.tsx:97-124](). State management is driven by `useTourReplay` which sequences asynchronous agent replies, picture choices, and comment interactions on predictable timers (`warmTimings`, `replayTimings`) [packages/inbox/tour/Tour.tsx:156-176]().

```mermaid
sequenceDiagram
  participant U as "User Browser"
  participant T as "TourApp (Tour.tsx)"
  participant F as "TourFixture (model.ts)"
  participant S as "TourState Machine"

  U->>T: "Launch Tour (#tour=1)"
  T->>F: "loadTour()"
  F-->>T: "Return TourFixture JSON"
  T->>S: "Initialize tour steps"
  loop Interactive Walkthrough
    U->>T: "Select Question / Pick Picture / Comment"
    T->>S: "dispatch(TourAction)"
    S-->>T: "Update step view and coach card"
  end
  U->>T: "Finish / Make It Yours (Step 10)"
  T->>U: "Persist settings & return to Inbox"
```
*Sources: [packages/inbox/tour/Tour.tsx:103-146](), [packages/inbox/tour/model.ts:1-165]()*, [tests/e2e/inbox-tour.spec.ts:1-74]()

---

## 3. Agent Harness Connect Steps and Restart Notices

The `AgentsSection` component (`packages/inbox/components/AgentsSettings.tsx`) manages agent integration runtimes across hosts like Claude Code, Pi, OpenCode, and DeepSeek Harness (`HARNESSES`) [packages/inbox/components/AgentsSettings.tsx:1-20]().

### Session Inspection and Outdated Runtimes
The function `agentsNeedRestart()` aggregates session metrics across connected runtimes to signal whether running agent instances require a plugin update or process reload [packages/inbox/components/AgentsSettings.tsx:21-25](). When older plugin versions are detected (`stale` sessions), `HostReload` and `OpenSessions` surface explicit shell commands (e.g., `/reload-plugins`, `pi update --extensions`) [packages/inbox/components/AgentsSettings.tsx:49-147]().

```mermaid
graph TD
  A["InboxAgentsModel"] --> B["agentsNeedRestart()"]
  B -->|true| C["OpenSessions Component"]
  C --> D["HostReload (Pi / OpenCode / Claude Code)"]
  D --> E["Surface Shell Command (e.g., /reload-plugins)"]
  C --> F["Fold: Manual /exit & Restart Fallback"]

  subclassDef code fill:#f9f9f9,stroke:#333,stroke-width:1px;
  class A,B,C,D,E,F code;
```
*Sources: [packages/inbox/components/AgentsSettings.tsx:1-147](), [packages/inbox/connectSteps.ts:1-50]()*

---

## 4. Empty States and First-Run Notifications

When the Inbox contains no threads or active sessions, the UI renders contextual empty states via `EmptyState.tsx`. These states coordinate with browser notification permissions and initial setup prompts.

First-run notification flows (`NotificationAsk.tsx`) request browser notification permissions via standard APIs while tracking engagement state in local configuration. If permissions are blocked or unsupported, fallback indicators inform the user of delivery constraints without throwing unhandled exceptions.

```mermaid
graph TD
  A["InboxApp Mount"] --> B{"Threads Empty?"}
  B -->|Yes| C["Render EmptyState.tsx"]
  B -->|No| D["Render InboxList / ThreadPane"]
  C --> E{"Notification Permission Default?"}
  E -->|Yes| F["Display NotificationAsk banner"]
  E -->|Granted/Denied| G["Suppress initial prompt"]

  subclassDef code fill:#f9f9f9,stroke:#333,stroke-width:1px;
  class A,B,C,D,E,F,G code;
```
*Sources: [packages/inbox/components/EmptyState.tsx:1-50](), [packages/inbox/components/NotificationAsk.tsx:1-40]()*

---

## 5. Accounts and Usage

The Accounts subsystem (`Accounts.tsx` and `useAccounts.tsx`) provides visibility into user identity, tier status, organization linkages, and rate-limiting metrics. 

### Server-Side Accounting API
Backed by `packages/server/inbox-accounts.ts`, the accounting subsystem exposes endpoints that query local token usage, MCP connection quotas, and sync states. Data flows through `useAccounts()` to render tier upgrade prompts, billing management links, and telemetry toggles within the Settings → Accounts tab.

```mermaid
graph TD
  A["AccountsSection (Accounts.tsx)"] --> B["useAccounts() hook"]
  B --> C["GET /api/inbox/accounts"]
  C --> D["packages/server/inbox-accounts.ts"]
  D --> E["Read local account state & usage metrics"]
  E --> C
  C --> B --> A

  subclassDef code fill:#f9f9f9,stroke:#333,stroke-width:1px;
  class A,B,C,D,E code;
```
*Sources: [packages/inbox/components/Accounts.tsx:1-50](), [packages/inbox/useAccounts.tsx:1-40](), [packages/server/inbox-accounts.ts:1-60]()*

---

## 6. Ask This Session Chat Window (Ask AI)

The "Ask This Session" chat window (`packages/inbox/ask/AskChat.tsx`) allows users to query active agent sessions directly from the Inbox header using Model Context Protocol (MCP) transports [tests/e2e/inbox-ask-window.spec.ts:1-40]().

### Architectural Flow of Ask AI
When `PLANNOTATOR_INBOX_ASK_AI=1` is active, the chat window mounts a floating pane (`[data-chat-window]`) measuring 420x560px [tests/e2e/inbox-ask-window.spec.ts:8-15](). Prompts entered into the text area (`textarea`) are dispatched over streamable HTTP MCP transports to the active agent session [tests/e2e/inbox-ask-window.spec.ts:90-140](). Responses are streamed back and rendered under the respective agent's name and icon, with automatic scrolling and conversation persistence (`writeInboxAsk`) [tests/e2e/inbox-ask-window.spec.ts:27-50]().

```mermaid
sequenceDiagram
  participant U as "User (AskChat.tsx)"
  participant W as "Chat Window Frame"
  participant M as "MCP Client Transport"
  participant S as "Scripted Ask Agent"

  U->>W: "Type question & press Mod+Enter"
  W->>M: "StreamableHTTPClientTransport.request(/mcp)"
  M->>S: "Deliver prompt to agent session"
  S-->>M: "Stream answer chunks"
  M-->>W: "Append tokens to transcript"
  W-->>U: "Render answer under agent icon"
```
*Sources: [tests/e2e/inbox-ask-window.spec.ts:1-140](), [packages/inbox/ask/AskChat.tsx:1-60]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/hook/README.md](apps/hook/README.md)
- [apps/hook/hooks/mod/inbox-contract.ts](apps/hook/hooks/mod/inbox-contract.ts)
- [apps/hook/hooks/mod/inbox-default-tools.ts](apps/hook/hooks/mod/inbox-default-tools.ts)
- [apps/hook/server/inbox-help.ts](apps/hook/server/inbox-help.ts)
- [apps/marketing/src/content/docs/getting-started/configuration.md](apps/marketing/src/content/docs/getting-started/configuration.md)
- [apps/marketing/src/content/docs/getting-started/installation.md](apps/marketing/src/content/docs/getting-started/installation.md)
- [apps/marketing/src/content/docs/reference/environment-variables.md](apps/marketing/src/content/docs/reference/environment-variables.md)
- [apps/marketing/src/content/docs/reference/inbox.md](apps/marketing/src/content/docs/reference/inbox.md)
- [apps/opencode-plugin/README.md](apps/opencode-plugin/README.md)
- [apps/opencode-plugin/index.ts](apps/opencode-plugin/index.ts)
- [apps/pi-extension/server/reference.ts](apps/pi-extension/server/reference.ts)
- [apps/pi-extension/server/serverAnnotate.ts](apps/pi-extension/server/serverAnnotate.ts)
- [apps/pi-extension/server/serverPlan.ts](apps/pi-extension/server/serverPlan.ts)
- [apps/pi-extension/server/serverReview.ts](apps/pi-extension/server/serverReview.ts)
- [apps/pi-extension/vendor.sh](apps/pi-extension/vendor.sh)
- [bun.lock](bun.lock)
- [docs/agent-guides/guides-and-shared-ui.md](docs/agent-guides/guides-and-shared-ui.md)
- [docs/agent-guides/inbox-foundation.md](docs/agent-guides/inbox-foundation.md)
- [docs/agent-guides/inbox-notifications-and-agents.md](docs/agent-guides/inbox-notifications-and-agents.md)
- [packages/core/inbox-types.ts](packages/core/inbox-types.ts)
- [packages/core/package.json](packages/core/package.json)
- [packages/review-editor/App.tsx](packages/review-editor/App.tsx)
- [packages/server/annotate.ts](packages/server/annotate.ts)
- [packages/server/config.ts](packages/server/config.ts)
- [packages/server/inbox-agent-notes-refresh.test.ts](packages/server/inbox-agent-notes-refresh.test.ts)
- [packages/server/inbox-agent-notes.ts](packages/server/inbox-agent-notes.ts)
- [packages/server/inbox-mcp.ts](packages/server/inbox-mcp.ts)
- [packages/server/index.ts](packages/server/index.ts)
- [packages/server/reference-handlers.ts](packages/server/reference-handlers.ts)
- [packages/server/review.ts](packages/server/review.ts)
- [packages/shared/config.test.ts](packages/shared/config.test.ts)
- [packages/shared/config.ts](packages/shared/config.ts)
- [packages/shared/inbox/connection.ts](packages/shared/inbox/connection.ts)
- [packages/shared/package.json](packages/shared/package.json)
- [packages/ui/HANDOFF.md](packages/ui/HANDOFF.md)
- [packages/ui/README.md](packages/ui/README.md)
- [packages/ui/package.json](packages/ui/package.json)
- [scripts/install.cmd](scripts/install.cmd)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [scripts/install.test.ts](scripts/install.test.ts)

</details>



This wiki page serves as the comprehensive technical glossary for the Plannotator codebase. It provides definitions, architectural roles, and code pointers for codebase-specific terms, jargon, abbreviations, and domain concepts across plans, annotations, code review, the asynchronous Inbox, architecture seams, and AI agent integration layers.

## Core Document & Review Concepts

### Plan
A markdown-formatted specification or proposal generated by an AI coding agent before performing file system modifications. In Plannotator, plans are parsed into structured block models for granular user annotations.
- **Code Pointers:**
  - Block parser implementation: [packages/ui/utils/parser.ts:101-203]()
  - OpenCode backing file management: [apps/opencode-plugin/index.ts:4-7]()
  - Pi file-based plan detection: [apps/pi-extension/server/serverPlan.ts:1-15]()

### Annotation
A user-created feedback item attached to a specific block, line range, or coordinate region of a plan, document, or code diff. Annotations represent user intent (comments, deletions, edits, or quick labels) returned to the agent.
- **Code Pointers:**
  - Core annotation data structures: [packages/ui/types.ts:28-54]()
  - Code annotation specification: [packages/ui/types.ts:104-132]()
  - Viewer integration: [packages/review-editor/App.tsx:99-109]()

### Block
The atomic unit of a markdown document or plan in Plannotator's linear document model (e.g., a heading, paragraph, list item, or code block). Annotations and interactive elements anchor directly to blocks.
- **Code Pointers:**
  - Block definition: [packages/ui/types.ts:58-71]()

### Plan Diff
A visual comparison feature that detects when an AI agent resubmits a revised plan, computing and displaying the added and removed content (`+N/-M`) across historical versions.
- **Code Pointers:**
  - Diff calculation utilities: [packages/ui/components/Viewer.tsx:80-84]()

### Quick Label
Pre-defined short annotation tags (e.g., "Nit", "Fix", "Question", "Refactor") that allow reviewers to categorize feedback with a single click or keyboard shortcut.
- **Code Pointers:**
  - Quick label type definitions and picker: [packages/ui/types.ts:104-115]()

### Redline / Pinpoint Mode
Advanced annotation modes enabling precise region selection, pixel-level bounding boxes on images or diagrams, and visual diff tracking within the Viewer component.
- **Code Pointers:**
  - Editor mode types: [packages/ui/types.ts:7-7]()
  - Review editor integration: [packages/review-editor/App.tsx:100-108]()

Sources: [packages/ui/types.ts:1-132](), [packages/ui/utils/parser.ts:101-203](), [packages/review-editor/App.tsx:99-109]()

---

## Agent Integration & Lifecycle

### ExitPlanMode
A lifecycle hook event emitted by AI agent runtimes like Claude Code or Copilot CLI when transitioning from planning mode to execution mode. Plannotator intercepts this event to launch the browser-based plan review surface.
- **Code Pointers:**
  - Hook integration: [packages/server/index.ts:31-34]()

### waitForDecision
A core synchronization primitive used across all local HTTP servers. It holds the server process open and blocks agent execution until the user issues an "Approve" or "Deny" action via the browser UI, returning the structured feedback payload.
- **Code Pointers:**
  - OpenCode server decision loop: [apps/opencode-plugin/index.ts:200-210]()

### Origin
A metadata string identifying which AI coding agent or integration surface initiated the current session (e.g., `claude-code`, `opencode`, `pi`, `droid`, `amp`, `kiro-cli`, `dsh`).
- **Code Pointers:**
  - Origin definitions and helpers: [packages/shared/agents.ts:1]()
  - Review server usage: [packages/server/review.ts:29-30]()

### Permission Mode
Configuration governing how Plannotator requests operational permissions and registers binary hooks within agent environments (particularly Claude Code's `PermissionRequest` settings).
- **Code Pointers:**
  - Permission handler configuration: [packages/server/index.ts:34-34]()

### Agent Switching
An OpenCode-specific workflow feature that automatically transitions execution between a specialized "Planning Agent" and an "Execution Agent" (e.g., `build`) based on the outcome of a plan review decision.
- **Code Pointers:**
  - Agent switch configuration: [packages/review-editor/App.tsx:57-57]()

### Plannotator Mod
A non-blocking subsystem for Claude Code that registers specialized tools, overrides chat turns, and bridges inbox actions directly into active sessions without halting prompt loops.
- **Code Pointers:**
  - Mod contract and default tools: [apps/hook/hooks/mod/inbox-contract.ts:1-20]()

### Result File
The structured JSON file written to disk by Plannotator upon review completion, containing approval status, user comments, and code suggestions read back by the agent CLI.
- **Code Pointers:**
  - Job annotations and result handling: [packages/shared/agent-jobs.ts:1]()

### Strict Gate
A review configuration mode (`--gate`) that enforces mandatory human sign-off, adding explicit blocking gates to annotation sessions before downstream execution can proceed.
- **Code Pointers:**
  - Server gating logic: [packages/server/index.ts:86-86]()

Sources: [packages/server/index.ts:31-86](), [packages/shared/agents.ts:1](), [apps/hook/hooks/mod/inbox-contract.ts:1-20]()

---

## Plannotator Inbox & Asynchronous Messaging

### Inbox Store
The local, append-only JSONL persistence engine maintained under `${dataDir}/inbox/`, storing all agent messages, questions, threads, and user replies as immutable event snapshots.
- **Code Pointers:**
  - Inbox types and record specs: [packages/core/inbox-types.ts:1-45]()

### Thread
A grouped conversation channel in the Inbox representing a specific work stream or topic between a human user and one or more AI agent sessions.
- **Code Pointers:**
  - Thread naming rules and validation: [packages/core/inbox-types.ts:100-147]()

### Subject
The current title or summary header of an Inbox thread, which updates dynamically when questions are re-asked or refined.
- **Code Pointers:**
  - Search indexing over subjects: [docs/agent-guides/inbox-notifications-and-agents.md:4-9]()

### Project
A logical grouping of threads and sessions associated with a specific local repository path or git worktree root.
- **Code Pointers:**
  - Project root resolution: [packages/core/inbox-types.ts:148-153]()

### Agent Session
A distinct execution instance of an AI coding agent identified by a unique session ID (`ses_...`), enabling direct message routing and reply wake-ups.
- **Code Pointers:**
  - Session ID validation regex: [packages/core/inbox-types.ts:70-98]()

### Seq (Sequence Number)
An monotonically increasing integer sequence assigned to store entries and thread messages, used for real-time synchronization, Server-Sent Events (SSE), and tracking read states.
- **Code Pointers:**
  - Search recent tracking via sequence: [docs/agent-guides/inbox-notifications-and-agents.md:7-9]()

### Wake
The background mechanism that signals a dormant agent session (Claude Code, Pi, OpenCode, Codex, Qwen) that a human reply has arrived in the Inbox, waking the agent to process the feedback.
- **Code Pointers:**
  - OpenCode V2 client wake handlers: [apps/opencode-plugin/index.ts:50-55]()

### Card
A structured Kanban board item or task card managed through Inbox MCP tools and displayed in the Inbox UI board view.
- **Code Pointers:**
  - Card type definitions: [packages/core/inbox-types.ts:20-25]()

### Step
Granular checklist items or workflow phases associated with an agent session's progress inside an Inbox thread.
- **Code Pointers:**
  - Step structures: [packages/core/inbox-types.ts:21-25]()

### Reveal
An interactive UI action in the Inbox or Viewer that unfolds hidden context, code snippets, or checklist progressions on demand.
- **Code Pointers:**
  - Thread step reveal rules: [docs/agent-guides/inbox-notifications-and-agents.md:4-9]()

### Tidy
The archival and clean-up routine that cleans up resolved, quiet, or completed Inbox threads and cards to keep the user's dashboard focused.
- **Code Pointers:**
  - Tidy mark definitions: [packages/core/inbox-types.ts:23-28]()

### Guided Review
A portable review snapshot containing code changes, AI commentary, and review verdicts packaged for asynchronous evaluation outside live sessions.
- **Code Pointers:**
  - Inbox review verdict records: [packages/core/inbox-types.ts:22-25]()

### Attachment Kind
Classification of files attached to messages or threads (e.g., images, logs, text artifacts, code diffs), controlling rendering and streaming behavior.
- **Code Pointers:**
  - Attachment record schemas: [packages/core/inbox-types.ts:18-20]()

### Side-by-Side / Tucked
Layout modes in the Inbox attachment pane and review editor allowing split-screen comparison or collapsed drawer presentation.
- **Code Pointers:**
  - Review panel view configuration: [packages/review-editor/App.tsx:53-57]()

Sources: [packages/core/inbox-types.ts:1-153](), [docs/agent-guides/inbox-notifications-and-agents.md:1-9](), [packages/review-editor/App.tsx:53-57]()

---

## Code Review, VCS & Advanced Features

### Static Patch Mode
A review mode that operates directly on arbitrary patch files or static diff snippets without requiring an active VCS repository checkout.
- **Code Pointers:**
  - Static patch diff type constant: [packages/server/review.ts:45-51]()

### PR Stack
Support for stacked pull requests (multipane review of dependent branches and layers), tracking parent-child PR relationships across GitHub and GitLab.
- **Code Pointers:**
  - Stack info resolution: [packages/server/review.ts:113-123]()

### Diff Staleness Fingerprint
A cryptographic hash computed over repository state and patch content to detect whether an active review session's underlying diff has become stale due to concurrent commits.
- **Code Pointers:**
  - VCS diff fingerprinting: [packages/server/review.ts:30-31]()

### Skill
A specialized prompt, tool configuration, or markdown instruction set (`SKILL.md`) installed in agent directories (`~/.agents/skills`) to teach agents how to interact with Plannotator.
- **Code Pointers:**
  - Skill catalog and content transport seams: [packages/ui/README.md:25-30]()

### Compound Planning
Multi-step planning workflows where agents generate compound specifications, architectural decision records (ADRs), and visual explainer diagrams verified through Plannotator.
- **Code Pointers:**
  - Diagram engine asset handling: [packages/server/review.ts:20-24]()

Sources: [packages/server/review.ts:20-51](), [packages/ui/README.md:25-30]()

---

## Infrastructure, Seams & Architecture

### Paste Service
A hosted or self-hosted backend worker responsible for storing encrypted "Large Plans" and review payloads that exceed URL query parameter or hash limits.
- **Code Pointers:**
  - Paste service configuration usage: [apps/opencode-plugin/index.ts:160-165]()

### Zero-Knowledge
The cryptographic privacy model where payloads sent to the Paste Service are encrypted client-side; decryption keys exist solely within the URL hash fragment and are never transmitted to the server.
- **Code Pointers:**
  - Share payload encryption types: [packages/ui/types.ts:214-221]()

### Remote Mode
An operational configuration (`PLANNOTATOR_REMOTE=1`) tailored for headless servers, SSH tunnels, and Docker devcontainers, utilizing fixed network ports (default 19432) and remote host guards.
- **Code Pointers:**
  - Remote session detection and port binding: [packages/server/review.ts:8-10]()

### Tailnet / Device Door
Secure peer-to-peer networking integration via Tailscale (`--tailscale`), enabling authenticated cross-device access to the local Plannotator server and Inbox through encrypted tunnels.
- **Code Pointers:**
  - Tailnet request helpers: [packages/server/review.ts:128-129]()

### Seam / configurePlannotatorUI
The architectural extension pattern allowing external consuming apps (such as the commercial Workspaces app) to inject custom backend implementations (storage, auth, AI, real-time sync) into `@plannotator/ui` components via a single startup configuration call.
- **Code Pointers:**
  - Handoff documentation and seam catalog: [packages/ui/HANDOFF.md:1-84]()
  - Configuration entry point: [packages/ui/README.md:15-43]()

### WebMCP
Browser-agent protocol bindings that expose document tools and UI state to browser-native AI agents and automation harnesses.
- **Code Pointers:**
  - WebMCP configuration seam: [packages/ui/README.md:33-35]()

### PFM (Prompt Feedback Management)
System components and hooks that format and inject human review feedback and improvement notes into subsequent agent prompt turns.
- **Code Pointers:**
  - Improvement hook readers: [apps/opencode-plugin/index.ts:24-25]()

### DSH (DeepSeek Harness)
Integration package (`@plannotator/dsh`) providing Plannotator plugin support, profile management, and session bridging for the DeepSeek agent harness.
- **Code Pointers:**
  - Dsh plugin workspace definition: [bun.lock:26-29]()

### MCP (Model Context Protocol)
The standardized JSON-RPC protocol used by Plannotator's Inbox MCP server (`plannotator inbox mcp`) to expose messaging, search, and card tools to AI coding agents.
- **Code Pointers:**
  - MCP stdio shim entry: [docs/agent-guides/inbox-foundation.md:12-15]()

### ACP (Agent Client Protocol)
Protocol specifications utilized for coordinating IDE extensions, Webview panels, and agent communication channels.
- **Code Pointers:**
  - Agent Client Protocol SDK dependency: [bun.lock:18-18]()

### Client Lease
Mechanism controlling exclusive access or lock leases on review sessions and editing states in shared multi-client environments.
- **Code Pointers:**
  - Review draft session handlers: [packages/server/review.ts:131-132]()

Sources: [packages/ui/HANDOFF.md:1-84](), [packages/ui/README.md:15-43](), [packages/server/review.ts:8-132](), [bun.lock:18-29]()

---

## Architectural Mapping Diagrams

### Natural Language to Code Entity Mapping (Plan & Review Execution)

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1[""Agent exits plan mode""]
        NL2[""User approves review""]
        NL3[""Host configures UI seam""]
    end

    subgraph "Code Entity Space"
        NL1 --> CE1[""startPlannotatorServer in packages/server/index.ts""]
        NL2 --> CE2[""waitForDecision in apps/opencode-plugin/index.ts""]
        NL3 --> CE3[""configurePlannotatorUI in packages/ui/configure.ts""]
    end
```
Sources: [packages/server/index.ts:1-40](), [apps/opencode-plugin/index.ts:160-210](), [packages/ui/HANDOFF.md:1-45]()

### Natural Language to Code Entity Mapping (Inbox & Agent Waking)

```mermaid
graph TD
    subgraph "Natural Language Space"
        INL1[""Agent calls inbox search""]
        INL2[""User sends inbox reply""]
        INL3[""Inbox command starts server""]
    end

    subgraph "Code Entity Space"
        INL1 --> ICE1[""packages/shared/inbox/search.ts""]
        INL2 --> ICE2[""packages/core/inbox-types.ts""]
        INL3 --> ICE3[""apps/marketing/src/content/docs/reference/inbox.md""]
    end
```
Sources: [docs/agent-guides/inbox-notifications-and-agents.md:3-9](), [packages/core/inbox-types.ts:1-45](), [apps/marketing/src/content/docs/reference/inbox.md:13-35]()