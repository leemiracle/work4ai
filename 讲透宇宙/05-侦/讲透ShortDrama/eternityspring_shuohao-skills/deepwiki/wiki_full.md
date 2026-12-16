# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.en.md
- README.md
- assets/pipeline-en.svg
- assets/pipeline-en.webp
- assets/pipeline.svg
- assets/pipeline.webp
- assets/reelbench-first-screen.png

</details>



`shuohao-skills` is a collection of agent skills designed to bridge raw novels and AI short-drama production assets [README.md:9-12](). Tailored for AI coding agents like Claude Code and Codex [README.md:9-12](), the framework converts text into structured television adaptation outlines, character bibles, scene and prop art bibles, screenplays, and fully timed production storyboards [README.md:13-24]().

## Pipeline Topology & Artifact Flow

The production pipeline enforces a strict directional topology: the adaptation outline converges the narrative structure; character, art, and script passes iterate concurrently; and the storyboard acts as a deterministic output layer [README.md:13-15](). Each stage communicates via well-defined JSON artifacts (`outline.json`, `cast.json`, `art.json`, `script.json`, `storyboard.json`) [README.md:43]().

```mermaid
graph TD
    SourceNovel["SourceNovel"] --> NovelOutline["skills/novel-outline/"]
    NovelOutline --> OutlineJson["outline.json"]
    OutlineJson --> NovelCharacters["skills/novel-characters/"]
    OutlineJson --> NovelArt["skills/novel-art/"]
    OutlineJson --> NovelScript["skills/novel-script/"]
    NovelCharacters --> CastJson["cast.json"]
    NovelArt --> ArtJson["art.json"]
    NovelScript --> ScriptJson["script.json"]
    ScriptJson --> NovelStoryboard["skills/novel-storyboard/"]
    NovelStoryboard --> StoryboardJson["storyboard.json"]
    StoryboardJson --> ExportPack["exportPack() / manifest.json"]
```
*Sources: [README.md:13-24](), [README.en.md:16-26]()*

## Repository Layout & Execution Infrastructure

The repository is organized into self-contained skill directories under `skills/`, accompanied by cross-cutting orchestration utilities under `scripts/` [README.md:86-126](). The zero-dependency Node.js environment requires no external `npm install` steps, executing standard library scripts directly against model session quotas [README.md:104-111]().

```mermaid
graph TD
    CliInstall["scripts/install.sh"] --> Symlink["symlinkToClaudeOrCodex"]
    CliReport["scripts/report.mjs"] --> Assembler["renderReportHtml()"]
    Assembler --> ScopePrefix["applyScopePrefix()"]
    Assembler --> ProxyScript["wrapScopingProxy()"]
    Assembler --> RebaseImages["rebaseAssetPaths()"]
    Selftest["scripts/selftest.mjs"] --> ZeroModelAssertions["runDeterministicAssertions()"]
```
*Sources: [README.md:40-57](), [README.md:86-96](), [README.md:121-137]()*

## Child Pages & Navigation

For deeper technical specifications, implementation internals, and operational guides, consult the child pages:
- [Getting Started & Installation](#1.1) — Covers Node >=18 zero-dependency setup, `scripts/install.sh` symlinking into Claude Code and Codex, uninstallation workflows, and per-skill invocation.
- [Pipeline Architecture & Data Contracts](#1.2) — Details directional data flows (`outline` -> `characters`/`art`/`script` -> `storyboard`) and the JSON contracts (`outline.json`, `cast.json`, `art.json`, `script.json`, `storyboard.json`).
- [Skill Directory Convention](#1.3) — Explains the standard layout of `skills/<name>/` (`SKILL.md`, `scripts/`, `references/`, `examples/`, `assets/`) and on-demand agent loading patterns.

*Sources: [README.md:81-126]()*

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- CLAUDE.md
- LICENSE
- NOTICE
- README.md
- scripts/install.sh
- skills/novel-storyboard/references/frame.md

</details>



## Purpose and Scope
This page details the local environment setup, zero-dependency runtime requirements, and installation procedures for `shuohao-skills`. It covers the implementation of the automated installation script (`scripts/install.sh`), target auto-discovery for AI coding assistants (`Claude Code` and `codex`), manual symlink configurations, uninstallation workflows, and pre-flight validation via zero-model self-tests.

Sources: [README.md:81-111](), [scripts/install.sh:1-68]()

---

## Environment Prerequisites & Zero-Dependency Model

The `shuohao-skills` codebase is engineered around a strict zero-dependency philosophy. Script execution relies exclusively on the Node.js standard library, meaning there is no `node_modules` directory, no third-party package dependencies, and no requirement to run `npm install`.

| Requirement | Status | Technical Details |
| --- | --- | --- |
| **Node.js** | Mandatory | Version `>= 18` is required. All skill execution scripts (e.g., `*.mjs`) utilize native ECMAScript modules and standard system APIs. |
| **Model Quotas** | Mandatory | Execution consumes active session inference quotas within the host AI agent. No external API keys are required for CLI orchestration. |
| **codex CLI** | Optional | Required only for automated image generation workflows utilizing the internal `$imagegen` skill. Omitting the binary skips image generation steps while preserving text-based data pipelines. |

Sources: [README.md:104-111]()

---

## Installation Script Architecture (`scripts/install.sh`)

The repository provides a robust Bash orchestration script, `scripts/install.sh`, which provisions local skill directories into AI coding assistant runtimes (`~/.claude/skills` and `~/.codex/skills`) via symbolic links rather than static copies. This ensures that repository updates via `git pull` instantly propagate to the agent environments without requiring re-installation.

### CLI Argument Parsing & Target Discovery

The script parses incoming shell arguments to determine target deployment directories and scoped skill targets. If no explicit targets are specified, `scripts/install.sh` performs an auto-discovery scan for existing agent configuration directories [scripts/install.sh:31-38]().

```mermaid
graph TD
    Start["User CLI Input"] --> Parse["Parse Arguments scripts/install.sh:19-28"]
    Parse --> CheckTargets{"Targets Specified?"}
    CheckTargets -- "No" --> AutoDetect["Auto-detect ~/.claude and ~/.codex directories scripts/install.sh:31-34"]
    CheckTargets -- "Yes" --> SetTargets["Assign Explicit Targets --claude / --codex scripts/install.sh:21-22"]
    AutoDetect --> CheckWanted{"Wanted Skills?"}
    SetTargets --> CheckWanted
    CheckWanted -- "No" --> ScanSkills["Scan skills/* for SKILL.md scripts/install.sh:41-45"]
    CheckWanted -- "Yes" --> FilterWanted["Filter specific skill targets scripts/install.sh:26"]
    ScanSkills --> DeployLoop["Iterate & Symlink targets scripts/install.sh:47-68"]
    FilterWanted --> DeployLoop
    
    style Start fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DeployLoop fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Diagram 1: Installation & Symlink Pipeline Architecture (`scripts/install.sh`)*

Sources: [scripts/install.sh:1-68](), [README.md:81-95]()

---

## Invocation Patterns & Command Reference

The `scripts/install.sh` utility supports several invocation configurations depending on deployment needs:

* **Full Installation (All Agents, All Skills):**
  ```bash
  ./scripts/install.sh
  ```
  Scans for active agent directories and creates symlinks for all valid skills containing a `SKILL.md` descriptor [scripts/install.sh:41-45]().

* **Scoped Skill Installation:**
  ```bash
  ./scripts/install.sh novel-characters
  ```
  Deploys only the specified skill directory (`skills/novel-characters`) to the discovered agent paths [scripts/install.sh:26]().

* **Agent-Specific Targeting:**
  ```bash
  ./scripts/install.sh --codex
  ```
  Restricts symlink creation exclusively to the Codex skills directory (`~/.codex/skills`), ignoring Claude Code [scripts/install.sh:22]().

* **Uninstallation:**
  ```bash
  ./scripts/install.sh --uninstall
  ```
  Iterates through targets and safely removes the symbolic links associated with the repository skills [scripts/install.sh:23]().

Sources: [README.md:83-95](), [scripts/install.sh:1-68]()

---

## Manual Symlink Configuration

Environments restricting automated shell execution scripts can manually establish symbolic links. Each skill directory must be individually linked into the agent configuration paths:

```bash
ln -s "$PWD/skills/novel-characters" ~/.claude/skills/novel-characters
ln -s "$PWD/skills/novel-characters" ~/.codex/skills/novel-characters
```

Ensure that the destination path resolves to the absolute path of the target skill folder within the checked-out repository root.

Sources: [README.md:97-102]()

---

## Verification & Self-Test Execution

Following installation, the integrity of the zero-dependency environment can be verified by executing the deterministic test suites bundled within each skill. These scripts execute entirely without model calls or token costs.

```mermaid
graph TD
    Init["Trigger Test Runner"] --> Loop["Find all selftest.mjs scripts"]
    Loop --> Exec["Execute node skills/*/scripts/selftest.mjs"]
    Exec --> Assertions{"All Assertions Pass?"}
    Assertions -- "Yes" --> Success["Exit Code 0: Environment Ready"]
    Assertions -- "No" --> Failure["Exit Code Non-Zero: Rerun Debug"]
    
    style Init fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Success fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Diagram 2: Zero-Model Self-Test Verification Flow (`selftest.mjs`)*

To run the full suite across all installed pipeline skills, execute the following shell command from the repository root:

```bash
for f in skills/*/scripts/selftest.mjs; do node "$f"; done
```

Sources: [README.md:133-138]()

---

# Page: Pipeline Architecture & Data Contracts

# Pipeline Architecture & Data Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.en.md
- skills/novel-art/SKILL.md
- skills/novel-outline/SKILL.md
- skills/novel-outline/references/schema.md

</details>



## Purpose & Scope

This page outlines the directional data flow of the `shuohao-skills` pipeline, detailing how raw source text is transformed through structured JSON artifacts (`outline.json`, `cast.json`, `art.json`, `script.json`, and `storyboard.json`) into production-ready AI assets. It describes the inter-stage dependencies, seeding mechanisms, and the cross-stage reporting assembler (`scripts/report.mjs`) that consolidates multi-stage outputs into a single-page interactive viewer without compromising individual skill autonomy.

Sources: [README.en.md:12-27](), [CHANGELOG.md:3-44]()

---

## 1. Pipeline Topology & Directional Data Flow

The production pipeline follows a strict directed acyclic workflow: the adaptation outline converges the narrative structure and asset requirements; the convergence layer (characters, art, and script) iterates concurrently; and the storyboard acts strictly as an output generator that consumes downstream assets without making new narrative decisions.

### Diagram: Pipeline Execution and Code Entity Space

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Novel[""SourceNovelText""]
    end
    subgraph "CodeEntitySpace"
        OutlineScript[""novel-outline.mjs""]
        OutlineJSON[""outline.json""]
        CharScript[""novel-characters.mjs""]
        CastJSON[""cast.json""]
        ArtScript[""novel-art.mjs""]
        ArtJSON[""art.json""]
        ScriptScript[""novel-script.mjs""]
        ScriptJSON[""script.json""]
        StoryboardScript[""novel-storyboard.mjs""]
        StoryboardJSON[""storyboard.json""]
        Assembler[""scripts/report.mjs""]
    end

    Novel --> OutlineScript
    OutlineScript --> OutlineJSON
    OutlineJSON --> CharScript
    OutlineJSON --> ArtScript
    OutlineJSON --> ScriptScript
    CharScript --> CastJSON
    ArtScript --> ArtJSON
    ScriptScript --> ScriptJSON
    CastJSON --> StoryboardScript
    ArtJSON --> StoryboardScript
    ScriptJSON --> StoryboardScript
    StoryboardScript --> StoryboardJSON
    
    OutlineJSON --> Assembler
    CastJSON --> Assembler
    ArtJSON --> Assembler
    ScriptJSON --> Assembler
    StoryboardJSON --> Assembler
```
Sources: [README.en.md:16-27](), [CHANGELOG.md:110-144]()

---

## 2. The Five Core JSON Artifacts (Data Contracts)

Each stage in the pipeline produces a standardized JSON artifact acting as the structural data contract for subsequent stages.

### Artifact Summary Table

| Stage | Artifact File | Core Payload | Upstream Dependencies | Downstream Consumers |
| --- | --- | --- | --- | --- |
| **novel-outline** | `outline.json` | Adaptation notes, characters, scenes, props, beats, episodes | Source novel text | `novel-characters`, `novel-art`, `novel-script` |
| **novel-characters**| `cast.json` | Roster, profiles, image prompts, voice prompts, model sheets | `outline.json` (optional) | `novel-script`, `novel-storyboard` |
| **novel-art** | `art.json` | Scene anchors, lighting states, narrative props, white plates | `outline.json` (optional), `cast.json` | `novel-storyboard` |
| **novel-script** | `script.json` | Screenplay beats, action/dialogue blocks, line books, TTS prompts | `outline.json`, `cast.json` | `novel-storyboard` |
| **novel-storyboard**| `storyboard.json`| Segments (≤15s), cuts (2-5s), master/sub keyframes, H3 prompt lines | `outline.json`, `cast.json`, `art.json`, `script.json` | `scripts/report.mjs` |

Sources: [README.en.md:20-27](), [skills/novel-outline/references/schema.md:5-16]()

---

## 3. Upstream Seeding & Cross-Stage Interoperability

To prevent redundant extraction and ensure cross-stage consistency, downstream skills support deterministic seeding via `seedFromOutline` patterns or explicit CLI flags.

### Seeding Data Flow

```mermaid
graph LR
    subgraph "OutlineContract"
        OJ[""outline.json""]
    end
    subgraph "Consumers"
        CS[""novel-characters.mjs seed""]
        AS[""novel-art.mjs seed""]
    end
    
    OJ -->|Characters/Arcs| CS
    OJ -->|Scenes/Props/BeatIds| AS
    CS -->|cast.json| Val[""Validation Pass""]
    AS -->|art.json| Val
```
Sources: [CHANGELOG.md:46-117](), [skills/novel-art/SKILL.md:73-81]()

- **Character Seeding**: `novel-characters.mjs seed outline.json` extracts fixed character identifiers (`id`), names, tier mappings, and narrative arcs (`persona.arc`), leaving visual descriptors and voice properties to be filled by profile passes [CHANGELOG.md:81-111]().
- **Art & Prop Seeding**: `novel-art.mjs seed outline.json` populates scene registries, primary flags, and narrative props (`props`) complete with `function` definitions and associated `beatIds` [CHANGELOG.md:46-78]().

Sources: [CHANGELOG.md:46-117](), [skills/novel-art/SKILL.md:73-81]()

---

## 4. Report Assembler Architecture (`scripts/report.mjs`)

The reporting infrastructure combines multiple independent HTML reports into a single cohesive interface. It acts as an assembler rather than an independent skill, invoking each skill's `render --html` functionality and performing runtime DOM and CSS post-processing.

### Diagram: Assembler Proxy and Scoping Isolation

```mermaid
graph TD
    subgraph "AssemblerEngine"
        RM[""scripts/report.mjs""]
        Proxy[""DOMScopingProxy""]
        CSSScoper[""CSSSelectorScoper""]
        PathRebaser[""AssetPathRebaser""]
    end

    RM --> CSSScoper
    RM --> Proxy
    RM --> PathRebaser
    
    CSSScoper -->|IsolatesSelectors| HTMLOut[""SinglePageHTML""]
    Proxy -->|InterceptsQuerySelector| HTMLOut
    PathRebaser -->|AdjustsImagePaths| HTMLOut
```
Sources: [README.en.md:40-49](), [CHANGELOG.md:11-43]()

### Resolution of Integration Challenges
1. **Style Bleed**: The five reports share 57 class names, with 13 overlapping names (e.g., `.copy`, `.kpis`, `.badge`, `.chip`) having divergent definitions. `scripts/report.mjs` prepends scoping prefixes to every CSS selector. It relies on the invariant that no CSS files contain `#id` selectors [CHANGELOG.md:16-21].
2. **Script Bleed**: Individual reports execute document-wide lookups like `document.querySelector('.expo')`. The assembler wraps the execution context in a `Proxy` object that intercepts global queries, constraining them within the target panel and automatically updating element IDs [CHANGELOG.md:22-25].
3. **Asset Path Rebasing**: Relative image references (`images/...`, `E01-01/...`) bound to individual JSON directories are rebased against the final output path [CHANGELOG.md:26-26].

Sources: [README.en.md:40-49](), [CHANGELOG.md:11-43]()

---

# Page: Skill Directory Convention

# Skill Directory Convention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- CLAUDE.md
- skills/novel-characters/SKILL.md
- skills/novel-script/SKILL.md
- skills/novel-storyboard/references/frame.md

</details>



## Purpose and Scope

This section defines the standard directory convention and modular layout enforced across all production skills in the `shuohao-skills` repository. Every skill located under the `skills/<name>/` directory is fully self-contained, allowing it to be independently installed, inspected, and executed without relying on external third-party skill modules. This architecture guarantees strict boundaries between natural language agent instruction spaces and deterministic code entity execution spaces.

Sources: [CLAUDE.md:1-10](), [skills/novel-characters/SKILL.md:1-46]()

---

## Standard Directory Layout

Each skill directory follows a uniform layout consisting of five core sub-components: `SKILL.md`, `scripts/`, `references/`, `examples/`, and `assets/`. 

```
skills/<name>/
├── SKILL.md
├── scripts/
│   ├── <name>.mjs
│   └── selftest.mjs
├── references/
│   ├── schema.md
│   └── *-pass.md
├── examples/
│   └── *-fixture.*
└── assets/
    └── icons/ or branding/
```

- **`SKILL.md`**: The primary entry point for agent runtimes (Claude Code, Codex). It contains YAML frontmatter defining name, version, description, allowed tools, triggers, metadata requirements, and step-by-step human/agent execution guides [skills/novel-characters/SKILL.md:1-36]().
- **`scripts/`**: Contains zero-dependency Node.js ESM modules (`.mjs`) implementing deterministic data processing, pipeline logic (`seed`, `chunk`, `merge`, `assemble`, `validate`, `render`), quality gates, and a zero-model `selftest.mjs` suite [skills/novel-script/SKILL.md:149-156]().
- **`references/`**: Markdown guides loaded dynamically by agents on demand (e.g., `schema.md`, `roster-pass.md`, `profile-pass.md`, `script-pass.md`, `sheet.md`) to constrain model output generation formats and rules [skills/novel-characters/SKILL.md:168-174]().
- **`examples/`**: Self-contained sample fixtures and baseline data (e.g., `渡口-script.json`) that double as test cases for the built-in self-test runner [skills/novel-script/SKILL.md:157-159]().
- **`assets/`**: Optional static media, icons, or branding images associated with the skill [skills/novel-characters/SKILL.md:1-36]().

Sources: [skills/novel-characters/SKILL.md:1-45](), [skills/novel-script/SKILL.md:149-159]()

---

## Agent Loading Mechanism and On-Demand Reference Resolution

Agents operating within runtimes such as Claude Code or Codex discover and load skills dynamically based on user prompts matching defined triggers in the skill's frontmatter [skills/novel-characters/SKILL.md:11-36](). 

```
Title: Agent Skill Loading & On-Demand Reference Flow
```
```mermaid
graph TD
    UserPrompt["User Natural Language Prompt"] -->|Triggers Match| Agent["Agent Runtime"]
    Agent -->|Reads Frontmatter| SkillFile["SKILL.md"]
    SkillFile -->|Identifies Script & BaseDir| BaseDir["{baseDir}/scripts/"]
    Agent -->|On-Demand Read| RefFile["{baseDir}/references/*.md"]
    RefFile -->|Applies Instructions| ModelGeneration["Model Generation Phase"]
    ModelGeneration -->|Executes Script| ScriptExec["node {baseDir}/scripts/<name>.mjs"]
    ScriptExec -->|Deterministic Output| Artifacts["Workspace JSON/HTML Artifacts"]
```
Sources: [skills/novel-characters/SKILL.md:11-45](), [skills/novel-script/SKILL.md:41-56]()

When an agent executes a workflow step, it resolves `{baseDir}` to the absolute path of the skill folder. Rather than loading all domain methodologies into context simultaneously, agents read reference files on demand (e.g., loading `references/profile-pass.md` strictly during Step 6 of `novel-characters`) [skills/novel-characters/SKILL.md:168-174]().

---

## Data Pipeline & Script Execution Architecture

Every skill exposes a unified command-line interface via its primary Node.js script (e.g., `novel-characters.mjs`, `novel-script.mjs`). These scripts manage data transformations, quality gate validations, and report assembly without requiring external `npm` packages [skills/novel-characters/SKILL.md:28-30]().

```
Title: Pipeline Skill Command & Script Entity Topology
```
```mermaid
graph LR
    CLI["node {baseDir}/scripts/<name>.mjs"] -->|seed| Seed["Seed Subcommand"]
    CLI -->|chunk| Chunk["Chunk Subcommand"]
    CLI -->|merge| Merge["Merge Subcommand"]
    CLI -->|assemble| Assemble["Assemble Subcommand"]
    CLI -->|validate| Validate["Validate Subcommand"]
    CLI -->|render| Render["Render Subcommand"]
    
    Seed -->|Generates| JSONOut["Workspace JSON Artifacts"]
    Chunk -->|Generates| Chunks["chunk-NN.txt"]
    Merge -->|Generates| Merged["merged.json"]
    Assemble -->|Generates| Cast["cast.json / script.json"]
    Validate -->|Enforces Rules| Gates[".gates.jsonl & Exit Code"]
    Render -->|Generates| Report["report.html & Markdown"]
```
Sources: [skills/novel-characters/SKILL.md:91-194](), [skills/novel-script/SKILL.md:75-114]()

Files generated inside working directories follow strict naming conventions (e.g., `seed.json`, `chunk-NN.txt`, `merged.json`, `card-<slug>.json`, `script.json`), ensuring compatibility across adjacent pipeline stages [skills/novel-characters/SKILL.md:91-184]().

Sources: [skills/novel-characters/SKILL.md:91-184](), [skills/novel-script/SKILL.md:75-114]()

---

# Page: Pipeline Skills

# Pipeline Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.md

</details>



This section provides a high-level overview of the five production skills in `shuohao-skills`. Each skill operates as an autonomous agent pipeline that transforms source material into structured JSON artifacts and human-readable HTML reports. Downstream stages consume upstream artifacts to maintain narrative and visual continuity across the adaptation lifecycle.

For detailed specifications, refer to the child pages:
- [novel-outline — Adaptation Outline](#2.1)
- [novel-characters — Character Bible](#2.2)
- [novel-art — Scene & Prop Art Bible](#2.3)
- [novel-script — Screenplay Generation](#2.4)
- [novel-storyboard — Segments, Cuts & H3 Prompts](#2.5)

---

## Pipeline Architecture & Artifact Data Flow

The production pipeline flows unidirectionally from adaptation outline to final storyboard production packs. `outline.json` serves as the primary structural upstream artifact, which downstream skills consume via `seedFromOutline` procedures to pre-populate rosters and assets [README.md:17-24](), [CHANGELOG.md:46-48]().

```mermaid
graph TD
    Novel["NovelSource"] -->|novel-outline| OutlineJson["outline.json"]
    OutlineJson -->|novel-characters| CastJson["cast.json"]
    OutlineJson -->|novel-art| ArtJson["art.json"]
    OutlineJson -->|novel-script| ScriptJson["script.json"]
    CastJson -->|novel-script| ScriptJson
    ArtJson -->|novel-script| ScriptJson
    ScriptJson -->|novel-storyboard| StoryboardJson["storyboard.json"]
    StoryboardJson -->|export command| ProdPack["ProductionPack E01-01/"]

    sub-sections
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [README.md:17-24](), [README.md:143-158](), [CHANGELOG.md:46-73]()*

---

## Code Entity & Pipeline Space Mapping

To bridge natural language generation instructions with deterministic JavaScript code execution, each skill implements explicit validation functions, CLI commands, and schema loaders.

```mermaid
graph LR
    NLSpace["NaturalLanguageSpace"] -->|SKILL.md & prompt passes| Agent["LLMAgent"]
    Agent -->|JSON Output| CLI["NodeJS CLI scripts/*.mjs"]
    CLI -->|seedFromOutline / validateCast| CodeSpace["CodeEntitySpace"]
    
    subgraph CodeSpace
        OutlineScript["novel-outline.mjs"]
        CharScript["novel-characters.mjs"]
        ArtScript["novel-art.mjs"]
        ScriptScript["novel-script.mjs"]
        BoardScript["novel-storyboard.mjs"]
    end

    CLI --> OutlineScript
    CLI --> CharScript
    CLI --> ArtScript
    CLI --> ScriptScript
    CLI --> BoardScript
```
*Sources: [README.md:17-24](), [README.md:116-127]()*

---

## 2.1 novel-outline — Adaptation Outline

`novel-outline` processes raw novels into a standardized five-piece set: adaptation notes, character rosters, beat sheets, episodic summaries, and asset inventories (including narrative props) [README.md:17-19](), [CHANGELOG.md:46-65](). It enforces 14 deterministic quality gates via script checks [README.md:19](), [CHANGELOG.md:64]().

For deep dives into volume passes, outline passes, chunking strategies, and the complete 14 quality gates, see [novel-outline — Adaptation Outline](#2.1).

*Sources: [README.md:17-19](), [CHANGELOG.md:46-78]*

---

## 2.2 novel-characters — Character Bible

`novel-characters` builds character bibles containing visual prompts, voice parameters, character arcs, and model sheet specifications [README.md:20](), [CHANGELOG.md:80-111](). It natively consumes `outline.json` via its `seed` subcommand to synchronize character IDs and narrative tiers [README.md:20](), [CHANGELOG.md:80-101]().

For detailed CLI subcommands (`seed`, `chunk`, `merge`, `assemble`, `validate`, `render`), two-pass extraction logic, and HTML workbench features, see [novel-characters — Character Bible](#2.2).

*Sources: [README.md:20](), [CHANGELOG.md:80-117]*

---

## 2.3 novel-art — Scene & Prop Art Bible

`novel-art` generates art bibles for scenes and narrative props, defining consistency anchors, lighting variants, scale references, and white-plate prompts [README.md:21](), [CHANGELOG.md:46-78](). It synchronizes prop inventories directly from upstream outline metadata [CHANGELOG.md:48-73]().

For information regarding the 11 quality gates, prop-to-beat mappings, and HTML report layouts, see [novel-art — Scene & Prop Art Bible](#2.3).

*Sources: [README.md:21](), [CHANGELOG.md:46-78]*

---

## 2.4 novel-script — Screenplay Generation

`novel-script` writes production-ready screenplays featuring scene beat flows (alternating action and dialogue), deterministic runtime conversions based on speaking rates, cold-open hooks, and aggregated line books with text-to-speech (TTS) voice prompts [README.md:22]().

For details on the 10 validation gates, duration estimation algorithms, and line book generators, see [novel-script — Screenplay Generation](#2.4).

*Sources: [README.md:22]()*

---

## 2.5 novel-storyboard — Segments, Cuts & H3 Prompts

`novel-storyboard` translates scripts into granular shot lists, dividing scenes into segments ($\le 15$s) and hard-cut frames ($2\text{--}5$s) [README.md:23](). It manages MiniMax H3 prompt alignment, production pack exports (`manifest.json` and segment folders), and logs validation results to `.gates.jsonl` [README.md:145-156](), [CHANGELOG.md:190-205]().

For command-line references, shot recipes, and the 17 storyboard quality gates, see [novel-storyboard — Segments, Cuts & H3 Prompts](#2.5).

*Sources: [README.md:23](), [README.md:145-156](), [CHANGELOG.md:190-210]*

---

# Page: novel-outline — Adaptation Outline

# novel-outline — Adaptation Outline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/novel-art/SKILL.md
- skills/novel-outline/README.en.md
- skills/novel-outline/README.md
- skills/novel-outline/SKILL.md
- skills/novel-outline/references/outline-pass.md
- skills/novel-outline/references/schema.md
- skills/novel-outline/scripts/novel-outline.mjs
- skills/novel-outline/scripts/selftest.mjs

</details>



## Purpose and Scope

The `novel-outline` skill transforms raw novels into structured short-drama production assets. It provides deterministic chunking for long texts, multi-pass structuring, tiered character management, and 14 code-enforced quality gates. As a parent section, this page outlines the core architectural concepts, artifact contracts, dynamic limits, and CLI workflows. 

For deep technical details on prompt reference files, outline passes, and full schema specifications, see [Outline Passes & Schema](#2.1.1).

Sources: `[skills/novel-outline/SKILL.md:1-33]`, `[skills/novel-outline/README.md:5-14]()`

---

## 1. The Five-Piece Adaptation Set & Architecture

The adaptation output centers around an `outline.json` document which feeds downstream generation pipelines (`novel-characters`, `novel-art`, `novel-script`, `novel-storyboard`). The model authors four pieces of the set, while the fifth piece (the asset list) is computed deterministically by the script.

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["Raw Novel Text"] --> B["Adaptation Notes & Decisions"]
    A --> C["Tiered Roster & Cast"]
    A --> D["Major/Minor Beats"]
    A --> E["Per-Episode Synopses"]
    end

    subgraph "Code Entity Space"
    B --> F["outline.json -> adaptation"]
    C --> G["outline.json -> characters"]
    D --> H["outline.json -> beats"]
    E --> I["outline.json -> episodes"]
    F --> J["novel-outline.mjs : computeAssets()"]
    G --> J
    H --> J
    I --> J
    J --> K["outline.json -> Asset List (Computed)"]
    end
```
*Figure 1: Mapping natural language adaptation artifacts to code entities in `novel-outline.mjs`.*

Sources: `[skills/novel-outline/README.md:7-14]`, `[skills/novel-outline/references/schema.md:3-16]()`

---

## 2. Character Tiers and Dynamic Scene/Prop Limits

Instead of flat caps that conflate audience memory with AI asset production costs, characters are strictly categorized into three tiers via `CHARACTER_TIERS` in `[skills/novel-outline/scripts/novel-outline.mjs:29-36]()`.

| Tier | Role Definition | Cap | Asset Implication |
| --- | --- | --- | --- |
| `lead` | Protagonists and main antagonists | 1–5 | Full character model sheets & multi-shot consistency |
| `support` | Named supporting characters | $\le 10$ | Half-body reference sheets |
| `functional` | Background utility roles (e.g., doctor, clerk) | $\le 10$ | Prompt-only generation, named by function labels |

Scene and prop limits are dynamically calculated rather than hardcoded. The primary scene ceiling scales with episode count via `primarySceneCap()`:

$$\text{Cap} = \text{clamp}(4 + \lceil \text{episodes} / 10 \rceil, 5, 15)$$

Narrative props (`props`) are capped at $\le 8$ items (`maxProps`), requiring explicit theatrical functions and beat associations.

```mermaid
graph TD
    subgraph "Natural Language Space"
    L1["Character Tiers (Lead/Support/Functional)"] --> L2["Scene Constraints"]
    L2 --> L3["Narrative Props"]
    end

    subgraph "Code Entity Space"
    L1 --> M1["CHARACTER_TIERS / TIER_ASSET_SPEC"]
    L2 --> M2["primarySceneCap(episodes)"]
    L3 --> M3["DEFAULT_THRESHOLDS.maxProps"]
    M1 --> M4["validateOutline()"]
    M2 --> M4
    M3 --> M4
    end
```
*Figure 2: Bridging domain limits to validation execution functions.*

Sources: `[skills/novel-outline/scripts/novel-outline.mjs:29-64]`, `[skills/novel-outline/references/schema.md:53-79]()`

---

## 3. 14 Deterministic Quality Gates & Chunking

The core philosophy of `novel-outline` is that prose self-evaluation by language models is unreliable. All checks are coded deterministically into `gateReport()` and `validateOutline()`.

- **Quality Gates**: Cover role caps, scene caps, beat cadence ($\le 3$ gap), episode 1 hooks, synopsis structural rules (narrative prose only, zero quoted dialogue), and cross-reference integrity (no dangling IDs, unused scenes, or unassigned props). For details, see [Outline Passes & Schema](#2.1.1).
- **Chunking Long Texts**: Novels up to 800k characters are split into volumes using chapter heading detection (`CHAPTER_RE`) or size-based fallbacks via `chunkVolumes()`. It caps at `MAX_VOLUMES` (60) and explicitly flags `truncated: true` without dropping data silently.

Sources: `[skills/novel-outline/README.md:19-38]`, `[skills/novel-outline/scripts/novel-outline.mjs:89-189]()`

---

## 4. CLI Commands & Lifecycle Stages

The script `[skills/novel-outline/scripts/novel-outline.mjs]()` provides a comprehensive command-line interface for local execution without external dependencies:

```bash
node scripts/novel-outline.mjs chunk book.txt /tmp/wk            # Split long text into volumes
node scripts/novel-outline.mjs validate outline.json --stage beats  # Stage validation (skeleton|beats|full)
node scripts/novel-outline.mjs checkup outline.json              # Run diagnostic quality gates
node scripts/novel-outline.mjs render outline.json --html --lang en > outline-report.html # Generate HTML report
node scripts/novel-outline.mjs assets outline.json               # Export computed asset JSON
```

Sources: `[skills/novel-outline/README.md:85-94]`, `[skills/novel-outline/SKILL.md:83-154]()`

---

## 5. Child Pages Reference

For a deeper dive into the sub-topics of this module, consult the child documentation page:

- **[Outline Passes & Schema](#2.1.1)**: Detailed reference for `volume-pass.md`, `outline-pass.md`, and `episode-pass.md` prompt files, along with the complete `outline.json` schema layout and report design specifications.

Sources: `[skills/novel-outline/README.md:109-114]()`

---

# Page: Outline Passes & Schema

# Outline Passes & Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/novel-outline/assets/report.webp
- skills/novel-outline/references/episode-pass.md
- skills/novel-outline/references/report-style.md
- skills/novel-outline/references/volume-pass.md

</details>



## Purpose and Scope

This page details the underlying prompt architectures, execution mechanics, data contracts (`outline.json`), and reporting styles used by the `novel-outline` skill. The adaptation process transforms raw literary text into a structured, production-ready dramatic blueprint through a deterministic multi-pass LLM pipeline governed by strict quality gates [skills/novel-outline/references/volume-pass.md:1-6](), [skills/novel-outline/references/episode-pass.md:1-4](), [skills/novel-outline/references/report-style.md:1-8]().

---

## 1. The Three-Pass Adaptation Pipeline

The `novel-outline` skill eschews single-shot generation in favor of a rigorous three-pass hierarchical pipeline: **Volume Summary Pass** (`volume-pass.md`), **Outline Backbone Pass**, and **Episode-by-Episode Pass** (`episode-pass.md`). This prevents context drift and structural collapse over long-form narratives [skills/novel-outline/references/episode-pass.md:21-23]().

### Pass Architecture and Flow

```mermaid
graph TD
    RawText["Raw Novel Text (Chapters)"] --> VolumePass["Volume Summary Pass (volume-pass.md)"]
    VolumePass --> VolMaterial["Volume Intermediate JSON (Plotlines, Characters, Beat Material)"]
    VolMaterial --> OutlinePass["Outline Backbone Pass (Four-Piece Framework)"]
    OutlinePass --> Skeleton["Skeleton Artifact & Beat Schedule"]
    Skeleton --> EpisodePass["Episode-Pass Batch Generator (episode-pass.md)"]
    EpisodePass --> OutlineJson["outline.json (Production Artifact)"]
    OutlineJson --> ReportEngine["Report Generator (renderHtml)"]
    ReportEngine --> ReportHtml["Single-Page HTML Report (report-style.md)"]

    sub-natural["Natural Language & Prompt Space"]
    sub-code["Code Entity Space (novel-outline.mjs)"]
```
*Sources: [skills/novel-outline/references/volume-pass.md:1-22](), [skills/novel-outline/references/episode-pass.md:1-12](), [skills/novel-outline/references/report-style.md:1-8]()*

### Pass Breakdown

1. **Volume Summary Pass (`volume-pass.md`)**:
   - Consumes a volume of raw chapters and outputs intermediate adaptation raw materials without making cutting decisions [skills/novel-outline/references/volume-pass.md:1-6]().
   - Enforces strict tracking of character aliases (`characters.aliases`), verbatim textual evidence for narrative hooks (`beatMaterial.evidence`), and actual active locations (`settings`) [skills/novel-outline/references/volume-pass.md:24-30]().
2. **Outline Backbone Pass**:
   - Synthesizes volume summaries into the core four-piece skeletal structure, pacing constraints, and global beat schedules.
3. **Episode-Pass Batch Generator (`episode-pass.md`)**:
   - Operates on batches of $\le 10$ episodes at a time to prevent narrative drift, cadence collapse, and character drift during long-form runs (e.g., 60-episode series) [skills/novel-outline/references/episode-pass.md:21-23]().
   - Enforces a three-column structure per episode (`synopsis`, `hook`, `suspense`), crowd blocking plans (`crowdPlan`), and generation difficulty warnings (`warnings`) [skills/novel-outline/references/episode-pass.md:5-19]().

---

## 2. `outline.json` Schema & Data Contracts

The final output of the outline generation pipeline is `outline.json`, which acts as the rigid data contract for subsequent production skills (`novel-characters`, `novel-art`, `novel-script`, and `novel-storyboard`).

### Core Schema Structure

| Key | Type | Description |
| :--- | :--- | :--- |
| `plotlines` | Array | Macro narrative threads, event sequencing, and hook potentials [skills/novel-outline/references/volume-pass.md:11-13]() |
| `characters` | Array | Roster of entities, tiers, and alias resolution mappings |
| `beatMaterial` | Array | Verified narrative beats mapped to textual evidence snippets [skills/novel-outline/references/volume-pass.md:17-19]() |
| `settings` | Array | Active physical environments where dramatic action occurs [skills/novel-outline/references/volume-pass.md:20]() |
| `episodes` | Array | Episode-level breakdowns containing synopsis, hooks, suspense, and scene/character allocations [skills/novel-outline/references/episode-pass.md:5-12]() |
| `adaptation` | Object | Decision logs covering cut lines, merged roles, and structural alterations [skills/novel-outline/references/report-style.md:37]() |

```json
{
  "plotlines": [
    {
      "name": "沈知微翻案线",
      "events": "这一卷里该线发生了什么，按顺序，写具体",
      "hookPotential": "这条线里能当爽点用的时刻"
    }
  ],
  "characters": [
    {
      "name": "老周",
      "aliases": ["老伯"],
      "doing": "这一卷里他做了什么、和谁产生了关系"
    }
  ],
  "beatMaterial": [
    {
      "moment": "陆行远当众掏出口袋",
      "type": "身份揭破",
      "evidence": "口袋里是一方旧砚，不是枪"
    }
  ],
  "settings": ["渡船船舱", "县城当铺"]
}
```
*Sources: [skills/novel-outline/references/volume-pass.md:9-22](), [skills/novel-outline/references/episode-pass.md:5-12]()^*

---

## 3. Reporting Infrastructure & `report-style.md`

The outline reporting mechanism compiles `outline.json` into a single-page professional review report via `scripts/novel-outline.mjs render --html` [skills/novel-outline/references/report-style.md:3-7](). 

### Report Layout Architecture

```mermaid
graph TD
    OutlineData["outline.json Data Contract"] --> NodeRender["renderHtml() Function"]
    NodeRender --> Header["01. Page Header (KPIs & Badges)"]
    NodeRender --> KPI["02. KPI Statistical Band"]
    NodeRender --> Banner["03. Pathology Banner (Conditional Gates)"]
    NodeRender --> Sections["04. 9-Block Content Flow (Timeline, Episodes, Scenes, Decisions, Matrix)"]
    NodeRender --> Export["05. Embedded JSON Payload (<script id='outline-data'>)"]

    sub-renderer["Rendering Engine (scripts/novel-outline.mjs)"]
    sub-style["Style Specification (report-style.md)"]
    
    Header -.-> sub-style
    KPI -.-> sub-style
    Banner -.-> sub-style
    Sections -.-> sub-style
    Export -.-> sub-style
```
*Sources: [skills/novel-outline/references/report-style.md:3-25], [67-69]()*

### Design & Dataviz Conventions

- **Visual Tone**: Cold gray print sheets (`#f4f4f5` background tones) paired with iron-rust red accents (`#8a3324` major peaks, `#c56a4e` standard beats) conforming to strict contrast validators [skills/novel-outline/references/report-style.md:7(), 33()].
- **Nine-Block Delivery Order**:
  1. Header (Title, parameter string, validation badge, export button) [skills/novel-outline/references/report-style.md:12]()
  2. KPI Statistical Band (6 metric cards) [skills/novel-outline/references/report-style.md:13]()
  3. Pathology Banner (Conditional display when quality gates fail) [skills/novel-outline/references/report-style.md:14]()
  4. Beat Rhythm Timeline (Interactive tabs supporting timeline vs. detail views) [skills/novel-outline/references/report-style.md:15]()
  5. Episode Overview Cards (Auto-collapsing grids with expand triggers) [skills/novel-outline/references/report-style.md:16-17]()
  6. Scene Overview Grid [skills/novel-outline/references/report-style.md:18]()
  7. Key Decisions Log (Cut lines, role merges, climax placement) [skills/novel-outline/references/report-style.md:19]()
  8. Episode Scheduling Matrix (Cross-referencing characters and scenes across episodes) [skills/novel-outline/references/report-style.md:20]()
  9. Asset Conversion, Character Roster, Adaptation Notes, & Complete Gate Summary [skills/novel-outline/references/report-style.md:21-24]()

- **Print & Isolation Rules**: 
  - Zero external resources or third-party libraries (fully self-contained inline SVG/CSS) [skills/novel-outline/references/report-style.md:33(), 73()].
  - `@media print` directives automatically override screen-space collapsible elements, fully expanding all episode blocks and hiding UI action buttons [skills/novel-outline/references/report-style.md:29(), 75()].

---

## Sources
- [skills/novel-outline/references/volume-pass.md:1-30]()
- [skills/novel-outline/references/episode-pass.md:1-23]()
- [skills/novel-outline/references/report-style.md:1-76]()

---

# Page: novel-characters — Character Bible

# novel-characters — Character Bible

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/novel-characters/README.en.md
- skills/novel-characters/README.md
- skills/novel-characters/SKILL.md

</details>



## Purpose & Scope

The `novel-characters` skill parses novels or short stories to generate comprehensive character bibles, cast lists, profiles, bilingual image/voice prompts, model sheets, and an interactive offline-capable HTML workbench (`report.html`). It acts as the foundational character asset producer in the pipeline, sitting downstream of `novel-outline` and upstream of scripting and storyboarding.

For deep technical details on script functions, see [novel-characters.mjs Internals](#2.2.1). For schema definitions, prompt templates, style presets, and layout rules, see [Character Schema, Prompts & Model Sheets](#2.2.2).

Sources: `skills/novel-characters/SKILL.md:4-10`, `skills/novel-characters/README.md:5-17`

---

## CLI Subcommands & Pipeline Flow

The core machinery is driven by `scripts/novel-characters.mjs`, which exposes explicit subcommands for each pipeline stage (`seed`, `chunk`, `merge`, `assemble`, `validate`, `render`, `slug`, `styles`). These commands allow both agent-driven execution and standalone shell orchestration without requiring external npm dependencies or API keys.

```mermaid
graph TD
    subcode["Script Entry Point"]
    CLI["scripts/novel-characters.mjs"]
    SubSeed["seed()"]
    SubChunk["chunkText()"]
    SubMerge["mergeRoster()"]
    SubAssemble["assembleCast()"]
    SubValidate["validateCast()"]
    SubRender["renderHtml()"]
    SubSlug["slug()"]
    SubStyles["styles()"]

    subcode --> CLI
    CLI --> SubSeed
    CLI --> SubChunk
    CLI --> SubMerge
    CLI --> SubAssemble
    CLI --> SubValidate
    CLI --> SubRender
    CLI --> SubSlug
    CLI --> SubStyles
```
*Figure 1: CLI subcommands exposed by `novel-characters.mjs`.*

Sources: `skills/novel-characters/SKILL.md:42-43`, `skills/novel-characters/README.md:161-170`

---

## Two-Pass Extraction Architecture

To prevent token limits and context drop-off during long text analysis, `novel-characters` operates in two distinct passes combined with a robust merge phase.

```mermaid
graph TD
    NovelTxt["book.txt"] --> Chunk["chunkText()"]
    Chunk --> Pass1["Pass1_Scan()"]
    Pass1 --> RosterFiles["roster-NN.json"]
    RosterFiles --> Merge["mergeRoster()"]
    Merge --> Candidates["mergeCandidates"]
    Candidates --> MergesJson["merges.json"]
    MergesJson --> MergeApply["merge --apply"]
    MergeApply --> MergedJSON["merged.json"]
    MergedJSON --> Pass2["Pass2_Profile()"]
    Pass2 --> CardFiles["card-slug.json"]
    CardFiles --> Assemble["assembleCast()"]
    Assemble --> CastJSON["cast.json"]
```
*Figure 2: Data transformation flow bridging natural language text to structured character cards.*

1. **First Pass (Scan)**: The source novel is split into overlapping chunks (approximately 40,000 characters each). Sub-agents concurrently extract raw character names, aliases, descriptions, and verbatim quotes.
2. **Roster Merging**: Names and aliases are indexed to converge distinct naming variations (such as titles, nicknames, and full names) into unified character records. Ambiguous similarities are surfaced as `mergeCandidates` inside `merged.json` for deterministic resolution.
3. **Second Pass (Profile Generation)**: For the most prominent characters (defaulting to 30), all gathered notes and quotes are processed to generate comprehensive profiles, constraints, and bilingual prompts.

For implementation details on chunking, merging logic, and data assembly, refer to [novel-characters.mjs Internals (#2.2.1)]().

Sources: `skills/novel-characters/README.md:132-143`, `skills/novel-characters/SKILL.md:116-176`

---

## Cast Outputs & Interactive Workbench

The final output of the pipeline consolidates into `cast.json`, Markdown reports, and a self-contained `report.html` workbench. 

- **`cast.json`**: Contains global metadata (`source`, `lang`, `style`), summary text, UI localizations, and an array of fully detailed character objects.
- **Model Sheets**: Each selected character receives a 16:9 model sheet stored under `images/<slug>-sheet.png`, combining an ID-photo bust, turnaround views, and key-detail closeups.
- **HTML Workbench**: Features a three-column layout with real-time search, a prominence-ordered cast list, and an interactive SVG relationship map computed directly in Node without external visualization libraries.

For details on the underlying data structures, JSON schemas, prompt conventions, and style presets (`realistic` vs `ghibli`), see [Character Schema, Prompts & Model Sheets (#2.2.2)]().

Sources: `skills/novel-characters/README.md:10-16`, `skills/novel-characters/SKILL.md:178-223`

---

## Related Child Pages

- [novel-characters.mjs Internals (#2.2.1)]() — In-depth breakdown of `chunkText`, `mergeRoster`, `assembleCast`, `validateCast`, graph builders, and rendering engines.
- [Character Schema, Prompts & Model Sheets (#2.2.2)]() — Detailed overview of `schema.md`, prompt engineering guidelines, localization strategies, and style presets.

Sources: `skills/novel-characters/SKILL.md:181-198`

---

# Page: novel-characters.mjs Internals

# novel-characters.mjs Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/novel-characters/scripts/novel-characters.mjs
- skills/novel-characters/scripts/selftest.mjs

</details>



The `novel-characters.mjs` script serves as the deterministic backbone of the `novel-characters` skill. Implemented with zero external dependencies to run natively on Node.js 18+ (`[skills/novel-characters/scripts/novel-characters.mjs:1-9]()`), it handles text chunking, cross-chunk roster merging, alias candidate generation, deterministic merge application, outline seeding, cast assembly, structural validation, graph generation, and final HTML/Markdown rendering.

---

## 1. Text Chunking & Boundary Guardrails (`chunkText`)

Long-form novels exceed single-prompt context or attention limits. To extract characters comprehensively without context degradation, `chunkText` segments source text into overlapping chunks partitioned along paragraph and sentence boundaries.

### Key Constants & Parameters
* `CHUNK_SIZE`: Set to `40,000` characters to maximize model context utilization while minimizing seam count (`[skills/novel-characters/scripts/novel-characters.mjs:18]()`).
* `CHUNK_OVERLAP`: Set to `1,200` characters to ensure characters introduced near chunk boundaries remain visible to adjacent extraction passes (`[skills/novel-characters/scripts/novel-characters.mjs:19]()`).
* `MAX_CHUNKS`: Capped at `24` chunks, establishing a hard safety ceiling (~93 million net characters after overlap adjustment) (`[skills/novel-characters/scripts/novel-characters.mjs:17-20]()`).

### Algorithm Implementation
`chunkText` scans up to `CHUNK_SIZE`, searching the final 20% of the window for paragraph breaks (`\n\n`) or sentence terminators (`。`, `！`, `？`, `. `) to avoid cutting mid-sentence.

```mermaid
graph TD
    A["RawInputText"] --> B["chunkText()"]
    B --> C["ParagraphBoundaryScan"]
    C --> D["Chunk1_0_to_40k"]
    C --> E["Chunk2_38.8k_to_78.8k"]
    D --> F["OverlapRegion_1200ch"]
    E --> F
    
    style A fill:#none
    style B fill:#none
    style C fill:#none
    style D fill:#none
    style E fill:#none
    style F fill:#none
```
*Sources: [skills/novel-characters/scripts/novel-characters.mjs:26-58](), [skills/novel-characters/scripts/selftest.mjs:56-75]()*

---

## 2. Roster Merging, Candidate Detection, and Merge Application

Extracting characters independently across chunks creates fragmented records where aliases (e.g., `陆行远`, `陆`, `姑娘`) exist as separate entities. Three core functions manage identity resolution.

### Functions and Data Flow
1. `mergeRoster(batches)`: Normalizes names and aliases into lowercase keys (`keyOf`), merging attributes (`notes`, `quotes`, `aliases`) onto a primary record. Characters are sorted descending by mention count (proxy for screen time) (`[skills/novel-characters/scripts/novel-characters.mjs:69-104]()`).
2. `mergeCandidates(cast)`: Scans the roster for substring inclusions (e.g., `陆` $\subset$ `陆行远`) that lack explicit cross-chunk alias linkage, flagging them as potential duplicates for model review (`[skills/novel-characters/scripts/novel-characters.mjs:113-136]()`).
3. `applyMerges(cast, merges)`: Executes structural consolidation based on verified merge instructions (`{ keep, absorb: [...] }`). Operates on deep copies, throwing detailed validation errors if a target or victim cannot be located, ensuring input data remains unpolluted on failure (`[skills/novel-characters/scripts/novel-characters.mjs:144-176]()`).

```mermaid
graph TD
    A["ChunkBatchesBatch1_N"] --> B["mergeRoster()"]
    B --> C["CollapsedCastRoster"]
    C --> D["mergeCandidates()"]
    D --> E["SuspectPairsList"]
    E --> F["ModelHumanReview"]
    F --> G["MergesJSONInstruction"]
    G --> H["applyMerges()"]
    H --> I["ValidatedUnifiedCast"]
    
    style A fill:#none
    style B fill:#none
    style C fill:#none
    style D fill:#none
    style E fill:#none
    style F fill:#none
    style G fill:#none
    style H fill:#none
    style I fill:#none
```
*Sources: [skills/novel-characters/scripts/novel-characters.mjs:69-176](), [skills/novel-characters/scripts/selftest.mjs:79-205]()*

---

## 3. Seeding, Assembly, Validation, Graphing & Rendering

Beyond extraction and merging, `novel-characters.mjs` orchestrates the complete cast pipeline from outline data to final human-readable distribution formats.

### Pipeline Subsystem Mapping
* `seedFromOutline`: Extracts initial character mentions and structural hierarchy directly from `outline.json`.
* `assembleCast`: Integrates roster attributes, casting weights, and profile metadata into a unified `cast.json` structure.
* `validateCast`: Enforces schema compliance, tier limits, and mandatory attribute checks.
* `buildGraph`: Constructs relational networks linking characters by shared scene occurrences or narrative ties.
* `renderHtml` / `renderMarkdown`: Compiles the validated cast and graph into interactive HTML workbooks or Markdown documentation.

```mermaid
graph TD
    A["OutlineJSON"] --> B["seedFromOutline()"]
    B --> C["RawCastSeed"]
    C --> D["assembleCast()"]
    D --> E["validateCast()"]
    E --> F["buildGraph()"]
    F --> G["renderHtml()"]
    F --> H["renderMarkdown()"]
    
    style A fill:#none
    style B fill:#none
    style C fill:#none
    style D fill:#none
    style E fill:#none
    style F fill:#none
    style G fill:#none
    style H fill:#none
```
*Sources: [skills/novel-characters/scripts/novel-characters.mjs:1-2003](), [skills/novel-characters/scripts/selftest.mjs:10-32]()*

---

# Page: Character Schema, Prompts & Model Sheets

# Character Schema, Prompts & Model Sheets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/novel-characters/assets/sheet.jpg
- skills/novel-characters/references/profile-pass.md
- skills/novel-characters/references/roster-pass.md
- skills/novel-characters/references/schema.md
- skills/novel-characters/references/sheet.md
- skills/novel-characters/references/style-presets.md

</details>



This technical document details the character schema, prompt construction rules, style presets, and 16:9 model sheet generation architecture used in the `novel-characters` skill (`skills/novel-characters/`) [skills/novel-characters/references/schema.md:1-104]().

---

## 1. Character Schema & Data Contracts (`schema.md`)

The structural contract for cast definitions is defined in `cast.json`, serving as the primary data exchange artifact between the extraction pipeline and downstream screenplay/storyboard stages [skills/novel-characters/references/schema.md:1-23]().

The top-level `cast.json` structure requires metadata fields, runtime language settings, rendering styles, summaries, and an array of character entities [skills/novel-characters/references/schema.md:5-13](). 

### Top-Level and Entity Fields

| Field | Type | Mandatory | Description |
| --- | --- | --- | --- |
| `source` | string | Yes | Title of the underlying narrative/source text [skills/novel-characters/references/schema.md:15-17]() |
| `lang` | string | Yes | Report target language (defaults to `zh`) [skills/novel-characters/references/schema.md:15-18]() |
| `style` | string | Yes | Rendering preset (`realistic` or `ghibli`) [skills/novel-characters/references/schema.md:15-19]() |
| `ui` | object | Conditional | Localization dictionary for UI strings. Mandatory if `lang` is not `zh`, `en`, or `ja` [skills/novel-characters/references/schema.md:15-20]() |
| `summary` | string | Yes | Narrative summary (3–5 sentences) detailing setting and character setup [skills/novel-characters/references/schema.md:15-21]() |
| `characters` | array | Yes | Collection of individual character profile objects [skills/novel-characters/references/schema.md:15-22]() |

Individual character schema entries encompass identity enums, human-readable persona properties, localized/machine prompts, and acoustic parameters [skills/novel-characters/references/schema.md:26-67]().

Sources: `skills/novel-characters/references/schema.md:1-105`

---

## 2. Language Division Strategy

To support multi-language reporting while retaining deterministic execution for machine learning models (image generators and Text-to-Speech engines), the schema enforces a strict language split [skills/novel-characters/references/profile-pass.md:7-21](), [skills/novel-characters/references/schema.md:69-91]().

```
+---------------------------------------------------------------+
|                      cast.json Artifact                       |
+-------------------------------+-------------------------------+
                                |
         +----------------------+----------------------+
         |                                             |
         v                                             v
+-------------------------------+             +-------------------------------+
|     Human-Facing Fields       |             |     Machine-Facing Fields     |
|  (oneLiner, persona.*, etc.)  |             |  (image.prompt, voice.prompt) |
+-------------------------------+             +-------------------------------+
| Language: Localized by `lang` |             | Language: Strictly English    |
| Readability and UI Rendering  |             | Optimized for Diffusion/TTS   |
+-------------------------------+             +-------------------------------+
```

### Language Allocation Table

| Field Path | Data Type | Language Rule | Purpose |
| --- | --- | --- | --- |
| `name` / `aliases` | string / array | Source Text | Primary source-text naming conventions [skills/novel-characters/references/schema.md:73-76]() |
| `importance` | enum | Strict Enum | `protagonist` / `major` / `supporting` / `minor` [skills/novel-characters/references/schema.md:73-77]() |
| `oneLiner` / `persona.*` | string / object | Local Language (`lang`) | Human-readable character breakdown [skills/novel-characters/references/schema.md:73-79]() |
| `persona.evidence` | string[] | Source Text | Verbatim quotation array used as immutable evidence [skills/novel-characters/references/schema.md:73-80]() |
| `image.prompt` / `image.sheet` | string | **Strictly English** | Instructions for image generation pipelines [skills/novel-characters/references/schema.md:82-86]() |
| `voice.prompt` | string | **Strictly English** | Parameterized acoustic profile for TTS engine design [skills/novel-characters/references/schema.md:87-88]() |

Sources: `skills/novel-characters/references/profile-pass.md:7-21]`, `[skills/novel-characters/references/schema.md:69-91`

---

## 3. Natural Language Space to Code Entity Space

The following diagram bridges the abstract prompt definitions and data extraction rules (`profile-pass.md`) with the concrete code modules (`schema.md`, `cast.json`, validation logic) within the codebase.

```mermaid
graph TD
    SourceText["SourceText (Book/Chapter)"] -->|roster-pass.md| RawExtract["Raw Roster Entities"]
    RawExtract -->|mergeCandidates| MergedRoster["Merged Roster Collection"]
    MergedRoster -->|profile-pass.md| ProfilePrompt["Profile Generation Prompt"]
    
    subgraph NaturalLanguageSpace
        ProfilePrompt -->|LLM Execution| GeneratedFields["Generated Character Fields"]
        GeneratedFields -->|Local Language| HumanFields["Human Fields (persona.*, oneLiner)"]
        GeneratedFields -->|English Strict| MachineFields["Machine Fields (image.prompt, voice.prompt)"]
    end
    
    subgraph CodeEntitySpace
        HumanFields --> CastJson["cast.json Schema Validation"]
        MachineFields --> CastJson
        CastJson --> ValidateCast["validateCast() in novel-characters.mjs"]
        ValidateCast --> HtmlWorkbench["renderHtml() Workbench & Report UI"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class SourceText,RawExtract,MergedRoster,ProfilePrompt,GeneratedFields,HumanFields,MachineFields,CastJson,ValidateCast,HtmlWorkbench default;
```

Sources: `skills/novel-characters/references/profile-pass.md:1-158]`, `[skills/novel-characters/references/schema.md:1-105`

---

## 4. Prompt Engineering Conventions

### Image Prompt Constraints

1. **No Proper Names:** `image.prompt`, `image.promptLocal`, and `image.sheet` must never contain character names, aliases, author names, or titles to avoid model bias [skills/novel-characters/references/profile-pass.md:27-29]().
2. **Contextual Grounding:** Ethnicity, historical era, and geographical region must be explicitly derived from source text analysis and embedded directly into prompts [skills/novel-characters/references/profile-pass.md:31-45]() (e.g., `East Asian, Han Chinese features`, `early 20th century`, `coarse indigo cotton tunic`).
3. **Realism Over Plasticity:** Prompts for realistic rendering specify semi-realistic painterly styles, visible brush textures, microscopic skin details (pores, asymmetrical eyelids), and physical fabric wear [skills/novel-characters/references/profile-pass.md:47-55]().

### Voice Prompt Parameters

`voice.prompt` contains engine-optimized parameter strings rather than poetic prose or literary metaphors [skills/novel-characters/references/profile-pass.md:92-106](). 

* **Length Limit:** Capped at 400 characters to maintain parameter density for engines like Qwen3-TTS and ElevenLabs Voice Design [skills/novel-characters/references/profile-pass.md:105]().
* **Structural Shape:** Follows a fixed comma-separated parameter sequence [skills/novel-characters/references/profile-pass.md:107-118]():
  ```
  [Age-Gender], [Timbre], [Pitch Range], [Resonance/Support], [Dynamic Range].
  [Volume], [Pace], [Prosody/Inflection]. [Accent]. [Default Emotion].
  ```

Sources: `skills/novel-characters/references/profile-pass.md:22-141`

---

## 5. Style Presets & Negative Prompt Contrasts

Style definitions (`realistic` and `ghibli`) are managed as atomic presets containing render parameters, surface textures, lighting instructions, negative prompts, and tags [skills/novel-characters/references/style-presets.md:1-24]().

### Preset Divergence Matrix

| Preset ID | Negative Prompt Enforcement | Surface Texture Rules | Lighting Topology |
| --- | --- | --- | --- |
| `realistic` | Prohibits plastic/doll-like features; **must allow** `photorealistic` / `3d render` [skills/novel-characters/references/style-presets.md:25-28]() | Explicit pores, sub-surface scattering, asymmetrical features, fabric weaves [skills/novel-characters/references/style-presets.md:30-32]() | Zoned lighting: directional main light on bust, orthogonal flat light on sheet views [skills/novel-characters/references/style-presets.md:38-42]() |
| `ghibli` | **Must prohibit** `photorealistic`, `3d render`, `visible pores` [skills/novel-characters/references/style-presets.md:25-29]() | Smooth cel-shading, cluster hair clumps, untextured flat fabrics [skills/novel-characters/references/style-presets.md:30-33]() | Global flat lighting across all zones [skills/novel-characters/references/style-presets.md:40-42]() |

Sources: `skills/novel-characters/references/style-presets.md:1-51`

---

## 6. 16:9 Model Sheet Layout & Generation Architecture

Character model sheets are rendered on a single 16:9 canvas divided into three distinct functional zones [skills/novel-characters/references/profile-pass.md:57-76](), [skills/novel-characters/references/schema.md:92-100]().

```mermaid
graph TD
    SubGraphCanvas["16:9 Landscape Canvas (image.sheet)"] --> LeftZone["Left Zone (~34%)<br>Bust Portrait / Facial Baseline"]
    SubGraphCanvas --> RightTopZone["Right-Top Zone<br>Full-Body Three Views (Front, Side, Back)"]
    SubGraphCanvas --> RightBottomZone["Right-Bottom Zone<br>Key Detail Studies & Props"]

    LeftZone -->|Establishes Facial Reference| RightTopZone
    RightTopZone -->|Shares Orthographic Alignment| RightBottomZone

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class SubGraphCanvas,LeftZone,RightTopZone,RightBottomZone default;
```

Sources: `skills/novel-characters/references/profile-pass.md:57-76]`, `[skills/novel-characters/references/schema.md:92-100`

### Model Sheet Execution Flow & Integration

The execution pipeline for generating model sheets interfaces with local binary environments and Codex execution hooks [skills/novel-characters/references/sheet.md:1-169]().

```mermaid
graph TD
    CLICommand["CLI Command: render/slug"] --> CheckCodex["find_codex() Binary Discovery"]
    CheckCodex --> EnvClean["Environment Sanitization: env -u NODE_OPTIONS"]
    
    subgraph CodeEntitySpace
        EnvClean --> CodexExec["codex exec --sandbox workspace-write"]
        CodexExec --> ImageGen["Built-in $imagegen Skill Execution"]
        ImageGen --> FileOutput["Target Path: ./images/<slug>-sheet.png"]
        FileOutput --> RenderHtml["renderHtml() Workbench Assembly"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class CLICommand,CheckCodex,EnvClean,CodexExec,ImageGen,FileOutput,RenderHtml default;
```

Sources: `skills/novel-characters/references/sheet.md:38-116]`, `[skills/novel-characters/references/sheet.md:167-170`

### Execution Safeguards

* **Environment Sanitization:** All Codex CLI invocations prepend `env -u NODE_OPTIONS` to prevent inherited parent preloading modules from crashing the node runtime during startup [skills/novel-characters/references/sheet.md:107-116]().
* **Stdin Prompt Routing:** When passing variable-length arguments like `-i/--image` references, prompt inputs are strictly channeled via `printf '%s' "$PROMPT" | codex exec ...` to prevent argument swallowing [skills/novel-characters/references/sheet.md:95-125]().
* **Zoned Lighting Directives:** To resolve the conflict between extraction fidelity and realism, prompts enforce `LIGHTING IN THE LEFT ZONE ONLY` (directional main light + ambient occlusion) alongside `LIGHTING IN THE RIGHT ZONES` (flat even orthographic lighting) [skills/novel-characters/references/profile-pass.md:78-82](), [skills/novel-characters/references/sheet.md:131-133]().

Sources: `skills/novel-characters/references/sheet.md:1-170`

---

## 7. Examples & Reference Implementation

An excerpt from a validated `cast.json` entry demonstrating schema compliance across linguistic boundaries [skills/novel-characters/references/schema.md:28-67]():

```json
{
  "name": "老周",
  "aliases": ["老伯"],
  "importance": "major",
  "oneLiner": "在渡口摆渡四十年的老船夫，一只眼睛是白的。",
  "persona": {
    "gender": "男",
    "ageRange": "约七十岁（推断）",
    "identity": "渡口船夫",
    "appearance": "背驼得像一张拉满的弓。左眼被风沙磨得只剩一层白翳。……",
    "personality": ["沉默", "耐性", "老练"],
    "temperament": "开口时嗓子里像卡着半口江水，含混、发沉。……",
    "motivation": "把船开过去。雾再厚也照常开船。",
    "arc": "静止。他是这条河的一部分。",
    "relationships": [{ "name": "沈知微", "relation": "向他问路的年轻渡客" }],
    "evidence": ["雾一厚，连自己的手都看不清。"]
  },
  "image": {
    "style": "Flat vector cartoon with ink-wash colouring",
    "prompt": "Character design sheet of an elderly Chinese ferryman, early 20th century, Republican-era China, coarse indigo cotton tunic, river town setting...",
    "promptLocal": "角色设定图：约七十岁的中国老船夫……",
    "negativePrompt": "photorealistic, 3d render, young face...",
    "tags": ["flat vector", "character sheet", "ink wash palette"],
    "sheet": "Single character model sheet on ONE 16:9 landscape canvas... LEFT ZONE... about 34%... bust portrait... RIGHT-TOP ZONE... three FULL-BODY views..."
  },
  "voice": {
    "timbre": "沙哑低沉的男中低音，喉音重",
    "pitch": "低",
    "pace": "缓慢，字与字之间拖着气口",
    "accent": "南方水乡口音，尾音含混",
    "emotion": "疲惫而平静",
    "referenceHint": "像一个在同一个渡口喊了四十年「开船」的人",
    "prompt": "An elderly male voice, around seventy-five. Low bass-baritone..."
  }
}
```

Sources: `skills/novel-characters/references/schema.md:28-67`

---

# Page: novel-art — Scene & Prop Art Bible

# novel-art — Scene & Prop Art Bible

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/novel-art/README.en.md
- skills/novel-art/README.md
- skills/novel-art/assets/report.webp
- skills/novel-art/references/prop-pass.md
- skills/novel-art/references/report-style.md
- skills/novel-art/references/scene-pass.md
- skills/novel-art/references/schema.md
- skills/novel-art/references/sheet.md
- skills/novel-art/scripts/novel-art.mjs
- skills/novel-art/scripts/selftest.mjs
- skills/novel-characters/assets/report.webp

</details>



## Purpose & Scope

The `novel-art` skill generates art bibles for AI short-drama production—specifically managing **scenes** and **narrative props**. Because AI-generated assets must be regenerated dozens of times while preserving strict visual continuity, the deliverable is a deterministic consistency and generation plan rather than a traditional live-action scouting or set-building list. 

The skill processes structured outlines (`outline.json`) and character rosters (`cast.json`) to seed, validate, render, and output a complete `art.json` artifact, Markdown summaries, and a self-contained interactive HTML report (`art-report.html`). It enforces 11 deterministic quality gates through pure code execution without relying on model-evaluated checklists [skills/novel-art/README.en.md:7-20]().

Sources: `[skills/novel-art/README.en.md:1-20]()`, `[skills/novel-art/README.md:5-24]()`

---

## 1. Pipeline Integration & Data Flow

The `novel-art` skill forms the third tier of the three-skill production relay: `novel-outline` provides structural episodes and beats, `novel-characters` establishes cast assets, and `novel-art` defines the spatial environments and narrative items [skills/novel-art/README.en.md:21-27]().

```mermaid
graph TD
  A["outline.json"] -->|seedFromOutline| B["novel-art Code Engine"]
  C["cast.json"] -->|validate --cast| B
  B --> D["art.json"]
  B --> E["art-report.html"]
  B --> F["Markdown Report"]

  classDef default stroke:#333,stroke-width:2px;
```
*Figure 2.3.1: Data flow topology from outline artifacts to art bibles via `seedFromOutline()`.*

Sources: `[skills/novel-art/README.en.md:21-27]()`, `[skills/novel-art/scripts/novel-art.mjs:74-122]()`

---

## 2. Style Presets & Roster Extraction

The art system relies on environment-focused style presets that align by name with `novel-characters` (`realistic` and `ghibli`) but emphasize weathered physical surfaces rather than skin pores [skills/novel-art/scripts/novel-art.mjs:22-48]().

```mermaid
graph TD
  subgraph StyleEngine["SCENE_STYLE_PRESETS"]
    P1["realistic: SCENE_STYLE_PRESETS.realistic"]
    P2["ghibli: SCENE_STYLE_PRESETS.ghibli"]
  end

  subgraph SeedEngine["seedFromOutline()"]
    O["outline.json"] --> S["scenes[]"]
    O --> PR["props[]"]
  end

  subgraph Validation["gateReport()"]
    D["art.json"] --> V["gateReport(doc, castNames)"]
    V --> G["11 Quality Gates"]
  end

  P1 -.->|Style Reference| D
  P2 -.->|Style Reference| D

  classDef default stroke:#333,stroke-width:2px;
```
*Figure 2.3.2: Mapping natural language style choices and outline entities to `novel-art.mjs` code structures (`SCENE_STYLE_PRESETS`, `seedFromOutline`, `gateReport`).*

Sources: `[skills/novel-art/scripts/novel-art.mjs:22-122]()`, `[skills/novel-art/scripts/novel-art.mjs:153-165]()`

### Style Configuration and Slugifiers

- **`DEFAULT_STYLE`**: Defaults to `'realistic'` [skills/novel-art/scripts/novel-art.mjs:22]().
- **`SCENE_STYLE_PRESETS`**: Defines rendering, surface characteristics, and strict negative prompts for `realistic` and `ghibli` styles [skills/novel-art/scripts/novel-art.mjs:24-48]().
- **`slug(name)`**: Cleans and normalizes scene names for file naming and anchor tracking by replacing unsafe characters and whitespace [skills/novel-art/scripts/novel-art.mjs:57-63]().

Sources: `[skills/novel-art/scripts/novel-art.mjs:22-63]()`

---

## 3. Scene & Prop Schema Architecture (`art.json`)

The output schema (`art.json`) separates environment configurations from narrative props [skills/novel-art/references/schema.md:1-28]().

```json
{
  "source": "渡口",
  "style": "realistic",
  "scenes": [{
    "id": "S01", "name": "渡船船舱", "primary": true,
    "summary": "设计意图：这个空间讲什么故事……",
    "anchors": [{ "name": "补丁船篷", "desc": "……" }],
    "lighting": [{ "state": "晨雾", "prompt": "dense white morning fog ..." }],
    "image": { "prompt": "…", "negativePrompt": "…", "sheet": "…", "tags": [] },
    "variantOf": "S02", "changes": "换背板 + 芦苇前景",
    "usage": { "episodes": [1, 6], "beats": ["悬念钩"] }
  }],
  "props": [{
    "id": "P01", "name": "旧皮箱", "scale": "handheld scale",
    "summary": "戏剧功能：全剧悬念核心……",
    "anchors": [{ "name": "绿锈铜扣", "desc": "……" }],
    "states": [{ "state": "合上", "prompt": "the suitcase closed ..." }],
    "relatedScenes": ["S01"], "carriedBy": ["沈知微"],
    "image": { "prompt": "…", "negativePrompt": "…", "sheet": "…", "tags": [] },
    "usage": { "episodes": [1, 6], "beats": ["悬念钩"] }
  }]
}
```
*Listing 2.3.1: Top-level schema structure for scenes and narrative props in `art.json` [skills/novel-art/references/schema.md:5-28]().*

### Variant Mechanics
- **`variantOf` & `changes`**: Instead of spawning independent environments, scenes with overlapping structural features can reference a parent scene (`variantOf`), declaring specific delta modifications (`changes`) such as weather shifts or prop removals [skills/novel-art/references/schema.md:53-54]().
- **Asset Re-use**: Variant scenes feed the parent's generated sheet into the image generation pass to maintain high visual consistency [skills/novel-art/references/sheet.md:49-51]().

Sources: `[skills/novel-art/references/schema.md:1-56]`, `[skills/novel-art/references/sheet.md:49-51]()`

---

## 4. The 11 Deterministic Quality Gates

Unlike workflows that rely on models to self-grade, `novel-art` implements 11 programmatic checks via `gateReport()` to enforce hard technical constraints [skills/novel-art/README.en.md:17-20](), [skills/novel-art/scripts/novel-art.mjs:153-165]():

1. **Consistency Anchors**: Each scene and prop must contain between 3 and 5 anchors (`ANCHOR_RANGE = [3, 5]`) [skills/novel-art/scripts/novel-art.mjs:139]().
2. **Lighting States**: Scenes must define $\ge 1$ lighting state with English prompts [skills/novel-art/README.md:36]().
3. **Empty Scene Enforcement**: Negative prompts must ban human figures (`PEOPLE_BAN`) to guarantee clean environment plates [skills/novel-art/scripts/novel-art.mjs:137-138]().
4. **Prompt Language**: All image prompts must be strictly English, free of CJK characters (`CJK` regex check) [skills/novel-art/scripts/novel-art.mjs:134]().
5. **Character Name Exclusion**: When a cast file is provided (`--cast cast.json`), prompts are scanned for character names. If omitted, the gate explicitly reports as skipped [skills/novel-art/README.en.md:19](), [skills/novel-art/scripts/selftest.mjs:173-174]().
6. **Variant Integrity**: `variantOf` references must point to existing scene IDs and include non-empty `changes` [skills/novel-art/references/schema.md:81]().
7. **Style Matching**: `realistic` styles must not ban `photorealistic`, whereas `ghibli` must explicitly prohibit it [skills/novel-art/README.md:41]().
8. **Prop States**: Narrative props must have $\ge 1$ state with corresponding English prompts [skills/novel-art/README.md:42]().
9. **Prop Scale Enforcement**: Prop scales (`手持级`, `桌面级`, `家具级`) must map to their respective English size phrases (`handheld scale`, `tabletop scale`, `furniture scale`) within the prompt [skills/novel-art/scripts/novel-art.mjs:145-149](), [skills/novel-art/references/schema.md:63]().
10. **Hand Ban for Props**: Prop negative prompts must ban `hand` or `finger` (`HANDS_BAN`) to prevent limb contamination [skills/novel-art/scripts/novel-art.mjs:149-152]().
11. **Pure White Background**: Prop master sheets must specify a pure white background for easy background removal [skills/novel-art/README.md:45]().

Sources: `[skills/novel-art/README.en.md:17-20]()`, `[skills/novel-art/scripts/novel-art.mjs:133-165]()`, `[skills/novel-art/references/schema.md:74-90]()`

---

## 5. Master-View & L-Shaped Sheet Layout

Image generation utilizes codex's built-in `$imagegen` environment to produce standardized 16:9 model sheets [skills/novel-art/README.en.md:44]().

```
┌─────────────────────────────┬───────┐
│                             │ 锚点 1 │
│      主视角（标准取景）        ├───────┤
│      场景的标准长相            │ 锚点 2 │
│      ~72% 宽 × 70% H        │       │
├─────────┬─────────┬─────────┼───────┤
│  锚点 3  │  锚点 4  │  锚点 5  │       │
└─────────┴─────────┴─────────┴───────┘
```
*Figure 2.3.3: The master-view + L-shaped detail border layout for environment and prop sheets [skills/novel-art/references/sheet.md:9-20]().*

- **Master View**: Occupies roughly 72% width by 70% height in the top-left quadrant, establishing standard composition and lighting [skills/novel-art/references/sheet.md:12-22]().
- **L-Shaped Detail Border**: Right and bottom borders house close-up crops of consistency anchors and material textures, ensuring zero hallucinated elements outside the master composition [skills/novel-art/README.en.md:44](), [skills/novel-art/references/sheet.md:22-24]().

Sources: `[skills/novel-art/README.en.md:42-44]()`, `[skills/novel-art/references/sheet.md:1-30]()`

---

## 6. CLI Commands, Reporting & Selftest

### CLI Reference
The `novel-art.mjs` script supports zero-dependency command execution under Node.js 18+ [skills/novel-art/README.en.md:33-40]():

```bash
node scripts/novel-art.mjs seed outline.json > art.json
node scripts/novel-art.mjs validate art.json --cast cast.json
node scripts/novel-art.mjs checkup art.json
node scripts/novel-art.mjs render art.json --html            # Chinese report UI (default)
node scripts/novel-art.mjs render art.json --html --lang en   # English report UI
node scripts/novel-art.mjs styles
```
*Listing 2.3.2: Execution commands for `novel-art.mjs` [skills/novel-art/README.en.md:34-39]().*

### Self-Test Suite
The skill includes a deterministic test suite (`selftest.mjs`) containing 158 assertions covering seeding rules, style presets, gate-defeating scenarios for all 11 quality gates, and HTML report rendering [skills/novel-art/README.en.md:46-52]():

```bash
node scripts/selftest.mjs
```
*Listing 2.3.3: Running the zero-model validation suite [skills/novel-art/README.en.md:48-50]().*

Sources: `[skills/novel-art/README.en.md:31-52]`, `[skills/novel-art/scripts/selftest.mjs:1-125]()`

---

# Page: novel-script — Screenplay Generation

# novel-script — Screenplay Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/novel-script/README.en.md
- skills/novel-script/README.md
- skills/novel-script/SKILL.md
- skills/novel-script/assets/report.webp
- skills/novel-script/references/report-style.md
- skills/novel-script/references/schema.md
- skills/novel-script/references/script-pass.md
- skills/novel-script/scripts/novel-script.mjs
- skills/novel-script/scripts/selftest.mjs

</details>



## Purpose and Scope

This document specifies the technical implementation of **`novel-script`**, skill 2.4 in the `shuohao-skills` production pipeline. The page details how screenplay generation transforms episode outlines from `novel-outline` (`outline.json`) [skills/novel-script/README.en.md:56-60] into deterministic, structured dramatic scripts (`script.json`) [skills/novel-script/README.en.md:16] comprising alternating action beats and dialogue lines. 

The core architectural premise of `novel-script` is that **the script owns the drama, while the storyboard owns the filming** [skills/novel-script/README.en.md:7]. Narrative dialogue and action sequencing iterate at entirely different speeds from camera shot breakdowns. Consequently, `novel-script` contains zero shot numbers, camera angles, or image prompt assets [skills/novel-script/README.en.md:7]. Instead, it enforces strict structural invariants, deterministic temporal budgeting, cold-open hooks, and automated line books optimized for Text-to-Speech (TTS) voice synthesis [skills/novel-script/README.en.md:11-14].

---

## Screenplay Architecture & Data Contracts

The pipeline topology positions `novel-script` immediately downstream of `novel-outline`, `novel-characters`, and `novel-art` [skills/novel-script/README.en.md:53-60]:

```
novel-outline    → outline.json (what: narrative structure & episodes)
novel-characters → cast.json    (who: character bible & voice profiles)
novel-art        → art.json     (where + items: scenes, lighting, props)
novel-script     → script.json  (the drama: scenes, flow beats, structured lines)
```

### Data Flow and Pipeline Integration
1. **Seeding (`seed`)**: Consumes `outline.json` via `seedFromOutline` to deterministically prefill per-episode skeletons, target time budgets, hooks, cliffhangers, and beat claims [skills/novel-script/README.en.md:62].
2. **Authoring**: Agents expand scenes into alternating `flow` arrays (`action` beats and dialogue objects).
3. **Validation (`validate`)**: Executes 10 deterministic code checks against `script.json`, cross-referencing `outline.json` and `art.json` [skills/novel-script/README.en.md:34-35, 62].
4. **Rendering (`render`)**: Produces Markdown (`-script.md`) and an offline-capable, single-page review report (`script-report.html`) supporting English (`--lang en`) or Chinese UI modes [skills/novel-script/README.en.md:41, 72-73].

```mermaid
graph TD
  A["outline.json"] -->|seedFromOutline| B["script.json (Skeleton)"]
  B -->|Agent Authoring| C["script.json (Populated)"]
  C -->|validateScript| D{"10 Quality Gates"}
  OUT["outline.json"] -.->|"--outline"| D
  ART["art.json"] -.->|"--art"| D
  D -->|Pass| E["renderHtml / renderMarkdown"]
  CAST["cast.json"] -.->|"--cast"| E
  E --> F["script-report.html"]
  E --> G["script.md"]
  
  classDef jsonFile fill:#f5f6f5,stroke:#8a3324,stroke-width:2px;
  class A,B,C,OUT,ART,CAST jsonFile;
```
*Sources: [skills/novel-script/README.en.md:53-74], [skills/novel-script/scripts/novel-script.mjs:40-110]*

---

## Temporal Engine & Duration Estimation

Short-form AI dramas require strict temporal boundaries (typically 2 to 3 minutes per episode). `novel-script` uses a deterministic estimation engine defined in `skills/novel-script/scripts/novel-script.mjs` to calculate duration before downstream generation [skills/novel-script/scripts/novel-script.mjs:11-48].

### Estimation Formulas
- **Dialogue Character Count (`lineChars`)**: Strips all whitespace; punctuation counts toward duration because pauses reflect spoken cadence [skills/novel-script/scripts/novel-script.mjs:34]:
  $$\text{Chars} = \text{String.replace}(\/\s+\/g, '').length$$
- **Dialogue Seconds**: 
  $$\text{DialogueSeconds} = \frac{\text{Chars}}{\text{charsPerSecond}}$$
  *(Default `charsPerSecond` = `4.5` for brisk conversational Chinese)* [skills/novel-script/scripts/novel-script.mjs:23]
- **Action Seconds**: 
  $$\text{ActionSeconds} = \text{ActionBeatCount} \times \text{actionSeconds}$$
  *(Default `actionSeconds` = `2.5` seconds per action beat)* [skills/novel-script/scripts/novel-script.mjs:24]
- **Tolerance Band**: Every episode's estimated duration must fall within $\pm 15\%$ (`tolerance: 0.15`) of its `targetSeconds` [skills/novel-script/scripts/novel-script.mjs:25, 138-143].

```mermaid
graph LR
  subgraph "Scene Flow Array"
    B1["Action Beat: '雾漫上来。' (2.5s)"]
    B2["Dialogue: '一二三四五六七八九' (9 chars / 4.5 = 2.0s)"]
    B3["Action Beat: '船离岸。' (2.5s)"]
  end
  B1 --> C["sceneSeconds()"]
  B2 --> C
  B3 --> C
  C --> D["Total: 7.0s (Action: 5.0s, Dialogue: 2.0s)"]

  classDef beat fill:#f5f6f5,stroke:#3d6b4f,stroke-width:1px;
  class B1,B2,B3 beat;
```
*Sources: [skills/novel-script/README.en.md:12], [skills/novel-script/scripts/novel-script.mjs:11-48]*

---

## Beat Flow, Cold-Open Hooks & Line Books

Every scene is structured as an alternating sequence of action beats (narrative prose) and dialogue entries [skills/novel-script/README.en.md:11].

### Structural Specifications
1. **Beat Flow**: Alternates `action` objects and dialogue objects (`speaker`, `line`, `delivery`) [skills/novel-script/references/schema.md:39-60].
2. **Cold-Open Hooks (`hookBeat`)**: Every episode requires a `hook` string and a `hookBeat` coordinate `[sceneIndex, beatIndex]` pointing to where the hook's concrete image manifests [skills/novel-script/README.en.md:13, references/schema.md:20-24]. This coordinate must fall within the first 3 beats (`params.hookWindow`) of the episode to enforce cold-open performance [skills/novel-script/scripts/novel-script.mjs:27, 150-164].
3. **Voice-Over (`VO`)**: Inner monologue and narration are marked with `speaker: "VO"`. The specific character whose mind is spoken is recorded in the `delivery` property [skills/novel-script/README.en.md:14, references/schema.md:56].
4. **Line Books**: Aggregates all dialogue lines per character in descending frequency order, outputting scrollable panels equipped with per-character TTS voice-prompt copy buttons when provided with `--cast` [skills/novel-script/README.en.md:49, scripts/novel-script.mjs:105-107].

---

## The 10 Deterministic Quality Gates

Rather than relying on model self-evaluation checklists, `novel-script` implements 10 code-enforced quality gates in `gateReport()` [skills/novel-script/README.en.md:20-22, scripts/novel-script.mjs:125-180]:

| Gate ID | Rule & Condition | Failure Behavior |
| :--- | :--- | :--- |
| `duration` | Episode estimated total seconds must fall within `targetSeconds` $\pm 15\%$ [skills/novel-script/README.en.md:26] | Reports exact deficit or overrun in seconds [skills/novel-script/scripts/novel-script.mjs:141-142] |
| `line-length` | Single dialogue line length $\le 35$ non-whitespace characters [skills/novel-script/README.en.md:27] | Flags offending line snippet and character count [skills/novel-script/scripts/novel-script.mjs:177-179] |
| `speaker` | `speaker` must be declared in scene's `characters` array or be exactly `"VO"` [skills/novel-script/README.en.md:28] | Rejects unassigned speakers |
| `hook-cliff` | `hook` and `cliff` string fields must be non-empty per episode [skills/novel-script/README.en.md:29] | Fails missing hooks or cliffhangers |
| `hook-open` | `hookBeat` `[scene, beat]` must exist and fall within `hookWindow` (default $\le 3$rd beat) [skills/novel-script/README.en.md:30] | Flags out-of-window hooks or missing claims [skills/novel-script/scripts/novel-script.mjs:150-164] |
| `has-action` | Every scene must contain at least one `action` beat (prevents radio-drama scripts) [skills/novel-script/README.en.md:31] | Reports scene ID lacking visual action |
| `action-prose` | Action beats must be purely narrative; quotation marks (`「」“”`) are strictly forbidden [skills/novel-script/README.en.md:32] | Rejects dialogue embedded in action descriptions [skills/novel-script/scripts/novel-script.mjs:174] |
| `beats-claimed` | Outline-pinned narrative beats (`beatsClaimed`) must be claimed (skipped only if explicitly unprovided) [skills/novel-script/README.en.md:33] | Flags unclaimed beats or explicitly announces skips |
| `refs-characters` | Scene cast members must exist in `outline.json` (skipped if outline omitted) [skills/novel-script/README.en.md:34] | Fails un-outlined character references |
| `refs-scenes` | Scenes must exist, lighting states must be registered in `art.json`, and props must exist [skills/novel-script/README.en.md:35] | Fails unregistered lighting states or missing props |

```mermaid
flowchart TD
  DOC["script.json"] --> G["gateReport(doc, ctx)"]
  OUT["outline.json"] -.->|ctx.outline| G
  ART["art.json"] -.->|ctx.art| G
  
  G --> G1["duration (±15%)"]
  G --> G2["line-length (≤35 chars)"]
  G --> G3["speaker (in cast or VO)"]
  G --> G4["hook-cliff (non-empty)"]
  G --> G5["hook-open (hookBeat ≤ 3rd beat)"]
  G --> G6["has-action (≥1 action/scene)"]
  G --> G7["action-prose (no quotes)"]
  G --> G8["beats-claimed (outline check)"]
  G --> G9["refs-characters (outline check)"]
  G --> G10["refs-scenes (art.json lighting/props)"]

  G1 --> RES{All Passed?}
  G2 --> RES
  G3 --> RES
  G4 --> RES
  G5 --> RES
  G6 --> RES
  G7 --> RES
  G8 --> RES
  G9 --> RES
  G10 --> RES

  RES -->|Yes| PASS["Report Render / Pipeline Success"]
  RES -->|No| FAIL["Validation Blocked with Detailed Diagnostics"]

  classDef gateBox fill:#f5f6f5,stroke:#8a3324,stroke-width:1px;
  class G1,G2,G3,G4,G5,G6,G7,G8,G9,G10 gateBox;
```
*Sources: [skills/novel-script/README.en.md:20-36], [skills/novel-script/scripts/novel-script.mjs:125-180]*

---

## CLI Commands & Self-Test Infrastructure

The executable script `scripts/novel-script.mjs` provides subcommands for orchestration [skills/novel-script/README.en.md:66-74]:

```bash
# Prefill episode skeletons deterministically from outline
node scripts/novel-script.mjs seed outline.json --eps 1-3 > script.json

# Run all 10 quality gates against upstream fixtures
node scripts/novel-script.mjs validate script.json --outline outline.json --art art.json

# Quick check of quality gates only
node scripts/novel-script.mjs checkup script.json

# Generate HTML review workbench report (with English UI and voice prompts)
node scripts/novel-script.mjs render script.json --html --lang en \
  --outline outline.json --art art.json --cast cast.json > script-report.html

# Generate Markdown screenplay
node scripts/novel-script.mjs render script.json --md --outline outline.json > script.md
```

### Self-Test Suite (`scripts/selftest.mjs`)
The zero-model self-test suite executes **154 assertions** covering the temporal calculation engine, statistics summarization, language localization, data export, and intentional gate-breaking cases [skills/novel-script/README.en.md:85-91, skills/novel-script/scripts/selftest.mjs:1-113]:
- **Duration Engine**: Validates punctuation inclusion (`lineChars`), whitespace trimming, speed overrides, and tolerance boundaries [skills/novel-script/scripts/selftest.mjs:43-67].
- **Gate Defeats**: Intentionally mutates fixtures (over-budgeting episodes, injecting oversized dialogue lines >35 chars, referencing illegal speakers `C99`, omitting `hookBeat`, positioning hooks at beat 14, removing action beats to simulate radio dramas, and embedding quotation marks in action prose) to prove every gate actively blocks [skills/novel-script/scripts/selftest.mjs:94-204].
- **Execution**: Run via Node 24 standard library with zero external dependencies [skills/novel-script/README.en.md:87-91]:
  ```bash
  node scripts/selftest.mjs
  ```

---

## Sources
- [skills/novel-script/README.en.md]()
- [skills/novel-script/README.md]()
- [skills/novel-script/SKILL.md]()
- [skills/novel-script/scripts/novel-script.mjs]()
- [skills/novel-script/scripts/selftest.mjs]()
- [skills/novel-script/references/schema.md]()
- [skills/novel-script/references/script-pass.md]()
- [skills/novel-script/references/report-style.md]()

---

# Page: novel-storyboard — Segments, Cuts & H3 Prompts

# novel-storyboard — Segments, Cuts & H3 Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/novel-storyboard/README.en.md
- skills/novel-storyboard/README.md
- skills/novel-storyboard/SKILL.md
- skills/novel-storyboard/scripts/novel-storyboard.mjs
- skills/novel-storyboard/scripts/selftest.mjs

</details>



This page provides a high-level overview of the `novel-storyboard` skill, which transforms the screenplay's beat flow into a detailed worklist for video generation models. It focuses on the core concepts of segments, cuts, frames, and H3 prompts, which are fundamental to producing AI short dramas. The skill emphasizes that since shots are generated, the cost of additional cuts is minimal, aligning with the ~3-second cut rhythm common in short-form content.

The `novel-storyboard` skill is the final stage in the pipeline, consuming outputs from `novel-script`, `novel-characters`, and `novel-art` to produce `storyboard.json`, a Markdown shot list, and a comprehensive HTML report. It introduces a three-level structure for video generation: segments, cuts, and frames, each with specific duration constraints and roles in the production process.

For detailed information on H3 prompt formatting, production packs, and frame conventions, refer to [H3 Prompt Format & Production Packs](#2.5.1). For an in-depth look at the quality gates and optional shot recipes, see [Storyboard Quality Gates & Shot Recipes](#2.5.2).

## Core Concepts: Segments, Cuts & Frames

The `novel-storyboard` skill defines a hierarchical structure for video generation, optimized for AI short dramas.

**Segments** are the largest unit, representing a single video generation call. Each segment has a maximum duration of 15 seconds and never crosses scene boundaries. This constraint is configurable via `params.maxSegmentSeconds` [skills/novel-storyboard/scripts/novel-storyboard.mjs:27-27]().

**Cuts** are intra-segment edits, typically lasting between 2 and 5 seconds. This "hard gate" duration (configurable via `params.minCutSeconds` and `params.maxCutSeconds` [skills/novel-storyboard/scripts/novel-storyboard.mjs:28-29]()) enforces the fast-paced rhythm of short dramas. Each cut claims specific script beats.

**Frames** are keyframes associated with each cut. The first frame of a segment (master frame) is pinned at 0.00 seconds, while subsequent sub-frames are pinned at their respective cut marks. These frames serve as asset compositions, guiding the generation process by referencing scene, character, and prop sheets.

The relationship between these elements is crucial for controlling the video output:

```mermaid
graph TD
    A[Segment] --> B{Cuts};
    B --> C[Frames];
    B --> D[H3 Prompt];
    A -- "≤ 15s, no scene crossing" --> B;
    B -- "2-5s each, claims script beats" --> C;
    C -- "Master frame @ 0.00s, sub-frames @ cut marks" --> D;
    D -- "Multi-picture alignment, [Shot k] cut times" --> A;
```
**Diagram: Segment, Cut, and Frame Relationship**

Sources: [skills/novel-storyboard/README.en.md:10-14](), [skills/novel-storyboard/scripts/novel-storyboard.mjs:26-29]()

## H3 Prompts and Alignment

Each segment is accompanied by a single H3 prompt, which is a multi-picture alignment instruction. This prompt is derived from the cut durations and audited verbatim by the validation process. It includes specific alignment lines (e.g., `Picture 2 aligns with the 3.00-second mark…`) and `[Shot k] At 00:0X.XXX` markers for each cut. The prompt structure follows the official H3 specification, with each shot on its own line and dialogue, lyrics, and on-screen text enclosed in `<d>` blocks.

The skill supports both English and Chinese prompts, controlled by the `promptLang` parameter. The alignment instruction is deterministically generated by the `h3AlignmentLine` function [skills/novel-storyboard/scripts/novel-storyboard.mjs:139-145]() and the cut times are formatted by `h3CutTime` [skills/novel-storyboard/scripts/novel-storyboard.mjs:128-132]().

For a detailed breakdown of the H3 prompt format, including MiniMax H3 alignment lines and `[Shot k]` markers, refer to [H3 Prompt Format & Production Packs](#2.5.1).

Sources: [skills/novel-storyboard/README.en.md:19-20](), [skills/novel-storyboard/scripts/novel-storyboard.mjs:89-114](), [skills/novel-storyboard/scripts/novel-storyboard.mjs:128-132](), [skills/novel-storyboard/scripts/novel-storyboard.mjs:139-145]()

## Commands and Workflow

The `novel-storyboard` skill provides several command-line interface (CLI) commands to manage the storyboarding process:

*   `seed`: Generates a preliminary storyboard from a `script.json`, expanding script beats into a worklist for cutting. This is done deterministically by `seedFromScript` [skills/novel-storyboard/scripts/novel-storyboard.mjs:400-400]().
*   `validate`: Checks the generated `storyboard.json` against 17 quality gates. This command is crucial for ensuring compliance with production rules. The core logic is in `validateStoryboard` [skills/novel-storyboard/scripts/novel-storyboard.mjs:400-400]().
*   `checkup`: Similar to `validate`, but may provide additional notes or warnings without necessarily blocking the process.
*   `render`: Generates an HTML report or Markdown shot list from the `storyboard.json`. The HTML report is generated by `renderHtml` [skills/novel-storyboard/scripts/novel-storyboard.mjs:1000-1000]() and Markdown by `renderMarkdown` [skills/novel-storyboard/scripts/novel-storyboard.mjs:1000-1000]().
*   `export`: Creates a production pack, organizing all necessary assets (frames, prompts) into segment-specific folders for direct use by video generation models. The `exportPack` function handles this [skills/novel-storyboard/scripts/novel-storyboard.mjs:1000-1000]().
*   `stats`: Analyzes the `.gates.jsonl` log to identify which quality gates are most frequently triggered, providing insights into common model failures or areas where prompt wording needs refinement. This uses `summarizeGateLog` [skills/novel-storyboard/scripts/novel-storyboard.mjs:400-400]().

The typical workflow involves seeding a storyboard, iteratively refining it, validating against quality gates, and finally rendering reports and exporting production packs.

```mermaid
graph TD
    A[script.json] --> B{seed command};
    B --> C[storyboard.json (draft)];
    C --> D{Manual Refinement / Model Generation};
    D --> E[storyboard.json (refined)];
    E --> F{validate command};
    F -- "Passes all gates" --> G{render command};
    F -- "Fails gates" --> D;
    G --> H[storyboard-report.html];
    G --> I[storyboard.md];
    E --> J{export command};
    J --> K[Production Pack (E01-01/ prompt.md, f1.png, etc.)];
    F --> L{stats command};
    L --> M[Gate Failure Analysis];
```
**Diagram: `novel-storyboard` Workflow**

Sources: [skills/novel-storyboard/README.en.md:58-60](), [skills/novel-storyboard/README.md:103-114](), [skills/novel-storyboard/SKILL.md:76-129](), [skills/novel-storyboard/scripts/novel-storyboard.mjs:400-400]()

## Quality Gates and Shot Recipes

The `novel-storyboard` skill implements 17 deterministic quality gates to ensure the generated storyboard meets strict production standards. These gates cover aspects like beat coverage, segment and cut durations, dialogue fitting, character limits, H3 prompt structure, and language consistency. Unlike model-graded checklists, these gates are enforced by code, with `selftest.mjs` [skills/novel-storyboard/scripts/selftest.mjs:1-739]() containing specific test cases to prove each gate's effectiveness.

An optional feature is the use of **shot recipes**, which are external technique cards that can be applied to individual cuts. These recipes can suggest camera moves or shot sizes, but their adherence is not strictly enforced by gates. Instead, deviations are noted in the report, allowing for creative flexibility while still providing guidance. The `loadRecipes` function [skills/novel-storyboard/scripts/novel-storyboard.mjs:400-400]() handles loading these.

For a comprehensive list and explanation of all 17 quality gates and how shot recipes are integrated, refer to [Storyboard Quality Gates & Shot Recipes](#2.5.2).

Sources: [skills/novel-storyboard/README.en.md:27-48](), [skills/novel-storyboard/README.en.md:51-52](), [skills/novel-storyboard/SKILL.md:96-107](), [skills/novel-storyboard/scripts/selftest.mjs:1-739]()

## Pipeline Integration

The `novel-storyboard` skill acts as the final consumer in the overall pipeline, bringing together outputs from previous stages to create a complete production asset.

```mermaid
graph TD
    A[novel-outline] --> A_json(outline.json);
    B[novel-characters] --> B_json(cast.json);
    C[novel-art] --> C_json(art.json);
    D[novel-script] --> D_json(script.json);

    D_json --> E[novel-storyboard];
    A_json --> E;
    B_json --> E;
    C_json --> E;

    E --> F_json(storyboard.json);
    E --> G[Production Pack];
```
**Diagram: `novel-storyboard` in the Pipeline**

The `seed` command consumes `script.json` to lay the groundwork. When generating frames, the skill utilizes character and art assets (`cast.json` and `art.json`) as reference images. The final `storyboard.json` and production packs are then ready for direct input into video generation models.

Sources: [skills/novel-storyboard/README.en.md:89-94](), [skills/novel-storyboard/SKILL.md:149-157]()

---

# Page: H3 Prompt Format & Production Packs

# H3 Prompt Format & Production Packs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- CLAUDE.md
- skills/novel-storyboard/assets/report.webp
- skills/novel-storyboard/references/frame.md
- skills/novel-storyboard/references/h3-prompt.md
- skills/novel-storyboard/references/report-style.md
- skills/novel-storyboard/references/schema.md
- skills/novel-storyboard/references/storyboard-pass.md

</details>



## Purpose and Scope

This page covers technical details for **H3 Prompt Format & Production Packs** within the `novel-storyboard` skill (`skills/novel-storyboard/`) [skills/novel-storyboard/references/schema.md](), [skills/novel-storyboard/references/h3-prompt.md](). It explains the MiniMax H3 multi-image alignment model interface, structuring video generation prompts with `[Shot k]` markers, the layout of production asset export packs (`manifest.json` and segment folder hierarchies such as `E01-01/`), and frame generation conventions (`frame.md`) [skills/novel-storyboard/references/schema.md:1-73](), [skills/novel-storyboard/references/h3-prompt.md:1-51](), [skills/novel-storyboard/references/frame.md:1-43]().

---

## 1. MiniMax H3 Alignment Line & Multi-Shot Structure

The MiniMax H3 video generation model (Image-to-Video / Multi-Image Alignment mode) expects prompts structured around sequential keyframes (`Picture 1`, `Picture 2`, etc.) [skills/novel-storyboard/references/schema.md:47-62](), [skills/novel-storyboard/references/h3-prompt.md:1-25](). 

### Data Flow from Cuts to H3 Prompts

```mermaid
graph TD
    subgraph "Natural Language & Code Space"
        SC[seedScenes Working Draft] -->|Storyboard Pass| SJSON[storyboard.json]
        SJSON -->|Validation Engine| VAL[validate command]
        SJSON -->|Export CLI| EX[exportPack manifest.json]
    end

    subgraph "H3 Prompt Assembly Space"
        SJSON -->|h3AlignmentLine Generator| H3P[h3Prompt String]
        VAL -->|Verbatim Checkup| ALGN[Alignment Line Match]
        VAL -->|Cut Accumulation| CUTS[Shot Timestamps At 00:0X.XXX]
        H3P -->|Written to| PMD[prompt.md in Segment Folder]
    end

    EX -->|Bundles Files| SEGF[E01-01 Segment Folders]
    PMD --> SEGF
    
    style SC fill:#f5f6f5,stroke:#8a3324,stroke-width:2px
    style SJSON fill:#f5f6f5,stroke:#8a3324,stroke-width:2px
    style VAL fill:#f5f6f5,stroke:#3d6b4f,stroke-width:2px
    style EX fill:#f5f6f5,stroke:#8a3324,stroke-width:2px
    style H3P fill:#f5f6f5,stroke:#8a3324,stroke-width:2px
```

Sources: [skills/novel-storyboard/references/schema.md](), [skills/novel-storyboard/references/h3-prompt.md]()

### Alignment Line Rules

1. **Multi-shot Segments**: The opening line explicitly links reference pictures to cumulative timestamps derived from cut durations [skills/novel-storyboard/references/schema.md:63-70](), [skills/novel-storyboard/references/h3-prompt.md:13-16]():
   ```text
   How the reference pictures align with the target video — Picture 1 (from Shot 1) aligns with the 0.00-second mark of the target video; Picture 2 (from Shot 2) aligns with the 3.00-second mark of the target video; ….
   ```
2. **Single-shot Segments**: Uses the fixed I2VA syntax format [skills/novel-storyboard/references/h3-prompt.md:15]()`:
   ```text
   For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced.
   ```
3. **Verbatim Checkup**: The validation engine checks that changing cut durations automatically invalidates the `h3AlignmentLine` if it drifts from the calculated cuts [skills/novel-storyboard/references/schema.md:65](), [skills/novel-storyboard/references/h3-prompt.md:28]().

---

## 2. `[Shot k]` Markers and Prompt Anatomy

Each segment's `h3Prompt` adheres to a rigid multi-section schema [skills/novel-storyboard/references/schema.md:47-62](), [skills/novel-storyboard/references/h3-prompt.md:11-25]():

```mermaid
graph TD
    H3[h3Prompt String] --> L1["Alignment Instruction"]
    H3 --> L2["integrated_multimodal_description"]
    H3 --> L3["overall_soundscape"]
    L3 -->|1-4 Sentences| L3Sub["Environmental & Action Sounds"]
    H3 --> L4["non_diegetic_music"]
    L4 -->|1-3 Sentences or N/A| L4Sub["Instrumentation & Tempo"]

    L2 --> S1["[Shot 1] Opening Frame Anchoring"]
    L2 --> S2["[Shot k] At 00:0X.XXX, Camera Cuts"]

    style H3 fill:#f5f6f5,stroke:#8a3324,stroke-width:2px
    style L2 fill:#f5f6f5,stroke:#8a3324,stroke-width:2px
    style S1 fill:#f5f6f5,stroke:#3d6b4f,stroke-width:2px
    style S2 fill:#f5f6f5,stroke:#3d6b4f,stroke-width:2px
```

Sources: [skills/novel-storyboard/references/schema.md](), [skills/novel-storyboard/references/h3-prompt.md]()

### Structural Requirements

- **Three Core Sections**: Must include `integrated_multimodal_description`, `overall_soundscape`, and `non_diegetic_music` in exact order [skills/novel-storyboard/references/schema.md:54-61](), [skills/novel-storyboard/references/h3-prompt.md:17-24]().
- **Shot Timestamp Calculation**: Every `[Shot k]` ($k \ge 2$) must start with `At 00:0X.XXX,` where `X.XXX` represents the cumulative sum of preceding cut durations [skills/novel-storyboard/references/schema.md:67](), [skills/novel-storyboard/references/h3-prompt.md:19]().
- **Dialogue Tagging (`<d>`)**: Spoken lines must appear verbatim inside `<d>[Chinese] Text</d>` tags [skills/novel-storyboard/references/schema.md:68](), [skills/novel-storyboard/references/h3-prompt.md:8-38]()`. Off-screen voiceovers use the exact phrase `says in an off-screen voiceover … while their lips remain completely closed` [skills/novel-storyboard/references/h3-prompt.md:39]().
- **Language Mode & Camera Terms**: Under English prompt mode (`promptLang: 'en'`), character names are prohibited outside of dialogue tags; camera movements must incorporate permitted H3 vocabulary terms (e.g., `push in`, `pan left`, `tracking shot`) [skills/novel-storyboard/references/schema.md:19](), [skills/novel-storyboard/references/h3-prompt.md:7-33]().

---

## 3. Export Packs (`manifest.json` and Segment Folders)

When exporting production assets, the storyboard skill generates a structured bundle of directories and manifest files [skills/novel-storyboard/references/schema.md:7-8](), [skills/novel-storyboard/references/frame.md:6-7]().

### Production Directory Layout

```mermaid
graph TD
    Root[Export Root Directory] --> Manifest[manifest.json]
    Root --> SegDir1[E01-01/]
    Root --> SegDir2[E01-02/]
    
    SegDir1 --> F1[f1.png - Main Keyframe at 0.00s]
    SegDir1 --> F2[f2.png - Sub-frame at Cut 2]
    SegDir1 --> F3[f3.png - Sub-frame at Cut 3]
    SegDir1 --> PMD[prompt.md - Full h3Prompt Content]

    style Root fill:#f5f6f5,stroke:#8a3324,stroke-width:2px
    style Manifest fill:#f5f6f5,stroke:#3d6b4f,stroke-width:2px
    style SegDir1 fill:#f5f6f5,stroke:#8a3324,stroke-width:2px
    style PMD fill:#f5f6f5,stroke:#c56a4e,stroke-width:2px
```

Sources: [skills/novel-storyboard/references/schema.md](), [skills/novel-storyboard/references/frame.md]()

### Manifest Specifications

The `manifest.json` artifact indexes all exported segment folders, referencing asset paths, cut timing breakdowns, and associated quality gate statuses. Each segment folder (`<段号>/`, e.g., `E01-01/`) bundles:
- `f1.png`: The primary master frame anchored at `0.00s` [skills/novel-storyboard/references/schema.md:7](), [skills/novel-storyboard/references/frame.md:6-7]().
- `f2.png`, `f3.png`, etc.: Sub-frames corresponding to sequential internal cut timestamps [skills/novel-storyboard/references/schema.md:7](), [skills/novel-storyboard/references/frame.md:6-7]().
- `prompt.md`: The compiled `h3Prompt` text file ready to be uploaded directly into the MiniMax H3 pipeline alongside the image frames [skills/novel-storyboard/references/schema.md:7](), [skills/novel-storyboard/references/frame.md:6-7]().

---

## 4. Frame Generation Conventions (`frame.md`)

Frame generation relies on native execution systems (such as codex `$imagegen`) without requiring external API keys [skills/novel-storyboard/references/frame.md:1-4]().

### Reference Mount Discipline (`-i` flags)

1. **Scene Reference Sheets**: Must reference `images/<场景名>-sheet.png` from `novel-art` to establish environmental lighting, materials, and weathering [skills/novel-storyboard/references/frame.md:13]().
2. **Character Sheets**: Must attach character sheets (`images/<角色名>-sheet.png`) for every recurring persona present in the frame [skills/novel-storyboard/references/frame.md:14]().
3. **Prop Assets**: Narrative props (`images/<道具名>-sheet.png`) appearing within the frame must be explicitly attached as reference images to prevent asset drift [skills/novel-storyboard/references/frame.md:15-17]().
4. **Positional State Tracking**: Prompts must explicitly describe the character's immediate spatial and physical status (e.g., `already boarded the boat`, `standing inside the cabin`) because image generation models prioritize reference images over abstract spatial text descriptions [skills/novel-storyboard/references/frame.md:18-20]().
5. **Clean Frame Suffix**: Prompts conclude with the mandatory enforcement string [skills/novel-storyboard/references/frame.md:30]():
   ```text
   No text, no watermark, no borders — a single clean full-bleed frame.
   ```

Sources: [skills/novel-storyboard/references/frame.md]()

---

## Sources

- [CLAUDE.md]()
- [.gitignore]()
- [skills/novel-storyboard/references/schema.md]()
- [skills/novel-storyboard/references/storyboard-pass.md]()
- [skills/novel-storyboard/assets/report.webp]()
- [skills/novel-storyboard/references/frame.md]()
- [skills/novel-storyboard/references/h3-prompt.md]()
- [skills/novel-storyboard/references/report-style.md]()

---

# Page: Storyboard Quality Gates & Shot Recipes

# Storyboard Quality Gates & Shot Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/superpowers/plans/2026-08-21-shot-recipes-repository-migration.md
- docs/superpowers/specs/2026-08-21-shot-recipes-repository-migration-design.md
- skills/novel-storyboard/SKILL.md
- skills/novel-storyboard/scripts/novel-storyboard.mjs
- skills/novel-storyboard/scripts/selftest.mjs

</details>



This page details the implementation of the 17 deterministic quality gates, the `.gates.jsonl` audit logging and statistics engine, and the optional `--shots` camera recipe and technique card integration within the `novel-storyboard` skill [skills/novel-storyboard/SKILL.md:1-145]().

Sources: [skills/novel-storyboard/SKILL.md:1-145]()

---

## 1. The 17 Deterministic Quality Gates (`gateReport`)

The `novel-storyboard` pipeline enforces structural, narrative, and formatting correctness via 17 programmatic quality gates implemented in `skills/novel-storyboard/scripts/novel-storyboard.mjs` [skills/novel-storyboard/SKILL.md:12-110](). Unlike prompt compliance checks that rely on probabilistic model behavior, these gates execute deterministic checks over the `storyboard.json` document and its upstream dependencies (`script.json`, `outline.json`, `cast.json`, `art.json`) [skills/novel-storyboard/scripts/novel-storyboard.mjs:1-196]().

Key deterministic gates include:
- **`coverage`**: Verifies that every script beat is claimed exactly once by a storyboard cut, maintaining strict sequential order without gaps or overlapping ranges [skills/novel-storyboard/scripts/selftest.mjs:128-155]().
- **`segment-cap`**: Ensures that total segment duration ($0 < t \le 15$ seconds) does not exceed the video model's single-generation limit [skills/novel-storyboard/SKILL.md:51]().
- **`cut-length`**: Enforces that individual cuts fall within the 2 to 5-second attention rhythm window (`params.minCutSeconds` and `params.maxCutSeconds`) [skills/novel-storyboard/scripts/novel-storyboard.mjs:26-32]().
- **`dialogue-fit`**: Validates that assigned dialogue fits within the duration of the claiming cuts [skills/novel-storyboard/SKILL.md:51]().
- **`shot-recipe` (Optional)**: Activated only when `--shots <cards-dir>` is supplied; validates card IDs, mandatory phrases (`must_phrases`), and minimum cut constraints [skills/novel-storyboard/SKILL.md:107]().

```mermaid
graph TD
    sub5[""Natural Language Space (Rule Definition)""] --> sub6[""Code Entity Space (Validation Engine)""]
    
    sub6 --> A["gateReport(doc, ctx)"]
    A --> B["coverage()"]
    A --> C["segment-cap()"]
    A --> D["cut-length()"]
    A --> E["dialogue-fit()"]
    A --> F["recipeDrift()"]
    
    B --> G[".gates.jsonl"]
    C --> G
    D --> G
    E --> G
    F --> G
    
    G --> H["computeStats()"]
    
    style A fill:#none
    style G fill:#none
    style H fill:#none
```

Sources: [skills/novel-storyboard/SKILL.md:103-107](), [skills/novel-storyboard/scripts/novel-storyboard.mjs:1-196](), [skills/novel-storyboard/scripts/selftest.mjs:128-184]()

---

## 2. Gate Logging and Statistics (`.gates.jsonl` and `stats`)

Every invocation of `validate` or `checkup` appends the evaluation outcome of all 17 gates to a local audit log file named `.gates.jsonl` using node standard library file operations (`appendFileSync`) [skills/novel-storyboard/SKILL.md:168-179]().

### Audit Logging Mechanism
Each entry in `.gates.jsonl` records timestamped JSON objects representing the status, gate identifier, and failure details across validation runs [skills/novel-storyboard/SKILL.md:168-179](). To analyze this audit trail, the `stats` command invokes `computeStats()` to aggregate metrics across runs [skills/novel-storyboard/scripts/selftest.mjs:18-39]():

```bash
node skills/novel-storyboard/scripts/novel-storyboard.mjs stats
```

This diagnostic report answers three core operational questions:
1. **Most frequent failing gate**: Highlights which rule models violate most frequently, signaling prompt or instruction tuning needs [skills/novel-storyboard/SKILL.md:176]().
2. **Dormant gates**: Identifies zero-failure rules (potential dead code or fully internalized constraints) [skills/novel-storyboard/SKILL.md:176]().
3. **Failure detail distribution**: Surfaces edge cases not yet covered by explicit code checks [skills/novel-storyboard/SKILL.md:176]().

```mermaid
graph TD
    sub7[""CLI Execution Flow""] --> sub8[""Code Entity Space""]
    
    sub8 --> I["validateStoryboard()"]
    I --> J["gateReport()"]
    J --> K["appendFileSync()"]
    K --> L[".gates.jsonl"]
    L --> M["computeStats()"]
    M --> N["Terminal Stats Summary"]
    
    style I fill:#none
    style K fill:#none
    style M fill:#none
```

Sources: [skills/novel-storyboard/SKILL.md:168-179](), [skills/novel-storyboard/scripts/selftest.mjs:18-39]()

---

## 3. Optional Camera Recipe & Technique Card Library (`--shots`)

To provide advanced cinematic guidance without creating hard dependencies on external repositories, `novel-storyboard` supports an optional `--shots <cards-dir>` parameter [skills/novel-storyboard/SKILL.md:70](). 

### Card Library Contract
When a directory containing Markdown technique cards (such as those migrated to `shuohao-video-skills`) is provided, the validation pipeline unlocks the 17th quality gate (`shot-recipe`) [skills/novel-storyboard/SKILL.md:107](). 

The recipe validation engine executes three specific checks against individual cuts (`cut.recipe`):
1. **ID Existence**: Verifies that the referenced recipe ID exists within the loaded card library [skills/novel-storyboard/SKILL.md:107]().
2. **Mandatory Phrase Matching**: Confirms that all `must_phrases` defined in the recipe card appear within the cut's `frame` description (case-insensitive string inclusion) [skills/novel-storyboard/SKILL.md:107]().
3. **Minimum Cut Constraints**: Checks that if a card specifies a minimum cut threshold (`cuts` lower bound $\ge 2$), consecutive cuts sharing the same recipe ID satisfy the minimum count requirement [skills/novel-storyboard/SKILL.md:107]().

If `--shots` is omitted, the skill skips the 17th gate explicitly without failing, maintaining complete self-contained execution [skills/novel-storyboard/SKILL.md:70]().

Sources: [skills/novel-storyboard/SKILL.md:70-107](), [docs/superpowers/plans/2026-08-21-shot-recipes-repository-migration.md:1-45]()

---

# Page: Reporting & Validation Infrastructure

# Reporting & Validation Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- scripts/report-selftest.mjs
- scripts/report.mjs

</details>



This parent page covers the cross-cutting machinery of the `shuohao-skills` pipeline: the single-page report assembler (`scripts/report.mjs`), the deterministic quality gate systems, and the zero-model self-test frameworks [CHANGELOG.md:3-44](). This infrastructure ensures that all five production skills operate with verifiable consistency, clear auditing trails, and cohesive visual presentations without relying on heavy runtimes or LLM model calls for validation.

```mermaid
graph TD
    sub5[""NaturalLanguageSpace""]
    sub6[""CodeEntitySpace""]

    sub5_1[""ReportAssembler""] --> sub6_1[""scripts/report.mjs""]
    sub5_2[""MultiPaneLayout""] --> sub6_2[""PANES [scripts/report.mjs:47-103]()""]
    sub5_3[""DOMIsolationProxy""] --> sub6_3[""scopeJs [scripts/report.mjs]()""]
    sub5_4[""CSSScoping""] --> sub6_4[""scopeCss [scripts/report.mjs:151-205]()""]

    sub6_1 --> sub6_2
    sub6_1 --> sub6_3
    sub6_1 --> sub6_4

    style sub5 fill:none,stroke:none
    style sub6 fill:none,stroke:none
```
Sources: [CHANGELOG.md:3-44](), [scripts/report.mjs:47-205]()

---

## 3.1 Report Assembler (`scripts/report.mjs`)

The report assembler is a standalone Node.js utility that combines individual HTML reports from the five pipeline stages into a single unified page with a sidebar navigation system [CHANGELOG.md:5-15](). Crucially, `scripts/report.mjs` is an **assembler, not a sixth skill**: it does not import any skill code, but instead invokes individual `render --html` routines and post-processes their outputs [CHANGELOG.md:11-14]().

To prevent conflicts when merging independent HTML files, the assembler handles three primary challenges:
1. **Style Scoping**: Prevents CSS class collisions across the 57 shared class names by injecting unique prefix scopes into every CSS rule [CHANGELOG.md:18-21](), implemented via `scopeCss` [scripts/report.mjs:151-205]().
2. **Script Isolation**: Wraps global DOM queries (`document.querySelector`) inside a Proxy-based scope isolation layer (`scopeJs`), ensuring interactive elements and export buttons operate correctly within their respective panels [CHANGELOG.md:22-25]().
3. **Asset Rebasing**: Recalculates relative image paths (`images/`, `E01-01/`) to match the final output file location [CHANGELOG.md:26-27](), handled via `rebaseAssets` [scripts/report-selftest.mjs:132-154]().

For detailed CLI flags, DOM proxy script isolation mechanics, and test assertions, see [Report Assembler (scripts/report.mjs)](#3.1).

Sources: [CHANGELOG.md:3-44](), [scripts/report.mjs:1-205](), [scripts/report-selftest.mjs:1-166]()

---

## 3.2 Quality Gates & Deterministic Validation

Quality gates enforce structural and narrative constraints programmatically rather than relying on model compliance [CHANGELOG.md:192-208](). Each skill defines a deterministic rule set (ranging from 10 to 17 gates) that inspects generated JSON artifacts for semantic soundness, field completeness, and schema integrity.

Validation results and failure details are automatically logged to local `.gates.jsonl` files during `validate` and `checkup` operations, enabling historical trend tracking and rule-tuning through the `stats` subcommand [CHANGELOG.md:192-208]().

```mermaid
graph TD
    sub3[""NaturalLanguageSpace""]
    sub4[""CodeEntitySpace""]

    sub3_1[""QualityGateRunner""] --> sub4_1[""validate / checkup Commands""]
    sub3_2[""GateLogging""] --> sub4_2["".gates.jsonl [CHANGELOG.md:192-208]()""]
    sub3_3[""GateStatistics""] --> sub4_3[""summarizeGateLog [CHANGELOG.md:205-205]()""]
    sub3_4[""SelfTestSuites""] --> sub4_4[""*-selftest.mjs [scripts/report-selftest.mjs:1-16]()""]

    sub4_1 --> sub4_2
    sub4_2 --> sub4_3

    style sub3 fill:none,stroke:none
    style sub4 fill:none,stroke:none
```
Sources: [CHANGELOG.md:192-208](), [scripts/report-selftest.mjs:1-16]()

For information on gate counts per skill, logging structures, and validation philosophies, see [Quality Gates & Deterministic Validation](#3.2).

Sources: [CHANGELOG.md:192-208]()

---

## 3.3 Self-Tests & HTML Report Styling

To maintain absolute reliability without network calls or LLM overhead, every skill features a dedicated zero-model test suite (`selftest.mjs`) [CHANGELOG.md:44](). These tests execute entirely in memory using pure string and object assertions [scripts/report-selftest.mjs:1-4].

Shared styling conventions across HTML reports are governed by documentation standards (`report-style.md`), enforcing consistent typography, responsive CSS grid layouts, and multilingual support (i18n) across all generated assets [CHANGELOG.md:42]().

For execution instructions, test structure breakdowns, and layout conventions, see [Self-Tests & HTML Report Styling](#3.3).

Sources: [CHANGELOG.md:3-44](), [scripts/report-selftest.mjs:1-21]()

---

# Page: Report Assembler (scripts/report.mjs)

# Report Assembler (scripts/report.mjs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.en.md
- README.md
- scripts/report-selftest.mjs
- scripts/report.mjs

</details>



The Report Assembler (`scripts/report.mjs`) is a cross-cutting machinery component responsible for consolidating individual HTML reports from all five pipeline skills (`novel-outline`, `novel-characters`, `novel-art`, `novel-script`, and `novel-storyboard`) into a single, unified, single-page application with a left-hand navigation interface. 

It acts strictly as an **assembler, not a separate skill**. It imports no internal skill code; instead, it shells out to each skill's respective `render --html` command, gathers the generated output, and performs post-processing to stitch the distinct documents together safely without altering the standalone behavior of individual skills [README.md:44-45] [, scripts/report.mjs:3-11].

---

## 1. Architecture & Core Responsibilities

When aggregating five independent, self-contained HTML reports into a single DOM tree, three critical conflict domains arise: **Style Bleed**, **Script Bleed**, and **Asset Path Drift** [README.md:46-52] [, scripts/report.mjs:12-21]. The assembler isolates these components programmatically via string and structure transformation routines.

```mermaid
graph TD
    subgraph "Natural Language / CLI Space"
    CLI["CLI: node scripts/report.mjs --from <demo>"] --> Disc["Auto-Discover JSON Artifacts"]
    end

    subgraph "Code Entity Space: scripts/report.mjs"
        Disc --> Shell["ExecuteEachSkillRender()"]
        Shell --> RawHTML["Raw HTML Strings"]
        RawHTML --> SplitDoc["splitDoc(html)"]
        
        SplitDoc -->|Styles| ScopeCSS["scopeCss(css, scope)"]
        SplitDoc -->|HTML Body| ScopeHTML["scopeHtml(body, prefix)"]
        SplitDoc -->|Assets| RebaseAssets["rebaseAssets(body, fromDir, outDir)"]
        SplitDoc -->|Scripts| ScopeJS["scopeJs(js, paneId, prefix)"]
        
        ScopeCSS --> AssemblePane["makePane(...)"]
        ScopeHTML --> AssemblePane
        RebaseAssets --> AssemblePane
        ScopeJS --> AssemblePane
        
        AssemblePane --> RenderShell["renderShell(panes)"]
    end

    RenderShell --> FinalHTML["Single-Page report.html"]

    style CLI fill:#f9f,stroke:#333,stroke-width:2px
    style renderShell fill:#bbf,stroke:#333,stroke-width:2px
    style FinalHTML fill:#bfb,stroke:#333,stroke-width:2px
```
*Sources: [scripts/report.mjs:3-135](), [README.md:35-46]()*

---

## 2. Pane Definition & Pipeline Sequencing

The assembler recognizes the pipeline stages via the `PANES` constant array, which mandates the order of presentation from adaptation structure down to storyboard generation [scripts/report.mjs:38-103]. 

| ID | Skill Name | CLI Flag | Default Folder | Dependencies (`needs`) | Description |
|---|---|---|---|---|---|
| `outline` | `novel-outline` | `--outline` | `outline` | `[]` | Adaptation structure and episodes [scripts/report.mjs:47-58] |
| `characters` | `novel-characters` | `--cast` | `characters` | `[]` | Profiles and character design sheets [scripts/report.mjs:59-69] |
| `art` | `novel-art` | `--art` | `art` | `['--cast']` | Scenes and props asset bibles [scripts/report.mjs:70-81] |
| `script` | `novel-script` | `--script` | `script` | `['--outline', '--art', '--cast']` | Screenplay, beat flow, and line books [scripts/report.mjs:82-91] |
| `storyboard` | `novel-storyboard` | `--storyboard` | `storyboard` | `['--script', '--outline', '--art', '--cast']` | Segments, cuts, and keyframe prompts [scripts/report.mjs:92-103] |

Sources: [scripts/report.mjs:47-103](), [README.md:17-26]()

---

## 3. DOM & Document Parsing (`splitDoc`)

To manipulate document sections without pulling in external DOM parsing libraries, `splitDoc(html)` parses incoming HTML strings via regular expressions [scripts/report.mjs:110-135].

```mermaid
graph TD
    Doc["Incoming HTML Document"] --> Split["splitDoc(html)"]
    Split --> ExtractStyles["Extract <style> blocks"]
    Split --> ExtractTitle["Extract <title> string"]
    Split --> ExtractBody["Extract <body> content"]
    Split --> ExtractScripts["Filter & Extract Inline JS"]
    
    ExtractScripts --> CheckType["isJs(attrs) checks type/src"]
    CheckType -->|JSON Data Block| LeaveInBody["Leave <script type='application/json'> in Body"]
    CheckType -->|Executable JS| MoveToScripts["Extract Script Content"]

    style Split fill:#f9f,stroke:#333,stroke-width:2px
    style LeaveInBody fill:#bbf,stroke:#333,stroke-width:2px
```
*Sources: [scripts/report.mjs:110-135](), [scripts/report-selftest.mjs:38-67]()*

### Implementation Details
- **JSON Data Separation**: Reports embed source JSON via `<script type="application/json" id="...-data">` blocks for export buttons. `isJs()` ensures these data structures are left inside the body text and are not treated as executable JavaScript [scripts/report.mjs:118-125].
- **Title & Styles**: Extracts all `<style>` elements and combines them, alongside pulling document `<title>` strings [scripts/report.mjs:116-133].

Sources: [scripts/report.mjs:110-135](), [scripts/report-selftest.mjs:38-67]()

---

## 4. Scoping Mechanisms

### Style Scoping (`scopeCss`)
The five reports share 57 class names, with 13 overlapping names carrying entirely different definitions (e.g., `.copy`, `.kpis`, `.badge`, `.chip`) [README.md:48-49] [, scripts/report.mjs:12-15]. `scopeCss(css, scope)` prepends a unique selector prefix (such as `#pane-characters`) to all rules [scripts/report.mjs:151-205]:
- **Page-level selectors** (`:root`, `html`, `body`) are replaced by the target scope selector itself to maintain CSS custom property inheritance [scripts/report.mjs:192-194].
- **At-rules** such as `@keyframes` are preserved verbatim to prevent animation corruption, while `@media` rules are recursively processed internally [scripts/report.mjs:179-183].
- **Comments** are stripped beforehand to avoid multi-line comment bugs affecting selector grouping [scripts/report.mjs:153-155].

### HTML Scoping (`scopeHtml`)
To avoid conflicting document identifiers across merged reports (e.g., `#ep-1`, `#sec-gates`), `scopeHtml(html, prefix)` injects a prefix into `id`, `href="#..."`, and `data-pane="..."` attributes [scripts/report-selftest.mjs:116-125].

### Script Isolation (`scopeJs`)
Because individual scripts execute global queries like `document.querySelector('.expo')`, combining them without isolation causes them to target only the first matching element [README.md:45] [, scripts/report.mjs:17-19]. `scopeJs(js, paneId, prefix)` wraps each report's script inside an IIFE (Immediately Invoked Function Expression) equipped with a `Proxy` object intercepting `document` calls [scripts/report.mjs:]() [, scripts/report-selftest.mjs:157-166]:
- Limits queries and lookups strictly to the target panel root (`__root`).
- Fails gracefully if the pane container is absent from the DOM [scripts/report-selftest.mjs:169-173].

Sources: [scripts/report.mjs:151-205](), [scripts/report-selftest.mjs:70-173]()

---

## 5. Asset Path Rebasing (`rebaseAssets`)

Because reports reference images relative to their respective directories (e.g., `images/a.png`, `E01-01/f1.png`), merging them requires adjusting asset paths relative to the final output file's location [README.md:46] [, scripts/report.mjs:20-21].

`rebaseAssets(html, fromDir, outDir)` scans:
- Standard `src="..."` attributes.
- CSS `url(...)` declarations embedded in inline styles (crucial for character report thumbnails) [scripts/report-selftest.mjs:139-143].
- Custom attributes (`data-src`, `data-img`) used by dynamic storyboard viewers [scripts/report-selftest.mjs:151-153].
- Leaves absolute URLs, `data:` URIs, and root-relative paths untouched [scripts/report-selftest.mjs:145-148].

Sources: [scripts/report.mjs:](), [scripts/report-selftest.mjs:132-154]()

---

## 6. Self-Testing Suite (`scripts/report-selftest.mjs`)

The Report Assembler includes a zero-model self-test suite (`scripts/report-selftest.mjs`) containing **92 strict assertions** that run without a browser environment [README.md:56] [, scripts/report-selftest.mjs:1-5]:

```mermaid
graph TD
    TestRunner["node scripts/report-selftest.mjs"] --> AssertPanes["Validate PANES Array & Dependencies"]
    TestRunner --> AssertSplit["Validate splitDoc() Data Preservation"]
    TestRunner --> AssertCSS["Validate scopeCss() Transformations"]
    TestRunner --> AssertHTML["Validate scopeHtml() Id Prefixes"]
    TestRunner --> AssertAssets["Validate rebaseAssets() URI Adjustments"]
    TestRunner --> AssertJS["Validate scopeJs() Proxy & IIFE Compilation"]
    
    AssertPanes --> Success["Pass All Assertions (Zero-Model)"]
    AssertSplit --> Success
    AssertCSS --> Success
    AssertHTML --> Success
    AssertAssets --> Success
    AssertJS --> Success

    style TestRunner fill:#f9f,stroke:#333,stroke-width:2px
    style Success fill:#bfb,stroke:#333,stroke-width:2px
```
*Sources: [scripts/report-selftest.mjs:1-173]()*

Sources: [scripts/report-selftest.mjs:1-173](), [README.md:56-57]()

---

## Sources
- `README.md` [README.md:35-57]()
- `README.en.md` [README.en.md:30-52]()
- `scripts/report.mjs` [scripts/report.mjs:1-205]()
- `scripts/report-selftest.mjs` [scripts/report-selftest.mjs:1-173]()

---

# Page: Quality Gates & Deterministic Validation

# Quality Gates & Deterministic Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- skills/novel-art/README.en.md
- skills/novel-outline/README.en.md

</details>



This page details the technical architecture of quality gates across the `shuohao-skills` pipeline, contrasting deterministic code-checked validation against unreliable model compliance checklists, and explaining the mechanics of `validate`, `checkup`, and `.gates.jsonl` logging.

---

## 1. Philosophy: Code-Checked Gates vs. Model Compliance

In production pipelines involving LLMs, relying on prompts or system instructions asking a model to "verify its own output against a checklist" is fundamentally ineffective [skills/novel-outline/README.en.md:19-21] [skills/novel-art/README.en.md:17-19]. Models fail to self-grade reliably under context fatigue. 

The `shuohao-skills` architecture replaces prompt-based self-auditing with deterministic code-checked gates implemented in the validation scripts of each skill. These validators parse the structural JSON artifacts (`outline.json`, `cast.json`, `art.json`, `script.json`, `storyboard.json`) and run explicit boolean assertions, regular expressions, and constraint calculations. 

Sources: [skills/novel-outline/README.en.md:19-21](), [skills/novel-art/README.en.md:17-19]()

---

## 2. Gate Counts and Distribution Across Pipeline Skills

Each pipeline skill enforces a strict set of deterministic quality gates tailored to its production domain. The counts and architectural focuses are structured as follows:

| Skill | Gate Count | Primary Focus & Constraints |
| :--- | :--- | :--- |
| `novel-outline` | 14 Gates | Tiered cast caps, narrative-prop caps, episode-scaled primary scene limits, beat rhythm, and reference integrity [skills/novel-outline/README.en.md:19-21] |
| `novel-art` | 11 Gates | Consistency anchors (3–5), lighting states, negative prompt constraints, variant completeness, prop scales, and white backgrounds [skills/novel-art/README.en.md:17-20] |
| `novel-storyboard` | 17 Gates | Segment and cut duration limits, frame layout rules, shot recipe compliance, and audio alignment [CHANGELOG.md:190-210] |

Sources: [skills/novel-outline/README.en.md:19-21](), [skills/novel-art/README.en.md:17-20](), [CHANGELOG.md:190-210]()

---

## 3. Execution Mechanics: `validate` vs. `checkup`

The codebase separates strict gating (`validate`) from diagnostic inspection (`checkup`). 

```
+-----------------------------------------------------------------+
| Natural Language Space: Model Generation / Prompt Authoring     |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
| Code Entity Space: JSON Artifacts (outline.json, art.json, etc.)|
+-----------------------------------------------------------------+
                                 |
        +------------------------+------------------------+
        |                                                 |
        v                                                 v
+-------------------------------+       +-------------------------------+
| function validateJsonData()   |       | function checkupArtifacts()   |
| - Evaluates all code gates    |       | - Diagnoses failure patterns  |
| - Exits non-zero on failure   |       | - Bypasses blocking behavior  |
| - Appends to .gates.jsonl     |       | - Renders reports with errors |
+-------------------------------+       +-------------------------------+
```

### Validation Mode (`validate`)
* Designed for CI/CD and strict stage-gating.
* Evaluates structural and semantic invariants (e.g., checking that all IDs referenced in episodes exist in character or scene dictionaries).
* Returns non-zero exit codes upon gate failures to halt downstream generation.

### Checkup Mode (`checkup`)
* Designed for human diagnosis of existing artifacts.
* Runs the identical validator logic but suppresses blocking behavior, allowing incomplete or non-compliant artifacts to be inspected or rendered into HTML reports anyway [skills/novel-outline/README.en.md:55-62].

Sources: [skills/novel-outline/README.en.md:55-62]()

---

## 4. Gate Logging and Continuous Feedback (`.gates.jsonl`)

To capture and analyze model compliance patterns over time, validation runs append execution data into a local `.gates.jsonl` ledger [CHANGELOG.md:190-210].

```
+-----------------------------------------------------------------+
| Code Entity Space: Execution Runtime                            |
+-----------------------------------------------------------------+
                                 |
       +-------------------------+-------------------------+
       |                                                   |
       v                                                   v
+---------------------------------+       +---------------------------------+
| function gateLogEntries()       | ----> | file .gates.jsonl               |
| - Captures run timestamp        |       | - Appends run metrics           |
| - Records gate id & detail      |       | - Ignored via .gitignore        |
+---------------------------------+       +---------------------------------+
                                                           |
                                                           v
                                          +---------------------------------+
                                          | function summarizeGateLog()     |
                                          | - Executed via `stats` command  |
                                          | - Identifies most frequent bugs |
                                          +---------------------------------+
```

### Architecture of `.gates.jsonl`
* **Pure Function Design**: `gateLogEntries` and `summarizeGateLog` operate as pure functions decoupled from direct file-system side effects, ensuring testability without disk pollution [CHANGELOG.md:190-210].
* **Stat Analysis**: The `stats` subcommand processes `.gates.jsonl` to answer key compliance questions: which rules models violate most frequently, which gates never fail (dead gates), and what detailed failure strings recur across iterations [CHANGELOG.md:190-210].
* **Resilience**: File write operations fail silently if permissions or environments restrict disk output, preventing logging mechanics from blocking the core production pipeline [CHANGELOG.md:190-210].

Sources: [CHANGELOG.md:190-210]()

---

# Page: Self-Tests & HTML Report Styling

# Self-Tests & HTML Report Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/novel-art/references/prop-pass.md
- skills/novel-art/references/report-style.md
- skills/novel-art/references/scene-pass.md
- skills/novel-characters/references/report-style.md
- skills/novel-characters/scripts/selftest.mjs
- skills/novel-script/references/schema.md
- skills/novel-script/scripts/novel-script.mjs
- skills/novel-script/scripts/selftest.mjs

</details>



## Purpose and Scope
This section covers the zero-model testing infrastructure (`selftest.mjs`) present in each skill, designed to validate deterministic pipeline logic without consuming API tokens or incurring latency [skills/novel-characters/scripts/selftest.mjs:1-5](). It also documents the shared reporting conventions, typography rules, color palettes, and internationalization (i18n) patterns defined in `report-style.md` across the production skills [skills/novel-characters/references/report-style.md:1-15]().

Sources:
- `skills/novel-characters/scripts/selftest.mjs:1-5`
- `skills/novel-characters/references/report-style.md:1-15`

---

## 1. Zero-Model Self-Test Architecture (`selftest.mjs`)

Every skill maintains an independent test suite located at `scripts/selftest.mjs` that runs entirely using Node.js built-in testing modules (`node:assert/strict`) [skills/novel-characters/scripts/selftest.mjs:1-6](). These suites target edge cases, boundary conditions, and deterministic computations such as text chunking, roster merging, duration estimation, and quality gate assertions.

### Character Skill Selftest Mechanics
The character skill test suite (`skills/novel-characters/scripts/selftest.mjs`) validates chunking behavior, Roster candidate resolution, alias absorption, and data persistence:
- **`chunkText`**: Validates text partitioning against `CHUNK_SIZE` and `MAX_CHUNKS`, ensuring overlapping window boundaries and complete coverage of source texts [skills/novel-characters/scripts/selftest.mjs:56-75]().
- **`mergeRoster` & `mergeCandidates`**: Tests case-insensitive name matching, alias accumulation, quote deduplication, and ranking rules based on appearance counts [skills/novel-characters/scripts/selftest.mjs:76-117]().
- **`applyMerges`**: Validates structural mutations, error throwing on missing targets, and immutability preservation when validation fails [skills/novel-characters/scripts/selftest.mjs:118-205]().

### Script Skill Selftest Mechanics
The script skill test suite (`skills/novel-script/scripts/selftest.mjs`) validates duration metrics, word counts, and individual quality gates:
- **`lineChars` & `sceneSeconds`**: Tests punctuation inclusion as timing pauses, dialogue character rate divisions via `params.charsPerSecond`, and action beat parsing [skills/novel-script/scripts/selftest.mjs:43-67]().
- **`computeStats`**: Computes macro totals, per-episode timelines within tolerance bands, and character line distributions [skills/novel-script/scripts/selftest.mjs:68-87]().
- **`gateReport`**: Runs fault-injection tests against all 10 quality gates, verifying that over-length scripts, missing hook beats, or prose containing dialogue quotes are correctly rejected [skills/novel-script/scripts/selftest.mjs:88-204]().

```mermaid
graph TD
    sub5[""Natural Language Space (Edge Cases)""]
    sub6[""Code Entity Space (Deterministic Functions)""]

    NL1[""Empty or pure whitespace texts""] -->|Passed to| FN1["chunkText() [skills/novel-characters/scripts/selftest.mjs:58]"]
    NL2[""Cross-chunk character aliases""] -->|Passed to| FN2["mergeRoster() [skills/novel-characters/scripts/selftest.mjs:79]"]
    NL3[""Script dialogue duration limits""] -->|Passed to| FN3["sceneSeconds() [skills/novel-script/scripts/selftest.mjs:57]"]
    NL4[""Hook placement & window validation""] -->|Passed to| FN4["gateReport() [skills/novel-script/scripts/selftest.mjs:152]"]

    FN1 --> Assert1[""assert.equal(length, 0)""]
    FN2 --> Assert2[""assert.equal(merged.length, 2)""]
    FN3 --> Assert3[""assert.equal(sec.dialogue, 2)""]
    FN4 --> Assert4[""assert.ok(!g.ok)""]

    sub5 -.-> sub6
```
*Figure 1: Bridging Natural Language test scenarios to deterministic assertion functions in `selftest.mjs`.*

Sources:
- `skills/novel-characters/scripts/selftest.mjs:1-205`
- `skills/novel-script/scripts/selftest.mjs:1-204`

---

##  2. HTML Report Styling & Design Conventions (`report-style.md`)

HTML reports generated via `renderHtml()` function calls follow strict design rules to function as production asset workbooks rather than generic marketing pages [skills/novel-characters/references/report-style.md:7-11]().

### The Four Unbreakable Rules
1. **Double Font Domain**: System typefaces are split strictly by semantic function [skills/novel-characters/references/report-style.md:45-58]():
   - **Songti (`--serif`)**: Narrative text (book titles, character names, loglines, story summaries, source quotes, node labels).
   - **Heiti (`--sans`)**: Analytical text (image prompt bodies, field labels, UI chrome, edge relations).
   - **Monospace (`--mono`)**: Machine inputs (English prompts, indices, version codes).
2. **Screen vs. Print Adaptation**: Screen view collapses details inside `<details>` elements and truncates summaries to three lines, whereas `@media print` forces all sections, prompts, and graphs to expand for physical review [skills/novel-characters/references/report-style.md:61-68]().
3. **Inferred Marking Highlighting**: Automatically parses `(推断)` and `(inferred)` tokens into `<span class="inf">` elements styled with a light rust-red background [skills/novel-characters/references/report-style.md:69-74]().
4. **Self-Containment**: Reports contain zero external dependencies (no CDN scripts, no remote fonts, no remote images) [skills/novel-characters/references/report-style.md:75-77]().

```mermaid
graph TD
    sub7[""Natural Language Space (Design Requirements)""]
    sub8[""Code Entity Space (DOM & CSS Implementation)""]

    Req1[""Narrative vs Analytical Font Split""] -->|Implemented by| Code1["--serif / --sans CSS Variables [skills/novel-characters/references/report-style.md:49]"]
    Req2[""Screen Collapsed / Print Expanded""] -->|Implemented by| Code2["@media print block rules [skills/novel-characters/references/report-style.md:64]"]
    Req3[""Inferred Token Highlighting""] -->|Implemented by| Code3["marked() regex parser to span.inf [skills/novel-characters/references/report-style.md:70]"]
    Req4[""Zero External Dependencies""] -->|Implemented by| Code4["Inline SVG & Blob downloads [skills/novel-characters/references/report-style.md:76]"]

    sub7 -.-> sub8
```
*Figure 2: Mapping report design requirements to underlying CSS and rendering functions in `report-style.md`.*

### Palette and CSS Custom Properties
The visual identity relies on cold grey paper tones (`--paper`) paired with rust-red seals (`--seal`), avoiding dark modes to ensure image asset color accuracy [skills/novel-characters/references/report-style.md:83-93]().

| Token | Hex Value | Semantic Purpose |
| --- | --- | --- |
| `--paper` | `#eceded` | Cold grey backing sheet |
| `--panel` | `#f5f6f5` | Prompt blocks, cards, graph canvases |
| `--side` | `#e4e6e3` | Sidebar container |
| `--ink` | `#191d21` | Dark blue-black text ink |
| `--seal` | `#8a3324` | Rust red accent / active state |
| `--seal-soft` | `#8a332412` | Inferred background tint |

Sources:
- `skills/novel-characters/references/report-style.md:1-133`
- `skills/novel-art/references/report-style.md:1-38`

---

## 3. Internationalization (i18n) & Localization Architecture

UI strings are centralized within the underlying script engines (e.g., `STRINGS` in `novel-characters.mjs`), supporting built-in localizations (`zh`, `en`, `ja`) [skills/novel-characters/references/report-style.md:13-17]().

### Runtimes and Fallbacks
- **Dictionary Merging**: Skills support dynamic injection of custom UI translations via the `ui` property inside exported JSON schemas (`cast.json`), which are merged at runtime via helper string functions [skills/novel-characters/references/report-style.md:16-17]().
- **Language Code Preservation**: Unrecognized language codes gracefully fall back to the English dictionary structure while retaining the requested `<html lang>` attribute in the DOM output [skills/novel-characters/references/report-style.md:17]().

Sources:
- `skills/novel-characters/references/report-style.md:13-18`

---

# Page: Project Meta & Contribution

# Project Meta & Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- LICENSE
- NOTICE
- scripts/install.sh

</details>



This page serves as the high-level parent overview for project metadata, release history, repository conventions, documentation structure, and licensing associated with `shuohao-skills`. For detailed change logs, release notes, agent configuration guidelines (`CLAUDE.md`), and asset specifications, please refer to the respective child pages:
- For version evolution and milestone breakdowns, see [Changelog & Release History](#4.1).
- For repository layouts, agent guidance, and asset specifications, see [Repo Conventions, Docs & Assets](#4.2).

```mermaid
graph TD
    ProjectRoot["Project Root"] --> Scripts["scripts/install.sh"]
    ProjectRoot --> Meta["Metadata & Licensing"]
    Meta --> License["LICENSE (Apache 2.0)"]
    Meta --> Notice["NOTICE"]
    Meta --> Changelog["CHANGELOG.md"]
    Scripts --> Claude["~/.claude/skills"]
    Scripts --> Codex["~/.codex/skills"]
    
    subgraph "NaturalLanguageSpace"
        Changelog --> VersionHistory["Milestone Evolution"]
    end
    
    subgraph "CodeEntitySpace"
        Scripts --> InstallLogic["Symlink & Uninstall Logic"]
    end
```
Sources: [`CHANGELOG.md:1-210`(), `LICENSE:1-126`(), `NOTICE:1-20`(), `scripts/install.sh:1-69`()]

---

## 4.1. Changelog & Release History

The project follows an iterative release model tracking feature expansions across individual pipeline skills (such as `novel-outline`, `novel-characters`, `novel-art`, `novel-script`, `novel-storyboard`) and cross-cutting infrastructure like the report assembler (`scripts/report.mjs`) [CHANGELOG.md:3-44](). Major milestones include the introduction of deterministic quality gate logging (`.gates.jsonl`) in `novel-storyboard`, unified `seedFromOutline` contracts across downstream skills, and DOM-isolated single-page report merging [CHANGELOG.md:46-210]().

For a complete breakdown of version bumps, breaking changes, quality gate additions, and self-test counter evolutions across releases, see [Changelog & Release History](#4.1).

Sources: [`CHANGELOG.md:1-210`()]

---

## 4.2. Repo Conventions, Docs & Assets

Repository organization enforces clear separation between model prompt definitions (`SKILL.md`), deterministic execution scripts (`scripts/*.mjs`), and installation utilities (`scripts/install.sh`) [scripts/install.sh:1-68](). Agent integration is standardized via local symlinking mechanisms that hook skills directly into supported coding assistants like Claude Code and Codex environments [scripts/install.sh:1-12](). 

Legal governance is established via standard open-source compliance files, ensuring all original writing (such as bundled sample stories) and source modules remain licensed under the Apache License 2.0 [LICENSE:1-126](), accompanied by official copyright attribution notices [NOTICE:1-19]().

For detailed guidelines on agent instructions (`CLAUDE.md`), dotfile configurations, design specs, and sample assets, see [Repo Conventions, Docs & Assets](#4.2).

```mermaid
graph TD
    Repo["Repository Root"] --> InstallScript["scripts/install.sh"]
    Repo --> LegalDocs["Legal & Compliance"]
    LegalDocs --> Apache["LICENSE"]
    LegalDocs --> CopyrightNotice["NOTICE"]
    InstallScript --> SymlinkRoutine["ln -sfn Destination Setup"]
    
    subgraph "CodeEntitySpace"
        InstallScript --> TargetParser["Argument Parsing Loop"]
    end
```
Sources: [`LICENSE:1-126`(), `NOTICE:1-20`(), `scripts/install.sh:1-69`()]

---

# Page: Changelog & Release History

# Changelog & Release History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md

</details>



## Purpose and Scope
This document records the notable architectural evolution, feature additions, data contract changes, and infrastructure upgrades across versions of the `shuohao-skills` production pipeline and assembly scripts. It serves as a technical ledger tracking how individual skills (`novel-outline`, `novel-characters`, `novel-art`, `novel-script`, `novel-storyboard`) and cross-cutting infrastructure (`scripts/report.mjs`) have evolved to establish deterministic pipelines and decoupled assembly mechanisms.

Sources: `[CHANGELOG.md:1-210]()`

---

## 1. Unified Report Assembler Infrastructure (`scripts/report.mjs`)

Introduced as a cross-cutting assembly engine rather than a sixth skill, `scripts/report.mjs` combines individual HTML reports into a single, navigable diagnostic interface without importing any skill runtime code `[CHANGELOG.md:3-15]()`. 

### Key Technical Mechanisms
* **DOM Proxy Scoping**: Global DOM queries (e.g., `document.querySelector`) within individual skill reports are intercepted using a Proxy wrapper. This remaps queries to isolated panel containers and prefix-interpolates `getElementById` calls so that action buttons and export scripts do not conflict or fail `[CHANGELOG.md:22-25]`.
* **Style Isolation**: To prevent CSS namespace collisions across 57 shared class names (13 of which had conflicting definitions like `.copy`, `.kpis`, `.badge`, `.chip`), rulesets are automatically parsed and prefixed with panel-specific scopes `[CHANGELOG.md:16-19]`. The assembler verifies that no `#id` selectors exist in component stylesheets, restricting ID clashes strictly to localized DOM queries `[CHANGELOG.md:20-21]`.
* **Embedded JSON Isolation**: Embedded `<script type="application/json">` data blocks used by export buttons are prevented from executing as executable JavaScript statements, avoiding browser `Unexpected token ':'` parsing errors `[CHANGELOG.md:30-32]`.
* **Asset Path Rebasing**: Relative image paths embedded in individual reports are recomputed relative to the target output file location `[CHANGELOG.md:26-27]`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL1["五段独立报告 (HTML)"]
        NL2["左侧导航与面板切换"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CE1["scripts/report.mjs"]
        CE2["DOM Proxy Isolation"]
        CE3["CSS Namespace Scoping"]
        CE4["Path Rebasing Engine"]
    end

    NL1 --> CE1
    CE1 --> CE2
    CE1 --> CE3
    CE1 --> CE4
    CE2 --> NL2
    CE3 --> NL2
    CE4 --> NL2

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Bridge from Natural Language report aggregation requirements to `scripts/report.mjs` technical code entities.*

Sources: `[CHANGELOG.md:3-45]()`

---

## 2. Upstream Data Contract Evolution (`outline.json` & `cast.json`)

Data contracts between stages have evolved from isolated file generation to a strictly typed, upstream-driven seeding architecture where `outline.json` acts as the definitive anchor for downstream arts and characters `[CHANGELOG.md:46-118]()`.

### Outline Props & Art Seeding (`novel-outline` 1.2.0 & `novel-art` 1.2.0)
* `outline.json` was extended to include optional `props` (`id`, `name`, `function`, `beatIds`) and `episodes[].propIds` `[CHANGELOG.md:55-56]`.
* Quality gates increased from 13 to 14, introducing validation for narrative props (ensuring `propIds` resolve correctly, zero-use props fail validation, and `beatIds` map to valid beat markers) `[CHANGELOG.md:64-65]`.
* `novel-art`'s `seedFromOutline` maps outline property functions to art summaries and translates `beatIds` into dramatic beat categories `[CHANGELOG.md:70-73]`.

### Character Bible Seeding (`novel-characters` 1.11.0)
* Added the `seed <outline.json>` subcommand to `novel-characters.mjs`, establishing `outline.json` as the upstream source for character rosters `[CHANGELOG.md:82-90]`.
* Tier mappings: `lead` maps to `protagonist`, `support` to `supporting`, and `functional` to `minor` `[CHANGELOG.md:104-105]`.
* Preserves upstream character IDs across downstream script and storyboard references while leaving local visual descriptors (`aliases`, `oneLiner`, `persona`, `image`, `voice`) for downstream extraction `[CHANGELOG.md:95-98]`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL_A["大纲剧本改编"]
        NL_B["角色分档与核心人物线"]
        NL_C["叙事道具定义"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CE_OUT["novel-outline.mjs"]
        CE_JSON["outline.json"]
        CE_CHAR["novel-characters.mjs (seed)"]
        CE_ART["novel-art.mjs (seedFromOutline)"]
    end

    NL_A --> CE_OUT
    CE_OUT --> CE_JSON
    CE_JSON -->|seed outline.json| CE_CHAR
    CE_JSON -->|seedFromOutline| CE_ART
    NL_B --> CE_CHAR
    NL_C --> CE_ART

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Upstream contract flow from adaptation requirements in Natural Language Space to `outline.json` and downstream seeding functions in Code Entity Space.*

Sources: `[CHANGELOG.md:46-118]()`

---

## 3. Component-Specific Version Milestones

### Pipeline Sequence Realignment (2026-08-18)
* Documentation and README specifications were aligned with the core pipeline topology (`novel-outline` preceding convergence skills `novel-characters`, `novel-art`, and `novel-script`) across 18 documentation files, matching data flow dependencies without modifying core execution scripts (`.mjs`) `[CHANGELOG.md:119-145]`.

### novel-characters 1.10.0 (2026-08-18)
* **Voice Prompt Optimization**: Removed redundant `voice.promptLocal` prose descriptions to prevent users from accidentally copying natural language text into text-to-speech engines `[CHANGELOG.md:152-159]`.
* **Compact Parameter Strings**: Restricted `voice.prompt` to 400 characters, enforcing structured parameter strings (timbre, pitch, pace, accent, emotion, reference hint) optimized for direct engine consumption (such as Qwen3-TTS Voice Design and MiniMax speech) while omitting literary metaphors and conditional instructions `[CHANGELOG.md:162-183]`.

### novel-storyboard 1.3.0 (2026-08-17)
* **Quality Gate History Logging**: `validate` and `checkup` subcommands now append gate execution metrics to `.gates.jsonl` within the working directory, recording run summaries and individual failure details (`gateId`, `label`, `detail`) `[CHANGELOG.md:192-200]`.
* **Statistical Analysis**: Introduced the `stats` subcommand (`gateLogEntries`, `summarizeGateLog`) to compute failure frequencies, identify dead gates, and surface recurring compliance issues without blocking core I/O operations `[CHANGELOG.md:201-207]`.

Sources: `[CHANGELOG.md:119-210]()`

---

# Page: Repo Conventions, Docs & Assets

# Repo Conventions, Docs & Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitattributes
- .gitignore
- CLAUDE.md
- LICENSE
- NOTICE
- assets/pipeline-en.svg
- assets/pipeline-en.webp
- assets/pipeline.svg
- assets/pipeline.webp
- assets/wechat.png
- docs/superpowers/specs/2026-08-21-shot-recipes-repository-migration-design.md
- scripts/install.sh
- skills/novel-storyboard/references/frame.md

</details>



## Purpose and Scope

This page documents the cross-cutting repository conventions, agent behavioral guidelines, ignore patterns, normalization rules, project specs (`docs/superpowers/`), asset storage (`assets/`), and licensing/attribution frameworks (`LICENSE` and `NOTICE`) that govern the `shuohao-skills` codebase. These structures ensure consistent multi-agent interactions, cross-platform test determinism, clean separation between runtime artifacts and test fixtures, and proper legal compliance under the Apache 2.0 license.

---

## 1. Agent Guidance & Behavioral Rules (`CLAUDE.md`)

The root `CLAUDE.md` file acts as the primary instruction manual for AI coding agents (such as Claude Code or Codex) operating inside the repository. It codifies strict constraints regarding copywriting, skill portability, narrative design methodology, and gate failure telemetry.

### Key Rules Enforced by `CLAUDE.md`
- **Copywriting Standardization**: Chinese copy (READMEs, `SKILL.md` headers, report UI labels) must never use single-character shorthand verbs (e.g., write「保留/砍掉/合并」 instead of「保/砍/合」; use「安装」 rather than「装」) [CLAUDE.md:3-5]().
- **Skill Portability & Self-Containment**: Every skill directory must remain entirely self-contained and independently copyable. Skills must never depend on external third-party skills (including official ones). External methodologies must be internalized into the skill's own `references/` documentation with explicit attribution [CLAUDE.md:6]().
- **Narrative-First Sample Data Design**: Sample datasets must define the story and beats *before* drawing storyboards. Writing concrete visual details too early hardcodes the narrative, restricting subsequent thematic adaptations [CLAUDE.md:7](). Furthermore, each skill must maintain its own dedicated sample fixtures rather than borrowing across sibling skills [CLAUDE.md:8]().
- **Artifact Exclusion**: Runtime outputs (`gallery.html`, `*-report.html`, generated images, JSON intermediate artifacts) are strictly excluded from version control because they are fully reproducible via generation scripts [CLAUDE.md:9]().
- **Gate Failure Telemetry (`.gates.jsonl`)**: Gate failure accumulation and statistics (`.gates.jsonl` + `stats`) are intentionally restricted to `novel-storyboard` to evaluate efficacy before broader pipeline adoption [CLAUDE.md:10]().

```mermaid
graph TD
    sub5[""Natural Language Space: Agent Instructions""]
    sub6[""Code Entity Space: Implementation & Enforcement""]

    sub5 -->|Governs| sub6
    
    sub5_rule1[""Copywriting Shorthand Ban""] --> sub6_rule1[""UI Labels & SKILL.md Text""]
    sub5_rule2[""Skill Portability""] --> sub6_rule2[""skills/<name>/ (Self-contained)""]
    sub5_rule3[""Story-First Sample Design""] --> sub6_rule3[""skills/<name>/examples/""]
    sub5_rule4[""Artifact Exclusion""] --> sub6_rule4[".gitignore Rules"]
    sub5_rule5[""Gate Failure Accumulation""] --> sub6_rule5[""novel-storyboard/.gates.jsonl""]

    Sources: "CLAUDE.md:1-11"
```

Sources: `CLAUDE.md:1-11`

---

## 2. Repository Hygiene, Ignores, and Line Endings (`.gitignore` & `.gitattributes`)

To maintain a clean working tree while preserving test fixtures across diverse developer environments, the repository relies on strict ignore rules and line-ending normalization.

### Git Ignore Strategy (`.gitignore`)
The `.gitignore` configuration explicitly targets runtime outputs generated in user workspaces while explicitly protecting test fixtures stored inside skill example directories [`.gitignore:1-30`]():
- **Global Ignores**: `.DS_Store`, `node_modules/`, `*.log`, `.playwright-mcp/` [`.gitignore:1-26`]().
- **Pipeline Artifact Exclusion**: Root-level and wildcard report files (`/report.html`, `/*-cast.json`, `/*-cast.md`, `/images/`, `/*-outline.json`, `/*-art.json`, `/*-script.json`, `/*-storyboard.json`) [`.gitignore:6-21`]().
- **Fixture Preservation**: Explicit comments and root-anchored rules ensure that test fixtures located under `skills/*/examples/` remain fully tracked as mandatory testing assets [`.gitignore:23-24`]().
- **Telemetry Exclusion**: User-workspace gate telemetry logs (`.gates.jsonl`) are ignored [`.gitignore:28-30`]().

### Line-Ending Normalization (`.gitattributes`)
Self-test suites frequently validate generated text or parse templates by comparing string outputs against baseline expectation files. Because text-chunking functions normalize `\r\n` to `\n`, checking out files with Windows line endings causes false assertion failures [`.gitattributes:1-3`](). 

To prevent this:
- All text files are automatically checked out with `lf` line endings (`* text=auto eol=lf`) [`.gitattributes:4`]().
- Binary assets (`*.png`, `*.webp`, `*.jpg`, `*.jpeg`) are explicitly marked as binary to prevent corruption [`.gitattributes:5-9`]().

```mermaid
graph TD
    sub7[""Developer Environment / OS Checkout""]
    sub8[""Git Normalization Layer""]

    sub7 -->|Raw File IO| sub8
    sub8 -->|"* text=auto eol=lf"| sub8_text[""Text Files (Normalized to \n)""]
    sub8 -->|"*.png *.webp binary"| sub8_bin[""Binary Assets (Preserved)""]
    
    sub8_text --> sub8_test[""Self-Test Assertions (Zero False Failures)""]

    Sources: ".gitattributes:1-9", ".gitignore:1-30"
```

Sources: `.gitattributes:1-9`, `.gitignore:1-30`

---

## 3. Project Specifications and Superpower Designs (`docs/superpowers/`)

The repository uses structured design documents under `docs/superpowers/` to plan major architectural migrations, refactoring efforts, and feature splits. 

### Shot Recipes Repository Migration Design
A primary example is the migration design document for extracting `shot-recipes` into an independent repository [docs/superpowers/specs/2026-08-21-shot-recipes-repository-migration-design.md:1-114]() (`shuohao-video-skills`).

#### Migration Specifications
- **Target Repository**: `eternityspring/shuohao-video-skills` (private GitHub repository, local path `/Users/wesley/workspace/shuohao-video-skills/`) [docs/superpowers/specs/2026-08-21-shot-recipes-repository-migration-design.md:13-27]().
- **Directory Layout**: Preserves the `skills/shot-recipes/` structure within the new container repository to support future video production skills [docs/superpowers/specs/2026-08-21-shot-recipes-repository-migration-design.md:29-31]().
- **Historical Strategy**: Uses a clean snapshot migration rather than preserving legacy Git history, establishing version 1.1.0 as the pristine starting point [docs/superpowers/specs/2026-08-21-shot-recipes-repository-migration-design.md:47-51]().
- **Decoupling Validation**: Ensures `novel-storyboard` maintains backwards compatibility by accepting arbitrary card directories while utilizing minimal built-in test fixtures for self-testing [docs/superpowers/specs/2026-08-21-shot-recipes-repository-migration-design.md:63-65]().

```mermaid
graph TD
    sub9[""Natural Language Space: Migration Planning""]
    sub10[""Code Entity Space: Migration Execution & Verification""]

    sub9 -->|Design Document| sub10
    sub9_doc[""2026-08-21-shot-recipes-repository-migration-design.md""] --> sub10_action[""Snapshot Extraction to shuohao-video-skills""]
    
    sub10_action --> sub10_cmd1[""node skills/shot-recipes/scripts/selftest.mjs""]
    sub10_action --> sub10_cmd2[""node skills/shot-recipes/scripts/shot-recipes.mjs lint""]
    sub10_action --> sub10_cmd3[""node skills/novel-storyboard/scripts/selftest.mjs""]

    Sources: "docs/superpowers/specs/2026-08-21-shot-recipes-repository-migration-design.md:1-115"
```

Sources: `docs/superpowers/specs/2026-08-21-shot-recipes-repository-migration-design.md:1-115`

---

## 4. Assets, Branding, and Visual Diagrams (`assets/`)

The `assets/` directory houses pipeline illustrations, diagrams, and branding elements used across the repository documentation.

### Key Asset Components
- **Pipeline Schematics (`assets/pipeline.svg`, `assets/pipeline-en.svg`)**: Vector diagrams illustrating the directional data flow from source novels through adaptation outlines, convergence layers (script, characters, scenes), and storyboard generation outputs [assets/pipeline.svg:1-30](), [assets/pipeline-en.svg:1-29]().
- **Branding & Visuals (`assets/wechat.png`, WebP variants)**: Raster and compressed visual assets used for user onboarding and report branding.

---

## 5. Licensing, Legal, and Attribution (`LICENSE` & `NOTICE`)

The repository is open-sourced under the Apache License 2.0, ensuring clear terms for copyright, patent grants, and derivative asset distribution.

### Legal Framework
- **License Terms (`LICENSE`)**: Standard Apache License Version 2.0 governing reproduction, commercial use, modification, and redistribution [LICENSE:1-126]().
- **Notice Attribution (`NOTICE`)**: Formal copyright attribution statement identifying the copyright holder (`烁皓`, 2026) and clarifying that bundled sample stories (such as `skills/storycast/examples/渡口.txt`) are original works written specifically for the project and covered under the same license terms [NOTICE:1-19]().

Sources: `LICENSE:1-126`, `NOTICE:1-20`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.md
- skills/novel-characters/references/schema.md
- skills/novel-storyboard/SKILL.md
- skills/novel-storyboard/scripts/novel-storyboard.mjs
- skills/novel-storyboard/scripts/selftest.mjs

</details>



## Purpose and Scope
This section defines core domain concepts, pipeline terminology, data artifacts, and architectural mechanisms used across the `shuohao-skills` codebase. Each entry maps natural language production concepts to their corresponding TypeScript/JavaScript implementations, data contracts, and helper functions.

Sources:
- [README.md:1-177]()
- [CHANGELOG.md:1-210]()

---

## Pipeline & Adaptation Artifacts

### 五件套 (Five-Piece Set)
The adaptation outcome produced by the `novel-outline` skill, encapsulating adaptation notes, character rosters, hook tables, episode summaries, and asset manifests with narrative props.
- Code Pointer: [README.md:19-20](), [skills/novel-outline/SKILL.md:1-40]()

### Narrative Prop (叙事道具)
Critical plot-driving objects defined in the outline's `props` field and consumed by `novel-art` and `novel-storyboard` to distinguish functional plot items from static background scenery.
- Code Pointer: [CHANGELOG.md:46-79]()

### Segment (段)
The primary video generation unit ($\le 15$ seconds), mapping to a single video model invocation, a segment folder in production packs, and an associated H3 prompt block.
- Code Pointer: [skills/novel-storyboard/scripts/novel-storyboard.mjs:26-32]()

### Cut (分镜)
An intra-segment editing slice (2–5 seconds) that claims continuous script beats and corresponds to individual keyframe generation.
- Code Pointer: [skills/novel-storyboard/scripts/novel-storyboard.mjs:27-29]()

### Master/Sub-frame (主/子分镜图)
Keyframe images generated for cuts. The master frame (`f1.png`) is pinned at 0.00s as the visual reference anchor, while sub-frames (`f2.png`, etc.) are pinned at their respective cut timestamps.
- Code Pointer: [skills/novel-storyboard/SKILL.md:5-11]()

### Line Book (台词本)
Dialogue lines aggregated by character with corresponding TTS voice prompts for text-to-speech engine integration.
- Code Pointer: [README.md:22]()

### Cold Open (冷开场)
Narrative hook utilizing the first 3 beats of a script or storyboard prior to title sequences.
- Code Pointer: [README.md:22]()

### Tier (分档)
Character importance classification enum (`protagonist`, `major`, `supporting`, `minor`) governing screen presence, narrative focus, and processing priority.
- Code Pointer: [skills/novel-characters/references/schema.md:77]()

Sources:
- [README.md:19-22]()
- [CHANGELOG.md:46-79]()
- [skills/novel-outline/SKILL.md:1-40]()
- [skills/novel-storyboard/scripts/novel-storyboard.mjs:26-32]()
- [skills/novel-storyboard/SKILL.md:5-11]()
- [skills/novel-characters/references/schema.md:77]()

---

## Visuals, Prompting & Production

### Consistency Anchor (一致性锚点)
Visual reference specifications for scenes and characters that lock appearance, attire, and lighting variants across shots.
- Code Pointer: [README.md:21]()

### White Plate (白底提示词 / 无人无手白底)
Isolation prompt instructions (`white background, no humans, no hands`) enforcing clean, subject-only rendering without background clutter or anatomical anomalies during asset generation.
- Code Pointer: [README.md:21]()

### Beat Flow (节拍流)
The structural alternation of action and dialogue beats governing pacing, emotional escalation, and deterministic duration estimation in screenplays and storyboards.
- Code Pointer: [README.md:22](), [skills/novel-script/scripts/novel-script.mjs:1-196]()

### H3 Prompt (H3 提示词)
The MiniMax H3 video generation prompt format integrating I2VA alignment lines, multimodal descriptions, soundscapes, and non-diegetic music with embedded dialogue tags (`<d>`).
- Code Pointer: [skills/novel-storyboard/scripts/novel-storyboard.mjs:90-114]()

### Style Preset (风格预设)
Rendering style keys (`realistic`, `ghibli`) enforcing mandatory style phrase inclusion in image and video prompts across pipeline stages.
- Code Pointer: [skills/novel-storyboard/scripts/novel-storyboard.mjs:71-76]()

### Production Pack (投产包)
Export bundle containing `manifest.json` and segment directories (`E01-01/` with `prompt.md` and frame pngs) ready for downstream rendering pipelines.
- Code Pointer: [README.md:142-166]()

Sources:
- [README.md:21-23]()
- [README.md:142-166]()
- [skills/novel-script/scripts/novel-script.mjs:1-196]()
- [skills/novel-storyboard/scripts/novel-storyboard.mjs:71-114]()

---

## Architecture, Validation & Meta

### Quality Gate (质量门)
Deterministic code assertions validating structural integrity, semantic constraints, and upstream contracts across all skills.
- Code Pointer: [README.md:19-23](), [skills/novel-storyboard/scripts/selftest.mjs:1-40]()

### mergeCandidates
Internal utility function in character extraction clustering similar raw character name mentions into unified roster entities.
- Code Pointer: [CHANGELOG.md:1-210]()

### Proxy Scoping (作用域代理)
DOM query encapsulation strategy used in `scripts/report.mjs` to isolate global query selectors and prevent script collisions when combining multiple skill reports into a single page.
- Code Pointer: [README.md:51-52](), [CHANGELOG.md:22-25]()

### .gates.jsonl
Append-only log file recording gate validation runs and failure details to compute rule robustness and track failure frequencies via `stats` commands.
- Code Pointer: [CHANGELOG.md:197-200](), [skills/novel-storyboard/SKILL.md:170-174]()

### Selftest (自测)
Zero-model deterministic test suite (`scripts/selftest.mjs`) present in every skill directory to verify core logic without incurring API token costs.
- Code Pointer: [README.md:120-137]()

Sources:
- [README.md:19-52]()
- [CHANGELOG.md:22-200]()
- [skills/novel-storyboard/scripts/selftest.mjs:1-40]()
- [skills/novel-storyboard/SKILL.md:170-174]()

---

## Conceptual Mapping: Natural Language to Code Entities

The following diagrams bridge high-level production terminology to specific data structures and functions in the codebase.

### Diagram 1: Pipeline Concepts to Code Objects

```mermaid
graph TD
    FivePieceSet[""五件套 (Outline Assets)""] --> OutlineJson[""outline.json schema""]
    Segment[""段 (Segment <=15s)""] --> StoryboardMjs[""DEFAULT_PARAMS (novel-storyboard.mjs)""]
    Cut[""分镜 (Cut 2-5s)""] --> CutStartsFn[""cutStarts() & segSeconds()""]
    H3Prompt[""H3 提示词 (H3 Prompt)""] --> H3AlignFn[""h3AlignmentLine() & h3CutSlices()""]
```
Sources:
- [README.md:17-24]()
- [skills/novel-storyboard/scripts/novel-storyboard.mjs:26-145]()

### Diagram 2: Validation & Meta Concepts to Code Functions

```mermaid
graph TD
    QualityGate[""质量门 (Quality Gate)""] --> GateReportFn[""gateReport() & validateStoryboard()""]
    Selftest[""自测 (Selftest)""] --> SelftestScript[""scripts/selftest.mjs""]
    GateLog[".gates.jsonl Log"] --> GateLogEntries[""gateLogEntries() & summarizeGateLog()""]
    ProxyScope[""作用域代理 (Proxy Scoping)""] --> ReportAssembler[""scripts/report.mjs Proxy""]
```
Sources:
- [README.md:35-57]()
- [CHANGELOG.md:190-205]()
- [skills/novel-storyboard/scripts/selftest.mjs:1-40]()