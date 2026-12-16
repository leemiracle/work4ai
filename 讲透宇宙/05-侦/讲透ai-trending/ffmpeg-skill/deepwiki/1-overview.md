<!-- source: DeepWiki mcp.deepwiki.com · repo kajisho5/ffmpeg-skill · page 1 Overview · fetched 2026-12-01 -->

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

