<!-- source: DeepWiki mcp.deepwiki.com · repo pmandin/reevengi · page 5 Assets, I/O and Media · fetched 2026-11-16 -->

# Assets, I/O and Media

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/background_tim.c](src/background_tim.c)
- [src/background_tim.h](src/background_tim.h)
- [src/filesystem.c](src/filesystem.c)
- [src/filesystem.h](src/filesystem.h)
- [src/physfsrwops.c](src/physfsrwops.c)
- [src/physfsrwops.h](src/physfsrwops.h)

</details>



The Assets, I/O, and Media subsystem provides the foundation for reading Resident Evil game data across various platforms and formats. It encapsulates filesystem abstraction via PhysicsFS, integration with SDL through custom RWops, background image and palette decoding (such as TIM and BSS), and movie playback handling.

As a parent page, this section offers a high-level architectural view. For deep technical details, refer to the child pages:
- [Virtual Filesystem](#5.1)
- [Background Images and Depackers](#5.2)
- [Movie Playback](#5.3)

---

## 5.1 Virtual Filesystem

The virtual filesystem layer abstracts file access across native host directories and compressed game archives (such as `.PAK`, `.DAT`, or `.ISO` images). Powered by PhysicsFS [src/filesystem.c:2-3] and bridged to SDL via custom `SDL_RWops` helpers [src/physfsrwops.c:1-21], it provides case-insensitive file resolution and unified loading routines.

Archives are mounted dynamically at runtime, allowing the engine to transparently query assets without knowing whether they reside loosely on disk or inside packed containers.

```mermaid
graph TD
    A["ApplicationLayer"] --> B["FS_Load(const char *filename, PHYSFS_sint64 *filelength)"]
    A --> C["FS_makeRWops(const char *filename)"]
    B --> D["PHYSFSEXT_locateCorrectCase(char *filename2)"]
    C --> D
    D --> E["PHYSFS_openRead(const char *filename2)"]
    E --> F["PHYSFSRWOPS_makeRWops(PHYSFS_File *handle)"]
    F --> G["SDL_RWops"]
    
    sub_title["Figure 1: VFS and SDL_RWops Bridge Architecture"]
```
*Sources: `[src/filesystem.c:56-250]()`, `[src/physfsrwops.c:52-229]()`*

For details, see [Virtual Filesystem](#5.1).

---

## 5.2 Background Images and Depackers

Resident Evil static pre-rendered backgrounds are stored in custom image containers—primarily PlayStation TIM files [src/background_tim.h:26-44] or BSS formats—often requiring specialized palette conversions, bit-depth handling (4-bit, 8-bit, 15-bit, or 24-bit) [src/background_tim.c:71-91], and MDEC/VLC/IDCT block depacking. 

The loader parses file headers, manages color palettes, handles surface creation via SDL [src/background_tim.c:129], and prepares raw pixel data for ingestion by the active video renderer backend.

```mermaid
graph TD
    A["SDL_RWops *src"] --> B["background_tim_load(SDL_RWops *src, int row_offset)"]
    B --> C["SDL_RWread header & tim_header_t"]
    C --> D{"tim_header.type"}
    D -->|TIM_TYPE_BPP4| E["Decode 4-bit Palette & Pixels"]
    D -->|TIM_TYPE_BPP8| F["Decode 8-bit Palette & Pixels"]
    D -->|TIM_TYPE_BPP15| G["Decode 15-bit Direct Color"]
    E --> H["SDL_CreateRGBSurface(...)"]
    F --> H
    G --> H
    H --> I["SDL_Surface *surface"]

    sub_title["Figure 2: TIM Background Loading Pipeline"]
```
*Sources: `[src/background_tim.c:36-247]`, `[src/background_tim.h:21-55]`*

For details, see [Background Images and Depackers](#5.2).

---

## 5.3 Movie Playback

The movie playback subsystem manages full-motion video (FMV) streams commonly found in Resident Evil titles. It interfaces with FFmpeg for container demuxing and video decoding, implementing custom input/output hooks to feed sector-based CD streams and presenting decoded frames through SDL or OpenGL display contexts.

For details, see [Movie Playback](#5.3).

---

