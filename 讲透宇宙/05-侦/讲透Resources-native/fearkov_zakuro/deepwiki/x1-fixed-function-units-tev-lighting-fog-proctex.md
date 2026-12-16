<!-- source: DeepWiki mcp.deepwiki.com · repo fearkov/zakuro · extra page Fixed-Function Units: TEV, Lighting, Fog, Proctex · fetched 2026-11-16 -->

# Fixed-Function Units: TEV, Lighting, Fog, Proctex

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-gpu/src/blend.rs](crates/zakuro-gpu/src/blend.rs)
- [crates/zakuro-gpu/src/fog.rs](crates/zakuro-gpu/src/fog.rs)
- [crates/zakuro-gpu/src/lighting.rs](crates/zakuro-gpu/src/lighting.rs)
- [crates/zakuro-gpu/src/pattern.rs](crates/zakuro-gpu/src/pattern.rs)
- [crates/zakuro-gpu/src/proctex.rs](crates/zakuro-gpu/src/proctex.rs)
- [crates/zakuro-gpu/src/raster/hardware/hasher.rs](crates/zakuro-gpu/src/raster/hardware/hasher.rs)
- [crates/zakuro-gpu/src/registers.rs](crates/zakuro-gpu/src/registers.rs)
- [crates/zakuro-gpu/src/tev.rs](crates/zakuro-gpu/src/tev.rs)

</details>



## Purpose and Scope
This page details the implementation of PICA200 fixed-function hardware units within the Zakuro software rasterizer pipeline (`crates/zakuro-gpu/src/`). These units handle per-fragment operations that occur after vertex and geometry shading, including the six-stage texture environment (`tev.rs`), fragment lighting lookup tables (`lighting.rs`), fog depth mixing (`fog.rs`), procedural textures (`proctex.rs`), and the output merger (`blend.rs` and `pattern.rs`).

---

## 1. Texture Environment (TEV) Combiners
The PICA200 texture environment consists of six configurable combiner stages (`crates/zakuro-gpu/src/tev.rs`). Each stage processes up to three input sources for color and alpha channels, applying operations such as `Replace`, `Modulate`, `Add`, `Lerp`, and `Dot3Rgb`.

The entire TEV block is decoded from the GPU register file once per draw call rather than per-pixel to optimize performance:
- `TexEnv::read` parses register bases from `STAGE_REGISTERS` [crates/zakuro-gpu/src/tev.rs:4-132]().
- `Source` variants include primary color, primary/secondary fragment colors, textures (0–3), previous buffer, constant, and previous stage output [crates/zakuro-gpu/src/tev.rs:16-42]().
- `Operation` variants dictate how inputs are combined, while tracking input counts via `Operation::inputs` [crates/zakuro-gpu/src/tev.rs:45-83]().

Diagram Title: TEV and Lighting Data Flow Architecture
```mermaid
graph TD
    subgraph "Code Space Entities"
        R[Registers &[u32]] -->|TexEnv::read| TE[TexEnv struct]
        TE -->|stages| S[Stage struct]
        S -->|color_sources/alpha_sources| SRC[Source enum]
        S -->|color_op/alpha_op| OP[Operation enum]
        L[lighting.rs Tables] -->|fragment lighting| FFC[Primary/Secondary Fragment Color]
        FFC -->|reads_lighting| SRC
    end
```
Sources: `crates/zakuro-gpu/src/tev.rs`, `crates/zakuro-gpu/src/lighting.rs`

Sources: `crates/zakuro-gpu/src/tev.rs`

---

## 2. Fragment Lighting Lookup Tables
Per-pixel lighting is managed in `crates/zakuro-gpu/src/lighting.rs`. Zakuro implements Citra-compatible fragment lighting where surface orientations handed over from the vertex shader as quaternions are shaded using configured lights, storing results into primary (diffuse) and secondary (specular) fragment colors.

Key structures include:
- `Tables`: Maintains 24 lookup tables containing 256 entries each, tracked by a `generation` counter to invalidate cached copies [crates/zakuro-gpu/src/lighting.rs:36-47]().
- `Tables::write`: Decodes writes to table data registers into 0.12 fixed-point values with 11-bit magnitude/sign steps [crates/zakuro-gpu/src/lighting.rs:69-84]().
- Vector utility functions (`dot`, `cross`, `normalized`, `rotate`) execute quaternion-based rotations and lighting vector math [crates/zakuro-gpu/src/lighting.rs:124-143]().

Diagram Title: Lighting Lookup Tables and Code Flow
```mermaid
graph TD
    subgraph "Code Space Entities"
        Reg[registers: &mut [u32]] -->|Tables::write| T[Tables struct]
        T -->|generation increment| Gen[generation: u64]
        T -->|entries access| Lookup[Tables::lookup]
        LightStruct[Light struct] -->|specular/diffuse/ambient| Shade[Per-Pixel Lighting Calculation]
    end
```
Sources: `crates/zakuro-gpu/src/lighting.rs`

Sources: `crates/zakuro-gpu/src/lighting.rs`

---

## 3. Fog Tables & Depth Mixing
The fog unit (`crates/zakuro-gpu/src/fog.rs`) mixes a configurable fog color into a fragment's color based on its depth value after TEV combination.

- `Table`: Manages 128 entries of fog factors and steps [crates/zakuro-gpu/src/fog.rs:14-30]().
- `Table::write`: Parses 13-bit factors and signed step values [crates/zakuro-gpu/src/fog.rs:51-60]().
- `Fog::apply`: Computes the linear/gas interpolation factor using depth (with optional flip mode) and linearly blends host color channels with the target fog color [crates/zakuro-gpu/src/fog.rs:85-95]().

Sources: `crates/zakuro-gpu/src/fog.rs`

---

## 4. Procedural Textures (Proctex)
Procedural textures are handled in `crates/zakuro-gpu/src/proctex.rs`. Instead of reading surface memory, the PICA200 generates texture patterns per fragment using noise coordinates and lookup tables.

- `Tables`: Encapsulates three map tables (`NOISE`, `COLOR_MAP`, `ALPHA_MAP`) of 128 entries each, plus `COLOR` and `COLOR_DIFF` tables containing 256 entries [crates/zakuro-gpu/src/proctex.rs:28-38]().
- `ProcTex::read`: Initializes procedural configuration from `REG_TEXTURE_CONFIG` [crates/zakuro-gpu/src/proctex.rs:146-160]().
- `ProcTex::sample`: Clamps, shifts, and perturbs input coordinates with noise amplitudes before sampling tables [crates/zakuro-gpu/src/proctex.rs:163-174]().

Diagram Title: Procedural Texture & Output Merger Architecture
```mermaid
graph TD
    subgraph "Code Space Entities"
        Regs[registers &[u32]] -->|ProcTex::read| PT[ProcTex struct]
        PT -->|sample u, v| PTTab[proctex::Tables struct]
        Bl[Blend::read] -->|Blend struct| BO[Blend::apply]
        Pat[pattern::fill] -->|bytes & pattern| FillMem[Buffer Initialization]
    end
```
Sources: `crates/zakuro-gpu/src/proctex.rs`, `crates/zakuro-gpu/src/blend.rs`, `crates/zakuro-gpu/src/pattern.rs`

Sources: `crates/zakuro-gpu/src/proctex.rs`

---

## 5. Output Merger: Blending, Logic Ops, and Pattern Helpers
The output merger handles the combination of rasterized fragments with existing frame buffer contents.

### Blending and Logic Operations (`blend.rs`)
- `Blend::read`: Inspects `REG_COLOR_OPERATION` to determine whether blending or logic-op mode is active [crates/zakuro-gpu/src/blend.rs:136-158]().
- `Equation`: Supports `Add`, `Subtract`, `ReverseSubtract`, `Min`, and `Max` [crates/zakuro-gpu/src/blend.rs:10-43]().
- `Factor`: Evaluates source, destination, and constant color/alpha factors [crates/zakuro-gpu/src/blend.rs:46-118]().
- `LogicOp`: Provides 16 bitwise boolean operations for non-blending pixel writes [crates/zakuro-gpu/src/blend.rs:183-215]().

### Pattern and Buffer Fills (`pattern.rs`)
- `pattern.rs` optimizes repeated byte fills (such as frame buffer clearing) by comparing and writing memory in pre-computed blocks (`BLOCK = 48`, `SPAN = 3072`) [crates/zakuro-gpu/src/pattern.rs:6-20]().
- `holds` verifies if a buffer region matches a repeating pattern [crates/zakuro-gpu/src/pattern.rs:34-37]().
- `fill` writes matching patterns efficiently across buffer chunks [crates/zakuro-gpu/src/pattern.rs:42-50]().

Sources: `crates/zakuro-gpu/src/blend.rs`, `crates/zakuro-gpu/src/pattern.rs`

---

