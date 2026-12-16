<!-- source: DeepWiki mcp.deepwiki.com · repo pmandin/reevengi · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [ChangeLog](ChangeLog)
- [NEWS](NEWS)
- [README](README)
- [configure.ac](configure.ac)
- [src/g_common/game.c](src/g_common/game.c)
- [src/g_common/game.h](src/g_common/game.h)
- [src/g_common/room.c](src/g_common/room.c)
- [src/g_common/room.h](src/g_common/room.h)
- [src/g_re2/rdt_msg.c](src/g_re2/rdt_msg.c)
- [src/g_re2/rdt_msg.h](src/g_re2/rdt_msg.h)
- [src/g_re2/rdt_scd.c](src/g_re2/rdt_scd.c)
- [src/g_re2/rdt_scd.h](src/g_re2/rdt_scd.h)
- [src/g_re2/rdt_scd_dump.c](src/g_re2/rdt_scd_dump.c)
- [src/g_re2/rdt_scd_dump.h](src/g_re2/rdt_scd_dump.h)
- [src/g_re2/scd2.xml](src/g_re2/scd2.xml)
- [src/r_soft/draw.c](src/r_soft/draw.c)
- [src/r_soft/draw.h](src/r_soft/draw.h)
- [src/r_soft/draw_sbuffer.c](src/r_soft/draw_sbuffer.c)
- [src/view_background.h](src/view_background.h)
- [src/view_movie.c](src/view_movie.c)
- [src/view_movie.h](src/view_movie.h)
- [src/view_movie_sdl2.c](src/view_movie_sdl2.c)
- [vs2005/config.h](vs2005/config.h)

</details>



## Purpose and Scope
This page provides precise technical definitions for domain-specific terms, file formats, rendering structures, and subsystem flags used across the `reevengi` codebase. Each entry details its role, data flow, and direct source code file pointers.

---

## Technical Definitions (A-Z)

### ADT
A specialized asset container format utilized in Resident Evil 2 for grouping data files.
* **Sources:** `ChangeLog:1-137`

### AOT (Area of Trigger)
Script trigger zones embedded within room definitions that handle interactive elements such as doors, item pickups, and scripted event boundaries.
* **Sources:** `src/g_common/room.h:120-134`

### ARD
Archive container format used in Resident Evil 3 to pack room scripts, layouts, and associated resources.
* **Sources:** `configure.ac:1-239`

### Bit Arrays
Global and room-specific bit flags tracked by the SCD runtime interpreter to manage game states (e.g., character selection, difficulty, door unlocks, puzzle states).
* **Sources:** `src/g_re2/rdt_scd_dump.c:69-121`

### BSS
Background segment/surface graphic format or chunk processed during background loading routines.
* **Sources:** `README:1-162`

### Camswitch (Camera Switch)
Spatial transition triggers defined within rooms that switch the active fixed camera angle when the player crosses specific boundary coordinates.
* **Sources:** `src/g_common/room.h:86-90`, `src/g_common/room.c:110`

### Dirty Rects
A software rendering optimization technique tracking modified screen regions (`dirty_rects.h`) to restrict pixel copying and redraw operations only to updated areas.
* **Sources:** `src/r_soft/draw_sbuffer.c:35-36`

### Emul_cd (CD Sector Emulation)
Emulation layer for raw CD-ROM sector reads (`RAW_CD_SECTOR_SIZE`, `DATA_CD_SECTOR_SIZE`) required when streaming movie data or reading from uncompressed image sectors.
* **Sources:** `src/view_movie.c:72-79`, `src/view_movie.c:122-123`

### EMD
Entity Model Data; the 3D model format used for characters, enemies, and interactive objects across Resident Evil titles, combining a bone hierarchy (`render_skel`) with geometry meshes (`render_mesh`).
* **Sources:** `src/g_common/game.c:38-40`, `ChangeLog:46-47`

### MDEC
Macroblock Decoder; the PlayStation hardware-accelerated video decoding format used for `.STR` movie files.
* **Sources:** `src/view_movie.c:72-97`

### PAK
Archive container format used across Resident Evil 1, 2, and 3 to bundle game assets into single file structures.
* **Sources:** `ChangeLog:1-137`

### Perscorr (Perspective Correction)
Texture mapping perspective correction modes (`PERSCORR_LINE`, `PERSCORR_P16`, `PERSCORR_PIX`, `NO_PERSCORR`) applied during software span rasterization.
* **Sources:** `src/r_soft/draw_sbuffer.c:198-232`

### PhysFS (PhysicsFS)
Virtual filesystem abstraction library used throughout the engine for unified file access, case-insensitive path resolution, and archive mounting.
* **Sources:** `configure.ac:143-178`, `README:28-32`

### RDT (Room Description Table)
The core room file format container (`room_t`) holding headers, camera definitions (`room_camera_t`), background images, background masks (`bg_mask`), collision data, and bytecode scripts (`cur_inst`).
* **Sources:** `src/g_common/room.h:54-147`, `src/g_common/room.c:138-171`

### Render Objects (`render_skel`, `render_mesh`, `render_texture`)
Shared rendering abstractions: `render_skel` manages bone transform hierarchies, `render_mesh` holds polygon primitives and vertex lists, and `render_texture` wraps image surfaces for video backends.
* **Sources:** `src/g_common/game.c:38-40`, `src/g_common/room.h:78-79`

### Rofs
Resident Evil 3 PC archive file format (`rofs<n>.dat`) mounted via PhysicsFS using specialized path patches.
* **Sources:** `README:28-32`, `ChangeLog:131-133`

### SCD (Scenario Code / Room Script)
Bytecode format interpreted by room scripts (`ROOM_SCRIPT_INIT`, `ROOM_SCRIPT_RUN`) to control room logic, entity spawning, and event triggers.
* **Sources:** `src/g_common/room.h:26-28`, `src/g_common/room.h:109-118`, `src/g_re2/rdt_scd_dump.c:139-196`

### SBuffer (Span Buffer Rasterizer)
Software rendering rasterization engine utilizing scanline segments (`sbuffer_segment_t`) and span lists (`sbuffer_span_t`) for z-tested polygon drawing.
* **Sources:** `src/r_soft/draw_sbuffer.c:68-86`, `src/r_soft/draw_sbuffer.c:128-152`

### SLD
Stage layout data container files used in Resident Evil 3 to organize room networks and stage properties.
* **Sources:** `configure.ac:1-239`

### Stage / Room / Camera
The primary hierarchical indices of the game world: `stage` represents a chapter or zone (1–7), `room` identifies a specific room within that stage, and `camera` selects a fixed viewpoint matrix inside that room.
* **Sources:** `src/g_common/room.h:60`, `src/g_common/room.h:81-84`, `src/g_common/game.c:101-103`

### STR_MAGIC
Magic number constant (`0x60010180`) identifying PlayStation movie stream sector headers.
* **Sources:** `src/view_movie.c:80`

### TIM
PlayStation (PS1) image and texture container format used for background backgrounds and UI elements.
* **Sources:** `README:1-162`

### VLC
Variable Length Coding / Huffman decoding routines used alongside MDEC for stream decompression during movie playback.
* **Sources:** `src/view_movie.c:33-42`

### Xml2scd
Code generator tool that translates XML instruction definitions (`scd2.xml`) into generated C header types, enums, and length tables.
* **Sources:** `ChangeLog:4-5`, `configure.ac:238-240`, `src/g_re2/scd2.xml:1-17`

---

## Subsystem Architecture Mappings

### Diagram: Rendering and Rasterization Architecture
```mermaid
graph TD
  A["Natural Language: SBuffer"] --> B["Code: draw_init_sbuffer"]
  A2["Natural Language: Perscorr"] --> C["Code: draw.correctPerspective"]
  A3["Natural Language: Dirty Rects"] --> D["Code: dirty_rects.h"]
  B --> E["Code: sbuffer_row_t"]
  C --> F["Code: PERSCORR_LINE / PERSCORR_P16 / PERSCORR_PIX"]
  E --> G["Code: gen_seg_spans_ztest"]
  
  subsources["Sources: src/r_soft/draw_sbuffer.c, src/r_soft/dirty_rects.h"]
  style subsources stroke-width:0px
```
* **Sources:** `src/r_soft/draw_sbuffer.c:35-152`, `src/r_soft/draw_sbuffer.c:198-232`

### Diagram: Game World and Room Management
```mermaid
graph TD
  NL1["Natural Language: RDT"] --> C1["Code: room_t"]
  NL2["Natural Language: SCD Script"] --> C2["Code: rdt2_scd_scriptDump"]
  NL3["Natural Language: Camswitch"] --> C3["Code: room_camswitch_init"]
  NL4["Natural Language: Stage/Room/Camera"] --> C4["Code: game_t.num_stage / room.num_cameras"]

  C1 --> C5["Code: room_ctor"]
  C2 --> C6["Code: scriptExecInst"]
  C3 --> C7["Code: checkCamSwitch"]
  C4 --> C8["Code: setRoom"]

  subsources["Sources: src/g_common/room.h, src/g_common/game.c, src/g_re2/rdt_scd_dump.c"]
  style subsources stroke-width:0px
```
* **Sources:** `src/g_common/room.h:54-147`, `src/g_common/room.c:76-120`, `src/g_common/game.c:101-208`, `src/g_re2/rdt_scd_dump.c:139-196`