<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/xboxrecomp · page 7 Audio: APU and DirectSound · fetched 2026-11-16 -->

# Audio: APU and DirectSound

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/apu/apu_core.c](src/apu/apu_core.c)
- [src/apu/apu_mmio_hook.c](src/apu/apu_mmio_hook.c)
- [src/audio/CMakeLists.txt](src/audio/CMakeLists.txt)
- [src/audio/README.md](src/audio/README.md)
- [src/audio/dsound_xbox.h](src/audio/dsound_xbox.h)
- [src/input/CMakeLists.txt](src/input/CMakeLists.txt)
- [src/input/xinput_device.c](src/input/xinput_device.c)

</details>



The Xbox audio subsystem in `xboxrecomp` is implemented through two primary libraries: `xbox_apu` and `xbox_dsound`. Together, they provide a complete emulation of the Xbox MCPX Audio Processing Unit (APU) and a high-level compatibility layer for the Xbox-specific DirectSound COM interfaces.

### Architecture Overview

The system operates on two levels. Low-level hardware access is handled by the APU emulator, which simulates the Voice Processor (VP) and Global Processor (GP/DSP). High-level game code typically interacts with the DirectSound API, which `xboxrecomp` implements as a wrapper around a software mixer backend.

#### System Component Map
The following diagram illustrates the relationship between the hardware emulation registers, the software mixer, and the host audio APIs.

```mermaid
graph TD
    subgraph "Game Space (x86)"
        DS8["IDirectSound8 Interface"]
        DSB8["IDirectSoundBuffer8 Interface"]
        MMIO["MMIO Register Access (0xFE800000)"]
    end

    subgraph "xbox_dsound"
        DS_DEV["dsound_device.c"]
        DS_TYPE["dsound_xbox.h"]
    end

    subgraph "xbox_apu (Backend)"
        CORE["apu_core.c (MCPXAPUState)"]
        MIXER["Software Mixer (apu_mixer_*)"]
        HOOK["apu_mmio_hook.c (VEH Decoder)"]
        XA2["apu_xaudio2.h / .cpp"]
    end

    DS8 --> DS_DEV
    DSB8 --> DS_DEV
    DS_DEV --> MIXER
    MMIO --> HOOK
    HOOK --> CORE
    MIXER --> XA2
    CORE --> XA2
    XA2 --> Host["Host Audio (XAudio2 / waveOut)"]
```
**Sources:** [src/audio/dsound_xbox.h:30-33](), [src/audio/README.md:49-62](), [src/apu/apu_mmio_hook.c:23-25](), [src/apu/apu_core.c:180-192]()

---

### MCPX APU Emulation

The `xbox_apu` library provides a standalone emulation of the MCPX APU hardware, largely derived from the `xemu` project. It maintains the hardware state in the `MCPXAPUState` structure [src/apu/apu_core.c:33]().

*   **MMIO Interception**: Access to the APU register range (`0xFE800000`) is intercepted using a Vectored Exception Handler (VEH) and an x86-64 instruction decoder [src/apu/apu_mmio_hook.c:24-25](). This routes reads and writes to `mcpx_apu_read` and `mcpx_apu_write` [src/apu/apu_core.c:83-140]().
*   **Voice Processor (VP)**: Simulates the hardware's ability to decode PCM and ADPCM samples across 64-256 voices.
*   **Software Mixer**: Provides a fallback path for games that bypass DirectSound or for internal system sounds. It renders audio into 256-sample frames at 48kHz [src/apu/apu_core.c:167-171]().

For details, see [MCPX APU Emulation](#7.1).

**Sources:** [src/apu/apu_core.c:22-48](), [src/apu/apu_mmio_hook.c:7-19]()

---

### DirectSound Compatibility Layer

The `xbox_dsound` library implements the Xbox-specific version of the DirectSound8 COM interfaces. While similar to the PC version, it includes several Xbox-only extensions that are critical for game compatibility.

| Feature | Description | Code Entity |
| :--- | :--- | :--- |
| **MixBins** | Routing audio to specific hardware submixes (Front L/R, Center, LFE, etc.) | `DSBUFFERDESC.dwMixBinMask` [src/audio/dsound_xbox.h:44]() |
| **Buffer Data** | Direct pointer access to PCM data without copying | `SetBufferData` [src/audio/dsound_xbox.h:151]() |
| **3D Audio** | Hardware-accelerated HRTF and I3DL2 reverb settings | `DS3DBUFFER` [src/audio/dsound_xbox.h:62-73]() |
| **Streaming** | Native support for streaming buffers with callbacks | `IDirectSoundStream` [src/audio/dsound_xbox.h:32]() |

The implementation maps `IDirectSoundBuffer8` objects directly to APU mixer voice slots [src/audio/README.md:49-54](). When a game calls `Play()`, the compatibility layer triggers the underlying `apu_mixer` to begin processing the buffer [src/audio/README.md:59-61]().

For details, see [DirectSound Compatibility Layer](#7.2).

**Sources:** [src/audio/dsound_xbox.h:117-134](), [src/audio/dsound_xbox.h:144-169](), [src/audio/README.md:120-130]()

---

### Audio Backend (XAudio2 / waveOut)

The final stage of the audio pipeline is the host output backend. `xboxrecomp` prefers **XAudio2** for its low latency and native support for 3D spatialization features [src/apu/apu_core.c:188-190]().

If XAudio2 is unavailable (e.g., on certain Linux configurations or older Windows environments), the system falls back to the **waveOut** API [src/apu/apu_core.c:192-203](). The backend maintains a ring of buffers (default 4 buffers of 2048 samples each) to ensure glitch-free playback [src/apu/apu_core.c:165-166]().

#### Audio Data Flow
```mermaid
sequenceDiagram
    participant G as Game Code
    participant DS as xbox_dsound
    participant M as APU Mixer
    participant H as Host Backend (XAudio2)

    G->>DS: IDirectSoundBuffer8::SetBufferData(ptr)
    DS->>M: apu_mixer_alloc_voice()
    G->>DS: IDirectSoundBuffer8::Play()
    M->>M: Process PCM/ADPCM
    M->>H: Submit 48kHz Frame
    H->>Speakers: Audio Output
```
**Sources:** [src/apu/apu_core.c:194-201](), [src/audio/README.md:52-61]()

**Sources:**
- `src/apu/apu_core.c:31-205`
- `src/apu/apu_mmio_hook.c:13-154`
- `src/audio/dsound_xbox.h:30-173`
- `src/audio/README.md:47-130`
- `src/audio/CMakeLists.txt:1-11`

---

