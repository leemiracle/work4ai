<!-- source: DeepWiki mcp.deepwiki.com · repo livekit/agents · page 4 Room I/O System · fetched 2026-11-13 -->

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

