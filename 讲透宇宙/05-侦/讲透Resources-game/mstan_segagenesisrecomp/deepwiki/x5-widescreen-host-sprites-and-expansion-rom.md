<!-- source: DeepWiki mcp.deepwiki.com · repo mstan/segagenesisrecomp · extra page Widescreen, Host Sprites and Expansion ROM · fetched 2026-11-16 -->

# Widescreen, Host Sprites and Expansion ROM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WIDESCREEN_ISSUES.md](WIDESCREEN_ISSUES.md)
- [docs/EXPANSION_ROM.md](docs/EXPANSION_ROM.md)
- [runner/video/genesis_expansion.h](runner/video/genesis_expansion.h)
- [runner/video/genesis_machine.c](runner/video/genesis_machine.c)
- [runner/video/genesis_vdp.c](runner/video/genesis_vdp.c)
- [runner/video/genesis_vdp.h](runner/video/genesis_vdp.h)
- [tests/runtime/vdp_host_sprite_test.c](tests/runtime/vdp_host_sprite_test.c)

</details>



## Purpose and Scope
This section covers presentation-only extensions to the Sega Genesis VDP (`315-5313`) and system bus architecture implemented in `segagenesisrecomp`. These features extend the native hardware capabilities without breaking the clean-room VDP execution model or simulation determinism. Topics include the widescreen rendering canvas and injection model, additive host sprite and host palette layers, optional expansion ROM mapping (`$400000-$7FFFFF`), and documented widescreen edge cases or known issues.

Sources:
- `runner/video/genesis_vdp.h:1-20`
- `runner/video/genesis_expansion.h:1-17`
- `docs/EXPANSION_ROM.md:1-32`
- `WIDESCREEN_ISSUES.md:1-17`

---

## 1. Widescreen Canvas and Post-Patch Injection Architecture
The widescreen subsystem employs a PSX-style **post-patch injection** refactor where the original, unmodified ROM is recompiled, and widescreen expansion is handled via recompiler `[[widescreen_site]]` injections that read a runtime margin variable (`g_ws_margin`). The rendering canvas accommodates H40 extended widths up to `GVDP_MAX_WIDTH` (512 pixels, allowing 320 active pixels plus up to 96 pixels of widescreen margin/side padding) [runner/video/genesis_vdp.h:28-35]().

Non-gameplay screens or letterboxing regions make use of the widescreen pillarbox bar sentinel (`GVDP_WS_BAR_INDEX`), a synthetic palette index mapped to opaque black by the display path [runner/video/genesis_vdp.h:44-50]().

```mermaid
graph TD
    subgraph "Recompiler / Code Generation"
        R["ROM Image"] -->|Injects| W["[[widescreen_site]]"]
        W -->|Reads| M["g_ws_margin"]
    end
    subgraph "Runtime Video Pipeline"
        M -->|Configures width| V["GVDP Scanline Renderer"]
        V -->|Emits Indices| B["GVDP_WS_BAR_INDEX (Pillarbox)"]
        V -->|Emits CRAM Indices| P["GVDP_TOTAL_PALETTE"]
        V -->|Composites| O["Output ARGB Frame Buffer"]
    end
```
*Figure 1: Widescreen Injection and Canvas Data Flow.*

Sources:
- `runner/video/genesis_vdp.h:28-55`
- `WIDESCREEN_ISSUES.md:1-17`

---

## 2. Host Sprites and Host Palette Layering
Host sprites are additive actors that a game or runtime extension draws from custom pattern data into the sprite layer immediately *after* every standard hardware SAT sprite. This preserves native sprite precedence, plane priorities, mid-frame palette swaps, and hardware shadow/highlight effects [runner/video/genesis_vdp.h:115-122]().

The host sprite contract relies on the `GVDPSpriteLayer` structure and `GVDPHostSprites` callback, registered via `gvdp_set_host_sprites` [runner/video/genesis_vdp.h:123-131](). For independent color definitions, host palettes are managed via `gvdp_set_host_palette` using a dedicated index block starting at `GVDP_HOST_PALETTE_BASE` [runner/video/genesis_vdp.h:51-55]().

```mermaid
graph TD
    subgraph "Host Sprite Integration"
        S["gvdp_render_scanline"] -->|Renders Native SAT Sprites| L["GVDPSpriteLayer"]
        CB["GVDPHostSprites Callback"] -->|Evaluates opaque[x] == 0| L
        L -->|Applies Priority| H["High/Low Priority Bit"]
        H -->|Assigns Index| CP["GVDP_HOST_PALETTE_BASE"]
    end
```
*Figure 2: Host Sprite Composition Pipeline.*

Sources:
- `runner/video/genesis_vdp.h:115-135`
- `tests/runtime/vdp_host_sprite_test.c:1-40`

---

## 3. Expansion ROM Support and Memory Mapping
Games can map an immutable, game-owned buffer at the address range `$400000-$7FFFFF` by initializing `g_rom_ext` and `g_rom_ext_size` [runner/video/genesis_expansion.h:3-5](), [docs/EXPANSION_ROM.md:1-5](). 

The bus lookup is handled via the inline helper `gbus_expansion_word`, which validates boundaries, fetches word-aligned data from the extension buffer, and handles odd byte bounds safely [runner/video/genesis_expansion.h:8-17]().

```mermaid
graph TD
    subgraph "Bus Layer"
        CPU["68K Execution / Bus Read"] -->|Address $400000-$7FFFFF| GE["gbus_expansion_word"]
    end
    subgraph "Expansion Memory"
        GE -->|Validates Offset| RO["g_rom_ext Buffer"]
        RO -->|Returns uint16_t Word| CPU
    end
```
*Figure 3: Expansion ROM Bus Interception.*

Sources:
- `runner/video/genesis_expansion.h:1-17`
- `docs/EXPANSION_ROM.md:1-10`

---

## 4. Known Issues, Widescreen Edge Cases and Fixes
Widescreen expansions for titles such as *Sonic the Hedgehog* and *Sonic the Hedgehog 2* involve addressing specific raster and memory wrap-around challenges [WIDESCREEN_ISSUES.md:10-48]().

- **Chemical Plant Zone (CPZ) Diagonal Corruption:** Resolved by removing `level_started_addr` restrictions, arming widescreen margins earlier during level load sequences, and widening background vertical-scroll row draws via configuration [WIDESCREEN_ISSUES.md:20-48]().
- **Discontinuous Left Margins / Floating Sprites:** Addressed by anchoring progressive screen fill operations (`loc_15758`) to `camera-16-margin` rather than static full-width offsets, preventing edge wrap artifacts, and widening `Sonic_LevelBound` calculations [WIDESCREEN_ISSUES.md:78-105]().

Sources:
- `WIDESCREEN_ISSUES.md:1-105`

---

