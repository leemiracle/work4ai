<!-- source: DeepWiki mcp.deepwiki.com · repo mstan/segagenesisrecomp · page 4 Sega CD Backend · fetched 2026-11-16 -->

# Sega CD Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SEGA_CD_BACKEND.md](docs/SEGA_CD_BACKEND.md)
- [runner/cd/catalog_lookup.h](runner/cd/catalog_lookup.h)
- [runner/cd/machine.c](runner/cd/machine.c)
- [runner/cd/z80_native.c](runner/cd/z80_native.c)
- [runner/cd/z80_native.h](runner/cd/z80_native.h)
- [tests/segacd/CMakeLists.txt](tests/segacd/CMakeLists.txt)
- [tests/segacd/machine_test.c](tests/segacd/machine_test.c)

</details>



The Sega CD backend provides Mega-CD emulation and native execution support within the `segagenesisrecomp` ecosystem. It coordinates dual 68000 processors (Main and Sub), integrates hardware ASIC devices (CDD, CDC, RF5c164 PCM, graphics stamp/fader), processes disc image media, and runs statically recompiled native programs such as *Sonic CD* (`docs/SEGA_CD_BACKEND.md:1-15`). 

As a parent page, this document outlines the high-level subsystems of the Sega CD architecture. For detailed technical implementations, refer to the child pages linked throughout this overview.

---

## 4.1 Dual-68000 Coordinator and Machine

The core of the Sega CD architecture is the concurrent execution of two 68000 microprocessors: the Genesis Main 68000 and the Sega CD Sub 68000. These processors run on distinct time domains and synchronize through `SegaCDCoordinator` [`runner/cd/segacd_coordinator.c:1-50`] and `SegaCDMachine` [`runner/cd/machine.c:1-76`]. 

The coordinator manages inter-processor communication, bus arbitration, shared RAM access contention, and wait states when the Sub CPU accesses Main resources or vice versa. The machine scheduler coordinates per-scanline timing, VDP interrupts, and deferred raster rendering to optimize performance without violating hardware clock phasing [`runner/cd/machine.c:77-162`].

```mermaid
graph TD
    subgraph "Execution Machine"
        M["SegaCDMachine" "runner/cd/machine.c"]
        C["SegaCDCoordinator" "runner/cd/segacd_coordinator.c"]
        Z["SegaCDZ80" "runner/cd/z80_native.c"]
    end
    subgraph "Timelines"
        T0["Main68000Time"]
        T1["Sub68000Time"]
        T2["Z80Time"]
    end
    M --> C
    C --> T0
    C --> T1
    C --> T2
```
*Figure 4.1: Coordinator and Machine Architecture.*

**Sources:** `runner/cd/machine.c:48-162`, `runner/cd/z80_native.c:32-50`, `docs/SEGA_CD_BACKEND.md:104-110`

For detailed timing, clock ratios, IRQ arbitration, and bus bindings, see [Dual-68000 Coordinator and Machine](#4.1).

---

## 4.2 Sega CD Devices

Sega CD peripheral hardware is modeled as an array of discrete device modules integrated into the system bus. These include the CD Drive Processor (CDD), CD Controller (CDC), Ricoh RF5c164 PCM sound chip, CDDA audio streaming, hardware fader, graphics stamp ASIC, and internal DMA engines (`tests/segacd/CMakeLists.txt:15-15`).

Each device runs unit tests verifying register compliance, DMA block transfers, and memory mapping correctness under both scalar execution and recompiled native drivers (`tests/segacd/CMakeLists.txt:24-101`).

```mermaid
graph LR
    Bus["SystemBus" "runner/cd/segacd.c"] --> CDD["CDD" "runner/cd/cdd.c"]
    Bus --> CDC["CDC" "runner/cd/cdc.c"]
    Bus --> PCM["RF5c164" "runner/cd/rf5c164.c"]
    Bus --> Stamp["StampASIC" "runner/cd/stamp.c"]
    Bus --> Fader["Fader" "runner/cd/fader.c"]
    Bus --> DMA["DMA" "runner/cd/dma.c"]
```
*Figure 4.2: Sega CD Hardware Device Topography.*

**Sources:** `tests/segacd/CMakeLists.txt:15-102`

For register behaviors, sample buffers, and unit test harnesses, see [Sega CD Devices](#4.2).

---

## 4.3 Disc Media and Image Handling

Disc input handling supports proprietary SGCD formats, ISO/BIN/CUE track layouts, raw sector parsing, and disc image mounting/validation (`tests/segacd/CMakeLists.txt:102-129`). The media layer verifies track sectors, manages subcode data, and extracts owned media assets during build and packaging stages.

**Sources:** `tests/segacd/CMakeLists.txt:102-129`

For sector layouts, validation hashes, and media extraction tooling, see [Disc Media and Image Handling](#4.3).

---

## 4.4 Native Catalogs and Standalone Programs

Native execution relies on step-module catalogs (`catalog_lookup.h`) that map guest program counters to recompiled native C functions. The lookup cache accelerates immutable descriptor discovery while preserving live execution guards (`runner/cd/catalog_lookup.h:1-83`). Standalone program wiring manages BIOS identification, disc acceptance, and entry point routing for target titles like *Sonic CD*.

```mermaid
graph TD
    PC["GuestPC" "runner/cd/catalog_lookup.h"] --> Lookup["segacd_catalog_execute" "runner/cd/catalog_lookup.h"]
    Lookup --> Cache{"CacheHit?"}
    Cache -- Yes --> Fast["ExecuteCachedEntry"]
    Cache -- No --> Slow["segacd_catalog_execute_slow" "runner/cd/catalog_lookup.h"]
    Slow --> Mod["M68kStepModule" "runner/cd/catalog_lookup.h"]
```
*Figure 4.4: Catalog Lookup and Native Dispatch Flow.*

**Sources:** `runner/cd/catalog_lookup.h:1-83`

For catalog compaction, cache slot indexing, and standalone BIOS wiring, see [Native Catalogs and Standalone Programs](#4.4).

---

## 4.5 Sega CD Presentation, Audio Mix and Sonic CD Renderer

Audio and visual presentation layer modules handle raw internal audio mixing (`audio_mix.c`, `audio_native.c`), backup RAM persistence, and game-specific rendering pipelines (`tests/segacd/CMakeLists.txt:74-84`). For *Sonic CD*, specialized scene, culling, and view modules manage widescreen projection extensions and background plane composition on top of the base VDP output (`tests/segacd/CMakeLists.txt:35-37`, `runner/cd/machine.c:31-76`).

```mermaid
graph TD
    Subsys["SegaCDPresentation" "runner/cd/machine.c"] --> Render["sonic_cd_render" "runner/cd/sonic_cd_render.c"]
    Subsys --> Scene["sonic_cd_scene" "runner/cd/sonic_cd_scene.c"]
    Subsys --> AudioMix["audio_mix" "runner/cd/audio_mix.c"]
    Subsys --> AudioNative["audio_native" "runner/cd/audio_native.c"]
    Render --> Canvas["PixelCanvas" "runner/cd/machine.c"]
    AudioMix --> Output["HostAudioBuffer"]
```
*Figure 4.5: Presentation and Audio Mix Pipeline.*

**Sources:** `runner/cd/machine.c:31-76`, `tests/segacd/CMakeLists.txt:35-84`

For presentation UI, backup RAM interfaces, audio mixing, and Sonic CD widescreen rendering modules, see [Sega CD Presentation, Audio Mix and Sonic CD Renderer](#4.5).

---

## 4.6 Sega CD Debugging and Packaging

Debugging infrastructure includes instrumentation hooks (`cd/debug.c`), coordinator verification suites, and adversarial review capture logs (`docs/SEGA_CD_BACKEND.md:38-40`). Packaging pipelines automate Windows portable build distribution and asset verification for native *Sonic CD* configurations (`docs/SEGA_CD_BACKEND.md:12-14`).

**Sources:** `docs/SEGA_CD_BACKEND.md:12-40`

For debugging instrumentation, test assertions, and packaging scripts, see [Sega CD Debugging and Packaging](#4.6).

---

