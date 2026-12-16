<!-- source: DeepWiki mcp.deepwiki.com · repo SubmitGame/awesome-decomp-games · extra page Scoring Model & Topic Taxonomy · fetched 2026-11-16 -->

# Scoring Model & Topic Taxonomy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/build.py](scripts/build.py)

</details>



## Purpose and Scope
This page provides a comprehensive technical breakdown of how entries in `awesome-decomp-games` are categorized, classified, and scored. It details the topic taxonomy (`TOPICS`), mod grouping structures (`MOD_GROUPS`), heuristic platform inference (`PLAT_GUESS`), and the multi-axis weighted scoring formula implemented in `scripts/build.py`.

---

## 1. Topic Taxonomy (`TOPICS`)

The codebase organizes repositories and projects into distinct categorical buckets defined in the `TOPICS` dictionary. Each topic contains a canonical slug key, a human-readable title, and a descriptive summary.

| Slug Key | Title | Description |
| :--- | :--- | :--- |
| `static-recomp` | Static recompilations | Console/PC binaries statically recompiled to native code (`N64Recomp`, `XenonRecomp`, `ReXGlue`, `ps1`/`ps2` recomp, etc.) [scripts/build.py:12-12]() |
| `source-port` | Source ports | Native PC/handheld ports built on top of a decompilation or released source code [scripts/build.py:13-13]() |
| `engine-remake` | Engine remakes & reimplementations | Clean-room or reverse-engineered reimplementations of a game's engine; usually need original assets [scripts/build.py:14-14]() |
| `browser-port` | Browser ports | Games that run in a browser tab (WebAssembly / JS ports) [scripts/build.py:15-15]() |
| `decompilation` | Decompilations | Source-code reconstructions (matching or functional) of the original game binary [scripts/build.py:16-16]() |
| `disassembly` | Disassemblies | Annotated assembly that rebuilds the original ROM, mostly 8/16-bit games [scripts/build.py:17-17]() |
| `tool` | Tools & launchers | Recompilers, launchers, and helpers around these projects [scripts/build.py:18-18]() |

The rendering and sorting order is strictly maintained by the `ORDER` array, which converts the keys of `TOPICS` into an ordered list [scripts/build.py:20-20]().

### Classification Engine (`classify`)
The function `classify(r, text, tu)` determines an entry's topic using repository metadata hints, search strings, and regular expression matching against the combined text blob `tu` and project description `text` [scripts/build.py:30-44]().

```mermaid
graph TD
    Input["Project Data & Hints"] --> CheckHints{"Check Hints / Tags"}
    CheckHints -->|mod| Mod["mod"]
    CheckHints -->|tool| Tool["tool"]
    CheckHints -->|browser| Browser["browser-port"]
    CheckHints -->|Other| RegExMatch["Regex Analysis classify()"]
    
    RegExMatch -->|recomp| StaticRecomp["static-recomp"]
    RegExMatch -->|wasm/emscripten| BrowserPort["browser-port"]
    RegExMatch -->|port/pc-port| SourcePort["source-port"]
    RegExMatch -->|remake/re-implement| EngineRemake["engine-remake"]
    RegExMatch -->|disassembl| Disassembly["disassembly"]
    RegExMatch -->|decomp| Decompilation["decompilation"]
```
*Figure 1: Mapping natural language hints and metadata to topic code entities via `classify()`.*

Sources: `[scripts/build.py:11-44]()`

---

## 2. Mod Groups (`MOD_GROUPS`)

Beyond primary topics, projects identified as modifications or community mashups are clustered into specific mod groups using the `MOD_GROUPS` collection [scripts/build.py:21-21]():

* `libsm64 / SM64 decomp`
* `Doom ports`
* `Rust rewrites`
* `Other mods & mashups`

These groups allow the presentation layer and README generator to segregate total conversion projects, engine mods, and alternative language rewrites from standard standalone engine ports.

Sources: `[scripts/build.py:21-21]()`

---

## 3. Platform Inference (`PLAT_GUESS`)

To automatically associate projects with their original target hardware platforms without manual tagging, `scripts/build.py` evaluates strings against `PLAT_GUESS`, an ordered list of regular expression tuples [scripts/build.py:23-28]().

| Target Platform | Regex Patterns (`PLAT_GUESS`) |
| :--- | :--- |
| `N64` | `\bn64\b|nintendo ?64|majora|ocarina` [scripts/build.py:23-23]() |
| `GameCube` | `gamecube|\bgcn?\b|dolphin` [scripts/build.py:23-23]() |
| `Wii U` | `\bwii ?u\b` [scripts/build.py:24-24]() |
| `Wii` | `\bwii\b` [scripts/build.py:24-24]() |
| `3DS` | `\b3ds\b` [scripts/build.py:24-24]() |
| `DS` | `\bnds\b|nintendo ds` [scripts/build.py:24-24]() |
| `GBA` | `\bgba\b` [scripts/build.py:24-24]() |
| `Game Boy Color` | `\bgbc\b` [scripts/build.py:25-25]() |
| `SNES` | `\bsnes\b` [scripts/build.py:25-25]() |
| `NES` | `\bnes\b|famicom` [scripts/build.py:25-25]() |
| `PS2` | `\bps2\b|playstation ?2` [scripts/build.py:25-25]() |
| `PS1` | `\bps1\b|\bpsx\b|playstation ?1?\b` [scripts/build.py:26-26]() |
| `PS3` | `\bps3\b` [scripts/build.py:26-26]() |
| `PSP` | `\bpsp\b` [scripts/build.py:26-26]() |
| `Xbox 360` | `xbox ?360|\bx360\b|xenon` [scripts/build.py:26-26]() |
| `Xbox` | `\bxbox\b` [scripts/build.py:27-27]() |
| `Switch` | `switch` [scripts/build.py:27-27]() |
| `Dreamcast` | `dreamcast` [scripts/build.py:27-27]() |
| `Saturn` | `saturn` [scripts/build.py:27-27]() |
| `Genesis` | `genesis|mega ?drive` [scripts/build.py:27-27]() |
| `DOS` | `\bdos\b` [scripts/build.py:28-28]() |
| `Mobile` | `android|\bios\b|mobile|j2me` [scripts/build.py:28-28]() |
| `PC` | `windows|\bpc\b|win32|directx` [scripts/build.py:28-28]() |

Sources: `[scripts/build.py:23-28]()`

---

## 4. Weighted Score Formula (`rate`)

The function `rate(e)` computes four separate rating axes on a 1-to-5 integer scale, which are then aggregated into a single floating-point score [scripts/build.py:51-92]().

### Rating Axes
1. **Activity (`act`)**: Evaluated via commit age (`last_commit`) calculated through `years_since()` or archival status (`archived`) [scripts/build.py:46-57]().
2. **Popularity (`pop`)**: Scaled against total GitHub star counts (`stars`), with adjustments for browser ports lacking direct code repositories [scripts/build.py:58-60]().
3. **Completeness (`comp`)**: Derived from parsed progress percentages (`progress`), release presence, star thresholds, and keyword heuristics checking for work-in-progress indicators [scripts/build.py:62-73]().
4. **Playability (`play`)**: Evaluates whether an end user can actively run the project based on topic type, build artifacts, release counts, and browser validation status [scripts/build.py:74-89]().

### Final Score Computation
The final score is calculated as a weighted sum of the four axes, applying a minor penalty if an AI flag is present (`ai_flag`) [scripts/build.py:90-91]():

$$\text{score} = \text{round}(0.35 \cdot \text{play} + 0.25 \cdot \text{comp} + 0.2 \cdot \text{act} + 0.2 \cdot \text{pop}, 2)$$

```mermaid
graph TD
    RawEntity["Enriched Game Record e"] --> EvalPlay["playability play (35%)"]
    RawEntity --> EvalComp["completeness comp (25%)"]
    RawEntity --> EvalAct["activity act (20%)"]
    RawEntity --> EvalPop["popularity pop (20%)"]

    EvalPlay --> WeightedSum["score = 0.35*play + 0.25*comp + 0.2*act + 0.2*pop"]
    EvalComp --> WeightedSum
    EvalAct --> WeightedSum
    EvalPop --> WeightedSum

    WeightedSum --> CheckAI{"e.get('ai_flag')?"}
    CheckAI -->|Yes| SubAI["score = score - 0.2"]
    CheckAI -->|No| FinalScore["Final Float Score"]
    SubAI --> FinalScore
```
*Figure 2: Data flow and calculation of rating axes and final score within `rate()`.*

Sources: `[scripts/build.py:46-92]()`

---

