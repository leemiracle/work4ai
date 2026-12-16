<!-- source: DeepWiki mcp.deepwiki.com · repo livekit/agents · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/banner_dark.png](.github/banner_dark.png)
- [.github/banner_light.png](.github/banner_light.png)
- [README.md](README.md)
- [examples/README.md](examples/README.md)
- [examples/inference/agent.py](examples/inference/agent.py)
- [examples/telephony/bank-ivr/ivr_navigator_agent.py](examples/telephony/bank-ivr/ivr_navigator_agent.py)
- [examples/voice_agents/README.md](examples/voice_agents/README.md)
- [examples/voice_agents/otel_trace.py](examples/voice_agents/otel_trace.py)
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





This document introduces the LiveKit Agents framework, a Python library for building realtime, programmable voice AI agents that run on servers [README.md:23-31](). It explains the framework's purpose, high-level architecture, and core components.

For information on installing and running your first agent, see [Quick Start](#1.1). For details on the monorepo structure, plugin architecture, dependency management, and versioning across packages, see [Project Structure and Versioning](#1.2). For in-depth coverage of the runtime architecture, see [Core Architecture](#2).

---

## Purpose and Scope

LiveKit Agents is designed for building conversational, multi-modal voice agents that can see, hear, and understand [README.md:27-29](). The framework provides:

- **Flexible AI Integration**: Standardized abstraction layers for Speech-to-Text (STT), Large Language Models (LLM), Text-to-Speech (TTS), Voice Activity Detection (VAD), and Realtime APIs [README.md:35]().
- **Integrated Scheduling & Dispatch**: Built-in task scheduling and worker distribution via `AgentServer` and job management APIs [README.md:36]().
- **Voice Pipeline Management**: Semantic turn detection, preemptive generation, interruption handling, and audio/text synchronization [README.md:40-42]().
- **Ecosystem & Telephony**: Seamless compatibility with WebRTC client SDKs, Model Context Protocol (MCP) servers, and LiveKit's telephony stack [README.md:37-41]().

The framework handles low-level streaming logic and tool orchestration so developers can focus on defining agent instructions and implementing custom function tools [README.md:71-77]().

Sources: [README.md:23-44](), [livekit-agents/livekit/agents/__init__.py:148-153]()

---

## System Architecture

LiveKit Agents uses a layered architecture organized by functional concerns: deployment infrastructure, agent orchestration, voice interaction processing, I/O management, and provider abstractions.

### Overall System Architecture and Component Relationships

```mermaid
graph TB
    subgraph Deployment["Deployment Layer"]
        AgentServer["worker.AgentServer"]
        JobContext["job.JobContext"]
        WorkerOptions["worker.WorkerOptions"]
    end
    
    subgraph Orchestration["Agent Orchestration Layer"]
        AgentSession["voice.AgentSession"]
        Agent["voice.Agent"]
        ChatContext["llm.ChatContext"]
    end
    
    subgraph Pipeline["Voice Interaction Pipeline"]
        AudioRecog["voice.AudioRecognition"]
        TurnHandling["voice.turn.TurnHandlingOptions"]
    end
    
    subgraph IO["I/O Management"]
        RoomIO["voice.room_io.RoomIO"]
    end
    
    subgraph Abstraction["AI Provider Abstraction"]
        LLM["llm.LLM"]
        STT["stt.STT"]
        TTS["tts.TTS"]
    end
    
    AgentServer -->|"spawns job process"| JobContext
    JobContext -->|"initializes"| AgentSession
    
    AgentSession -->|"runs"| Agent
    AgentSession -->|"maintains"| ChatContext
    
    AgentSession -->|"uses"| AudioRecog
    AgentSession -->|"configures"| TurnHandling
    
    AgentSession -->|"connects via"| RoomIO
```

Sources: [README.md:71-77](), [livekit-agents/livekit/agents/__init__.py:33-40](), [livekit-agents/livekit/agents/voice/agent_session.py:48-51]()

### Agent Deployment and Execution Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer Code"
    participant CLI as "cli.run_app()"
    participant Server as "worker.AgentServer"
    participant JobCtx as "job.JobContext"
    participant Session as "voice.AgentSession"
    participant Room as "rtc.Room"
    
    Dev->>CLI: "cli.run_app(server)"
    CLI->>Server: "server.run()"
    Server->>Server: "Register worker with LiveKit"
    
    Note over Server,Room: "Worker ready for dispatch"
    
    Room->>Server: "Job Assignment"
    Server->>JobCtx: "Spawn isolated process & JobContext"
    
    JobCtx->>Session: "Initialize AgentSession"
    Session->>Room: "Connect via RoomIO"
    Room-->>Session: "RTC stream established"
    
    JobCtx->>Dev: "Execute @server.rtc_session() entrypoint"
    
    loop Voice Interaction Loop
        Session->>Session: "Process Audio / LLM / TTS Pipeline"
    end
    
    Dev->>Session: "Session finishes / cleanup"
    Session->>Room: "Disconnect room"
```

Sources: [README.md:107-137](), [livekit-agents/livekit/agents/worker.py:149-152]()

### Layer Responsibilities

| Layer | Key Components | Responsibilities |
|-------|----------------|------------------|
| **Deployment** | `AgentServer`, `WorkerOptions` | Process management, job distribution, worker registration [livekit-agents/livekit/agents/worker.py:148-152]() |
| **Orchestration** | `AgentSession`, `Agent` | Conversation lifecycle, state transitions, prompt and tool management [livekit-agents/livekit/agents/voice/agent.py:38-61](), [livekit-agents/livekit/agents/voice/agent_session.py:48-51]() |
| **Pipeline** | `AudioRecognition`, `TurnHandlingOptions` | VAD, STT, semantic endpointing, interruption handling [livekit-agents/livekit/agents/voice/agent_activity.py:55-61](), [livekit-agents/livekit/agents/voice/agent_session.py:95-106]() |
| **I/O** | `RoomIO` | LiveKit room connections, participant stream management [livekit-agents/livekit/agents/voice/room_io.py:1-46]() |
| **Abstraction** | `llm.LLM`, `stt.STT`, `tts.TTS` | Standardized interfaces for multi-provider model integration [livekit-agents/livekit/agents/__init__.py:23-23]() |

Sources: [README.md:23-44](), [livekit-agents/livekit/agents/__init__.py:23-274]()

---

## Child Pages

For more details on specific topics covered in this section of the framework, refer to the following child pages:

- **Quick Start**: [Quick Start](#1.1) — A minimal working example demonstrating how to configure `AgentServer`, `AgentSession`, and `Agent` to deploy a basic voice agent [README.md:85-137]().
- **Project Structure and Versioning**: [Project Structure and Versioning](#1.2) — An explanation of the monorepo layout, plugin packages, dependency management via `uv`, and synchronized versioning.

Sources: [README.md:85-137]()

---

