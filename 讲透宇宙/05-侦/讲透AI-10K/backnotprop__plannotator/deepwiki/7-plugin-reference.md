<!-- source: DeepWiki mcp.deepwiki.com · repo backnotprop/plannotator · page 7 Plugin Reference · fetched 2026-11-19 -->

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

