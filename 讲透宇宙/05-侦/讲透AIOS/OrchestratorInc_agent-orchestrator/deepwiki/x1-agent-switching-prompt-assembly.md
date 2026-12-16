<!-- source: DeepWiki mcp.deepwiki.com · repo OrchestratorInc/agent-orchestrator · extra page Agent Switching & Prompt Assembly · fetched 2026-11-16 -->

# Agent Switching & Prompt Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/internal/cli/preview.go](backend/internal/cli/preview.go)
- [backend/internal/cli/preview_test.go](backend/internal/cli/preview_test.go)
- [backend/internal/session_manager/agent_switching.go](backend/internal/session_manager/agent_switching.go)
- [backend/internal/session_manager/agent_switching_chat.go](backend/internal/session_manager/agent_switching_chat.go)
- [backend/internal/session_manager/agent_switching_test.go](backend/internal/session_manager/agent_switching_test.go)
- [backend/internal/session_manager/prompt.go](backend/internal/session_manager/prompt.go)
- [backend/internal/session_manager/prompt_test.go](backend/internal/session_manager/prompt_test.go)
- [backend/internal/skillassets/skillassets_test.go](backend/internal/skillassets/skillassets_test.go)
- [backend/internal/skillassets/using-ao/SKILL.md](backend/internal/skillassets/using-ao/SKILL.md)
- [backend/internal/skillassets/using-ao/commands/preview.md](backend/internal/skillassets/using-ao/commands/preview.md)
- [backend/internal/skillassets/using-ao/commands/report.md](backend/internal/skillassets/using-ao/commands/report.md)
- [backend/internal/skillassets/using-ao/commands/session.md](backend/internal/skillassets/using-ao/commands/session.md)
- [backend/internal/skillassets/using-ao/references.md](backend/internal/skillassets/using-ao/references.md)
- [backend/internal/storage/sqlite/store/agent_switching_store.go](backend/internal/storage/sqlite/store/agent_switching_store.go)
- [backend/internal/storage/sqlite/store/agent_switching_store_test.go](backend/internal/storage/sqlite/store/agent_switching_store_test.go)
- [frontend/e2e/session-terminal-focus.spec.ts](frontend/e2e/session-terminal-focus.spec.ts)
- [frontend/src/docs/content/cli.mdx](frontend/src/docs/content/cli.mdx)
- [frontend/src/docs/content/examples.mdx](frontend/src/docs/content/examples.mdx)
- [frontend/src/renderer/components/SessionActionsMenu.switch-agent.test.tsx](frontend/src/renderer/components/SessionActionsMenu.switch-agent.test.tsx)
- [frontend/src/renderer/components/SwitchAgentDialog.test.tsx](frontend/src/renderer/components/SwitchAgentDialog.test.tsx)
- [frontend/src/renderer/components/SwitchAgentDialog.tsx](frontend/src/renderer/components/SwitchAgentDialog.tsx)
- [frontend/src/renderer/components/TerminalSwitchAgentButton.test.tsx](frontend/src/renderer/components/TerminalSwitchAgentButton.test.tsx)
- [frontend/src/renderer/components/TerminalSwitchAgentButton.tsx](frontend/src/renderer/components/TerminalSwitchAgentButton.tsx)
- [frontend/src/renderer/components/ui/context-menu.tsx](frontend/src/renderer/components/ui/context-menu.tsx)
- [frontend/src/renderer/components/ui/dropdown-menu.tsx](frontend/src/renderer/components/ui/dropdown-menu.tsx)
- [frontend/src/renderer/components/ui/menu-focus.test.tsx](frontend/src/renderer/components/ui/menu-focus.test.tsx)
- [frontend/src/renderer/components/ui/menu-focus.ts](frontend/src/renderer/components/ui/menu-focus.ts)
- [frontend/src/renderer/hooks/useAgentSwitchProviderCatalogs.test.tsx](frontend/src/renderer/hooks/useAgentSwitchProviderCatalogs.test.tsx)
- [frontend/src/renderer/hooks/useAgentSwitchProviderCatalogs.ts](frontend/src/renderer/hooks/useAgentSwitchProviderCatalogs.ts)
- [frontend/src/renderer/hooks/useAgentSwitches.test.ts](frontend/src/renderer/hooks/useAgentSwitches.test.ts)
- [frontend/src/renderer/hooks/useAgentSwitches.ts](frontend/src/renderer/hooks/useAgentSwitches.ts)
- [frontend/src/renderer/hooks/useSwitchAgent.test.tsx](frontend/src/renderer/hooks/useSwitchAgent.test.tsx)
- [packages/product-ui/src/GithubAvatar.tsx](packages/product-ui/src/GithubAvatar.tsx)
- [packages/product-ui/src/index.ts](packages/product-ui/src/index.ts)

</details>



This section (2.2.1) provides a deep technical overview of the Agent Switching saga, handoff mechanism, prompt assembly process, and injection of skill assets into sessions within the AO backend. It details how the system gracefully migrates active sessions between different agent harnesses, constructs system and task prompts with injected project and orchestrator rules, and manages injected assets ("skills") vital for session orchestration and capabilities.

---

## Purpose and Scope

Orchestrator.inc employs multiple AI-based agent harnesses ("workers") to perform coding-related tasks. The system architecture supports switching between these agent harnesses dynamically during session lifetime, enabling flexible AI tooling upgrades, fallback, or capability expansions without losing session continuity. Integral to this is constructing comprehensive prompts embedding context, project rules, and orchestrator coordination instructions.

This page explains the:

- **Agent switch saga:** How the backend daemon admits, coordinates, and completes durable agent switch operations with strict ownership and recovery semantics.
- **Handoff strategy:** How session state, user context, and semantic conversation facts are transferred reliably between a source and target agent.
- **Prompt assembly:** Construction of task-specific and system-level prompts that orchestrate agent behavior and encapsulate project policies.
- **Skill asset injection:** Provisioning of embedded skill assets into sessions to enrich capabilities and provide command and workflow guidance.

---

## 1. Agent Switching Saga

The agent switching process is implemented in the `sessionmanager` package, primarily in the file `backend/internal/session_manager/agent_switching.go`. It implements a durable saga that:

- Admits agent switch requests with idempotency protections (`SwitchAgentConfig`).
- Creates a durable switch record in the database.
- Coordinates handoff phases: preparing handoff, stopping the source agent, starting the target agent with context transfer, and verifying completion.
- Uses concurrency-safe synchronization and error handling to avoid conflicting transitions.

**Key Types and Functions:**

- `SwitchAgentConfig` (lines 54-58): Captures user-requested target harness, model, and a unique idempotency key to prevent duplicate switches.
- `admittedAgentSwitch` (lines 60-71): Encapsulates a fully resolved switch containing source/target agents, session and project metadata, and source environment variables.
- `preparedTargetActivation` (lines 73-85): Holds the status needed to activate the target agent process with prepared launch config, prompts, environment, and expected generation IDs.
- `SwitchAgent()` (lines 99-129): Orchestrates admission, durable registration, and initiation of the switch worker.
- `RecoverAgentSwitch()` (lines 131-168): Handles recovery of durable switches that require source-side recovery only, ensuring fidelity after daemon or session restarts.

### Durable State Transitions and Timers

Constants define:

- Polling and wait intervals for source stopping, handoff completion, and target native ID availability (`switchPollInterval`, `switchDurableBoundaryWait`, `switchSourceStopWait`, etc.).
- Size budgets for conversation fact snapshots during continuation (e.g., `handoffContinuationMaxBytes` limits total context size to 96KB).

### Continuation Protocol and Prompt Coordination

An embedded string constant `aoAgentContinuationProtocol` (lines 39-44) describes that continuation context is encoded inside a hidden `<ao-continuation>` block in prompts to the target agent.

A short visible coordinating prompt `aoTargetActivationPrompt` instructs the target how to proceed after resuming context.

The main switching flow transmits deterministic context, verified semantic reports, and transcript excerpts, cautioning agents to never blindly follow historic instructions but always verify them.

---

## 2. Prompt Construction and Assembly

Prompt construction logic is located in `backend/internal/session_manager/prompt.go`.

### Prompt Roles

Two main roles guide prompt generation:

- `sessionPromptRoleOrchestrator`: For orchestrator sessions managing workers.
- `sessionPromptRoleWorker`: For worker agent sessions executing tasks.

### Prompt Configurations

- `promptProject` (lines 17-26): Metadata about the project including repo URL, default branch, and internal flags.
- `taskPromptConfig` (lines 28-33): Contains role, base prompt string, issue ID, and issue context (e.g., GitHub issue text).
- `systemPromptConfig` (lines 35-43): Used to assemble a richly layered system prompt with injected rules, orchestrator session IDs, and extra sections.

### Important Prompt Builders

- `buildTaskPrompt(cfg taskPromptConfig) string` (lines 51-72): Returns the final text for a task prompt. It:
  - Uses provided custom prompt if any.
  - Injects issue context section with human-authored issue data.
  - For worker roles, includes instructions about working on issues, preferring creating/updating PRs, and verification steps.
- `buildSystemPromptText(cfg systemPromptConfig) string` (lines 74-109): Assembles a multi-section system prompt containing:
  - Role-specific boilerplate: orchestrator or worker base instructions.
  - Project rules overlays.
  - Orchestrator coordination instructions (for workers).
  - PR and Docker container management prompts.
  - Isolation instructions for Git worktrees.
  - Publishing scope and standing instruction confidentiality guards appended last.

### Notable Prompt Sections

- `publishingScopePrompt()` (lines 111-119): Defines rules about when and how code or PR publishing is authorized, respecting explicit user restrictions.
- `standaloneWorkerSystemPrompt()` (lines 122-128): Used when workers are started standalone (no project, issue, orchestrator linkage).
- `workerGitIsolationPrompt()` (lines 130-134): Guidance on managing Git worktree isolation and remotes to avoid conflicting with user's local repo configuration.
- `systemPromptGuard()` (lines 136-141): Appended to all system prompts to prevent agents from exposing or reusing standing instructions from internal configuration.

---

## 3. Agent Switch UI & Client-side Components

The frontend interactive UI for effecting agent switches is implemented in React components under `frontend/src/renderer/components`.

- **SwitchAgentDialog** (lines 1-523 in `SwitchAgentDialog.tsx`): Presents a non-modal dialog allowing the user to choose a target agent harness (e.g., "Claude Code", "Codex", "fx"), pick a model, and initiate a switch.
  - Handles preventing accidental immediate dismissal after invoking from a menu.
  - Disables illegal target options based on current session mode.
  - Reacts to asynchronous mutation state to disable actions during switch.
- **TerminalSwitchAgentButton** (`TerminalSwitchAgentButton.tsx`): A toolbar or menu-item button that exposes the switch dialog if agent switching is allowed for the current worker session.
  - Shows spinner or error icons based on switch state.
  - Resets switch state upon dialog closure if there was an error.

These components integrate with React Query for mutation and cache state management and perform optimistic UI updates during switch flows.

---

## 4. Injection and Use of Skill Assets

Skill assets provide embedded documentation, commands, and best practice guidance related to the AO agent ecosystem. They exist as markdown files embedded into the daemon data directory, injected into sessions, and referenced by orchestrator and worker prompts.

- Packaged in the `backend/internal/skillassets` module under subpath `using-ao`.
- `SKILL.md` catalog documents skills such as spawning workers, managing sessions, sending commands, previewing, and browsing.
- Individual command md files like `commands/preview.md`, `commands/browser.md`, `commands/report.md` outline CLI commands and operational guidance.
- Automated tests verify the YAML frontmatter correctness in `SKILL.md`, correct embedded references in commands, and ensure idempotent asset installation over daemon restarts.
- Skills are materialized into the user's workspace or agent runtime-specific directories (e.g., `.opencode/skills/using-ao`).

These skill documents form part of prompt context injected dynamically, guiding agents on session best practices, network policy, and safe operation conventions.

---

## 5. Data Flow & Component Interaction

The typical flow for an agent switch and prompt assembly is:

```mermaid
flowchart TB
  subgraph User Actions/Frontend
    U1["User Opens SwitchAgentDialog"]
    U2["Selects Target Harness & Model"]
    U3["Confirms Switch Action"]
  end

  subgraph Frontend Hooks
    H1["useSwitchAgent.mutate()"]
    H2["useAgentSwitchState for UI updates"]
  end

  subgraph Backend Daemon (sessionmanager.Manager)
    M1["SwitchAgent() → admitAgentSwitch()"]
    M2["Persist Durable AgentSwitch Record"]
    M3["Start Background Switch Worker"]
    M4["Collect Source Context & Conversation Facts"]
    M5["Build Target Activation Prompt (using prompt.go)"]
    M6["Launch Target Agent Session"]
    M7["Confirm Source Agent Stop"]
  end

  subgraph SkillAssets Module
    S1["Load embedded skill documents"]
    S2["Inject selected skill assets into system prompts"]
  end

  U1 --> H1
  U2 --> H1
  U3 --> H1

  H1 --> M1
  M1 --> M2
  M2 --> M3
  M3 --> M4
  M4 --> M5
  S1 --> S2
  S2 --> M5
  M5 --> M6
  M6 --> M7
```

This flow highlights:

- UI opening and user interaction triggers a mutation.
- The backend manager detects or creates a durable agent switch record handling concurrency.
- Background workers collect necessary state from the source session to form handoff context.
- Prompts are assembled with injected project, orchestrator, and skillasset data.
- Target agent launches with a continuation prompt embedding hidden historic context.
- Source agent is gracefully stopped after success.

Sources: `backend/internal/session_manager/agent_switching.go:1-169()`, `backend/internal/session_manager/prompt.go:1-141()`, `frontend/src/renderer/components/SwitchAgentDialog.tsx:1-166()` , `backend/internal/skillassets/skillassets_test.go:1-180()`


---

## 6. Prompt Assembly: Natural Language to Code Entities Mapping

```mermaid
graph LR
  NL1["Natural Language: Task Context (Issue+User Prompt)"] -->|buildTaskPrompt| P(taskPromptConfig struct)
  NL2["Natural Language: System Role Instructions"] -->|buildSystemPromptText| S(systemPromptConfig struct)
  S --> Or["Orchestrator Rules Injection"]
  S --> Pr["Project Rules Injection"]
  S --> Sk["Skill Asset Injection (from using-ao SKILL.md & commands)"]
  Sk -->|Load skills from| SkillPkg["skillassets package"]
  P & S -->|Inject to target Agent prompt| TargetPrompt["Target Agent's Initial Prompt"]
```

- `buildTaskPrompt(cfg taskPromptConfig)` composes the immediate task instruction.
- `buildSystemPromptText(cfg systemPromptConfig)` layers orchestrator coordination and project-level behavioral constraints.
- Skill assets module provides markdown command sets and policy instructions contributing to prompt sections.
- Resulting prompt forms a critical input to target agent activations during switch.

Sources: `backend/internal/session_manager/prompt.go:10-141()`, `backend/internal/skillassets/skillassets_test.go:1-181()`


---

## 7. Agent Switching: Mapping Natural Language Actions to Code Entities

```mermaid
stateDiagram-v2
  [*] --> UserRequest : User triggers agent switch dialog
  UserRequest --> SessionManager: SwitchAgent(ctx, sessionID, SwitchAgentConfig)
  SessionManager --> AdmittedAgentSwitch: admitAgentSwitch(...)
  AdmittedAgentSwitch --> DurableRecord: CreateAgentSwitch() in Data store
  DurableRecord --> SwitchWorker: startAgentSwitchWorker()
  SwitchWorker --> SourceAgentContext: Collect semantic conversation facts
  SourceAgentContext --> PromptBuilder: buildTargetContinuationMessage()
  PromptBuilder --> TargetAgentLaunch: Prepare prompt & LaunchConfig
  TargetAgentLaunch --> TargetAgentSession: Start target Agent process
  TargetAgentSession --> SourceAgentStop: Confirm source stopped & cleanup
  SourceAgentStop --> [*]
```

This diagram shows:

- The high-level steps connecting user intent to backend durable agent switch saga.
- Coordination of state-persistent database records.
- Semantic context extraction for handoff and prompt continuation.
- Launch with context injection and final orderly source termination.

Sources: `backend/internal/session_manager/agent_switching.go:15-169()`, `backend/internal/session_manager/agent_switching_test.go:1-187()`

---

## 8. Summary

- Agent Switching is a complex saga involving durable state transitions, semantic context transfer, and careful prompt construction for safe session handoff.
- Prompt assembly is role-aware, supports orchestrator and worker roles, and injects project, orchestrator, and skill asset knowledge into system prompts.
- Frontend dialogs enable user-driven agent switches with integrated validation and model selection.
- Skill assets provide curated command and operational guidance embedded into session prompts, ensuring agents act within defined constraints.
- The system enforces strict Git worktree isolation and publishing scope rules to protect user workflow conventions during agent operations.

---

# References to Files and Lines

- Durable agent switching, handoff, and prompt embedding: `backend/internal/session_manager/agent_switching.go:1-169()`
- Prompt construction and system/task prompt builders: `backend/internal/session_manager/prompt.go:10-141()`
- Frontend agent switch dialog and related UI: `frontend/src/renderer/components/SwitchAgentDialog.tsx:1-166()`, `frontend/src/renderer/components/TerminalSwitchAgentButton.tsx:1-124()`
- Embedded skill assets and installation tests: `backend/internal/skillassets/skillassets_test.go:1-180()`
- Agent switch tests illustrating usage and concurrency: `backend/internal/session_manager/agent_switching_test.go:1-187()`

---

This concludes the detailed technical documentation of Agent Switching and Prompt Assembly for the Orchestrator.inc backend daemon system.

Sources:  
`backend/internal/session_manager/agent_switching.go`  
`backend/internal/session_manager/prompt.go`  
`frontend/src/renderer/components/SwitchAgentDialog.tsx`  
`frontend/src/renderer/components/TerminalSwitchAgentButton.tsx`  
`backend/internal/skillassets/skillassets_test.go`  
`backend/internal/session_manager/agent_switching_test.go`

---

