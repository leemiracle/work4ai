<!-- source: DeepWiki mcp.deepwiki.com · repo waooAI/waoowaoo · page 3 AI Assistant & Agent Runtime · fetched 2026-11-12 -->

# AI Assistant & Agent Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/assistant-run-lifecycle.md
- docs/architecture/modules/codex-runtime-rollout.md

</details>



This section provides a high-level overview of the AI Assistant and Agent Runtime subsystem. It covers the core components that enable AI-driven creative production, including how assistant threads and turns are managed, the isolated environment for creative tasks, the contracts governing instructions and outputs, the definition of creative skills, the integration with production tools, and the hosted web search capabilities. For detailed information on each topic, please refer to the linked child pages.

## Assistant Thread & Turn Lifecycle

The assistant thread and turn lifecycle define how user interactions with the AI agent are managed, persisted, and executed. This includes the model for conversational threads and individual turns, mechanisms for user approvals and interruptions, steering the agent's behavior, and ensuring continuation through checkpoints. The system also incorporates heartbeat and version fences for stability and uses Server-Sent Events (SSE) for real-time updates to the user interface. The product view of conversations is intentionally independent and persistent, serving display and business attribution rather than acting as a model context backup. Model history is solely persisted by the native Codex Thread [docs/architecture/modules/assistant-run-lifecycle.md:11-13]().

For details, see [Assistant Thread & Turn Lifecycle](#3.1).

Sources:
- docs/architecture/modules/assistant-run-lifecycle.md

## Codex Creative Runtime

The Codex Creative Runtime provides an isolated, per-project Docker environment for executing AI agent tasks. This runtime ensures resource limits, workspace synchronization, and secure placement of creative processes. It includes a capability bridge for interacting with external services and uses smoke scripts for validation. The container acts as a tenant and resource boundary, while the Codex inner sandbox provides defense in depth [docs/architecture/modules/codex-runtime-rollout.md:11-12](). The UI and business services interact with the runtime exclusively through an adapter, abstracting away process-level details [docs/architecture/modules/codex-runtime-rollout.md:8-9]().

For details, see [Codex Creative Runtime](#3.2).

```mermaid
graph TD
    User["User Request"] --> API["/api/projects/[projectId]/assistant/**"]
    API --> ProjectTransition["Project Transition (ARL-02)"]
    ProjectTransition --> AssistantRuntime["AssistantRuntime (src/lib/assistant-runtime/**)"]
    AssistantRuntime --> SessionManager["Session Manager (src/lib/codex-runtime/runtime-session-manager.ts)"]
    SessionManager -- "Placement, Ownership, Recovery" --> CodexRuntime["Codex Creative Runtime (Docker Container)"]
    CodexRuntime -- "Model Thread/History" --> NativeCodexThread["Native Codex Thread"]
    NativeCodexThread --> CodexModelGateway["Codex Model Gateway (src/lib/codex-model-gateway/**)"]
    CodexModelGateway --> AIProviders["AI Providers"]
    CodexRuntime -- "MCP (src/lib/wao-mcp/**)" --> OperationsLayer["Operations Layer (src/lib/operations)"]
    OperationsLayer --> Database["Database (Prisma)"]
    Database --> ProductView["Product View (UI)"]
    AssistantRuntime --> AgentTurn["Agent Turn (src/lib/agent-turn/**)"]
    AgentTurn --> TaskRelay["Task Relay"]
    TaskRelay --> Database
    ProductView --> User
```
**Diagram: High-Level Agent Runtime Flow**
Sources:
- docs/architecture/modules/assistant-run-lifecycle.md
- docs/architecture/modules/codex-runtime-rollout.md
- src/lib/assistant-runtime
- src/lib/agent-turn
- src/lib/codex-runtime/runtime-session-manager.ts
- src/lib/codex-model-gateway
- src/lib/wao-mcp
- src/lib/operations

## Instruction, Skill & Output Contracts

The system relies on well-defined contracts for AI instructions, creative skills, and structured outputs. This includes templates for AI prompts, the system prompt for the `project-agent`, and structured output contracts defined in `wao-mcp/contracts.ts` and `operations/production-tool-schema.ts`. These contracts ensure predictable interactions and enable effective error message projection. The `project-agent` system prompt is crucial for guiding the agent's behavior and ensuring adherence to production standards.

For details, see [Instruction, Skill & Output Contracts](#3.3).

Sources:
- wao-mcp/contracts.ts
- operations/production-tool-schema.ts

## Creative Skills

Creative skills are fundamental to the agent's ability to perform specialized tasks. These skills are defined using `SKILL.md` files and are bundled directly into the runtime image [src/lib/creative-skills](). They enable domain-specific routing, such as `music-direction`, and significantly influence the professional output of the main agent. Skills are exposed to the agent as tools, allowing it to select and execute appropriate actions based on the user's request and the current context.

For details, see [Creative Skills](#3.4).

```mermaid
graph TD
    UserRequest["User Request"] --> ProjectAgent["Project Agent (System Prompt)"]
    ProjectAgent --> SkillSelection["Skill Selection (src/lib/creative-skills)"]
    SkillSelection -- "SKILL.md definitions" --> CreativeSkills["Creative Skills (e.g., music-direction)"]
    CreativeSkills --> CodexRuntime["Codex Creative Runtime"]
    CodexRuntime --> ProductionTools["MCP Production Tools (wao-mcp/contracts.ts)"]
    ProductionTools --> OperationsLayer["Operations Layer (src/lib/operations)"]
    OperationsLayer --> Output["Structured Output"]
    Output --> UserRequest
```
**Diagram: Creative Skill Execution Flow**
Sources:
- src/lib/creative-skills
- wao-mcp/contracts.ts
- src/lib/operations

## Hosted Web Search

The hosted web search functionality provides the AI agent with access to external information. This involves specific search entrypoints, strict evidence boundaries to control the scope of search results, restrictions on outbound fetches to maintain security, and proper billing identity for search queries. The `src/lib/web-search`, `ai-exec/hosted-web-search.ts`, and `codex-model-gateway/standalone-search.ts` modules manage these aspects, ensuring that web search is a controlled and auditable capability for the agent.

For details, see [Hosted Web Search](#3.5).

Sources:
- src/lib/web-search
- ai-exec/hosted-web-search.ts
- codex-model-gateway/standalone-search.ts

---

