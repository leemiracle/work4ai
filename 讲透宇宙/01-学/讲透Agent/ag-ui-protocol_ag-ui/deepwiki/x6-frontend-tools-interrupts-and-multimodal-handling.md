<!-- source: DeepWiki mcp.deepwiki.com · repo ag-ui-protocol/ag-ui · extra page Frontend Tools, Interrupts, and Multimodal Handling · fetched 2026-11-13 -->

# Frontend Tools, Interrupts, and Multimodal Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dojo/e2e/featurePages/MultiAgentPage.ts](apps/dojo/e2e/featurePages/MultiAgentPage.ts)
- [apps/dojo/e2e/multi-agent-strands-fixtures.ts](apps/dojo/e2e/multi-agent-strands-fixtures.ts)
- [apps/dojo/e2e/tests/awsStrandsTests/multiAgentPage.spec.ts](apps/dojo/e2e/tests/awsStrandsTests/multiAgentPage.spec.ts)
- [apps/dojo/e2e/tests/awsStrandsTypescriptTests/multiAgentPage.spec.ts](apps/dojo/e2e/tests/awsStrandsTypescriptTests/multiAgentPage.spec.ts)
- [apps/dojo/src/app/[integrationId]/feature/(v2)/multi_agent/README.mdx](apps/dojo/src/app/[integrationId]/feature/(v2)/multi_agent/README.mdx)
- [apps/dojo/src/app/[integrationId]/feature/(v2)/multi_agent/page.tsx](apps/dojo/src/app/[integrationId]/feature/(v2)/multi_agent/page.tsx)
- [integrations/aws-strands/python/examples/server/api/multi_agent.py](integrations/aws-strands/python/examples/server/api/multi_agent.py)
- [integrations/aws-strands/python/src/ag_ui_strands/a2ui_tool.py](integrations/aws-strands/python/src/ag_ui_strands/a2ui_tool.py)
- [integrations/aws-strands/python/src/ag_ui_strands/citations.py](integrations/aws-strands/python/src/ag_ui_strands/citations.py)
- [integrations/aws-strands/python/tests/json_wire_fixture.py](integrations/aws-strands/python/tests/json_wire_fixture.py)
- [integrations/aws-strands/python/tests/test_citations.py](integrations/aws-strands/python/tests/test_citations.py)
- [integrations/aws-strands/python/tests/test_hook_error_events.py](integrations/aws-strands/python/tests/test_hook_error_events.py)
- [integrations/aws-strands/python/tests/test_interrupt_bookkeeping_persistence.py](integrations/aws-strands/python/tests/test_interrupt_bookkeeping_persistence.py)
- [integrations/aws-strands/python/tests/test_interrupt_protocol.py](integrations/aws-strands/python/tests/test_interrupt_protocol.py)
- [integrations/aws-strands/python/tests/test_json_wire_parity.py](integrations/aws-strands/python/tests/test_json_wire_parity.py)
- [integrations/aws-strands/python/tests/test_messages_snapshot.py](integrations/aws-strands/python/tests/test_messages_snapshot.py)
- [integrations/aws-strands/python/tests/test_multiagent_orchestrator.py](integrations/aws-strands/python/tests/test_multiagent_orchestrator.py)
- [integrations/aws-strands/python/tests/test_non_text_tool_results.py](integrations/aws-strands/python/tests/test_non_text_tool_results.py)
- [integrations/aws-strands/python/tests/test_raw_and_inner_agent_events.py](integrations/aws-strands/python/tests/test_raw_and_inner_agent_events.py)
- [integrations/aws-strands/python/tests/test_thread_busy.py](integrations/aws-strands/python/tests/test_thread_busy.py)
- [integrations/aws-strands/python/tests/test_tool_stream_event_handler.py](integrations/aws-strands/python/tests/test_tool_stream_event_handler.py)
- [integrations/aws-strands/typescript/src/__tests__/a2ui-e2e.test.ts](integrations/aws-strands/typescript/src/__tests__/a2ui-e2e.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/a2ui-tool.test.ts](integrations/aws-strands/typescript/src/__tests__/a2ui-tool.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/citations.test.ts](integrations/aws-strands/typescript/src/__tests__/citations.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/context-forwarding.test.ts](integrations/aws-strands/typescript/src/__tests__/context-forwarding.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/continuation-prompt.test.ts](integrations/aws-strands/typescript/src/__tests__/continuation-prompt.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/endpoint-capabilities.test.ts](integrations/aws-strands/typescript/src/__tests__/endpoint-capabilities.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/interrupt-bookkeeping-persistence.test.ts](integrations/aws-strands/typescript/src/__tests__/interrupt-bookkeeping-persistence.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/interrupt-client-tool-guard.test.ts](integrations/aws-strands/typescript/src/__tests__/interrupt-client-tool-guard.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/interrupt-cold-restart.test.ts](integrations/aws-strands/typescript/src/__tests__/interrupt-cold-restart.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/interrupt-generic.test.ts](integrations/aws-strands/typescript/src/__tests__/interrupt-generic.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/interrupt-native.test.ts](integrations/aws-strands/typescript/src/__tests__/interrupt-native.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/interrupt-rule-gate.test.ts](integrations/aws-strands/typescript/src/__tests__/interrupt-rule-gate.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/raw-content-block.test.ts](integrations/aws-strands/typescript/src/__tests__/raw-content-block.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/raw-fallback.test.ts](integrations/aws-strands/typescript/src/__tests__/raw-fallback.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/thread-busy.test.ts](integrations/aws-strands/typescript/src/__tests__/thread-busy.test.ts)
- [integrations/aws-strands/typescript/src/__tests__/tool-approval-gate.test.ts](integrations/aws-strands/typescript/src/__tests__/tool-approval-gate.test.ts)
- [integrations/aws-strands/typescript/src/a2ui-tool.ts](integrations/aws-strands/typescript/src/a2ui-tool.ts)
- [integrations/aws-strands/typescript/src/citations.ts](integrations/aws-strands/typescript/src/citations.ts)
- [integrations/aws-strands/typescript/src/endpoint.ts](integrations/aws-strands/typescript/src/endpoint.ts)

</details>



This section documents the implementation of frontend proxy tools, native interrupt and checkpoint handling, multi-agent orchestration, multimodal content conversion, integrated citations, and A2UI tooling within the AWS Strands integration of the AG-UI protocol. It covers the data flows, key functions, and classes enabling these capabilities and illustrates the bridge between natural language event streams and underlying code entities.

---

## 1. Frontend Proxy Tools and Native Interrupt Handling

### Proxy Tools for Frontend Interaction

The AWS Strands integration extends AG-UI agent capabilities by providing proxy tools that enable frontend consumers to interact with the agent ecosystem effectively. These tools serve as an abstraction layer, producing and consuming AG-UI events synchronized with Strands SDK message formats.

### Native Interrupt Support

Native interrupt handling is realized by detecting Strands SDK `AgentResult` objects with `stopReason === "interrupt"` [integrations/aws-strands/typescript/src/__tests__/interrupt-native.test.ts:59-69](). When such interrupts occur:

- The adapter emits an interrupt-variant `RUN_FINISHED` event with outcome details [integrations/aws-strands/typescript/src/__tests__/interrupt-native.test.ts:110-125]().
- Interrupt IDs are recorded on the thread to recognize follow-up `resume[]` requests [integrations/aws-strands/typescript/src/__tests__/interrupt-native.test.ts:123-125]().
- Interrupts are checkpointed via session management (`saveSnapshot`) before control returns to the client, ensuring that the interrupt state survives cold restarts [integrations/aws-strands/typescript/src/__tests__/interrupt-native.test.ts:127-151](), [integrations/aws-strands/typescript/src/__tests__/interrupt-cold-restart.test.ts:1-9]().

This behavior is thoroughly tested in [integrations/aws-strands/typescript/src/__tests__/interrupt-native.test.ts:1-195](), where mock agent results simulate interrupt conditions and verify correct emission and persistence.

### Key Implementation Notes

- The adapter maintains tracking maps for pending interrupts keyed by thread ID [integrations/aws-strands/typescript/src/__tests__/interrupt-native.test.ts:100-106]().
- Resuming from interrupts requires matching resume entries to recorded interrupt IDs; unmatched ones trigger `UNKNOWN_INTERRUPT_ID` handling [integrations/aws-strands/typescript/src/__tests__/interrupt-native.test.ts:187-195]().
- Checkpointing is performed through a `saveSnapshot` function provided by session management, capturing the interrupted agent state for durable persistence [integrations/aws-strands/typescript/src/__tests__/interrupt-native.test.ts:127-151]().

Sources:
- integrations/aws-strands/typescript/src/__tests__/interrupt-native.test.ts:1-195()
- integrations/aws-strands/typescript/src/__tests__/interrupt-cold-restart.test.ts:1-9()

---

## Diagrams

### Diagram 1: Natural Language Space to Code Entities - Interrupt and Proxy Tool Handling

```mermaid
graph TD
  NL2["NaturalLanguageSpace:InterruptHandling"]
  STRANDSAG2["StrandsAgent"]
  INTERRUPT_RES["InterruptResponseContent"]
  PENDING_MAP["_pendingInterruptsByThread"]
  CLIENT_RESUME["ClientSendsResumeEntry"]
  SAVE_SNAPSHOT["saveSnapshot()"]

  NL2 --> STRANDSAG2
  STRANDSAG2 --> PENDING_MAP
  CLIENT_RESUME --> STRANDSAG2
  STRANDSAG2 --> INTERRUPT_RES
  INTERRUPT_RES -. "forwards" .-> STRANDSAG_SDK["StrandsSDKInvoke"]
  STRANDSAG2 --> SAVE_SNAPSHOT
```

*Shows the interrupt lifecycle from natural language conversation to internal StrandsAgent code, including client resume interaction, checkpointing, and forwarding interrupts to the Strands SDK.*

Sources:
- integrations/aws-strands/typescript/src/__tests__/interrupt-native.test.ts:1-195()
- integrations/aws-strands/typescript/src/__tests__/interrupt-cold-restart.test.ts:1-9()

---

## 2. Multi-Agent Orchestration Support

### Purpose and Role

A critical feature enabled in the `StrandsAgent` adapter is support for multi-agent orchestration, configured as Graph or Swarm topologies [integrations/aws-strands/python/tests/test_multiagent_orchestrator.py:1-10](). This mechanism allows multiple subagents (nodes) to collaborate within a single interaction thread.

### Architecture and Data Flow

- The adapter detects orchestrators by the presence of an orchestrator object exposing an async event stream (`stream_async`) and a `nodes` collection [integrations/aws-strands/python/tests/test_multiagent_orchestrator.py:30-57]().
- Each node in this orchestrator is represented as a mini-agent with its own lifecycle events (`multiagent_node_start`, `multiagent_node_stop`), routing messages and states [integrations/aws-strands/python/tests/test_multiagent_orchestrator.py:177-192]().
- Handoffs between nodes are modeled as events (`multiagent_handoff`) indicating the transfer of control or data [integrations/aws-strands/python/tests/test_multiagent_orchestrator.py:183-187]().

Multi-agent orchestrator support is verified by tests replaying scripted event sequences, checking the exact event order and payload emitted on the AG-UI wire [integrations/aws-strands/python/tests/test_multiagent_orchestrator.py:1-204]().

Sources:
- integrations/aws-strands/python/tests/test_multiagent_orchestrator.py:1-204()

---

## Diagrams

### Diagram 2: Natural Language Space to Code Entities - Multi-Agent Orchestration

```mermaid
graph TD
  NL["NaturalLanguageSpace:MultiAgentOrchestration"]
  AGUIM["AGUIMultiAgentEvents"]
  FAKEORC["FakeOrchestrator"]
  STRANDSAG["StrandsAgent"]
  NODESTRM["multiagent_node_stream Events"]
  HANDOFF["multiagent_handoff Events"]

  NL --> AGUIM
  AGUIM --> FAKEORC
  FAKEORC --> STRANDSAG
  STRANDSAG --> NODESTRM
  STRANDSAG --> HANDOFF
```

*This diagram maps how multi-agent orchestration concepts correspond to concrete test infrastructure (`FakeOrchestrator`), the `StrandsAgent` adapter, and streaming events generated on the AG-UI wire.*

Sources:
- integrations/aws-strands/python/tests/test_multiagent_orchestrator.py:1-204()

---

## 3. Multimodal Content Conversion and Non-Text Results

### Motivation

AG-UI supports multimodal content types (text, images, documents, video) which must be converted to Strands SDK native `ContentBlock` formats for processing and transport [integrations/aws-strands/python/tests/test_non_text_tool_results.py:1-125]().

### Conversion Process and Non-Text Tool Results

Tool results containing non-text blocks (such as `json`, `image`, `document`, or `video`) are serialized and forwarded correctly across agent boundaries [integrations/aws-strands/python/tests/test_non_text_tool_results.py:80-125](). Binary sources (like image bytes) are base64-encoded [integrations/aws-strands/python/tests/test_non_text_tool_results.py:84-123](), and JSON structures are normalized via wire dumps [integrations/aws-strands/python/tests/test_non_text_tool_results.py:171-175]().

Sources:
- integrations/aws-strands/python/tests/test_non_text_tool_results.py:1-175()

---

## 4. A2UI Tooling Integration

### Overview

A2UI (Agent to User Interface) tooling enables agents to generate rich UI surfaces responsively by composing A2UI operations. The AWS Strands adapter integrates this via a thin glue layer over the `@ag-ui/a2ui-toolkit` [integrations/aws-strands/typescript/src/a2ui-tool.ts:1-26]().

### Key Functions and Classes

- `getA2UITools(params, glue?)`: Builds a Strands tool named `generate_a2ui` that runs a sub-agent implementing A2UI surface generation using the toolkit's recovery loop and prompt orchestration [integrations/aws-strands/typescript/src/a2ui-tool.ts:135-147](), [integrations/aws-strands/typescript/src/__tests__/a2ui-tool.test.ts:74-91]().
- `planA2UIInjection(...)`: Decision logic executed per run to conditionally auto-inject the A2UI render tool based on runtime flags and model capabilities [integrations/aws-strands/typescript/src/a2ui-tool.ts:1-16](), [integrations/aws-strands/typescript/src/__tests__/a2ui-tool.test.ts:93-147]().

### Message Handling and Streaming

- The toolkit requires AG-UI-shaped messages for history and state management [integrations/aws-strands/typescript/src/a2ui-tool.ts:17-26]().
- The adapter maintains both AG-UI messages (for the toolkit) and Strands messages (for sub-agent invocation) [integrations/aws-strands/typescript/src/a2ui-tool.ts:17-26]().
- Sub-agent streaming progress from `render_a2ui` is translated into synthetic inner tool call events (`TOOL_CALL_START`, `TOOL_CALL_ARGS`, `TOOL_CALL_END`) on the AG-UI wire [integrations/aws-strands/typescript/src/a2ui-tool.ts:87-108]().

Sources:
- integrations/aws-strands/typescript/src/a2ui-tool.ts:1-174()
- integrations/aws-strands/typescript/src/__tests__/a2ui-tool.test.ts:1-174()
- integrations/aws-strands/typescript/src/__tests__/a2ui-e2e.test.ts:1-186()

---

## Summary

This page covers the detailed mechanisms enabling frontend tools, interrupts, checkpoints, multi-agent orchestration, and multimodal handling within the AWS Strands integration for AG-UI. The architecture integrates advanced event translation, tooling, and interrupt-driven approvals to support rich, interactive user experiences.

---

## References

- Multi-agent orchestration tests: [integrations/aws-strands/python/tests/test_multiagent_orchestrator.py:1-204]()
- Native interrupt handling flow and tests: [integrations/aws-strands/typescript/src/__tests__/interrupt-native.test.ts:1-195]()
- Non-text tool results tests: [integrations/aws-strands/python/tests/test_non_text_tool_results.py:1-175]()
- A2UI toolkit integration code and tests: [integrations/aws-strands/typescript/src/a2ui-tool.ts:1-174](), [integrations/aws-strands/typescript/src/__tests__/a2ui-tool.test.ts:1-174]()

Sources:
- integrations/aws-strands/python/tests/test_multiagent_orchestrator.py
- integrations/aws-strands/typescript/src/__tests__/interrupt-native.test.ts
- integrations/aws-strands/python/tests/test_non_text_tool_results.py
- integrations/aws-strands/typescript/src/a2ui-tool.ts
- integrations/aws-strands/typescript/src/__tests__/a2ui-tool.test.ts

---

