<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/spring-ai-alibaba · extra page Built-in Hooks · fetched 2026-11-19 -->

# Built-in Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Prioritized.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Prioritized.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/AgentHook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/AgentHook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/Hook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/Hook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/JumpTo.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/JumpTo.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/ModelHook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/ModelHook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/hip/HumanInTheLoopHook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/hip/HumanInTheLoopHook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/AgentCommand.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/AgentCommand.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/MessagesAgentHook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/MessagesAgentHook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/MessagesModelHook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/MessagesModelHook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/UpdatePolicy.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/UpdatePolicy.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/modelcalllimit/ModelCallLimitHook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/modelcalllimit/ModelCallLimitHook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/pii/PIIDetectionHook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/pii/PIIDetectionHook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/shelltool/ShellToolAgentHook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/shelltool/ShellToolAgentHook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/skills/SkillsAgentHook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/skills/SkillsAgentHook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/summarization/SummarizationHook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/summarization/SummarizationHook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/toolcalllimit/ToolCallLimitHook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/toolcalllimit/ToolCallLimitHook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/contextediting/ContextEditingInterceptor.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/contextediting/ContextEditingInterceptor.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/skills/SkillsInterceptor.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/skills/SkillsInterceptor.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/AgentSkillsTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/AgentSkillsTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/messages/MessagesModelHookTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/messages/MessagesModelHookTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/modelcalllimit/ModelCallLimitTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/modelcalllimit/ModelCallLimitTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/pii/PIIDectionHookTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/pii/PIIDectionHookTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/shelltool/ShellToolAgentTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/shelltool/ShellToolAgentTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/summarization/SummarizationTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/summarization/SummarizationTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/toolcalllimit/ToolCallLimitTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/toolcalllimit/ToolCallLimitTest.java)
- [spring-ai-alibaba-agent-framework/src/test/resources/skills/grouped-tools-test/SKILL.md](spring-ai-alibaba-agent-framework/src/test/resources/skills/grouped-tools-test/SKILL.md)
- [spring-ai-alibaba-agent-framework/src/test/resources/skills/pdf-extractor/SKILL.md](spring-ai-alibaba-agent-framework/src/test/resources/skills/pdf-extractor/SKILL.md)
- [spring-ai-alibaba-agent-framework/src/test/resources/skills/pdf-extractor/scripts/extract_pdf.py](spring-ai-alibaba-agent-framework/src/test/resources/skills/pdf-extractor/scripts/extract_pdf.py)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/state/strategy/AppendStrategy.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/state/strategy/AppendStrategy.java)

</details>



This page documents the built-in hook implementations provided by the Spring AI Alibaba agent framework. These hooks extend `ReactAgent` behavior by intercepting the execution flow at specific positions (e.g., `BEFORE_MODEL`, `AFTER_MODEL`) to provide features like conversation summarization, human-in-the-loop approvals, call limits, and PII detection.

## Overview

Built-in hooks are categorized by their primary function and the `HookPosition` they occupy in the `ReactAgent` graph.

| Hook Class | Position(s) | Primary Purpose |
|:---|:---|:---|
| `InstructionAgentHook` | `BEFORE_AGENT` | Injects system instructions and base context. |
| `HumanInTheLoopHook` | `AFTER_MODEL` | Review and approve/edit/reject tool calls before execution. |
| `SummarizationHook` | `BEFORE_MODEL` | Summarizes conversation history when token limits are reached. |
| `ModelCallLimitHook` | `BEFORE_MODEL`, `AFTER_MODEL` | Limits the number of LLM calls per thread or run. |
| `ToolCallLimitHook` | `BEFORE_MODEL`, `AFTER_MODEL` | Limits the number of tool executions. |
| `PIIDetectionHook` | `BEFORE_MODEL` | Detects and masks Sensitive Information (PII) in messages. |
| `SkillsAgentHook` | `BEFORE_AGENT` | Automatically loads and registers agent "Skills". |

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/hip/HumanInTheLoopHook.java:47-48](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/summarization/SummarizationHook.java:58-59](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/modelcalllimit/ModelCallLimitHook.java:40-41](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/toolcalllimit/ToolCallLimitHook.java:39-40](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/skills/SkillsAgentHook.java:23]()

---

## Human-in-the-Loop (HITL) Hook

### Purpose and Implementation
`HumanInTheLoopHook` implements the `InterruptableAction` interface. It is specifically designed to pause agent execution after the model generates tool calls but before they are executed by the `AgentToolNode`.

**Data Flow for HITL Approval:**
1. The LLM returns an `AssistantMessage` containing `toolCalls`.
2. `HumanInTheLoopHook` triggers an interruption, returning `InterruptionMetadata` to the caller [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/hip/HumanInTheLoopHook.java:148-169]().
3. The user provides feedback (Approved, Edited, or Rejected) via `RunnableConfig.HUMAN_FEEDBACK_METADATA_KEY`.
4. Upon resume, the hook processes the feedback in `afterModel`:
   - **APPROVED**: Tool call proceeds as is [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/hip/HumanInTheLoopHook.java:99-101]().
   - **EDITED**: Arguments are replaced with user-provided values [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/hip/HumanInTheLoopHook.java:102-105]().
   - **REJECTED**: A `ToolResponseMessage` is injected explaining the rejection to the LLM [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/hip/HumanInTheLoopHook.java:106-110]().

### HITL Logic Diagram
```mermaid
sequenceDiagram
    participant Agent as "ReactAgent"
    participant LLM as "AgentLlmNode"
    participant HITL as "HumanInTheLoopHook (AFTER_MODEL)"
    participant Tool as "AgentToolNode"

    Agent->>LLM: invoke model
    LLM-->>Agent: AssistantMessage (ToolCalls)
    Agent->>HITL: interrupt(nodeId, state, config)
    HITL-->>Agent: InterruptionMetadata (Paused)
    Note over Agent: Wait for User Feedback
    Agent->>HITL: apply(state, config) [Resume]
    HITL->>HITL: Process Feedback (Approve/Edit/Reject)
    HITL-->>Agent: Updated State (Modified Messages)
    Agent->>Tool: Execute Approved/Edited Tools
```
Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/hip/HumanInTheLoopHook.java:48-145](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/hip/HumanInTheLoopHook.java:148-169]()

---

## Summarization Hook

### Context Management
`SummarizationHook` monitors the token count of the conversation history. When the count exceeds `maxTokensBeforeSummary`, it uses a secondary `ChatModel` call to condense older messages into a single `SystemMessage` summary.

**Key Features:**
- **Safe Cutoff**: Uses `findSafeCutoff` to ensure AI/Tool message pairs (Assistant tool calls and their corresponding Tool responses) are not split during summarization [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/summarization/SummarizationHook.java:175-190]().
- **Preservation**: Optionally keeps the first `UserMessage` to maintain the original intent [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/summarization/SummarizationHook.java:125-132]().
- **Update Policy**: Uses `UpdatePolicy.REPLACE` to swap the long history with the summary + recent messages [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/summarization/SummarizationHook.java:166]().

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/summarization/SummarizationHook.java:44-59](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/summarization/SummarizationHook.java:103-167]()

---

## Execution Limits (Model & Tool)

The framework provides hooks to prevent infinite loops or excessive cost by enforcing limits on calls.

### ModelCallLimitHook
Tracks `AssistantMessage` generation. It supports two scopes:
- **Thread Limit**: Total calls across the lifetime of a thread ID, stored in `__model_call_limit_thread_count__` [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/modelcalllimit/ModelCallLimitHook.java:43-46]().
- **Run Limit**: Calls within a single `invoke()` execution, stored in `__model_call_limit_run_count__` [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/modelcalllimit/ModelCallLimitHook.java:44-47]().

**Exit Behaviors:**
- `ERROR`: Throws `ModelCallLimitExceededException` [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/modelcalllimit/ModelCallLimitHook.java:73-80]().
- `END`: Injects a final `AssistantMessage` explaining the limit and jumps to the `JumpTo.end` node [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/modelcalllimit/ModelCallLimitHook.java:81-97]().

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/modelcalllimit/ModelCallLimitHook.java:34-41](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/modelcalllimit/ModelCallLimitHook.java:61-101]()

### ToolCallLimitHook
Functions similarly to the model limit but tracks specific tool invocations. It can be configured to track all tools or a specific tool by name [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/toolcalllimit/ToolCallLimitHook.java:45-47]().

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/toolcalllimit/ToolCallLimitHook.java:34-48](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/toolcalllimit/ToolCallLimitHook.java:111-153]()

---

## Skills and Interceptors

### SkillsAgentHook & SkillsInterceptor
The "Skills" system allows agents to load complex instructions and tools from external `SKILL.md` files [spring-ai-alibaba-agent-framework/src/test/resources/skills/pdf-extractor/SKILL.md:1-4]().

**Flow:**
1. `SkillsAgentHook` (Position: `BEFORE_AGENT`) loads skills into a `SkillRegistry` (e.g., `FileSystemSkillRegistry` or `ClasspathSkillRegistry`) [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/skills/SkillsAgentHook.java:19-23]().
2. `SkillsInterceptor` (Model Interceptor) injects the skill metadata into the system prompt using a progressive disclosure pattern [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/skills/SkillsInterceptor.java:49-53]().
3. If the LLM needs a skill, it calls the `read_skill` tool [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/skills/SkillsInterceptor.java:124-126](). The interceptor then scans the `AssistantMessage` and dynamically injects the relevant `ToolCallbacks` for that skill into the `ModelRequest` [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/skills/SkillsInterceptor.java:127-139]().

### Skills Integration Diagram
```mermaid
graph TD
    subgraph "Code Entity Space"
        SAH["SkillsAgentHook"]
        SR["SkillRegistry"]
        SI["SkillsInterceptor"]
        RST["ReadSkillTool"]
    end

    subgraph "Natural Language Space"
        MD["SKILL.md Files"]
        SP["System Prompt"]
    end

    MD -->|Loaded by| SAH
    SAH -->|Stores in| SR
    SR -->|Read by| SI
    SI -->|Enhances| SP
    SP -->|LLM Requests Skill| RST
    RST -->|Triggers| SI
    SI -->|Injects| Tools["Skill-Specific Tools"]
```
Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/skills/SkillsInterceptor.java:117-154](), [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/AgentSkillsTest.java:168-180]()

---

## Context Editing Interceptor

While not a standard "Hook", `ContextEditingInterceptor` provides similar lifecycle extension by managing the message window. It clears older tool results (replacing them with a `[cleared]` placeholder) to stay within large context windows while preserving the conversation structure [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/contextediting/ContextEditingInterceptor.java:54-55]().

**Configuration Parameters:**
- `trigger`: Token threshold to start clearing [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/contextediting/ContextEditingInterceptor.java:56]().
- `keep`: Number of recent tool results to preserve [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/contextediting/ContextEditingInterceptor.java:58]().
- `clearAtLeast`: Minimum tokens to clear once triggered [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/contextediting/ContextEditingInterceptor.java:57]().

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/contextediting/ContextEditingInterceptor.java:45-51](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/contextediting/ContextEditingInterceptor.java:81-170]()

---

