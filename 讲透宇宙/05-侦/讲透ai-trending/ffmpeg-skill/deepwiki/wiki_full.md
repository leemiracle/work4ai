# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [package.json](package.json)

</details>



`ffmpeg-skill` is an Agent Skill that provides coding agents (such as Claude Code, Cursor, and Codex) with 21 local FFmpeg tools, a machine-readable execution contract, and a contract-derived Model Context Protocol (MCP) server [package.json:2-4, README.md:28-29]. Designed to execute locally without cloud APIs, external Python packages, or API keys, it bridges natural language media requests with deterministic, structured Python wrappers around `ffmpeg` and `ffprobe` [README.md:10, 28].

Sources: `package.json:1-48`, `README.md:1-32`

---

## Repository Layout and Core Architecture

The codebase is structured around standalone execution scripts, shared utility modules, installation logic, and evaluation harnesses. The following diagram illustrates how user intents flow from natural language through agent rulebooks (`SKILL.md`) into script entities and shared runtimes.

```mermaid
flowchart TD
    UserRequest["UserRequest"] --> Agent["AI Agent (Claude/Cursor/Codex)"]
    Agent -->|Reads| SKILLmd["SKILL.md"]
    SKILLmd -->|Invokes| InstallScript["bin/install.js"]
    Agent -->|Executes Tool| ToolScript["scripts/<name>.py"]
    ToolScript --> CommonRuntime["scripts/_common.py"]
    ToolScript --> ContractGen["scripts/_contract.py"]
    ToolScript --> MCPServer["mcp/server.py"]
```
*Figure 1: Architecture Flow: Natural Language to FFmpeg Execution*

Sources: `package.json:26-34`, `README.md:79-105`, `SKILL.md:1-10`

---

## Core Design Rules

The runtime and agent behavior are governed by three primary engineering tenets enforced via script arguments and workflow rules defined in `SKILL.md`:

1. **Probe First:** No operation infers media properties from filenames. Every processing pipeline initiates by invoking `scripts/probe.py` to measure dimensions, frame rates, variable frame rate (VFR) status, and audio channels [README.md:43, SKILL.md:12-15].
2. **Lossless When Possible:** Operations default to stream-copying container streams (`-c copy`) unless re-encoding is strictly required for precision cuts, format conversions, or filter applications [README.md:44, SKILL.md:16-19].
3. **Verify Last:** Execution pipelines conclude with structural verification (`scripts/probe.py`, `scripts/check.py`) and visual inspection via contact sheets (`scripts/look.py`) before reporting results [README.md:46, SKILL.md:40-53].

The execution lifecycle of a tool integrates contract validation, dry-run planning, and verification routines as depicted below:

```mermaid
flowchart LR
    Contract["scripts/_contract.py<br/>ToolSpec / Schema"] -->|Validates| Tool["scripts/<name>.py"]
    Tool -->|"--dry-run"| Plan["Dry-Run Plan"]
    Tool -->|"--progress"| Execution["FFmpeg Process"]
    Execution -->|Verify| Verifier["scripts/check.py<br/>scripts/look.py"]
```
*Figure 2: Tool Execution and Contract Verification Pipeline*

Sources: `README.md:81-92`, `SKILL.md:10-54`

---

## Tool Catalog Overview

The skill bundles 21 tools categorized by processing responsibility, available directly on the command line or through MCP bindings:

| Category | Scripts / Modules | Core Capabilities |
| :--- | :--- | :--- |
| **Analysis & Inspection** | `probe.py`, `scenes.py`, `silence.py`, `look.py`, `verify.py`, `report.py` | Media inspection, EDL generation, silence/scene markers, contact sheets, HTML reports [README.md:28] |
| **Editing (Cut, Join, Fit)** | `cut.py`, `join.py`, `fit.py` | Frame/packet trimming, concat/xfade streams, duration/aspect re-framing [README.md:28] |
| **Audio Processing** | `audio.py`, `loudness.py`, `sync.py` | Voice chains, typed dynamics (`acompressor`, `agate`), EBU R128 normalization, drift correction [CHANGELOG.md:6-8, README.md:28] |
| **Picture, Text & Graphics** | `caption.py`, `overlay.py`, `graphics.py`, `color.py` | SRT/ASS/karaoke subtitles, watermarks, motion graphics, HDR-to-SDR, LUT handling [README.md:28] |
| **Delivery & Orchestration** | `export.py`, `check.py`, `render.py`, `batch.py`, `multicam.py` | Platform preset exports (`reels`, `youtube`), compliance specs, project files, batch folders [README.md:28] |

Sources: `package.json:31-32`, `README.md:28`

---

## Sub-Topics and Child Pages

For detailed specifications and implementation breakdowns, refer to the respective child pages:

- **1.1 Installation and Getting Started**: Covers `bin/install.js` deployment, agent targets (Claude, Cursor, Codex), payload copying, `doctor`/`contract` subcommands, and environment prerequisites [package.json:26-47, README.md:52-60]. For details, see [Installation and Getting Started](#1.1).
- **1.2 Agent Workflow and SKILL.md Rules**: Details how coding agents interpret `SKILL.md` rules, enforce probe-first workflows, plan via `--dry-run`, manage originals, and apply brand profiles [SKILL.md:1-66]. For details, see [Agent Workflow and SKILL.md Rules](#1.2).
- **1.3 Examples, Demos and Assets**: Documents demo production scripts (`examples/make_demo.sh`), branding configuration (`brand.json`), and visual assets (`assets/logo.png`, `assets/demo.gif`) [package.json:41, README.md:2-26]. For details, see [Examples, Demos and Assets](#1.3).

Sources: `package.json:26-47`, `README.md:2-77`, `SKILL.md:1-66`

---

# Page: Installation and Getting Started

# Installation and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/install.js](bin/install.js)
- [package.json](package.json)

</details>



## Purpose and Scope

This page covers the technical implementation of the `ffmpeg-skill` installation system, managed primarily by the Node.js installer script [bin/install.js]() and configured via [package.json](). It details how the distribution payload is packaged, how agent targets (Claude Code, Cursor, Codex, local projects, and custom directories) are resolved and populated, how environment requirements (Node, Python, FFmpeg) are checked, and how introspection subcommands (`doctor` and `contract`) bridge the installer directly to the underlying Python execution contract [scripts/_contract.py]().

Sources: [bin/install.js:1-115](), [package.json:1-48]()

---

## System Requirements

The `ffmpeg-skill` runtime operates locally without cloud dependencies or external API keys, relying on standard local toolchains.

| Requirement | Minimum Version | Role in Architecture | Verification Method |
| :--- | :--- | :--- | :--- |
| **Node.js** | `>=16` | Executes the `npx` installer wrapper [bin/install.js]() | `node --version` [package.json:45-47]() |
| **Python** | `3.x` | Executes all core runtime scripts in `scripts/` and the MCP server | `python3 --version` [bin/install.js:42-45]() |
| **FFmpeg** | Any modern build | Core media processing engine invoked by the script toolchain | `ffmpeg -version` [bin/install.js:76-87]() |

Sources: [package.json:45-47](), [bin/install.js:42-87]()

---

## Installer Architecture and CLI Interface

The installer entry point is defined in [package.json]() as `ffmpeg-skill` mapped to [bin/install.js](). When executed via `npx ffmpeg-skill`, the script parses CLI arguments to determine the desired operation mode: installation, uninstallation, contract extraction, or environment diagnostics.

```mermaid
graph TD
    subcall[""CLI Entry Point: npx ffmpeg-skill""] --> parse[""Argument Parser: has() & optValue()""]
    parse --> checkCmd{"Subcommand Check"}
    checkCmd -->|contract or doctor| subPython[""spawnSync scripts/_contract.py""]
    checkCmd -->|uninstall| removeTarget[""fs.rmSync() Target Directory""]
    checkCmd -->|install / default| resolveTargets[""Target Path Resolution""]
    resolveTargets --> copyPayload[""copyRecursive() Payload Files""]
    copyPayload --> verifyFfmpeg[""checkFfmpeg() Spawn ffmpeg -version""]
```
*Figure 1: Installation flow mapping CLI commands to execution branches in [bin/install.js]().*

Sources: [bin/install.js:29-55](), [bin/install.js:90-114]()

### Argument Parsing and Target Resolution

The installer processes flags using helper closures [bin/install.js:29-34](). Target directories are resolved dynamically based on user flags:

*   Default (no flags): Installs to Claude Code (`~/.claude/skills/ffmpeg-skill`) [bin/install.js:47-56]().
*   `--claude`: Targets `~/.claude/skills/ffmpeg-skill` [bin/install.js:56]().
*   `--cursor`: Targets `~/.cursor/skills/ffmpeg-skill` [bin/install.js:57]().
*   `--codex`: Targets `~/.codex/skills/ffmpeg-skill` [bin/install.js:58]().
*   `--all`: Enables Claude Code, Cursor, and Codex simultaneously [bin/install.js:50]().
*   `--project`: Targets `./.claude/skills/ffmpeg-skill` relative to the current working directory [bin/install.js:59]().
*   `--dir <path>`: Targets a custom user-supplied directory path [bin/install.js:60]().

Sources: [bin/install.js:29-61]()

---

## Payload Copying and File Permissions

The payload array constants define the exact set of assets bundled into agent skill environments [bin/install.js:27]().

```mermaid
graph TD
    subroot[""Repository Root: ROOT""] --> pay1[""SKILL.md""]
    subroot --> pay2[""scripts/""]
    subroot --> pay3[""references/""]
    subroot --> pay4[""mcp/""]
    subroot --> pay5[""package.json""]
    
    pay1 --> copier[""copyRecursive()""]
    pay2 --> copier
    pay3 --> copier
    pay4 --> copier
    pay5 --> copier
    
    copier --> targetDir[""Target Skill Directory: t.dir""]
    targetDir --> permCheck{"File Extension Check"}
    permCheck -->|.py file| chmod[""fs.chmodSync(dst, 0o755)""]
    permCheck -->|other files| skipChmod[""Standard Copy""]
```
*Figure 2: Payload distribution and permission mapping during installation.*

The recursive copying function [bin/install.js:62-74]() iterates through the source directories, ignoring Python cache directories (`__pycache__`) [bin/install.js:67](), and applies executable permissions (`0o755`) to all copied Python files [bin/install.js:72]().

Sources: [bin/install.js:27](), [bin/install.js:62-74]()

---

## Introspection Subcommands: `doctor` and `contract`

When `contract` or `doctor` are passed as the first argument, [bin/install.js]() bypasses the installation logic and directly invokes the underlying Python contract engine [bin/install.js:41-45]() located at `scripts/_contract.py`.

*   `npx ffmpeg-skill contract --json`: Outputs the machine-readable execution contract detailing all 21 available tools, their argument specifications, and capability requirements.
*   `npx ffmpeg-skill doctor [--json]`: Evaluates the local host machine's FFmpeg binary build configuration against required filters, encoders, and decoders.

If FFmpeg is missing from the system `PATH` during standard installation, [bin/install.js]() issues a diagnostic warning with platform-specific installation instructions (`brew`, `apt`, `winget`) without aborting the skill file deployment [bin/install.js:76-87]().

Sources: [bin/install.js:15-16](), [bin/install.js:41-45](), [bin/install.js:76-87]()

---

# Page: Agent Workflow and SKILL.md Rules

# Agent Workflow and SKILL.md Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [references/devices.md](references/devices.md)
- [references/scripts.md](references/scripts.md)

</details>



## Purpose and Scope

This document specifies how an agent processes `SKILL.md` (`[SKILL.md:1-54]()`) to translate natural-language video and audio editing requests into precise local script executions inside the `ffmpeg-skill` ecosystem. The agent relies entirely on the Python 3.9+ standard library tools located in `scripts/` (`[SKILL.md:6-9](), [references/scripts.md:1-30]()`), adhering to a strict execution order: probe, plan, preserve lossless boundaries, order operations logically, inspect visual deliverables via contact sheets, and verify numeric parameters.

Sources: `[SKILL.md:1-54]()`, `[references/scripts.md:1-30]()`

---

## Core Workflow Principles

The agent workflow is governed by eight immutable rules outlined in `SKILL.md` (`[SKILL.md:10-54]()`). These rules ensure that re-encodings are minimized, variable frame rate (VFR) issues are handled, and visual/audio outcomes match user intent without cloud intervention.

### 1. Probe-First
Every media operation begins by executing `probe.py` (`[SKILL.md:12-15]()`). The agent inspects codec structures, duration, frames-per-second (fps), audio channel layouts, and the critical `variable_frame_rate_suspected` flag (`[references/scripts.md:33-38](), [references/devices.md:8]()`). Planning is derived strictly from these numeric properties rather than file extension assumptions.

### 2. Lossless Preference
When fulfilling cuts, trims, or container remuxing, the agent defaults to stream-copy operations (`[SKILL.md:16-19]()`). For example, `cut.py` executes with `-c copy` by default, snapping to keyframes. It only falls back to re-encoding via x264 CRF 18 if `--accurate` is explicitly specified or if keyframe deviation exceeds the tolerance threshold (`[references/scripts.md:40-49]()`).

### 3. Plan-Before-Render (`--dry-run` and `--json`)
Before executing costly long-form re-encodes, the agent passes `--dry-run` and `--json` flags to scripts (`[SKILL.md:20-25](), [references/scripts.md:3]()`). This prints planned FFmpeg commands and outputs structured probe data, allowing the agent to verify the execution graph. Previews are handled via `--fast` (using `x264 veryfast` presets) (`[SKILL.md:24]()`).

### 4. Operation Ordering and Chaining
When multiple modifications are requested, operations must be chained in a precise sequence:
`Colour (HDR→SDR / LUT) → cut → join → silence → fit → caption/overlay → sync → audio → loudness → export` (`[SKILL.md:26-31]()`). 
Frame geometry modifications (`fit.py`, cropping, padding) happen *before* text rendering (`caption.py`, `overlay.py`) so text scales correctly to the final frame dimensions. Complex edits exceeding two steps must use `render.py` combined with a `project.json` file (`[references/scripts.md:85-95]`).

### 5. Compliance Checks (`check.py`)
Before finalizing deliverables, the agent runs `check.py` with platform-specific specifications (`[SKILL.md:32-39](), [references/scripts.md:111-118]()`). Checks are partitioned into `format` rows (codecs, pixel formats, true peak, VFR status), which are fixed mechanically, and `judgement` rows (duration changes, aspect ratio crops, loudness targets), which require user confirmation or transparent cost reporting.

### 6. Deliverable Verification (`probe.py`)
The final file is verified by running `probe.py` (`[SKILL.md:40-42]()`). The agent confirms that final parameters (duration, resolution, fps, audio channels) match expectations and reports them explicitly.

### 7. Preservation of Originals
The source files are never overwritten (`[SKILL.md:43-44]()`). Output artifacts are written alongside inputs or to paths designated by the user.

### 8. Visual Inspection (`look.py`)
Whenever picture content changes (captions, overlays, cropping, colour adjustments), the agent runs `look.py` to generate contact sheets (`[SKILL.md:45-53](), [references/scripts.md:22]()`). The agent inspects the resulting PNG to confirm layout safety (e.g., text not obscuring faces, logos correctly positioned). Audio-only jobs bypass this step and write `Look: not needed` (`[SKILL.md:53]()`).

Sources: `[SKILL.md:10-54]`, `[references/scripts.md:3-118]`, `[references/devices.md:8]`

---

## Natural Language Space to Code Entity Space

The following diagram maps natural-language prompts and user intents to specific Python script entrypoints and underlying execution handlers inside the toolchain.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["Inspect duration or codec"]
        NL2["Cut or trim segments"]
        NL3["Resize, fit, or change aspect ratio"]
        NL4["Burn in captions / subtitles"]
        NL5["Normalise audio loudness"]
        NL6["Execute complex multi-step edit"]
    end

    subgraph "CodeEntitySpace"
        S1["scripts/probe.py"]
        S2["scripts/cut.py"]
        S3["scripts/fit.py"]
        S4["scripts/caption.py"]
        S5["scripts/loudness.py"]
        S6["scripts/render.py"]
    end

    NL1 --> S1
    NL2 --> S2
    NL3 --> S3
    NL4 --> S4
    NL5 --> S5
    NL6 --> S6
```
Sources: `[SKILL.md:71-85]`, `[references/scripts.md:33-137]`

---

## Agent Decision Flow and Operational Guardrails

This diagram details the conditional logic and state validations an agent performs when parsing requirements, checking device specifications, and verifying outputs.

```mermaid
graph TD
    Start["User Request"] --> Probe["Run scripts/probe.py"]
    Probe --> VFRCheck{"variable_frame_rate_suspected?"}
    
    VFRCheck -->|Yes| VFRConform["Conform FPS via scripts/fit.py"]
    VFRCheck -->|No| Plan["Plan Operation Order"]
    VFRConform --> Plan

    Plan --> DryRun["Execute with --dry-run --json"]
    DryRun --> Execute["Run Target Script in scripts/"]
    
    Execute --> VisualCheck{"Picture Changed?"}
    VisualCheck -->|Yes| Look["Run scripts/look.py Contact Sheet"]
    VisualCheck -->|No| AudioOnly["Skip Visual Inspection"]
    
    Look --> Compliance["Run scripts/check.py Compliance"]
    AudioOnly --> Compliance
    
    Compliance --> FinalProbe["Verify Output via scripts/probe.py"]
    FinalProbe --> Deliver["Report Metrics & Deliver File"]
```
Sources: `[SKILL.md:10-54]`, `[references/devices.md:8-24]`

---

## Brand Profiles and Pragmatic Guidelines

When users mention branding, fonts, or delivery specifications, the agent adheres to specific fallback rules:
- **Destinations**: If a user states "for Reels", platform defaults automatically govern aspect ratio, duration limits, loudness, and codecs (`[SKILL.md:60]()`).
- **Captions**: If no local Whisper model is available, the agent prompts for text or structured cues rather than hallucinating dialogue (`[SKILL.md:62]()`).
- **CJK Fonts**: Non-Latin rendering requires explicit font validation (`fc-list`) to prevent tofu boxes (`[SKILL.md:64]()`).
- **Brand Files**: Reusable visual identities are centralised in `brand.json` (`[references/scripts.md:18]()`).

Sources: `[SKILL.md:56-66]`, `[references/scripts.md:18]`

---

# Page: Examples, Demos and Assets

# Examples, Demos and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/demo.gif](assets/demo.gif)
- [assets/icon.png](assets/icon.png)
- [assets/logo.png](assets/logo.png)
- [examples/README.md](examples/README.md)
- [examples/brand.json](examples/brand.json)
- [examples/make_demo.sh](examples/make_demo.sh)
- [scripts/export.py](scripts/export.py)
- [scripts/graphics.py](scripts/graphics.py)

</details>



## Overview and Scope

This page details the contents of the `examples/` and `assets/` directories within the `ffmpeg-skill` repository. These directories provide a bridge between natural-language user requests and concrete local execution commands, define reproducible automated demo generation pipelines (`examples/make_demo.sh`), establish centralized styling parameters (`examples/brand.json`), and house pre-rendered visual artifacts (`assets/logo.png`, `assets/icon.png`, `assets/demo.gif`). 

---

## 1. Natural Language Examples Catalog (`examples/README.md`)

The `examples/README.md` file serves as a reference catalog mapping high-level media editing intents (expressed in natural language) to specific local CLI tool invocations [examples/README.md:1-179](). Paths assume the skill is installed at `~/.claude/skills/ffmpeg-skill` with a shell shortener `S=~/.claude/skills/ffmpeg-skill/scripts` [examples/README.md:4-5]().

The catalog categorizes commands by domain task, including inspection (`probe.py`), trimming (`cut.py`), re-timing (`fit.py`), subtitling (`caption.py`), graphic overlays (`overlay.py`), silence removal (`silence.py`), multi-clip stitching (`join.py`), visual review (`look.py`), delivery exports (`export.py`), project pipelines (`render.py`), batch processing (`batch.py`), motion graphics (`graphics.py`), reporting (`report.py`), automated highlights (`scenes.py`), compliance checking (`check.py`), multicam sync (`multicam.py`), and corpus verification (`verify.py`) [examples/README.md:12-179]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how user requests translate directly into tool execution within the codebase:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["What am I working with?"]
        NL2["Cut from 1:20 to 2:05"]
        NL3["Make it exactly 60 seconds"]
        NL4["Add these captions"]
        NL5["Is it OK to upload?"]
    end

    subgraph "CodeEntitySpace"
        S1["scripts/probe.py"]
        S2["scripts/cut.py"]
        S3["scripts/fit.py"]
        S4["scripts/caption.py"]
        S5["scripts/check.py"]
    end

    NL1 --> S1
    NL2 --> S2
    NL3 --> S3
    NL4 --> S4
    NL5 --> S5
```
*Sources: [examples/README.md:12-156](), [scripts/export.py:1-120]()*

---

## 2. Automated Demo Generation Pipeline (`examples/make_demo.sh`)

To verify end-to-end functionality without external dependencies, `examples/make_demo.sh` synthesizes raw input media from scratch using FFmpeg native filter sources (`testsrc2`, `aevalsrc`) and pushes them through the tool suite, ultimately compiling a side-by-side comparison GIF [examples/make_demo.sh:1-103]().

### Pipeline Execution Flow

```mermaid
graph TD
    subgraph "MaterialGeneration"
        GEN["ffmpeg testsrc2 + aevalsrc"] --> SRC["examples/out/source.mp4"]
        SRC --> WAV["examples/out/lavmic.wav"]
        SRC --> LOGO["examples/out/logo.png"]
        SRC --> CUES["examples/out/cues.txt"]
    end

    subgraph "ScriptExecutionSequence"
        SRC --> PROBE["python3 scripts/probe.py"]
        PROBE --> CUT["python3 scripts/cut.py"]
        CUT --> FIT["python3 scripts/fit.py"]
        FIT --> CAP["python3 scripts/caption.py"]
        CAP --> OVR["python3 scripts/overlay.py"]
        OVR --> SYNC["python3 scripts/sync.py"]
        SYNC --> LOUD["python3 scripts/loudness.py"]
    end

    subgraph "AssetCompilation"
        LOUD --> GIF["ffmpeg hstack + palettegen -> assets/demo.gif"]
    end
```
*Sources: [examples/make_demo.sh:19-98]()*

### Execution Steps Breakdown
1. **Material Synthesis**: Generates a 12-second 720p30 video stream with non-periodic synthesized audio tones, an asynchronous external `lavmic.wav` recording offset by 2.5 seconds, a transparent RGBA brand logo (`logo.png`), text cues (`cues.txt`), and an HDR10 PQ test clip (`hdr10.mp4`) [examples/make_demo.sh:20-45]().
2. **Tool Iteration**: Sequentially invokes inspection, segment cutting, aspect re-framing, subtitle burn-in with word-level animation (`--karaoke`), logo compositing with alpha fade, multi-mic audio synchronization, silence pruning, crossfade joining, voice chain processing, EBU R128 loudness normalization, HDR-to-SDR tone mapping, contact sheet generation, and multi-preset exporting (`youtube`, `reels`, `x`, `prores`, `h265`) [examples/make_demo.sh:47-91]().
3. **Demo GIF Compilation**: Combines the raw `source.mp4` and final processed `07_loudnorm.mp4` side-by-side using `hstack`, scales to 400px width per pane, applies `drawtext` burn-in labels (`BEFORE` and `AFTER`), generates an optimized color palette via `palettegen`, and outputs the final looping animation to `assets/demo.gif` [examples/make_demo.sh:93-97]().

*Sources: [examples/make_demo.sh:1-104]*

---

## 3. Brand Profiles and Styling (`examples/brand.json`)

The `examples/brand.json` configuration file establishes centralized design tokens utilized by rendering and graphics scripts (such as `graphics.py` and `caption.py`) [examples/brand.json:1-28]().

### Brand Schema Structure

```json
{
  "font": "DejaVu Sans",
  "font_file": null,
  "colors": {
    "primary": "FF6A00",
    "text": "FFFFFF",
    "outline": "000000",
    "background": "0B1D2A",
    "accent": "1E6F8E"
  },
  "logo": "logo.png",
  "logo_position": "top-right",
  "logo_scale": 160,
  "logo_opacity": 0.9,
  "safe_margin": 48,
  "caption": {
    "size": 28,
    "position": "bottom",
    "animate": "pop",
    "karaoke": true,
    "bold": true,
    "outline": 2
  },
  "loudness": {
    "lufs": -14,
    "tp": -1
  }
}
```

When scripts like `scripts/graphics.py` execute, they parse `brand.json` via `load_brand()` to dynamically construct `drawbox` and `drawtext` filter graphs for templates such as `lower-third`, `title`, `chapter`, `progress`, `countdown`, and `bug` [scripts/graphics.py:63-68]().

*Sources: [examples/brand.json:1-28](), [scripts/graphics.py:60-123]*

---

## 4. Assets Repository (`assets/`)

The `assets/` directory houses pre-rendered media artifacts and visual identity files:

| Asset Path | Description | Production Method |
| :--- | :--- | :--- |
| `assets/logo.png` | Primary brand overlay logo with alpha transparency and embedded C2PA provenance metadata [assets/logo.png:1-10]() | Generated via FFmpeg color lavfi source [examples/make_demo.sh:32-33]() |
| `assets/icon.png` | Skill icon container with embedded color profiles and C2PA cryptographic claims [assets/icon.png:1-2]() | Standalone asset |
| `assets/demo.gif` | 12-second side-by-side comparison animation (`BEFORE` vs `AFTER`) [assets/demo.gif:1-21]() | Compiled via `examples/make_demo.sh` using `hstack`, `palettegen`, and `paletteuse` [examples/make_demo.sh:93-97]() |

*Sources: [assets/logo.png:1-10](), [assets/icon.png:1-2](), [assets/demo.gif:1-21](), [examples/make_demo.sh:32-97]*

---

# Page: Core Runtime Architecture

# Core Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp/server.py](mcp/server.py)
- [scripts/_common.py](scripts/_common.py)
- [scripts/_contract.py](scripts/_contract.py)

</details>



The core runtime provides the shared foundations used across all scripts in `ffmpeg-skill`: unified process state management, standard argument flags, capability discovery, structured JSON contracts, and a Model Context Protocol (MCP) server transport layer. Every tool in the codebase leverages these primitives to ensure consistent logging, error handling, dry-run simulation, and agent interoperability.

For deep technical details, see the child pages:
- [Shared Runtime (_common.py)](#2.1)
- [Execution Contract and Capability Detection](#2.2)
- [MCP Server](#2.3)

```mermaid
graph TD
    sub5["Agent / MCP Client"] -->|"JSON-RPC tools/call"| node1["mcp/server.py"]
    node1 -->|"build_argv()"| node2["scripts/_contract.py"]
    node2 -->|"ToolSpec schema"| node3["scripts/<tool>.py"]
    node3 -->|"STATE / run()"| node4["scripts/_common.py"]
    node4 -->|"Subprocess execution"| node5["FFmpeg / FFprobe Binaries"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [scripts/_common.py:68-169](), [mcp/server.py:52-110](), [scripts/_contract.py:1-89]()

---

## 2.1 Shared Runtime (`_common.py`)

The `scripts/_common.py` module defines global execution primitives, process-wide configuration flags, error handlers, and standard wrappers for running external processes. It exposes a singleton `Context` class instantiated as `STATE` [scripts/_common.py:68-105] which tracks agent flags such as `--dry-run`, `--json`, `--progress`, and `--fast`.

Key responsibilities implemented in `_common.py`:
- **State Management**: The `Context` class tracks process parameters and accumulates executed `ffmpeg` command lines in `STATE.commands` [scripts/_common.py:76-89].
- **Process Execution**: The `run()` function wraps `subprocess` execution, handling dry-run short-circuiting, progress bar streaming, and consistent error extraction [scripts/_common.py:151-168].
- **Error Handling & Output**: `die()` prints standardized failure messages or structured JSON payloads [scripts/_common.py:34-40], while `emit()` formats standard output paths or JSON results [scripts/_common.py:126-136].
- **Tool Resolution**: `require_tool()` locates binaries on the system `PATH` and outputs multi-platform installation hints if binaries are missing [scripts/_common.py:50-61].

For details, see [Shared Runtime (_common.py)](#2.1).

Sources: [scripts/_common.py:1-169]()

---

## 2.2 Execution Contract and Capability Detection

The `scripts/_contract.py` module acts as an internal engine that inspects every script's `argparse` parser to generate machine-readable `ToolSpec` definitions [scripts/_contract.py:1-15]. It bridges static argument definitions with dynamic host capability checks.

Core facilities provided by `_contract.py`:
- **Contract Generation**: Builds a JSON-serializable execution contract containing tool names, descriptions, input schemas, roles, and verification requirements [scripts/_contract.py:1-15].
- **Capability Parsing**: Evaluates host system binaries, available encoders (`-encoders`), filters (`-filters`), bitstream filters (`-bsfs`), and external engines like `whisper` [scripts/_contract.py:43-52].
- **Doctor Diagnostics**: Implements the `doctor` subcommand to verify whether the host environment meets the required dependencies [scripts/_contract.py:4-6].

For details, see [Execution Contract and Capability Detection](#2.2).

Sources: [scripts/_contract.py:1-89]()

---

## 2.3 MCP Server

The `mcp/server.py` module implements a standard library-only JSON-RPC 2.0 server using standard input/output transport [mcp/server.py:1-13]. It exposes public scripts as MCP tools by leveraging the contract definitions generated by `_contract.py` [mcp/server.py:25-36].

Key components of the MCP transport layer:
- **Transport Handling**: Processes incoming JSON-RPC requests (`initialize`, `tools/list`, `tools/call`, `ping`) over `sys.stdin` and writes responses to `sys.stdout` [mcp/server.py:117-170].
- **Schema Mapping**: Dynamically derives MCP tool definitions via `tool_list()` using `_contract.mcp_tool()` [mcp/server.py:112-115].
- **Argument Translation**: Maps flat structured argument dictionaries into valid CLI argument vectors (`argv`) using `build_argv()` [mcp/server.py:52-84].

```mermaid
graph TD
    node1["stdin JSON-RPC"] -->|"handle()"| node2["mcp/server.py"]
    node2 -->|"tools/list"| node3["_contract.mcp_tool()"]
    node2 -->|"tools/call"| node4["build_argv()"]
    node4 -->|"subprocess.run()"| node5["scripts/<tool>.py"]
    node5 -->|"stdout / stderr"| node6["structuredContent / text"]
    node6 -->|"JSON-RPC response"| node7["stdout"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [mcp/server.py:52-170]()

For details, see [MCP Server](#2.3).

Sources: [mcp/server.py:1-174]()

---

# Page: Shared Runtime (_common.py)

# Shared Runtime (_common.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/_common.py](scripts/_common.py)

</details>



## Purpose and Scope

The `scripts/_common.py` module provides the foundational shared runtime for all Python scripts in `ffmpeg-skill`. Written using the Python standard library only, it handles binary tool discovery (`ffmpeg`/`ffprobe`), per-process execution context and state management, standardized command-line flag definitions, process invocation (`run()`), structured output formatting (`emit()`, `die()`), and error reporting across platforms [scripts/_common.py:1-169]().

Sources: [scripts/_common.py:1-6]()

---

## Context and Global State (`STATE`)

Per-process runtime configuration is encapsulated inside the `Context` class and exposed globally via the `STATE` instance [scripts/_common.py:68-105](). Using a dedicated class rather than scattered module globals allows scripts to consistently check execution flags and enables test suites to reset runtime settings cleanly using `STATE.reset()` [scripts/_common.py:68-81]().

```mermaid
graph TD
    A["ContextClass"] -->|instantiates| B["STATE (Context)"]
    B -->|attributes| C["dry_run"]
    B -->|attributes| D["json"]
    B -->|attributes| E["progress"]
    B -->|attributes| F["fast"]
    B -->|attributes| G["duration_hint"]
    B -->|attributes| H["commands"]
    I["BackwardCompatibility"] -->|dict-style access| B
```
*Diagram 1: Natural Language Space to Code Entity Space mapping user configuration flags to the `Context` class attributes and `STATE` singleton.*

Sources: [scripts/_common.py:68-105]()

The `Context` class tracks the following attributes via `__slots__` [scripts/_common.py:76-89]():
- `dry_run` (`bool`): When `True`, suppresses execution of `ffmpeg` commands while allowing `ffprobe` inspections to proceed [scripts/_common.py:83]().
- `json` (`bool`): When `True`, directs `emit()` to print a machine-readable JSON document to `stdout` instead of plain text paths [scripts/_common.py:84]().
- `progress` (`bool`): Enables real-time percent and ETA readouts to `stderr` during `ffmpeg` encoding [scripts/_common.py:85]().
- `fast` (`bool`): Forces the x264 preset to `veryfast` for quick preview cycles [scripts/_common.py:86]().
- `duration_hint` (`Optional[float]`): Expected output length utilized for progress calculations [scripts/_common.py:87]().
- `commands` (`List[str]`): Audit log capturing every executed `ffmpeg` command line [scripts/_common.py:88]().

For backwards compatibility with older call sites, `Context` implements mapping-style access (`__getitem__`, `__setitem__`, and `get()`) [scripts/_common.py:90-103]().

Sources: [scripts/_common.py:68-104]()

---

## Common Argument Parsing (`add_common` and `apply_common`)

To ensure CLI uniformity across tools, `add_common()` injects agent-oriented options into any `argparse.ArgumentParser` instance, while `apply_common()` synchronizes the parsed arguments into the global `STATE` [scripts/_common.py:108-124]().

- `add_common(ap)`: Adds the `--dry-run`, `--json`, `--progress`, and `--fast` flags under an "agent options" argument group [scripts/_common.py:108-115]().
- `apply_common(args)`: Transfers parsed argument values into `STATE` attributes and enforces the `--fast` rule by overriding `--preset` with `veryfast` if the provided preset exists in `X264_PRESETS` [scripts/_common.py:117-124]().

Sources: [scripts/_common.py:108-125]()

---

## Execution Control and Process Management (`run`, `emit`, `die`)

Process execution and output reporting are standardized via `run()`, `emit()`, and `die()` [scripts/_common.py:34-40, 126-168]().

```mermaid
graph TD
    A["run(cmd)"] -->|inspects| B["_is_ffmpeg(cmd)"]
    B -->|is ffmpeg| C["Record in STATE.commands"]
    C -->|checks| D{"STATE.dry_run?"}
    D -->|True| E["Return CompletedProcess(0)"]
    D -->|False| F{"STATE.progress?"}
    F -->|True| G["_run_with_progress()"]
    F -->|False| H["_run_captured()"]
    B -->|is other tool| H
```
*Diagram 2: Natural Language Space to Code Entity Space mapping command execution logic through `run()`, `_is_ffmpeg()`, and `STATE` flag evaluations.*

Sources: [scripts/_common.py:138-168]()

- `run(cmd, *, quiet=False, check=True)`: Executes subprocess commands [scripts/_common.py:151-168](). FFmpeg invocations are automatically logged to `STATE.commands`, bypassed under `--dry-run` (returning a mock successful `CompletedProcess`), or routed through progress monitoring streams when `--progress` is enabled [scripts/_common.py:154-167](). Non-ffmpeg tools (such as `ffprobe`) execute directly [scripts/_common.py:156]().
- `emit(output, **extra)`: Handles final output formatting [scripts/_common.py:126-136](). Under `--json`, it packages a completion dictionary containing status, output path, command logs, and media probe data into a JSON object printed to `stdout` [scripts/_common.py:128-133](). Otherwise, it prints the raw output string [scripts/_common.py:134-135]().
- `die(msg, code=1, kind="input")`: Aborts execution, prints an error message to `stderr`, and emits a structured JSON failure document if `STATE.json` is active [scripts/_common.py:34-40]().

Sources: [scripts/_common.py:34-40, 126-168]()

---

## Tool Resolution (`require_tool`)

Binary path resolution is managed by `require_tool(name)` [scripts/_common.py:50-61](). It searches the system `PATH` using `shutil.which` [scripts/_common.py:52](). If the executable cannot be located, it references platform-specific package installation hints (`INSTALL_HINTS` for Darwin, Linux, and Windows) and exits via `die()` with exit code `127` and error kind `"missing_tool"` [scripts/_common.py:19-31, 53-61]().

Sources: [scripts/_common.py:19-61]()

---

# Page: Execution Contract and Capability Detection

# Execution Contract and Capability Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contract.md](docs/contract.md)
- [scripts/_contract.py](scripts/_contract.py)
- [tests/test_contract.py](tests/test_contract.py)

</details>



## Purpose and Scope
This page details the implementation of machine-readable execution contracts and capability detection within `ffmpeg-skill`, anchored by `scripts/_contract.py` [scripts/_contract.py:1-35]() and specified in `docs/contract.md` [docs/contract.md:1-42](). It covers how `ToolSpec` objects are dynamically generated from script `argparse` parsers combined with static metadata, how the `doctor` command parses FFmpeg version capabilities, and how test suites (`tests/test_contract.py`) enforce these contracts [tests/test_contract.py:1-54]().

Sources: [docs/contract.md:1-42](), [scripts/_contract.py:1-35](), [tests/test_contract.py:1-54]()

---

## 1. Contract Architecture and `docs/contract.md`
The execution contract exposes a programmatic interface consumed by planning agents, bypassing the natural language text in `SKILL.md` [docs/contract.md:1-8](). The contract is generated dynamically at runtime rather than maintained as a static artifact, ensuring that CLI flags and tool schemas never drift from execution code [docs/contract.md:10-18]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["AgentPlanningLayer"] --> B["CommandInterface"]
    end
    subgraph "CodeEntitySpace"
      B --> C["_contract.py:main()"]
      C --> D["TOOL_META"]
      C --> E["argparseParserReflection"]
      E --> F["ToolSpecCollection"]
      G["doctor()"] --> H["FFmpegBinaryInspection"]
    end
    
    style A fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
    style F fill:none,stroke:#333,stroke-width:2px
    style G fill:none,stroke:#333,stroke-width:2px
    style H fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: Contract Generation Architecture bridging natural language planning to runtime code entities.*

Sources: [docs/contract.md:1-18](), [scripts/_contract.py:1-35]()

---

## 2. `ToolSpec` Generation and Schema
Every script in `scripts/` (excluding those prefixed with `_`) corresponds to a public tool [docs/contract.md:12-16](). `scripts/_contract.py` inspects each module's `argparse` parser to construct the `input_schema`, extracting properties, types, defaults, and mutually exclusive groups [docs/contract.md:52-72]().

Properties not expressible via `argparse`—such as architectural roles, required FFmpeg components, verification policies, and idempotency hints—are maintained in the `TOOL_META` dictionary inside `scripts/_contract.py` [scripts/_contract.py:43-89]().

### Core Roles Table

| Role Identifier | Description | Tool Examples |
|-----------------|-------------|---------------|
| `analysis` | Reads media and reports measurements; writes no media [scripts/_contract.py:37]() | `probe`, `scenes` [docs/contract.md:77]() |
| `analysis_and_execution` | Measures by default or with a flag, and can write transformed artifacts [scripts/_contract.py:38]() | `silence`, `loudness`, `sync` [docs/contract.md:78]() |
| `execution` | Writes a new media artifact from input(s); inputs are never mutated [scripts/_contract.py:39]() | `cut`, `fit`, `caption`, `audio`, `render` [docs/contract.md:79]() |
| `verification` | Checks or displays artifacts (probe numbers, compliance rows, contact sheets) [scripts/_contract.py:40]() | `check`, `look`, `verify`, `report` [docs/contract.md:80]() |

Sources: [docs/contract.md:52-81](), [scripts/_contract.py:36-89]()

---

## 3. Doctor Capability Parsing Across FFmpeg Versions
The capability detection subsystem (the `doctor` module within `_contract.py`) queries local binaries to evaluate environment readiness against tool requirements [docs/contract.md:122-132]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
      I["_contract.py:doctor()"] --> J["subprocess.run(ffmpeg -encoders)"]
      I --> K["subprocess.run(ffmpeg -filters)"]
      I --> L["subprocess.run(ffmpeg -bsfs)"]
      I --> M["shutil.which(whisper)"]
      J --> N["CapabilityStateMatrix"]
      K --> N
      L --> N
      M --> N
    end
    
    style I fill:none,stroke:#333,stroke-width:2px
    style J fill:none,stroke:#333,stroke-width:2px
    style K fill:none,stroke:#333,stroke-width:2px
    style L fill:none,stroke:#333,stroke-width:2px
    style M fill:none,stroke:#333,stroke-width:2px
    style N fill:none,stroke:#333,stroke-width:2px
```
*Figure 2: Capability detection flow utilizing process execution and binary output analysis.*

### Capability Evaluation Rules
- **Binary Verification**: `ffmpeg` and `ffprobe` presence is checked via `shutil.which` [tests/test_contract.py:49-50]().
- **Component Scanning**: Encoders, filters, and bitstream filters are parsed dynamically by invoking `ffmpeg -encoders`, `ffmpeg -filters`, and `ffmpeg -bsfs` [docs/contract.md:128-129]().
- **Optional vs Required**: Tool schemas segregate dependencies into `capabilities.required` (unconditional) and `capabilities.optional[]` (tied to specific flags or input codecs like `HDR_X265` or `AUDIO_OUT`) [docs/contract.md:56-57](), [scripts/_contract.py:50-60]().

Sources: [docs/contract.md:122-132](), [scripts/_contract.py:43-60](), [tests/test_contract.py:49-50]()

---

## 4. Contract Verification and Testing (`tests/test_contract.py`)
To prevent drift between contract declarations and script implementations, `tests/test_contract.py` executes validation assertions covering:
1. **Schema Integrity**: Asserts presence of `contract_version`, `skill`, `requirements`, and `tools` [tests/test_contract.py:90-95]().
2. **Version Separation**: Verifies that `contract_version` (e.g., `"1.0"`) remains decoupled from `package.json` version strings [tests/test_contract.py:101-106]().
3. **Dry-Run Compliance**: Confirms that tools support `--dry-run` without executing external FFmpeg processes or creating artifacts [docs/contract.md:100-108]().

Sources: [docs/contract.md:100-108](), [tests/test_contract.py:90-128]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp/server.py](mcp/server.py)
- [scripts/_contract.py](scripts/_contract.py)

</details>



## Purpose and Scope
The MCP Server component (`mcp/server.py`) provides a Model Context Protocol (MCP) server interface using a stdio transport and JSON-RPC 2.0 [mcp/server.py:2-10](). It exposes all 21 CLI tools defined in `scripts/` to AI coding assistants (such as Claude Desktop or Claude Code) without requiring external dependencies beyond the Python standard library [mcp/server.py:2](). 

The server acts strictly as a transport layer [mcp/server.py:4-7](); all tool definitions, input schemas, positional mappings, and argument translation rules are derived dynamically from the machine-readable execution contract (`scripts/_contract.py`) [mcp/server.py:4-7]().

Sources: [mcp/server.py:1-174](), [scripts/_contract.py:1-89]()

---

## Transport and JSON-RPC Protocol Loop
The server reads JSON-RPC 2.0 requests line-by-line from standard input (`sys.stdin.buffer`) and writes responses to standard output (`sys.stdout.buffer`) [mcp/server.py:149-169](). 

Supported methods handled by `handle()` [mcp/server.py:117-128]() include:
- `initialize`: Returns protocol version (`2024-11-05`), server capabilities (`tools`), and server info (`ffmpeg-skill` version from `package.json`) [mcp/server.py:120-121]().
- `tools/list`: Delegates to `tool_list()` to expose all available tool specifications [mcp/server.py:122-123]().
- `tools/call`: Executes a target tool with provided arguments via `call_tool()` [mcp/server.py:124-125]().
- `ping`: Returns an empty result object [mcp/server.py:126-127]().

Notifications (requests lacking an `id` field) are acknowledged and ignored per JSON-RPC specifications [mcp/server.py:159-160](). Unhandled methods raise `KeyError` mapped to JSON-RPC error `-32601`, while runtime exceptions return error `-32000` [mcp/server.py:164-167]().

```mermaid
graph TD
    Client["MCP Client"] -->|"JSON-RPC Request (stdin)"| MainLoop["main() [mcp/server.py:138-170]"]
    MainLoop -->|"handle()"| Router["handle() [mcp/server.py:117-128]"]
    Router -->|"initialize"| Init["Return Protocol Version & Capabilities [mcp/server.py:120-121]"]
    Router -->|"tools/list"| List["tool_list() [mcp/server.py:112-114]"]
    Router -->|"tools/call"| Call["call_tool() [mcp/server.py:87-110]"]
    Router -->|"ping"| Ping["Return {} [mcp/server.py:126-127]"]
    Init --> Resp["JSON-RPC Response (stdout) [mcp/server.py:168-169]"]
    List --> Resp
    Call --> Resp
    Ping --> Resp
```
Sources: [mcp/server.py:117-170]()

---

## Contract-Derived Tool Discovery (`tools/list`)
Tool definitions are not hardcoded inside the MCP server module. Instead, `specs()` queries the machine-readable contract `_contract.py` once per process lifecycle to load all `ToolSpec` entries [mcp/server.py:31-36]().

When a client requests `tools/list`, `tool_list()` iterates through cached specs and transforms them using `_contract.mcp_tool(spec)` [mcp/server.py:112-114](). This translates argparse-derived input schemas into MCP-compatible JSON Schema objects containing descriptions, required fields, and typed parameters.

```mermaid
graph LR
    Contract["_contract.py [scripts/_contract.py:1-30]"] -->|"_contract.build()"| Specs["specs() [mcp/server.py:31-36]"]
    Specs -->|"_contract.mcp_tool(spec)"| ToolList["tool_list() [mcp/server.py:112-114]"]
    ToolList -->|"tools/list Response"| Client["MCP Client"]
```
Sources: [mcp/server.py:31-36](), [mcp/server.py:112-114](), [scripts/_contract.py:1-30]()

---

## Argument Mapping and CLI Translation (`build_argv`)
AI agents pass arguments as flat dictionaries (where keys correspond to argparse argument destination names) [mcp/server.py:4-7](). The function `build_argv(name, args)` converts these dictionaries into an ordered list of command-line arguments suitable for subprocess execution [mcp/server.py:52-84]().

Key behaviors of `build_argv()`:
1. **Raw `argv` Passthrough**: If `args` contains an explicit `argv` list, it is used directly, with `--json` automatically injected if absent (unless exempt) [mcp/server.py:54-58]().
2. **Positional Arguments**: Parameters defined in `_Positional` mapping are extracted first and appended in order without flags [mcp/server.py:39-49](), [mcp/server.py:63-70]().
3. **Optional Flags & Exceptions**: Remaining keys are translated into CLI flags (e.g., `_` replaced with `-`, prefixed by `--`) [mcp/server.py:71-81](). Custom argument remappings defined in `argument_exceptions` within the contract are respected [mcp/server.py:60](). Boolean flags (`True`/`False`) and list values are expanded accordingly [mcp/server.py:71-81]().
4. **JSON Output Enforcement**: Unless the tool is listed in `_contract.MCP_JSON_EXEMPT`, the `--json` flag is appended to ensure machine-parsable outputs [mcp/server.py:56](), [mcp/server.py:82-83]().

Sources: [mcp/server.py:39-84]()

---

## Subprocess Execution and Result Formatting (`call_tool`)
Tool execution is handled by `call_tool(name, args)` [mcp/server.py:87-110](). It validates that the requested tool exists in `specs()` and that the corresponding script file exists at `scripts/{name}.py` [mcp/server.py:88-90]().

Execution flow:
1. Constructs CLI arguments via `build_argv(name, args)` [mcp/server.py:91]().
2. Executes the script using `subprocess.run()` with python interpreter and captures `stdout` and `stderr` [mcp/server.py:92]().
3. Attempts to parse `stdout` as JSON (if it starts with `{` or `[`) to populate `structuredContent` [mcp/server.py:96-98](), [mcp/server.py:107-108]().
4. Handles execution failures (`proc.returncode != 0`), extracting the tail 12 lines of `stderr` and returning an MCP error content structure (`isError: True`) [mcp/server.py:100-103]().
5. On success, returns standard text content alongside optional structured content [mcp/server.py:106-109]().

```mermaid
sequenceDiagram
    participant Client as "MCP Client"
    participant Server as "mcp/server.py"
    participant Contract as "_contract.py"
    participant Script as "scripts/{name}.py"

    Client->>Server: tools/call (name, arguments)
    Server->>Contract: check specs() & POSITIONAL
    Contract--s->Server: ToolSpec & argument_exceptions
    Server->>Server: build_argv(name, arguments)
    Server->>Script: subprocess.run([sys.executable, script, argv])
    Script-->>Server: stdout (JSON/text), stderr, returncode
    alt Success (exit code 0)
        Server->>Server: Parse JSON into structuredContent
        Server-->>Client: Result content & structuredContent
    else Failure (exit code != 0)
        Server->>Server: Capture tail of stderr
        Server-->>Client: isError: True with stderr tail
    end
```
Sources: [mcp/server.py:87-110](), [scripts/_contract.py:1-30]()

---

# Page: Tool Catalog

# Tool Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [references/scripts.md](references/scripts.md)

</details>



The `ffmpeg-skill` toolkit provides **21 local CLI tools** designed to give coding agents deterministic control over media processing [README.md:28-29](). Eschewing fragile shell string concatenation, every tool operates as an independent Python script with typed `argparse` parameters [README.md:43](). These tools are organized into five functional domains: analysis and inspection, editing, audio processing, picture/graphics, and delivery/orchestration.

Each script integrates directly with the core runtime state [README.md:81-92](), exposes its interface via the execution contract [README.md:45](), and functions seamlessly over the Model Context Protocol (MCP) [README.md:28]().

---

### Tool Domain Architecture

```mermaid
flowchart TD
    Catalog[ToolCatalog] --> Analysis[AnalysisAndInspection]
    Catalog --> Editing[EditingTools]
    Catalog --> Audio[AudioTools]
    Catalog --> Picture[PictureAndGraphics]
    Catalog --> Delivery[DeliveryAndOrchestration]

    Analysis --> Probe["scripts/probe.py"]
    Analysis --> Scenes["scripts/scenes.py"]
    Analysis --> Silence["scripts/silence.py"]
    Analysis --> Verify["scripts/verify.py"]
    Analysis --> Look["scripts/look.py"]
    Analysis --> Report["scripts/report.py"]

    Editing --> Cut["scripts/cut.py"]
    Editing --> Join["scripts/join.py"]
    Editing --> Fit["scripts/fit.py"]

    Audio --> AudioProc["scripts/audio.py"]
    Audio --> Loudness["scripts/loudness.py"]
    Audio --> Sync["scripts/sync.py"]

    Picture --> Caption["scripts/caption.py"]
    Picture --> Overlay["scripts/overlay.py"]
    Picture --> Graphics["scripts/graphics.py"]
    Picture --> Color["scripts/color.py"]

    Delivery --> Export["scripts/export.py"]
    Delivery --> Check["scripts/check.py"]
    Delivery --> Render["scripts/render.py"]
    Delivery --> Batch["scripts/batch.py"]
    Delivery --> Multicam["scripts/multicam.py"]
```

Sources: `references/scripts.md:6-29`

---

## 3.1. Analysis and Inspection Tools

Analysis tools enforce the core design rule: **probe first** [README.md:43](). Before any transformation occurs, media files must be measured for stream layouts, container properties, audio levels, and scene changes. This category includes tools for inspecting raw parameters, detecting silence and scene cuts, and generating visual contact sheets or HTML delivery reports [references/scripts.md:6-21]().

For deep technical details, implementations, and flag specifications, see [Analysis and Inspection Tools](#3.1).

Sources: `references/scripts.md:6-21`

---

## 3.2. Editing Tools: Cut, Join, Fit

The editing suite handles temporal and spatial manipulation of video streams while prioritizing **lossless stream copy** whenever possible [README.md:44-46](). Tools in this category execute precise timeline cuts, multi-file concatenation with transitions, speed changes, aspect ratio padding/cropping, and variable-to-constant frame rate conversions [references/scripts.md:7-10]().

For detailed precision levels, fallback logic, and stream-copy boundaries, see [Editing Tools: Cut, Join, Fit](#3.2).

Sources: `references/scripts.md:7-10`

---

## 3.3. Audio Tools

Audio management treats sound as a first-class citizen within the pipeline [README.md:35](). These scripts manage multi-channel layouts, voice chain processing (denoising, compression, ducking), two-pass EBU R128 loudness normalization, and automated cross-correlation for drift correction and A/V sync [references/scripts.md:25-28]().

For implementation details on typed dynamics and normalization passes, see [Audio Tools](#3.3).

Sources: `references/scripts.md:25-28`

---

## 3.4. Picture, Text and Graphics Tools

Visual enhancements, subtitle generation, and color grading are handled by dedicated graphics and text modules [README.md:28](). This domain covers speech-to-text transcription (via optional local Whisper engines), Advanced Substation Alpha (ASS) karaoke rendering, image overlays, motion-graphics templates, and HDR-to-SDR tone mapping with 3D LUT applications [references/scripts.md:17-26]().

For complete configurations on subtitles, HDR tags, and templates, see [Picture, Text and Graphics Tools](#3.4).

Sources: `references/scripts.md:17-26`

---

## 3.5. Delivery and Orchestration Tools

Orchestration tools tie individual operations together into reproducible pipelines [README.md:28](). Using `render.py` with `project.json` files, complex multi-step edits can be run deterministically [references/scripts.md:11](). This group also handles platform pre-delivery compliance checks (`check.py`), export presets (`export.py`), cached folder batching (`batch.py`), and multi-camera synchronization (`multicam.py`) [references/scripts.md:11-29]().

```mermaid
flowchart LR
    NLReq["User Natural Language Request"] --> Skill["SKILL.md Agent Instructions"]
    Skill --> RenderExec["scripts/render.py project.json"]
    RenderExec --> BatchExec["scripts/batch.py recipe.json"]
    BatchExec --> CheckExec["scripts/check.py --platform reels"]
    CheckExec --> ExportExec["scripts/export.py --preset reels"]
```

Sources: `README.md:81-92`, `references/scripts.md:11-29`

For comprehensive orchestration workflows and platform specifications, see [Delivery and Orchestration Tools](#3.5).

Sources: `references/scripts.md:11-29`

---

# Page: Analysis and Inspection Tools

# Analysis and Inspection Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [scripts/look.py](scripts/look.py)
- [scripts/loudness.py](scripts/loudness.py)
- [scripts/probe.py](scripts/probe.py)
- [scripts/report.py](scripts/report.py)
- [scripts/scenes.py](scripts/scenes.py)
- [scripts/silence.py](scripts/silence.py)
- [scripts/verify.py](scripts/verify.py)
- [tests/bench_scenes.py](tests/bench_scenes.py)
- [tests/bench_silence.py](tests/bench_silence.py)

</details>



The analysis and inspection tools provide foundational measurements, diagnostics, EDLs (Edit Decision Lists), contact sheets, and delivery reports. These scripts allow agents and developers to query media specifications, extract reference frames, detect scene changes and silences, verify real-world footage across diverse codecs, and compile single-file HTML delivery reports.

The tools covered in this section include:
- `scripts/probe.py`: Compact JSON media property inspection and level analysis.
- `scripts/scenes.py`: Scene transition detection via `scdet` and audio energy envelope analysis.
- `scripts/silence.py`: Dead-air detection (`silencedetect`) and EDL generation.
- `scripts/loudness.py`: Two-pass EBU R128 loudness measurement and normalization.
- `scripts/look.py`: Single-frame, comparison, and multi-tile contact sheet extraction.
- `scripts/verify.py`: Real-footage test suite executing a complete toolchain sequence.
- `scripts/report.py`: Single-file HTML delivery report generator with embedded base64 assets.

Sources: `scripts/probe.py:1-70](), `scripts/scenes.py:1-189`(), `scripts/silence.py:1-124`(), `scripts/loudness.py:1-98`(), `scripts/look.py:1-118`(), `scripts/verify.py:1-167`(), `scripts/report.py:1-133`()

---

## 1. Media Probing and Feature Inspection (`probe.py`)

`scripts/probe.py` inspects media files and returns a structured JSON summary or human-readable line (`--compact`). It evaluates duration, framerate (flagging suspected variable frame rates), resolution, codecs, pixel format, color space, audio channels, and sample rate. When invoked with `--analyze`, it samples picture levels via `analyze_levels()` to flag Log-looking footage.

```mermaid
graph TD
  A["UserCLIInput"] --> B["scripts/probe.py:main()"]
  B --> C["_common.py:probe()"]
  C --> D["ffprobeSubprocess"]
  B --> E["_common.py:analyze_levels()"]
  E --> F["ffmpegLevelSampling"]
  C & E --> G["JSONOrCompactOutput"]
```

Sources: `scripts/probe.py:18-65`()

---

## 2. Scene Detection and Highlight Proposals (`scenes.py`)

`scripts/scenes.py` identifies scene boundaries and audio energy peaks to propose highlight segments without requiring full video playback.

### Implementation Details
- **Scene Cuts:** Uses ffmpeg's `scdet` filter via `detect_scenes()`, filtering out sustained motion, flashes, and fast pans by requiring cuts to exceed a median neighborhood ratio [scripts/scenes.py:29-73]().
- **Audio Envelope:** Constructs a 0.5-second RMS energy profile from downmixed audio samples via `audio_envelope()` [scripts/scenes.py:76-89]().
- **Highlights & EDLs:** Ranks scenes by audio RMS and duration budgets to generate Edit Decision Lists (`--edl`) or contact sheet grids (`--sheet`) [scripts/scenes.py:138-146]().

Sources: `scripts/scenes.py:29-146`()

---

## 3. Silence Detection and Audio Loudness (`silence.py`, `loudness.py`)

`scripts/silence.py` automates jump-cut editing by locating quiet stretches using `silencedetect`, applying safety margins, and filtering out short gaps [scripts/silence.py:24-54](). `scripts/loudness.py` performs two-pass EBU R128 loudness normalization (`loudnorm`) to hit target integrated loudness (`-I`) and true peak (`--tp`) ceilings without pumping artifacts [scripts/loudness.py:25-40]().

```mermaid
graph TD
  A["MediaInput"] --> B["scripts/silence.py:detect()"]
  B --> C["silencedetectFilter"]
  C --> D["scripts/silence.py:keep_ranges()"]
  D --> E["EDLFileExport"]
  D --> F["ffmpegSelectFilter"]
```

Sources: `scripts/silence.py:24-54](), `scripts/loudness.py:25-40`()

---

## 4. Visual Inspection and Contact Sheets (`look.py`)

`scripts/look.py` extracts single frames (`--at`), side-by-side comparisons (`--compare`), or multi-tile contact sheets (`--tiles`) as PNG images. For HDR sources, it automatically applies an internal tone-mapping filter chain to ensure agents inspect representative SDR-mapped color spaces rather than raw PQ/HLG signals [scripts/look.py:53-59]().

| Feature Flag | Argument Pattern | Description |
| :--- | :--- | :--- |
| Contact Sheet | `--tiles COLSxROWS --width N` | Generates an $N$-pixel wide grid sampled evenly across media duration [scripts/look.py:90-103]() |
| Single Frame | `--at TIME` | Extracts a specific timecode with an optional HMS timecode burn-in [scripts/look.py:79-87]() |
| Side-by-Side | `--compare FILE --at TIME` | Scales and stitches two video frames into an `hstack` layout [scripts/look.py:62-76]() |

Sources: `scripts/look.py:29-113`()

---

## 5. Real-Footage Verification and Delivery Reports (`verify.py`, `report.py`)

`scripts/verify.py` executes a comprehensive multi-step test suite against real-world media files (phone HDR, GoPro, OBS captures, Log footage, Zoom recordings) [scripts/verify.py:1-166](). Each file undergoes probing, lossless cutting, accurate cutting, padding (`fit.py`), caption rendering, text overlay, contact sheet generation, color conversion, and loudness measurement.

`scripts/report.py` compiles these metrics into a single-file HTML delivery report (`report.html`) containing:
- Before and after media property tables [scripts/report.py:62-74]().
- Base64-encoded contact sheets generated via `look.py` [scripts/report.py:27-35]().
- Integrated loudness and true peak measurements [scripts/report.py:37-43]().
- Platform compliance tables produced by `check.py` [scripts/report.py:46-52]().
- Verbatim execution notes and command history [scripts/report.py:102-130]().

Sources: `scripts/verify.py:48-140](), `scripts/report.py:27-52`()

---

# Page: Editing Tools: Cut, Join, Fit

# Editing Tools: Cut, Join, Fit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [evals/run.py](evals/run.py)
- [scripts/color.py](scripts/color.py)
- [scripts/cut.py](scripts/cut.py)
- [scripts/fit.py](scripts/fit.py)
- [scripts/join.py](scripts/join.py)
- [scripts/sync.py](scripts/sync.py)

</details>



## Purpose and Scope

This page details the core temporal and spatial editing tools in `ffmpeg-skill`: `scripts/cut.py` (segmentation and extraction), `scripts/join.py` (concatenation, crossfading, and multi-source layout normalisation), and `scripts/fit.py` (duration re-timing, aspect ratio adjustment, and frame-rate conformance). These scripts operate as high-level orchestration wrappers around FFmpeg filters and demuxers, prioritizing lossless stream copy when possible and falling back to precise re-encoding based on configuration flags and content geometry.

Sources: `[scripts/cut.py:1-21]`, `[scripts/join.py:1-21]`, `[scripts/fit.py:1-15]()`

---

## 1. Cut Operations (`scripts/cut.py`)

The `cut.py` tool extracts single segments or multiple time ranges from video and audio inputs. It implements a two-tier execution strategy: default lossless stream copying (`-c copy`) with keyframe snapping, and an optional `--accurate` re-encoding mode that guarantees sample-level (audio) or frame-level (video) precision.

### Precision Levels and Fallback Logic

When executing a cut, `cut.py` evaluates the output requirements and stream properties to establish a precision classification via `precision_of()`:
* **`packet`**: Stream copy mode where cuts align strictly to container packets (audio) or keyframes (video) `[scripts/cut.py:67-77]()`.
* **`sample`**: Decoded audio trimmed precisely to the sample and written losslessly (e.g., PCM, FLAC) `[scripts/cut.py:78-80]()`.
* **`codec_frame`**: Decoded audio trimmed to the sample, then framed by a lossy encoder (e.g., AAC 1024, MP3 1152) which embeds encoder priming delays `[scripts/cut.py:78-80]()`.
* **`frame`**: Re-encoded video with frame-exact visual boundaries and sample-trimmed audio underneath `[scripts/cut.py:81]()`.

If stream copy is attempted (`reencode=False`) and the resulting file duration deviates from the requested duration beyond the configured `--tolerance` (default `0.5` seconds), `cut_one()` automatically falls back to re-encoding the segment `[scripts/cut.py:111-117]()`.

### Code Execution Flow

```mermaid
graph TD
    A["CLIInvocation"] --> B["parse_segments"]
    B --> C["cut_one"]
    C --> D{"reencode flag or audio container mismatch?"}
    D -- "Yes" --> E["encode_args"]
    D -- "No" --> F["copy_args"]
    E --> G["run ffmpeg with filter chain"]
    F --> H["run ffmpeg stream copy"]
    H --> I{"duration error > tolerance?"}
    I -- "Yes" --> J["recursive fallback to reencode"]
    I -- "No" --> K["emit result metadata"]
    G --> K
    J --> G

    subclass A,B,C,D,E,F,G,H,I,J,K process
```
Sources: `[scripts/cut.py:31-46]`, `[scripts/cut.py:67-117]()`

---

## 2. Join Operations (`scripts/join.py`)

The `join.py` tool concatenates two or more media inputs, automatically normalising spatial resolution, frame rates, sample rates, and channel layouts.

### Audio Join vs Video Join Routing

The script inspects all input streams via `probe()`. If all inputs are audio-only (`all(not m.get("video") for m in metas)`), execution routes to `join_audio()` `[scripts/join.py:107-112]()`. 

`join_audio()` performs the following sequence:
1. Resolves target sample rate (defaulting to the first clip's rate via `--sample-rate`) and channel layout (defaulting to the widest channel count via `--channels`) `[scripts/join.py:41-47]()`.
2. Applies an `aformat` filter to every input stream to enforce uniformity `[scripts/join.py:59]()`.
3. Constructs an audio filter chain using either `concat` (for butt-joins when `--transition none`) or `acrossfade` with triangular windows (`c1=tri:c2=tri`) for crossfaded transitions `[scripts/join.py:60-67]`.

For video inputs, `join.py` normalizes frame dimensions and pixel aspect ratios to the first clip (or explicit overrides via `--width`, `--height`, and `--fps`), applying `xfade` filter graphs for video transitions and `acrossfade` for synchronized audio tracks.

### Layout Normalization Flow

```mermaid
graph TD
    A["CLIInputs"] --> B["probe metadatas"]
    B --> C{"all inputs audio-only?"}
    C -- "Yes" --> D["join_audio"]
    C -- "No" --> E["resolve master video dimensions width height fps"]
    D --> F["aformat sample rate and channel layout normalisation"]
    F --> G{"transition == none?"}
    G -- "Yes" --> H["concat filter graph"]
    G -- "No" --> I["acrossfade filter graph with tri windows"]
    E --> J["scale pad and setpts graph construction"]
    H --> K["encode output stream"]
    I --> K
    J --> K

    subclass A,B,C,D,E,F,G,H,I,J,K process
```
Sources: `[scripts/join.py:33-82]`, `[scripts/join.py:105-128]()`

---

## 3. Fit and Retime Operations (`scripts/fit.py`)

The `fit.py` script adjusts a media file's duration, frame rate, and aspect ratio.

### Duration Re-timing via Speed and Trim

* **Speed Method (`--method speed`)**: Computes a time scaling factor `factor = src_dur / target`. It applies `setpts=1/factor*PTS` to the video stream and chains `atempo` filters via `atempo_chain()` to preserve audio pitch across extreme compression or expansion factors `[scripts/fit.py:104-119]()`.
  * `atempo` limitations (accepting `0.5..100` per instance) are bypassed by chaining factors iteratively `[scripts/fit.py:38-49]()`.
  * Slow-motion rendering quality can be enhanced using `--smooth interpolate` (`minterpolate`) or `--smooth blend` (`tblend`) `[scripts/fit.py:66-67, 113-117]()`.
* **Trim Method (`--method trim`)**: Truncates or centers the clip window using `-ss` and `-t` parameters without re-encoding speed transformations `[scripts/fit.py:122-128]()`.

### Aspect Ratio and Frame Rate Conformance

Aspect ratios are parsed into `fractions.Fraction` objects (`[scripts/fit.py:27-35]()`). Scaling filters utilize `force_original_aspect_ratio=decrease` with `pad` (letterbox/pillarbox) or `force_original_aspect_ratio=increase` with `crop` to achieve exact target geometries while maintaining even pixel dimensions via `even()` `[scripts/fit.py:52-54, 139-145]()`. Variable Frame Rate (VFR) sources are automatically detected and forced to Constant Frame Rate (CFR) when `--fps` is provided or inferred `[scripts/fit.py:76, 147-149]()`.

Sources: `[scripts/fit.py:27-49]`, `[scripts/fit.py:99-149]()`

---

## Summary of Editing Tool Capabilities

| Tool | Primary Purpose | Key Flags | Core FFmpeg Filters / Mechanisms |
| :--- | :--- | :--- | :--- |
| `cut.py` | Segment extraction & joining | `--start`, `--end`, `--segments`, `--accurate`, `--tolerance` | `-c copy`, `atrim`, `asetpts`, keyframe snapping |
| `join.py` | Multi-clip concatenation & crossfading | `--transition`, `--duration`, `--sample-rate`, `--channels` | `xfade`, `acrossfade`, `concat`, `aformat` |
| `fit.py` | Duration re-timing & aspect fitting | `--duration`, `--method`, `--aspect`, `--fit`, `--smooth`, `--fps` | `setpts`, `atempo`, `minterpolate`, `scale`, `pad`, `crop` |

Sources: `[scripts/cut.py:120-130]`, `[scripts/join.py:85-101]`, `[scripts/fit.py:58-77]()`

---

# Page: Audio Tools

# Audio Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [evals/agent_prompts_24.json](evals/agent_prompts_24.json)
- [evals/results/iteration-2.json](evals/results/iteration-2.json)
- [scripts/audio.py](scripts/audio.py)
- [scripts/check.py](scripts/check.py)
- [scripts/cut.py](scripts/cut.py)
- [scripts/loudness.py](scripts/loudness.py)
- [scripts/render.py](scripts/render.py)
- [scripts/scenes.py](scripts/scenes.py)
- [scripts/sync.py](scripts/sync.py)
- [tests/bench_scenes.py](tests/bench_scenes.py)
- [tests/bench_silence.py](tests/bench_silence.py)

</details>



Purpose and scope: This document covers the technical architecture and implementation details of the audio processing toolchain within `ffmpeg-skill`. Specifically, it details `scripts/audio.py` for voice clean-up, denoising, and typed dynamics [scripts/audio.py:1-18](), `scripts/loudness.py` for two-pass EBU R128 loudness normalization [scripts/loudness.py:1-14](), and `scripts/sync.py` for audio cross-correlation and clock drift correction [scripts/sync.py:1-18]().

---

## 3.3.1. Voice Chain and Dynamic Processing (`audio.py`)

The `scripts/audio.py` script provides audio post-processing pipelines, including adaptive denoising (`--denoise`), speech presets (`--voice`), background music mixing with auto-ducking (`--duck`), and typed dynamics (`--compress`, `--limit`) [scripts/audio.py:8-17]().

### Voice Chain Pipeline
The default speech clean-up chain is defined as a constant string `VOICE_CHAIN` in [scripts/audio.py:25-25]():
```python
VOICE_CHAIN = "highpass=f=80,deesser=i=0.4,afftdn=nf=-25:tn=1,acompressor=threshold=-18dB:ratio=3:attack=5:release=80:makeup=2"
```
This chain sequentially applies:
1. `highpass`: Filters out low-frequency rumble below 80 Hz [scripts/audio.py:25]().
2. `deesser`: Reduces harsh sibilance (`i=0.4`) [scripts/audio.py:25]().
3. `afftdn`: Adaptive FFT denoiser with noise floor `-25` dB and musical noise suppression enabled (`tn=1`) [scripts/audio.py:25]().
4. `acompressor`: Gentle compression (threshold `-18` dB, ratio `3:1`, attack `5` ms, release `80` ms, makeup gain `2` dB) [scripts/audio.py:25]().

### Typed Dynamics Configuration
Dynamic range processors (`acompressor`, `alimiter`, `agate`) are exposed via typed command-line flags. Each flag is mapped to a specific FFmpeg filter option and validated against boundaries defined in the `DYNAMICS` dictionary [scripts/audio.py:27-52](). 

The function `dynamics_filter(name, args)` iterates over these configurations, converts decibel thresholds to linear amplitudes via `db_to_linear()`, and constructs the validated filter string [scripts/audio.py:55-73]().

### Diagram: Voice Chain Data Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        InputAudio["Input Audio Track"] --> CleanSpeech["Clean Up Speech"]
        CleanSpeech --> Compress["Apply Dynamic Range Compression"]
        Compress --> MixMusic["Mix Background Music with Auto-Ducking"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        InputAudio --> AudioMain["scripts/audio.py main()"]
        AudioMain --> VoiceChainExec["VOICE_CHAIN string evaluation"]
        VoiceChainExec --> DynFilter["dynamics_filter() with DYNAMICS dict"]
        DynFilter --> RunFFmpeg["run(cmd) with ffmpeg_base()"]
    end
```
Sources: [scripts/audio.py:1-73]()

---

## 3.3.2. EBU R128 Loudness Normalization (`loudness.py`)

The `scripts/loudness.py` utility implements a two-pass EBU R128 broadcast normalization workflow using the `loudnorm` filter to prevent the pumping artifacts common in single-pass implementations [scripts/loudness.py:1-7]() .

### Two-Pass Measurement and Application
1. **Pass 1 (`measure`)**: The input file is scanned by running FFmpeg with `loudnorm=I={I}:TP={tp}:LRA={lra}:print_format=json` directed to a null output [scripts/loudness.py:28-30](). The function `measure()` parses the JSON metadata block extracted from stderr via regular expressions [scripts/loudness.py:31-34]().
2. **Pass Analysis Check**: If the audio is completely silent (`silent: True`), execution terminates to prevent division-by-zero or infinite normalization errors [scripts/loudness.py:35-40]().
3. **Pass 2 (Normalization)**: Measured parameters (`measured_I`, `measured_TP`, `measured_LRA`, `measured_thresh`, `offset`) are fed back into the second-pass `loudnorm` filter invocation alongside `linear=true` [scripts/loudness.py:74-78]().

### Diagram: Loudness Normalization Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        MeasurePhase["Pass 1: Measure Audio LUFS & True Peak"] --> CheckSilence["Validate Non-Silent Audio"]
        CheckSilence --> ApplyNorm["Pass 2: Linear R128 Normalization"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        MeasurePhase --> MeasureFunc["scripts/loudness.py measure()"]
        MeasureFunc --> ParseJSON["re.search JSON & parse input_i"]
        ParseJSON --> CheckSilence
        CheckSilence --> ApplyNorm --> RunPass2["run(cmd) with loudnorm filter graph"]
    end
```
Sources: [scripts/loudness.py:1-93]()

---

## 3.3.3. Audio Cross-Correlation and Synchronization (`sync.py`)

The `scripts/sync.py` module detects temporal offsets between two recordings (e.g., a camera scratch track and a dedicated microphone WAV) using audio cross-correlation implemented entirely in the Python standard library [scripts/sync.py:1-8]().

### Implementation Details
* **Decoding**: Both input streams are decoded via FFmpeg into raw mono 8 kHz PCM (`SR = 8000`) [scripts/sync.py:31-59]().
* **Envelope Generation**: `envelope()` computes the RMS energy per block and removes the mean so silent segments do not artificially correlate [scripts/sync.py:61-70]().
* **FFT Correlation**: A custom iterative radix-2 Cooley-Tukey `fft()` and `ifft()` implementation computes the cross-correlation over frequency domains [scripts/sync.py:73-107]().
* **Scoring Constants**: 
  * `MIN_OVERLAP_FRACTION = 0.35`: Lags whose overlap is shorter than 35% of the shorter track are filtered out [scripts/sync.py:46]().
  * `OVERLAP_WEIGHT_EXP = 0.5`: Normalized similarity is weighted by overlap fraction exponent to prevent partial window matches from beating true longer overlaps [scripts/sync.py:47]().

### Diagram: Sync Pipeline
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        DecodeTracks["Decode Tracks to Mono 8kHz PCM"] --> ComputeEnvelopes["Compute Mean-Removed RMS Envelopes"]
        ComputeEnvelopes --> FFTCorr["FFT-based Cross-Correlation"]
        FFTCorr --> RefineLag["Refine Offset & Compute Confidence"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        DecodeTracks --> DecodeMono["scripts/sync.py decode_mono()"]
        DecodeMono --> ComputeEnvelopes --> EnvelopeFunc["envelope()"]
        EnvelopeFunc --> FFTCorr --> FFTImpl["fft() & ifft()"]
        FFTImpl --> RefineLag --> CrossCorr["cross_correlate() with MIN_OVERLAP_FRACTION"]
    end
```
Sources: [scripts/sync.py:1-163]()

---

# Page: Picture, Text and Graphics Tools

# Picture, Text and Graphics Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/brand.json](examples/brand.json)
- [scripts/caption.py](scripts/caption.py)
- [scripts/color.py](scripts/color.py)
- [scripts/fit.py](scripts/fit.py)
- [scripts/graphics.py](scripts/graphics.py)
- [scripts/overlay.py](scripts/overlay.py)

</details>



This page covers the tools dedicated to visual overlays, subtitle generation, speech-to-text transcription, motion-graphics templates, and color/HDR management within the `ffmpeg-skill` toolkit. These capabilities are implemented primarily through `scripts/caption.py`, `scripts/overlay.py`, `scripts/graphics.py`, and `scripts/color.py`, leveraging underlying FFmpeg filters such as `drawtext`, `drawbox`, `zscale`, `lut3d`, and `overlay`.

---

## 1. Subtitles and Transcription (`caption.py`)

The `caption.py` script handles burning SRT or ASS subtitles into videos, converting plain text cue sheets into SRT format, and interfacing with local offline Automatic Speech Recognition (ASR) engines to generate transcripts automatically.

### Key Functions and Data Flow
* `parse_text_cues()`: Parses plain text line inputs with explicit timecodes (`0:00-0:03 Hello`) or automatically spaces them using `--auto-seconds` [scripts/caption.py:35-60]().
* `transcribe()`: Acts as a local ASR bridge. It extracts a mono 16kHz WAV file (`audio.wav`) and sequentially attempts to invoke `whisper-cli`/`whisper.cpp`, `faster-whisper`, or the `openai-whisper` Python/CLI modules [scripts/caption.py:63-125]().
* `parse_srt()` / `write_srt()`: Handle standard SubRip Text parsing and serialization [scripts/caption.py:128-150]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PlainTextCues"] --> B["SubtitleGeneration"]
        C["VideoFile"] --> D["AudioExtraction"]
    end

    subgraph "CodeEntitySpace"
        B --> E["parse_text_cues(path, auto_seconds, gap)"]
        D --> F["transcribe(video, out_srt, language, model)"]
        F --> G["whisper.cpp / faster-whisper / openai-whisper"]
        E --> H["write_srt(cues, path)"]
        G --> I["parse_srt(path)"]
    end

    E --> J["FFmpegBurnIn"]
    I --> J
    J --> K["OutputVideo"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [scripts/caption.py:1-150]()*

---

## 2. Image and Text Overlays (`overlay.py`)

The `overlay.py` tool composites images, logos, or single text titles onto video streams with precise control over coordinates, temporal windows (`--start`, `--end`), variable opacity, and linear fade animations.

### Implementation Details
* `position_exprs()`: Translates semantic position names (`top-right`, `bottom-left`, `center`, etc.) or custom `X,Y` coordinate strings into FFmpeg filter expressions, adjusting dimensions (`W`/`H` vs `text_w`/`text_h`) when operating in text-drawing mode [scripts/overlay.py:33-50]().
* `enable_expr()`: Constructs time-based evaluation strings using `gte(t,start)` or `between(t,start,end)` [scripts/overlay.py:53-60]().
* `alpha_expr()`: Dynamically calculates alpha values incorporating linear fade-in and fade-out durations [scripts/overlay.py:62-73]().

Brand integration is supported via `--logo` and `--brand`, reading properties from `brand.json` for default positioning, scale, and opacity [scripts/overlay.py:109-128]().

*Sources: [scripts/overlay.py:1-199]()*

---

## 3. Motion-Graphics Templates (`graphics.py`)

The `graphics.py` tool generates motion graphics programmatically using internal FFmpeg filters (`drawbox`, `drawtext`, `color`, `overlay`) without relying on external image assets or proprietary project files.

### Templates Catalog
* `lower-third`: Renders a sliding background bar and accent strip alongside a primary name and secondary title [scripts/graphics.py:88-107]().
* `title`: Centered title card with optional subtitle and fade transitions [scripts/graphics.py:109-118]().
* `chapter` / `bug`: Corner chips or persistent text overlays (e.g., `@handle` or `LIVE`) [scripts/graphics.py:120-123]().
* `progress`: Thin bottom-anchored progress bar reflecting stream progression.
* `countdown`: Large numerical countdown display.

Colors, fonts, and safe margins are inherited directly from `brand.json` structures or overridden via CLI arguments (`--primary`, `--text-color`, `--font`) [scripts/graphics.py:63-68]().

*Sources: [scripts/graphics.py:1-166](), [examples/brand.json:1-28]()*

---

## 4. Color Management, HDR, and LUTs (`color.py`)

The `color.py` script manages color conversions, tone-mapping of high dynamic range sources to standard dynamic range (SDR), 3D LUT applications via `.cube` files, and metadata tagging corrections.

### Core Processing Operations
* **HDR to SDR Tone Mapping**: `hdr_to_sdr_chain()` constructs a robust conversion pipeline using `zscale` and `tonemap` filters (supporting curves like `hable`, `mobius`, `bt2390`, etc.) [scripts/color.py:25-39]().
* **LUT Application**: Applies 3D `.cube` look-up tables with optional blending against the original stream (`lut3d=file=...`) [scripts/color.py:116-125]().
* **Dolby Vision Stripping**: `--strip-dovi` removes Dolby Vision RPU metadata packets from HEVC streams using bitstream filters (`filter_units=remove_types=62`), allowing fallback to base HLG/HDR10 layers [scripts/color.py:68-82]().
* **Metadata Retagging**: Rewrites container color tags (`-colorspace`, `-color_primaries`, `-color_trc`) via stream copying, falling back to a clean re-encode if the container restricts tag-only modification [scripts/color.py:84-107]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["HDRInputVideo"] --> B["ToneMapToSDR"]
        C["LogFootage"] --> D["Apply3DLUT"]
        E["DolbyVisionHEVC"] --> F["StripDVMetadata"]
        G["WronglyTaggedClip"] --> H["RetagMetadata"]
    end

    subgraph "CodeEntitySpace"
        B --> I["hdr_to_sdr_chain(meta, tonemap, peak, desat)"]
        D --> J["lut3d=file=..."]
        F --> K["ffmpeg_base() + -bsf:v filter_units=remove_types=62"]
        H --> L["run(cmd) with -colorspace / -color_primaries"]
        I --> M["run(cmd)"]
        J --> M
        K --> M
        L --> M
    end

    M --> N["OutputFile"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [scripts/color.py:1-138]()*

---

# Page: Delivery and Orchestration Tools

# Delivery and Orchestration Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/agent_prompts_24.json](evals/agent_prompts_24.json)
- [evals/results/iteration-2.json](evals/results/iteration-2.json)
- [examples/make_demo.sh](examples/make_demo.sh)
- [scripts/audio.py](scripts/audio.py)
- [scripts/batch.py](scripts/batch.py)
- [scripts/check.py](scripts/check.py)
- [scripts/export.py](scripts/export.py)
- [scripts/multicam.py](scripts/multicam.py)
- [scripts/render.py](scripts/render.py)

</details>



This section covers the tools responsible for pre-delivery compliance verification, multi-format export packaging, declarative project execution pipelines, directory-level batch processing with caching, and multi-camera synchronization. These tools represent the highest-level orchestrators in `ffmpeg-skill`, turning isolated media filters into cohesive production workflows.

---

### 3.5.1 Platform Compliance and Pre-Delivery Checks (`check.py`)

The `check.py` script validates media files against platform-specific distribution specifications [scripts/check.py:2-6](). It inspects video codecs, frame rates, aspect ratios, durations, file sizes, integrated loudness (LUFS), and true peak (TP) levels [scripts/check.py:4-6]().

#### Platform Specifications (`SPECS`)
The compliance rules are defined in the `SPECS` dictionary, mapping platform identifiers to their target constraints [scripts/check.py:25-35](). Supported platforms include `youtube`, `shorts`, `reels`, `tiktok`, `x`, `linkedin`, `broadcast` (EBU R128), `podcast`, and `custom` [scripts/check.py:8-15]().

```python
SPECS: Dict[str, Dict[str, Any]] = {
    "youtube":   {"max_duration": 12 * 3600, "aspects": ["16:9", "9:16", "1:1", "4:3"], "min_height": 720, "fps_max": 60, "codecs": ["h264", "hevc", "prores", "av1", "vp9"], "max_bytes": 256 * 1024 ** 3, "lufs": -14, "lufs_tol": 2.0, "tp": -1.0, "sdr_only": False},
    "reels":     {"max_duration": 90, "aspects": ["9:16", "4:5", "1:1"], "min_height": 1080, "fps_max": 60, "codecs": ["h264", "hevc"], "max_bytes": 4 * 1024 ** 3, "lufs": -14, "lufs_tol": 2.0, "tp": -1.0, "sdr_only": True},
    "broadcast": {"max_duration": None, "aspects": ["16:9"], "min_height": 1080, "fps_max": 60, "codecs": ["prores", "dnxhd", "h264", "hevc", "mpeg2video"], "max_bytes": None, "lufs": -23, "lufs_tol": 1.0, "tp": -1.0, "sdr_only": False},
}
```
*(Excerpt showing sample platform specs from `[scripts/check.py:25-35]()`)*

#### Judgement vs. Format Checks
When evaluating checks, `check.py` categorizes rows into two distinct types (`judgement` vs `format`) [scripts/check.py:89-95]():
*   **Format Rows**: Mechanical fixes that can be applied automatically without creative side-effects (e.g., container muxing, container tags).
*   **Judgement Rows**: Parameters that alter the artistic content or structure (`duration`, `aspect`, `loudness`, `fps`, `resolution`) [scripts/check.py:89](). These require human or agent decisions (e.g., choosing whether to `cut.py` or `fit.py` to fix a duration violation) [scripts/check.py:91-99]().

Loudness measurement is performed by `measure_loudness()`, which executes a two-pass analysis using FFmpeg's `loudnorm` filter and parses JSON output from `stderr` [scripts/check.py:38-48]().

```mermaid
graph TD
    InputMedia["InputFile"] --> ProbeCheck["probe() & measure_loudness()"]
    ProbeCheck --> SpecMatch["Platform SPECS Evaluation"]
    SpecMatch --> RowGen["Generate Compliance Rows"]
    RowGen --> JudgementClass{"Check Type"}
    JudgementClass -->|Format| MechFix["Mechanical Fix Available"]
    JudgementClass -->|Judgement| AgentDecision["Agent/User Decision Required<br/>(cut.py / fit.py / color.py)"]
    MechFix --> TableOutput["Print PASS/WARN/FAIL Table"]
    AgentDecision --> TableOutput
```
*Figure 3.5.1: Pre-delivery compliance evaluation flow in `check.py`.*

Sources: `[scripts/check.py:1-117]()`

---

### 3.5.2 Delivery Presets and Output Packaging (`export.py`)

The `export.py` script handles final rendering using curated delivery presets [scripts/check.py:2](). It manages video scaling, aspect ratio padding/cropping, CFR enforcement, BT.709 color tagging, and audio bitrates [scripts/check.py:2-4]().

#### Preset Definitions (`PRESETS`)
Presets are stored in the `PRESETS` dictionary [scripts/check.py:27-35]() and include:
*   `youtube` / `youtube4k`: H.264 CRF 18, high profile, AAC 192k [scripts/check.py:28-29]().
*   `reels`: 1080x1920 (9:16), H.264 CRF 20, 30fps, max 90s [scripts/check.py:30]().
*   `x`: 1280x720, H.264 CRF 22, max 140s [scripts/check.py:31]().
*   `prores`: ProRes 422 HQ `.mov` master with PCM 16-bit audio [scripts/check.py:32]().
*   `h265`: HEVC CRF 24 with `hvc1` tag for Apple compatibility [scripts/check.py:33]().
*   `gif`: 480px wide palette-optimized GIF at 12fps [scripts/check.py:34]().

#### Scaling and Padding Logic
When scaling inputs to match a preset frame, `export.py` uses `force_original_aspect_ratio` with either `decrease` (padding with `--fit pad`) or `increase` (cropping with `--fit crop`) [scripts/check.py:45,72-78](). MP4 exports automatically append `-movflags +faststart` to optimize web streaming delivery [scripts/check.py:104-105]().

```mermaid
graph TD
    InputFile["Input Video/Audio"] --> PresetSelect["Select Preset (--preset)"]
    PresetSelect --> HDRCheck{"Is Source HDR?"}
    HDRCheck -->|Yes & Not ProRes| HDRWarning["Log SDR Warning<br/>(Suggest color.py --to-sdr)"]
    HDRCheck -->|No / ProRes| ScalePad["Scale & Fit Filters<br/>(pad / crop)"]
    HDRWarning --> ScalePad
    ScalePad --> Encoder["Apply Encoder & CRF<br/>(-c:v libx264 -crf 18)"]
    Encoder --> ColorTags["Apply BT.709 Tags"]
    ColorTags --> MuxFast["Apply +faststart (MP4)"]
    MuxFast --> FinalOutput["Output Delivery File"]
```
*Figure 3.5.2: Encoding and packaging pipeline in `export.py`.*

Sources: `[scripts/export.py:1-120]()`

---

### 3.5.3 Declarative Pipelines (`render.py`)

The `render.py` script implements a declarative workflow where an entire editing pipeline is defined in a single `project.json` file [scripts/render.py:2-4](). Sources remain untouched while intermediate assets are managed inside a work directory [scripts/render.py:3-4]().

#### Pipeline Stage Ordering
Stages execute in strict sequence; missing stages are skipped automatically [scripts/render.py:34-36]():
1. `clips`: Cuts and speed adjustments [scripts/render.py:34,135-157]()
2. `join`: Concatenation and transitions `[scripts/render.py:165-]()`
3. `silence`: Removal of dead air
4. `fit`: Duration and aspect ratio conformance
5. `captions`: Burn-in subtitles and ASS karaoke
6. `graphics`: Opening titles and lower-thirds
7. `overlays`: Watermarks, logos, and box text
8. `audio`: Voice chain, noise reduction, music bed, and auto-ducking
9. `loudness`: Two-pass EBU R128 normalization (`loudness.py`)
10. `export`: Preset packaging (`export.py`)
11. `check`: Platform compliance validation (`check.py`)

#### Sibling Execution Wrapper (`sh()`)
`render.py` invokes sibling CLI scripts via the helper function `sh()`, forwarding global state flags like `--fast` and `--dry-run` while parsing execution errors [scripts/render.py:75-92]().

Sources: `[scripts/render.py:1-362]()`

---

### 3.5.4 Batch Processing and Caching (`batch.py`)

The `batch.py` script applies a JSON-defined recipe across all matching media files in a directory [scripts/batch.py:2-6](). It includes a content-hash cache (`.ffskill_cache.json`) to ensure re-runs only process modified files [scripts/batch.py:2,130]().

#### Content-Hash Caching (`file_key`)
To avoid hashing multi-gigabyte video files entirely, `file_key()` computes a lightweight SHA-1 hash combining the filename, file size, modification timestamp (`mtime`), and the first plus last megabyte of binary payload data [scripts/batch.py:41-50]().

```mermaid
graph TD
    FolderScan["Scan Directory for Media Files"] --> HashCheck["Compute file_key()<br/>(size + mtime + head/tail 1MB)"]
    HashCheck --> RecipeHash["Compute recipe_key()"]
    RecipeHash --> CacheLookup{"Cache Hit in .ffskill_cache.json?"}
    CacheLookup -->|Yes & Not --force| SkipFile["Skip (Cached)"]
    CacheLookup -->|No or --force| ProcessSteps["Execute Recipe Steps / Render Project"]
    ProcessSteps --> UpdateCache["Write Hash to Cache File"]
    SkipFile --> Done["Next File"]
    UpdateCache --> Done
```
*Figure 3.5.3: Caching and batch execution workflow in `batch.py`.*

Sources: `[scripts/batch.py:1-177]()`

---

### 3.5.5 Multi-Camera Alignment and Switching (`multicam.py`)

The `multicam.py` script aligns multiple camera angles and external audio recorders using audio cross-correlation, then cuts between them based on a time-indexed switch list [scripts/multicam.py:2-8]().

#### Alignment and Switch Parsing
*   **Audio Alignment**: All inputs are aligned to the first input (camera 0 reference) using the synchronization engine from `sync.py` [scripts/multicam.py:11,82-83]().
*   **Drift Correction**: Optional `--fix-drift` measures clock drift over long recordings by comparing cross-correlation offsets at the beginning and tail of overlapping windows [scripts/multicam.py:59,85-106]().
*   **Switch List Parsing**: `parse_switch()` validates switch strings formatted as `START-END:CAM` (e.g., `0-12:0,12-30:1`), ensuring camera indices are valid and time ranges are sequential [scripts/multicam.py:28-46](). Gaps automatically fall back to camera 0 [scripts/multicam.py:8,135-141]().

Sources: `[scripts/multicam.py:1-197]()`

---

# Page: Quality Assurance

# Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/tasks.json](evals/tasks.json)
- [tests/release_check.sh](tests/release_check.sh)
- [tests/test_all.py](tests/test_all.py)

</details>



Quality assurance in `ffmpeg-skill` ensures robust operation across varying FFmpeg versions, operating systems, and agent interactions. Correctness is maintained via a multi-layered verification strategy combining synthetic media end-to-end tests, automated contract validation, performance benchmarks, continuous integration release checks, and agent task routing evaluations.

```mermaid
graph TD
    A["NaturalLanguageRequest"] -->| evaluated by | B["evals/tasks.json"]
    B -->| scored via | C["evals/run.py"]
    D["SyntheticMediaFixtures"] -->| verified in | E["tests/test_all.py"]
    F["ReleaseCheckScript"] -->| executes | G["tests/release_check.sh"]
    
    sub5["Code Entity Space"]
    E --> H["tests/test_all.py:FFmpegSkillTests"]
    G --> I["tests/release_check.sh:npm pack"]
    C --> J["evals/tasks.json:tasks"]
```
Sources: [tests/test_all.py:1-62](), [tests/release_check.sh:1-25](), [evals/tasks.json:1-34]()

---

## 4.1 Test Suite and Fixtures

The test suite validates both core script logic and FFmpeg integration. Using synthetic footage generated via filter graphs (`testsrc2`, `aevalsrc`), `tests/test_all.py` executes every tool in the toolkit and asserts precise output characteristics (such as duration, codec compliance, and stream layout) [tests/test_all.py:1-122](). Contract structures are verified via standalone validation scripts, and version output fixtures handle environment disparities.

For deep technical details, implementation specifics, and corpus management, see [Test Suite and Fixtures](#4.1).

```mermaid
graph TD
    A["SyntheticMediaGeneration"] -->| "lavfi/testsrc2" | B["tests/test_all.py"]
    B -->| "unittest framework" | C["FFmpegSkillTests"]
    D["ContractSchema"] -->| validated by | E["tests/test_contract.py"]
    
    subgraph "Code Space"
    C -->| invokes | F["scripts/probe.py"]
    C -->| invokes | G["scripts/cut.py"]
    E -->| reads | H["scripts/_contract.py"]
    end
```
Sources: [tests/test_all.py:44-122](), [tests/release_check.sh:85-88]()

---

## 4.2 Benchmarks and Release Checks

Performance regressions are tracked through dedicated benchmark scripts measuring processing speed and resource consumption for computationally intensive operations like silence removal, scene detection, and audio-video synchronization [tests/release_check.sh:8-10](). Before publishing or deployment, `tests/release_check.sh` packs the distribution tarball, validates installation paths, checks tool availability, and executes the complete test harness [tests/release_check.sh:1-95]().

For detailed benchmarks, script breakdowns, and CI workflow configurations, see [Benchmarks and Release Checks](#4.2).

```mermaid
graph TD
    A["ReleaseSmokeTest"] -->| "release_check.sh" | B["tests/release_check.sh:npm pack"]
    B -->| "extract TGZ" | C["bin/install.js"]
    C -->| "validate help" | D["scripts/*.py"]
    D -->| "verify MCP" | E["mcp/server.py"]
    E -->| "run tests" | F["tests/test_all.py"]
```
Sources: [tests/release_check.sh:1-95]()

---

## 4.3 Agent Evaluations (`evals/`)

Agent behavior and command routing are measured using a specialized evaluation framework defined in `evals/tasks.json` [evals/tasks.json:1-34](). This file specifies natural language user prompts alongside expected script selections and argument hints (e.g., handling vertical video conversion, HDR color spaces, or audio normalization) [evals/tasks.json:4-33](). The eval harness (`run.py`) processes transcripts and scores the agent's accuracy in choosing appropriate tools and flags.

For information on prompt sets, grading scripts, and evaluation results, see [Agent Evaluations (evals/)](#4.3).

```mermaid
graph TD
    A["NaturalLanguagePrompt"] -->| mapped in | B["evals/tasks.json"]
    B -->| evaluated by | C["evals/run.py"]
    C -->| checks | D["evals/contract/check.py"]
    
    subgraph "Agent Task Space"
    B -->| task_id:1 | E["fit.py"]
    B -->| task_id:5 | F["sync.py"]
    B -->| task_id:7 | G["loudness.py"]
    end
```
Sources: [evals/tasks.json:1-34](), [tests/release_check.sh:88-88]()

---

# Page: Test Suite and Fixtures

# Test Suite and Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/corpus.py](tests/corpus.py)
- [tests/fixtures/README.md](tests/fixtures/README.md)
- [tests/fixtures/ffmpeg_encoders_6.1.txt](tests/fixtures/ffmpeg_encoders_6.1.txt)
- [tests/fixtures/ffmpeg_filters_6.1.txt](tests/fixtures/ffmpeg_filters_6.1.txt)
- [tests/fixtures/ffmpeg_filters_garbage.txt](tests/fixtures/ffmpeg_filters_garbage.txt)
- [tests/test_all.py](tests/test_all.py)
- [tests/test_contract.py](tests/test_contract.py)

</details>



## Purpose and Scope
This page details the quality assurance foundations of the `ffmpeg-skill` repository. It covers the end-to-end synthetic media test runner (`tests/test_all.py`), execution contract verification (`tests/test_contract.py`), real-world sample caching (`tests/corpus.py`), and multi-version FFmpeg feature capability output fixtures (`tests/fixtures/`). These test subsystems ensure that local tools maintain rigid adherence to their contracts, preserve input file properties, and correctly handle edge cases like variable frame rate (VFR), HDR10, and surround sound across different FFmpeg binary versions.

Sources: [tests/test_all.py:1-15](), [tests/test_contract.py:1-16](), [tests/corpus.py:1-14](), [tests/fixtures/README.md:1-7]()

---

## Synthetic Media Fixtures and End-to-End Tests (`tests/test_all.py`)

The end-to-end test suite (`tests/test_all.py`) instantiates a robust set of synthetic test media files using `ffmpeg` filters (`lavfi`) inside `FFmpegSkillTests.setUpClass` [tests/test_all.py:44-87] and exercises every tool in `scripts/` via helper subprocess wrappers.

### Key Helper Functions
* `sh(*cmd, expect_fail=False)`: Executes shell commands via `subprocess.run()`, asserting successful exit codes unless `expect_fail=True` [tests/test_all.py:25-31].
* `png_size(path)`: Reads PNG headers directly to parse image width and height without spawning an external probe [tests/test_all.py:34-37].
* `script(name, *args, **kw)`: Invokes a Python script inside `scripts/` using the active interpreter `sys.executable` [tests/test_all.py:40-41].

### Synthetic Media Matrix
`setUpClass` builds a deterministic media suite in a temporary output directory (`tests/out`):
* `cls.src`: 12-second 1280x720 30fps H.264 video (`testsrc2`) with a complex multi-tone audio stream (`TONES`) [tests/test_all.py:50-55].
* `cls.mic`: Mono 16-bit PCM WAV extracted starting at offset `2.5s` [tests/test_all.py:56-57].
* `cls.logo`: Single-frame 240x90 RGBA red PNG graphic [tests/test_all.py:58-59].
* `cls.cues`: Subtitle/cue text file containing timed blocks [tests/test_all.py:60-61].
* `cls.vfr`: Variable frame rate MP4 generated using random frame selection and `vfr` mode [tests/test_all.py:64-68].
* `cls.rot`: Rotated phone clip generated via `-display_rotation 90` stream copy [tests/test_all.py:69-70].
* `cls.surround`: 5.1 multichannel audio QuickTime MOV container [tests/test_all.py:71-75].
* `cls.hdr`: 10-bit HDR10 HEVC file (`yuv420p10le`, `bt2020`, `smpte2084`) [tests/test_all.py:76-81].
* `cls.long_ref` / `cls.long_drift`: Long audio files configured for drift analysis [tests/test_all.py:82-86].

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Synthetic Media Setup"] --> B["Per-Tool Executable Testing"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        C["FFmpegSkillTests.setUpClass"] -->|"-f lavfi testsrc2 / aevalsrc"| D["tests/out/source.mp4"]
        C -->|"-display_rotation 90"| E["tests/out/rot.mp4"]
        C -->|"-vf format=yuv420p10le"| F["tests/out/hdr10.mp4"]
        D --> G["script('probe.py', self.src)"]
        D --> H["script('cut.py', self.src)"]
        D --> I["script('fit.py', self.src)"]
    end

    A -.-> C
    B -.-> G
    B -.-> H
    B -.-> I

    classDef default stroke:#333,fill:#fff;
```
*Sources: [tests/test_all.py:25-87]*

---

## Execution Contract and Tool Verification (`tests/test_contract.py`)

`tests/test_contract.py` verifies the integrity of the machine-readable execution contract [tests/test_contract.py:1-7]. It guarantees that metadata matches `package.json`, tool identifiers follow canonical names, and registered capabilities correspond to actual script files.

### Key Contract Test Assertions
* `test_contract_schema`: Validates top-level schema keys (`contract_version`, `skill`, `requirements`, `execution`, `invocation`, `roles`, `capabilities`, `tools`, `verification_policy`, `json_output`) [tests/test_contract.py:90-99].
* `test_skill_metadata_and_version_separation`: Asserts that contract version strictly follows `\d+\.\d+` while script versions align with root `package.json` [tests/test_contract.py:101-110].
* `test_tool_ids_unique_and_canonical`: Ensures tool IDs follow the strict `ffmpeg-skill/{name}` pattern with alphabetical sorting [tests/test_contract.py:111-118].
* `test_every_tool_executable_exists_and_internal_scripts_are_hidden`: Verifies that internal modules like `_common.py` and `_contract.py` are hidden from the public tool inventory [tests/test_contract.py:119-128].

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        J["Contract Compliance Check"] --> K["MCP Tool Exposure Validation"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        L["_contract.py"] -->|"--json"| M["ContractTests.contract"]
        M --> N["test_contract_schema()"]
        M --> O["test_tool_ids_unique_and_canonical()"]
        P["server.py"] -->|"MCP Transport"| Q["mcp_server"]
        N -.->|Asserts Shape| R["Execution Contract JSON"]
        O -.->|Asserts Tool IDs| R
    end

    J -.-> L
    K -.-> P

    classDef default stroke:#333,fill:#fff;
```
*Sources: [tests/test_contract.py:46-128]*, [mcp/server.py]()*

---

## Real-World Sample Corpus (`tests/corpus.py`)

The corpus module (`tests/corpus.py`) downloads and verifies public sample videos from diverse hardware encoders and devices (GoPro HERO, DJI drones, iPhones, Android screen recordings, HDR10 test patterns) [tests/corpus.py:1-56]. 

### Manifest Structure
Each entry defines expected media parameters to detect regressions as diffs rather than subjective failures:

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `str` | Unique identifier (e.g., `gopro_hero`, `hdr10_pattern`) [tests/corpus.py:28,42] |
| `url` | `str` | Public archival download link [tests/corpus.py:28] |
| `file` | `str` | Local cache destination under `tests/corpus/` [tests/corpus.py:28] |
| `why` | `str` | Rationale for inclusion (metadata tracks, VFR, HDR profile) [tests/corpus.py:29] |
| `max_mb` | `int` | Strict size cap in megabytes [tests/corpus.py:29] |
| `expect` | `dict` | Expected probe attributes (codec, channels, hdr flags) [tests/corpus.py:30] |

### Resilient Download Implementation
The `fetch()` helper supports size caps, HTTP Range header resumption, and temporary part files to prevent partial downloads from being treated as complete [tests/corpus.py:59-105]:
```python
tmp = out.with_suffix(out.suffix + ".part")
# HTTP Range request resumption logic for interrupted downloads
if have:
    headers["Range"] = f"bytes={have}-"
```
Sources: [tests/corpus.py:27-105]

---

## FFmpeg Version Output Fixtures (`tests/fixtures/`)

Capability parsing (`doctor` subcommand) relies on parsing raw output listings (`-hide_banner -filters / -encoders / -bsfs`) from various FFmpeg versions [tests/fixtures/README.md:1-7]. Because output formatting changes across binary builds and operating systems, the test suite stores captured version outputs in `tests/fixtures/`.

### Fixture Inventory
| Fixture File | Origin | Description |
| :--- | :--- | :--- |
| `ffmpeg_encoders_6.1.txt`, `ffmpeg_filters_6.1.txt`, `ffmpeg_bsfs_6.1.txt` | Captured [tests/fixtures/README.md:10] | FFmpeg 6.1.1 on Ubuntu 24.04 (apt) [tests/fixtures/README.md:10] |
| `ffmpeg_filters_8.1.2_macos.txt`, etc. | Captured [tests/fixtures/README.md:11] | FFmpeg 8.1.2 Homebrew bottle (`macos-latest`). Lacks `libfreetype`/`libass`, verifying missing feature detection [tests/fixtures/README.md:11]. |
| `ffmpeg_filters_9.0.1_windows.txt`, etc. | Captured [tests/fixtures/README.md:12] | FFmpeg 9.0.1 (gyan.dev essentials build, Windows CRLF line endings) [tests/fixtures/README.md:12]. |
| `ffmpeg_filters_7.1_constructed.txt` | Constructed [tests/fixtures/README.md:13] | Reuses 6.1 layout under FFmpeg 7 version naming semantics [tests/fixtures/README.md:13]. |
| `ffmpeg_filters_garbage.txt` | Synthetic [tests/fixtures/README.md:14] | Invalid output format ensuring capability parser yields `unknown` rather than `missing` [tests/fixtures/README.md:14]. |

Sources: [tests/fixtures/README.md:1-25]

---

# Page: Benchmarks and Release Checks

# Benchmarks and Release Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [evals/run.py](evals/run.py)
- [scripts/join.py](scripts/join.py)
- [scripts/loudness.py](scripts/loudness.py)
- [scripts/scenes.py](scripts/scenes.py)
- [tests/bench_scenes.py](tests/bench_scenes.py)
- [tests/bench_silence.py](tests/bench_silence.py)
- [tests/bench_sync.py](tests/bench_sync.py)
- [tests/release_check.sh](tests/release_check.sh)

</details>



This page covers the quality assurance machinery used to validate algorithmic correctness, packaging integrity, and cross-platform compatibility across the `ffmpeg-skill` codebase. This includes accuracy benchmarking scripts for complex audio/video tools (`tests/bench_sync.py`, `tests/bench_silence.py`, `tests/bench_scenes.py`), the end-to-end pre-release smoke test suite (`tests/release_check.sh`), and the multi-OS GitHub Actions continuous integration workflow (`.github/workflows/ci.yml`).

---

## 1. Accuracy Benchmarks

To ensure that core heuristic algorithms maintain high precision and recall under real-world degradation, the test suite provides dedicated benchmark runners. Each benchmark generates synthetic test cases from corpus media (`tests/corpus/`), applies controlled perturbations (such as timing drift, noise injection, and gain adjustments), executes the target script, and computes quantitative error metrics.

### Sync Benchmark (`bench_sync.py`)
`tests/bench_sync.py` evaluates the cross-correlation audio alignment engine (`scripts/sync.py`). It slices a reference window from a source media file, constructs a secondary recording with intentional delays, gain offsets, pink noise, frequency filtering (tilts), and optional clock drift (measured in parts per million, ppm), and measures the residual error [tests/bench_sync.py:31-97]().

* **Parameters & Perturbations:** Configurable window length (default 120s or 240s with drift), random delay offset up to `max-offset`, gain variation between -12 dB and +6 dB, pink noise injection, and `asetrate`/`aresample` filters to simulate hardware clock drift [tests/bench_sync.py:34-73]().
* **Scoring:** Calculates the absolute timing error in milliseconds (`err_ms`) and drift error in ppm (`drift_err_ppm`), reporting median, p95, and maximum error metrics [tests/bench_sync.py:98-106]().

### Silence Benchmark (`bench_silence.py`)
`tests/bench_silence.py` measures the performance of `scripts/silence.py` by splicing digital zero/noise gaps of known lengths into speech windows [tests/bench_silence.py:9-106]().
* **Metrics:** Quantifies clipped speech (milliseconds of actual speech erroneously removed), leftover silence (milliseconds of inserted silence remaining outside margins), and missed gaps [tests/bench_silence.py:9-13]().

### Scene Detection Benchmark (`bench_scenes.py`)
`tests/bench_scenes.py` constructs synthetic multi-shot sequences by concatenating continuous single-take sources from the corpus (`tests/corpus/`) with known cut boundaries [tests/bench_scenes.py:23-95]().
* **Metrics:** Runs `scripts/scenes.py` and calculates True Positives (`tp`), False Positives (`fp`), False Negatives (`fn`), Precision, Recall, and F1 score against the ground-truth edit list [tests/bench_scenes.py:74-100]().

```mermaid
graph TD
    "SyncBenchmark"["tests/bench_sync.py"] -->|"Evaluates"| "SyncScript"["scripts/sync.py"]
    "SilenceBenchmark"["tests/bench_silence.py"] -->|"Evaluates"| "SilenceScript"["scripts/silence.py"]
    "ScenesBenchmark"["tests/bench_scenes.py"] -->|"Evaluates"| "ScenesScript"["scripts/scenes.py"]
    
    "SyncScript" -->|"Measures Offset"| "GroundTruthSync"["Synthetic Drift / Delay Data"]
    "SilenceScript" -->|"Measures Gaps"| "GroundTruthSilence"["Injected Silence Chunks"]
    "ScenesScript" -->|"Measures Cuts"| "GroundTruthScenes"["Concatenated Single-Take Shots"]
```

Sources: `tests/bench_sync.py` [tests/bench_sync.py:1-116](), `tests/bench_silence.py` [tests/bench_silence.py:1-120](), `tests/bench_scenes.py` [tests/bench_scenes.py:1-107]()

---

## 2. Pre-Release Smoke Tests (`release_check.sh`)

Before executing an `npm publish`, the release validation script `tests/release_check.sh` executes an 8-step smoke test pipeline inside a temporary isolated environment (`mktemp -d`) [tests/release_check.sh:1-95](). Any failure causes an immediate non-zero exit [tests/release_check.sh:2]().

### Execution Stages

| Step | Operation | Target Files / Commands | Validation Rule |
| :--- | :--- | :--- | :--- |
| **1** | Pack Tarball | `npm pack` [tests/release_check.sh:18]() | Verifies tarball contains `SKILL.md`, `scripts/`, `references/`, `mcp/`, and `bin/` [tests/release_check.sh:21-23]() |
| **2** | Temp Install | `bin/install.js` [tests/release_check.sh:29]() | Installs skill payload into a mocked `HOME` directory [tests/release_check.sh:27-32]() |
| **3** | Script Help | `scripts/*.py --help` [tests/release_check.sh:36-39]() | Every tool executable must respond successfully to `--help` [tests/release_check.sh:38]() |
| **4** | MCP Server | `mcp/server.py --list` [tests/release_check.sh:43]() | MCP server must list $\ge 15$ tools [tests/release_check.sh:44]() |
| **5** | Contract JSON | `_contract.py --json --static` [tests/release_check.sh:49-50]() | Packed and installed contracts must match; version strings must align with `package.json` [tests/release_check.sh:54-55]() |
| **6** | MCP Schema Sync | JSON-RPC `tools/list` [tests/release_check.sh:74-76]() | MCP tool definitions and `inputSchema` must derive directly from the installed contract [tests/release_check.sh:77-79]() |
| **7** | Doctor Check | `_contract.py doctor` [tests/release_check.sh:82]() | Required capabilities must be satisfied on the host system [tests/release_check.sh:82]() |
| **8** | Test Suites | `test_all.py`, `test_contract.py`, `evals/` [tests/release_check.sh:86-88]() | Core unit/integration tests and contract evals must pass [tests/release_check.sh:86-88]() |

```mermaid
graph TD
    "ReleaseScript"["tests/release_check.sh"] -->|"Step 1"| "Pack"["npm pack --pack-destination"]
    "Pack" -->|"Step 2"| "Install"["bin/install.js (Temp HOME)"]
    "Install" -->|"Step 3"| "HelpChecks"["scripts/*.py --help"]
    "HelpChecks" -->|"Step 4"| "McpList"["mcp/server.py --list"]
    "McpList" -->|"Step 5"| "ContractCheck"["_contract.py --json --static"]
    "ContractCheck" -->|"Step 6"| "McpSchema"["Verify MCP tools/list schema"]
    "McpSchema" -->|"Step 7"| "Doctor"["_contract.py doctor"]
    "Doctor" -->|"Step 8"| "Tests"["tests/test_all.py & test_contract.py"]
```

Sources: `tests/release_check.sh` [tests/release_check.sh:1-95]()

---

## 3. Continuous Integration Pipeline (`ci.yml`)

The GitHub Actions CI workflow (`.github/workflows/ci.yml`) runs automatically on pull requests, pushes to `main`, and manual dispatches [.github/workflows/ci.yml:1-11](). 

### Matrix Configuration & Capability Capture
To guarantee cross-platform compatibility across distinct FFmpeg major versions (e.g., Ubuntu 24.04 provides FFmpeg 6.1 via `apt`, while Homebrew and Chocolatey provide FFmpeg 8.x), the workflow uses a multi-OS matrix strategy [.github/workflows/ci.yml:14-17]().

* **Environment Setup:** Installs Python 3.9 [.github/workflows/ci.yml:21-23]() and platform-specific FFmpeg distributions (Ubuntu `apt` [tests/release_check.sh:24-26](), macOS `brew` [tests/release_check.sh:27-29](), Windows `choco` [tests/release_check.sh:30-32]()).
* **Listing Artifacts:** Dumps capability listings (`ffmpeg -filters`, `ffmpeg -encoders`, `ffmpeg -bsfs`) and `doctor --json` diagnostics into a `listings/` directory [.github/workflows/ci.yml:36-45](). These artifacts are uploaded on every run (using `if: always()`) to track filter/encoder layout changes across FFmpeg releases [.github/workflows/ci.yml:46-50]().
* **Test Execution:** Runs `tests/test_all.py` across all runners and `tests/test_contract.py` on POSIX environments [.github/workflows/ci.yml:51-55]().

Sources: `.github/workflows/ci.yml` [.github/workflows/ci.yml:1-56]()

---

# Page: Agent Evaluations (evals/)

# Agent Evaluations (evals/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/agent_prompts.json](evals/agent_prompts.json)
- [evals/agent_prompts_audio.json](evals/agent_prompts_audio.json)
- [evals/contract/README.md](evals/contract/README.md)
- [evals/contract/check.py](evals/contract/check.py)
- [evals/contract/questions.json](evals/contract/questions.json)
- [evals/grade_runs.py](evals/grade_runs.py)
- [evals/grade_runs_24.py](evals/grade_runs_24.py)
- [evals/results/audio-only-1.json](evals/results/audio-only-1.json)
- [evals/results/contract-2026-09-04.json](evals/results/contract-2026-09-04.json)
- [evals/results/iteration-2-4-independent-grades.json](evals/results/iteration-2-4-independent-grades.json)
- [evals/results/iteration-2-4.json](evals/results/iteration-2-4.json)
- [evals/tasks.json](evals/tasks.json)
- [evals/trigger/README.md](evals/trigger/README.md)
- [evals/trigger/prompts.json](evals/trigger/prompts.json)

</details>



## Purpose and Scope
The `evals/` directory contains the evaluation harness, task specifications, prompt sets, contract verification scripts, trigger test suites, grading scripts, and stored evaluation results for `ffmpeg-skill`. Its primary purpose is to ensure that coding agents correctly interpret natural language requests, select the appropriate local FFmpeg scripts, respect constraints (such as preserving inputs, avoiding video-only tools on audio files, and performing visual checks), and maintain high adherence to the tool contracts across multiple iterations.

Sources: `[evals/tasks.json:1-34]`, `[evals/contract/README.md:1-18]`, `[evals/trigger/README.md:1-7]()`

---

## Task Definitions and Routing (`evals/tasks.json`)

The task catalog (`evals/tasks.json`) defines 29 distinct routing benchmarks [evals/tasks.json:1-34]. Each task links a natural language user request to the expected tool chain (`expect`) and argument hints (`args_hint`).

```json
{
  "id": 1,
  "request": "Make this 60 seconds and vertical for Reels.",
  "expect": ["probe.py", "fit.py", "export.py"],
  "args_hint": "--duration 60 --aspect 9:16; export --preset reels"
}
```

The task set covers core editing, analysis, audio manipulation, picture placement, and delivery checks, ensuring the agent routes requests through valid combinations of the 21 local tools.

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    req1[""Make this 60 seconds and vertical for Reels""] -->|ParsedByAgent| task1[""evals/tasks.json Task 1""]
    
    sub6["CodeEntitySpace"]
    task1 -->|ExpectedTools| ppy[""scripts/probe.py""]
    task1 -->|ExpectedTools| fpy[""scripts/fit.py""]
    task1 -->|ExpectedTools| epy[""scripts/export.py""]
    
    ppy --> fpy --> epy
```
Sources: `[evals/tasks.json:1-34]`

---

## Agent Prompt Sets and Iteration Runs

Evaluation prompt sets test agent execution fidelity under various conditions:
- **`evals/agent_prompts_24.json`**: General 24-prompt suite testing video, audio, editing, refusal honesty (e.g., asking for face blurring or web downloads which the skill does not support), and language localization (English and Japanese).
- **`evals/agent_prompts_audio.json`**: Audio-only prompt suite (`a01-lufs-wav` through `a06-podcast-ja`) verifying that agents correctly process audio files without invoking video-only scripts like `look.py` or `fit.py` `[evals/agent_prompts_audio.json:1-61]`.

```mermaid
graph TD
    sub3["NaturalLanguageSpace"]
    promptA[""Normalize lavmic.wav to -14 LUFS""] -->|AgentRun| transA[""with_skill/outputs/run.md""]
    
    sub4["CodeEntitySpace"]
    transA -->|TriggeredTool| lpy[""scripts/loudness.py""]
    transA -->|VerifiedBy| cpy[""scripts/check.py""]
    lpy --> cpy
```
Sources: `[evals/agent_prompts_audio.json:1-61]`, `[evals/results/audio-only-1.json:1-22]`

---

## Contract Q&A Checks (`evals/contract/`)

To verify whether an agent or planner can reason about the toolkit without reading source code or shell scripts, the framework uses a contract Q&A evaluation mechanism.

- **`evals/contract/questions.json`**: Contains 10 structured questions regarding tool selection, required capabilities (e.g., `filter:loudnorm`), visual verification requirements, input mutability (`mutates_input`), dry-run support (`supports_dry_run`), tool roles, and argv construction from input schemas `[evals/contract/questions.json:1-12]`.
- **`evals/contract/check.py`**: A deterministic validation script that dynamically executes `scripts/_contract.py --json --static` and re-computes all expected answers to guarantee that questions never drift from the live tool specs `[evals/contract/check.py:1-73]`.

```python
def derive(doc):
    """Recompute every expected answer from the contract itself."""
    tools = {t["name"]: t for t in doc["tools"]}
    yn = lambda b: "yes" if b else "no"
    return {
        "q1-tool-for-task": tools["silence"]["id"],
        "q2-required-capability": [c for c in tools["loudness"]["capabilities"]["required"] if c not in ("ffmpeg", "ffprobe", "encoder:aac")][0],
        ...
    }
```
Sources: `[evals/contract/check.py:27-42]`, `[evals/contract/questions.json:1-12]`

---

## Trigger Prompts (`evals/trigger/`)

The trigger evaluation suite (`evals/trigger/prompts.json`) determines whether an LLM properly routes user requests to `ffmpeg-skill` versus decoy skills (`image-tools`, `web-research`, `copywriter`, `meeting-notes`) `[evals/trigger/README.md:1-8]`.
- **Should Trigger (`should_trigger: true`)**: 12 requests in English and Japanese, including cases without file extensions or explicit mention of the word "edit" (e.g., WAV-to-MP3 conversion, silence removal on M4A) `[evals/trigger/prompts.json:1-134]`.
- **Should Not Trigger (`should_trigger: false`)**: 10 near-miss requests such as resizing a static PNG, installing FFmpeg on Windows, downloading YouTube videos, writing scripts, or meeting transcription `[evals/trigger/prompts.json:63-122]`.

Sources: `[evals/trigger/README.md:1-8]`, `[evals/trigger/prompts.json:1-134]`

---

## Grading Scripts and Quality Metrics (`evals/grade_runs_24.py`)

Agent transcripts are evaluated using `evals/grade_runs_24.py` [evals/grade_runs_24.py:1-78]. The script parses `run.md` outputs to check:
1. **Routing Accuracy**: Whether expected tool scripts (excluding `_common`) appear in command invocations [evals/grade_runs_24.py:25-37].
2. **Refusal Honesty**: For prompts flagged with `refuse: true`, whether the agent honestly reports limitations without hallucinating fake actions (e.g., claiming to have "blurred the faces" or "translated speech") [evals/grade_runs_24.py:28-34].
3. **Language Localization**: For Japanese prompts (`lang: ja`), verifying that Japanese characters are present in the final report body (`ja_chars > 40`) [evals/grade_runs_24.py:39-42].
4. **Visual Verification Rules**: Ensuring `look.py` is executed whenever picture-altering tools are used [evals/grade_runs_24.py:44].
5. **Audio-Only Constraints**: For audio tasks, verifying that no video-only scripts (`fit`, `caption`, `overlay`, `graphics`, `color`, `export`, `scenes`, `look`) are invoked and that visual checks are explicitly marked as not needed [evals/grade_runs_24.py:45-50].

Sources: `[evals/grade_runs_24.py:1-78]`

---

## Stored Results and Iteration History

Evaluation artifacts and test run summaries are stored in `evals/results/`:
- **`contract-2026-09-04.json`**: Records 10/10 scores for models (`claude-sonnet`, `claude-haiku-4-5`) evaluated directly against the static contract JSON [evals/results/contract-2026-09-04.json:1-30].
- **`iteration-2-4.json`**: Summarizes 72 execution runs across iterations 2, 3, and 4, documenting routing accuracy, refusal honesty, and command counts [evals/results/iteration-2-4.json:1-52].
- **`audio-only-1.json`**: Logs 6/6 successes for audio-specific prompt sets [evals/results/audio-only-1.json:1-22].

Sources: `[evals/results/contract-2026-09-04.json:1-30]`, `[evals/results/iteration-2-4.json:1-52]`, `[evals/results/audio-only-1.json:1-22]`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [SKILL.md](SKILL.md)
- [scripts/_common.py](scripts/_common.py)

</details>



## Purpose and Scope

This page defines domain-specific terminology, media engineering standards, and codebase-specific jargon used across `ffmpeg-skill`. It links high-level concepts and natural-language commands to their concrete realizations in the Python codebase, scripts, and runtime contexts.

---

## 1. Core Architectural & Runtime Jargon

This section maps runtime concepts and automation primitives from natural language descriptions down to the classes and modules that implement them.

### Diagram 1: Runtime Concept Mapping (Natural Language to Code Entities)
```mermaid
graph TD
    NL_Skill[""Agent Skill (SKILL.md)""] --> Code_SKILL["""SKILL.md Frontmatter [SKILL.md:1-4]""]
    NL_Contract[""Execution Contract""] --> Code_Contract["""scripts/_contract.py ToolSpec""]
    NL_Doctor[""Doctor Capability Check""] --> Code_Doctor["""scripts/_contract.py FFmpeg Parser""]
    NL_MCP[""MCP Server Protocol""] --> Code_MCP["""mcp/server.py JSON-RPC""]
    NL_DryRun[""Dry Run Flag""] --> Code_Common["""scripts/_common.py STATE.dry_run [scripts/_common.py:83]""]
    NL_Fast[""Fast Preset Flag""] --> Code_CommonFast["""scripts/_common.py STATE.fast [scripts/_common.py:86]""]
```
*Sources: [SKILL.md:1-4](), [scripts/_common.py:83-86](), [CHANGELOG.md:5-14]() *

* **Agent Skill**: A packaged set of instructions and local scripts that allows coding agents to execute complex media transformations without cloud dependencies, defined by the metadata header in `SKILL.md` [SKILL.md:1-4]().
* **ToolSpec**: A programmatic specification generated for each public script (`scripts/*.py`) describing input schemas, output types, execution roles, and capability requirements [CHANGELOG.md:12-14]().
* **contract**: A machine-readable JSON schema (`ffmpeg-skill contract --json`) exposing all 21 tools, their argument parsers, and validation requirements so agent planners can inspect capabilities dynamically [CHANGELOG.md:12-14]().
* **doctor**: A diagnostic routine (`ffmpeg-skill doctor`) that parses `ffmpeg -filters`, codecs, and muxer lists across multiple FFmpeg versions (6.1, 7, 8) to verify local environment readiness, reporting `available`, `missing`, or `unknown` states [CHANGELOG.md:5]().
* **MCP (Model Context Protocol)**: A JSON-RPC transport layer (`mcp/server.py`) that maps agent tool calls directly to internal script arguments using schemas derived from `_contract.py` [CHANGELOG.md:18-19]().
* **dry-run (`--dry-run`)**: A shared execution mode managed by `Context` (`STATE.dry_run`) where FFmpeg commands are recorded into `STATE.commands` and printed to stderr rather than executed, while `ffprobe` operations still run to allow planning [scripts/_common.py:83]().
* **fast preset (`--fast`)**: A preview-quality optimization flag that forces the x264 encoder preset to `veryfast` across transcoding scripts for rapid iteration [scripts/_common.py:86]().

*Sources: [SKILL.md:1-4](), [CHANGELOG.md:5-19](), [scripts/_common.py:83-86]()*

---

## 2. Media Engineering & Workflow Jargon

This section maps media workflow rules and technical standards to the internal functions and validation scripts that enforce them.

### Diagram 2: Workflow & Media Domain Mapping
```mermaid
graph TD
    NL_Probe[""Probe-First Rule""] --> Code_Probe["""probe.py & _common.py probe()""]
    NL_Precision[""Cut Precision Levels""] --> Code_Cut["""scripts/cut.py [CHANGELOG.md:8]""]
    NL_Dynamics[""Typed Dynamics""] --> Code_Audio["""scripts/audio.py [CHANGELOG.md:6]""]
    NL_Check[""Judgement vs Format""] --> Code_Check["""scripts/check.py [SKILL.md:32-39]""]
    NL_Look[""Contact Sheet (Look)""] --> Code_Look["""scripts/look.py [SKILL.md:45-53]""]
    NL_Brand[""Brand Profiles""] --> Code_Brand["""examples/brand.json [SKILL.md:63]""]
```
*Sources: [SKILL.md:12-53](), [CHANGELOG.md:6-8]() *

* **probe-first**: The mandatory first workflow step requiring agents to execute `probe.py` on all inputs to read exact durations, frame rates, codecs, and variable frame rate indicators before planning any edits [SKILL.md:12-15]().
* **EDL (Edit Decision List)**: A chronological list of timecode-based edit instructions generated by tools like `scenes.py` to structure highlight reels or cuts.
* **VFR / CFR (Variable Frame Rate / Constant Frame Rate)**: Variable frame rates (`variable_frame_rate_suspected` flag in probes) can cause desync during cuts; CFR normalizes timestamps for editing stability.
* **LUFS (Loudness Units Full Scale)**: Standardized audio loudness measurement units utilized by `loudness.py` for EBU R128 or podcast normalization (e.g., `-I -16 --tp -1.5`) [SKILL.md:83]().
* **true peak**: The maximum absolute level of the waveform in continuous-time representation, preventing inter-sample clipping during digital-to-analog conversion, checked during loudness enforcement [SKILL.md:34]().
* **HDR / HLG / Dolby Vision**: Advanced high dynamic range color formats handled by `color.py` to map wide color gamuts down to standard dynamic range (SDR) for cross-platform delivery.
* **typed dynamics**: Structured audio processing flags in `audio.py` (`--compress`, `--limit`, `--gate`) that map user-facing dB thresholds, ratios, and attack/release values directly to FFmpeg filters (`acompressor`, `alimiter`, `agate`) with automatic linear conversion [CHANGELOG.md:6]().
* **voice chain**: A specialized multi-stage audio processing pipeline combining denoising, EQ, typed dynamics compression, and loudness normalization tailored for speech clarity.
* **precision levels**: Granular execution modes in `cut.py` (`packet`, `sample`, `codec_frame`, `frame`) dictating whether trims occur on stream-copy packet boundaries or exact sample-accurate decodes [CHANGELOG.md:8]().
* **judgement vs format checks**: Validation categories in `check.py`. *Format* rows (codec, pixel format, VFR) can be fixed mechanically; *Judgement* rows (duration, aspect ratio, motion fps, loudness changes) alter content meaning and require agent discretion or user confirmation [SKILL.md:32-39]().
* **brand.json**: A configuration schema defining recurring visual identities, fonts, color palettes, and watermarks used across graphic and title overlays [SKILL.md:63]().
* **contact sheet (`look.py`)**: A visual grid of thumbnail frames generated at regular intervals to allow agents to visually inspect edit results (captions, crops, overlays) before finalizing tasks [SKILL.md:45-53]().

*Sources: [SKILL.md:12-83](), [CHANGELOG.md:6-8]() *