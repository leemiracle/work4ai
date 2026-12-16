<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · page 11 Advanced Features · fetched 2026-11-13 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pydantic_ai_slim/pydantic_ai/_output.py](pydantic_ai_slim/pydantic_ai/_output.py)
- [pydantic_ai_slim/pydantic_ai/_tool_execution.py](pydantic_ai_slim/pydantic_ai/_tool_execution.py)
- [pydantic_ai_slim/pydantic_ai/_utils.py](pydantic_ai_slim/pydantic_ai/_utils.py)
- [pydantic_evals/pydantic_evals/_utils.py](pydantic_evals/pydantic_evals/_utils.py)
- [pydantic_graph/pydantic_graph/_utils.py](pydantic_graph/pydantic_graph/_utils.py)
- [pydantic_graph/pydantic_graph/exceptions.py](pydantic_graph/pydantic_graph/exceptions.py)
- [tests/durable_exec/test_workflow_side_determinism.py](tests/durable_exec/test_workflow_side_determinism.py)
- [tests/evals/test_utils.py](tests/evals/test_utils.py)
- [tests/graph/test_utils.py](tests/graph/test_utils.py)
- [tests/test_agent_output_schemas.py](tests/test_agent_output_schemas.py)
- [tests/test_custom_events.py](tests/test_custom_events.py)
- [tests/test_run_cancellation.py](tests/test_run_cancellation.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



## Purpose and scope

This page surveys advanced Pydantic AI features that extend the core agent workflow: direct model requests, multi-agent coordination, formatting and exception utilities, extensibility, and realtime voice/audio sessions. As a parent page, it provides a high-level overview of each topic and links to dedicated child pages for deep technical details. [pydantic_ai_slim/pydantic_ai/_utils.py:1-63]()

Sources: [pydantic_ai_slim/pydantic_ai/_utils.py:1-63]()

---

## Direct Model Requests

The `pydantic_ai.direct` module provides lower-level model request functions for applications that need direct LLM interactions without managing an entire `Agent` run loop. It supports asynchronous and synchronous non-streaming and streaming requests. For full details and API signatures, see [Direct Model Requests](#11.1). [pydantic_ai_slim/pydantic_ai/_utils.py:85-115]()

Sources: [pydantic_ai_slim/pydantic_ai/_utils.py:85-115]()

---

## Multi-Agent Applications

Multi-agent architectures allow agents to delegate tasks, hand off control programmatically, or participate in graph-based workflows. Delegation enables a parent agent to invoke a sub-agent via tool execution while retaining context and usage statistics. For architectural patterns and implementation guidance, see [Multi-Agent Applications](#11.2). [pydantic_ai_slim/pydantic_ai/_tool_execution.py:100-123]()

**Delegation concept mapped to code entities**

```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
    A1["Parent agent delegates a task"] --> A2["Delegate completes work"]
    A2 --> A3["Parent resumes with delegate result"]
  end
  subgraph "CodeEntitySpace"
    B1["Agent.run"] --> B2["@agent.tool"]
    B2 --> B3["RunContext"]
    B3 --> B4["DelegateAgent.run"]
    B4 --> B5["AgentRunResult.output"]
  end
  A1 -.-> B2
  A2 -.-> B4
  A3 -.-> B5
```

Sources: [pydantic_ai_slim/pydantic_ai/_tool_execution.py:100-123]()

---

## Format Utilities and Exceptions

Pydantic AI exports specialized formatting helpers like `format_as_xml` and `format_prompt` alongside a robust exception hierarchy (`UserError`, `ModelRetry`, `ToolRetryError`, etc.) to facilitate prompt engineering and error recovery. For comprehensive documentation, see [Format Utilities and Exceptions](#11.3). [pydantic_ai_slim/pydantic_ai/_output.py:20-37]()

**Prompt formatting concept mapped to code entities**

```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
    C1["Structure data for a prompt"] --> C2["Build formatted prompt"]
    C2 --> C3["Handle run or tool errors"]
  end
  subgraph "CodeEntitySpace"
    D1["format_as_xml"] --> D2["format_prompt"]
    D2 --> D3["Agent instructions"]
    D3 --> D4["pydantic_ai exceptions"]
  end
  C1 -.-> D1
  C2 -.-> D2
  C3 -.-> D4
```

Sources: [pydantic_ai_slim/pydantic_ai/_output.py:20-37]()

---

## Extensibility and Publishing Capability Packages

The extensibility subsystem allows developers to bundle reusable behaviors, hooks, and toolsets into modular capability packages. Third-party packages integrate cleanly via `Agent(capabilities=[...])`, promoting code reuse across different agent projects. For details on authoring and publishing capabilities, see [Extensibility and Publishing Capability Packages](#11.4). [tests/test_custom_events.py:119-143]()

Sources: [tests/test_custom_events.py:119-143]()

---

## Realtime Voice and Audio Sessions

Realtime models support bidirectional audio, text, and streaming sessions via persistent connections rather than traditional request-response turns. The `RealtimeSession` state machine handles audio codecs, turn detection, tool execution, and event broadcasting. For lifecycle management, provider backends, and testing utilities, see [Realtime Voice and Audio Sessions](#11.5). [tests/test_run_cancellation.py:38-70]()

**Realtime session flow mapped to code entities**

```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
    E1["User sends audio or text"] --> E2["Provider streams response"]
    E2 --> E3["Agent invokes a tool"]
    E3 --> E4["Application receives session events"]
  end
  subgraph "CodeEntitySpace"
    F1["Agent.realtime"] --> F2["AgentRealtime.session"]
    F2 --> F3["RealtimeSession.send"]
    F3 --> F4["RealtimeConnection.send"]
    F4 --> F5["RealtimeConnection"]
  end
  E1 -.-> F3
  E2 -.-> F4
  E3 -.-> F2
  E4 -.-> F5
```

Sources: [tests/test_run_cancellation.py:38-70]()

---

## Example Applications

The repository includes a diverse set of example applications demonstrating real-world use cases such as weather retrieval, chat interfaces, RAG pipelines, SQL generation, streaming responses, and Slack lead qualification. For a guided tour of the examples package and test setups, see [Example Applications](#11.6). [tests/test_agent_output_schemas.py:10-25]()

Sources: [tests/test_agent_output_schemas.py:10-25]()

---

## Framework Comparisons and Migration

To assist developers transitioning from alternative frameworks, Pydantic AI provides detailed comparisons against other agent ecosystems along with dedicated migration documentation. For a summary of migration paths and framework differences, see [Framework Comparisons and Migration](#11.7). [tests/durable_exec/test_workflow_side_determinism.py:1-47]()

Sources: [tests/durable_exec/test_workflow_side_determinism.py:1-47]()

---

