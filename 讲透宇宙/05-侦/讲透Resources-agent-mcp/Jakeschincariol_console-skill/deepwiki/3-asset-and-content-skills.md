<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/console-skill · page 3 Asset and Content Skills · fetched 2026-11-16 -->

# Asset and Content Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console-graphics/SKILL.md](console-graphics/SKILL.md)
- [console-levels/SKILL.md](console-levels/SKILL.md)
- [console-sound/SKILL.md](console-sound/SKILL.md)

</details>



This page provides a high-level overview of the asset and content skills in `console-skill`, which handle graphics, audio, and level/archive data assets for porting PlayStation 2 games via `PS2Recomp`. These skills operate on the user's own extracted disc files, dumping, converting, modifying, and repacking assets so that they can be read directly by the port's runtime without rebuilding an ISO image.

For detailed documentation, refer to the child pages:
- [console-graphics](#3.1) — TIM2 texture conversion, widescreen patch scanning, and GS DMA packet parsing.
- [console-sound](#3.2) — VAG decode/encode via `vag.py`, game audio pipelines, and VAG format references.
- [console-levels](#3.3) — `datascan.py` archive mapping, container formats, and level editing workflows.

---

## 3.1. console-graphics

The `console-graphics` skill manages what the player sees on screen, interacting with textures, widescreen camera adjustments, and Graphics Synthesizer (GS) packet inspection [console-graphics/SKILL.md:4-13](). It converts PS2 `TIM2` textures (`.tm2`) into PNG files for editing, rebuilds them while preserving GS registers and palettes, and inserts modified TIM2 blobs back into game archives [console-graphics/SKILL.md:6-9](). It also scans the main ELF for 4:3 aspect ratio and Field of View (FOV) constants, generating 16:9 patch candidates [console-graphics/SKILL.md:9-10]().

At runtime, generated packets are processed by software rendering components in the port, such as `ps2_frontend.cpp` and `gs_cpu_backend.cpp`, which render primitives using textures and CLUTs loaded from GS memory [console-graphics/SKILL.md:70-74](). Rebuilt textures and patches are stored under `console/textures/` and `console/patches/`, leaving the original disc images untouched [console-graphics/SKILL.md:13]().

For details, see [console-graphics](#3.1).

```mermaid
graph TD
    A["User Extracted Disc"] --> B["tim2.py topng"]
    B --> C["console/textures/png/"]
    C --> D["User Editing"]
    D --> E["tim2.py frompng"]
    E --> F["console/textures/new/"]
    F --> G["Runtime cdRoot"]
    H["widescreen.py scan"] --> I["console/patches/widescreen-try.pnach"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Texture and Widescreen Pipeline Workflow*

Sources:
- `console-graphics/SKILL.md:4-13`
- `console-graphics/SKILL.md:70-74`

---

## 3.2. console-sound

The `console-sound` skill extracts, decodes, replaces, and encodes audio assets, specializing in Sony's SPU2 ADPCM format (`.vag` files and sound banks) [console-sound/SKILL.md:4-8](). Using `vag.py`, it decodes VAG files and sound bank components (`.bd` / `.hd`) into standard 16-bit PCM WAV files, extracts embedded VAG streams from archives, and encodes edited WAV files back into VAG format matching original sample rates, loop points, and size limitations [console-sound/SKILL.md:4-8]().

The decoding logic mirrors the `PS2Recomp` runtime (`ps2_audio_vag.cpp`), ensuring fidelity between original hardware playback and the port [console-sound/SKILL.md:20-21](). Processed and generated audio files are placed under `console/audio/` [console-sound/SKILL.md:7]().

For details, see [console-sound](#3.2).

```mermaid
graph TD
    A["Disc Audio / VAG / .BD"] --> B["vag.py towav / split"]
    B --> C["16-bit PCM WAV"]
    C --> D["Audio Editor / Loop Points"]
    D --> E["vag.py fromwav"]
    E --> F["Rebuilt VAG File"]
    F --> G["Runtime cdRoot / SPU2 Simulation"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Audio Conversion and Repacking Pipeline*

Sources:
- `console-sound/SKILL.md:4-8`
- `console-sound/SKILL.md:20-21`

---

## 3.3. console-levels

The `console-levels` skill maps disc contents, analyzes file entropies and magic numbers, unpacks container formats (such as CRI AFS archives and custom table-of-contents structures), and handles the repacking workflow for modified level data [console-levels/SKILL.md:4-9](). Using `datascan.py`, it inventories directory layouts, reads runtime logs to identify which files are loaded during specific stages, and diffs binary data structures to assist reverse-engineering efforts [console-levels/SKILL.md:4-9]().

When repacking archives (`datascan.py repack`), original alignments and slot sizes are maintained whenever possible, or safely recalculated if modifications expand individual entries, ensuring the runtime can continue loading files seamlessly from the extracted disc folder (`cdRoot`) [console-levels/SKILL.md:22-23,83-88]().

For details, see [console-levels](#3.3).

Sources:
- `console-levels/SKILL.md:4-9`
- `console-levels/SKILL.md:22-23`
- `console-levels/SKILL.md:83-88`

---

## Asset Processing & Pipeline Map

The following diagram maps natural language requests and asset operations to the specific Python tools and codebase entities responsible for executing them across the graphics, sound, and level subsystems.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL1["Dump textures / Repaint"]
        NL2["Rip music / Replace VAG"]
        NL3["Unpack level archive / Map disc"]
    end

    subgraph "Code Entity Space"
        NL1 --> T1["tim2.py"]
        NL2 --> T2["vag.py"]
        NL3 --> T3["datascan.py"]

        T1 --> C1["console-graphics"]
        T2 --> C2["console-sound"]
        T3 --> C3["console-levels"]

        C1 --> R1["ps2_frontend.cpp / gs_cpu_backend.cpp"]
        C2 --> R2["ps2_audio_vag.cpp / ps2_audio.cpp"]
        C3 --> R3["Runtime cdRoot / cdrom0:\\"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Mapping Asset Commands to Code Entities and Runtime Handlers*

Sources:
- `console-graphics/SKILL.md:18,70-74`
- `console-sound/SKILL.md:12,20-21`
- `console-levels/SKILL.md:14,87-88`

---

