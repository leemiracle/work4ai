<!-- source: DeepWiki mcp.deepwiki.com · repo livekit/agents · page 3 Building Agents · fetched 2026-11-13 -->

# Building Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/__init__.py](livekit-agents/livekit/agents/__init__.py)
- [livekit-agents/livekit/agents/llm/__init__.py](livekit-agents/livekit/agents/llm/__init__.py)
- [livekit-agents/livekit/agents/llm/chat_context.py](livekit-agents/livekit/agents/llm/chat_context.py)
- [livekit-agents/livekit/agents/voice/__init__.py](livekit-agents/livekit/agents/voice/__init__.py)
- [livekit-agents/livekit/agents/voice/agent.py](livekit-agents/livekit/agents/voice/agent.py)
- [livekit-agents/livekit/agents/voice/agent_activity.py](livekit-agents/livekit/agents/voice/agent_activity.py)
- [livekit-agents/livekit/agents/voice/agent_session.py](livekit-agents/livekit/agents/voice/agent_session.py)
- [livekit-agents/livekit/agents/voice/events.py](livekit-agents/livekit/agents/voice/events.py)
- [livekit-agents/livekit/agents/voice/generation.py](livekit-agents/livekit/agents/voice/generation.py)

</details>



This page provides a high-level overview of how to build and configure real-time voice AI agents using the LiveKit Agents framework. An `Agent` encapsulates the core behavior of a voice assistant—including its instructions, models (STT, LLM, TTS, VAD), function tools, and processing pipeline nodes—while an `AgentSession` manages runtime orchestration and I/O integration.

**Scope and Child Pages**: This parent page summarizes the key architectural facets of agent creation. For deep technical details, implementation specifics, and advanced configurations, refer to the respective child pages:
- [Agent Class and Instructions](#3.1) — Document the `Agent` and `AgentTask` classes, how to define agent instructions, configure agent behavior and pipeline nodes, and use expressive presets for provider-specific TTS markup.
- [Function Tools](#3.2) — Explain the tool/function calling system, including `FunctionTool` definition, `RunContext` usage, tool execution lifecycle, MCP integration, agent handoff via tools, and beta toolsets.
- [Session Events and State Management](#3.3) — Document the `AgentEvent` system, including all event types, state transitions (user/agent states), and how to handle events in application code.
- [Custom Agent Nodes](#3.4) — Show how to customize pipeline nodes (`stt_node`, `llm_node`, `tts_node`, `transcription_node`) to modify agent behavior and integrate custom processing, including text transforms and transcription filters.
- [Background Audio, IVR, and AMD](#3.5) — Document the `BackgroundAudioPlayer` system for ambient sounds and hold music, the `IVRActivity` for telephony/DTMF workflows, the AMD system for outbound call classification, built-in audio clips, and `EndCallTool`/`SendDtmfTool` beta utilities.
- [Example Applications](#3.6) — Tour the `examples/` directory (`voice_agents`, `drive_thru`, `frontdesk`, `healthcare`, `hotel_receptionist`, `homepage`, `telephony/bank-ivr`, `avatar`, `survey`, `warm-transfer`, `inference`, `primitives`), explaining what each demonstrates and how to run/deploy them.

---

## Agent Class and Instructions

The `Agent` class (`livekit.agents.voice.agent.Agent`) defines the blueprint for a voice agent, specifying model bindings, lifecycle hooks, and instructions [livekit-agents/livekit/agents/voice/agent.py:48-72](). Instructions can be static strings or dynamic `Instructions` objects tailored for specific input modalities [livekit-agents/livekit/agents/llm/chat_context.py:39-59]().

For comprehensive documentation on defining agent behaviors, task delegation via `AgentTask`, and expressive TTS markup options, see [Agent Class and Instructions](#3.1).

```mermaid
graph TB
    subgraph "Agent Definition"
        AgentClass["Agent<br/>(livekit.agents.voice.agent.Agent)"] --> Instructions["Instructions<br/>(_instructions)"]
        AgentClass --> Tools["Tools & Toolsets<br/>(_tools)"]
        AgentClass --> Models["Model Providers<br/>(_stt, _llm, _tts, _vad)"]
    end

    subgraph "Runtime Orchestration"
        AgentClass --> Activity["AgentActivity<br/>(livekit.agents.voice.agent_activity.AgentActivity)"]
        Activity --> Session["AgentSession<br/>(livekit.agents.voice.agent_session.AgentSession)"]
    end
```
Sources: [livekit-agents/livekit/agents/voice/agent.py:48-72](), [livekit-agents/livekit/agents/llm/chat_context.py:39-59](), [livekit-agents/livekit/agents/voice/agent_activity.py:161-171]()

---

## Function Tools

Agents are equipped with capabilities through function calling. Developers can annotate methods with `@function_tool` or supply custom `Toolset` instances [livekit-agents/livekit/agents/llm/tool_context.py:69-74](). The `RunContext` provides rich execution metadata, filler generation helpers (`with_filler`), and floor-holding capabilities during long-running tool executions [livekit-agents/livekit/agents/voice/events.py:45-172]().

For detailed coverage on tool definition, `RunContext`, Model Context Protocol (MCP) integration, and agent handoffs via tools, see [Function Tools](#3.2).

Sources: [livekit-agents/livekit/agents/llm/tool_context.py:69-74](), [livekit-agents/livekit/agents/voice/events.py:45-172]()

---

## Session Events and State Management

Sessions emit typed events (`AgentEvent`) representing state changes, transcription updates, speech creation, and tool execution lifecycles [livekit-agents/livekit/agents/voice/events.py:13-35](). These events allow application code to react to user and agent state transitions (such as `AgentState` and `UserState`) in real time [livekit-agents/livekit/agents/voice/events.py:7-8]().

For a complete reference of event types, state machine transitions, and event handling patterns, see [Session Events and State Management](#3.3).

Sources: [livekit-agents/livekit/agents/voice/events.py:7-8](), [livekit-agents/livekit/agents/voice/events.py:13-35]()

---

## Custom Agent Nodes

The agent pipeline relies on discrete processing nodes (`stt_node`, `llm_node`, `tts_node`, `transcription_node`) that transform audio streams into text, tokens, and synthesized speech [livekit-agents/livekit/agents/voice/agent.py:230-299](). Developers can override or wrap these nodes to implement custom text transforms, filtering, or specialized inference steps [livekit-agents/livekit/agents/voice/generation.py:149-173]().

For step-by-step instructions on customizing pipeline nodes and text filtering, see [Custom Agent Nodes](#3.4).

Sources: [livekit-agents/livekit/agents/voice/agent.py:230-299](), [livekit-agents/livekit/agents/voice/generation.py:149-173]()

---

## Background Audio, IVR, and AMD

To support complex telephony and production voice scenarios, the framework includes utilities like `BackgroundAudioPlayer` for ambient soundscapes and hold music, `IVRActivity` for handling Dual-Tone Multi-Frequency (DTMF) inputs, and Answering Machine Detection (AMD) classifiers for outbound calls [livekit-agents/livekit/agents/__init__.py:122-123]().

For implementation details on telephony features and built-in audio utilities, see [Background Audio, IVR, and AMD](#3.5).

Sources: [livekit-agents/livekit/agents/__init__.py:122-123]()

---

## Example Applications

The repository contains a robust set of reference examples under `examples/` demonstrating everything from basic voice agents and drive-thru ordering to healthcare bots, avatar integration, and warm transfers [examples/voice_agents/basic_agent.py:1-140]().

For a guided tour of the examples directory and instructions on running and deploying them, see [Example Applications](#3.6).

Sources: [examples/voice_agents/basic_agent.py:1-140]()

---

