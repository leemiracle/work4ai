<!-- source: DeepWiki mcp.deepwiki.com · repo block/buzz · page 7 Huddle (Audio/Video) · fetched 2026-11-19 -->

# Huddle (Audio/Video)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/buzz-voice/src/pocket_april.rs](crates/buzz-voice/src/pocket_april.rs)
- [desktop/src-tauri/src/huddle/agent_tts_publisher.rs](desktop/src-tauri/src/huddle/agent_tts_publisher.rs)
- [desktop/src-tauri/src/huddle/agents.rs](desktop/src-tauri/src/huddle/agents.rs)
- [desktop/src-tauri/src/huddle/audio_output.rs](desktop/src-tauri/src/huddle/audio_output.rs)
- [desktop/src-tauri/src/huddle/jitter.rs](desktop/src-tauri/src/huddle/jitter.rs)
- [desktop/src-tauri/src/huddle/latency_bench.rs](desktop/src-tauri/src/huddle/latency_bench.rs)
- [desktop/src-tauri/src/huddle/mod.rs](desktop/src-tauri/src/huddle/mod.rs)
- [desktop/src-tauri/src/huddle/pipeline.rs](desktop/src-tauri/src/huddle/pipeline.rs)
- [desktop/src-tauri/src/huddle/playout.rs](desktop/src-tauri/src/huddle/playout.rs)
- [desktop/src-tauri/src/huddle/relay_api.rs](desktop/src-tauri/src/huddle/relay_api.rs)
- [desktop/src-tauri/src/huddle/roster.rs](desktop/src-tauri/src/huddle/roster.rs)
- [desktop/src-tauri/src/huddle/roster_hydration_tests.rs](desktop/src-tauri/src/huddle/roster_hydration_tests.rs)
- [desktop/src-tauri/src/huddle/state.rs](desktop/src-tauri/src/huddle/state.rs)
- [desktop/src-tauri/src/huddle/stt.rs](desktop/src-tauri/src/huddle/stt.rs)
- [desktop/src-tauri/src/huddle/stt_tests.rs](desktop/src-tauri/src/huddle/stt_tests.rs)
- [desktop/src-tauri/src/huddle/tts_pipeline_controls.rs](desktop/src-tauri/src/huddle/tts_pipeline_controls.rs)
- [desktop/src-tauri/src/huddle/tts_voice_selection_tests.rs](desktop/src-tauri/src/huddle/tts_voice_selection_tests.rs)
- [desktop/src-tauri/src/huddle/wire.rs](desktop/src-tauri/src/huddle/wire.rs)
- [desktop/src-tauri/src/ptt_shortcut.rs](desktop/src-tauri/src/ptt_shortcut.rs)
- [desktop/src/features/channels/ui/ChannelMembersBar.tsx](desktop/src/features/channels/ui/ChannelMembersBar.tsx)
- [desktop/src/features/huddle/HuddleContext.tsx](desktop/src/features/huddle/HuddleContext.tsx)
- [desktop/src/features/huddle/components/HuddleBar.tsx](desktop/src/features/huddle/components/HuddleBar.tsx)
- [desktop/src/features/huddle/components/HuddleIndicator.tsx](desktop/src/features/huddle/components/HuddleIndicator.tsx)
- [desktop/src/features/huddle/components/MicControls.tsx](desktop/src/features/huddle/components/MicControls.tsx)
- [desktop/src/features/huddle/components/ParticipantList.tsx](desktop/src/features/huddle/components/ParticipantList.tsx)
- [desktop/src/features/huddle/lib/ttsLiveMessages.test.mjs](desktop/src/features/huddle/lib/ttsLiveMessages.test.mjs)
- [desktop/src/features/huddle/lib/ttsLiveMessages.ts](desktop/src/features/huddle/lib/ttsLiveMessages.ts)
- [desktop/src/features/huddle/lib/useTtsSubscription.ts](desktop/src/features/huddle/lib/useTtsSubscription.ts)

</details>



The Huddle system provides real-time audio communication within Buzz communities. It is built on a custom Rust-based audio pipeline that integrates low-latency Opus encoding, jitter buffering, and on-device AI for Speech-to-Text (STT) and Text-to-Speech (TTS).

Huddles are hosted in **ephemeral channels** (Nostr kind `9007`) linked to a parent channel. This ensures that real-time signaling and huddle-specific events (joins, leaves, reactions) are scoped and transient [desktop/src-tauri/src/huddle/mod.rs:178-196]().

### System Architecture Overview

The huddle system bridges a React-based UI with a high-performance Rust backend via Tauri IPC.

1.  **Signaling**: Uses Nostr events (kinds `48100`-`48103`) to track huddle lifecycle (`KIND_HUDDLE_STARTED`, `KIND_HUDDLE_PARTICIPANT_JOINED`, `KIND_HUDDLE_PARTICIPANT_LEFT`, `KIND_HUDDLE_ENDED`) [desktop/src/features/huddle/components/HuddleIndicator.tsx:20-24]().
2.  **Audio Transport**: A dedicated WebSocket connection (`/huddle/{id}/audio`) handles binary Opus frames with protocol headers [desktop/src-tauri/src/huddle/relay_api.rs:72-126]().
3.  **Local Pipeline**: The desktop app manages an audio graph including input via `AudioWorklet` [desktop/src/features/huddle/HuddleContext.tsx:5-11](), VAD (Voice Activity Detection), Opus codecs, and NetEQ jitter buffering in Rust [desktop/src-tauri/src/huddle/mod.rs:26-40](), alongside `sherpa-onnx` powered STT and Pocket TTS [crates/buzz-voice/src/pocket_april.rs]().

#### Huddle Lifecycle Diagram

```mermaid
sequenceDiagram
    participant UI as "HuddleContext (React)"
    participant T as "TauriBackend (rust::huddle)"
    participant R as "BuzzRelay (/huddle/{id}/audio)"
    participant A as "AudioPipeline (SttPipeline/TtsPipeline)"

    UI->>T: "invoke('start_huddle')"
    T->>R: "Create Kind:9007 (Ephemeral Channel)"
    T->>R: "Emit Kind:48100 (KIND_HUDDLE_STARTED)"
    T->>UI: "Return HuddleJoinInfo"
    UI->>A: "connect_audio_relay()"
    A->>R: "WS /huddle/{id}/audio (NIP-42 Auth)"
    A->>A: "Start STT/TTS Pipelines"
```
Sources: [desktop/src-tauri/src/huddle/mod.rs:1-10](), [desktop/src/features/huddle/HuddleContext.tsx:10-21](), [desktop/src-tauri/src/huddle/relay_api.rs:72-126]()

---

### Audio Pipeline & Rust Backend

The backend handles audio processing and AI inference, governed by `HuddleState` which tracks the current `HuddlePhase` (`Idle`, `Creating`, `Connecting`, `Connected`, `Active`, `Leaving`) [desktop/src-tauri/src/huddle/state.rs:36-43](). It manages `SttPipeline` for speech recognition [desktop/src-tauri/src/huddle/stt.rs:55-62](), `TtsPipeline` for agent speech synthesis with lookahead pipelining [desktop/src-tauri/src/huddle/tts_pipeline_controls.rs](), and `PeerJitterBuffer` with NetEQ for playout synchronization [desktop/src-tauri/src/huddle/playout.rs:3-24]().

For deep technical details on Opus encoding, NetEQ jitter buffering, sherpa-onnx STT/TTS integration, relay signaling APIs, and agent participation, see [Audio Pipeline & Rust Backend](#7.1).

Sources: [desktop/src-tauri/src/huddle/state.rs:36-43](), [desktop/src-tauri/src/huddle/stt.rs:55-62](), [desktop/src-tauri/src/huddle/playout.rs:3-24](), [desktop/src-tauri/src/huddle/tts_pipeline_controls.rs]()

### Huddle UI Components

The frontend coordinates user interaction through React components and state providers. The `HuddleContext` provider manages local hardware states, push-to-talk toggles, and audio worklet bindings [desktop/src/features/huddle/HuddleContext.tsx:10-21](). UI elements like `HuddleBar` aggregate controls for microphones and speakers [desktop/src/features/huddle/components/HuddleBar.tsx:31-35](), while `HuddleIndicator` inspects Nostr event streams to reflect active huddle sessions in community channels [desktop/src/features/huddle/components/HuddleIndicator.tsx:47-58]().

For detailed coverage of `HuddleBar`, `HuddleIndicator`, `ParticipantList`, `MicControls`, `EmojiBurst`, and `HuddleContext`, see [Huddle UI Components](#7.2).

Sources: [desktop/src/features/huddle/HuddleContext.tsx:10-21](), [desktop/src/features/huddle/components/HuddleBar.tsx:31-35](), [desktop/src/features/huddle/components/HuddleIndicator.tsx:47-58]()

---

### Core Data Structures

State synchronization between Tauri commands, background worker threads, and React components relies on core structs defined in the huddle subsystem.

| Entity | Code Identifier | Role |
| :--- | :--- | :--- |
| **State Container** | `HuddleState` | God-object managing pipelines, tokens, and pubkeys [desktop/src-tauri/src/huddle/state.rs:47-146]() |
| **Input Mode** | `VoiceInputMode` | Enum for `PushToTalk` or `VoiceActivity` [desktop/src-tauri/src/huddle/state.rs:27-33]() |
| **STT Pipeline** | `SttPipeline` | Manages `sherpa-onnx` sessions for transcription [desktop/src-tauri/src/huddle/stt.rs:55-62]() |
| **TTS Pipeline** | `TtsPipeline` | Manages synthesis and `rodio` playback for agents [desktop/src-tauri/src/huddle/tts_pipeline_controls.rs]() |
| **Relay Client** | `connect_authenticated_audio_socket` | Handles WebSocket handshake and NIP-42 auth [desktop/src-tauri/src/huddle/relay_api.rs:72-126]() |

#### Entity Relationship Diagram

```mermaid
classDiagram
    class AppState {
        +Mutex~HuddleState~ huddle
    }
    class HuddleState {
        +HuddlePhase phase
        +Option~Arc~SttPipeline~~ stt_pipeline
        +Option~Arc~TtsPipeline~~ tts_pipeline
        +Arc~AtomicBool~ tts_active
        +HumanFloor human_floor
    }
    class SttPipeline {
        +push_audio(pcm_bytes)
        +shutdown()
    }
    class TtsPipeline {
        +text_tx: SyncSender~QueuedText~
    }
    
    AppState *-- HuddleState : "stores in AppState"
    HuddleState o-- SttPipeline : "managed via maybe_start_stt_pipeline"
    HuddleState o-- TtsPipeline : "managed via maybe_start_tts_pipeline"
```
Sources: [desktop/src-tauri/src/huddle/state.rs:47-146](), [desktop/src-tauri/src/huddle/mod.rs:13-25](), [desktop/src-tauri/src/huddle/pipeline.rs:1-4]()

### Global Shortcuts & PTT

Huddles support global **Push-to-Talk (PTT)** and continuous voice-activity detection. 

1.  **Registration**: When `VoiceInputMode` is set to `push_to_talk`, the backend handles global shortcuts gated by the `ptt_active` atomic flag [desktop/src-tauri/src/huddle/mod.rs:134-169]().
2.  **Gating**: While held, `ptt_active` (`Arc<AtomicBool>`) evaluates to `true`, opening the microphone gate in `SttPipeline` [desktop/src-tauri/src/huddle/stt.rs:100-101]().
3.  **Barge-in**: If a human speaks while an agent is active, `human_floor` and `tts_cancel` trigger immediate silence on the `rodio` playback engine [desktop/src-tauri/src/huddle/state.rs:112-124]().
4.  **Mode Switching**: Invoking `set_voice_input_mode` triggers pipeline re-initialization to ensure proper input filtering [desktop/src-tauri/src/huddle/mod.rs:134-169]().

Sources: [desktop/src-tauri/src/huddle/mod.rs:134-169](), [desktop/src-tauri/src/huddle/state.rs:112-124](), [desktop/src-tauri/src/huddle/stt.rs:100-101]()

---

