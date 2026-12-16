# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [docs/assets/lifecycle.png](docs/assets/lifecycle.png)

</details>



The `Qwen-Live-Delivery-Plugin` is a continuous delivery harness designed for long-horizon Codex agents [README.md:11-15](). It addresses the loss of control and "black box" syndrome in long-running AI tasks by combining a rolling delivery skill, a Model Context Protocol (MCP) server, lifecycle hooks, and a local browser workbench [README.md:11-18](). The plugin enables agents to produce usable incremental versions while allowing human-in-the-loop steering, requirement injection, and budget management [README.md:11-17]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Skill["LiveDeliverySkill"]
        MCP["LiveDeliveryMCP"]
        Hooks["LifecycleHooks"]
        Workbench["BrowserWorkbench"]
    end
    subgraph "CodeEntitySpace"
        SKILL["SKILL.md"]
        Server["server.ts"]
        Hook["hook.ts"]
        Host["WorkbenchHost"]
    end
    Skill --> SKILL
    MCP --> Server
    Hooks --> Hook
    Workbench --> Host
```
Sources: [README.md:11-18]()

---

## 1.1. Installation and Setup

For details, see [Installation and Setup](#1.1).

Installation procedures leverage your existing Codex model configurations, authentication tokens, and user approval settings without bundling separate API keys [README.md:33](). Setup is handled via an installation script (`install.sh`) or a dedicated agent skill (`$ld:install`), which registers plugin manifests (`plugin.json`, `.mcp.json`, `hooks.json`) into the local Codex environment [README.md:37-56](). Diagnostics and health checks can be performed using doctor flags to ensure proper workspace integration [README.md:56]().

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserAction["AgentOrUserSetup"] --> InstallScript["InstallScript"]
        InstallScript --> DoctorCheck["DoctorDiagnostics"]
    end
    subgraph "CodeEntitySpace"
        UserAction --> InstallShell["install.sh"]
        InstallScript --> Manifests["plugin.json"]
        DoctorCheck --> DoctorMod["doctor.ts"]
    end
```
Sources: [README.md:31-57]()

---

## 1.2. Configuration and Environment Variables

For details, see [Configuration and Environment Variables](#1.2).

The runtime behavior of the delivery plugin is controlled through environment variables such as `QWEN_LD_TIME_BUDGET` for defining execution time limits, `QWEN_LD_BIND_HOST` for controlling workbench network exposure, and `QWEN_LD_TASK_SANDBOX` for specifying isolation policies like `workspace-write` or `danger-full-access` [README.md:33-76](). Configuration resolution governs session keys, active task boundaries, and persistence paths under the working directory [README.md:17]().

Sources: [README.md:33-95]()

---

## 1.3. Delivery Lifecycle Walkthrough

For details, see [Delivery Lifecycle Walkthrough](#1.3).

The end-to-end delivery lifecycle begins when a user invokes the `$ld:go` command [README.md:82](). Throughout execution, the agent interacts with the MCP server using `ld_begin`, `ld_publish`, `ld_status`, and `ld_done` to record progress, stage file snapshots, and report remaining budgets [README.md:14](). Lifecycle hooks intercept turns and tool calls to inject user feedback into active agent contexts, block premature completion when budgets remain, and handle graceful task wrap-ups [README.md:15]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        StartTask["StartWithGo"] --> ManageDeliveries["PublishAndSteer"]
        ManageDeliveries --> WrapUp["TaskCompletion"]
    end
    subgraph "CodeEntitySpace"
        StartTask --> GoSkill["SKILL.md"]
        ManageDeliveries --> ServerTools["server.ts"]
        WrapUp --> HookEvents["hook.ts"]
    end
```
Sources: [README.md:13-17](), [README.md:82]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [live-delivery/.codex-plugin/plugin.json](live-delivery/.codex-plugin/plugin.json)
- [live-delivery/.mcp.json](live-delivery/.mcp.json)
- [live-delivery/hooks/hooks.json](live-delivery/hooks/hooks.json)
- [live-delivery/install.sh](live-delivery/install.sh)
- [live-delivery/skills/install/SKILL.md](live-delivery/skills/install/SKILL.md)
- [live-delivery/src/setup-diagnostics.ts](live-delivery/src/setup-diagnostics.ts)
- [live-delivery/src/setup.ts](live-delivery/src/setup.ts)

</details>



## Purpose and Scope

This page covers the technical implementation of the installation and setup pipeline for the Qwen-Live-Delivery-Plugin. It details the entry points (`install.sh` and the `$ld:install` skill), the setup orchestration engine (`src/setup.ts`), plugin marketplace registration, runtime manifests (`plugin.json`, `.mcp.json`, `hooks.json`, `marketplace.json`), and preflight diagnostics (`src/setup-diagnostics.ts`).

---

## Installation Entry Points: Shell Wrapper and Install Skill

The installation process can be initiated via a top-level shell script or interactively through Codex using the `$ld:install` skill.

The shell wrapper `install.sh` locates the plugin root directory and delegates execution directly to the compiled setup module `dist/setup.mjs` [live-delivery/install.sh:1-4]().

```mermaid
graph TD
    UserShell["install.sh"] --> SetupScript["dist/setup.mjs"]
    SkillInvocation["$ld:install SKILL.md"] --> SetupCommand["node dist/setup.mjs --yes --install-only"]
    SetupCommand --> SetupScript
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
    class UserShell,SkillInvocation,SetupScript,SetupCommand default;
```
*Figure 1: Installation Entry Point Data Flow mapping user commands to `dist/setup.mjs`.*

Sources: `live-delivery/install.sh:1-5]`, `live-delivery/skills/install/SKILL.md:1-42]()`

---

## Setup Orchestration and CLI Options (`src/setup.ts`)

The setup orchestrator parses arguments via `node:util` `parseArgs` supporting `--yes`, `--install-only`, `--doctor`, and `--workspace` [live-delivery/src/setup.ts:15-22](). 

### Execution Flow and Checks

1. **Environment Validation:** Verifies that Node.js version 22 or higher is running and checks the underlying platform using `requireSupportedPlatform()` [live-delivery/src/setup.ts:46-47]().
2. **Workspace Resolution:** Resolves the target workspace path, ensuring it is located outside the plugin root and Codex configuration directories to prevent recursive pollution [live-delivery/src/setup.ts:55-60](), [live-delivery/src/setup.ts:103-116]().
3. **Provider Staging & Marketplace Registration:** Computes a SHA-256 installation hash, stages the plugin into a stable cache directory under `CODEX_HOME`, registers the marketplace source via `codex plugin marketplace add`, and adds the plugin selector `ld@live-delivery-local` [live-delivery/src/setup.ts:80-99]().
4. **Hook Trust and Registration:** Calls `configurePluginHooks()` to bind and verify hooks [live-delivery/src/setup.ts:117-123]().

```mermaid
graph TD
    Start["main()"] --> CheckNode["Node.js >= 22 Check"]
    CheckNode --> ParseArgs["parseArgs()"]
    ParseArgs --> WorkspaceCheck["resolve workspace"]
    WorkspaceCheck --> StagePlugin["stagePlugin()"]
    StagePlugin --> MarketplaceReg["codex plugin marketplace add"]
    MarketplaceReg --> HookConfig["configurePluginHooks()"]
    HookConfig --> Complete["Installation Complete"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
    class Start,CheckNode,ParseArgs,WorkspaceCheck,StagePlugin,MarketplaceReg,HookConfig,Complete default;
```
*Figure 2: Setup Orchestration Flow in `src/setup.ts`.*

Sources: `live-delivery/src/setup.ts:15-146]()`

---

## Plugin Manifests and Configurations

The plugin relies on four core manifest files to declare its metadata, MCP server bindings, lifecycle hooks, and marketplace definitions.

| Manifest File | Path | Role / Purpose |
| :--- | :--- | :--- |
| **Plugin Metadata** | `live-delivery/.codex-plugin/plugin.json` | Defines plugin name `ld`, version `0.1.0`, license, and entry paths for skills, MCP servers, and hooks [live-delivery/.codex-plugin/plugin.json:1-9](). |
| **MCP Server Config** | `live-delivery/.mcp.json` | Configures the `live-delivery` MCP server command (`node dist/server.mjs`), allowed environment variables, and tool timeouts [live-delivery/.mcp.json:1-40](). |
| **Lifecycle Hooks** | `live-delivery/hooks/hooks.json` | Registers event handlers for `SessionStart`, `UserPromptSubmit`, `Stop`, `PostToolUse`, `Interrupt`, and `SessionEnd` [live-delivery/hooks/hooks.json:1-71](). |
| **Marketplace Registry** | `.agents/plugins/marketplace.json` | Registers local marketplace plugin source `live-delivery-local` pointing to `./live-delivery` [.agents/plugins/marketplace.json:1-17](). |

```mermaid
graph TD
    PluginJson["plugin.json"] -->|points to| SkillsDir["skills/"]
    PluginJson -->|points to| McpJson[".mcp.json"]
    PluginJson -->|points to| HooksJson["hooks/hooks.json"]
    McpJson -->|spawns| ServerMjs["dist/server.mjs"]
    HooksJson -->|executes| HookMjs["dist/hook.mjs"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
    class PluginJson,SkillsDir,McpJson,HooksJson,ServerMjs,HookMjs default;
```
*Figure 3: Manifest Entity Relationships and Code References.*

Sources: `.agents/plugins/marketplace.json:1-17]`, `live-delivery/.codex-plugin/plugin.json:1-9]`, `live-delivery/.mcp.json:1-40]`, `live-delivery/hooks/hooks.json:1-71]()`

---

## Doctor Diagnostics and Sandbox Validation (`src/setup-diagnostics.ts`)

Preflight diagnostic checks are implemented in `sandboxWarnings()` within `src/setup-diagnostics.ts` [live-delivery/src/setup-diagnostics.ts:6-37](). 

### Diagnostic Checks

- **Full Access Check:** Inspects `QWEN_LD_TASK_SANDBOX` for `danger-full-access`, emitting a warning that browser-created tasks will execute without an execution sandbox or per-command approvals [live-delivery/src/setup-diagnostics.ts:15-22]().
- **User Namespaces Check:** On Linux platforms, reads `/proc/sys/user/max_user_namespaces`. If the limit is `0`, it warns that Codex's bubblewrap sandbox will fail with `ENOSPC` [live-delivery/src/setup-diagnostics.ts:23-32]().

```mermaid
graph TD
    DoctorCall["sandboxWarnings()"] --> CheckEnv["QWEN_LD_TASK_SNABOX == danger-full-access?"]
    CheckEnv -->|Yes| WarnFull["Return full-access warning"]
    CheckEnv -->|No| CheckPlatform["platform === 'linux'?"]
    CheckPlatform -->|Yes| CheckSysctl["readLimit() === '0'?"]
    CheckSysctl -->|Yes| WarnNS["Return user-namespaces-disabled warning"]
    CheckSysctl -->|No| ReturnEmpty["Return empty warnings"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
    class DoctorCall,CheckEnv,WarnFull,CheckPlatform,CheckSysctl,WarnNS,ReturnEmpty default;
```
*Figure 4: Diagnostic Control Flow in `sandboxWarnings` (`src/setup-diagnostics.ts`).*

Sources: `live-delivery/src/setup-diagnostics.ts:1-37]()`, `live-delivery/src/setup.ts:53-54]()`

---

# Page: Configuration and Environment Variables

# Configuration and Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [live-delivery/src/config.ts](live-delivery/src/config.ts)
- [live-delivery/src/provider-env.ts](live-delivery/src/provider-env.ts)

</details>



## Purpose and Scope
This page details the configuration resolution mechanism, environment variables, instance tracking, session key bindings, and provider environment forwarding for the Qwen-Live-Delivery-Plugin. It covers how runtime parameters are parsed from the environment, how instance ownership is determined across process trees, and how workspace configurations map to internal runtime storage files.

Sources: [live-delivery/src/config.ts:1-220](), [live-delivery/src/provider-env.ts:1-68]()

---

## 1. Environment Variables Reference
The plugin behavior is heavily customized via `QWEN_LD_*` environment variables. These variables dictate port bindings, time budgets, sandboxing behavior, and workspace paths.

| Environment Variable | Default Value | Description |
| :--- | :--- | :--- |
| `QWEN_LD_TIME_BUDGET` | `1800` (30m) | Total time budget for the task, parsed via duration specifiers (e.g., `12m`, `2h`, `1d`). |
| `QWEN_LD_BIND_HOST` | `0.0.0.0` | Workbench bind host. Set to `127.0.0.1` for local-only access or secure SSH forwarding. |
| `QWEN_LD_PORT` | `18791` (Codex) / `18790` (Claude) | TCP port for the local workbench HTTP server. |
| `QWEN_LD_BASE_PATH` | `/live-delivery` | URL prefix path for the workbench HTTP server. |
| `QWEN_LD_WORKSPACE` | `process.cwd()` | Absolute path to the active workspace directory. |
| `QWEN_LD_TASK_SANDBOX` | `workspace-write` | Sandbox isolation mode (`workspace-write` or `danger-full-access`). |
| `QWEN_LD_OPEN_BROWSER` | `auto` | Browser auto-launch policy (`auto`, `never`, `always`). |
| `QWEN_LD_INSTANCE_ID` | Auto-detected | Explicit instance identifier override for embedded hosts or testing. |
| `QWEN_LD_SESSION_KEY` | Undefined | Active execution session identifier linking hooks to model sessions. |
| `QWEN_LD_CHANNELS` | `0` | Enables extra channel features when running under supported harnesses. |

Sources: [README.md:76-95](), [live-delivery/src/config.ts:86-122]()

---

## 2. Configuration Resolution (`loadConfig`)
Configuration values are synthesized through `loadConfig()`, which merges default parameters, explicit workspace arguments, and Codex or Claude Code environment variables.

```mermaid
graph TD
    subgraph "Natural Language & Environment Space"
        A["QWEN_LD_TIME_BUDGET"] --> B["parseDurationSec()"]
        C["QWEN_LD_BIND_HOST"] --> D["Host Policy Check"]
        E["QWEN_LD_WORKSPACE"] --> F["Workspace Resolution"]
    end

    subgraph "Code Entity Space"
        B --> G["loadConfig()"]
        D --> G
        F --> G
        H["ownerInstance()"] --> G
        G --> I["CdConfig Object"]
    end

    style G fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
```

The function `loadConfig(workspace?: string)` validates port ranges (`0..65535`), sanitizes `basePath` patterns, checks platform support via `requireSupportedPlatform()`, and returns a strongly typed `CdConfig` object [live-delivery/src/config.ts:15-35, 86-122]().

Sources: [live-delivery/src/config.ts:15-122]()

---

## 3. Instance Ownership and Session Keys
Because hooks and stdio MCP children share CLI ancestor processes, the plugin isolates concurrent tasks using an instance ownership algorithm and runtime state tracking files.

```mermaid
graph TD
    subgraph "Process Hierarchy"
        P1["Shell / CLI Launcher"] --> P2["Codex Process (ppid)"]
        P2 --> P3["Live Delivery Plugin / MCP Server"]
    end

    subgraph "Code Entity Space"
        P2 -->|"ownerInstance()"| O["Instance Identifier String"]
        O -->|"hostFile()"| H["Temporary Host Binding File (/tmp/...)"]
        O -->|"runtimeFile()"| R["Workspace Runtime File (.live-delivery/_runtime/...)"]
        H -->|"bindSession()"| S["Session Key & Model Mapping"]
        R --> S
    end

    style O fill:#fff,stroke:#333,stroke-width:2px
    style S fill:#fff,stroke:#333,stroke-width:2px
```

### Key Functions
* `ownerInstance(harness: Harness)`: Walks up the process tree (`ppid`) looking for a matching harness process name (`codex` or `claude`), recording its PID and start timestamp (`lstart`) to form a unique instance key [live-delivery/src/config.ts:54-84]().
* `hostFile(cfg: CdConfig)`: Generates a project-independent routing pointer under the OS temporary directory (`os.tmpdir()`) to track active sessions across decoupled workspace launches [live-delivery/src/config.ts:136-144]().
* `bindSession(cfg: CdConfig, input: Record<string, unknown>)`: Records active session bindings, checking for conflicting session updates or ambiguity [live-delivery/src/config.ts:154-176]().

Sources: [live-delivery/src/config.ts:54-176]()

---

## 4. Provider Environment Variable Forwarding
The plugin inspects local model provider configurations to discover required environment variables (such as custom API keys or auth headers) without persisting credential values.

* `providerEnvNames(config: Config)`: Extracts environment variable names from `model_providers` configuration entries [live-delivery/src/provider-env.ts:10-25]().
* `configuredProviderEnv(workspace: string, env: NodeJS.ProcessEnv, bin: string)`: Interrogates Codex's local configuration API via `NativeRpc` to identify active provider requirements [live-delivery/src/provider-env.ts:28-43]().
* `configureProviderEnv(pluginRoot: string, names: string[])`: Updates `.mcp.json` to forward discovered environment variables to the MCP server process [live-delivery/src/provider-env.ts:53-59]().

Sources: [live-delivery/src/provider-env.ts:10-59]()

---

# Page: Delivery Lifecycle Walkthrough

# Delivery Lifecycle Walkthrough

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/lifecycle-en.png](docs/assets/lifecycle-en.png)
- [docs/assets/orbit-live-delivery-en.gif](docs/assets/orbit-live-delivery-en.gif)
- [live-delivery/skills/go/SKILL.md](live-delivery/skills/go/SKILL.md)
- [live-delivery/src/core.ts](live-delivery/src/core.ts)

</details>



## Purpose and Scope

This document provides a technical walkthrough of the end-to-end delivery lifecycle within the Qwen-Live-Delivery-Plugin codebase. It details the programmatic flow starting from the agent invocation of the `$ld:go` skill (`[live-delivery/skills/go/SKILL.md:1-47]`) through the MCP tool surface (`ld_begin`, `ld_publish`, `ld_status`, `ld_done`), state transitions managed by core delivery functions (`[live-delivery/src/core.ts:1-194]`), feedback injection, and task wrap-up.

Sources: `[live-delivery/skills/go/SKILL.md:1-47]`, `[live-delivery/src/core.ts:1-194]`

---

## 1. Initiation and Planning ($ld:go & ld_begin)

The lifecycle begins when a user invokes the `$ld:go` skill or a Codex agent initializes a live delivery session `[live-delivery/skills/go/SKILL.md:1-25]`. The agent calls `ld_begin` with the full task description, a concise title, and an initial set of milestones `[live-delivery/skills/go/SKILL.md:20-20]`. 

Each milestone (`CdMilestoneInput`) includes an identifier, title, scope, acceptance criteria, and a `target_after` relative duration `[live-delivery/skills/go/SKILL.md:20-20, live-delivery/src/core.ts:24-24]`. The core execution engine handles this via `beginCd()` (`[live-delivery/src/core.ts:85-90]`), which acquires a file lock (`[live-delivery/src/core.ts:91-91]`), validates the session state, and writes out the initial release state record under `.live-delivery`.

```mermaid
graph TD
  UserInvocation["UserInvocation"] --> SkillGo["goSKILL.md"]
  SkillGo --> MCPBegin["ld_begin"]
  MCPBegin --> BeginCd["beginCd() core.ts"]
  BeginCd --> AcquireLock["withLock() lock.ts"]
  AcquireLock --> WriteState["writeState() state.ts"]

  sub2["Code Entity Space"]
  BeginCd -.->|implemented by| BFunc["beginCd()"]
  WriteState -.->|implemented by| WFunc["writeState()"]
```
*Figure 1: Initiation and Plan Creation Flow.*

Sources: `[live-delivery/skills/go/SKILL.md:18-25]`, `[live-delivery/src/core.ts:85-147]`

---

## 2. Execution and Status Reporting (ld_status)

During execution, agents invoke `ld_status` to report progress or read the current state of the engine `[live-delivery/skills/go/SKILL.md:40-40]`. 

- **Activity Updates**: Passing an `activity` string updates the live status line shown in the workbench dashboard `[live-delivery/skills/go/SKILL.md:40-40]`.
- **Read-Only Inspection**: Plain `ld_status({})` calls read the current plan, remaining execution budget, pending feedback receipts, and stop flags without modifying state `[live-delivery/skills/go/SKILL.md:40-40]`.

Sources: `[live-delivery/skills/go/SKILL.md:40-40]`, `[live-delivery/src/core.ts:1-194]`

---

## 3. Publication and Verification (ld_publish)

Once a milestone or intermediate version is usable and verified against its acceptance criteria, the agent invokes `ld_publish` `[live-delivery/skills/go/SKILL.md:26-31]`.

```mermaid
sequenceDiagram
  autonumber
  participant Agent as "CodexAgent"
  participant MCP as "MCPHandler"
  participant Core as "core.ts"
  participant Pub as "publication.ts"
  participant State as "state.ts"

  Agent->>MCP: ld_publish(paths, checks, preview_entry)
  MCP->>Core: publishCd()
  Core->>Pub: preparePublication()
  Pub->>Pub: CopyFilesAndHash()
  Pub->>Core: CdArtifactResult
  Core->>State: writeState()
  Core-->>MCP: Result{ok: true, state}
  MCP-->>Agent: DeliverySnapshotPublished
```
*Figure 2: Publication Sequence and Staging.*

### Publication Parameters and Validation
- **Paths**: The absolute or workspace-relative paths containing all files and dependencies for this version `[live-delivery/skills/go/SKILL.md:38-38]`, exposed via `PublishInput` (`[live-delivery/src/core.ts:54-66]`).
- **Preview Entry**: Explicitly designates the entry point for the browser preview (e.g., `index.html`) `[live-delivery/skills/go/SKILL.md:38-38]`.
- **Checks**: Array of acceptance checks with exact labels and results (`passed`, `failed`, or `not_run`) `[live-delivery/skills/go/SKILL.md:29-29, live-delivery/src/core.ts:63-63]`.

Sources: `[live-delivery/skills/go/SKILL.md:26-39]`, `[live-delivery/src/core.ts:28-66]`

---

## 4. Feedback Injection and Replanning

When external user feedback arrives (via browser interaction or CLI prompt submission), it is injected into the running task state `[live-delivery/skills/go/SKILL.md:42-42]`. 

- **Revising Milestones**: To update the next delivery in response to feedback, the agent calls `ld_begin` with `revise_milestone`, providing the milestone configuration, a rationale, and matching `feedback_ids` (`[live-delivery/skills/go/SKILL.md:34-34, live-delivery/src/core.ts:45-45]`).
- **Validation Rules**: `beginCd()` verifies that the referenced feedback items exist and have an `'injected'` status before mutating the plan state (`[live-delivery/src/core.ts:115-122]`).

```mermaid
graph TD
  FeedbackInput["UserFeedback"] --> InjectedState["FeedbackStatusInjected"]
  InjectedState --> BeginCall["beginCd(revise_milestone)"]
  BeginCall --> VerifyIDs["Validate feedback_ids"]
  VerifyIDs -->|Valid| UpdatePlan["updatePlan() timeline.ts"]
  VerifyIDs -->|Invalid| Reject["Throw Error: Stale/Missing Feedback"]
  UpdatePlan --> WriteState["writeState() state.ts"]

  sub2["Code Entity Space"]
  BeginCall -.->|invokes| BC["beginCd() core.ts"]
  UpdatePlan -.->|invokes| UP["updatePlan() timeline.ts"]
  WriteState -.->|invokes| WS["writeState() state.ts"]
```
*Figure 3: Feedback Injection and Plan Revision Architecture.*

Sources: `[live-delivery/skills/go/SKILL.md:34-43]`, `[live-delivery/src/core.ts:93-147]`

---

## 5. Wrap-Up and Completion (ld_done)

When the authorized time budget is exhausted or a stop request is received, the agent initiates wrap-up procedures `[live-delivery/skills/go/SKILL.md:44-46]`.

| Condition | Agent Action | Engine Behavior |
| :--- | :--- | :--- |
| **Budget Exhaustion** | Cease new scope; publish latest usable pass-checked candidate `[live-delivery/skills/go/SKILL.md:46-46]`. | `isBudgetExhausted()` returns `true` (`[live-delivery/src/core.ts:100-100]`). |
| **Stop Request** | Read `ld_status`, finalize current artifact, call `ld_done` `[live-delivery/skills/go/SKILL.md:46-46]`. | Session transitions to terminal state, locks released. |

Sources: `[live-delivery/skills/go/SKILL.md:44-47]`, `[live-delivery/src/core.ts:1-194]`

---

# Page: Core Delivery Engine

# Core Delivery Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [live-delivery/src/core.ts](live-delivery/src/core.ts)
- [live-delivery/src/engine.ts](live-delivery/src/engine.ts)
- [live-delivery/src/types.ts](live-delivery/src/types.ts)

</details>



The Core Delivery Engine serves as the runtime state machine for the Qwen-Live-Delivery-Plugin, housed within `live-delivery/src`. It manages the end-to-end lifecycle of long-horizon Codex tasks by coordinating state persistence, locking, rolling milestone plans, time budgets, work-floor policies, and artifact publications.

```mermaid
graph TD
    A["Natural Language: Start Task"] --> B["Code Entity: beginCd() live-delivery/src/core.ts"]
    B --> C["Code Entity: withLock() live-delivery/src/lock.ts"]
    C --> D["Code Entity: writeState() live-delivery/src/state.ts"]
    D --> E["Code Entity: CdReleaseState live-delivery/src/types.ts"]
    E --> F["Code Entity: applyPublish() live-delivery/src/engine.ts"]
```
*Sources: [live-delivery/src/core.ts:85-143](), [live-delivery/src/engine.ts:170-195](), [live-delivery/src/types.ts:124-216]()*

---

## 2.1 State, Persistence, and Locking

Session state is persisted locally inside the workspace under the `.live-delivery/` directory, keyed by active session IDs and protocol versions [live-delivery/src/core.ts:12-19](). The engine uses cooperative file locking to prevent concurrent modifications across multiple agent tool calls or background hooks. Read models project these state files into structured records for UI and diagnostic consumers.

For deep technical details on state records, file layouts, protocol versions, and locking mechanisms, see [State, Persistence and Locking](#2.1).

*Sources: [live-delivery/src/core.ts:12-20](), [live-delivery/src/types.ts:124-126]()*

---

## 2.2 Plans, Milestones, and Timeline

The engine supports both fixed interval delivery and rolling plan modes [live-delivery/src/types.ts:134](). Plans consist of ordered milestones containing scopes, acceptance criteria, and target delivery estimates (`CdMilestoneInput`, `CdPlanUpdate`) [live-delivery/src/types.ts:73-98](). The timeline module manages plan revisions, estimate adjustments, and deadline synchronization as work progresses.

For details on rolling plan mode, milestone revisions, and timeline computation, see [Plans, Milestones and Timeline](#2.2).

*Sources: [live-delivery/src/core.ts:29-40](), [live-delivery/src/types.ts:73-98]()*

---

## 2.3 Budget and Work-Floor Policy

```mermaid
graph TD
    A["Natural Language: Check Budget"] --> B["Code Entity: isBudgetExhausted() live-delivery/src/engine.ts"]
    A --> C["Code Entity: budgetRemainingSec() live-delivery/src/engine.ts"]
    A --> D["Code Entity: meetsWorkFloor() live-delivery/src/engine.ts"]
    B --> E["Code Entity: CdReleaseState live-delivery/src/types.ts"]
    C --> E
    D --> E
```
*Sources: [live-delivery/src/engine.ts:56-86](), [live-delivery/src/types.ts:124-216]()*

Time budgets and work-floor constraints dictate when an agent must wrap up or continue working. The `engine.ts` module parses human duration strings (`parseDurationSec`), computes deadline ticks (`computeNextDeadline`), tracks elapsed time against allocated budgets (`budgetRemainingSec`, `isBudgetExhausted`), and evaluates minimum release thresholds (`meetsWorkFloor`) [live-delivery/src/engine.ts:30-86]().

For details on time budget parsing, deadline ticks, and work-floor policy enforcement, see [Budget and Work-Floor Policy](#2.3).

*Sources: [live-delivery/src/engine.ts:30-86]()*

---

## 2.4 Publication and Version Snapshots

When agents complete deliverables, the publication layer stages artifacts, computes content digests, tracks file listings, packages zip deliverables, and prepares preview entries for the browser workbench [live-delivery/src/core.ts:28](). Function `applyPublish` promotes staged candidates into permanent release records, appending them to history while updating version numbers [live-delivery/src/engine.ts:170-195]().

For details on artifact staging, preview generation, zip packaging, and viewer rendering, see [Publication and Version Snapshots](#2.4).

*Sources: [live-delivery/src/core.ts:28](), [live-delivery/src/engine.ts:170-195](), [live-delivery/src/types.ts:27-60]()*

---

# Page: State, Persistence and Locking

# State, Persistence and Locking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [live-delivery/src/lock.ts](live-delivery/src/lock.ts)
- [live-delivery/src/model.ts](live-delivery/src/model.ts)
- [live-delivery/src/read-model.ts](live-delivery/src/read-model.ts)
- [live-delivery/src/registry.ts](live-delivery/src/registry.ts)
- [live-delivery/src/state.ts](live-delivery/src/state.ts)

</details>



## Purpose and Scope
This page documents the state storage architecture, protocol specifications, session management, read model transformations, and concurrency locking mechanisms implemented under the `.live-delivery/` workspace directory. It outlines the core routines responsible for maintaining durable task state, mapping host session identifiers, building frontend read models, and enforcing thread/process-safe file locking.

---

## Directory Layout and Protocol Specification
Persistence for continuous delivery release state is rooted inside the workspace directory at `.live-delivery/` (`STATE_ROOT_DIRNAME`) [live-delivery/src/state.ts:22-29](). Each active or historical session is assigned a unique filesystem-safe identifier (`id`), yielding a per-session directory structure containing state records and immutable version snapshots [live-delivery/src/state.ts:35-44]().

The persistence protocol enforces versioning fields within persisted state structures:
- `stateVersion`: Integer constant set to `1` [live-delivery/src/state.ts:149]().
- `protocol`: Protocol version string matching `QWEN_LD_PROTOCOL` (`v1`) [live-delivery/src/state.ts:23](), [live-delivery/src/state.ts:150]().

### Sources
- `live-delivery/src/state.ts:22-44` [live-delivery/src/state.ts:22-44]()
- `live-delivery/src/state.ts:147-152` [live-delivery/src/state.ts:147-152]()

---

## Atomic Persistence and Session Indexing
State serialization relies on atomic file replacement. When writing session state (`writeState`), data is first serialized into a temporary file inside the session directory (`.${STATE_FILENAME}.${process.pid}.${Timestamp}.tmp`) before an atomic `renameSync` replaces the target `release.json` [live-delivery/src/state.ts:165-172]().

Session identifiers are minted from human-readable task names using `makeSessionId`, which strips non-alphanumeric characters, enforces a maximum length, and appends a six-character cryptographic hash prefix (`sha256`) to ensure uniqueness [live-delivery/src/state.ts:51-71]().

Active sessions are mapped via an index file (`_active.json`) located at the root of `.live-delivery/` [live-delivery/src/state.ts:46-49](). Host session keys are resolved to continuous delivery session IDs using `getActiveId` [live-delivery/src/state.ts:74-82]() and updated via `setActiveId` using atomic temporary file renaming [live-delivery/src/state.ts:84-99]().

### Sources
- `live-delivery/src/state.ts:46-99` [live-delivery/src/state.ts:46-99]()
- `live-delivery/src/state.ts:137-172` [live-delivery/src/state.ts:137-172]()

### Diagram: State Initialization and Index Mapping

```mermaid
graph TD
  UserCall["\"makeSessionId()\""] -->|MintID| SessionId["\"SessionId\""]
  SessionId -->|setActiveId()| ActiveIndex["\"_active.json\""]
  ActiveIndex -->|getActiveId()| ResolvedID["\"ActiveSessionID\""]
  ResolvedID -->|sessionDir()| SessionDir["\"SessionDirectory\""]
  SessionDir -->|writeState()| ReleaseJson["\"release.json\""]
```
Sources: `live-delivery/src/state.ts:51-99` [live-delivery/src/state.ts:51-99](), `live-delivery/src/state.ts:137-172` [live-delivery/src/state.ts:137-172]()

---

## Concurrency Control and File Locking
To prevent race conditions between MCP tool executions and hook handlers, file writes are guarded by `withLock` [live-delivery/src/lock.ts:53-75](). 

The locking mechanism uses a directory creation mutex (`_write.lock`) inside the root `.live-delivery/` directory [live-delivery/src/lock.ts:54-60](). If the lock directory already exists (`EEXIST`), `recoverLock` evaluates whether the owning process is still active [live-delivery/src/lock.ts:63-64]():
1. It reads the PID stored in `pid` inside the lock directory [live-delivery/src/lock.ts:17]().
2. It tests liveness using `process.kill(pid, 0)` [live-delivery/src/lock.ts:20](). If the process does not exist (`ESRCH`), the stale lock directory is removed recursively [live-delivery/src/lock.ts:21-25]().
3. If the PID file is missing or unwritten, an `EMPTY_LOCK_GRACE_MS` (30,000 ms) grace period and inode stability checks prevent premature deletion of newly spawning processes [live-delivery/src/lock.ts:32-48]().

### Sources
- `live-delivery/src/lock.ts:1-76` [live-delivery/src/lock.ts:1-75]()

### Diagram: Lock Acquisition and Stale Recovery Flow

```mermaid
graph TD
  Start["\"withLock()\""] --> TryMkdir["\"mkdir(_write.lock)\"" ]
  TryMkdir -->|Success| WritePid["\"writeFileSync(pid)\"" ]
  WritePid --> Execute["\"fn() Critical Section\"" ]
  Execute --> Release["\"rmSync(_write.lock)\"" ]
  TryMkdir -->|EEXIST| Recover["\"recoverLock()\"" ]
  Recover --> CheckPid["\"process.kill(pid, 0)\"" ]
  CheckPid -->|Dead| ForceRemove["\"rmSync(lock)\"" ]
  ForceRemove --> TryMkdir
  CheckPid -->|Alive| Wait["\"Atomics.wait(10ms)\"" ]
  Wait --> TryMkdir
```
Sources: `live-delivery/src/lock.ts:15-75` [live-delivery/src/lock.ts:15-75]()

---

## Read Models and Serialization
The state transformation layer (`buildReadModel`) translates internal `CdReleaseState` objects into read-only API structures consumed by the workbench frontend and status reporting tools [live-delivery/src/read-model.ts:22-158]().

Key responsibilities of `buildReadModel` include:
- Generating API versioning metadata (`apiVersion: 1`) and server timestamps [live-delivery/src/read-model.ts:30-31]().
- Constructing artifact release collections, resolving missing file lists via `listVersionFiles`, and computing preview URLs and kinds (`previewKind`) [live-delivery/src/read-model.ts:36-67]().
- Calculating remaining time budgets, elapsed execution seconds, and deadline triggers [live-delivery/src/read-model.ts:93-118]().
- Exposing control capabilities based on workspace read-only status and task execution state [live-delivery/src/read-model.ts:150-156]().

Raw asset URLs are computed via `rawUrl`, incorporating access tokens and preview signatures when security restrictions are enabled [live-delivery/src/read-model.ts:8-13]().

### Sources
- `live-delivery/src/read-model.ts:1-159` [live-delivery/src/read-model.ts:1-158]()

---

## Registry and Workspace Tracking
Workspace history and run tracking are managed by `loadRegistry`, which parses and validates `registry.json` state files [live-delivery/src/registry.ts:44-76](). Using Zod validation schemas (`registrySchema`, `workspaceSchema`, `runSchema`), the loader verifies that workspace identifiers are unique, parent run references are valid, and malformed files trigger protective errors without overwriting historical records [live-delivery/src/registry.ts:5-41](), [live-delivery/src/registry.ts:56-75]().

### Sources
- `live-delivery/src/registry.ts:1-76` [live-delivery/src/registry.ts:1-76]()

---

# Page: Plans, Milestones and Timeline

# Plans, Milestones and Timeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [live-delivery/src/engine.ts](live-delivery/src/engine.ts)
- [live-delivery/src/instructions.ts](live-delivery/src/instructions.ts)
- [live-delivery/src/timeline.ts](live-delivery/src/timeline.ts)

</details>



The purpose of this page is to detail the core execution logic for timing, duration parsing, milestone sequencing, rolling plan creation, milestone revisions, and deadline computation within the Live Delivery engine. The modules `live-delivery/src/engine.ts` and `live-delivery/src/timeline.ts` manage state transitions, tracking how tasks advance through fixed or rolling milestones.

---

## 1. Timeline, Duration, and Deadline Computation

The engine handles relative time inputs and computes absolute deadlines through pure functions that accept timestamps and state objects without performing filesystem I/O [live-delivery/src/engine.ts:1-6].

* `parseDurationSec`: Converts human-readable duration strings (such as `"2m"`, `"30m"`, `"90s"`, `"1h"`, or numeric seconds) into integer seconds [live-delivery/src/engine.ts:27-48]. Unparsable inputs fall back to a default value.
* `computeNextDeadline`: Computes the absolute epoch timestamp (in milliseconds) of the next deadline given an anchor timestamp and an interval in seconds [live-delivery/src/engine.ts:51-53].
* `secondsToDeadline`: Calculates the remaining seconds until `nextDeadlineTs`, returning negative values if the deadline is overdue [live-delivery/src/engine.ts:56-58].
* `humanizeDuration`: Formats duration seconds into compact strings like `"22m"`, `"90s"`, or `"1h4m"` [live-delivery/src/engine.ts:120-134].

```mermaid
graph TD
    subgraph Natural Language Space
        A["HumanDurationString"]
        B["AnchorTimestamp"]
    end
    subgraph Code Entity Space
        A --> C["parseDurationSec()"]
        B --> D["computeNextDeadline()"]
        C --> D
        D --> E["CdReleaseState.nextDeadlineTs"]
        E --> F["secondsToDeadline()"]
    end
```
Sources: [live-delivery/src/engine.ts:27-58]()

---

## 2. Milestone Normalization and Pending Filter

Milestones are structured objects containing identifiers, scopes, acceptance criteria, and target timestamps [live-delivery/src/timeline.ts:17-32].

* `durationSeconds`: Validates and parses duration inputs, throwing an error if the value falls outside safe bounds (1 second to 7 days) [live-delivery/src/timeline.ts:11-16].
* `normalizeMilestones`: Maps raw milestone inputs, verifies unique identifier constraints, calculates absolute target timestamps (`targetTs`), and sorts them chronologically [live-delivery/src/timeline.ts:17-32].
* `pendingMilestones`: Filters out milestones that already have an associated publication in `state.publishes` [live-delivery/src/timeline.ts:36-40].
* `numberedMilestones`: Associates pending and historical milestones with sequential artifact versions [live-delivery/src/timeline.ts:42-50].

```mermaid
graph TD
    subgraph Natural Language Space
        N1["RawMilestoneInputList"]
    end
    subgraph Code Entity Space
        N1 --> M1["durationSeconds()"]
        M1 --> M2["normalizeMilestones()"]
        M2 --> M3["pendingMilestones()"]
        M3 --> M4["numberedMilestones()"]
        M4 --> M5["CdMilestone[]"]
    end
```
Sources: [live-delivery/src/timeline.ts:11-50]()

---

## 3. Rolling Plans and Incremental Revisions

Rolling plan mode allows agents to extend tasks dynamically by adding new milestones after delivering prior ones.

* `planRevision`: Computes the active plan revision counter based on state metadata [live-delivery/src/timeline.ts:33-35].
* `appendNextMilestone`: Validates that the task is in `rolling` mode, that prior deliverables are completed, and that the new milestone falls within the authorized time budget. It increments `planRevision` and registers the update [live-delivery/src/timeline.ts:52-106].
* `updatePlan`: Modifies estimates (`estimatedTs`), reasons, scope, and titles for un-delivered milestones, validating that updates do not exceed total budget limits [live-delivery/src/timeline.ts:117-152].
* `syncPlanDeadline`: Updates `nextDeadlineTs` to align with the earliest pending milestone's target time [live-delivery/src/timeline.ts:108-116].

```mermaid
graph TD
    subgraph Natural Language Space
        R1["NextMilestoneProposal"]
        R2["PlanUpdateList"]
    end
    subgraph Code Entity Space
        R1 --> P1["appendNextMilestone()"]
        R2 --> P2["updatePlan()"]
        P1 --> P3["syncPlanDeadline()"]
        P2 --> P3
        P3 --> P4["CdReleaseState"]
    end
```
Sources: [live-delivery/src/timeline.ts:33-152]()

---

## 4. Status Line Construction and Action Guidance

The engine translates internal timeline and budget state into concise text summaries and next-step instructions.

* `buildStatusLine`: Inspects pending milestones, overdue states, budget consumption, and publication history to generate a human-readable status string [live-delivery/src/engine.ts:137-164].
* `nextStep`: Evaluates the current task state (finished, wrap-up requested, plan needed, pending milestone execution, or rolling plan continuation) and returns structured protocol guidance for the agent [live-delivery/src/instructions.ts:6-37].

Sources: [live-delivery/src/engine.ts:137-164](), [live-delivery/src/instructions.ts:6-37]()

---

# Page: Budget and Work-Floor Policy

# Budget and Work-Floor Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [live-delivery/src/activity.ts](live-delivery/src/activity.ts)
- [live-delivery/src/budget.ts](live-delivery/src/budget.ts)
- [live-delivery/src/policy.ts](live-delivery/src/policy.ts)
- [live-delivery/src/usage.ts](live-delivery/src/usage.ts)

</details>



## Purpose and Scope
This page details the runtime enforcement of time limits, completion criteria, and token usage accounting within the Qwen-Live-Delivery-Plugin engine. The core components covered include natural language budget parsing (`live-delivery/src/budget.ts`), policy enforcement and keep-working decisions (`live-delivery/src/policy.ts`), and incremental usage accounting from agent execution transcripts (`live-delivery/src/usage.ts`).

---

## Time Budget Parsing

The budget subsystem parses user prompts or configuration texts to extract explicit execution time limits. The primary function `requestedBudget(text)` scans input strings using regex heuristics to recognize duration specifiers in both English and Chinese.

```typescript
export function requestedBudget(text: string): number | undefined
```
*Defined at [live-delivery/src/budget.ts:2-41]().*

### Parsing Mechanics
1. **Duration Regex Construction**: Combines numeric multipliers with time units (`秒`/`s`, `分钟`/`m`, `小时`/`h`, `天`/`d`).
2. **Context Patterns**: Matches phrases such as `总执行时间`, `时间预算`, `time budget`, or completion instructions like `finish in X hours`.
3. **Boundary Validation**: Converts matched durations into seconds and enforces valid operational bounds:
   - Minimum bound: `30` seconds.
   - Maximum bound: `604800` seconds (7 days).

```
Diagram: Natural Language Space to Code Entity Space — Budget Extraction
```
```mermaid
graph TD
    subgraph "Natural Language Space"
    NL1["User Prompt: 'Please complete this task in 2 hours'"]
    NL2["Config Text: '时间预算为 30分钟'"]
    end

    subgraph "Code Entity Space"
    B["requestedBudget(text)"]
    U["Unit Multiplier Map (s=1, m=60, h=3600)"]
    R["Return Seconds (7200 or 1800)"]
    end

    NL1 --> B
    NL2 --> B
    B --> U
    U --> R
```
> Sources: `[live-delivery/src/budget.ts:1-41]()`

---

## Keep-Working Decisions and Policy Evaluation

Once a session is underway, the delivery engine decides whether to block task termination or allow the agent to wrap up based on progress and remaining budgets. This is orchestrated by `keepWorkingDecision`.

```typescript
export function keepWorkingDecision(
  cfg: CdConfig,
  now = Date.now(),
): { block: boolean; reason?: string }
```
*Defined at [live-delivery/src/policy.ts:6-38]().*

### Decision Logic Flow
The function inspects the active state via `currentState(cfg)` and applies the following precedence rules:
1. **Halt Conditions**: If state is absent, marked as `done` or `paused`, if the time budget is exhausted (`isBudgetExhausted`), or if a `stopRequest` is active, it returns `{ block: false }`.
2. **Rolling Plan Evaluation**: If `planMode === 'rolling'` and there are no remaining milestones, it prompts the agent for the next step.
3. **Work-Floor Enforcement**: If remaining milestones are empty, it checks whether minimum working time and release counts are met (`meetsWorkFloor`). If not met, it blocks completion and requests further deliverables.

```
Diagram: Natural Language Space to Code Entity Space — Policy Check
```
```mermaid
graph TD
    subgraph "Execution Context Space"
    S["currentState(cfg)"]
    B["isBudgetExhausted(state, now)"]
    W["meetsWorkFloor(state, cfg.minWorkingSec, cfg.minReleases, now)"]
    end

    subgraph "Code Entity Space"
    K["keepWorkingDecision(cfg, now)"]
    N["nextStep(state, now).message"]
    end

    S --> K
    K --> B
    B -- "Not Exhausted" --> W
    W -- "Below Floor" --> N
    N --> K
```
> Sources: `[live-delivery/src/policy.ts:1-38](), [live-delivery/src/engine.ts:1-3]()`

---

## Usage Accounting and Transcript Metering

Token consumption is monitored asynchronously from agent transcripts to maintain a running tally of input, output, and cache usage without interrupting delivery logic.

```typescript
export function updateUsageFromTranscript(cfg: CdConfig, transcriptPath: string | undefined): void
```
*Defined at [live-delivery/src/usage.ts:31-102]().*

### Accounting Data Structure
The usage ledger stores cumulative counters for distinct token categories:
- `input`: Standard prompt tokens.
- `output`: Generated response tokens.
- `cacheRead`: Cached input tokens utilized.
- `cacheCreate`: Cache creation write tokens.

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `input` | `number` | Processed non-cached input tokens. |
| `output` | `number` | Generated completion tokens. |
| `cacheRead` | `number` | Tokens read from prompt cache. |
| `cacheCreate` | `number` | Tokens written to prompt cache. |
| `scanOffset` | `number` | Byte offset of last processed transcript line. |

### Processing Flow
1. **Incremental Scanning**: Reads only new bytes appended to the transcript file since the last `scanOffset` `[live-delivery/src/usage.ts:38-46]()`.
2. **Harness-Specific Parsing**:
   - **Codex Harness**: Parses `token_count` event payloads, computing deltas from cumulative records `[live-delivery/src/usage.ts:54-73]()`.
   - **Claude Harness**: Tracks assistant message IDs and updates peak observed usage blocks `[live-delivery/src/usage.ts:74-89]().`
3. **Persistence**: Writes updated metrics safely using atomic JSON operations `[live-delivery/src/usage.ts:96]()`.

> Sources: `[live-delivery/src/usage.ts:1-102]()`

---

# Page: Publication and Version Snapshots

# Publication and Version Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [live-delivery/src/listing.ts](live-delivery/src/listing.ts)
- [live-delivery/src/markdown.ts](live-delivery/src/markdown.ts)
- [live-delivery/src/publication.ts](live-delivery/src/publication.ts)
- [live-delivery/src/viewer.ts](live-delivery/src/viewer.ts)
- [live-delivery/src/zip.ts](live-delivery/src/zip.ts)

</details>



## Purpose and Scope
This page details the implementation of publication staging, artifact validation, file listings, in-memory ZIP packaging, and read-only viewer rendering within the Qwen-Live-Delivery-Plugin. It covers how deliverable files are resolved, scrubbed for security risks, assembled into atomic version snapshots under `.live-delivery`, archived via the STORED ZIP format, and visualized through the markdown and viewer subsystems.

---

## 1. Path Resolution and Security Scrubbing

When an agent invokes publishing mechanisms, candidate paths must be strictly validated to prevent directory traversal attacks and the exposure of sensitive credentials or runtime state.

The function `resolvePublishedPath()` [live-delivery/src/publication.ts:46-60]() checks input paths against realpath boundaries, ensuring they do not contain null bytes (`\0`), traversal segments (`..`), or resolve outside the workspace root. Concurrently, `privatePath()` [live-delivery/src/publication.ts:33-42]() inspects path components against a blocklist of private directories and file patterns (`.git`, `.codex`, `.env`, private keys, certificates, and credential stores).

```mermaid
graph TD
  A["InputPath"] --> B["resolvePublishedPath"]
  B --> C["InsideWorkspace?"]
  C -->|No| D["ReturnNull"]
  C -->|Yes| E["privatePath"]
  E -->|Matched| F["RejectAsPrivate"]
  E -->|Clean| G["AcceptedPath"]

  sub-graph "Code Entities"
    B:::code
    E:::code
  end

  classDef code font-family:monospace;
```
*Sources: [live-delivery/src/publication.ts:33-60]()*

---

## 2. Staging and All-or-Nothing Snapshots

Publication is implemented as an atomic all-or-nothing operation via `preparePublication()` [live-delivery/src/publication.ts:77-199](). No state or version counters are modified until files are fully validated, copied to a candidate directory, and verified against concurrent modifications.

```mermaid
graph TD
  A["preparePublication"] --> B["walk"]
  B --> C["lstatSync & SymbolLink Check"]
  C --> D["Size & Count Limits Check"]
  D --> E["Create Candidate Dir .candidate-{version}-{uuid}"]
  E --> F["copyFileSync & fileHash"]
  F --> G["Verify mtime/ctime/ino Stability"]
  G --> H["Commit / Atomic Rename"]

  sub-graph "Code Entities"
    A:::code
    B:::code
    F:::code
  end

  classDef code font-family:monospace;
```
*Sources: [live-delivery/src/publication.ts:77-199]()*

Key constraints and validation steps inside `preparePublication()`:
- **Depth and Links:** Maximum nesting depth is capped at `32` levels [live-delivery/src/publication.ts:98](). Symbolic links are explicitly rejected (`isSymbolicLink()`) to force publishing real files [live-delivery/src/publication.ts:100-101]().
- **Resource Limits:** Publications are bounded to a maximum of `20,000` files or `2 GiB` total size [live-delivery/src/publication.ts:109-112]().
- **Integrity Verification:** Files are hashed using SHA-256 via `fileHash()` [live-delivery/src/publication.ts:62-74]() utilizing a `128 KB` buffer allocation [live-delivery/src/publication.ts:65](). After copying to the candidate folder, file metadata (`mtimeMs`, `ctimeMs`, `ino`, and `size`) is re-checked to ensure files did not change mid-write [live-delivery/src/publication.ts:180-189]().

Sources: [live-delivery/src/publication.ts:62-199]()

---

## 3. File Listings, Echo Limits and Suggestions

Before committing or reporting published outputs, the engine formats summaries of deliverables using `fileListing()` [live-delivery/src/listing.ts:18-45](). 

- **Echo Bounds:** To prevent tool response bloat, file lists are truncated to a maximum of `MAX_ECHOED_FILES` (`25`) entries [live-delivery/src/listing.ts:5, 26-31]().
- **Size Formatting:** `bytesLabel()` [live-delivery/src/listing.ts:8-12]() formats byte counts into human-readable strings (B, KB, MB).
- **Fuzzy Suggestions:** When a user or agent specifies a path that cannot be resolved directly, `suggestRelative()` [live-delivery/src/listing.ts:53-91]() performs a bounded breadth-first search (up to depth `3` and `400` directories) to locate matching basenames while skipping ignored folders (`.git`, `node_modules`, `documents`, `state root`) [live-delivery/src/listing.ts:63-88]().

```mermaid
graph TD
  A["fileListing"] --> B["collectFileEntries"]
  B --> C["Separate Present and Missing"]
  C --> D["bytesLabel Formatting"]
  D --> E["Truncate to MAX_ECHOED_FILES"]
  E --> F["Return Formatted Text & Stats"]

  sub-graph "Code Entities"
    A:::code
    B:::code
    D:::code
  end

  classDef code font-family:monospace;
```
*Sources: [live-delivery/src/listing.ts:1-91]()*

---

## 4. In-Memory ZIP Packaging

Deliverable versions can be packaged into ZIP archives for download or transport. The `buildStoredZip()` function [live-delivery/src/zip.ts:50-116]() constructs uncompressed ZIP archives using the `STORED` method with UTF-8 filename flags (`0x0800`) [live-delivery/src/zip.ts:65]().

```mermaid
graph TD
  A["buildStoredZip"] --> B["dosDateTime"]
  A --> C["crc32 Computation"]
  B --> D["Local File Header"]
  C --> D
  D --> E["Central Directory Header"]
  E --> F["End of Central Directory Record"]
  F --> G["Buffer.concat Return"]

  sub-graph "Code Entities"
    A:::code
    B:::code
    C:::code
  end

  classDef code font-family:monospace;
```
*Sources: [live-delivery/src/zip.ts:29-116]()*

- **CRC-32 Calculation:** Table-driven IEEE 802.3 CRC calculation is handled by `crc32()` [live-delivery/src/zip.ts:17-35]().
- **DOS DateTime:** Timestamps are converted into 16-bit DOS date and time fields by `dosDateTime()` [live-delivery/src/zip.ts:38-44]().
- **Archive Naming:** `archiveName()` [live-delivery/src/zip.ts:118-127]() creates deterministic archive identifiers by slugifying labels, truncating to 40 characters, and appending a 6-character SHA-256 hash prefix [live-delivery/src/zip.ts:120-126]().

Sources: [live-delivery/src/zip.ts:29-127]()*

---

## 5. Markdown Rendering and Viewer Replay

Published text and documentation deliverables are rendered using a lightweight, dependency-free Markdown-to-HTML parser (`renderMarkdown()`) [live-delivery/src/markdown.ts:71-178](). 

- **Security Filtering:** All source text is passed through `escapeHtml()` [live-delivery/src/markdown.ts:18-25]() to neutralize raw HTML injection. Link URLs are scrubbed via `safeHref()` [live-delivery/src/markdown.ts:28-38]() to permit only `http`, `https`, `mailto`, or relative paths, preventing `javascript:` URI injections [live-delivery/src/markdown.ts:9-11]().
- **Read-Only Viewer:** After the native CLI execution exits, historical sessions can be replayed using the viewer script (`live-delivery/src/viewer.ts`) [live-delivery/src/viewer.ts:1-47](). It spins up an HTTP delivery server instance via `createDeliveryServer()` [live-delivery/src/viewer.ts:42]() in read-only mode (`readOnly: true`) [live-delivery/src/viewer.ts:40]() without loading model definitions, configurations, or credentials.

```mermaid
graph TD
  A["viewer.ts CLI Arguments"] --> B["readState"]
  B --> C["Build Read-Only CdConfig"]
  C --> D["createDeliveryServer"]
  D --> E["server.listen"]
  E --> F["Serve Read-Only Delivery Record"]

  sub-graph "Code Entities"
    B:::code
    D:::code
  end

  classDef code font-family:monospace;
```
*Sources: [live-delivery/src/markdown.ts:1-178]*, [live-delivery/src/viewer.ts:1-47]()*

---

# Page: MCP Server and Agent Integration

# MCP Server and Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [live-delivery/src/server.ts](live-delivery/src/server.ts)
- [live-delivery/src/tools.ts](live-delivery/src/tools.ts)

</details>



The Model Context Protocol (MCP) server integration provides the core communication and tool surface that enables long-horizon Codex agents to interact with the continuous delivery runtime. Powered by the `@modelcontextprotocol/sdk` [live-delivery/src/server.ts:1-2] and structured via Zod schemas [live-delivery/src/tools.ts:1-95], the MCP server handles runtime session binding, tool registration, and background state ticks [live-delivery/src/server.ts:14-124].

```mermaid
graph TD
    subgraph "Natural Language & Agent Space"
        AgentPrompt["Agent Prompt / $ld:go"] --> MCPClient["MCP Client / Codex Host"]
    end
    subgraph "Code Entity Space"
        MCPClient --> StdioTransport["StdioServerTransport (live-delivery/src/server.ts)"]
        StdioTransport --> McpServerInstance["McpServer 'live-delivery' (live-delivery/src/server.ts)"]
        McpServerInstance --> InitializeRuntime["initializeRuntime() (live-delivery/src/server.ts)"]
        InitializeRuntime --> ToolSchemas["TOOL_SCHEMAS (live-delivery/src/tools.ts)"]
    end
    
    style McpServerInstance fill:#fff,stroke:#333,stroke-width:2px
    style ToolSchemas fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [live-delivery/src/server.ts:1-150](), [live-delivery/src/tools.ts:1-95]()*

---

## Tool Execution Architecture

When an agent invokes a delivery tool, the MCP server maps the incoming payload through `callTool` [live-delivery/src/server.ts:102], validating inputs against strict Zod definitions [live-delivery/src/tools.ts:37-95] before dispatching execution to the core state machine.

```mermaid
graph TD
    subgraph "Agent Command Space"
        ToolInvocation["MCP Tool Request (ld_begin, ld_publish, ld_status, ld_done)"]
    end
    subgraph "Code Entity Space"
        ToolInvocation --> CallToolFunc["callTool(cfg, name, raw) (live-delivery/src/tools.ts)"]
        CallToolFunc --> ZodParse["TOOL_SCHEMAS[name].parse(raw) (live-delivery/src/tools.ts)"]
        ZodParse --> CoreDispatch{"Tool Name Match"}
        CoreDispatch -->|ld_begin| BeginCd["beginCd() (live-delivery/src/core.js)"]
        CoreDispatch -->|ld_publish| PublishVer["publishVersion() (live-delivery/src/core.js)"]
        CoreDispatch -->|ld_status| RepActivity["reportActivity() (live-delivery/src/controls.js)"]
        CoreDispatch -->|ld_done| MarkDone["markDone() (live-delivery/src/core.js)"]
    end

    style CallToolFunc fill:#fff,stroke:#333,stroke-width:2px
    style CoreDispatch fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [live-delivery/src/server.ts:86-113](), [live-delivery/src/tools.ts:37-177]()*

---

## 3.1 MCP Tools (`ld_begin`, `ld_publish`, `ld_status`, `ld_done`)

The tool surface exposes four primary methods for orchestrating delivery sessions. Each tool validates parameters using strict Zod schemas (`TOOL_SCHEMAS`) to guarantee proper types for tasks, milestones, file paths, and feedback IDs [live-delivery/src/tools.ts:37-95].

For details on Zod schemas, argument payloads, validation error handling (such as `no_files_resolved` fallback suggestions), and structured responses, see [MCP Tools (ld_begin, ld_publish, ld_status, ld_done)](#3.1).

*Sources: [live-delivery/src/tools.ts:37-177]()*

---

## 3.2 Prompts, Skills and Tool Descriptions

Codex agents are primed for continuous delivery operations via specialized skill definitions and prompt contracts. The `$ld:go` skill script (`SKILL.md`), paired with `tool-descriptions.json`, provides clear operational guidelines for agents entering a live delivery session. 

For details on SKILL.md layout, generated prompt modules (`prompts.generated.ts`), and automated prompt contract test suites, see [Prompts, Skills and Tool Descriptions](#3.2).

*Sources: [live-delivery/src/tools.ts:14]()*

---

## 3.3 Lifecycle Hooks

Lifecycle hooks (`hook.ts`) bridge the gap between Codex host events (such as `SessionStart`, `UserPromptSubmit`, and agent `Stop` signals) and the live-delivery server runtime. They ensure proper session binding, handle user feedback injection, and manage hook trust controls.

For details on hook execution, prior context handoff, and event listener bindings, see [Lifecycle Hooks](#3.3).

*Sources: [live-delivery/src/server.ts:23-32]() *

---

# Page: MCP Tools (ld_begin, ld_publish, ld_status, ld_done)

# MCP Tools (ld_begin, ld_publish, ld_status, ld_done)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [live-delivery/dist/server.mjs](live-delivery/dist/server.mjs)
- [live-delivery/src/server.ts](live-delivery/src/server.ts)
- [live-delivery/src/tools.ts](live-delivery/src/tools.ts)

</details>



This page details the Model Context Protocol (MCP) tool surface exposed by the Qwen Live Delivery plugin to Codex agents [live-delivery/src/server.ts:86-113](). It covers the runtime Zod input validation schemas, arguments, execution logic, error handoffs, and structured responses for each of the four core delivery tools: `ld_begin`, `ld_publish`, `ld_status`, and `ld_done` [live-delivery/src/tools.ts:37-95]().

Sources: [live-delivery/src/server.ts:86-113](), [live-delivery/src/tools.ts:37-95]()

---

## 1. Tool Surface and Zod Schema Architecture

The MCP server initializes an `McpServer` instance and dynamically registers all tools defined in `TOOL_SCHEMAS` [live-delivery/src/server.ts:16](), [live-delivery/src/server.ts:86-113](). Every incoming tool invocation passes through Zod validation based on the strict object schemas defined in `live-delivery/src/tools.ts` [live-delivery/src/tools.ts:118]().

### Natural Language to Code Entity Mapping

The following diagram bridges the natural language conceptual space of agent tool commands to the underlying TypeScript code entities in the MCP server.

```mermaid
graph TD
    title["Natural Language to Code Entity Mapping"]
    Agent[""Codex Agent Tool Request""] -->|Calls MCP Tool| Server[""McpServer instance (server.ts)""]
    Server -->|Registers Tool| ToolSchema[""TOOL_SCHEMAS (tools.ts)""]
    ToolSchema -->|Validates Input| Zod[""z.object().strict()""]
    Zod -->|Dispatches Call| Dispatcher[""callTool() function (tools.ts)""]
    
    Dispatcher -->|"ld_begin"| BeginFn[""beginCd() (core.js)""]
    Dispatcher -->|"ld_publish"| PubFn[""publishVersion() (core.js)""]
    Dispatcher -->|"ld_status"| StatFn[""reportActivity() (controls.js)""]
    Dispatcher -->|"ld_done"| DoneFn[""markDone() (core.js)""]
```
Sources: [live-delivery/src/server.ts:86-113](), [live-delivery/src/tools.ts:37-95](), [live-delivery/src/tools.ts:115-150]()

---

## 2. `ld_begin` Schema and Execution

`ld_begin` initializes a new Live Delivery session, setting up initial tasks, milestones, plan revisions, and time budgets [live-delivery/src/tools.ts:38-66]().

### Schema Specification
- `task`: Required string (length 1 to 30,000 characters) [live-delivery/src/tools.ts:40]().
- `title`: Optional string (max 120 characters) [live-delivery/src/tools.ts:41]().
- `milestones`: Optional array of milestone objects (up to 24 items) [live-delivery/src/tools.ts:42](). Each milestone requires an `id` (alphanumeric/hyphen/underscore, 1-64 chars), `title`, `scope`, `acceptance` criteria array, and `target_after` [live-delivery/src/tools.ts:19-27]().
- `next_milestone`: Optional single milestone object [live-delivery/src/tools.ts:43]().
- `revise_milestone`: Optional milestone extension including `reason` and `feedback_ids` [live-delivery/src/tools.ts:44-49]().
- `plan_revision`: Optional positive integer version counter [live-delivery/src/tools.ts:50]().
- `estimates`: Optional array of estimate update objects [live-delivery/src/tools.ts:51-63]().
- `time_budget`: Optional human-readable duration string parsed via `durationSeconds()` [live-delivery/src/tools.ts:64](), [live-delivery/src/tools.ts:125]().

### Execution & Response
When invoked, `callTool` parses the input and delegates to `beginCd()` [live-delivery/src/tools.ts:118](), [live-delivery/src/tools.ts:120-128](). If successful, it returns a formatted text summary containing the session name, next artifact version (`nextArtifactVersion`), and status report, alongside structured state details [live-delivery/src/tools.ts:130-133]().

Sources: [live-delivery/src/tools.ts:19-66](), [live-delivery/src/tools.ts:118-133]()

---

## 3. `ld_publish` Schema and Execution

`ld_publish` stages modified files, records build/test checks, updates rolling plans, and creates a version snapshot [live-delivery/src/tools.ts:67-92]().

### Schema Specification
- `paths`: Required non-empty array of strings representing file paths relative to the workspace root [live-delivery/src/tools.ts:69]().
- `note`: Optional publication note string [live-delivery/src/tools.ts:70]().
- `confidence`: Optional enum (`'rough'`, `'draft'`, `'solid'`) [live-delivery/src/tools.ts:71]().
- `weakest`, `next_focus`: Optional strings describing risk areas and next steps [live-delivery/src/tools.ts:72-73]().
- `preview_entry`: Optional string pointing to the entrypoint file for web previews [live-delivery/src/tools.ts:74]().
- `milestone_id`, `plan_revision`: Optional alignment fields [live-delivery/src/tools.ts:75-76]().
- `checks`: Optional array of check result objects (`label`, `result`: `'passed'` | `'failed'` | `'not_run'`, optional `evidence`) [live-delivery/src/tools.ts:77-88]().
- `plan_update`: Optional array of plan updates [live-delivery/src/tools.ts:89]().
- `feedback_ids`: Optional array of feedback reference strings [live-delivery/src/tools.ts:90]().

### File Resolution and Error Handling
If `publishVersion()` returns an error indicating `no_files_resolved`, `callTool` intercepts the failure, computes path suggestions using `suggestRelative()`, and formats a diagnostic response explaining that no version was consumed [live-delivery/src/tools.ts:152-175]().

Sources: [live-delivery/src/tools.ts:67-92](), [live-delivery/src/tools.ts:152-175]()

---

## 4. `ld_status` and `ld_done` Details

### `ld_status`
- **Schema**: Accepts an optional `activity` string (trimmed, 1 to 160 characters) [live-delivery/src/tools.ts:93]().
- **Execution**: If `activity` is provided, it records the activity via `reportActivity()` [live-delivery/src/tools.ts:139](). It returns the current session status report generated by `statusReport(cfg)` [live-delivery/src/tools.ts:140]().

### `ld_done`
- **Schema**: Accepts a required `summary` string [live-delivery/src/tools.ts:94]().
- **Execution**: Calls `markDone(cfg, p.summary)` [live-delivery/src/tools.ts:143](). On success, it returns the final published version and session wrap-up details [live-delivery/src/tools.ts:144-148]().

Sources: [live-delivery/src/tools.ts:93-94](), [live-delivery/src/tools.ts:138-150]()

---

## 5. Tool Call Data Flow Architecture

The following sequence and data flow diagram details how tool inputs flow from MCP registration through Zod validation, core execution, and result formatting.

```mermaid
graph TD
    title["Tool Execution and Data Flow"]
    Request[""Raw MCP Tool Input""] -->|Passed to| Reg[""McpServer handler (server.ts)""]
    Reg -->|Async Call| Init[""initializeRuntime() (server.ts)""]
    Init -->|Returns CdConfig| Call[""callTool(cfg, name, raw) (tools.ts)""]
    
    Call -->|Parse with Zod| Validate[""TOOL_SCHEMAS[name].parse() (tools.ts)""]
    Validate -->|Switch on Tool Name| SwitchLogic[""Tool Dispatcher""]
    
    SwitchLogic -->|ld_begin| Begin[""beginCd() (core.js)""]
    SwitchLogic -->|ld_publish| Publish[""publishVersion() (core.js)""]
    SwitchLogic -->|ld_status| Status[""reportActivity() (controls.js)""]
    SwitchLogic -->|ld_done| Done[""markDone() (core.js)""]
    
    Begin --> Format[""toolResult() (tools.ts)""]
    Publish --> Format
    Status --> Format
    Done --> Format
    
    Format -->|Adds Footer & Next Action| Output[""Structured MCP Tool Response""]
```
Sources: [live-delivery/src/server.ts:99-112](), [live-delivery/src/tools.ts:98-114](), [live-delivery/src/tools.ts:115-150]()

---

# Page: Prompts, Skills and Tool Descriptions

# Prompts, Skills and Tool Descriptions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [live-delivery/skills/go/SKILL.md](live-delivery/skills/go/SKILL.md)
- [live-delivery/src/prompts.generated.ts](live-delivery/src/prompts.generated.ts)
- [live-delivery/src/prompts/tool-descriptions.json](live-delivery/src/prompts/tool-descriptions.json)
- [live-delivery/test/prompt-contract.test.mjs](live-delivery/test/prompt-contract.test.mjs)

</details>



This leaf page details the prompt engineering, agent skills, tool descriptions, and prompt contract verification mechanisms that govern agent interactions within the `Qwen-Live-Delivery-Plugin`. It bridges human-readable natural language directives (such as the `$ld:go` skill and tool manuals) with code-level data structures, prompt generation modules, and test harnesses (`live-delivery/skills/go/SKILL.md`, `live-delivery/src/prompts/tool-descriptions.json`, `live-delivery/src/prompts.generated.ts`, and `live-delivery/test/prompt-contract.test.mjs`).

---

## 1. The `$ld:go` Skill Definition

The core agent capability is defined via the `$ld:go` skill, whose frontmatter specifies its name and invocation description [live-delivery/skills/go/SKILL.md:1-4]. The skill instructs Codex agents to deliver file-based work through version snapshots, rolling next-version planning, preview entries, and a local browser workbench [live-delivery/skills/go/SKILL.md:3].

### Delivery Decisions and Operational Rules
The skill mandates specific behavioral heuristics for agents executing live delivery tasks:
- **First usable result**: Agents must choose the smallest coherent artifact serving the user's core purpose rather than postponing delivery until the entire task is finished [live-delivery/skills/go/SKILL.md:12].
- **Next commitment**: Agents plan subsequent useful results with concrete user benefits, scopes, observable acceptance criteria, and feasible delivery intervals [live-delivery/skills/go/SKILL.md:13].
- **Publish when ready**: Once a result is usable and checked, agents invoke `ld_publish` without waiting for unrelated milestones [live-delivery/skills/go/SKILL.md:14].
- **Replan from evidence**: Subsequent improvements are selected based on user benefit, effort, dependencies, and uncertainty rather than rigid pre-fixed counts [live-delivery/skills/go/SKILL.md:15].
- **Keep a usable fallback**: Published snapshots are preserved while developing and checking subsequent candidates [live-delivery/skills/go/SKILL.md:16].

Sources: `live-delivery/skills/go/SKILL.md:1-47` [live-delivery/skills/go/SKILL.md:1-47]()

---

## 2. Tool Descriptions and Generated Prompts Module

To ensure consistency between agent-visible tool interfaces and backend expectations, tool descriptions are maintained in a centralized JSON dictionary and compiled into a TypeScript module.

### Tool Description Catalog (`tool-descriptions.json`)
The source-of-truth JSON file [live-delivery/src/prompts/tool-descriptions.json:1-6] defines the semantics of the four primary MCP delivery tools:
- `ld_begin`: Initiates or attaches to a rolling delivery task, manages milestones, time budgets, estimates, and feedback-driven revisions [live-delivery/src/prompts/tool-descriptions.json:2].
- `ld_publish`: Publishes version snapshots with paths, milestone associations, plan revisions, preview entries, and truthful acceptance checks [live-delivery/src/prompts/tool-descriptions.json:3].
- `ld_status`: Reads the effective plan, targets, remaining budget, and stop states, optionally accepting a brief activity description [live-delivery/src/prompts/tool-descriptions.json:4].
- `ld_done`: Finalizes rolling tasks upon user wrap-up or budget exhaustion, ensuring candidate verification before termination [live-delivery/src/prompts/tool-descriptions.json:5].

### Generated Prompts Module (`prompts.generated.ts`)
The build system compiles `tool-descriptions.json` into `prompts.generated.ts`, exporting the `TOOL_DESCRIPTIONS` constant object consumed across the runtime engine [live-delivery/src/prompts.generated.ts:1-8].

```mermaid
graph TD
    subgraph Natural Language Space
        SKILL["SKILL.md ($ld:go)"]
        DESC["tool-descriptions.json"]
    end

    subgraph Code Entity Space
        GEN["prompts.generated.ts (TOOL_DESCRIPTIONS)"]
        SCHEMAS["tools.ts (TOOL_SCHEMAS)"]
        RUNTIME["core.ts (beginCd / publishVersion)"]
    end

    SKILL -->|"informs agent workflow"| RUNTIME
    DESC -->|"compiled into"| GEN
    GEN -->|"validated by"| SCHEMAS
    SCHEMAS -->|"enforces contract in"| RUNTIME

    classDef default stroke:#333,fill:#fff;
```
*Figure 3.2.1: Transition from natural language skill definitions and tool description files into runtime TypeScript structures.*

Sources: 
- `live-delivery/src/prompts/tool-descriptions.json:1-6` [live-delivery/src/prompts/tool-descriptions.json:1-6]()
- `live-delivery/src/prompts.generated.ts:1-8` [live-delivery/src/prompts.generated.ts:1-7]()

---

## 3. Prompt Contract and Validation Tests

The integrity of the prompt contract, forecast revisions, milestone updates, and schema validation rules is rigorously tested via the Node.js test runner in `prompt-contract.test.mjs` [live-delivery/test/prompt-contract.test.mjs:1-112].

### Key Test Scenarios
1. **Independent Forecast Changes**: Validates that calling `beginCd` or `ld_begin` with `estimates` updates target timing (e.g., `estimated_after`) independently of artifact history, while preserving acceptance criteria, task objectives, and incrementing `planRevision` [live-delivery/test/prompt-contract.test.mjs:40-59].
2. **Stale Edit Rejection**: Verifies that mutations referencing outdated `plan_revision` numbers are rejected by the engine to prevent race conditions [live-delivery/test/prompt-contract.test.mjs:75-83].
3. **Immutability of Delivered History**: Ensures that estimate updates or plan revisions cannot alter already-published versions or bypass wrap-up conditions [live-delivery/test/prompt-contract.test.mjs:114-136].
4. **Schema Enforcement**: Uses `TOOL_SCHEMAS.ld_begin.safeParse(...)` to check that invalid payloads (such as weakened acceptance criteria inside estimates) are caught at the Zod validation boundary [live-delivery/test/prompt-contract.test.mjs:104-111].

```mermaid
sequenceDiagram
    participant Test as prompt-contract.test.mjs
    participant Core as core.ts (beginCd / publishVersion)
    participant ToolSchema as tools.ts (TOOL_SCHEMAS)
    participant State as .live-delivery State Store

    Test->>Core: beginCd(cfg, "Full objective", milestones)
    Core->>State: Initialize task & revision 1
    Test->>Tool: callTool(cfg, "ld_begin", {plan_revision: 1, estimates: [...]})
    ToolSchema->>ToolSchema: safeParse(payload)
    ToolSchema-->>Core: Validated structure
    Core->>State: Increment planRevision to 2
    Core-->>Test: Return structuredContent {ok: true, next_action}
    Test->>Core: publishVersion(cfg, {plan_revision: 2, ...})
    Core->>State: Verify revision matches current state
    State-->>Test: Version published successfully
```
*Figure 3.2.2: Sequence flow of prompt contract validation and state mutation testing in the test harness.*

Sources: `live-delivery/test/prompt-contract.test.mjs:1-112` [live-delivery/test/prompt-contract.test.mjs:1-112]()

---

# Page: Lifecycle Hooks

# Lifecycle Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [live-delivery/dist/hook.mjs](live-delivery/dist/hook.mjs)
- [live-delivery/src/controls.ts](live-delivery/src/controls.ts)
- [live-delivery/src/feedback-handoff.ts](live-delivery/src/feedback-handoff.ts)
- [live-delivery/src/hook-trust.ts](live-delivery/src/hook-trust.ts)
- [live-delivery/src/hook.ts](live-delivery/src/hook.ts)
- [live-delivery/src/prior-context.ts](live-delivery/src/prior-context.ts)

</details>



## Purpose and Scope

The lifecycle hooks module serves as the interception and event-handling gateway between the Codex runtime and the Live Delivery harness. It processes standard input (JSON payloads emitted by Codex during execution events), manages state synchronization, enforces delivery rules, coordinates feedback handoffs during task interruptions, and maintains cryptographic trust over installed hook scripts. 

The core implementations reside across `live-delivery/src/hook.ts`, `live-delivery/src/hook-trust.ts`, `live-delivery/src/feedback-handoff.ts`, `live-delivery/src/prior-context.ts`, and core control logic in `live-delivery/src/controls.ts`.

Sources: `[live-delivery/src/hook.ts:1-139]`, `[live-delivery/src/hook-trust.ts:1-123]`, `[live-delivery/src/feedback-handoff.ts:1-53]`, `[live-delivery/src/prior-context.ts:1-60]`, `[live-delivery/src/controls.ts:1-277]()`

---

## Hook Event Handling and Dispatch (`hook.ts`)

The entry point script `main()` in `live-delivery/src/hook.ts` reads incoming JSON payloads from `process.stdin` up to a 4 megabyte buffer limit `[live-delivery/src/hook.ts:9-20]()`. Subagent events (`input.agent_id` or `input.agent_type`) are explicitly ignored to prevent binding subagents to the main delivery task `[live-delivery/src/hook.ts:21]()`.

Depending on the `hook_event_name` property (`input.hook_event_name`), the hook dispatches behavior across several key events:
- **`UserPromptSubmit` & `Stop`**: Triggers transcript usage updates via `updateUsageFromTranscript()` and records the hook execution via `recordHook()` `[live-delivery/src/hook.ts:25-30]()`.
- **`UserPromptSubmit` (with Handoff)**: If `QWEN_LD_FEEDBACK_HANDOFF` environment variable is active, it calls `takeFeedbackContext()` and outputs additional context instructing the model to review status and obey stop requests `[live-delivery/src/hook.ts:32-50]()`.
- **`Stop`**: Checks whether a stop request exists. If pending feedback exists without a stop request, it blocks the stop command. Otherwise, it evaluates `keepWorkingDecision()` and calls `confirmTurnEnd()` if working should continue `[live-delivery/src/hook.ts:51-75]`.
- **`PostToolUse`**: Appends any queued feedback or wrap-up instructions (`nextStep(state).message`) to `hookSpecificOutput.additionalContext` `[live-delivery/src/hook.ts:76-91]()`.
- **`SessionStart` / `UserPromptSubmit` ($ld:go)**: Parses user prompts for the `$ld:go` command pattern. When matched, it invokes `startTask()`, verifies the local HTTP workbench server accessibility, and writes out system messages containing dashboard links `[live-delivery/src/hook.ts:92-133]()`.

```mermaid
graph TD
  Stdin["process.stdin"] --> Parse["JSON.parse payload"]
  Parse --> CheckEvent{hook_event_name}
  CheckEvent -- "UserPromptSubmit ($ld:go)" --> StartTask["startTask() in core.ts"]
  CheckEvent -- "Stop" --> KeepWorking["keepWorkingDecision() in policy.ts"]
  CheckEvent -- "PostToolUse" --> AppendCtx["takeFeedbackContext() & nextStep()"]
  StartTask --> VerifyHTTP["Verify Workbench HTTP /api/state"]
  KeepWorking --> Decision{Decision Block?}
  Decision -- Yes --> OutputBlock["stdout: {decision: 'block', reason}"]
  Decision -- No --> OutputContinue["stdout: confirmTurnEnd()"]
  
  subgraph "Natural Language Space"
    UserPrompt["User Prompt: $ld:go <task>"]
    StopRequest["Model Stop Event"]
  end

  subgraph "Code Entity Space"
    UserPrompt --> Main["main() in live-delivery/src/hook.ts"]
    StopRequest --> HookStop["main() Stop branch in live-delivery/src/hook.ts"]
  end
```

Sources: `[live-delivery/src/hook.ts:9-134]`, `[live-delivery/src/controls.ts:1-278]`, `[live-delivery/src/core.ts:1-1()`]

---

## Feedback Handoff and Context Management

When users submit feedback or interrupt a running agent session, the harness manages thread continuity without losing pending inputs or resetting execution budgets.

### Handoff Workflow
1. **`beginFeedbackHandoff()`**: Reserves queued messages (`status === 'queued'`) in state before asking the native process to stop `[live-delivery/src/feedback-handoff.ts:8-27]()`.
2. **`prepareFeedbackResume()`**: Called after the old process exits. Restores previous status and transitions the handoff phase to `resuming` `[live-delivery/src/feedback-handoff.ts:30-44]()`.
3. **`cancelFeedbackHandoff()`**: Clears the handoff metadata if aborted `[live-delivery/src/feedback-handoff.ts:46-52]()`.
4. **`takeFeedbackContext()`**: Consumes queued feedback and outputs context strings during subsequent hook invocations (`UserPromptSubmit`), ensuring feedback is re-delivered in resumed threads without duplicating chat entries `[live-delivery/src/controls.ts:156-177]()`.

### Prior Context Serialization
`serializePriorContext()` in `live-delivery/src/prior-context.ts` formats historical conversation rounds and delivery artifacts into a bounded JSON structure (`limit` defaults up to 60,000 characters). It truncates oversized values safely and retains the latest requests, user messages, and publication metadata `[live-delivery/src/prior-context.ts:12-59]()`.

```mermaid
graph TD
  FeedbackInput["User submits feedback message"] --> Queue["queueFeedback() in controls.ts"]
  Queue --> HandoffBegin["beginFeedbackHandoff() in feedback-handoff.ts"]
  HandoffBegin --> KillProcess["Interrupt active native Codex process"]
  KillProcess --> Resume["prepareFeedbackResume() in feedback-handoff.ts"]
  Resume --> TakeCtx["takeFeedbackContext() in controls.ts"]
  TakeCtx --> HookOutput["Inject additionalContext into UserPromptSubmit"]

  subgraph "Natural Language Space"
    Interruption["User interrupts run with new guidance"]
  end

  subgraph "Code Entity Space"
    Interruption --> BeginHandoff["beginFeedbackHandoff() in live-delivery/src/feedback-handoff.ts"]
  end
```

Sources: `[live-delivery/src/feedback-handoff.ts:8-52]`, `[live-delivery/src/controls.ts:42-88, 156-177]`, `[live-delivery/src/prior-context.ts:12-59]()`

---

## Hook Trust and Security Controls (`hook-trust.ts`)

To ensure hooks executing within Codex workspaces are authenticated and unaltered, `configurePluginHooks()` performs validation against Codex's native configuration and RPC layer (`NativeRpc`) `[live-delivery/src/hook-trust.ts:39-46]()`.

### Verification Procedure
1. **RPC Initialization**: Initializes connection via `NativeRpc` and enables features hooks via `config/value/write` (`features.hooks = true`) `[live-delivery/src/hook-trust.ts:47-54]()`.
2. **Effective Config Check**: Reads effective configuration (`config/read`) to ensure hooks are not globally disabled by parent configuration layers `[live-delivery/src/hook-trust.ts:55-64]()`.
3. **Exclusive Hook Verification**: Lists registered hooks (`hooks/list`) matching the plugin selector `ld@live-delivery-local` and verifies that no unauthorized external hooks are active if exclusive mode is set `[live-delivery/src/hook-trust.ts:65-85]()`.
4. **Hash & Environment Integrity**: 
   - Asserts that exactly six `ld` hooks are installed `[live-delivery/src/hook-trust.ts:86-90]`.
   - Validates that installed provider environment variables are correctly forwarded `[live-delivery/src/hook-trust.ts:91-99]()`.
   - Computes SHA-256 digests (`digest()`) of `dist/hook.mjs` and `hooks/hooks.json` comparing installed paths against the running package root `[live-delivery/src/hook-trust.ts:100-108]()`.
5. **State Persistence**: Writes trusted hashes and enabled flags back into Codex's configuration store (`hooks.state`) via `config/value/write` `[live-delivery/src/hook-trust.ts:109-115]()`.

Sources: `[live-delivery/src/hook-trust.ts:8-122]()`

---

# Page: Workbench and Browser UI

# Workbench and Browser UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/workbench.png](docs/assets/workbench.png)
- [live-delivery/src/workbench.ts](live-delivery/src/workbench.ts)

</details>



The Workbench and Browser UI module provides a local HTTP control plane and browser-based graphical user interface for managing long-horizon Codex delivery tasks, monitoring live execution states, inspecting task artifacts, and configuring execution environments. It acts as the central orchestration hub outside the direct agent CLI loop [live-delivery/src/workbench.ts:1-50]().

For details on individual child components, refer to the respective child pages:
- [Workbench Host and HTTP Layer](#4.1)
- [Task Process Management](#4.2)
- [Frontend Assets (ui/)](#4.3)

---

## 4.1 Workbench Host and HTTP Layer

The workbench HTTP layer initializes a standalone server that manages incoming client connections, parses CLI options (such as workspace roots, ports, bind hosts, and sandbox modes), and enforces access control tokens [live-delivery/src/workbench.ts:9-46](). It validates incoming parameters to ensure loopback or explicit `0.0.0.0` binding policies before launching [live-delivery/src/workbench.ts:27-30]().

For deep technical details on route handlers, request body parsing, access token verification, and host binding policies, see [Workbench Host and HTTP Layer](#4.1).

```mermaid
graph TD
    CLI["CLI Arguments live-delivery/src/workbench.ts:9-20"] --> Parse["parseArgs live-delivery/src/workbench.ts:9"]
    Parse --> Validate["Validation live-delivery/src/workbench.ts:21-30"]
    Validate --> HostInit["WorkbenchHost live-delivery/src/workbench.ts:31-39"]
    HostInit --> Listen["server.listen live-delivery/src/workbench.ts:40-46"]

    style CLI fill:none,stroke:#000,stroke-width:2px
    style Parse fill:none,stroke:#000,stroke-width:2px
    style Validate fill:none,stroke:#000,stroke-width:2px
    style HostInit fill:none,stroke:#000,stroke-width:2px
    style Listen fill:none,stroke:#000,stroke-width:2px
```
*Figure 4.1: Workbench Initialization and CLI Parameter Mapping*

Sources: `[live-delivery/src/workbench.ts:9-46]()`

---

## 4.2 Task Process Management

Task process management handles the lifecycle of native Codex processes spawned directly from the control plane. It supports configurable isolation boundaries, such as `workspace-write` and `danger-full-access` sandbox options [live-delivery/src/workbench.ts:18-38](), and coordinates process supervision, stdout/stderr streams, and native RPC communication.

For complete coverage of process spawning, sandbox configurations, native RPC protocols, and process supervision, see [Task Process Management](#4.2).

```mermaid
graph TD
    UserReq["Browser Request"] --> Workbench["WorkbenchHost HTTP API"]
    Workbench --> Spawn["Task Process Manager"]
    Spawn --> CodexBin["Native Codex Binary live-delivery/src/workbench.ts:36"]
    CodexBin --> Sandbox["Sandbox Policy live-delivery/src/workbench.ts:18"]

    style UserReq fill:none,stroke:#000,stroke-width:2px
    style Workbench fill:none,stroke:#000,stroke-width:2px
    style Spawn fill:none,stroke:#000,stroke-width:2px
    style CodexBin fill:none,stroke:#000,stroke-width:2px
    style Sandbox fill:none,stroke:#000,stroke-width:2px
```
*Figure 4.2: Component Interaction for Task Spawning and Supervision*

Sources: `[live-delivery/src/workbench.ts:18-38]()`

---

## 4.3 Frontend Assets (ui/)

The frontend browser UI presents an interactive operator console built using embedded assets, modular scripts (`ui/app.js`), stylesheets (`styles.css`), and localization dictionaries (`locales.js`). It communicates with the workbench host to render live session telemetry, budget consumption graphs, and review artifact previews.

For details on the frontend architecture, static asset bundling, and localization logic, see [Frontend Assets (ui/)](#4.3).

Sources: `[live-delivery/src/workbench.ts:1-50]()`

---

# Page: Workbench Host and HTTP Layer

# Workbench Host and HTTP Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [live-delivery/dist/workbench.mjs](live-delivery/dist/workbench.mjs)
- [live-delivery/src/access.ts](live-delivery/src/access.ts)
- [live-delivery/src/http.ts](live-delivery/src/http.ts)
- [live-delivery/src/request-body.ts](live-delivery/src/request-body.ts)
- [live-delivery/src/workbench-host.ts](live-delivery/src/workbench-host.ts)

</details>



The workbench host and HTTP layer provide the local control plane for managing long-horizon Codex tasks, inspecting live delivery states, serving static workbench frontend assets, and rendering frozen version previews. The architecture centres around `WorkbenchHost` [live-delivery/src/workbench-host.ts:72] as the primary daemon coordinator and `WorkbenchAccess` [live-delivery/src/access.ts:45] for token-based capability security.

---

## 1. Architecture and HTTP Layer Overview

The HTTP layer consists of two major components:
1. **`WorkbenchHost` (`workbench-host.ts`)**: Binds the root HTTP listener, manages workspace discovery, spawns native Codex processes, coordinates active session views, and handles top-level administrative/registry requests.
2. **Delivery Server (`http.ts`)**: Provides session-scoped HTTP APIs, serves embedded workbench UI assets (`UI_ASSETS`), and handles artifact/version raw file previews (`serveVersionRaw`) [live-delivery/src/http.ts:105].

Incoming requests first pass through `WorkbenchHost` [live-delivery/src/workbench-host.ts:157] where access control (`WorkbenchAccess`) [live-delivery/src/access.ts:72] inspects authorization cookies, Bearer tokens, or fragment access links.

```mermaid
graph TD
    sub5["HTTP Client"] -->|Incoming Request| node1["WorkbenchHost.server"]
    node1 --> node2["WorkbenchAccess.check"]
    node2 -->|Denied / No Token| node3["Return 401 & Entry HTML Page"]
    node2 -->|Authorized / Cookie Valid| node4{"Route Pattern"}
    node4 -->|"/api/..."| node5["WorkbenchHost / Session API"]
    node4 -->|"/r/:id/preview/..."| node6["serveVersionRaw"]
    node4 -->|Static Assets| node7["UI_ASSETS / File Delivery"]
```
*Sources: [live-delivery/src/workbench-host.ts:157-162](), [live-delivery/src/access.ts:72-140](), [live-delivery/src/http.ts:105-144]()*

---

## 2. Access Control, Tokens, and Cookies (`WorkbenchAccess`)

The workbench uses a per-host ephemeral token (`randomBytes(32)`) [live-delivery/src/workbench-host.ts:75] combined with session-signed cookies to protect the local control plane from unauthorized access or cross-site request forgery.

### Key Mechanisms:
- **Access Links**: The token is passed via a URL fragment (`#access=<token>`) [live-delivery/src/access.ts:23] so it never leaves the client or appears in HTTP request URLs and referrers.
- **Cookie Generation**: When the `/api/access` endpoint [live-delivery/src/access.ts:78] receives a valid POST body containing the token, it issues an `HttpOnly`, `SameSite=Strict` cookie named `cd_access_<hash>` with a 12-hour maximum age (`Max-Age=43200`) [live-delivery/src/access.ts:96].
- **Timing-Safe Validation**: Session validity checks use `timingSafeEqual` via `equal()` [live-delivery/src/access.ts:5-11] to prevent timing attacks on token and signature comparisons.
- **Preview Signatures**: Frozen versions use HMAC-SHA256 signatures (`previewSignature`) [live-delivery/src/access.ts:13-20] tied to the scope, version ID, and base token to allow sandboxed iframes to load assets without leaking full workbench administrative powers.

```mermaid
graph TD
    subgraph "Access Validation Flow"
      A["HTTP Request"] --> B{"Is /api/access POST?"}
      B -->|Yes| C["Read Body & Verify Token"]
      C -->|Match| D["Set HttpOnly Cookie & Return 204"]
      B -->|No| E{"Check Preview Route"}
      E -->|Valid Signature| F["Authorize Request & Strip Path"]
      E -->|No Match| G{"Check Cookie / Bearer Token"}
      G -->|Valid Session| H["Grant Access"]
      G -->|Invalid / Missing| I["Return 401 Unauthorized / Entry Page"]
    end
```
*Sources: [live-delivery/src/access.ts:1-151]()*

---

## 3. Request Body Parsing and Limits (`readRequestBody`)

To securely handle incoming JSON payloads and access tokens without risking network chunk fragmentation of multi-byte UTF-8 characters, `readRequestBody` buffers raw incoming `Buffer` chunks from `IncomingMessage` streams [live-delivery/src/request-body.ts:4].

- **Memory Limits**: Enforces a strict byte limit (default 64 KB, or 1024 bytes for access validation) [live-delivery/src/access.ts:86, live-delivery/src/request-body.ts:4]. If the payload exceeds this limit, the request is rejected immediately, and remaining input is drained without retention.
- **Stream Safety**: Listens to `data`, `end`, `error`, and `aborted` events to guarantee clean rejection on socket interruption.

```mermaid
graph LR
    A["IncomingMessage.on('data')"] -->|Accumulate Buffer| B{"Size > Limit?"}
    B -->|Yes| C["Reject with 'Request too large'"]
    B -->|No| D["Push to Chunks Array"]
    D --> E["IncomingMessage.on('end')"]
    E --> F["Buffer.concat(chunks).toString('utf8')"]
```
*Sources: [live-delivery/src/request-body.ts:1-30]()*

---

## 4. Routing and File Preview Serving (`http.ts`)

Session-scoped routes and static assets are managed in `live-delivery/src/http.ts`. 

- **Content-Type Resolution**: A comprehensive MIME-type mapping dictionary (`CONTENT_TYPES`) handles standard web deliverables, including scripts, WASM modules, stylesheets, markdown documents, and media files [live-delivery/src/http.ts:24-53].
- **Frozen Version Previews (`serveVersionRaw`)**: Renders deliverables inside sandboxed iframes. It resolves paths relative to the requested version directory (`versionDir`) using `resolveInsideDir` to guarantee path-traversal safety [live-delivery/src/http.ts:105-114]. Directory requests automatically locate index files (`index.html`, `index.htm`) or fallback to markdown/text renderers (`PREVIEW_PAGE`) [live-delivery/src/http.ts:124-158].
- **Security Headers**: Injects strict `Content-Security-Policy` headers (`sandbox allow-scripts allow-downloads`) for raw HTML/SVG previews to isolate untrusted agent outputs [live-delivery/src/http.ts:88-95].

```mermaid
graph TD
    subgraph "Code Entity Space: HTTP Request Routing & Preview"
      HTTPReq["IncomingMessage"] --> AccessCheck["WorkbenchAccess.check"]
      AccessCheck -->|Authorized| MatchRoute{"Route Matcher"}
      MatchRoute -->|"/raw/:id/:v/:path"| ServeRaw["serveVersionRaw()"]
      ServeRaw --> CheckDir{"Is Directory?"}
      CheckDir -->|Yes| FindIndex["Resolve index.html / index.htm"]
      CheckDir -->|No| ReadFile["Read File & Apply artifactHeaders()"]
      MatchRoute -->|Static Asset| ServeAsset["Deliver from UI_ASSETS"]
    end
```
*Sources: [live-delivery/src/http.ts:24-158](), [live-delivery/src/access.ts:72-140]()*

---

## 5. Bind-Host Policy and Security

`WorkbenchHost` enforces secure defaults for local network binding and file storage:
- **Private State Directories**: Requires the private state directory (`stateDir`) to reside outside selectable workspace roots to prevent accidental exposure of session history or registry files [live-delivery/src/workbench-host.ts:106].
- **Platform Verification**: Immediately invokes `requireSupportedPlatform()` upon instantiation to ensure OS compatibility [live-delivery/src/workbench-host.ts:91].
- **Secret Scrubbing**: Scans Codex configuration files (`config.toml`, `auth.json`) and environment variables for keys matching token, secret, api-key, or password patterns, ensuring sensitive tokens do not leak into child processes or logs [live-delivery/src/workbench-host.ts:114-137].

*Sources: [live-delivery/src/workbench-host.ts:72-137]()*

---

# Page: Task Process Management

# Task Process Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [live-delivery/src/browser.ts](live-delivery/src/browser.ts)
- [live-delivery/src/native-rpc.ts](live-delivery/src/native-rpc.ts)
- [live-delivery/src/process.ts](live-delivery/src/process.ts)

</details>



This page details the task process management architecture within the Qwen Live Delivery Plugin. The scope covers spawning native Codex processes, verifying host platforms, supervising child tasks using secure process start-time validation, communicating with the Codex backend via the `app-server` Native RPC protocol over stdio, and managing browser workbench integration.

---

## 1. Platform Enforcement and Process Supervision

The plugin interacts directly with operating system primitives and native binaries. Because it relies heavily on platform-specific process information (such as `/proc` metrics on Linux and `ps` formatting on macOS), execution is strictly constrained to Unix-like environments [live-delivery/src/process.ts:4-7]().

Platform validation is handled by `requireSupportedPlatform()`, which inspects `process.platform` and rejects unsupported hosts like native Windows [live-delivery/src/process.ts:4-7](). 

To safely supervise running tasks and prevent reattaching to zombie processes or reused PIDs across host reboots, the engine extracts precise process start markers:
- **Linux**: Parses `/proc/[pid]/stat` via `parseLinuxStartTime()`, extracting the process start tick (field 19) and rejecting zombie (`Z`) or dead (`X`) states [live-delivery/src/process.ts:9-19]().
- **macOS (Darwin)**: Queries `/bin/ps` via `parseDarwinStartTime()` capturing execution status and locale-independent start dates (`lstart`), rejecting zombie or terminated indicators [live-delivery/src/process.ts:21-29]().

The unified wrapper `processStartTime()` validates safe integer ranges and safely wraps platform queries to handle race conditions where a process exits between lookup and system inspection [live-delivery/src/process.ts:32-52]().

### Diagram: Process Validation and Platform Check Architecture

```mermaid
graph TD
    A["processStartTime(pid)"] --> B{"platform"}
    B -->|"linux"| C["parseLinuxStat(/proc/pid/stat)"]
    B -->|"darwin"| D["parseDarwinStartTime(/bin/ps)"]
    C --> E{"Check State"}
    D --> E
    E -->|Valid| F["Return Start Timestamp"]
    E -->|Zombie/Dead/Error| G["Return undefined"]
    H["requireSupportedPlatform()"] --> I{"Is Linux or macOS?"}
    I -->|No| J["Throw Error: Windows not supported"]
    I -->|Yes| K["Proceed with Execution"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `live-delivery/src/process.ts:1-53`

---

## 2. Native RPC Protocol (`NativeRpc`)

To communicate with the local Codex instance without invoking external network sockets, the plugin spawns `codex app-server --stdio` as a managed subprocess. This communication channel is encapsulated by the `NativeRpc` class [live-delivery/src/native-rpc.ts:17-91]().

### Architecture and Message Flow

The `NativeRpc` constructor spawns the binary with `stdio: ['pipe', 'pipe', 'pipe']`, resumes stderr to isolate provider configuration and private logs, and sets up a line-oriented JSON parser over stdout [live-delivery/src/native-rpc.ts:23-30](). 

Messages received from the Codex app-server are dispatched based on their structure:
- **Incoming Requests (`message.method` with `id`)**: Routed via `onRequest` [live-delivery/src/native-rpc.ts:40]().
- **Notifications (`message.method` without `id`)**: Routed via `onNotification` [live-delivery/src/native-rpc.ts:41]().
- **Responses (Numeric `message.id`)**: Resolves or rejects pending asynchronous promises stored in the `pending` map, clearing associated timeouts [live-delivery/src/native-rpc.ts:44-52]().

### Core Methods

- `initialize()`: Sends the initialization handshake containing client metadata (`live-delivery-setup`) and experimental capabilities, followed by an initialized notification [live-delivery/src/native-rpc.ts:63-69]().
- `call(method, params, timeout)`: Generates a sequential transaction identifier (`seq`), registers a timeout callback (defaulting to 15,000ms), and writes a JSON-RPC payload into `child.stdin` [live-delivery/src/native-rpc.ts:70-80]().
- `notify(method, params)`: Dispatches a one-way notification packet [live-delivery/src/native-rpc.ts:81-83]().
- `close()`: Terminates the child process via `SIGTERM` and closes stdin [live-delivery/src/native-rpc.ts:87-90]().

### Diagram: Native RPC Protocol over Stdio

```mermaid
graph TD
    A["NativeRpc.call()"] --> B["Increment seq & Create Promise"]
    B --> C["Write JSON-RPC payload to child.stdin"]
    C --> D["codex app-server --stdio"]
    D --> E["Stdout Line Reader"]
    E --> F{"Parse JSON line"}
    F -->|Response ID matches pending| G["Clear Timeout & Resolve/Reject Promise"]
    F -->|Method with ID| H["Trigger onRequest"]
    F -->|Method without ID| I["Trigger onNotification"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `live-delivery/src/native-rpc.ts:1-91`

---

## 3. Browser Workbench Integration and Process Spawning

The workbench hosting layer includes utilities to automatically launch or expose browser workbenches when tasks begin [live-delivery/src/browser.ts:79-144]().

### Link Resolution and Dashboard Footers

- `deliveryLinks()` computes secure HTTP/HTTPS endpoints for active delivery sessions, validating tokens (`accessToken`), bind hosts, and dashboard files [live-delivery/src/browser.ts:10-56]().
- `dashboardFooter()` generates either plain-text notices for native hooks or markdown snippets for model-visible tool replies, ensuring users and agents have precise workbench links [live-delivery/src/browser.ts:59-71]().

### Automatic Browser Launch Policy

The function `shouldOpenBrowser()` evaluates platform constraints, environment overrides (`SSH_CONNECTION`, `SSH_TTY`, `CI`), and graphical display flags (`DISPLAY`, `WAYLAND_DISPLAY`) to determine if auto-opening is appropriate [live-delivery/src/browser.ts:73-78]().

When `openDeliveryOnce()` executes, it checks runtime state markers, logs the dashboard URL, and uses `node:child_process.spawn` with a restricted environment configuration (`PATH`, `HOME`, `DISPLAY`, `WAYLAND_DISPLAY`, `XDG_RUNTIME_DIR`, `DBUS_SESSION_BUS_ADDRESS`) to safely launch the platform's default browser utility (`open` on macOS, `xdg-open` on Linux) [live-delivery/src/browser.ts:79-144](). Spawning includes a 3-second timeout guard and uses `child.unref()` to prevent blocking process exits [live-delivery/src/browser.ts:129-143]().

Sources: `live-delivery/src/browser.ts:1-144`

---

# Page: Frontend Assets (ui/)

# Frontend Assets (ui/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/workbench-en.png](docs/assets/workbench-en.png)
- [live-delivery/dist/viewer.mjs](live-delivery/dist/viewer.mjs)
- [live-delivery/src/ui-assets.generated.ts](live-delivery/src/ui-assets.generated.ts)

</details>



This section covers the browser workbench frontend assets located in the `ui/` directory and their integration into the build and runtime pipeline via the generated `ui-assets.generated.ts` module [live-delivery/src/ui-assets.generated.ts:1-2](). The frontend serves as the control plane UI for visualizing long-horizon Codex agent execution, budgets, rolling plans, publications, and task logs.

Sources: [live-delivery/src/ui-assets.generated.ts:1-2]()

---

## Embedded UI Assets Module

The backend HTTP server embeds the compiled and bundled frontend assets directly through `ui-assets.generated.ts` [live-delivery/src/ui-assets.generated.ts:1-2](). During the build phase, scripts process the raw HTML, CSS, JavaScript, and localization files from the `ui/` directory and serialize them into an embedded data structure or module. This design allows the local delivery workbench to run as a self-contained single-binary or bundle without requiring external static file hosting.

Sources: [live-delivery/src/ui-assets.generated.ts:1-2]()

---

## Frontend Component Architecture

The browser interface is structured around a lightweight client-side application architecture comprising markup, styling, core application logic, and localization dictionaries:

- **`index.html`**: The root entry point providing the DOM skeleton, layout containers for task monitoring, budget countdown displays, plan revision viewers, and publication logs.
- **`styles.css`**: Defines the styling, layout grids, typography, and responsive panels for the workbench interface.
- **`app.js`**: The main client-side application script managing state updates, polling or WebSocket connections to the workbench host, DOM rendering, and user interaction handlers.
- **`locales.js`**: Contains internationalization dictionaries and text strings supporting multi-language rendering across the user interface.

Sources: [live-delivery/src/ui-assets.generated.ts:1-2]()

---

## Client-Server Interaction and Data Flow

The frontend client communicates with the backend HTTP server to fetch task status, active budgets, publication artifacts, and execution logs. 

```mermaid
title "Workbench Frontend Data Flow"
graph TD
    subgraph BrowserClient ["Browser Client (ui/)"]
        Index["index.html"] --> AppJs["app.js"]
        Locales["locales.js" --> AppJs]
        Styles["styles.css" --> Index]
    end

    subgraph EmbeddedModule ["Embedded Layer"]
        GenAssets["ui-assets.generated.ts"]
    end

    subgraph BackendServer ["Workbench Host (src/http.ts)"]
        GenAssets --> HttpRouter["HTTP Router / Static Handler"]
        HttpRouter --> ApiStatus["GET /api/status"]
        HttpRouter --> ApiTasks["GET /api/tasks"]
    end

    AppJs -- "HTTP GET /api/status" --> HttpRouter
    ApiStatus -- "JSON State Payload" --> AppJs
```

Sources: [live-delivery/src/ui-assets.generated.ts:1-2](), [live-delivery/dist/viewer.mjs:8-14]()

---

## Runtime State Rendering and Budget Integration

The application script (`app.js`) periodically synchronizes state with the workbench host to update visual indicators. This includes real-time calculation and rendering of remaining time budgets, active milestones, rolling plan revisions, and preview entries generated during `ld_publish` cycles [live-delivery/dist/viewer.mjs:8-14]().

```mermaid
title "UI State Synchronization Lifecycle"
graph TD
    StartInit["Client Initialization"] --> LoadLocales["Load locales.js Strings"]
    LoadLocales --> RenderDOM["Render index.html Skeleton"]
    RenderDOM --> PollStatus["Fetch /api/status"]
    PollStatus --> ParseState["Parse Budget & Plan State"]
    ParseState --> UpdateUI["Update DOM Elements in app.js"]
    UpdateUI --> WaitInterval["Wait Poll Interval"]
    WaitInterval --> PollStatus
```

Sources: [live-delivery/src/ui-assets.generated.ts:1-2](), [live-delivery/dist/viewer.mjs:8-14]()

---

# Page: Build, Release and Development

# Build, Release and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/development.md](docs/development.md)
- [live-delivery/package.json](live-delivery/package.json)

</details>



The purpose of this page is to provide a high-level overview of the toolchain, build scripts, packaging processes, testing strategies, and contributor workflows for the Qwen Live Delivery Plugin (`live-delivery/`) [docs/development.md:1-40](), [live-delivery/package.json:1-42]().

This page serves as a parent overview. For detailed technical information regarding specific sub-topics, please refer to the child pages:
- [Build and Packaging Scripts](#5.1) — Covers `scripts/build.mjs`, `package.mjs`, `check-release.mjs`, `licenses.mjs`, `dist/` outputs, and generated code [docs/development.md:34-42]().
- [Testing Strategy](#5.2) — Covers Node unit tests, native Codex tests, Playwright browser checks, test helpers, and CI workflows [docs/development.md:34-36]().
- [Contributing, Style and Governance](#5.3) — Covers `CONTRIBUTING` rules, PR/issue templates, Prettier configuration, `.gitignore` hygiene, and licensing [docs/development.md:39-45]().
- [Security and Sandboxing](#5.4) — Covers `workspace-write` vs `danger-full-access`, workbench link secrecy, and vulnerability reporting.

---

## 5.1. Build and Packaging Scripts
The build toolchain compiles TypeScript sources, bundles UI assets, embeds license files, and creates self-contained tarballs (`.tgz`) via custom scripts in `scripts/` [docs/development.md:34-36](). The main entry points include `npm run build`, `npm run verify`, and `npm run package` [live-delivery/package.json:10-17](). 

For full details on packaging rules, outputs under `dist/`, and release validation, see [Build and Packaging Scripts](#5.1).

## 5.2. Testing Strategy
The testing harness combines offline Node.js unit tests (`node --test`), native Codex integration checks, and Playwright-based browser evaluations [docs/development.md:34](). Continuous integration workflows run these checks across macOS and Linux environments using local test fixtures without requiring live model credentials [docs/development.md:11-15]().

For detailed instructions on setting up native compatibility tests and running browser automation, see [Testing Strategy](#5.2).

## 5.3. Contributing, Style and Governance
Contributor workflows are governed by explicit style guides, formatting configurations via Prettier (`.prettierrc.json`), and strict git hygiene standards [docs/development.md:39-46](), [live-delivery/package.json:18-19](). Documentation changes must be synchronized in both English and Chinese (`.zh-CN.md`), ensuring that configuration keys and JSON field structures remain consistent [docs/development.md:45]().

For rules on pull requests, issue templates, and formatting commands, see [Contributing, Style and Governance](#5.3).

## 5.4. Security and Sandboxing
The plugin executes tasks under distinct sandbox boundaries such as `workspace-write` and `danger-full-access`, utilizing local HTTP tokens and bind-host policies to secure the workbench control plane. 

For detailed information on access control, workspace isolation, and vulnerability reporting, see [Security and Sandboxing](#5.4).

---

## Build, Release, and Development Workflow Architecture

The following diagram illustrates how source inputs, build and packaging scripts, and validation mechanisms flow into the generated runtime output and release artifacts.

```mermaid
graph TD
    sub5["Source Inputs"] -->|scripts/build.mjs| build[("Build Engine")]
    sub5_1["live-delivery/src/"] --> build
    sub5_2["live-delivery/ui/"] --> build
    
    build -->|Generates| dist["live-delivery/dist/"]
    dist -->|Verified By| check["scripts/check-release.mjs"]
    check -->|Packaged By| pkg["scripts/package.mjs"]
    
    pkg -->|Outputs Tarball| tgz["release/qwen-live-delivery-codex-0.1.0.tgz"]
    
    style build fill:none,stroke:#000,stroke-width:2px
    style dist fill:none,stroke:#000,stroke-width:2px
    style pkg fill:none,stroke:#000,stroke-width:2px
    style tgz fill:none,stroke:#000,stroke-width:2px
```
*Figure 5.1: High-level build, check, and packaging pipeline.*

Sources: [docs/development.md:24-42](), [live-delivery/package.json:10-17]()

---

# Page: Build and Packaging Scripts

# Build and Packaging Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [live-delivery/dist/setup.mjs](live-delivery/dist/setup.mjs)
- [live-delivery/scripts/build.mjs](live-delivery/scripts/build.mjs)
- [live-delivery/scripts/check-release.mjs](live-delivery/scripts/check-release.mjs)
- [live-delivery/scripts/licenses.mjs](live-delivery/scripts/licenses.mjs)
- [live-delivery/scripts/package.mjs](live-delivery/scripts/package.mjs)
- [live-delivery/src/plugin-package.ts](live-delivery/src/plugin-package.ts)

</details>



The build and packaging subsystem handles code generation, asset embedding, esbuild bundling, license attribution injection, release verification, and distribution archive generation. All scripts reside in `scripts/` and are executed via `npm` commands defined in `package.json`.

---

## 1. Build Pipeline (`scripts/build.mjs`)

The primary build script `scripts/build.mjs` executes a multi-stage compilation process that transforms TypeScript source files, UI templates, and tool descriptions into self-contained distribution bundles under `dist/`.

First, the script validates that it is executing within the Codex adapter context (`process.argv`) [live-delivery/scripts/build.mjs:16-17](). It then reads `src/prompts/tool-descriptions.json` and generates the TypeScript module `src/prompts.generated.ts` [live-delivery/scripts/build.mjs:18-26]().

Next, it compiles the budget script `src/budget.ts` into an IIFE global bundle (`QWEN_LD_BUDGET`) at `ui/budget.generated.js` using `esbuild` [live-delivery/scripts/build.mjs:48-55](). It then recursively collects all frontend assets inside `ui/`, encoding file bodies in base64 along with their MIME types, and writes the output to `src/ui-assets.generated.ts` [live-delivery/scripts/build.mjs:36-62]().

```mermaid
graph TD
    sub51_nl1["Tool Descriptions JSON"] -->|Reads| sub51_f1["src/prompts/tool-descriptions.json"]
    sub51_f1 -->|Transforms via build.mjs| sub51_f2["src/prompts.generated.ts"]
    sub51_nl2["UI Source Directory"] -->|Collects and Base64 Encodes| sub51_f3["ui/"]
    sub51_f3 -->|Generates Assets Module| sub51_f4["src/ui-assets.generated.ts"]
    sub51_f5["src/budget.ts"] -->|Bundles IIFE via esbuild| sub51_f6["ui/budget.generated.js"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [live-delivery/scripts/build.mjs:1-62]*

Following code generation, `scripts/build.mjs` bundles the primary entry points (`server`, `hook`, `viewer`, `workbench`, and `setup`) into ESM modules located in `dist/` [live-delivery/scripts/build.mjs:73-87](). Each bundle includes a CommonJS require shim banner and appends embedded dependency license notices retrieved via `dependencyNotices()` [live-delivery/scripts/build.mjs:80-87](). Finally, it performs a test build of all core modules into `.test-build/` to verify type and import integrity [live-delivery/scripts/build.mjs:89-124]().

```mermaid
graph TD
    sub51_e1["server.ts"] -->|esbuild ESM Bundle| sub51_o1["dist/server.mjs"]
    sub51_e2["hook.ts"] -->|esbuild ESM Bundle| sub51_o2["dist/hook.mjs"]
    sub51_e3["viewer.ts"] -->|esbuild ESM Bundle| sub51_o3["dist/viewer.mjs"]
    sub51_e4["workbench.ts"] -->|esbuild ESM Bundle| sub51_o4["dist/workbench.mjs"]
    sub51_e5["setup.ts"] -->|esbuild ESM Bundle| sub51_o5["dist/setup.mjs"]
    sub51_o1 -->|Appends dependencyNotices| sub51_l1["dist/*.mjs with Licenses"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [live-delivery/scripts/build.mjs:64-87]*, [live-delivery/scripts/licenses.mjs:5-53]*

Sources: [live-delivery/scripts/build.mjs:1-125](), [live-delivery/scripts/licenses.mjs:5-53]()

---

## 2. License Collection and Attribution (`scripts/licenses.mjs`)

The `dependencyNotices` function in `scripts/licenses.mjs` parses `esbuild` metafile inputs to isolate third-party npm packages actually bundled into the distribution outputs (ignoring development-only dependencies) [live-delivery/scripts/licenses.mjs:5-12](). 

```typescript
export function dependencyNotices(root, inputs) {
  const packages = new Map();
  for (const input of inputs) {
    const matches = [
      ...input.replaceAll('\\', '/').matchAll(/(?:^|\/)node_modules\/((?:@[^/]+\/)?[^/]+)/g),
    ];
    ...
```
*Sources: [live-delivery/scripts/licenses.mjs:5-13]*

It scans the directory of each detected package for license, copying, or notice files [live-delivery/scripts/licenses.mjs:17-20](). It constructs a combined copyright notice string—incorporating Apache-2.0 terms, Qwen trademark exclusions for UI assets, Plus Jakarta Sans font licenses, and bundled dependency licenses—formatted as line comments [live-delivery/scripts/licenses.mjs:28-53]().

Sources: [live-delivery/scripts/licenses.mjs:1-53]()

---

## 3. Release Verification (`scripts/check-release.mjs`)

`scripts/check-release.mjs` enforces release hygiene and validates plugin integrity before packaging or publishing. The `checkRelease()` function performs assertions across configuration files [live-delivery/scripts/check-release.mjs:104-116]():
* Verifies version alignment between `package.json`, `.codex-plugin/plugin.json`, and `package-lock.json` [live-delivery/scripts/check-release.mjs:109-111]().
* Confirms package privacy (`private: true`) and licensing (`Apache-2.0`) [live-delivery/scripts/check-release.mjs:113-116]().
* Validates marketplace configuration in `../.agents/plugins/marketplace.json` [live-delivery/scripts/check-release.mjs:118-121]().
* Scans source files via `inspectText()` to detect accidental private machine paths, internal network addresses, private keys, or high-entropy credentials [live-delivery/scripts/check-release.mjs:80-102]().
* Validates relative Markdown links across documentation files [live-delivery/scripts/check-release.mjs:166-176]().

Sources: [live-delivery/scripts/check-release.mjs:1-184]()

---

## 4. Packaging and Distribution (`scripts/package.mjs` & `src/plugin-package.ts`)

The packaging script `scripts/package.mjs` automates the creation of release distribution archives (`.tgz`) and checksum manifests (`SHA256SUMS`).

```mermaid
graph TD
    sub51_p1["package.mjs"] -->|Runs checkRelease| sub51_p2["check-release.mjs"]
    sub51_p2 -->|Validates Manifests| sub51_p3["runtimeFiles Set"]
    sub51_p3 -->|Stages in mkdtempSync| sub51_p4["Staging Directory"]
    sub51_p4 -->|Creates Archive via tar| sub51_p5["release/ld-version.tgz"]
    sub51_p5 -->|Computes SHA-256 Digest| sub51_p6["release/SHA256SUMS"]
    sub51_st["plugin-package.ts"] -->|stagePlugin function| sub51_stout["Standalone Marketplace"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [live-delivery/scripts/package.mjs:1-74]*, [live-delivery/src/plugin-package.ts:1-29]*

### Packaging Steps
1. Validates output directory parameters and ensures output archives are stored outside source trees or within the ignored `release/` directory [live-delivery/scripts/package.mjs:18-36]().
2. Performs a dry-run pack check via `npm` and verifies file lists against `checkFileList()` [live-delivery/scripts/package.mjs:43-44]().
3. Copies all `runtimeFiles` into a temporary staging directory using `mkdtempSync()` [live-delivery/scripts/package.mjs:45-51]().
4. Invokes `tar` to pack the staged files into a gzipped tarball and computes its SHA-256 digest for `SHA256SUMS` [live-delivery/scripts/package.mjs:53-70]().
5. Provides `stagePlugin()` in `src/plugin-package.ts` to stage standalone local marketplaces without copying development files or public documentation [live-delivery/src/plugin-package.ts:5-29]().

Sources: [live-delivery/scripts/package.mjs:1-73](), [live-delivery/src/plugin-package.ts:1-29]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [live-delivery/test/access.test.mjs](live-delivery/test/access.test.mjs)
- [live-delivery/test/activity.test.mjs](live-delivery/test/activity.test.mjs)
- [live-delivery/test/browser-host.mjs](live-delivery/test/browser-host.mjs)
- [live-delivery/test/continuation.test.mjs](live-delivery/test/continuation.test.mjs)
- [live-delivery/test/execution-events.test.mjs](live-delivery/test/execution-events.test.mjs)
- [live-delivery/test/http-client.mjs](live-delivery/test/http-client.mjs)
- [live-delivery/test/lock.test.mjs](live-delivery/test/lock.test.mjs)
- [live-delivery/test/native-rpc.test.mjs](live-delivery/test/native-rpc.test.mjs)
- [live-delivery/test/plan-publication.test.mjs](live-delivery/test/plan-publication.test.mjs)
- [live-delivery/test/process.test.mjs](live-delivery/test/process.test.mjs)
- [live-delivery/test/protocol.test.mjs](live-delivery/test/protocol.test.mjs)
- [live-delivery/test/provider-env-native.mjs](live-delivery/test/provider-env-native.mjs)
- [live-delivery/test/provider-env.test.mjs](live-delivery/test/provider-env.test.mjs)
- [live-delivery/test/registry.test.mjs](live-delivery/test/registry.test.mjs)
- [live-delivery/test/request-body.test.mjs](live-delivery/test/request-body.test.mjs)
- [live-delivery/test/requirements.txt](live-delivery/test/requirements.txt)
- [live-delivery/test/rolling.test.mjs](live-delivery/test/rolling.test.mjs)

</details>



This page documents the testing architecture, validation suites, test helpers, and continuous integration workflows designed to ensure the reliability and security of the Qwen-Live-Delivery-Plugin.

---

## 1. Node Unit and Protocol Tests

The plugin uses Node.js's native test runner (`node:test`) alongside strict assertion modules (`node:assert/strict`) to validate core state transitions, file locking, HTTP access controls, plan publications, and session management. Test suites reside in `live-delivery/test/` and are compiled/run against the built module assets.

Key test modules include:
*   `live-delivery/test/access.test.mjs` — Validates workbench authentication, CSRF tokens, HttpOnly cookies, and preview directory access boundaries [live-delivery/test/access.test.mjs:63-166]().
*   `live-delivery/test/activity.test.mjs` — Tests status reporting and precedence rules between agent activity updates and wrap-up requests [live-delivery/test/activity.test.mjs:39-71]().
*   `live-delivery/test/lock.test.mjs` — Verifies robust `.live-delivery/_write.lock` behavior, abandoned lock recovery via PID checks, and concurrency safeguards [live-delivery/test/lock.test.mjs:30-105]().
*   `live-delivery/test/protocol.test.mjs` — Tests MCP tool schema compliance (`ld_begin`, `ld_publish`, `ld_status`, `ld_done`), state reads, and asset publish validation [live-delivery/test/protocol.test.mjs:54-164]().

### Diagram: Test Unit Execution Space
The following diagram maps high-level testing concepts to their underlying test files and runner mechanisms:

```mermaid
graph TD
    subgraph Natural_Language_Space ["Test Domain Concepts"]
        A["Access & Security"] -->|Verified by| B["access.test.mjs"]
        C["State Locking"] -->|Verified by| D["lock.test.mjs"]
        E["Protocol & Tools"] -->|Verified by| F["protocol.test.mjs"]
        G["Agent Activity"] -->|Verified by| H["activity.test.mjs"]
    end

    subgraph Code_Entity_Space ["Code Implementation Entities"]
        B --> I["WorkbenchHost"]
        B --> J["createDeliveryServer"]
        D --> K["withLock"]
        F --> L["TOOL_SCHEMAS"]
        F --> M["publishVersion"]
        H --> N["reportActivity"]
    end

    style Natural_Language_Space fill:none,stroke:#000,stroke-width:1px
    style Code_Entity_Space fill:none,stroke:#000,stroke-width:1px
```
Sources: `live-delivery/test/access.test.mjs`, `live-delivery/test/lock.test.mjs`, `live-delivery/test/protocol.test.mjs`, `live-delivery/test/activity.test.mjs`

---

## 2. Native Codex and RPC Integration Tests

To verify live integration with OpenAI Codex agents and external process hooks, the test harness exercises subprocess supervision, JSON-RPC parsing resilience, execution tracing, and environment configuration.

*   **Native RPC Resilience**: `live-delivery/test/native-rpc.test.mjs` verifies that `NativeRpc` client processes can gracefully handle malformed stdout streams, unexpected lines, and partial JSON emissions without crashing the supervisory loop [live-delivery/test/native-rpc.test.mjs:9-32]().
*   **Process Supervision**: `live-delivery/test/process.test.mjs` tests OS-specific start-time tick parsing (`parseLinuxStartTime` and `parseDarwinStartTime`) and live tracking via `processStartTime` across platforms [live-delivery/test/process.test.mjs:11-53]().
*   **Execution Tracing**: `live-delivery/test/execution-events.test.mjs` validates trajectory tail merging, sensitive token redaction, and tool event aggregation [live-delivery/test/execution-events.test.mjs:9-166]().

### Diagram: Native Test Execution & RPC Flow
This diagram bridges the natural language concepts of agent RPC communication and process tracking to the exact classes and functions responsible for them.

```mermaid
sequenceDiagram
    participant T as "native-rpc.test.mjs"
    participant R as "NativeRpc"
    participant P as "ChildProcess"
    participant S as "processStartTime"

    T->>R: "new NativeRpc(...)"
    R->>P: "spawn subprocess"
    P-->>R: "stdout output (including malformed JSON)"
    R->>R: "parseLine / handle unexpected outputs"
    R-->>T: "resolved result JSON"
    
    T->>S: "processStartTime(pid)"
    S-->>T: "returns validated start ticks/timestamp"
```
Sources: `live-delivery/test/native-rpc.test.mjs`, `live-delivery/test/process.test.mjs`, `live-delivery/test/execution-events.test.mjs`

---

## 3. Playwright Browser Checks and Workbench Automation

Browser-side behavior, static asset bundling, origin probes, and interactive navigation are verified via automated browser checks.

*   **Browser Host Harness**: `live-delivery/test/browser-host.mjs` establishes a standalone workspace test fixture complete with multi-file sites (`site/assets/app.js`, `site/guide.html`) and exercises live publishing iterations and hook invocations [live-delivery/test/browser-host.mjs:1-130]().
*   **Python/Playwright Runner**: End-to-end browser workflows use Python scripts (`test/simple-browser.py`) combined with Playwright and Chromium to test UI rendering, dynamic state updates, and sandboxed preview behavior [.github/workflows/test.yml:39-44]().

Sources: `live-delivery/test/browser-host.mjs`, `.github/workflows/test.yml`

---

## 4. Test Helpers, Mocks, and Fixtures

Test suites rely on modular setup utilities to isolate temp directories, configure mock delivery servers, and handle request authorization.

*   **Fixture Scaffolding**: Tests like `access.test.mjs` and `activity.test.mjs` dynamically instantiate temporary workspaces with `fs.mkdtempSync` and tear them down using `t.after()` hooks [live-delivery/test/access.test.mjs:12-61](), [live-delivery/test/activity.test.mjs:11-38]().
*   **HTTP Client Helper**: `live-delivery/test/http-client.mjs` provides scoped token injection for test fetches, automatically applying `Bearer` headers for configured local test servers [live-delivery/test/http-client.mjs:1-14]().

Sources: `live-delivery/test/access.test.mjs`, `live-delivery/test/activity.test.mjs`, `live-delivery/test/http-client.mjs`

---

## 5. Continuous Integration (CI) Workflow

Continuous integration is managed via GitHub Actions in `.github/workflows/test.yml`. The test matrix runs across multiple operating systems to guarantee cross-platform compatibility.

### Pipeline Steps:
1.  **Environment Setup**: Checks out repository contents and sets up Node.js (v22) with npm caching [.github/workflows/test.yml:23-30]().
2.  **Dependencies & Verification**: Runs `npm ci`, build verification (`npm run verify`), and linter/formatter checks (`npm run format:check`) [.github/workflows/test.yml:31-33]().
3.  **Codex & Native Tests**: Installs the global OpenAI Codex package (`@openai/codex@0.166.0`), initializes native setup scripts, and executes protocol/workbench native checks [.github/workflows/test.yml:34-38]().
4.  **Browser Validation**: Sets up Python 3.12, installs Playwright dependencies, and executes browser-based smoke checks against built workbench artifacts [.github/workflows/test.yml:39-44]().

Sources: `.github/workflows/test.yml`

---

# Page: Contributing, Style and Governance

# Contributing, Style and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [docs/development.zh-CN.md](docs/development.zh-CN.md)
- [live-delivery/.prettierignore](live-delivery/.prettierignore)
- [live-delivery/.prettierrc.json](live-delivery/.prettierrc.json)
- [live-delivery/LICENSE](live-delivery/LICENSE)

</details>



## Purpose and Scope

This page defines the formal contribution guidelines, style standards, artifact hygiene, licensing, and maintenance governance for the `Qwen-Live-Delivery-Plugin`. It governs how contributors propose changes, maintain code formatting through Prettier, protect the repository from clutter using `.gitignore` rules, comply with the Apache-2.0 license, and execute releases through the validation harness.

Sources: [CONTRIBUTING.md:1-61](), [docs/development.zh-CN.md:1-105]()

---

## 1. Contribution Rules and Issue/PR Workflow

Contributions to the live delivery harness must focus on concrete problems, architectural improvements, or targeted bug fixes. New features, delivery-protocol modifications, or runtime dependencies require prior discussion via GitHub issues to evaluate scope and compatibility [CONTRIBUTING.md:1-4]().

Issue reporting utilizes structured YAML templates that enforce environment capture while protecting sensitive data. Bug reports require specifying expected versus actual behavior, reproduction steps, version details, and environment configurations [`.github/ISSUE_TEMPLATE/bug_report.yml:1-43`](). Contributors must ensure that execution logs, private API keys, workspace paths, and workbench access links are scrubbed before submission [`.github/ISSUE_TEMPLATE/bug_report.yml:8-9`]().

Pull requests must follow the project template, detailing the problem description, verification commands executed, and platform compatibility [`.github/PULL_REQUEST_TEMPLATE.md:1-15`]().

```mermaid
graph TD
    A["IssueCreation"] -->|".github/ISSUE_TEMPLATE/bug_report.yml"| B["IssueSubmission"]
    B --> C["CodeChangeAndImplementation"]
    C -->|".github/PULL_REQUEST_TEMPLATE.md"| D["PullRequestValidation"]
    D -->|"CONTRIBUTING.md"| E["MaintainerReviewAndMerge"]

    sub53_1["Natural Language Space"] --- sub53_2["Code Entity Space"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for contribution lifecycles.*

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-42](), [.github/PULL_REQUEST_TEMPLATE.md:1-14](), [CONTRIBUTING.md:1-42]()

---

## 2. Code Style and Formatting

Code style across the `live-delivery/` package is strictly enforced using Prettier. Configuration parameters are defined centrally in the package root to ensure deterministic output for JavaScript, TypeScript, and configuration assets [live-delivery/.prettierrc.json:1-4]().

The formatting rules enforce single-quote usage and a maximum print width of 100 characters:
* Single quotes (`"singleQuote": true`) [live-delivery/.prettierrc.json:2-2]()
* Print width boundary (`"printWidth": 100`) [live-delivery/.prettierrc.json:3-3]()

Files and directories exempted from formatting include build outputs, test compilation caches, third-party lock files, generated runtime scripts, and release archives [live-delivery/.prettierignore:1-11]().

```mermaid
graph TD
    A["FormattingRuleRequest"] -->|"live-delivery/.prettierrc.json"| B["PrettierExecutionEngine"]
    B -->|"live-delivery/.prettierignore"| C["ExclusionFilter"]
    C --> D["FormattedSourceCode"]

    sub53_3["Style Specification Space"] --- sub53_4["Code Entity Space"]
```
*Figure 2: Style specification to Prettier engine configuration mapping.*

Sources: [live-delivery/.prettierrc.json:1-4](), [live-delivery/.prettierignore:1-11]()

---

## 3. Gitignore Hygiene and Artifact Management

To prevent pollution of the source repository, the workspace enforces strict gitignore rules [.gitignore:1-17](). Build caches, dependency trees, local state records, and packaging artifacts are systematically excluded from version control.

The exclusion policy explicitly blocks:
* Dependency directories (`node_modules/`) [.gitignore:1-1]()
* Test build workspaces (`.test-build/`) [.gitignore:2-2]()
* Runtime state records (`.live-delivery/`) [.gitignore:3-3]()
* Packaging outputs and archives (`artifacts/`, `release/`, `*.tgz`, `*.zip`) [.gitignore:4-4,7-8,17-17]()
* Local execution logs and process IDs (`*.log`, `*.pid`) [.gitignore:5-6]()
* Environment and authentication secrets (`.env`, `.env.*`, `auth.json`, `config.toml`) [.gitignore:9-12]()
* Operating system metadata (`.DS_Store`) [.gitignore:13-13]()

Sources: [.gitignore:1-17]()

---

## 4. Licensing, Copyright, and Third-Party Attribution

The project is licensed under the Apache License, Version 2.0 [LICENSE:1-3](). All contributions submitted to the repository fall under these terms, granting a perpetual, worldwide, non-exclusive, royalty-free copyright and patent license [LICENSE:67-88]().

Contributors must ensure that:
* Modified files carry prominent notices stating changes were made [LICENSE:98-99]().
* All original copyright, patent, trademark, and attribution notices from the source form are retained [LICENSE:101-105]().
* Third-party code and assets retain their respective licenses and attribution notices [`.github/PULL_REQUEST_TEMPLATE.md:14-14`]().
* No credentials, private workspaces, or access logs are introduced [CONTRIBUTING.md:24-24]().

Sources: [LICENSE:1-126](), [CONTRIBUTING.md:24-45](), [.github/PULL_REQUEST_TEMPLATE.md:14-14]()

---

## 5. Governance, Review, and Release Maintenance

Maintainers oversee contribution reviews, compatibility evaluations, and release lifecycles [CONTRIBUTING.md:47-49](). When compatibility or saved user data formats change, decisions must be documented in issues or pull requests along with explicit migration paths [CONTRIBUTING.md:49-52]().

Before preparing a release, maintainers must execute comprehensive verification sweeps [docs/development.zh-CN.md:86-105]():
1. Synchronize version declarations across `package.json`, `.codex-plugin/plugin.json`, `src/core.ts`, `src/server.ts`, and `src/native-rpc.ts` [docs/development.zh-CN.md:90-90]().
2. Run clean builds, verification suites (`npm run verify`), format checks (`npm run format:check`), and security audits (`npm audit`) [docs/development.zh-CN.md:91-91]().
3. Validate against native Codex environments and unpackaged distribution bundles [docs/development.zh-CN.md:92-99]().

Published tags and release archives are immutable; any defects discovered post-release require incrementing the version identifier [docs/development.zh-CN.md:103-104](). Security vulnerabilities must be handled privately via the reporting channel defined in `SECURITY.md` [CONTRIBUTING.md:55-57]().

Sources: [CONTRIBUTING.md:47-61](), [docs/development.zh-CN.md:86-105]()

---

# Page: Security and Sandboxing

# Security and Sandboxing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [live-delivery/src/access.ts](live-delivery/src/access.ts)
- [live-delivery/src/policy.ts](live-delivery/src/policy.ts)

</details>



## Purpose and Scope

This page documents the security architecture, authentication mechanisms, sandbox isolation levels, and vulnerability reporting protocols for the Qwen-Live-Delivery-Plugin. It covers how the local HTTP workbench safeguards control access via URL fragments and secure cookies, the distinction between sandbox modes (`workspace-write` and `danger-full-access`), and the formal security policy for reporting issues.

Sources: [`SECURITY.md:1-14](), [`live-delivery/src/access.ts:1-151]()

---

## 1. Sandbox Modes: `workspace-write` vs `danger-full-access`

When Codex tasks are spawned within the local environment, they operate under configurable sandbox constraints to limit potential damage to the host system.

- **`workspace-write` (Default):** Codex tasks default to the `workspace-write` sandbox mode. This restricts file modification and command execution to the designated workspace directory, preventing arbitrary system-level changes or unconstrained command execution.
- **`danger-full-access`:** Explicitly enabling full access removes the sandbox limitations and per-command approvals. This mode should only be used in trusted, isolated environments (such as dedicated containers or secure VMs) since it grants the agent unrestricted system access.

```mermaid
graph TD
    A["CodexTaskLaunch"] -->|"Default Policy"| B["workspace-write"]
    A -->|"Explicit Configuration"| C["danger-full-access"]
    B -->|"Enforces Directory Bounds"| D["RestrictedWorkspace"]
    C -->|"Removes Sandbox and Approvals"| E["UnrestrictedSystemAccess"]
```
*Diagram 1: Natural Language to Code Entity mapping for sandbox privilege tiers.*

Sources: [`SECURITY.md:11-14]()

---

## 2. Workbench Access Control and Link Secrecy

The local HTTP workbench control plane exposes sensitive capabilities (operating Codex tasks, inspecting live delivery states). To prevent unauthorized access, the plugin implements a robust security layer centered around the `WorkbenchAccess` class defined in `live-delivery/src/access.ts`.

### Token Generation and Fragment Handling

Workbench access tokens are generated as 32-byte cryptographically secure random hexadecimal strings (`randomBytes(32).toString('hex')`) [live-delivery/src/access.ts:46-53]. 

To protect access tokens from leaking via HTTP request URLs, server logs, or `Referer` headers, the token is transmitted solely via the URL fragment identifier using the `accessLink` helper [live-delivery/src/access.ts:22-25]:

```typescript
export function accessLink(url: string, token?: string): string {
  return token ? `${url}#access=${token}` : url;
}
```

When a user opens the workbench link in their browser, the inline script embedded in `entryPage()` extracts the token from `location.hash`, strips the hash to keep it out of history state, and issues a `POST` request to `/api/access` [live-delivery/src/access.ts:27-42].

### Request Validation and Session Cookies

The `WorkbenchAccess.check()` method intercepts incoming HTTP requests to evaluate authentication state [live-delivery/src/access.ts:72-140]:

1. **API Access Exchange (`/api/access`):** Validates the posted token against the server instance token using timing-safe comparisons (`timingSafeEqual`) to prevent timing attacks [live-delivery/src/access.ts:5-11, 78-90]. Upon success, it issues an `HttpOnly`, `SameSite=Strict` session cookie (`cd_access_<hash>`) that expires after 12 hours (43,200 seconds) [live-delivery/src/access.ts:91-100].
2. **Session Validation:** Subsequent requests verify the `cd_access_` cookie or `Authorization: Bearer <token>` header against a cryptographically signed HMAC-SHA256 session signature (`sessionSignature`) [live-delivery/src/access.ts:58-70, 120-128].
3. **Preview Routing:** Sandboxed HTML previews use dedicated hash-based preview signatures (`previewSignature`) scoped to specific versions and IDs to allow safe asset rendering under restricted origins [live-delivery/src/access.ts:13-20, 103-119].

```mermaid
graph TD
    A["IncomingHttpRequest"] -->|"HasValidCookieOrBearer"| B["WorkbenchAccess.check"]
    A -->|"POST /api/access"| C["ReadRequestBody"]
    C -->|"TimingSafeEqual"| D["IssueSessionCookie"]
    B -->|"Authorized"| E["GrantAccess"]
    B -->|"Unauthorized"| F["DenyRequest401"]
```
*Diagram 2: Natural Language to Code Entity mapping for Workbench access validation (`WorkbenchAccess.check`).*

Sources: [`live-delivery/src/access.ts:1-151]()

---

## 3. Vulnerability Reporting and Security Policy

Security fixes target the latest release and the current development branch. 

### Reporting Private Vulnerabilities
- Report vulnerabilities privately through GitHub via **Security → Advisories → Report a vulnerability** (if enabled), or contact maintainers through private channels [SECURITY.md:5-8].
- Include affected versions, impact assessments, and minimal reproduction steps.
- Ensure all submitted reports have credentials, workbench access links, and private user data redacted [SECURITY.md:7].
- If no private channel is available, open a placeholder issue requesting a private channel without disclosing vulnerability specifics, coordinate disclosure, and immediately revoke any exposed credentials with their respective providers [SECURITY.md:9].

Sources: [`SECURITY.md:1-10]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [live-delivery/src/core.ts](live-delivery/src/core.ts)
- [live-delivery/src/state.ts](live-delivery/src/state.ts)
- [live-delivery/src/types.ts](live-delivery/src/types.ts)

</details>



## Purpose and Scope

This page defines the core terminology, architectural abstractions, and runtime entities used across the Qwen-Live-Delivery-Plugin codebase. Each term includes references to its implementation files, data structures, and functions, bridging natural language concepts to concrete code entities.

---

## Core Definitions and Code Pointers

### Live Delivery (Continuous Delivery for Agents)
The paradigm of running long-horizon AI coding tasks where the agent repeatedly stages and publishes incremental, usable versions instead of working inside an opaque "black box."
* **Code Pointers**: Implemented as a state machine managing active execution sessions under `[live-delivery/src/core.ts:1-194]()` and transition rules in `[live-delivery/src/engine.ts:1-9]()`.

### MCP (Model Context Protocol)
The standardized client-server protocol used by Codex and other agents to interact with tool surfaces. The plugin exposes its delivery capabilities via an MCP server interface.
* **Code Pointers**: Tool schemas and dispatch are structured around the core types defined in `[live-delivery/src/types.ts:1-216]()`.

### ld_* Tools (`ld_begin`, `ld_publish`, `ld_status`, `ld_done`)
The four primary MCP tools exposed to the agent:
1. `ld_begin`: Initializes or resumes a delivery session, sets budgets, and handles milestone planning [live-delivery/src/core.ts:85-147]().
2. `ld_publish`: Stages or publishes version snapshots with metadata, confidence levels, and check results [live-delivery/src/core.ts:54-66]().
3. `ld_status`: Reports current session health, budget usage, and pending feedback.
4. `ld_done`: Finalizes the task and writes summary states.
* **Code Pointers**: Core operational handlers for these tools reside in `[live-delivery/src/core.ts:1-566]()`.

### Work Floor
The minimum progress or delivery policy enforced by the engine to ensure agents do not stall or spin indefinitely without producing verifiable artifacts.
* **Code Pointers**: Evaluated via `meetsWorkFloor` and summarized via `workFloorSummary` in `[live-delivery/src/core.ts:1-9]()` and `[live-delivery/src/types.ts:27-60]`.

### Plan Revision
An incremental update to the task's milestone roadmap, tracking changes made by either the user or the agent during execution.
* **Code Pointers**: Computed and tracked via `planRevision` and `CdPlanUpdate` in `[live-delivery/src/core.ts:39]()` and `[live-delivery/src/types.ts:91-98]()`.

### Rolling Plan
A dynamic execution mode (`planMode: 'rolling'`) where milestones and timelines are continuously revised based on actual implementation results rather than fixed upfront specifications.
* **Code Pointers**: Defined in `[live-delivery/src/types.ts:134]()` and governed by validation checks in `[live-delivery/src/core.ts:98]`.

### Feedback Receipt
A record representing user input or feedback injected into the agent's context queue during task execution or upon resume.
* **Code Pointers**: Modeled by the `CdFeedback` type in `[live-delivery/src/types.ts:108-118]()`.

### Stop Request
A control flag triggered by the user or when the time budget is exhausted, signaling the engine to wrap up the active task safely.
* **Code Pointers**: Tracked via `stopRequest` in `[live-delivery/src/types.ts:175-180]()`.

### Workbench
The local HTTP control plane and browser frontend that lets users inspect progress, review version snapshots, adjust time budgets, and send feedback.
* **Code Pointers**: Frontend assets and HTTP routing manage sessions under `[live-delivery/src/state.ts:74-99]()`.

### Session Key
A unique identifier separating execution contexts and mapping a host session to its corresponding Continuous Delivery state record.
* **Code Pointers**: Derived via `sessionKeyFor` and active index lookups in `[live-delivery/src/core.ts:10]()` and `[live-delivery/src/state.ts:74-82]()`.

### Time Budget
The total allocated working duration for a delivery task, measured in seconds (or parsed from human-readable strings like `12m`), driving deadline calculations and budget exhaustion checks.
* **Code Pointers**: Stored as `timeBudgetSec` in `[live-delivery/src/types.ts:214]()`.

### Snapshot
An immutable collection of deliverable files frozen under a specific version directory when an artifact is published.
* **Code Pointers**: Path resolution and listing handled by `versionDir` and `listVersionFiles` in `[live-delivery/src/state.ts:104-124]()`.

### Preview Entry
An optional designated file path within an artifact (`previewEntry`) used by the workbench to render live previews of delivered web apps or documents.
* **Code Pointers**: Defined in `[live-delivery/src/types.ts:49]()`.

### Hook Trust
The mechanism by which lifecycle hooks process user prompts, intercept tool calls, and inject feedback into agent turns while respecting security boundaries.
* **Code Pointers**: Configured through plugin manifests and evaluated in runtime hook scripts.

### Sandbox Modes
Execution boundary levels determining whether tasks run with restricted workspace write permissions (`workspace-write`) or full host access (`danger-full-access`).
* **Code Pointers**: Governed by the `QWEN_LD_TASK_SANDBOX` environment variable as described in `[README.md:33]()`.

---

## Natural Language to Code Entity Mapping

The following diagrams illustrate how abstract system concepts map to concrete modules, functions, and data structures in the codebase.

### Diagram 1: Delivery Lifecycle & State Entities

```mermaid
graph TD
    NL_BEGIN["Natural Language: Begin Task"] --> CODE_BEGIN["live-delivery/src/core.ts:beginCd()"]
    NL_SESSION["Natural Language: Session Key"] --> CODE_SESSION["live-delivery/src/config.ts:sessionKeyFor()"]
    NL_SNAPSHOT["Natural Language: Snapshot / Artifact"] --> CODE_VERSION["live-delivery/src/state.ts:versionDir()"]
    NL_WORKFLOOR["Natural Language: Work Floor"] --> CODE_FLOOR["live-delivery/src/engine.ts:meetsWorkFloor()"]
    
    CODE_BEGIN --> CODE_STATE["live-delivery/src/types.ts:CdReleaseState"]
    CODE_SESSION --> CODE_STATE
    CODE_VERSION --> CODE_ART["live-delivery/src/types.ts:CdArtifact"]
    CODE_FLOOR --> CODE_STATE
    
    sub5["Sources: live-delivery/src/core.ts, live-delivery/src/state.ts, live-delivery/src/types.ts"]
```
Sources: [live-delivery/src/core.ts:1](), [live-delivery/src/state.ts:22](), [live-delivery/src/types.ts:1]()

### Diagram 2: Control & Configuration Entities

```mermaid
graph TD
    NL_BUDGET["Natural Language: Time Budget"] --> CODE_BUDGET["live-delivery/src/types.ts:CdReleaseState.timeBudgetSec"]
    NL_STOP["Natural Language: Stop Request"] --> CODE_STOP["live-delivery/src/types.ts:CdReleaseState.stopRequest"]
    NL_FEEDBACK["Natural Language: Feedback Receipt"] --> CODE_FB["live-delivery/src/types.ts:CdFeedback"]
    NL_SANDBOX["Natural Language: Sandbox Modes"] --> CODE_SB["README.md:QWEN_LD_TASK_SANDBOX"]
    
    CODE_BUDGET --> CODE_ENGINE["live-delivery/src/engine.ts:isBudgetExhausted()"]
    CODE_STOP --> CODE_CORE["live-delivery/src/core.ts:beginCd()"]
    CODE_FB --> CODE_CORE
    
    sub6["Sources: live-delivery/src/types.ts, live-delivery/src/core.ts, README.md"]
```
Sources: [live-delivery/src/types.ts:1](), [live-delivery/src/core.ts:1](), [README.md:1]()