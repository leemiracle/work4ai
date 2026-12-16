<!-- source: DeepWiki mcp.deepwiki.com · repo windmill-labs/windmill · page 5 AI and Copilot · fetched 2026-11-13 -->

# AI and Copilot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai_evals/README.md](ai_evals/README.md)
- [ai_evals/adapters/frontend/core/global/globalEvalRunner.ts](ai_evals/adapters/frontend/core/global/globalEvalRunner.ts)
- [ai_evals/adapters/frontend/core/shared/baseEvalRunner.ts](ai_evals/adapters/frontend/core/shared/baseEvalRunner.ts)
- [ai_evals/adapters/frontend/core/shared/types.ts](ai_evals/adapters/frontend/core/shared/types.ts)
- [ai_evals/adapters/frontend/mockBackend.ts](ai_evals/adapters/frontend/mockBackend.ts)
- [ai_evals/adapters/frontend/vitestAdapter.test.ts](ai_evals/adapters/frontend/vitestAdapter.test.ts)
- [ai_evals/cases/global.yaml](ai_evals/cases/global.yaml)
- [ai_evals/core/types.ts](ai_evals/core/types.ts)
- [ai_evals/core/validators.test.ts](ai_evals/core/validators.test.ts)
- [ai_evals/core/validators.ts](ai_evals/core/validators.ts)
- [ai_evals/fixtures/frontend/global/initial/operator_ops_scripts.json](ai_evals/fixtures/frontend/global/initial/operator_ops_scripts.json)
- [ai_evals/modes/global.ts](ai_evals/modes/global.ts)
- [backend/tests/ai_agent_nul.rs](backend/tests/ai_agent_nul.rs)
- [backend/windmill-ai/Cargo.toml](backend/windmill-ai/Cargo.toml)
- [backend/windmill-ai/src/ai_bedrock.rs](backend/windmill-ai/src/ai_bedrock.rs)
- [backend/windmill-ai/src/ai_google.rs](backend/windmill-ai/src/ai_google.rs)
- [backend/windmill-ai/src/ai_providers.rs](backend/windmill-ai/src/ai_providers.rs)
- [backend/windmill-ai/src/credentials.rs](backend/windmill-ai/src/credentials.rs)
- [backend/windmill-ai/src/lib.rs](backend/windmill-ai/src/lib.rs)
- [backend/windmill-ai/src/model_context.rs](backend/windmill-ai/src/model_context.rs)
- [backend/windmill-ai/src/providers/anthropic.rs](backend/windmill-ai/src/providers/anthropic.rs)
- [backend/windmill-ai/src/providers/bedrock.rs](backend/windmill-ai/src/providers/bedrock.rs)
- [backend/windmill-ai/src/providers/google_ai.rs](backend/windmill-ai/src/providers/google_ai.rs)
- [backend/windmill-ai/src/providers/mod.rs](backend/windmill-ai/src/providers/mod.rs)
- [backend/windmill-ai/src/providers/openai.rs](backend/windmill-ai/src/providers/openai.rs)
- [backend/windmill-ai/src/providers/openrouter.rs](backend/windmill-ai/src/providers/openrouter.rs)
- [backend/windmill-ai/src/providers/other.rs](backend/windmill-ai/src/providers/other.rs)
- [backend/windmill-ai/src/proxy.rs](backend/windmill-ai/src/proxy.rs)
- [backend/windmill-ai/src/query_builder.rs](backend/windmill-ai/src/query_builder.rs)
- [backend/windmill-ai/src/sse.rs](backend/windmill-ai/src/sse.rs)
- [backend/windmill-ai/src/types.rs](backend/windmill-ai/src/types.rs)
- [backend/windmill-worker/src/ai/compaction.rs](backend/windmill-worker/src/ai/compaction.rs)
- [backend/windmill-worker/src/ai/mod.rs](backend/windmill-worker/src/ai/mod.rs)
- [frontend/src/lib/components/copilot/chat/AIChat.svelte](frontend/src/lib/components/copilot/chat/AIChat.svelte)
- [frontend/src/lib/components/copilot/chat/AIChatDisplay.svelte](frontend/src/lib/components/copilot/chat/AIChatDisplay.svelte)
- [frontend/src/lib/components/copilot/chat/AIChatInput.svelte](frontend/src/lib/components/copilot/chat/AIChatInput.svelte)
- [frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts](frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts)
- [frontend/src/lib/components/copilot/chat/AIChatManager.test.ts](frontend/src/lib/components/copilot/chat/AIChatManager.test.ts)
- [frontend/src/lib/components/copilot/chat/AIChatMessage.svelte](frontend/src/lib/components/copilot/chat/AIChatMessage.svelte)
- [frontend/src/lib/components/copilot/chat/AssistantMessage.svelte](frontend/src/lib/components/copilot/chat/AssistantMessage.svelte)
- [frontend/src/lib/components/copilot/chat/ContextElementBadge.svelte](frontend/src/lib/components/copilot/chat/ContextElementBadge.svelte)
- [frontend/src/lib/components/copilot/chat/ContextManager.svelte.ts](frontend/src/lib/components/copilot/chat/ContextManager.svelte.ts)
- [frontend/src/lib/components/copilot/chat/ContextTextarea.svelte](frontend/src/lib/components/copilot/chat/ContextTextarea.svelte)
- [frontend/src/lib/components/copilot/chat/ToolContentDisplay.svelte](frontend/src/lib/components/copilot/chat/ToolContentDisplay.svelte)
- [frontend/src/lib/components/copilot/chat/ToolExecutionDisplay.svelte](frontend/src/lib/components/copilot/chat/ToolExecutionDisplay.svelte)
- [frontend/src/lib/components/copilot/chat/context.ts](frontend/src/lib/components/copilot/chat/context.ts)
- [frontend/src/lib/components/copilot/chat/global/core.test.ts](frontend/src/lib/components/copilot/chat/global/core.test.ts)
- [frontend/src/lib/components/copilot/chat/global/core.ts](frontend/src/lib/components/copilot/chat/global/core.ts)
- [frontend/src/lib/components/copilot/chat/global/userDraftAdapter.ts](frontend/src/lib/components/copilot/chat/global/userDraftAdapter.ts)
- [frontend/src/lib/components/copilot/chat/global/workspaceItems.ts](frontend/src/lib/components/copilot/chat/global/workspaceItems.ts)
- [frontend/src/lib/components/copilot/chat/monaco-adapter.ts](frontend/src/lib/components/copilot/chat/monaco-adapter.ts)
- [frontend/src/lib/components/copilot/chat/script/CodeDisplay.svelte](frontend/src/lib/components/copilot/chat/script/CodeDisplay.svelte)
- [frontend/src/lib/components/copilot/chat/shared.test.ts](frontend/src/lib/components/copilot/chat/shared.test.ts)
- [frontend/src/lib/components/copilot/chat/shared.ts](frontend/src/lib/components/copilot/chat/shared.ts)
- [frontend/src/lib/components/copilot/chat/workspaceTools.ts](frontend/src/lib/components/copilot/chat/workspaceTools.ts)
- [frontend/src/lib/components/copilot/shared.ts](frontend/src/lib/components/copilot/shared.ts)

</details>



## Purpose and Scope
This page provides a high-level overview of Windmill's artificial intelligence layer, encompassing the copilot chat interface in the frontend [frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts](), AI agent flow steps, backend provider proxying [backend/windmill-ai/src/proxy.rs](), system prompt pipelines, and the comprehensive AI evaluation harness (`ai_evals`).

Windmill's AI capabilities are split across client-side UI chat management, backend execution of agentic loops and provider communication, and rigid testing schemas to ensure output correctness.

---

## 5.1 Copilot Chat Architecture
The copilot chat architecture coordinates multi-turn conversational interactions within the Windmill UI. It revolves around `AIChatManager.svelte.ts` [frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts](), which manages message histories, state transitions, and context injection. 

Key aspects include:
- **Chat Loop**: Managed by routines in `chatLoop.ts` [frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts:121](), coordinating message streaming, user confirmations, and tool calls.
- **Context Management**: Handled via `ContextManager.svelte.ts`, tracking selected resources, code snippets, variables, and database schemas.
- **Autonomy Modes**: Ranging from strict permission-asking (`AIAutonomyMode.DEFAULT`) to read-only planning (`AIAutonomyMode.PLAN`) and auto-accept modes (`AIAutonomyMode.YOLO`) [frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts:130]().
- **Chat Modes**: Specialized prompts and toolsets for Script chat, Flow chat, App chat, and Global navigation mode.

For details, see [Copilot Chat Architecture](#5.1).

```mermaid
graph TD
  UI["AIChatDisplay.svelte"] -->|User Input| CM["AIChatManager.svelte.ts"]
  CM -->|Manages Context| CX["ContextManager.svelte.ts"]
  CM -->|Executes Loop| CL["chatLoop.ts"]
  CL -->|Calls Tools| WT["workspaceTools.ts"]
  CL -->|Streams Response| AI["AI Provider Proxy"]

  sub5.1_sources["Sources: frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts, frontend/src/lib/components/copilot/chat/chatLoop.ts"]
```
Sources: frontend/src/lib/components/copilot/chat/AIChatManager.svelte.ts, frontend/src/lib/components/copilot/chat/chatLoop.ts

---

## 5.2 AI Providers and Backend AI Executor
Windmill’s backend integrates with major AI providers via `windmill-ai`, implementing provider adapters for OpenAI, Anthropic, Google, and AWS Bedrock [backend/windmill-ai/src/ai_providers.rs](). 

Key components include:
- **Provider Proxying & SSE**: The backend proxy handles streaming responses using Server-Sent Events (SSE) [backend/windmill-ai/src/sse.rs]() and normalizes requests across providers.
- **AI Executor (`ai_executor`)**: Executes agentic steps and tools on the backend worker tier [backend/windmill-worker/src/ai/mod.rs]().
- **Workspace AI Settings**: Manages custom credentials, provider configurations, and model switches per workspace.

For details, see [AI Providers and Backend AI Executor](#5.2).

```mermaid
graph TD
  API["API / Worker Tier"] -->|Requests| P["backend/windmill-ai/src/proxy.rs"]
  P -->|OpenAI Adapter| OA["backend/windmill-ai/src/providers/openai.rs"]
  P -->|Anthropic Adapter| AN["backend/windmill-ai/src/providers/anthropic.rs"]
  P -->|Google Adapter| GO["backend/windmill-ai/src/providers/google_ai.rs"]
  P -->|Bedrock Adapter| BR["backend/windmill-ai/src/providers/bedrock.rs"]
  
  sub5.2_sources["Sources: backend/windmill-ai/src/proxy.rs, backend/windmill-ai/src/ai_providers.rs"]
```
Sources: backend/windmill-ai/src/proxy.rs, backend/windmill-ai/src/providers/openai.rs

---

## 5.3 System Prompts and Skills
System prompts and auto-generated skills provide context and tool definitions to language models. 
- **Generation Pipeline**: Scripts under `system_prompts/` (such as `generate.py`) compile language-specific base prompts, auto-generated skills, and JSON schemas into bundled assets [frontend/src/lib/components/copilot/chat/global/core.ts:130]().
- **Distribution**: These prompts are bundled directly into the CLI and the frontend application to maintain synchronized tooling schemas.

For details, see [System Prompts and Skills](#5.3).

```mermaid
graph TD
  PY["system_prompts/generate.py"] -->|Compiles schemas & base| SP["system_prompts package"]
  SP -->|Bundles into| CLI["wmill CLI"]
  SP -->|Bundles into| FE["Frontend Application"]

  sub5.3_sources["Sources: frontend/src/lib/components/copilot/chat/global/core.ts"]
```
Sources: frontend/src/lib/components/copilot/chat/global/core.ts

---

## 5.4 AI Evaluations (`ai_evals`)
The `ai_evals` package provides a harness for testing and validating AI agent behavior across different prompts and use cases.
- **Harness Structure**: Consists of test cases (`ai_evals/cases/`), mock fixtures (`ai_evals/fixtures/`), validation rules (`ai_evals/core/validators.ts`), and adapters for frontend/CLI evaluation execution [ai_evals/cases/global.yaml:1]().
- **Scheduled CI Runs**: Validates model output stability, tool selection accuracy, and draft correctness automatically in continuous integration pipelines.

For details, see [AI Evaluations (ai_evals)](#5.4).

```mermaid
graph TD
  TC["ai_evals/cases/global.yaml"] -->|Test Case| Runner["GlobalEvalRunner"]
  FX["ai_evals/fixtures/"] -->|Workspace State| Runner
  Runner -->|Executes Turns| MockBE["Mock Backend / Frontend Adapter"]
  Runner -->|Validates Output| Val["ai_evals/core/validators.ts"]

  sub5.4_sources["Sources: ai_evals/cases/global.yaml, ai_evals/core/validators.ts"]
```
Sources: ai_evals/cases/global.yaml, ai_evals/core/validators.ts

---

