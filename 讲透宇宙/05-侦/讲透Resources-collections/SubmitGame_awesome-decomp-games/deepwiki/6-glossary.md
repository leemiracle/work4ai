<!-- source: DeepWiki mcp.deepwiki.com · repo SubmitGame/awesome-decomp-games · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/additions.json](data/additions.json)
- [data/browser_status.json](data/browser_status.json)
- [data/dropped.json](data/dropped.json)
- [data/overrides.json](data/overrides.json)
- [scripts/build.py](scripts/build.py)

</details>



## Purpose and Scope
This page defines domain terminology, architecture jargon, scoring keys, dataset schema attributes, and automated curation drop reasons used across the `awesome-decomp-games` codebase. It serves as a technical reference linking high-level community concepts to specific implementation functions and data structures in files such as `scripts/build.py`, `data/games.json`, and `data/dropped.json`.

Sources: [scripts/build.py:1-114](), [data/dropped.json:1-224]()

---

## Core Domain & Technical Jargon

### Decompilation
The process of translating compiled machine code (binaries, ROMs, or executables) back into human-readable source code (usually C or C++) using reverse engineering tools like Ghidra or IDA Pro. In the dataset, decompilations are classified via `classify()` when matching hints or keywords are detected [scripts/build.py:41]().

Sources: [scripts/build.py:30-44]()

### Static Recompilation (Static Recomp)
A technique where console or PC binaries are statically translated into native machine code (x86-64/ARM) ahead of time, rather than emulated instruction-by-instruction at runtime. Frameworks like `N64Recomp`, `XenonRecomp`, and `ReXGlue` are categorized under the `static-recomp` topic [scripts/build.py:11-12]().

Sources: [scripts/build.py:11-19]()

### Source Port
A native application built on top of recovered game source code or a completed decompilation, refactored to run natively on modern operating systems and hardware platforms with improved rendering, input handling, and bug fixes [scripts/build.py:13]().

Sources: [scripts/build.py:11-19]()

### Engine Remake
A clean-room or reverse-engineered reimplementation of a game's engine written from scratch. These projects implement modern graphics pipelines (such as Vulkan, Wgpu, or modern OpenGL) and typically require the end user to supply original game assets ("BYO assets") [scripts/build.py:14]().

Sources: [scripts/build.py:11-19]()

### Browser Port & WASM
A version of a game or engine port compiled to WebAssembly (`WASM`) and JavaScript via Emscripten or similar toolchains, allowing execution directly inside web browsers without external installations. Browser ports are checked for health via `browser_check.py` and indexed in `data/browser_status.json` [data/browser_status.json:1-235]().

Sources: [scripts/browser_status.json:1-235](), [scripts/build.py:34-36]()

### BYO Assets (Bring Your Own Assets)
A legal and architectural pattern where source ports, engine remakes, and static recompilers provide only the executable engine code while requiring the user to legally extract and supply proprietary asset files (ROMs, WADs, `.big` files, or `.pck` files) from an officially purchased copy of the game.

Sources: [data/additions.json:70-101]()

---

## Ecosystem Projects & Integrations

### libsm64
`libsm64` is an integration library derived from the *Super Mario 64* decompilation project (`sm64-port`). It encapsulates Mario's character controller, movement physics, animations, and collision code so that external game engines and mods (such as Minecraft, Garry's Mod, Elden Ring, and GTA San Andreas) can embed Mario as a playable guest character [data/additions.json:103-160]().

Sources: [data/additions.json:103-160]()

### Quiver
An upstream metadata aggregator and launcher ecosystem (`quiver-launcher`) that indexes modern decompilation, recompilation, and source-port releases [data/additions.json:70-77](). Projects ingested exclusively from Quiver with low star counts are subject to strict filtering rules in `scripts/build.py` [data/dropped.json:1-224]().

Sources: [data/dropped.json:1-224](), [data/additions.json:70-77]()

### Unbaked
An upstream source directory or tracker index of early-stage or unpolished game decompilations and ports. Entries sourced solely from unbaked lists are filtered out if they have fewer than 10 stars or lack repository metadata [data/dropped.json:180]().

Sources: [data/dropped.json:180]()

### portsdr
An upstream source repository or registry containing community-curated lists of game source ports and native ports, integrated into the pipeline during source ingestion phases.

Sources: [scripts/refresh]()

### recomp.fyi
An external tracking directory for static recompilation projects. Entries sourced only from `recomp.fyi` that fail star thresholds (<10 stars) or represent forks are pruned during classification [data/dropped.json:102]().

Sources: [data/dropped.json:102]()

---

## Metadata Schema & Rating Metrics

### `top_pick`
A boolean curation flag assigned to exceptional, highly stable, and fully playable projects. Top picks receive prominent placement in generated documentation and the web interface [scripts/build.py:1-114]().

Sources: [scripts/build.py:1-114]()

### `inactive_cutoff`
A time-based threshold calculated using `years_since()` [scripts/build.py:46-49]() that determines when a project's lack of recent git commits pushes it into the inactive section of the index and README.

Sources: [scripts/build.py:46-49]()

### Ratings Axes
The scoring function `rate(e)` evaluates four distinct axes, normalized from 1 to 5, combining them into a weighted composite `score` [scripts/build.py:51-92]():
- **`playability`**: Assesses whether an end user can successfully run and play the game based on release status, progress percentages, and link health [scripts/build.py:74-89]().
- **`completeness`**: Measures development progress, percentage milestones, and match ratios against original binaries [scripts/build.py:62-73]().
- **`activity`**: Quantifies maintenance velocity using the time elapsed since the last commit (`last_commit`) [scripts/build.py:55-57]().
- **`popularity`**: Tiered metric based on GitHub stargazer counts (`stars`) [scripts/build.py:58-60]().

The final score formula is computed as:
$$\text{score} = \text{round}(0.35 \times \text{play} + 0.25 \times \text{comp} + 0.2 \times \text{act} + 0.2 \times \text{pop}, 2)$$
With an AI-generated penalty applied if applicable [scripts/build.py:90-91]().

Sources: [scripts/build.py:51-92]()

### `mod_group`
A categorization string grouping mods and game mashups by their underlying technology or host framework (e.g., `"libsm64 / SM64 decomp"`, `"Doom ports"`, `"Rust rewrites"`) [scripts/build.py:21](), [data/additions.json:116]().

Sources: [scripts/build.py:21](), [data/additions.json:116]()

### `game_key`
A normalized string identifier used in overrides (`data/overrides.json`) and dataset entries to uniquely link source ports or recompilations back to their canonical parent game title (e.g., `"mariokart64"`, `"thelegendofzeldatwilightprincess"`) [data/overrides.json:149-160]().

Sources: [data/overrides.json:149-160]()

### `screenshot_score` & `locked`
Screenshot metadata properties where `screenshot_score` rates visual quality and representation, and `locked` prevents automated media refresh pipelines from overwriting a manually curated screenshot [scripts/build.py:1-114]().

Sources: [scripts/build.py:1-114]()

### `ai_flag`
A boolean property assigned to entries generated, assisted, or reconstructed via AI tools (such as LLM-generated Three.js web ports), which incurs a score penalty (`score = round(score - 0.2, 2)`) in `rate()` [data/additions.json:36](), [scripts/build.py:91]().

Sources: [data/additions.json:36](), [scripts/build.py:91]()

---

## Curation Audit Ledger & Drop Reasons

The pipeline logs rejected candidate repositories into `data/dropped.json` [data/dropped.json:1-224](). Common drop reasons include:
- **`quiver-only, <100 stars`**: The project was found solely via the Quiver aggregator but failed to meet the 100-star visibility threshold [data/dropped.json:6]().
- **`awesome-game-remakes-only, <20 stars`**: Excluded because it belongs to general remake lists and has fewer than 20 stars [data/dropped.json:36]().
- **`recomp.fyi-only, <10 stars or fork`**: Rejected because it was listed only on `recomp.fyi` and is either an inactive fork or lacks sufficient community traction (<10 stars) [data/dropped.json:102]().
- **`dead link`**: The repository URL returned an HTTP error status (such as `404 Not Found`) and could not be verified [data/dropped.json:120]().
- **`unbaked-only, <10 stars, fork or not on GitHub`**: Disqualified for being unbaked-only with negligible stars or missing standard repository hosting [data/dropped.json:180]().

Sources: [data/dropped.json:1-224]()

---

## Architecture-to-Code Mapping Diagrams

### Diagram 1: Classification & Rating Pipeline Mapping
Bridging natural language classification terms to Python functions in `scripts/build.py`.

```mermaid
graph TD
    A["Raw Enriched Records"] --> B["classify(r, text, tu)"]
    B --> C["Static Recomp ('static-recomp')"]
    B --> D["Source Port ('source-port')"]
    B --> E["Engine Remake ('engine-remake')"]
    B --> F["Browser Port ('browser-port')"]
    B --> G["Decompilation ('decompilation')"]
    
    C --> H["rate(e) Function"]
    D --> H
    E --> H
    F --> H
    G --> H
    
    H --> I["Axis 1: playability"]
    H --> J["Axis 2: completeness"]
    H --> K["Axis 3: activity"]
    H --> L["Axis 4: popularity"]
    
    I --> M["Weighted Score Formula"]
    J --> M
    K --> M
    L --> M
    
    M --> N["data/games.json Output"]

    subnote1[scripts/build.py:30-44]
    subnote2[scripts/build.py:51-92]
```
Sources: [scripts/build.py:30-92]()

### Diagram 2: Upstream Source Ingestion to Drop Ledger Mapping
Mapping upstream metadata feeds and drop reasons to audit structures.

```mermaid
graph TD
    A["Upstream Feeds"] --> B["fetch_quiver.py"]
    A --> C["fetch_unbaked.py"]
    A --> D["fetch_portsdr.py"]
    
    B --> E["raw/ Directory"]
    C --> E
    D --> E
    
    E --> F["collect.py & enrich.py"]
    F --> G["scripts/build.py Validation"]
    
    G --> H{"Pass Curation Criteria?"}
    
    H -->|Yes| I["data/enriched.json -> data/games.json"]
    H -->|No| J["data/dropped.json Audit Log"]
    
    J --> K["quiver-only, <100 stars"]
    J --> L["awesome-game-remakes-only, <20 stars"]
    J --> M["recomp.fyi-only, <10 stars or fork"]
    J --> N["dead link"]

    subnote3[data/dropped.json:1-224]
    subnote4[scripts/build.py:94-114]
```
Sources: [data/dropped.json:1-224](), [scripts/build.py:94-114]()