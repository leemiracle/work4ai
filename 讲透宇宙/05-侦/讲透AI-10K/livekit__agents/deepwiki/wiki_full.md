# Page: Overview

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

# Page: Quick Start

# Quick Start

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
- [examples/voice_agents/basic_agent.py](examples/voice_agents/basic_agent.py)
- [examples/voice_agents/otel_trace.py](examples/voice_agents/otel_trace.py)
- [livekit-agents/livekit/agents/voice/transcription/__init__.py](livekit-agents/livekit/agents/voice/transcription/__init__.py)
- [livekit-agents/livekit/agents/voice/transcription/filters.py](livekit-agents/livekit/agents/voice/transcription/filters.py)
- [livekit-agents/livekit/agents/voice/transcription/text_transforms.py](livekit-agents/livekit/agents/voice/transcription/text_transforms.py)
- [tests/test_transcription_filter.py](tests/test_transcription_filter.py)

</details>



This page provides a minimal working example showing how to create and deploy a basic voice agent using the LiveKit Agents framework. It walks through essential code patterns including server setup, session orchestration, tool definitions, and pipeline text transformations.

For detailed architecture, see **Core Architecture (2)**. For advanced agent construction and workflows, see **Building Agents (3)**.

---

## Overview of the Agent Lifecycle

A LiveKit agent follows a structured execution lifecycle from worker registration to session cleanup:

1.  **Worker Registration**: The `AgentServer` registers with the LiveKit server to listen for job assignments [README.md:107-107]().
2.  **Job Assignment**: LiveKit assigns a job when a participant joins a room or via dispatch APIs [README.md:36-36]().
3.  **Job Execution**: The worker spawns an isolated process and executes the entrypoint function decorated with `@server.rtc_session()` [examples/voice_agents/basic_agent.py:71-72]().
4.  **Room Connection**: The entrypoint connects to the LiveKit room via `session.start()` [examples/voice_agents/basic_agent.py:127-136]().
5.  **Agent Logic**: The `AgentSession` coordinates STT, LLM, and TTS models to handle user interactions [examples/voice_agents/basic_agent.py:77-113]().
6.  **Cleanup**: Shutdown callbacks execute when the session terminates [examples/voice_agents/basic_agent.py:125-125]().

### Diagram: Basic Agent Execution Flow
```mermaid
sequenceDiagram
    participant Dev as "Developer Code"
    participant Server as "AgentServer"
    participant LK as "LiveKit Server"
    participant Job as "JobContext<br/>(Isolated Process)"
    participant Room as "LiveKit Room"
    
    Dev->>Server: "Create AgentServer()"
    Dev->>Server: "@server.rtc_session()"
    Dev->>Server: "cli.run_app(server)"
    Server->>LK: "Register worker"
    
    Note over LK: Participant joins room
    LK->>Server: "JobAssignment"
    Server->>Job: "Spawn process<br/>Call entrypoint(ctx)"
    Job->>Room: "await session.start(room=ctx.room)"
    Room-->>Job: "RTC connection established"
    
    Note over Job,Room: Agent interacts with participants
    
    Job->>Room: "Disconnect"
    Job->>Server: "Job complete"
```
Sources: [README.md:107-137](), [examples/voice_agents/basic_agent.py:71-140](), [README.md:71-77]()

---

## Minimal Worker Example

The simplest possible agent connects to a room and logs connection events. This layout utilizes `AgentServer`, the `@server.rtc_session()` decorator, and `JobContext`.

```python
import logging
from livekit.agents import AgentServer, JobContext, cli

logger = logging.getLogger("minimal-worker")
server = AgentServer()

@server.rtc_session()
async def entrypoint(ctx: JobContext):
    logger.info(f"connected to the room {ctx.room.name}")

if __name__ == "__main__":
    cli.run_app(server)
```
Sources: [README.md:107-137](), [examples/voice_agents/basic_agent.py:68-140]()

### Key Components

| Component | Description | Reference |
| :--- | :--- | :--- |
| `AgentServer` | Manages worker lifecycle, process spawning, and job distribution. | [README.md:107-107]() |
| `@server.rtc_session()` | Registers an entrypoint function for handling RTC room sessions. | [README.md:110-110]() |
| `JobContext` | Provides execution context including room handles, logger, and shutdown hooks. | [README.md:111-111]() |
| `cli.run_app()` | Parses command-line arguments and boots the `AgentServer`. | [README.md:136-136]() |

### Diagram: Mapping Developer Definitions to Framework Entities
```mermaid
graph TB
    subgraph "Developer Code Space"
        Script["basic_agent.py<br/>Agent Script"]
        Entrypoint["entrypoint(ctx: JobContext)<br/>async function"]
    end
    
    subgraph "Code Entity Space"
        Server["AgentServer<br/>(livekit.agents.AgentServer)"]
        RTCDec["rtc_session()<br/>(@server.rtc_session)"]
        CLI["cli.run_app()<br/>(livekit.agents.cli.run_app)"]
        JC["JobContext<br/>(livekit.agents.JobContext)"]
    end
    
    Script --> CLI
    CLI --> Server
    Entrypoint --> RTCDec
    RTCDec --> Server
    Server -- "Spawns" --> JC
    JC -- "Injected into" --> Entrypoint
```
Sources: [README.md:107-137](), [examples/voice_agents/basic_agent.py:68-140]()

---

## Simple Voice Agent

To add conversational capabilities, instantiate an `AgentSession` with STT, LLM, and TTS providers and bind an `Agent` instance [README.md:112-132]().

```python
from livekit.agents import Agent, AgentServer, AgentSession, JobContext, cli, inference

class MyAgent(Agent):
    def __init__(self) -> None:
        super().__init__(instructions="You are a friendly assistant.")

server = AgentServer()

@server.rtc_session()
async def entrypoint(ctx: JobContext):
    session = AgentSession(
        stt=inference.STT("deepgram/nova-3", language="multi"),
        llm=inference.LLM("openai/gpt-4.1-mini"),
        tts=inference.TTS("cartesia/sonic-3", voice="9626c31c-bec5-4cca-baa8-f8ba9e84c8bc"),
    )

    await session.start(agent=MyAgent(), room=ctx.room)
    await session.generate_reply(instructions="greet the user")

if __name__ == "__main__":
    cli.run_app(server)
```
Sources: [examples/voice_agents/basic_agent.py:30-140](), [README.md:84-137]()

### Voice Pipeline Components

*   **STT (`inference.STT`)**: Transcribes participant audio streams into text inputs for the LLM [examples/voice_agents/basic_agent.py:78-80]().
*   **LLM (`inference.LLM`)**: Processes conversational history and tool outputs to generate responses [examples/voice_agents/basic_agent.py:81-83]().
*   **TTS (`inference.TTS`)**: Synthesizes generated text tokens into audio streams [examples/voice_agents/basic_agent.py:84-86]().
*   **Turn Handling (`TurnHandlingOptions`)**: Configures interruption recovery and preemptive generation parameters [examples/voice_agents/basic_agent.py:87-97]().

### Diagram: Bridging Voice Interaction to Code Components
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserSpeech["'Hello Kelly!'<br/>(Audio)"]
        AgentResponse["'Hi there!'<br/>(Audio)"]
    end

    subgraph "Code Entity Space"
        STT["STT<br/>(livekit.agents.inference.STT)"]
        LLM["LLM<br/>(livekit.agents.inference.LLM)"]
        TTS["TTS<br/>(livekit.agents.inference.TTS)"]
        Session["AgentSession<br/>(livekit.agents.AgentSession)"]
        Agent["Agent<br/>(livekit.agents.Agent)"]
    end

    UserSpeech --> STT
    STT -- "Text" --> Session
    Session --> Agent
    Agent --> LLM
    LLM -- "Text" --> Session
    Session --> TTS
    TTS --> AgentResponse
```
Sources: [examples/voice_agents/basic_agent.py:77-113](), [README.md:112-132]()

---

## Essential Patterns

### Function Tooling
Agents execute external capabilities using the `@function_tool` decorator. Tools accept a `RunContext` parameter and expose typed arguments to the LLM [examples/voice_agents/basic_agent.py:48-61]().

```python
@function_tool
async def lookup_weather(
    self, context: RunContext, location: str, latitude: str, longitude: str
) -> str:
    """Called when the user asks for weather related information."""
    logger.info(f"Looking up weather for {location}")
    return "sunny with a temperature of 70 degrees."
```
Sources: [examples/voice_agents/basic_agent.py:48-65](), [README.md:97-104]()

### Text Transformations
`AgentSession` accepts `tts_text_transforms` to clean or replace strings prior to synthesis [examples/voice_agents/basic_agent.py:100-104](). Built-in filters include `filter_markdown` [livekit-agents/livekit/agents/voice/transcription/filters.py:100-100]() and `filter_emoji` [livekit-agents/livekit/agents/voice/transcription/filters.py:100-100](), alongside regex replacement callables [livekit-agents/livekit/agents/voice/transcription/text_transforms.py:65-125]().

```python
tts_text_transforms=[
    "filter_emoji",
    "filter_markdown",
    text_transforms.replace({"LiveKit": "<<ˈ|l|aɪ|v|k|ɪ|t>>"}),
]
```
Sources: [examples/voice_agents/basic_agent.py:100-104](), [livekit-agents/livekit/agents/voice/transcription/filters.py:100-100](), [livekit-agents/livekit/agents/voice/transcription/text_transforms.py:11-14](), [tests/test_transcription_filter.py:3-4]()

### Keyterm Detection
The framework can automatically discover keyterms via `stt_context_options` to optimize STT pronunciation and vocabulary matching during conversation turns [examples/voice_agents/basic_agent.py:105-112]().

```python
stt_context_options={
    "keyterms": ["LiveKit"],
    "keyterm_detection": {
        "enabled": True,
        "turn_interval": 1,
    },
}
```
Sources: [examples/voice_agents/basic_agent.py:105-112]()

---

## Running the Agent

### Environment Variables
Required configuration keys for LiveKit connectivity and provider authentication:
*   `LIVEKIT_URL`: WebSocket endpoint URL for your LiveKit instance.
*   `LIVEKIT_API_KEY`: API key credential.
*   `LIVEKIT_API_SECRET`: API secret credential.
*   Model API keys (e.g., `OPENAI_API_KEY`) if utilizing native plugins instead of LiveKit Inference.

Sources: [README.md:139-144](), [examples/README.md:68-81]()

### Execution via CLI
Start your agent application using `cli.run_app()` under various execution modes:

| Mode | Command | Description |
| :--- | :--- | :--- |
| **Console** | `python agent.py console` | Local interactive mode using system audio input/output devices. |
| **Dev** | `python agent.py dev` | Runs worker with hot-reloading enabled via `WatchServer`. |
| **Start** | `python agent.py start` | Production deployment runner. |

Sources: [examples/voice_agents/basic_agent.py:140-140](), [README.md:136-136]()

---

# Page: Project Structure and Versioning

# Project Structure and Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/version.py](livekit-agents/livekit/agents/version.py)
- [livekit-agents/pyproject.toml](livekit-agents/pyproject.toml)
- [livekit-plugins/livekit-plugins-anthropic/livekit/plugins/anthropic/version.py](livekit-plugins/livekit-plugins-anthropic/livekit/plugins/anthropic/version.py)
- [livekit-plugins/livekit-plugins-assemblyai/livekit/plugins/assemblyai/version.py](livekit-plugins/livekit-plugins-assemblyai/livekit/plugins/assemblyai/version.py)
- [livekit-plugins/livekit-plugins-azure/livekit/plugins/azure/version.py](livekit-plugins/livekit-plugins-azure/livekit/plugins/azure/version.py)
- [livekit-plugins/livekit-plugins-browser/livekit/plugins/browser/version.py](livekit-plugins/livekit-plugins-browser/livekit/plugins/browser/version.py)
- [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/version.py](livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/version.py)
- [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/version.py](livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/version.py)
- [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/version.py](livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/version.py)
- [livekit-plugins/livekit-plugins-fal/livekit/plugins/fal/version.py](livekit-plugins/livekit-plugins-fal/livekit/plugins/fal/version.py)
- [livekit-plugins/livekit-plugins-fal/pyproject.toml](livekit-plugins/livekit-plugins-fal/pyproject.toml)
- [livekit-plugins/livekit-plugins-gladia/pyproject.toml](livekit-plugins/livekit-plugins-gladia/pyproject.toml)
- [livekit-plugins/livekit-plugins-google/livekit/plugins/google/version.py](livekit-plugins/livekit-plugins-google/livekit/plugins/google/version.py)
- [livekit-plugins/livekit-plugins-nltk/livekit/plugins/nltk/version.py](livekit-plugins/livekit-plugins-nltk/livekit/plugins/nltk/version.py)
- [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/version.py](livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/version.py)
- [livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/version.py](livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/version.py)
- [livekit-plugins/livekit-plugins-silero/pyproject.toml](livekit-plugins/livekit-plugins-silero/pyproject.toml)
- [livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/version.py](livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/version.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page documents the monorepo structure, plugin architecture, dependency management system, and synchronized versioning strategy used across the LiveKit Agents framework. For information about deploying agents, see [AgentServer and Job Management](). For details on building agents with plugins, see [Building Agents]().

## Overview

The LiveKit Agents framework is organized as a **monorepo containing 60+ packages** managed by [uv](https://github.com/astral-sh/uv), a modern Python package installer and resolver. The repository consists of:

- **Core framework**: `livekit-agents` package providing the agent runtime, orchestration, and I/O systems. [livekit-agents/pyproject.toml:6-8]()
- **Plugin packages**: 60+ provider-specific implementations (e.g., `livekit-plugins-openai`, `livekit-plugins-google`). [uv.lock:13-99]()
- **Workspace configuration**: Centralized dependency management and synchronized versioning. [pyproject.toml:82-88]()

Sources: [uv.lock:13-99](), [pyproject.toml:82-88](), [livekit-agents/pyproject.toml:6-8]()

## Monorepo Directory Structure

The repository follows this hierarchical structure:

```
livekit/agents/
├── pyproject.toml              # Root workspace configuration
├── uv.lock                     # Unified dependency lock file
├── livekit-agents/             # Core framework package
│   ├── pyproject.toml
│   ├── livekit/
│   │   └── agents/
│   │       ├── version.py      # Framework version source
│   │       ├── agent_activity.py
│   │       ├── worker.py
│   │       └── ...
│   └── ...
├── livekit-plugins/            # Plugin packages directory
│   ├── livekit-plugins-openai/
│   │   ├── pyproject.toml
│   │   └── livekit/plugins/openai/
│   │       ├── version.py      # Plugin version source
│   │       └── ...
│   ├── livekit-plugins-google/
│   ├── livekit-plugins-anthropic/
│   ├── livekit-plugins-deepgram/
│   ├── livekit-plugins-elevenlabs/
│   └── ...  (60+ total plugins)
```

Sources: [uv.lock:13-99](), [pyproject.toml:82-88](), [livekit-agents/livekit/agents/version.py:15](), [livekit-agents/pyproject.toml:146-148]()

## Package Categories

The following diagram associates the functional categories of the framework with their respective code packages and namespace entities, bridging natural language descriptions to code entities.

Title: Framework Package Categorization
```mermaid
graph LR
    subgraph Core_Framework ["Core_Framework"]
        Core["livekit-agents<br/>Core Runtime"]
    end
    
    subgraph AI_Provider_Plugins ["AI_Provider_Plugins"]
        LLM["livekit-plugins-openai<br/>livekit-plugins-anthropic<br/>livekit-plugins-google"]
        STT["livekit-plugins-deepgram<br/>livekit-plugins-assemblyai<br/>livekit-plugins-azure"]
        TTS["livekit-plugins-elevenlabs<br/>livekit-plugins-cartesia<br/>livekit-plugins-rime"]
        Realtime["livekit-plugins-phonic<br/>livekit-plugins-ultravox<br/>livekit-plugins-xai"]
    end
    
    subgraph Utility_Plugins ["Utility_Plugins"]
        VAD["livekit-plugins-silero<br/>livekit-plugins-turn-detector"]
        NLP["livekit-plugins-nltk"]
        Browser["livekit-plugins-browser"]
        Integration["livekit-plugins-langchain"]
    end
    
    subgraph Specialized_Providers ["Specialized_Providers"]
        Avatar["livekit-plugins-avatario<br/>livekit-plugins-tavus<br/>livekit-plugins-simli"]
        Specialized["livekit-plugins-inworld<br/>livekit-plugins-hume<br/>livekit-plugins-fal"]
    end
    
    Core --> LLM
    Core --> STT
    Core --> TTS
    Core --> Realtime
    Core --> VAD
    Core --> NLP
    Core --> Browser
    Core --> Integration
    Core --> Avatar
    Core --> Specialized
```

Sources: [uv.lock:13-99](), [livekit-agents/pyproject.toml:67-138]()

## Workspace Configuration

The root `pyproject.toml` defines workspace members and shared configuration options across the monorepo. [pyproject.toml:1-178]()

| Configuration | Purpose | Location |
|--------------|---------|----------|
| `[tool.uv.workspace]` | Declares all workspace packages | [pyproject.toml:82-88]() |
| `[tool.uv.sources]` | Maps package names to workspace paths | [pyproject.toml:5-80]() |
| `[tool.uv]` | Global constraints (e.g., `onnxruntime<1.24` for Python <3.11) | [pyproject.toml:1-3]() |
| `[dependency-groups]` | Shared dev dependencies (pytest, ruff, mypy) | [pyproject.toml:90-131]() |
| `[tool.ruff]`, `[tool.pytest.ini_options]` | Shared linting/testing configuration | [pyproject.toml:133-176]() |

Sources: [pyproject.toml:1-178]()

### Workspace Member Declaration

The workspace includes all directories under `livekit-plugins/` and the core `livekit-agents` package, while explicitly excluding specific utility or experimental modules. [pyproject.toml:82-88]()

```toml
[tool.uv.workspace]
members = ["livekit-plugins/*", "livekit-agents", "examples/avatar", "examples/drive_thru", ...]
exclude = [
    "livekit-plugins/community",
    "livekit-plugins/livekit-blockguard",
    "livekit-plugins/livekit-durable",
]
```

Sources: [pyproject.toml:82-88]()

### Workspace Source Mapping

Each plugin is mapped to its workspace location for local development. This ensures that when `livekit-agents` is installed in development mode, it uses the local source for plugins rather than PyPI versions. [pyproject.toml:5-80]()

```toml
[tool.uv.sources]
livekit-agents = { workspace = true }
livekit-plugins-openai = { workspace = true }
livekit-plugins-google = { workspace = true }
# ... 60+ more entries
```

Sources: [pyproject.toml:5-80]()

## Dependency Management with uv

### Unified Lock File

All workspace packages share a single `uv.lock` file that ensures consistent dependency resolution across the entire monorepo. This file tracks workspace members and their transitive dependencies. [uv.lock:1-176]()

**Key benefits**:
- **Single source of truth**: All packages use identical versions of shared dependencies.
- **Faster resolution**: Dependencies resolved once for the entire workspace.
- **Consistent environments**: CI, development, and production use the same dependency tree. [uv.lock:1-12]()

Sources: [uv.lock:1-12](), [uv.lock:1-176]()

### Resolution Markers

The lock file includes resolution markers for Python version-specific dependencies, ensuring compatibility across supported environments. [uv.lock:4-10]()

```toml
resolution-markers = [
    "python_full_version >= '3.14' and sys_platform == 'win32'",
    "python_full_version >= '3.14' and sys_platform != 'win32'",
    "python_full_version == '3.13.*' and sys_platform == 'win32'",
    "python_full_version == '3.13.*' and sys_platform != 'win32'",
    "python_full_version < '3.13'",
]
```

Sources: [uv.lock:4-10]()

## Synchronized Versioning Strategy

### Version Synchronization

All packages in the workspace use **synchronized versioning**, meaning every release increments the version number across all packages simultaneously. This prevents dependency conflicts between different plugin versions and the core framework.

Current synchronized version: **`1.8.2`**

| Package | Version File | Current Version |
|---------|-------------|-----------------|
| `livekit-agents` | [livekit-agents/livekit/agents/version.py:15]() | `1.8.2` |
| `livekit-plugins-openai` | [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/version.py:15]() | `1.8.2` |
| `livekit-plugins-elevenlabs` | [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/version.py:15]() | `1.8.2` |
| `livekit-plugins-deepgram` | [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/version.py:15]() | `1.8.2` |
| `livekit-plugins-google` | [livekit-plugins/livekit-plugins-google/livekit/plugins/google/version.py:15]() | `1.8.2` |
| `livekit-plugins-nltk` | [livekit-plugins/livekit-plugins-nltk/livekit/plugins/nltk/version.py:15]() | `1.8.2` |
| `livekit-plugins-silero` | [livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/version.py:15]() | `1.8.2` |
| `livekit-plugins-cartesia` | [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/version.py:15]() | `1.8.2` |
| `livekit-plugins-anthropic` | [livekit-plugins/livekit-plugins-anthropic/livekit/plugins/anthropic/version.py:15]() | `1.8.2` |

Sources: [livekit-agents/livekit/agents/version.py:15](), [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/version.py:15](), [livekit-plugins/livekit-plugins-google/livekit/plugins/google/version.py:15](), [livekit-plugins/livekit-plugins-nltk/livekit/plugins/nltk/version.py:15](), [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/version.py:15](), [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/version.py:15](), [livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/version.py:15](), [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/version.py:15](), [livekit-plugins/livekit-plugins-anthropic/livekit/plugins/anthropic/version.py:15]()

### Version Dependency Flow

The diagram below maps the propagation of version definitions from core modules to optional dependencies.

Title: Version Propagation Flow
```mermaid
graph TD
    Core["livekit-agents<br/>version.py<br/>__version__ = '1.8.2'"]
    
    subgraph Plugin_Implementations ["Plugin_Implementations"]
        OpenAI["livekit-plugins-openai<br/>version.py: 1.8.2"]
        Google["livekit-plugins-google<br/>version.py: 1.8.2"]
        Others["60+ other plugins<br/>version.py: 1.8.2"]
    end
    
    subgraph Optional_Dependencies_in_Core ["Optional_Dependencies_in_Core"]
        OpenAIDep["openai =<br/>'livekit-plugins-openai>=1.8.2'"]
        GoogleDep["google =<br/>'livekit-plugins-google>=1.8.2'"]
        OthersDep["... =<br/>'livekit-plugins-...>=1.8.2'"]
    end
    
    Core -.-> OpenAI
    Core -.-> Google
    Core -.-> Others
    
    OpenAI --> OpenAIDep
    Google --> GoogleDep
    Others --> OthersDep
    
    OpenAIDep --> CoreProject["livekit-agents/pyproject.toml"]
    GoogleDep --> CoreProject
```

Sources: [livekit-agents/pyproject.toml:67-138](), [livekit-agents/livekit/agents/version.py:15]()

### Optional Plugin Dependencies

The core framework declares all plugins as **optional dependencies** in its `pyproject.toml`, allowing users to install only the providers they need. Plugins require at least version `1.8.2` to match the current framework release. [livekit-agents/pyproject.toml:67-138]()

```toml
# livekit-agents/pyproject.toml
[project.optional-dependencies]
openai = ["livekit-plugins-openai>=1.8.2"]
anthropic = ["livekit-plugins-anthropic>=1.8.2"]
google = ["livekit-plugins-google>=1.8.2"]
deepgram = ["livekit-plugins-deepgram>=1.8.2"]
elevenlabs = ["livekit-plugins-elevenlabs>=1.8.2"]
# ... 60+ more optional dependencies
```

Sources: [livekit-agents/pyproject.toml:67-138]()

## Build System

### Hatchling Build Backend

All packages use **hatchling** as the build backend. [livekit-agents/pyproject.toml:1-3]()

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

Sources: [livekit-agents/pyproject.toml:1-3]()

### Dynamic Versioning

Version numbers are dynamically extracted from `version.py` files using the Hatch version tool. [livekit-agents/pyproject.toml:146-148]()

```toml
[tool.hatch.version]
path = "livekit/agents/version.py"
```

Sources: [livekit-agents/pyproject.toml:146-148]()

### Package Inclusion and Resource Files

Packages explicitly include the `livekit` namespace and specific resource directories, such as built-in audio clips and debug assets. [livekit-agents/pyproject.toml:149-155]()

```toml
[tool.hatch.build.targets.wheel]
packages = ["livekit"]
include = ["livekit/agents/resources/*", "livekit/agents/debug/index.html"]

[tool.hatch.build.targets.sdist]
include = ["/livekit"]
```

Sources: [livekit-agents/pyproject.toml:149-155]()

## Namespace Package Structure

All packages install into the **`livekit` namespace**. This allows multiple packages to coexist in the same import path without conflicts. [livekit-agents/pyproject.toml:150]()

```python
# Core framework import
import livekit.agents

# Plugin imports
import livekit.plugins.openai
import livekit.plugins.google
import livekit.plugins.elevenlabs
```

Sources: [livekit-agents/pyproject.toml:150]()

## Python Version Support

The framework supports Python 3.10 through 3.14. [livekit-agents/pyproject.toml:11]()

```toml
# livekit-agents/pyproject.toml
requires-python = ">=3.10,<3.15"

# Supported classifiers
classifiers = [
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
    "Programming Language :: Python :: 3.13",
    "Programming Language :: Python :: 3.14",
]
```

Sources: [livekit-agents/pyproject.toml:11](), [livekit-agents/pyproject.toml:21-25]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/__init__.py](livekit-agents/livekit/agents/__init__.py)
- [livekit-agents/livekit/agents/cli/cli.py](livekit-agents/livekit/agents/cli/cli.py)
- [livekit-agents/livekit/agents/cli/proto.py](livekit-agents/livekit/agents/cli/proto.py)
- [livekit-agents/livekit/agents/cli/watcher.py](livekit-agents/livekit/agents/cli/watcher.py)
- [livekit-agents/livekit/agents/ipc/job_proc_executor.py](livekit-agents/livekit/agents/ipc/job_proc_executor.py)
- [livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py](livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py)
- [livekit-agents/livekit/agents/ipc/job_thread_executor.py](livekit-agents/livekit/agents/ipc/job_thread_executor.py)
- [livekit-agents/livekit/agents/ipc/proc_pool.py](livekit-agents/livekit/agents/ipc/proc_pool.py)
- [livekit-agents/livekit/agents/ipc/proto.py](livekit-agents/livekit/agents/ipc/proto.py)
- [livekit-agents/livekit/agents/ipc/supervised_proc.py](livekit-agents/livekit/agents/ipc/supervised_proc.py)
- [livekit-agents/livekit/agents/jupyter.py](livekit-agents/livekit/agents/jupyter.py)
- [livekit-agents/livekit/agents/llm/__init__.py](livekit-agents/livekit/agents/llm/__init__.py)
- [livekit-agents/livekit/agents/llm/chat_context.py](livekit-agents/livekit/agents/llm/chat_context.py)
- [livekit-agents/livekit/agents/voice/__init__.py](livekit-agents/livekit/agents/voice/__init__.py)
- [livekit-agents/livekit/agents/voice/agent.py](livekit-agents/livekit/agents/voice/agent.py)
- [livekit-agents/livekit/agents/voice/agent_activity.py](livekit-agents/livekit/agents/voice/agent_activity.py)
- [livekit-agents/livekit/agents/voice/agent_session.py](livekit-agents/livekit/agents/voice/agent_session.py)
- [livekit-agents/livekit/agents/voice/events.py](livekit-agents/livekit/agents/voice/events.py)
- [livekit-agents/livekit/agents/voice/generation.py](livekit-agents/livekit/agents/voice/generation.py)
- [livekit-agents/livekit/agents/worker.py](livekit-agents/livekit/agents/worker.py)
- [tests/test_drain_timeout.py](tests/test_drain_timeout.py)
- [tests/test_ipc.py](tests/test_ipc.py)
- [tests/test_supervised_proc_memory.py](tests/test_supervised_proc_memory.py)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the system architecture of LiveKit Agents, outlining the three-tier design encompassing deployment, orchestration, and I/O layers. It explains how these layers interact to manage worker processes, coordinate conversational state, and execute real-time voice AI workflows.

For deep technical details on specific subsystems, consult the child pages:
- For worker processes and job distribution, see [AgentServer and Job Management](#2.1).
- For session lifecycle and state machines, see [AgentSession and AgentActivity](#2.2).
- For the end-to-end audio/text streaming flow, see [Voice Processing Pipeline](#2.3).

Sources: [livekit-agents/livekit/agents/worker.py:149-188](), [livekit-agents/livekit/agents/voice/agent_session.py:1-100](), [livekit-agents/livekit/agents/voice/agent_activity.py:165-220]()

---

## Three-Tier Architecture Overview

The LiveKit Agents framework is structured into three discrete layers to separate process management, conversation control, and agent execution logic:

```mermaid
graph TB
    subgraph "OrchestrationLayer"
        AgentServer["AgentServer"] -->|manages| JobExecutorType["JobExecutorType"]
        JobExecutorType -->|spawns| JobProcess["JobProcess"]
    end

    subgraph "ConversationLayer"
        JobProcess -->|initializes| JobContext["JobContext"]
        JobContext -->|instantiates| AgentSession["AgentSession"]
        AgentSession -->|manages| RoomIO["RoomIO"]
        AgentSession -->|optional| RecorderIO["RecorderIO"]
    end

    subgraph "BusinessLogicLayer"
        AgentSession -->|runs| Agent["Agent"]
        Agent -->|drives| AgentActivity["AgentActivity"]
        AgentActivity -->|coordinates| AudioRecognition["AudioRecognition"]
    end

    Cloud["LiveKitCloud"] -->|WebSocket| AgentServer
    Room["rtc.Room"] <--- "streams" ---> RoomIO

    style AgentServer stroke-dasharray: 5 5
    style AgentSession stroke-dasharray: 5 5
    style AgentActivity stroke-dasharray: 5 5
```
**Diagram: Three-Tier Architecture with Core Classes**

Sources: [livekit-agents/livekit/agents/worker.py:149-188](), [livekit-agents/livekit/agents/job.py:47-50](), [livekit-agents/livekit/agents/voice/agent_session.py:1-100](), [livekit-agents/livekit/agents/voice/agent.py:47-75](), [livekit-agents/livekit/agents/voice/agent_activity.py:165-220]()

### 1. Orchestration Layer
The top tier manages process lifecycle, worker registration, and job scheduling via `AgentServer` [livekit-agents/livekit/agents/worker.py:149-188](). It communicates with LiveKit Cloud over WebSockets, accepting job assignments and allocating isolated execution units (`JobProcess` or threads) through `JobExecutorType` [livekit-agents/livekit/agents/worker.py:179-192]().

### 2. Conversation Layer
The middle tier handles room connectivity and session orchestration. When a job is accepted, a `JobContext` is established [livekit-agents/livekit/agents/job.py:44-51](), allowing user code to initialize `AgentSession` [livekit-agents/livekit/agents/voice/agent_session.py:1-100]() and `RoomIO` [livekit-agents/livekit/agents/voice/room_io.py:128]() to bind audio and data tracks to the live room.

### 3. Business Logic Layer
The bottom tier executes the agent's behavior. An `Agent` instance defines instructions, tools, and model bindings [livekit-agents/livekit/agents/voice/agent.py:47-75](), while `AgentActivity` runs the underlying state machine, scheduling speech synthesis and coordinating recognition pipelines [livekit-agents/livekit/agents/voice/agent_activity.py:165-220]().

Sources: [livekit-agents/livekit/agents/worker.py:149-192](), [livekit-agents/livekit/agents/job.py:44-51](), [livekit-agents/livekit/agents/voice/agent_session.py:1-100](), [livekit-agents/livekit/agents/voice/agent.py:47-75]()

---

## 2.1. AgentServer and Job Management

The `AgentServer` class acts as the core worker daemon running in the main application process [livekit-agents/livekit/agents/worker.py:149-188](). It monitors CPU load [livekit-agents/livekit/agents/worker.py:84-115](), maintains heartbeats with LiveKit Cloud, and distributes incoming room assignments to isolated execution processes or threads [livekit-agents/livekit/agents/worker.py:179-192]().

Process isolation is handled by `JobProcess` [livekit-agents/livekit/agents/job.py:48]() and managed via inter-process communication (IPC) channels [livekit-agents/livekit/agents/ipc/supervised_proc.py:94-121](), preventing blocking operations or memory leaks in one session from impacting others. The `JobExecutorType` [livekit-agents/livekit/agents/worker.py:191]() determines whether jobs run in separate processes or threads. For comprehensive documentation on process pool scaling, memory watchdogs, and IPC messaging, see [AgentServer and Job Management](#2.1).

Sources: [livekit-agents/livekit/agents/worker.py:84-115](), [livekit-agents/livekit/agents/worker.py:149-192](), [livekit-agents/livekit/agents/job.py:48](), [livekit-agents/livekit/agents/ipc/supervised_proc.py:94-121]()

---

## 2.2. AgentSession and AgentActivity

The `AgentSession` class serves as the primary orchestrator for user-facing interactions, managing conversation history (`ChatContext` [livekit-agents/livekit/agents/llm/chat_context.py:25]()), participant attributes, and multi-agent handoffs [livekit-agents/livekit/agents/voice/agent_session.py:1-100](). It also handles recording options [livekit-agents/livekit/agents/voice/agent_session.py:119-167]() and session connection options [livekit-agents/livekit/agents/voice/agent_session.py:169-177]().

Beneath the session layer, `AgentActivity` acts as the active runtime supervisor, managing state transitions (`AgentState`, `UserState` [livekit-agents/livekit/agents/voice/events.py:65-80]()) and coordinating the sequence of conversational turns [livekit-agents/livekit/agents/voice/agent_activity.py:165-220](). It uses `SpeechHandle` [livekit-agents/livekit/agents/voice/speech_handle.py:100]() to manage speech generation and interruption. For detailed coverage of session lifecycles, event dispatching, and activity coordination, see [AgentSession and AgentActivity](#2.2).

Sources: [livekit-agents/livekit/agents/voice/agent_session.py:1-100](), [livekit-agents/livekit/agents/voice/agent_session.py:119-167](), [livekit-agents/livekit/agents/voice/agent_session.py:169-177](), [livekit-agents/livekit/agents/voice/agent_activity.py:165-220](), [livekit-agents/livekit/agents/voice/events.py:65-80](), [livekit-agents/livekit/agents/llm/chat_context.py:25](), [livekit-agents/livekit/agents/voice/speech_handle.py:100]()

---

## 2.3. Voice Processing Pipeline

The voice interaction pipeline implements a dual-path architecture combining real-time audio recognition (VAD, STT, and end-of-turn detection) with streaming generation (LLM inference, tool execution, and TTS synthesis) [livekit-agents/livekit/agents/voice/audio_recognition.py:163-180](), [livekit-agents/livekit/agents/voice/generation.py:149-173]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        AudioInput["Incoming Voice Audio"] --> SpeechRecognition["Audio Recognition & VAD"]
        SpeechRecognition --> TextGeneration["Language Model Inference"]
        TextGeneration --> VoiceSynthesis["Text-to-Speech Synthesis"]
        VoiceSynthesis --> AudioOutput["Audio Playout to Room"]
    end

    subgraph "Code Entity Space"
        rtcAudioStream["rtc.AudioStream"] --> STTPipeline["_STTPipeline"]
        STTPipeline --> LLMInference["perform_llm_inference"]
        LLMInference --> LLMGenerationData["_LLMGenerationData"]
        LLMGenerationData --> TTSInference["perform_tts_inference"]
        TTSInference --> AudioOutputSink["RoomIO AudioOutput"]
    end

    AudioInput ==> rtcAudioStream
    SpeechRecognition ==> STTPipeline
    TextGeneration ==> LLMInference
    VoiceSynthesis ==> TTSInference
    AudioOutput ==> AudioOutputSink

    style STTPipeline stroke-dasharray: 2 2
    style LLMInference stroke-dasharray: 2 2
    style TTSInference stroke-dasharray: 2 2
```
**Diagram: Voice Processing Pipeline Mapping from Natural Language Space to Code Entity Space**

Sources: [livekit-agents/livekit/agents/voice/audio_recognition.py:163-180](), [livekit-agents/livekit/agents/voice/generation.py:149-173]()

It handles complex streaming behaviors such as barge-in interruption handling, preemptive text generation, and dynamic endpointing. The `_aligned_transcript_or_text` function [livekit-agents/livekit/agents/voice/agent_activity.py:121-142]() ensures that TTS-aligned transcripts are used when available, falling back to generated text otherwise. For a thorough walkthrough of the recognition and synthesis pipelines, see [Voice Processing Pipeline](#2.3).

Sources: [livekit-agents/livekit/agents/voice/audio_recognition.py:163-180](), [livekit-agents/livekit/agents/voice/generation.py:149-173](), [livekit-agents/livekit/agents/voice/agent_activity.py:121-142]()

---

# Page: AgentServer and Job Management

# AgentServer and Job Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/cli/cli.py](livekit-agents/livekit/agents/cli/cli.py)
- [livekit-agents/livekit/agents/cli/proto.py](livekit-agents/livekit/agents/cli/proto.py)
- [livekit-agents/livekit/agents/cli/watcher.py](livekit-agents/livekit/agents/cli/watcher.py)
- [livekit-agents/livekit/agents/ipc/job_proc_executor.py](livekit-agents/livekit/agents/ipc/job_proc_executor.py)
- [livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py](livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py)
- [livekit-agents/livekit/agents/ipc/job_thread_executor.py](livekit-agents/livekit/agents/ipc/job_thread_executor.py)
- [livekit-agents/livekit/agents/ipc/proc_pool.py](livekit-agents/livekit/agents/ipc/proc_pool.py)
- [livekit-agents/livekit/agents/ipc/proto.py](livekit-agents/livekit/agents/ipc/proto.py)
- [livekit-agents/livekit/agents/ipc/supervised_proc.py](livekit-agents/livekit/agents/ipc/supervised_proc.py)
- [livekit-agents/livekit/agents/job.py](livekit-agents/livekit/agents/job.py)
- [livekit-agents/livekit/agents/jupyter.py](livekit-agents/livekit/agents/jupyter.py)
- [livekit-agents/livekit/agents/telemetry/pii.py](livekit-agents/livekit/agents/telemetry/pii.py)
- [livekit-agents/livekit/agents/telemetry/traces.py](livekit-agents/livekit/agents/telemetry/traces.py)
- [livekit-agents/livekit/agents/telemetry/utils.py](livekit-agents/livekit/agents/telemetry/utils.py)
- [livekit-agents/livekit/agents/voice/report.py](livekit-agents/livekit/agents/voice/report.py)
- [livekit-agents/livekit/agents/worker.py](livekit-agents/livekit/agents/worker.py)
- [tests/test_drain_timeout.py](tests/test_drain_timeout.py)
- [tests/test_ipc.py](tests/test_ipc.py)
- [tests/test_recording.py](tests/test_recording.py)
- [tests/test_supervised_proc_memory.py](tests/test_supervised_proc_memory.py)

</details>





This document covers the worker-level infrastructure that manages job lifecycle, process supervision, and IPC mechanisms. The `AgentServer` class (`livekit-agents/livekit/agents/worker.py`) serves as the main entry point for deploying agents, handling job assignment from LiveKit servers, and orchestrating job execution in isolated processes or threads.

**Scope**: This page focuses on the worker infrastructure layer. For information about what happens inside a running job (voice pipeline, agent sessions), see [AgentSession and AgentActivity](2.2). For building agents and defining their behavior, see [Building Agents](3).

---

## Architecture Overview

The AgentServer system consists of multiple layers that handle job distribution, process management, and health monitoring.

### Component Mapping: Natural Language to Code Entity Space

```mermaid
graph TB
    subgraph "Natural Language Space"
        LS["LiveKit Server"]
        AS_SYS["AgentServer Manager"]
        POOL_SYS["Process Pool"]
        SUPER_SYS["Supervised Process"]
        WORKER_SYS["Job Worker Process"]
    end

    subgraph "Code Entity Space"
        LK["agent.JobAssignment / rtc.Room<br/>[livekit-agents/livekit/agents/worker.py]()"]
        AS["AgentServer<br/>[livekit-agents/livekit/agents/worker.py:262-288]()"]
        PP["ProcPool<br/>[livekit-agents/livekit/agents/ipc/proc_pool.py:29-78]()"]
        SP["SupervisedProc<br/>[livekit-agents/livekit/agents/ipc/supervised_proc.py:94-122]()"]
        JP["_JobProc<br/>[livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py:190-207]()"]
    end

    LS --- LK
    AS_SYS --- AS
    POOL_SYS --- PP
    SUPER_SYS --- SP
    WORKER_SYS --- JP
```

Sources: [livekit-agents/livekit/agents/worker.py:262-288](), [livekit-agents/livekit/agents/ipc/proc_pool.py:29-78](), [livekit-agents/livekit/agents/ipc/supervised_proc.py:94-122](), [livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py:190-207]()

---

## AgentServer Class

`AgentServer` (`livekit-agents/livekit/agents/worker.py`) is the primary class for deploying agents. It registers with LiveKit servers, receives job assignments, and manages a pool of worker processes.

### Initialization and Configuration

The `AgentServer` is configured through `ServerOptions` (alias `WorkerOptions`) which defines the worker's behavior, resource limits, and callbacks.

- **Direct initialization**: [livekit-agents/livekit/agents/worker.py:262-288]()
- **From ServerOptions**: [livekit-agents/livekit/agents/worker.py:361-390]()

Key configuration parameters defined in `ServerOptions`:

| Parameter | Type | Purpose | Default Value |
|-----------|------|---------|---------------|
| `entrypoint_fnc` | `Callable[[JobContext], Awaitable[None]]` | User function invoked when job starts | Required (no default) [livekit-agents/livekit/agents/worker.py:180-181]() |
| `request_fnc` | `Callable[[JobRequest], Awaitable[None]]` | Filter/accept/reject jobs before assignment | `_default_request_fnc` (accepts all) [livekit-agents/livekit/agents/worker.py:182-185]() |
| `prewarm_fnc` | `Callable[[JobProcess], Any]` | Initialize warm process state | `_default_setup_fnc` (no-op) [livekit-agents/livekit/agents/worker.py:186-187]() |
| `load_fnc` | `Callable[[AgentServer], float]` | Return current worker load (0.0-1.0) | `_DefaultLoadCalc.get_load` (CPU%) [livekit-agents/livekit/agents/worker.py:188-189]() |
| `job_executor_type` | `JobExecutorType` | Process isolation: `PROCESS` or `THREAD` | `PROCESS` (Unix), `THREAD` (Windows) [livekit-agents/livekit/agents/worker.py:126-131]() |
| `num_idle_processes` | `int` or `ServerEnvOption[int]` | Pre-warmed idle processes to maintain | 0 (dev), min(cpu_count, 4) (prod) [livekit-agents/livekit/agents/worker.py:207-210]() |
| `load_threshold` | `float` or `ServerEnvOption[float]` | Max load before marking unavailable | inf (dev), 0.7 (prod) [livekit-agents/livekit/agents/worker.py:192-196]() |
| `job_memory_warn_mb` | `float` | Log warning if process RSS exceeds | 1000 MB [livekit-agents/livekit/agents/worker.py:198-199]() |
| `job_memory_limit_mb` | `float` | Kill process if RSS exceeds | 0 (disabled) [livekit-agents/livekit/agents/worker.py:200-203]() |
| `drain_timeout` | `int` | Seconds to wait for jobs on shutdown | 3600 (1 hr) [livekit-agents/livekit/agents/worker.py:205-206]() |

Sources: [livekit-agents/livekit/agents/worker.py:179-215](), [livekit-agents/livekit/agents/worker.py:126-131]()

### Registration with `rtc_session` Decorator

The `@server.rtc_session()` decorator registers the job entrypoint:

```python
@server.rtc_session(agent_name="my_agent")
async def entrypoint(ctx: JobContext):
    # User code runs here
    pass
```

The decorator:
1. Stores the entrypoint function in `AgentServer._entrypoint_fnc` [livekit-agents/livekit/agents/worker.py:415-456]()
2. Optionally stores `on_request` callback in `_request_fnc` [livekit-agents/livekit/agents/worker.py:427-431]()
3. Sets the agent name for explicit dispatch [livekit-agents/livekit/agents/worker.py:422-423]()
4. Configures the worker type (room vs publisher) [livekit-agents/livekit/agents/worker.py:424-425]()

Sources: [livekit-agents/livekit/agents/worker.py:415-456]()

### Run Loop

The `run()` method starts the worker's event loop, validates configuration, starts the HTTP health endpoint (`[livekit-agents/livekit/agents/worker.py:562-593]()`), initializes the process pool (`[livekit-agents/livekit/agents/worker.py:545-678]()`), and registers with the LiveKit server (`[livekit-agents/livekit/agents/worker.py:735-739]()`).

Sources: [livekit-agents/livekit/agents/worker.py:465-743](), [livekit-agents/livekit/agents/worker.py:83-113]()

---

## Job Dispatching

### JobRequest

The `JobRequest` class (`[livekit-agents/livekit/agents/worker.py:944-1055]()`) allows inspecting and filtering jobs before acceptance via `accept()` (`[livekit-agents/livekit/agents/worker.py:962-984]()`) or `reject()` (`[livekit-agents/livekit/agents/worker.py:986-1015]()`).

### RunningJobInfo

After acceptance, job details are packaged into `RunningJobInfo` (`[livekit-agents/livekit/agents/job.py:151-166]()`), which flows from `AgentServer` to `ProcPool.launch_job()` (`[livekit-agents/livekit/agents/worker.py:1028-1029]()`) and is transmitted via IPC `StartJobRequest` (`[livekit-agents/livekit/agents/ipc/job_proc_executor.py:175-178]()`).

Sources: [livekit-agents/livekit/agents/worker.py:944-1055](), [livekit-agents/livekit/agents/job.py:151-166](), [livekit-agents/livekit/agents/ipc/job_proc_executor.py:175-178]()

---

## JobContext and JobProcess

`JobContext` (`[livekit-agents/livekit/agents/job.py:202-222]()`) is the primary interface available inside the job entrypoint, offering methods like `connect()` (`[livekit-agents/livekit/agents/job.py:470-500]()`), `wait_for_participant()` (`[livekit-agents/livekit/agents/job.py:456-468]()`), `add_shutdown_callback()` (`[livekit-agents/livekit/agents/job.py:437-454]()`), and `shutdown()` (`[livekit-agents/livekit/agents/job.py:623-624]()`).

Each `JobContext` references a `JobProcess` accessible via `ctx.proc`, providing process metadata, user arguments, and userdata storage across job runs on warm workers.

Sources: [livekit-agents/livekit/agents/job.py:202-751]()

---

## Process Pool Management

The `ProcPool` class (`[livekit-agents/livekit/agents/ipc/proc_pool.py:29-78]()`) manages a pool of job executors, maintaining warm idle processes (`_warmed_proc_queue`) and dynamically scaling based on waiting jobs.

### Process Lifecycle

1. **Creation**: `JobExecutor` instance created [livekit-agents/livekit/agents/ipc/proc_pool.py:164-196]()
2. **Start**: Child process forked/spawned [livekit-agents/livekit/agents/ipc/supervised_proc.py:178-209]()
3. **Initialize**: IPC handshake and `prewarm_fnc` execution [livekit-agents/livekit/agents/ipc/proc_pool.py:205]()
4. **Ready**: Process placed in idle queue [livekit-agents/livekit/agents/ipc/proc_pool.py:207]()
5. **Job Launch**: Job assigned via `launch_job()` [livekit-agents/livekit/agents/ipc/proc_pool.py:175-189]()
6. **Completion**: Process exits, cleanup [livekit-agents/livekit/agents/ipc/proc_pool.py:228-233]()

Sources: [livekit-agents/livekit/agents/ipc/proc_pool.py:29-78]()

---

## Job Execution and Supervision

### JobExecutor Hierarchy and Supervision

Job executors derive from `SupervisedProc` (`[livekit-agents/livekit/agents/ipc/supervised_proc.py:94-122]()`), implementing either multiprocess (`ProcJobExecutor` in `[livekit-agents/livekit/agents/ipc/job_proc_executor.py]()`) or threaded (`ThreadJobExecutor` in `[livekit-agents/livekit/agents/ipc/job_thread_executor.py]()`) execution.

### Health Monitoring and Supervision Tasks

```mermaid
graph TB
    subgraph "SupervisedProc Supervision Loop"
        ST["_supervise_task()<br/>[livekit-agents/livekit/agents/ipc/supervised_proc.py:300-301]()"]
    end

    ST --> PP["_ping_pong_task()<br/>[livekit-agents/livekit/agents/ipc/supervised_proc.py:302-303]()"]
    ST --> MM["_memory_monitor_task()<br/>[livekit-agents/livekit/agents/ipc/supervised_proc.py:304-305]()"]
    ST --> RI["_read_ipc_task()<br/>[livekit-agents/livekit/agents/ipc/supervised_proc.py:306-307]()"]

    PP -. "timeout" .-> KIL["_send_kill_signal()<br/>[livekit-agents/livekit/agents/ipc/supervised_proc.py:508-510]()"]
    MM -. "exceeds memory_limit_mb" .-> KIL
```

Sources: [livekit-agents/livekit/agents/ipc/supervised_proc.py:94-508]()

---

## IPC Mechanism

Communication between parent and child processes uses binary message serialization over Unix domain socket pairs (`[livekit-agents/livekit/agents/ipc/channel.py]()`). Message types include `InitializeRequest`, `PingRequest`, `StartJobRequest`, `ShutdownRequest`, and `InferenceRequest` (`[livekit-agents/livekit/agents/ipc/proto.py]()`).

Sources: [livekit-agents/livekit/agents/ipc/channel.py](), [livekit-agents/livekit/agents/ipc/proto.py]()

---

## Complete Job Lifecycle

### Code Entity Lifecycle Sequence

```mermaid
sequenceDiagram
    participant LK as "LiveKit Server<br/>(rtc.Room)"
    participant AS as "AgentServer<br/>[livekit-agents/livekit/agents/worker.py]"
    participant PP as "ProcPool<br/>[livekit-agents/livekit/agents/ipc/proc_pool.py]"
    participant JE as "ProcJobExecutor<br/>[livekit-agents/livekit/agents/ipc/job_proc_executor.py]"
    participant JP as "_JobProc<br/>[livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py]"

    LK->>AS: agent.JobAssignment
    AS->>AS: JobRequest.accept()
    AS->>PP: launch_job(RunningJobInfo)
    PP->>JE: launch_job(info)
    JE->>JP: StartJobRequest via IPC
    JP->>JP: JobContext.__init__()
    JP->>JP: invoke entrypoint_fnc
    Note over JP: await ctx.connect()
    JP->>LK: rtc.Room.connect()
    Note over JP: Job executes...
    JP->>JP: _session_end_fnc() / Exiting
    JP->>JE: Exiting message
```

Sources: [livekit-agents/livekit/agents/worker.py:944-1029](), [livekit-agents/livekit/agents/ipc/proc_pool.py:113-152](), [livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py:190-389]()

---

# Page: AgentSession and AgentActivity

# AgentSession and AgentActivity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/__init__.py](livekit-agents/livekit/agents/__init__.py)
- [livekit-agents/livekit/agents/ipc/proc_client.py](livekit-agents/livekit/agents/ipc/proc_client.py)
- [livekit-agents/livekit/agents/llm/__init__.py](livekit-agents/livekit/agents/llm/__init__.py)
- [livekit-agents/livekit/agents/llm/chat_context.py](livekit-agents/livekit/agents/llm/chat_context.py)
- [livekit-agents/livekit/agents/telemetry/__init__.py](livekit-agents/livekit/agents/telemetry/__init__.py)
- [livekit-agents/livekit/agents/telemetry/loop_monitor.py](livekit-agents/livekit/agents/telemetry/loop_monitor.py)
- [livekit-agents/livekit/agents/telemetry/otel_metrics.py](livekit-agents/livekit/agents/telemetry/otel_metrics.py)
- [livekit-agents/livekit/agents/telemetry/session_context.py](livekit-agents/livekit/agents/telemetry/session_context.py)
- [livekit-agents/livekit/agents/telemetry/trace_types.py](livekit-agents/livekit/agents/telemetry/trace_types.py)
- [livekit-agents/livekit/agents/voice/__init__.py](livekit-agents/livekit/agents/voice/__init__.py)
- [livekit-agents/livekit/agents/voice/agent.py](livekit-agents/livekit/agents/voice/agent.py)
- [livekit-agents/livekit/agents/voice/agent_activity.py](livekit-agents/livekit/agents/voice/agent_activity.py)
- [livekit-agents/livekit/agents/voice/agent_session.py](livekit-agents/livekit/agents/voice/agent_session.py)
- [livekit-agents/livekit/agents/voice/events.py](livekit-agents/livekit/agents/voice/events.py)
- [livekit-agents/livekit/agents/voice/generation.py](livekit-agents/livekit/agents/voice/generation.py)
- [livekit-agents/livekit/agents/voice/speech_handle.py](livekit-agents/livekit/agents/voice/speech_handle.py)
- [tests/test_loop_monitor.py](tests/test_loop_monitor.py)
- [tests/test_trace_types_pii.py](tests/test_trace_types_pii.py)

</details>



This document describes the two-tier orchestration layer that coordinates voice agent interactions in LiveKit Agents. The `AgentSession` serves as the top-level session coordinator managing I/O, state, and agent transitions, while `AgentActivity` provides the per-agent runtime that executes the voice interaction pipeline.

---

## Two-Tier Orchestration Architecture

The orchestration layer separates session-level concerns from agent-level execution through two primary classes:

**Natural Language Space to Code Entity Space**
```mermaid
graph TB
    subgraph "Session Layer [AgentSession]"
        AS["AgentSession<br/>(livekit.agents.voice.agent_session.AgentSession)"]
        RIO["RoomIO<br/>(livekit.agents.voice.room_io.RoomIO)"]
        IO_IN["AudioInput/VideoInput<br/>(livekit.agents.voice.io.AudioInput)"]
        IO_OUT["AudioOutput/TextOutput<br/>(livekit.agents.voice.io.AudioOutput)"]
    end
    
    subgraph "Activity Layer [AgentActivity]"
        AA1["AgentActivity<br/>(livekit.agents.voice.agent_activity.AgentActivity)"]
        AA2["AgentActivity<br/>(Next Activity)"]
        AR["AudioRecognition<br/>(livekit.agents.voice.audio_recognition.AudioRecognition)"]
        GEN["generation.py<br/>(perform_llm_inference)"]
        SQ["SpeechHandle queue<br/>(_speech_q)"]
    end
    
    subgraph "Agent Definitions [Agent]"
        AG1["Agent 1<br/>(livekit.agents.voice.agent.Agent)"]
        AG2["Agent 2<br/>(Instructions, tools, models)"]
    end
    
    AS -->|"manages"| AA1
    AS -->|"transitions to"| AA2
    AS -->|"provides I/O"| IO_IN
    AS -->|"provides I/O"| IO_OUT
    AS -->|"connects via"| RIO
    
    AA1 -->|"executes"| AG1
    AA2 -->|"executes"| AG2
    AA1 -->|"uses"| AR
    AA1 -->|"orchestrates"| GEN
    AA1 -->|"schedules"| SQ
```
Sources: `[livekit-agents/livekit/agents/voice/agent_session.py:113-114]()`, `[livekit-agents/livekit/agents/voice/agent_activity.py:111-114]()`, `[livekit-agents/livekit/agents/voice/agent.py:34-38]()`

---

## AgentSession: Session Coordinator

### Core Responsibilities

`AgentSession` `[livekit-agents/livekit/agents/voice/agent_session.py:212-212]()` is the primary entry point for voice agent applications. It coordinates:

| Responsibility | Implementation |
|---------------|----------------|
| **I/O Management** | Manages `AudioInput`, `VideoInput`, `AudioOutput`, and `TextOutput` abstractions via `RoomIO`. `[livekit-agents/livekit/agents/voice/agent_session.py:63-64]()` |
| **Agent Lifecycle** | Creates, starts, pauses, resumes, and closes `AgentActivity` instances. `[livekit-agents/livekit/agents/voice/agent_session.py:66-66]()` |
| **State Tracking** | Maintains `UserState` (`"speaking"`, `"listening"`, `"away"`) and `AgentState` (`"initializing"`, `"idle"`, `"listening"`, `"thinking"`, `"speaking"`). `[livekit-agents/livekit/agents/voice/events.py:69-79]()` |
| **Event Emission** | Emits `AgentEvent` instances for all session activities. `[livekit-agents/livekit/agents/voice/events.py:69-69]()` |
| **Multi-Agent Coordination** | Handles agent handoffs and transitions via `AgentTask`. `[livekit-agents/livekit/agents/voice/agent.py:50-50]()` |
| **Conversation History** | Maintains global `ChatContext` across all agents. `[livekit-agents/livekit/agents/llm/chat_context.py:42-59]()` |
| **Recording** | Manages session recording via `RecorderIO` when enabled. `[livekit-agents/livekit/agents/voice/agent_session.py:90-90]()` |

Sources: `[livekit-agents/livekit/agents/voice/agent_session.py:212-250]()`, `[livekit-agents/livekit/agents/voice/events.py:69-79]()`, `[livekit-agents/livekit/agents/voice/agent.py:50-50]()`, `[livekit-agents/livekit/agents/llm/chat_context.py:42-59]()`, `[livekit-agents/livekit/agents/voice/agent_session.py:63-66]()`, `[livekit-agents/livekit/agents/voice/agent_session.py:90-90]()`

### Session Initialization

```mermaid
graph LR
    CTOR["AgentSession(...)"] --> OPTS["AgentSessionOptions"]
    CTOR --> IO["I/O Setup"]
    CTOR --> STATE["State Init"]
    
    OPTS --> VAL["Validate config:<br/>turn_handling,<br/>models (STT/LLM/TTS),<br/>tools"]
    
    IO --> IN["AudioInput<br/>(audio, video)"]
    IO --> OUT["AudioOutput<br/>(audio, text)"]
    
    STATE --> US["user_state = 'listening'"]
    STATE --> AS["agent_state = 'initializing'"]
    STATE --> CTX["chat_ctx = ChatContext.empty()"]
```
The constructor accepts session-wide configuration including models, tools, and `TurnHandlingOptions`. Models can be specified as instances or shorthand strings (e.g., `"openai/gpt-4o"`) which are resolved via the inference gateway. `[livekit-agents/livekit/agents/voice/agent.py:96-103]()`

Sources: `[livekit-agents/livekit/agents/voice/agent_session.py:212-260]()`, `[livekit-agents/livekit/agents/voice/agent.py:47-72]()`, `[livekit-agents/livekit/agents/voice/turn.py:95-106]()`, `[livekit-agents/livekit/agents/voice/agent.py:96-103]()`

### Agent Transitions

The `AgentSession` enables multi-agent workflows by swapping the active agent. During transitions, the old activity is drained (allowing current speech and tool calls to complete) before the new activity starts. Reusable resources like the STT pipeline can be transferred to the new activity via `_ReusableResources`. `[livekit-agents/livekit/agents/voice/agent_activity.py:175-198]()`

```mermaid
sequenceDiagram
    participant App as Application Code
    participant AS as AgentSession
    participant AA1 as AgentActivity (old)
    participant AA2 as AgentActivity (new)
    participant Agent1 as Agent 1
    participant Agent2 as Agent 2
    
    App->>AS: update_agent(new_agent)
    AS->>AS: Lock _activity_lock
    AS->>AA1: aclose()
    AA1->>Agent1: on_exit()
    AA1->>AA1: Wait for all speech_tasks
    AA1-->>AS: Drained
    
    AS->>AA2: Create AgentActivity(new_agent)
    AS->>AA2: start()
    AA2->>Agent2: on_enter()
    AA2-->>AS: Started
    
    AS->>AS: self._activity = AA2
    AS->>AS: Unlock _activity_lock
    AS->>App: Transition complete
```
Sources: `[livekit-agents/livekit/agents/voice/agent_session.py:66-66]()`, `[livekit-agents/livekit/agents/voice/agent_activity.py:175-198]()`, `[livekit-agents/livekit/agents/voice/agent_activity.py:211-213]()`

---

## AgentActivity: Per-Agent Runtime

### Core Responsibilities

`AgentActivity` `[livekit-agents/livekit/agents/voice/agent_activity.py:211-211]()` executes the voice interaction pipeline for a single `Agent`:

| Responsibility | Implementation |
|---------------|----------------|
| **Audio Recognition** | Manages `AudioRecognition` for STT/VAD/EOU detection. `[livekit-agents/livekit/agents/voice/audio_recognition.py:15-19]()` |
| **Speech Scheduling** | Maintains priority queue `_speech_q` of `SpeechHandle` instances. `[livekit-agents/livekit/agents/voice/agent_activity.py:227-227]()` |
| **Generation Pipeline** | Orchestrates `perform_llm_inference`, tool execution, and `perform_tts_inference`. `[livekit-agents/livekit/agents/voice/generation.py:149-173]()` |
| **Interruption Handling** | Manages user interruptions and `AgentFalseInterruptionEvent` recovery. `[livekit-agents/livekit/agents/voice/agent_activity.py:230-235]()` |
| **Model Integration** | Manages LLM/STT/TTS/VAD instances, including `RealtimeSession` for realtime models. `[livekit-agents/livekit/agents/voice/agent_activity.py:214-214]()` |
| **Tool Execution** | Executes function tools using `perform_tool_executions`. `[livekit-agents/livekit/agents/voice/generation.py:86-86]()` |

Sources: `[livekit-agents/livekit/agents/voice/agent_activity.py:211-240]()`, `[livekit-agents/livekit/agents/voice/audio_recognition.py:15-19]()`, `[livekit-agents/livekit/agents/voice/generation.py:149-173]()`, `[livekit-agents/livekit/agents/voice/generation.py:86-86]()`

### Speech Scheduling System

The activity maintains a priority queue for managing multiple concurrent `SpeechHandle` instances.

**Natural Language Space to Code Entity Space**
```mermaid
graph TB
    subgraph "Speech Creation"
        SAY["say(text)"] --> CREATE1["SpeechHandle.create()"]
        GEN["_generate_reply()"] --> CREATE2["SpeechHandle.create()"]
        
        CREATE1 --> TASK1["_create_speech_task(_tts_task)"]
        CREATE2 --> TASK2["_create_speech_task(_pipeline_reply_task)"]
    end
    
    subgraph "Speech Queue [_speech_q]"
        TASK1 --> SCHEDULE["_schedule_speech(handle, priority)"]
        TASK2 --> SCHEDULE
        
        SCHEDULE --> HEAP["heapq.heappush(_speech_q)"]
        HEAP --> WAKE["_q_updated.set()"]
    end
    
    subgraph "Scheduling Task [_scheduling_task]"
        WAKE --> LOOP["while not _closed:"]
        LOOP --> WAIT["await _q_updated.wait()"]
        WAIT --> CHECK{"_speech_q empty?"}
        CHECK -->|"No"| POP["heapq.heappop(_speech_q)"]
        
        POP --> PLAY["_play_speech_task(handle)"]
        
        PLAY --> INTERRUPT["Monitor interruptions"]
        INTERRUPT --> PLAYOUT["Audio playout"]
        PLAYOUT --> TOOLS{"Tool calls?"}
        TOOLS -->|"Yes"| EXECUTE["perform_tool_executions"]
        TOOLS -->|"No"| DONE["Mark handle done"]
    end
```
Sources: `[livekit-agents/livekit/agents/voice/agent_activity.py:227-227]()`, `[livekit-agents/livekit/agents/voice/speech_handle.py:41-97]()`, `[livekit-agents/livekit/agents/voice/agent_activity.py:244-246]()`

### Voice Pipeline Execution

When a reply is generated, the activity coordinates parallel LLM inference, tool execution, and TTS synthesis:

```mermaid
sequenceDiagram
    participant AA as AgentActivity
    participant LLM as perform_llm_inference
    participant Tool as perform_tool_executions
    participant TTS as perform_tts_inference
    participant Audio as perform_audio_forwarding
    
    AA->>AA: _pipeline_reply_task(speech_handle)
    AA->>LLM: Start LLM inference
    activate LLM
    
    LLM-->>AA: text_ch, function_ch
    
    par Parallel Processing
        AA->>Tool: perform_tool_executions(function_ch)
        activate Tool
        
        AA->>TTS: perform_tts_inference(text_ch)
        activate TTS
        
        TTS-->>AA: audio_ch
        
        AA->>Audio: perform_audio_forwarding(audio_ch)
        activate Audio
    end
    
    loop For each function call
        Tool->>Tool: Execute function
        Tool-->>AA: ToolExecutionOutput
        AA->>LLM: Continue (if needed)
    end
    
    Audio-->>AA: Playout complete
    deactivate Audio
    LLM-->>AA: Generation complete
    deactivate LLM
    AA->>AA: Mark speech_handle done
```
Sources: `[livekit-agents/livekit/agents/voice/generation.py:149-173]()`, `[livekit-agents/livekit/agents/voice/generation.py:86-86]()`, `[livekit-agents/livekit/agents/voice/agent_activity.py:211-240]()`

### Realtime Model Support

When the LLM is a `RealtimeModel`, the activity creates a `RealtimeSession` for low-latency streaming `[livekit-agents/livekit/agents/voice/agent_activity.py:214-214]()`. In this mode, audio flows directly through the `RealtimeSession` bidirectional stream. The activity manages `RealtimeModelMetrics` `[livekit-agents/livekit/agents/voice/agent_activity.py:32-32]()` and handles session-level events to manage `SpeechHandle` lifecycle.

Sources: `[livekit-agents/livekit/agents/voice/agent_activity.py:214-214]()`, `[livekit-agents/livekit/agents/voice/agent_activity.py:32-32]()`, `[livekit-agents/livekit/agents/voice/agent_activity.py:236-239]()`

### Task and Context Management

The activity uses context variables and task tracking for proper lifecycle management:

| Mechanism | Purpose |
|-----------|---------|
| `_AgentActivityContextVar` | Stores current `AgentActivity` in task context. `[livekit-agents/livekit/agents/voice/agent_activity.py:116-116]()` |
| `_SpeechHandleContextVar` | Stores current `SpeechHandle` in task context. `[livekit-agents/livekit/agents/voice/agent_activity.py:117-117]()` |
| `_speech_tasks` | Tracks all tasks that may create `SpeechHandle` for cancellation. `[livekit-agents/livekit/agents/voice/agent_activity.py:246-246]()` |
| `_get_activity_task_info()` | Retrieves metadata attached to tasks for debugging. `[livekit-agents/livekit/agents/voice/agent.py:52-52]()` |

Sources: `[livekit-agents/livekit/agents/voice/agent_activity.py:116-117]()`, `[livekit-agents/livekit/agents/voice/agent.py:52-52]()`, `[livekit-agents/livekit/agents/voice/agent_activity.py:246-246]()`

---

# Page: Voice Processing Pipeline

# Voice Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/inference/interruption.py](livekit-agents/livekit/agents/inference/interruption.py)
- [livekit-agents/livekit/agents/voice/audio_recognition.py](livekit-agents/livekit/agents/voice/audio_recognition.py)
- [livekit-agents/livekit/agents/voice/endpointing.py](livekit-agents/livekit/agents/voice/endpointing.py)
- [livekit-agents/livekit/agents/voice/turn.py](livekit-agents/livekit/agents/voice/turn.py)
- [tests/fake_session.py](tests/fake_session.py)
- [tests/test_agent_session.py](tests/test_agent_session.py)
- [tests/test_audio_recognition_aclose.py](tests/test_audio_recognition_aclose.py)
- [tests/test_audio_recognition_handoff.py](tests/test_audio_recognition_handoff.py)
- [tests/test_audio_recognition_push_audio.py](tests/test_audio_recognition_push_audio.py)
- [tests/test_audio_recognition_turn_detection.py](tests/test_audio_recognition_turn_detection.py)
- [tests/test_endpointing.py](tests/test_endpointing.py)
- [tests/test_eou_wait_span.py](tests/test_eou_wait_span.py)
- [tests/test_false_interruption_resume.py](tests/test_false_interruption_resume.py)
- [tests/test_interruption/test_interruption_failover.py](tests/test_interruption/test_interruption_failover.py)
- [tests/test_interruption/test_interruption_session_create.py](tests/test_interruption/test_interruption_session_create.py)
- [tests/test_interruption/test_interruption_speech_boundary.py](tests/test_interruption/test_interruption_speech_boundary.py)
- [tests/test_interruption_hold_window.py](tests/test_interruption_hold_window.py)
- [tests/test_realtime_adaptive_interruption.py](tests/test_realtime_adaptive_interruption.py)
- [tests/test_speech_start_time_persistence.py](tests/test_speech_start_time_persistence.py)
- [tests/test_stt_base.py](tests/test_stt_base.py)
- [tests/test_transcription_delay_anchor.py](tests/test_transcription_delay_anchor.py)

</details>



This page documents the complete voice interaction flow: audio recognition (STT, VAD, and end-of-utterance detection), generation pipeline (`LLM` -> tools -> `TTS`), speech scheduling, interruption handling, dynamic endpointing, and keyterm detection. The pipeline is orchestrated by `AgentActivity` [livekit-agents/livekit/agents/voice/agent_activity.py](), which coordinates `AudioRecognition` [livekit-agents/livekit/agents/voice/audio_recognition.py]() for input processing and manages speech output through a priority queue.

For information about agent session lifecycle and handoffs, see [AgentSession and AgentActivity](2.2). For AI provider implementations, see [AI Model Providers](5).

---

## Pipeline Architecture

The voice processing pipeline transforms incoming audio frames from LiveKit rooms into agent responses through a series of structured asynchronous processing stages. `AgentActivity` acts as the coordinator, managing `AudioRecognition` for input streams and scheduling audio generation tasks.

### Complete Pipeline Flow and Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language & Audio Space"
        UserAudio["User Voice Input"]
        VADSignal["Speech Activity Signal"]
        Transcript["Speech Transcript"]
        LLMOutput["Language Model Output Text"]
        AssistantAudio["Synthesized Agent Speech"]
    end

    subgraph "Code Entity Space [livekit.agents.voice]"
        PushAudio["AgentActivity.push_audio()"] --> VADCh["_vad_ch"]
        PushAudio["AgentActivity.push_audio()"] --> STTCh["_stt_pipeline.audio_ch"]
        
        VADCh --> AudioRec["AudioRecognition"]
        STTCh --> STTPipeline["_STTPipeline"]
        
        AudioRec --> VADTask["vad.VADStream"]
        STTPipeline --> STTNode["io.STTNode"]
        
        VADTask --> TurnDet["_StreamingTurnDetector / EOU"]
        STTNode --> TurnDet
        
        TurnDet --> SpeechQ["_speech_q (Priority Heap)"]
        SpeechQ --> SchedTask["_scheduling_task()"]
        
        SchedTask --> LLMInf["perform_llm_inference()"]
        LLMInf --> LLMNode["io.LLMNode"]
        
        LLMNode --> ToolExec["perform_tool_executions()"]
        ToolExec -.->|Multi-step Loop| LLMInf
        
        LLMNode --> TTSInf["perform_tts_inference()"]
        TTSInf --> TTSNode["io.TTSNode"]
        
        TTSNode --> AudioFwd["perform_audio_forwarding()"]
        AudioFwd --> AudioOut["io.AudioOutput"]
    end

    UserAudio --> PushAudio
    VADSignal --> VADTask
    Transcript --> STTNode
    LLMOutput --> LLMNode
    AssistantAudio --> AudioOut
```

Sources:
- [livekit-agents/livekit/agents/voice/agent_activity.py:212-250]()
- [livekit-agents/livekit/agents/voice/audio_recognition.py:158-168]()
- [livekit-agents/livekit/agents/voice/generation.py:149-173]()

---

## Audio Input Processing

Audio frames enter the pipeline via `AgentActivity.push_audio()` [livekit-agents/livekit/agents/voice/agent_activity.py:815-855](), which distributes them to Voice Activity Detection (`VAD`) and Speech-to-Text (`STT`) channels managed within `AudioRecognition` [livekit-agents/livekit/agents/voice/audio_recognition.py]().

### Input Channel Architecture

```mermaid
graph LR
    PushAudio["AgentActivity.push_audio()"] --> AudioRec["AudioRecognition"]
    AudioRec --> VADCh["_vad_ch: aio.Chan[rtc.AudioFrame]"]
    AudioRec --> STTCh["_stt_pipeline.audio_ch"]
    
    VADCh --> VADTask["_vad_task()"]
    STTCh --> STTPump["_STTPipeline._stt_pump()"]
    
    VADTask --> VADStream["vad.VADStream"]
    STTPump --> STTNode["io.STTNode"]
```

**Audio Processing Components:**

| Component | Type | Location | Purpose |
|-----------|------|----------|---------|
| `_vad_ch` | `aio.Chan[rtc.AudioFrame]` | `AudioRecognition._vad_ch` [livekit-agents/livekit/agents/voice/audio_recognition.py:171-180]() | Feeds raw audio frames into the VAD stream |
| `_audio_ch` | `aio.Chan[rtc.AudioFrame]` | `_STTPipeline._audio_ch` [livekit-agents/livekit/agents/voice/audio_recognition.py:171-180]() | Feeds raw audio frames into the STT transcription pump |
| `_audio_recognition` | `AudioRecognition` | `AgentActivity._audio_recognition` [livekit-agents/livekit/agents/voice/agent_activity.py:216-216]() | Coordinates turn detection and endpointing |
| `_rt_session` | `llm.RealtimeSession \| None` | `AgentActivity._rt_session` [livekit-agents/livekit/agents/voice/agent_activity.py:214-214]() | Optional realtime model bidirectional stream session |

### Audio Discarding Logic

`AgentActivity.push_audio()` implements conditional audio dropping to prevent echo loops or buffer overflows when the agent is actively speaking and interruptions are disabled (`allow_interruptions=False`) [livekit-agents/livekit/agents/voice/agent_activity.py:825-845](). Even when speech forwarding to STT/LLM is filtered out, frames are still sent to VAD to monitor continuous user activity state [livekit-agents/livekit/agents/voice/agent_activity.py:834-845]().

Sources:
- [livekit-agents/livekit/agents/voice/agent_activity.py:815-855]()
- [livekit-agents/livekit/agents/voice/audio_recognition.py:158-195]()

---

## Turn Detection, Endpointing, and Keyterm Detection

`AudioRecognition` utilizes `TurnDetectionMode` configurations [livekit-agents/livekit/agents/voice/turn.py:95-110]() to decide when a user turn has concluded.

### Turn Detection Modes

| Mode | Description | Requirements | Use Case |
|------|-------------|--------------|----------|
| `"stt"` | Relies on STT end-of-utterance signals | `stt.STT` | When STT emits granular utterance boundaries |
| `"vad"` | Relies on VAD speech start/stop intervals | `vad.VAD` | Faster responsiveness without waiting for full STT parse |
| `"realtime_llm"` | Server-side native turn detection | `llm.RealtimeModel` | Bidirectional realtime websocket APIs |
| `"manual"` | Application controls boundaries explicitly | None | Push-to-talk or telephony flows |

### Dynamic Endpointing & Turn State Machine

```mermaid
stateDiagram-v2
    [*] --> Listening
    Listening --> Speaking: "on_start_of_speech()"
    Speaking --> Speaking: "on_interim_transcript()"
    Speaking --> EndpointingDelay: "on_end_of_speech()"
    EndpointingDelay --> TurnCommitted: "min_endpointing_delay elapsed"
    EndpointingDelay --> Speaking: "speech resumes"
    TurnCommitted --> EOU_Detection: "on_end_of_turn()"
    EOU_Detection --> GeneratingReply: "predict_end_of_turn()"
```

Dynamic endpointing uses `BaseEndpointing` implementations [livekit-agents/livekit/agents/voice/endpointing.py:36-36]() instantiated via `create_endpointing()` [livekit-agents/livekit/agents/voice/endpointing.py:100-100]() to adjust utterance timeout windows dynamically based on semantic completeness. The `DynamicEndpointing` class [livekit-agents/livekit/agents/voice/endpointing.py:50-50]() uses an `ExpFilter` [livekit-agents/livekit/agents/utils/exp_filter.py:10-10]() to calculate `between_utterance_delay` and `between_turn_delay` [livekit-agents/livekit/agents/voice/endpointing.py:110-111]().

### Keyterm Detection
The pipeline integrates `KeytermDetector` [livekit-agents/livekit/agents/voice/keyterm_detection.py:85-86]() to scan streaming transcripts for trigger phrases. Configured via `KeytermsOptions` [livekit-agents/livekit/agents/voice/keyterm_detection.py:83-83](), keyterms translate into `STTContextOptions` [livekit-agents/livekit/agents/voice/keyterm_detection.py:87-89]() to bias STT accuracy for custom domain vocabulary.

Sources:
- [livekit-agents/livekit/agents/voice/audio_recognition.py:70-118]()
- [livekit-agents/livekit/agents/voice/endpointing.py:36-36]()
- [livekit-agents/livekit/agents/voice/endpointing.py:50-50]()
- [livekit-agents/livekit/agents/voice/endpointing.py:100-100]()
- [livekit-agents/livekit/agents/voice/endpointing.py:110-111]()
- [livekit-agents/livekit/agents/voice/turn.py:95-110]()
- [livekit-agents/livekit/agents/voice/keyterm_detection.py:83-83]()
- [livekit-agents/livekit/agents/voice/keyterm_detection.py:85-86]()
- [livekit-agents/livekit/agents/voice/keyterm_detection.py:87-89]()
- [livekit-agents/livekit/agents/utils/exp_filter.py:10-10]()

---

## STT Processing Pipeline

Speech-to-Text translation is managed via `_STTPipeline` [livekit-agents/livekit/agents/voice/audio_recognition.py:163-180](), designed to persist across agent handoffs without cancelling ongoing stream generation tasks. The `_STTPipeline`'s `_stt_pump()` method [livekit-agents/livekit/agents/voice/audio_recognition.py:178-178]() is responsible for iterating the STT generator and forwarding events.

```mermaid
graph LR
    AudioIn["_audio_ch: aio.Chan[rtc.AudioFrame]"] --> Pump["_STTPipeline._stt_pump()"]
    Pump --> STTNode["io.STTNode"]
    STTNode --> Stream["stt.STT.stream()"]
    Stream --> EventCh["_event_ch: aio.Chan[stt.SpeechEvent]"]
```

Sources:
- [livekit-agents/livekit/agents/voice/audio_recognition.py:163-180]()
- [livekit-agents/livekit/agents/voice/audio_recognition.py:178-178]()

---

## LLM Inference, Tool Execution, and Context Management

When a user turn commits, `perform_llm_inference()` [livekit-agents/livekit/agents/voice/generation.py:149-173]() triggers model evaluation against the current `ChatContext`.

### LLM Generation and Tool Execution Flow

```mermaid
sequenceDiagram
    participant Sched as "_scheduling_task()"
    participant LLM as "perform_llm_inference()"
    participant Node as "io.LLMNode"
    participant Exec as "perform_tool_executions()"
    participant Tool as "FunctionTool"

    Sched->>LLM: "Authorize Generation"
    LLM->>Node: "stream chat completions"
    Node-->>LLM: "FunctionCall items"
    LLM->>Exec: "perform_tool_executions()"
    Exec->>Tool: "Execute __call__(run_ctx)"
    Tool-->>Exec: "Return ToolExecutionOutput"
    Exec-->>LLM: "Feed output back into ChatContext"
```

Tools receive a `RunContext` [livekit-agents/livekit/agents/voice/events.py:45-56]() providing access to the active `session`, `speech_handle`, and execution state. To prevent the model from re-issuing identical tool calls while an async function runs, running calls are temporarily injected into conversation context as placeholders [livekit-agents/livekit/agents/voice/generation.py:73-81]().

Sources:
- [livekit-agents/livekit/agents/voice/generation.py:53-64]()
- [livekit-agents/livekit/agents/voice/generation.py:149-173]()
- [livekit-agents/livekit/agents/voice/events.py:45-56]()
- [livekit-agents/livekit/agents/voice/generation.py:73-81]()

---

## TTS Synthesis, Text Transforms, and Background Audio

Text-to-Speech synthesis converts generated text chunks into audible RTC audio frames via `perform_tts_inference()` [livekit-agents/livekit/agents/voice/generation.py:94-94]() and `io.TTSNode` [livekit-agents/livekit/agents/voice/io.py:100-100]().

### TTS Synthesis Pipeline

```mermaid
graph TB
    TextCh["_LLMGenerationData.text_ch"] --> Transforms["_apply_text_transforms()"]
    Transforms --> TTSNode["io.TTSNode"]
    TTSNode --> TTSStream["tts.TTS.stream()"]
    TTSStream --> AudioCh["audio_ch: aio.Chan[rtc.AudioFrame]"]
    TTSStream --> TimedCh["timed_texts_ch: aio.Chan[TimedString]"]
```

Text transforms filter out markdown formatting or emojis before synthesis [livekit-agents/livekit/agents/voice/generation.py:39-40](). Additionally, the `BackgroundAudioPlayer` [livekit-agents/livekit/agents/voice/background_audio.py:46-81]() handles ambient sounds, hold music, or thinking cues, mixing them into a dedicated audio track using an `rtc.AudioMixer`.

Sources:
- [livekit-agents/livekit/agents/voice/generation.py:39-40]()
- [livekit-agents/livekit/agents/voice/generation.py:94-94]()
- [livekit-agents/livekit/agents/voice/io.py:100-100]()
- [livekit-agents/livekit/agents/voice/background_audio.py:46-81]()

---

## Speech Scheduling, Interruption, and False Interruption

Generated speech tasks are managed via a priority heap `_speech_q` inside `AgentActivity` [livekit-agents/livekit/agents/voice/agent_activity.py:228-250]().

### Interruption Handling and Speech Handles
The `SpeechHandle` [livekit-agents/livekit/agents/voice/speech_handle.py:25-40]() tracks state for each assistant utterance. When an interruption is flagged by VAD or adaptive logic, `SpeechHandle.interrupt()` [livekit-agents/livekit/agents/voice/speech_handle.py:100-100]() cancels active tasks.

If an interruption turns out to be brief background noise ("false interruption"), `AgentActivity` utilizes a false-interruption pause timer to resume the interrupted utterance smoothly [livekit-agents/livekit/agents/voice/agent_activity.py:228-235](). The `_EndOfTurnInfo` dataclass [livekit-agents/livekit/agents/voice/audio_recognition.py:71-84]() captures details about the completed user turn, including whether a reply should be skipped or if it was a backchannel. `_EndOfTurnMetrics` [livekit-agents/livekit/agents/voice/audio_recognition.py:62-67]() provides timing information for the turn.

Sources:
- [livekit-agents/livekit/agents/voice/agent_activity.py:212-250]()
- [livekit-agents/livekit/agents/voice/speech_handle.py:25-45]()
- [livekit-agents/livekit/agents/voice/speech_handle.py:100-100]()
- [livekit-agents/livekit/agents/voice/audio_recognition.py:62-67]()
- [livekit-agents/livekit/agents/voice/audio_recognition.py:71-84]()

---

# Page: Building Agents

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

# Page: Agent Class and Instructions

# Agent Class and Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/__init__.py](livekit-agents/livekit/agents/__init__.py)
- [livekit-agents/livekit/agents/llm/__init__.py](livekit-agents/livekit/agents/llm/__init__.py)
- [livekit-agents/livekit/agents/llm/chat_context.py](livekit-agents/livekit/agents/llm/chat_context.py)
- [livekit-agents/livekit/agents/tts/_provider_format.py](livekit-agents/livekit/agents/tts/_provider_format.py)
- [livekit-agents/livekit/agents/tts/markup_utils.py](livekit-agents/livekit/agents/tts/markup_utils.py)
- [livekit-agents/livekit/agents/voice/__init__.py](livekit-agents/livekit/agents/voice/__init__.py)
- [livekit-agents/livekit/agents/voice/agent.py](livekit-agents/livekit/agents/voice/agent.py)
- [livekit-agents/livekit/agents/voice/agent_activity.py](livekit-agents/livekit/agents/voice/agent_activity.py)
- [livekit-agents/livekit/agents/voice/agent_session.py](livekit-agents/livekit/agents/voice/agent_session.py)
- [livekit-agents/livekit/agents/voice/events.py](livekit-agents/livekit/agents/voice/events.py)
- [livekit-agents/livekit/agents/voice/generation.py](livekit-agents/livekit/agents/voice/generation.py)
- [tests/test_expr_markup.py](tests/test_expr_markup.py)
- [tests/test_expressive_toggle.py](tests/test_expressive_toggle.py)
- [tests/test_tokenizer_xml_markup.py](tests/test_tokenizer_xml_markup.py)

</details>



This page documents the `Agent` and `AgentTask` classes, how to define agent instructions, configure agent behavior and pipeline nodes, and use expressive presets for provider-specific TTS markup within the LiveKit Agents framework.

## Overview

The `Agent` class is the primary abstraction for defining an AI agent's identity, behavior, and pipeline configuration [livekit-agents/livekit/agents/voice/agent.py:47-142](). It encapsulates the core intelligence of the interaction, including system instructions, available tools, model selections (STT, LLM, TTS, VAD), and turn-handling policies [livekit-agents/livekit/agents/voice/agent.py:48-72](). While `AgentSession` manages the global connection lifecycle and room state [livekit-agents/livekit/agents/voice/agent_session.py:48-50](), the `Agent` class governs how the assistant responds to user inputs, updates its internal `ChatContext` [livekit-agents/livekit/agents/voice/agent.py:169-175](), and processes text and audio nodes [livekit-agents/livekit/agents/voice/agent.py:104-110]().

The `AgentTask` class extends `Agent` to provide structured, scoped sub-tasks or specialized workflows, enabling complex agent handoffs and return values upon completion [livekit-agents/livekit/agents/voice/agent.py:2-2]().

## The Agent Class

### Definition and Initialization

The `Agent` class can be instantiated directly or subclassed to implement custom behaviors, lifecycle callbacks (such as `on_enter` and `on_exit`), and embedded function tools. Its constructor accepts configuration options for the complete voice processing pipeline [livekit-agents/livekit/agents/voice/agent.py:48-72]().

```python
from livekit.agents import Agent
from livekit.plugins import openai, deepgram, cartesia

class MyAssistant(Agent):
    def __init__(self):
        super().__init__(
            instructions="Your name is Kelly, built by LiveKit.",
            stt=deepgram.STT(),
            llm=openai.LLM(),
            tts=cartesia.TTS(),
            tools=[my_tool_instance]
        )
```

**Key Constructor Parameters**:
| Parameter | Type | Description |
| :--- | :--- | :--- |
| `instructions` | `str \| Instructions` | System-level directives guiding agent behavior. [livekit-agents/livekit/agents/voice/agent.py:51-51]() |
| `id` | `str \| None` | Unique identifier; defaults to the snake_case class name. [livekit-agents/livekit/agents/voice/agent.py:52-52](), [livekit-agents/livekit/agents/voice/agent.py:75-77]() |
| `tools` | `list[Tool \| Toolset]` | Function tools available to the agent (includes decorated methods). [livekit-agents/livekit/agents/voice/agent.py:54-54](), [livekit-agents/livekit/agents/voice/agent.py:91-91]() |
| `stt` / `llm` / `tts` / `vad` | `Model \| str \| None` | Pipeline model overrides or plugin/model strings. [livekit-agents/livekit/agents/voice/agent.py:55-62](), [livekit-agents/livekit/agents/voice/agent.py:95-110]() |
| `turn_handling` | `TurnHandlingOptions` | Configuration for endpointing, turn detection, and interruptions. [livekit-agents/livekit/agents/voice/agent.py:57-57](), [livekit-agents/livekit/agents/voice/agent.py:79-88]() |
| `expressive` | `bool \| ExpressiveOptions` | Enables expressive TTS markup and styling options. [livekit-agents/livekit/agents/voice/agent.py:63-63](), [livekit-agents/livekit/agents/voice/agent.py:111-111]() |

Sources: [livekit-agents/livekit/agents/voice/agent.py:47-142](), [livekit-agents/livekit/agents/voice/agent_session.py:48-66]()

### Instruction Handling

Instructions define the agent's persona and system prompts. The framework supports `Instructions` objects which can separate or adapt instructions based on modality (audio vs. text) [livekit-agents/livekit/agents/llm/chat_context.py:39-70]().

- **Modality-Specific Text**: Use `Instructions(audio=..., text=...)` to tailor prompts depending on whether the user is interacting via voice or chat text [livekit-agents/livekit/agents/llm/chat_context.py:61-70]().
- **Template Rendering**: The `render()` method evaluates dynamic template variables using provided data context dictionaries [livekit-agents/livekit/agents/llm/chat_context.py:72-96]().
- **Dynamic Updates**: Instructions can be updated dynamically at runtime, which propagates to the underlying LLM or Realtime model session via `AgentActivity` [livekit-agents/livekit/agents/voice/agent_activity.py:89-99]().

Sources: [livekit-agents/livekit/agents/llm/chat_context.py:39-136](), [livekit-agents/livekit/agents/voice/agent.py:150-158](), [livekit-agents/livekit/agents/voice/agent_activity.py:89-99]()

## Agent Identity and Tool Space

The following diagram bridges high-level agent configurations and natural language instruction definitions to internal code execution entities.

### Agent to Code Entity Mapping

Title: "AgentEntityMapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Instr["Instructions(livekit.agents.llm.chat_context.Instructions)"]
    end

    subgraph "CodeEntitySpace"
        AgentObj["Agent(livekit.agents.voice.agent.Agent)"]
        TaskObj["AgentTask(livekit.agents.voice.agent.AgentTask)"]
        ChatCtx["ChatContext(livekit.agents.llm.chat_context.ChatContext)"]
    end

    subgraph "PipelineExecutionSpace"
        Activity["AgentActivity(livekit.agents.voice.agent_activity.AgentActivity)"]
        LLMNode["LLMNode(livekit.agents.voice.io.LLMNode)"]
        SpeechH["SpeechHandle(livekit.agents.voice.speech_handle.SpeechHandle)"]
    end

    Instr -->|"Configures"| AgentObj
    AgentObj -->|"Owns"| ChatCtx
    AgentObj -->|"BaseClassFor"| TaskObj
    Activity -->|"Coordinates"| AgentObj
    Activity -->|"Generates"| SpeechH
    LLMNode -->|"Processes"| ChatCtx
```

Sources: [livekit-agents/livekit/agents/voice/agent.py:47-142](), [livekit-agents/livekit/agents/voice/agent_activity.py:116-120](), [livekit-agents/livekit/agents/voice/speech_handle.py:100-100]()

## Lifecycle and Data Flow

The `AgentActivity` class coordinates execution between the STT, VAD, LLM, and TTS subsystems [livekit-agents/livekit/agents/voice/agent_activity.py:1-220]().

### Interaction Lifecycle
1. **`on_enter()`**: Invoked when the agent becomes active in the session. Developers can override this method to perform initialization or trigger an immediate greeting via `self.session.generate_reply()` [livekit-agents/livekit/agents/voice/agent_activity.py:166-170]().
2. **Turn Detection**: `AudioRecognition` listens to audio streams and triggers end-of-turn classification upon detecting speech completion [livekit-agents/livekit/agents/voice/audio_recognition.py:140-158]().
3. **Inference**: `AgentActivity` invokes `perform_llm_inference` using the configured `LLMNode` [livekit-agents/livekit/agents/voice/generation.py:149-173]().
4. **`on_exit()`**: Triggered before an agent is replaced during a handoff or when the session closes, allowing cleanup operations.

### Data Flow Diagram

Title: "InteractionDataFlow"
```mermaid
sequenceDiagram
    participant User as UserAudio(rtc.AudioFrame)
    participant Recog as AudioRecognition(audio_recognition.py)
    participant Act as AgentActivity(agent_activity.py)
    participant LLM as LLMNode(io.py)
    participant TTS as TTSNode(io.py)
    participant Out as AudioOutput(_AudioOutput)

    User->>Recog: "Stream Audio Frames"
    Recog->>Act: "on_final_transcript(SpeechEvent)"
    Act->>LLM: "perform_llm_inference(ChatContext)"
    LLM-->>Act: "Stream Text/ChatChunks"
    Act->>TTS: "perform_tts_inference(Text)"
    TTS-->>Out: "Audio Playout"
    Act->>Act: "update_chat_ctx()"
```

Sources: [livekit-agents/livekit/agents/voice/agent_activity.py:1-220](), [livekit-agents/livekit/agents/voice/audio_recognition.py:140-162](), [livekit-agents/livekit/agents/voice/generation.py:149-173]()

## AgentTask and Workflows

`AgentTask` inherits from `Agent` and is designed for scoped sub-tasks (e.g., gathering user credentials, multi-step confirmations). It returns a `RunResult` upon completion [livekit-agents/livekit/agents/voice/agent.py:2-2]().

- **Isolation & Inheritance**: `AgentTask` maintains its own conversation scope while integrating seamlessly with parent agent sessions.
- **Completion**: Calling `complete(result)` finishes the task and resolves any awaited execution futures.

### Task Handoff Visualization

Title: "AgentHandoffLogic"
```mermaid
graph LR
    subgraph "AgentSession"
        Sess["AgentSession(agent_session.py)"]
        Active["_active_activity(AgentActivity)"]
    end

    subgraph "AgentHierarchy"
        Parent["Parent Agent"]
        Task["AgentTask"]
    end

    Sess -->|"handoff"| Task
    Task -->|"complete"| Sess
    Active -->|"on_exit"| Parent
    Active -->|"on_enter"| Task
```

Sources: [livekit-agents/livekit/agents/voice/agent.py:2-2](), [livekit-agents/livekit/agents/voice/agent_session.py:48-66](), [livekit-agents/livekit/agents/voice/agent_activity.py:166-172]()

## Expressive Presets and Markup

The framework provides `ExpressiveOptions` and speech steering settings to inject expressive TTS markup instructions into the LLM context, enabling natural assistant behavior with provider-specific tags (Cartesia, xAI, Fish Audio, Inworld) [livekit-agents/livekit/agents/voice/agent_session.py:178-208]().

- **Speech Steering (`SpeechSteeringOptions`)**: Controls non-verbal vocalizations (laughter, sighs, breathing) and disfluencies [livekit-agents/livekit/agents/voice/agent_session.py:203-208]().
- **Markup Stripping**: The `_strip_assistant_markup` function removes expressive markup from past assistant history when expressive mode is disabled, preventing unsupported tags from leaking into standard synthesis pipelines [livekit-agents/livekit/agents/voice/generation.py:109-130](). This is crucial because if expressive mode is turned off, tags left in history would few-shot the LLM into emitting markup that nothing downstream converts or strips, leading to unsupported tags being spoken as literal text [livekit-agents/livekit/agents/voice/generation.py:109-130]().
- **Provider Formatting**: Provider-specific dialect conversions are handled by internal markup utilities in `livekit.agents.tts._provider_format` [livekit-agents/livekit/agents/tts/_provider_format.py:1-15](). This module ensures a single source of truth for LLM instructions and markup stripping per provider. For example, `_XAI_TAGS` and `_FISHAUDIO_TAGS` define the tags recognized and stripped for xAI and Fish Audio respectively [livekit-agents/livekit/agents/tts/_provider_format.py:111-111](), [livekit-agents/livekit/agents/tts/_provider_format.py:176-176](). The `convert_markup` function handles rewriting intermediate tags to native provider formats [livekit-agents/livekit/agents/tts/_provider_format.py:117-127](), [livekit-agents/livekit/agents/tts/_provider_format.py:185-195]().

Sources: [livekit-agents/livekit/agents/voice/agent_session.py:178-208](), [livekit-agents/livekit/agents/voice/generation.py:109-130](), [livekit-agents/livekit/agents/tts/_provider_format.py:1-15](), [livekit-agents/livekit/agents/tts/_provider_format.py:111-111](), [livekit-agents/livekit/agents/tts/_provider_format.py:117-127](), [livekit-agents/livekit/agents/tts/_provider_format.py:176-176](), [livekit-agents/livekit/agents/tts/_provider_format.py:185-195](), [tests/test_expressive_toggle.py:34-63](), [tests/test_tokenizer_xml_markup.py:60-65]()

## Configuration and Pipeline Nodes

Agents configure interaction through pipeline nodes connected to the room I/O layer.

| Node Type | Purpose | Implementation Reference |
| :--- | :--- | :--- |
| `STTNode` | Converts audio input streams into speech and text transcript events. | `livekit.agents.voice.io.STTNode` |
| `LLMNode` | Generates text chunks or tool calls from conversation contexts. | `livekit.agents.voice.io.LLMNode` |
| `TTSNode` | Converts generated text into synthesized audio streams. | `livekit.agents.voice.io.TTSNode` |

### Customizing Pipeline Nodes and Speech Handles

Developers can subclass or customize pipeline nodes and utilize `SpeechHandle` instances to manage audio playback state, synchronization, and interruption permissions [livekit-agents/livekit/agents/voice/speech_handle.py:25-100]().
- **Playout Synchronization**: `await handle.wait_for_playout()` blocks execution until speech finishes playing [livekit-agents/livekit/agents/voice/speech_handle.py:93-110]().
- **RunContext Integration**: During function tool execution, `RunContext` grants access to the active `SpeechHandle`, enabling progress updates, filler injection, and foreground holding [livekit-agents/livekit/agents/voice/events.py:45-172]().

Sources: [livekit-agents/livekit/agents/voice/speech_handle.py:25-136](), [livekit-agents/livekit/agents/voice/generation.py:149-173](), [livekit-agents/livekit/agents/voice/events.py:45-172]()

---

# Page: Function Tools

# Function Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/voice_agents/mcp/mcp-agent.py](examples/voice_agents/mcp/mcp-agent.py)
- [examples/voice_agents/mcp/server.py](examples/voice_agents/mcp/server.py)
- [livekit-agents/livekit/agents/beta/tools/__init__.py](livekit-agents/livekit/agents/beta/tools/__init__.py)
- [livekit-agents/livekit/agents/beta/tools/end_call.py](livekit-agents/livekit/agents/beta/tools/end_call.py)
- [livekit-agents/livekit/agents/llm/_strict.py](livekit-agents/livekit/agents/llm/_strict.py)
- [livekit-agents/livekit/agents/llm/async_toolset.py](livekit-agents/livekit/agents/llm/async_toolset.py)
- [livekit-agents/livekit/agents/llm/mcp.py](livekit-agents/livekit/agents/llm/mcp.py)
- [livekit-agents/livekit/agents/llm/tool_context.py](livekit-agents/livekit/agents/llm/tool_context.py)
- [livekit-agents/livekit/agents/llm/utils.py](livekit-agents/livekit/agents/llm/utils.py)
- [livekit-agents/livekit/agents/voice/filler_scheduler.py](livekit-agents/livekit/agents/voice/filler_scheduler.py)
- [livekit-agents/livekit/agents/voice/tool_executor.py](livekit-agents/livekit/agents/voice/tool_executor.py)
- [livekit-plugins/livekit-plugins-anthropic/livekit/plugins/anthropic/computer_tool.py](livekit-plugins/livekit-plugins-anthropic/livekit/plugins/anthropic/computer_tool.py)
- [livekit-plugins/livekit-plugins-browser/livekit/plugins/browser/browser_agent.py](livekit-plugins/livekit-plugins-browser/livekit/plugins/browser/browser_agent.py)
- [tests/test_async_mcp.py](tests/test_async_mcp.py)
- [tests/test_realtime_agent_state_during_tool.py](tests/test_realtime_agent_state_during_tool.py)
- [tests/test_response_format.py](tests/test_response_format.py)
- [tests/test_tools.py](tests/test_tools.py)

</details>



This page details the tool and function calling system in `livekit-agents`, explaining how models invoke Python functions, how arguments are validated and parsed, how execution flows through the runtime, and how to integrate external protocols like the Model Context Protocol (MCP) or specialized beta toolsets.

---

## Overview

Function tools allow an LLM to invoke Python functions or methods during a real-time conversation. When the LLM decides to trigger a tool, the framework handles argument validation, execution context injection, concurrent task management, and result serialization back into the conversation history.

- **Validation**: Arguments from the LLM are parsed and validated using Pydantic models or raw JSON schemas [livekit-agents/livekit/agents/llm/utils.py:20-23]().
- **Context Injection**: A `RunContext` instance can be injected into any function tool to provide access to session state, audio handles, and progress updates [livekit-agents/livekit/agents/llm/utils.py:118-135](), [livekit-agents/livekit/agents/llm/tool_context.py:64-71]().
- **Execution Lifecycle**: Managed by internal executors (`_ToolExecutor`) that handle cancellations, duplicates, and background updates [livekit-agents/livekit/agents/voice/tool_executor.py:11-12]().
- **Specialized Return Types**: Tools can raise `ToolError` to report issues to the LLM or `StopResponse` to suppress automatic replies [livekit-agents/livekit/agents/llm/tool_context.py:122-151]().

Sources: [livekit-agents/livekit/agents/llm/tool_context.py:47-151](), [livekit-agents/livekit/agents/llm/utils.py:20-33](), [livekit-agents/livekit/agents/llm/utils.py:118-135](), [livekit-agents/livekit/agents/voice/tool_executor.py:11-12]()

---

## Defining Function Tools

### Basic Tool Definition
Functions are marked as tools using the `@llm.function_tool` decorator [livekit-agents/livekit/agents/llm/tool_context.py:44-49](). The framework generates a JSON schema for the LLM using the function's signature, type hints, and docstring annotations [livekit-agents/livekit/agents/llm/utils.py:206-224]().

```python
from livekit.agents import llm

@llm.function_tool
def get_weather(location: str, unit: str = "celsius") -> str:
    """Get the current weather for a location.
    
    Args:
        location: The city and state, e.g. "San Francisco, CA"
        unit: Temperature unit, either "celsius" or "fahrenheit"
    """
    return f"Weather in {location}: 72°{unit[0].upper()}"
```

Sources: [livekit-agents/livekit/agents/llm/tool_context.py:44-49](), [livekit-agents/livekit/agents/llm/utils.py:206-224]()

### Raw Schema Tools
When integrating with systems providing manual schemas (such as legacy APIs or dynamic registries), you can specify a `raw_schema` directly [livekit-agents/livekit/agents/llm/tool_context.py:209-213]().

```python
@llm.function_tool(
    raw_schema={
        "name": "get_user_info",
        "description": "Fetch user details",
        "parameters": {
            "type": "object",
            "properties": {"user_id": {"type": "string"}},
            "required": ["user_id"]
        }
    }
)
async def get_user_info(raw_arguments: dict) -> str:
    return f"Info for {raw_arguments['user_id']}"
```

Sources: [livekit-agents/livekit/agents/llm/tool_context.py:209-213](), [tests/test_tools.py:58-86]()

Sources for this section: [livekit-agents/livekit/agents/llm/tool_context.py:44-49](), [livekit-agents/livekit/agents/llm/utils.py:206-224](), [livekit-agents/livekit/agents/llm/tool_context.py:209-213](), [tests/test_tools.py:58-86]()

---

## Function Tool Lifecycle and Mapping

The framework bridges natural language intent generated by LLMs to concrete Python entities through strict schema validation and execution pipelines.

### Natural Language to Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        LLM["LLMProvider"]
        FC["FunctionCall"]
    end

    subgraph "Code Entity Space"
        ToolClass["Tool"]
        FTI["FunctionToolInfo"]
        RawFTI["RawFunctionToolInfo"]
        Exec["_ToolExecutor"]
        UDF["UserDefinedFunction"]
        RC["RunContext"]
    end

    LLM -- "Sends name & args" --> FC
    FC -- "Parsed by" --> Exec
    ToolClass <|-- FunctionTool[livekit-agents/livekit/agents/llm/tool_context.py:47-52]()
    ToolClass <|-- RawFunctionTool[livekit-agents/livekit/agents/llm/tool_context.py:208-213]()
    FunctionTool --> FTI[livekit-agents/livekit/agents/llm/tool_context.py:184-190]()
    RawFunctionTool --> RawFTI[livekit-agents/livekit/agents/llm/tool_context.py:209-213]()
    FTI -- "Defines schema for" --> UDF
    RawFTI -- "Defines raw schema for" --> UDF
    Exec -- "Executes" --> UDF
    UDF -- "Receives" --> RC[livekit-agents/livekit/agents/voice/events.py:10-11]()

    style ToolClass stroke-dasharray: 5 5
    style Exec stroke-dasharray: 5 5
```
**Diagram: Natural Language to Code Entity Mapping for Function Tools**

Sources: [livekit-agents/livekit/agents/llm/tool_context.py:47-52](), [livekit-agents/livekit/agents/llm/tool_context.py:184-190](), [livekit-agents/livekit/agents/llm/tool_context.py:208-213](), [livekit-agents/livekit/agents/llm/tool_context.py:209-213](), [livekit-agents/livekit/agents/voice/events.py:10-11](), [livekit-agents/livekit/agents/voice/tool_executor.py:11-12]()

### Execution Sequence

```mermaid
sequenceDiagram
    participant LLM as "LLMProvider"
    participant Sess as "AgentSession"
    participant Exec as "_ToolExecutor"
    participant Tool as "FunctionTool"
    participant RC as "RunContext"

    LLM->>Sess: "Function Call Request"
    Sess->>Exec: "Dispatch Tool Execution"
    Note over Exec: Validate arguments & check duplicates
    Exec->>Tool: "Invoke function(ctx, **args)"
    Tool->>RC: "Access session / update state"
    Tool-->>Exec: "Return result or raise ToolError"
    Exec-->>Sess: "FunctionCallOutput"
    Sess->>LLM: "Send output to ChatContext"
```
**Diagram: Execution Sequence for Tool Calls**

Sources: [livekit-agents/livekit/agents/llm/tool_context.py:64-72](), [livekit-agents/livekit/agents/voice/tool_executor.py:11-12]()

Sources for this section: [livekit-agents/livekit/agents/llm/tool_context.py:47-52](), [livekit-agents/livekit/agents/llm/tool_context.py:64-72](), [livekit-agents/livekit/agents/llm/tool_context.py:184-190](), [livekit-agents/livekit/agents/llm/tool_context.py:208-213](), [livekit-agents/livekit/agents/llm/tool_context.py:209-213](), [livekit-agents/livekit/agents/voice/events.py:10-11](), [livekit-agents/livekit/agents/voice/tool_executor.py:11-12]()

---

## RunContext and Session Interaction

When a tool function declares a parameter typed as `RunContext`, the framework automatically injects the active execution context [livekit-agents/livekit/agents/llm/utils.py:118-135](). `RunContext` exposes handles to interact with the active session, speech generation, and background notifications.

| Property / Method | Description |
| :--- | :--- |
| `ctx.session` | Access the active `AgentSession` orchestrating the voice interaction. |
| `ctx.speech_handle` | Track the speech output associated with the current response generation [livekit-agents/livekit/agents/beta/tools/end_call.py:87](). |
| `ctx.update(message)` | Push an asynchronous progress message into the active conversation [livekit-agents/livekit/agents/voice/tool_executor.py:45-46](). |
| `ctx.with_filler()` | Schedule temporary filler audio (e.g., "Let me check that...") during long operations. |

Sources: [livekit-agents/livekit/agents/llm/utils.py:118-135](), [livekit-agents/livekit/agents/beta/tools/end_call.py:87](), [livekit-agents/livekit/agents/voice/tool_executor.py:45-46]()

---

## Model Context Protocol (MCP) Integration

The `mcp` module provides native integration with Model Context Protocol servers, allowing agents to dynamically discover and execute remote tools [livekit-agents/livekit/agents/llm/mcp.py:51-51]().

| Component | Class / Function | Role |
| :--- | :--- | :--- |
| **Server Connection** | `MCPServer` | Abstract base managing connections (SSE, Stdio, HTTP) [livekit-agents/livekit/agents/llm/mcp.py:111-125](). |
| **Toolset Wrapper** | `MCPToolset` | Exposes remote MCP tools as local agent-compatible tools [livekit-agents/livekit/agents/llm/mcp.py:227-235]() |
| **Options Config** | `MCPToolOptions` | Configures per-tool behaviors like progress reporting and cancellation [livekit-agents/livekit/agents/llm/mcp.py:54-68](). |

```python
from livekit.agents import mcp
from livekit.agents.llm import ToolFlag

toolset = mcp.MCPToolset(
    id="mcp_tools",
    mcp_server=mcp.MCPServerHTTP(url="http://localhost:8000/sse", client_session_timeout_seconds=120),
    tool_options={
        "book_flight": {
            "flags": ToolFlag.CANCELLABLE,
            "on_duplicate": "confirm",
            "report_progress": True,
        }
    }
)
```

Sources: [livekit-agents/livekit/agents/llm/mcp.py:51-51](), [livekit-agents/livekit/agents/llm/mcp.py:54-68](), [livekit-agents/livekit/agents/llm/mcp.py:111-125](), [livekit-agents/livekit/agents/llm/mcp.py:227-235](), [examples/voice_agents/mcp/mcp-agent.py:44-60]()

---

## Advanced Tool Options, Async Toolsets, and Beta Toolsets

### AsyncToolset and Tool Flags
- **`AsyncToolset`**: A session-scoped toolset whose running operations survive agent handoffs [livekit-agents/livekit/agents/llm/async_toolset.py:37-44]().
- **`ToolFlag.CANCELLABLE`**: Marks a tool execution as interruptible via cancellation tasks [livekit-agents/livekit/agents/llm/tool_context.py:155]().
- **`ToolFlag.IGNORE_ON_ENTER`**: Hides the tool during agent initialization/greeting turns [livekit-agents/livekit/agents/llm/tool_context.py:154]().
- **`DuplicateMode` & `duplicate_scope`**: Configure how concurrent identical calls are handled (`allow`, `reject`, `replace`, `confirm` over `"name"` or `"name_and_args"`) [livekit-agents/livekit/agents/llm/tool_context.py:158-180]().

### Beta Toolsets
- **`EndCallTool`**: A pre-built toolset allowing agents to terminate calls cleanly, optionally deleting the underlying LiveKit room [livekit-agents/livekit/agents/beta/tools/end_call.py:27-48]().

### Error Handling
- **`ToolError`**: Raised within a tool to report actionable errors directly back to the LLM so it can recover or rephrase its request [livekit-agents/livekit/agents/llm/tool_context.py:122-138]().
- **`StopResponse`**: Raised to immediately halt response generation for the current turn without producing a spoken narration of the error [livekit-agents/livekit/agents/llm/tool_context.py:140-151]().

Sources: [livekit-agents/livekit/agents/llm/tool_context.py:122-180](), [livekit-agents/livekit/agents/llm/tool_context.py:154-155](), [livekit-agents/livekit/agents/llm/async_toolset.py:37-44](), [livekit-agents/livekit/agents/beta/tools/end_call.py:27-48]()

---

# Page: Session Events and State Management

# Session Events and State Management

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



## Purpose and Scope

This page documents the event-driven architecture of `AgentSession` and how to monitor and respond to state changes during voice interactions. It covers:

- Available event types and their payloads.
- User state tracking (`speaking`, `listening`, `away`).
- Agent state tracking (`initializing`, `idle`, `listening`, `thinking`, `speaking`).
- Session lifecycle events (close, conversation updates, metrics).
- Implementing custom event handlers and utilizing `RunContext`.

For information about the session's overall architecture and lifecycle, see [AgentSession and AgentActivity](2.2). For defining agent behavior and tools, see [Agent Class and Instructions](3.1) and [Function Tools](3.2).

Sources: [livekit-agents/livekit/agents/voice/agent_session.py:1-2363](), [livekit-agents/livekit/agents/voice/events.py:1-602]()

---

## Event System Architecture

`AgentSession` extends `rtc.EventEmitter` and emits typed events as the conversation progresses [livekit-agents/livekit/agents/voice/agent_session.py:211-211](). The framework uses an event-driven pattern where you subscribe to event types and provide callback functions.

### Event Types

All event types are defined as discriminated unions in `EventTypes` [livekit-agents/livekit/agents/voice/events.py:312-328]():

| Event Type | Class | Description |
| :--- | :--- | :--- |
| `user_state_changed` | `UserStateChangedEvent` | User transitioned between speaking/listening/away. |
| `agent_state_changed` | `AgentStateChangedEvent` | Agent transitioned between idle/thinking/speaking. |
| `user_input_transcribed` | `UserInputTranscribedEvent` | STT results (interim or final) are available. |
| `conversation_item_added` | `ConversationItemAddedEvent` | A message or handoff was added to `ChatContext`. |
| `agent_false_interruption` | `AgentFalseInterruptionEvent` | A brief noise was detected but filtered as not an interruption. |
| `function_tools_executed` | `FunctionToolsExecutedEvent` | One or more function tools finished running. |
| `speech_created` | `SpeechCreatedEvent` | A new `SpeechHandle` was generated for output. |
| `session_usage_updated` | `SessionUsageUpdatedEvent` | Token usage or model metrics were updated. |
| `user_turn_exceeded` | `UserTurnExceededEvent` | User turn limit (words or duration) was reached. |
| `error` | `ErrorEvent` | An unrecoverable error occurred in the pipeline. |
| `close` | `CloseEvent` | The session is shutting down. |
| `eot_prediction` | `EotPredictionEvent` | An end-of-turn prediction was made by the EOU model. |
| `user_transcription_timeout` | `UserTranscriptionTimeoutEvent` | User transcription timed out. |

### Event Subscription Pattern

Subscribe to events using the `@session.on()` decorator or the `session.on()` method:

```python
@session.on("user_state_changed")
def on_user_state_changed(ev: UserStateChangedEvent):
    # Handle user state changes
    pass

# Or using the method form:
session.on("user_state_changed", on_user_state_changed)
```

**Event Flow Diagram**

Title: "AgentSession Pipeline Event Flow"
```mermaid
graph TD
    AudioInput["RoomIO.AudioInput"] --> Recognition["AudioRecognition"]
    Recognition --> |"on_start_of_speech"| UserSpeaking["emit('user_state_changed')<br/>UserStateChangedEvent<br/>new_state='speaking'"]
    Recognition --> |"on_end_of_speech"| UserListening["emit('user_state_changed')<br/>UserStateChangedEvent<br/>new_state='listening'"]
    
    UserSpeaking --> Transcript["emit('user_input_transcribed')<br/>UserInputTranscribedEvent<br/>is_final=false/true"]
    Transcript --> TurnComplete["on_end_of_turn()<br/>_EndOfTurnInfo"]
    
    TurnComplete --> AgentThinking["_update_agent_state('thinking')<br/>emit('agent_state_changed')<br/>AgentStateChangedEvent"]
    AgentThinking --> LLMInference["perform_llm_inference()"]
    LLMInference --> ToolExec["perform_tool_executions()<br/>emit('function_tools_executed')<br/>FunctionToolsExecutedEvent"]
    
    ToolExec --> AgentSpeaking["_update_agent_state('speaking')<br/>emit('agent_state_changed')"]
    AgentSpeaking --> SpeechCreated["emit('speech_created')<br/>SpeechCreatedEvent<br/>speech_handle"]
    
    Inactivity["_user_away_timer"] --> UserAway["_update_user_state('away')<br/>emit('user_state_changed')"]
    
    Error["_on_error()"] --> ErrorEvent["emit('error')<br/>ErrorEvent"]
    Shutdown["JobContext.shutdown"] --> CloseEvent["emit('close')<br/>CloseEvent"]
```
Sources: [livekit-agents/livekit/agents/voice/agent_session.py:211-211](), [livekit-agents/livekit/agents/voice/audio_recognition.py:140-160](), [livekit-agents/livekit/agents/voice/events.py:312-328](), [livekit-agents/livekit/agents/voice/generation.py:149-174](), [livekit-agents/livekit/agents/voice/agent_activity.py:166-219]()

---

## User State Management

User state tracks the end user's speech activity and presence in the conversation.

### UserState Enum

Defined in [livekit-agents/livekit/agents/voice/events.py:64-66]():

| State | Description |
|-------|-------------|
| `speaking` | User is actively speaking (VAD detected speech or STT is receiving audio) |
| `listening` | User is silent but present (no speech detected) |
| `away` | User has been inactive beyond `user_away_timeout` threshold |

### State Transitions

The `UserState` transitions are managed by `_update_user_state()` in `AgentSession`.

Title: "UserState Lifecycle Transitions"
```mermaid
stateDiagram-v2
    [*] --> listening: "session.start()"
    
    listening --> speaking: "on_start_of_speech()<br/>_update_user_state('speaking')"
    speaking --> listening: "on_end_of_speech()<br/>_update_user_state('listening')"
    
    listening --> away: "_user_away_timer fires"
    away --> listening: "_clear_user_away_timer()"
    away --> speaking: "on_start_of_speech()"
```

### UserStateChangedEvent

Emitted when the user's state transitions. Defined in [livekit-agents/livekit/agents/voice/events.py:118-123]():

```python
class UserStateChangedEvent(BaseModel):
    type: Literal["user_state_changed"] = "user_state_changed"
    old_state: UserState
    new_state: UserState
    created_at: float = Field(default_factory=time.time)
```

### Away Detection

The away state is triggered when both user and agent are silent. Configure with the `user_away_timeout` parameter in `AgentSession` [livekit-agents/livekit/agents/voice/agent_session.py:194-194]().

Sources: [livekit-agents/livekit/agents/voice/events.py:64-66](), [livekit-agents/livekit/agents/voice/events.py:118-123](), [livekit-agents/livekit/agents/voice/agent_session.py:194-194]()

---

## Agent State Management

Agent state tracks what the agent is currently doing in the conversation flow.

### AgentState Enum

Defined in [livekit-agents/livekit/agents/voice/events.py:53-58]():

| State | Description |
|-------|-------------|
| `initializing` | Agent is starting up, loading models, connecting to services |
| `idle` | Agent is ready but not actively conversing |
| `listening` | Agent is waiting for user input |
| `thinking` | Agent is processing (LLM inference, tool execution) |
| `speaking` | Agent is generating and playing out speech |

### State Transitions

Title: "AgentState Pipeline Transitions"
```mermaid
stateDiagram-v2
    [*] --> initializing: "session.start()"
    
    initializing --> listening: "_update_agent_state('listening')"
    
    listening --> thinking: "_update_agent_state('thinking')"
    thinking --> speaking: "_update_agent_state('speaking')"
    speaking --> listening: "SpeechHandle.done"
    
    thinking --> thinking: "Tool execution"
    speaking --> thinking: "Tool calls after speech"
```

### AgentStateChangedEvent

Emitted when the agent's state transitions. Defined in [livekit-agents/livekit/agents/voice/events.py:125-130]():

```python
class AgentStateChangedEvent(BaseModel):
    type: Literal["agent_state_changed"] = "agent_state_changed"
    old_state: AgentState
    new_state: AgentState
    created_at: float = Field(default_factory=time.time)
```

Sources: [livekit-agents/livekit/agents/voice/events.py:53-58](), [livekit-agents/livekit/agents/voice/events.py:125-130](), [livekit-agents/livekit/agents/voice/agent_activity.py:166-200]()

---

## Conversation Events

### UserInputTranscribedEvent

Emitted when user speech is transcribed by STT. Defined in [livekit-agents/livekit/agents/voice/events.py:132-140]():

```python
class UserInputTranscribedEvent(BaseModel):
    type: Literal["user_input_transcribed"] = "user_input_transcribed"
    transcript: str
    is_final: bool
    speaker_id: str | None = None
    language: LanguageCode | None = None
    created_at: float = Field(default_factory=time.time)
    item_id: str | None = None
```

Interim transcripts (`is_final=False`) are emitted during speech via `on_interim_transcript()` [livekit-agents/livekit/agents/voice/audio_recognition.py:140-160](). Final transcripts (`is_final=True`) are emitted via `on_final_transcript()` when STT confirms end-of-utterance [livekit-agents/livekit/agents/voice/audio_recognition.py:140-160]().

### ConversationItemAddedEvent

Emitted when items are added to the conversation history. Defined in [livekit-agents/livekit/agents/voice/events.py:178-182]():

```python
class ConversationItemAddedEvent(BaseModel):
    type: Literal["conversation_item_added"] = "conversation_item_added"
    item: ChatMessage | AgentHandoff | Annotated[...]
    created_at: float = Field(default_factory=time.time)
```

### UserTurnExceededEvent

Emitted when a user turn exceeds configured limits (e.g., word count or duration). Defined in [livekit-agents/livekit/agents/voice/events.py:262-270]():

```python
class UserTurnExceededEvent(BaseModel):
    type: Literal["user_turn_exceeded"] = "user_turn_exceeded"
    reason: Literal["words_limit", "duration_limit"]
    value: int | float
    limit: int | float
```

### UserTranscriptionTimeoutEvent

Emitted when user transcription times out. Defined in [livekit-agents/livekit/agents/voice/events.py:272-276]():

```python
class UserTranscriptionTimeoutEvent(BaseModel):
    type: Literal["user_transcription_timeout"] = "user_transcription_timeout"
    created_at: float = Field(default_factory=time.time)
```

### EotPredictionEvent

Emitted when an end-of-turn prediction is made by the EOU model. Defined in [livekit-agents/livekit/agents/voice/events.py:278-289]():

```python
class EotPredictionEvent(BaseModel):
    type: Literal["eot_prediction"] = "eot_prediction"
    score: float
    threshold: float
    is_final: bool
    created_at: float = Field(default_factory=time.time)
```

Sources: [livekit-agents/livekit/agents/voice/events.py:132-289](), [livekit-agents/livekit/agents/voice/audio_recognition.py:140-160]()

---

## Function Tool Execution Events

### FunctionToolsExecutedEvent

Emitted after a batch of function tools finishes executing. Defined in [livekit-agents/livekit/agents/voice/events.py:184-222]():

```python
class FunctionToolsExecutedEvent(BaseModel):
    type: Literal["function_tools_executed"] = "function_tools_executed"
    function_calls: list[FunctionCall]
    function_call_outputs: list[FunctionCallOutput | None]
    created_at: float = Field(default_factory=time.time)
    
    def zipped(self) -> list[tuple[FunctionCall, FunctionCallOutput | None]]:
        """Return calls paired with outputs by list position."""
        return list(zip(self.function_calls, self.function_call_outputs, strict=False))
```

Sources: [livekit-agents/livekit/agents/voice/events.py:184-222](), [livekit-agents/livekit/agents/voice/generation.py:73-107]()

---

## Metrics and Usage Events

### SessionUsageUpdatedEvent

Emitted when session token usage or model metrics are updated. Defined in [livekit-agents/livekit/agents/voice/events.py:168-172]():

```python
class SessionUsageUpdatedEvent(BaseModel):
    type: Literal["session_usage_updated"] = "session_usage_updated"
    usage: AgentSessionUsage
    created_at: float = Field(default_factory=time.time)
```

### MetricsCollectedEvent

Emitted when granular metrics (VAD, STT, LLM, TTS) are collected [livekit-agents/livekit/agents/voice/events.py:158-166](). Per-turn latency metrics are available on `Metadata` which wraps metrics data [livekit-agents/livekit/agents/metrics/base.py:1-30]().

Sources: [livekit-agents/livekit/agents/voice/events.py:158-172](), [livekit-agents/livekit/agents/metrics/base.py:1-30]()

---

## Session Lifecycle Events

### CloseEvent and CloseReason

Emitted when the session is shutting down. Defined in [livekit-agents/livekit/agents/voice/events.py:291-307]():

```python
class CloseReason(str, Enum):
    ERROR = "error"
    JOB_SHUTDOWN = "job_shutdown"
    PARTICIPANT_DISCONNECTED = "participant_disconnected"
    USER_INITIATED = "user_initiated"
    TASK_COMPLETED = "task_completed"

class CloseEvent(BaseModel):
    type: Literal["close"] = "close"
    error: LLMError | STTError | TTSError | RealtimeModelError | None = None
    reason: CloseReason
    created_at: float = Field(default_factory=time.time)
```

Sources: [livekit-agents/livekit/agents/voice/events.py:291-307](), [livekit-agents/livekit/agents/voice/agent_session.py:54-60]()

---

## RunContext and Event Context

Function tools receive a `RunContext` object providing access to the session and current speech state. Defined in [livekit-agents/livekit/agents/voice/events.py:45-116]():

```python
class RunContext(Generic[Userdata_T]):
    @property
    def session(self) -> AgentSession[Userdata_T]:
        return self._session

    @property
    def speech_handle(self) -> SpeechHandle:
        return self._speech_handle

    @property
    def function_call(self) -> FunctionCall:
        return self._function_call

    def disallow_interruptions(self) -> None:
        """Disable interruptions for this FunctionCall."""
        self.speech_handle.allow_interruptions = False

    async def wait_for_playout(self) -> None:
        """Waits for the assistant's spoken response prior to running this tool."""
        await self.speech_handle._wait_for_generation(step_idx=self._initial_step_idx)

    @asynccontextmanager
    async def foreground(self) -> AsyncIterator[AgentActivity]:
        """Wait for idle, then hold the floor while interactive work runs."""
        await self._drain_pending_reply()
        async with self._session._wait_for_idle_and_hold(run_state=self._run_state) as activity:
            yield activity
```

Sources: [livekit-agents/livekit/agents/voice/events.py:45-167]()

---

## State and Event Relationship Diagram

Title: "Code Entity Space to State/Event Mapping"
```mermaid
graph TB
    subgraph UserStates["UserState (livekit.agents.voice.events.UserState)"]
        US_listening["UserState.listening"]
        US_speaking["UserState.speaking"]
        US_away["UserState.away"]
    end
    
    subgraph AgentStates["AgentState (livekit.agents.voice.events.AgentState)"]
        AS_initializing["AgentState.initializing"]
        AS_idle["AgentState.idle"]
        AS_listening["AgentState.listening"]
        AS_thinking["AgentState.thinking"]
        AS_speaking["AgentState.speaking"]
    end
    
    subgraph Events["EventTypes (livekit.agents.voice.events.EventTypes)"]
        E_user_state["UserStateChangedEvent"]
        E_agent_state["AgentStateChangedEvent"]
        E_transcript["UserInputTranscribedEvent"]
        E_item_added["ConversationItemAddedEvent"]
        E_tools["FunctionToolsExecutedEvent"]
        E_speech["SpeechCreatedEvent"]
        E_usage["SessionUsageUpdatedEvent"]
        E_turn_exceeded["UserTurnExceededEvent"]
        E_close["CloseEvent"]
        E_eot_prediction["EotPredictionEvent"]
        E_transcription_timeout["UserTranscriptionTimeoutEvent"]
    end
    
    AgentSession["livekit.agents.voice.agent_session.AgentSession"]
    AgentActivity["livekit.agents.voice.agent_activity.AgentActivity"]
    AudioRecognition["livekit.agents.voice.audio_recognition.AudioRecognition"]
    
    AgentSession -- "_update_user_state()" --> E_user_state
    AgentSession -- "_update_agent_state()" --> E_agent_state
    
    AudioRecognition -- "on_final_transcript()" --> E_transcript
    E_transcript -- "ChatContext.add_message()" --> E_item_added
    
    AgentActivity -- "perform_tool_executions()" --> E_tools
    AgentActivity -- "_schedule_speech()" --> E_speech
    
    AgentSession -- "aclose()" --> E_close
    
    AudioRecognition -- "on_eot_prediction()" --> E_eot_prediction
    AudioRecognition -- "on_transcription_timeout()" --> E_transcription_timeout
    
    AgentActivity -- "collect_metrics()" --> E_usage
```

Sources: [livekit-agents/livekit/agents/voice/events.py:52-66](), [livekit-agents/livekit/agents/voice/agent_session.py:211-211](), [livekit-agents/livekit/agents/voice/audio_recognition.py:140-160](), [livekit-agents/livekit/agents/voice/generation.py:73-107](), [livekit-agents/livekit/agents/voice/agent_activity.py:166-219]()

---

# Page: Custom Agent Nodes

# Custom Agent Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/voice_agents/basic_agent.py](examples/voice_agents/basic_agent.py)
- [livekit-agents/livekit/agents/__init__.py](livekit-agents/livekit/agents/__init__.py)
- [livekit-agents/livekit/agents/llm/__init__.py](livekit-agents/livekit/agents/llm/__init__.py)
- [livekit-agents/livekit/agents/llm/chat_context.py](livekit-agents/livekit/agents/llm/chat_context.py)
- [livekit-agents/livekit/agents/voice/__init__.py](livekit-agents/livekit/agents/voice/__init__.py)
- [livekit-agents/livekit/agents/voice/agent.py](livekit-agents/livekit/agents/voice/agent.py)
- [livekit-agents/livekit/agents/voice/agent_activity.py](livekit-agents/livekit/agents/voice/agent_activity.py)
- [livekit-agents/livekit/agents/voice/agent_session.py](livekit-agents/livekit/agents/voice/agent_session.py)
- [livekit-agents/livekit/agents/voice/events.py](livekit-agents/livekit/agents/voice/events.py)
- [livekit-agents/livekit/agents/voice/generation.py](livekit-agents/livekit/agents/voice/generation.py)
- [livekit-agents/livekit/agents/voice/transcription/__init__.py](livekit-agents/livekit/agents/voice/transcription/__init__.py)
- [livekit-agents/livekit/agents/voice/transcription/filters.py](livekit-agents/livekit/agents/voice/transcription/filters.py)
- [livekit-agents/livekit/agents/voice/transcription/text_transforms.py](livekit-agents/livekit/agents/voice/transcription/text_transforms.py)
- [tests/test_transcription_filter.py](tests/test_transcription_filter.py)

</details>



This page explains how to customize the voice processing pipeline by overriding agent nodes. Agent nodes are methods that define each stage of the voice interaction flow: speech recognition, LLM inference, transcription post-processing, and speech synthesis. By overriding these nodes, developers can inject custom logic, integrate alternative providers, or transform data at each pipeline stage.

For general agent configuration and instructions, see **3.1 Agent Class and Instructions**. For tool integration, see **3.2 Function Tools**. For events and state management, see **3.3 Session Events and State Management**.

## Pipeline Node Overview

The agent pipeline consists of customizable nodes that process voice interactions. Each node is a method on the `Agent` class defined in `livekit.agents.voice.agent` [livekit-agents/livekit/agents/voice/agent.py:47-72]() that can be overridden to customize behavior. These nodes are orchestrated by the `AgentActivity` runtime [livekit-agents/livekit/agents/voice/agent_activity.py:161-164]().

### Node Architecture Diagram

Title: "Voice Pipeline Node Architecture"
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserAudio["User Voice"]
        UserText["User Intent (Text)"]
        AgentText["Agent Response (Text)"]
        AgentAudio["Agent Voice"]
    end

    subgraph "Code Entity Space"
        STTNode["Agent.stt_node()"]
        LLMNode["Agent.llm_node()"]
        TTSNode["Agent.tts_node()"]
        TransNode["Agent.transcription_node()"]
        RTNode["Agent.realtime_audio_output_node()"]
    end

    UserAudio --> STTNode
    STTNode --> UserText
    UserText --> LLMNode
    LLMNode --> AgentText
    AgentText --> TTSNode
    TTSNode --> AgentAudio
    
    AgentText --> TransNode
    TransNode --> TranscriptOutput["Room Transcription"]
    
    RTModel["RealtimeModel Audio"] --> RTNode
    RTNode --> AgentAudio
```

**Pipeline Nodes**

| Node | Input | Output | Purpose |
|------|-------|--------|---------|
| `stt_node` | Audio frames | Speech events | Transcribe user audio to text [livekit-agents/livekit/agents/voice/agent.py:230-254]() |
| `llm_node` | Chat context + tools | Text chunks + function calls | Generate agent responses [livekit-agents/livekit/agents/voice/agent.py:256-288]() |
| `transcription_node` | Text/timed strings | Text/timed strings | Post-process transcription [livekit-agents/livekit/agents/voice/agent.py:290-313]() |
| `tts_node` | Text stream | Audio frames | Synthesize speech from text [livekit-agents/livekit/agents/voice/agent.py:315-340]() |
| `realtime_audio_output_node` | Audio frames | Audio frames | Process realtime LLM audio [livekit-agents/livekit/agents/voice/agent.py:342-359]() |

Sources: [livekit-agents/livekit/agents/voice/agent.py:230-359](), [livekit-agents/livekit/agents/voice/generation.py:149-173]()

## Node Signatures and Return Types

Each node has a specific signature and can return various types depending on the use case. Nodes are called by `AgentActivity` during the voice interaction pipeline [livekit-agents/livekit/agents/voice/agent_activity.py:161-164]().

### stt_node

```python
def stt_node(
    self, 
    audio: AsyncIterable[rtc.AudioFrame], 
    model_settings: ModelSettings
) -> (
    AsyncIterable[stt.SpeechEvent | str]
    | Coroutine[Any, Any, AsyncIterable[stt.SpeechEvent | str]]
    | Coroutine[Any, Any, None]
)
```

**Parameters:**
- `audio`: Stream of audio frames from the user.
- `model_settings`: Configuration including tool choice and other settings [livekit-agents/livekit/agents/voice/agent.py:42-45]().

**Returns:**
- `AsyncIterable[stt.SpeechEvent]`: Stream of speech events (interim/final transcripts).
- `AsyncIterable[str]`: Stream of transcript strings.
- `Coroutine[..., None]`: No output (suppresses STT).

The default implementation uses the agent's STT model, wrapping it with `stt.StreamAdapter` if streaming is not natively supported [livekit-agents/livekit/agents/voice/agent.py:372-381](). It is managed within a `_STTPipeline` [livekit-agents/livekit/agents/voice/agent_activity.py:176-177]().

Sources: [livekit-agents/livekit/agents/voice/agent.py:230-254](), [livekit-agents/livekit/agents/voice/agent.py:361-401](), [livekit-agents/livekit/agents/voice/agent_activity.py:176-177]()

### llm_node

```python
def llm_node(
    self,
    chat_ctx: llm.ChatContext,
    tools: list[llm.Tool],
    model_settings: ModelSettings,
) -> (
    AsyncIterable[llm.ChatChunk | str | FlushSentinel]
    | Coroutine[Any, Any, AsyncIterable[llm.ChatChunk | str | FlushSentinel]]
    | Coroutine[Any, Any, str]
    | Coroutine[Any, Any, llm.ChatChunk]
    | Coroutine[Any, Any, None]
)
```

**Parameters:**
- `chat_ctx`: Conversation history including messages and function calls [livekit-agents/livekit/agents/llm/chat_context.py:42-52]().
- `tools`: List of available function tools for the LLM.
- `model_settings`: Configuration including `tool_choice` [livekit-agents/livekit/agents/voice/agent.py:42-45]().

**Returns:**
- `AsyncIterable[llm.ChatChunk]`: Stream of chunks containing text deltas and tool calls.
- `AsyncIterable[str]`: Stream of plain text (simplified interface).
- `str`: Single response string (non-streaming).
- `FlushSentinel`: Special marker to flush TTS buffer mid-response [livekit-agents/livekit/agents/types.py:45]().
- `Coroutine[..., None]`: No output (suppresses response).

Sources: [livekit-agents/livekit/agents/voice/agent.py:256-288](), [livekit-agents/livekit/agents/voice/agent.py:404-425](), [livekit-agents/livekit/agents/voice/generation.py:149-173]()

### transcription_node

```python
def transcription_node(
    self, 
    text: AsyncIterable[str | TimedString], 
    model_settings: ModelSettings
) -> (
    AsyncIterable[str | TimedString]
    | Coroutine[Any, Any, AsyncIterable[str | TimedString]]
    | Coroutine[Any, Any, None]
)
```

**Parameters:**
- `text`: Stream of text or timed text segments.
- `model_settings`: Configuration settings.

**Returns:**
- `AsyncIterable[str | TimedString]`: Processed text stream.
- `Coroutine[..., None]`: No transcription output.

Sources: [livekit-agents/livekit/agents/voice/agent.py:290-313](), [livekit-agents/livekit/agents/voice/agent.py:464-469]()

### tts_node

```python
def tts_node(
    self, 
    text: AsyncIterable[str], 
    model_settings: ModelSettings
) -> (
    AsyncIterable[rtc.AudioFrame]
    | Coroutine[Any, Any, AsyncIterable[rtc.AudioFrame]]
    | Coroutine[Any, Any, None]
)
```

**Parameters:**
- `text`: Stream of text to synthesize.
- `model_settings`: Configuration settings.

**Returns:**
- `AsyncIterable[rtc.AudioFrame]`: Stream of synthesized audio frames.
- `Coroutine[..., None]`: No audio output.

Sources: [livekit-agents/livekit/agents/voice/agent.py:315-340](), [livekit-agents/livekit/agents/voice/agent.py:428-461]()

## Node Execution Flow

The following diagram illustrates the sequence of operations during turn execution, mapping component invocations in `AgentActivity` to pipeline functions, bridging natural language input to code entity execution paths.

### Turn Execution Diagram

Title: "Turn Execution Sequence"
```mermaid
sequenceDiagram
    participant User as "User Voice"
    participant AR as "AudioRecognition"
    participant STTN as "Agent.stt_node()"
    participant AA as "AgentActivity"
    participant LLMN as "Agent.llm_node()"
    participant TTSN as "Agent.tts_node()"
    participant TRN as "Agent.transcription_node()"
    participant Out as "Audio/Text Output"

    User->>AR: Audio Frames
    AR->>STTN: Stream audio
    STTN-->>AR: SpeechEvent (Text)
    AR->>AA: on_end_of_turn()
    AA->>LLMN: chat_ctx + tools
    
    par Response Paths
        LLMN-->>AA: Text stream
        AA->>TTSN: Forward text
        TTSN-->>Out: Audio frames
    and
        LLMN-->>AA: Text stream
        AA->>TRN: Forward text
        TRN-->>Out: Transcript
    and
        LLMN-->>AA: Function Calls
        AA->>AA: perform_tool_executions()
    end
```

Sources: [livekit-agents/livekit/agents/voice/agent_activity.py:211-219](), [livekit-agents/livekit/agents/voice/generation.py:149-173]()

## Default Node Implementations

The framework provides default implementations accessible via `Agent.default`.

### Default STT Node
The default `stt_node` handles both streaming and non-streaming STT providers. If a provider does not support streaming, it automatically wraps it with a `stt.StreamAdapter` [livekit-agents/livekit/agents/voice/agent.py:372-381](). It is managed within a `_STTPipeline` [livekit-agents/livekit/agents/voice/agent_activity.py:176-177]().

Sources: [livekit-agents/livekit/agents/voice/agent.py:361-401](), [livekit-agents/livekit/agents/voice/agent_activity.py:176-177]()

### Default LLM Node
The default `llm_node` calls the configured LLM with the provided `ChatContext` and `tools` [livekit-agents/livekit/agents/voice/agent.py:413-418](). It respects `model_settings.tool_choice` [livekit-agents/livekit/agents/voice/agent.py:410-411](). The actual execution is performed by `_llm_inference_task` [livekit-agents/livekit/agents/voice/generation.py:178-205]().

Sources: [livekit-agents/livekit/agents/voice/agent.py:404-425](), [livekit-agents/livekit/agents/voice/generation.py:178-205]()

### Default TTS Node
The default `tts_node` uses the agent's TTS model. For non-streaming providers, it uses a `tts.StreamAdapter` combined with a `SentenceTokenizer` to improve perceived latency [livekit-agents/livekit/agents/voice/agent.py:439-444](). The synthesis logic is wrapped in `perform_tts_inference` [livekit-agents/livekit/agents/voice/generation.py:95]().

Sources: [livekit-agents/livekit/agents/voice/agent.py:428-461](), [livekit-agents/livekit/agents/voice/generation.py:95]()

## Customization Patterns

### Text Transforms and Transcription Filters
The pipeline supports built-in and custom text transforms. The `AgentSession` can be initialized with `tts_text_transforms`, which include presets like `filter_emoji` and `filter_markdown` [examples/voice_agents/basic_agent.py:100-104](). These are applied via `_apply_text_transforms` during response generation [livekit-agents/livekit/agents/voice/generation.py:39]().

| Filter | Functionality |
|--------|---------------|
| `filter_emoji` | Removes emoji characters from the text stream [livekit-agents/livekit/agents/voice/transcription/filters.py:170]() |
| `filter_markdown` | Strips markdown formatting (bold, italics, etc.) while preserving content [livekit-agents/livekit/agents/voice/transcription/filters.py:100]() |
| `replace` | Performs regex or string replacement on the stream [livekit-agents/livekit/agents/voice/transcription/text_transforms.py:4]() |

Sources: [livekit-agents/livekit/agents/voice/transcription/filters.py:100](), [livekit-agents/livekit/agents/voice/transcription/filters.py:170](), [livekit-agents/livekit/agents/voice/transcription/text_transforms.py:4](), [examples/voice_agents/basic_agent.py:100-104]()

### Overriding in Agent Subclass
Developers can override specific nodes while delegating to the default implementation for others.

```python
class MyAgent(Agent):
    async def llm_node(self, chat_ctx, tools, model_settings):
        # Pre-processing: Add custom system message
        chat_ctx.add_message(role="system", content="Be extremely concise.")
        
        # Delegate to default implementation
        return await Agent.default.llm_node(self, chat_ctx, tools, model_settings)
```

Sources: [livekit-agents/livekit/agents/voice/agent.py:47-72](), [livekit-agents/livekit/agents/voice/agent.py:404-425]()

### Suppressing Output
To disable a specific part of the pipeline (e.g., an agent that transcribes but does not speak), return `None`.

```python
class SilentAgent(Agent):
    async def tts_node(self, text, model_settings):
        return None # No audio will be generated
```

Sources: [livekit-agents/livekit/agents/voice/agent.py:315-340]()

### Processing Audio/Text Streams
Nodes can perform mid-stream transformations, such as profanity filtering or translation.

```python
class FilteringAgent(Agent):
    async def transcription_node(self, text, model_settings):
        async for delta in text:
            if isinstance(delta, str):
                yield delta.replace("badword", "***")
            else:
                yield delta
```

Sources: [livekit-agents/livekit/agents/voice/agent.py:290-313](), [livekit-agents/livekit/agents/voice/generation.py:39]()

## Integration with AgentActivity

`AgentActivity` (the runtime orchestrator) manages the lifecycle of these nodes [livekit-agents/livekit/agents/voice/agent_activity.py:161-164](). It uses helper functions in `generation.py` to invoke them:

1. `perform_llm_inference()`: Invokes `llm_node` and returns a task and data channels [livekit-agents/livekit/agents/voice/generation.py:149-173]().
2. `perform_tts_inference()`: Invokes `tts_node` to convert text streams to audio [livekit-agents/livekit/agents/voice/generation.py:95]().
3. `perform_text_forwarding()`: Invokes `transcription_node` for final output formatting [livekit-agents/livekit/agents/voice/generation.py:93]().

Sources: [livekit-agents/livekit/agents/voice/agent_activity.py:161-164](), [livekit-agents/livekit/agents/voice/generation.py:93](), [livekit-agents/livekit/agents/voice/generation.py:95](), [livekit-agents/livekit/agents/voice/generation.py:149-173]()

## Best Practices

1.  **Use Connection Options**: When calling provider APIs inside custom nodes, use `session.stt_conn_options` (or equivalent for LLM/TTS) to respect global settings [livekit-agents/livekit/agents/voice/agent_session.py:171-174]().
2.  **Respect FlushSentinels**: When implementing custom `llm_node` streaming, ensure `FlushSentinel` objects are passed through to allow the TTS engine to synthesize audio early [livekit-agents/livekit/agents/types.py:45]().
3.  **Handle Async Iterables**: Always use `async for` to consume input streams and ensure `aclose()` is called if the node implementation supports it [livekit-agents/livekit/agents/voice/generation.py:48-49]().

Sources: [livekit-agents/livekit/agents/voice/agent.py:230-482](), [livekit-agents/livekit/agents/voice/agent_session.py:171-174](), [livekit-agents/livekit/agents/voice/generation.py:48-49](), [livekit-agents/livekit/agents/voice/generation.py:149-173](), [livekit-agents/livekit/agents/types.py:45]()

---

# Page: Background Audio, IVR, and AMD

# Background Audio, IVR, and AMD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/telephony/README.md](examples/telephony/README.md)
- [examples/telephony/amd.py](examples/telephony/amd.py)
- [examples/telephony/bank-ivr/README.md](examples/telephony/bank-ivr/README.md)
- [examples/telephony/bank-ivr/__snapshots__/format_transactions.snap](examples/telephony/bank-ivr/__snapshots__/format_transactions.snap)
- [examples/telephony/bank-ivr/data.json](examples/telephony/bank-ivr/data.json)
- [examples/telephony/bank-ivr/dial_bank_agent.py](examples/telephony/bank-ivr/dial_bank_agent.py)
- [examples/telephony/bank-ivr/ivr_system_agent.py](examples/telephony/bank-ivr/ivr_system_agent.py)
- [examples/telephony/bank-ivr/mock_bank_service.py](examples/telephony/bank-ivr/mock_bank_service.py)
- [examples/telephony/bank-ivr/test_mock_bank_service.py](examples/telephony/bank-ivr/test_mock_bank_service.py)
- [examples/telephony/basic_dtmf_agent.py](examples/telephony/basic_dtmf_agent.py)
- [livekit-agents/livekit/agents/beta/workflows/dtmf_inputs.py](livekit-agents/livekit/agents/beta/workflows/dtmf_inputs.py)
- [livekit-agents/livekit/agents/ipc/mock_room.py](livekit-agents/livekit/agents/ipc/mock_room.py)
- [livekit-agents/livekit/agents/resources/__init__.py](livekit-agents/livekit/agents/resources/__init__.py)
- [livekit-agents/livekit/agents/utils/__init__.py](livekit-agents/livekit/agents/utils/__init__.py)
- [livekit-agents/livekit/agents/utils/participant.py](livekit-agents/livekit/agents/utils/participant.py)
- [livekit-agents/livekit/agents/voice/amd/__init__.py](livekit-agents/livekit/agents/voice/amd/__init__.py)
- [livekit-agents/livekit/agents/voice/amd/classifier.py](livekit-agents/livekit/agents/voice/amd/classifier.py)
- [livekit-agents/livekit/agents/voice/amd/detector.py](livekit-agents/livekit/agents/voice/amd/detector.py)
- [livekit-agents/livekit/agents/voice/background_audio.py](livekit-agents/livekit/agents/voice/background_audio.py)
- [tests/test_amd_classifier.py](tests/test_amd_classifier.py)
- [tests/test_amd_detector.py](tests/test_amd_detector.py)

</details>



The LiveKit Agents framework provides specialized systems for managing non-speech audio, structured telephony workflows, and outbound call classification. This includes the `BackgroundAudioPlayer` for ambient sounds and hold music, telephony and DTMF workflows via beta tasks and utilities, and **Answering Machine Detection (AMD)** for classifying outbound call recipients.

Sources: [livekit-agents/livekit/agents/voice/background_audio.py:134-175](), [livekit-agents/livekit/agents/voice/amd/detector.py:91-120](), [livekit-agents/livekit/agents/beta/workflows/dtmf_inputs.py:32-37]()

---

## Background Audio System

The `BackgroundAudioPlayer` manages a dedicated audio track for an agent to play ambient sounds, hold music, or "thinking" fillers. It creates an `rtc.AudioSource` and `rtc.AudioMixer` to publish a continuous stream to the LiveKit room [livekit-agents/livekit/agents/voice/background_audio.py:171-175]().

### Audio Sources and Configuration
The system supports three types of `AudioSource` [livekit-agents/livekit/agents/voice/background_audio.py:43]():
1. **Built-in Clips**: Pre-defined OGG files included in package resources (`BuiltinAudioClip`) [livekit-agents/livekit/agents/voice/background_audio.py:29-36]().
2. **File Paths**: Strings pointing to local audio files, which are looped automatically [livekit-agents/livekit/agents/voice/background_audio.py:158-159]().
3. **Iterators**: `AsyncIterator[rtc.AudioFrame]` for dynamic or streaming audio [livekit-agents/livekit/agents/voice/background_audio.py:43]().

The `AudioConfig` class defines playback parameters including `volume`, `probability`, and equal-power fade envelopes (`fade_in`, `fade_out`) [livekit-agents/livekit/agents/voice/background_audio.py:104-124](). When multiple configs are supplied, the player weights them by probability [livekit-agents/livekit/agents/voice/background_audio.py:148-156]().

### Built-in Resources
The `BuiltinAudioClip` enum provides access to several standard ambient sounds stored in `livekit.agents.resources` [livekit-agents/livekit/agents/voice/background_audio.py:29-41]():

| Clip Name | Resource File | Description |
| :--- | :--- | :--- |
| `CITY_AMBIENCE` | `city-ambience.ogg` | Urban background noise |
| `FOREST_AMBIENCE` | `forest-ambience.ogg` | Nature environment sounds |
| `OFFICE_AMBIENCE` | `office-ambience.ogg` | Quiet office background |
| `CROWDED_ROOM` | `crowded-room.ogg` | Room chatter and ambient noise |
| `KEYBOARD_TYPING` | `keyboard-typing.ogg` | Mechanical keyboard clicking |
| `KEYBOARD_TYPING2` | `keyboard-typing2.ogg` | Alternative typing sounds |
| `HOLD_MUSIC` | `hold_music.ogg` | Telephony hold music |

Sources: [livekit-agents/livekit/agents/voice/background_audio.py:29-41](), [livekit-agents/livekit/agents/voice/background_audio.py:168-170]()

### Thinking and Ambient States
The player supports automatic state-driven playback:
* **Ambient Sound**: Plays continuously in the background during the session [livekit-agents/livekit/agents/voice/background_audio.py:158-159]().
* **Thinking Sound**: Automatically fades in when the associated agent enters a thinking state and fades out when it starts speaking [livekit-agents/livekit/agents/voice/background_audio.py:162-163]().

#### Diagram: Background Audio Architecture

```mermaid
graph TD
    subgraph "Natural_Language_User_Space"
        UserReq["User requests thinking or ambient sound"]
    end

    subgraph "Code_Entity_Space"
        BAP["BackgroundAudioPlayer"]
        AC["AudioConfig"]
        Mixer["rtc.AudioMixer"]
        Source["rtc.AudioSource"]
        Pub["rtc.LocalTrackPublication"]
        BAC["BuiltinAudioClip"]
        
        BAP -->|"manages"| AC
        BAP -->|"feeds"| Mixer
        Mixer -->|"outputs to"| Source
        Source -->|"publishes via"| Pub
        AC -->|"uses"| BAC
    end

    UserReq --> BAP
    BAP -->|"on_agent_state_changed()"| Mixer
```
Sources: [livekit-agents/livekit/agents/voice/background_audio.py:134-175](), [livekit-agents/livekit/agents/voice/background_audio.py:29-36]()

---

## IVR and Beta Telephony Utilities

Interactive Voice Response (IVR) capabilities handle automated phone trees and DTMF tone processing via beta tasks and helper tools.

### Beta Workflow Tasks
* **GetDtmfTask**: A specialized `AgentTask` subclass for collecting numeric digit inputs via telephony DTMF events or direct user speech [livekit-agents/livekit/agents/beta/workflows/dtmf_inputs.py:32-37](). It supports configurable digit counts (`num_digits`), per-digit timeouts (`dtmf_input_timeout`), stop events (`dtmf_stop_event`), and confirmation workflows (`ask_for_confirmation`) [livekit-agents/livekit/agents/beta/workflows/dtmf_inputs.py:38-56]().

### Telephony Tools
* **EndCallTool**: Allows agents to gracefully terminate a call session and release worker resources.
* **SendDtmfTool**: Enables agents to transmit DTMF tones to external systems or downstream IVR menus.

Sources: [livekit-agents/livekit/agents/beta/workflows/dtmf_inputs.py:32-98]()

---

## Answering Machine Detection (AMD)

The `AMD` system classifies outbound calls to determine whether a human answered or if a voicemail / IVR system intercepted the call [livekit-agents/livekit/agents/voice/amd/detector.py:91-94](). It listens to the greeting transcript and passes it to an LLM for categorization [livekit-agents/livekit/agents/voice/amd/classifier.py:28-86]().

### Classification Categories
The `AMDCategory` enum defines the following classification results [livekit-agents/livekit/agents/voice/amd/classifier.py:28-33]():
* `human`: A real person answered (e.g., "Hello?").
* `machine-ivr`: An IVR menu or automated prompt was detected (e.g., "Press 1 to continue").
* `machine-vm`: A voicemail greeting where leaving a message is possible.
* `machine-unavailable`: The mailbox is full or unavailable; leaving a message is impossible.
* `uncertain`: The greeting transcript is ambiguous.

### Execution Pattern
AMD should be instantiated via an async context manager before creating the SIP participant so that initial call audio is captured from the start [livekit-agents/livekit/agents/voice/amd/detector.py:115-120]().

```python
async with AMD(session, llm="openai/gpt-4.1-mini") as detector:
    await ctx.api.sip.create_sip_participant(...)
    result = await detector.execute()
```

For SIP participants, audio and transcript processing are deferred until `sip.callStatus == "active"` (`_SIP_CALL_STATUS_ACTIVE`) to ignore pre-answer ringback tones or early media [livekit-agents/livekit/agents/voice/amd/detector.py:65-66](), [livekit-agents/livekit/agents/voice/amd/detector.py:110-113]().

#### Diagram: AMD Classification Flow

```mermaid
graph TD
    subgraph "Natural_Language_User_Space"
        Greeting["'Hello, please leave a message after the tone'"]
    end

    subgraph "Code_Entity_Space"
        AMD["AMD"]
        Classifier["_AMDClassifier"]
        LLM["LLM"]
        AMDResult["AMDPredictionEvent"]
        AgentSession["AgentSession"]
        Category["AMDCategory"]

        AMD -->|"wraps"| Classifier
        Classifier -->|"sends transcript to"| LLM
        LLM -->|"returns"| Category
        Classifier -->|"emits"| AMDResult
        AMD -->|"manages"| AgentSession
    end

    Greeting --> Classifier
    AMDResult -->|"triggers interrupt in"| AgentSession
```
Sources: [livekit-agents/livekit/agents/voice/amd/detector.py:91-164](), [livekit-agents/livekit/agents/voice/amd/classifier.py:28-56]()

---

## Audio Processing Utilities

Low-level audio utilities support the background audio and streaming pipelines:

* **AudioByteStream**: Buffers and chunks raw audio byte streams into fixed-size `rtc.AudioFrame` objects. It includes a progressive mode (`progressive=True`) starting with 20ms frames to minimize time-to-first-audio.
* **_WavInlineDecoder**: An incremental state machine for parsing WAV audio chunks on the event loop without blocking background threads.

Sources: [livekit-agents/livekit/agents/utils/audio.py:63-108](), [livekit-agents/livekit/agents/utils/codecs/decoder.py:145-162]()

---

## Class and Function Reference Summary

| Class / Function | Role | Location |
| :--- | :--- | :--- |
| `BackgroundAudioPlayer` | Manages ambient sound and thinking audio tracks via a mixer | [livekit-agents/livekit/agents/voice/background_audio.py:134]() |
| `AudioConfig` | Defines volume, probability, and fade settings for audio clips | [livekit-agents/livekit/agents/voice/background_audio.py:104]() |
| `BuiltinAudioClip` | Enum of packaged OGG audio resources | [livekit-agents/livekit/agents/voice/background_audio.py:29]() |
| `AMD` | Orchestrates outbound answering machine detection | [livekit-agents/livekit/agents/voice/amd/detector.py:91]() |
| `_AMDClassifier` | State machine handling silence timers and LLM classification | [livekit-agents/livekit/agents/voice/amd/classifier.py:105]() |
| `AMDCategory` | Enum for classification types (`human`, `machine-vm`, etc.) | [livekit-agents/livekit/agents/voice/amd/classifier.py:28]() |
| `GetDtmfTask` | Telephony task for collecting DTMF digit sequences | [livekit-agents/livekit/agents/beta/workflows/dtmf_inputs.py:32]() |
| `AudioByteStream` | Chunks raw byte streams into fixed or progressive audio frames | [livekit-agents/livekit/agents/utils/audio.py:63]() |
| `_WavInlineDecoder` | Incremental event-loop WAV parser | [livekit-agents/livekit/agents/utils/codecs/decoder.py:145]() |

Sources: [livekit-agents/livekit/agents/voice/background_audio.py:29-134](), [livekit-agents/livekit/agents/voice/amd/detector.py:91](), [livekit-agents/livekit/agents/voice/amd/classifier.py:28-105](), [livekit-agents/livekit/agents/beta/workflows/dtmf_inputs.py:32](), [livekit-agents/livekit/agents/utils/audio.py:63](), [livekit-agents/livekit/agents/utils/codecs/decoder.py:145]()

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-examples.yml](.github/workflows/deploy-examples.yml)
- [examples/avatar/Dockerfile](examples/avatar/Dockerfile)
- [examples/frontdesk/Dockerfile](examples/frontdesk/Dockerfile)
- [examples/frontdesk/README.md](examples/frontdesk/README.md)
- [examples/frontdesk/calendar_api.py](examples/frontdesk/calendar_api.py)
- [examples/frontdesk/scenarios.yaml](examples/frontdesk/scenarios.yaml)
- [examples/frontdesk/simulation.py](examples/frontdesk/simulation.py)
- [examples/frontdesk/test_agent.py](examples/frontdesk/test_agent.py)
- [examples/healthcare/Dockerfile](examples/healthcare/Dockerfile)
- [examples/inference/Dockerfile](examples/inference/Dockerfile)
- [examples/inference/README.md](examples/inference/README.md)
- [examples/other/README.md](examples/other/README.md)
- [examples/primitives/README.md](examples/primitives/README.md)
- [examples/survey/Dockerfile](examples/survey/Dockerfile)
- [examples/survey/README.md](examples/survey/README.md)
- [examples/voice_agents/basic_agent.py](examples/voice_agents/basic_agent.py)
- [livekit-agents/livekit/agents/tokenize/blingfire.py](livekit-agents/livekit/agents/tokenize/blingfire.py)
- [livekit-agents/livekit/agents/voice/transcription/__init__.py](livekit-agents/livekit/agents/voice/transcription/__init__.py)
- [livekit-agents/livekit/agents/voice/transcription/filters.py](livekit-agents/livekit/agents/voice/transcription/filters.py)
- [livekit-agents/livekit/agents/voice/transcription/text_transforms.py](livekit-agents/livekit/agents/voice/transcription/text_transforms.py)
- [tests/test_transcription_filter.py](tests/test_transcription_filter.py)

</details>



This page provides a technical tour of the reference applications located within the `examples/` directory of the LiveKit Agents monorepo. These examples serve as end-to-end templates demonstrating advanced patterns including telephony DTMF collection, multi-persona avatar switching, calendar scheduling with simulation evaluations, LLM/STT/TTS inference routing, and production containerization.

---

## 1. Overview and Architectural Layout

The `examples/` directory contains production-shaped implementations covering voice agents (`voice_agents/`), food ordering (`drive_thru/`), customer service (`frontdesk/`, `hotel_receptionist/`, `healthcare/`), automated IVR systems (`telephony/bank-ivr`), multimodal avatar experiences (`avatar/`), knowledge retrieval (`homepage/`), and primitive building blocks (`primitives/`) `[examples/voice_agents/basic_agent.py:1-140]()`. Each example functions as a standalone application featuring its own `pyproject.toml`, entry point script (`agent.py`), and containerization configuration `[examples/frontdesk/Dockerfile:1-52]()`.

The following diagram bridges the natural language conceptual space to the concrete Python classes and functions executed within the runtime environment:

```mermaid
graph TD
    subgraph "Natural Language Space"
    NL1["User Customer Service Request"]
    NL2["Voice & Video Stream Interaction"]
    NL3["Telephony DTMF Tone Input"]
    end

    subgraph "Code Entity Space"
    A["AgentServer\n(livekit.agents.AgentServer)"]
    B["JobContext\n(livekit.agents.JobContext)"]
    C["AgentSession\n(livekit.agents.AgentSession)"]
    D["MyAgent / FrontDeskAgent\n(livekit.agents.Agent)"]
    E["inference.LLM / inference.STT\n(livekit.agents.inference)"]
    end

    NL1 --> A
    NL2 --> B
    NL3 --> C
    A --> B
    B --> C
    C --> D
    D --> E

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: `[examples/voice_agents/basic_agent.py:30-65]`, `[examples/voice_agents/basic_agent.py:71-137]`

---

## 2. Front Desk and Calendar Booking (`examples/frontdesk/`)

The front desk example (`examples/frontdesk/`) demonstrates a customer service agent capable of checking calendar availability, booking appointments, validating inputs using `ToolError`, and verifying correctness using simulation frameworks and LLM judges `[examples/frontdesk/README.md:1-64]()`.

### Calendar and Booking Mechanics
The agent interacts with a `Calendar` protocol implementation (`FakeCalendar` for simulation/local testing or `CalComCalendar` for production integration). Slots are managed via `AvailableSlot` and `BookedAppointment` classes `[examples/frontdesk/calendar_api.py:23-62]()`.

```mermaid
sequenceDiagram
    participant U as "User Session"
    participant A as "FrontDeskAgent"
    participant C as "FakeCalendar"
    
    U->>A: "I'd like to book a slot tomorrow at 2 PM"
    A->>C: list_available_slots(start_time, end_time)
    C-->>A: [AvailableSlot(start_time=14:00, unique_hash="ST_abc123")]
    A->>U: "I found a slot at 2:00 PM. May I have your email?"
    U->>A: "user@example.com"
    A->>C: schedule_appointment(start_time=14:00, attendee_email="user@example.com")
    alt Slot Available
        C-->>A: Success
        A->>U: "Your appointment is successfully booked!"
    else Slot Unavailable
        C-->>A: SlotUnavailableError
        A->>U: "Apologies, that slot was just taken. Let's pick another."
    end
```

Sources: `[examples/frontdesk/calendar_api.py:23-128]`, `[examples/frontdesk/README.md:1-64]()`

---

## 3. Multimodal Talking-Head Avatars (`examples/avatar/`)

The avatar example (`examples/avatar/agent.py`) implements a voice agent paired with an animated conversational avatar powered by LemonSlice. It supports 9 distinct personas (`personas.py`), real-time persona swapping via RPC, and hero motion controls (`actions.py`) `[examples/avatar/Dockerfile:1-52]()`.

### Inference vs BYOK Avatar Deployment
Agents can instantiate avatars either through direct Bring-Your-Own-Key plugins (`lemonslice`) or via LiveKit Cloud Inference (`inference.AvatarSession`), which routes sessions through the LiveKit agent gateway `[examples/avatar/Dockerfile:1-52]()`.

```mermaid
graph LR
    subgraph "Natural Language Space"
    NL["Avatar Persona Dialogue & Motion"]
    end

    subgraph "Code Entity Space"
    RS["AgentSession\n(livekit.agents.AgentSession)"]
    AS["AvatarSession\n(livekit.agents.inference.AvatarSession)"]
    LS["LemonSliceOptions\n(livekit.agents.inference.avatar)"]
    end

    NL --> RS
    RS --> AS
    AS --> LS
    LS -->|"Gateway Routing"| GW["LiveKit Cloud Inference Gateway"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: `[examples/avatar/Dockerfile:1-53]`

---

## 4. Production Web Agents: Homepage Assistant (`examples/homepage/`)

The homepage example (`examples/homepage/agent.py`) demonstrates a production-grade web assistant integrated with LiveKit Inference models (`google/gemma-4-31b-it`, `deepgram/nova-3`, `fishaudio/s2.1-pro`) `[examples/voice_agents/basic_agent.py:80-86]()`.

### Pipeline Customization and Filters
The `homepage_agent` configures text transformation filters, audio enhancement, and away-check behaviors before starting the session `[examples/voice_agents/basic_agent.py:100-112]()`:

```python
    session = AgentSession(
        # Speech-to-text (STT) is your agent's ears, turning the user's speech into text that the LLM can understand
        # See all available models at https://docs.livekit.io/agents/models/stt/
        stt=inference.STT("deepgram/nova-3", language="multi"),
        # A Large Language Model (LLM) is your agent's brain, processing user input and generating a response
        # See all available models at https://docs.livekit.io/agents/models/llm/
        llm=inference.LLM("openai/gpt-4.1-mini"),
        # Text-to-speech (TTS) is your agent's voice, turning the LLM's text into speech that the user can hear
        # See all available models as well as voice selections at https://docs.livekit.io/agents/models/tts/
        tts=inference.TTS("cartesia/sonic-3", voice="9626c31c-bec5-4cca-baa8-f8ba9e84c8bc"),
        turn_handling=TurnHandlingOptions(
            interruption={
                # sometimes background noise could interrupt the agent session, these are considered false positive interruptions
                # when it's detected, you may resume the agent's speech
                "resume_false_interruption": True,
                "false_interruption_timeout": 1.0,
            },
            # allow the LLM to generate a response while waiting for the end of turn
            # See more at https://docs.livekit.io/agents/build/audio/#preemptive-generation
            preemptive_generation={"enabled": True, "max_retries": 3},
        ),
        # blocks interruptions for a few seconds after the agent starts speaking to allow client to calibrate AEC
        aec_warmup_duration=3.0,
        tts_text_transforms=[
            "filter_emoji",
            "filter_markdown",
            text_transforms.replace({"LiveKit": "<<ˈ|l|aɪ|v|k|ɪ|t>>"}),
        ],
        # automatically detect keyterms and apply them to the STT per user turn
        stt_context_options={
            "keyterms": ["LiveKit"],
            "keyterm_detection": {
                "enabled": True,
                "turn_interval": 1,  # increase to reduce LLM API calls
            },
        },
    )
```

The `tts_text_transforms` list includes `filter_emoji`, `filter_markdown`, and a custom `text_transforms.replace` function `[examples/voice_agents/basic_agent.py:100-104]()`. The `filter_markdown` function removes markdown syntax from text streams `[livekit-agents/livekit/agents/voice/transcription/filters.py:100-142]()`, while `filter_emoji` removes emojis. The `replace` function allows for custom word substitutions, such as phonetic spellings for brand names `[livekit-agents/livekit/agents/voice/transcription/text_transforms.py:65-125]()`.

Sources: `[examples/voice_agents/basic_agent.py:80-112]`, `[livekit-agents/livekit/agents/voice/transcription/filters.py:100-142]`, `[livekit-agents/livekit/agents/voice/transcription/text_transforms.py:65-125]`

---

## 5. Telephony and DTMF Workflows (`examples/telephony/`)

Telephony applications such as `basic_dtmf_agent.py` and the `bank-ivr` suite utilize `GetDtmfTask` to collect dual-tone multi-frequency (DTMF) tones or spoken digits from callers over telephony integrations like SIP trunks.

### DTMF Input Collection Flow

```mermaid
sequenceDiagram
    participant Caller as "SIP Caller"
    participant Task as "GetDtmfTask"
    participant Session as "AgentSession"
    
    Caller->>Task: Press digits / Speak digits
    Task->>Task: Append to _curr_dtmf_inputs
    alt Stop Event or Timeout Reached
        Task->>Session: interrupt()
        Task->>Task: Verify digit count (num_digits)
        alt Confirmation Required
            Task->>Session: generate_reply(instructions="Confirm digits...")
            Caller->>Task: Confirm verbally or via DTMF
            Task->>Task: confirm_inputs() tool called
        else Direct Record
            Task->>Task: record_inputs() tool called
        end
        Task-->>Session: Complete GetDtmfResult(user_input)
    end
```

Sources: `[livekit-agents/livekit/agents/tokenize/blingfire.py:1-121]()`

---

## 6. Additional Reference Applications Suite

The `examples/` directory includes several other domain-specific reference implementations:
* **`healthcare`**: Demonstrates medical intake workflows, patient verification, and strict context guardrails `[.github/workflows/deploy-examples.yml:25-25]()`.
* **`drive_thru`**: Implements ordering systems with background noise mixing (`bg_noise.mp3`) and transactional state management `[.github/workflows/deploy-examples.yml:25-25]()`.
* **`hotel_receptionist`**: Showcases concierge services, room booking, and facility lookup `[.github/workflows/deploy-examples.yml:25-25]()`.
* **`survey`**: Automated outbound/inbound survey collection with structured data extraction `[.github/workflows/deploy-examples.yml:25-25]()`.
* **`warm-transfer`**: Demonstrates multi-agent handoffs and warm call transfers between human agents and bots.
* **`inference`**: Minimal examples highlighting direct integration with the LiveKit Cloud Inference Gateway `[examples/inference/Dockerfile:1-52]()`.
* **`primitives`**: Low-level demonstrations of isolated components like VAD, STT streaming, and custom TTS nodes.
* **`expressive_agent`**: Companion agent running Expressive Mode where pacing, emotion, and non-verbal delivery adapt to dialogue context `[.github/workflows/deploy-examples.yml:25-25]()`.

Sources: `[.github/workflows/deploy-examples.yml:22-26]`, `[examples/inference/Dockerfile:1-53]`

---

## 7. Containerization, Packaging, and Deployment

Every example under `examples/` relies on a standardized, byte-identical `Dockerfile` combined with `uv` for lightning-fast Python dependency management `[examples/survey/Dockerfile:1-52]()`.

### Deployment Pipeline
1. **Repository Synchronization**: The CI workflow (`deploy-examples.yml`) checks out code with Git LFS enabled to ensure audio assets and model binaries are preserved `[.github/workflows/deploy-examples.yml:27-37]()`.
2. **Dependency Pinning**: `pin_example_to_ref.py` binds in-repo `livekit-*` packages to the target commit SHA `[.github/workflows/deploy-examples.yml:76-90]()`.
3. **Model Pre-caching**: The Docker build runs `python -m livekit.agents download-files` to pre-download Silero VAD and turn-detector model weights into the container image `[examples/survey/Dockerfile:46-49]()`.
4. **Agent Deployment**: Deployed using the LiveKit CLI command `lk agent deploy` `[.github/workflows/deploy-examples.yml:119-126]()`.

```mermaid
graph TD
    GH["GitHub Actions Workflow\n(deploy-examples.yml)"] --> LFS["Checkout with Git LFS"]
    LFS --> TOML["Regenerate livekit.toml"]
    TOML --> PIN["Pin Dependencies to Commit SHA"]
    PIN --> DOCKER["Build Docker Container\n(Dockerfile)"]
    DOCKER --> CACHE["Download Model Weights\n(download-files)"]
    CACHE --> LK["Deploy via LiveKit CLI\n(lk agent deploy)"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: `[.github/workflows/deploy-examples.yml:1-127]`, `[examples/survey/Dockerfile:1-52]()`

---

# Page: Room I/O System

# Room I/O System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/telemetry/rpc.py](livekit-agents/livekit/agents/telemetry/rpc.py)
- [livekit-agents/livekit/agents/types.py](livekit-agents/livekit/agents/types.py)
- [livekit-agents/livekit/agents/utils/audio.py](livekit-agents/livekit/agents/utils/audio.py)
- [livekit-agents/livekit/agents/voice/io.py](livekit-agents/livekit/agents/voice/io.py)
- [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py](livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py)
- [livekit-agents/livekit/agents/voice/room_io/_input.py](livekit-agents/livekit/agents/voice/room_io/_input.py)
- [livekit-agents/livekit/agents/voice/room_io/_output.py](livekit-agents/livekit/agents/voice/room_io/_output.py)
- [livekit-agents/livekit/agents/voice/room_io/room_io.py](livekit-agents/livekit/agents/voice/room_io/room_io.py)
- [livekit-agents/livekit/agents/voice/room_io/types.py](livekit-agents/livekit/agents/voice/room_io/types.py)
- [livekit-agents/livekit/agents/voice/transcription/synchronizer.py](livekit-agents/livekit/agents/voice/transcription/synchronizer.py)
- [tests/test_audio_sink_proxy.py](tests/test_audio_sink_proxy.py)
- [tests/test_playback_progress.py](tests/test_playback_progress.py)
- [tests/test_recorder_io.py](tests/test_recorder_io.py)
- [tests/test_room_io.py](tests/test_room_io.py)
- [tests/test_rpc_tracing.py](tests/test_rpc_tracing.py)
- [tests/test_transcript_sync_markup.py](tests/test_transcript_sync_markup.py)
- [tests/test_utils/test_audio_array_buffer.py](tests/test_utils/test_audio_array_buffer.py)

</details>



The Room I/O System manages all audio, video, and text interactions between an agent and a LiveKit room. It bridges the WebRTC media layer (`rtc.Room`) with the agent's voice processing pipeline, handling tasks such as participant subscription, media streaming, playback synchronization, and session recording.

For details on the voice processing pipeline, see [Voice Processing Pipeline](#2.3). For agent logic construction, see [Building Agents](#3).

## System Overview

The Room I/O subsystem coordinates multiple input and output channels through the central orchestrator class `RoomIO` [livekit-agents/livekit/agents/voice/room_io/room_io.py:44-58](). It leverages abstract base classes (`AudioInput`, `VideoInput`, `AudioOutput`, `TextOutput`) to decouple transport mechanisms from processing logic.

| Component | Purpose | Key Code Entity |
|-----------|---------|-----------------|
| **RoomIO** | Room connection and stream lifecycle orchestrator | `RoomIO` [livekit-agents/livekit/agents/voice/room_io/room_io.py:44-58]() |
| **Audio Input** | Subscribes and resamples participant audio feeds | `_ParticipantAudioInputStream` [livekit-agents/livekit/agents/voice/room_io/_input.py:25-48]() |
| **Video Input** | Subscribes and processes participant video feeds | `_ParticipantVideoInputStream` [livekit-agents/livekit/agents/voice/room_io/_input.py:25-48]() |
| **Audio Output** | Publishes agent audio tracks via local tracks | `_ParticipantAudioOutput` [livekit-agents/livekit/agents/voice/room_io/_output.py:35-56]() |
| **Text Output** | Publishes transcriptions and data streams | `_ParticipantTranscriptionOutput` [livekit-agents/livekit/agents/voice/room_io/_output.py]() |

**Diagram: Room I/O Component Architecture**

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        AgentSession[""Agent Session Orchestrator""]
        InputHandler[""Participant Input Stream""]
        OutputHandler[""Agent Audio Output Sink""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        AgentSessionClass["AgentSession<br/>agent_session.py"]
        RoomIOClass["RoomIO<br/>room_io.py:44"]
        AudioInputStream["_ParticipantAudioInputStream<br/>_input.py:25"]
        AudioOutputStream["_ParticipantAudioOutput<br/>_output.py:35"]
        SyncClass["TranscriptSynchronizer<br/>synchronizer.py"]
    end

    AgentSession --> AgentSessionClass
    InputHandler --> AudioInputStream
    OutputHandler --> AudioOutputStream

    AgentSessionClass -->|"instantiates"| RoomIOClass
    RoomIOClass -->|"manages"| AudioInputStream
    RoomIOClass -->|"manages"| AudioOutputStream
    AudioOutputStream -->|"synchronized by"| SyncClass
```

Sources: [livekit-agents/livekit/agents/voice/room_io/room_io.py:44-93](), [livekit-agents/livekit/agents/voice/room_io/_input.py:25-48](), [livekit-agents/livekit/agents/voice/room_io/_output.py:35-56]()

## RoomIO Connection Orchestrator

The `RoomIO` class coordinates room connection states, manages track publications, and initializes pre-connect handlers and text stream bindings for chat topics [livekit-agents/livekit/agents/voice/room_io/room_io.py:44-105](). Configuration is governed by `RoomOptions` [livekit-agents/livekit/agents/voice/room_io/types.py:110-133](), which defines behavior for text input callbacks, sample rates, noise cancellation parameters, and disconnect policies.

Sources: [livekit-agents/livekit/agents/voice/room_io/room_io.py:44-105](), [livekit-agents/livekit/agents/voice/room_io/types.py:110-133]()

## Audio and Video Input

Input streams handle dynamic participant selection, stream resampling, and audio pre-buffering. The `_ParticipantAudioInputStream` manages incoming audio tracks with optional noise cancellation and gain control, while `PreConnectAudioHandler` captures early speech before the agent joins [livekit-agents/livekit/agents/voice/room_io/room_io.py:112-140]().

For details, see [Audio and Video Input](#4.1).

Sources: [livekit-agents/livekit/agents/voice/room_io/room_io.py:112-140](), [livekit-agents/livekit/agents/voice/room_io/_input.py:25-48]()

## Audio and Text Output

Output abstractions manage publishing agent audio and transcriptions back into the LiveKit room. `_ParticipantAudioOutput` uses an internal `rtc.AudioSource` and `AudioByteStream` to maintain smooth playout, supporting `pause()`, `resume()`, and `clear_buffer()` operations for interruption handling [livekit-agents/livekit/agents/voice/room_io/_output.py:35-85]().

For details, see [Audio and Text Output](#4.2).

Sources: [livekit-agents/livekit/agents/voice/room_io/_output.py:35-167]()

## Transcription Synchronization

The transcription synchronization system aligns text output streams with live audio playback timing. Using `TranscriptSynchronizer` and speaking rate estimation algorithms, it paces word emissions to match actual audio progression [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:135-170]().

For details, see [Transcription Synchronization](#4.3).

Sources: [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:135-170]()

## Session Recording

The `RecorderIO` system enables recording agent sessions to disk. It records audio streams into OGG format using PyAV (`av`), maintaining a single absolute timeline with stereo mixing to separate user and agent channels [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:155-175]().

For details, see [Session Recording](#4.4).

Sources: [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:25-41](), [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:155-175]()

## Avatar Agents

The avatar subsystem manages animated avatars via `AvatarRunner`, handling datastream I/O, video generation interfaces, and audio-video synchronization alongside participant identity attributes like `ATTRIBUTE_PUBLISH_ON_BEHALF` [livekit-agents/livekit/agents/types.py:20-23]().

For details, see [Avatar Agents](#4.5).

Sources: [livekit-agents/livekit/agents/types.py:20-23]()

## Abstract I/O Base Classes

The system defines abstract interfaces in `livekit.agents.voice.io` to support extensible custom I/O implementations and testing harnesses [livekit-agents/livekit/agents/voice/io.py:41-150]().

**Diagram: I/O Class Hierarchy**

```mermaid
classDiagram
    class AudioInput {
        +label: str
        +__anext__() AudioFrame
        +on_attached()
        +on_detached()
    }

    class VideoInput {
        +label: str
        +__anext__() VideoFrame
    }

    class AudioOutput {
        +label: str
        +capture_frame(frame)
        +flush()
        +clear_buffer()
        +pause()
        +resume()
    }

    class TextOutput {
        +capture_text(text)
        +flush()
    }

    AudioInput <|-- _ParticipantAudioInputStream
    VideoInput <|-- _ParticipantVideoInputStream
    AudioOutput <|-- _ParticipantAudioOutput
    TextOutput <|-- _ParticipantTranscriptionOutput
```

Sources: [livekit-agents/livekit/agents/voice/io.py:41-180](), [livekit-agents/livekit/agents/voice/room_io/_input.py:25-48](), [livekit-agents/livekit/agents/voice/room_io/_output.py:35-56]()

---

# Page: Audio and Video Input

# Audio and Video Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [livekit-agents/livekit/agents/telemetry/rpc.py](livekit-agents/livekit/agents/telemetry/rpc.py)
- [livekit-agents/livekit/agents/types.py](livekit-agents/livekit/agents/types.py)
- [livekit-agents/livekit/agents/utils/audio.py](livekit-agents/livekit/agents/utils/audio.py)
- [livekit-agents/livekit/agents/utils/codecs/decoder.py](livekit-agents/livekit/agents/utils/codecs/decoder.py)
- [livekit-agents/livekit/agents/voice/io.py](livekit-agents/livekit/agents/voice/io.py)
- [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py](livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py)
- [livekit-agents/livekit/agents/voice/room_io/_input.py](livekit-agents/livekit/agents/voice/room_io/_input.py)
- [livekit-agents/livekit/agents/voice/room_io/_output.py](livekit-agents/livekit/agents/voice/room_io/_output.py)
- [livekit-agents/livekit/agents/voice/room_io/room_io.py](livekit-agents/livekit/agents/voice/room_io/room_io.py)
- [livekit-agents/livekit/agents/voice/room_io/types.py](livekit-agents/livekit/agents/voice/room_io/types.py)
- [livekit-agents/livekit/agents/voice/transcription/synchronizer.py](livekit-agents/livekit/agents/voice/transcription/synchronizer.py)
- [tests/test_audio_decoder.py](tests/test_audio_decoder.py)
- [tests/test_audio_sink_proxy.py](tests/test_audio_sink_proxy.py)
- [tests/test_playback_progress.py](tests/test_playback_progress.py)
- [tests/test_recorder_io.py](tests/test_recorder_io.py)
- [tests/test_room_io.py](tests/test_room_io.py)
- [tests/test_rpc_tracing.py](tests/test_rpc_tracing.py)
- [tests/test_transcript_sync_markup.py](tests/test_transcript_sync_markup.py)
- [tests/test_utils/test_audio_array_buffer.py](tests/test_utils/test_audio_array_buffer.py)

</details>



This page documents the audio and video input abstractions used in the Room I/O system. These abstractions provide asynchronous iteration over audio and video frames received from LiveKit room participants. The implementations handle participant track subscription, dynamic participant switching, audio resampling, noise cancellation, and the pre-connect audio buffering mechanism.

---

## Base Abstractions

The framework provides two base classes for input streams in `livekit.agents.voice.io`:

### AudioInput

`AudioInput` is a base class that provides audio frames via an asynchronous iterator protocol. It supports source chaining, allowing developers to wrap one input with another for processing.

```mermaid
classDiagram
    class AudioInput {
        -label: str
        -source: AudioInput | None
        +__aiter__() AsyncIterator[rtc.AudioFrame]
        +__anext__() rtc.AudioFrame
        +on_attached() void
        +on_detached() void
    }
```

**Sources:** [livekit-agents/livekit/agents/voice/io.py:42-74]()

### VideoInput

`VideoInput` follows the same pattern for video frames, enabling asynchronous iteration over `rtc.VideoFrame` objects.

```mermaid
classDiagram
    class VideoInput {
        -label: str
        -source: VideoInput | None
        +__aiter__() AsyncIterator[rtc.VideoFrame]
        +__anext__() rtc.VideoFrame
        +on_attached() void
        +on_detached() void
    }
```

**Sources:** [livekit-agents/livekit/agents/voice/io.py:76-108]()

---

## Participant Input Streams

The core implementations in `livekit.agents.voice.room_io._input` use a generic base class `_ParticipantInputStream[T]` to dynamically subscribe to and stream from participant tracks.

### Architecture

```mermaid
graph TB
    subgraph "Generic Base"
        ParticipantInputStream["_ParticipantInputStream[T]<br/>livekit.agents.voice.room_io._input"]
    end
    
    subgraph "Concrete Implementations"
        AudioInputStream["_ParticipantAudioInputStream<br/>livekit.agents.voice.room_io._input"]
        VideoInputStream["_ParticipantVideoInputStream<br/>livekit.agents.voice.room_io._input"]
    end
    
    subgraph "LiveKit RTC SDK"
        Room["rtc.Room"]
        AudioStream["rtc.AudioStream"]
        VideoStream["rtc.VideoStream"]
    end
    
    ParticipantInputStream -->|extends| AudioInputStream
    ParticipantInputStream -->|extends| VideoInputStream
    
    AudioInputStream -->|creates| AudioStream
    VideoInputStream -->|creates| VideoStream
    
    Room -->|events| ParticipantInputStream
```

**Sources:** [livekit-agents/livekit/agents/voice/room_io/_input.py:25-60]()

### Dynamic Participant Switching

`_ParticipantInputStream[T]` monitors room events and automatically switches streams when the linked participant changes or publishes new tracks.

| Event | Handler | Behavior |
|-------|---------|----------|
| `track_subscribed` | `_on_track_available` | Creates a new stream if the track source matches requirements. |
| `track_unsubscribed` | `_on_track_unsubscribed` | Closes the current stream if the track is unsubscribed. |
| `track_unpublished` | `_on_track_unavailable` | Closes the current stream and searches for an alternative. |

**Sources:** [livekit-agents/livekit/agents/voice/room_io/_input.py:57-60](), [livekit-agents/livekit/agents/voice/room_io/_input.py:112-138]()

### Frame Forwarding

The `_forward_task` coroutine pumps frames from the underlying `rtc.AudioStream` or `rtc.VideoStream` into an internal asynchronous channel (`_data_ch`).

```mermaid
sequenceDiagram
    participant FT as "_forward_task"
    participant Stream as "rtc.AudioStream/VideoStream"
    participant Chan as "_data_ch (aio.Chan[T])"
    participant Consumer as "AgentSession"

    FT->>Stream: "async for event in stream"
    Stream-->>FT: "Frame Event"
    FT->>FT: "Check _attached state"
    alt "_attached == True"
        FT->>Chan: "send(event.frame)"
        Chan->>Consumer: "yields frame via __anext__"
    else "_attached == False"
        FT->>FT: "Drop frame"
    end
```

**Sources:** [livekit-agents/livekit/agents/voice/room_io/_input.py:164-186]()

---

## Audio Input Implementation

### _ParticipantAudioInputStream

This class extends `_ParticipantInputStream[rtc.AudioFrame]` and `AudioInput` to provide audio-specific processing, including resampling and noise cancellation.

**Sources:** [livekit-agents/livekit/agents/voice/room_io/_input.py:25-60]()

### Configuration

Audio input is configured via `AudioInputOptions` in `livekit.agents.voice.room_io.types`.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sample_rate` | `int` | `24000` | Target sample rate for the agent. |
| `num_channels` | `int` | `1` | Number of audio channels. |
| `frame_size_ms` | `int` | `50` | Frame duration in milliseconds. |
| `noise_cancellation` | `rtc.NoiseCancellationOptions \| NoiseCancellationSelector \| rtc.FrameProcessor \| None` | `None` | Noise cancellation configuration. |
| `auto_gain_control` | `bool` | `NOT_GIVEN` | Enables AGC on the input audio. Defaults to disabled when noise cancellation is configured directly. |
| `pre_connect_audio` | `bool` | `True` | Whether to enable pre-connect audio buffering. |
| `pre_connect_audio_timeout` | `float` | `3.0` | Timeout for ignoring pre-connect audio if it fails to arrive within this time. |

**Sources:** [livekit-agents/livekit/agents/voice/room_io/types.py:58-77]()

### Noise Cancellation and Resampling

1.  **Noise Cancellation**: Supports static options, a dynamic selector function, or a custom `rtc.FrameProcessor`.
2.  **Resampling**: Uses `rtc.AudioResampler` to convert incoming track audio to the agent's target `sample_rate`.

**Sources:** [livekit-agents/livekit/agents/voice/room_io/types.py:35-43]()

### Pre-connect Audio Handler

The `PreConnectAudioHandler` captures audio data that arrives before the agent has fully subscribed to the track. This minimizes initial latency by buffering early audio. It is registered via `RoomIO` during initialization if `pre_connect_audio` is enabled in `AudioInputOptions`.

```mermaid
sequenceDiagram
    participant RoomIO as "RoomIO"
    participant Handler as "PreConnectAudioHandler"
    participant Stream as "_ParticipantAudioInputStream"
    participant Agent as "AgentSession"

    RoomIO->>Handler: "Register handler (if pre_connect_audio enabled)"
    Handler->>Handler: "Store pre-connect frames by track SID"
    Stream->>Handler: "wait_for_data(track_sid)"
    Handler-->>Stream: "Buffered frames"
    Stream->>Agent: "Push buffered frames"
    Stream->>Agent: "Continue with live stream"
```

**Sources:** [livekit-agents/livekit/agents/voice/room_io/room_io.py:112-140]()

---

## Video Input Implementation

### _ParticipantVideoInputStream

This class extends `_ParticipantInputStream[rtc.VideoFrame]` and `VideoInput`. It supports multiple video sources simultaneously, specifically `SOURCE_CAMERA` and `SOURCE_SCREENSHARE`.

**Sources:** [livekit-agents/livekit/agents/voice/room_io/_input.py:25-60]()

### Configuration

Video input is enabled and configured in `RoomOptions`. By default, video input is disabled unless explicitly set to `True` or provided with `VideoInputOptions`.

**Sources:** [livekit-agents/livekit/agents/voice/room_io/types.py:115-116](), [livekit-agents/livekit/agents/voice/room_io/types.py:146-150]()

---

## Integration with RoomIO

### Creation and Attachment

The `RoomIO` class initializes these streams during its `start()` phase. It uses the `RoomOptions` to determine which inputs to instantiate.

```python
# livekit-agents/livekit/agents/voice/room_io/room_io.py
if input_audio_options:
    self._audio_input = _ParticipantAudioInputStream(
        self._room,
        sample_rate=input_audio_options.sample_rate,
        # ...
        pre_connect_audio_handler=self._pre_connect_audio_handler,
    )

if input_video_options:
    self._video_input = _ParticipantVideoInputStream(self._room)
```

**Sources:** [livekit-agents/livekit/agents/voice/room_io/room_io.py:112-141]()

### Participant Selection

`RoomIO` selects a participant to track based on the following hierarchy:
1. Explicit `participant` identity passed to the `RoomIO` constructor. [livekit-agents/livekit/agents/voice/room_io/room_io.py:50-55]()
2. `participant_identity` provided in `RoomOptions`. [livekit-agents/livekit/agents/voice/room_io/room_io.py:63-70]()
3. Auto-selection logic based on `participant_kinds` (defaulting to `DEFAULT_PARTICIPANT_KINDS`). [livekit-agents/livekit/agents/voice/room_io/room_io.py:31-31]()

### Dynamic Switching

The `set_participant` method allows switching the agent's focus at runtime. This calls `set_participant` on the underlying input streams, which triggers a subscription update and closes existing streams.

**Sources:** [livekit-agents/livekit/agents/voice/room_io/room_io.py:44-70](), [livekit-agents/livekit/agents/voice/room_io/_input.py:112-138]()

---

## Lifecycle and Cleanup

Input streams track an `_attached` state. When an agent is not actively using an input (e.g., during certain pipeline states), `on_attached()` and `on_detached()` are used to control whether incoming frames are forwarded or dropped to save CPU.

**Sources:** [livekit-agents/livekit/agents/voice/room_io/_input.py:86-111]()

Final cleanup is handled in `aclose()`, which cancels the forwarding tasks, closes any active `rtc.FrameProcessor`, and closes the `rtc` streams.

**Sources:** [livekit-agents/livekit/agents/voice/room_io/_input.py:139-162]()

---

# Page: Audio and Text Output

# Audio and Text Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/telemetry/rpc.py](livekit-agents/livekit/agents/telemetry/rpc.py)
- [livekit-agents/livekit/agents/types.py](livekit-agents/livekit/agents/types.py)
- [livekit-agents/livekit/agents/utils/audio.py](livekit-agents/livekit/agents/utils/audio.py)
- [livekit-agents/livekit/agents/voice/io.py](livekit-agents/livekit/agents/voice/io.py)
- [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py](livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py)
- [livekit-agents/livekit/agents/voice/room_io/_input.py](livekit-agents/livekit/agents/voice/room_io/_input.py)
- [livekit-agents/livekit/agents/voice/room_io/_output.py](livekit-agents/livekit/agents/voice/room_io/_output.py)
- [livekit-agents/livekit/agents/voice/room_io/room_io.py](livekit-agents/livekit/agents/voice/room_io/room_io.py)
- [livekit-agents/livekit/agents/voice/room_io/types.py](livekit-agents/livekit/agents/voice/room_io/types.py)
- [livekit-agents/livekit/agents/voice/transcription/synchronizer.py](livekit-agents/livekit/agents/voice/transcription/synchronizer.py)
- [tests/test_audio_sink_proxy.py](tests/test_audio_sink_proxy.py)
- [tests/test_playback_progress.py](tests/test_playback_progress.py)
- [tests/test_recorder_io.py](tests/test_recorder_io.py)
- [tests/test_room_io.py](tests/test_room_io.py)
- [tests/test_rpc_tracing.py](tests/test_rpc_tracing.py)
- [tests/test_transcript_sync_markup.py](tests/test_transcript_sync_markup.py)
- [tests/test_utils/test_audio_array_buffer.py](tests/test_utils/test_audio_array_buffer.py)

</details>





## Purpose and Scope

This document describes the audio and text output systems in LiveKit Agents (`AudioOutput` and `TextOutput` abstractions), detailing how agents stream synthesized speech and synchronized transcriptions back to participants in a LiveKit room. The output subsystem employs a chain-of-responsibility pattern to layer capabilities such as transcription synchronization (`TranscriptSynchronizer`) [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:135-173]() and session recording (`RecorderIO`) [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:155-178]() over concrete output sinks like `_ParticipantAudioOutput` and `_ParticipantTranscriptionOutput` [livekit-agents/livekit/agents/voice/room_io/_output.py:35-45]().

For inbound audio and video handling, refer to [Audio and Video Input](4.1). For details on tokenization and transcription synchronization algorithms, see [Transcription Synchronization](4.3). For recording streams to disk, see [Session Recording](4.4).

---

## Output Architecture Overview

The output system delegates data flow through `AudioOutput` and `TextOutput` interfaces [livekit-agents/livekit/agents/voice/io.py:147-157]() managed via `RoomIO` [livekit-agents/livekit/agents/voice/room_io/room_io.py:44-55]().

```mermaid
graph TB
    subgraph "Agent Session Layer"
        Session["AgentSession"]
        AgentOutputAPI["AgentOutput"]
    end

    subgraph "Room I/O Layer"
        RoomIO_Entity["RoomIO"]
        TSync["TranscriptSynchronizer"]
        AudioSink["_ParticipantAudioOutput"]
        TextSink["_ParticipantTranscriptionOutput"]
    end

    subgraph "LiveKit RTC Layer"
        LocalAudioTrack["rtc.LocalAudioTrack"]
        AudioSource["rtc.AudioSource"]
        TextStream["Room.stream_text()"]
        TranscriptionPub["LocalParticipant.publish_transcription()"]
    end

    Session --> AgentOutputAPI
    AgentOutputAPI --> RoomIO_Entity
    RoomIO_Entity --> TSync
    TSync --> AudioSink
    TSync --> TextSink
    AudioSink --> AudioSource
    AudioSource --> LocalAudioTrack
    TextSink --> TextStream
    TextSink --> TranscriptionPub
```
*Figure 1: Bridge from Agent Session orchestration down to LiveKit RTC transport entities.*

**Sources:** [livekit-agents/livekit/agents/voice/room_io/room_io.py:44-77](), [livekit-agents/livekit/agents/voice/room_io/_output.py:35-56](), [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:135-170]()

### Output Chain Configuration

| Component | Class Name | Role & Implementation Pointer |
|-----------|------------|--------------------------------|
| **Audio Output** | `_ParticipantAudioOutput` | Publishes PCM audio frames into `rtc.AudioSource` and `rtc.LocalAudioTrack` [livekit-agents/livekit/agents/voice/room_io/_output.py:35-56]() |
| **Text Output** | `_ParticipantTranscriptionOutput` | Publishes text streams via `room.local_participant.stream_text()` and legacy `publish_transcription()` [livekit-agents/livekit/agents/voice/room_io/_output.py:204-220]() |
| **Synchronizer** | `TranscriptSynchronizer` | Intercepts audio and text to align caption delivery with speech playout timing [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:135-173]() |

**Sources:** [livekit-agents/livekit/agents/voice/room_io/room_io.py:143-160](), [livekit-agents/livekit/agents/voice/room_io/_output.py:35-56](), [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:135-173]()

---

## Audio Output System

### AudioOutput Abstraction

`AudioOutput` inherits from `rtc.EventEmitter` and defines the core contract for capturing frames, flushing output buffers, clearing buffers on interruption, and pausing or resuming playout [livekit-agents/livekit/agents/voice/io.py:147-175]().

```mermaid
classDiagram
    class AudioOutput {
        <<abstract>>
        +label: str
        +next_in_chain: AudioOutput
        +sample_rate: int
        +capture_frame(frame: rtc.AudioFrame) async
        +flush() void
        +clear_buffer() void
        +pause() void
        +resume() void
    }

    class _ParticipantAudioOutput {
        -_room: rtc.Room
        -_audio_source: rtc.AudioSource
        -_audio_buf: utils.aio.Chan~rtc.AudioFrame~
        -_audio_bstream: utils.audio.AudioByteStream
        +start(trace_context) async
        +capture_frame(frame) async
        +flush() void
        +clear_buffer() void
        -_forward_audio() async
        -_wait_for_playout() async
    }

    AudioOutput <|-- _ParticipantAudioOutput
```
*Figure 2: Inheritance hierarchy showing `AudioOutput` and the concrete `_ParticipantAudioOutput` implementation.*

**Sources:** [livekit-agents/livekit/agents/voice/io.py:147-210](), [livekit-agents/livekit/agents/voice/room_io/_output.py:35-85]()

### _ParticipantAudioOutput Implementation

`_ParticipantAudioOutput` bridges synthesized agent speech directly into a LiveKit room participant connection [livekit-agents/livekit/agents/voice/room_io/_output.py:35-56]().

1. **Byte Stream Alignment**: Incoming frames pass through `AudioByteStream` configured with target sample rates and sample chunk sizes to normalize packet timing [livekit-agents/livekit/agents/voice/room_io/_output.py:59-63]().
2. **Forwarding Loop**: The `_forward_audio()` task pulls normalized frames from `_audio_buf` and submits them to `rtc.AudioSource` [livekit-agents/livekit/agents/voice/room_io/_output.py:100-106]().
3. **Interruption & Playout Tracking**: When `clear_buffer()` is invoked during barge-in, `_audio_bstream` clears, an `_interrupted_event` fires, and `_wait_for_playout()` evaluates queue drainage to emit `playback_finished` with `interrupted=True` [livekit-agents/livekit/agents/voice/room_io/_output.py:146-158](), [livekit-agents/livekit/agents/voice/io.py:111-119]().

**Sources:** [livekit-agents/livekit/agents/voice/room_io/_output.py:35-185](), [livekit-agents/livekit/agents/voice/io.py:110-140]()

---

## Text Output System

### Dual-Publishing Strategy

`_ParticipantTranscriptionOutput` publishes text data to the LiveKit room using two complementary mechanisms [livekit-agents/livekit/agents/voice/room_io/_output.py:204-225]():
1. **Modern Text Stream API**: Uses `room.local_participant.stream_text()` to send streaming character chunks via a `TextStreamWriter` [livekit-agents/livekit/agents/voice/room_io/_output.py:362-375]().
2. **Legacy Transcription API**: Falls back or dual-publishes via `room.local_participant.publish_transcription()` using `rtc.TranscriptionSegment` structures [livekit-agents/livekit/agents/voice/room_io/_output.py:510-525]().

### Delta vs. Full Stream Modes

| Stream Mode | Implementation Property | Behavior |
|-------------|--------------------------|----------|
| **Delta Mode** | `is_delta_stream = True` | Reuses the active `TextStreamWriter` session across incremental token updates for a single utterance segment [livekit-agents/livekit/agents/voice/room_io/_output.py:453-458]() |
| **Full Mode** | `is_delta_stream = False` | Instantiates a new segment ID and writer session on every call to `capture_text()` [livekit-agents/livekit/agents/voice/room_io/_output.py:460-465]() |

**Sources:** [livekit-agents/livekit/agents/voice/room_io/_output.py:204-470]()

---

## Transcription Synchronization

The `TranscriptSynchronizer` coordinates text rendering with audio playout progress so that captions appear in sync with what the user hears [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:135-173]().

```mermaid
sequenceDiagram
    participant LLM as "Agent TTS Node"
    participant TSync as "_SegmentSynchronizerImpl"
    participant AudioOut as "_ParticipantAudioOutput"
    participant TextOut as "_ParticipantTranscriptionOutput"

    LLM->>TSync: push_audio(frame)
    TSync->>AudioOut: capture_frame(frame)
    LLM->>TSync: push_text(text)
    Note over TSync: Tokenize via WordTokenizer & SpeakingRateDetector
    loop Playout Progress
        TSync->>TSync: Accumulate speaking units against time
        TSync->>TextOut: capture_text(timed_string)
    end
```
*Figure 3: Sequence of token synchronization and pacing against audio playout.*

**Core Mechanisms:**
- **Tokenization**: Breaks phrases down via `tokenize.WordTokenizer` streams [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:127-142]().
- **Speaking Rate Detection**: Estimates delivery pacing using `SpeakingRateDetector` and `_SpeakingRateData` integrations [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:38-125]().
- **Markup Stripping**: Uses `TranscriptMarkupStripper` to strip provider XML tags (e.g. emotion markup) from visible captions while preserving timing anchors [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:144-148]().

**Sources:** [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:32-173](), [livekit-agents/livekit/agents/voice/room_io/room_io.py:161-169]()

---

## Playback Lifecycle and Events

The `AudioOutput` base emits events tracking segment progress [livekit-agents/livekit/agents/voice/io.py:147-155]():
- `playback_started`: Dispatched when the first frame of a segment begins streaming (`PlaybackStartedEvent`) [livekit-agents/livekit/agents/voice/io.py:122-125]()
- `playback_progressed`: Emitted periodically as chunks pass playout milestones (`PlaybackProgressedEvent`) [livekit-agents/livekit/agents/voice/io.py:128-140]()
- `playback_finished`: Dispatched when segment playout completes or aborts (`PlaybackFinishedEvent`, including `playback_position`, `interrupted` boolean, and `synchronized_transcript`) [livekit-agents/livekit/agents/voice/io.py:111-120]()

**Sources:** [livekit-agents/livekit/agents/voice/io.py:110-213]()

---

## Configuration

Outputs are configured using `RoomOptions` and `AudioOutputOptions` or `TextOutputOptions` passed to `RoomIO` [livekit-agents/livekit/agents/voice/room_io/types.py:85-121]():

```python
options = RoomOptions(
    audio_output=AudioOutputOptions(
        sample_rate=48000,
        num_channels=1,
        track_name="agent_high_fidelity"
    ),
    text_output=TextOutputOptions(
        sync_transcription=True,
        transcription_speed_factor=1.0,
        json_format=False
    )
)
```

| Option Parameter | Default Value | Description |
|------------------|---------------|-------------|
| `sample_rate` | `24000` | Target sample rate for `rtc.LocalAudioTrack` [livekit-agents/livekit/agents/voice/room_io/types.py:86]() |
| `track_name` | `"roomio_audio"` | Name identifier for the published audio track [livekit-agents/livekit/agents/voice/room_io/types.py:91-92]() |
| `sync_transcription` | `NOT_GIVEN` (`True`) | Enables audio-synchronized text display [livekit-agents/livekit/agents/voice/room_io/types.py:96-99]() |
| `json_format` | `False` | Publishes transcription tokens as JSON payload dicts [livekit-agents/livekit/agents/voice/room_io/types.py:105-107]() |

**Sources:** [livekit-agents/livekit/agents/voice/room_io/types.py:85-161]()

---

## Timed Transcripts and Expressive Output

- **`TimedString`**: Subclasses `str` to carry optional `start_time`, `end_time`, `confidence`, and `speaker_id` attributes for precise word-level alignment [livekit-agents/livekit/agents/types.py:164-199]().
- **Expressive Tags**: Handled via `TranscriptMarkupStripper`, `split_all_markup()`, and `ExpressiveTag` parsing to extract emotion annotations (e.g. Cartesia or ElevenLabs markup tags) and surface them via `ATTRIBUTE_TRANSCRIPTION_EXPRESSION` [livekit-agents/livekit/agents/types.py:11-20](), [livekit-agents/livekit/agents/tts/_provider_format.py:17-22]().

**Sources:** [livekit-agents/livekit/agents/types.py:11-20, 164-199](), [livekit-agents/livekit/agents/tts/_provider_format.py:1-22]()

---

## Chaining and Tail Replacement

Chained output implementations support hot-swapping sink endpoints via `_AudioSinkProxy` and `replace_audio_tail()`, allowing recorder modules or avatar pipelines to intercept streams dynamically [livekit-agents/livekit/agents/voice/io.py:175-184](), [tests/test_audio_sink_proxy.py:122-146]().

```mermaid
graph LR
    subgraph "Output Chain Architecture"
        HeadSink["Head AudioOutput"]
        Proxy["_AudioSinkProxy"]
        RecorderSink["RecorderIO / Wrapper"]
        LeafSink["_ParticipantAudioOutput"]
    end

    HeadSink --> Proxy
    Proxy --> RecorderSink
    RecorderSink --> LeafSink
```
*Figure 4: Interposition of `_AudioSinkProxy` to enable downstream leaf swapping.*

**Sources:** [livekit-agents/livekit/agents/voice/io.py:175-184](), [tests/test_audio_sink_proxy.py:122-146]()

---

# Page: Transcription Synchronization

# Transcription Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/voice_agents/basic_agent.py](examples/voice_agents/basic_agent.py)
- [livekit-agents/livekit/agents/ipc/channel.py](livekit-agents/livekit/agents/ipc/channel.py)
- [livekit-agents/livekit/agents/telemetry/rpc.py](livekit-agents/livekit/agents/telemetry/rpc.py)
- [livekit-agents/livekit/agents/tokenize/__init__.py](livekit-agents/livekit/agents/tokenize/__init__.py)
- [livekit-agents/livekit/agents/tokenize/_basic_hyphenator.py](livekit-agents/livekit/agents/tokenize/_basic_hyphenator.py)
- [livekit-agents/livekit/agents/tokenize/_basic_sent.py](livekit-agents/livekit/agents/tokenize/_basic_sent.py)
- [livekit-agents/livekit/agents/tokenize/_basic_word.py](livekit-agents/livekit/agents/tokenize/_basic_word.py)
- [livekit-agents/livekit/agents/tokenize/basic.py](livekit-agents/livekit/agents/tokenize/basic.py)
- [livekit-agents/livekit/agents/tokenize/token_stream.py](livekit-agents/livekit/agents/tokenize/token_stream.py)
- [livekit-agents/livekit/agents/tokenize/tokenizer.py](livekit-agents/livekit/agents/tokenize/tokenizer.py)
- [livekit-agents/livekit/agents/types.py](livekit-agents/livekit/agents/types.py)
- [livekit-agents/livekit/agents/utils/audio.py](livekit-agents/livekit/agents/utils/audio.py)
- [livekit-agents/livekit/agents/voice/io.py](livekit-agents/livekit/agents/voice/io.py)
- [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py](livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py)
- [livekit-agents/livekit/agents/voice/room_io/_input.py](livekit-agents/livekit/agents/voice/room_io/_input.py)
- [livekit-agents/livekit/agents/voice/room_io/_output.py](livekit-agents/livekit/agents/voice/room_io/_output.py)
- [livekit-agents/livekit/agents/voice/room_io/room_io.py](livekit-agents/livekit/agents/voice/room_io/room_io.py)
- [livekit-agents/livekit/agents/voice/room_io/types.py](livekit-agents/livekit/agents/voice/room_io/types.py)
- [livekit-agents/livekit/agents/voice/transcription/__init__.py](livekit-agents/livekit/agents/voice/transcription/__init__.py)
- [livekit-agents/livekit/agents/voice/transcription/filters.py](livekit-agents/livekit/agents/voice/transcription/filters.py)
- [livekit-agents/livekit/agents/voice/transcription/synchronizer.py](livekit-agents/livekit/agents/voice/transcription/synchronizer.py)
- [livekit-agents/livekit/agents/voice/transcription/text_transforms.py](livekit-agents/livekit/agents/voice/transcription/text_transforms.py)
- [livekit-plugins/livekit-plugins-nltk/livekit/plugins/nltk/sentence_tokenizer.py](livekit-plugins/livekit-plugins-nltk/livekit/plugins/nltk/sentence_tokenizer.py)
- [tests/test_audio_sink_proxy.py](tests/test_audio_sink_proxy.py)
- [tests/test_playback_progress.py](tests/test_playback_progress.py)
- [tests/test_recorder_io.py](tests/test_recorder_io.py)
- [tests/test_room_io.py](tests/test_room_io.py)
- [tests/test_rpc_tracing.py](tests/test_rpc_tracing.py)
- [tests/test_tokenize_sentence_spans.py](tests/test_tokenize_sentence_spans.py)
- [tests/test_tokenizer.py](tests/test_tokenizer.py)
- [tests/test_transcript_sync_markup.py](tests/test_transcript_sync_markup.py)
- [tests/test_transcription_filter.py](tests/test_transcription_filter.py)
- [tests/test_utils/test_audio_array_buffer.py](tests/test_utils/test_audio_array_buffer.py)

</details>



**Purpose**: This page documents the `TranscriptSynchronizer` system that aligns text output with audio playback timing. It ensures that transcriptions appear word-by-word in sync with the audio being played, rather than appearing all at once when the text is generated.

For information about audio and text output in general, see [4.2 Audio and Text Output](). For session recording, see [4.4 Session Recording]().

---

## Overview

The `TranscriptSynchronizer` coordinates the timing of text transcriptions with audio playback. In a typical voice AI pipeline, Text-to-Speech (TTS) often generates text and audio at different rates, or the entire text is known before the audio finishes playing. The synchronizer solves this by emitting text tokens at a pace that matches the audio playback timing using speaking rate estimation and tokenization [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:395-436]().

The synchronizer operates on **segments**: each sequence of audio and text from `capture_frame()` calls followed by a `flush()` is treated as one segment. The system creates a new `_SegmentSynchronizerImpl` instance for each segment [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:479-508]().

### Key Features

| Feature | Implementation |
|---------|----------------|
| **Word-level timing** | `WordTokenizer` splits text into tokens; each word is emitted with calculated delay based on syllable count [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:128-133](). |
| **Speaking rate estimation** | `SpeakingRateDetector` analyzes audio frames to estimate "speaking units" per second [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:34-34](). |
| **Annotation support** | `TimedString` objects with `start_time`/`end_time` provide explicit timing data from providers [livekit-agents/livekit/agents/types.py:152-190](). |
| **Pause/resume handling** | Tracks `_paused_duration` to exclude silence from elapsed time calculations [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:154-155](). |
| **Speed control** | `speed` parameter multiplies the `STANDARD_SPEECH_RATE` (3.83 hyphens/sec) [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:22-22](). |
| **Segment rotation** | `rotate_segment()` creates new `_SegmentSynchronizerImpl` after a `flush()` or interruption [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:574-599](). |

Sources: [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:22](), [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:34](), [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:128-133](), [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:154-155](), [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:395-436](), [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:479-508](), [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:574-599](), [livekit-agents/livekit/agents/types.py:152-190]()

---

## Architecture

### Integration with RoomIO

The `TranscriptSynchronizer` is instantiated by `RoomIO` when `TextOutputOptions.sync_transcription` is enabled. It sits in the output chain, wrapping the primary audio and transcription outputs [livekit-agents/livekit/agents/voice/room_io/room_io.py:163-171]().

Title: "TranscriptSynchronizer in the RoomIO Pipeline"
```mermaid
graph TB
    AgentSession["AgentSession"]
    TTSNode["TTSNode"]
    SyncAudio["_SyncedAudioOutput"]
    SyncText["_SyncedTextOutput"]
    RoomAudio["_ParticipantAudioOutput"]
    RoomText["_ParticipantTranscriptionOutput"]
    Impl["_SegmentSynchronizerImpl"]
    
    AgentSession -->|"AudioFrame + text"| TTSNode
    TTSNode -->|"capture_frame()"| SyncAudio
    TTSNode -->|"capture_text()"| SyncText
    
    SyncAudio -->|"push_audio()"| Impl
    SyncText -->|"push_text()"| Impl
    
    SyncAudio -->|"passthrough"| RoomAudio
    Impl -->|"timed words"| SyncText
    SyncText -->|"next_in_chain"| RoomText
    
    RoomAudio -->|"rtc.AudioSource"| LiveKitRoom["rtc.Room"]
    RoomText -->|"publish_transcription()"| LiveKitRoom
```

The synchronizer creates two wrapper objects:
- **`_SyncedAudioOutput`**: Extends `io.AudioOutput`, monitors audio frames via `capture_frame()`, and calls `_impl.push_audio()` [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:520-530]().
- **`_SyncedTextOutput`**: Extends `io.TextOutput`, queues text via `capture_text()`, and calls `_impl.push_text()` [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:624-635]().

Sources: [livekit-agents/livekit/agents/voice/room_io/room_io.py:163-171](), [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:520-530](), [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:624-635]()

### Component Hierarchy

Title: "TranscriptSynchronizer Internal Components"
```mermaid
graph TB
    TS["TranscriptSynchronizer"]
    Opts["_TextSyncOptions"]
    Impl["_SegmentSynchronizerImpl"]
    AudioW["_SyncedAudioOutput"]
    TextW["_SyncedTextOutput"]
    AudioData["_AudioData"]
    TextData["_TextData"]
    SRS["SpeakingRateStream"]
    WS["WordStream"]
    
    TS -->|"_opts"| Opts
    TS -->|"_impl"| Impl
    TS -->|"_audio_output"| AudioW
    TS -->|"_text_output"| TextW
    
    Impl -->|"_audio_data"| AudioData
    Impl -->|"_text_data"| TextData
    
    AudioData -->|"sr_stream"| SRS
    TextData -->|"word_stream"| WS
    
    Opts -->|"speaking_rate_detector"| SRD["SpeakingRateDetector"]
    Opts -->|"word_tokenizer"| WT["WordTokenizer"]
```

Sources: [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:30-34](), [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:135-173](), [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:395-436]()

---

## Synchronization Algorithm

### Timing Calculation

The synchronizer calculates word emission timing in `_main_task()` using a priority-based strategy [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:310-368]():

1. **Annotation-based**: If `_audio_data.annotated_rate` exists (from `TimedString` with `start_time`/`end_time`), use `annotated_rate.accumulate_to(elapsed)` to get target character position [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:321-325]().
2. **Estimation-based**: If `_speed_on_speaking_unit` exists, use `estimated_rate.accumulate_to(elapsed) * _speed_on_speaking_unit` to calculate target hyphens [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:326-328]().
3. **Fallback**: Use `_speed` (hyphens per second = `STANDARD_SPEECH_RATE * speed_factor`) [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:334-335]().

Title: "Transcription Timing Logic"
```mermaid
graph TD
    Start["_SegmentSynchronizerImpl._main_task() iterates WordStream"]
    CalcElapsed["elapsed = time.time() - _start_wall_time - _paused_duration"]
    CheckAnnotated{"_audio_data.annotated_rate exists?"}
    CalcAnnotated["target_len = annotated_rate.accumulate_to(elapsed)"]
    CheckEstimate{"_speed_on_speaking_unit exists?"}
    CalcEstimate["target_units = estimated_rate.accumulate_to(elapsed)"]
    UseFallback["fallback to constant STANDARD_SPEECH_RATE"]
    CalcDelay["delay = max(0, word_hyphens - d_hyphens) / _speed"]
    Sleep["sleep(delay/2), send word, sleep(delay/2)"]
    
    Start --> CalcElapsed
    CalcElapsed --> CheckAnnotated
    CheckAnnotated -->|"Yes"| CalcAnnotated
    CheckAnnotated -->|"No"| CheckEstimate
    CheckEstimate -->|"Yes"| CalcEstimate
    CheckEstimate -->|"No"| UseFallback
    CalcAnnotated --> CalcDelay
    CalcEstimate --> CalcDelay
    UseFallback --> CalcDelay
    CalcDelay --> Sleep
```

Sources: [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:159-160](), [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:310-368]()

### Speaking Rate Detection

The `SpeakingRateDetector` analyzes audio frames to estimate the rate of speech using a sliding window [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:34-34]().

The `_AudioData` class maintains two `_SpeakingRateData` tracking structures:
- **`estimated_rate`**: Derived from `SpeakingRateStream` events during audio analysis [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:122-122]().
- **`annotated_rate`**: Derived from `TimedString.start_time`/`end_time` if provided by the TTS model [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:123-123]().

Sources: [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:34-34](), [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:38-116](), [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:122-123]()

### Hyphenation for Timing

Words are hyphenated to estimate syllable count, which correlates with speech duration. The `STANDARD_SPEECH_RATE = 3.83` represents average syllables (hyphens) per second [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:22-22]().

During `_reestimate_speed()`, when both audio and text segments are complete, the system recalculates:
- `_speed = pushed_hyphens / pushed_duration` [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:252-258]().
- `_speed_on_speaking_unit = pushed_hyphens / pushed_speaking_units` [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:252-266]().

Sources: [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:22-22](), [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:252-266]()

---

## Segment Lifecycle

### Rotation and Interruption

Each audio+text sequence is a **segment**. The synchronizer rotates segments when:
1. `on_playback_finished` is called for the current segment [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:574-585]().
2. An interruption occurs (e.g., `clear_buffer()` is called) [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:589-598]().

Title: "Segment Rotation Sequence"
```mermaid
sequenceDiagram
    participant TTS as TTS Node
    participant AudioOut as _SyncedAudioOutput
    participant Sync as TranscriptSynchronizer
    participant Impl as _SegmentSynchronizerImpl
    
    Note over TTS,Impl: Segment 1 Active
    TTS->>AudioOut: capture_frame(frame)
    AudioOut->>Impl: push_audio(frame)
    TTS->>AudioOut: flush()
    AudioOut->>Impl: end_audio_input()
    
    Note over AudioOut,Impl: Audio finishes playing
    AudioOut->>Sync: rotate_segment()
    Sync->>Impl: aclose()
    Sync->>Sync: Create new _SegmentSynchronizerImpl
    Note over TTS,Impl: Segment 2 Starts
```

Sources: [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:479-508](), [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:574-599]()

### Pause and Resume Handling

The synchronizer supports pausing and resuming playback while maintaining accurate timing by tracking `_paused_duration` [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:227-250]().

- **`pause()`**: Sets `_paused_wall_time` and clears the output enabled event [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:227-231]().
- **`resume()`**: Calculates the time spent paused and adds it to `_paused_duration` [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:233-241]().

Sources: [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:227-250](), [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:609-621]()

---

## Transcription Filtering

Before synchronization, agent output text can be processed through filters to remove artifacts that shouldn't be spoken or transcribed.

### Markdown and Emoji Filters
The system provides several built-in filters for cleaning transcripts:
- `filter_markdown`: Strips markdown syntax like headers, bold/italic markers, and code blocks while preserving plain text [livekit-agents/livekit/agents/voice/transcription/filters.py:100-181]().
- `filter_emoji`: Removes Unicode emojis to prevent TTS engines from attempting to verbalize them [livekit-agents/livekit/agents/voice/transcription/filters.py:1-1]().

### Text Transforms
The `AgentSession` allows applying text transforms to the TTS input via `tts_text_transforms` [livekit-agents/examples/voice_agents/basic_agent.py:100-104](). Common filters include:
- `filter_markdown`: Removes markdown syntax [livekit-agents/examples/voice_agents/basic_agent.py:102-102]().
- `filter_emoji`: Removes emojis [livekit-agents/examples/voice_agents/basic_agent.py:101-101]().
- `replace`: Replaces specific strings (e.g., brand names) with phonetic versions [livekit-agents/examples/voice_agents/basic_agent.py:103-103]().

### Markup Handling and Pacing
The synchronizer uses a `TranscriptMarkupStripper` to ensure that timing is calculated only against visible text [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:144-148](). This is critical because a markup tag with spaces (e.g., `<expr label="warm surprise"/>`) would otherwise be shredded across word tokens and incorrectly paced as spoken content [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:144-148]().

Sources: [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:144-148](), [livekit-agents/examples/voice_agents/basic_agent.py:100-104]()

---

## Configuration

### RoomIO Options

Transcription synchronization is configured via `TextOutputOptions` in the `RoomOptions` [livekit-agents/livekit/agents/voice/room_io/types.py:94-105]().

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `sync_transcription` | `bool` | `True` | Whether to enable synchronization [livekit-agents/livekit/agents/voice/room_io/types.py:95-97](). |
| `transcription_speed_factor` | `float` | `1.0` | Multiplier for the speech rate (higher = faster text) [livekit-agents/livekit/agents/voice/room_io/types.py:98-100](). |
| `next_in_chain` | `TextOutput` | `None` | The next output in the chain for processed text [livekit-agents/livekit/agents/voice/room_io/types.py:101-102](). |

Sources: [livekit-agents/livekit/agents/voice/room_io/room_io.py:163-171](), [livekit-agents/livekit/agents/voice/room_io/types.py:94-105]()

### Tokenization Defaults

By default, the synchronizer uses a `WordTokenizer` configured to retain format, handle punctuation correctly, and support multi-language tokenization [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:421-425]().

Sources: [livekit-agents/livekit/agents/voice/transcription/synchronizer.py:421-425]()

---

# Page: Session Recording

# Session Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/job.py](livekit-agents/livekit/agents/job.py)
- [livekit-agents/livekit/agents/telemetry/pii.py](livekit-agents/livekit/agents/telemetry/pii.py)
- [livekit-agents/livekit/agents/telemetry/rpc.py](livekit-agents/livekit/agents/telemetry/rpc.py)
- [livekit-agents/livekit/agents/telemetry/traces.py](livekit-agents/livekit/agents/telemetry/traces.py)
- [livekit-agents/livekit/agents/telemetry/utils.py](livekit-agents/livekit/agents/telemetry/utils.py)
- [livekit-agents/livekit/agents/types.py](livekit-agents/livekit/agents/types.py)
- [livekit-agents/livekit/agents/utils/audio.py](livekit-agents/livekit/agents/utils/audio.py)
- [livekit-agents/livekit/agents/voice/io.py](livekit-agents/livekit/agents/voice/io.py)
- [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py](livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py)
- [livekit-agents/livekit/agents/voice/report.py](livekit-agents/livekit/agents/voice/report.py)
- [livekit-agents/livekit/agents/voice/room_io/_input.py](livekit-agents/livekit/agents/voice/room_io/_input.py)
- [livekit-agents/livekit/agents/voice/room_io/_output.py](livekit-agents/livekit/agents/voice/room_io/_output.py)
- [livekit-agents/livekit/agents/voice/room_io/room_io.py](livekit-agents/livekit/agents/voice/room_io/room_io.py)
- [livekit-agents/livekit/agents/voice/room_io/types.py](livekit-agents/livekit/agents/voice/room_io/types.py)
- [livekit-agents/livekit/agents/voice/transcription/synchronizer.py](livekit-agents/livekit/agents/voice/transcription/synchronizer.py)
- [tests/test_audio_sink_proxy.py](tests/test_audio_sink_proxy.py)
- [tests/test_playback_progress.py](tests/test_playback_progress.py)
- [tests/test_recorder_io.py](tests/test_recorder_io.py)
- [tests/test_recording.py](tests/test_recording.py)
- [tests/test_room_io.py](tests/test_room_io.py)
- [tests/test_rpc_tracing.py](tests/test_rpc_tracing.py)
- [tests/test_transcript_sync_markup.py](tests/test_transcript_sync_markup.py)
- [tests/test_utils/test_audio_array_buffer.py](tests/test_utils/test_audio_array_buffer.py)

</details>



This document describes the `RecorderIO` system for capturing agent audio conversations to disk [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:155-189](). Session recording enables debugging, quality assurance, and archival of agent interactions by saving both user input and agent output audio to a single stereo file [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:41-43]().

For information about general audio input/output handling, see [Audio and Video Input](4.1) and [Audio and Text Output](4.2). For real-time transcription output, see [Transcription Synchronization](4.3).

## Purpose and Scope

The `RecorderIO` system provides transparent audio capture capabilities by wrapping existing audio input/output streams [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:163-164](). It records continuous uninterrupted audio sessions to Ogg Opus format files with the following characteristics:

- **Stereo output**: Left channel contains user input audio, right channel contains agent output audio [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:41-43]().
- **Temporal Alignment**: Maintains an absolute timeline where user audio is placed when it arrived and agent audio is placed where the device reports it played [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:25-26]().
- **Drift Management**: Uses a resync tolerance to keep drifting capture clocks from sliding the channels [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:34-36]().
- **Silence Handling**: Automatically fills gaps with silence when no audio is provided by a source [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:134-152]().

Sources: [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:1-42]()

## System Architecture

The recording system uses a track-based approach where each channel (User and Agent) is managed as a `_Track` instance that places audio segments onto a shared timeline starting at `t0` [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:60-66]().

Title: "RecorderIO System and Code Entity Mapping"
```mermaid
graph TB
    subgraph "livekit.agents.voice.agent_session"
        AgentSession["AgentSession"]
    end
    
    subgraph "livekit.agents.voice.io"
        AudioInput["io.AudioInput"]
        AudioOutput["io.AudioOutput"]
    end
    
    subgraph "livekit.agents.voice.recorder_io.recorder_io"
        RecorderIO["RecorderIO"]
        RecorderAudioInput["RecorderAudioInput"]
        RecorderAudioOutput["RecorderAudioOutput"]
        TrackUser["_Track channel=0"]
        TrackAgent["_Track channel=1"]
        EncodeThread["_encode_thread"]
        DataQueue["_q queue.Queue"]
    end
    
    subgraph "Container & Storage"
        OggFile["PyAV / ffmpeg ogg/opus file"]
    end
    
    AgentSession -->|"manages"| RecorderIO
    AudioInput -->|"wrapped by"| RecorderAudioInput
    AudioOutput -->|"wrapped by"| RecorderAudioOutput
    RecorderAudioInput -->|"pushes _Captured"| DataQueue
    RecorderAudioOutput -->|"pushes _Captured"| DataQueue
    DataQueue -->|"consumed by"| EncodeThread
    EncodeThread -->|"push/resample"| TrackUser
    EncodeThread -->|"push/resample"| TrackAgent
    TrackUser -->|"take()"| EncodeThread
    TrackAgent -->|"take()"| EncodeThread
    EncodeThread -->|"encodes"| OggFile
```

Sources: [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:41-156](), [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:193-244]()

## Core Components

### RecorderIO

The `RecorderIO` class coordinates the entire recording process [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:155-189](). It manages the lifecycle, internal queues, and the background encoding thread [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:166-175]().

| Property / Method | Description |
|----------|-------------|
| `start(output_path)` | Initializes `t0`, starts the write tasks and the background encoding thread [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:179-189](). |
| `aclose()` | Cancels writing, flushes remaining audio until current time, and shuts down the encoder [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:172-174](). |
| `record_input(audio_input)` | Returns a `RecorderAudioInput` that intercepts user frames [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:193-214](). |
| `record_output(audio_output)` | Returns a `RecorderAudioOutput` that intercepts agent frames [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:220-244](). |

Sources: [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:155-244]()

### _Track

The `_Track` class represents one channel of the recording [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:60-66](). It is responsible for resampling incoming audio to the recording's sample rate and placing it correctly on the timeline relative to `t0` [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:63-105]().

- **Resampling**: Automatically creates an `rtc.AudioResampler` if the source frame rate differs from the target recording rate [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:86-92]().
- **Timeline Placement**: Calculates the start sample index using `(started_at - t0) * sample_rate` [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:130]().
- **Gap Filling**: When `take()` is called, it returns a zero-initialized NumPy array (`np.zeros`), adding audio samples only where they were explicitly pushed via `push()` [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:134-152]().

Sources: [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:60-153]()

## Recording Lifecycle

The recorder uses a producer-consumer model via `queue.Queue` [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:166](). Input and output wrappers push `_Captured` objects into the queue, while the background encoding thread consumes them to update `_Track` states and write to disk [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:247-344]().

Title: "Recorder Data Flow and Thread Sequence"
```mermaid
sequenceDiagram
    participant RecorderAudioInput as "RecorderAudioInput"
    participant Queue as "queue.Queue _q"
    participant EncodeThread as "_encode_thread"
    participant Track as "_Track"
    participant Resampler as "rtc.AudioResampler"

    RecorderAudioInput->>Queue: "_q.put(_Captured(...))"
    Queue->>EncodeThread: "_encode_thread consumes item"
    EncodeThread->>Track: "Track.push(started_at, frame)"
    Track->>Resampler: "Resamples or pushes mono_frame"
    Note over Track: "Placements placed on absolute timeline t0"
    Loop WRITE_INTERVAL (2.5s)
        EncodeThread->>Track: "Track.take(start, end)"
        Track-->>EncodeThread: "numpy float32 array silence filled"
    end
```

Sources: [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:60-153](), [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:247-344]()

## Audio Synchronization and Timing

### Temporal Alignment Logic

`RecorderIO` uses a shared `t0` (start time) for both channels [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:63]().

1. **User Input**: Timestamps are based on when the audio arrived at the agent [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:195-214]().
2. **Agent Output**: Timestamps are based on when the playback device reports the audio actually played [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:220-244]().
3. **Resync Tolerance**: If the difference between the expected next sample time and the actual `started_at` time exceeds `RESYNC_TOLERANCE` (0.1s), the track re-anchors to prevent clock drift from sliding the channel [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:34-36](), [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:101-103]().

### Periodic Flushing

The background writer periodically sends `_Flush` sentinels to the encoding thread every `WRITE_INTERVAL` (2.5s) [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:28](). This ensures that even if one source stalls (e.g., the agent isn't speaking), the other source's audio is still committed to disk [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:31-32]().

Sources: [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:25-41](), [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:101-105]()

## File Format and Encoding

### Container and Codec

The system utilizes `av` (PyAV FFmpeg bindings) to handle encoding [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:13]() into OGG Opus files [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:315-325]().

- **Format**: OGG [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:315]()
- **Codec**: `libopus` [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:321]()
- **Sample Rate**: Default 48,000 Hz (Opus native rate) [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:160]()
- **Layout**: Stereo (Channel 0: User, Channel 1: Agent) [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:44-48]()

### Encoding Thread Pipeline

The background encoding thread performs the following steps:
1. **Queue Consumption**: Pulls `_Captured`, `_Flush`, or `_EndRun` items from `_q` [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:247-286]().
2. **Track Updates**: Pushes audio frames into the respective `_Track` instance [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:94-105]().
3. **Stereo Mixing**: When a flush occurs, it calls `take()` on both tracks for the same sample interval [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:134-152]().
4. **Data Conversion**: Stacks the mono NumPy arrays into a stereo array and converts to `s16` format for PyAV encoding [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:330-344]().

Sources: [livekit-agents/livekit/agents/voice/recorder_io/recorder_io.py:247-344]()

## Integration with Session Reports

Recording is integrated into the `AgentSession` lifecycle [livekit-agents/livekit/agents/telemetry/traces.py:82](). When `RecordingOptions` are configured, the session report tracks the recording outputs [livekit-agents/livekit/agents/telemetry/traces.py:113](). The `JobContext` also exposes a `recording_enabled` property [livekit-agents/livekit/agents/job.py:67]().

| Field | Description |
|-------|-------------|
| `audio_recording_path` | Absolute path to the generated OGG file [livekit-agents/livekit/agents/voice/report.py:49-51]() |
| `audio_recording_started_at` | The `t0` timestamp when recording began [livekit-agents/livekit/agents/voice/report.py:52]() |

Sources: [livekit-agents/livekit/agents/telemetry/traces.py:82](), [livekit-agents/livekit/agents/job.py:67](), [livekit-agents/livekit/agents/voice/report.py:49-52]()

---

# Page: Avatar Agents

# Avatar Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/voice/avatar/__init__.py](livekit-agents/livekit/agents/voice/avatar/__init__.py)
- [livekit-agents/livekit/agents/voice/avatar/_datastream_io.py](livekit-agents/livekit/agents/voice/avatar/_datastream_io.py)
- [livekit-agents/livekit/agents/voice/avatar/_queue_io.py](livekit-agents/livekit/agents/voice/avatar/_queue_io.py)
- [livekit-agents/livekit/agents/voice/avatar/_runner.py](livekit-agents/livekit/agents/voice/avatar/_runner.py)
- [livekit-agents/livekit/agents/voice/avatar/_types.py](livekit-agents/livekit/agents/voice/avatar/_types.py)
- [livekit-agents/livekit/agents/voice/room_io/__init__.py](livekit-agents/livekit/agents/voice/room_io/__init__.py)
- [livekit-plugins/livekit-plugins-anam/livekit/plugins/anam/avatar.py](livekit-plugins/livekit-plugins-anam/livekit/plugins/anam/avatar.py)
- [livekit-plugins/livekit-plugins-avatario/livekit/plugins/avatario/avatar.py](livekit-plugins/livekit-plugins-avatario/livekit/plugins/avatario/avatar.py)
- [livekit-plugins/livekit-plugins-avatartalk/livekit/plugins/avatartalk/avatar.py](livekit-plugins/livekit-plugins-avatartalk/livekit/plugins/avatartalk/avatar.py)
- [livekit-plugins/livekit-plugins-bey/livekit/plugins/bey/avatar.py](livekit-plugins/livekit-plugins-bey/livekit/plugins/bey/avatar.py)
- [livekit-plugins/livekit-plugins-bey/pyproject.toml](livekit-plugins/livekit-plugins-bey/pyproject.toml)
- [livekit-plugins/livekit-plugins-bithuman/livekit/plugins/bithuman/__init__.py](livekit-plugins/livekit-plugins-bithuman/livekit/plugins/bithuman/__init__.py)
- [livekit-plugins/livekit-plugins-bithuman/livekit/plugins/bithuman/avatar.py](livekit-plugins/livekit-plugins-bithuman/livekit/plugins/bithuman/avatar.py)
- [livekit-plugins/livekit-plugins-bithuman/livekit/plugins/bithuman/log.py](livekit-plugins/livekit-plugins-bithuman/livekit/plugins/bithuman/log.py)
- [livekit-plugins/livekit-plugins-bithuman/livekit/plugins/bithuman/version.py](livekit-plugins/livekit-plugins-bithuman/livekit/plugins/bithuman/version.py)
- [livekit-plugins/livekit-plugins-bithuman/pyproject.toml](livekit-plugins/livekit-plugins-bithuman/pyproject.toml)
- [livekit-plugins/livekit-plugins-did/livekit/plugins/did/avatar.py](livekit-plugins/livekit-plugins-did/livekit/plugins/did/avatar.py)
- [livekit-plugins/livekit-plugins-keyframe/livekit/plugins/keyframe/avatar.py](livekit-plugins/livekit-plugins-keyframe/livekit/plugins/keyframe/avatar.py)
- [livekit-plugins/livekit-plugins-liveavatar/livekit/plugins/liveavatar/__init__.py](livekit-plugins/livekit-plugins-liveavatar/livekit/plugins/liveavatar/__init__.py)
- [livekit-plugins/livekit-plugins-liveavatar/livekit/plugins/liveavatar/api.py](livekit-plugins/livekit-plugins-liveavatar/livekit/plugins/liveavatar/api.py)
- [livekit-plugins/livekit-plugins-liveavatar/livekit/plugins/liveavatar/avatar.py](livekit-plugins/livekit-plugins-liveavatar/livekit/plugins/liveavatar/avatar.py)
- [livekit-plugins/livekit-plugins-liveavatar/livekit/plugins/liveavatar/log.py](livekit-plugins/livekit-plugins-liveavatar/livekit/plugins/liveavatar/log.py)
- [livekit-plugins/livekit-plugins-liveavatar/tests/test_api.py](livekit-plugins/livekit-plugins-liveavatar/tests/test_api.py)
- [livekit-plugins/livekit-plugins-runway/livekit/plugins/runway/avatar.py](livekit-plugins/livekit-plugins-runway/livekit/plugins/runway/avatar.py)
- [livekit-plugins/livekit-plugins-simli/livekit/plugins/simli/avatar.py](livekit-plugins/livekit-plugins-simli/livekit/plugins/simli/avatar.py)
- [livekit-plugins/livekit-plugins-tavus/livekit/plugins/tavus/avatar.py](livekit-plugins/livekit-plugins-tavus/livekit/plugins/tavus/avatar.py)
- [tests/test_datastream_receiver_lost_trailer.py](tests/test_datastream_receiver_lost_trailer.py)

</details>



The Avatar Agents system provides a framework for building real-time, animated digital humans by synchronizing high-quality video generation with LiveKit's voice agent pipeline. It supports a variety of third-party avatar providers through a plugin architecture and a robust I/O system designed for low-latency audiovisual synchronization.

## Overview and Data Flow

Avatar agents operate by splitting the responsibility between a **Logic Agent** (which handles LLM and TTS) and an **Avatar Runner** (which handles video generation). These two entities communicate via LiveKit's `DataStream` or internal queues to ensure that the visual lip-sync matches the generated audio.

### Data Stream Architecture
The primary mechanism for cloud-based avatars is the `DataStreamAudioOutput`. Instead of playing audio directly to a room, the Logic Agent streams audio bytes and control signals (RPCs) to a remote participant—the avatar worker [livekit-agents/livekit/agents/voice/avatar/_datastream_io.py:30-33]().

### Synchronized Playback Flow
1. **Audio Capture**: The Logic Agent captures audio frames from a TTS engine.
2. **Streaming**: Frames are sent via `rtc.ByteStreamWriter` to the avatar's identity [livekit-agents/livekit/agents/voice/avatar/_datastream_io.py:148-157]().
3. **Video Generation**: The Avatar Runner receives audio, generates corresponding video frames, and uses `rtc.AVSynchronizer` to align them [livekit-agents/livekit/agents/voice/avatar/_runner.py:63-68]().
4. **Feedback Loop**: When the avatar finishes "speaking" the visual frames, it notifies the Logic Agent via a `lk.playback_finished` RPC [livekit-agents/livekit/agents/voice/avatar/_datastream_io.py:20-21]().

**Entity Relationship: Logic Space to Code Space**

| System Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Audio Source** | `DataStreamAudioOutput` | Captures agent TTS and sends to Avatar [livekit-agents/livekit/agents/voice/avatar/_datastream_io.py:30]() |
| **Sync Engine** | `rtc.AVSynchronizer` | Native LiveKit component for aligning A/V tracks [livekit-agents/livekit/agents/voice/avatar/_runner.py:63]() |
| **Video Generator** | `VideoGenerator` | Protocol for plugins to provide raw video frames [livekit-agents/livekit/agents/voice/avatar/_types.py:48]() |
| **Control Signal** | `RPC_CLEAR_BUFFER` | Signal to interrupt avatar mid-speech [livekit-agents/livekit/agents/voice/avatar/_datastream_io.py:19]() |

Title: "Avatar Logic to Code Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Logic Agent Session"]
        B["Remote Avatar Worker"]
    end
    
    subgraph "CodeEntitySpace"
        C["DataStreamAudioOutput_[livekit/agents/voice/avatar/_datastream_io.py]"]
        D["AvatarRunner_[livekit/agents/voice/avatar/_runner.py]"]
        E["rtc.AVSynchronizer_[livekit/agents/voice/avatar/_runner.py]"]
    end
    
    A --> C
    C --> B
    B --> D
    D --> E
```

Sources: [livekit-agents/livekit/agents/voice/avatar/_datastream_io.py:19-58](), [livekit-agents/livekit/agents/voice/avatar/_runner.py:25-70](), [livekit-agents/livekit/agents/voice/avatar/_types.py:48-61]()

## AvatarRunner System

The `AvatarRunner` is the core worker class responsible for generating synchronized avatar video based on received audio. It manages the lifecycle of local tracks and coordinates the flow between an `AudioReceiver` and a `VideoGenerator` [livekit-agents/livekit/agents/voice/avatar/_runner.py:25-39]().

### Implementation Details
* **AV Synchronization**: It uses a 100ms default queue size for the `rtc.AVSynchronizer` to handle network jitter while maintaining lip-sync [livekit-agents/livekit/agents/voice/avatar/_runner.py:43-68]().
* **Lazy Publishing**: By default, it waits until the first frame is pushed before publishing tracks to the room, preventing "black screen" states during initialization [livekit-agents/livekit/agents/voice/avatar/_runner.py:37-38]().
* **Track Attribution**: Avatars often publish on behalf of the main agent using the `ATTRIBUTE_PUBLISH_ON_BEHALF` attribute, allowing the UI to treat them as a single entity [livekit-plugins/livekit-plugins-liveavatar/livekit/plugins/liveavatar/avatar.py:137]() and [livekit-plugins/livekit-plugins-bey/livekit/plugins/bey/avatar.py:107]().

Title: "AvatarRunner Data Pipeline"
```mermaid
graph TD
    subgraph "AvatarRunnerProcess_[live/agents/voice/avatar/_runner.py]"
        A["AudioReceiver.__aiter__"] -- "rtc.AudioFrame" --> B["VideoGenerator.push_audio"]
        B -- "Generate Visuals" --> C["VideoGenerator.__aiter__"]
        C -- "rtc.VideoFrame" --> D["rtc.AVSynchronizer"]
        D -- "Aligned Tracks" --> E["rtc.LocalParticipant.publish_track"]
    end
    
    subgraph "LogicAgentProcess"
        F["AgentSession.output.audio"] -- "DataStream / RPC" --> A
    end
```

Sources: [livekit-agents/livekit/agents/voice/avatar/_runner.py:25-72](), [livekit-agents/livekit/agents/voice/avatar/_runner.py:122-157](), [livekit-plugins/livekit-plugins-liveavatar/livekit/plugins/liveavatar/avatar.py:128-140]()

## Datastream I/O

The `DataStreamAudioOutput` implements the `AudioOutput` interface, allowing it to be dropped into any `AgentSession` [livekit-agents/livekit/agents/voice/avatar/_datastream_io.py:30-53]().

### Key Functions
* **`capture_frame`**: Creates a `ByteStreamWriter` on the fly for a specific `topic` ("lk.audio_stream") and sends audio data to the destination avatar [livekit-agents/livekit/agents/voice/avatar/_datastream_io.py:135-165]().
* **`flush`**: Marks the end of the current audio segment by sending an `AudioSegmentEnd` signal. If `wait_playback_start` is enabled, it also eagerly fires `on_playback_started` if not already done [livekit-agents/livekit/agents/voice/avatar/_datastream_io.py:171-172](), [livekit-agents/livekit/agents/voice/avatar/_queue_io.py:53-59]().
* **`clear_buffer`**: Triggered during interruptions. It sends the `lk.clear_buffer` RPC to the avatar worker to immediately stop video generation [livekit-agents/livekit/agents/voice/avatar/_datastream_io.py:180-191]().
* **`_handle_playback_finished`**: An RPC handler that receives confirmation from the avatar when it has finished rendering the provided audio. This triggers the `PlaybackFinishedEvent` in the Logic Agent [livekit-agents/livekit/agents/voice/avatar/_datastream_io.py:230-246]().

Sources: [livekit-agents/livekit/agents/voice/avatar/_datastream_io.py:135-165](), [livekit-agents/livekit/agents/voice/avatar/_datastream_io.py:171-172](), [livekit-agents/livekit/agents/voice/avatar/_datastream_io.py:180-200](), [livekit-agents/livekit/agents/voice/avatar/_datastream_io.py:230-246](), [livekit-agents/livekit/agents/voice/avatar/_queue_io.py:53-59]()

## Third-Party Avatar Plugins

LiveKit supports multiple avatar providers, categorized by their integration method.

### 1. Provider Comparison Table

| Provider | Plugin Package | Key Class | Implementation Pattern |
| :--- | :--- | :--- | :--- |
| **Tavus** | `livekit-plugins-tavus` | `AvatarSession` | Uses `DataStreamAudioOutput` [livekit-plugins/livekit-plugins-tavus/livekit/plugins/tavus/avatar.py:119]() |
| **Bey** | `livekit-plugins-bey` | `AvatarSession` | Uses `DataStreamAudioOutput` [livekit-plugins/livekit-plugins-bey/livekit/plugins/bey/avatar.py:114]() |
| **Simli** | `livekit-plugins-simli` | `AvatarSession` | Uses `DataStreamAudioOutput` [livekit-plugins/livekit-plugins-simli/livekit/plugins/simli/avatar.py:162]() |
| **Anam** | `livekit-plugins-anam` | `AvatarSession` | Uses `DataStreamAudioOutput` [livekit-plugins/livekit-plugins-anam/livekit/plugins/anam/avatar.py:130]() |
| **LiveAvatar** | `livekit-plugins-liveavatar` | `AvatarSession` | Uses `QueueAudioOutput` for internal coordination [livekit-plugins/livekit-plugins-liveavatar/livekit/plugins/liveavatar/avatar.py:175]() |
| **BitHuman** | `livekit-plugins-bithuman` | `AvatarSession` | Supports Local and Cloud modes [livekit-plugins/livekit-plugins-bithuman/livekit/plugins/bithuman/avatar.py:175-177]() |
| **Lemonslice** | `livekit-plugins-lemonslice` | `AvatarSession` | Uses `DataStreamAudioOutput` with 16kHz audio [livekit-plugins/livekit-plugins-simli/livekit/plugins/simli/avatar.py:162]() |
| **Runway** | `livekit-plugins-runway` | `AvatarSession` | Uses `DataStreamAudioOutput` [livekit-plugins/livekit-plugins-runway/livekit/plugins/runway/avatar.py:119]() |
| **AvatarTalk** | `livekit-plugins-avatartalk` | `AvatarSession` | Uses `DataStreamAudioOutput` [livekit-plugins/livekit-plugins-avatartalk/livekit/plugins/avatartalk/avatar.py:119]() |
| **DID** | `livekit-plugins-did` | `AvatarSession` | Uses `DataStreamAudioOutput` [livekit-plugins/livekit-plugins-did/livekit/plugins/did/avatar.py:119]() |
| **Keyframe** | `livekit-plugins-keyframe` | `AvatarSession` | Uses `DataStreamAudioOutput` [livekit-plugins/livekit-plugins-keyframe/livekit/plugins/keyframe/avatar.py:119]() |
| **Avatar.io** | `livekit-plugins-avatario` | `AvatarSession` | Uses `DataStreamAudioOutput` [livekit-plugins/livekit-plugins-avatario/livekit/plugins/avatario/avatar.py:119]() |

### 2. Provider Integration Details

* **LiveAvatar**: Uses a custom `QueueAudioOutput` to manage audio frames [livekit-plugins/livekit-plugins-liveavatar/livekit/plugins/liveavatar/avatar.py:175-176](). It monitors `agent_state_changed` to stop listening when the agent is idle [livekit-plugins/livekit-plugins-liveavatar/livekit/plugins/liveavatar/avatar.py:168-169]().
* **Tavus**: Requires a `face_id` (formerly `replica_id`) and `pal_id` (formerly `persona_id`) and establishes a conversation using the `TavusAPI` [livekit-plugins/livekit-plugins-tavus/livekit/plugins/tavus/avatar.py:48-53]().
* **BitHuman**: Supports "expression" (dynamic real-time facial expressions) and "essence" (predefined actions) models [livekit-plugins/livekit-plugins-bithuman/livekit/plugins/bithuman/avatar.py:131-139](). It can run in "local" mode using a provided `model_path` [livekit-plugins/livekit-plugins-bithuman/livekit/plugins/bithuman/avatar.py:181-185]().
* **Anam**: Creates a session token and starts the engine session, then replaces the agent's audio tail with a `DataStreamAudioOutput` configured to wait for the video track [livekit-plugins/livekit-plugins-anam/livekit/plugins/anam/avatar.py:113-132](). The `PersonaConfig` and `SessionOptions` dataclasses define how to configure the avatar's appearance and behavior, including video dimensions and AI disclosure settings [livekit-plugins/livekit-plugins-anam/livekit/plugins/anam/types.py:33-66]().

Title: "Avatar Integration Sequence"
```sequence
participant LA as "LogicAgent_[livekit-agents/livekit/agents/voice/avatar/_datastream_io.py]"
participant P as "ProviderAPI_[livekit-plugins/livekit-plugins-tavus/livekit/plugins/tavus/avatar.py]"
participant AW as "AvatarWorker"

LA->P: Create Session (Room URL + Token)
P-->LA: Session ID / Conversation ID
P->AW: Launch Worker
AW->LA: Join Room (identity: "avatar-agent")
LA->AW: DataStream (Audio Bytes)
AW->LA: RPC (lk.playback_finished)
```

Sources: [livekit-plugins/livekit-plugins-tavus/livekit/plugins/tavus/avatar.py:106-126](), [livekit-plugins/livekit-plugins-bey/livekit/plugins/bey/avatar.py:112-118](), [livekit-plugins/livekit-plugins-liveavatar/livekit/plugins/liveavatar/avatar.py:146-179](), [livekit-plugins/livekit-plugins-bithuman/livekit/plugins/bithuman/avatar.py:131-160](), [livekit-plugins/livekit-plugins-simli/livekit/plugins/simli/avatar.py:162](), [livekit-plugins/livekit-plugins-anam/livekit/plugins/anam/avatar.py:113-132](), [livekit-plugins/livekit-plugins-anam/livekit/plugins/anam/types.py:33-66](), [livekit-plugins/livekit-plugins-runway/livekit/plugins/runway/avatar.py:119](), [livekit-plugins/livekit-plugins-avatartalk/livekit/plugins/avatartalk/avatar.py:119](), [livekit-plugins/livekit-plugins-did/livekit/plugins/did/avatar.py:119](), [livekit-plugins/livekit-plugins-keyframe/livekit/plugins/keyframe/avatar.py:119](), [livekit-plugins/livekit-plugins-avatario/livekit/plugins/avatario/avatar.py:119]()

## Interruption Handling

Handling interruptions in avatars is critical for realism. When the `AgentSession` detects user speech (interruption), it must clear the visual buffer of the avatar.

1. **Logic Agent**: Calls `session.output.audio.clear_buffer()` which triggers the RPC [livekit-agents/livekit/agents/voice/avatar/_datastream_io.py:180]().
2. **RPC**: `DataStreamAudioOutput` sends `lk.clear_buffer` to the avatar participant [livekit-agents/livekit/agents/voice/avatar/_datastream_io.py:193-197]().
3. **Avatar Runner**: Receives RPC notification, calls `video_gen.clear_buffer()`, and resets the internal state [livekit-agents/livekit/agents/voice/avatar/_runner.py:164-171]().
4. **Notification**: The runner notifies the logic agent that playback was interrupted via `notify_playback_finished(interrupted=True)` [livekit-agents/livekit/agents/voice/avatar/_runner.py:173-177]().

Sources: [livekit-agents/livekit/agents/voice/avatar/_datastream_io.py:180-200](), [livekit-agents/livekit/agents/voice/avatar/_runner.py:164-185](), [livekit-agents/livekit/agents/voice/avatar/_queue_io.py:62-69]()

---

# Page: AI Model Providers

# AI Model Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-plugins/livekit-plugins-anthropic/pyproject.toml](livekit-plugins/livekit-plugins-anthropic/pyproject.toml)
- [livekit-plugins/livekit-plugins-assemblyai/pyproject.toml](livekit-plugins/livekit-plugins-assemblyai/pyproject.toml)
- [livekit-plugins/livekit-plugins-aws/pyproject.toml](livekit-plugins/livekit-plugins-aws/pyproject.toml)
- [livekit-plugins/livekit-plugins-azure/pyproject.toml](livekit-plugins/livekit-plugins-azure/pyproject.toml)
- [livekit-plugins/livekit-plugins-bey/README.md](livekit-plugins/livekit-plugins-bey/README.md)
- [livekit-plugins/livekit-plugins-bey/livekit/plugins/bey/__init__.py](livekit-plugins/livekit-plugins-bey/livekit/plugins/bey/__init__.py)
- [livekit-plugins/livekit-plugins-cartesia/pyproject.toml](livekit-plugins/livekit-plugins-cartesia/pyproject.toml)
- [livekit-plugins/livekit-plugins-clova/livekit/plugins/clova/version.py](livekit-plugins/livekit-plugins-clova/livekit/plugins/clova/version.py)
- [livekit-plugins/livekit-plugins-clova/pyproject.toml](livekit-plugins/livekit-plugins-clova/pyproject.toml)
- [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/__init__.py](livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/__init__.py)
- [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/models.py](livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/models.py)
- [livekit-plugins/livekit-plugins-deepgram/pyproject.toml](livekit-plugins/livekit-plugins-deepgram/pyproject.toml)
- [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/__init__.py](livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/__init__.py)
- [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/models.py](livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/models.py)
- [livekit-plugins/livekit-plugins-elevenlabs/pyproject.toml](livekit-plugins/livekit-plugins-elevenlabs/pyproject.toml)
- [livekit-plugins/livekit-plugins-google/livekit/plugins/google/__init__.py](livekit-plugins/livekit-plugins-google/livekit/plugins/google/__init__.py)
- [livekit-plugins/livekit-plugins-google/livekit/plugins/google/models.py](livekit-plugins/livekit-plugins-google/livekit/plugins/google/models.py)
- [livekit-plugins/livekit-plugins-google/pyproject.toml](livekit-plugins/livekit-plugins-google/pyproject.toml)
- [livekit-plugins/livekit-plugins-minimal/pyproject.toml](livekit-plugins/livekit-plugins-minimal/pyproject.toml)
- [livekit-plugins/livekit-plugins-nltk/pyproject.toml](livekit-plugins/livekit-plugins-nltk/pyproject.toml)
- [livekit-plugins/livekit-plugins-openai/pyproject.toml](livekit-plugins/livekit-plugins-openai/pyproject.toml)
- [livekit-plugins/livekit-plugins-silero/README.md](livekit-plugins/livekit-plugins-silero/README.md)
- [livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/__init__.py](livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/__init__.py)
- [tests/test_plugin_elevenlabs_tts.py](tests/test_plugin_elevenlabs_tts.py)

</details>



This page provides an overview of the plugin ecosystem that enables LiveKit Agents to integrate with over 60 AI service providers. It explains the core abstraction layers, plugin package organization, initialization patterns, and resilience mechanisms.

As a parent page, this overview introduces the modular architecture. For deep technical details on specific providers and advanced patterns, refer to the child pages:
- [LLM Providers](#5.1) — Document LLM plugin architecture, including OpenAI, Google, Anthropic, AWS Bedrock, MistralAI, Groq, Cerebras, Perplexity, FireworksAI and others, with chat streaming and tool calling
- [Speech-to-Text Providers](#5.2) — Document STT plugin implementations across all providers, streaming architecture, event types, and the MultiSpeakerAdapter for diarization
- [Text-to-Speech Providers](#5.3) — Document TTS plugin implementations across all providers, streaming vs chunked synthesis, connection pooling, and expressive markup tags
- [Realtime Models](#5.4) — Explain the RealtimeModel abstraction for low-latency streaming models (OpenAI Realtime, Google Live API, AWS Nova Sonic, Ultravox, xAI, Phonic, NVIDIA), including bidirectional streaming and session management
- [VAD and Utilities](#5.5) — Document VAD plugins (Silero, Krisp), turn detection utilities (EOU model, multilingual), tokenization utilities (NLTK, BlingFire), browser plugin, and other helpers
- [Plugin Adapters and Patterns](#5.6) — Explain adapter patterns including FallbackAdapter, StreamAdapter, connection pooling strategies, and the LangChain/LangGraph integration
- [LiveKit Cloud Inference Gateway](#5.7) — Document the inference module that routes LLM/STT/TTS requests through the LiveKit Cloud agent gateway, including model aliases, access token generation, and the InferenceRunner architecture

---

## Provider Abstraction Layer

The LiveKit Agents framework defines abstract base classes in the core package that individual plugins implement. This abstraction layer ensures that agent orchestration logic remains completely decoupled from specific vendor SDKs, allowing developers to switch providers by updating initialization parameters or configuration settings.

The framework standardizes interactions across several modality classes:
- **`LLM`**: Interface for chat completions, streaming responses, and tool/function calling.
- **`STT`**: Interface for speech-to-text transcription supporting both batch and continuous streaming.
- **`TTS`**: Interface for text-to-speech synthesis supporting chunked HTTP streaming or bidirectional WebSocket streams.
- **`VAD`**: Voice activity detection interface for locating speech segments within raw audio buffers.
- **`RealtimeModel`**: Low-latency, bidirectional streaming interface for native audio-to-audio models.

**Provider Implementation Mapping**
```mermaid
graph TD
    subgraph "Core Abstractions"
        LLM["LLMInterface"]
        STT["STTInterface"]
        TTS["TTSInterface"]
        VAD["VADInterface"]
        RealtimeModel["RealtimeModelInterface"]
    end

    subgraph "livekit-plugins-openai"
        OAI_LLM["OpenAILLM"]
        OAI_STT["OpenAISTT"]
        OAI_TTS["OpenAITTS"]
    end

    subgraph "livekit-plugins-google"
        G_LLM["GoogleLLM"]
        G_STT["GoogleSTT"]
        G_TTS["GoogleTTS"]
    end

    subgraph "livekit-plugins-aws"
        AWS_LLM["AWSBedrockLLM"]
        AWS_STT["AWSTranscribeSTT"]
        AWS_TTS["AWSPollyTTS"]
    end

    subgraph "livekit-plugins-elevenlabs"
        EL_STT["ElevenLabsSTT"]
        EL_TTS["ElevenLabsTTS"]
    end

    LLM --- OAI_LLM
    LLM --- G_LLM
    LLM --- AWS_LLM

    STT --- OAI_STT
    STT --- G_STT
    STT --- AWS_STT
    STT --- EL_STT

    TTS --- OAI_TTS
    TTS --- G_TTS
    TTS --- AWS_TTS
    TTS --- EL_TTS
```
Sources:
[livekit-plugins/livekit-plugins-google/pyproject.toml:6-35]()
[livekit-plugins/livekit-plugins-aws/pyproject.toml:6-32]()
[livekit-plugins/livekit-plugins-openai/pyproject.toml:6-28]()
[livekit-plugins/livekit-plugins-elevenlabs/__init__.py:20-22]()

---

## Plugin Architecture and Versioning

To maintain a lightweight core, integrations are distributed as separate packages under the `livekit-plugins-*` namespace. Each plugin package declares dependencies on `livekit-agents` and adheres to a synchronized versioning strategy across the entire repository.

For example, the `livekit-plugins-google` package provides integrations for Google Cloud services [livekit-plugins/livekit-plugins-google/pyproject.toml:6-8](), while `livekit-plugins-aws` handles AWS services [livekit-plugins/livekit-plugins-aws/pyproject.toml:6-8](). Similarly, `livekit-plugins-openai` integrates with OpenAI [livekit-plugins/livekit-plugins-openai/pyproject.toml:6-8](), `livekit-plugins-anthropic` with Anthropic [livekit-plugins/livekit-plugins-anthropic/pyproject.toml:6-8](), `livekit-plugins-azure` with Azure [livekit-plugins/livekit-plugins-azure/pyproject.toml:6-8](), `livekit-plugins-elevenlabs` with ElevenLabs [livekit-plugins/livekit-plugins-elevenlabs/__init__.py:15-18](), and `livekit-plugins-deepgram` with Deepgram [livekit-plugins/livekit-plugins-deepgram/pyproject.toml:6-8](). Other plugins include `assemblyai`, `clova`, `cartesia`, `nltk`, `silero`, and `bey` [livekit-plugins/livekit-plugins-assemblyai/pyproject.toml:6-8](), [livekit-plugins/livekit-plugins-clova/pyproject.toml:6-8](), [livekit-plugins/livekit-plugins-cartesia/pyproject.toml:6-8](), [livekit-plugins/livekit-plugins-nltk/pyproject.toml:6-8](), [livekit-plugins/livekit-plugins-silero/README.md:1-1](), [livekit-plugins/livekit-plugins-bey/README.md:1-1]().

Each plugin package defines its own set of supported models and languages, such as `SpeechModels`, `SpeechLanguages`, and `ChatModels` for Google [livekit-plugins/livekit-plugins-google/livekit/plugins/google/models.py:5-218](), `TTSModels` for ElevenLabs [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/models.py:3-13](), and `DeepgramModels`, `DeepgramLanguages`, `TTSModels` for Deepgram [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/models.py:3-145]().

For details on specific provider packages, see [LLM Providers](#5.1), [Speech-to-Text Providers](#5.2), and [Text-to-Speech Providers](#5.3).

Sources:
[livekit-plugins/livekit-plugins-google/pyproject.toml:24-35]()
[livekit-plugins/livekit-plugins-aws/pyproject.toml:25-32]()
[livekit-plugins/livekit-plugins-openai/pyproject.toml:24-28]()
[livekit-plugins/livekit-plugins-anthropic/pyproject.toml:24-28]()
[livekit-plugins/livekit-plugins-azure/pyproject.toml:24-27]()
[livekit-plugins/livekit-plugins-elevenlabs/__init__.py:15-18]()
[livekit-plugins/livekit-plugins-deepgram/pyproject.toml:6-8]()
[livekit-plugins/livekit-plugins-assemblyai/pyproject.toml:6-8]()
[livekit-plugins/livekit-plugins-clova/pyproject.toml:6-8]()
[livekit-plugins/livekit-plugins-cartesia/pyproject.toml:6-8]()
[livekit-plugins/livekit-plugins-nltk/pyproject.toml:6-8]()
[livekit-plugins/livekit-plugins-silero/README.md:1-1]()
[livekit-plugins/livekit-plugins-bey/README.md:1-1]()
[livekit-plugins/livekit-plugins-google/livekit/plugins/google/models.py:5-218]()
[livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/models.py:3-13]()
[livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/models.py:3-145]()

---

## Resiliency, Adapters, and Initialization

Plugins support advanced initialization patterns and resilience wrappers to minimize latency and guarantee high availability in production voice pipelines:

- **Pre-warming**: Providers implement connection pre-warming to perform DNS lookups and TLS handshakes prior to the initial request, reducing time-to-first-token (TTFT).
- **Stream Adapters**: Providers utilize adapters to bridge modalities—such as wrapping a chunked synthesis TTS provider into a streaming interface [livekit-plugins/livekit-plugins-aws/pyproject.toml:35-42](). For further details, see [Plugin Adapters and Patterns](#5.6).
- **Fallback Adapters**: Built-in fallback wrappers automatically handle provider failures by routing requests to backup instances across different vendors or regions.

Sources: [livekit-plugins/livekit-plugins-aws/pyproject.toml:25-60]()

---

# Page: LLM Providers

# LLM Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/llm/_provider_format/mistralai.py](livekit-agents/livekit/agents/llm/_provider_format/mistralai.py)
- [livekit-agents/livekit/agents/llm/_provider_format/openai.py](livekit-agents/livekit/agents/llm/_provider_format/openai.py)
- [livekit-agents/livekit/agents/llm/llm.py](livekit-agents/livekit/agents/llm/llm.py)
- [livekit-plugins/livekit-plugins-anthropic/livekit/plugins/anthropic/llm.py](livekit-plugins/livekit-plugins-anthropic/livekit/plugins/anthropic/llm.py)
- [livekit-plugins/livekit-plugins-anthropic/livekit/plugins/anthropic/tools.py](livekit-plugins/livekit-plugins-anthropic/livekit/plugins/anthropic/tools.py)
- [livekit-plugins/livekit-plugins-anthropic/livekit/plugins/anthropic/utils.py](livekit-plugins/livekit-plugins-anthropic/livekit/plugins/anthropic/utils.py)
- [livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/llm.py](livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/llm.py)
- [livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/models.py](livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/models.py)
- [livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/stt.py](livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/stt.py)
- [livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/tts.py](livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/tts.py)
- [livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/utils.py](livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/utils.py)
- [livekit-plugins/livekit-plugins-azure/livekit/plugins/azure/__init__.py](livekit-plugins/livekit-plugins-azure/livekit/plugins/azure/__init__.py)
- [livekit-plugins/livekit-plugins-azure/livekit/plugins/azure/responses/__init__.py](livekit-plugins/livekit-plugins-azure/livekit/plugins/azure/responses/__init__.py)
- [livekit-plugins/livekit-plugins-azure/livekit/plugins/azure/responses/llm.py](livekit-plugins/livekit-plugins-azure/livekit/plugins/azure/responses/llm.py)
- [livekit-plugins/livekit-plugins-google/livekit/plugins/google/llm.py](livekit-plugins/livekit-plugins-google/livekit/plugins/google/llm.py)
- [livekit-plugins/livekit-plugins-google/livekit/plugins/google/tools.py](livekit-plugins/livekit-plugins-google/livekit/plugins/google/tools.py)
- [livekit-plugins/livekit-plugins-google/livekit/plugins/google/utils.py](livekit-plugins/livekit-plugins-google/livekit/plugins/google/utils.py)
- [livekit-plugins/livekit-plugins-minimal/README.md](livekit-plugins/livekit-plugins-minimal/README.md)
- [livekit-plugins/livekit-plugins-minimal/livekit/plugins/minimal/__init__.py](livekit-plugins/livekit-plugins-minimal/livekit/plugins/minimal/__init__.py)
- [livekit-plugins/livekit-plugins-mistralai/README.md](livekit-plugins/livekit-plugins-mistralai/README.md)
- [livekit-plugins/livekit-plugins-mistralai/livekit/plugins/mistralai/__init__.py](livekit-plugins/livekit-plugins-mistralai/livekit/plugins/mistralai/__init__.py)
- [livekit-plugins/livekit-plugins-mistralai/livekit/plugins/mistralai/llm.py](livekit-plugins/livekit-plugins-mistralai/livekit/plugins/mistralai/llm.py)
- [livekit-plugins/livekit-plugins-mistralai/livekit/plugins/mistralai/models.py](livekit-plugins/livekit-plugins-mistralai/livekit/plugins/mistralai/models.py)
- [livekit-plugins/livekit-plugins-mistralai/livekit/plugins/mistralai/stt.py](livekit-plugins/livekit-plugins-mistralai/livekit/plugins/mistralai/stt.py)
- [livekit-plugins/livekit-plugins-mistralai/livekit/plugins/mistralai/tools.py](livekit-plugins/livekit-plugins-mistralai/livekit/plugins/mistralai/tools.py)
- [livekit-plugins/livekit-plugins-mistralai/livekit/plugins/mistralai/tts.py](livekit-plugins/livekit-plugins-mistralai/livekit/plugins/mistralai/tts.py)
- [livekit-plugins/livekit-plugins-nltk/livekit/plugins/nltk/__init__.py](livekit-plugins/livekit-plugins-nltk/livekit/plugins/nltk/__init__.py)
- [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/__init__.py](livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/__init__.py)
- [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/llm.py](livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/llm.py)
- [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/models.py](livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/models.py)
- [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/responses/llm.py](livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/responses/llm.py)
- [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/tools.py](livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/tools.py)
- [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/utils.py](livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/utils.py)
- [livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/responses/__init__.py](livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/responses/__init__.py)
- [livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/responses/llm.py](livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/responses/llm.py)
- [tests/test_google_thought_signatures.py](tests/test_google_thought_signatures.py)
- [tests/test_llm.py](tests/test_llm.py)
- [tests/test_plugin_anthropic.py](tests/test_plugin_anthropic.py)
- [tests/test_plugin_aws_stt.py](tests/test_plugin_aws_stt.py)
- [tests/test_plugin_google_llm.py](tests/test_plugin_google_llm.py)
- [tests/test_plugin_openai_responses.py](tests/test_plugin_openai_responses.py)
- [tests/test_plugin_openai_websocket_urls.py](tests/test_plugin_openai_websocket_urls.py)

</details>



This page documents the LLM plugin architecture and integrations available in LiveKit Agents. These providers implement the abstract `llm.LLM` interface [livekit-agents/livekit/agents/llm/llm.py:115-119](), allowing agents to use various language models with a consistent API for chat streaming and tool calling.

## Provider Architecture

All LLM providers inherit from the abstract base class `llm.LLM` [livekit-agents/livekit/agents/llm/llm.py:115-119]() and return an `llm.LLMStream` object when executing the `chat()` method [livekit-agents/livekit/agents/llm/llm.py:159-168](). This abstraction layer decouples core voice and conversation orchestration logic from vendor-specific APIs, supporting over 60 providers through native plugins or OpenAI-compatible adapters.

### Entity Relationship Diagram (Code Entity Space)

The following diagram bridges the abstract natural language concepts of language model providers to their precise Python class definitions and source modules within the codebase.

```mermaid
graph TB
    subgraph "Core Abstract Layer"
        BaseLLM["llm.LLM <br/>(livekit-agents/livekit/agents/llm/llm.py)"]
        BaseStream["llm.LLMStream <br/>(livekit-agents/livekit/agents/inference/llm.py)"]
    end

    subgraph "OpenAI Plugin"
        OpenAILLM["openai.LLM <br/>(livekit-plugins-openai/livekit/plugins/openai/llm.py)"]
        OpenAIWS["_ResponsesWebsocket <br/>(livekit-plugins-openai/livekit/plugins/openai/responses/llm.py)"]
    end

    subgraph "Google Plugin"
        GoogleLLM["google.LLM <br/>(livekit-plugins-google/livekit/plugins/google/llm.py)"]
    end

    subgraph "Anthropic Plugin"
        AnthropicLLM["anthropic.LLM <br/>(livekit-plugins-anthropic/livekit/plugins/anthropic/llm.py)"]
    end

    subgraph "AWS Bedrock Plugin"
        AWSLLM["aws.LLM <br/>(livekit-plugins-aws/livekit/plugins/aws/llm.py)"]
    end

    BaseLLM -->|implements| OpenAILLM
    BaseLLM -->|implements| GoogleLLM
    BaseLLM -->|implements| AnthropicLLM
    BaseLLM -->|implements| AWSLLM
    
    OpenAILLM -->|uses websocket transport| OpenAIWS
```

Sources: [livekit-agents/livekit/agents/llm/llm.py:115-168](), [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/llm.py:88-92](), [livekit-plugins/livekit-plugins-google/livekit/plugins/google/llm.py:132-136](), [livekit-plugins/livekit-plugins-anthropic/livekit/plugins/anthropic/llm.py:63-67](), [livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/llm.py:79-83](), [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/responses/llm.py:61-64]()

---

## OpenAI Provider and Compatible Gateways

The OpenAI plugin (`livekit-plugins-openai`) provides access to GPT series models and serves as the bridge for numerous OpenAI-compatible inference providers [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/llm.py:88-176]().

### Configuration Options

The `openai.LLM` class accepts configuration parameters managed through `_LLMOptions`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `str \| ChatModels` | `"gpt-4.1"` | Model identifier [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/llm.py:92]() |
| `api_key` | `str` | `OPENAI_API_KEY` env var | API authentication key [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/llm.py:93]() |
| `base_url` | `str` | Not given | Custom API endpoint URL [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/llm.py:94]() |
| `temperature` | `float` | Not given | Sampling temperature [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/llm.py:99]() |
| `max_completion_tokens` | `int` | Not given | Max tokens for completion [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/llm.py:105]() |
| `parallel_tool_calls` | `bool` | Not given | Enable parallel tool invocations [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/llm.py:101]() |
| `tool_choice` | `ToolChoice` | Not given | Tool selection constraint [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/llm.py:102]() |
| `reasoning_effort` | `ReasoningEffort` | Model-dependent | Effort level for reasoning models [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/llm.py:109]() |

Sources: [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/llm.py:66-151]()

### Supported Compatible Gateways

Through OpenAI-compatible parameter normalization, the plugin supports models from Cerebras, DeepSeek, Groq, MistralAI, Perplexity, FireworksAI, xAI, Nebius, Together, and others as defined in `ChatModels` and vendor groupings [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/models.py:22-169]().

Sources: [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/models.py:22-169]()

---

## OpenAI Responses API (WebSocket)

For low-latency interactions, the OpenAI plugin implements `_ResponsesWebsocket` [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/responses/llm.py:61](). It coordinates persistent WebSocket connections via an internal `ConnectionPool` targeting `wss://api.openai.com/v1/responses` [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/responses/llm.py:53-83]().

```mermaid
graph TB
    subgraph "livekit.plugins.openai.responses.llm"
        WSClient["_ResponsesWebsocket"]
        Pool["utils.ConnectionPool"]
        AIO["aiohttp.ClientWebSocketResponse"]
    end

    WSClient -->|manages| Pool
    Pool -->|acquires and validates| AIO
    AIO -->|streams events| WSClient
```

Sources: [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/responses/llm.py:61-110]()

---

## Google (Gemini & Vertex) Provider

The Google plugin (`livekit-plugins-google`) integrates with both the Gemini API and Vertex AI via the `google-genai` SDK [livekit-plugins/livekit-plugins-google/livekit/plugins/google/llm.py:26-150]().

### Reasoning and Multi-Turn Signatures

Gemini models handle multi-turn function calls via `thought_signatures` [livekit-plugins/livekit-plugins-google/livekit/plugins/google/llm.py:86-91](). The helper function `_requires_thought_signatures()` checks model versions (such as Gemini 2.5+ or Gemini 3) to ensure response signatures are preserved across conversation turns [livekit-plugins/livekit-plugins-google/livekit/plugins/google/llm.py:86-97]().

Sources: [livekit-plugins/livekit-plugins-google/livekit/plugins/google/llm.py:44-97]()

---

## Anthropic (Claude) Provider

The Anthropic plugin (`livekit-plugins-anthropic`) provides integration with Claude models, supporting prompt caching and strict schema validations [livekit-plugins/livekit-plugins-anthropic/livekit/plugins/anthropic/llm.py:63-140]().

- **Prompt Caching**: Enabled via `caching="ephemeral"`, caching system prompts, tools, and history [livekit-plugins/livekit-plugins-anthropic/livekit/plugins/anthropic/llm.py:77-119]().
- **Prefill Constraints**: Claude 4.6+ models disable assistant message prefilling, checked dynamically via `_model_disables_prefill()` [livekit-plugins/livekit-plugins-anthropic/livekit/plugins/anthropic/llm.py:44-46]().

Sources: [livekit-plugins/livekit-plugins-anthropic/livekit/plugins/anthropic/llm.py:44-119]()

---

## AWS Bedrock Provider

The AWS Bedrock plugin (`livekit-plugins-aws`) communicates via the Converse API (`converse_stream`) supporting models such as Amazon Nova and Claude [livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/llm.py:40-103](). 

Sampling parameters (like temperature and top_p) are validated against models known to reject them (e.g., specific Claude Opus/Sonnet versions) using `_model_rejects_sampling_params()` to prevent API `ValidationException` errors [livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/llm.py:46-64]().

Sources: [livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/llm.py:40-103]()

---

## Tool Calling Architecture

Tool declarations are centralized in `llm.ToolContext` and translated into provider-specific schemas [livekit-agents/livekit/agents/llm/llm.py:32-35]().

### Tool Translation Pipeline (Code Entity Space)

```mermaid
graph TB
    subgraph "Tool Context"
        TC["llm.ToolContext <br/>(livekit-agents/livekit/agents/llm/tool_context.py)"]
    end

    subgraph "Plugin Translators"
        OAI["OpenAI Tool Mapper <br/>(livekit-plugins-openai/livekit/plugins/openai/tools.py)"]
        Google["create_tools_config() <br/>(livekit-plugins-google/livekit/plugins/google/utils.py)"]
        AWS["AWS Converse Mapper <br/>(livekit-plugins-aws/livekit/plugins/aws/llm.py)"]
    end

    TC -->|parse_function_tools| OAI
    TC -->|parse_function_tools| Google
    TC -->|parse_function_tools| AWS
```

Sources: [livekit-agents/livekit/agents/llm/llm.py:32-35](), [livekit-plugins/livekit-plugins-google/livekit/plugins/google/utils.py:21-46]()

---

## Data Flow: Chat Streaming

The `LLMStream` manages asynchronous chunk generation, error handling, and telemetry collection [livekit-agents/livekit/agents/llm/llm.py:115-205]().

```mermaid
sequenceDiagram
    participant App as "Agent Code"
    participant LLM as "llm.LLM"
    participant Stream as "llm.LLMStream"
    participant Provider as "Vendor API Client"

    App->>LLM: chat(chat_ctx, tools)
    LLM->>Stream: instantiates stream
    Stream->>Provider: initiates streaming request
    Provider-->>Stream: yields response chunks
    Stream-->>App: AsyncIterator[ChatChunk]
```

Sources: [livekit-agents/livekit/agents/llm/llm.py:159-205]()

---

# Page: Speech-to-Text Providers

# Speech-to-Text Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/playground.yaml](examples/playground.yaml)
- [livekit-agents/livekit/agents/stt/__init__.py](livekit-agents/livekit/agents/stt/__init__.py)
- [livekit-agents/livekit/agents/stt/stream_adapter.py](livekit-agents/livekit/agents/stt/stream_adapter.py)
- [livekit-agents/livekit/agents/stt/stt.py](livekit-agents/livekit/agents/stt/stt.py)
- [livekit-agents/livekit/agents/tts/__init__.py](livekit-agents/livekit/agents/tts/__init__.py)
- [livekit-plugins/livekit-plugins-assemblyai/livekit/plugins/assemblyai/stt.py](livekit-plugins/livekit-plugins-assemblyai/livekit/plugins/assemblyai/stt.py)
- [livekit-plugins/livekit-plugins-avatartalk/livekit/plugins/avatartalk/api.py](livekit-plugins/livekit-plugins-avatartalk/livekit/plugins/avatartalk/api.py)
- [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/stt.py](livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/stt.py)
- [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/stt_v2.py](livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/stt_v2.py)
- [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/_utils.py](livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/_utils.py)
- [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/stt.py](livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/stt.py)
- [livekit-plugins/livekit-plugins-gladia/README.md](livekit-plugins/livekit-plugins-gladia/README.md)
- [livekit-plugins/livekit-plugins-gladia/livekit/plugins/gladia/models.py](livekit-plugins/livekit-plugins-gladia/livekit/plugins/gladia/models.py)
- [livekit-plugins/livekit-plugins-gladia/livekit/plugins/gladia/stt.py](livekit-plugins/livekit-plugins-gladia/livekit/plugins/gladia/stt.py)
- [livekit-plugins/livekit-plugins-google/livekit/plugins/google/stt.py](livekit-plugins/livekit-plugins-google/livekit/plugins/google/stt.py)
- [livekit-plugins/livekit-plugins-liveavatar/livekit/plugins/liveavatar/py.typed](livekit-plugins/livekit-plugins-liveavatar/livekit/plugins/liveavatar/py.typed)
- [livekit-plugins/livekit-plugins-lmnt/livekit/plugins/lmnt/tts.py](livekit-plugins/livekit-plugins-lmnt/livekit/plugins/lmnt/tts.py)
- [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/stt.py](livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/stt.py)
- [livekit-plugins/livekit-plugins-sarvam/livekit/plugins/sarvam/stt.py](livekit-plugins/livekit-plugins-sarvam/livekit/plugins/sarvam/stt.py)
- [livekit-plugins/livekit-plugins-sarvam/livekit/plugins/sarvam/tts.py](livekit-plugins/livekit-plugins-sarvam/livekit/plugins/sarvam/tts.py)
- [livekit-plugins/livekit-plugins-sarvam/tests/test_language_probability.py](livekit-plugins/livekit-plugins-sarvam/tests/test_language_probability.py)
- [livekit-plugins/livekit-plugins-sarvam/tests/test_speech_timing.py](livekit-plugins/livekit-plugins-sarvam/tests/test_speech_timing.py)
- [livekit-plugins/livekit-plugins-soniox/README.md](livekit-plugins/livekit-plugins-soniox/README.md)
- [livekit-plugins/livekit-plugins-soniox/livekit/plugins/soniox/__init__.py](livekit-plugins/livekit-plugins-soniox/livekit/plugins/soniox/__init__.py)
- [livekit-plugins/livekit-plugins-soniox/livekit/plugins/soniox/log.py](livekit-plugins/livekit-plugins-soniox/livekit/plugins/soniox/log.py)
- [livekit-plugins/livekit-plugins-soniox/livekit/plugins/soniox/py.typed](livekit-plugins/livekit-plugins-soniox/livekit/plugins/soniox/py.typed)
- [livekit-plugins/livekit-plugins-soniox/livekit/plugins/soniox/stt.py](livekit-plugins/livekit-plugins-soniox/livekit/plugins/soniox/stt.py)
- [livekit-plugins/livekit-plugins-speechmatics/README.md](livekit-plugins/livekit-plugins-speechmatics/README.md)
- [livekit-plugins/livekit-plugins-speechmatics/livekit/plugins/speechmatics/__init__.py](livekit-plugins/livekit-plugins-speechmatics/livekit/plugins/speechmatics/__init__.py)
- [livekit-plugins/livekit-plugins-speechmatics/livekit/plugins/speechmatics/stt.py](livekit-plugins/livekit-plugins-speechmatics/livekit/plugins/speechmatics/stt.py)
- [livekit-plugins/livekit-plugins-speechmatics/livekit/plugins/speechmatics/utils.py](livekit-plugins/livekit-plugins-speechmatics/livekit/plugins/speechmatics/utils.py)
- [livekit-plugins/livekit-plugins-spitch/livekit/plugins/spitch/__init__.py](livekit-plugins/livekit-plugins-spitch/livekit/plugins/spitch/__init__.py)
- [livekit-plugins/livekit-plugins-spitch/livekit/plugins/spitch/stt.py](livekit-plugins/livekit-plugins-spitch/livekit/plugins/spitch/stt.py)
- [livekit-plugins/livekit-plugins-spitch/livekit/plugins/spitch/tts.py](livekit-plugins/livekit-plugins-spitch/livekit/plugins/spitch/tts.py)
- [tests/test_inference_stt_context.py](tests/test_inference_stt_context.py)
- [tests/test_plugin_assemblyai_stt.py](tests/test_plugin_assemblyai_stt.py)
- [tests/test_plugin_deepgram_stt.py](tests/test_plugin_deepgram_stt.py)
- [tests/test_plugin_elevenlabs_stt.py](tests/test_plugin_elevenlabs_stt.py)
- [tests/test_plugin_soniox_stt.py](tests/test_plugin_soniox_stt.py)
- [tests/test_plugin_speechmatics_stt.py](tests/test_plugin_speechmatics_stt.py)
- [tests/test_stt.py](tests/test_stt.py)

</details>



## Purpose and Scope

This page documents the Speech-to-Text (STT) provider plugin system in the LiveKit Agents framework. STT providers convert audio streams into text transcriptions, supporting both real-time streaming transcription and batch recognition. This documentation covers the core STT abstraction, provider implementations (including Deepgram, Google, OpenAI, Azure, AssemblyAI, AWS Transcribe, ElevenLabs, Speechmatics, Gladia, Soniox, Telnyx, Sarvam, Spitch, RTZR, SimpliSmart, Baseten, Clova, Fal, SmallestAI, Gradium, SLNG, Gnani, MistralAI, and FireworksAI), streaming architecture, event types, and the `MultiSpeakerAdapter` for diarization.

For LLM providers, see [LLM Providers](5.1). For TTS providers, see [Text-to-Speech Providers](5.3). For realtime streaming models that combine STT, LLM, and TTS, see [Realtime Models](5.4).

Sources: [livekit-agents/livekit/agents/stt/stt.py:1-35]()

## Core STT Abstraction

The STT abstraction is defined in [livekit-agents/livekit/agents/stt/stt.py:157-385](). All STT providers inherit from the `stt.STT` base class and implement the `_recognize_impl` method for batch recognition and optionally provide a `stream()` method for real-time transcription.

### STT Class Hierarchy and Data Flow

The following diagram associates the abstract system components with their corresponding Python classes and data structures.

```mermaid
classDiagram
    class STT {
        +STTCapabilities _capabilities
        +str _label
        +recognize(buffer, language, conn_options) SpeechEvent
        +stream(language, conn_options) SpeechStream
        -_recognize_impl(buffer, language, conn_options) SpeechEvent*
    }

    class STTCapabilities {
        +bool streaming
        +bool interim_results
        +bool diarization
        +Literal["word","chunk",False] aligned_transcript
        +bool offline_recognize
        +bool keyterms
        +bool chat_context
    }

    class SpeechEvent {
        +SpeechEventType type
        +str request_id
        +list~SpeechData~ alternatives
        +RecognitionUsage recognition_usage
        +float speech_start_time
        +float speech_end_time
    }

    class SpeechData {
        +LanguageCode language
        +str text
        +float start_time
        +float end_time
        +float confidence
        +str speaker_id
        +list~TimedString~ words
        +list~LanguageCode~ source_languages
        +list~str~ source_texts
    }

    class SpeechStream {
        +STT stt
        +APIConnectOptions conn_options
        +int sample_rate
        +float start_time_offset
        +push_frame(frame)
        +flush()
        +aclose()
        -_run()*
    }

    STT --> STTCapabilities
    STT --> SpeechEvent
    SpeechEvent --> SpeechData
    STT ..> SpeechStream : "creates"
```
Sources: [livekit-agents/livekit/agents/stt/stt.py:157-234](), [livekit-agents/livekit/agents/stt/stt.py:132-143](), [livekit-agents/livekit/agents/stt/stt.py:58-106]()

### Speech Event Types

The `SpeechEventType` enum defines the lifecycle of speech recognition:

| Event Type | Description | Timing |
|------------|-------------|--------|
| `START_OF_SPEECH` | Indicates speech has begun | Emitted when VAD detects speech or with first interim transcript [livekit-agents/livekit/agents/stt/stt.py:38-40]() |
| `INTERIM_TRANSCRIPT` | Partial transcription result | Emitted continuously during speech [livekit-agents/livekit/agents/stt/stt.py:41-42]() |
| `PREFLIGHT_TRANSCRIPT` | Stable partial result | Emitted for preemptive generation [livekit-agents/livekit/agents/stt/stt.py:43-47]() |
| `FINAL_TRANSCRIPT` | Complete utterance transcription | Emitted when STT is confident speech won't change [livekit-agents/livekit/agents/stt/stt.py:48-50]() |
| `RECOGNITION_USAGE` | Usage metrics | Emitted periodically with audio duration [livekit-agents/livekit/agents/stt/stt.py:51-52]() |
| `END_OF_SPEECH` | Speech has ended | Emitted when the user stops speaking [livekit-agents/livekit/agents/stt/stt.py:53-54]() |

Sources: [livekit-agents/livekit/agents/stt/stt.py:37-55]()

## Streaming Architecture

### Real-time Transcription Flow

The `SpeechStream` class manages the lifecycle of a streaming STT request, handling audio buffering and event emission.

```mermaid
sequenceDiagram
    participant App as "AgentApplication"
    participant Stream as "stt.SpeechStream"
    participant WS as "WebSocketClient"
    participant Provider as "STTProviderAPI"

    App->>Stream: "stream = stt.stream()"
    activate Stream
    Stream->>WS: "Connect WebSocket"
    WS->>Provider: "Establish connection"
    Provider-->>WS: "Connection ready"

    loop Audio Processing
        App->>Stream: "push_frame(audio_frame)"
        Stream->>Stream: "Audio buffering"
        Stream->>WS: "Send audio bytes"
        WS->>Provider: "Audio data"

        alt Interim Results Enabled
            Provider-->>WS: "Interim transcript"
            WS-->>Stream: "Process transcript"
            Stream-->>App: "SpeechEvent(INTERIM_TRANSCRIPT)"
        end

        alt Speech Detection
            Provider-->>WS: "VAD: Speech started"
            Stream-->>App: "SpeechEvent(START_OF_SPEECH)"
        end
    end

    App->>Stream: "flush()"
    Stream->>WS: "Finalize message"
    WS->>Provider: "End of input"
    Provider-->>WS: "Final transcript"
    WS-->>Stream: "Process result"
    Stream-->>App: "SpeechEvent(FINAL_TRANSCRIPT)"
    Stream-->>App: "SpeechEvent(END_OF_SPEECH)"

    App->>Stream: "aclose()"
    Stream->>WS: "Close connection"
    deactivate Stream
```
Sources: [livekit-agents/livekit/agents/stt/stt.py:242-365](), [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/stt.py:481-594]()

## Provider Implementations

### Overview of Available Providers

The framework includes STT plugins for a wide range of providers:

| Provider | Plugin Module | Streaming | Interim Results | Word Timestamps | Diarization |
|----------|---------------|-----------|-----------------|-----------------|-------------|
| Deepgram | `livekit.plugins.deepgram` | ✓ | ✓ | ✓ | ✓ |
| Google Cloud | `livekit.plugins.google` | ✓ | ✓ | ✓ | ✓ |
| OpenAI | `livekit.plugins.openai` | ✓ (Realtime) | ✓ | ✗ | ✗ |
| Azure Speech | `livekit.plugins.azure` | ✓ | ✓ | ✓ | ✗ |
| AssemblyAI | `livekit.plugins.assemblyai` | ✓ | ✓ | ✓ | ✓ |
| Speechmatics | `livekit.plugins.speechmatics` | ✓ | ✓ | ✓ | ✓ |
| Gladia | `livekit.plugins.gladia` | ✓ | ✓ | ✓ | ✓ |
| Soniox | `livekit.plugins.soniox` | ✓ | ✓ | ✓ | ✓ |
| AWS Transcribe | `livekit.plugins.aws` | ✓ | ✓ | ✓ | ✗ |
| ElevenLabs | `livekit.plugins.elevenlabs`| ✓ | ✓ | ✓ | ✗ |
| Sarvam | `livekit.plugins.sarvam` | ✓ | ✓ | ✗ | ✗ |
| Fal | `livekit.plugins.fal` | ✓ | ✓ | ✓ | ✗ |
| Gradium | `livekit.plugins.gradium` | ✓ | ✓ | ✗ | ✗ |
| Spitch | `livekit.plugins.spitch` | ✓ | ✓ | ✓ | ✗ |
| RTZR | `livekit.plugins.rtzr` | ✓ | ✓ | ✓ | ✓ |
| Clova | `livekit.plugins.clova` | ✓ | ✓ | ✓ | ✗ |
| Baseten | `livekit.plugins.baseten` | ✓ | ✓ | ✗ | ✗ |
| Gnani | `livekit.plugins.gnani` | ✓ | ✓ | ✗ | ✗ |
| MistralAI | `livekit.plugins.mistralai` | ✗ | ✗ | ✗ | ✗ |
| FireworksAI | `livekit.plugins.fireworksai` | ✗ | ✗ | ✗ | ✗ |
| SmallestAI | `livekit.plugins.smallestai` | ✓ | ✓ | ✗ | ✗ |

Sources: [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/stt.py:82-154](), [livekit-plugins/livekit-plugins-google/livekit/plugins/google/stt.py:141-169](), [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/stt.py:187-219](), [livekit-plugins/livekit-plugins-soniox/livekit/plugins/soniox/stt.py:165-200](), [tests/test_stt.py:49-82]()

### Deepgram STT

Deepgram provides high-accuracy streaming transcription with the Nova-3 model (`deepgram.STT`) and the newer Flux models (`deepgram.STTv2`).

```mermaid
graph LR
    subgraph "DeepgramSTT Architecture"
        Init["deepgram.STT.__init__"]
        Stream["deepgram.STT.stream()"]
        Connect["_connect_ws()"]
        SendLoop["_send_task()"]
        RecvLoop["_recv_task()"]
        Events["SpeechEvent emission"]
    end

    Init --> Stream
    Stream --> Connect
    Connect --> SendLoop
    Connect --> RecvLoop
    RecvLoop --> Events
```

- **`deepgram.STT` Options:** `model` (defaults to `"nova-3"`), `endpointing_ms` (defaults to `25`), `filler_words` (defaults to `True`), `keyterm` (supported by Nova-3) [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/stt.py:86-133]().
- **`deepgram.STTv2` (Flux Models):** Supports `model` (defaults to `"flux-general-en"`), `eager_eot_threshold`, `eot_threshold`, and `language_hint` [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/stt_v2.py:73-101]().

Sources: [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/stt.py:82-154](), [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/stt_v2.py:69-126]()

### Google Cloud STT

Google supports both Speech-to-Text v1 and v2 APIs via [livekit-plugins/livekit-plugins-google/livekit/plugins/google/stt.py]().
- **Version Routing:** Automatically selects v1 or v2 based on the requested `model` [livekit-plugins/livekit-plugins-google/livekit/plugins/google/stt.py:103-105]().
- **Speech Adaptation:** Inlines phrase sets and keywords via `build_adaptation()` [livekit-plugins/livekit-plugins-google/livekit/plugins/google/stt.py:107-137]().
- **Confidence Threshold:** Filters out low-confidence results using `min_confidence_threshold` (default `0.65`) [livekit-plugins/livekit-plugins-google/livekit/plugins/google/stt.py:70-71]().

Sources: [livekit-plugins/livekit-plugins-google/livekit/plugins/google/stt.py:103-137]()

### OpenAI STT

OpenAI provides Whisper batch transcription and Realtime WebSocket transcription [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/stt.py]().
- **Realtime Models:** Models like `gpt-live-transcribe` and `gpt-realtime-whisper` utilize bidirectional WebSockets with `session.update` events [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/stt.py:91-93]().
- **VAD Integration:** Models lacking server-side VAD rely on client-side buffer commits [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/stt.py:89-91]().

Sources: [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/stt.py:84-179]()

### AssemblyAI STT

AssemblyAI offers streaming STT with models like `universal-3-5-pro`. It supports language detection, end-of-turn confidence thresholds, and keyterm prompting. The `_U3_PRO_MODELS` constant defines models that share specific parameter support [livekit-plugins/livekit-plugins-assemblyai/livekit/plugins/assemblyai/stt.py:89](). The `_normalize_language_codes` function handles language code validation and normalization [livekit-plugins/livekit-plugins-assemblyai/livekit/plugins/assemblyai/stt.py:96-119](). `_validate_agent_context` enforces server-side length limits for `agent_context` [livekit-plugins/livekit-plugins-assemblyai/livekit/plugins/assemblyai/stt.py:128-135]().

Sources: [livekit-plugins/livekit-plugins-assemblyai/livekit/plugins/assemblyai/stt.py:50-83](), [livekit-plugins/livekit-plugins-assemblyai/livekit/plugins/assemblyai/stt.py:89](), [livekit-plugins/livekit-plugins-assemblyai/livekit/plugins/assemblyai/stt.py:96-119](), [livekit-plugins/livekit-plugins-assemblyai/livekit/plugins/assemblyai/stt.py:128-135]()

### ElevenLabs STT

ElevenLabs provides STT services, primarily through its Scribe models. The `STT` class supports `scribe_v1`, `scribe_v2`, and `scribe_v2_realtime` [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/stt.py:84-85]().
- **Confidence Calculation:** The `_speech_confidence` utility aggregates per-word logprobs into a transcription confidence score [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/stt.py:53-70]().
- **VAD Options:** Server-side VAD can be configured via `VADOptions` for Scribe v2 realtime [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/stt.py:72-80]().
- **Partial Transcripts:** The plugin handles advancing and re-sent partial transcripts, ensuring only new information is forwarded [tests/test_plugin_elevenlabs_stt.py:106-146]().
- **End of Speech:** `END_OF_SPEECH` events are emitted based on server-side VAD commits or explicit empty commits [tests/test_plugin_elevenlabs_stt.py:148-177]().

Sources: [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/stt.py:53-70](), [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/stt.py:72-80](), [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/stt.py:84-85](), [tests/test_plugin_elevenlabs_stt.py:106-146](), [tests/test_plugin_elevenlabs_stt.py:148-177]()

### Sarvam STT

Sarvam.ai provides specialized models (`saaras:v3`, `saaras:v4`) for Indian languages with modes like `transcribe`, `translate`, `verbatim`, `translit`, and `codemix` [livekit-plugins/livekit-plugins-sarvam/livekit/plugins/sarvam/stt.py:65-66](). It supports WebSocket streaming and a dedicated translation endpoint [livekit-plugins/livekit-plugins-sarvam/livekit/plugins/sarvam/stt.py:59-62]().
- **Model Configuration:** `ModelConfig` defines capabilities for each Sarvam model, including support for prompts, modes, languages, and VAD parameters [livekit-plugins/livekit-plugins-sarvam/livekit/plugins/sarvam/stt.py:114-163]().
- **Mode and Language Validation:** Functions like `_validate_mode_for_model` and `_validate_language_for_model` ensure that requested modes and languages are compatible with the selected model [livekit-plugins/livekit-plugins-sarvam/livekit/plugins/sarvam/stt.py:171-211]().

Sources: [livekit-plugins/livekit-plugins-sarvam/livekit/plugins/sarvam/stt.py:59-62](), [livekit-plugins/livekit-plugins-sarvam/livekit/plugins/sarvam/stt.py:65-66](), [livekit-plugins/livekit-plugins-sarvam/livekit/plugins/sarvam/stt.py:114-163](), [livekit-plugins/livekit-plugins-sarvam/livekit/plugins/sarvam/stt.py:171-211]()

### Speechmatics STT

Speechmatics provides the Voice SDK integration with four distinct `TurnDetectionMode` options (`EXTERNAL`, `FIXED`, `ADAPTIVE`, `SMART_TURN`) [livekit-plugins/livekit-plugins-speechmatics/livekit/plugins/speechmatics/stt.py:56-78]() and comprehensive diarization features [livekit-plugins/livekit-plugins-speechmatics/livekit/plugins/speechmatics/stt.py:119-123]().
- **Agent STT Client:** The plugin uses `speechmatics.agent_stt.AgentSttAsyncClient` for real-time communication [livekit-plugins/livekit-plugins-speechmatics/livekit/plugins/speechmatics/stt.py:45-47]().
- **Turn Detection:** `TurnDetectionMode` defines how speech boundaries are detected, with `EXTERNAL` being the default [livekit-plugins/livekit-plugins-speechmatics/livekit/plugins/speechmatics/stt.py:90-123]().
- **Supported Audio Format:** The service expects 16 kHz, 16-bit PCM audio [livekit-plugins/livekit-plugins-speechmatics/livekit/plugins/speechmatics/stt.py:74-78]().

Sources: [livekit-plugins/livekit-plugins-speechmatics/livekit/plugins/speechmatics/stt.py:45-47](), [livekit-plugins/livekit-plugins-speechmatics/livekit/plugins/speechmatics/stt.py:56-78](), [livekit-plugins/livekit-plugins-speechmatics/livekit/plugins/speechmatics/stt.py:74-78](), [livekit-plugins/livekit-plugins-speechmatics/livekit/plugins/speechmatics/stt.py:90-123]()

### Soniox STT

Soniox offers real-time streaming via WebSocket (`BASE_URL`) with low-latency endpoint detection, custom `ContextObject` definitions, and `TranslationConfig` [livekit-plugins/livekit-plugins-soniox/livekit/plugins/soniox/stt.py:47-106]().

Sources: [livekit-plugins/livekit-plugins-soniox/livekit/plugins/soniox/stt.py:47-106]()

## Adapter Patterns and Diarization

### MultiSpeakerAdapter

The `MultiSpeakerAdapter` enables speaker identification and diarization grouping for STT streams, allowing agents to track multiple participants in a room simultaneously by tagging events with `speaker_id`.

Sources: [livekit-agents/livekit/agents/stt/stt.py:64-65]()

### Basic Streaming Example

```python
from livekit.plugins import deepgram
from livekit.agents import stt

stt_instance = deepgram.STT(
    model="nova-3",
    language="en-US",
    interim_results=True
)

stream = stt_instance.stream()

async for event in stream:
    if event.type == stt.SpeechEventType.INTERIM_TRANSCRIPT:
        print(f"Interim: {event.alternatives[0].text}")
    elif event.type == stt.SpeechEventType.FINAL_TRANSCRIPT:
        print(f"Final: {event.alternatives[0].text}")
```

Sources: [livekit-agents/livekit/agents/stt/stt.py:188-209](), [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/stt.py:82-123]()

---

# Page: Text-to-Speech Providers

# Text-to-Speech Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [livekit-agents/livekit/agents/tts/_provider_format.py](livekit-agents/livekit/agents/tts/_provider_format.py)
- [livekit-agents/livekit/agents/tts/markup_utils.py](livekit-agents/livekit/agents/tts/markup_utils.py)
- [livekit-agents/livekit/agents/tts/stream_adapter.py](livekit-agents/livekit/agents/tts/stream_adapter.py)
- [livekit-agents/livekit/agents/tts/tts.py](livekit-agents/livekit/agents/tts/tts.py)
- [livekit-plugins/livekit-plugins-azure/livekit/plugins/azure/stt.py](livekit-plugins/livekit-plugins-azure/livekit/plugins/azure/stt.py)
- [livekit-plugins/livekit-plugins-azure/livekit/plugins/azure/tts.py](livekit-plugins/livekit-plugins-azure/livekit/plugins/azure/tts.py)
- [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/tts.py](livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/tts.py)
- [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/tts.py](livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/tts.py)
- [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/tts.py](livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/tts.py)
- [livekit-plugins/livekit-plugins-google/livekit/plugins/google/tts.py](livekit-plugins/livekit-plugins-google/livekit/plugins/google/tts.py)
- [livekit-plugins/livekit-plugins-hume/README.md](livekit-plugins/livekit-plugins-hume/README.md)
- [livekit-plugins/livekit-plugins-hume/livekit/plugins/hume/__init__.py](livekit-plugins/livekit-plugins-hume/livekit/plugins/hume/__init__.py)
- [livekit-plugins/livekit-plugins-hume/livekit/plugins/hume/log.py](livekit-plugins/livekit-plugins-hume/livekit/plugins/hume/log.py)
- [livekit-plugins/livekit-plugins-hume/livekit/plugins/hume/py.typed](livekit-plugins/livekit-plugins-hume/livekit/plugins/hume/py.typed)
- [livekit-plugins/livekit-plugins-hume/livekit/plugins/hume/tts.py](livekit-plugins/livekit-plugins-hume/livekit/plugins/hume/tts.py)
- [livekit-plugins/livekit-plugins-inworld/README.md](livekit-plugins/livekit-plugins-inworld/README.md)
- [livekit-plugins/livekit-plugins-inworld/livekit/plugins/inworld/__init__.py](livekit-plugins/livekit-plugins-inworld/livekit/plugins/inworld/__init__.py)
- [livekit-plugins/livekit-plugins-inworld/livekit/plugins/inworld/_utils.py](livekit-plugins/livekit-plugins-inworld/livekit/plugins/inworld/_utils.py)
- [livekit-plugins/livekit-plugins-inworld/livekit/plugins/inworld/stt.py](livekit-plugins/livekit-plugins-inworld/livekit/plugins/inworld/stt.py)
- [livekit-plugins/livekit-plugins-inworld/livekit/plugins/inworld/tts.py](livekit-plugins/livekit-plugins-inworld/livekit/plugins/inworld/tts.py)
- [livekit-plugins/livekit-plugins-minimax/livekit/plugins/minimax/tts.py](livekit-plugins/livekit-plugins-minimax/livekit/plugins/minimax/tts.py)
- [livekit-plugins/livekit-plugins-murf/README.md](livekit-plugins/livekit-plugins-murf/README.md)
- [livekit-plugins/livekit-plugins-murf/livekit/plugins/murf/__init__.py](livekit-plugins/livekit-plugins-murf/livekit/plugins/murf/__init__.py)
- [livekit-plugins/livekit-plugins-murf/livekit/plugins/murf/log.py](livekit-plugins/livekit-plugins-murf/livekit/plugins/murf/log.py)
- [livekit-plugins/livekit-plugins-murf/livekit/plugins/murf/models.py](livekit-plugins/livekit-plugins-murf/livekit/plugins/murf/models.py)
- [livekit-plugins/livekit-plugins-murf/livekit/plugins/murf/py.typed](livekit-plugins/livekit-plugins-murf/livekit/plugins/murf/py.typed)
- [livekit-plugins/livekit-plugins-murf/livekit/plugins/murf/tts.py](livekit-plugins/livekit-plugins-murf/livekit/plugins/murf/tts.py)
- [livekit-plugins/livekit-plugins-murf/livekit/plugins/murf/version.py](livekit-plugins/livekit-plugins-murf/livekit/plugins/murf/version.py)
- [livekit-plugins/livekit-plugins-murf/pyproject.toml](livekit-plugins/livekit-plugins-murf/pyproject.toml)
- [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/tts.py](livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/tts.py)
- [livekit-plugins/livekit-plugins-rime/README.md](livekit-plugins/livekit-plugins-rime/README.md)
- [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/_legacy_websocket_adapter.py](livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/_legacy_websocket_adapter.py)
- [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/_pool_manager.py](livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/_pool_manager.py)
- [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/_stream_tts.py](livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/_stream_tts.py)
- [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/_websocket_v1.py](livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/_websocket_v1.py)
- [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/_websocket_v1_adapter.py](livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/_websocket_v1_adapter.py)
- [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/models.py](livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/models.py)
- [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/tts.py](livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/tts.py)
- [tests/docker-compose.yml](tests/docker-compose.yml)
- [tests/test_expr_markup.py](tests/test_expr_markup.py)
- [tests/test_expressive_toggle.py](tests/test_expressive_toggle.py)
- [tests/test_plugin_azure_stt.py](tests/test_plugin_azure_stt.py)
- [tests/test_plugin_azure_tts.py](tests/test_plugin_azure_tts.py)
- [tests/test_plugin_inworld_tts.py](tests/test_plugin_inworld_tts.py)
- [tests/test_plugin_rime_tts.py](tests/test_plugin_rime_tts.py)
- [tests/test_tokenizer_xml_markup.py](tests/test_tokenizer_xml_markup.py)
- [tests/test_tts.py](tests/test_tts.py)

</details>



This document covers the Text-to-Speech (TTS) plugin implementations in the LiveKit Agents framework. It details the plugin architecture, individual provider implementations (ElevenLabs, Cartesia, OpenAI, Google, Deepgram, Fish Audio, Inworld, Neuphonic, Azure, and others), streaming vs chunked synthesis, and connection pooling strategies.

For information about the core TTS abstractions and interfaces, see the base `tts.TTS` class [livekit-agents/livekit/agents/tts/tts.py:81-85](). For TTS adapter patterns like `StreamAdapter` and `FallbackAdapter`, see section 5.6. For integration into the voice pipeline, see section 2.3.

Sources: [livekit-agents/livekit/agents/tts/tts.py:81-85]()

## TTS Plugin Architecture

All TTS plugins implement the abstract `tts.TTS` base class [livekit-agents/livekit/agents/tts/tts.py:81-85](), which defines two primary synthesis modes: `synthesize` for batch/chunked requests and `stream` for incremental text input.

### Code Entity Space to Provider Implementation
The following diagram maps the logical TTS concepts to the specific classes and methods used across the provider plugins.

Title: "TTS Provider Class Mapping"
```mermaid
graph TB
    subgraph "Core_Abstractions"
        BaseTTS["tts.TTS"]
        Chunked["ChunkedStream"]
        Stream["SynthesizeStream"]
    end
    
    subgraph "ElevenLabs_Implementation"
        EL_TTS["elevenlabs.TTS"]
        EL_Stream["elevenlabs.SynthesizeStream"]
    end
    
    subgraph "Cartesia_Implementation"
        C_TTS["cartesia.TTS"]
        C_Stream["cartesia.SynthesizeStream"]
        C_Pool["utils.ConnectionPool"]
    end

    subgraph "Deepgram_Implementation"
        DG_TTS["deepgram.TTS"]
        DG_Stream["deepgram.SynthesizeStream"]
    end

    subgraph "OpenAI_Implementation"
        OA_TTS["openai.TTS"]
    end

    subgraph "Google_Implementation"
        G_TTS["google.TTS"]
    end

    subgraph "Azure_Implementation"
        AZ_TTS["azure.TTS"]
    end

    subgraph "Inworld_Implementation"
        IW_TTS["inworld.TTS"]
        IW_Conn["inworld._InworldConnection"]
    end

    subgraph "Rime_Implementation"
        R_TTS["rime.TTS"]
        R_Pool["utils.ConnectionPool"]
    end

    EL_TTS --"implements"--> BaseTTS
    EL_Stream --"implements"--> Stream
    
    C_TTS --"implements"--> BaseTTS
    C_Stream --"implements"--> Stream
    C_Pool --"manages"--> C_Stream

    DG_TTS --"implements"--> BaseTTS
    DG_Stream --"implements"--> Stream

    OA_TTS --"implements"--> BaseTTS

    G_TTS --"implements"--> BaseTTS

    AZ_TTS --"implements"--> BaseTTS

    IW_TTS --"implements"--> BaseTTS
    IW_Conn --"manages"--> IW_TTS

    R_TTS --"implements"--> BaseTTS
    R_Pool --"manages"--> R_TTS
```
Sources: [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/tts.py:103-129](), [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/tts.py:86-137](), [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/tts.py:48-110](), [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/tts.py:83-106](), [livekit-plugins/livekit-plugins-google/livekit/plugins/google/tts.py:70-130](), [livekit-plugins/livekit-plugins-azure/livekit/plugins/azure/tts.py:135-200](), [livekit-plugins/livekit-plugins-inworld/livekit/plugins/inworld/tts.py:171-182](), [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/tts.py:179-203]()

### TTSCapabilities
Each TTS provider declares its capabilities via `TTSCapabilities`:

| Field | Type | Description |
|-------|------|-------------|
| `streaming` | `bool` | Supports WebSocket-based streaming synthesis. |
| `aligned_transcript` | `bool` | Provides word-level timestamps (aligned transcripts) with audio. |

Sources: [livekit-agents/livekit/agents/tts/tts.py:54-58](), [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/tts.py:158-161](), [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/tts.py:131-134]()

## Provider Implementations

### ElevenLabs
ElevenLabs provides high-quality neural voices. It uses a specialized `SynthesizeStream` that handles WebSocket communication.

*   **Default Model:** `eleven_turbo_v2_5` [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/tts.py:109]().
*   **Latency Optimization:** `auto_mode` enables `SentenceTokenizer` to synthesize one sentence at a time [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/tts.py:144-146]().
*   **Alignment:** Converts character-level timestamps from API into `TimedString` word alignments [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/tts.py:124, 155]().
*   **Normalization:** Controls text normalization via `apply_text_normalization` ("auto", "off", "on") [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/tts.py:147]().

Sources: [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/tts.py:103-161]()

### Cartesia
Cartesia focuses on low-latency Sonic models. It utilizes `utils.ConnectionPool` [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/tts.py:168-173]() to manage WebSocket lifecycles.

*   **Models:** Supports `sonic-3` as the default [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/tts.py:91]().
*   **Controls:** Supports `speed`, `emotion`, `volume`, and `pronunciation_dict_id` configuration [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/tts.py:95-100]().
*   **Pacing:** Includes an optional `SentenceStreamPacer` to smooth out audio delivery [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/tts.py:103]().

Sources: [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/tts.py:86-182]()

### OpenAI
OpenAI TTS implementations support both standard OpenAI models and Azure-hosted variants.

*   **Models:** Defaults to `gpt-4o-mini-tts` with `ash` voice [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/tts.py:42-43]().
*   **Streaming:** The base `openai.TTS` class declares `streaming=False` [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/tts.py:103]().
*   **Azure:** Provides a `with_azure` factory for Azure OpenAI TTS, inferring credentials from environment variables like `AZURE_OPENAI_API_KEY` [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/tts.py:163-206]().

Sources: [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/tts.py:83-218]()

### Google
Google Cloud TTS supports standard Cloud TTS, Gemini TTS models (`gemini-2.5-flash-tts`), and Chirp 3 (`chirp_3`) [livekit-plugins/livekit-plugins-google/livekit/plugins/google/tts.py:78-79, 109]().

*   **Streaming:** Uses `streaming_synthesize` for real-time output when `use_streaming=True` [livekit-plugins/livekit-plugins-google/livekit/plugins/google/tts.py:122]().
*   **Markup:** Supports `use_markup` for HD voices and `enable_ssml` for non-streaming [livekit-plugins/livekit-plugins-google/livekit/plugins/google/tts.py:123-124]().
*   **Prosody:** Controls `pitch`, `speaking_rate`, and `volume_gain_db` [livekit-plugins/livekit-plugins-google/livekit/plugins/google/tts.py:81-84]().

Sources: [livekit-plugins/livekit-plugins-google/livekit/plugins/google/tts.py:70-155]()

### Deepgram
Deepgram TTS provides the `aura` family of models optimized for conversational AI.

*   **Streaming:** Implements `SynthesizeStream` using WebSockets with a specialized close sequence (`_FLUSH_MSG` followed by `_CLOSE_MSG`) to ensure no audio is truncated [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/tts.py:150-152]().
*   **Connection Pooling:** Uses `utils.ConnectionPool` with a 1-hour session duration to minimize handshake overhead [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/tts.py:104-110]().
*   **Encoding:** Defaults to `linear16` at 24kHz [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/tts.py:53-54]().

Sources: [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/tts.py:48-163]()

### Azure
Azure Cognitive Services TTS supports a wide range of voices and prosody controls.

*   **SSML Support:** Heavily relies on SSML for prosody, styles, and lexicons [livekit-plugins/livekit-plugins-azure/livekit/plugins/azure/tts.py:142-144]().
*   **Prosody:** Supports `ProsodyConfig` for rate (0.5 to 2.0), volume (0 to 100), and pitch [livekit-plugins/livekit-plugins-azure/livekit/plugins/azure/tts.py:50-92]().
*   **Style:** Supports `StyleConfig` with a degree between 0.1 and 2.0 [livekit-plugins/livekit-plugins-azure/livekit/plugins/azure/tts.py:99-105]().

Sources: [livekit-plugins/livekit-plugins-azure/livekit/plugins/azure/tts.py:49-156]()

### Inworld
Inworld TTS supports high-performance streaming with a shared connection architecture.

*   **Connection Management:** Uses `_InworldConnection` to manage a single shared WebSocket connection with up to 5 concurrent contexts [livekit-plugins/livekit-plugins-inworld/livekit/plugins/inworld/tts.py:171-182]().
*   **Timestamps:** Supports `ASYNC` timestamp transport strategy to provide word-level alignments [livekit-plugins/livekit-plugins-inworld/livekit/plugins/inworld/tts.py:74, 103]().
*   **Buffering:** Configurable `buffer_char_threshold` (default 120) and `max_buffer_delay_ms` (default 3000) to balance latency and quality [livekit-plugins/livekit-plugins-inworld/livekit/plugins/inworld/tts.py:62-63, 104-105]().

Sources: [livekit-plugins/livekit-plugins-inworld/livekit/plugins/inworld/tts.py:51-207]()

### Rime
Rime TTS offers both Coda and Mist models, with specific options for each.

*   **Models:** Supports `MODEL_CODA` and `MODEL_MIST_V3` [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/tts.py:56-60]().
*   **Connection Pooling:** Uses `utils.ConnectionPool` for managing WebSocket connections [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/_pool_manager.py]().
*   **Model-Specific Options:** `_CodaOptions` and `_MistOptions` allow fine-tuning parameters like `repetition_penalty`, `temperature`, `speed_alpha`, and `reduce_latency` [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/tts.py:89-103]().
*   **Time Scale Factor:** Supports `time_scale_factor` for models that allow it [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/tts.py:150-153]().

Sources: [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/tts.py:76-177](), [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/models.py](), [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/_pool_manager.py]()

## Expressive Markup Tags

The framework provides an expressive markup pipeline allowing LLMs to control speech characteristics like non-verbal sounds (e.g., laughter, sighs).

### Markup Architecture
The `tts.TTS.Markup` inner class defines the provider-specific dialect for expressive speech [livekit-agents/livekit/agents/tts/tts.py:86-94]().

*   **LLM Instructions:** Generates prompts describing available tags to the LLM [livekit-agents/livekit/agents/tts/tts.py:116-128]().
*   **Normalization:** Fixes common LLM markup errors before processing [livekit-agents/livekit/agents/tts/tts.py:130-134]().
*   **Conversion:** Lowers framework-standard markup (e.g., `<expression>`) to provider-native syntax [livekit-agents/livekit/agents/tts/tts.py:136-145]().

Sources: [livekit-agents/livekit/agents/tts/tts.py:86-179]()

## Connection Pooling

Connection pooling is critical for reducing Time-to-First-Byte (TTFB) by maintaining pre-warmed WebSockets. The `utils.ConnectionPool` class handles this logic across multiple providers.

Title: "TTS Connection Pool Management"
```mermaid
graph LR
    subgraph "Connection_Management"
        Pool["utils.ConnectionPool"]
        WS["aiohttp.ClientWebSocketResponse"]
    end
    
    subgraph "Provider_Logic"
        C_TTS["Cartesia TTS"]
        DG_TTS["Deepgram TTS"]
        R_TTS["Rime TTS"]
    end
    
    C_TTS --"uses"--> Pool
    DG_TTS --"uses"--> Pool
    R_TTS --"uses"--> Pool
    Pool --"manages"--> WS
    
    WS --"recycles_after"--> Duration["max_session_duration"]
```
Sources: [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/tts.py:168-173](), [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/tts.py:104-110](), [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/_pool_manager.py]()

**Implementation Details:**
*   **Cartesia:** 300s max duration, `mark_refreshed_on_get=True` [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/tts.py:171-172]().
*   **Deepgram:** 3600s (1 hour) max duration [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/tts.py:107]().
*   **Rime:** Uses `_pool_manager.py` for connection pooling, with specific timeouts for Coda (4 minutes) and Mist (30 seconds) models [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/tts.py:66-67]().

Sources: [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/tts.py:168-173](), [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/tts.py:104-110](), [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/tts.py:66-67](), [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/_pool_manager.py]()

## Synthesis Implementation Details

### Aligned Transcripts (Word Timestamps)
Aligned transcripts allow the agent to know exactly when a specific word is being spoken, enabling synchronization with UI or avatars.

1.  **ElevenLabs:** Uses `sync_alignment=True` to receive word timestamps from the model [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/tts.py:124, 160]().
2.  **Cartesia:** Supports `word_timestamps=True` which adds word timestamps to the output stream [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/tts.py:99, 133]().
3.  **Rime:** Supports word-level timestamps for its streaming models [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/_websocket_v1.py]().

Sources: [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/tts.py:124, 160](), [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/tts.py:99, 133](), [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/_websocket_v1.py]()

### Audio Encoding and Formats
Providers support various output encodings, typically defaulting to PCM or MP3.

*   **ElevenLabs:** Defaults to `mp3_22050_32` for low latency [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/tts.py:53](). Supports MP3, Opus, and PCM [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/tts.py:61-69]().
*   **Cartesia:** Defaults to `pcm_s16le` at 24kHz [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/tts.py:93, 98]().
*   **Deepgram:** Defaults to `linear16` at 24kHz [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/tts.py:53-54]().
*   **Azure:** Supports PCM sample rates from 8kHz to 48kHz [livekit-plugins/livekit-plugins-azure/livekit/plugins/azure/tts.py:39-46]().
*   **Rime:** Supports `RimeAudioFormat` including `pcm_s16le` and `opus` [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/tts.py:81]().

Sources: [livekit-plugins/livekit-plugins-elevenlabs/livekit/plugins/elevenlabs/tts.py:53-69](), [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/tts.py:93-98](), [livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/tts.py:53-54](), [livekit-plugins/livekit-plugins-azure/livekit/plugins/azure/tts.py:39-46](), [livekit-plugins/livekit-plugins-rime/livekit/plugins/rime/tts.py:81]()

---

# Page: Realtime Models

# Realtime Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/voice_agents/gpt-live/README.md](examples/voice_agents/gpt-live/README.md)
- [examples/voice_agents/gpt-live/client_delegation.py](examples/voice_agents/gpt-live/client_delegation.py)
- [examples/voice_agents/gpt-live/gpt_live_agent.py](examples/voice_agents/gpt-live/gpt_live_agent.py)
- [livekit-agents/livekit/agents/llm/realtime.py](livekit-agents/livekit/agents/llm/realtime.py)
- [livekit-agents/livekit/agents/llm/remote_chat_context.py](livekit-agents/livekit/agents/llm/remote_chat_context.py)
- [livekit-plugins/livekit-plugins-aws/README.md](livekit-plugins/livekit-plugins-aws/README.md)
- [livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/__init__.py](livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/__init__.py)
- [livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/experimental/realtime/__init__.py](livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/experimental/realtime/__init__.py)
- [livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/experimental/realtime/events.py](livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/experimental/realtime/events.py)
- [livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/experimental/realtime/pretty_printer.py](livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/experimental/realtime/pretty_printer.py)
- [livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/experimental/realtime/realtime_model.py](livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/experimental/realtime/realtime_model.py)
- [livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/experimental/realtime/turn_tracker.py](livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/experimental/realtime/turn_tracker.py)
- [livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/experimental/realtime/types.py](livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/experimental/realtime/types.py)
- [livekit-plugins/livekit-plugins-aws/tests/test_nova_sonic_turn_detection.py](livekit-plugins/livekit-plugins-aws/tests/test_nova_sonic_turn_detection.py)
- [livekit-plugins/livekit-plugins-google/README.md](livekit-plugins/livekit-plugins-google/README.md)
- [livekit-plugins/livekit-plugins-google/livekit/plugins/google/realtime/api_proto.py](livekit-plugins/livekit-plugins-google/livekit/plugins/google/realtime/api_proto.py)
- [livekit-plugins/livekit-plugins-google/livekit/plugins/google/realtime/realtime_api.py](livekit-plugins/livekit-plugins-google/livekit/plugins/google/realtime/realtime_api.py)
- [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/__init__.py](livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/__init__.py)
- [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/gpt_live_model.py](livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/gpt_live_model.py)
- [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/gpt_live_types.py](livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/gpt_live_types.py)
- [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/inference_realtime_model.py](livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/inference_realtime_model.py)
- [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/realtime_model.py](livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/realtime_model.py)
- [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/utils.py](livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/utils.py)
- [livekit-plugins/livekit-plugins-phonic/README.md](livekit-plugins/livekit-plugins-phonic/README.md)
- [livekit-plugins/livekit-plugins-phonic/livekit/plugins/phonic/__init__.py](livekit-plugins/livekit-plugins-phonic/livekit/plugins/phonic/__init__.py)
- [livekit-plugins/livekit-plugins-phonic/livekit/plugins/phonic/log.py](livekit-plugins/livekit-plugins-phonic/livekit/plugins/phonic/log.py)
- [livekit-plugins/livekit-plugins-phonic/livekit/plugins/phonic/py.typed](livekit-plugins/livekit-plugins-phonic/livekit/plugins/phonic/py.typed)
- [livekit-plugins/livekit-plugins-phonic/livekit/plugins/phonic/realtime/__init__.py](livekit-plugins/livekit-plugins-phonic/livekit/plugins/phonic/realtime/__init__.py)
- [livekit-plugins/livekit-plugins-phonic/livekit/plugins/phonic/realtime/realtime_model.py](livekit-plugins/livekit-plugins-phonic/livekit/plugins/phonic/realtime/realtime_model.py)
- [livekit-plugins/livekit-plugins-phonic/livekit/plugins/phonic/version.py](livekit-plugins/livekit-plugins-phonic/livekit/plugins/phonic/version.py)
- [livekit-plugins/livekit-plugins-phonic/pyproject.toml](livekit-plugins/livekit-plugins-phonic/pyproject.toml)
- [livekit-plugins/livekit-plugins-phonic/tests/test_tool_definitions.py](livekit-plugins/livekit-plugins-phonic/tests/test_tool_definitions.py)
- [livekit-plugins/livekit-plugins-simplismart/livekit/plugins/simplismart/stt.py](livekit-plugins/livekit-plugins-simplismart/livekit/plugins/simplismart/stt.py)
- [livekit-plugins/livekit-plugins-ultravox/livekit/plugins/ultravox/realtime/realtime_model.py](livekit-plugins/livekit-plugins-ultravox/livekit/plugins/ultravox/realtime/realtime_model.py)
- [livekit-plugins/livekit-plugins-xai/README.md](livekit-plugins/livekit-plugins-xai/README.md)
- [livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/__init__.py](livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/__init__.py)
- [livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/_utils.py](livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/_utils.py)
- [livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/log.py](livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/log.py)
- [livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/realtime/__init__.py](livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/realtime/__init__.py)
- [livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/realtime/realtime_model.py](livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/realtime/realtime_model.py)
- [livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/stt.py](livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/stt.py)
- [livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/tools.py](livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/tools.py)
- [livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/tts.py](livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/tts.py)
- [livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/types.py](livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/types.py)
- [tests/test_gpt_live_model.py](tests/test_gpt_live_model.py)
- [tests/test_openai_realtime_chat_ctx.py](tests/test_openai_realtime_chat_ctx.py)
- [tests/test_plugin_google_realtime.py](tests/test_plugin_google_realtime.py)
- [tests/test_plugin_simplismart_stt.py](tests/test_plugin_simplismart_stt.py)
- [tests/test_plugin_xai_tts.py](tests/test_plugin_xai_tts.py)
- [tests/test_realtime/test_openai_inference_realtime_model.py](tests/test_realtime/test_openai_inference_realtime_model.py)
- [tests/test_realtime/test_openai_realtime_model.py](tests/test_realtime/test_openai_realtime_model.py)
- [tests/test_realtime/test_realtime.py](tests/test_realtime/test_realtime.py)
- [tests/test_realtime/test_xai_realtime_model.py](tests/test_realtime/test_xai_realtime_model.py)
- [tests/test_ws_handshake_credential_redaction.py](tests/test_ws_handshake_credential_redaction.py)

</details>



Realtime models provide bidirectional audio/text streaming with language models for low-latency conversational AI. Unlike traditional LLM, STT, and TTS pipelines that operate separately, realtime models integrate all three capabilities into a single streaming connection with native turn detection, function calling, and audio I/O.

This page documents the `RealtimeModel` and `RealtimeSession` abstractions, provider implementations (OpenAI Realtime, Google Gemini Live, AWS Nova Sonic, Ultravox, xAI, Phonic, NVIDIA), and connection lifecycle management.

## Core Abstractions

The realtime model system is built around two primary abstractions: `RealtimeModel` (factory) and `RealtimeSession` (active connection).

### RealtimeModel Class

`RealtimeModel` is a factory class that stores model configuration and spawns sessions. It defines capabilities via `RealtimeCapabilities` and provides the `session()` method to create active connections.

Title: Realtime Model Class Hierarchy
```mermaid
classDiagram
    class "RealtimeModel" {
        +RealtimeCapabilities capabilities
        +str model
        +str provider
        +str label
        +session() RealtimeSession
        +aclose() None
    }
    
    class "RealtimeCapabilities" {
        +bool message_truncation
        +bool turn_detection
        +bool user_transcription
        +bool auto_tool_reply_generation
        +bool manual_function_calls
        +bool per_response_tool_choice
        +bool mutable_chat_context
        +bool mutable_instructions
        +bool supports_say
        +bool can_disable_turn_detection
        +bool supports_overlapping_speech
    }
    
    class "RealtimeSession" {
        <<abstract>>
        +ChatContext chat_ctx
        +ToolContext tools
        +update_instructions(str)
        +update_chat_ctx(ChatContext)
        +update_tools(list)
        +push_audio(AudioFrame)
        +push_video(rtc.VideoFrame)
        +generate_reply() Future
        +interrupt()
        +truncate(...)
        +commit_audio()
        +clear_audio()
        +aclose()
    }
    
    "RealtimeModel" "1" --> "1" "RealtimeCapabilities" : "has"
    "RealtimeModel" "1" --> "*" "RealtimeSession" : "creates"
    
    class "OpenAIRealtimeModel" {
        +str voice
        +AudioTranscription input_audio_transcription
        +RealtimeAudioInputTurnDetection turn_detection
    }
    
    class "GoogleRealtimeModel" {
        +Voice voice
        +bool vertexai
        +AudioTranscriptionConfig input_audio_transcription
    }
    
    class "AWSRealtimeModel" {
        +str voice
        +TURN_DETECTION turn_detection
        +MODALITIES modalities
    }

    class "PhonicRealtimeModel" {
        +str phonic_agent
        +str voice
    }

    class "UltravoxRealtimeModel" {
        +str model_id
        +str voice
        +str output_medium
    }
    
    "RealtimeModel" <|-- "OpenAIRealtimeModel"
    "RealtimeModel" <|-- "GoogleRealtimeModel"
    "RealtimeModel" <|-- "AWSRealtimeModel"
    "RealtimeModel" <|-- "PhonicRealtimeModel"
    "RealtimeModel" <|-- "UltravoxRealtimeModel"
```
Sources: [livekit-agents/livekit/agents/llm/realtime.py:107-116](), [livekit-agents/livekit/agents/llm/realtime.py:60-90](), [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/realtime_model.py:202-230](), [livekit-plugins/livekit-plugins-google/livekit/plugins/google/realtime/realtime_api.py:130-165](), [livekit-plugins/livekit-plugins-phonic/livekit/plugins/phonic/realtime/realtime_model.py:130-168](), [livekit-plugins/livekit-plugins-ultravox/livekit/plugins/ultravox/realtime/realtime_model.py:61-79]()

### RealtimeCapabilities

The `RealtimeCapabilities` dataclass defines which features a provider supports. This allows the framework to adapt its behavior (e.g., whether to use client-side VAD or server-side VAD).

| Capability | Description | OpenAI | Google | AWS | Phonic | xAI | Ultravox |
|------------|-------------|--------|--------|-----|--------|-----|----------|
| `message_truncation` | Supports truncating assistant messages | ✓ | ✗ | ✗ | ✗ | ✓ | ✓ |
| `turn_detection` | Server-side VAD for turn-taking | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `user_transcription` | Transcribes user audio input | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `auto_tool_reply_generation` | Auto-generates reply after tool execution | ✗ | ✓ | ✓ | ✓ | ✗ | ✓ |
| `audio_output` | Produces audio output directly | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `manual_function_calls` | Allows resuming function calls in context | ✓ | ✗ | ✗ | ✗ | ✓ | ✗ |
| `supports_say` | Direct session.say() without TTS | ✗ | ✗ | ✗ | ✗ | ✓ | ✗ |
| `can_disable_turn_detection` | Server-side turn detection can be disabled | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ |
| `supports_overlapping_speech` | Model and caller can speak at once | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ |
| `mutable_chat_context` | Chat context can be updated mid-session | ✓ | ✗ | ✗ | ✗ | ✓ | ✗ |
| `mutable_instructions` | Instructions can be updated mid-session | ✓ | ✗ | ✗ | ✗ | ✓ | ✗ |
| `mutable_tools` | Tools can be updated mid-session | ✓ | ✗ | ✗ | ✗ | ✓ | ✗ |
| `per_response_tool_choice` | Tool choice can be specified per response | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ |

Sources: [livekit-agents/livekit/agents/llm/realtime.py:60-90](), [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/realtime_model.py:308-316](), [livekit-plugins/livekit-plugins-google/livekit/plugins/google/realtime/realtime_api.py:279-288](), [livekit-plugins/livekit-plugins-phonic/livekit/plugins/phonic/realtime/realtime_model.py:172-185](), [livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/realtime/realtime_model.py:123-128](), [livekit-plugins/livekit-plugins-ultravox/livekit/plugins/ultravox/realtime/realtime_model.py:172-180]()

### RealtimeSession Interface

`RealtimeSession` is an abstract base class extended by provider implementations. It inherits from `rtc.EventEmitter` and defines the standard interface for interacting with bidirectional streaming models.

**Key Methods:**

- **State Access**: `chat_ctx`, `tools` - properties for current conversation state and tool registry [livekit-agents/livekit/agents/llm/realtime.py:210-213]().
- **State Updates**: `update_instructions()`, `update_chat_ctx()`, `update_tools()` - modify session configuration dynamically [livekit-agents/livekit/agents/llm/realtime.py:216-224]().
- **Audio I/O**: `push_audio()`, `push_video()` - send media frames to the model [livekit-agents/livekit/agents/llm/realtime.py:229-234]().
- **Generation Control**: `generate_reply()`, `interrupt()`, `truncate()` - control response generation and barge-in [livekit-agents/livekit/agents/llm/realtime.py:243-268]().
- **Buffer Management**: `commit_audio()`, `clear_audio()` - manual control over input buffers [livekit-agents/livekit/agents/llm/realtime.py:236-241]().

Sources: [livekit-agents/livekit/agents/llm/realtime.py:199-268]()

## Session Lifecycle

### Session Creation and Connection

Sessions are created via `RealtimeModel.session()`. The session establishes a connection (usually WebSocket or bidirectional gRPC) and performs an initial handshake.

Title: Realtime Session Initialization and Connection Flow
```mermaid
sequenceDiagram
    participant App as "Application"
    participant RM as "RealtimeModel"
    participant RS as "RealtimeSession"
    participant WS as "WebSocket/Stream"
    participant Provider as "Provider API"
    
    App->>RM: session(turn_detection_disabled)
    RM->>RS: __init__(realtime_model)
    RS->>RS: asyncio.create_task(_main_task)
    
    Note over RS: Main task starts background loop
    RS->>Provider: Handshake/Auth
    RS->>WS: connect()
    WS-->>Provider: establish bidirectional stream
    
    RS->>Provider: session.update (initial config)
    RS->>Provider: tools/instructions sync
    
    Note over RS: Session ready for bidirectional streaming
    RS-->>App: session instance
```
Sources: [livekit-agents/livekit/agents/llm/realtime.py:138-143](), [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/realtime_model.py:122](), [livekit-plugins/livekit-plugins-google/livekit/plugins/google/realtime/realtime_api.py:15-18]()

**OpenAI**: Directly connects to `OPENAI_BASE_URL` using WebSockets [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/realtime_model.py:122](). It handles complex mapping for Azure OpenAI which uses old-style flat session formats [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/realtime_model.py:148-185]().

**Google**: Uses `google.genai.Client` and establishes a session using the GenAI SDK [livekit-plugins/livekit-plugins-google/livekit/plugins/google/realtime/realtime_api.py:15-16](). It validates model names against API configurations (VertexAI vs Gemini API) to avoid 1008 policy violations [livekit-plugins/livekit-plugins-google/livekit/plugins/google/realtime/realtime_api.py:68-114]().

**AWS**: Uses Bedrock Runtime client and `InvokeModelWithBidirectionalStreamOperationInput` [livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/experimental/realtime/realtime_model.py:18-21](). It employs a shared credentials resolver `Boto3CredentialsResolver` to preserve cache across sessions [livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/experimental/realtime/realtime_model.py:123-135]().

**Phonic**: Connects via `AsyncConversationsSocketClient` from the `phonic` SDK [livekit-plugins/livekit-plugins-phonic/livekit/plugins/phonic/realtime/realtime_model.py:25-27](). It supports features like `no_input_poke_sec` to handle user silence [livekit-plugins/livekit-plugins-phonic/livekit/plugins/phonic/realtime/realtime_model.py:118]().

**xAI**: Extends the OpenAI implementation but connects to `XAI_BASE_URL` [livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/realtime/realtime_model.py:51](). It handles session duration metrics specifically for xAI's billing model [livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/realtime/realtime_model.py:171-185]().

**Ultravox**: Connects to `ULTRAVOX_BASE_URL` via WebSocket [livekit-plugins/livekit-plugins-ultravox/livekit/plugins/ultravox/realtime/realtime_model.py:52](). Supports dynamic context injection where system messages are injected as `<instruction>` tags [livekit-plugins/livekit-plugins-ultravox/livekit/plugins/ultravox/realtime/realtime_model.py:110-111]().

Sources: [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/realtime_model.py:122](), [livekit-plugins/livekit-plugins-google/livekit/plugins/google/realtime/realtime_api.py:68-114](), [livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/experimental/realtime/realtime_model.py:123-135](), [livekit-plugins/livekit-plugins-phonic/livekit/plugins/phonic/realtime/realtime_model.py:25-27](), [livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/realtime/realtime_model.py:51-185](), [livekit-plugins/livekit-plugins-ultravox/livekit/plugins/ultravox/realtime/realtime_model.py:52-111]()

## Event System

Sessions emit events through the `EventEmitter` interface.

### Standard Events

| Event Type | Event Class | Description |
|------------|-------------|-------------|
| `input_speech_started` | `InputSpeechStartedEvent` | Server VAD detected user speech start [livekit-agents/livekit/agents/llm/realtime.py:23-24]() |
| `input_speech_stopped` | `InputSpeechStoppedEvent` | Server VAD detected user speech end [livekit-agents/livekit/agents/llm/realtime.py:28-31]() |
| `input_audio_transcription_completed` | `InputTranscriptionCompleted` | User audio transcription available [livekit-agents/livekit/agents/llm/realtime.py:171-186]() |
| `generation_created` | `GenerationCreatedEvent` | New response generation started [livekit-agents/livekit/agents/llm/realtime.py:41-49]() |
| `session_reconnected` | `RealtimeSessionReconnectedEvent` | Session reconnected after disconnect [livekit-agents/livekit/agents/llm/realtime.py:189-190]() |
| `metrics_collected` | `RealtimeModelMetrics` | Performance and usage metrics [livekit-agents/livekit/agents/llm/realtime.py:204-204]() |
| `remote_item_added` | `RemoteItemAddedEvent` | An item was added to the chat context by the remote [livekit-agents/livekit/agents/llm/realtime.py:198-200]() |
| `error` | `RealtimeModelError` | An error occurred in the realtime model [livekit-agents/livekit/agents/llm/realtime.py:50-57]() |

Sources: [livekit-agents/livekit/agents/llm/realtime.py:156-200]()

### Generation Flow

Title: Realtime Generation Data Flow and Code Entities
```mermaid
flowchart TD
    A["RealtimeSession.push_audio()"] --> B["Provider API / Server VAD"]
    B --> C["InputSpeechStartedEvent"]
    B --> D["InputSpeechStoppedEvent"]
    D --> E["GenerationCreatedEvent"]
    
    E --> F["AsyncIterable[MessageGeneration]"]
    F --> G["MessageGeneration"]
    G --> H["text_stream: AsyncIterable[str]"]
    G --> I["audio_stream: AsyncIterable[rtc.AudioFrame]"]
    
    E --> J["AsyncIterable[FunctionCall]"]
    J --> K["FunctionCall (Tool Invocation)"]
```
Sources: [livekit-agents/livekit/agents/llm/realtime.py:33-49](), [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/realtime_model.py:106-115]()

## Provider Details

### OpenAI Realtime
OpenAI supports multiple event sequences. A typical response follows: `response.created` -> `response.output_item.added` -> `conversation.item.added` -> `delta` events for text/audio -> `response.done` [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/realtime_model.py:106-115]().
- **Sample Rate**: 24000 Hz [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/realtime_model.py:120]().
- **Azure Normalization**: Maps old-style Azure events (e.g., `response.audio.delta`) to GA OpenAI names [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/realtime_model.py:130-138]().

### Google Gemini Live
Supports native audio input and video frames.
- **Sample Rates**: 16000 Hz input, 24000 Hz output [livekit-plugins/livekit-plugins-google/livekit/plugins/google/realtime/realtime_api.py:34-37]().
- **Model Validation**: Specifically checks for Gemini Developer API vs Vertex AI model strings [livekit-plugins/livekit-plugins-google/livekit/plugins/google/realtime/realtime_api.py:52-65]().

### AWS Nova Sonic
- **Barge-in**: Uses a specific JSON signal `BARGE_IN_SIGNAL = '{ "interrupted" : true }'` to handle interruptions [livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/experimental/realtime/realtime_model.py:92]().
- **Session Duration**: Default limit of 6 minutes for session recycling to prevent credential expiry issues [livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/experimental/realtime/realtime_model.py:90]().

### Phonic Realtime
- **Config**: Supports `phonic_agent` IDs and custom `welcome_message` [livekit-plugins/livekit-plugins-phonic/livekit/plugins/phonic/realtime/realtime_model.py:132-133]().
- **Multilingual**: Supports `multilingual_mode` ("auto" or "request") and `boosted_keywords` [livekit-plugins/livekit-plugins-phonic/livekit/plugins/phonic/realtime/realtime_model.py:138-142]().

### xAI Realtime
- **Say Capability**: Supports `session.say()` directly by utilizing the `force_message` parameter in the xAI API [livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/realtime/realtime_model.py:127]().
- **Metrics**: Emits `metrics_collected` on session close including duration and token details [livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/realtime/realtime_model.py:171-185]().

### Ultravox
- **Output Medium**: Can be configured for either "text" or "voice" output [livekit-plugins/livekit-plugins-ultravox/livekit/plugins/ultravox/realtime/realtime_model.py:77]().
- **Interruption**: Supports `message_truncation` for handling barge-in [livekit-plugins/livekit-plugins-ultravox/livekit/plugins/ultravox/realtime/realtime_model.py:177]().

Sources: [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/realtime_model.py:106-138](), [livekit-plugins/livekit-plugins-google/livekit/plugins/google/realtime/realtime_api.py:34-65](), [livekit-plugins/livekit-plugins-aws/livekit/plugins/aws/experimental/realtime/realtime_model.py:90-92](), [livekit-plugins/livekit-plugins-phonic/livekit/plugins/phonic/realtime/realtime_model.py:132-142](), [livekit-plugins/livekit-plugins-xai/livekit/plugins/xai/realtime/realtime_model.py:127-185](), [livekit-plugins/livekit-plugins-ultravox/livekit/plugins/ultravox/realtime/realtime_model.py:77-177]()

---

# Page: VAD and Utilities

# VAD and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Dockerfile-example](examples/Dockerfile-example)
- [examples/browser_agent.py](examples/browser_agent.py)
- [livekit-agents/livekit/agents/inference/vad.py](livekit-agents/livekit/agents/inference/vad.py)
- [livekit-agents/livekit/agents/ipc/channel.py](livekit-agents/livekit/agents/ipc/channel.py)
- [livekit-agents/livekit/agents/tokenize/__init__.py](livekit-agents/livekit/agents/tokenize/__init__.py)
- [livekit-agents/livekit/agents/tokenize/_basic_hyphenator.py](livekit-agents/livekit/agents/tokenize/_basic_hyphenator.py)
- [livekit-agents/livekit/agents/tokenize/_basic_sent.py](livekit-agents/livekit/agents/tokenize/_basic_sent.py)
- [livekit-agents/livekit/agents/tokenize/_basic_word.py](livekit-agents/livekit/agents/tokenize/_basic_word.py)
- [livekit-agents/livekit/agents/tokenize/basic.py](livekit-agents/livekit/agents/tokenize/basic.py)
- [livekit-agents/livekit/agents/tokenize/token_stream.py](livekit-agents/livekit/agents/tokenize/token_stream.py)
- [livekit-agents/livekit/agents/tokenize/tokenizer.py](livekit-agents/livekit/agents/tokenize/tokenizer.py)
- [livekit-agents/livekit/agents/vad.py](livekit-agents/livekit/agents/vad.py)
- [livekit-plugins/livekit-plugins-browser/README.md](livekit-plugins/livekit-plugins-browser/README.md)
- [livekit-plugins/livekit-plugins-browser/livekit/plugins/browser/__init__.py](livekit-plugins/livekit-plugins-browser/livekit/plugins/browser/__init__.py)
- [livekit-plugins/livekit-plugins-browser/livekit/plugins/browser/log.py](livekit-plugins/livekit-plugins-browser/livekit/plugins/browser/log.py)
- [livekit-plugins/livekit-plugins-browser/livekit/plugins/browser/session.py](livekit-plugins/livekit-plugins-browser/livekit/plugins/browser/session.py)
- [livekit-plugins/livekit-plugins-browser/pyproject.toml](livekit-plugins/livekit-plugins-browser/pyproject.toml)
- [livekit-plugins/livekit-plugins-nltk/livekit/plugins/nltk/sentence_tokenizer.py](livekit-plugins/livekit-plugins-nltk/livekit/plugins/nltk/sentence_tokenizer.py)
- [livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/onnx_model.py](livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/onnx_model.py)
- [livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/resources/silero_vad.onnx](livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/resources/silero_vad.onnx)
- [livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/vad.py](livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/vad.py)
- [livekit-plugins/livekit-plugins-turn-detector/README.md](livekit-plugins/livekit-plugins-turn-detector/README.md)
- [livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/__init__.py](livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/__init__.py)
- [livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/base.py](livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/base.py)
- [livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/english.py](livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/english.py)
- [livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/log.py](livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/log.py)
- [livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/models.py](livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/models.py)
- [livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/multilingual.py](livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/multilingual.py)
- [tests/fake_vad.py](tests/fake_vad.py)
- [tests/test_e2e_latency_handoff.py](tests/test_e2e_latency_handoff.py)
- [tests/test_tokenize_sentence_spans.py](tests/test_tokenize_sentence_spans.py)
- [tests/test_tokenizer.py](tests/test_tokenizer.py)
- [tests/test_vad.py](tests/test_vad.py)

</details>



This page documents utility plugins and helper components that enhance the core voice processing pipeline in the LiveKit Agents framework. These utilities include Voice Activity Detection (VAD) implementations (`Silero`, `livekit-local-inference`), turn detection models (EOU, multilingual), and text tokenization utilities (`NLTK`, `BlingFire`).

---

## Voice Activity Detection (VAD)

Voice Activity Detection is used to distinguish speech from silence or background noise, enabling accurate turn detection and reducing unnecessary processing of non-speech audio.

### VAD Abstractions

The base `VAD` class defines the interface for all VAD implementations, providing a `stream()` method to process audio and emitting `metrics_collected` events [livekit-agents/livekit/agents/vad.py:76-95](). A `VADStream` handles the asynchronous flow of `rtc.AudioFrame` objects and produces `VADEvent` objects [livekit-agents/livekit/agents/vad.py:98-115]().

**VAD Event Types:**
- `START_OF_SPEECH`: Detected the beginning of a speech segment [livekit-agents/livekit/agents/vad.py:20]().
- `INFERENCE_DONE`: A single inference cycle completed, containing probability scores and inference duration [livekit-agents/livekit/agents/vad.py:21](), [livekit-agents/livekit/agents/vad.py:55-59]().
- `END_OF_SPEECH`: Detected the end of a speech segment [livekit-agents/livekit/agents/vad.py:22]().

### Silero VAD

The Silero VAD plugin provides local, on-device voice activity detection using an ONNX model [livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/vad.py:52-57](). It supports 8KHz and 16KHz sample rates [livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/vad.py:119-121]().

**Implementation Details:**
- **Model Loading**: Uses `onnxruntime` to load the Silero model. The `load` method initializes the `InferenceSession` [livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/vad.py:59-141]().
- **State Management**: The `OnnxModel` maintains internal RNN states (`_rnn_state`) and an input buffer to allow stateful processing of sequential audio windows [livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/onnx_model.py:69-73]().
- **Streaming**: `VAD.stream()` creates a `VADStream` which manages the `OnnxModel` instance for inference [livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/vad.py:162-177]().
- **Configuration**: Supports tuning via `activation_threshold`, `deactivation_threshold`, `min_speech_duration`, and `min_silence_duration` [livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/vad.py:179-200]().
- **Flushing**: The `flush()` method on `VADStream` allows the pipeline to recover from out-of-band signals by dropping accumulated speech/silence state [livekit-agents/livekit/agents/vad.py:155-166]().

### `livekit-local-inference` VAD

The `livekit.agents.inference.VAD` class provides a VAD implementation backed by the `livekit-local-inference` library [livekit-agents/livekit/agents/inference/vad.py:51-52](). This implementation uses a native model singleton loaded once at module import, with each stream allocating its own per-instance LSTM/context state [livekit-agents/livekit/agents/inference/vad.py:53-55]().

**Implementation Details:**
- **Executor Management**: By default, each stream uses a dedicated one-worker `ThreadPoolExecutor` [livekit-agents/livekit/agents/inference/vad.py:151-153](). If an executor is provided, the caller is responsible for its shutdown [livekit-agents/livekit/agents/inference/vad.py:69-70]().
- **Model**: Currently supports the "silero" model [livekit-agents/livekit/agents/inference/vad.py:72-73]().
- **Options**: Configurable with parameters like `min_speech_duration`, `min_silence_duration`, `prefix_padding_duration`, `max_buffered_speech`, `activation_threshold`, and `deactivation_threshold` [livekit-agents/livekit/agents/inference/vad.py:62-68](). These options can be updated dynamically for all active streams [livekit-agents/livekit/agents/inference/vad.py:108-139]().
- **Native VAD**: Internally uses `livekit.local_inference.VAD` [livekit-agents/livekit/agents/inference/vad.py:154]().
- **Checkpoint Matching**: Tests ensure that the Silero plugin and `livekit.agents.inference.VAD` run the same underlying checkpoint, despite shipping models separately [tests/test_vad.py:199-204]().

VAD Architecture: From Audio to Events
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        AU["UserAudioStream"]
    end

    subgraph "Code_Entity_Space"
        VS["vad.VADStream"]
        OM["silero.onnx_model.OnnxModel"]
        ORT["onnxruntime.InferenceSession"]
        VE["vad.VADEvent"]
        NIVAD["livekit.local_inference.VAD"]
        INFVAD["inference.VAD"]
        INFVS["inference._VADStream"]
    end

    AU -->|"push_frame()"| VS
    VS -- "Silero Plugin" --> OM
    OM -->|"run()"| ORT
    ORT -->|"probability"| OM
    OM -->|"yield"| VE

    AU -->|"push_frame()"| INFVS
    INFVS -- "livekit-local-inference" --> NIVAD
    NIVAD -->|"probability"| INFVS
    INFVS -->|"yield"| VE

    VE -->|"START_OF_SPEECH"| Agent["AgentPipeline"]
```
Sources: [livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/vad.py:52-200](), [livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/onnx_model.py:53-103](), [livekit-agents/livekit/agents/vad.py:18-74](), [livekit-agents/livekit/agents/vad.py:155-166](), [livekit-agents/livekit/agents/inference/vad.py:51-176](), [tests/test_vad.py:199-204]()

---

## Turn Detection Utilities (EOU)

Traditional VAD-based end-of-turn detection often fails because it lacks linguistic context. The `livekit-plugins-turn-detector` provides End-of-Utterance (EOU) models that analyze the transcript (chat context) to determine if a user has actually finished their thought [livekit-plugins/livekit-plugins-turn-detector/README.md:1-9]().

**Note:** This plugin is deprecated in favor of `livekit.agents.inference.TurnDetector`, which ships with `livekit-agents` directly [livekit-plugins/livekit-plugins-turn-detector/README.md:3]().

### Architecture and Data Flow

The turn detector operates as a `Plugin` and uses an `_InferenceRunner` to execute model logic in a separate process via the `InferenceExecutor` [livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/base.py:16-17](), [livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/base.py:191-193]().

Turn Detection Sequence
```mermaid
graph TD
    subgraph "Agent_Process"
        CC["llm.ChatContext"]
        MD["turn_detector.multilingual.MultilingualModel"]
    end

    subgraph "Inference_Process_IPC"
        IR["turn_detector.base._EUORunnerMultilingual"]
        ORT["onnxruntime.InferenceSession"]
        TOK["transformers.AutoTokenizer"]
    end

    CC --> MD
    MD -->|"InferenceExecutor.do_inference()"| IR
    IR --> TOK
    TOK -->|"input_ids"| ORT
    ORT -->|"eou_probability"| IR
    IR -->|"JSON_Bytes"| MD
    MD -->|"float_probability"| CC
```
Sources: [livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/base.py:151-178](), [livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/multilingual.py:63-106]()

### Multilingual vs. English Models

- **Multilingual Model**: Supports multiple languages and uses specific model revisions defined in `MODEL_REVISIONS` [livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/models.py:4-7](). The `MultilingualModel` can fetch language-specific `unlikely_threshold` values from a remote inference URL if configured [livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/multilingual.py:42-58]().
- **English Model**: Specifically optimized for English text [livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/models.py:3-5]().
- **Remote Inference**: If `LIVEKIT_REMOTE_EOT_URL` is set, the plugin can route requests to a remote inference server via HTTP POST requests [livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/multilingual.py:110-114]().

Sources: [livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/base.py:151-189](), [livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/multilingual.py:18-35](), [livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/multilingual.py:42-58](), [livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/models.py:1-9]()

---

## Tokenization Utilities

### XML-Aware Tokenization
The framework provides specialized handling for XML tags (often used in expressive TTS markup) during tokenization. The `_xml_wrap_tokenizer` ensures that markup tags are treated as atomic units and are not split across tokens by stripping them before tokenization and remapping offsets back to the original text [livekit-agents/livekit/agents/tokenize/token_stream.py:74-146]().

### NLTK Plugin
The NLTK plugin provides a `SentenceTokenizer` based on the Natural Language Toolkit. It is primarily used for splitting LLM text streams into sentences before sending them to a TTS engine.

- **Data Management**: Automatically downloads required datasets (like `punkt`) via `NltkPlugin().download_files()` [tests/test_tokenizer.py:10-11]().
- **Performance**: Validated to support standard English sentence boundaries but lacks native support for character-based languages like CJK [tests/test_tokenizer.py:55-65]().

### BlingFire Plugin
The BlingFire plugin provides high-performance text tokenization using Microsoft's BlingFire library. The `blingfire.SentenceTokenizer` is used for high-speed sentence segmentation [tests/test_tokenizer.py:86]().

### Basic Tokenizers
Rule-based `basic.SentenceTokenizer` and `basic.WordTokenizer` are provided for general use [tests/test_tokenizer.py:81-84](). They support `retain_format=True` to preserve whitespace and newlines [tests/test_tokenizer.py:42-53](). The `split_sentences` function uses a series of regex patterns to handle prefixes (e.g., Mr., Dr.), websites, and end-of-sentence punctuation [livekit-agents/livekit/agents/tokenize/_basic_sent.py:5-48]().

Tokenizer Comparison Logic
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        T["RawTextInput"]
    end

    subgraph "Code_Entity_Space"
        NT["nltk.SentenceTokenizer"]
        BT["basic.SentenceTokenizer"]
        BF["blingfire.SentenceTokenizer"]
    end

    T --> NT
    T --> BT
    T --> BF

    NT -->|"Sentences"| S1["SpeechPipeline"]
    BT -->|"Sentences"| S1
    BF -->|"Sentences"| S1
```
Sources: [tests/test_tokenizer.py:11-85](), [livekit-agents/livekit/agents/tokenize/token_stream.py:74-146](), [livekit-agents/livekit/agents/tokenize/_basic_sent.py:5-79]()

---

## Inference Infrastructure

Many utility plugins (like the Turn Detector and Silero VAD) utilize the `_InferenceRunner` and `InferenceExecutor` to offload CPU-intensive tasks to a separate process, preventing the main event loop from being blocked [livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/base.py:16-17]().

- **Silero Optimization**: The Silero plugin optimizes ONNX sessions by disabling spinning and limiting thread counts to 1 to minimize CPU overhead [livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/onnx_model.py:36-41]().
- **Turn Detector Resource Usage**: Designed to run on the same server as agents, requiring <500MB of RAM [livekit-plugins/livekit-plugins-turn-detector/README.md:52-55]().
- **IPC Protocol**: Communication between the agent process and the inference process uses a custom binary protocol defined in `channel.py`, supporting structured messages with integer, float, and string serialization [livekit-agents/livekit/agents/ipc/channel.py:24-120]().

Sources: [livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/base.py:109-138](), [livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/onnx_model.py:36-50](), [livekit-agents/livekit/agents/ipc/channel.py:24-120]()

---

# Page: Plugin Adapters and Patterns

# Plugin Adapters and Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/other/cartesia.py](examples/other/cartesia.py)
- [livekit-agents/livekit/agents/llm/duplex.py](livekit-agents/livekit/agents/llm/duplex.py)
- [livekit-agents/livekit/agents/llm/duplex_adapter.py](livekit-agents/livekit/agents/llm/duplex_adapter.py)
- [livekit-agents/livekit/agents/llm/fallback_adapter.py](livekit-agents/livekit/agents/llm/fallback_adapter.py)
- [livekit-agents/livekit/agents/llm/realtime_fallback_adapter.py](livekit-agents/livekit/agents/llm/realtime_fallback_adapter.py)
- [livekit-agents/livekit/agents/stt/fallback_adapter.py](livekit-agents/livekit/agents/stt/fallback_adapter.py)
- [livekit-agents/livekit/agents/tts/fallback_adapter.py](livekit-agents/livekit/agents/tts/fallback_adapter.py)
- [livekit-agents/livekit/agents/utils/connection_pool.py](livekit-agents/livekit/agents/utils/connection_pool.py)
- [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/__init__.py](livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/__init__.py)
- [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/_recognize_streams/__init__.py](livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/_recognize_streams/__init__.py)
- [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/_recognize_streams/auto_finalize_recognize_stream.py](livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/_recognize_streams/auto_finalize_recognize_stream.py)
- [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/_recognize_streams/cartesia_recognize_stream.py](livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/_recognize_streams/cartesia_recognize_stream.py)
- [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/_recognize_streams/legacy_recognize_stream.py](livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/_recognize_streams/legacy_recognize_stream.py)
- [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/constants.py](livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/constants.py)
- [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/models.py](livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/models.py)
- [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/stt.py](livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/stt.py)
- [livekit-plugins/livekit-plugins-langchain/livekit/plugins/langchain/version.py](livekit-plugins/livekit-plugins-langchain/livekit/plugins/langchain/version.py)
- [livekit-plugins/livekit-plugins-langchain/pyproject.toml](livekit-plugins/livekit-plugins-langchain/pyproject.toml)
- [tests/fake_realtime.py](tests/fake_realtime.py)
- [tests/test_connection_pool.py](tests/test_connection_pool.py)
- [tests/test_duplex_adapter.py](tests/test_duplex_adapter.py)
- [tests/test_llm_fallback.py](tests/test_llm_fallback.py)
- [tests/test_plugin_cartesia_tts.py](tests/test_plugin_cartesia_tts.py)
- [tests/test_realtime_fallback.py](tests/test_realtime_fallback.py)
- [tests/test_stt_fallback.py](tests/test_stt_fallback.py)
- [tests/test_tts_fallback.py](tests/test_tts_fallback.py)

</details>





This page documents the adapter patterns and utility components that extend the capabilities of AI model providers in LiveKit Agents. These patterns enable converting between streaming and non-streaming APIs, implementing high availability with automatic failover, managing persistent connections efficiently, and integrating with external orchestration frameworks like LangGraph.

For information about specific provider implementations, see [LLM Providers](5.1), [Speech-to-Text Providers](5.2), [Text-to-Speech Providers](5.3), and [Realtime Models](5.4). For VAD utilities, see [VAD and Utilities](5.5).

---

## Overview of Adapter Patterns

Adapters wrap provider implementations to add cross-cutting functionality without modifying the underlying provider code. The framework provides several adapter classes that implement the same interfaces as the base providers (`TTS`, `STT`, `LLM`, `RealtimeModel`) while delegating to wrapped implementations.

### Adapter and Provider Hierarchy

Title: "Adapter and Provider Hierarchy"
```mermaid
graph TB
    subgraph "Base_Interfaces"
        TTSBase["tts.TTS"]
        STTBase["stt.STT"]
        LLMBase["llm.LLM"]
        RTBase["llm.RealtimeModel"]
    end
    
    subgraph "Adapters"
        StreamAdapterTTS["tts.StreamAdapter"]
        FallbackAdapterTTS["tts.FallbackAdapter"]
        StreamAdapterSTT["stt.StreamAdapter"]
        FallbackAdapterSTT["stt.FallbackAdapter"]
        LLMAdapterLC["langchain.LLMAdapter"]
        FallbackAdapterLLM["llm.FallbackAdapter"]
        RTFallback["llm.RealtimeModelFallbackAdapter"]
    end
    
    subgraph "Provider_Implementations"
        OpenAITTS["openai.TTS"]
        DeepgramSTT["deepgram.STT"]
        ElevenLabsTTS["elevenlabs.TTS"]
        CartesiaTTS["cartesia.TTS"]
        OpenAILLM["openai.LLM"]
        OpenAIRT["openai.RealtimeModel"]
    end
    
    subgraph "Utilities"
        ConnPool["utils.ConnectionPool"]
        APIConnectOpts["types.APIConnectOptions"]
    end
    
    TTSBase -.->|"extends"| StreamAdapterTTS
    TTSBase -.->|"extends"| FallbackAdapterTTS
    STTBase -.->|"extends"| FallbackAdapterSTT
    LLMBase -.->|"extends"| LLMAdapterLC
    LLMBase -.->|"extends"| FallbackAdapterLLM
    RTBase -.->|"extends"| RTFallback
    
    StreamAdapterTTS -->|"wraps"| OpenAITTS
    FallbackAdapterTTS -->|"manages"| ElevenLabsTTS
    FallbackAdapterTTS -->|"manages"| CartesiaTTS
    RTFallback -->|"manages"| OpenAIRT
    
    DeepgramSTT -.->|"uses"| ConnPool
    CartesiaTTS -.->|"uses"| ConnPool
    
    OpenAITTS -.->|"uses"| APIConnectOpts
```

Sources: [livekit-agents/livekit/agents/tts/fallback_adapter.py:53-55](), [livekit-agents/livekit/agents/stt/fallback_adapter.py:45-47](), [livekit-agents/livekit/agents/llm/fallback_adapter.py:34-36](), [livekit-plugins/livekit-plugins-langchain/livekit/plugins/langchain/langgraph.py:38-47](), [livekit-agents/livekit/agents/llm/realtime_fallback_adapter.py:89-92]()

---

## FallbackAdapter Pattern

The `FallbackAdapter` pattern provides high availability by managing multiple provider instances with automatic failover. When a provider fails, the adapter automatically switches to a backup provider and attempts to recover the failed provider in the background.

### LLM FallbackAdapter

The `llm.FallbackAdapter` implements the fallback pattern for Large Language Models [livekit-agents/livekit/agents/llm/fallback_adapter.py:37-43](). It manages multiple `LLM` instances and uses a `FallbackLLMStream` to handle the chat session [livekit-agents/livekit/agents/llm/fallback_adapter.py:44-46](), [livekit-agents/livekit/agents/llm/fallback_adapter.py:126-134](). 

- **Retry Logic**: It supports internal retries per LLM before falling back to the next instance in the list via `max_retry_per_llm` [livekit-agents/livekit/agents/llm/fallback_adapter.py:50](), [livekit-agents/livekit/agents/llm/fallback_adapter.py:75]().
- **Status Management**: Tracks availability using `_LLMStatus` [livekit-agents/livekit/agents/llm/fallback_adapter.py:26-29](), [livekit-agents/livekit/agents/llm/fallback_adapter.py:79-81]().
- **Recovery Monitoring**: Uses background recovery tasks to verify if a previously failed LLM has become available again [livekit-agents/livekit/agents/llm/fallback_adapter.py:28]() [livekit-agents/livekit/agents/llm/fallback_adapter.py:90-93]().
- **Metrics Labeling**: The `metrics_metadata` property always reflects the `_active_instance`, ensuring metrics are attributed to the provider actually serving traffic [livekit-agents/livekit/agents/llm/fallback_adapter.py:84](), [livekit-agents/livekit/agents/llm/fallback_adapter.py:112-114]().

Title: "LLM Fallback Logic Flow"
```mermaid
graph TD
    Request["llm.chat"] --> Adapter["llm.FallbackAdapter"]
    Adapter --> Stream["llm.FallbackLLMStream"]
    Stream --> Attempt["_try_generate"]
    Attempt -- "Success" --> Output["Yield ChatChunk"]
    Attempt -- "APIError / Timeout" --> MarkFailed["Mark LLM unavailable"]
    MarkFailed --> Recovery["Spawn recovering_task"]
    MarkFailed --> Next["Try next LLM"]
    Recovery -- "Success" --> MarkAvailable["Mark LLM available"]
```

Sources: [livekit-agents/livekit/agents/llm/fallback_adapter.py:26-134](), [livekit-agents/livekit/agents/llm/llm.py:145-147]()

### TTS FallbackAdapter

The `tts.FallbackAdapter` manages a list of `TTS` instances [livekit-agents/livekit/agents/tts/fallback_adapter.py:56-66](). It tracks the availability of each instance using `_TTSStatus` [livekit-agents/livekit/agents/tts/fallback_adapter.py:40-48]().

**Key Features:**
- **Automatic Resampling**: If provided TTS instances have different sample rates, the adapter resamples audio to a common target rate (defaulting to the maximum among them) [livekit-agents/livekit/agents/tts/fallback_adapter.py:89-91](), [livekit-agents/livekit/agents/tts/fallback_adapter.py:112-123]().
- **Background Recovery**: When a provider fails, recovery tasks like `recovering_synthesize_task` and `recovering_stream_task` are spawned to periodically check if the provider has become available again [livekit-agents/livekit/agents/tts/fallback_adapter.py:45-46](), [livekit-agents/livekit/agents/tts/fallback_adapter.py:178-183]().
- **Event Emission**: Emits `tts_availability_changed` when a provider's status changes [livekit-agents/livekit/agents/tts/fallback_adapter.py:51-54]().

Sources: [livekit-agents/livekit/agents/tts/fallback_adapter.py:39-183](), [tests/test_tts_fallback.py:147-176]()

### STT FallbackAdapter

The `stt.FallbackAdapter` provides failover for Speech-to-Text providers [livekit-agents/livekit/agents/stt/fallback_adapter.py:45-50](). It can automatically wrap batch-only STT providers with a `StreamAdapter` if a `VAD` is provided during initialization [livekit-agents/livekit/agents/stt/fallback_adapter.py:64-82](). 

- **Status Tracking**: Tracks provider status via `_STTStatus` which includes separate recovery tasks for `recognize` and `stream` calls [livekit-agents/livekit/agents/stt/fallback_adapter.py:39-43](), [livekit-agents/livekit/agents/stt/fallback_adapter.py:107-114]().
- **Capabilities Alignment**: The adapter's `STTCapabilities` are derived from the intersection of the capabilities of all managed STT instances, ensuring consistency during failover [livekit-agents/livekit/agents/stt/fallback_adapter.py:86-98]().

Sources: [livekit-agents/livekit/agents/stt/fallback_adapter.py:38-114]()

### Realtime Model FallbackAdapter

The `RealtimeModelFallbackAdapter` allows for seamless switching between low-latency `RealtimeModel` instances [livekit-agents/livekit/agents/llm/realtime_fallback_adapter.py:90-94]().

- **Capability Merging**: "Hard" capabilities like `audio_output` and `turn_detection` must match across all models in the adapter [livekit-agents/livekit/agents/llm/realtime_fallback_adapter.py:38-43](), [livekit-agents/livekit/agents/llm/realtime_fallback_adapter.py:71-82](). "Soft" capabilities are conservatively ANDed [livekit-agents/livekit/agents/llm/realtime_fallback_adapter.py:45-57](), [livekit-agents/livekit/agents/llm/realtime_fallback_adapter.py:84-86]().
- **Session Swapping**: The `_FallbackRealtimeSession` wraps the underlying model session. If a failure occurs, it swaps the child session while preserving chat context, instructions, and tools [livekit-agents/livekit/agents/llm/realtime_fallback_adapter.py:161-176]().
- **Event Forwarding**: Stable per-event forwarders ensure that events from the active child session are emitted by the wrapper session to the rest of the pipeline [livekit-agents/livekit/agents/llm/realtime_fallback_adapter.py:178-188]().

Sources: [livekit-agents/livekit/agents/llm/realtime_fallback_adapter.py:38-188](), [tests/test_realtime_fallback.py:112-130]()

---

## Connection Pooling

The `ConnectionPool` utility manages persistent connections (like WebSockets) to minimize handshake overhead and reduce Time-to-First-Byte (TTFB) [livekit-agents/livekit/agents/utils/connection_pool.py:14-19]().

- **Lifecycle Management**: Connections are automatically returned to the pool using the `connection` async context manager [livekit-agents/livekit/agents/utils/connection_pool.py:103-118]().
- **Session Duration**: Supports `max_session_duration` to force reconnection after a set time, ensuring long-lived connections do not become stale [livekit-agents/livekit/agents/utils/connection_pool.py:24](), [livekit-agents/livekit/agents/utils/connection_pool.py:38]().
- **Prewarming**: The `prewarm()` method initiates a background task to establish a connection before the first actual request [livekit-agents/livekit/agents/utils/connection_pool.py:58]().
- **Drain Logic**: Queues expired or removed connections in `_to_close` and closes them during the next `get()` cycle via `_drain_to_close` [livekit-agents/livekit/agents/utils/connection_pool.py:48](), [livekit-agents/livekit/agents/utils/connection_pool.py:88-101]().

Sources: [livekit-agents/livekit/agents/utils/connection_pool.py:14-101]()

---

## LangChain and LangGraph Integration

The framework provides specialized adapters to bridge the `livekit.agents.llm` interface with the LangChain ecosystem.

### LLMAdapter (LangGraph)

The `langchain.LLMAdapter` wraps a LangGraph `PregelProtocol` graph, allowing it to be used as a standard LLM node in an agent pipeline [livekit-plugins/livekit-plugins-langchain/livekit/plugins/langchain/langgraph.py:38-47]().

Title: "LangGraph Adapter Data Flow"
```mermaid
graph LR
    subgraph "LiveKit_Space"
        Ctx["llm.ChatContext"]
        Chunk["llm.ChatChunk"]
    end
    
    subgraph "Adapter_Logic"
        LLMAdapter["langchain.LLMAdapter"]
        Stream["langchain.LangGraphStream"]
    end
    
    subgraph "LangGraph_Space"
        Graph["PregelProtocol"]
        State["State dict"]
    end
    
    Ctx -->|"_chat_ctx_to_state"| State
    State --> Graph
    Graph -->|"astream"| Stream
    Stream -->|"_to_chat_chunk"| Chunk
```

**Data Flow Details:**
1. **Context Conversion**: The `ChatContext` is converted into a LangGraph state dictionary containing message objects [livekit-plugins/livekit-plugins-langchain/livekit/plugins/langchain/langgraph.py:176-190]().
2. **Streaming Modes**: The adapter supports `messages` and `custom` stream modes from LangGraph. It converts graph outputs into `llm.ChatChunk` events [livekit-plugins/livekit-plugins-langchain/livekit/plugins/langchain/langgraph.py:140-174]().
3. **Multi-mode Support**: If multiple stream modes are provided, the adapter handles the tuple-wrapped output format returned by LangGraph [livekit-plugins/livekit-plugins-langchain/livekit/plugins/langchain/langgraph.py:141-160]().

Sources: [livekit-plugins/livekit-plugins-langchain/livekit/plugins/langchain/langgraph.py:38-190]()

---

## Stream Conversions

### StreamAdapter (Batch to Streaming)
The `StreamAdapter` converts non-streaming AI providers into streaming-capable ones by managing buffers and tokenization.

- **TTS StreamAdapter**: Wraps a `TTS` instance and uses a `SentenceTokenizer` to segment input text [livekit-agents/livekit/agents/tts/stream_adapter.py:25-41](). It synthesizes audio for each sentence individually and streams the resulting frames [livekit-agents/livekit/agents/tts/stream_adapter.py:132-137]().
- **Text Pacing**: Optionally uses a `SentenceStreamPacer` to control the release of text tokens to the synthesis task, ensuring audio generation does not outpace perception or interruption handling [livekit-agents/livekit/agents/tts/stream_adapter.py:31](), [livekit-agents/livekit/agents/tts/stream_adapter.py:43-47]().
- **STT StreamAdapter**: Converts batch STT providers into streaming ones. It requires a `VAD` to segment audio into speech chunks before sending them to the `recognize` method of the underlying STT [livekit-agents/livekit/agents/stt/fallback_adapter.py:67-79]().

### Cartesia Auto-Finalization
Providers like Cartesia implement specialized streaming patterns such as `AutoFinalizeRecognizeStream` which ignores manual `flush` calls and relies on the STT model's internal turn detection (`turn.end` event) to emit final transcripts [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/_recognize_streams/auto_finalize_recognize_stream.py:195-205]().

Sources: [livekit-agents/livekit/agents/tts/stream_adapter.py:25-147](), [livekit-agents/livekit/agents/stt/fallback_adapter.py:64-82](), [livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/_recognize_streams/auto_finalize_recognize_stream.py:195-205]()

---

## Summary of Patterns

| Pattern | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Failover (TTS)** | `tts.FallbackAdapter` | Multi-provider redundancy and recovery [livekit-agents/livekit/agents/tts/fallback_adapter.py:53]() |
| **Failover (LLM)** | `llm.FallbackAdapter` | Failover and retry logic for LLM requests [livekit-agents/livekit/agents/llm/fallback_adapter.py:34]() |
| **Failover (STT)** | `stt.FallbackAdapter` | Automatic failover for speech recognition [livekit-agents/livekit/agents/stt/fallback_adapter.py:45]() |
| **Failover (Realtime)** | `llm.RealtimeModelFallbackAdapter` | Seamless switching between multimodal models [livekit-agents/livekit/agents/llm/realtime_fallback_adapter.py:89]() |
| **Streaming** | `tts.StreamAdapter` | Converts batch TTS to streaming via tokenization [livekit-agents/livekit/agents/tts/stream_adapter.py:25]() |
| **Pooling** | `utils.ConnectionPool` | Reuses persistent connections for low latency [livekit-agents/livekit/agents/utils/connection_pool.py:14]() |
| **Integration** | `langchain.LLMAdapter` | Wraps LangGraph as a LiveKit LLM [livekit-plugins/livekit-plugins-langchain/livekit/plugins/langchain/langgraph.py:38]() |

Sources: [livekit-agents/livekit/agents/tts/fallback_adapter.py:53](), [livekit-agents/livekit/agents/llm/fallback_adapter.py:34](), [livekit-agents/livekit/agents/stt/fallback_adapter.py:45](), [livekit-agents/livekit/agents/llm/realtime_fallback_adapter.py:89](), [livekit-agents/livekit/agents/tts/stream_adapter.py:25](), [livekit-agents/livekit/agents/utils/connection_pool.py:14](), [livekit-plugins/livekit-plugins-langchain/livekit/plugins/langchain/langgraph.py:38]()

---

# Page: LiveKit Cloud Inference Gateway

# LiveKit Cloud Inference Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/homepage/knowledge_base/products/agents-on-livekit-cloud.md](examples/homepage/knowledge_base/products/agents-on-livekit-cloud.md)
- [examples/homepage/knowledge_base/products/livekit-inference.md](examples/homepage/knowledge_base/products/livekit-inference.md)
- [examples/homepage/prompts/agents_sdks.md](examples/homepage/prompts/agents_sdks.md)
- [livekit-agents/livekit/agents/inference/_utils.py](livekit-agents/livekit/agents/inference/_utils.py)
- [livekit-agents/livekit/agents/inference/eot/base.py](livekit-agents/livekit/agents/inference/eot/base.py)
- [livekit-agents/livekit/agents/inference/eot/detector.py](livekit-agents/livekit/agents/inference/eot/detector.py)
- [livekit-agents/livekit/agents/inference/eot/transports.py](livekit-agents/livekit/agents/inference/eot/transports.py)
- [livekit-agents/livekit/agents/inference/llm.py](livekit-agents/livekit/agents/inference/llm.py)
- [livekit-agents/livekit/agents/inference/stt.py](livekit-agents/livekit/agents/inference/stt.py)
- [livekit-agents/livekit/agents/inference/tts.py](livekit-agents/livekit/agents/inference/tts.py)
- [livekit-agents/livekit/agents/ipc/inference_proc_executor.py](livekit-agents/livekit/agents/ipc/inference_proc_executor.py)
- [livekit-agents/livekit/agents/utils/http_context.py](livekit-agents/livekit/agents/utils/http_context.py)
- [tests/test_audio_turn_detector_fallback.py](tests/test_audio_turn_detector_fallback.py)
- [tests/test_http_context_helper.py](tests/test_http_context_helper.py)
- [tests/test_inference_llm_retry.py](tests/test_inference_llm_retry.py)
- [tests/test_inference_stt_fallback.py](tests/test_inference_stt_fallback.py)
- [tests/test_inference_stt_start_of_speech.py](tests/test_inference_stt_start_of_speech.py)
- [tests/test_inference_tts_alignment.py](tests/test_inference_tts_alignment.py)
- [tests/test_inference_tts_fallback.py](tests/test_inference_tts_fallback.py)
- [tests/test_inference_utils.py](tests/test_inference_utils.py)
- [tests/test_language.py](tests/test_language.py)
- [tests/test_plugin_google_stt.py](tests/test_plugin_google_stt.py)
- [tests/test_session_options_report.py](tests/test_session_options_report.py)

</details>



The LiveKit Cloud Inference Gateway provides a unified interface for routing AI model requests (LLM, STT, TTS, EOT, and Interruption detection) through the LiveKit Cloud infrastructure. This system allows agents to use high-performance models from various providers (OpenAI, Google, Cartesia, Deepgram, AssemblyAI, xAI, etc.) using a single set of LiveKit credentials, while benefiting from optimized routing, built-in fallback mechanisms, simplified authentication, and automated quota telemetry.

Sources: [livekit-agents/livekit/agents/inference/_utils.py:14-38](), [livekit-agents/livekit/agents/inference/llm.py:121-175]()

## Overview and Architecture

The inference system is designed to abstract away provider-specific SDKs and authentication. It consists of specialized client implementations that communicate with the LiveKit Cloud gateway via HTTP or WebSockets.

### Inference Request Path
In the multi-process architecture of LiveKit Agents, inference requests are coordinated through specialized runners. The system ensures that high-latency AI operations do not block the main agent logic.

```mermaid
graph TD
    subgraph "JobProcess ["livekit.agents.job.JobContext"]"
        A["Agent Logic"] -- "calls" --> B["Inference Client"]
        B -- "STT/TTS/LLM" --> C["Inference Transport"]
    end

    subgraph "LiveKit Cloud"
        C -- "HTTPS/WSS + JWT" --> G["Cloud Inference Gateway"]
        G -- "Provider Protocol" --> H["AI Provider API"]
    end

    subgraph "Telemetry"
        G -- "Quota Headers" --> C
    end

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [livekit-agents/livekit/agents/inference/_utils.py:14-38]()

## Authentication and Access Tokens

The gateway uses JWT-based authentication. The `create_access_token` utility generates short-lived tokens using the developer's LiveKit API credentials.

Key implementation details:
*   **Token Generation**: Tokens are created using `livekit.api.AccessToken` with `InferenceGrants(perform=True)` [livekit-agents/livekit/agents/inference/_utils.py:133-141]().
*   **Default URL**: Requests are routed to `https://agent-gateway.livekit.cloud/v1` by default. If `LIVEKIT_URL` contains `.staging.livekit.cloud`, it switches to the staging gateway [livekit-agents/livekit/agents/inference/_utils.py:54-70]().
*   **Identification Headers**: Requests include `X-LiveKit-Room-ID`, `X-LiveKit-Job-ID`, and `X-LiveKit-Agent-ID`. The `X-LiveKit-Agent-ID` is only included if the room is connected to ensure the `local_participant.sid` is available [livekit-agents/livekit/agents/inference/_utils.py:73-119]().
*   **Quota Telemetry**: The gateway stamps responses with quota headers (RPM, TPM, and Token Credits) which are extracted via `extract_quota_usage` for logging and monitoring [livekit-agents/livekit/agents/inference/_utils.py:26-51]().

Sources: [livekit-agents/livekit/agents/inference/_utils.py:14-141](), [livekit-agents/livekit/agents/inference/llm.py:30-36]()

## LLM Gateway

The `livekit.agents.inference.llm.LLM` class provides an OpenAI-compatible interface that routes requests through the gateway.

### Key Features
*   **Model Aliases**: Supports models from `OpenAI` (gpt-4o, gpt-5), `Google` (Gemini 2.5/3.1/3.5), `MoonshotAI` (Kimi), `DeepSeek` (v3), `ZAI` (glm-5.1), and `xAI` (Grok-4) [livekit-agents/livekit/agents/inference/llm.py:121-175]().
*   **Parameter Normalization**: The `drop_unsupported_params` function automatically removes parameters (like `temperature`, `top_p`, or `presence_penalty`) when using reasoning models (e.g., `o1`, `o3`, `grok-4-fast-reasoning`) that do not support them [livekit-agents/livekit/agents/inference/llm.py:80-97]().
*   **Reasoning Effort**: Handles compatibility for `reasoning_effort` when function tools are present, dropping it for specific model prefixes like `gpt-5.2` and `gpt-5.4` [livekit-agents/livekit/agents/inference/llm.py:72-74]().
*   **Thinking Tags**: Supports model-specific "thought" tags (e.g., `<|channel>thought` for Gemma) to handle internal reasoning output [livekit-agents/livekit/agents/inference/llm.py:75-77]().

Sources: [livekit-agents/livekit/agents/inference/llm.py:42-175](), [livekit-agents/livekit/agents/inference/llm.py:226-240]()

## STT and TTS Gateway

The STT and TTS modules provide recognition and synthesis capabilities with robust provider support and a server-side fallback mechanism.

### Provider Support
| Type | Providers Supported | Example Aliases |
| :--- | :--- | :--- |
| **STT** | Deepgram (Nova 2/3, Flux), Cartesia (Ink 2), AssemblyAI (Universal), xAI, Speechmatics, Inworld, Google | `deepgram/nova-3`, `assemblyai/u3-rt-pro`, `cartesia/ink-whisper` |
| **TTS** | Cartesia (Sonic), Deepgram (Aura), Rime (Mist/Coda), Inworld, xAI, FishAudio | `cartesia/sonic-3`, `rime/coda` |

Sources: [livekit-agents/livekit/agents/inference/stt.py:43-75](), [livekit-agents/livekit/agents/inference/tts.py:41-97]()

### Fallback Architecture
Both STT and TTS implementations support a `fallback` parameter. If the primary model fails, the gateway can automatically switch to the next model in the list.
*   **STT Fallback**: Normalizes string aliases (e.g., `deepgram/nova-3:en`) into `FallbackModel` dictionaries. Language codes are extracted via `_parse_model_string` [livekit-agents/livekit/agents/inference/stt.py:217-241]().
*   **TTS Fallback**: Supports specifying a `voice` and `extra_kwargs` for each fallback entry. It also handles transcript alignment detection based on provider settings (e.g., `add_timestamps` for Cartesia) [livekit-agents/livekit/agents/inference/tts.py:114-160]().
*   **Diarization**: STT detects diarization requests by checking keys like `diarize`, `speaker_labels`, or `diarization` in `extra_kwargs` [livekit-agents/livekit/agents/inference/stt.py:193-200]().

**Code Entity Relationship: Fallback and Options**
```mermaid
classDiagram
    class STT {
        +_STTOptions _opts
        +label()
    }
    class TTS {
        +_TTSOptions _opts
        +synthesize()
    }
    class FallbackModel_STT {
        +str model
        +dict extra_kwargs
    }
    class FallbackModel_TTS {
        +str model
        +str voice
        +dict extra_kwargs
    }
    
    STT --> FallbackModel_STT : contains
    TTS --> FallbackModel_TTS : contains

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [livekit-agents/livekit/agents/inference/stt.py:217-241](), [livekit-agents/livekit/agents/inference/tts.py:114-160]()

## Turn Detection and Interruption

The gateway provides specialized endpoints for low-latency Turn Detection (EOT) and Interruption detection.

### Audio EOT (End-of-Turn)
The `_CloudTransport` for turn detection uses a WebSocket connection to stream audio to the gateway.
*   **Streaming**: Audio is pushed as `InputAudio` messages with `PCM_S16LE` encoding [livekit-agents/livekit/agents/inference/eot/transports.py:112-127]().
*   **Local Fallback**: The `_BaseStreamingTurnDetectorStream` implements a sticky cloud-to-local fallback. If the cloud transport times out or fails, it switches to a local `turn-detector-v1-mini` model [livekit-agents/livekit/agents/inference/eot/base.py:111-158]().
*   **Latency Monitoring**: The SDK monitors transport latency and logs warnings if the round-trip exceeds 500ms [livekit-agents/livekit/agents/inference/eot/transports.py:194-205]().

### Interruption Detection
The interruption system detects user barge-in using the inference gateway to process audio overlaps.
*   **Thresholds**: Uses configurable `InterruptionOptions` including `threshold`, `min_frames`, and `audio_prefix_duration`.
*   **Metrics**: Emits `OverlappingSpeechEvent` which includes RTT, prediction duration, and detection delay to help tune agent responsiveness.

Sources: [livekit-agents/livekit/agents/inference/eot/base.py:91-205](), [livekit-agents/livekit/agents/inference/eot/transports.py:79-192]()

## STT Chat Context Carryover
For supported models (specifically the AssemblyAI Universal-3 Pro family), the inference gateway can carry over conversation history to improve recognition accuracy.
*   **Capability Gating**: The `chat_context` capability is derived from the model name (e.g., `assemblyai/universal-3-5-pro`) [livekit-agents/livekit/agents/inference/stt.py:257-268]().
*   **Carryover Sink**: The `_push_conversation_item` method handles `ConversationItemAddedEvent` by truncating and forwarding assistant replies as `agent_context` in `extra_kwargs` [livekit-agents/livekit/agents/inference/stt.py:270-291]().
*   **Truncation**: Replies are truncated to the last 1750 characters to stay within provider limits [livekit-agents/livekit/agents/inference/stt.py:288-290]().

Sources: [livekit-agents/livekit/agents/inference/stt.py:257-291](), [tests/test_inference_stt_context.py:41-94]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/__main__.py](livekit-agents/livekit/agents/__main__.py)
- [livekit-agents/livekit/agents/cli/_legacy.py](livekit-agents/livekit/agents/cli/_legacy.py)
- [livekit-agents/livekit/agents/cli/cli.py](livekit-agents/livekit/agents/cli/cli.py)
- [livekit-agents/livekit/agents/cli/log.py](livekit-agents/livekit/agents/cli/log.py)
- [livekit-agents/livekit/agents/cli/proto.py](livekit-agents/livekit/agents/cli/proto.py)
- [livekit-agents/livekit/agents/cli/watcher.py](livekit-agents/livekit/agents/cli/watcher.py)
- [livekit-agents/livekit/agents/ipc/job_proc_executor.py](livekit-agents/livekit/agents/ipc/job_proc_executor.py)
- [livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py](livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py)
- [livekit-agents/livekit/agents/ipc/job_thread_executor.py](livekit-agents/livekit/agents/ipc/job_thread_executor.py)
- [livekit-agents/livekit/agents/ipc/proc_pool.py](livekit-agents/livekit/agents/ipc/proc_pool.py)
- [livekit-agents/livekit/agents/ipc/proto.py](livekit-agents/livekit/agents/ipc/proto.py)
- [livekit-agents/livekit/agents/ipc/supervised_proc.py](livekit-agents/livekit/agents/ipc/supervised_proc.py)
- [livekit-agents/livekit/agents/jupyter.py](livekit-agents/livekit/agents/jupyter.py)
- [livekit-agents/livekit/agents/log.py](livekit-agents/livekit/agents/log.py)
- [livekit-agents/livekit/agents/simulation.py](livekit-agents/livekit/agents/simulation.py)
- [livekit-agents/livekit/agents/worker.py](livekit-agents/livekit/agents/worker.py)
- [tests/test_cli_console_output.py](tests/test_cli_console_output.py)
- [tests/test_cli_exit.py](tests/test_cli_exit.py)
- [tests/test_drain_timeout.py](tests/test_drain_timeout.py)
- [tests/test_ipc.py](tests/test_ipc.py)
- [tests/test_supervised_proc_memory.py](tests/test_supervised_proc_memory.py)

</details>



The LiveKit Agents framework provides a comprehensive suite of development tools to facilitate agent creation, testing, and debugging. This page covers the CLI interface, hot-reload system, console mode for local testing, and Jupyter notebook integration. For production deployment configuration, see [Production Deployment](#7).

---

## CLI Architecture

The framework provides the `lk-agents` command-line tool (accessible via `python -m livekit.agents`) as the primary interface for running agents [livekit-agents/livekit/agents/__main__.py:98-101](). The CLI supports multiple execution modes optimized for different development and deployment scenarios.

### Entry Point and Command Structure

The CLI implementation resides in [livekit-agents/livekit/agents/cli/cli.py](). The `run_app` function serves as the high-level entry point for starting an `AgentServer` with specific configurations [livekit-agents/livekit/agents/cli/cli.py:230-244](). In a typical project, this is triggered via the start command defined in the main dispatcher [livekit-agents/livekit/agents/__main__.py:64-79]().

**CLI Execution Flow to Code Entities**
```mermaid
graph TB
    subgraph "CLI_Entry_Point"
        "python-m-livekit.agents"["python -m livekit.agents"] --> "main-fnc"["main() [__main__.py]"]
        "main-fnc" --> "dispatch-fnc"["_dispatch() [__main__.py]"]
    end
    
    subgraph "Execution_Modes"
        "dispatch-fnc" --> "cmd-start"["start command"]
        "dispatch-fnc" --> "cmd-console"["console command"]
        "main-fnc" --> "cmd-download"["download-files command"]
    end
    
    subgraph "Supporting_Systems"
        "cmd-start" --> "run-worker-fnc"["_run_worker() [cli.py]"]
        "run-worker-fnc" --> "AgentServer-class"["AgentServer [worker.py]"]
        "run-worker-fnc" -.-> "WatchClient-class"["WatchClient [watcher.py]"]
        "cmd-console" --> "run-tcp-console-fnc"["_run_tcp_console() [cli.py]"]
    end
```
Sources: [livekit-agents/livekit/agents/__main__.py:58-80](), [livekit-agents/livekit/agents/__main__.py:97-136](), [livekit-agents/livekit/agents/cli/cli.py:196-224]()

### CLI Flags and Configuration

The CLI accepts several key flags that control execution behavior, mapped to the `CliArgs` dataclass [livekit-agents/livekit/agents/cli/proto.py:12-23]().

| Flag | Purpose | Impact |
|------|---------|--------|
| `--dev` | Enable development mode | Sets `dev=True`, impacting `ServerEnvOption` values like `load_threshold` [livekit-agents/livekit/agents/worker.py:148]() |
| `--cli-addr` | Enable hot reload | Connects to the driving `lk` CLI's dev channel via `WatchClient` [livekit-agents/livekit/agents/cli/watcher.py:27-42]() |
| `--simulation` | Simulation mode | Disables worker load limits for performance testing [livekit-agents/livekit/agents/cli/proto.py:21-23]() |
| `--log-format` | Log appearance | Choices include `json` or `colored` [livekit-agents/livekit/agents/__main__.py:111]() |

For details on CLI flags and their behaviors, see [CLI Modes](#6.1).

Sources: [livekit-agents/livekit/agents/cli/proto.py:12-23](), [livekit-agents/livekit/agents/__main__.py:108-123](), [livekit-agents/livekit/agents/worker.py:142-148]()

---

## Live Reloading System

The hot-reload system enables iterative development by automatically reloading the agent when source code changes are detected, while gracefully migrating active jobs to the new process.

### WatchClient and Job Restoration

The `WatchClient` connects to a reload server (typically managed by the LiveKit CLI) over TCP using `agent_dev` protobuf messages [livekit-agents/livekit/agents/cli/watcher.py:27-42]().

**Hot Reload and Job Migration**
```mermaid
graph TB
    subgraph "Reload_Protocol"
        "WatchClient-inst"["WatchClient [watcher.py]"] -- "1. Request Jobs" --> "GetRunningAgentJobsRequest-pb"["GetRunningAgentJobsRequest"]
        "GetRunningAgentJobsRequest-pb" -- "2. Serialize" --> "AgentDevMessage-pb"["agent_dev.AgentDevMessage"]
    end
    
    subgraph "State_Restoration"
        "AgentDevMessage-pb" -- "3. Restore State" --> "reload-jobs-fnc"["_reload_jobs()"]
        "reload-jobs-fnc" --> "AgentServer-inst"["AgentServer [worker.py]"]
        "AgentServer-inst" -- "4. Track Active" --> "active-jobs-prop"["active_jobs property"]
    end
```
Sources: [livekit-agents/livekit/agents/cli/watcher.py:27-100](), [livekit-agents/livekit/agents/cli/proto.py:26-51]()

### Job Migration Protocol

When a change is detected, the `WatchClient` coordinates with the `AgentServer` to preserve state:
1. **Startup Connection**: On startup, `WatchClient` sends `ServerInfo` to the CLI to identify the agent [livekit-agents/livekit/agents/cli/watcher.py:51-58]().
2. **State Restoration**: The client sends a `GetRunningAgentJobsRequest`. If jobs are returned, the worker calls `AgentServer._reload_jobs` to resume them [livekit-agents/livekit/agents/cli/watcher.py:60-75]().
3. **Active Monitoring**: While running, the client listens for requests and reports the current `active_jobs` back to the CLI so they can be preserved across the next restart [livekit-agents/livekit/agents/cli/watcher.py:77-95]().

For details on the hot-reload mechanism and graceful migration, see [Live Reloading and WatchServer](#6.2).

Sources: [livekit-agents/livekit/agents/cli/watcher.py:45-97](), [livekit-agents/livekit/agents/cli/proto.py:39-51]()

---

## Console Mode

Console mode provides a local development environment using the terminal for interaction, connecting to the Go CLI's TCP server for audio and text transport.

### AgentsConsole Components

The `AgentsConsole` coordinates console I/O, providing specialized components that bridge to a `TcpSessionTransport` [livekit-agents/livekit/agents/cli/cli.py:36-63]():
- **ConsoleAudioInput**: An `io.AudioInput` implementation that receives audio data from the console transport [livekit-agents/livekit/agents/cli/_legacy.py:123-140]().
- **ConsoleAudioOutput**: An `io.AudioOutput` implementation that sends agent audio output back to the console transport [livekit-agents/livekit/agents/cli/_legacy.py:146-203]().
- **TranscriptSynchronizer**: Aligns agent text output with the audio stream for the console display [livekit-agents/livekit/agents/cli/cli.py:98-101]().

For details on local development using `AgentsConsole` and sounddevice integration, see [Console Mode](#6.3).

Sources: [livekit-agents/livekit/agents/cli/cli.py:36-100](), [livekit-agents/livekit/agents/cli/cli.py:196-224](), [livekit-agents/livekit/agents/cli/_legacy.py:123-140](), [livekit-agents/livekit/agents/cli/_legacy.py:146-203]()

---

## Jupyter Integration

The framework provides utilities for running agents in Jupyter notebooks, enabling interactive development and experimentation.

### Notebook Execution

The integration in [livekit-agents/livekit/agents/jupyter.py]() allows executing an agent entrypoint directly within a cell. It handles:
- **Token Generation**: Automatically creates `user_token` and `agent_token` using provided API credentials or a `jupyter_url` for simplified auth [livekit-agents/livekit/agents/jupyter.py:50-106]().
- **Job Simulation**: Bypasses standard orchestration by calling `server.simulate_job` to start a local agent instance in the notebook process [livekit-agents/livekit/agents/jupyter.py:116-128]().
- **Visual Feedback**: Uses `display_room` from `livekit.rtc.jupyter` to render the LiveKit room interface within the notebook cell [livekit-agents/livekit/agents/jupyter.py:108]().

For details on running agents in notebooks and room display utilities, see [Jupyter Integration](#6.4).

Sources: [livekit-agents/livekit/agents/jupyter.py:1-131]()

---

## Logging and Observability

### Contextual Logging

The `AgentServer` ensures that logs from worker processes are correctly routed. The framework uses a `setup_logging` utility to configure handlers based on whether the agent is in `devmode` [livekit-agents/livekit/agents/cli/log.py:204-228]().

### JSON and Colored Formatters

- **JsonFormatter**: Serializes log records to JSON for production ingestion, including exception tracebacks [livekit-agents/livekit/agents/cli/log.py:91-147]().
- **ColoredFormatter**: Provides ANSI-colored output for terminal readability during development [livekit-agents/livekit/agents/cli/log.py:149-203]().

### Telemetry and Tracing
The framework integrates with OpenTelemetry to provide deep observability. It silences noisy loggers (e.g., `openai`, `anthropic`, `watchfiles`, `mcp.client`) by default to ensure focus on relevant agent activity [livekit-agents/livekit/agents/cli/log.py:16-37]().

Sources: [livekit-agents/livekit/agents/cli/log.py:91-228](), [livekit-agents/livekit/agents/worker.py:152-174]()

---

# Page: CLI Modes

# CLI Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/__main__.py](livekit-agents/livekit/agents/__main__.py)
- [livekit-agents/livekit/agents/cli/_legacy.py](livekit-agents/livekit/agents/cli/_legacy.py)
- [livekit-agents/livekit/agents/cli/cli.py](livekit-agents/livekit/agents/cli/cli.py)
- [livekit-agents/livekit/agents/cli/log.py](livekit-agents/livekit/agents/cli/log.py)
- [livekit-agents/livekit/agents/cli/proto.py](livekit-agents/livekit/agents/cli/proto.py)
- [livekit-agents/livekit/agents/cli/watcher.py](livekit-agents/livekit/agents/cli/watcher.py)
- [livekit-agents/livekit/agents/ipc/job_proc_executor.py](livekit-agents/livekit/agents/ipc/job_proc_executor.py)
- [livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py](livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py)
- [livekit-agents/livekit/agents/ipc/job_thread_executor.py](livekit-agents/livekit/agents/ipc/job_thread_executor.py)
- [livekit-agents/livekit/agents/ipc/proc_pool.py](livekit-agents/livekit/agents/ipc/proc_pool.py)
- [livekit-agents/livekit/agents/ipc/proto.py](livekit-agents/livekit/agents/ipc/proto.py)
- [livekit-agents/livekit/agents/ipc/supervised_proc.py](livekit-agents/livekit/agents/ipc/supervised_proc.py)
- [livekit-agents/livekit/agents/jupyter.py](livekit-agents/livekit/agents/jupyter.py)
- [livekit-agents/livekit/agents/log.py](livekit-agents/livekit/agents/log.py)
- [livekit-agents/livekit/agents/simulation.py](livekit-agents/livekit/agents/simulation.py)
- [livekit-agents/livekit/agents/worker.py](livekit-agents/livekit/agents/worker.py)
- [tests/test_cli_console_output.py](tests/test_cli_console_output.py)
- [tests/test_cli_exit.py](tests/test_cli_exit.py)
- [tests/test_drain_timeout.py](tests/test_drain_timeout.py)
- [tests/test_ipc.py](tests/test_ipc.py)
- [tests/test_supervised_proc_memory.py](tests/test_supervised_proc_memory.py)

</details>



## Purpose and Scope

This document details the operational modes supported by the LiveKit Agents CLI (`lk-agents`). The framework provides four primary operational modes: **dev mode** for rapid development with hot reloading, **console mode** for interactive local testing with TCP-based audio/text I/O, **production mode** for scaled deployment using process isolation and supervision, and **jupyter mode** for interactive notebook development.

The CLI entrypoint is managed by `livekit.agents.__main__.main`, which parses command-line arguments via `CliArgs` [livekit-agents/livekit/agents/cli/proto.py:12-25]() and dispatches execution to the worker or console runners.

---

## Dev Mode

Dev mode enables rapid iteration by monitoring source files and automatically reloading the agent when changes are detected, while preserving active sessions across reloads.

### Architecture and Components

Dev mode is orchestrated by a `WatchServer` (managed by the LiveKit Go CLI) which communicates over TCP with the Python `WatchClient` [livekit-agents/livekit/agents/cli/watcher.py:27-35](). When source files change, the Python process restarts, and active jobs are migrated to the new process generation.

**Dev Mode Entity Map**

```mermaid
graph TB
    subgraph "External_Orchestrator"
        WS["WatchServer"]
    end

    subgraph "Python_Worker_Process"
        WC["WatchClient"]
        AS["AgentServer"]
        RJ["_reload_jobs"]
    end

    WS <-->|"TCP DevMessage"| WC
    WC <--> AS
    WC -->|"reinstantiate jobs"| RJ
```
*Sources: [livekit-agents/livekit/agents/cli/watcher.py:27-42](), [livekit-agents/livekit/agents/cli/watcher.py:65-75]()*

**Dev Mode Workflow**

The `WatchClient` class coordinates state migration across restarts:
1. **Connection**: Connects to the reload server over TCP using `asyncio.open_connection` [livekit-agents/livekit/agents/cli/watcher.py:46-47]().
2. **Startup Restoration**: Sends `GetRunningAgentJobsRequest` on startup [livekit-agents/livekit/agents/cli/watcher.py:61-64](). If active jobs exist from the previous process, it receives them via `GetRunningAgentJobsResponse` [livekit-agents/livekit/agents/cli/watcher.py:70-71]().
3. **Job Reloading**: Re-instantiates sessions using `RunningJobInfo` passed into `_reload_jobs` [livekit-agents/livekit/agents/worker.py:49](), [livekit-agents/livekit/agents/cli/watcher.py:73-75]().
4. **Job Capture**: Listens for incoming `GetRunningAgentJobsRequest` from the orchestrator before process termination [livekit-agents/livekit/agents/cli/watcher.py:78-88]().
5. **State Export**: Serializes active jobs into `RunningAgentJobInfo` protobufs and returns them [livekit-agents/livekit/agents/cli/watcher.py:89-95]().

### IPC Protocol

State serialization relies on `agent_dev` protobuf messages:
- `RunningJobInfo` [livekit-agents/livekit/agents/worker.py:49]() maps to `RunningAgentJobInfo`.
- Conversion utilities `running_job_to_proto` and `running_job_from_proto` handle schema translation [livekit-agents/livekit/agents/cli/proto.py:26-51]().

**Sources:**
- [livekit-agents/livekit/agents/cli/watcher.py:27-102]()
- [livekit-agents/livekit/agents/cli/proto.py:26-51]()
- [livekit-agents/livekit/agents/worker.py:49]()

---

## Console Mode

Console mode provides an interactive local development environment, bridging the `AgentSession` to the LiveKit Go CLI's terminal user interface (TUI) or running locally via `AgentsConsole` [livekit-agents/livekit/agents/cli/cli.py:49-58]().

### Console Architecture

The `AgentsConsole` singleton manages TCP-based audio and text I/O [livekit-agents/livekit/agents/cli/cli.py:49-76]().

**Console Data Flow**

```mermaid
graph LR
    subgraph "TUI_Layer"
        TUI_In["Keyboard_Or_Mic"]
        TUI_Out["Speaker_Or_Terminal"]
    end
    
    subgraph "Python_Agent_Process"
        TST["TcpSessionTransport"]
        TAI["TcpAudioInput"]
        TAO["TcpAudioOutput"]
        SES["AgentSession"]
        TRS["TranscriptSynchronizer"]
    end

    TUI_In -->|"TCP Packets"| TST
    TST --> TAI
    TAI --> SES
    SES --> TRS
    TRS --> TAO
    TAO --> TST
    TST -->|"TCP Packets"| TUI_Out
```
*Sources: [livekit-agents/livekit/agents/cli/cli.py:92-113](), [livekit-agents/livekit/agents/cli/cli.py:181-205]()*

### I/O Implementation and Modes
- **TCP Transport**: `TcpSessionTransport` manages socket communication.
- **Acquiring I/O**: `AgentsConsole.acquire_io` attaches `TcpAudioInput` and `TcpAudioOutput` to the running `AgentSession` [livekit-agents/livekit/agents/cli/cli.py:78-113]().
- **Transcript Synchronization**: `TranscriptSynchronizer` aligns text output with audio playback streams [livekit-agents/livekit/agents/cli/cli.py:98-101]().
- **Mode Switching**: Supports `text` and `audio` console modes (`ConsoleMode = Literal["text", "audio"]`) [livekit-agents/livekit/agents/cli/cli.py:46](). In `text` mode, audio inputs and outputs are disabled on the session [livekit-agents/livekit/agents/cli/cli.py:199-202]().

**Sources:**
- [livekit-agents/livekit/agents/cli/cli.py:46-113]()
- [livekit-agents/livekit/agents/cli/cli.py:181-205]()

---

## Production Mode

Production mode runs agents at scale using a managed process pool, health checks, and strict load thresholds.

### Execution Strategy and Process Supervision

In production, `AgentServer` delegates job execution to `ProcPool` and `ProcJobExecutor` [livekit-agents/livekit/agents/ipc/job_proc_executor.py:22-42](), inheriting from `SupervisedProc` [livekit-agents/livekit/agents/ipc/supervised_proc.py:94-108]().

- **Process Isolation**: Each job runs in an isolated subprocess (`job_proc`), ensuring fault containment and multi-core utilization [livekit-agents/livekit/agents/ipc/job_proc_executor.py:116-118]().
- **Warmed Process Pool**: `ProcPool` maintains a queue of idle, pre-warmed processes (`_warmed_proc_queue`) to minimize job launch latency [livekit-agents/livekit/agents/ipc/proc_pool.py:68-81]().
- **Load Thresholds**: `ServerEnvOption` dynamically sets environment defaults, such as `load_threshold` (default `0.7` in production, disabled in dev) [livekit-agents/livekit/agents/worker.py:137-149](). Worker load is computed via `_DefaultLoadCalc` tracking CPU usage via `get_cpu_monitor()` [livekit-agents/livekit/agents/worker.py:84-115]().
- **Graceful Draining**: Upon receiving `SIGINT` or `SIGTERM`, workers enter a drain state, allowing active jobs to complete up to `DRAIN_TIMEOUT` (3600s) [livekit-agents/livekit/agents/worker.py:63-65]().

### Logging and Telemetry

Production mode defaults to structured JSON logging via `JsonFormatter` [livekit-agents/livekit/agents/cli/log.py:92-148]().

- **JSON Serialization**: `JsonFormatter` formats records, exceptions, and stack traces into structured JSON objects [livekit-agents/livekit/agents/cli/log.py:115-147]().
- **Log Levels**: Configurable via `ServerEnvOption`, defaulting to `INFO` in production and `DEBUG` in dev mode [livekit-agents/livekit/agents/worker.py:150](). Noisy third-party loggers (`httpx`, `openai`, `watchfiles`, etc.) are automatically silenced to `WARN` [livekit-agents/livekit/agents/cli/log.py:17-38]().

**Sources:**
- [livekit-agents/livekit/agents/worker.py:63-150]()
- [livekit-agents/livekit/agents/ipc/supervised_proc.py:94-120]()
- [livekit-agents/livekit/agents/ipc/job_proc_executor.py:22-54]()
- [livekit-agents/livekit/agents/ipc/proc_pool.py:68-81]()
- [livekit-agents/livekit/agents/cli/log.py:17-38](), [livekit-agents/livekit/agents/cli/log.py:92-148]()

---

## Jupyter Mode

Jupyter mode enables running agents interactively inside Jupyter notebooks using the `run_app` utility in `livekit.agents.jupyter`.

- **Threaded Execution**: Forces `job_executor_type` to `JobExecutorType.THREAD` rather than process pools to operate within the notebook event loop context.
- **Simulation**: Automatically provisions test rooms and access tokens for local testing.

**Sources:**
- [livekit-agents/livekit/agents/__main__.py:58-79]()

---

## Simulation and Utility Commands

### Download Files
The `download-files` command iterates through registered `Plugin` instances and invokes `download_files()` to pre-fetch model artifacts (e.g., local VAD or STT weights) during container builds.

### Simulation Mode
When executed with the `--simulation` flag (`CliArgs.simulation = True`) [livekit-agents/livekit/agents/cli/proto.py:21-23](), the worker bypasses its load threshold limits [livekit-agents/livekit/agents/worker.py:193-197](), allowing automated harnesses to saturate the worker process with test evaluations.

**Sources:**
- [livekit-agents/livekit/agents/cli/proto.py:12-25]()
- [livekit-agents/livekit/agents/worker.py:193-197]()

---

# Page: Live Reloading and WatchServer

# Live Reloading and WatchServer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/cli/cli.py](livekit-agents/livekit/agents/cli/cli.py)
- [livekit-agents/livekit/agents/cli/proto.py](livekit-agents/livekit/agents/cli/proto.py)
- [livekit-agents/livekit/agents/cli/watcher.py](livekit-agents/livekit/agents/cli/watcher.py)
- [livekit-agents/livekit/agents/ipc/job_proc_executor.py](livekit-agents/livekit/agents/ipc/job_proc_executor.py)
- [livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py](livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py)
- [livekit-agents/livekit/agents/ipc/job_thread_executor.py](livekit-agents/livekit/agents/ipc/job_thread_executor.py)
- [livekit-agents/livekit/agents/ipc/proc_pool.py](livekit-agents/livekit/agents/ipc/proc_pool.py)
- [livekit-agents/livekit/agents/ipc/proto.py](livekit-agents/livekit/agents/ipc/proto.py)
- [livekit-agents/livekit/agents/ipc/supervised_proc.py](livekit-agents/livekit/agents/ipc/supervised_proc.py)
- [livekit-agents/livekit/agents/jupyter.py](livekit-agents/livekit/agents/jupyter.py)
- [livekit-agents/livekit/agents/worker.py](livekit-agents/livekit/agents/worker.py)
- [tests/test_drain_timeout.py](tests/test_drain_timeout.py)
- [tests/test_ipc.py](tests/test_ipc.py)
- [tests/test_supervised_proc_memory.py](tests/test_supervised_proc_memory.py)

</details>



## Purpose and Scope

This document explains the live reloading system in LiveKit Agents, which enables rapid development by automatically detecting code changes and reloading the agent worker while preserving active session state. This functionality is specific to development mode and is implemented through the `WatchClient` interacting with an external reload server (typically provided by the LiveKit CLI).

For general CLI modes, see [CLI Modes](6.1). For production deployment without hot reloading, see [Process Pool and Scaling](7.1).

## Overview

Live reloading in LiveKit Agents allows developers to modify agent code and see changes take effect immediately without manually restarting the process. The system automatically:

- Monitors Python files for changes. The LiveKit CLI/Go process handles the actual file watching, while the Python agent side ignores noisy loggers like `watchfiles` to keep development logs clean [livekit-agents/livekit/agents/cli/log.py:21-21]().
- Captures the state of active agent sessions via `RunningJobInfo` [livekit-agents/livekit/agents/cli/proto.py:26-36]().
- Communicates with a reload server over TCP using `AgentDevMessage` protobufs [livekit-agents/livekit/agents/cli/watcher.py:27-28]().
- Restores active sessions with their connection info and context [livekit-agents/livekit/agents/cli/watcher.py:75-75]().

This is enabled when running in development mode (e.g., via `python -m livekit.agents start --dev`) and significantly accelerates the development workflow [livekit-agents/livekit/agents/cli/proto.py:20-20]().

| Feature | Description |
|---------|-------------|
| **File Monitoring** | Watches agent code via the external CLI process; ignores noisy loggers like `watchfiles` [livekit-agents/livekit/agents/cli/log.py:21-21](). |
| **State Preservation** | Serializes `RunningJobInfo` before reload [livekit-agents/livekit/agents/cli/proto.py:26-36](). |
| **Automatic Restart** | Triggered by file changes; new worker process imports updated code. |
| **Session Restoration** | Reconnects to LiveKit rooms and resumes conversations [livekit-agents/livekit/agents/cli/watcher.py:75-75](). |
| **TCP Protobuf IPC** | Uses `struct` packed protobuf messages for coordination [livekit-agents/livekit/agents/cli/watcher.py:15-24](). |

Sources: [livekit-agents/livekit/agents/cli/watcher.py:27-109](), [livekit-agents/livekit/agents/cli/proto.py:1-51](), [livekit-agents/livekit/agents/cli/log.py:17-30]()

## Architecture Components

The live reloading system consists of a `WatchClient` that communicates with the LiveKit CLI's reload server over TCP.

### WatchClient and AgentServer Interaction
```mermaid
graph TB
    subgraph "ExternalProcess-LiveKitCLI"
        RS["ReloadServer(TCP)"]
        FS["FileWatcher"]
    end
    
    subgraph "AgentWorkerProcess"
        WC["livekit.agents.cli.watcher.WatchClient"]
        AS["livekit.agents.worker.AgentServer"]
        Jobs["AS.active_jobs"]
    end
    
    FS -->|triggers| RS
    WC -->|TCP_Connect| RS
    WC -->|GetRunningAgentJobsRequest| RS
    RS -->|GetRunningAgentJobsResponse| WC
    WC -->|Reload_Jobs| AS
    AS -->|Query_Active_Jobs| Jobs
    WC -->|ActiveJobsInfo| RS
```
Sources: [livekit-agents/livekit/agents/cli/watcher.py:27-102]()

### WatchClient Class

The `WatchClient` runs inside the worker process and coordinates with the Go CLI's reload server. It is initialized when a `cli_addr` is provided to the worker [livekit-agents/livekit/agents/cli/watcher.py:33-35]().

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_worker` | `AgentServer` | Reference to the agent server to manage jobs [livekit-agents/livekit/agents/cli/watcher.py:37-37](). |
| `_cli_addr` | `str` | TCP address (host:port) of the reload server [livekit-agents/livekit/agents/cli/watcher.py:38-38](). |
| `_main_task` | `asyncio.Task` | Background task running the IPC loop [livekit-agents/livekit/agents/cli/watcher.py:39-39](). |

Key methods:
- `start()`: Creates the background `_run` task [livekit-agents/livekit/agents/cli/watcher.py:41-42]().
- `_run()`: Main loop that connects to the reload server, performs initial job restoration, and listens for state requests [livekit-agents/livekit/agents/cli/watcher.py:45-97]().
- `aclose()`: Cancels the main task and closes the connection [livekit-agents/livekit/agents/cli/watcher.py:103-109]().

Sources: [livekit-agents/livekit/agents/cli/watcher.py:27-109]()

## Reload Workflow

The reload process involves a handshake between the new worker process and the persistent reload server maintained by the CLI.

### Live Reload Sequence
```mermaid
sequenceDiagram
    participant CLI as LiveKit CLI (Reload Server)
    participant OldWorker as Old Worker Process (AgentServer)
    participant NewWorker as New Worker Process (WatchClient)
    
    CLI->>OldWorker: AgentDevMessage(get_running_jobs_request)
    OldWorker->>CLI: AgentDevMessage(get_running_jobs_response)
    Note over CLI: CLI terminates Old Worker
    Note over CLI: CLI spawns New Worker
    
    NewWorker->>CLI: TCP Connect
    NewWorker->>CLI: AgentDevMessage(get_running_jobs_request)
    CLI->>NewWorker: AgentDevMessage(get_running_jobs_response)
    NewWorker->>NewWorker: AgentServer._reload_jobs(running_jobs)
    Note over NewWorker: Sessions Restored
```

**Phase 1: State Capture**

When the CLI detects a file change, it queries the active worker for its state before termination [livekit-agents/livekit/agents/cli/watcher.py:87-95]():

1. The CLI sends an `AgentDevMessage` with the `get_running_jobs_request` field set [livekit-agents/livekit/agents/cli/watcher.py:87-87]().
2. `WatchClient` receives this request and accesses `self._worker.active_jobs` [livekit-agents/livekit/agents/cli/watcher.py:88-88]().
3. Jobs are converted to protobuf format using `proto.running_job_to_proto` [livekit-agents/livekit/agents/cli/proto.py:26-36]().
4. A `GetRunningAgentJobsResponse` is sent back to the CLI [livekit-agents/livekit/agents/cli/watcher.py:90-95]().

**Phase 2: State Restoration**

When the new worker starts, it retrieves the state captured by the CLI [livekit-agents/livekit/agents/cli/watcher.py:61-75]():

1. `WatchClient` connects to the `cli_addr` [livekit-agents/livekit/agents/cli/watcher.py:46-47]().
2. It sends an initial `GetRunningAgentJobsRequest` to the CLI [livekit-agents/livekit/agents/cli/watcher.py:61-64]().
3. The CLI responds with the jobs it saved from the previous generation [livekit-agents/livekit/agents/cli/watcher.py:66-68]().
4. The worker converts these protos back to `RunningJobInfo` objects using `proto.running_job_from_proto` [livekit-agents/livekit/agents/cli/proto.py:39-51]().
5. The worker calls `self._worker._reload_jobs(running_jobs)` to recreate the sessions [livekit-agents/livekit/agents/cli/watcher.py:75-75]().

Sources: [livekit-agents/livekit/agents/cli/watcher.py:45-97](), [livekit-agents/livekit/agents/cli/proto.py:26-51]()

## Job Preservation Mechanism

Active jobs are serialized and transferred using the `RunningJobInfo` structure and the `agent_dev.RunningAgentJobInfo` protobuf message.

### Job State Serialization
```mermaid
graph TD
    subgraph "WorkerProcessSpace"
        RJI["livekit.agents.job.RunningJobInfo"]
        JA["livekit.agents.job.JobAcceptArguments"]
        AJ["livekit.protocol.agent.Job"]
    end
    
    subgraph "ProtobufSpace(agent_dev.proto)"
        P_RJI["agent_dev.RunningAgentJobInfo"]
        P_RJI -->|job| AJ_BYTES["bytes"]
        P_RJI -->|accept_name| AN["string"]
        P_RJI -->|url| URL["string"]
        P_RJI -->|token| TOK["string"]
    end
    
    RJI -->|"running_job_to_proto()"| P_RJI
    P_RJI -->|"running_job_from_proto()"| RJI
```

**RunningJobInfo Structure**

Each active job contains the following data:

| Field | Type | Description |
|-------|------|-------------|
| `job` | `agent.Job` | Protocol buffer with job metadata [livekit-agents/livekit/agents/job.py:48-48](). |
| `accept_arguments` | `JobAcceptArguments` | Agent name, identity, metadata [livekit-agents/livekit/agents/job.py:47-47](). |
| `url` | `str` | LiveKit server WebSocket URL [livekit-agents/livekit/agents/job.py:48-48](). |
| `token` | `str` | JWT token for room access [livekit-agents/livekit/agents/job.py:48-48](). |
| `worker_id` | `str` | Unique worker identifier [livekit-agents/livekit/agents/job.py:49-49](). |
| `fake_job` | `bool` | Whether this is a simulated job [livekit-agents/livekit/agents/job.py:49-49](). |
| `received_at` | `float` | Unix timestamp when the job was received [livekit-agents/livekit/agents/ipc/proto.py:105-105](). |
| `accepted_at` | `float` | Unix timestamp when the job was accepted [livekit-agents/livekit/agents/ipc/proto.py:106-106](). |
| `assigned_at` | `float` | Unix timestamp when the job was assigned to a worker [livekit-agents/livekit/agents/ipc/proto.py:107-107](). |
| `launched_at` | `float` | Unix timestamp when the job was launched in the executor [livekit-agents/livekit/agents/ipc/proto.py:108-108](). |

**Conversion Functions**

The `livekit.agents.cli.proto` module provides helpers to bridge the Python objects and Protobuf messages:

- `running_job_to_proto(info: RunningJobInfo)`: Maps the Python dataclass to the `RunningAgentJobInfo` protobuf [livekit-agents/livekit/agents/cli/proto.py:26-36]().
- `running_job_from_proto(pb: agent_dev.RunningAgentJobInfo)`: Reconstructs the `RunningJobInfo` from the protobuf message [livekit-agents/livekit/agents/cli/proto.py:39-51]().

Sources: [livekit-agents/livekit/agents/cli/proto.py:26-51](), [livekit-agents/livekit/agents/job.py:44-50](), [livekit-agents/livekit/agents/ipc/proto.py:105-108]()

## IPC Protocol

The communication between the `WatchClient` and the reload server uses a length-prefixed protobuf protocol over TCP.

### Message Framing

Messages are sent as a 4-byte big-endian length prefix followed by the serialized `AgentDevMessage` protobuf [livekit-agents/livekit/agents/cli/watcher.py:15-24]().

```python
# Sending implementation in _send_proto
writer.write(struct.pack("!I", len(msg)))
writer.write(msg)

# Receiving implementation in _recv_proto
len_bytes = await reader.readexactly(4)
length = struct.unpack("!I", len_bytes)[0]
data = await reader.readexactly(length)
```

### Message Types

The `AgentDevMessage` is a "oneof" container used for requests and responses [livekit-agents/livekit/agents/cli/watcher.py:52-70]():

| Field | Direction | Purpose |
|-------|-----------|---------|
| `server_info` | Worker -> CLI | Tell the CLI about agent name and URL [livekit-agents/livekit/agents/cli/watcher.py:53-56](). |
| `get_running_jobs_request` | Bidirectional | Request current job state from the other party [livekit-agents/livekit/agents/cli/watcher.py:61-62](). |
| `get_running_jobs_response` | Bidirectional | Provide the list of serialized jobs [livekit-agents/livekit/agents/cli/watcher.py:90-93](). |

Sources: [livekit-agents/livekit/agents/cli/watcher.py:15-97]()

## Limitations and Considerations

**State Preservation Scope**

The reload system preserves connection-level state:
- Job metadata and room connection details [livekit-agents/livekit/agents/cli/proto.py:46-48]().
- LiveKit room session tokens [livekit-agents/livekit/agents/cli/proto.py:48-48]().
- Worker identification [livekit-agents/livekit/agents/cli/proto.py:49-49]().
- Timestamps for job lifecycle events (`received_at`, `accepted_at`, `assigned_at`, `launched_at`) [livekit-agents/livekit/agents/ipc/proto.py:105-108]().

The system does **not** preserve:
- In-memory application state not serialized into `RunningJobInfo`.
- Local variables in the entrypoint function.
- Unsent audio buffers or active stream states within the process.

**Network Stability**

The `WatchClient` handles network errors (e.g., connection reset when the CLI restarts) gracefully by breaking the loop and closing the writer [livekit-agents/livekit/agents/cli/watcher.py:81-82]().

**Simulation and Jupyter**

In simulation mode or Jupyter environments, the `fake_job` flag in `RunningJobInfo` ensures that reloaded jobs maintain their simulated status [livekit-agents/livekit/agents/cli/proto.py:50-50](). Jupyter integration explicitly sets the job executor to `THREAD` mode [livekit-agents/livekit/agents/jupyter.py:47-47]() and uses `simulate_job` to trigger the lifecycle [livekit-agents/livekit/agents/jupyter.py:121-126]().

Sources: [livekit-agents/livekit/agents/cli/watcher.py:81-82](), [livekit-agents/livekit/agents/cli/proto.py:39-51](), [livekit-agents/livekit/agents/jupyter.py:47-126](), [livekit-agents/livekit/agents/ipc/proto.py:105-108]()

---

# Page: Console Mode

# Console Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/__main__.py](livekit-agents/livekit/agents/__main__.py)
- [livekit-agents/livekit/agents/cli/_legacy.py](livekit-agents/livekit/agents/cli/_legacy.py)
- [livekit-agents/livekit/agents/cli/log.py](livekit-agents/livekit/agents/cli/log.py)
- [livekit-agents/livekit/agents/log.py](livekit-agents/livekit/agents/log.py)
- [livekit-agents/livekit/agents/simulation.py](livekit-agents/livekit/agents/simulation.py)
- [tests/test_cli_console_output.py](tests/test_cli_console_output.py)
- [tests/test_cli_exit.py](tests/test_cli_exit.py)

</details>



**Purpose**: Console Mode provides an interactive terminal-based interface for developing and testing LiveKit agents locally. It enables real-time audio/text interaction with agents through the command line, facilitating rapid prototyping without requiring a full LiveKit Cloud or Server deployment for initial testing.

**Scope**: This document covers the `AgentsConsole` system, its integration with agent sessions, and the specialized logging and I/O components used during local development. For hot reload functionality in dev mode, see [6.2 Live Reloading and WatchServer](). For Jupyter notebook integration, see [6.4 Jupyter Integration]().

---

## Overview

Console Mode runs agents in a single-threaded event loop to maintain synchronization with terminal I/O. When running in a worker context via the CLI or Jupyter, the framework forces the `JobExecutorType.THREAD` [livekit-agents/livekit/agents/worker.py:126-130](), [livekit-agents/livekit/agents/cli/cli.py:215-215](), [livekit-agents/livekit/agents/jupyter.py:47-47]().

The framework provides a minimal console stub for TCP console mode where a Go-based CLI handles the terminal user interface (TUI) [livekit-agents/livekit/agents/cli/cli.py:49-50]().

### Console Mode Architecture

Title: Console Mode System Architecture
```mermaid
graph TB
    CLI["CLI Command<br/>python -m livekit.agents console"]
    
    subgraph AgentsConsole_Singleton["AgentsConsole Singleton"]
        Console["AgentsConsole<br/>livekit.agents.cli.cli:AgentsConsole"]
    end
    
    subgraph Audio_IO_System["Audio I/O System"]
        TcpAudioInput["TcpAudioInput<br/>livekit.agents.cli.tcp_console:TcpAudioInput"]
        TcpAudioOutput["TcpAudioOutput<br/>livekit.agents.cli.tcp_console:TcpAudioOutput"]
        TranscriptSync["TranscriptSynchronizer<br/>livekit.agents.voice.transcription:TranscriptSynchronizer"]
    end
    
    subgraph Transport_Layer["Transport Layer"]
        TcpTransport["TcpSessionTransport<br/>livekit.agents.voice.remote_session:TcpSessionTransport"]
    end
    
    subgraph Session_Integration["Session Integration"]
        Session["AgentSession<br/>livekit.agents.voice:AgentSession"]
        SessionInput["session.input"]
        SessionOutput["session.output"]
    end
    
    CLI --> Console
    Console --> TcpTransport
    Console --> TcpAudioInput
    Console --> TcpAudioOutput
    Console --> TranscriptSync
    
    TcpAudioInput --> SessionInput
    SessionOutput --> TranscriptSync
    TranscriptSync --> TcpAudioOutput
    TcpAudioOutput --> TcpTransport
    
    Console -->|"acquire_io()"| Session
    Session --> SessionInput
    Session --> SessionOutput
```

Sources: [livekit-agents/livekit/agents/cli/cli.py:49-50](), [livekit-agents/livekit/agents/cli/cli.py:196-224](), [livekit-agents/livekit/agents/__main__.py:62-63](), [livekit-agents/livekit/agents/__main__.py:124-128]()

---

## AgentsConsole Singleton

The `AgentsConsole` class is a singleton that manages console mode state, including audio transport and session integration. It handles recording sessions to a local directory named with a timestamp for debugging purposes [livekit-agents/livekit/agents/cli/cli.py:73-75]().

**Class**: `AgentsConsole` [livekit-agents/livekit/agents/cli/cli.py:48-50]()

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `enabled` | `bool` | Whether console mode is active [livekit-agents/livekit/agents/cli/cli.py:114-115]() |
| `record` | `bool` | Whether to record the console session [livekit-agents/livekit/agents/cli/cli.py:122-123]() |
| `session_directory` | `Path` | Path where session data is stored [livekit-agents/livekit/agents/cli/cli.py:73-75]() |
| `console_mode` | `Literal["text", "audio"]` | Current interaction mode [livekit-agents/livekit/agents/cli/cli.py:160-161]() |

Sources: [livekit-agents/livekit/agents/cli/cli.py:48-161]()

---

## Session Integration

### I/O Acquisition Flow

Title: AgentSession I/O Acquisition
```mermaid
sequenceDiagram
    participant User as JobContext
    participant Console as AgentsConsole
    participant Session as AgentSession
    
    User->>Console: acquire_io(loop, session)
    Note over Console: Validate loop & availability
    Console->>Console: Create TranscriptSynchronizer
    
    alt mode == "text"
        Console->>Session: session.input.audio = None
        Console->>Session: session.output.audio = None
    else mode == "audio"
        Console->>Session: session.input.audio = TcpAudioInput
        Console->>Session: session.output.audio = TcpAudioOutput
    end
    
    Console->>Console: Set _io_acquired_event
```

**I/O Acquisition** [livekit-agents/livekit/agents/cli/cli.py:77-111]():
1. **Validation**: Ensures the console hasn't been acquired by another session and that the call occurs on the correct `asyncio` loop [livekit-agents/livekit/agents/cli/cli.py:79-85]().
2. **Synchronization**: Creates a `TranscriptSynchronizer` to align agent text output with audio playback [livekit-agents/livekit/agents/cli/cli.py:97-100]().
3. **Attachment**: Dynamically updates the `AgentSession` I/O attributes based on the current `console_mode`. In "text" mode, audio I/O is disabled to save resources [livekit-agents/livekit/agents/cli/cli.py:198-205]().

Sources: [livekit-agents/livekit/agents/cli/cli.py:77-111](), [livekit-agents/livekit/agents/cli/cli.py:180-205]()

---

## TCP Console Mode

When running in TCP mode, the agent connects to a local server (typically provided by the LiveKit Go CLI) to exchange audio and control messages. This is triggered via the `console` subcommand in the main entrypoint [livekit-agents/livekit/agents/__main__.py:124-128]().

**Implementation**: `_run_tcp_console` [livekit-agents/livekit/agents/cli/cli.py:400-428]()

1. **Transport**: Initializes a `TcpSessionTransport` to handle the low-level socket communication [livekit-agents/livekit/agents/cli/cli.py:415-415]().
2. **Audio Components**: Creates `TcpAudioInput` and `TcpAudioOutput` which wrap the transport for the agent's voice pipeline [livekit-agents/livekit/agents/cli/cli.py:423-425]().
3. **Worker Config**: Sets the `AgentServer` to use `JobExecutorType.THREAD` to ensure the session runs in the same process as the console I/O [livekit-agents/livekit/agents/cli/cli.py:417-417]().

Sources: [livekit-agents/livekit/agents/cli/cli.py:400-428](), [livekit-agents/livekit/agents/__main__.py:62-63]()

---

## Logging and Observability

### Structured Formatting

The `JsonFormatter` is used to serialize log records into JSON, handling complex types like `datetime`, `traceback`, and `Exception` [livekit-agents/livekit/agents/cli/log.py:91-108](). For terminal display, the `ColoredFormatter` applies ANSI escape codes to distinguish log levels visually [livekit-agents/livekit/agents/cli/log.py:150-172]().

### Console Log Styling
In console mode, the `ColoredFormatter` can reset the line before each log message (using `\r`) to maintain TUI integrity, which is critical when a spinner or progress bar is present [livekit-agents/livekit/agents/cli/log.py:210-215]().

| Level | Color | Code |
|-------|-------|------|
| DEBUG | Cyan | `\033[36m` |
| INFO | Green | `\033[32m` |
| WARNING | Yellow | `\033[33m` |
| ERROR | Red | `\033[31m` |
| CRITICAL | Bold Red | `\033[1;31m` |
| DEV | Purple | `\033[35m` |

Sources: [livekit-agents/livekit/agents/cli/log.py:91-172](), [livekit-agents/livekit/agents/cli/log.py:210-215]()

---

## Legacy Console Components

The framework retains several legacy components for backwards compatibility in `_legacy.py`, including `ConsoleAudioInput` and `ConsoleAudioOutput` which were originally designed for direct `sounddevice` integration [livekit-agents/livekit/agents/cli/_legacy.py:119-140]().

### Legacy Audio Input

The `ConsoleAudioInput` class [livekit-agents/livekit/agents/cli/_legacy.py:119-140]() provides an `io.AudioInput` implementation for the console. It uses an `aio.Chan` to buffer incoming `rtc.AudioFrame` objects. When the input is detached, frames are dropped [livekit-agents/livekit/agents/cli/_legacy.py:127-130]().

Title: ConsoleAudioInput Data Flow
```mermaid
graph LR
    Producer["Audio Producer (e.g., sounddevice)"] -->|"push_frame(frame)"| ConsoleAudioInput
    subgraph ConsoleAudioInput["livekit.agents.cli._legacy:ConsoleAudioInput"]
        _audio_ch["_audio_ch (aio.Chan[rtc.AudioFrame])"]
        _attached["_attached (bool)"]
    end
    ConsoleAudioInput --> _audio_ch
    _audio_ch -->|"__anext__()"| AgentSession["AgentSession (consumer)"]
    _attached -- "on_detached()" --> ConsoleAudioInput
    _attached -- "on_attached()" --> ConsoleAudioInput
```
Sources: [livekit-agents/livekit/agents/cli/_legacy.py:119-140]()

### Legacy Audio Output
The `ConsoleAudioOutput` implementation handles:
*   **Playout Buffering**: Manages a `bytearray` of PCM data with a dedicated `threading.Lock` [livekit-agents/livekit/agents/cli/_legacy.py:158-160]().
*   **Pause/Resume**: Implements `pause()` and `resume()` by tracking `_paused_at` timestamps to calculate total paused duration [livekit-agents/livekit/agents/cli/_legacy.py:219-229]().
*   **Interruption**: Uses an `asyncio.Event` to signal when playback is interrupted, allowing the agent to barge in [livekit-agents/livekit/agents/cli/_legacy.py:161-161]().
*   **Prebuffering**: To prevent audio glitches from network jitter, `ConsoleAudioOutput` prebuffers a certain duration of audio (`PREBUFFER_DURATION`) before starting playback of a new segment. This ensures a smooth start even if the initial frames arrive with some delay [livekit-agents/livekit/agents/cli/_legacy.py:120-121](), [tests/test_cli_console_output.py:35-42](). The `_priming` flag tracks this state [livekit-agents/livekit/agents/cli/_legacy.py:164-164]().

Title: Legacy Audio Output Playout Data Flow
```mermaid
graph LR
    subgraph AudioPipeline["Agent Audio Pipeline"]
        Capture["capture_frame()"]
        Flush["flush()"]
    end

    subgraph ConsoleAudioOutput["livekit.agents.cli._legacy:ConsoleAudioOutput"]
        Buffer["_output_buf (bytearray)"]
        Lock["_audio_lock (Lock)"]
        Priming["_priming (bool)"]
        PrebufferCheck["Prebuffer Duration Check"]
        WaitTask["_wait_for_playout()"]
    end

    Capture -->|"data"| Lock
    Lock -->|"write"| Buffer
    Buffer -- "if _priming" --> PrebufferCheck
    PrebufferCheck -- "duration met" --> Priming["_priming = false"]
    Flush --> Priming["_priming = false"]
    Priming --> WaitTask
    WaitTask -->|"read"| Buffer
```

Sources: [livekit-agents/livekit/agents/cli/_legacy.py:142-229](), [livekit-agents/livekit/agents/cli/_legacy.py:120-121](), [tests/test_cli_console_output.py:35-42]()

---

# Page: Jupyter Integration

# Jupyter Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/cli/cli.py](livekit-agents/livekit/agents/cli/cli.py)
- [livekit-agents/livekit/agents/cli/proto.py](livekit-agents/livekit/agents/cli/proto.py)
- [livekit-agents/livekit/agents/cli/watcher.py](livekit-agents/livekit/agents/cli/watcher.py)
- [livekit-agents/livekit/agents/ipc/job_proc_executor.py](livekit-agents/livekit/agents/ipc/job_proc_executor.py)
- [livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py](livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py)
- [livekit-agents/livekit/agents/ipc/job_thread_executor.py](livekit-agents/livekit/agents/ipc/job_thread_executor.py)
- [livekit-agents/livekit/agents/ipc/proc_pool.py](livekit-agents/livekit/agents/ipc/proc_pool.py)
- [livekit-agents/livekit/agents/ipc/proto.py](livekit-agents/livekit/agents/ipc/proto.py)
- [livekit-agents/livekit/agents/ipc/supervised_proc.py](livekit-agents/livekit/agents/ipc/supervised_proc.py)
- [livekit-agents/livekit/agents/jupyter.py](livekit-agents/livekit/agents/jupyter.py)
- [livekit-agents/livekit/agents/worker.py](livekit-agents/livekit/agents/worker.py)
- [tests/test_drain_timeout.py](tests/test_drain_timeout.py)
- [tests/test_ipc.py](tests/test_ipc.py)
- [tests/test_supervised_proc_memory.py](tests/test_supervised_proc_memory.py)

</details>



Jupyter integration provides a streamlined way to develop and test LiveKit agents within interactive notebook environments like JupyterLab or Google Colab. It automates room creation, token management, and visualization, allowing developers to focus on agent logic rather than infrastructure setup.

---

## Overview

Jupyter integration allows agents to run directly in notebook cells using the `run_app()` function. This mode provides several conveniences specifically designed for notebook environments:

| Feature | Description |
|---------|-------------|
| **Single-threaded execution** | Forces `JobExecutorType.THREAD` for compatibility with Jupyter's event loop [[livekit-agents/livekit/agents/jupyter.py:47]()] |
| **Automatic token generation** | Creates both user and agent tokens automatically from API credentials [[livekit-agents/livekit/agents/jupyter.py:72-106]()] |
| **Inline room display** | Renders the LiveKit room in an iframe directly in the notebook output using `display_room` [[livekit-agents/livekit/agents/jupyter.py:14, 108]()] |
| **Simplified authentication** | Supports environment variables, Google Colab userdata, or custom token endpoints [[livekit-agents/livekit/agents/jupyter.py:25-69]()] |
| **Job simulation** | Automatically simulates a job assignment to start the agent within the notebook process [[livekit-agents/livekit/agents/jupyter.py:121-126]()] |

The primary entry point is `run_app()` defined in `livekit.agents.jupyter` [[livekit-agents/livekit/agents/jupyter.py:21]()].

Sources: [[livekit-agents/livekit/agents/jupyter.py:1-131]()], [[livekit-agents/livekit/agents/worker.py:187-189]()]

---

## Execution Architecture

### Natural Language to Code Entity Mapping (Execution)

| Concept | Code Entity | File Path |
|---------|-------------|-----------|
| **Entry Point** | `run_app` | [[livekit-agents/livekit/agents/jupyter.py:21]()] |
| **Execution Type** | `JobExecutorType.THREAD` | [[livekit-agents/livekit/agents/worker.py:190]()] [[livekit-agents/livekit/agents/jupyter.py:47]()] |
| **Job Simulation** | `simulate_job` | [[livekit-agents/livekit/agents/worker.py:644]()] |
| **Room Display** | `display_room` | [[livekit-agents/livekit/agents/jupyter.py:14]()] |

### Jupyter Runtime Flow

Title: "Jupyter Agent Execution Flow"
```mermaid
graph TB
    subgraph "Notebook_Cell_Context"
        RunApp["run_app(server)"]
        NestAsync["nest_asyncio.apply()"]
    end
    
    subgraph "Authentication_&_Identity"
        EnvVars["Environment_Variables<br/>'LIVEKIT_URL', 'LIVEKIT_API_KEY', 'LIVEKIT_API_SECRET'"]
        ColabData["google.colab.userdata.get()"]
        JupyterURL["jupyter_url_endpoint<br/>POST_request"]
        
        TokenGen["Token_Generation"]
        UserToken["user_token<br/>identity='user-jupyter'"]
        AgentToken["agent_token<br/>identity='agent-jupyter'"]
    end
    
    subgraph "Room_Visualization"
        DisplayRoom["display_room(ws_url, user_token)"]
        IFrame["IPython_iframe_widget"]
    end
    
    subgraph "Agent_Execution_Threaded"
        AgentServer["AgentServer<br/>_job_executor_type = THREAD"]
        SimulateJob["simulate_job(room_name, fake_job=False)"]
        ThreadExec["Single-threaded_execution<br/>in_notebook_event_loop"]
        AgentLogic["User_agent_code<br/>entrypoint_fnc"]
    end
    
    RunApp --> NestAsync
    RunApp --> EnvVars
    RunApp --> ColabData
    RunApp --> JupyterURL
    
    EnvVars --> TokenGen
    ColabData --> TokenGen
    JupyterURL --> TokenGen
    
    TokenGen --> UserToken
    TokenGen --> AgentToken
    
    UserToken --> DisplayRoom
    DisplayRoom --> IFrame
    
    AgentToken --> AgentServer
    RunApp --> AgentServer
    AgentServer --> SimulateJob
    SimulateJob --> ThreadExec
    ThreadExec --> AgentLogic
```

Sources: [[livekit-agents/livekit/agents/jupyter.py:21-131]()], [[livekit-agents/livekit/agents/worker.py:644]()]

---

## Token Generation and Authentication

Jupyter mode supports three authentication methods, checked in order of priority:

### 1. Custom Token Endpoint
When `jupyter_url` is provided, `run_app()` makes a POST request to fetch pre-generated tokens [[livekit-agents/livekit/agents/jupyter.py:52-56]()]. The room name is extracted from the agent token's claims by verifying the token using `api.TokenVerifier` (without signature verification for convenience) [[livekit-agents/livekit/agents/jupyter.py:60-64]()].

### 2. Google Colab Userdata
In Google Colab environments (detected via `"google.colab" in sys.modules` [[livekit-agents/livekit/agents/jupyter.py:25]()]), credentials are read from Colab secrets using `userdata.get()` [[livekit-agents/livekit/agents/jupyter.py:28-33]()]:
* `LIVEKIT_URL`
* `LIVEKIT_API_KEY`
* `LIVEKIT_API_SECRET`

### 3. Environment Variables
Standard environment variables are used as fallback if Colab secrets or custom URLs are not provided [[livekit-agents/livekit/agents/jupyter.py:35-37]()].

### Local Token Creation
When using API key/secret, tokens are generated locally using `api.AccessToken` [[livekit-agents/livekit/agents/jupyter.py:78-106]()]:

| Token | Identity | Grants |
|-------|----------|--------|
| `user_token` | `"user-jupyter"` | `can_publish`, `can_subscribe`, `room_join` [[livekit-agents/livekit/agents/jupyter.py:79-87]()] |
| `agent_token` | `"agent-jupyter"` | `agent=True`, `can_publish`, `can_subscribe`, `room_join`, `can_update_own_metadata` [[livekit-agents/livekit/agents/jupyter.py:90-105]()] |

Sources: [[livekit-agents/livekit/agents/jupyter.py:25-106]()]

---

## Threading and Process Model

Unlike production mode which defaults to `JobExecutorType.PROCESS` on non-Windows systems [[livekit-agents/livekit/agents/worker.py:126-130]()], Jupyter mode forces `server._job_executor_type = JobExecutorType.THREAD` [[livekit-agents/livekit/agents/jupyter.py:47]()]. This avoids issues with notebook kernels (which are often already running in a complex event loop) and allows easier debugging by keeping the agent logic within the same process as the Jupyter kernel.

### Natural Language to Code Entity Mapping (Threading)

| Concept | Code Entity | File Path |
|---------|-------------|-----------|
| **Thread Executor** | `JobExecutorType.THREAD` | [[livekit-agents/livekit/agents/worker.py:128]()] |
| **Process Executor** | `JobExecutorType.PROCESS` | [[livekit-agents/livekit/agents/worker.py:130]()] |
| **Async Patching** | `nest_asyncio` | [[livekit-agents/livekit/agents/jupyter.py:11]()] |

Title: "Execution Strategy Comparison"
```mermaid
graph TB
    subgraph "Production_Multi-Process"
        AgentServer_Prod["AgentServer"]
        JobExecutorType_Proc["JobExecutorType.PROCESS"]
        SupervisedProc["SupervisedProc<br/>(Isolated Process)"]
        AgentServer_Prod --> JobExecutorType_Proc
        JobExecutorType_Proc --> SupervisedProc
    end
    
    subgraph "Jupyter_Single-Thread"
        AgentServer_Jup["AgentServer"]
        JobExecutorType_Thread["JobExecutorType.THREAD"]
        NestAsync["nest_asyncio.apply()"]
        AgentServer_Jup --> JobExecutorType_Thread
        JobExecutorType_Thread --> NestAsync
    end
```

Sources: [[livekit-agents/livekit/agents/worker.py:126-130]()], [[livekit-agents/livekit/agents/jupyter.py:22, 47]()]

---

## Job Simulation and Room Lifecycle

In Jupyter mode, the room and job lifecycle are managed automatically:

1. **Room Creation**: When the worker starts (triggered via `worker_started` event [[livekit-agents/livekit/agents/jupyter.py:115]()] ), it creates a unique room (prefixed with `jupyter-room-` and a UUID [[livekit-agents/livekit/agents/jupyter.py:77]()]) using `lk_api.room.create_room` [[livekit-agents/livekit/agents/jupyter.py:118-119]()].
2. **Job Trigger**: It calls `server.simulate_job()` with `fake_job=False` [[livekit-agents/livekit/agents/jupyter.py:121-126]()]. This bypasses the standard LiveKit Cloud dispatch mechanism and manually assigns the agent to the created room using the generated `agent_token`.
3. **Logging Cleanup**: To prevent console logs from cluttering the notebook output, `run_app` removes existing `StreamHandler` instances from the root logger before starting [[livekit-agents/livekit/agents/jupyter.py:110-113]()].

Sources: [[livekit-agents/livekit/agents/jupyter.py:77, 110-128]()]

---

## Comparison of Development Modes

| Feature | Jupyter Integration | Console Mode | Production Mode |
|---------|---------------------|--------------|-----------------|
| **Execution** | Thread-based [[livekit-agents/livekit/agents/jupyter.py:47]()] | Thread-based [[livekit-agents/livekit/agents/ipc/job_thread_executor.py:192]()] | Process pool [[livekit-agents/livekit/agents/worker.py:130]()] |
| **UI** | Iframe Display [[livekit-agents/livekit/agents/jupyter.py:108]()] | TCP Console (TUI) [[livekit-agents/livekit/agents/cli/cli.py:196-224]()] | None |
| **Auth** | Auto-generated tokens [[livekit-agents/livekit/agents/jupyter.py:78]()] | CLI Credentials [[livekit-agents/livekit/agents/cli/proto.py:15-16]()] | LiveKit Cloud Tokens |
| **Hot Reload** | Manual (Cell Re-run) | Manual | `WatchClient` [[livekit-agents/livekit/agents/cli/watcher.py:27]()] |

Sources: [[livekit-agents/livekit/agents/jupyter.py:1-131]()], [[livekit-agents/livekit/agents/cli/cli.py:196-224]()], [[livekit-agents/livekit/agents/worker.py:126-130]()], [[livekit-agents/livekit/agents/ipc/job_thread_executor.py:192]()]

---

# Page: Production Deployment

# Production Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/cli/cli.py](livekit-agents/livekit/agents/cli/cli.py)
- [livekit-agents/livekit/agents/cli/proto.py](livekit-agents/livekit/agents/cli/proto.py)
- [livekit-agents/livekit/agents/cli/watcher.py](livekit-agents/livekit/agents/cli/watcher.py)
- [livekit-agents/livekit/agents/ipc/job_proc_executor.py](livekit-agents/livekit/agents/ipc/job_proc_executor.py)
- [livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py](livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py)
- [livekit-agents/livekit/agents/ipc/job_thread_executor.py](livekit-agents/livekit/agents/ipc/job_thread_executor.py)
- [livekit-agents/livekit/agents/ipc/proc_pool.py](livekit-agents/livekit/agents/ipc/proc_pool.py)
- [livekit-agents/livekit/agents/ipc/proto.py](livekit-agents/livekit/agents/ipc/proto.py)
- [livekit-agents/livekit/agents/ipc/supervised_proc.py](livekit-agents/livekit/agents/ipc/supervised_proc.py)
- [livekit-agents/livekit/agents/job.py](livekit-agents/livekit/agents/job.py)
- [livekit-agents/livekit/agents/jupyter.py](livekit-agents/livekit/agents/jupyter.py)
- [livekit-agents/livekit/agents/telemetry/pii.py](livekit-agents/livekit/agents/telemetry/pii.py)
- [livekit-agents/livekit/agents/telemetry/traces.py](livekit-agents/livekit/agents/telemetry/traces.py)
- [livekit-agents/livekit/agents/telemetry/utils.py](livekit-agents/livekit/agents/telemetry/utils.py)
- [livekit-agents/livekit/agents/voice/report.py](livekit-agents/livekit/agents/voice/report.py)
- [livekit-agents/livekit/agents/worker.py](livekit-agents/livekit/agents/worker.py)
- [tests/test_drain_timeout.py](tests/test_drain_timeout.py)
- [tests/test_ipc.py](tests/test_ipc.py)
- [tests/test_recording.py](tests/test_recording.py)
- [tests/test_supervised_proc_memory.py](tests/test_supervised_proc_memory.py)

</details>



This document provides guidance for deploying LiveKit Agents to production environments. It covers server configuration, environment setup, process management, and operational best practices. For detailed information about specific subsystems, see [Process Pool and Scaling](#7.1), [Telemetry and Observability](#7.2), and [Configuration and Environment](#7.3).

**Scope**: This page focuses on running the `AgentServer` worker process in production. For local development and testing, see [Console Mode](#6.3). For building agents themselves, see [Building Agents](#3).

## Production vs Development Modes

The framework provides two operational modes with different default configurations. These are controlled by the `dev` flag in `CliArgs` [livekit-agents/livekit/agents/cli/proto.py:20]() or passed via `WorkerOptions` to the `AgentServer` [livekit-agents/livekit/agents/worker.py:179]().

| Aspect | Development Mode | Production Mode |
|--------|-----------------|-----------------|
| Activation | `dev=True` | `dev=False` (default) |
| HTTP Port | 0 (random) | 8081 |
| Idle Processes | 0 | `min(cpu_count, 4)` |
| Load Threshold | Disabled (`math.inf`) | 0.7 |
| Log Level | `DEBUG` | `INFO` |

**Development mode** is designed for rapid iteration with hot reloading via `WatchClient` [livekit-agents/livekit/agents/cli/watcher.py:27-42]() and console integration. **Production mode** optimizes for reliability and performance with process pooling and load management.

The `ServerEnvOption` class automatically selects appropriate defaults based on the mode [livekit-agents/livekit/agents/worker.py:136-146]():

```python
@dataclass(frozen=True)
class ServerEnvOption(Generic[T]):
    dev_default: T
    prod_default: T

    @staticmethod
    def getvalue(opt: T | ServerEnvOption[T], devmode: bool) -> T:
        if isinstance(opt, ServerEnvOption):
            return opt.dev_default if devmode else opt.prod_default
        return opt
```

**Sources**: [livekit-agents/livekit/agents/worker.py:136-146](), [livekit-agents/livekit/agents/worker.py:148-150](), [livekit-agents/livekit/agents/worker.py:207-209](), [livekit-agents/livekit/agents/cli/proto.py:20]()

## Server Configuration

### ServerOptions and WorkerOptions

Server behavior is controlled through `ServerOptions` (aliased as `WorkerOptions`), which is passed to the `AgentServer` constructor [livekit-agents/livekit/agents/worker.py:179-244]().

#### Core Configuration Architecture

The following diagram illustrates how configuration sources are unified into the `AgentServer` runtime.

```mermaid
graph TD
    subgraph "Configuration_Sources"
        EnvVars["Environment Variables<br/>LIVEKIT_URL<br/>LIVEKIT_API_KEY<br/>LIVEKIT_API_SECRET"]
        SOpts["ServerOptions<br/>livekit.agents.worker.ServerOptions"]
        CLI["CliArgs<br/>livekit.agents.cli.proto.CliArgs"]
    end
    
    subgraph "AgentServer_Initialization"
        Constructor["AgentServer.__init__"]
        Validate["_validate_and_normalize_log_level"]
    end
    
    subgraph "Runtime_Entities"
        ProcPool["ProcPool<br/>livekit.agents.ipc.proc_pool.ProcPool"]
        LoadCalc["_DefaultLoadCalc<br/>livekit.agents.worker._DefaultLoadCalc"]
        Permissions["WorkerPermissions<br/>livekit.agents.worker.WorkerPermissions"]
    end
    
    EnvVars --> Constructor
    SOpts --> Constructor
    CLI --> Constructor
    
    Constructor --> Validate
    Constructor --> ProcPool
    Constructor --> LoadCalc
    Constructor --> Permissions
```

**Sources**: [livekit-agents/livekit/agents/worker.py:179-244](), [livekit-agents/livekit/agents/cli/proto.py:12-23]()

#### Key Configuration Options

| Option | Type | Default (Prod) | Description |
|--------|------|----------------|-------------|
| `entrypoint_fnc` | Callable | Required | Main job handler function |
| `request_fnc` | Callable | `_default_request_fnc` | Job acceptance logic |
| `prewarm_fnc` | Callable | `_default_setup_fnc` | Process initialization |
| `load_fnc` | Callable | `_DefaultLoadCalc.get_load` | Load calculation function |
| `job_executor_type` | JobExecutorType | `PROCESS`* | Process or thread-based execution |
| `num_idle_processes` | int | `min(cpu_count, 4)` | Pre-warmed process pool size |
| `load_threshold` | float | 0.7 | Max load before unavailable |
| `job_memory_warn_mb` | float | 1000 | Memory warning threshold |
| `job_memory_limit_mb` | float | 0 (disabled) | Hard memory limit |
| `drain_timeout` | int | 3600 | Graceful shutdown timeout (seconds) |

\* On Windows, defaults to `THREAD` due to platform limitations [livekit-agents/livekit/agents/worker.py:126-130]().

**Sources**: [livekit-agents/livekit/agents/worker.py:126-130](), [livekit-agents/livekit/agents/worker.py:179-211](), [livekit-agents/livekit/agents/worker.py:64]()

### Memory Management

Memory limits protect the host system from runaway agent processes. `ServerOptions` provides two thresholds:
- `job_memory_warn_mb`: Logs a warning when usage exceeds this limit in MB [livekit-agents/livekit/agents/worker.py:198-199]().
- `job_memory_limit_mb`: Terminates the job process if usage exceeds this limit in MB [livekit-agents/livekit/agents/worker.py:200-203]().

**Sources**: [livekit-agents/livekit/agents/worker.py:198-203]()

### Load Threshold

The `load_threshold` determines when the worker stops accepting new jobs [livekit-agents/livekit/agents/worker.py:192-196](). Default load calculation uses a moving average of CPU percentage via `_DefaultLoadCalc`, which samples CPU usage every 0.5 seconds [livekit-agents/livekit/agents/worker.py:83-113]().

**Sources**: [livekit-agents/livekit/agents/worker.py:83-113](), [livekit-agents/livekit/agents/worker.py:192-196]()

## Environment Variables

The worker detects and uses standard LiveKit environment variables. These are also used to configure observability endpoints for `JobContext` [livekit-agents/livekit/agents/job.py:60-68]().

| Variable | Purpose |
|----------|---------|
| `LIVEKIT_URL` | WebSocket URL to LiveKit server |
| `LIVEKIT_API_KEY` | API authentication key |
| `LIVEKIT_API_SECRET` | API authentication secret |
| `LIVEKIT_OBSERVABILITY_URL` | Endpoint for telemetry and logs |
| `LIVEKIT_REGION_NAME` | Injected in LiveKit Cloud for logging [livekit-agents/livekit/agents/log.py:32]() |

**Sources**: [livekit-agents/livekit/agents/job.py:60-68](), [livekit-agents/livekit/agents/log.py:29-32]()

## Running the Worker

### Basic Startup

A production worker is typically initialized by creating an `AgentServer` and providing an entrypoint [livekit-agents/livekit/agents/worker.py:180]().

```python
from livekit.agents import AgentServer, JobContext, WorkerOptions

async def entrypoint(ctx: JobContext):
    await ctx.connect()
    # Agent logic...

server = AgentServer(WorkerOptions(entrypoint_fnc=entrypoint))
```

**Sources**: [livekit-agents/livekit/agents/worker.py:179-181]()

### Worker Lifecycle

The following diagram maps the logical worker lifecycle to specific code entities responsible for job execution and process isolation.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Server as "AgentServer"
    participant Pool as "ProcPool"
    participant JobExec as "ProcJobExecutor (IPC)"
    participant LK as "LiveKit Server"
    
    App->>Server: "run(devmode=False)"
    Server->>Server: "Validate configuration"
    
    Server->>Pool: "start()"
    Pool->>Pool: "Pre-warm num_idle_processes"
    
    Server->>LK: "Register worker (WebSocket)"
    LK-->>Server: "WorkerID assigned"
    
    loop Every 2.5s (UPDATE_STATUS_INTERVAL)
        Server->>LK: "UpdateWorkerStatus (Load/Status)"
    end
    
    Note over Server: "Worker available for jobs"
    
    LK->>Server: "JobAssignment"
    Server->>Pool: "launch_job(RunningJobInfo)"
    Pool->>JobExec: "launch_job(info)"
    JobExec-->>Server: "Job running in isolated process"
```

**Sources**: [livekit-agents/livekit/agents/worker.py:60-63](), [livekit-agents/livekit/agents/worker.py:207-209]()

### Signal Handling

The worker handles graceful shutdown on standard termination signals `SIGINT` and `SIGTERM` [livekit-agents/livekit/agents/cli/cli.py:23-26](). It enters a "draining" state where it stops accepting new jobs and waits up to `drain_timeout` for active jobs to complete [livekit-agents/livekit/agents/worker.py:205-206](). The `_EXIT_ESCALATION_TIMEOUT` [livekit-agents/livekit/agents/cli/cli.py:33]() defines how long the event loop can be blocked before a watchdog preempts it with a `_ExitCli` [livekit-agents/livekit/agents/cli/cli.py:36]() exception, ensuring timely shutdown even if synchronous code blocks the loop.

**Sources**: [livekit-agents/livekit/agents/cli/cli.py:23-26](), [livekit-agents/livekit/agents/worker.py:205-206](), [livekit-agents/livekit/agents/cli/cli.py:33](), [livekit-agents/livekit/agents/cli/cli.py:36]()

## Monitoring and Telemetry

LiveKit Agents includes built-in support for OpenTelemetry and structured logging.

- **Metrics**: Detailed metrics for AI providers and job lifecycle are collected via OpenTelemetry integration [livekit-agents/livekit/agents/telemetry/traces.py:18-45]().
- **Logging**: The `JsonFormatter` provides machine-readable logs in production [livekit-agents/livekit/agents/cli/log.py:92-147](). Log levels for noisy third-party libraries (e.g., `openai`, `anthropic`, `httpx`) are silenced by default [livekit-agents/livekit/agents/cli/log.py:17-30]().
- **Cloud Integration**: Telemetry and session reports can be uploaded to LiveKit Cloud for enhanced observability [livekit-agents/livekit/agents/telemetry/traces.py:128-169](), [livekit-agents/livekit/agents/job.py:41](). The `_upload_session_report` function [livekit-agents/livekit/agents/telemetry/traces.py:18-19]() handles the actual upload, using `api.AccessToken` [livekit-agents/livekit/agents/telemetry/traces.py:165]() for authentication and `aiohttp.ClientSession` [livekit-agents/livekit/agents/telemetry/traces.py:19]() for HTTP requests. PII redaction is handled by `telemetry.pii` [livekit-agents/livekit/agents/telemetry/pii.py]() based on attribute naming conventions [livekit-agents/livekit/agents/telemetry/trace_types.py:1-8]().

**Sources**: [livekit-agents/livekit/agents/telemetry/traces.py:18-45](), [livekit-agents/livekit/agents/cli/log.py:92-147](), [livekit-agents/livekit/agents/cli/log.py:17-30](), [livekit-agents/livekit/agents/telemetry/traces.py:128-169](), [livekit-agents/livekit/agents/job.py:41](), [livekit-agents/livekit/agents/telemetry/traces.py:18-19](), [livekit-agents/livekit/agents/telemetry/traces.py:165](), [livekit-agents/livekit/agents/telemetry/traces.py:19](), [livekit-agents/livekit/agents/telemetry/pii.py](), [livekit-agents/livekit/agents/telemetry/trace_types.py:1-8]()

## Production Best Practices

1.  **Use Process Isolation**: Always use `JobExecutorType.PROCESS` (default on Linux) to ensure agent sessions are isolated from each other [livekit-agents/livekit/agents/worker.py:126-130]().
2.  **Configure Idle Processes**: Set `num_idle_processes` to a value that matches your expected burst traffic to eliminate process startup latency [livekit-agents/livekit/agents/worker.py:207-209]().
3.  **Monitor CPU Load**: The framework's load-balancing relies on accurate CPU reporting via `_DefaultLoadCalc` [livekit-agents/livekit/agents/worker.py:83-113]().
4.  **Structured Logging**: Enable JSON logging in production via `setup_logging` to integrate with external monitoring stacks [livekit-agents/livekit/agents/cli/log.py:205-207]().
5.  **Set Memory Limits**: Always set `job_memory_limit_mb` to prevent a single leaking agent from causing an Out-Of-Memory event on the host [livekit-agents/livekit/agents/worker.py:200-203]().

---

For detailed information about specific production deployment aspects:
- **Process management and scaling**: See [Process Pool and Scaling](#7.1)
- **Monitoring and metrics**: See [Telemetry and Observability](#7.2)
- **Configuration reference**: See [Configuration and Environment](#7.3)

---

# Page: Process Pool and Scaling

# Process Pool and Scaling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/cli/cli.py](livekit-agents/livekit/agents/cli/cli.py)
- [livekit-agents/livekit/agents/cli/proto.py](livekit-agents/livekit/agents/cli/proto.py)
- [livekit-agents/livekit/agents/cli/watcher.py](livekit-agents/livekit/agents/cli/watcher.py)
- [livekit-agents/livekit/agents/ipc/job_proc_executor.py](livekit-agents/livekit/agents/ipc/job_proc_executor.py)
- [livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py](livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py)
- [livekit-agents/livekit/agents/ipc/job_thread_executor.py](livekit-agents/livekit/agents/ipc/job_thread_executor.py)
- [livekit-agents/livekit/agents/ipc/proc_pool.py](livekit-agents/livekit/agents/ipc/proc_pool.py)
- [livekit-agents/livekit/agents/ipc/proto.py](livekit-agents/livekit/agents/ipc/proto.py)
- [livekit-agents/livekit/agents/ipc/supervised_proc.py](livekit-agents/livekit/agents/ipc/supervised_proc.py)
- [livekit-agents/livekit/agents/jupyter.py](livekit-agents/livekit/agents/jupyter.py)
- [livekit-agents/livekit/agents/utils/hw/__init__.py](livekit-agents/livekit/agents/utils/hw/__init__.py)
- [livekit-agents/livekit/agents/utils/hw/cpu.py](livekit-agents/livekit/agents/utils/hw/cpu.py)
- [livekit-agents/livekit/agents/worker.py](livekit-agents/livekit/agents/worker.py)
- [tests/test_cpu_monitor.py](tests/test_cpu_monitor.py)
- [tests/test_drain_timeout.py](tests/test_drain_timeout.py)
- [tests/test_ipc.py](tests/test_ipc.py)
- [tests/test_supervised_proc_memory.py](tests/test_supervised_proc_memory.py)

</details>



## Purpose and Scope

This page documents the process pool architecture used by LiveKit Agents to manage worker processes, scale capacity, and isolate job execution. It covers idle process management, load-based scaling, memory limits, and the lifecycle of worker processes that execute agent jobs.

For information about the job execution environment itself, see [AgentServer and Job Management](2.1). For details on the agent server orchestration layer, see [AgentServer and Job Management](2.1). For deployment configuration, see [7.3 Configuration and Environment]().

---

## Process Pool Architecture

The `ProcPool` class in [livekit-agents/livekit/agents/ipc/proc_pool.py:28-47]() manages a pool of worker processes that execute agent jobs. Each worker process is wrapped in a `JobExecutor` (an interface implemented by `ProcJobExecutor` or `ThreadJobExecutor`) [livekit-agents/livekit/agents/ipc/job_executor.py:15-16]() that handles lifecycle management, IPC communication, and health monitoring.

### Executor Types

LiveKit Agents supports two execution models, controlled by `JobExecutorType` [livekit-agents/livekit/agents/job.py:46-50]():

| Executor Type | Implementation | Use Case | Process Isolation |
|---------------|----------------|----------|-------------------|
| `PROCESS` | `ProcJobExecutor` [livekit-agents/livekit/agents/ipc/job_proc_executor.py:22-65]() | Production (default on Linux/macOS) | Full process isolation |
| `THREAD` | `ThreadJobExecutor` [livekit-agents/livekit/agents/ipc/job_thread_executor.py:35-81]() | Windows fallback, testing | Same process, thread-based |

The executor type is configured via `ServerOptions.job_executor_type` and defaults to `PROCESS` on most platforms except Windows, where `THREAD` is used due to pipe and signal limitations [livekit-agents/livekit/agents/worker.py:126-131]().

**Process Pool Component Hierarchy**

```mermaid
graph TB
    AgentServer["AgentServer<br/>(livekit.agents.worker.AgentServer)"]
    ProcPool["ProcPool<br/>(livekit.agents.ipc.proc_pool.ProcPool)"]
    InitSem["_init_sem<br/>(asyncio.Semaphore)"]
    WarmedQueue["_warmed_proc_queue<br/>(asyncio.Queue)"]
    ProcExec["ProcJobExecutor<br/>(livekit.agents.ipc.job_proc_executor.ProcJobExecutor)"]
    ThreadExec["ThreadJobExecutor<br/>(livekit.agents.ipc.job_thread_executor.ThreadJobExecutor)"]
    SupervisedProc["SupervisedProc<br/>(livekit.agents.ipc.supervised_proc.SupervisedProc)<br/>base class"]
    JobProc["_JobProc<br/>(livekit.agents.ipc.job_proc_lazy_main._JobProc)"]
    ProcClient["_ProcClient<br/>(livekit.agents.ipc.proc_client._ProcClient)"]
    MemMonitor["_memory_monitor_task"]
    PingPong["_ping_pong_task"]
    
    AgentServer -->|"creates"| ProcPool
    ProcPool -->|"contains"| InitSem
    ProcPool -->|"contains"| WarmedQueue
    ProcPool -->|"spawns via<br/>_proc_spawn_task()"| ProcExec
    ProcPool -->|"spawns via<br/>_proc_spawn_task()"| ThreadExec
    
    ProcExec -.->|"extends"| SupervisedProc
    ThreadExec -.->|"extends"| SupervisedProc
    
    SupervisedProc -->|"runs in parent"| MemMonitor
    SupervisedProc -->|"runs in parent"| PingPong
    SupervisedProc -->|"communicates via<br/>IPC socket pair"| ProcClient
    
    ProcExec -->|"spawns child with<br/>proc_main()"| JobProc
    ThreadExec -->|"spawns thread with<br/>thread_main()"| JobProc
    JobProc -->|"uses for IPC"| ProcClient
```

Sources: [livekit-agents/livekit/agents/worker.py:126-131](), [livekit-agents/livekit/agents/worker.py:179-192](), [livekit-agents/livekit/agents/ipc/proc_pool.py:28-73](), [livekit-agents/livekit/agents/ipc/supervised_proc.py:94-138](), [livekit-agents/livekit/agents/ipc/job_proc_executor.py:22-65](), [livekit-agents/livekit/agents/ipc/job_thread_executor.py:35-81]()

---

## Idle Process Warming

The process pool maintains a configurable number of "warmed" idle processes that are initialized and ready to accept jobs immediately. This eliminates cold start latency when jobs arrive.

### Configuration

The `num_idle_processes` parameter in `ServerOptions` controls how many processes to keep warm [livekit-agents/livekit/agents/worker.py:207-210]().

```python
# From worker.py:207-210
num_idle_processes: int | ServerEnvOption[int] = ServerEnvOption(
    dev_default=0, prod_default=min(math.ceil(get_cpu_monitor().cpu_count()), 4)
)
```

Sources: [livekit-agents/livekit/agents/worker.py:207-210]()

### Warming Process Flow

```mermaid
sequenceDiagram
    participant MainTask as "ProcPool._main_task"
    participant SpawnTask as "_proc_spawn_task"
    participant Executor as "ProcJobExecutor /<br/>ThreadJobExecutor"
    participant SupervisedProc as "SupervisedProc._start"
    participant MaskCtrl as "_mask_ctrl_c"
    participant ChildProc as "Child Process"
    participant Queue as "_warmed_proc_queue"
    
    MainTask->>MainTask: "Calculate target_idle_processes"
    MainTask->>SpawnTask: "asyncio.create_task(self._proc_spawn_task())"
    
    SpawnTask->>Executor: "ProcJobExecutor() or<br/>ThreadJobExecutor()"
    SpawnTask->>Executor: "await start()"
    Executor->>SupervisedProc: "_start()"
    SupervisedProc->>MaskCtrl: "Enter _mask_ctrl_c context"
    Note over MaskCtrl: "Set SIGINT to SIG_IGN"
    MaskCtrl->>ChildProc: "mp.Process.start() or<br/>threading.Thread.start()"
    Note over ChildProc: "Child inherits SIG_IGN"
    MaskCtrl->>MaskCtrl: "Restore original SIGINT"
    
    SpawnTask->>Executor: "await initialize()"
    Executor->>ChildProc: "Send InitializeRequest (livekit.agents.ipc.proto.InitializeRequest)"
    ChildProc->>ChildProc: "Run initialize_process_fnc"
    ChildProc->>Executor: "Send InitializeResponse (livekit.agents.ipc.proto.InitializeResponse)"
    
    SpawnTask->>MainTask: "emit('process_ready', proc)"
    SpawnTask->>Queue: "_warmed_proc_queue.put_nowait(executor)"
```

Sources: [livekit-agents/livekit/agents/ipc/proc_pool.py:186-210](), [livekit-agents/livekit/agents/ipc/supervised_proc.py:52-80](), [livekit-agents/livekit/agents/ipc/supervised_proc.py:189-215](), [livekit-agents/livekit/agents/ipc/proto.py:14-54]()

### Initialization Timeout and Retry

Process initialization is guarded by a timeout (`initialize_timeout`) [livekit-agents/livekit/agents/ipc/proc_pool.py:59](). If a process fails to initialize within this window, it is killed and a new spawn attempt is made [livekit-agents/livekit/agents/ipc/proc_pool.py:113-162]().

The pool uses a semaphore (`_init_sem`) to limit concurrent initializations to `MAX_CONCURRENT_INITIALIZATIONS` (default 4 or CPU count), preventing CPU spikes during pool warming [livekit-agents/livekit/agents/ipc/proc_pool.py:25](), [livekit-agents/livekit/agents/ipc/proc_pool.py:66]().

### Signal Handling During Process Spawn

To prevent worker child processes from receiving `SIGINT` (Ctrl+C) during their bootstrap phase, the parent process temporarily masks `SIGINT` using the `_mask_ctrl_c()` context manager [livekit-agents/livekit/agents/ipc/supervised_proc.py:52-80](). This ensures children inherit `SIG_IGN` for `SIGINT` per POSIX behavior, preventing premature termination [livekit-agents/livekit/agents/ipc/supervised_proc.py:212-214]().

Once spawned, child processes set up their own signal handlers in `job_proc_lazy_main.py` to ignore `SIGINT` and `SIGTERM`, delegating shutdown control to the parent via IPC [livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py:5-10]().

Sources: [livekit-agents/livekit/agents/ipc/proc_pool.py:25](), [livekit-agents/livekit/agents/ipc/proc_pool.py:59](), [livekit-agents/livekit/agents/ipc/proc_pool.py:66](), [livekit-agents/livekit/agents/ipc/proc_pool.py:113-162](), [livekit-agents/livekit/agents/ipc/supervised_proc.py:52-80](), [livekit-agents/livekit/agents/ipc/supervised_proc.py:212-214](), [livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py:5-10]()

---

## Job Assignment and Process Spawning

When a job arrives via `ProcPool.launch_job()`, the pool follows this logic:

**Job Assignment Decision Tree**

```mermaid
graph TD
    Start["launch_job(info)"]
    CheckWarmed{"Warmed process<br/>available?"}
    CheckSpawning{"Spawning tasks < jobs<br/>waiting?"}
    SpawnNew["Spawn new process task"]
    WaitForWarmed["Wait for warmed<br/>process from queue"]
    LaunchJob["executor.launch_job(info)"]
    Success["Job launched"]
    Retry{"Attempt < 3?"}
    Close["Close failed executor"]
    Error["Raise exception"]
    
    Start --> CheckWarmed
    CheckWarmed -->|No| CheckSpawning
    CheckSpawning -->|Yes| SpawnNew
    CheckSpawning -->|No| WaitForWarmed
    CheckWarmed -->|Yes| WaitForWarmed
    SpawnNew --> WaitForWarmed
    WaitForWarmed --> LaunchJob
    LaunchJob -->|Success| Success
    LaunchJob -->|Failure| Close
    Close --> Retry
    Retry -->|Yes| CheckWarmed
    Retry -->|No| Error
```

Sources: [livekit-agents/livekit/agents/ipc/proc_pool.py:113-162]()

---

## Load Calculation and Dynamic Scaling

The agent server monitors worker load and dynamically adjusts the number of idle processes to maintain target capacity.

### Load Function

The `load_fnc` callback (default: `_DefaultLoadCalc.get_load`) computes the current load as a value between 0 and 1 [livekit-agents/livekit/agents/worker.py:188-189](). The default implementation uses a 5-sample moving average of CPU utilization [livekit-agents/livekit/agents/worker.py:89]().

```python
# From worker.py:96-101
def _calc_load(self) -> None:
    while True:
        cpu_p = self._cpu_monitor.cpu_percent(interval=0.5)
        with self._lock:
            self._m_avg.add_sample(cpu_p)  # 5-sample moving average
```

Sources: [livekit-agents/livekit/agents/worker.py:83-113](), [livekit-agents/livekit/agents/worker.py:188-189]()

### Load Threshold and Scaling

When `load_threshold` is set (default 0.7 in production, `math.inf` in dev) [livekit-agents/livekit/agents/worker.py:149](), the server calculates available capacity and adjusts idle processes accordingly.

**Load-Based Scaling Flow**

```mermaid
graph LR
    Sample["Sample CPU load<br/>(livekit.agents.utils.hw.cpu.CPUMonitor.cpu_percent)"]
    Calculate["Calculate moving average<br/>(livekit.agents.worker._DefaultLoadCalc)"]
    Compare["Compare against<br/>load_threshold (livekit.agents.worker.ServerOptions.load_threshold)"]
    AdjustIdle["Adjust target_idle_processes<br/>in ProcPool"]
    MainTask["ProcPool._main_task<br/>spawns/closes processes"]
    
    Sample --> Calculate
    Calculate --> Compare
    Compare --> AdjustIdle
    AdjustIdle --> MainTask
```

Sources: [livekit-agents/livekit/agents/worker.py:83-113](), [livekit-agents/livekit/agents/worker.py:149](), [livekit-agents/livekit/agents/ipc/proc_pool.py:64](), [livekit-agents/livekit/agents/ipc/proc_pool.py:190-210]()

---

## Memory Monitoring and Limits

Each worker process is monitored for memory usage to prevent runaway resource consumption.

### Configuration

| Parameter | Type | Default | Behavior |
|-----------|------|---------|----------|
| `job_memory_warn_mb` [livekit-agents/livekit/agents/worker.py:198]() | `float` | 1000 | Logs warning when exceeded |
| `job_memory_limit_mb` [livekit-agents/livekit/agents/worker.py:200]() | `float` | 0 (disabled) | Kills process when exceeded |

Sources: [livekit-agents/livekit/agents/worker.py:198-203]()

### Memory Monitoring Task

The `SupervisedProc` monitor task runs continuously and uses `psutil` to measure RSS [livekit-agents/livekit/agents/ipc/supervised_proc.py:21](). If the process exceeds `memory_limit_mb`, it is terminated [livekit-agents/livekit/agents/ipc/supervised_proc.py:126-130](). Warnings are logged if `memory_warn_mb` is exceeded, with a cooldown period to prevent excessive logging [livekit-agents/livekit/agents/ipc/supervised_proc.py:33-40]().

Sources: [livekit-agents/livekit/agents/ipc/supervised_proc.py:21](), [livekit-agents/livekit/agents/ipc/supervised_proc.py:33-40](), [livekit-agents/livekit/agents/ipc/supervised_proc.py:126-130]()

---

## Process Lifecycle and Supervision

Each worker process progresses through a well-defined lifecycle managed by `SupervisedProc` [livekit-agents/livekit/agents/ipc/supervised_proc.py:94-138]().

### Health Monitoring

The main process sends ping messages at regular intervals. If a pong response is not received within `ping_timeout`, the process is considered unhealthy.

**Ping/Pong Protocol**

```mermaid
sequenceDiagram
    participant Main as "SupervisedProc (Parent)"
    participant Worker as "JobProcess (Child)"
    
    loop Every ping_interval
        Main->>Worker: "Send PingRequest (livekit.agents.ipc.proto.PingRequest)"
        Worker->>Main: "Respond PongResponse (livekit.agents.ipc.proto.PongResponse)"
        
        alt No response within ping_timeout
            Main->>Main: "Log Error"
            Main->>Worker: "SIGUSR1 (Dump Stack)"
            Main->>Worker: "SIGKILL"
        end
    end
```

Sources: [livekit-agents/livekit/agents/ipc/supervised_proc.py:88-90](), [livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py:12-15](), [livekit-agents/livekit/agents/ipc/proto.py:56-85]()

### Graceful Shutdown

When `ProcPool.aclose()` is called, the process receives a `ShutdownRequest` [livekit-agents/livekit/agents/ipc/proto.py:132-144]() and has `close_timeout` [livekit-agents/livekit/agents/ipc/proc_pool.py:39]() to clean up.

1. Job completes or is interrupted.
2. Shutdown callbacks execute via `JobContext.add_shutdown_callback` [livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py:211]().
3. Process sends `Exiting` message [livekit-agents/livekit/agents/ipc/proto.py:147-158]().
4. Process terminates.

Sources: [livekit-agents/livekit/agents/ipc/proc_pool.py:39](), [livekit-agents/livekit/agents/ipc/proc_pool.py:106-111](), [livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py:187-210](), [livekit-agents/livekit/agents/ipc/proto.py:132-144](), [livekit-agents/livekit/agents/ipc/proto.py:147-158]()

---

## Configuration Reference

### ServerOptions Parameters

The following parameters control process pool behavior [livekit-agents/livekit/agents/worker.py:179-213]():

| Parameter | Type | Default (Dev / Prod) | Description |
|-----------|------|----------------------|-------------|
| `num_idle_processes` | `int \| ServerEnvOption[int]` | 0 / `min(ceil(cpu), 4)` | Number of warmed processes |
| `job_executor_type` | `JobExecutorType` | `PROCESS` / `THREAD` | Executor implementation |
| `load_threshold` | `float \| ServerEnvOption[float]` | `inf` / `0.7` | Max load threshold |
| `job_memory_warn_mb` | `float` | 1000 | Memory warning threshold |
| `job_memory_limit_mb` | `float` | 0 | Memory limit (kill threshold) |
| `drain_timeout` | `int` | 3600 | Timeout for graceful shutdown |

Sources: [livekit-agents/livekit/agents/worker.py:179-213]()

---

# Page: Telemetry and Observability

# Telemetry and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/ipc/proc_client.py](livekit-agents/livekit/agents/ipc/proc_client.py)
- [livekit-agents/livekit/agents/job.py](livekit-agents/livekit/agents/job.py)
- [livekit-agents/livekit/agents/metrics/__init__.py](livekit-agents/livekit/agents/metrics/__init__.py)
- [livekit-agents/livekit/agents/metrics/base.py](livekit-agents/livekit/agents/metrics/base.py)
- [livekit-agents/livekit/agents/metrics/usage.py](livekit-agents/livekit/agents/metrics/usage.py)
- [livekit-agents/livekit/agents/metrics/usage_collector.py](livekit-agents/livekit/agents/metrics/usage_collector.py)
- [livekit-agents/livekit/agents/metrics/utils.py](livekit-agents/livekit/agents/metrics/utils.py)
- [livekit-agents/livekit/agents/telemetry/__init__.py](livekit-agents/livekit/agents/telemetry/__init__.py)
- [livekit-agents/livekit/agents/telemetry/http_server.py](livekit-agents/livekit/agents/telemetry/http_server.py)
- [livekit-agents/livekit/agents/telemetry/loop_monitor.py](livekit-agents/livekit/agents/telemetry/loop_monitor.py)
- [livekit-agents/livekit/agents/telemetry/metrics.py](livekit-agents/livekit/agents/telemetry/metrics.py)
- [livekit-agents/livekit/agents/telemetry/otel_metrics.py](livekit-agents/livekit/agents/telemetry/otel_metrics.py)
- [livekit-agents/livekit/agents/telemetry/pii.py](livekit-agents/livekit/agents/telemetry/pii.py)
- [livekit-agents/livekit/agents/telemetry/session_context.py](livekit-agents/livekit/agents/telemetry/session_context.py)
- [livekit-agents/livekit/agents/telemetry/trace_types.py](livekit-agents/livekit/agents/telemetry/trace_types.py)
- [livekit-agents/livekit/agents/telemetry/traces.py](livekit-agents/livekit/agents/telemetry/traces.py)
- [livekit-agents/livekit/agents/telemetry/utils.py](livekit-agents/livekit/agents/telemetry/utils.py)
- [livekit-agents/livekit/agents/utils/http_server.py](livekit-agents/livekit/agents/utils/http_server.py)
- [livekit-agents/livekit/agents/voice/report.py](livekit-agents/livekit/agents/voice/report.py)
- [livekit-agents/livekit/agents/voice/speech_handle.py](livekit-agents/livekit/agents/voice/speech_handle.py)
- [tests/test_agent_turn_span.py](tests/test_agent_turn_span.py)
- [tests/test_coverage_spans.py](tests/test_coverage_spans.py)
- [tests/test_inference_llm_usage.py](tests/test_inference_llm_usage.py)
- [tests/test_loop_monitor.py](tests/test_loop_monitor.py)
- [tests/test_metrics_usage.py](tests/test_metrics_usage.py)
- [tests/test_recording.py](tests/test_recording.py)
- [tests/test_startup_spans.py](tests/test_startup_spans.py)
- [tests/test_trace_schema.py](tests/test_trace_schema.py)
- [tests/test_trace_types_pii.py](tests/test_trace_types_pii.py)
- [tests/trace_schema.py](tests/trace_schema.py)

</details>



This document describes the telemetry and observability infrastructure in LiveKit Agents, covering structured logging, OpenTelemetry integration, metrics collection, session reporting, and the Tagger API. These systems provide the visibility needed to debug real-time interactions and monitor production performance.

## Overview of Telemetry Systems

The framework implements a multi-layered observability strategy:

- **Structured Logging**: Job-specific context injection for traceability across distributed components.
- **OpenTelemetry (OTel)**: Full support for OTel traces, metrics, and logs, with specialized exporters for LiveKit Cloud.
- **Metrics Collection**: Detailed performance tracking for LLMs, STT, TTS, and VAD, including specialized metrics for Realtime (multimodal) models.
- **Session Reporting**: Aggregated summaries of chat history, model usage, and session events.
- **Session Recording**: Synchronized multi-track audio recording (OGG/Opus) for quality assurance and debugging.
- **Operational Monitoring**: Prometheus metrics for worker health and the `blockguard` event-loop watchdog.

### Telemetry Data Flow

```mermaid
graph TB
    subgraph "AgentProcess_[Job]"
        JobCtx["JobContext"]
        LogFilter["_ContextLogFieldsFilter"]
        BufferHandler["_BufferingHandler"]
        RootLogger["RootLogger"]
        TaggerAPI["Tagger"]
        Recorder["RecorderIO"]
    end
    
    subgraph "WorkerProcess"
        WorkerLoad["_DefaultLoadCalc"]
        PrometheusServer["HttpServer"]
    end
    
    subgraph "OpenTelemetry_SDK"
        OTLPTraces["OTLPSpanExporter"]
        OTLPLogs["OTLPLogExporter"]
        OTLPMetrics["OTLPMetricExporter"]
    end
    
    subgraph "LiveKit_Cloud_/_Observability"
        CloudTraces["Traces Endpoint"]
        CloudLogs["Logs Endpoint"]
        CloudReports["SessionReports/S3"]
    end
    
    JobCtx --> LogFilter
    LogFilter --> RootLogger
    JobCtx --> BufferHandler
    BufferHandler -.->|"early logs"| RootLogger
    TaggerAPI -->|"add metadata"| JobCtx
    
    RootLogger --> OTLPLogs
    JobCtx -->|"spans"| OTLPTraces
    
    OTLPTraces -->|"HTTPS"| CloudTraces
    OTLPLogs -->|"HTTPS"| CloudLogs
    
    JobCtx -->|"_upload_session_report"| CloudReports
    Recorder -->|"local file"| LocalDisk["Local Disk / S3"]
```
Sources: [livekit-agents/livekit/agents/job.py:178-220](), [livekit-agents/livekit/agents/telemetry/traces.py:41-48]()

---

## Structured Logging and Context

### Context Injection
The `_ContextLogFieldsFilter` [livekit-agents/livekit/agents/job.py:176-199]() ensures that every log line emitted within a job process includes the `job_id`, `room_id`, and other relevant metadata. This is achieved by attaching a filter to the job's logging handlers that pulls data from the `JobContext` `_log_fields` dictionary [livekit-agents/livekit/agents/job.py:213-213]().

### Early Log Buffering
To prevent loss of diagnostic information if a job fails during startup (before OTLP is initialized), the framework uses a `_BufferingHandler` [livekit-agents/livekit/agents/telemetry/traces.py:50-50](). These "early logs" are stored in memory and flushed to the OTel provider once the telemetry system is fully online.

Sources: [livekit-agents/livekit/agents/job.py:176-199](), [livekit-agents/livekit/agents/telemetry/traces.py:50-50]()

---

## OpenTelemetry Integration

LiveKit Agents uses the standard OpenTelemetry Python SDK, extended with custom processors for agent-specific metadata.

### Trace and Log Processors
- **`_DynamicTracer`**: Wraps the OTel tracer to allow dynamic provider updates and handle redaction logic [livekit-agents/livekit/agents/telemetry/traces.py:166-171]().
- **`_UploadGate`**: A process-wide gate that stops uploads if LiveKit Cloud reports that data recording is disabled for the project [livekit-agents/livekit/agents/telemetry/traces.py:142-182](). It specifically looks for "data recording is disabled" or "disabled by owner" markers in 401 responses [livekit-agents/livekit/agents/telemetry/traces.py:176-182]().
- **PII Redaction**: Attributes carrying conversational content must include a `pii` segment (e.g., `lk.pii.user_input`). If `ATTRIBUTE_REDACTION_ENABLED` is set, these are stripped or handled differently [livekit-agents/livekit/agents/telemetry/trace_types.py:1-8](), [livekit-agents/livekit/agents/telemetry/pii.py]() (not shown in full).

### Authentication
The system uses an `_AuthRefreshingSession` [livekit-agents/livekit/agents/telemetry/traces.py:186-186]() for OTLP exports. It injects a fresh LiveKit JWT on every request using a provider that generates tokens with observability grants via `with_observability_grants()` [tests/test_recording.py:160-160]().

Sources: [livekit-agents/livekit/agents/telemetry/traces.py:142-186](), [livekit-agents/livekit/agents/telemetry/trace_types.py:1-8](), [tests/test_recording.py:160-160]()

---

## Metrics Collection

The framework defines a rich set of metrics for AI components in `livekit.agents.metrics.base`.

### Key Metric Types

| Metric Class | Key Fields | Purpose |
| :--- | :--- | :--- |
| `LLMMetrics` | `ttft`, `tokens_per_second`, `completion_tokens` | Track LLM latency and throughput [livekit-agents/livekit/agents/metrics/base.py:20-47]() |
| `STTMetrics` | `audio_duration`, `connection_reused` | Monitor STT efficiency and connection pooling [livekit-agents/livekit/agents/metrics/base.py:49-70]() |
| `TTSMetrics` | `ttfb`, `characters_count`, `audio_duration` | Measure synthesis speed and character usage [livekit-agents/livekit/agents/metrics/base.py:72-94]() |
| `RealtimeModelMetrics` | `input_token_details`, `output_token_details`, `ttft` | Detailed breakdown for multimodal models [livekit-agents/livekit/agents/metrics/base.py:142-190]() |
| `EOUMetrics` | `end_of_utterance_delay`, `transcription_delay` | Analyze turn-taking latency [livekit-agents/livekit/agents/metrics/base.py:106-125]() |
| `EOTInferenceMetrics` | `total_duration`, `detection_delay` | Per-inference metrics for EOT model predictions [livekit-agents/livekit/agents/metrics/base.py:128-140]() |

### Usage Aggregation
The `ModelUsageCollector` (not shown in full) aggregates granular metrics into `ModelUsage` summaries. The legacy `UsageCollector` [livekit-agents/livekit/agents/metrics/usage_collector.py:59-72]() is deprecated. This data is ultimately stored in the `SessionReport` to provide a consolidated view of costs and performance [livekit-agents/livekit/agents/voice/report.py:30-31]().

### Tagger API
The `Tagger` class (imported in [livekit-agents/livekit/agents/job.py:40-40]()) allows developers to attach custom outcome tags and evaluation results to a session. These tags are included in session reports and OTel metadata, enabling filtering by business outcomes (e.g., "successful_handoff").

Sources: [livekit-agents/livekit/agents/metrics/base.py:20-190](), [livekit-agents/livekit/agents/metrics/usage_collector.py:59-119](), [livekit-agents/livekit/agents/voice/report.py:15-35](), [livekit-agents/livekit/agents/job.py:40-40]()

---

## Session Reporting and Uploads

At the end of a session, the framework generates a `SessionReport` [livekit-agents/livekit/agents/voice/report.py:15-34]() containing the full chat history, model usage summaries, and session events.

### Upload Flow
The function `_upload_session_report` [livekit-agents/livekit/agents/telemetry/traces.py:41-41]() handles the transmission of telemetry to LiveKit Cloud. It typically uses a multipart HTTP POST to send:
1.  **Header**: JSON metadata about the session.
2.  **Chat History**: The full `ChatContext` converted to JSON [livekit-agents/livekit/agents/voice/report.py:68-68]().
3.  **Audio**: If recording was enabled, the OGG/Opus recording file.

Sources: [livekit-agents/livekit/agents/voice/report.py:15-77](), [livekit-agents/livekit/agents/telemetry/traces.py:41-41]()

---

## Operational Monitoring

### Prometheus Metrics
The worker process and individual job processes export metrics for monitoring system health:
- `lk_agents_active_job_count`: Active sessions, aggregated via `livesum` in multiprocess mode (not shown in full).
- `lk_agents_worker_load`: CPU-based load factor used for job distribution (not shown in full).
- `lk_agents_proc_initialize_duration_seconds`: Latency of starting new agent processes (not shown in full).
- `lk_agents_child_process_count`: Total number of child processes tracked via `psutil` (not shown in full).

### Metrics Server
The `HttpServer` in `livekit.agents.telemetry.http_server` (not shown in full) provides a `/metrics` endpoint. It handles `PROMETHEUS_MULTIPROC_DIR` to aggregate metrics from multiple agent processes.

Sources: [livekit-agents/livekit/agents/telemetry/metrics.py]() (not shown in full), [livekit-agents/livekit/agents/telemetry/http_server.py]() (not shown in full)

---

## Blockguard Event-Loop Watchdog

The `livekit-blockguard` library provides an event-loop watchdog to detect and report event-loop blockages. This is crucial for real-time applications like LiveKit Agents, where responsiveness is paramount.

### How it Works
`blockguard` periodically checks if the event loop is responsive. If the loop is blocked for longer than a configured threshold, it logs a warning or error, providing a stack trace of the blocking operation. This helps identify performance bottlenecks and unresponsive code. The `_ProcClient` [livekit-agents/livekit/agents/ipc/proc_client.py:67-68]() starts monitoring the event loop for the job process.

### Integration
The `blockguard` watchdog is typically initialized at the application's startup. It runs in a separate thread, monitoring the main event loop without interfering with its execution.

```mermaid
graph TD
    A[Application Startup] --> B{Initialize Blockguard};
    B --> C[Blockguard Thread];
    C --> D[Monitor Event Loop];
    D -- "Event Loop Blocked?" --> E{Log Warning/Error};
    E --> F[Stack Trace of Blocking Operation];
```
Sources: [livekit-agents/livekit/agents/ipc/proc_client.py:67-68]()

---

# Page: Configuration and Environment

# Configuration and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/_exceptions.py](livekit-agents/livekit/agents/_exceptions.py)
- [livekit-agents/livekit/agents/cli/cli.py](livekit-agents/livekit/agents/cli/cli.py)
- [livekit-agents/livekit/agents/cli/proto.py](livekit-agents/livekit/agents/cli/proto.py)
- [livekit-agents/livekit/agents/cli/watcher.py](livekit-agents/livekit/agents/cli/watcher.py)
- [livekit-agents/livekit/agents/ipc/job_proc_executor.py](livekit-agents/livekit/agents/ipc/job_proc_executor.py)
- [livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py](livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py)
- [livekit-agents/livekit/agents/ipc/job_thread_executor.py](livekit-agents/livekit/agents/ipc/job_thread_executor.py)
- [livekit-agents/livekit/agents/ipc/proc_pool.py](livekit-agents/livekit/agents/ipc/proc_pool.py)
- [livekit-agents/livekit/agents/ipc/proto.py](livekit-agents/livekit/agents/ipc/proto.py)
- [livekit-agents/livekit/agents/ipc/supervised_proc.py](livekit-agents/livekit/agents/ipc/supervised_proc.py)
- [livekit-agents/livekit/agents/jupyter.py](livekit-agents/livekit/agents/jupyter.py)
- [livekit-agents/livekit/agents/worker.py](livekit-agents/livekit/agents/worker.py)
- [livekit-agents/pyproject.toml](livekit-agents/pyproject.toml)
- [livekit-plugins/livekit-plugins-browser/livekit/plugins/browser/version.py](livekit-plugins/livekit-plugins-browser/livekit/plugins/browser/version.py)
- [livekit-plugins/livekit-plugins-gladia/pyproject.toml](livekit-plugins/livekit-plugins-gladia/pyproject.toml)
- [livekit-plugins/livekit-plugins-silero/pyproject.toml](livekit-plugins/livekit-plugins-silero/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [tests/test_drain_timeout.py](tests/test_drain_timeout.py)
- [tests/test_exceptions.py](tests/test_exceptions.py)
- [tests/test_ipc.py](tests/test_ipc.py)
- [tests/test_supervised_proc_memory.py](tests/test_supervised_proc_memory.py)
- [uv.lock](uv.lock)

</details>



This page documents the configuration system for LiveKit Agents, including the `ServerOptions`/`WorkerOptions` dataclass, environment variable usage, API credential handling, version coordination across the monorepo, and specialized configuration for Prometheus metrics and HTTP proxies.

For information about process pool management and supervision, see [Process Pool and Scaling](7.1). For telemetry configuration, see [Telemetry and Observability](7.2).

## Overview of Configuration Systems

The LiveKit Agents framework uses multiple complementary configuration mechanisms:

- **`ServerOptions`/`WorkerOptions`**: A comprehensive dataclass containing all worker configuration [livekit-agents/livekit/agents/worker.py:178-243]().
- **Environment variables**: Credentials and infrastructure settings (`LIVEKIT_URL`, API keys, proxies) [livekit-agents/livekit/agents/worker.py:290-316]().
- **`ServerEnvOption`**: Type-safe dev/prod defaults for numeric parameters [livekit-agents/livekit/agents/worker.py:137-145]().
- **Version coordination**: Synchronized versioning via `version.py` files across 60+ packages in the monorepo [livekit-agents/livekit/agents/worker.py:57](), [livekit-agents/livekit/agents/version.py:1-1]().
- **Process-level exports**: Configuration propagated to child job processes via environment variables and IPC [livekit-agents/livekit/agents/worker.py:636-638]().

### Configuration Data Flow

The following diagram illustrates how configuration flows from initial CLI/Code definitions through the `AgentServer` and into isolated job processes.

Title: Configuration and Environment Data Flow
```mermaid
flowchart TD
    CLI["lk-agents CLI / Code"] --> Options["ServerOptions / WorkerOptions\n(dataclass)"]
    EnvVars["Environment Variables\nLIVEKIT_URL\nLIVEKIT_API_KEY\nLIVEKIT_API_SECRET"] --> Options
    
    Options --> Server["AgentServer\n(worker.py)"]
    Server --> ExportEnv["Export to Environment\nos.environ"]
    
    ExportEnv --> ProcPool["ProcPool\n(proc_pool.py)"]
    ExportEnv --> JobProc["JobProcess\n(job.py)"]
    
    JobProc --> JobCtx["JobContext\n(reads from env)"]
    
    ProxyEnv["HTTP_PROXY / HTTPS_PROXY"] --> Server
    ProxyEnv --> JobProc
    
    PrometheusEnv["PROMETHEUS_MULTIPROC_DIR"] --> Server
    Server --> PrometheusSetup["Setup Metrics Directory"]
    
    style Options fill:#f9f9f9
    style Server fill:#e1f5ff
    style JobCtx fill:#ffe1e1
```

**Sources**: [livekit-agents/livekit/agents/worker.py:177-243](), [livekit-agents/livekit/agents/worker.py:636-638](), [livekit-agents/livekit/agents/job.py:43-50]()

## ServerOptions / WorkerOptions

The `ServerOptions` dataclass (aliased as `WorkerOptions` [livekit-agents/livekit/agents/worker.py:80]()) is the primary configuration object. It is defined in [livekit-agents/livekit/agents/worker.py:178-243]().

### Core Configuration Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `entrypoint_fnc` | `Callable[[JobContext], Awaitable[None]]` | (required) | User's job entrypoint [livekit-agents/livekit/agents/worker.py:180](). |
| `request_fnc` | `Callable[[JobRequest], Awaitable[None]]` | `_default_request_fnc` | Function to accept/reject job assignments [livekit-agents/livekit/agents/worker.py:182](). |
| `prewarm_fnc` | `Callable[[JobProcess], Any]` | `_default_setup_fnc` | Initialization function called before job starts [livekit-agents/livekit/agents/worker.py:186](). |
| `load_fnc` | `Callable[[AgentServer], float] \| Callable[[], float]` | `_DefaultLoadCalc.get_load` | Returns current worker load (0.0-1.0) [livekit-agents/livekit/agents/worker.py:188](). |
| `job_executor_type` | `JobExecutorType` | `PROCESS` (or `THREAD` on Windows) | Whether to run jobs in processes or threads [livekit-agents/livekit/agents/worker.py:190](), [livekit-agents/livekit/agents/worker.py:126-130](). |
| `load_threshold` | `float \| ServerEnvOption[float]` | `ServerEnvOption(dev_default=inf, prod_default=0.7)` | Maximum load before worker is unavailable [livekit-agents/livekit/agents/worker.py:192](). |

### Credential Configuration

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `ws_url` | `str \| None` | `None` | LiveKit server WebSocket URL (reads `LIVEKIT_URL` from env if None) [livekit-agents/livekit/agents/worker.py:221](). |
| `api_key` | `str \| None` | `None` | API key (reads `LIVEKIT_API_KEY` from env if None) [livekit-agents/livekit/agents/worker.py:224](). |
| `api_secret` | `str \| None` | `None` | API secret (reads `LIVEKIT_API_SECRET` from env if None) [livekit-agents/livekit/agents/worker.py:227](). |

### Process Management Configuration

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `num_idle_processes` | `int \| ServerEnvOption[int]` | `ServerEnvOption(dev_default=0, prod_default=min(ceil(cpu_count), 4))` | Number of warm processes to maintain [livekit-agents/livekit/agents/worker.py:207-209](). |
| `job_memory_warn_mb` | `float` | `1000` | Memory threshold for warnings (MB) [livekit-agents/livekit/agents/worker.py:198](). |
| `job_memory_limit_mb` | `float` | `0` | Hard memory limit; job killed if exceeded (0=disabled) [livekit-agents/livekit/agents/worker.py:200](). |
| `shutdown_process_timeout` | `float` | `10.0` | Seconds to wait for graceful shutdown [livekit-agents/livekit/agents/worker.py:211](). |
| `initialize_process_timeout` | `float` | `10.0` | Seconds to wait for process initialization [livekit-agents/livekit/agents/worker.py:213](). |
| `drain_timeout` | `int` | `3600` | Seconds to wait for jobs to finish on TERM/INT signal [livekit-agents/livekit/agents/worker.py:205](). |

**Sources**: [livekit-agents/livekit/agents/worker.py:178-243](), [livekit-agents/livekit/agents/worker.py:80](), [livekit-agents/livekit/agents/worker.py:126-130]()

## ServerEnvOption: Development vs Production Defaults

`ServerEnvOption[T]` is a generic type that allows configuration values to have different defaults in development vs production mode [livekit-agents/livekit/agents/worker.py:137-145](). The mode is determined by the `devmode` parameter passed to `AgentServer.run()`.

Title: ServerEnvOption Resolution Logic
```mermaid
graph TB
    ServerEnvOpt["ServerEnvOption[T]\n(Generic Type)"]
    
    ServerEnvOpt --> DevDefault["dev_default: T"]
    ServerEnvOpt --> ProdDefault["prod_default: T"]
    
    GetValue["ServerEnvOption.getvalue(opt, devmode)"]
    
    DevDefault --> GetValue
    ProdDefault --> GetValue
    
    GetValue --> DevMode{"devmode == True?"}
    DevMode -->|Yes| ReturnDev["Return dev_default"]
    DevMode -->|No| ReturnProd["Return prod_default"]
    
    style ServerEnvOpt fill:#f9f9f9
    style GetValue fill:#e1f5ff
```

**Sources**: [livekit-agents/livekit/agents/worker.py:137-145](), [livekit-agents/livekit/agents/worker.py:148-149]()

### Default Values by Mode

| Configuration | Dev Default | Prod Default | Rationale |
|---------------|-------------|--------------|-----------|
| `load_threshold` | `math.inf` | `0.7` | Development: accept all jobs; Production: limit load [livekit-agents/livekit/agents/worker.py:148](). |
| `num_idle_processes` | `0` | `min(ceil(cpu_count), 4)` | Development: save resources; Production: minimize latency [livekit-agents/livekit/agents/worker.py:207-209](). |
| `port` | `0` | `8081` | Development: random port; Production: consistent port [livekit-agents/livekit/agents/worker.py:217-219](). |

**Sources**: [livekit-agents/livekit/agents/worker.py:137-149](), [livekit-agents/livekit/agents/worker.py:207-219]()

## Environment Variables

### Core Credentials

The framework reads several environment variables at startup for authentication and connectivity. These are stored in the `AgentServer` instance and exported to `os.environ` so child processes can access them.

Title: Environment Variable Credential Propagation
```mermaid
graph LR
    subgraph "Process Startup"
        EnvRead["AgentServer.__init__\nReads Environment"]
    end
    
    subgraph "Environment Variables"
        URL["LIVEKIT_URL"]
        KEY["LIVEKIT_API_KEY"]
        SECRET["LIVEKIT_API_SECRET"]
        PROXY["HTTP_PROXY |\nHTTPS_PROXY"]
    end
    
    subgraph "Storage & Export"
        Store["Store in AgentServer\n_ws_url, _api_key, _api_secret"]
        Export["Export to os.environ\n(for child processes)"]
    end
    
    URL --> EnvRead
    KEY --> EnvRead
    SECRET --> EnvRead
    PROXY --> EnvRead
    
    EnvRead --> Store
    Store --> Export
    
    Export --> JobProc["Job Processes"]
    
    style EnvRead fill:#e1f5ff
    style Export fill:#ffe1e1
```

**Sources**: [livekit-agents/livekit/agents/worker.py:290-316](), [livekit-agents/livekit/agents/worker.py:636-638]()

### Environment Variable Reference

| Variable | Purpose | Read Location | Export Location |
|----------|---------|---------------|-----------------|
| `LIVEKIT_URL` | WebSocket URL for LiveKit server | [livekit-agents/livekit/agents/worker.py:290]() | [livekit-agents/livekit/agents/worker.py:636]() |
| `LIVEKIT_API_KEY` | API key for authentication | [livekit-agents/livekit/agents/worker.py:291]() | [livekit-agents/livekit/agents/worker.py:637]() |
| `LIVEKIT_API_SECRET` | API secret for JWT signing | [livekit-agents/livekit/agents/worker.py:292]() | [livekit-agents/livekit/agents/worker.py:638]() |
| `HTTP_PROXY` | HTTP proxy URL | [livekit-agents/livekit/agents/worker.py:314]() | Passed to `ProcPool` |
| `PROMETHEUS_MULTIPROC_DIR` | Metrics aggregation directory | [livekit-agents/livekit/agents/worker.py:618]() | [livekit-agents/livekit/agents/worker.py:616]() |
| `LK_DUMP_STACK_TRACES` | Enable stack trace dumps on SIGUSR1 | [livekit-agents/livekit/agents/ipc/supervised_proc.py:149]() | N/A |

**Sources**: [livekit-agents/livekit/agents/worker.py:290-316](), [livekit-agents/livekit/agents/worker.py:616-634](), [livekit-agents/livekit/agents/ipc/supervised_proc.py:149]()

## HTTP Proxy Configuration

HTTP proxy support is configured via the `http_proxy` option or environment variables. The configuration flows to the `ProcPool` and eventually into each `JobProcess`.

### Proxy Resolution Flow

Title: HTTP Proxy Resolution and Propagation
```mermaid
flowchart TD
    ConfigOpt["ServerOptions.http_proxy\n(NotGivenOr[str | None])"]
    
    ConfigOpt --> IsGiven{"is_given()?"}
    
    IsGiven -->|No| ReadEnv["Read HTTPS_PROXY\nor HTTP_PROXY from env"]
    IsGiven -->|Yes| UseConfig["Use configured value"]
    
    ReadEnv --> StoreProxy["Store in AgentServer._http_proxy"]
    UseConfig --> StoreProxy
    
    StoreProxy --> ProcPool["Pass to ProcPool\n(proc_pool.py)"]
    
    StoreProxy --> JobProc["JobProcess.http_proxy\n(job.py)"]
    
    style StoreProxy fill:#e1f5ff
    style JobProc fill:#ffe1e1
```

**Sources**: [livekit-agents/livekit/agents/worker.py:313-316](), [livekit-agents/livekit/agents/worker.py:542](), [livekit-agents/livekit/agents/job.py:44-51]()

## Prometheus Multiprocess Configuration

When collecting metrics from multiple job processes, Prometheus requires a shared directory for aggregation. This is configured via the `prometheus_multiproc_dir` option.

### Setup Logic

At worker startup [livekit-agents/livekit/agents/worker.py:615-634]():

1. If `prometheus_multiproc_dir` is set in `ServerOptions`, it is exported to `os.environ["PROMETHEUS_MULTIPROC_DIR"]` [livekit-agents/livekit/agents/worker.py:616]().
2. The framework creates the directory if it doesn't exist [livekit-agents/livekit/agents/worker.py:621]().
3. It cleans any existing metric files (`.db` files) from previous runs to prevent stale data [livekit-agents/livekit/agents/worker.py:623-634]().
4. Child processes inherit the environment variable and write metrics to this directory.

**Sources**: [livekit-agents/livekit/agents/worker.py:615-634]()

## Version Coordination

The monorepo maintains synchronized versions across all core and plugin packages via the `uv.lock` workspace [uv.lock:1-98](). The `livekit-agents` package version is defined dynamically via `version.py` [livekit-agents/pyproject.toml:7](), [livekit-agents/livekit/agents/version.py:1-1]().

The worker logs its version and the LiveKit RTC version at startup to ensure compatibility.

```python
# From worker.py:640-643
logger.info(
    "starting worker",
    extra={"version": __version__, "rtc-version": rtc.__version__},
)
```

**Sources**: [livekit-agents/livekit/agents/worker.py:640-643](), [livekit-agents/livekit/agents/worker.py:57](), [livekit-agents/livekit/agents/version.py:1-1](), [uv.lock:1-98]()

## Logging Configuration

The framework provides a `setup_logging` utility that configures standard library logging with specialized formatters for development and production [livekit-agents/livekit/agents/cli/log.py:205-217]().

### Log Levels and Formatters

- **`ColoredFormatter`**: Used in development mode for readable, color-coded console output [livekit-agents/livekit/agents/cli/log.py:150-179]().
- **`JsonFormatter`**: Used in production mode for structured logging compatible with log aggregators [livekit-agents/livekit/agents/cli/log.py:92-148]().
- **`NOISY_LOGGERS`**: Common library loggers (e.g., `httpx`, `openai`, `botocore`, `aiobotocore`, `livekit`, `anthropic`, `watchfiles`, `mcp.client`) are automatically silenced to `WARN` level by default [livekit-agents/livekit/agents/cli/log.py:17-30]().
- **`VALID_LOG_LEVELS`**: A `frozenset` defining accepted log levels: `TRACE`, `DEBUG`, `INFO`, `WARN`, `ERROR`, `CRITICAL` [livekit-agents/livekit/agents/worker.py:153](). The `_validate_and_normalize_log_level` function ensures that provided log levels are valid and converts them to uppercase [livekit-agents/livekit/agents/worker.py:156-175]().

**Sources**: [livekit-agents/livekit/agents/cli/log.py:17-38](), [livekit-agents/livekit/agents/cli/log.py:92-148](), [livekit-agents/livekit/agents/cli/log.py:150-179](), [livekit-agents/livekit/agents/cli/log.py:205-217](), [livekit-agents/livekit/agents/worker.py:153](), [livekit-agents/livekit/agents/worker.py:156-175]()

## Error and Exception Types

The LiveKit Agents framework defines several custom exception types to provide more specific error handling and context. These are primarily used within plugins and the core worker logic.

Title: LiveKit Agents Exception Hierarchy
```mermaid
graph TD
    BaseException --> Exception
    Exception --> RuntimeError
    Exception --> SystemExit
    Exception --> CLIError["CLIError\n(cli/_legacy.py)"]
    Exception --> APIError["APIError\n(plugins)"]
    Exception --> AssignmentTimeoutError["AssignmentTimeoutError\n(worker.py)"]
    RuntimeError --> UnexpectedModelBehavior["UnexpectedModelBehavior\n(plugins)"]
    APIError --> APIConnectionError["APIConnectionError\n(plugins)"]
    APIError --> APIStatusError["APIStatusError\n(plugins)"]
    APIConnectionError --> APITimeoutError["APITimeoutError\n(plugins)"]

    style CLIError fill:#f9f9f9
    style APIError fill:#f9f9f9
    style AssignmentTimeoutError fill:#f9f9f9
    style UnexpectedModelBehavior fill:#f9f9f9
    style APIConnectionError fill:#f9f9f9
    style APIStatusError fill:#f9f9f9
    style APITimeoutError fill:#f9f9f9
```

### Key Exception Types

-   **`AssignmentTimeoutError`**: Raised when a worker accepts a job but does not receive an assignment from the LiveKit server within a specified timeout [livekit-agents/livekit/agents/_exceptions.py:10-14](). This indicates the server likely assigned the job to another worker.
-   **`UnexpectedModelBehavior`**: A `RuntimeError` subclass raised when an AI model (e.g., LLM, TTS, STT) behaves unexpectedly, making it impossible for the agent to recover. This often occurs if a model fails to produce an expected output after retries [livekit-agents/livekit/agents/_exceptions.py:4-8]().
-   **`APIError`**: The base class for all API-related exceptions within plugins [livekit-agents/livekit/agents/_exceptions.py:20-52](). It includes fields for `message`, `body` (the API response body), and `retryable` (indicating if the operation can be retried).
    -   **`APIStatusError`**: A subclass of `APIError` specifically for HTTP errors (4xx or 5xx status codes) [livekit-agents/livekit/agents/_exceptions.py:54-106](). It adds `status_code` and `request_id` fields. It automatically sets `retryable` to `False` for most 4xx client errors, except for transient ones like 408, 429, and 499. The `create_api_error_from_http` helper function can be used to construct this error from an HTTP status [livekit-agents/livekit/agents/_exceptions.py:165-194]().
    -   **`APIConnectionError`**: A subclass of `APIError` for network-related issues, such as connection failures [livekit-agents/livekit/agents/_exceptions.py:109-151](). It attempts to extract the root cause from the exception chain for better diagnostics.
    -   **`APITimeoutError`**: A subclass of `APIConnectionError` specifically for API requests that time out [livekit-agents/livekit/agents/_exceptions.py:154-159]().
-   **`CLIError`**: A generic exception type used for errors originating from the command-line interface [livekit-agents/livekit/agents/_exceptions.py:162-163]().
-   **`_ExitCli`**: A `SystemExit` subclass used internally by the CLI to signal an exit, ensuring proper cleanup without being caught by general exception handlers [livekit-agents/livekit/agents/cli/cli.py:42-44]().

**Sources**: [livekit-agents/livekit/agents/_exceptions.py:4-194](), [livekit-agents/livekit/agents/worker.py:41](), [livekit-agents/livekit/agents/cli/cli.py:42-44]()

---

# Page: Advanced Topics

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

# Page: Agent Handoffs and Workflows

# Agent Handoffs and Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/data-capture-sim.yml](.github/workflows/data-capture-sim.yml)
- [examples/data_capture_sim/agent.py](examples/data_capture_sim/agent.py)
- [examples/data_capture_sim/scenarios.yaml](examples/data_capture_sim/scenarios.yaml)
- [examples/healthcare/fake_database.py](examples/healthcare/fake_database.py)
- [examples/warm-transfer/README.md](examples/warm-transfer/README.md)
- [examples/warm-transfer/support_agent.py](examples/warm-transfer/support_agent.py)
- [examples/warm-transfer/twilio_connector_warm_transfer.py](examples/warm-transfer/twilio_connector_warm_transfer.py)
- [examples/warm-transfer/warm_transfer.py](examples/warm-transfer/warm_transfer.py)
- [livekit-agents/livekit/agents/beta/workflows/__init__.py](livekit-agents/livekit/agents/beta/workflows/__init__.py)
- [livekit-agents/livekit/agents/beta/workflows/address.py](livekit-agents/livekit/agents/beta/workflows/address.py)
- [livekit-agents/livekit/agents/beta/workflows/credit_card.py](livekit-agents/livekit/agents/beta/workflows/credit_card.py)
- [livekit-agents/livekit/agents/beta/workflows/dob.py](livekit-agents/livekit/agents/beta/workflows/dob.py)
- [livekit-agents/livekit/agents/beta/workflows/email_address.py](livekit-agents/livekit/agents/beta/workflows/email_address.py)
- [livekit-agents/livekit/agents/beta/workflows/name.py](livekit-agents/livekit/agents/beta/workflows/name.py)
- [livekit-agents/livekit/agents/beta/workflows/phone_number.py](livekit-agents/livekit/agents/beta/workflows/phone_number.py)
- [livekit-agents/livekit/agents/beta/workflows/task_group.py](livekit-agents/livekit/agents/beta/workflows/task_group.py)
- [livekit-agents/livekit/agents/beta/workflows/utils.py](livekit-agents/livekit/agents/beta/workflows/utils.py)
- [livekit-agents/livekit/agents/beta/workflows/warm_transfer.py](livekit-agents/livekit/agents/beta/workflows/warm_transfer.py)
- [livekit-agents/livekit/agents/llm/_provider_format/anthropic.py](livekit-agents/livekit/agents/llm/_provider_format/anthropic.py)
- [livekit-agents/livekit/agents/llm/_provider_format/aws.py](livekit-agents/livekit/agents/llm/_provider_format/aws.py)
- [livekit-agents/livekit/agents/llm/_provider_format/google.py](livekit-agents/livekit/agents/llm/_provider_format/google.py)
- [livekit-agents/livekit/agents/llm/_provider_format/utils.py](livekit-agents/livekit/agents/llm/_provider_format/utils.py)
- [livekit-agents/livekit/agents/utils/aio/debounce.py](livekit-agents/livekit/agents/utils/aio/debounce.py)
- [tests/test_chat_ctx.py](tests/test_chat_ctx.py)
- [tests/test_debounce.py](tests/test_debounce.py)
- [tests/test_dob.py](tests/test_dob.py)
- [tests/test_workflow_readback.py](tests/test_workflow_readback.py)

</details>



This page documents the agent handoff mechanism and workflow utilities in the LiveKit Agents framework. The system uses the `AgentTask` pattern to treat `Agent` instances as composable units of conversation. Handoffs are primarily triggered via function tool return values or explicit session updates, allowing for dynamic transitions between specialized agents while maintaining conversation state.

**Key concepts covered:**
- **AgentTask Pattern**: Using `Agent` instances as modular, reusable conversation handlers [livekit-agents/livekit/agents/voice/agent.py:50]().
- **Function Tool Handoffs**: Returning `Agent` instances from tools to trigger automatic transitions [livekit-agents/livekit/agents/beta/workflows/task_group.py:112-113]().
- **Workflow Utilities**: Beta utilities like `TaskGroup` for orchestrating multi-agent sequences [livekit-agents/livekit/agents/beta/workflows/task_group.py:46]() and specialized tasks for data collection.
- **Warm Transfer**: Facilitating human-in-the-loop handoffs via SIP [livekit-agents/livekit/agents/beta/workflows/warm_transfer.py:39]().
- **Provider Formatting**: How `ChatContext` items like `AgentHandoff` and `FunctionCall` are mapped to provider-specific formats (OpenAI, Google, Anthropic, AWS) [livekit-agents/livekit/agents/llm/_provider_format/google.py:23-28]().

## The AgentTask Pattern

The `AgentTask` pattern treats each `Agent` instance as a self-contained unit of conversational behavior. An agent encapsulates its own instructions, tools, and model configurations [livekit-agents/livekit/agents/voice/agent.py:39-61]().

### Agent as Composable Unit

**Natural Language to Code Entity Mapping**
- **Agent Instruction**: `_instructions` attribute in `Agent` [livekit-agents/livekit/agents/voice/agent.py:79]().
- **Handoff Logic**: Managed via `AgentActivity` which handles the lifecycle of an agent's turn and can be swapped during a session [livekit-agents/livekit/agents/voice/agent_activity.py:212-219]().
- **Transferable Pipeline**: `_STTPipeline` allows audio recognition to survive agent handoffs by swapping the consumer while keeping the generator alive [livekit-agents/livekit/agents/voice/audio_recognition.py:152-157]().

Title: "Agent as Composable Unit"
```mermaid
graph TB
    subgraph AgentEntity["Agent (Code Entity: Agent)"]
        Instructions["_instructions: str | Instructions"]
        Tools["_tools: list[Tool | Toolset]"]
        LLM["_llm: LLM | RealtimeModel"]
        STT["_stt: STT"]
        TTS["_tts: TTS"]
        ChatCtx["_chat_ctx: ChatContext"]
    end
    
    subgraph Execution["AgentActivity (agent_activity.py)"]
        Init["AgentActivity.__init__"]
        STTNode["_STTPipeline"]
        ToolExec["_ToolExecutor"]
        RunLoop["_main_atask"]
    end
    
    Instructions -.-> Init
    Tools -.-> ToolExec
    STT -.-> STTNode
    
    Init --> STTNode
    STTNode --> ToolExec
    ToolExec --> RunLoop
```

Each `AgentTask` instance is a self-contained unit of work. The `TaskGroup` or `AgentSession` manages these tasks by awaiting their completion and handling the returned results [livekit-agents/livekit/agents/beta/workflows/task_group.py:112-121]().

Sources: [livekit-agents/livekit/agents/voice/agent.py:39-126](), [livekit-agents/livekit/agents/beta/workflows/task_group.py:46-112](), [livekit-agents/livekit/agents/voice/agent_activity.py:212-219](), [livekit-agents/livekit/agents/voice/audio_recognition.py:152-187]().

## Beta Workflow Utilities

The framework includes beta utilities for common multi-agent patterns in `livekit.agents.beta.workflows`.

### TaskGroup Orchestration

The `TaskGroup` class orchestrates a sequence of `AgentTask` instances [livekit-agents/livekit/agents/beta/workflows/task_group.py:46]().
- **Sequential Execution**: Running tasks in a defined order by popping from a `task_stack` [livekit-agents/livekit/agents/beta/workflows/task_group.py:93-133]().
- **Regression**: Allowing the LLM to "go back" to a previous task via a dynamically injected `out_of_scope` tool [livekit-agents/livekit/agents/beta/workflows/task_group.py:105-108](). This tool uses `_OutOfScopeError` to signal a jump back in the stack [livekit-agents/livekit/agents/beta/workflows/task_group.py:41-44]().
- **Summarization**: Optionally summarizing the entire group's interaction into a single message in the parent context using `_summarize` internal method [livekit-agents/livekit/agents/beta/workflows/task_group.py:142-159]().

Title: "TaskGroup Regression Logic"
```mermaid
graph TD
    subgraph TaskGroupEntity["TaskGroup (task_group.py)"]
        Stack["task_stack: list[str]"]
        Factories["_registered_factories: OrderedDict"]
        Visited["_visited_tasks: set[str]"]
    end

    subgraph Tooling["Out of Scope Handling"]
        Tool["_build_out_of_scope_tool"]
        Error["_OutOfScopeError"]
    end

    Stack -- "pop(0)" --> Current["Execute AgentTask"]
    Current -- "Tool Call" --> Tool
    Tool -- "raise" --> Error
    Error -- "re-insert IDs" --> Stack
```

Sources: [livekit-agents/livekit/agents/beta/workflows/task_group.py:46-201]()

### Warm Transfer

The `WarmTransferTask` utility facilitates transferring a call to a human via SIP [livekit-agents/livekit/agents/beta/workflows/warm_transfer.py:39]().
- **SIP Integration**: Dials a human agent using `sip_call_to` and `sip_trunk_id` [livekit-agents/livekit/agents/beta/workflows/warm_transfer.py:129-137]().
- **Hold Music**: Plays background audio to the caller during the transfer using `BackgroundAudioPlayer` and `BuiltinAudioClip.HOLD_MUSIC` [livekit-agents/livekit/agents/beta/workflows/warm_transfer.py:152-158]().
- **Context Sharing**: Formats conversation history to brief the human agent [livekit-agents/livekit/agents/beta/workflows/warm_transfer.py:97-102]().
- **DTMF Support**: Sends digits (e.g., extensions) once the call is answered [livekit-agents/livekit/agents/beta/workflows/warm_transfer.py:77-80]().

Sources: [livekit-agents/livekit/agents/beta/workflows/warm_transfer.py:39-163]()

### Data Collection Tasks

The framework provides pre-built tasks for common data collection patterns. These tasks often use `ToolFlag.IGNORE_ON_ENTER` to prevent the LLM from calling the tool before the user has spoken [livekit-agents/livekit/agents/beta/workflows/email_address.py:84]().

| Task Class | Purpose | Key Implementation Details |
|------------|---------|----------------------------|
| `GetEmailTask` | Capture and validate email | Uses `EMAIL_REGEX` and `_build_confirm_tool` for validation [livekit-agents/livekit/agents/beta/workflows/email_address.py:81-138](). |
| `GetAddressTask` | Collect physical address | Captures `street_address`, `unit_number`, `locality`, and `country` [livekit-agents/livekit/agents/beta/workflows/address.py:86-100](). |
| `GetNameTask` | Collect user name | Captures first and last names via `update_name` tool [livekit-agents/livekit/agents/beta/workflows/name.py:73-87](). |
| `GetPhoneNumberTask` | Collect phone number | Validates digits via `update_phone_number` [livekit-agents/livekit/agents/beta/workflows/phone_number.py:76-90](). |
| `GetCreditCardTask` | Collect payment info | Captures number, expiry, and CVC [livekit-agents/livekit/agents/beta/workflows/credit_card.py:84-110](). |
| `GetDOBTask` | Collect date of birth | Captures day, month, and year via `update_dob` tool [livekit-agents/livekit/agents/beta/workflows/dob.py:73-87](). |

Sources: [livekit-agents/livekit/agents/beta/workflows/email_address.py:26-155](), [livekit-agents/livekit/agents/beta/workflows/address.py:25-168](), [livekit-agents/livekit/agents/beta/workflows/name.py:25-142](), [livekit-agents/livekit/agents/beta/workflows/phone_number.py:25-145](), [livekit-agents/livekit/agents/beta/workflows/credit_card.py:26-174](), [livekit-agents/livekit/agents/beta/workflows/dob.py:25-142]().

## Chat Context in Workflows

The `ChatContext` is the primary mechanism for passing state between agents in a workflow [livekit-agents/livekit/agents/llm/chat_context.py:307]().

### Context Summarization
In `TaskGroup`, when a task completes, its context is merged back into the parent context [livekit-agents/livekit/agents/beta/workflows/task_group.py:116-120](). If `summarize_chat_ctx` is enabled, the framework uses the LLM to condense the interaction into a single summary message using the `_summarize` internal method [livekit-agents/livekit/agents/beta/workflows/task_group.py:157]().

### Provider-Specific Formatting
Different LLM providers require different message structures for tools and system instructions. The `_provider_format` module handles these conversions:

- **Google (Gemini)**: Maps tool outputs to the `tool` role, which is then updated to `user` to satisfy Gemini's turn requirements [livekit-agents/livekit/agents/llm/_provider_format/google.py:47-98](). The `parse_tool_call_arguments` utility is used to safely extract arguments from `FunctionCall` objects, handling cases where arguments might be malformed or not canonicalized [livekit-agents/livekit/agents/llm/_provider_format/utils.py:13-46]().
- **Anthropic (Claude)**: Groups tool calls and results, ensuring the message list starts with a `user` role [livekit-agents/livekit/agents/llm/_provider_format/anthropic.py:49-103]().
- **AWS (Bedrock)**: Maps `FunctionCall` to `toolUse` and `FunctionCallOutput` to `toolResult` [livekit-agents/livekit/agents/llm/_provider_format/aws.py:66-89]().

### Instruction Rendering
`Instructions` objects support modality-specific additions (audio vs text) and template rendering [livekit-agents/livekit/agents/llm/chat_context.py:39-58]().
- **Modality Support**: `render(modality="audio")` appends audio-specific instructions [livekit-agents/livekit/agents/llm/chat_context.py:72-90]().
- **Template Resolution**: `resolve_template` allows substituting values into instructions while preserving modality variants [livekit-agents/livekit/agents/llm/chat_context.py:98-129]().
- **Mid-Conversation Instructions**: The `convert_mid_conversation_instructions` utility ensures that system messages appearing mid-conversation are correctly transformed into user messages (or another specified role) to maintain conversational flow for providers that don't support mid-conversation system messages [livekit-agents/livekit/agents/llm/_provider_format/utils.py:49-92]().

Title: "Context Transformation Flow"
```mermaid
graph LR
    subgraph InternalSpace["LiveKit Internal Space"]
        CC["ChatContext (chat_context.py)"]
        Instr["Instructions (chat_context.py)"]
        ConvertMidInstr["convert_mid_conversation_instructions (utils.py)"]
    end

    subgraph ProviderSpace["LLM Provider Space (llm/_provider_format/)"]
        Google["google.py (to_chat_ctx)"]
        Anthropic["anthropic.py (to_chat_ctx)"]
        AWS["aws.py (to_chat_ctx)"]
    end

    CC -- "pre-process" --> ConvertMidInstr
    ConvertMidInstr -- "to_provider_format('google')" --> Google
    ConvertMidInstr -- "to_provider_format('anthropic')" --> Anthropic
    ConvertMidInstr -- "to_provider_format('aws')" --> AWS
```

Sources: [livekit-agents/livekit/agents/beta/workflows/task_group.py:142-159](), [livekit-agents/livekit/agents/llm/chat_context.py:38-150](), [livekit-agents/livekit/agents/llm/_provider_format/google.py:23-104](), [livekit-agents/livekit/agents/llm/_provider_format/anthropic.py:22-110](), [livekit-agents/livekit/agents/llm/_provider_format/aws.py:28-99](), [livekit-agents/livekit/agents/llm/_provider_format/utils.py:13-92]().

## Monitoring and Results

The `RunResult` class provides a chronological view of events during an agent's run, which is critical for verifying handoffs [livekit-agents/livekit/agents/voice/run_result.py:138]().

### Event Tracking
The `RunResult` tracks various events including [livekit-agents/livekit/agents/voice/run_result.py:137-138]():
- `ChatMessageEvent`: LLM text outputs.
- `FunctionCallEvent`: When tools are invoked.
- `AgentHandoffEvent`: Explicitly captures when a session transitions from an `old_agent` to a `new_agent`.

### Playout Synchronization
Developers can use `RunContext.wait_for_playout()` to block until the assistant has finished speaking before proceeding with the next step in a workflow [livekit-agents/livekit/agents/voice/events.py:99-106](). This ensures that a tool's logic (like starting a SIP transfer) doesn't race with the agent's current speech.

Sources: [livekit-agents/livekit/agents/voice/run_result.py:137-138](), [livekit-agents/livekit/agents/voice/events.py:99-106]().

---

# Page: Chat Context Management

# Chat Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/__init__.py](livekit-agents/livekit/agents/__init__.py)
- [livekit-agents/livekit/agents/beta/workflows/task_group.py](livekit-agents/livekit/agents/beta/workflows/task_group.py)
- [livekit-agents/livekit/agents/llm/__init__.py](livekit-agents/livekit/agents/llm/__init__.py)
- [livekit-agents/livekit/agents/llm/_provider_format/anthropic.py](livekit-agents/livekit/agents/llm/_provider_format/anthropic.py)
- [livekit-agents/livekit/agents/llm/_provider_format/aws.py](livekit-agents/livekit/agents/llm/_provider_format/aws.py)
- [livekit-agents/livekit/agents/llm/_provider_format/google.py](livekit-agents/livekit/agents/llm/_provider_format/google.py)
- [livekit-agents/livekit/agents/llm/_provider_format/utils.py](livekit-agents/livekit/agents/llm/_provider_format/utils.py)
- [livekit-agents/livekit/agents/llm/chat_context.py](livekit-agents/livekit/agents/llm/chat_context.py)
- [livekit-agents/livekit/agents/llm/remote_chat_context.py](livekit-agents/livekit/agents/llm/remote_chat_context.py)
- [livekit-agents/livekit/agents/voice/__init__.py](livekit-agents/livekit/agents/voice/__init__.py)
- [livekit-agents/livekit/agents/voice/agent.py](livekit-agents/livekit/agents/voice/agent.py)
- [livekit-agents/livekit/agents/voice/agent_activity.py](livekit-agents/livekit/agents/voice/agent_activity.py)
- [livekit-agents/livekit/agents/voice/agent_session.py](livekit-agents/livekit/agents/voice/agent_session.py)
- [livekit-agents/livekit/agents/voice/events.py](livekit-agents/livekit/agents/voice/events.py)
- [livekit-agents/livekit/agents/voice/generation.py](livekit-agents/livekit/agents/voice/generation.py)
- [livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/inference_realtime_model.py](livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/realtime/inference_realtime_model.py)
- [tests/test_chat_ctx.py](tests/test_chat_ctx.py)
- [tests/test_openai_realtime_chat_ctx.py](tests/test_openai_realtime_chat_ctx.py)
- [tests/test_realtime/test_openai_inference_realtime_model.py](tests/test_realtime/test_openai_inference_realtime_model.py)
- [tests/test_realtime/test_openai_realtime_model.py](tests/test_realtime/test_openai_realtime_model.py)

</details>





## Purpose and Scope

This document provides a deep dive into the `ChatContext` system, which maintains the complete conversation history between users and agents. `ChatContext` is the central data structure that stores all messages, function calls, tool outputs, agent handoffs, and configuration changes in a time-ordered fashion. It serves as the primary input for LLM inference and is updated continuously as the conversation progresses through various stages of the voice processing pipeline.

For information about how agents are configured and initialized, see [Agent Class and Instructions](3.1). For details on tool execution mechanics, see [Function Tools](3.2). For session-level orchestration, see [AgentSession and AgentActivity](2.2).

Sources: [livekit-agents/livekit/agents/llm/chat_context.py:38-150]()

---

## ChatContext Data Model

The `ChatContext` contains a time-ordered list of `ChatItem` objects. Each item has a `type` field that determines its structure and role in the conversation.

### Item Types

```mermaid
classDiagram
    class ChatContext {
        +list~ChatItem~ items
        +add_message()
        +insert()
        +copy()
        +truncate()
        +merge()
        +to_provider_format()
    }
    
    class ChatItem {
        <<discriminated union>>
        +string id
        +string type
        +float created_at
    }
    
    class ChatMessage {
        +type = "message"
        +ChatRole role
        +list~ChatContent~ content
        +bool interrupted
    }
    
    class FunctionCall {
        +type = "function_call"
        +string call_id
        +string name
        +string arguments
        +dict extra
    }
    
    class FunctionCallOutput {
        +type = "function_call_output"
        +string call_id
        +string name
        +string output
        +bool is_error
    }
    
    class AgentHandoff {
        +type = "agent_handoff"
        +string old_agent_id
        +string new_agent_id
    }
    
    class AgentConfigUpdate {
        +type = "agent_config_update"
        +Instructions instructions
        +list~string~ tools_added
        +list~string~ tools_removed
    }
    
    ChatContext --> "0..*" ChatItem
    ChatItem <|-- ChatMessage
    ChatItem <|-- FunctionCall
    ChatItem <|-- FunctionCallOutput
    ChatItem <|-- AgentHandoff
    ChatItem <|-- AgentConfigUpdate
    
    ChatMessage --> "1..*" ChatContent
    
    class ChatContent {
        <<union>>
    }
    ChatContent <|-- string
    ChatContent <|-- ImageContent
    ChatContent <|-- Instructions
    ChatContent <|-- AudioContent
```
**Title: ChatContext Data Model**

Sources: [livekit-agents/livekit/agents/llm/chat_context.py:220-345](), [livekit-agents/livekit/agents/llm/chat_context.py:684-754]()

### ChatMessage Structure

`ChatMessage` items represent user or assistant utterances. They support multimodal content including text, images, and modality-aware instructions.

| Field | Type | Description |
|-------|------|-------------|
| `role` | `ChatRole` | One of: `"developer"`, `"system"`, `"user"`, `"assistant"`. [livekit-agents/livekit/agents/llm/chat_context.py:266-269]() |
| `content` | `list[ChatContent]` | Text strings, `ImageContent`, or `Instructions`. [livekit-agents/livekit/agents/llm/chat_context.py:270-271]() |
| `interrupted` | `bool` | Whether this message was interrupted mid-utterance by the user. [livekit-agents/livekit/agents/llm/chat_context.py:272-273]() |
| `transcript_confidence` | `float` | Confidence score for STT transcriptions. [livekit-agents/livekit/agents/llm/chat_context.py:276-277]()

Sources: [livekit-agents/livekit/agents/llm/chat_context.py:266-289]()

### FunctionCall and FunctionCallOutput

Function calls represent tool invocations initiated by the LLM. `FunctionCallOutput` stores the result of that execution.

```mermaid
sequenceDiagram
    participant LLM as "llm.LLM"
    participant ChatContext as "llm.ChatContext"
    participant Tool as "llm.FunctionTool"
    
    LLM->>ChatContext: Insert FunctionCall(call_id="fnc_123", name="get_weather")
    ChatContext->>Tool: Execute tool via perform_tool_executions()
    Tool-->>ChatContext: Return ToolExecutionOutput
    ChatContext->>ChatContext: Insert FunctionCallOutput(call_id="fnc_123", output="75°F")
    ChatContext->>LLM: Send updated context for next turn
```
**Title: Tool Interaction Sequence**

Sources: [livekit-agents/livekit/agents/llm/chat_context.py:294-318](), [livekit-agents/livekit/agents/llm/__init__.py:45](), [livekit-agents/livekit/agents/llm/__init__.py:46]()

### AgentHandoff and AgentConfigUpdate

These special item types track state transitions in complex workflows:

- **AgentHandoff**: Records when control passes from one agent to another (e.g., from a support agent to a billing agent). [livekit-agents/livekit/agents/llm/chat_context.py:320-327]()
- **AgentConfigUpdate**: Records when instructions or tools are modified during the conversation, ensuring the LLM is aware of its updated capabilities. [livekit-agents/livekit/agents/llm/chat_context.py:330-345]()

Sources: [livekit-agents/livekit/agents/llm/chat_context.py:320-345]()

---

## ChatContext Operations

### Adding and Inserting Messages

The `ChatContext` provides methods to build conversation history. While `add_message` appends to the end, `insert` maintains temporal order using `created_at` timestamps. [livekit-agents/livekit/agents/llm/chat_context.py:368-409]()

```python
# Add a multimodal message
ctx.add_message(
    role="user",
    content=[
        "What do you see in this image?",
        ImageContent(image=video_frame)
    ]
)

# Batch insert items (auto-sorted by timestamp)
ctx.insert([fnc_call, fnc_output])
```

Sources: [livekit-agents/livekit/agents/llm/chat_context.py:368-409]()

### Filtering and Truncation

To manage context window limits, `ChatContext` supports filtering and structural truncation.

| Parameter | Effect |
|-----------|--------|
| `exclude_function_call` | Removes `FunctionCall` and `FunctionCallOutput` pairs. [livekit-agents/livekit/agents/llm/chat_context.py:421]() |
| `exclude_instructions` | Removes system/developer messages. [livekit-agents/livekit/agents/llm/chat_context.py:422]() |
| `exclude_handoff` | Removes `AgentHandoff` items. [livekit-agents/livekit/agents/llm/chat_context.py:425]() |

The `truncate(max_items)` method ensures the resulting context is valid by:
1. Keeping the last N items. [livekit-agents/livekit/agents/llm/chat_context.py:489]()
2. Removing orphaned tool outputs at the start. [livekit-agents/livekit/agents/llm/chat_context.py:494-500]()
3. Re-inserting the initial system instructions if they were truncated. [livekit-agents/livekit/agents/llm/chat_context.py:503-509]()

Sources: [livekit-agents/livekit/agents/llm/chat_context.py:417-513]()

---

## Provider Format Conversion

`ChatContext` serves as a provider-agnostic representation. The `to_provider_format()` method converts it into the specific schemas required by various AI backends. [livekit-agents/livekit/agents/llm/chat_context.py:549-665]()

```mermaid
flowchart TB
    ChatContext["llm.ChatContext\n(internal items)"]
    
    ChatContext --> Provider{to_provider_format}
    
    Provider -->|"format='openai'"| OpenAI["_provider_format.openai.to_chat_ctx\n(list[dict])"]
    Provider -->|"format='anthropic'"| Anthropic["_provider_format.anthropic.to_chat_ctx\n(list[dict])"]
    Provider -->|"format='google'"| Google["_provider_format.google.to_chat_ctx\n(list[dict])"]
    Provider -->|"format='aws'"| AWS["_provider_format.aws.to_chat_ctx\n(list[dict])"]
    Provider -->|"format='mistralai'"| MistralAI["_provider_format.mistralai.to_chat_ctx\n(list[dict])"]
    
    OpenAI -.-> OpenAI_Utils["_provider_format.utils.group_tool_calls()"]
```
**Title: Provider Format Mapping**

Sources: [livekit-agents/livekit/agents/llm/chat_context.py:549-665](), [livekit-agents/livekit/agents/llm/_provider_format/anthropic.py:18-103](), [livekit-agents/livekit/agents/llm/_provider_format/utils.py:53-108]()

### Implementation Details

- **OpenAI**: Groups tool calls within assistant messages using `group_tool_calls` and handles multimodal `ImageContent` via base64 encoding. [tests/test_realtime/test_openai_realtime_model.py:10-11](), [livekit-agents/livekit/agents/llm/_provider_format/utils.py:53-108]()
- **Anthropic**: Separates system messages into a dedicated field and ensures conversations start with a "user" message. [livekit-agents/livekit/agents/llm/_provider_format/anthropic.py:26-103]()
- **Google**: Maps items to Gemini `parts`. Supports thought signatures for multi-turn reasoning and converts `tool` roles to `user` roles as required by the API. [livekit-agents/livekit/agents/llm/_provider_format/google.py:19-100]()
- **AWS Bedrock**: Converts items to Bedrock `message` structures with `toolUse` and `toolResult` blocks. [livekit-agents/livekit/agents/llm/_provider_format/aws.py:18-84]()
- **MistralAI**: Repositions mid-conversation system messages (e.g., per-turn instructions) into the user message content, wrapped in `<instructions>` tags. [tests/test_chat_ctx.py:154-163]()

Sources: [livekit-agents/livekit/agents/llm/_provider_format/google.py:19-100](), [livekit-agents/livekit/agents/llm/_provider_format/aws.py:18-84](), [tests/test_chat_ctx.py:154-163]()

---

## RemoteChatContext and RemoteSession

For distributed architectures, the `livekit-agents` framework uses the `remote_session` module to synchronize context across network boundaries.

- **SessionTransport**: Abstract base class for sending `agent_pb.AgentSessionMessage` packets. [livekit-agents/livekit/agents/voice/remote_session.py:91-91]()
- **RoomSessionTransport**: Uses LiveKit Byte Streams (`TOPIC_SESSION_MESSAGES`) to transmit session data between agents in a room. [livekit-agents/livekit/agents/voice/remote_session.py:91-91]()
- **SessionHost**: Coordinates the interaction between the `AgentSession` and the remote transport, ensuring that events like `conversation_item_added` are propagated. [livekit-agents/livekit/agents/voice/remote_session.py:91-91]()

### Distributed Session Flow

```mermaid
sequenceDiagram
    participant AgentA as "AgentSession (Host)"
    participant Transport as "RoomSessionTransport"
    participant AgentB as "AgentSession (Remote)"
    
    AgentA->>AgentA: add_message(user, "Hello")
    AgentA->>Transport: Send ConversationItemAdded (Protobuf)
    Transport->>AgentB: Receive Protobuf message
    AgentB->>AgentB: Update local ChatContext
```
**Title: Distributed Session Synchronization**

Sources: [livekit-agents/livekit/agents/llm/remote_chat_context.py:1-20]()

---

## Modality-Specific Instructions

The `Instructions` class allows developers to define different prompts for voice vs. text interactions within the same agent. It preserves both variants so it can adapt to the user's input modality dynamically. [livekit-agents/livekit/agents/llm/chat_context.py:39-150]()

- **Rendering**: The `render(modality="audio")` method appends the modality-specific addition to the common text. [livekit-agents/livekit/agents/llm/chat_context.py:72-96]()
- **Template Resolution**: `resolve_template` allows for dynamic filling of modality-aware instructions. [livekit-agents/livekit/agents/llm/chat_context.py:98-130]()

Sources: [livekit-agents/livekit/agents/llm/chat_context.py:39-150]()

---

## Context Manipulation in Pipeline

During the voice pipeline execution, the framework performs several automated manipulations on the `ChatContext`:

1.  **Running Tool Injection**: Before LLM inference, `_inject_running_tool_calls` adds placeholders for tools currently in progress so the model doesn't re-issue the same call. This is done by adding a `FunctionCall` and `FunctionCallOutput` pair with a special `_RUNNING_PLACEHOLDER_KEY` in its `extra` field. [livekit-agents/livekit/agents/voice/generation.py:73-107]()
2.  **Assistant Markup Stripping**: If expressive TTS is disabled, `_strip_assistant_markup` removes XML tags from previous assistant turns to prevent the LLM from hallucinating markup that the TTS won't handle. [livekit-agents/livekit/agents/voice/generation.py:109-131]()
3.  **Placeholder Cleanup**: After inference, `_strip_running_tool_calls` removes the temporary placeholders injected in step 1. [livekit-agents/livekit/agents/voice/generation.py:133-147]()

Sources: [livekit-agents/livekit/agents/voice/generation.py:73-107](), [livekit-agents/livekit/agents/voice/generation.py:109-131](), [livekit-agents/livekit/agents/voice/generation.py:133-147]()

---

# Page: Testing and Evaluation

# Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/workflows/auto-assign.yml](.github/workflows/auto-assign.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/download-stats.yml](.github/workflows/download-stats.yml)
- [.github/workflows/evals.yml](.github/workflows/evals.yml)
- [.github/workflows/publish-docs.yml](.github/workflows/publish-docs.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test-realtime.yml](.github/workflows/test-realtime.yml)
- [.github/workflows/test-stt.yml](.github/workflows/test-stt.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [livekit-agents/livekit/agents/evals/evaluation.py](livekit-agents/livekit/agents/evals/evaluation.py)
- [livekit-agents/livekit/agents/evals/judge.py](livekit-agents/livekit/agents/evals/judge.py)
- [livekit-agents/livekit/agents/observability.py](livekit-agents/livekit/agents/observability.py)
- [livekit-agents/livekit/agents/voice/run_result.py](livekit-agents/livekit/agents/voice/run_result.py)
- [livekit-plugins/livekit-plugins-langchain/livekit/plugins/langchain/langgraph.py](livekit-plugins/livekit-plugins-langchain/livekit/plugins/langchain/langgraph.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/lk_server.py](tests/lk_server.py)
- [tests/test_evals.py](tests/test_evals.py)
- [tests/test_judge.py](tests/test_judge.py)
- [tests/test_langgraph.py](tests/test_langgraph.py)
- [tests/test_room.py](tests/test_room.py)
- [tests/test_workflows.py](tests/test_workflows.py)
- [tests/utils/__init__.py](tests/utils/__init__.py)
- [tests/utils/audio_test.py](tests/utils/audio_test.py)
- [tests/utils/livekit_test.py](tests/utils/livekit_test.py)

</details>



## Purpose and Scope

This page documents the testing and evaluation infrastructure for the LiveKit Agents framework. It covers the test architecture, assertion helpers for agent runs, evaluation frameworks (including LLM-based judges), fault injection mechanisms, and CI/CD workflows used to ensure reliability across the core framework and its 60+ plugins.

---

## Testing Infrastructure Overview

The LiveKit Agents framework employs a multi-layered testing strategy spanning unit tests, integration tests, and behavioral evaluation tests. All tests are orchestrated through GitHub Actions and executed in isolated environments managed by `uv` [[.github/workflows/tests.yml:48-59]](). The repository utilizes a monorepo structure where plugins are developed and tested alongside the core library [[uv.lock:13-97]]().

### Test Categories

| Test Type | Location | Purpose | Execution Context |
|-----------|----------|---------|-------------------|
| **Unit Tests** | `tests/` | Fast, isolated component testing | `pytest` [[.github/workflows/tests.yml:64-68]]() |
| **Integration Tests** | `tests/` | End-to-end provider API testing with fault injection | Plugin-specific matrix [[.github/workflows/tests.yml:95-159]]() |
| **Evaluation Tests** | `tests/test_evals.py` | Validating agent logic and conversational flow | `AgentSession` & `RunResult` [[.github/workflows/tests.yml:69-94]]() |
| **Realtime Tests** | `tests/test_realtime/` | Bidirectional streaming model verification | Dedicated workflow [[.github/workflows/test-realtime.yml:1-56]]() |
| **Blockguard Tests** | `livekit-plugins/livekit-blockguard` | Event-loop watchdog verification | Multi-OS matrix [[.github/workflows/tests.yml:21-43]]() |

Sources: [[.github/workflows/tests.yml:21-43]](), [[.github/workflows/tests.yml:44-68]](), [[.github/workflows/tests.yml:69-94]](), [[pyproject.toml:170-179]](), [[uv.lock:13-97]]()

---

## Agent Run Assertions (`RunResult`)

The framework provides a sophisticated assertion system for testing conversational agents. The `RunResult` class captures all events generated during an agent's "turn" and provides a fluent interface for verification.

### Data Flow: Capturing Run Events

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserInput["'What is the weather?'"]
    end

    subgraph "Code_Entity_Space"
        Session["livekit.agents.voice.AgentSession"] -- "calls" --> Agent["livekit.agents.voice.Agent"]
        Agent -- "triggers" --> Func["livekit.agents.llm.FunctionTool"]
        Agent -- "generates" --> Msg["livekit.agents.llm.ChatMessage"]
    end

    subgraph "Evaluation_Space"
        RunResult["livekit.agents.voice.RunResult"]
        RunAssert["livekit.agents.voice.RunAssert"]
        
        Session -- "populates" --> RunResult
        RunResult -- "provides" --> RunAssert
        
        RunAssert -- "verifies" --> ChatEv["livekit.agents.voice.ChatMessageEvent"]
        RunAssert -- "verifies" --> FuncEv["livekit.agents.voice.FunctionCallEvent"]
        RunAssert -- "verifies" --> HandoffEv["livekit.agents.voice.AgentHandoffEvent"]
    end

    UserInput --> Session
```
Sources: [[livekit-agents/livekit/agents/voice/run_result.py:70-95]]()

### Key Classes and Methods

- **`RunResult`**: A container for events recorded during an agent execution. It tracks `SpeechHandle` and `asyncio.Future` objects via `_watch_handle` to determine when a run is complete [[livekit-agents/livekit/agents/voice/run_result.py:107-108]](), [[livekit-agents/livekit/agents/voice/run_result.py:218-228]]().
- **`RunAssert`**: Accessed via `RunResult.expect`, it provides methods to validate the sequence of events. It supports verbose logging of the event stream if `LIVEKIT_EVALS_VERBOSE` is set [[livekit-agents/livekit/agents/voice/run_result.py:142-161]]().
- **Event Capture**: `RunResult` listens to `_item_added` callbacks on handles to record `llm.ChatItem` events, including `ChatMessageEvent`, `FunctionCallEvent`, and `FunctionCallOutputEvent` [[livekit-agents/livekit/agents/voice/run_result.py:202-217]]().
- **Handoff Tracking**: Captures `AgentHandoffEvent` when an agent transfers control to another agent via an `AgentTask` [[livekit-agents/livekit/agents/voice/run_result.py:88-92]](), [[livekit-agents/livekit/agents/voice/run_result.py:192-200]]().
- **Structured Output**: Supports `output_type` for validating structured LLM responses with built-in retry logic via `RunOutputOptions` [[livekit-agents/livekit/agents/voice/run_result.py:45-64]](), [[livekit-agents/livekit/agents/voice/run_result.py:116-120]]().

### Example: RunResult Lifecycle
1. User input is provided to the session.
2. `RunResult` is initialized with `user_input` [[livekit-agents/livekit/agents/voice/run_result.py:101-102]]().
3. As the agent processes, it inserts events into `_recorded_items` sorted by `created_at` [[livekit-agents/livekit/agents/voice/run_result.py:199-216]]().
4. Once all watched handles (speech tasks) are done, `_mark_done_if_needed` is called to set the final result [[livekit-agents/livekit/agents/voice/run_result.py:227-228]]().

Sources: [[livekit-agents/livekit/agents/voice/run_result.py:39-230]]()

---

## Evaluation Framework (Evals)

The evaluation framework moves beyond simple assertions to verify semantic intent and performance using LLM-based judges.

### Judge and Evaluator Protocols

- **`JudgmentResult`**: Represents the outcome of an LLM evaluation, typically containing a verdict (`pass`, `fail`, `maybe`) and reasoning [[livekit-agents/livekit/agents/evals/judge.py:34-57]]().
- **`Evaluator` Protocol**: Defines the standard interface for evaluation logic, producing a `JudgmentResult` [[livekit-agents/livekit/agents/evals/evaluation.py:17-31]]().
- **`JudgeGroup`**: Allows grouping multiple evaluators together for a single run. It can automatically tag the session with judgment results when called within a job context [[livekit-agents/livekit/agents/evals/evaluation.py:78-202]]().
- **`Judge` Base Class**: Provides a base for custom evaluation judges, allowing deterministic or programmatic checks that don't require an LLM [[livekit-agents/livekit/agents/evals/judge.py:166-187]]().
- **`_evaluate_with_llm`**: A helper function that runs LLM evaluation using function calling to reliably extract the verdict and reasoning from the LLM's response [[livekit-agents/livekit/agents/evals/judge.py:116-163]]().
- **`_judge_chat_kwargs`**: Ensures that LLM calls for judging use the "low" inference class to avoid competing with live traffic, especially when using the LiveKit Inference Gateway [[livekit-agents/livekit/agents/evals/judge.py:16-32]]().

### Automated Evaluation Workflows
The repository includes dedicated workflows for running evaluations on example agents like `frontdesk` and `drive_thru` [[.github/workflows/evals.yml:22-26]](). These tests use `pytest` to trigger behavioral tests against the agents [[.github/workflows/evals.yml:83]](). The `evaluation` job in CI runs specifically with the `--evals` marker [[.github/workflows/tests.yml:93]]().

Sources: [[.github/workflows/evals.yml:1-83]](), [[livekit-agents/livekit/agents/voice/run_result.py:142-161]](), [[.github/workflows/tests.yml:69-94]](), [[livekit-agents/livekit/agents/evals/judge.py:1-50]](), [[livekit-agents/livekit/agents/evals/evaluation.py:17-31]](), [[livekit-agents/livekit/agents/evals/evaluation.py:78-202]](), [[livekit-agents/livekit/agents/evals/judge.py:116-163]](), [[livekit-agents/livekit/agents/evals/judge.py:16-32]]()

---

## Fault Injection and Reliability

The framework includes mechanisms to handle and test for failures in external dependencies using `Toxiproxy` and fallback adapters.

### Fault Injection with Toxiproxy

```mermaid
graph TB
    subgraph "Test_Environment"
        Runner["pytest"]
        Toxiproxy["tests.toxic_proxy.Toxiproxy"]
    end

    subgraph "Fault_Injection"
        Toxic["tests.toxic_proxy.Proxy"]
    end

    subgraph "Provider_APIs"
        DeepgramAPI["api.deepgram.com"]
        CartesiaAPI["api.cartesia.ai"]
    end

    Runner -- "Configures" --> Toxiproxy
    Toxiproxy -- "Proxies" --> DeepgramAPI
    Toxiproxy -- "Proxies" --> CartesiaAPI
    Toxiproxy -. "Injects" .-> Toxic
```
Sources: [[tests/toxic_proxy.py:1-100]]()

The `Toxiproxy` utility is used to simulate network conditions like high latency or connection resets. This is critical for testing the framework's fallback implementations. Integration tests for TTS and STT utilize these proxies to ensure robust error handling under adverse conditions [[.github/workflows/tests.yml:122-159]](). For example, STT tests may create a proxy for Deepgram's API to test transcription resilience.

### Fallback Adapters
The framework implements fallback patterns for STT and TTS components to ensure high availability.
- **`FallbackAdapter`**: Manages multiple provider instances, switching to the next provider upon API failures or connection errors.
- **Availability Monitoring**: Emits events when a provider's availability status changes, allowing the agent to react to upstream outages.

Sources: [[.github/workflows/tests.yml:122-159]](), [[pyproject.toml:171-176]]()

---

## Utilities for Unit Testing

### Fake Components and Mocking
To avoid hitting real APIs during unit tests, the codebase includes "Fake" implementations:
- **`FakeTTS`**: Simulates TTS synthesis for testing pipeline logic without external network calls.
- **`SpeechHandle` Mocking**: Used to test interruption logic and playout waiting without real audio devices.
- **`AudioRecognition` Mocking**: The `_make_full_recognition_for_eou` and `_make_chat_ctx_stub` functions in `tests/test_audio_recognition_turn_detection.py` provide mocked `AudioRecognition` and `ChatContext` instances for testing turn detection logic in isolation [[tests/test_audio_recognition_turn_detection.py:52-119]](), [[tests/test_audio_recognition_turn_detection.py:130-137]]().
- **`AudioRecognition` `_aclose` Testing**: `tests/test_audio_recognition_aclose.py` specifically tests the graceful shutdown of `AudioRecognition` tasks, ensuring that `CancelledError` exceptions do not prevent subsequent cleanup operations [[tests/test_audio_recognition_aclose.py:12-184]]().
- **False Interruption Resume Testing**: `tests/test_false_interruption_resume.py` tests the logic for resuming agent speech after a false interruption, ensuring that the resume timer does not race the end-of-turn decision [[tests/test_false_interruption_resume.py:1-191]]().

### Audio Validation
Tests often verify synthesized audio from TTS providers by transcribing the output and calculating the Word Error Rate (WER). A `WER_THRESHOLD` of 0.2 is typically used for pass/fail criteria in integration tests.

### CI/CD Pipeline Configuration

The framework uses several GitHub Action workflows to maintain code quality across the monorepo.

1. **Static Analysis (CI)**: Runs `ruff` for linting/formatting and type checking using `scripts/check_types.py` across Python 3.10 and 3.13 [[.github/workflows/ci.yml:14-79]]().
2. **Unit Tests**: Executes the core test suite using `uv sync --all-extras` to ensure all plugin dependencies are satisfied [[.github/workflows/tests.yml:44-68]](). The `makefile` defines a `unit-tests` target that runs `pytest --unit --audio_eot` [[pyproject.toml:177-178]]().
3. **Plugin Matrix**: Iterates through key plugins (Cartesia, Deepgram, ElevenLabs, Groq, OpenAI, Inworld) to run provider-specific integration tests using real API keys stored in secrets [[.github/workflows/tests.yml:95-159]]().
4. **Artifact Collection**: Aggregates "LiveKit dumps" from failed tests into a single tarball for debugging [[.github/workflows/tests.yml:169-200]]().
5. **Watchdog Verification**: The `blockguard-tests` job ensures the event-loop watchdog functions correctly across Linux, macOS, and Windows [[.github/workflows/tests.yml:21-43]]().
6. **Documentation Publishing**: The `publish-docs.yml` workflow builds HTML and Markdown documentation and uploads it to S3, then invalidates CloudFront cache [[.github/workflows/publish-docs.yml:1-57]]().
7. **Package Publishing**: The `publish.yml` workflow handles version bumping, creating release PRs, discovering packages, tagging releases, building distribution packages, and publishing to PyPI [[.github/workflows/publish.yml:1-201]](). This workflow uses `uv build` for most packages and `cibuildwheel` for `livekit-durable` and `livekit-blockguard` to create platform-specific wheels [[.github/workflows/build.yml:48-49]](), [[.github/workflows/build.yml:88-93]](), [[.github/workflows/build.yml:131-136]]().

Sources: [[.github/workflows/ci.yml:1-79]](), [[.github/workflows/tests.yml:1-200]](), [[tests/test_audio_recognition_turn_detection.py:52-119]](), [[tests/test_audio_recognition_turn_detection.py:130-137]](), [[tests/test_audio_recognition_aclose.py:12-184]](), [[tests/test_false_interruption_resume.py:1-191]](), [[pyproject.toml:177-178]](), [[.github/workflows/publish-docs.yml:1-57]](), [[.github/workflows/publish.yml:1-201]](), [[.github/workflows/build.yml:48-49]](), [[.github/workflows/build.yml:88-93]](), [[.github/workflows/build.yml:131-136]]()

---

# Page: Remote Sessions and Distributed Agents

# Remote Sessions and Distributed Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/_proto.py](livekit-agents/livekit/agents/_proto.py)
- [livekit-agents/livekit/agents/voice/remote_session.py](livekit-agents/livekit/agents/voice/remote_session.py)
- [makefile](makefile)
- [tests/test_chat_item_proto_coverage.py](tests/test_chat_item_proto_coverage.py)
- [tests/test_remote_session.py](tests/test_remote_session.py)
- [tests/test_session_host.py](tests/test_session_host.py)

</details>



The `remote_session` module enables distributed agent architectures by providing abstractions for communication across different rooms, processes, or network boundaries. This is achieved through the `SessionHost` and `SessionTransport` interfaces, which decouple the core agent logic from the underlying communication medium. This module is essential for scenarios where an agent's orchestration logic (the "Coordinator") resides in a different environment than its execution runtime (the "Worker").

## Session Host and Transport Abstractions

The remote session architecture is built on two primary components: the `SessionHost`, which manages the lifecycle of sessions, and the `SessionTransport`, which handles the actual data flow.

### SessionTransport
The `SessionTransport` is an abstract base class defined in `livekit.agents.voice.remote_session` [livekit-agents/livekit/agents/voice/remote_session.py:79-90]() defining the interface for bidirectional message exchange. It requires implementations for:
- `start()`: Initializing the connection [livekit-agents/livekit/agents/voice/remote_session.py:81]().
- `send_message()`: Dispatching an `agent_pb.AgentSessionMessage` [livekit-agents/livekit/agents/voice/remote_session.py:83]().
- `close()`: Gracefully shutting down the transport [livekit-agents/livekit/agents/voice/remote_session.py:85]().
- `__aiter__` and `__anext__`: Asynchronous iteration over incoming messages [livekit-agents/livekit/agents/voice/remote_session.py:87-89]().

### RoomSessionTransport
The `RoomSessionTransport` [livekit-agents/livekit/agents/voice/remote_session.py:92-190]() is the primary implementation for cross-room communication. It utilizes LiveKit's reliable byte streams to send serialized protocol buffer messages between participants.
- It registers a byte stream handler for the topic `lk.agent.session` (defined as `TOPIC_SESSION_MESSAGES`) [livekit-agents/livekit/agents/voice/remote_session.py:59-119]().
- It uses `rtc.LocalParticipant.stream_bytes` to publish data [livekit-agents/livekit/agents/voice/remote_session.py:160-165]().
- It supports targeting a specific `remote_identity` or broadcasting to all participants in the room [livekit-agents/livekit/agents/voice/remote_session.py:93-111]().

Title: "Distributed Agent Communication Flow"
```mermaid
graph TD
    subgraph "Coordinator_Process" ["Coordinator Process"]
        A["AgentSession (Coordinator)"] -- "Uses" --> T1["RoomSessionTransport"]
    end

    subgraph "LiveKit_Cloud" ["LiveKit Cloud / Server"]
        T1 -- "ByteStream (TOPIC_SESSION_MESSAGES)" --> T2
    end

    subgraph "Worker_Process" ["Worker Process"]
        H["SessionHost"] -- "Manages" --> B["AgentSession (Worker)"]
        T2["RoomSessionTransport"] -- "Attached to" --> B
    end
```
Sources: [livekit-agents/livekit/agents/voice/remote_session.py:59-190]()

## Cross-Room Communication and Data Flow

Distributed agents rely on the `agent_pb` protocol buffer definitions to synchronize state. The `RoomSessionTransport` encapsulates the complexity of LiveKit's data channel and byte stream APIs.

Title: "Code-to-Entity Mapping: Transport Logic"
```mermaid
graph LR
    subgraph "Remote_Session_Module" ["livekit.agents.voice.remote_session"]
        RST["RoomSessionTransport"]
        RST_SEND["send_message()"]
        RST_RECV["_on_byte_stream()"]
        TOPIC["TOPIC_SESSION_MESSAGES"]
    end

    subgraph "LiveKit_RTC_SDK" ["livekit.rtc"]
        BSW["ByteStreamWriter"]
        BSR["ByteStreamReader"]
        LP["LocalParticipant"]
    end

    RST_SEND -- "calls" --> LP
    LP -- "creates" --> BSW
    RST_RECV -- "wraps" --> BSR
    BSW -- "publishes to" --> TOPIC
```
Sources: [livekit-agents/livekit/agents/voice/remote_session.py:92-190](), [livekit-agents/livekit/agents/voice/remote_session.py:59]()

## Protocol Buffer Message Format

Remote sessions use `agent_pb.AgentSessionMessage` [livekit-agents/livekit/agents/voice/remote_session.py:15]() to ensure cross-language compatibility and efficient serialization. This format supports several critical synchronization features:

1.  **State Synchronization**: Propagating `AgentState` (listening, thinking, speaking) [livekit-agents/livekit/agents/voice/remote_session.py:35-36]() and `UserState` (speaking, listening) [livekit-agents/livekit/agents/voice/remote_session.py:48-49]() across the transport.
2.  **Conversation Management**: Syncing conversation items to keep chat histories consistent across distributed nodes via `ConversationItemAddedEvent` [livekit-agents/livekit/agents/voice/remote_session.py:37]().
3.  **Metrics and Usage**: Reporting `AgentSessionUsage` [livekit-agents/livekit/agents/_proto.py:119]() and model usage (LLM, STT, TTS) [livekit-agents/livekit/agents/_proto.py:39-45]() from the worker back to the coordinator.
4.  **Function Tool Execution**: Handling tool execution events and results across the session via `FunctionToolsExecutedEvent` [livekit-agents/livekit/agents/voice/remote_session.py:40]().
5.  **AMD Integration**: Outbound telephony sessions can propagate `AMDPredictionEvent` [livekit-agents/livekit/agents/voice/remote_session.py:32]() data to remote coordinators.

### Distributed Session Handling
- **Serialization**: Messages are converted to bytes via `SerializeToString()` before transmission [livekit-agents/livekit/agents/voice/remote_session.py:155]().
- **Deserialization**: Incoming chunks are aggregated and parsed using `ParseFromString(data)` [livekit-agents/livekit/agents/voice/remote_session.py:140-141]().
- **Instruction Updates**: Instructions can be updated dynamically across the session using `AgentConfigUpdate` [livekit-agents/livekit/agents/voice/remote_session.py:20](), which triggers a configuration update message to ensure the distributed agent remains in sync with the current prompt.

Title: "Code-to-Entity Mapping: Proto Conversion"
```mermaid
graph LR
    subgraph "Domain_Entities" ["livekit.agents.metrics / llm"]
        ASU["AgentSessionUsage"]
        CM["ChatMessage"]
        FC["FunctionCall"]
    end

    subgraph "Conversion_Helpers" ["livekit.agents._proto"]
        ESU["encode_session_usage()"]
        ECI["encode_chat_item()"]
    end

    subgraph "Proto_Entities" ["livekit.protocol.agent_pb"]
        ASM["AgentSessionMessage"]
        MR["MetricsReport"]
    end

    ASU -- "passed to" --> ESU
    ESU -- "returns" --> MR
    CM -- "passed to" --> ECI
    FC -- "passed to" --> ECI
    ECI -- "wraps in" --> ASM
```
Sources: [livekit-agents/livekit/agents/_proto.py:81-128](), [livekit-agents/livekit/agents/voice/remote_session.py:15-51]()

## Distributed Tool Execution

In distributed architectures, tool execution often requires careful synchronization between the worker (executing the tool) and the coordinator (maintaining the chat context).

- **Tool Execution Tracking**: The `SessionHost` manages the lifecycle of tools and session events. It forwards specific session events to the remote consumer, including `tool_execution_updated` and `function_tools_executed` [tests/test_session_host.py:49-61]().
- **Remote Updates**: When a tool on a worker calls `ctx.update(message)`, this generates a `ToolExecutionUpdatedEvent` [livekit-agents/livekit/agents/voice/remote_session.py:45]() which is then propagated via the `SessionTransport` to update the coordinator's state.
- **Graceful Shutdown**: The `SessionHost.aclose` method implements a drain timeout defined by `_SHUTDOWN_DRAIN_TIMEOUT` (3.0s) to allow in-flight request handlers to finish before cancellation [livekit-agents/livekit/agents/voice/remote_session.py:64-76]().

### Transport Comparison

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Transport Interface** | `SessionTransport` | Abstract base for message I/O [livekit-agents/livekit/agents/voice/remote_session.py:79](). |
| **Room-Based I/O** | `RoomSessionTransport` | LiveKit DataTrack/ByteStream implementation [livekit-agents/livekit/agents/voice/remote_session.py:92](). |
| **Message Protocol** | `AgentSessionMessage` | Protobuf definition for session events [livekit-agents/livekit/agents/voice/remote_session.py:15](). |

Sources: [livekit-agents/livekit/agents/voice/remote_session.py:79-190](), [livekit-agents/livekit/agents/voice/remote_session.py:15](), [tests/test_session_host.py:49-61]()

---

# Page: Durable Functions and Serializable Coroutines

# Durable Functions and Serializable Coroutines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/utils/aio/channel.py](livekit-agents/livekit/agents/utils/aio/channel.py)
- [livekit-agents/pyproject.toml](livekit-agents/pyproject.toml)
- [livekit-plugins/livekit-plugins-browser/livekit/plugins/browser/version.py](livekit-plugins/livekit-plugins-browser/livekit/plugins/browser/version.py)
- [livekit-plugins/livekit-plugins-gladia/pyproject.toml](livekit-plugins/livekit-plugins-gladia/pyproject.toml)
- [livekit-plugins/livekit-plugins-silero/pyproject.toml](livekit-plugins/livekit-plugins-silero/pyproject.toml)
- [pyproject.toml](pyproject.toml)
- [tests/test_aio.py](tests/test_aio.py)
- [uv.lock](uv.lock)

</details>



The `livekit-durable` package provides a specialized set of decorators and utilities designed for long-running agent workflows. By utilizing the `@durable` decorator, developers can create serializable generators and coroutines that support checkpoint/resume patterns. This is particularly useful for complex agent activities where a process might need to be migrated, restarted, or paused without losing the state of the execution flow.

## Core Concepts

The system centers around the ability to capture the execution state of a Python coroutine or generator, serialize it (including its local variables and instruction pointer), and restore it later. This enables "durable" workflows that can survive agent handoffs or system restarts. While `livekit-durable` handles the low-level serialization, the `livekit-agents` framework provides high-level orchestration primitives through the `JobContext` and the worker's process management system.

### Key Components

| Component | Role | Source |
| :--- | :--- | :--- |
| `@durable` | Decorator used to mark a function or generator as serializable. | [pyproject.toml:87-87]() |
| `AgentTask` | Base class for durable, multi-step agent workflows like email or address capture. | [livekit-agents/livekit/agents/beta/workflows/__init__.py:8-8]() |
| `RunResult` | Captures the lifecycle, events, and final output of a durable agent execution. | [livekit-agents/livekit/agents/voice/run_result.py:98-98]() |
| `SpeechHandle` | Manages the asynchronous playout state and interruption logic for durable speech generation. | [livekit-agents/livekit/agents/voice/speech_handle.py:25-25]() |
| `JudgeGroup` | A group of judges that evaluate durable conversations and tag results via the `Tagger`. | [livekit-agents/livekit/agents/evals/evaluation.py:78-78]()

Sources: [livekit-agents/pyproject.toml:87-87](), [livekit-agents/livekit/agents/beta/workflows/__init__.py:8-8](), [livekit-agents/livekit/agents/voice/run_result.py:98-98](), [livekit-agents/livekit/agents/voice/speech_handle.py:25-25](), [livekit-agents/livekit/agents/evals/evaluation.py:78-78]()

## Data Flow and Checkpointing

When a durable function is executed, the framework manages its lifecycle. In complex workflows, the `AgentServer` facilitates job migration and state persistence, particularly during hot reloads or worker transitions.

### Workflow Task Execution
Workflows like `GetDtmfTask` and `GetEmailTask` implement a durable pattern where the agent enters a specific state, captures user input via specialized tools, and maintains that state until completion. The `RunResult` tracks the progression of these tasks through `RunEvent` objects [livekit-agents/livekit/agents/voice/run_result.py:95-95]().

**Workflow Execution Flow**
```mermaid
graph TD
    subgraph "Workflow_Runtime [livekit-agents/beta/workflows/]"
        A["AgentTask.__init__"] --> B["AgentTask.instructions"];
        B --> C{"Input Event"};
        C -- "DTMF (SipDTMF)" --> D["GetDtmfTask (via record_inputs)"];
        C -- "Voice (STT)" --> E["AgentTask.tools"];
        D --> F["AgentTask.complete()"];
        E --> F;
        F --> G["RunResult.final_output"];
    end
```
Sources: [livekit-agents/livekit/agents/beta/workflows/__init__.py:1-33](), [livekit-agents/livekit/agents/voice/run_result.py:163-179](), [livekit-agents/livekit/agents/beta/workflows/utils.py:48-57]()

## Implementation in Workflows

The `livekit-agents` framework leverages durable patterns to manage long-running operations and agent handoffs. The `AgentTask` acts as a future-like object that can be awaited within a durable coroutine.

### Example: Agent Handoff and Persistence
When an agent performs a handoff, the `AgentHandoffEvent` is recorded in the `RunResult` [livekit-agents/livekit/agents/voice/run_result.py:192-200](). This allows the system to track the transition from an `old_agent` to a `new_agent` while preserving the chat context.

**Handoff Entity Mapping**
```mermaid
sequenceDiagram
    participant AS as "AgentSession [agent_session.py]"
    participant RR as "RunResult [run_result.py]"
    participant EV as "AgentHandoffEvent [run_result.py]"

    AS->>RR: _agent_handoff(item, old_agent, new_agent)
    RR->>EV: new AgentHandoffEvent(item, old_agent, new_agent)
    RR->>RR: RecordedItems.insert(index, event)
    Note over RR: Events used for validation and resumption
```
Sources: [livekit-agents/livekit/agents/voice/run_result.py:88-92](), [livekit-agents/livekit/agents/voice/run_result.py:192-200]()

## Durable Execution Utilities

The framework provides several utilities to ensure that asynchronous tasks are handled reliably, even under high load or during process transitions.

### RunResult and Event Recording
The system tracks the execution of a durable run by recording events in chronological order [livekit-agents/livekit/agents/voice/run_result.py:128-140]().

- **Speech Handles**: Tracks asynchronous speech generation to ensure all output is completed before a run is marked done [livekit-agents/livekit/agents/voice/speech_handle.py:41-65]().
- **Wait for Playout**: `SpeechHandle.done()` and the `_done_fut` future ensure that the assistant has fully finished speaking before the workflow proceeds to the next durable step [livekit-agents/livekit/agents/voice/speech_handle.py:164-166]().
- **Debouncing**: The `livekit.agents.utils.aio.debounce` utility is used to prevent partial inputs from triggering premature durable state transitions during tasks like DTMF collection.
- **AsyncAtomicCounter**: The `AsyncAtomicCounter` class [tests/test_aio.py:84-84]() provides an asynchronous, thread-safe counter that can be used to manage shared state in durable functions. It supports atomic operations like `increment()`, `decrement()`, `set()`, `compare_and_swap()`, and `get_and_reset()` [tests/test_aio.py:89-123]().

### Resource Cleanup
To ensure durability doesn't lead to resource leaks, the framework implements a shutdown mechanism:
- **Handle Tracking**: `RunResult` maintains a set of references to `SpeechHandle` or `asyncio.Future` objects in `self._handles` to monitor completion [livekit-agents/livekit/agents/voice/run_result.py:107-107]().
- **Task Cancellation**: `SpeechHandle` manages internal `asyncio.Task` lists in `self._tasks` to ensure all associated background work is cancelled if the durable step is interrupted [livekit-agents/livekit/agents/voice/speech_handle.py:50-50]().
- **Channel Management**: The `livekit.agents.utils.aio.Chan` class [livekit-agents/livekit/agents/utils/aio/channel.py:49-49]() provides a robust asynchronous channel for inter-task communication. It supports `send()`, `recv()`, `send_nowait()`, `recv_nowait()`, and `close()` operations, handling `ChanClosed`, `ChanFull`, and `ChanEmpty` exceptions [livekit-agents/livekit/agents/utils/aio/channel.py:71-126](). This is crucial for durable functions that need to communicate state or data across checkpoints.

Sources: [livekit-agents/livekit/agents/voice/run_result.py:107-140](), [livekit-agents/livekit/agents/voice/speech_handle.py:41-186](), [livekit-agents/livekit/agents/utils/aio/debounce.py:1-10](), [tests/test_aio.py:84-123](), [livekit-agents/livekit/agents/utils/aio/channel.py:49-126]()

## Technical Implementation Details

The concept of "durable functions" is supported by the `AgentServer` and its process pool architecture. By isolating jobs into separate processes, the framework can monitor and manage their state independently.

### Process Isolation and Monitoring
The framework defines how jobs are executed and monitored for health:
- **Memory Limits**: `psutil` is used to monitor process resource usage and enforce limits [livekit-agents/pyproject.toml:38-38]().
- **Hot Reloading**: The `watchfiles` library is used to detect changes and signal the server to migrate durable state to new processes [livekit-agents/pyproject.toml:60-60]().

### Telemetry and Observability
For durable workflows, tracking progress is essential. The `livekit-agents` telemetry system provides a durable log of session events:
- **OTLP Tracing**: Configures exporters for traces and logs via `opentelemetry-sdk` and `opentelemetry-exporter-otlp` to track workflow execution across restarts [livekit-agents/pyproject.toml:48-50]().
- **Tagger**: The `Tagger` class allows adding string tags and structured metadata to sessions, which are uploaded to LiveKit Cloud [livekit-agents/livekit/agents/observability.py:17-46]().
- **Evaluation Results**: `JudgeGroup` automatically tags sessions with `JudgmentResult` verdicts (pass/fail/maybe) to track the quality of durable workflows [livekit-agents/livekit/agents/observability.py:115-131]().

Sources: [livekit-agents/pyproject.toml:38-60](), [livekit-agents/livekit/agents/observability.py:17-131](), [livekit-agents/livekit/agents/evals/judge.py:34-57]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [livekit-agents/livekit/agents/__init__.py](livekit-agents/livekit/agents/__init__.py)
- [livekit-agents/livekit/agents/cli/cli.py](livekit-agents/livekit/agents/cli/cli.py)
- [livekit-agents/livekit/agents/cli/proto.py](livekit-agents/livekit/agents/cli/proto.py)
- [livekit-agents/livekit/agents/cli/watcher.py](livekit-agents/livekit/agents/cli/watcher.py)
- [livekit-agents/livekit/agents/ipc/job_proc_executor.py](livekit-agents/livekit/agents/ipc/job_proc_executor.py)
- [livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py](livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py)
- [livekit-agents/livekit/agents/ipc/job_thread_executor.py](livekit-agents/livekit/agents/ipc/job_thread_executor.py)
- [livekit-agents/livekit/agents/ipc/proc_pool.py](livekit-agents/livekit/agents/ipc/proc_pool.py)
- [livekit-agents/livekit/agents/ipc/proto.py](livekit-agents/livekit/agents/ipc/proto.py)
- [livekit-agents/livekit/agents/ipc/supervised_proc.py](livekit-agents/livekit/agents/ipc/supervised_proc.py)
- [livekit-agents/livekit/agents/jupyter.py](livekit-agents/livekit/agents/jupyter.py)
- [livekit-agents/livekit/agents/llm/__init__.py](livekit-agents/livekit/agents/llm/__init__.py)
- [livekit-agents/livekit/agents/llm/chat_context.py](livekit-agents/livekit/agents/llm/chat_context.py)
- [livekit-agents/livekit/agents/voice/__init__.py](livekit-agents/livekit/agents/voice/__init__.py)
- [livekit-agents/livekit/agents/voice/agent.py](livekit-agents/livekit/agents/voice/agent.py)
- [livekit-agents/livekit/agents/voice/agent_activity.py](livekit-agents/livekit/agents/voice/agent_activity.py)
- [livekit-agents/livekit/agents/voice/agent_session.py](livekit-agents/livekit/agents/voice/agent_session.py)
- [livekit-agents/livekit/agents/voice/audio_recognition.py](livekit-agents/livekit/agents/voice/audio_recognition.py)
- [livekit-agents/livekit/agents/voice/events.py](livekit-agents/livekit/agents/voice/events.py)
- [livekit-agents/livekit/agents/voice/generation.py](livekit-agents/livekit/agents/voice/generation.py)
- [livekit-agents/livekit/agents/voice/turn.py](livekit-agents/livekit/agents/voice/turn.py)
- [livekit-agents/livekit/agents/worker.py](livekit-agents/livekit/agents/worker.py)
- [tests/fake_session.py](tests/fake_session.py)
- [tests/test_agent_session.py](tests/test_agent_session.py)
- [tests/test_audio_recognition_aclose.py](tests/test_audio_recognition_aclose.py)
- [tests/test_audio_recognition_handoff.py](tests/test_audio_recognition_handoff.py)
- [tests/test_audio_recognition_push_audio.py](tests/test_audio_recognition_push_audio.py)
- [tests/test_audio_recognition_turn_detection.py](tests/test_audio_recognition_turn_detection.py)
- [tests/test_drain_timeout.py](tests/test_drain_timeout.py)
- [tests/test_eou_wait_span.py](tests/test_eou_wait_span.py)
- [tests/test_false_interruption_resume.py](tests/test_false_interruption_resume.py)
- [tests/test_interruption_hold_window.py](tests/test_interruption_hold_window.py)
- [tests/test_ipc.py](tests/test_ipc.py)
- [tests/test_realtime_adaptive_interruption.py](tests/test_realtime_adaptive_interruption.py)
- [tests/test_speech_start_time_persistence.py](tests/test_speech_start_time_persistence.py)
- [tests/test_stt_base.py](tests/test_stt_base.py)
- [tests/test_supervised_proc_memory.py](tests/test_supervised_proc_memory.py)
- [tests/test_transcription_delay_anchor.py](tests/test_transcription_delay_anchor.py)

</details>





This page defines codebase-specific terms, jargon, and domain concepts used throughout the LiveKit Agents framework. It serves as a technical reference for engineers to understand the underlying implementation and data flow of the system.

## 1. Core Orchestration & Lifecycle

The following terms describe the high-level management of agent execution and their lifecycle within a LiveKit room.

| Term | Definition | Key Code Entities |
| :--- | :--- | :--- |
| **AgentServer** | The primary process that listens for job assignments from LiveKit and manages a pool of worker processes. | `AgentServer` [livekit-agents/livekit/agents/worker.py:108-108]() |
| **JobContext** | A container provided to an agent's entrypoint containing information about the room, participant, and job metadata. | `JobContext` [livekit-agents/livekit/agents/__init__.py:35-35]() |
| **AgentSession** | The high-level orchestrator for a voice interaction. It manages the lifecycle of `AgentActivity` and coordinates STT, LLM, and TTS. | `AgentSession` [livekit-agents/livekit/agents/voice/agent_session.py:113-113]() |
| **AgentActivity** | The runtime execution context for a specific agent "personality" or task. It handles the logic of speech scheduling and turn detection. | `AgentActivity` [livekit-agents/livekit/agents/voice/agent_activity.py:116-116]() |
| **JobProcess** | An isolated process (or thread) spawned by the `AgentServer` to execute a single agent job. | `JobProcess` [livekit-agents/livekit/agents/__init__.py:37-37]() |
| **ProcPool** | A collection of pre-warmed `JobProcess` instances used to minimize startup latency for new jobs. | `job_executor_type` [livekit-agents/livekit/agents/worker.py:191-191]() |
| **IPC** | Inter-Process Communication mechanism used by `AgentServer` to communicate with `JobProcess` instances. | `livekit.agents.ipc` [livekit-agents/livekit/agents/__init__.py:259-259]() |
| **Durable** | Functions or coroutines that are serializable, enabling checkpoint/resume patterns for long-running workflows. | `@durable` [livekit-agents/livekit/agents/voice/agent_session.py:84-85]() |

### Code Entity Space: Job Lifecycle
This diagram bridges the conceptual job assignment to the specific classes responsible for execution.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ["Job_Assignment"]
        ["Agent_Execution"]
    end

    subgraph "CodeEntitySpace"
        ["Worker:AgentServer"]
        ["Opts:ServerOptions"]
        ["JProc:JobProcess"]
        ["Entry:entrypoint_fnc"]
        ["Sess:AgentSession"]
    end

    ["Job_Assignment"] --> ["Worker:AgentServer"]
    ["Worker:AgentServer"] --> ["Opts:ServerOptions"]
    ["Opts:ServerOptions"] --> ["JProc:JobProcess"]
    ["JProc:JobProcess"] --> ["Entry:entrypoint_fnc"]
    ["Entry:entrypoint_fnc"] --> ["Agent_Execution"]
    ["Agent_Execution"] --> ["Sess:AgentSession"]
```
Sources: [livekit-agents/livekit/agents/worker.py:179-192](), [livekit-agents/livekit/agents/__init__.py:37-37](), [livekit-agents/livekit/agents/voice/agent_session.py:113-113]()

## 2. Voice Processing Pipeline

Concepts related to how the agent perceives and reacts to human speech.

*   **VAD (Voice Activity Detection):** The process of detecting human speech in an audio stream.
    *   *Implementation:* `VADStream` [livekit-agents/livekit/agents/voice/audio_recognition.py:34-34]()
*   **STT (Speech-to-Text):** Transcribing audio into text.
    *   *Implementation:* `STT` [livekit-agents/livekit/agents/__init__.py:260-260]()
*   **Endpointing:** Logic determining when a user has finished speaking a "turn."
    *   *Implementation:* `EndpointingOptions` [livekit-agents/livekit/agents/voice/turn.py:96-96]()
*   **Dynamic Endpointing:** Overriding static endpointing delays based on conversation state or intent.
    *   *Implementation:* `create_endpointing` [livekit-agents/livekit/agents/voice/agent_activity.py:62-62]()
*   **TurnDetectionMode:** Configuration for how turns are detected (e.g., `vad`, `manual`, or `server` for RealtimeModels).
    *   *Implementation:* `TurnDetectionMode` [livekit-agents/livekit/agents/voice/turn.py:99-99]()
*   **EOU (End of Utterance):** Advanced logic or models used to detect the semantic end of a user's thought.
    *   *Implementation:* `EOUMetrics` [livekit-agents/livekit/agents/voice/agent_activity.py:30-30]()
*   **Barge-in:** The event where a user starts speaking while the agent is still talking, triggering an interruption.
    *   *Implementation:* Interruption logic managed via `InterruptionOptions`. [livekit-agents/livekit/agents/voice/turn.py:97-97]()
*   **Preemptive Generation:** Starting LLM inference before the user has fully finished speaking, based on high-confidence interim transcripts.
    *   *Implementation:* `_PreemptiveGeneration` [livekit-agents/livekit/agents/voice/agent_activity.py:200-207]()
*   **MultiSpeakerAdapter:** An adapter used for speaker diarization in STT pipelines.
    *   *Implementation:* `MultiSpeakerAdapter` [livekit-agents/livekit/agents/__init__.py:260-260]()
*   **KeytermDetection:** Improving STT accuracy for specific domain-specific terms.
    *   *Implementation:* `KeytermDetector` [livekit-agents/livekit/agents/voice/keyterm_detection.py:69-69]()
*   **SLNG:** Optimized LiveKit gateway for inference.
*   **Language / LanguageCode:** Standardized codes (e.g., ISO 639-1) used to configure STT/TTS locales.
    *   *Implementation:* `LanguageCode` [livekit-agents/livekit/agents/__init__.py:41-41]()

Sources: [livekit-agents/livekit/agents/voice/agent_activity.py:200-207](), [livekit-agents/livekit/agents/voice/turn.py:96-99](), [livekit-agents/livekit/agents/voice/agent_session.py:97-97](), [livekit-agents/livekit/agents/__init__.py:260-260](), [livekit-agents/livekit/agents/voice/keyterm_detection.py:69-69](), [livekit-agents/livekit/agents/voice/audio_recognition.py:34-34](), [livekit-agents/livekit/agents/voice/agent_activity.py:30-30](), [livekit-agents/livekit/agents/voice/agent_activity.py:62-62](), [livekit-agents/livekit/agents/__init__.py:41-41]()

## 3. Generative AI & Tools

Terms describing the agent's "brain" and its ability to interact with external systems.

*   **LLM (Large Language Model):** The engine generating text responses.
    *   *Implementation:* `LLM` [livekit-agents/livekit/agents/__init__.py:261-261]()
*   **RealtimeModel:** Low-latency models (like OpenAI Realtime) that handle bidirectional audio streaming natively.
    *   *Implementation:* `RealtimeModel` [livekit-agents/livekit/agents/llm/__init__.py:12-12]()
*   **FunctionTool:** A Python function that can be called by the LLM.
    *   *Implementation:* `FunctionTool` [livekit-agents/livekit/agents/__init__.py:54-54]()
*   **ToolContext:** Manages the set of tools available during a specific generation turn.
    *   *Implementation:* `ToolContext` [livekit-agents/livekit/agents/__init__.py:57-57]()
*   **ChatContext:** Structured conversation history containing messages, tool calls, and handoffs.
    *   *Implementation:* `ChatContext` [livekit-agents/livekit/agents/__init__.py:45-45]()
*   **Instructions:** Strings that adapt based on modality (`audio` vs `text`).
    *   *Implementation:* `Instructions` [livekit-agents/livekit/agents/llm/chat_context.py:39-39]()
*   **ExpressiveOptions:** Configuration for provider-specific TTS markup (e.g., Cartesia or ElevenLabs tags).
    *   *Implementation:* `ExpressiveOptions` [livekit-agents/livekit/agents/__init__.py:92-92]()
*   **FallbackAdapter:** A wrapper providing failover between multiple providers.
    *   *Implementation:* `_FallbackRealtimeSession` [livekit-agents/livekit/agents/llm/realtime_fallback_adapter.py:21-21]()
*   **StreamAdapter:** Converts batch (non-streaming) models into a streaming interface.
    *   *Implementation:* `StreamAdapter` [livekit-agents/livekit/agents/__init__.py:262-262]()
*   **ToolSearchToolset / ToolProxyToolset:** Utilities for dynamically loading or proxying tools.
*   **TaskGroup:** A utility for managing groups of related agent tasks.
    *   *Implementation:* `TaskGroup` [livekit-agents/livekit/agents/__init__.py:146-146]()
*   **TTS (Text-to-Speech):** Synthesizing text into audio.
    *   *Implementation:* `TTS` [livekit-agents/livekit/agents/__init__.py:262-262]()

### Code Entity Space: Inference Flow
This diagram maps the inference process to the functions in `generation.py`.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ["Agent_Thinking"]
        ["Agent_Speaking"]
    end

    subgraph "CodeEntitySpace"
        ["LLMInf:perform_llm_inference"]
        ["TTSInf:perform_tts_inference"]
        ["ToolExec:perform_tool_executions"]
        ["TextOut:_TextOutput"]
        ["AudioOut:_AudioOutput"]
    end

    ["Agent_Thinking"] --> ["LLMInf:perform_llm_inference"]
    ["LLMInf:perform_llm_inference"] --> ["ToolExec:perform_tool_executions"]
    ["ToolExec:perform_tool_executions"] --> ["LLMInf:perform_llm_inference"]
    ["LLMInf:perform_llm_inference"] --> ["TextOut:_TextOutput"]
    ["LLMInf:perform_llm_inference"] --> ["TTSInf:perform_tts_inference"]
    ["TTSInf:perform_tts_inference"] --> ["AudioOut:_AudioOutput"]
    ["AudioOut:_AudioOutput"] --> ["Agent_Speaking"]
```
Sources: [livekit-agents/livekit/agents/voice/generation.py:149-173](), [livekit-agents/livekit/agents/voice/generation.py:89-90](), [livekit-agents/livekit/agents/voice/generation.py:86-87]()

## 4. Audio & Data I/O

Terms related to the transport and processing of raw data.

| Term | Definition | Key Code Entities |
| :--- | :--- | :--- |
| **AudioFrame** | A chunk of raw PCM audio data used for input and output. | `rtc.AudioFrame` [livekit-agents/livekit/agents/voice/audio_recognition.py:171-171]() |
| **SpeechHandle** | A handle to an utterance being played or generated, allowing for cancellation or status tracking. | `SpeechHandle` [livekit-agents/livekit/agents/voice/speech_handle.py:100-100]() |
| **TranscriptSynchronizer** | Aligns text transcriptions with audio playback timing to ensure the UI matches the voice. | `TranscriptSynchronizer` [livekit-agents/livekit/agents/cli/cli.py:15-15]() |
| **TextTransforms** | Filters applied to text before TTS synthesis (e.g., removing emojis or markdown). | `TextTransforms` [livekit-agents/livekit/agents/__init__.py:115-115]() |
| **TTFT / TTFB** | Time to First Token (LLM) / Time to First Byte (TTS audio). | `ttft` [livekit-agents/livekit/agents/voice/generation.py:62-62]() |
| **WER** | Word Error Rate (metric for STT accuracy). | Collected via `STTMetrics`. [livekit-agents/livekit/agents/voice/agent_activity.py:33-33]() |
| **BackgroundAudioPlayer** | Plays ambient sounds or hold music in the room. | `BackgroundAudioPlayer` [livekit-agents/livekit/agents/__init__.py:122-122]() |
| **IVRActivity** | Specialized activity for handling DTMF and telephony menus. | `IVRActivity` [livekit-agents/livekit/agents/voice/agent_session.py:82-82]() |
| **AMD** | Answering Machine Detection for outbound calls. | `AMD` [livekit-agents/livekit/agents/__init__.py:118-118]()
| **AvatarRunner** | Orchestrator for visual AI avatars, synchronizing audio and video. | `AvatarRunner` [livekit-agents/livekit/agents/voice/avatar.py:17-17]() |
| **EndCallTool** | A built-in tool that allows an agent to programmatically hang up a call. | `EndCallTool` [livekit-agents/livekit/agents/__init__.py:146-146]()

Sources: [livekit-agents/livekit/agents/voice/generation.py:62-62](), [livekit-agents/livekit/agents/voice/agent_activity.py:33-33](), [livekit-agents/livekit/agents/__init__.py:122-122](), [livekit-agents/livekit/agents/cli/cli.py:15-15](), [livekit-agents/livekit/agents/__init__.py:115-115](), [livekit-agents/livekit/agents/voice/avatar.py:17-17](), [livekit-agents/livekit/agents/voice/speech_handle.py:100-100](), [livekit-agents/livekit/agents/voice/agent_session.py:82-82](), [livekit-agents/livekit/agents/__init__.py:118-118](), [livekit-agents/livekit/agents/__init__.py:146-146]()

## 5. Deployment & Evaluation

*   **Load Threshold:** Prevents an `AgentServer` from accepting jobs if CPU usage exceeds a threshold (default 0.7 in prod).
    *   *Implementation:* `load_threshold` [livekit-agents/livekit/agents/worker.py:192-196]()
*   **Draining:** Graceful shutdown where a worker stops accepting new jobs and waits for current jobs to finish.
    *   *Implementation:* `DRAIN_TIMEOUT` [livekit-agents/livekit/agents/worker.py:65-65]()
*   **Console Mode:** Local development mode using system audio devices instead of LiveKit rooms.
    *   *Implementation:* `AgentsConsole` [livekit-agents/livekit/agents/cli/cli.py:49-49]()
*   **RunResult:** The final outcome of an agent's execution turn, used for testing and assertions.
    *   *Implementation:* `RunResult` [livekit-agents/livekit/agents/__init__.py:138-138]()
*   **RemoteChatContext:** A chat context that synchronizes across distributed agent components.
    *   *Implementation:* `RoomSessionTransport` [livekit-agents/livekit/agents/voice/remote_session.py:92-92]()
*   **Tagger:** API for labeling sessions with outcomes or custom metadata for telemetry.
    *   *Implementation:* `Tagger` [livekit-agents/livekit/agents/telemetry/trace_types.py:12-12]()
*   **Evaluator / JudgmentResult:** Framework for automated testing and scoring of agent responses.
    *   *Implementation:* `JudgmentResult` [livekit-agents/livekit/agents/__init__.py:69-69]()
*   **Blockguard:** Watchdog utility for detecting event loop stalls.
    *   *Implementation:* `loop_monitor` [livekit-agents/livekit/agents/telemetry/__init__.py:12-12]()
*   **Hamming / Bland / Palabra:** Third-party monitoring, telephony, and provider integrations.

Sources: [livekit-agents/livekit/agents/worker.py:192-196](), [livekit-agents/livekit/agents/telemetry/trace_types.py:12-12](), [livekit-agents/livekit/agents/cli/cli.py:49-49](), [livekit-agents/livekit/agents/__init__.py:138-138](), [livekit-agents/livekit/agents/voice/remote_session.py:92-92](), [livekit-agents/livekit/agents/__init__.py:69-69](), [livekit-agents/livekit/agents/telemetry/__init__.py:12-12](), [livekit-agents/livekit/agents/worker.py:65-65]()