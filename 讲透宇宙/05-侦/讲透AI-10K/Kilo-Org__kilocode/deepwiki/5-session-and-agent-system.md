<!-- source: DeepWiki mcp.deepwiki.com · repo Kilo-Org/kilocode · page 5 Session and Agent System · fetched 2026-11-19 -->

# Session and Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/kilo-vscode/src/agent-manager/creation-plan.ts](packages/kilo-vscode/src/agent-manager/creation-plan.ts)
- [packages/kilo-vscode/src/agent-manager/mcp-warmup.ts](packages/kilo-vscode/src/agent-manager/mcp-warmup.ts)
- [packages/kilo-vscode/tests/unit/agent-manager-mcp-warmup.test.ts](packages/kilo-vscode/tests/unit/agent-manager-mcp-warmup.test.ts)
- [packages/kilo-vscode/tests/unit/creation-plan.test.ts](packages/kilo-vscode/tests/unit/creation-plan.test.ts)
- [packages/opencode/src/config/agent.ts](packages/opencode/src/config/agent.ts)
- [packages/opencode/src/config/command.ts](packages/opencode/src/config/command.ts)
- [packages/opencode/src/config/entry-name.ts](packages/opencode/src/config/entry-name.ts)
- [packages/opencode/src/config/managed.ts](packages/opencode/src/config/managed.ts)
- [packages/opencode/src/config/markdown.ts](packages/opencode/src/config/markdown.ts)
- [packages/opencode/src/config/parse.ts](packages/opencode/src/config/parse.ts)
- [packages/opencode/src/config/paths.ts](packages/opencode/src/config/paths.ts)
- [packages/opencode/src/config/variable.ts](packages/opencode/src/config/variable.ts)
- [packages/opencode/src/kilocode/config/variable.ts](packages/opencode/src/kilocode/config/variable.ts)
- [packages/opencode/src/kilocode/primary-worktree.ts](packages/opencode/src/kilocode/primary-worktree.ts)
- [packages/opencode/src/kilocode/session/processor.ts](packages/opencode/src/kilocode/session/processor.ts)
- [packages/opencode/src/kilocode/session/response-metadata.ts](packages/opencode/src/kilocode/session/response-metadata.ts)
- [packages/opencode/src/kilocode/tool/task.ts](packages/opencode/src/kilocode/tool/task.ts)
- [packages/opencode/src/session/compaction.ts](packages/opencode/src/session/compaction.ts)
- [packages/opencode/src/session/instruction.ts](packages/opencode/src/session/instruction.ts)
- [packages/opencode/src/session/message-v2.ts](packages/opencode/src/session/message-v2.ts)
- [packages/opencode/src/session/processor.ts](packages/opencode/src/session/processor.ts)
- [packages/opencode/src/session/prompt.ts](packages/opencode/src/session/prompt.ts)
- [packages/opencode/src/session/session.ts](packages/opencode/src/session/session.ts)
- [packages/opencode/src/tool/registry.ts](packages/opencode/src/tool/registry.ts)
- [packages/opencode/src/tool/task.ts](packages/opencode/src/tool/task.ts)
- [packages/opencode/test/config/entry-name.test.ts](packages/opencode/test/config/entry-name.test.ts)
- [packages/opencode/test/config/fixtures/markdown-header.md](packages/opencode/test/config/fixtures/markdown-header.md)
- [packages/opencode/test/config/fixtures/weird-model-id.md](packages/opencode/test/config/fixtures/weird-model-id.md)
- [packages/opencode/test/config/markdown.test.ts](packages/opencode/test/config/markdown.test.ts)
- [packages/opencode/test/kilocode/config/markdown.test.ts](packages/opencode/test/kilocode/config/markdown.test.ts)
- [packages/opencode/test/kilocode/config/variable.test.ts](packages/opencode/test/kilocode/config/variable.test.ts)
- [packages/opencode/test/kilocode/instruction.test.ts](packages/opencode/test/kilocode/instruction.test.ts)
- [packages/opencode/test/kilocode/primary-worktree.test.ts](packages/opencode/test/kilocode/primary-worktree.test.ts)
- [packages/opencode/test/kilocode/session-processor-incomplete-response-retry.test.ts](packages/opencode/test/kilocode/session-processor-incomplete-response-retry.test.ts)
- [packages/opencode/test/kilocode/session-processor-invalid-arguments.test.ts](packages/opencode/test/kilocode/session-processor-invalid-arguments.test.ts)
- [packages/opencode/test/kilocode/session-processor-review-telemetry.test.ts](packages/opencode/test/kilocode/session-processor-review-telemetry.test.ts)
- [packages/opencode/test/kilocode/session-prompt-permission-refresh.test.ts](packages/opencode/test/kilocode/session-prompt-permission-refresh.test.ts)
- [packages/opencode/test/kilocode/session-response-metadata.test.ts](packages/opencode/test/kilocode/session-response-metadata.test.ts)
- [packages/opencode/test/kilocode/task-edit-permissions.test.ts](packages/opencode/test/kilocode/task-edit-permissions.test.ts)
- [packages/opencode/test/kilocode/task-nesting.test.ts](packages/opencode/test/kilocode/task-nesting.test.ts)
- [packages/opencode/test/kilocode/tool-task-model.test.ts](packages/opencode/test/kilocode/tool-task-model.test.ts)
- [packages/opencode/test/kilocode/worktree-project-skills.test.ts](packages/opencode/test/kilocode/worktree-project-skills.test.ts)
- [packages/opencode/test/mcp/auth.test.ts](packages/opencode/test/mcp/auth.test.ts)
- [packages/opencode/test/server/session-list.test.ts](packages/opencode/test/server/session-list.test.ts)
- [packages/opencode/test/session/compaction.test.ts](packages/opencode/test/session/compaction.test.ts)
- [packages/opencode/test/session/instruction.test.ts](packages/opencode/test/session/instruction.test.ts)
- [packages/opencode/test/session/message-v2.test.ts](packages/opencode/test/session/message-v2.test.ts)
- [packages/opencode/test/session/messages-pagination.test.ts](packages/opencode/test/session/messages-pagination.test.ts)
- [packages/opencode/test/session/processor-effect.test.ts](packages/opencode/test/session/processor-effect.test.ts)
- [packages/opencode/test/session/prompt.test.ts](packages/opencode/test/session/prompt.test.ts)
- [packages/opencode/test/session/session.test.ts](packages/opencode/test/session/session.test.ts)
- [packages/opencode/test/session/snapshot-tool-race.test.ts](packages/opencode/test/session/snapshot-tool-race.test.ts)
- [packages/opencode/test/tool/registry.test.ts](packages/opencode/test/tool/registry.test.ts)
- [packages/opencode/test/tool/task.test.ts](packages/opencode/test/tool/task.test.ts)
- [packages/plugin/src/example.ts](packages/plugin/src/example.ts)
- [packages/plugin/src/tool.ts](packages/plugin/src/tool.ts)
- [packages/plugin/tsconfig.json](packages/plugin/tsconfig.json)
- [packages/sdk/js/example/example.ts](packages/sdk/js/example/example.ts)
- [packages/sdk/js/tsconfig.json](packages/sdk/js/tsconfig.json)
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and scope

This page introduces how sessions, agents, messages, and tools fit together in kilocode’s assistant workflow. It is an overview; for implementation and lifecycle details, follow the child pages linked below. The session prompt system brings together session state, agent and provider services, message processing, tools, permissions, and context handling. [packages/opencode/src/session/prompt.ts:32-64]()

Sources: [packages/opencode/src/session/prompt.ts:32-64]()

## Child Pages

- [Session Lifecycle](#5.1) — Session creation, prompt dispatch and queuing, abort, fork, sharing and import, summarization, diff and revert, retry, status, follow-up, and deletion.
- [Agent and Prompt System](#5.2) — Native and custom agents, permissions and tool allowlists, prompt assembly, instructions, skills, and commands.
- [Message Processing and Streaming](#5.3) — Message and part structures, LLM streaming, tool-call processing, response metadata, and event delivery.
- [Context Window Management](#5.4) — Compaction, pruning, summarization, snapshot-based revert, and generation locking.
- [Agent Memory (kilo-memory)](#5.5) — Memory capture and recall, storage, prompts, the memory tool, and session integration.

Sources: [packages/opencode/src/session/prompt.ts:32-64](), [packages/opencode/src/session/processor.ts:44-80](), [packages/opencode/src/session/compaction.ts:38-45](), [packages/opencode/src/tool/registry.ts:33-43](), [packages/opencode/src/tool/registry.ts:75-76]()

---

## System Overview

A session is persisted conversation state with metadata such as its project and workspace identifiers, parent session, title, selected agent and model, usage, and timestamps. The session service maps persisted rows into session information, while messages and their parts represent the conversation content. [packages/opencode/src/session/session.ts:66-130]()

For a prompt, the system has access to session, agent, provider, permission, tool-registry, LLM, and processor services. The processor coordinates handling of the assistant response and tool calls; context-management services such as compaction help address context limits. For details, see [Session Lifecycle](#5.1), [Agent and Prompt System](#5.2), [Message Processing and Streaming](#5.3), and [Context Window Management](#5.4). [packages/opencode/src/session/prompt.ts:32-64](), [packages/opencode/src/session/processor.ts:112-128](), [packages/opencode/src/session/compaction.ts:1-35]()

Sources: [packages/opencode/src/session/session.ts:66-130](), [packages/opencode/src/session/prompt.ts:32-64](), [packages/opencode/src/session/processor.ts:112-128](), [packages/opencode/src/session/compaction.ts:1-35]()

## Natural-language prompt to code entities

This diagram associates the user-facing prompt workflow with code entities identified in the provided source. It shows service relationships at a high level rather than asserting an exact call sequence. [packages/opencode/src/session/prompt.ts:32-64](), [packages/opencode/src/session/processor.ts:112-128]()

```mermaid
flowchart LR
    USER["User prompt"] --> SESSIONPROMPT["SessionPrompt"]
    SESSIONPROMPT --> SESSION["Session.Service"]
    SESSIONPROMPT --> AGENT["Agent.Service"]
    SESSIONPROMPT --> PROVIDER["Provider.Service"]
    SESSIONPROMPT --> PROCESSOR["SessionProcessor.Service"]
    PROCESSOR --> LLM["LLM.Service"]
    PROCESSOR --> TOOLS["ToolRegistry.Service"]
    PROCESSOR --> PERMISSION["Permission.Service"]
```

Sources: [packages/opencode/src/session/prompt.ts:32-64](), [packages/opencode/src/session/processor.ts:112-128]()

## Natural-language tool work to code entities

The model-facing concept of requesting an action maps to the `ToolRegistry` and its registered tool definitions. The `task` tool can delegate work using agent and session services; the processor exposes tool-call lifecycle operations for handling calls during a response. For details, see [Agent and Prompt System](#5.2) and [Message Processing and Streaming](#5.3). [packages/opencode/src/tool/registry.ts:108-120](), [packages/opencode/src/tool/registry.ts:126-155](), [packages/opencode/src/tool/task.ts:97-113](), [packages/opencode/src/session/processor.ts:44-80]()

```mermaid
flowchart TD
    REQUEST["Assistant requests tool work"] --> REGISTRY["ToolRegistry.Service"]
    REGISTRY --> TASK["TaskTool"]
    TASK --> AGENT["Agent.Service"]
    TASK --> SESSION["Session.Service"]
    TASK --> PROMPT["TaskPromptOps.prompt"]
    PROCESSOR["SessionProcessor.Handle"] --> UPDATE["updateToolCall"]
    PROCESSOR --> COMPLETE["completeToolCall"]
```

Sources: [packages/opencode/src/tool/registry.ts:108-120](), [packages/opencode/src/tool/registry.ts:126-155](), [packages/opencode/src/tool/task.ts:30-34](), [packages/opencode/src/tool/task.ts:97-113](), [packages/opencode/src/session/processor.ts:44-80]()

## Sessions and messages

### Session data model

`Session.Info` includes identifiers and metadata such as `projectID`, `workspaceID`, `parentID`, title, agent, model, usage, sharing, revert state, and timestamps. The session module converts between database rows and this information shape. For details, see [Session Lifecycle](#5.1). [packages/opencode/src/session/session.ts:66-130](), [packages/opencode/src/session/session.ts:132-166]()

Sources: [packages/opencode/src/session/session.ts:66-130](), [packages/opencode/src/session/session.ts:132-166]()

### Messages and parts

Messages use user and assistant roles and can contain parts such as text, files, reasoning, tool calls, and compaction markers. `MessageV2` re-exports the session message types and defines message-related events; it also includes helpers for limiting oversized tool metadata and user diff payloads. For details, see [Message Processing and Streaming](#5.3). [packages/opencode/src/session/message-v2.ts:4-17](), [packages/opencode/src/session/message-v2.ts:57-97](), [packages/opencode/src/session/message-v2.ts:116-193]()

Sources: [packages/opencode/src/session/message-v2.ts:4-17](), [packages/opencode/src/session/message-v2.ts:57-97](), [packages/opencode/src/session/message-v2.ts:116-193]()

## Agents and tools

Agents and prompts are part of the session workflow: prompt construction imports `Agent`, `SystemPrompt`, and `Instruction`, while the tool registry obtains agent, plugin, and configuration services to assemble available tools. The registry’s tool selection accepts agent and permission information, along with provider/model details. For details, see [Agent and Prompt System](#5.2). [packages/opencode/src/session/prompt.ts:36-47](), [packages/opencode/src/tool/registry.ts:108-120](), [packages/opencode/src/tool/registry.ts:126-145]()

Sources: [packages/opencode/src/session/prompt.ts:36-47](), [packages/opencode/src/tool/registry.ts:108-120](), [packages/opencode/src/tool/registry.ts:126-145]()

### Tool execution and delegation

`ToolRegistry` assembles built-in and Kilo-specific tools, including file, shell, search, task, and context-related tools. The `TaskTool` uses agent and session services and accepts a subagent type; its execution path checks session ancestry against the configured subagent depth. For details, see [Agent and Prompt System](#5.2) and the tool-system documentation. [packages/opencode/src/tool/registry.ts:12-42](), [packages/opencode/src/tool/registry.ts:126-155](), [packages/opencode/src/tool/task.ts:54-74](), [packages/opencode/src/tool/task.ts:97-139]()

Sources: [packages/opencode/src/tool/registry.ts:12-42](), [packages/opencode/src/tool/registry.ts:126-155](), [packages/opencode/src/tool/task.ts:54-74](), [packages/opencode/src/tool/task.ts:97-139]()

## Context and summarization

### Compaction and pruning

`SessionCompaction` works with session, provider, processor, agent, plugin, and configuration services. Its module defines serialization and turn-handling helpers, as well as limits and policies used when pruning tool outputs and preserving recent context. For details, see [Context Window Management](#5.4). [packages/opencode/src/session/compaction.ts:1-45](), [packages/opencode/src/session/compaction.ts:63-97](), [packages/opencode/src/session/compaction.ts:131-155]()

Sources: [packages/opencode/src/session/compaction.ts:1-45](), [packages/opencode/src/session/compaction.ts:63-97](), [packages/opencode/src/session/compaction.ts:131-155]()

### Snapshots and revert

Session information includes a revert state, and the session module imports snapshot and revert-related components. The processor also tracks a snapshot before the LLM stream starts. Together, these code entities connect response processing with session change tracking; details are covered in [Session Lifecycle](#5.1) and [Context Window Management](#5.4). [packages/opencode/src/session/session.ts:24-28](), [packages/opencode/src/session/session.ts:79-89](), [packages/opencode/src/session/processor.ts:130-140]()

Sources: [packages/opencode/src/session/session.ts:24-28](), [packages/opencode/src/session/session.ts:79-89](), [packages/opencode/src/session/processor.ts:130-140]()

## Agent memory

The prompt module and tool registry include `MemoryService` from `@kilocode/kilo-memory`, showing that memory is integrated with session and tool infrastructure. Its data capture, recall, and storage behavior are documented in [Agent Memory (kilo-memory)](#5.5). [packages/opencode/src/tool/registry.ts:75-76](), [packages/opencode/test/session/prompt.test.ts:67-71]()

Sources: [packages/opencode/src/tool/registry.ts:75-76](), [packages/opencode/test/session/prompt.test.ts:67-71]()

---

