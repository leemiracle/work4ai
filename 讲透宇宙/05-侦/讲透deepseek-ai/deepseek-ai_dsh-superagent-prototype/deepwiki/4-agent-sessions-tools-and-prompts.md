<!-- source: DeepWiki mcp.deepwiki.com · repo deepseek-ai/dsh-superagent-prototype · page 4 Agent Sessions, Tools, and Prompts · fetched 2026-11-19 -->

# Agent Sessions, Tools, and Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/004-prompts.md](docs/004-prompts.md)
- [src/app/context.ts](src/app/context.ts)
- [src/app/prompts.ts](src/app/prompts.ts)
- [src/app/sessions.ts](src/app/sessions.ts)

</details>



This section provides an overview of how the orchestration engine constructs, decorates, and governs DeepSeek Harness (DSH) sessions for both the master orchestrator and worker executors. The system separates responsibilities strictly: the orchestrator handles routing, intake evaluation, and ticket management without blocking or executing heavy code, while isolated worker sessions handle ticket execution, verification, and code changes under strict tool and environment constraints [src/app/sessions.ts:93-106].

For deeper technical details, refer to the child pages:
- [Prompt Assembly](#4.1) — Details on `src/app/prompts.ts`, context building, Markdown sources (`prompts/`), role models, and skill files.
- [Tool Surface](#4.2) — Details on main-session and executor-session tools, the tool framework, execution budgets, and contract tests.
- [Prompt Editing in the Panel](#4.3) — Details on `src/client/prompts.tsx`, revisions, and prompt draft validations.

---

## Overview of Agent Sessions

The `Sessions` class [src/app/sessions.ts:93-106] manages the lifecycle, prompt injection, tool registration, and message delivery for all DSH agent sessions. Sessions are initialized using specific agent presets—`ROUTER_PRESET` for the orchestrator and `WORKER_PRESET` for worker executors [src/app/sessions.ts:47-48]. 

The orchestrator session acts as a central router. It receives triggers and relays, processes evaluations through `MasterAssessor`, and issues assignments. Conversely, worker sessions (`DshExecutor`) run inside isolated worker slots to implement code modifications, execute shell commands, and manage background jobs using a restricted tool surface [src/app/sessions.ts:60-62].

Title: Session Construction and Prompt Composition Pipeline bridging Natural Language to Code
```mermaid
graph TD
    TeamConfig["TeamMarkdownFiles"] -->|PromptConfigSchema| PromptsFile["src/app/prompts.ts"]
    PromptsFile -->|builtInParts| ContextFiles["src/app/context.ts"]
    ContextFiles -->|SessionsHost| SessionsEngine["src/app/sessions.ts:Sessions"]
    SessionsEngine --> OrchestratorSession["OrchestratorSession:ROUTER_PRESET"]
    SessionsEngine --> WorkerSession["WorkerSession:WORKER_PRESET"]
```
Sources: `src/app/prompts.ts:35-70`, `src/app/context.ts:6-19`, `src/app/sessions.ts:47-106`

---

## 4.1 Prompt Assembly

The prompt assembly engine manages versioned role prompts, behavioral guidelines, and operational skills independently of access controls [src/app/prompts.ts:1-2]. Teams can override designated parts while the system preserves core functional guardrails enforced by code [docs/004-prompts.md:36].

The system prompt is assembled dynamically from modular parts including shared instructions, team sections (`communication`, `scope`, `delivery`), role-specific guidance (`dispatch` for orchestrators, `work` for workers), admissions policies, and environment variables [docs/004-prompts.md:46-56].

For details, see [Prompt Assembly](#4.1).

Sources: `src/app/prompts.ts:1-84`, `docs/004-prompts.md:1-82`

---

## 4.2 Tool Surface and Execution Guards

DSH sessions are provisioned with distinct tool surfaces depending on their execution context. Worker sessions are constrained to `WORK_TOOLS` (file manipulation, search, shell execution, web fetching, skills, and subagents) while excluding profile-altering or user-prompting tools [src/app/sessions.ts:60-62].

To prevent the orchestrator from stalling intake evaluations and routing, the `noWait` guard inspects tool calls such as `bash` or `job_output` [src/app/sessions.ts:77-86]. It intercepts long timeouts, sleep commands, or excessive wait durations, forcing the session to end its turn instead of blocking new candidates [src/app/sessions.ts:77-86].

Title: Tool Surface Enforcement and noWait Guard
```mermaid
graph TD
    ToolReq["ToolCallRequest"] --> GuardFunc["src/app/sessions.ts:noWait()"]
    GuardFunc -->|SleepOrLongTimeout| RefuseCall["RefuseOrReturnNoWait"]
    GuardFunc -->|JobOutputWaitExceeded| RefuseCall
    GuardFunc -->|ValidToolCall| AllowedTools["src/app/sessions.ts:WORK_TOOLS"]
```
Sources: `src/app/sessions.ts:60-86`

For details, see [Tool Surface](#4.2).

---

## 4.3 Prompt Editing in the Panel

The management panel exposes interfaces for editing prompt configurations, reviewing revision histories, and validating prompt drafts against schema constraints [src/app/prompts.ts:35-38]. Edits made in the panel are durably stored and checked against built-in base parts to track upgrades and surface differences [docs/004-prompts.md:40].

For details, see [Prompt Editing in the Panel](#4.3).

Sources: `src/app/prompts.ts:29-41`, `docs/004-prompts.md:38-42`

---

