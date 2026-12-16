<!-- source: DeepWiki mcp.deepwiki.com · repo Zackriya-Solutions/meetily · page 3 Audio Recording System · fetched 2026-11-19 -->

# Audio Recording System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src-tauri/src/audio/audio_processing.rs](frontend/src-tauri/src/audio/audio_processing.rs)
- [frontend/src-tauri/src/audio/pipeline.rs](frontend/src-tauri/src/audio/pipeline.rs)
- [frontend/src-tauri/src/audio/recording_commands.rs](frontend/src-tauri/src/audio/recording_commands.rs)
- [frontend/src-tauri/src/audio/recording_manager.rs](frontend/src-tauri/src/audio/recording_manager.rs)
- [frontend/src-tauri/src/audio/recording_saver.rs](frontend/src-tauri/src/audio/recording_saver.rs)
- [frontend/src-tauri/src/audio/recording_state.rs](frontend/src-tauri/src/audio/recording_state.rs)
- [frontend/src-tauri/src/audio/stream.rs](frontend/src-tauri/src/audio/stream.rs)
- [frontend/src-tauri/src/audio/system_detector.rs](frontend/src-tauri/src/audio/system_detector.rs)
- [frontend/src-tauri/src/audio/transcription/worker.rs](frontend/src-tauri/src/audio/transcription/worker.rs)
- [frontend/src/components/ConfidenceIndicator.tsx](frontend/src/components/ConfidenceIndicator.tsx)

</details>



This page covers the Rust audio recording subsystem: its major components, how they are composed, what audio processing occurs in the capture pipeline, and which Tauri commands expose the system to the frontend.

For incremental audio saving and crash recovery, see [Incremental Saving and Crash Recovery](#3.3). For platform-specific system audio capture backends (CoreAudio, ScreenCaptureKit), see [Audio Capture Backends](#3.2). For real-time audio level monitoring and device selection UI, see [Device Selection and Audio Level Monitoring](#3.4). For transcription engines that consume the VAD output, see [Transcription Engines](#4).

---

## Component Overview

The audio recording subsystem is entirely implemented in Rust under `frontend/src-tauri/src/audio/`.

The primary types and their responsibilities:

| Type | File | Responsibility |
|---|---|---|
| `RecordingManager` | `recording_manager.rs` | Top-level coordinator; owns all sub-components [frontend/src-tauri/src/audio/recording_manager.rs:25-32]() |
| `RecordingState` | `recording_state.rs` | Shared atomic state, error tracking, and buffer pool [frontend/src-tauri/src/audio/recording_state.rs:95-127]() |
| `AudioStreamManager` | `stream.rs` | Orchestrates the lifecycle of per-device audio streams [frontend/src-tauri/src/audio/recording_manager.rs:27]() |
| `AudioCapture` | `pipeline.rs` | Per-device processor; handles resampling and enhancement [frontend/src-tauri/src/audio/pipeline.rs:193-214]() |
| `AudioMixerRingBuffer` | `pipeline.rs` | Synchronized accumulation of mic + system samples [frontend/src-tauri/src/audio/pipeline.rs:18-23]() |
| `ProfessionalAudioMixer` | `pipeline.rs` | Combines mic and system windows into a single mixed stream [frontend/src-tauri/src/audio/pipeline.rs:147-149]() |
| `AudioPipelineManager` | `pipeline.rs` | Drives the background mixing and VAD loop [frontend/src-tauri/src/audio/recording_manager.rs:28]() |
| `ContinuousVadProcessor` | `vad.rs` | Silero-based speech segmentation at 16 kHz [frontend/src-tauri/src/audio/pipeline.rs:14]() |
| `RecordingSaver` | `recording_saver.rs` | Receives mixed audio chunks; manages `IncrementalAudioSaver` [frontend/src-tauri/src/audio/recording_saver.rs:50-58]() |
| `AudioDeviceMonitor` | `device_monitor.rs` | Detects device disconnect/reconnect events [frontend/src-tauri/src/audio/recording_manager.rs:30]() |

Global singleton state in `recording_commands.rs`:
- `IS_RECORDING: AtomicBool` — Canonical recording flag [frontend/src-tauri/src/audio/recording_commands.rs:39]()
- `RECORDING_MANAGER: Mutex<Option<RecordingManager>>` — Keeps manager alive during recording [frontend/src-tauri/src/audio/recording_commands.rs:42]()
- `TRANSCRIPTION_TASK: Mutex<Option<JoinHandle<()>>>` — Holds the async transcription worker [frontend/src-tauri/src/audio/recording_commands.rs:43]()

---

**Component Composition**

```mermaid
graph TD
    RC["\"recording_commands.rs\nstart_recording_with_meeting_name()\""]
    RM["\"RecordingManager\nrecording_manager.rs\""]
    RS["\"RecordingState\nrecording_state.rs\""]
    ASM["\"AudioStreamManager\nstream.rs\""]
    APM["\"AudioPipelineManager\npipeline.rs\""]
    RSAVER["\"RecordingSaver\nrecording_saver.rs\""]
    ADM["\"AudioDeviceMonitor\ndevice_monitor.rs\""]
    AS_MIC["\"AudioStream (Microphone)\nStreamBackend::Cpal\""]
    AS_SYS["\"AudioStream (System)\nStreamBackend::Cpal or CoreAudio\""]
    AP["\"AudioPipeline\npipeline.rs\""]
    AMRB["\"AudioMixerRingBuffer\""]
    PAM["\"ProfessionalAudioMixer\""]
    VAD["\"ContinuousVadProcessor\nvad.rs\""]
    INCS["\"IncrementalAudioSaver\nincremental_saver.rs\""]

    RC -->|"new() + start_recording()"| RM
    RM --> RS
    RM --> ASM
    RM --> APM
    RM --> RSAVER
    RM --> ADM
    ASM --> AS_MIC
    ASM --> AS_SYS
    APM --> AP
    AP --> AMRB
    AP --> PAM
    AP --> VAD
    RSAVER --> INCS
```

Sources: [frontend/src-tauri/src/audio/recording_manager.rs:25-52](), [frontend/src-tauri/src/audio/recording_commands.rs:38-46]()

---

## Audio Data Flow

Audio travels from hardware capture callbacks through a chain of processing stages before reaching the transcription engines and the audio file on disk.

**End-to-End Data Flow**

```mermaid
flowchart TD
    subgraph Capture["\"Capture Layer (stream.rs)\""]
        MIC["\"Microphone\n(CPAL build_input_stream)\""]
        SYS["\"System Audio\n(ScreenCaptureKit / CoreAudio)\""]
    end

    subgraph Processing["\"Per-Device Processing (AudioCapture - pipeline.rs)\""]
        AC["\"AudioCapture::process_audio_data()\n1. audio_to_mono()\n2. resample to 48 kHz\n3. HighPassFilter (80 Hz)\n4. NoiseSuppressionProcessor (RNNoise)\n5. LoudnessNormalizer (EBU R128)\""]
        NOTE["\"Steps 3-5 applied to\nmicrophone ONLY\""]
    end

    subgraph State["\"Shared Channel (recording_state.rs)\""]
        CHAN["\"RecordingState::send_audio_chunk()\nmpsc::UnboundedSender<AudioChunk>\""]
    end

    subgraph Pipeline["\"Mixing Pipeline (pipeline.rs / AudioPipeline)\""]
        RING["\"AudioMixerRingBuffer\n.add_samples()\n600ms window, 400ms max buffer\""]
        EXTRACT["\"AudioMixerRingBuffer::extract_window()\nzero-pad if one stream is silent\""]
        MIX["\"ProfessionalAudioMixer::mix_window()\nsum + soft clip at ±1.0\""]
    end

    subgraph Sinks["\"Output Sinks\""]
        VAD["\"ContinuousVadProcessor::process_audio()\nresample to 16 kHz\nSilero VAD (VadSession)\""]
        SEG["\"SpeechSegment\nsamples + timestamps\""]
        TRANS["\"transcription_sender\n(mpsc channel to Whisper/Parakeet)\""]
        SAVER["\"RecordingSaver / IncrementalAudioSaver\n30s checkpoint files → audio.mp4\""]
    end

    MIC --> AC
    SYS --> AC
    AC --> CHAN
    CHAN --> RING
    RING --> EXTRACT
    EXTRACT --> MIX
    MIX --> VAD
    MIX --> SAVER
    VAD --> SEG
    SEG --> TRANS
```

Sources: [frontend/src-tauri/src/audio/pipeline.rs:216-383](), [frontend/src-tauri/src/audio/pipeline.rs:18-143](), [frontend/src-tauri/src/audio/vad.rs:87-110]()

---

## Audio Capture and Per-Device Processing

### AudioCapture

`AudioCapture` [frontend/src-tauri/src/audio/pipeline.rs:193-214]() is created once per device. It runs inside the audio callback (CPAL or Core Audio polling) and is cloned cheaply via `Arc`. The key entry point is `process_audio_data(&self, data: &[f32])`.

**Processing steps in `process_audio_data`:**

1. **Mono conversion** — `audio_to_mono()` averages stereo to mono [frontend/src-tauri/src/audio/pipeline.rs:242]().
2. **Resampling to 48 kHz** — Uses a `SincFixedIn<f32>` resampler [frontend/src-tauri/src/audio/pipeline.rs:271](). 
3. **High-pass filter** (`HighPassFilter`, cutoff 80 Hz) — First-order IIR filter, microphone only [frontend/src-tauri/src/audio/pipeline.rs:319]().
4. **Noise suppression** (`NoiseSuppressionProcessor`, RNNoise) — Microphone only [frontend/src-tauri/src/audio/pipeline.rs:327]().
5. **Loudness normalization** (`LoudnessNormalizer`, EBU R128) — Targets −23 LUFS. Microphone only [frontend/src-tauri/src/audio/pipeline.rs:335]().

The processed `AudioChunk` is sent via `RecordingState::send_audio_chunk()` [frontend/src-tauri/src/audio/pipeline.rs:366]().

Sources: [frontend/src-tauri/src/audio/pipeline.rs:216-383](), [frontend/src-tauri/src/audio/audio_processing.rs:147-341]()

### AudioStream and Stream Backends

`AudioStream` [frontend/src-tauri/src/audio/stream.rs:32-35]() wraps a `StreamBackend` enum supporting CPAL and macOS Core Audio [frontend/src-tauri/src/audio/stream.rs:17-25](). Microphone always uses CPAL, while system audio uses the backend selected in global configuration [frontend/src-tauri/src/audio/stream.rs:65-68]().

Sources: [frontend/src-tauri/src/audio/stream.rs:41-103](), [frontend/src-tauri/src/audio/stream.rs:143-234]()

---

## Mixing: AudioMixerRingBuffer and ProfessionalAudioMixer

`AudioMixerRingBuffer` [frontend/src-tauri/src/audio/pipeline.rs:18-23]() maintains two `VecDeque<f32>` buffers. It uses 600ms windows for mixing with a 400ms max buffer safety limit to handle system audio jitter [frontend/src-tauri/src/audio/pipeline.rs:28-35]().

`ProfessionalAudioMixer::mix_window()` [frontend/src-tauri/src/audio/pipeline.rs:154-190]() combines mic and system audio. It pre-scales system audio to 70% to leave headroom for the microphone [frontend/src-tauri/src/audio/pipeline.rs:165]().

Sources: [frontend/src-tauri/src/audio/pipeline.rs:18-143](), [frontend/src-tauri/src/audio/pipeline.rs:146-190]()

---

## Voice Activity Detection

`ContinuousVadProcessor` [frontend/src-tauri/src/audio/vad.rs:17-29]() wraps `VadSession` from `silero_rs`.

**Configuration:**

| Parameter | Value |
|---|---|
| VAD internal sample rate | 16 kHz [frontend/src-tauri/src/audio/vad.rs:34]() |
| Positive speech threshold | 0.50 [frontend/src-tauri/src/audio/vad.rs:43]() |
| Redemption time | Configurable (default 2000 ms) [frontend/src-tauri/src/audio/vad.rs:49]() |
| Minimum speech time | 250 ms [frontend/src-tauri/src/audio/vad.rs:56]() |

`process_audio()` resamples 48 kHz mixed audio to 16 kHz with anti-aliasing before VAD processing [frontend/src-tauri/src/audio/vad.rs:114-160]().

Sources: [frontend/src-tauri/src/audio/vad.rs:31-83](), [frontend/src-tauri/src/audio/vad.rs:87-160]()

---

## RecordingManager State Machine

`RecordingManager` [frontend/src-tauri/src/audio/recording_manager.rs:25-32]() coordinates all audio components. It is created fresh at the start of each session via `RecordingManager::new()` [frontend/src-tauri/src/audio/recording_manager.rs:39]().

**Recording lifecycle:**

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Recording: "start_recording()\nRecordingState::start_recording()"
    Recording --> Paused: "pause_recording()\nRecordingState::pause_recording()"
    Paused --> Recording: "resume_recording()\nRecordingState::resume_recording()"
    Recording --> Stopping: "stop_recording()\nRecordingState::stop_recording()"
    Stopping --> Idle: "RecordingSaver::finalize()"
```

Sources: [frontend/src-tauri/src/audio/recording_manager.rs:63-142](), [frontend/src-tauri/src/audio/recording_state.rs:151-175]()

---

## Recording Saver and Incremental Checkpoints

`RecordingSaver` [frontend/src-tauri/src/audio/recording_saver.rs:50-58]() manages audio persistence. If `auto_save` is enabled, it initializes an `IncrementalAudioSaver` [frontend/src-tauri/src/audio/recording_saver.rs:152]().

- **Incremental Checkpoints**: `IncrementalAudioSaver` writes 30-second checkpoint files [frontend/src-tauri/src/audio/incremental_saver.rs:21]().
- **Finalization**: `finalize()` merges checkpoints into `audio.mp4` using FFmpeg's concat demuxer [frontend/src-tauri/src/audio/incremental_saver.rs:132-133]().
- **Transcripts**: `TranscriptSegment` records are written to `transcripts.json` incrementally [frontend/src-tauri/src/audio/recording_saver.rs:114-118]().

Sources: [frontend/src-tauri/src/audio/recording_saver.rs:140-223](), [frontend/src-tauri/src/audio/incremental_saver.rs:17-50](), [frontend/src-tauri/src/audio/audio_processing.rs:35-58]()

---

## Tauri Command Surface

Commands are registered in `lib.rs` and exposed to the frontend.

**Recording Control**

| Command | Rust Handler | Notes |
|---|---|---|
| `start_recording` | `recording_commands.rs` | Starts with default devices [frontend/src-tauri/src/audio/recording_commands.rs:69]() |
| `stop_recording` | `recording_commands.rs` | Finalizes saving and stops streams [frontend/src-tauri/src/audio/recording_commands.rs:207]() |
| `pause_recording` | `recording_commands.rs` | Sets pause flag in `RecordingState` [frontend/src-tauri/src/audio/recording_commands.rs:277]() |
| `resume_recording` | `recording_commands.rs` | Resumes audio flow [frontend/src-tauri/src/audio/recording_commands.rs:290]() |

**Checkpoint Recovery**

| Command | Rust Handler | Notes |
|---|---|---|
| `recover_audio_from_checkpoints` | `incremental_saver.rs` | Merges orphaned checkpoints after a crash [frontend/src-tauri/src/audio/incremental_saver.rs:117]() |
| `has_audio_checkpoints` | `incremental_saver.rs` | Checks for existing `.checkpoints/` directory [frontend/src-tauri/src/audio/incremental_saver.rs:140]() |

Sources: [frontend/src-tauri/src/audio/recording_commands.rs:65-303](), [frontend/src-tauri/src/audio/incremental_saver.rs:117-145]()

---

