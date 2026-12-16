<!-- source: DeepWiki mcp.deepwiki.com · repo simstudioai/sim · page 16 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/SECURITY.md](.github/SECURITY.md)
- [README.md](README.md)
- [apps/docs/components/icons.tsx](apps/docs/components/icons.tsx)
- [apps/docs/components/ui/icon-mapping.ts](apps/docs/components/ui/icon-mapping.ts)
- [apps/sim/app/api/workflows/[id]/execute/route.ts](apps/sim/app/api/workflows/[id]/execute/route.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/terminal/utils.ts](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/terminal/utils.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/hooks/use-workflow-execution.ts](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/hooks/use-workflow-execution.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/utils/workflow-execution-utils.test.ts](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/utils/workflow-execution-utils.test.ts)
- [apps/sim/app/workspace/[workspaceId]/w/[workflowId]/utils/workflow-execution-utils.ts](apps/sim/app/workspace/[workspaceId]/w/[workflowId]/utils/workflow-execution-utils.ts)
- [apps/sim/blocks/registry-maps.ts](apps/sim/blocks/registry-maps.ts)
- [apps/sim/blocks/registry.ts](apps/sim/blocks/registry.ts)
- [apps/sim/components/icons.tsx](apps/sim/components/icons.tsx)
- [apps/sim/ee/access-control/utils/permission-gate-subject.test.ts](apps/sim/ee/access-control/utils/permission-gate-subject.test.ts)
- [apps/sim/executor/execution/block-executor.test.ts](apps/sim/executor/execution/block-executor.test.ts)
- [apps/sim/executor/execution/block-executor.ts](apps/sim/executor/execution/block-executor.ts)
- [apps/sim/executor/execution/executor.test.ts](apps/sim/executor/execution/executor.test.ts)
- [apps/sim/executor/execution/executor.ts](apps/sim/executor/execution/executor.ts)
- [apps/sim/executor/execution/snapshot-serializer.test.ts](apps/sim/executor/execution/snapshot-serializer.test.ts)
- [apps/sim/executor/execution/types.ts](apps/sim/executor/execution/types.ts)
- [apps/sim/executor/handlers/workflow/workflow-handler.test.ts](apps/sim/executor/handlers/workflow/workflow-handler.test.ts)
- [apps/sim/executor/handlers/workflow/workflow-handler.ts](apps/sim/executor/handlers/workflow/workflow-handler.ts)
- [apps/sim/executor/index.ts](apps/sim/executor/index.ts)
- [apps/sim/executor/types.ts](apps/sim/executor/types.ts)
- [apps/sim/hooks/use-execution-stream.ts](apps/sim/hooks/use-execution-stream.ts)
- [apps/sim/lib/execution/payloads/serializer.test.ts](apps/sim/lib/execution/payloads/serializer.test.ts)
- [apps/sim/lib/execution/payloads/serializer.ts](apps/sim/lib/execution/payloads/serializer.ts)
- [apps/sim/lib/integrations/icon-mapping.ts](apps/sim/lib/integrations/icon-mapping.ts)
- [apps/sim/lib/logs/execution/trace-spans/span-factory.ts](apps/sim/lib/logs/execution/trace-spans/span-factory.ts)
- [apps/sim/lib/logs/execution/trace-spans/summarize.ts](apps/sim/lib/logs/execution/trace-spans/summarize.ts)
- [apps/sim/lib/logs/execution/trace-spans/trace-spans.test.ts](apps/sim/lib/logs/execution/trace-spans/trace-spans.test.ts)
- [apps/sim/lib/logs/execution/trace-spans/trace-spans.ts](apps/sim/lib/logs/execution/trace-spans/trace-spans.ts)
- [apps/sim/lib/workflows/executor/execution-core.test.ts](apps/sim/lib/workflows/executor/execution-core.test.ts)
- [apps/sim/lib/workflows/executor/execution-core.ts](apps/sim/lib/workflows/executor/execution-core.ts)
- [apps/sim/lib/workflows/executor/execution-events.ts](apps/sim/lib/workflows/executor/execution-events.ts)
- [apps/sim/stores/terminal/console/store.test.ts](apps/sim/stores/terminal/console/store.test.ts)
- [apps/sim/stores/terminal/console/store.ts](apps/sim/stores/terminal/console/store.ts)
- [apps/sim/stores/terminal/console/types.ts](apps/sim/stores/terminal/console/types.ts)
- [apps/sim/tools/generated/tool-ids.ts](apps/sim/tools/generated/tool-ids.ts)
- [apps/sim/tools/generated/tool-metadata.ts](apps/sim/tools/generated/tool-metadata.ts)
- [apps/sim/tools/generated/tool-outputs.ts](apps/sim/tools/generated/tool-outputs.ts)
- [apps/sim/tools/registry.ts](apps/sim/tools/registry.ts)
- [docker-compose.local.yml](docker-compose.local.yml)
- [docker-compose.ollama.yml](docker-compose.ollama.yml)
- [docker-compose.prod.yml](docker-compose.prod.yml)
- [packages/deployment-config/src/integrations.json](packages/deployment-config/src/integrations.json)
- [scripts/generate-docs.test.ts](scripts/generate-docs.test.ts)
- [scripts/generate-docs.ts](scripts/generate-docs.ts)

</details>



This page provides definitions for codebase-specific terms, domain concepts, and technical jargon used within the Sim Studio platform. It serves as a reference for onboarding engineers to map abstract system concepts to concrete code entities, aiding deep technical understanding and navigation of the codebase.

---

## Core Concepts

### Workflow  
The primary entity representing an executable, version-controlled, and optionally collaborative graph of logic blocks.  
- **DB Model:** Defined in the PostgreSQL schema via the `workflow` table `[packages/db/schema.ts:213-256]()`.  
- **Frontend:** Represented as a directed graph of nodes ("blocks") and edges, loaded and tracked in the workflow state registry `[apps/sim/app/workspace/[workspaceId]/w/[workflowId]/workflow.tsx:166]()`.  
- **Metadata:** Workflow lifecycle includes loading, workspace association, diffing, real-time sync, execution state management, and version deployment.  

Sources: `[packages/db/schema.ts:213-256]()`, `[apps/sim/app/workspace/[workspaceId]/w/[workflowId]/workflow.tsx:166]()`

### Block  
The fundamental unit of execution and visual element on the workflow canvas. Blocks represent computation steps, AI calls, integrations, control flow, or nested workflows.  
- **Types:** Include `agent`, `tool`, `router`, `evaluator`, `custom`, `annotation-only`, and sentinel types for execution control `[apps/sim/executor/constants.ts:21-32]()`.  
- **Registry:** Blocks are registered and retrieved via the `getBlock` function which accesses the centralized block registry, supporting extensibility such as custom blocks and overlays `[apps/sim/blocks/registry.ts:37-39]()`.  

Sources: `[apps/sim/executor/constants.ts:21-32]()`, `[apps/sim/blocks/registry.ts:37-39]()`

### Sub-Block  
A configuration and data unit inside a Block representing input parameters, tool options, or nested UI components. Sub-blocks enable complex blocks (e.g., Agents) to organize inputs hierarchically.  
- **State Management:** Sub-block values are managed in dedicated Zustand stores with canonical mode metadata and dependencies `[apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/workflow-block/workflow-block.tsx:120-130]()`.  
- **Collaborative Sync:** Sub-block updates are synchronized through real-time collaboration hooks emitting and handling subblock update operations `[apps/sim/hooks/use-collaborative-workflow.ts:67-75]()`.  

Sources: `[apps/sim/app/workspace/[workspaceId]/w/[workflowId]/components/workflow-block/workflow-block.tsx:120-130]()`, `[apps/sim/hooks/use-collaborative-workflow.ts:67-75]()`

### Tool  
A reusable integration or functional unit invoked by Agent blocks or independently within workflows. Tools wrap third-party APIs or built-in capabilities.  
- **Registry:** Registered and enumerated in a centralized tool registry mapping tool IDs to implementations, enabling lookup and execution `[apps/sim/tools/registry.ts:1-101]()`.  
- **Schema:** Define parameter schemas used for UI input generation and for LLM agent tool usage contracts `[apps/sim/executor/handlers/agent/agent-handler.ts:120-125]()`.  

Sources: `[apps/sim/tools/registry.ts:1-101]()`, `[apps/sim/executor/handlers/agent/agent-handler.ts:120-125]()`

---

## Technical Architecture Terms

### Collaborative Engine  
A real-time collaboration system based on Socket.io managing multi-user concurrent edits to workflows. Uses an operation queue pattern to ensure consistency and conflict resolution.  
- **Hook:** `useCollaborativeWorkflow` manages subscribing, emitting, buffering, and applying operations across workflow, block, and sub-block states `[apps/sim/hooks/use-collaborative-workflow.ts:79-179]()`.  
- **Operation Queue Store:** Tracks in-flight operations with support for optimistic UI updates, retries, and cancellations `[apps/sim/stores/operation-queue/store.ts:36-36]()`.  

Sources: `[apps/sim/hooks/use-collaborative-workflow.ts:79-179]()`, `[apps/sim/stores/operation-queue/store.ts:36-36]()`

### BYOK (Bring Your Own Key)  
A configuration feature allowing users to supply their own API keys for AI providers, enabling billing and usage routing under user-specific credentials.  
- **Provider Registry:** `PROVIDER_DEFINITIONS` manage BYOK flags along with model capabilities and cost attributes `[apps/sim/providers/models.ts:169-170]()`.  

Sources: `[apps/sim/providers/models.ts:169-170]()`

### Execution Engine  
The runtime that orchestrates workflow execution, managing node evaluation, error handling, streaming outputs, and lifecycle callbacks.  
- **API Entry:** Handled by the Next.js route `POST /api/workflows/[id]/execute` which accepts requests to run workflows `[apps/sim/app/api/workflows/[id]/execute/route.ts:1-171]()`.  
- **Core Logic:** Located in `executeWorkflowCore` which executes workflow nodes in sequence or parallel, dispatching block execution to `BlockExecutor` instances `[apps/sim/lib/workflows/executor/execution-core.ts:1-500]()`, `[apps/sim/executor/execution/block-executor.ts:107-188]()`.  
- **Block Handlers:** Specialized classes like `AgentBlockHandler` handle AI conversation logic, tool invocations and streaming `[apps/sim/executor/handlers/agent/agent-handler.ts:100-137]()`.  
- **Streaming:** Execution events are streamed to the frontend via Server-Sent Events (SSE), with hooks to buffer and recover from interruptions `[apps/sim/app/workspace/[workspaceId]/w/[workflowId]/hooks/use-workflow-execution.ts:70-75]()`.  

Sources: `[apps/sim/app/api/workflows/[id]/execute/route.ts:1-171]()`, `[apps/sim/executor/execution/block-executor.ts:107-188]()`, `[apps/sim/executor/handlers/agent/agent-handler.ts:100-137]()`, `[apps/sim/app/workspace/[workspaceId]/w/[workflowId]/hooks/use-workflow-execution.ts:70-75]()`

### Drizzle ORM  
A fully typed TypeScript ORM used for defining and evolving the PostgreSQL schema.  
- **Schema:** Key tables such as `workflow`, `user`, `session` and more are declared using `pgTable` helpers with strong type safety `[packages/db/schema.ts:1-199]()`.  
- **Migrations:** Changes are tracked via JSON-based migration journal metadata to ensure versioned, reliable DB changes `[packages/db/migrations/meta/_journal.json:1-290]()`.  

Sources: `[packages/db/schema.ts:1-199]()`, `[packages/db/migrations/meta/_journal.json:1-290]()`

---

## Domain Specific Jargon

### A2A (Agent-to-Agent)  
A protocol and toolset enabling internal messaging and coordination between autonomous agents using dedicated Agent blocks and tools such as `a2aSendMessageTool`.  
- **Code Location:** Tools related to A2A are registered in the tool registry `[apps/sim/tools/registry.ts:2-6]()`.  

Sources: `[apps/sim/tools/registry.ts:2-6]()`

### MCP (Model Context Protocol)  
An open standard protocol that allows language models to interface with external toolkits and service servers, enhancing agent capabilities through special MCP tools.  
- **Code Handling:** MCP tool IDs are generated programmatically and access is controlled by capabilities enforced in the Agent handler `[apps/sim/executor/handlers/agent/agent-handler.ts:18-21]()`.  

Sources: `[apps/sim/executor/handlers/agent/agent-handler.ts:18-21]()`

### Human-in-the-Loop (HITL)  
An execution pattern where workflow execution can pause to wait for human intervention, input, or approval before continuing.  
- **Implementation:** Managed with pause context IDs, resume queues, and utilities in the BlockExecutor and execution lifecycle `[apps/sim/executor/execution/block-executor.ts:28-43]()`.  

Sources: `[apps/sim/executor/execution/block-executor.ts:28-43]()`

### Enrichment  
A subsystem adding contextual data such as work emails, company info, or metadata enrichments, which integrate with workspace tables and provider cascades.  
- **UI:** Enrichment-related icons are defined and used in the React component library `[apps/sim/components/icons.tsx:4-18]()`.  

Sources: `[apps/sim/components/icons.tsx:4-18]()`

### Provider Reseller  
A category of AI providers that resell access to other vendors' models, facilitating usage through cloud provider endpoints like Azure OpenAI, Anthropic, Bedrock, or OpenRouter.  
- **Definitions:** Marked in the provider metadata within the `PROVIDER_DEFINITIONS` registry `[apps/sim/providers/models.ts:126-128]()`.  

Sources: `[apps/sim/providers/models.ts:126-128]()`

---

## System Mapping Diagrams

### Execution Lifecycle (Natural Language to Code)

Illustrates the sequence of code entities involved when a user triggers workflow execution:

```mermaid
graph TD
    "User clicks 'Run' UI" --> "useWorkflowExecution [use-workflow-execution.ts]"
    "useWorkflowExecution [use-workflow-execution.ts]" --> "POST /api/workflows/[id]/execute [route.ts]"
    "POST /api/workflows/[id]/execute [route.ts]" --> "executeWorkflow [execute-workflow.ts]"
    "executeWorkflow [execute-workflow.ts]" --> "executeWorkflowCore [execution-core.ts]"
    "executeWorkflowCore [execution-core.ts]" --> "BlockExecutor [block-executor.ts]"
    "BlockExecutor [block-executor.ts]" --> "AgentBlockHandler [agent-handler.ts]"
    "BlockExecutor [block-executor.ts]" --> "RouterBlockHandler [router-handler.ts]"
    "executeWorkflowCore [execution-core.ts]" --> "LoggingSession [logging-session.ts]"
```

Sources:  
`[apps/sim/app/workspace/[workspaceId]/w/[workflowId]/hooks/use-workflow-execution.ts:70-75]()`,  
`[apps/sim/app/api/workflows/[id]/execute/route.ts:1-171]()`,  
`[apps/sim/executor/handlers/agent/agent-handler.ts:100-137]()`,  
`[apps/sim/lib/workflows/executor/execution-core.ts:1-500]()`,  
`[apps/sim/executor/execution/block-executor.ts:107-188]()`

---

### Collaborative State Flow (Code Entity Space)

Depicts real-time user edits propagating through collaboration subsystems into frontend state:

```mermaid
graph TD
    "User Move/Edit" --> "useCollaborativeWorkflow [use-collaborative-workflow.ts]"
    "useCollaborativeWorkflow [use-collaborative-workflow.ts]" --> "useOperationQueue [operation-queue/store.ts]"
    "useOperationQueue [operation-queue/store.ts]" --> "emitWorkflowOperation [socket-provider.tsx]"
    "emitWorkflowOperation [socket-provider.tsx]" --> "Real-time Backend (Socket.io Server)"
    "Real-time Backend (Socket.io Server)" --> "onWorkflowOperation [socket-provider.tsx]"
    "onWorkflowOperation [socket-provider.tsx]" --> "useWorkflowStore [workflow/store.ts]"
    "useWorkflowStore [workflow/store.ts]" --> "ReactFlow Canvas [workflow.tsx]"
```

Sources:  
`[apps/sim/hooks/use-collaborative-workflow.ts:79-179]()`,  
`[apps/sim/app/workspace/[workspaceId]/w/[workflowId]/workflow.tsx:166-168]()`,  
`[apps/sim/stores/operation-queue/store.ts:36-36]()`

---

## Glossary Table

| Term                       | Code Pointer & Location                                   | Description                                                                                                                                           |
|----------------------------|-----------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Agent Block Handler**    | `AgentBlockHandler` `[apps/sim/executor/handlers/agent/agent-handler.ts:100-137]()`       | Core executor class for Agent blocks, handling prompt/message building, tool invocation, memory usage, router/evaluator sub-flows, and streaming.     |
| **Workflow Store**          | `useWorkflowStore` `[apps/sim/stores/workflows/workflow/store.ts:1-204]()`               | Zustand store managing current workflow data: nodes, edges, loops, parallels, metadata, and methods to update workflow graph and state.              |
| **Operation Queue**         | `useOperationQueue` `[apps/sim/stores/operation-queue/store.ts:36-36]()`                 | Store tracking active real-time collaborative operations and managing retries/cancellations during workflow editing.                                   |
| **Model Pricing**           | `ModelPricing` interface `[apps/sim/providers/types.ts:1-1]()`                          | Defines AI model cost components, including input token cost, output token cost, and allowed cache cost per model.                                    |
| **Thinking Stream**         | `ThinkingStreamVisibility` enum `[apps/sim/providers/models.ts:40-41]()`                | Controls partial streaming of intermediate 'thinking' output from AI models during Agent execution.                                                    |
| **File Attachment Strategy**| `ProviderFileAttachmentStrategy` enum `[apps/sim/providers/models.ts:139-140]()`        | Enumerates strategies to handle large file inputs: inline upload, provider files API, or remote URL referencing.                                       |
| **Subflow Node Data**       | `SubflowNodeData` `[apps/sim/app/workspace/[workspaceId]/w/[workflowId]/workflow.tsx:23-24]()` | Composite block data structure representing nested sub-blocks such as Loops or Parallels within a workflow graph.                                      |
| **Baseline Validation**     | `scripts/check-api-validation-contracts.ts`                                            | Utility script ensuring API routes include proper Zod validation schemas for request/response contracts to prevent runtime errors.                    |
| **Memory Service**          | `memoryService` `[apps/sim/executor/handlers/agent/agent-handler.ts:68-69]()`           | Service that manages ephemeral conversational memory state across Agent block execution lifecycles.                                                    |
| **OAuth Providers Registry**| `OAUTH_PROVIDERS` `[apps/sim/lib/oauth/oauth.ts:1-208]()`                              | Central registry listing all OAuth service providers supported for user authentication and credential connections across multiple integrations.       |

Sources:  
`[apps/sim/executor/handlers/agent/agent-handler.ts:68-137]()`,  
`[apps/sim/stores/workflows/workflow/store.ts:1-204]()`,  
`[apps/sim/stores/operation-queue/store.ts:36-36]()`,  
`[apps/sim/providers/types.ts:1-1]()`,  
`[apps/sim/providers/models.ts:40-140]()`,  
`[apps/sim/app/workspace/[workspaceId]/w/[workflowId]/workflow.tsx:23-24]()`,  
`[scripts/check-api-validation-contracts.ts]()`,  
`[apps/sim/executor/handlers/agent/agent-handler.ts:68-69]()`,  
`[apps/sim/lib/oauth/oauth.ts:1-208]()`

---

## Abbreviations and Acronyms

| Acronym  | Full Form                     | Description                                                                                      |
| -------- | -----------------------------|------------------------------------------------------------------------------------------------|
| A2A      | Agent-to-Agent                | Protocol enabling internal communication between AI agents using specialized Agent block tools. |
| MCP      | Model Context Protocol        | Open standard protocol enabling language models to connect with external toolkits and services. |
| BYOK     | Bring Your Own Key            | Allows users to supply custom API keys for AI provider usage to track and allocate usage/billing. |
| HITL     | Human-in-the-Loop             | Workflow execution mode allowing manual pause and user input or approval before resuming.       |
| SSE      | Server-Sent Events            | Streaming protocol for sending real-time event data from backend servers to frontend clients.   |

Sources:  
`[apps/sim/tools/registry.ts:2-6]()`,  
`[apps/sim/executor/handlers/agent/agent-handler.ts:18-21]()`,  
`[apps/sim/providers/models.ts:169-170]()`,  
`[apps/sim/executor/execution/block-executor.ts:28-43]()`

---

This page provides a technical, comprehensive mapping from the abstraction of Sim Studio platform features and terms to the underlying code entities, helping onboard engineers efficiently navigate and understand the source code and system architecture.