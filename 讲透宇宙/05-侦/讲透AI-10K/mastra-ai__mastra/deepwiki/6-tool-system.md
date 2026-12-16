<!-- source: DeepWiki mcp.deepwiki.com · repo mastra-ai/mastra · page 6 Tool System · fetched 2026-11-19 -->

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client-sdks/ai-sdk/src/__tests__/background-task-stream.test.ts](client-sdks/ai-sdk/src/__tests__/background-task-stream.test.ts)
- [docs/src/content/en/reference/tools/create-tool.mdx](docs/src/content/en/reference/tools/create-tool.mdx)
- [observability/mastra/src/suspended-step-usage-tracing.test.ts](observability/mastra/src/suspended-step-usage-tracing.test.ts)
- [packages/core/src/agent/__tests__/working-memory-context.test.ts](packages/core/src/agent/__tests__/working-memory-context.test.ts)
- [packages/core/src/llm/model/model.loop.ts](packages/core/src/llm/model/model.loop.ts)
- [packages/core/src/loop/loop-builder.ts](packages/core/src/loop/loop-builder.ts)
- [packages/core/src/loop/network/index.ts](packages/core/src/loop/network/index.ts)
- [packages/core/src/loop/run-scope-keys.ts](packages/core/src/loop/run-scope-keys.ts)
- [packages/core/src/loop/shared/auto-resume-system-message.test.ts](packages/core/src/loop/shared/auto-resume-system-message.test.ts)
- [packages/core/src/loop/shared/auto-resume-system-message.ts](packages/core/src/loop/shared/auto-resume-system-message.ts)
- [packages/core/src/loop/test-utils/aimock/parity.ts](packages/core/src/loop/test-utils/aimock/parity.ts)
- [packages/core/src/loop/test-utils/aimock/scenarios/approval-conditional.scenario.test.ts](packages/core/src/loop/test-utils/aimock/scenarios/approval-conditional.scenario.test.ts)
- [packages/core/src/loop/test-utils/aimock/scenarios/approval-input-validation.scenario.test.ts](packages/core/src/loop/test-utils/aimock/scenarios/approval-input-validation.scenario.test.ts)
- [packages/core/src/loop/test-utils/aimock/scenarios/auto-resume-suspended-tools.scenario.test.ts](packages/core/src/loop/test-utils/aimock/scenarios/auto-resume-suspended-tools.scenario.test.ts)
- [packages/core/src/loop/test-utils/aimock/scenarios/background-task-agent-level.scenario.test.ts](packages/core/src/loop/test-utils/aimock/scenarios/background-task-agent-level.scenario.test.ts)
- [packages/core/src/loop/test-utils/aimock/scenarios/background-task-tool-level.scenario.test.ts](packages/core/src/loop/test-utils/aimock/scenarios/background-task-tool-level.scenario.test.ts)
- [packages/core/src/loop/test-utils/aimock/scenarios/prepare-step.scenario.test.ts](packages/core/src/loop/test-utils/aimock/scenarios/prepare-step.scenario.test.ts)
- [packages/core/src/loop/types.ts](packages/core/src/loop/types.ts)
- [packages/core/src/loop/workflows/agentic-execution/tool-approval-verdict.ts](packages/core/src/loop/workflows/agentic-execution/tool-approval-verdict.ts)
- [packages/core/src/loop/workflows/agentic-execution/tool-call-step-before-approval.test.ts](packages/core/src/loop/workflows/agentic-execution/tool-call-step-before-approval.test.ts)
- [packages/core/src/loop/workflows/agentic-execution/tool-call-step.test.ts](packages/core/src/loop/workflows/agentic-execution/tool-call-step.test.ts)
- [packages/core/src/loop/workflows/agentic-execution/tool-call-step.ts](packages/core/src/loop/workflows/agentic-execution/tool-call-step.ts)
- [packages/core/src/processors/processor-tool-request-context.test.ts](packages/core/src/processors/processor-tool-request-context.test.ts)
- [packages/core/src/tools/builtin/web-fetch.test.ts](packages/core/src/tools/builtin/web-fetch.test.ts)
- [packages/core/src/tools/builtin/web-fetch.ts](packages/core/src/tools/builtin/web-fetch.ts)
- [packages/core/src/tools/index.ts](packages/core/src/tools/index.ts)
- [packages/core/src/tools/tool-builder/background-override-injection.test.ts](packages/core/src/tools/tool-builder/background-override-injection.test.ts)
- [packages/core/src/tools/tool-builder/builder.e2e.test.ts](packages/core/src/tools/tool-builder/builder.e2e.test.ts)
- [packages/core/src/tools/tool-builder/builder.test.ts](packages/core/src/tools/tool-builder/builder.test.ts)
- [packages/core/src/tools/tool-builder/builder.ts](packages/core/src/tools/tool-builder/builder.ts)
- [packages/core/src/tools/tool.test.ts](packages/core/src/tools/tool.test.ts)
- [packages/core/src/tools/tool.ts](packages/core/src/tools/tool.ts)
- [packages/core/src/tools/toolchecks.ts](packages/core/src/tools/toolchecks.ts)
- [packages/core/src/tools/types.ts](packages/core/src/tools/types.ts)

</details>



The Tool System provides a unified framework for defining, converting, and executing functions that agents and workflows can invoke. It handles schema validation, context injection, observability tracing, and format conversion between native Mastra tools, Vercel AI SDK tools, and provider-defined tools [packages/core/src/tools/tool-builder/builder.ts:132-134](). 

This is a parent page. For deep technical details, see the child pages:
- [Tool Definition and Execution Context](#6.1) — Document tool interfaces, `ToolExecutionContext`, and tool lifecycle
- [Tool Builder and Schema Conversion](#6.2) — Explain `CoreToolBuilder`, schema conversion, and provider tool handling

---

## 1. Tool Definition and Types

Mastra tools are defined using the `createTool()` helper or the `Tool` class [packages/core/src/tools/tool.ts:146-191](). Tools accept a unique identifier, descriptions, input/output schemas, and an execution function. They support multiple schema libraries through the Standard Schema specification [packages/core/src/schema/index.ts:16]().

### Tool Definition Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["UserRequest<br/>'Get the weather for New York'"]
        ModelDecision["LLMToolSelection<br/>'weather-tool'"]
    end

    subgraph "Code Entity Space"
        CreateTool["createTool()<br/>packages/core/src/tools/tool.ts:152-191"]
        ToolClass["Tool class<br/>packages/core/src/tools/tool.ts:146"]
        ToolAction["ToolAction<br/>packages/core/src/tools/types.ts:57"]
        InputSchema["inputSchema<br/>StandardSchemaWithJSON"]
    end

    UserIntent --> ModelDecision
    ModelDecision -.-> ToolClass
    CreateTool --> ToolClass
    ToolClass -.implements.-> ToolAction
    ToolAction --> InputSchema
```
Sources: [packages/core/src/tools/tool.ts:146-191](), [packages/core/src/tools/types.ts:57-60]()

Supported tool formats include user-defined Mastra tools, AI SDK Vercel tools, provider-defined tools, and Model Context Protocol (MCP) tools [packages/core/src/tools/tool-builder/builder.ts:132-134]().

For detailed interface definitions, see [Tool Definition and Execution Context](#6.1).

Sources: [packages/core/src/tools/tool.ts:146-204](), [packages/core/src/tools/tool-builder/builder.ts:132-134]()

---

## 2. Tool Execution Context and Lifecycle

When a tool executes, it receives a runtime execution context (`ToolExecutionContext`) containing environmental data such as the active Mastra instance, request context, and observability helpers [packages/core/src/tools/types.ts:215-261]().

### Tool Execution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        ToolInvocation["ToolInvocation<br/>Model executes function"]
    end

    subgraph "Code Entity Space"
        ToolCallStep["createToolCallStep<br/>packages/core/src/loop/workflows/agentic-execution/tool-call-step.ts:100"]
        CoreToolBuilder["CoreToolBuilder<br/>packages/core/src/tools/tool-builder/builder.ts:53"]
        ToolExecutionContext["ToolExecutionContext<br/>packages/core/src/tools/types.ts:215"]
        ExecuteTool["executeToolCall<br/>packages/core/src/loop/shared/steps/execute-tool-core.ts:57"]
    end

    ToolInvocation --> ToolCallStep
    ToolCallStep --> CoreToolBuilder
    CoreToolBuilder --> ToolExecutionContext
    ToolExecutionContext --> ExecuteTool
```
Sources: [packages/core/src/loop/workflows/agentic-execution/tool-call-step.ts:100-127](), [packages/core/src/tools/tool-builder/builder.ts:53-60](), [packages/core/src/tools/types.ts:215-261]()

Tools can also manage approvals, suspend execution, or execute asynchronously in background task structures. 

For complete lifecycle and context details, see [Tool Definition and Execution Context](#6.1).

Sources: [packages/core/src/tools/types.ts:215-261](), [packages/core/src/loop/workflows/agentic-execution/tool-call-step.ts:100-127]()

---

## 3. CoreToolBuilder and Schema Conversion

The `CoreToolBuilder` acts as an adapter layer converting various input tool formats into the AI SDK-compatible `CoreTool` structure [packages/core/src/tools/tool-builder/builder.ts:53-60](). It handles Fine-Grained Authorization (FGA) checks, RequestContext merging, and provider-specific schema compat layers.

For details on schema conversion layers, compatibility wrappers, and builder patterns, see [Tool Builder and Schema Conversion](#6.2).

Sources: [packages/core/src/tools/tool-builder/builder.ts:3-98](), [packages/core/src/tools/tool-builder/builder.test.ts:55-112]()

---

