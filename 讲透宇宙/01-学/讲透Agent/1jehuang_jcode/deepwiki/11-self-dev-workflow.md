<!-- source: DeepWiki mcp.deepwiki.com · repo 1jehuang/jcode · page 11 Self-Dev Workflow · fetched 2026-11-13 -->

# Self-Dev Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/server/util.rs](crates/jcode-app-core/src/server/util.rs)
- [crates/jcode-app-core/src/tool/selfdev/build_queue.rs](crates/jcode-app-core/src/tool/selfdev/build_queue.rs)
- [crates/jcode-app-core/src/tool/selfdev/mod.rs](crates/jcode-app-core/src/tool/selfdev/mod.rs)
- [crates/jcode-app-core/src/tool/selfdev/reload.rs](crates/jcode-app-core/src/tool/selfdev/reload.rs)
- [crates/jcode-app-core/src/tool/selfdev/tests.rs](crates/jcode-app-core/src/tool/selfdev/tests.rs)
- [crates/jcode-build-support/src/lib.rs](crates/jcode-build-support/src/lib.rs)
- [crates/jcode-build-support/src/paths.rs](crates/jcode-build-support/src/paths.rs)
- [crates/jcode-build-support/src/tests.rs](crates/jcode-build-support/src/tests.rs)
- [crates/jcode-config-types/Cargo.toml](crates/jcode-config-types/Cargo.toml)
- [crates/jcode-selfdev-types/Cargo.toml](crates/jcode-selfdev-types/Cargo.toml)
- [crates/jcode-selfdev-types/src/lib.rs](crates/jcode-selfdev-types/src/lib.rs)

</details>



## Purpose and Scope

The self-dev workflow is a built-in operational loop that enables `jcode` to manage its own development lifecycle. It permits the agent to build, test, and hot-reload the running binary using canary builds, prompt overlays [crates/jcode-base/src/prompt/selfdev_mode.txt:1-27](), and background task queues [crates/jcode-app-core/src/tool/selfdev/mod.rs:115-150](). 

This is a parent page providing a high-level overview of the self-development subsystems. For detailed explanations, see:
- [Canary Build and Hot-Reload](#11.1)
- [Prompts, Skills and Prompt Overlays](#11.2)

Sources: [crates/jcode-app-core/src/tool/selfdev/mod.rs:1-12](), [crates/jcode-base/src/prompt/selfdev_mode.txt:1-27]()

---

## Canary Build and Hot-Reload

The self-dev tooling manages compilation queues, binary path resolution [crates/jcode-build-support/src/paths.rs:13-53](), and safe daemon process replacement without stranding connected clients [crates/jcode-app-core/src/server/util.rs:102-140](). Agents interact with this layer through `SelfDevTool`, queuing builds (`BuildRequest`) and waiting on turn locks before executing reloads [crates/jcode-app-core/src/tool/selfdev/build_queue.rs:29-86]().

For detailed coverage of canary session detection, build queues, path resolution, hot execution handoffs, reload state preservation, and debug socket commands, see [Canary Build and Hot-Reload](#11.1).

### Natural Language to Code Entities: Canary Build and Reload
```mermaid
graph TD
    NL_Intent["User_Or_Agent_Canary_Build_Intent"] --> CE_Tool["SelfDevTool"]
    NL_Queue["Background_Build_Queue"] --> CE_Req["BuildRequest"]
    NL_Reload["Hot_Reload_And_Handoff"] --> CE_Exec["reload_exec_target"]
    CE_Tool --> CE_Req
    CE_Req --> CE_Exec
```
Sources: [crates/jcode-app-core/src/tool/selfdev/mod.rs:38-68](), [crates/jcode-app-core/src/server/util.rs:102-114](), [crates/jcode-app-core/src/tool/selfdev/build_queue.rs:29-86]()

---

## Prompts, Skills and Prompt Overlays

Agent behavior during self-development is governed by prompt assembly modules (`crates/jcode-base/src/prompt.rs`) and selfdev mode prompt overlays (`crates/jcode-base/src/prompt/selfdev_mode.txt`). Repository rules specified in `AGENTS.md` and `CLAUDE.md` define scoping policies, build channel paths, and verification workflows [AGENTS.md:1-22]().

For detailed coverage of system prompt assembly, prompt overlays, swarm prompt definitions, project instruction conventions (`AGENTS.md`), and the skills registry, see [Prompts, Skills and Prompt Overlays](#11.2).

### Natural Language to Code Entities: Prompt and Overlay Assembly
```mermaid
graph TD
    NL_Prompt["System_Prompt_Instructions"] --> CE_Default["DEFAULT_SYSTEM_PROMPT"]
    NL_Steering["Selfdev_Mode_Steering"] --> CE_Load["load_base_system_prompt"]
    NL_Guidelines["Repository_Guidelines"] --> CE_Agents["load_agents_md_files_from_dir"]
    CE_Default --> CE_Load
    CE_Load --> CE_Agents
```
Sources: [crates/jcode-base/src/prompt.rs:7-32](), [crates/jcode-base/src/prompt_tests.rs:136-164](), [AGENTS.md:1-22]()

---

