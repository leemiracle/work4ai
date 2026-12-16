<!-- source: DeepWiki mcp.deepwiki.com · repo livekit/agents · page 9 Glossary · fetched 2026-11-13 -->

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