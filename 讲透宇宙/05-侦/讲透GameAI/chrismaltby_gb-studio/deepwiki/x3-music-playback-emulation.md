<!-- source: DeepWiki mcp.deepwiki.com · repo chrismaltby/gb-studio · extra page Music Playback & Emulation · fetched 2026-11-12 -->

# Music Playback & Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .prettierignore
- appData/wasm/binjgb/binjgb.js
- appData/wasm/binjgb/binjgb.wasm
- src/apps/gbs-music-web/components/MusicWebInstrumentsPane.tsx
- src/apps/gbs-music-web/components/ui/MobileOverlay.tsx
- src/apps/gbs-music-web/components/ui/style.ts
- src/apps/shared/webpack.rules.js
- src/components/forms/SoundEffectSelect.tsx
- src/components/music/UgePlayer.tsx
- src/components/music/form/InstrumentTester.tsx
- src/components/music/helpers/compiler.ts
- src/components/music/helpers/emulator.ts
- src/components/music/helpers/musicSession.ts
- src/components/music/helpers/notePreview.ts
- src/components/music/helpers/player.ts
- src/components/music/helpers/storage.ts
- src/components/music/hooks/useMusicNotePreview.ts
- src/lib/README.md
- src/lib/types/asset-source.d.ts
- src/renderer/lib/README.md
- src/shared/lib/README.md
- src/shared/lib/music/types.ts
- src/store/features/electron/electronActions.ts
- src/store/features/soundfx/soundfxActions.ts

</details>



### Purpose and Scope
This document details the technical architecture of music playback and Game Boy hardware emulation within GB Studio's music editor environment. It covers the `binjgb` WebAssembly (WASM) integration, the `EmulatorController` wrapper, the `MusicSession` communication layer, the player runtime orchestration (`player.ts`), and the real-time note preview subsystem (`notePreview.ts`, `useMusicNotePreview.ts`).

---

## 1. Core Architecture & Component Mapping

The music playback system bridges the Redux-driven tracker UI with a headless Game Boy execution environment running inside a WebAssembly container (`binjgb`). Audio rendering, song sequencing, channel muting, and instrument previews are handled by coordinated modules across the renderer and audio worker layers.

```mermaid
title "MusicPlaybackArchitecture"
graph TD
    subgraph "React UI Layer"
        UgePlayer["UgePlayer.tsx"]
        InstrumentTester["InstrumentTester.tsx"]
        NotePreviewHook["useMusicNotePreview.ts"]
    end

    subgraph "IPC & Session Layer"
        NotePreviewHelpers["notePreview.ts"]
        MusicSession["musicSession.ts"]
    end

    subgraph "Player & Emulation Runtime"
        Player["player.ts"]
        Emulator["emulator.ts"]
        WasmModule["binjgb.wasm / binjgb.js"]
    end

    UgePlayer -->|"API.music.openMusic"| MusicSession
    InstrumentTester -->|"playPreview"| NotePreviewHook
    NotePreviewHook -->|"playDuty/Wave/Noise"| NotePreviewHelpers
    NotePreviewHelpers -->|"sendToMusicWindow (preview)"| MusicSession
    MusicSession -->|"player.play / player.loadSong"| Player
    Player -->|"emulator.step"| Emulator
    Emulator -->|"Binjgb module calls"| WasmModule
```

**Sources:**
- `src/components/music/UgePlayer.tsx:21-101`
- `src/components/music/helpers/musicSession.ts:22-321`
- `src/components/music/helpers/player.ts:1-244`
- `src/components/music/helpers/emulator.ts:1-309`
- `src/components/music/helpers/notePreview.ts:1-58`
- `src/components/music/hooks/useMusicNotePreview.ts:1-122`
- `src/components/music/form/InstrumentTester.tsx:53-204`

---

## 2. The `binjgb` WebAssembly Emulator Integration

GB Studio embeds the `binjgb` Game Boy emulator compiled to WebAssembly (`binjgb.wasm`) to emulate the DMG sound chip (APU) registers precisely (`hUGETracker` player ROM execution).

### Emulator Controller (`emulator.ts`)
The `createEmulator` function instantiates an `EmulatorController` object that manages the WebAssembly memory heap, lifecycle hooks, and Web Audio API streaming [src/components/music/helpers/emulator.ts:93-309]:

- **Initialization & Memory Allocation**: `init(romData: Uint8Array)` calculates required ROM alignment sizes, allocates a buffer block via `Module._malloc`, copies the ROM into the WebAssembly heap (`Module.HEAP8`), and invokes `Module._emulator_new_simple(...)` [src/components/music/helpers/emulator.ts:170-194].
- **Audio Buffer Streaming**: Audio is pulled from the emulator using `Module._get_audio_buffer_ptr` and `Module._get_audio_buffer_capacity` with an `audioBufferSize` of `2048` samples [src/components/music/helpers/emulator.ts:61-61, 218-222]. Left and right channels are extracted into `Float32Array` buffers and scheduled through an `AudioContext` graph connected to a `masterGain` node [src/components/music/helpers/emulator.ts:63-65, 225-231].
- **Tone & Metronome Support**: The emulator controller provides fallback tone generation (`playTone`) using native `OscillatorNode` and `GainNode` instances for metronome clicks and standalone sound effect tests [src/components/music/helpers/emulator.ts:136-162].
- **Channel Control**: Individual APU channels (Duty 1, Duty 2, Wave, Noise) can be dynamically muted or unmuted via `_set_audio_channel_mute` [src/components/music/helpers/emulator.ts:22-26, 43-43].

```mermaid
title "EmulatorDataFlow"
sequenceDiagram
    participant Player as player.ts
    participant EmuCtrl as emulator.ts (EmulatorController)
    participant Wasm as binjgb.wasm (Module)
    participant Audio as Web Audio API (AudioContext)

    Player->>EmuCtrl: step("run") / step("frame")
    EmuCtrl->>Wasm: _emulator_run_until_f64()
    Wasm-->>EmuCtrl: APU audio registers updated
    EmuCtrl->>Wasm: _get_audio_buffer_ptr()
    Wasm-->>EmuCtrl: Uint8Array PCM audio data
    EmuCtrl->>EmuCtrl: Convert to Float32Array (Channel 0 & 1)
    EmuCtrl->>Audio: Schedule AudioBufferSourceNode
    Audio-->>Speaker: Hardware audio output
```

**Sources:**
- `src/components/music/helpers/emulator.ts:1-309`
- `appData/wasm/binjgb/binjgb.wasm:1-343`

---

## 3. Music Session Protocol & IPC Data Flow

The music editor utilizes a session abstraction (`musicSession.ts`) to manage asynchronous commands between UI views and the underlying audio player runtime.

### Packet Handling (`musicSession.ts`)
The `createMusicSession` factory exposes `open`, `send`, and `subscribe` methods [src/components/music/helpers/musicSession.ts:16-20]. Incoming `MusicDataPacket` actions are processed sequentially:
- `load-song`: Resets the player, loads the incoming `Song` structure, and sets initial playback positions [src/components/music/helpers/musicSession.ts:54-75].
- `play`: Configures metronome status, reset points, and starts tracker playback [src/components/music/helpers/musicSession.ts:79-103].
- `preview`: Dynamically constructs a single-pattern temporary `Song` containing the specific duty, wave, or noise instrument parameters and triggers a note preview [src/components/music/helpers/musicSession.ts:153-198].
- `export-song`: Renders the song into WAV, MP3, or FLAC formats using external encoding modules [src/components/music/helpers/musicSession.ts:199-220].

### Player Runtime (`player.ts`)
The core player (`player.ts`) compiles a specialized driver ROM containing `hUGE` tracker routines and runs a continuous 64Hz `setInterval` step loop to advance the emulator state [src/components/music/helpers/player.ts:152-210]. It manages stereo channel muting/soloing arrays and synchronization callbacks (`onIntervalCallback`) for UI row/sequence tracking [src/components/music/helpers/player.ts:28-33, 59-80, 212-243].

**Sources:**
- `src/components/music/helpers/musicSession.ts:1-321`
- `src/components/music/helpers/player.ts:1-244`
- `src/components/music/UgePlayer.tsx:21-101`
- `src/shared/lib/music/types.ts:1-130`

---

## 4. Note Preview Subsystem

When users interact with the piano roll, tracker grid, or instrument testing panels, the note preview subsystem instantly synthesizes audio feedback without disrupting main song playback.

### Implementation Stack
1. **Instrument Testers & UI Hooks**: `InstrumentTester` and `useMusicNotePreview` watch for parameter modifications or explicit note trigger events [src/components/music/form/InstrumentTester.tsx:53-204, src/components/music/hooks/useMusicNotePreview.ts:102-121].
2. **Throttling**: `playMusicNotePreviewThrottled` applies a 100ms throttle limit with leading and trailing execution edges to prevent audio buffer saturation during rapid editing [src/components/music/hooks/useMusicNotePreview.ts:26-100].
3. **Dispatch Helpers (`notePreview.ts`)**: Depending on the active channel type (Duty 0/1, Wave 2, Noise 3), specific preview dispatch functions (`playDutyNotePreview`, `playWaveNotePreview`, `playNoiseNotePreview`) package the instrument descriptor, frequency/note data, effect codes (`effectCode`, `effectParam`), and dispatch the payload across the IPC/session bridge [src/components/music/helpers/notePreview.ts:1-58].

```mermaid
title "NotePreviewPipeline"
graph LR
    UserAction["User Clicks Note / Test Button"] --> Hook["useMusicNotePreview.ts"]
    Hook --> Throttle["Throttled Preview Scheduler (100ms)"]
    Throttle --> NotePreview["notePreview.ts helpers"]
    NotePreview --> IPC["API.music.sendToMusicWindow"]
    IPC --> MusicSession["musicSession.ts (action: preview)"]
    MusicSession --> PreviewSong["Construct Temporary previewSong"]
    PreviewSong --> Player["player.playPreview()"]
    Player --> PreviewEmu["previewEmulator (binjgb)"]
```

**Sources:**
- `src/components/music/helpers/notePreview.ts:1-58`
- `src/components/music/hooks/useMusicNotePreview.ts:1-122`
- `src/components/music/form/InstrumentTester.tsx:53-204`
- `src/components/music/helpers/player.ts:1-244`

---

