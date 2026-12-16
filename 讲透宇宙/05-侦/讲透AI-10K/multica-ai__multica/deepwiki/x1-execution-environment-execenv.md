<!-- source: DeepWiki mcp.deepwiki.com · repo multica-ai/multica · extra page Execution Environment (execenv) · fetched 2026-11-19 -->

# Execution Environment (execenv)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/content/docs/project-resources.ja.mdx](apps/docs/content/docs/project-resources.ja.mdx)
- [apps/docs/content/docs/project-resources.ko.mdx](apps/docs/content/docs/project-resources.ko.mdx)
- [apps/docs/content/docs/project-resources.mdx](apps/docs/content/docs/project-resources.mdx)
- [apps/docs/content/docs/project-resources.zh.mdx](apps/docs/content/docs/project-resources.zh.mdx)
- [server/cmd/multica/cmd_comment_receipt_test.go](server/cmd/multica/cmd_comment_receipt_test.go)
- [server/internal/daemon/client.go](server/internal/daemon/client.go)
- [server/internal/daemon/daemon.go](server/internal/daemon/daemon.go)
- [server/internal/daemon/daemon_test.go](server/internal/daemon/daemon_test.go)
- [server/internal/daemon/execenv/codex_home.go](server/internal/daemon/execenv/codex_home.go)
- [server/internal/daemon/execenv/codex_home_link.go](server/internal/daemon/execenv/codex_home_link.go)
- [server/internal/daemon/execenv/codex_home_link_test.go](server/internal/daemon/execenv/codex_home_link_test.go)
- [server/internal/daemon/execenv/codex_home_link_windows.go](server/internal/daemon/execenv/codex_home_link_windows.go)
- [server/internal/daemon/execenv/codex_home_sessions_test.go](server/internal/daemon/execenv/codex_home_sessions_test.go)
- [server/internal/daemon/execenv/codex_real_home_test.go](server/internal/daemon/execenv/codex_real_home_test.go)
- [server/internal/daemon/execenv/codex_sandbox.go](server/internal/daemon/execenv/codex_sandbox.go)
- [server/internal/daemon/execenv/codex_windows_sandbox_integration_test.go](server/internal/daemon/execenv/codex_windows_sandbox_integration_test.go)
- [server/internal/daemon/execenv/context.go](server/internal/daemon/execenv/context.go)
- [server/internal/daemon/execenv/execenv.go](server/internal/daemon/execenv/execenv.go)
- [server/internal/daemon/execenv/execenv_test.go](server/internal/daemon/execenv/execenv_test.go)
- [server/internal/daemon/execenv/gitroot_lock.go](server/internal/daemon/execenv/gitroot_lock.go)
- [server/internal/daemon/execenv/gitroot_lock_test.go](server/internal/daemon/execenv/gitroot_lock_test.go)
- [server/internal/daemon/execenv/isolation.go](server/internal/daemon/execenv/isolation.go)
- [server/internal/daemon/execenv/isolation_test.go](server/internal/daemon/execenv/isolation_test.go)
- [server/internal/daemon/execenv/isolation_unix.go](server/internal/daemon/execenv/isolation_unix.go)
- [server/internal/daemon/execenv/isolation_unix_test.go](server/internal/daemon/execenv/isolation_unix_test.go)
- [server/internal/daemon/execenv/isolation_windows.go](server/internal/daemon/execenv/isolation_windows.go)
- [server/internal/daemon/execenv/isolation_windows_test.go](server/internal/daemon/execenv/isolation_windows_test.go)
- [server/internal/daemon/execenv/local_worktree.go](server/internal/daemon/execenv/local_worktree.go)
- [server/internal/daemon/execenv/local_worktree_delivery_repair_test.go](server/internal/daemon/execenv/local_worktree_delivery_repair_test.go)
- [server/internal/daemon/execenv/local_worktree_test.go](server/internal/daemon/execenv/local_worktree_test.go)
- [server/internal/daemon/execenv/openclaw_config.go](server/internal/daemon/execenv/openclaw_config.go)
- [server/internal/daemon/execenv/openclaw_config_cache.go](server/internal/daemon/execenv/openclaw_config_cache.go)
- [server/internal/daemon/execenv/openclaw_config_cache_test.go](server/internal/daemon/execenv/openclaw_config_cache_test.go)
- [server/internal/daemon/execenv/openclaw_config_test.go](server/internal/daemon/execenv/openclaw_config_test.go)
- [server/internal/daemon/execenv/openclaw_config_timeout_test.go](server/internal/daemon/execenv/openclaw_config_timeout_test.go)
- [server/internal/daemon/execenv/openclaw_mcp_real_integration_test.go](server/internal/daemon/execenv/openclaw_mcp_real_integration_test.go)
- [server/internal/daemon/execenv/openclaw_process_tree_test.go](server/internal/daemon/execenv/openclaw_process_tree_test.go)
- [server/internal/daemon/execenv/openclaw_real_integration_test.go](server/internal/daemon/execenv/openclaw_real_integration_test.go)
- [server/internal/daemon/execenv/openclaw_shim.go](server/internal/daemon/execenv/openclaw_shim.go)
- [server/internal/daemon/execenv/openclaw_shim_test.go](server/internal/daemon/execenv/openclaw_shim_test.go)
- [server/internal/daemon/execenv/openclaw_shim_windows_test.go](server/internal/daemon/execenv/openclaw_shim_windows_test.go)
- [server/internal/daemon/execenv/reply_instructions.go](server/internal/daemon/execenv/reply_instructions.go)
- [server/internal/daemon/execenv/reply_instructions_shell_test.go](server/internal/daemon/execenv/reply_instructions_shell_test.go)
- [server/internal/daemon/execenv/reply_instructions_test.go](server/internal/daemon/execenv/reply_instructions_test.go)
- [server/internal/daemon/execenv/runtime_config.go](server/internal/daemon/execenv/runtime_config.go)
- [server/internal/daemon/execenv/runtime_config_kind.go](server/internal/daemon/execenv/runtime_config_kind.go)
- [server/internal/daemon/execenv/runtime_config_kind_test.go](server/internal/daemon/execenv/runtime_config_kind_test.go)
- [server/internal/daemon/execenv/runtime_config_sections.go](server/internal/daemon/execenv/runtime_config_sections.go)
- [server/internal/daemon/execenv/runtime_config_test.go](server/internal/daemon/execenv/runtime_config_test.go)
- [server/internal/daemon/prompt.go](server/internal/daemon/prompt.go)
- [server/internal/daemon/prompt_test.go](server/internal/daemon/prompt_test.go)
- [server/internal/daemon/types.go](server/internal/daemon/types.go)
- [server/internal/daemon/worktree_delivery_repair_supplement_test.go](server/internal/daemon/worktree_delivery_repair_supplement_test.go)
- [server/internal/daemon/worktree_delivery_repair_test.go](server/internal/daemon/worktree_delivery_repair_test.go)
- [server/internal/handler/agent.go](server/internal/handler/agent.go)
- [server/internal/handler/chat.go](server/internal/handler/chat.go)
- [server/internal/handler/daemon.go](server/internal/handler/daemon.go)
- [server/internal/handler/daemon_test.go](server/internal/handler/daemon_test.go)
- [server/internal/service/task.go](server/internal/service/task.go)
- [server/pkg/db/generated/agent.sql.go](server/pkg/db/generated/agent.sql.go)
- [server/pkg/db/generated/chat.sql.go](server/pkg/db/generated/chat.sql.go)
- [server/pkg/db/generated/models.go](server/pkg/db/generated/models.go)
- [server/pkg/db/queries/agent.sql](server/pkg/db/queries/agent.sql)
- [server/pkg/db/queries/chat.sql](server/pkg/db/queries/chat.sql)

</details>



## Purpose and Scope
The `execenv` package, located at `server/internal/daemon/execenv/`, manages the preparation and resolution of isolated execution environments for individual agent tasks run by the Multica daemon. Each agent task is assigned a unique root directory containing its working copy, contextual runtime configuration files, injected meta skills and reply instructions, and sandbox configurations. This infrastructure ensures task identity stability, isolates concurrent runs, and supplies provider-specific runtime integration files such as `CLAUDE.md` and `AGENTS.md` [server/internal/daemon/execenv/execenv.go:1-127](), [server/internal/daemon/execenv/context.go:1-87]().

---

## 1. Root Directory Resolution and Task Identity (`ResolveRootDir` and `PredictRootDir`)
Agent execution environments are provisioned as physical directories under a configured `WorkspacesRoot` on the host filesystem. Critical to correct operation is stable directory identity for a task root, which must not change even if task metadata like workspace slug or issue key is later renamed or adjusted.

- **`PredictRootDir`** computes the canonical directory path based on workspace and task identifiers. It concatenates slugified workspace names and issue identifiers with short IDs derived from UUIDs to produce a readable yet stable physical path [server/internal/daemon/execenv/execenv_test.go:43-65]().
- **`ResolveRootDir`** finalizes the task root directory identity, adopting any existing owned root or cleaning up partial state if interrupted. Once a root directory is frozen for a task, further metadata changes like renaming the workspace slug or issue key do not cause the root dir to move [server/internal/daemon/execenv/execenv_test.go:67-213]().

Additionally, at the root of `WorkspacesRoot`, a marker file `.multica/daemon_task_context.json` is created to bind the directory to the daemon's ownership, preventing sandbox escape scenarios [server/internal/daemon/execenv/context.go:33-87]().

```mermaid
flowchart TD
    TaskClaim["Task Claim"] --> ResolveRootDir["execenv.ResolveRootDir"]
    ResolveRootDir --> RootExists{"Root Exists?"}
    RootExists -->|Yes| VerifyOwnership["Verify Ownership via writeEnvRootOwner"]
    RootExists -->|No| EstimateRoot["Estimate Root via PredictRootDir"]
    VerifyOwnership --> CreateRoot["Create or Link Root Directory"]
    EstimateRoot --> CreateRoot
    CreateRoot --> WorkspaceMarker["EnsureWorkspacesRootMarker (.multica/daemon_task_context.json)"]

    subgraph CodeEntitySpace
        ResolveRootDirFunc["ResolveRootDir()"]
        PredictRootDirFunc["PredictRootDir()"]
        PrepareFunc["Prepare()"]
        ContextMarker["EnsureWorkspacesRootMarker()"]
    end
    
    click ResolveRootDirFunc href "server/internal/daemon/execenv/execenv.go"
    click PredictRootDirFunc href "server/internal/daemon/execenv/execenv.go"
    click PrepareFunc href "server/internal/daemon/execenv/execenv.go"
    click ContextMarker href "server/internal/daemon/execenv/context.go"
```

Sources: `server/internal/daemon/execenv/execenv.go`, `server/internal/daemon/execenv/execenv_test.go`, `server/internal/daemon/execenv/context.go`

---

## 2. Environment Isolation and Sidecar Files
The core orchestration happens in `Prepare`, which sets up the full execution environment for a task:

- **Working Directory Configuration**: Supports multiple modes:
  - **In-place local directories** (`LocalWorkDir`): The agent runs directly in a user-supplied directory without copying [server/internal/daemon/execenv/execenv.go:76-83]().
  - **Local worktrees** (`LocalWorktree`): For isolated, concurrent agent runs on the same repo, the daemon creates per-task git worktrees nested inside the environment root [server/internal/daemon/execenv/execenv.go:84-90]().
- **Sidecar Files and Context Markers**: Writes injected context markers such as `.multica/execution_context.json` with task metadata and provider-native skill directories under the working directory [server/internal/daemon/execenv/context.go:121-142]().

Sources: `server/internal/daemon/execenv/execenv.go`, `server/internal/daemon/execenv/context.go`

---

## 3. Runtime Config Injection and Meta Skill Files (`CLAUDE.md`, `AGENTS.md`)
Multica injects runtime metadata and instructions into agent directories through runtime config files native to each provider via `InjectRuntimeConfig` [server/internal/daemon/execenv/runtime_config.go:1-167]().

- **Provider-to-Filename Mapping**:
  - *Claude*: `{workDir}/CLAUDE.md`
  - *CodeBuddy*: `{workDir}/CODEBUDDY.md`
  - *Codex, Copilot, OpenCode, CodeArts*: `{workDir}/AGENTS.md`
- **Idempotent Managed Markers**: Enclosed within HTML comment markers (`<!-- BEGIN MULTICA-RUNTIME (auto-managed; do not edit) -->` and `<!-- END MULTICA-RUNTIME -->`) to preserve user-editable content [server/internal/daemon/execenv/runtime_config.go:16-52]().
- **Brief Generation**: Assembled via `buildMetaSkillContentSlim` in `runtime_config_sections.go`, classifying task kinds and writing modular sections (Background Task Safety, Available Commands, Issue Formatting, etc.) [server/internal/daemon/execenv/runtime_config_sections.go:1-104]().
- **Sanitization Utilities**: `sanitizeNameForBriefMarkdown` and `sanitizeEmailForBrief` protect against prompt injection and markdown structure corruption [server/internal/daemon/execenv/runtime_config.go:60-117]().

```mermaid
flowchart TD
    PrepareCall["execenv.Prepare()"] --> InjectConfig["InjectRuntimeConfig()"]
    InjectConfig --> ClassifyTask["classifyTask()"]
    ClassifyTask --> BuildBrief["buildMetaSkillContentSlim()"]
    BuildBrief --> WriteHeader["writeHeader()"]
    BuildBrief --> WriteSafety["writeBackgroundTaskSafetySlim()"]
    WriteSafety --> TargetFile["Write to target file CLAUDE.md or AGENTS.md"]
    
    subgraph CodeEntitySpace
        PrepareSymbol["Prepare()"]
        InjectConfigSymbol["InjectRuntimeConfig()"]
        ClassifyTaskSymbol["classifyTask()"]
        BuildBriefSymbol["buildMetaSkillContentSlim()"]
        TargetFileSymbol["runtime config target files"]
    end

    click PrepareSymbol href "server/internal/daemon/execenv/execenv.go"
    click InjectConfigSymbol href "server/internal/daemon/execenv/runtime_config.go"
    click ClassifyTaskSymbol href "server/internal/daemon/execenv/runtime_config_kind.go"
    click BuildBriefSymbol href "server/internal/daemon/execenv/runtime_config_sections.go"
```

Sources: `server/internal/daemon/execenv/runtime_config.go`, `server/internal/daemon/execenv/runtime_config_sections.go`, `server/internal/daemon/execenv/runtime_config_kind.go`

---

## 4. Prompt Building and Run-Scoped Context (`perTurnContextBlocks`)
Multica separates stable runtime briefs from frequently changing run-scoped context blocks appended per turn to maximize prompt caching efficiency [server/internal/daemon/prompt.go:50-75]().

- **`perTurnContextBlocks(task, opts)`** dynamically compiles shared local directory warnings, worktree replay conflicts, session continuity notices, initiator user identity blocks, connected apps overlays, and joined wakeup notes [server/internal/daemon/prompt.go:63-76]().
- **Prompt Option Flags**: `WithSharedLocalDirectory()`, `WithWorktreeReplayConflicts()`, and `WithWorktreeBranch()` tune per-turn prompt copy [server/internal/daemon/prompt.go:116-150]().

Sources: `server/internal/daemon/prompt.go`

---

## 5. Reply Instructions and Comment Hints
The daemon supplies agents with clear reply instructions and command-line snippets to safely produce comments and output in issues.

- **Reply Instructions**: Agents write reply content to `./reply.md` and invoke:
  ```bash
  multica issue comment add --content-file ./reply.md
  ```
  This prevents shell injection and Windows PowerShell ASCII truncation issues [server/internal/daemon/execenv/reply_instructions.go:1-85](), [server/internal/daemon/execenv/reply_instructions_test.go:20-165]().
- **Comment Delta Hints**: `BuildNewCommentsHint` and `BuildResumedCommentsHint` produce CLI snippets scanning only for comments missing since the last turn [server/internal/daemon/execenv/reply_instructions.go:57-121]().

Sources: `server/internal/daemon/execenv/reply_instructions.go`, `server/internal/daemon/execenv/reply_instructions_test.go`

---

## 6. Codex Home, Sandbox, and OpenClaw Configuration
Specialized home directories and injected JSON configurations support isolated task environments:

- **Codex Home**: Managed via `codex_home.go`, establishing a persistent `CODEX_HOME` directory symlink for credentials (`auth.json`), while overlaying per-task config files (`config.toml`, `instructions.md`) and isolating session histories [server/internal/daemon/execenv/codex_home.go:15-94]().
- **OpenClaw Config**: Synthesizes JSON configuration files pinned to workspace IDs and gateway endpoints for the OpenClaw provider [server/internal/daemon/execenv/openclaw_config.go:1-100]().

Sources: `server/internal/daemon/execenv/codex_home.go`, `server/internal/daemon/execenv/openclaw_config.go`

---

