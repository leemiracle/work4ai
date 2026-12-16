<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Live-Delivery-Plugin · page 1 Overview · fetched 2026-11-18 -->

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

