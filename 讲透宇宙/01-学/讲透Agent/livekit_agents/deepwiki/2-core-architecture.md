<!-- source: DeepWiki mcp.deepwiki.com · repo livekit/agents · page 2 Core Architecture · fetched 2026-11-13 -->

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

