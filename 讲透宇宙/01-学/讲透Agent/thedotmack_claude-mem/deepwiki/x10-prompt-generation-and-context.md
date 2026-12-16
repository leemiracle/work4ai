<!-- source: DeepWiki mcp.deepwiki.com · repo thedotmack/claude-mem · extra page Prompt Generation and Context · fetched 2026-11-13 -->

# Prompt Generation and Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sdk/hardened-options.ts](src/sdk/hardened-options.ts)
- [src/sdk/parser.ts](src/sdk/parser.ts)
- [src/sdk/prompts.ts](src/sdk/prompts.ts)
- [src/utils/observer-audit.ts](src/utils/observer-audit.ts)
- [tests/sdk/hardened-options-thinking.test.ts](tests/sdk/hardened-options-thinking.test.ts)
- [tests/sdk/parse-summary.test.ts](tests/sdk/parse-summary.test.ts)
- [tests/sdk/parser.test.ts](tests/sdk/parser.test.ts)
- [tests/sdk/pg-isolation.ts](tests/sdk/pg-isolation.ts)
- [tests/sdk/prompts.test.ts](tests/sdk/prompts.test.ts)
- [tests/security/observer-tool-enforcement.test.ts](tests/security/observer-tool-enforcement.test.ts)

</details>



This page documents how prompts are assembled before being sent to AI agents in `claude-mem`. It covers the prompt-building functions in `src/sdk/prompts.ts`, the role of `ModeConfig` in parameterizing prompt content, the XML schema the prompts instruct agents to produce, the context generation pipeline, and the SDK hardened security options implemented in `src/sdk/hardened-options.ts`.

---

## Overview

All agent communication flows through `src/sdk/prompts.ts` [src/sdk/prompts.ts:1-3](). It exports pure functions targeting distinct interaction types in an agent's lifecycle:

| Function | Trigger | Purpose |
|---|---|---|
| `buildInitPrompt` | First user prompt in a session (`promptNumber === 1`) | Initializes the agent with system identity, output format, and the first user request [src/sdk/prompts.ts:64-90](). |
| `buildObservationPrompt` | Each tool use event arriving from the queue | Delivers a single tool call/result pair to the agent with automatic field truncation and image payload stripping [src/sdk/prompts.ts:121-184](). |
| `buildSummaryPrompt` | Session-end / `summarize` hook | Requests a structured session summary from the agent [src/sdk/prompts.ts:5](), [src/sdk/prompts.ts:157](). |

Every function except `buildObservationPrompt` accepts a `ModeConfig` argument, which injects mode-specific text blocks into the prompt body. `buildObservationPrompt` is mode-agnostic because it only wraps raw tool data.

**Sources:** [src/sdk/prompts.ts:1-196]()

---

## ModeConfig as a Prompt Template System

Rather than hard-coding prompt text, the prompt builders pull human-readable sections from `mode.prompts.*` fields and valid observation type IDs from `mode.observation_types` [src/sdk/prompts.ts:24-62]().

**Key `mode.prompts` fields referenced in prompts:**

| Field | Used In |
|---|---|
| `system_identity` | Init |
| `observer_role` | Init |
| `spatial_awareness` | Init |
| `recording_focus` | Init |
| `skip_guidance` | Init |
| `output_format_header` | Init |
| `type_guidance` | Init (inside XML comment) |
| `field_guidance` | Init (inside XML comment) |
| `concept_guidance` | Init (inside XML comment) |
| `footer` | Init |
| `header_memory_start` | Init |
| `header_summary_checkpoint` | Summary |
| `summary_instruction` | Summary |
| `summary_context_label` | Summary |
| `summary_format_instruction` | Summary |

The list of valid observation type IDs is rendered directly into the `<type>` XML element as a pipe-delimited enumeration: `[ type_a | type_b | ... ]` [src/sdk/prompts.ts:28]().

**Sources:** [src/sdk/prompts.ts:24-83](), [src/sdk/prompts.ts:157-196]()

---

## Prompt Function Details

### `buildInitPrompt`
**Signature:** `buildInitPrompt(project, sessionId, userPrompt, mode, priorContext): string` [src/sdk/prompts.ts:64-70]()

This prompt establishes the agent's role from scratch. The agent is positioned as a passive observer. The user's first request is embedded in an `<observed_from_primary_session>` wrapper [src/sdk/prompts.ts:67-77](). It also supports `wrapPriorContext` when an observer generation starts partway through a session (e.g., after a recycle) [src/sdk/prompts.ts:92-118]().

### `buildObservationPrompt`
**Signature:** `buildObservationPrompt(obs: Observation): string` [src/sdk/prompts.ts:121]()

Both `tool_input` and `tool_output` are parsed from their stored JSON strings before re-serializing. To prevent context window overflow from oversized tool outputs (such as a 130k-char file read reported in issue #2468), fields exceeding `OBS_PROMPT_FIELD_MAX_CHARS` (16,000 characters) are truncated using a head-tail split (60% head, 30% tail, 10% elision marker) [src/sdk/prompts.ts:121-140](). Additionally, base64 image payloads (e.g., screenshots from browser tools) are stripped using `stripImagePayloads` to prevent token bloat across message history replays [src/sdk/prompts.ts:142-184]().

### `buildSummaryPrompt`
**Signature:** `buildSummaryPrompt(session: SDKSession, mode: ModeConfig): string` [src/sdk/prompts.ts:157]()

The `session.last_assistant_message` is injected verbatim as context [src/sdk/prompts.ts:175](). The prompt includes a `SUMMARY_MODE_MARKER` ("MODE SWITCH: PROGRESS SUMMARY") which helps detect summary turns [src/sdk/prompts.ts:5](), [src/sdk/prompts.ts:165](). It strictly mandates the use of the `<summary>` root tag and warns against using `<observation>` tags during the summary phase [src/sdk/prompts.ts:167-169]().

**Sources:** [src/sdk/prompts.ts:1-196]()

---

## Data Flow: From Queue to Prompt

The following diagram illustrates the flow from tool execution to structured memory extraction, bridging Natural Language Space and Code Entity Space.

Title: "Memory Extraction Pipeline"
```mermaid
flowchart TD
    subgraph "Code Entity Space"
        SessionManager["SessionManager\n(src/services/worker/SessionManager.ts)"]
        ResponseProcessor["ResponseProcessor (agents/index.ts)"]
        PromptsModule["src/sdk/prompts.ts"]
        ParserModule["src/sdk/parser.ts"]
        OACompatible["OpenAICompatibleProvider\n(src/services/worker/OpenAICompatibleProvider.ts)"]
        SessionStore["SessionStore\n(src/services/sqlite/SessionStore.ts)"]
    end

    subgraph "Natural Language Space"
        UserPrompt["User Prompt\n(Natural Language)"]
        ObservationXML["Observation XML\n(Structured Text)"]
        SummaryXML["Summary XML\n(Structured Text)"]
    end

    SessionManager -->|"buildInitPrompt()"| PromptsModule
    PromptsModule -->|"Prompt String"| OACompatible
    OACompatible -->|"Response Text"| ResponseProcessor
    ResponseProcessor -->|"parseAgentXml()"| ParserModule
    ParserModule -->|"ParsedObservation[]"| ResponseProcessor
    ResponseProcessor -->|"updateMemorySessionId()"| SessionStore
```

**Sources:** [src/services/worker/OpenAICompatibleProvider.ts:96-106](), [src/sdk/prompts.ts:1-155](), [src/sdk/parser.ts:41-85](), [src/services/worker/OpenAICompatibleProvider.ts:88-93]()

---

## XML Output Schema and Parsing

The agent is expected to respond with `<observation>` blocks [src/sdk/parser.ts:15-24](). The parser handles fence stripping (e.g., ` ```xml `) to ensure robust extraction even when agents wrap XML in markdown [src/sdk/parser.ts:10-13](), [src/sdk/parser.ts:46]().

### Observation Schema
```xml
<observation>
  <type>string</type>           <!-- bugfix | discovery | refactor | etc -->
  <title>string</title>
  <subtitle>string</subtitle>
  <facts><fact>string</fact></facts>
  <narrative>string</narrative>
  <concepts><concept>string</concept></concepts>
  <files_read><file>string</file></files_read>
  <files_modified><file>string</file></files_modified>
</observation>
```

The parser performs "ghost observation" filtering, rejecting blocks where all content fields (title, narrative, facts, concepts) are empty [src/sdk/parser.ts:130-136]().

### Summary Schema
For summary prompts, the expected schema is [src/sdk/parser.ts:26-35]():

```xml
<summary>
  <request>string</request>
  <investigated>string</investigated>
  <learned>string</learned>
  <completed>string</completed>
  <next_steps>string</next_steps>
  <notes>string</notes>
</summary>
```

The parser also supports a `<skip_summary reason="..."/>` tag, allowing the agent to decline a summary if no meaningful work occurred [src/sdk/parser.ts:48-64]().

**Sources:** [src/sdk/parser.ts:1-214]()

---

## Interface Contracts

The data structures in `src/sdk/prompts.ts` define the contract between the worker service and the prompt generation logic.

**`Observation`** [src/sdk/prompts.ts:7-14]()

| Field | Type | Notes |
|---|---|---|
| `id` | `number` | Database row ID |
| `tool_name` | `string` | Name of the tool called (e.g., `bash`, `read_file`) |
| `tool_input` | `string` | JSON-serialized input parameters |
| `tool_output` | `string` | JSON-serialized output result |
| `created_at_epoch`| `number` | Timestamp of the tool execution |
| `cwd` | `string?` | Working directory at time of call |

**`SDKSession`** [src/sdk/prompts.ts:16-22]()

| Field | Type | Notes |
|---|---|---|
| `id` | `number` | Database ID of the session |
| `memory_session_id` | `string \| null` | UUID used for memory persistence |
| `project` | `string` | Project name/context |
| `user_prompt` | `string` | The originating user request |
| `last_assistant_message` | `string?` | Used for summary context generation |

**Sources:** [src/sdk/prompts.ts:7-22]()

---

## Provider-Specific Context Management

While the prompt templates are shared, `OpenAICompatibleProvider` handles the multi-turn session lifecycle for providers like Gemini and OpenRouter, managing the conversation history array [src/services/worker/OpenAICompatibleProvider.ts:31-38]().

Title: "Provider Interaction Flow"
```mermaid
graph TD
    subgraph "Provider Implementation Space"
        OACompatible["OpenAICompatibleProvider\n(src/services/worker/OpenAICompatibleProvider.ts)"]
        Prompts["src/sdk/prompts.ts"]
    end

    OACompatible -->|"buildInitPrompt()"| Prompts
    OACompatible -->|"buildObservationPrompt()"| Prompts
    OACompatible -->|"buildSummaryPrompt()"| Prompts
    OACompatible -->|"query(history)"| HTTP["HTTP Request to Provider"]
```

The provider maintains `session.conversationHistory`, appending the user prompts (observations/summaries) and assistant responses to preserve context across the message loop [src/services/worker/OpenAICompatibleProvider.ts:100-105](), [src/services/worker/OpenAICompatibleProvider.ts:166-170]().

**Sources:** [src/services/worker/OpenAICompatibleProvider.ts:31-180]()

---

## SDK Hardened Options and Security Lockdown

To enforce the security invariant that Observer and KnowledgeAgent sessions have **no tool access**, `src/sdk/hardened-options.ts` constructs a defense-in-depth `Options` object for SDK `query()` calls [src/sdk/hardened-options.ts:1-46](). 

### Threat Model and Enforcement Layers
The system prompt asserts "You do not have access to tools", but defense-in-depth is enforced across multiple layers:
- **Belt (`tools: []`)**: Disables all built-in tools on the SDK path [src/sdk/hardened-options.ts:15-17]().
- **Empty Allow (`allowedTools: []`)**: Ensures nothing is auto-approved [src/sdk/hardened-options.ts:18]().
- **Suspenders (`disallowedTools`)**: Explicit deny list covering 14 sensitive tools, including `Bash`, `Read`, `Write`, `Edit`, `SendMessage`, and `ListAgents` [src/sdk/hardened-options.ts:21](), [src/sdk/hardened-options.ts:61-76]().
- **Braces (`permissionMode: 'dontAsk'`)**: Denies permissions automatically if not pre-approved [src/sdk/hardened-options.ts:22]().
- **Backstop (`canUseTool`)**: Rejects every tool invocation, logs a warning, and writes an entry to an append-only audit trail via `src/utils/observer-audit.ts` [src/sdk/hardened-options.ts:24-25](), [src/utils/observer-audit.ts:26-102]().
- **Isolation**: Jails `cwd` to `OBSERVER_SESSIONS_DIR`, sets `mcpServers: {}`, `settingSources: []`, `strictMcpConfig: true`, and `additionalDirectories: []` [src/sdk/hardened-options.ts:26-29]().

**Sources:** [src/sdk/hardened-options.ts:1-175](), [src/utils/observer-audit.ts:1-102]()

---

