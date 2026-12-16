<!-- source: DeepWiki mcp.deepwiki.com · repo livekit/agents · page 8 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [examples/warm-transfer/README.md](examples/warm-transfer/README.md)
- [examples/warm-transfer/support_agent.py](examples/warm-transfer/support_agent.py)
- [examples/warm-transfer/twilio_connector_warm_transfer.py](examples/warm-transfer/twilio_connector_warm_transfer.py)
- [examples/warm-transfer/warm_transfer.py](examples/warm-transfer/warm_transfer.py)
- [livekit-agents/livekit/agents/__init__.py](livekit-agents/livekit/agents/__init__.py)
- [livekit-agents/livekit/agents/beta/workflows/__init__.py](livekit-agents/livekit/agents/beta/workflows/__init__.py)
- [livekit-agents/livekit/agents/beta/workflows/utils.py](livekit-agents/livekit/agents/beta/workflows/utils.py)
- [livekit-agents/livekit/agents/beta/workflows/warm_transfer.py](livekit-agents/livekit/agents/beta/workflows/warm_transfer.py)
- [livekit-agents/livekit/agents/llm/__init__.py](livekit-agents/livekit/agents/llm/__init__.py)
- [livekit-agents/livekit/agents/llm/chat_context.py](livekit-agents/livekit/agents/llm/chat_context.py)
- [livekit-agents/livekit/agents/utils/aio/debounce.py](livekit-agents/livekit/agents/utils/aio/debounce.py)
- [livekit-agents/livekit/agents/voice/__init__.py](livekit-agents/livekit/agents/voice/__init__.py)
- [livekit-agents/livekit/agents/voice/agent.py](livekit-agents/livekit/agents/voice/agent.py)
- [livekit-agents/livekit/agents/voice/agent_activity.py](livekit-agents/livekit/agents/voice/agent_activity.py)
- [livekit-agents/livekit/agents/voice/agent_session.py](livekit-agents/livekit/agents/voice/agent_session.py)
- [livekit-agents/livekit/agents/voice/events.py](livekit-agents/livekit/agents/voice/events.py)
- [livekit-agents/livekit/agents/voice/generation.py](livekit-agents/livekit/agents/voice/generation.py)
- [tests/test_debounce.py](tests/test_debounce.py)

</details>



This section covers advanced features and patterns in the LiveKit Agents framework that enable sophisticated multi-agent workflows, fine-grained control over conversation state, and robust testing strategies. These capabilities are essential for building production-grade voice AI applications with complex requirements beyond basic question-answering patterns.

For information about basic agent creation and pipeline customization, see [Building Agents](#3). For deployment strategies and production considerations, see [Production Deployment](#7).

## Overview

The Advanced Topics section encompasses five primary areas:

1.  **Agent Handoffs and Workflows** ([Agent Handoffs and Workflows](#8.1)) — Mechanisms for transitioning between specialized agents using `AgentTask` [livekit-agents/livekit/agents/voice/agent.py:50](), enabling multi-agent handoffs via tool calls and task-specific state management. This includes `TaskGroup` for orchestrating sequences of tasks.
2.  **Chat Context Management** ([Chat Context Management](#8.2)) — Deep control over conversation history, including manipulation of `ChatMessage`, `FunctionCall`, and `AgentHandoff` [livekit-agents/livekit/agents/__init__.py:48-52](), and provider-specific format conversion.
3.  **Testing and Evaluation** ([Testing and Evaluation](#8.3)) — Infrastructure for testing agent behavior, including `RunResult` assertion helpers [livekit-agents/livekit/agents/__init__.py:273]() and the evals framework (`Judge`, `JudgmentResult`) for measuring intent and accuracy.
4.  **Remote Sessions and Distributed Agents** ([Remote Sessions and Distributed Agents](#8.4)) — Architecture for distributed agent communication using `SessionTransport` and `SessionHost` abstractions [livekit-agents/livekit/agents/voice/remote_session.py:91]().
5.  **Durable Functions and Serializable Coroutines** ([Durable Functions and Serializable Coroutines](#8.5)) — Use of the `livekit-durable` package for checkpoint/resume patterns in long-running agent workflows.

## System Architecture for Advanced Features

The following diagram illustrates how advanced features integrate with the core agent runtime, specifically how `AgentSession` coordinates multiple `AgentActivity` instances and manages the `ChatContext`.

### Agent Runtime Space
```mermaid
graph TB
    subgraph "AgentSession [livekit/agents/voice/agent_session.py]"
        Session["AgentSession"]
        CurrentActivity["_activity: AgentActivity | None"]
        ChatCtx["_chat_ctx: ChatContext"]
    end
    
    subgraph "Agent Handoff Mechanism"
        UpdateAgent["update_agent()"]
        PauseActivity["activity.pause()"]
        ReusableRes["_ReusableResources [livekit/agents/voice/agent_activity.py]"]
    end
    
    subgraph "ChatContext Structure [livekit/agents/llm/chat_context.py]"
        Items["items: list[ChatItem]"]
        Message["ChatMessage"]
        FnCall["FunctionCall"]
        FnOutput["FunctionCallOutput"]
        Handoff["AgentHandoff"]
        ConfigUpdate["AgentConfigUpdate"]
    end
    
    subgraph "Tool Execution Control [livekit/agents/voice/events.py]"
        RunCtx["RunContext"]
        DisallowInt["disallow_interruptions()"]
        WaitPlayout["wait_for_playout()"]
        SpeechHandle["SpeechHandle [livekit/agents/voice/speech_handle.py]"]
    end
    
    Session --> CurrentActivity
    Session --> ChatCtx
    
    UpdateAgent --> PauseActivity
    PauseActivity --> ReusableRes
    
    ChatCtx --> Items
    Items --> Message
    Items --> FnCall
    Items --> FnOutput
    Items --> Handoff
    Items --> ConfigUpdate
    
    FnCall --> RunCtx
    RunCtx --> DisallowInt
    RunCtx --> WaitPlayout
    RunCtx --> SpeechHandle
```
**Sources:** [livekit-agents/livekit/agents/voice/agent_session.py:218-220](), [livekit-agents/livekit/agents/voice/agent_activity.py:174-197](), [livekit-agents/livekit/agents/__init__.py:48-52](), [livekit-agents/livekit/agents/voice/events.py:45-71]()

## Evaluation and Testing Flow

The testing infrastructure allows for fine-grained assertions on agent behavior. `RunResult` records events like `ChatMessageEvent` and `FunctionCallEvent` [livekit-agents/livekit/agents/__init__.py:131-135](), which can then be verified using `RunAssert` [livekit-agents/livekit/agents/__init__.py:273](). For qualitative analysis, the `JudgeGroup` runs multiple `Evaluator` protocols concurrently.

### Evaluation Pipeline
```mermaid
graph LR
    subgraph "Execution Space"
        SessRun["AgentSession.run()"]
        RunRes["RunResult [livekit/agents/voice/run_result.py]"]
        Events["Recorded Events"]
    end

    subgraph "Verification Space"
        RunAssert["RunAssert [livekit/agents/__init__.py]"]
        JudgeGrp["JudgeGroup [livekit/agents/evals/evaluation.py]"]
        LLMJudge["_evaluate_with_llm() [livekit/agents/evals/judge.py]"]
        Verdict["JudgmentResult [livekit/agents/evals/judge.py]"]
    end

    SessRun --> RunRes
    RunRes --> Events
    Events --> RunAssert
    Events --> JudgeGrp
    JudgeGrp --> LLMJudge
    LLMJudge --> Verdict
```
**Sources:** [livekit-agents/livekit/agents/voice/run_result.py:127-140](), [livekit-agents/livekit/agents/__init__.py:273](), [livekit-agents/livekit/agents/evals/evaluation.py:78-141](), [livekit-agents/livekit/agents/evals/judge.py:116-164]()

## Advanced Feature Summary

| Feature | Primary Use Case | Key Classes | Typical Workflow |
| :--- | :--- | :--- | :--- |
| **Agent Handoffs** | Multi-agent workflows, task delegation | `AgentTask`, `AgentHandoff` | Tool returns `AgentTask` → `AgentActivity` pauses → `AgentSession` switches agent [livekit-agents/livekit/agents/voice/agent.py:50]() |
| **Testing Infrastructure** | Pre-deployment validation | `RunResult`, `RunAssert` | Execute agent turn → Use `RunResult` to verify `ChatMessage` or `FunctionCall` events [livekit-agents/livekit/agents/__init__.py:273]() |
| **Evals Framework** | Accuracy and intent measurement | `Judge`, `JudgmentResult`, `JudgeGroup` | LLM-based judge evaluates conversation against criteria via `submit_verdict` [livekit-agents/livekit/agents/evals/judge.py:116-164]() |
| **Distributed Agents** | Cross-room or remote communication | `RoomSessionTransport`, `SessionHost` | `AgentSession` communicates via binary streams over LiveKit rooms [livekit-agents/livekit/agents/voice/remote_session.py:91]() |
| **Task Groups** | Sequential workflows | `TaskGroup`, `AgentTask` | Orchestrates multiple tasks, allowing regression to previous tasks if requested [livekit-agents/livekit/agents/beta/workflows/task_group.py:8]() |
| **Speech Control** | Fine-grained interruption handling | `SpeechHandle` | Manage interruption holds and priority for specific speech segments [livekit-agents/livekit/agents/voice/speech_handle.py:100]() |
| **Warm Transfer** | Escalating to human agents | `WarmTransferTask` | Agent initiates `WarmTransferTask` to connect user to a human agent via SIP [livekit-agents/livekit/agents/beta/workflows/warm_transfer.py:40-64]() |

**Sources:** [livekit-agents/livekit/agents/__init__.py:273](), [livekit-agents/livekit/agents/voice/agent.py:50](), [livekit-agents/livekit/agents/voice/speech_handle.py:100](), [livekit-agents/livekit/agents/evals/judge.py:116-164](), [livekit-agents/livekit/agents/beta/workflows/task_group.py:8](), [livekit-agents/livekit/agents/beta/workflows/warm_transfer.py:40-64]()

## Next Steps

For detailed information on each advanced topic:

*   **[Agent Handoffs and Workflows](#8.1)** — Learn how to implement multi-agent systems with `AgentTask` [livekit-agents/livekit/agents/voice/agent.py:50]() and specialized workflow utilities like `TaskGroup` [livekit-agents/livekit/agents/beta/workflows/task_group.py:8]().
*   **[Chat Context Management](#8.2)** — Master the `ChatContext` API for conversation state manipulation and provider-specific formatting.
*   **[Testing and Evaluation](#8.3)** — Set up comprehensive testing with `RunResult` assertions [livekit-agents/livekit/agents/__init__.py:273]() and the evaluation framework using `JudgeGroup` [livekit-agents/livekit/agents/evals/evaluation.py:78-141]().
*   **[Remote Sessions and Distributed Agents](#8.4)** — Architecture for distributed agents using `SessionTransport` [livekit-agents/livekit/agents/voice/remote_session.py:91]() and protocol buffer communication.
*   **[Durable Functions and Serializable Coroutines](#8.5)** — Document long-running agent workflows with `livekit-durable`.

**Sources:** [livekit-agents/livekit/agents/__init__.py:273](), [livekit-agents/livekit/agents/voice/agent.py:50](), [livekit-agents/livekit/agents/beta/workflows/task_group.py:8](), [livekit-agents/livekit/agents/evals/evaluation.py:78-141]()

---

