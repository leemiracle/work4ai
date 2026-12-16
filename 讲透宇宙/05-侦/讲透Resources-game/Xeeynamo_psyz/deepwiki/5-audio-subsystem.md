<!-- source: DeepWiki mcp.deepwiki.com · repo Xeeynamo/psyz · page 5 Audio Subsystem · fetched 2026-11-16 -->

# Audio Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp/src/libsnd/libsnd_private.h](decomp/src/libsnd/libsnd_private.h)
- [psyz/CMakeLists.txt](psyz/CMakeLists.txt)
- [psyz/include/libsnd.h](psyz/include/libsnd.h)
- [psyz/include/libspu.h](psyz/include/libspu.h)
- [psyz/include/psyz/assert.h](psyz/include/psyz/assert.h)
- [psyz/src/platform/sdl3_audio.c](psyz/src/platform/sdl3_audio.c)
- [psyz/src/psyz/libsnd.c](psyz/src/psyz/libsnd.c)
- [psyz/src/psyz/libspu.c](psyz/src/psyz/libspu.c)
- [psyz/src/psyz/psyz_spu.c](psyz/src/psyz/psyz_spu.c)
- [psyz/tests/test_libspu.cpp](psyz/tests/test_libspu.cpp)

</details>



The PSY-Z Audio Subsystem provides a multi-layered emulation of the PlayStation 1 sound stack. It ranges from low-level SPU hardware register emulation to high-level MIDI-like sequencing and CD-DA playback, eventually outputting through a modern SDL3 or platform-native audio backend.

### System Architecture

The audio stack is divided into four distinct layers that mirror the original hardware and software relationship:

1.  **Sequencer Layer (`libsnd`)**: Handles high-level MIDI-style sequencing, VAB bank management, and the Sound Virtual Machine (SVM).
2.  **Hardware API Layer (`libspu`)**: Provides the public interface for voice attributes, SPU RAM management, and reverb control.
3.  **Emulation Core (`psyz_spu`)**: A software-based 24-voice SPU emulator that performs ADPCM decoding, Gaussian interpolation, and ADSR envelope processing.
4.  **Backend Layer (`sdl3_audio`)**: Bridges the emulator's sample output to the host system's audio hardware.

### Audio Data Flow

The following diagram illustrates how audio data moves from high-level sequence commands down to the final PCM output.

**Audio Pipeline Overview**
```mermaid
graph TD
    subgraph "High-Level Logic (libsnd)"
        [libsnd_API] --> ["Sound Virtual Machine (SVM)"]
        ["SVM"] --> ["SeqStruct (Sequencer)"]
    end

    subgraph "Hardware Abstraction (libspu)"
        ["SeqStruct (Sequencer)"] --> [libspu_API]
        [libspu_API] --> ["SPU Register Map (SPU_RXX)"]
    end

    subgraph "Emulation Core (psyz_spu)"
        ["SPU Register Map (SPU_RXX)"] --> ["VoiceState (24 Voices)"]
        ["VoiceState (24 Voices)"] --> ["ADPCM Decoder"]
        ["ADPCM Decoder"] --> ["Gaussian Interpolator"]
        ["Gaussian Interpolator"] --> ["ADSR State Machine"]
        ["CD Audio Ring Buffer"] --> ["Mixer"]
        ["ADSR State Machine"] --> ["Mixer"]
    end

    subgraph "Output Backend (SDL3)"
        ["Mixer"] --> ["audio_callback"]
        ["audio_callback"] --> ["SDL_AudioStream"]
    end
```
**Sources:** [psyz/src/platform/sdl3_audio.c:14-33](), [psyz/src/psyz/psyz_spu.c:88-128](), [psyz/src/psyz/libsnd.c:39-58]().

---

### Component Overview

#### [SPU Emulation Core (psyz_spu)](#5.1)
The core emulator [psyz/src/psyz/psyz_spu.c:1-162]() implements the 24-voice hardware SPU. It handles the low-level heavy lifting, including decoding 16-byte ADPCM blocks into 28 samples [psyz/src/psyz/psyz_spu.c:41-72]() and applying Gaussian interpolation using the `spu_gauss_tbl` [psyz/src/psyz/psyz_spu.c:6-7](). It also manages the ADSR envelope state machine (`AdsrState`) [psyz/src/psyz/psyz_spu.c:80-86]().

For details, see [SPU Emulation Core (psyz_spu)](#5.1).

#### [Sound Library (libsnd) & Sequencer](#5.2)
`libsnd` is the high-level sequencer library. It manages `SeqStruct` objects [decomp/src/libsnd/libsnd_private.h:43-98]() for MIDI-like playback and uses a Sound Virtual Machine (SVM) to translate sequence events into SPU register writes. The library handles VAB (Voice Bank) headers and program attributes [psyz/include/libsnd.h:176-183]().

For details, see [Sound Library (libsnd) & Sequencer](#5.2).

#### [SPU Register API (libspu) & SDL3 Audio Backend](#5.3)
This layer provides the standard `libspu.h` API used by games. It maps API calls to the internal `SPU_RXX` register structure [psyz/src/psyz/libspu.c:6-10](). The `sdl3_audio` backend uses an asynchronous callback (`audio_callback`) [psyz/src/platform/sdl3_audio.c:14-33]() to pull samples from the SPU at the required sample rate (44100Hz).

For details, see [SPU Register API (libspu) & SDL3 Audio Backend](#5.3).

---

### Code Entity Mapping

The following diagram bridges the conceptual audio subsystems to the specific data structures and files in the codebase.

**System to Code Entity Mapping**
```mermaid
classDiagram
    class libsnd {
        +SeqStruct _ss_score
        +SndSeqTickEnv _snd_seq_tick_env
        +SsInit()
        +SsSeqOpen()
    }
    class libspu {
        +SPU_RXX _spu_RXX
        +SpuInit()
        +SpuSetVoiceAttr()
    }
    class psyz_spu {
        +VoiceState voice[24]
        +spu_adpcm_decode_block()
        +Psyz_SpuPullSamples()
    }
    class sdl3_audio {
        +SDL_AudioStream sdl_stream
        +audio_callback()
        +Psyz_AudioInit()
    }

    libsnd ..> libspu : "Calls API"
    libspu ..> psyz_spu : "Writes Registers"
    psyz_spu <.. sdl3_audio : "Pulls PCM Samples"
```
**Sources:** [psyz/src/psyz/libsnd.c:17-48](), [psyz/src/psyz/libspu.c:6-8](), [psyz/src/psyz/psyz_spu.c:108-120](), [psyz/src/platform/sdl3_audio.c:9-33]().

### Audio Specifications

| Feature | Specification | Implementation Note |
| :--- | :--- | :--- |
| **Channels** | 24 Voices + CD-DA | Managed in `VoiceState` array [psyz/src/psyz/psyz_spu.c:120]() |
| **Sample Rate** | 44100 Hz | Defined as `PSYZ_SPU_SAMPLE_RATE` [psyz/src/platform/sdl3_audio.c:51]() |
| **Format** | 16-bit PCM Stereo | `SDL_AUDIO_S16` [psyz/src/platform/sdl3_audio.c:49]() |
| **SPU RAM** | 512 KB | `PSYZ_SPU_RAM_SIZE` [psyz/src/psyz/psyz_spu.c:112]() |
| **Interpolation** | 4-point Gaussian | `spu_gauss.h` lookup table [psyz/src/psyz/psyz_spu.c:6]() |
| **CD Audio** | XA-ADPCM / CD-DA | Refilled via `Psyz_CdPullSamples` into ring buffer [psyz/src/psyz/psyz_spu.c:122-125]() |

**Sources:** [psyz/src/psyz/psyz_spu.c:112-125](), [psyz/src/platform/sdl3_audio.c:48-52]().

---

