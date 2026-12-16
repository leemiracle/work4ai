# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/Installation.md](docs/Installation.md)
- [docs/Open Source Fingerprinting.md](docs/Open Source Fingerprinting.md)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/matching_basics.md](docs/matching_basics.md)
- [docs/scoring_tips.md](docs/scoring_tips.md)
- [setup.py](setup.py)

</details>



"Karta" (Russian for "Map") is an IDA Python plugin designed to identify and match open-source libraries in large binaries (`README.md:14-15`). Traditional matching tools suffer from severe performance degradation or memory blowups when scaling to binaries with more than 200,000 functions (`README.md:15`, `docs/matching_basics.md:5-6`). Karta solves this by employing a location-driven matching algorithm that focuses on identifying compiled source files and matching their functions based on original file-internal order (`README.md:17-18`).

By pivoting from binary size ($N$) to library function count ($K$), Karta achieves substantial performance gains where $N \gg K$ (`README.md:17-18`, `docs/matching_basics.md:7-8`). 

Sources: `README.md:14-19`, `docs/matching_basics.md:5-8`

## Repository Layout

The project repository is structured into source code, pre-compiled configurations, compilation guides, and documentation (`README.md:49-54`):

- `src/`: Core plugin code, seekers, disassembler abstractions, and analysis scripts (`README.md:50`).
- `configs/`: Pre-compiled JSON configuration files for supported library versions (`README.md:51`).
- `compilations/`: Documentation and build flag guides for generating configuration files (`README.md:52`).
- `docs/`: Sphinx documentation source files (`README.md:53`).

```mermaid
graph TD
    Root["Karta Repository"] --> Src["src/"]
    Root --> Configs["configs/"]
    Root --> Comp["compilations/"]
    Root --> Docs["docs/"]
    
    Src --> Core["core/ (Matching Engine & File Layer)"]
    Src --> Libs["libs/ (Open-Source Fingerprints)"]
    Src --> Disas["disas/ (IDA/Disassembler API)"]
    Src --> Analyzers["thumbs_up/ (ML & Analysis)"]
```
*Figure 1: Karta Repository Layout mapped to internal python modules.*

Sources: `README.md:49-54`

## Core Concepts & Child Pages

Karta is organized around modular components that handle library identification, file boundary mapping, and score-based function matching. 

### 1.1. Installation & Getting Started

Karta supports Python 3 and modern IDA Pro versions (IDA >= 7.4) [README.md:28-33]. Dependencies include packages like `elementals`, `sark`, `pydocstyle`, `flake8`, `click`, and `scikit-learn` [`setup.py:19`]. For detailed instructions on environment setup, python versions, prerequisite packages, and running the plugins via IDA's script interface, see [Installation & Getting Started](#1.1) (`docs/Installation.md:1-14`).

Sources: `README.md:28-34`, `setup.py:19`, `docs/Installation.md:1-14`

### 1.2. Matching Concepts & Scoring

Karta's matching engine relies on linker locality—the observation that compiled source files reside in contiguous memory regions within a binary (`docs/matching_basics.md:10-18`). By locating anchor functions (functions containing rare constants or strings), Karta maps file boundaries and propagates scores locally (`docs/matching_basics.md:18-33`). For detailed theory on anchors, island propagation, file layers, and adaptive scoring heuristics, see [Matching Concepts & Scoring](#1.2) (`docs/matching_basics.md:1-46`, `docs/scoring_tips.md:1-27`).

```mermaid
graph TD
    Binary["Binary Blob"] --> Anchor["Locate Anchor (Rare Strings/Consts)"]
    Anchor --> Boundaries["Define File Boundaries"]
    Boundaries --> Agents["Locate Agents (Minor Anchors)"]
    Agents --> Scoring["Score-Based Neighbour Propagation"]
```
*Figure 2: Location-driven matching workflow bridging core theory to execution steps.*

Sources: `docs/matching_basics.md:1-46`, `docs/scoring_tips.md:1-27`

---

# Page: Installation & Getting Started

# Installation & Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Installation.md](docs/Installation.md)
- [docs/Open Source Fingerprinting.md](docs/Open Source Fingerprinting.md)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/matching_basics.md](docs/matching_basics.md)
- [docs/scoring_tips.md](docs/scoring_tips.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



### Purpose and Scope
This section covers the technical requirements, installation procedures, environment configuration, and execution flows for deploying and running the Karta framework inside disassembler environments (primarily IDA Pro). It details package dependencies, version constraints, and invocation entrypoints for the identifier and matcher plugins.

Sources: [README.md:14-18](), [docs/Installation.md:1-14]()

---

## Environment Prerequisites & Version Matrix

Karta requires specific compatibility matrices depending on the target disassembler version and Python runtime. Since version `2.0.0`, Karta has transitioned to active development on Python 3 and IDA Pro 7.4 or newer [README.md:28-34]().

| Component | Modern Target (v2.0.0+) | Legacy Target (v1.2.0) |
| --- | --- | --- |
| **Python Version** | Python 3.x | Python 2.7 |
| **IDA Pro Version** | IDA $\ge$ 7.4 | IDA $<$ 7.4 |
| **Core Dependency: sark** | Python 3 compatible branch [docs/Installation.md:5-7]() | Python 2 compatible branch |
| **Core Dependency: elementals** | Required [setup.py:19-19](), [requirements.txt:1-1()]() | Required |
| **Machine Learning: scikit-learn** | Required (`sklearn`) [setup.py:19-19](), [requirements.txt:6-6]() | Required |

The package relies on setuptools configuration defined in `setup.py` [setup.py:9-25]() and lists runtime requirements in `requirements.txt` [requirements.txt:1-6]().

Sources: [README.md:28-34](), [setup.py:1-25](), [requirements.txt:1-6](), [docs/Installation.md:1-8]()

---

## Installation via setup.py

To install Karta and its dependencies into your Python environment, execute the package setup script from the root repository directory [docs/Installation.md:9-10]():

```bash
python setup.py install
```

This invokes `setuptools.setup` [setup.py:9-25]() which resolves and installs the required third-party packages: `elementals`, `sark`, `pydocstyle`, `flake8`, `click`, and `scikit-learn` (`sklearn`) [setup.py:19-19](). 

No manual file copying into IDA's internal plugin directories is required. Karta is designed to be loaded dynamically via IDA's script execution engine [docs/Installation.md:12-14]().

```mermaid
graph TD
    Repo["Repository Root"] -->|Executes| Setup["setup.py"]
    Setup -->|Reads| Req["requirements.txt"]
    Req -->|Installs Dependencies| Libs["External Packages: elementals, sark, scikit-learn"]
    Setup -->|Builds & Installs| KartaPkg["Karta Package"]
```
Sources: [setup.py:1-25](), [requirements.txt:1-6](), [docs/Installation.md:1-14]()

---

## Running Karta IDA Plugins

Once installed, Karta functions as an interactive script within IDA Pro. Users do not need to populate the global plugin directory; instead, target scripts are loaded directly through the IDA menu via `File -> Script File...` [docs/Installation.md:12-14]().

### Plugin Entrypoint Workflows

1. **Identifier Plugin (`karta_identifier.py`)**: Scans the loaded binary database to detect supported open-source libraries and fingerprint exact versions [docs/Open Source Fingerprinting.md:3-6]().
2. **Manual Identifier (`karta_manual_identifier.py`)**: A command-line utility used to manually assign library versions when automatic fingerprinting returns `unknown` states [docs/Open Source Fingerprinting.md:44-54]().
3. **Matcher Plugin (`karta_matcher.py`)**: Loads compiled JSON configurations from the `configs/` directory to map symbols and structural blocks within the binary [README.md:46-48]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["User Workflows"]
        ID[Library Fingerprinting]
        MAN[Manual Version Assignment]
        MAT[Symbol Matching]
    end

    subgraph CodeEntitySpace["Karta Entrypoints & Files"]
        ID -->|Executes| KId["karta_identifier.py"]
        MAN -->|Executes| KMan["src/karta_manual_identifier.py"]
        MAT -->|Executes| KMat["src/karta_matcher.py"]
        KMan -->|Generates JSON| KnowledgeFile["*_knowledge.json"]
        KMat -->|Consumes Config| JSONConfig["configs/*.json"]
    end
```
Sources: [README.md:46-48](), [docs/Installation.md:12-14](), [docs/Open Source Fingerprinting.md:3-6](), [docs/Open Source Fingerprinting.md:44-63]()

---

# Page: Matching Concepts & Scoring

# Matching Concepts & Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Installation.md](docs/Installation.md)
- [docs/Open Source Fingerprinting.md](docs/Open Source Fingerprinting.md)
- [docs/matching_basics.md](docs/matching_basics.md)
- [docs/scoring_tips.md](docs/scoring_tips.md)
- [src/config/anchor_config.py](src/config/anchor_config.py)
- [src/config/score_config.py](src/config/score_config.py)

</details>



## Purpose and Scope
This page details the core theoretical foundations and algorithmic principles behind **Karta**, focusing on how it achieves scalable open-source library matching in large firmware binaries. It covers linker locality, anchor selection, file boundary estimation, geographic propagation heuristics, and concrete scoring configurations.

Sources: `[docs/matching_basics.md:1-44]()`, `[docs/scoring_tips.md:1-25]()`

---

## 1. Linker Locality & The $M \ll N$ Problem
Traditional binary matching algorithms suffer from memory exhaustion when scaling to large firmware images because they compare every binary function against every source function ($O(N \times M)$ complexity). Karta circumvents this by exploiting compiler and linker behavior:

* Compilers translate individual source files (`.c` / `.cpp`) into separate object files (`.o` / `.obj`).
* Linkers concatenate these object files into a single contiguous blob within the final binary or firmware image.
* **Conclusion:** The compiled open-source library resides within a predictable, contiguous memory range in the binary. Once an initial representative function (an **anchor**) is located within this range, upper and lower bounds can be estimated based on known source metadata `[docs/matching_basics.md:10-20]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["Linker Locality Concept"] --> B["Contiguous Memory Blob"]
    B --> C["Anchor Identification"]
    end
    subgraph "Code Entity Space"
    C --> D["src/core Matcher Engine"]
    D --> E["src/libs Seeker Architecture"]
    end
```
Sources: `[docs/matching_basics.md:10-20]()`

---

## 2. The Matching Pipeline
Karta processes open-source libraries through a sequential set of identification, anchoring, and propagation phases `[docs/matching_basics.md:21-34]`:

1. **Fingerprint**: Determine the presence and specific version of the library.
2. **Anchor Search**: Scan for functions containing unique or rare artifacts (such as distinctive strings or complex constants).
3. **File Boundary Mapping**: Construct initial boundaries for each source file and overall library scope.
4. **File Hints**: Match functions containing strings that match their source file name (`FUNC_HINT_SCORE` configured in `[src/config/score_config.py:24]()`).
5. **Agent Identification**: Locate minor anchors containing file-unique artifacts.
6. **Score-Based Propagation**: Perform CFG analysis, geographic proximity checks, and similarity scoring.

```mermaid
graph TD
    subgraph "Natural Language Space"
    F1["Fingerprinting Phase"] --> F2["Anchor Discovery"]
    F2 --> F3["File Boundary Mapping"]
    F3 --> F4["File Hints & Agents"]
    F4 --> F5["Score-Based Propagation"]
    end
    subgraph "Code Entity Space"
    F1 --> L1["src/libs/lib_template.py"]
    F2 --> C1["src/config/anchor_config.py"]
    F5 --> C2["src/config/score_config.py"]
    end
```
Sources: `[docs/matching_basics.md:21-34]`, `[src/config/score_config.py:24]()`

---

## 3. Anchors, Agents, and Geographic Proximity
### Anchor Mechanics
Anchor functions possess rare artifacts (e.g., complex constants or unusual strings) that allow them to be matched reliably without depending on subsequent scoring optimizations `[docs/scoring_tips.md:9-10]()`. Anchor search constraints and size classifications are governed by configuration thresholds:

* `MAXIMAL_CONST_SEARCH_TIME` / `MAXIMAL_CONST_SEARCH_RATE` `[src/config/anchor_config.py:5-6]()`
* String length classifications from `STRING_HUGE_LIMIT` (`50`) down to `STRING_SHORT_LIMIT` (`6`) `[src/config/anchor_config.py:8-15]()`
* Constant complexity thresholds (`CONST_COMPLEX_LIMIT`, `CONST_MEDIUM_LIMIT`) `[src/config/anchor_config.py:17-20]()`

### Geographic Location Heuristics
Compilers generally preserve function ordering from source files into binaries. Consequently, Karta enforces geographic rules during scoring `[docs/matching_basics.md:35-43]()`:
* Candidates must reside within the expected file boundaries or geographic vicinity of neighboring matched functions (`LOCATION_BOOST_SCORE` = `15`) `[src/config/score_config.py:26]()`.
* Non-exported (static) functions cannot be referenced from outside their defining file, which helps prune false candidates `[docs/matching_basics.md:42]`, `[docs/scoring_tips.md:21]()`.

Sources: `[docs/matching_basics.md:35-43]`, `[docs/scoring_tips.md:9-21]`, `[src/config/anchor_config.py:5-21]`, `[src/config/score_config.py:26]()`

---

## 4. Scoring Heuristics & Configuration
Karta's scoring engine calculates similarity based on structural, call-graph, and artifact metrics. Key parameters defined in `[src/config/score_config.py:1-40]()` include:

| Parameter | Default Value | Role / Description |
| :--- | :--- | :--- |
| `CALL_COUNT_SCORE` | `7` | Score weight for matching total call counts |
| `MATCHED_CALL_SCORE` | `3` | Score bonus when a referenced call target matches |
| `STRING_MATCH_SCORE` | `4` | Points awarded for matching string artifacts |
| `FUNC_HINT_SCORE` | `20` | Bonus for functions containing source filename strings |
| `AGENT_BOOST_SCORE` | `20` | Boost applied to located minor anchors |
| `MINIMAL_MATCH_SCORE` | `18.5` | Threshold required for a candidate pair to be accepted |
| `STATIC_VIOLATION_PENALTY` | `20` | Penalty applied when static function reference rules are violated |

### Key Scoring Rules
* **Small Functions**: Small functions contain limited scoring artifacts; their score is doubled to help them cross `MINIMAL_MATCH_SCORE` `[docs/scoring_tips.md:18]()`.
* **Exact Matching Bonuses**: Bonuses are applied when all constants or strings match perfectly across candidates `[docs/scoring_tips.md:17]()`.
* **Artifact Safety**: Non-constant metrics (such as instruction count or frame size) are weighted carefully (`INSTR_COUNT_SCORE` = `0.2`, `FUNC_FRAME_SCORE` = `0.1`) to prevent false positives from generic boilerplates `[docs/scoring_tips.md:12]()`, `[src/config/score_config.py:17-19]()`.

Sources: `[docs/scoring_tips.md:12-18]`, `[src/config/score_config.py:1-40]()`

---

# Page: Karta Plugins (Entrypoints)

# Karta Plugins (Entrypoints)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/karta_identifier.py](src/karta_identifier.py)
- [src/karta_matcher.py](src/karta_matcher.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the user-facing IDA Pro scripts that serve as the primary entry points for interacting with Karta: the library identifier (`src/karta_identifier.py`), the matcher (`src/karta_matcher.py`), and the manual anchoring mechanism. 

As a parent page, this document outlines how these entry points initialize the disassembler abstraction layer, ingest knowledge configurations, and orchestrate underlying analysis engines. For granular implementation details, see the respective child pages:
- [Karta Identifier](#2.1)
- [Karta Matcher](#2.2)
- [Manual Anchors & Knowledge Files](#2.3)

```mermaid
graph TD
    User["User (IDA Pro GUI)"] -->|Runs Script| Identifier["pluginMain() src/karta_identifier.py"]
    User -->|Runs Script| Matcher["pluginMain() src/karta_matcher.py"]
    Identifier -->|Uses| Disas["createDisassemblerHandler() src/disassembler/factory.py"]
    Matcher -->|Uses| Disas
    Identifier -->|Iterates| Libs["getLibFactory() src/libs/lib_factory.py"]
    Matcher -->|Drives| Engine["KartaMatcher src/matching_engine.py"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/karta_identifier.py:156-182](), [src/karta_matcher.py:147-197](), [src/karta_identifier.py:55-155]()*

---

## 2.1 Karta Identifier

The Karta Identifier script (`src/karta_identifier.py`) scans a loaded binary to detect the presence of compiled open-source and closed-source libraries and estimates their specific versions [src/karta_identifier.py:55-155](). It initializes the disassembler environment via `createDisassemblerHandler()` [src/karta_identifier.py:163](), loads binary strings, and queries the library seeker factory (`lib_factory.getLibFactory()`) [src/karta_identifier.py:57]().

Each registered seeker inspects the binary for library-specific signatures. If a library is detected, `identifyVersions()` evaluates version heuristics [src/karta_identifier.py:111](), reconciling results with manual version configurations if present [src/karta_identifier.py:113-121](). Results are written to an output report file (`%s_libraries.txt`) and presented via an IDA message box [src/karta_identifier.py:61,154]().

For detailed workflows, signature matching logic, and report structure, see [Karta Identifier](#2.1).

*Sources: [src/karta_identifier.py:1-183]()*

---

## 2.2 Karta Matcher

The Karta Matcher script (`src/karta_matcher.py`) drives the core structural matching pipeline for a specified library and version [src/karta_matcher.py:16-97](). After obtaining user parameters via `disas.configForm()` [src/karta_matcher.py:160](), it loads pre-compiled library configurations in JSON format [src/karta_matcher.py:28-30]() and instantiates the matching engine (`KartaMatcher`) [src/karta_matcher.py:50]().

```mermaid
graph TD
    Start["startMatch() src/karta_matcher.py"] -->|Load Config| LoadJSON["json.load() config_file"]
    Start -->|Load Knowledge| LoadKnow["loadKnowledge() src/config/utils.py"]
    Start -->|Initialize Engine| InitEngine["KartaMatcher() src/matching_engine.py"]
    InitEngine -->|Step 1| PrepareSrc["loadAndPrepareSource()"]
    InitEngine -->|Step 2| MatchAnchors["loadAndMatchAnchors()"]
    InitEngine -->|Step 3| LocateBoundaries["locateFileBoundaries()"]
    InitEngine -->|Step 4| MatchFiles["matchFiles()"]
    InitEngine -->|Step 5| GUI["showResultsGUIWindow()"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/karta_matcher.py:16-76]()*

For detailed breakdowns of the matching algorithms, candidate scoring heuristics, and GUI components, see [Karta Matcher](#2.2).

*Sources: [src/karta_matcher.py:1-197]()*

---

## 2.3 Manual Anchors & Knowledge Files

When automatic identification or anchor propagation fails due to heavy compiler optimizations or obfuscation, Karta supports manual overrides via knowledge configuration files [src/karta_identifier.py:68-74](), [src/karta_matcher.py:33-47](). These files allow analysts to explicitly declare manual library versions (`JSON_TAG_MANUAL_VERSIONS`) [src/karta_identifier.py:70]() and force specific anchor mappings (`JSON_TAG_MANUAL_ANCHORS`) between source symbols and binary effective addresses (`bin_ea`) [src/karta_matcher.py:36-44]().

The matcher script queries these knowledge structures during initialization to seed the `KartaMatcher` with reliable anchor points before executing boundary location and file matching passes [src/karta_matcher.py:33-47]().

For details on file formats, creation workflows, and helper utilities, see [Manual Anchors & Knowledge Files](#2.3).

*Sources: [src/karta_identifier.py:68-74](), [src/karta_matcher.py:33-47]() *

---

# Page: Karta Identifier

# Karta Identifier

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/karta_identifier.py](src/karta_identifier.py)
- [src/karta_manual_identifier.py](src/karta_manual_identifier.py)
- [src/karta_matcher.py](src/karta_matcher.py)

</details>



## Purpose and Scope

The Karta Identifier component is responsible for executing the automated library presence detection and version fingerprinting workflow within a target binary. Implemented primarily in `src/karta_identifier.py`, the identifier parses the binary's strings and structure, queries registered open-source and closed-source library seekers, resolves unknown versions against user-supplied manual overrides, and generates a structured summary report (`_libraries.txt`) alongside disassembler GUI notifications.

Sources: `src/karta_identifier.py:1-186`

---

## Initialization and Plugin Execution

The identifier plugin entry point is managed by `pluginMain()`, which sets up the logging and disassembler abstraction layers before invoking the core library search routine.

```mermaid
graph TD
    A["pluginMain()"] --> B["Logger(LIBRARY_NAME)"]
    B --> C["createDisassemblerHandler(init_logger)"]
    C --> D["initUtils(logger, disas)"]
    D --> E["identifyLibraries()"]
    
    sub: "Sources: src/karta_identifier.py:156-181"
```
Sources: `src/karta_identifier.py:156-181`

During initialization, `pluginMain()` instantiates a basic file-backed logger via `Logger` and creates a disassembler handler using `createDisassemblerHandler` [src/karta_identifier.py:161-163](). Once verified, a stdout/file logging instance is initialized and passed to `initUtils()` [src/karta_identifier.py:169-170]().

Sources: `src/karta_identifier.py:156-183`

---

## Library Iteration and Presence Detection Workflow

The core discovery logic resides in `identifyLibraries()`, which loads accumulated knowledge configurations (such as manual version overrides) and iterates through the registered library factory catalog.

```mermaid
graph TD
    A["identifyLibraries()"] --> B["lib_factory.getLibFactory()"]
    B --> C["loadKnowledge()"]
    C --> D["Loop over lib_name in libraries_factory"]
    D --> E["lib_instance.searchLib(logger)"]
    E --> F{"match_counter == 0?"}
    F -- "Yes" --> G["Append to missing_libs"]
    F -- "No" --> H["lib_instance.identifyVersions(logger)"]
    H --> I["Resolve unknown/manual versions"]
    I --> J["writeLine(fd, lib_name + versions)"]

    sub: "Sources: src/karta_identifier.py:55-124"
```
Sources: `src/karta_identifier.py:55-124`

As `identifyLibraries()` iterates over the library factory [src/karta_identifier.py:83](), it checks whether manual versions are pre-supplied in the knowledge configuration file [src/karta_identifier.py:85-87](). Each library instance is created using binary strings [src/karta_identifier.py:91](), and `lib_instance.searchLib(logger)` is invoked to test for presence [src/karta_identifier.py:104](). If a library is missing (`match_counter == 0`), it is logged in `missing_libs` [src/karta_identifier.py:106-107](); otherwise, version fingerprinting proceeds [src/karta_identifier.py:111]().

Sources: `src/karta_identifier.py:55-155`

---

## Version Fingerprinting and Manual Conflict Resolution

When a library matches within the binary, `lib_instance.identifyVersions(logger)` returns a list of candidate version strings [src/karta_identifier.py:111](). If the version cannot be precisely determined (`VERSION_UNKNOWN`), Karta attempts to reconcile it using user-provided manual versions loaded via `loadKnowledge()` [src/karta_identifier.py:69-74, 113]().

```mermaid
graph TD
    A["identifyVersions()"] --> B{"VERSION_UNKNOWN in lib_versions?"}
    B -- "Yes" --> C["Compute intersection & diff with manual_versions"]
    C --> D{"len(conflicting) == 1 and len(useful) == 1?"}
    D -- "Yes" --> E["Merge agreed and useful versions"]
    D -- "No" --> F["Keep default lib_versions"]
    B -- "No" --> F

    sub: "Sources: src/karta_identifier.py:113-122"
```
Sources: `src/karta_identifier.py:113-122`

The reconciliation calculates set differences between automatically identified versions and manual versions [src/karta_identifier.py:115-117](). If an exact conflict resolution is met, the manual version overrides or supplements the detected list before writing to the results stream [src/karta_identifier.py:119-122]. Manual versions can also be configured independently using `recordManualVersions()` in `src/karta_manual_identifier.py` [src/karta_manual_identifier.py:12-64]().

Sources: `src/karta_identifier.py:113-122`, `src/karta_manual_identifier.py:12-64`

---

## Output Report Generation and Disassembler Notification

Once all open-source and closed-source libraries are evaluated, `identifyLibraries()` formats a comprehensive report file and notifies the user through the disassembler interface.

```mermaid
graph TD
    A["Evaluation Complete"] --> B["writeHeader(fd)"]
    B --> C["Write Identified Open & Closed Sources"]
    C --> D["Write Missing Open & Closed Sources"]
    D --> E["writeSuffix(fd)"]
    E --> F["disas.messageBox(result_file)"]

    sub: "Sources: src/karta_identifier.py:32-54, 128-154"
```
Sources: `src/karta_identifier.py:32-54, 128-154`

The report is written to a file named using `LIB_IDENTIFIER_FORMAT` (`%s_libraries.txt`) [src/karta_identifier.py:12, 61](). `writeHeader()` constructs the report title using `disas.inputFile()` [src/karta_identifier.py:38-40](), `writeLine()` echoes all results simultaneously to the file descriptor and logger [src/karta_identifier.py:22-30](), and `writeSuffix()` appends footer and GitHub repository information [src/karta_identifier.py:44-54](). Finally, `disas.messageBox()` alerts the user of the output location [src/karta_identifier.py:154]().

Sources: `src/karta_identifier.py:22-54, 128-155`

---

# Page: Karta Matcher

# Karta Matcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Compilation Guidelines.md](docs/Compilation Guidelines.md)
- [docs/Matching supported libraries.md](docs/Matching supported libraries.md)
- [src/karta_identifier.py](src/karta_identifier.py)
- [src/karta_matcher.py](src/karta_matcher.py)

</details>



## Purpose and Scope
The **Karta Matcher** is the primary driver for the location-driven open-source library matching pipeline [src/karta_matcher.py:16-146](). Implemented primarily in `src/karta_matcher.py`, it acts as the bridge between user-facing disassembler configuration forms [src/karta_matcher.py:160](), pre-compiled library JSON configurations [src/karta_matcher.py:28-31](), manual knowledge files [src/karta_matcher.py:33-48](), and the core matching engine (`KartaMatcher`) [src/karta_matcher.py:50](). 

This page details the pipeline orchestration, configuration loading mechanisms, manual anchor injection, GUI results presentation, and operational prerequisites.

Sources: [src/karta_matcher.py:1-197](), [docs/Matching supported libraries.md:1-58]()

---

## Matcher Pipeline & Orchestration
When the matcher plugin is invoked, `pluginMain()` initializes the disassembler handler, prompts the user for the configuration directory (`config_path`), and checks for target platform settings such as Windows-specific compilation modes [src/karta_matcher.py:147-197](). 

The matching workflow is orchestrated sequentially through `matchLibraries()`, which iterates over registered open-source libraries, verifies their existence via library seekers, identifies their versions, and delegates execution to `matchLibrary()` and `startMatch()` [src/karta_matcher.py:77-146]().

```mermaid
graph TD
    A["Plugin Entry: pluginMain()"] --> B["Config Form: config_path & Windows Mode"]
    B --> C["Library Iteration: matchLibraries()"]
    C --> D["Version Check & Seeker: searchLib() & identifyVersions()"]
    D --> E["Match Dispatch: matchLibrary(lib_name, lib_version)"]
    E --> F["Config & Knowledge Load: startMatch()"]
    F --> G["Engine Driver: KartaMatcher"]
    
    G --> H["loadAndPrepareSource()"]
    G --> I["loadAndMatchAnchors()"]
    G --> J["locateFileBoundaries()"]
    G --> K["prepareBinFunctions()"]
    G --> L["matchFiles()"]
    G --> M["generateSuggestedNames()"]
    G --> N["prepareGUIEntries() & showResultsGUIWindow()"]

    subgraph CodeEntitySpace ["Code Entity Space"]
        A
        C
        E
        F
        G
        H
        I
        J
        K
        L
        M
        N
    end

    subgraph NaturalLanguageSpace ["Natural Language Space"]
        B -->|"Config Loading"| B
        D -->|"Version Identification"| D
    end
```
Sources: [src/karta_matcher.py:77-197]()

---

## Configuration & Manual Knowledge Loading
Before executing the core matching algorithm, `startMatch()` loads two distinct data sources:
1. **Library JSON Configuration**: Loaded from `config_file`, providing the source files, functions, and baseline anchor definitions (`JSON_TAG_FILES`, `JSON_TAG_ANCHORS`) [src/karta_matcher.py:28-31]().
2. **Knowledge Configuration**: Loaded via `loadKnowledge()`, which extracts user-defined overrides and manual entries stored in `*_knowledge.json` files [src/karta_matcher.py:33-48]().

### Manual Anchors
If manual anchors are defined for the target library, they are parsed and transformed from source-to-binary index/address pairs into structured tuples `(src_index, bin_ea)` before being passed directly into the engine's anchor matching phase [src/karta_matcher.py:35-44]().

```mermaid
sequenceDiagram
    participant User as "User / Knowledge File"
    participant Matcher as "startMatch()"
    participant Engine as "KartaMatcher"

    User->>Matcher: loadKnowledge() [JSON_TAG_MANUAL_ANCHORS]
    Matcher->>Matcher: Parse manual anchors for lib_name
    Matcher->>Engine: KartaMatcher(logger, disas)
    Matcher->>Engine: loadAndPrepareSource(config_dict[JSON_TAG_FILES])
    Matcher->>Engine: loadAndMatchAnchors(config_dict[JSON_TAG_ANCHORS], manual_anchors)
    Engine-->>Matcher: Initial Anchor Map Established
```
Sources: [src/karta_matcher.py:16-58]()

---

## Execution Pipeline Phases
Once the configuration and anchors are loaded, `startMatch()` steps through the `KartaMatcher` pipeline [src/karta_matcher.py:50-73]():

| Phase | Method / Function | Description |
| :--- | :--- | :--- |
| **Source Loading** | `matching_engine.loadAndPrepareSource()` | Parses source file definitions and function signatures from the JSON config [src/karta_matcher.py:54]() |
| **Anchor Matching** | `matching_engine.loadAndMatchAnchors()` | Injects configuration anchors and user-supplied `manual_anchors` [src/karta_matcher.py:57]() |
| **File Boundary Location** | `matching_engine.locateFileBoundaries()` | Maps binary functions to source file boundaries [src/karta_matcher.py:60]() |
| **Binary Preparation** | `matching_engine.prepareBinFunctions()` | Prepares located binary functions for context comparison [src/karta_matcher.py:63]() |
| **File Matching** | `matching_engine.matchFiles()` | Executes propagation and scoring heuristics across file boundaries [src/karta_matcher.py:66]() |
| **Name Generation** | `matching_engine.generateSuggestedNames()` | Computes suggested symbol names for matched binary entities [src/karta_matcher.py:69]() |
| **GUI Presentation** | `matching_engine.prepareGUIEntries()` & `showResultsGUIWindow()` | Renders results and external dependency windows [src/karta_matcher.py:72-73]() |

Sources: [src/karta_matcher.py:50-76]()

---

## Results & GUI Output Workflow
Upon completing the matching cycle, Karta generates two separate result sets for each matched open-source library [docs/Matching supported libraries.md:47-49]():
1. **Library Match Results**: Functions belonging directly to the matched open-source library, including confidence metrics and matching rationale [docs/Matching supported libraries.md:48](). High-confidence matches are highlighted in dark-green, while standard matches appear in green [docs/Matching supported libraries.md:53-54]().
2. **External Function Results**: Proposed match results for external dependencies (such as `libc` helper functions) utilized by the library [docs/Matching supported libraries.md:49]().

Users can interact directly with the GUI windows to review selections, right-click to export suggested names, or import all matches directly into the disassembler database [docs/Matching supported libraries.md:55]().

Sources: [docs/Matching supported libraries.md:40-58]()

---

# Page: Manual Anchors & Knowledge Files

# Manual Anchors & Knowledge Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/anchor.py](src/config/anchor.py)
- [src/karta_manual_anchor.py](src/karta_manual_anchor.py)

</details>



## Purpose and Scope

The `src/karta_manual_anchor.py` script and the accompanying knowledge configuration structures provide a mechanism for users to manually define and record anchor mappings between source code functions and binary effective addresses (`ea`). When automated anchor discovery via `src/config/anchor.py` fails due to stripped symbols, compiler optimizations, or obfuscation, manual anchors serve as deterministic seed points for the `KartaMatcher` propagation engine.

Sources: `[src/karta_manual_anchor.py:1-12]`, `[src/config/anchor.py:1-50]()`

---

## Script Architecture & `recordManualAnchors`

The core logic of the manual anchor utility resides in `recordManualAnchors()`, which coordinates file parsing, function indexing, user input validation, and knowledge dictionary updates.

### Data Flow and Processing Steps

1. **File Statistics Loading**: Iterates through the file paths defined in the library's JSON configuration under `JSON_TAG_FILES`, invoking `parseFileStats()` to load canonical representations [src/karta_manual_anchor.py:25-34].
2. **Function Indexing**: Retrieves source functions and contexts via `getSourceFunctions()`, constructing a `defaultdict` index mapping function names to their respective list indices to resolve overloads or duplicate names [src/karta_manual_anchor.py:36-43].
3. **Interactive Input Loop**: Prompts the user for a case-sensitive function name, an optional file name (if the function name is non-unique), and a hexadecimal binary address (`bin_ea`) [src/karta_manual_anchor.py:44-84].
4. **Knowledge Merging**: Appends validated manual anchor records into the knowledge configuration structure under `JSON_TAG_MANUAL_ANCHORS` using serialized indices [src/karta_manual_anchor.py:90-104].

```mermaid
graph TD
    A["MainEntrypoint"] --> B["recordManualAnchors"]
    B --> C["parseFileStats"]
    C --> D["getSourceFunctions"]
    D --> E["BuildFunctionIndices"]
    E --> F["PromptUserForFunction"]
    F --> G["ValidateFunctionAndAddress"]
    G --> H["UpdateKnowledgeConfig"]
    H --> I["ReturnKnowledgeMapping"]

    sub5["Sources"]
    style sub5 fill:none,stroke:none
    classDef src fill:none,stroke:none
    class A,B,C,D,E,F,G,H,I src
```
Sources: `[src/karta_manual_anchor.py:13-104]()`

---

## CLI Orchestration & Initialization (`main`)

The `main()` function parses command-line arguments, sets up logging via the `Prompter` class, configures Windows-specific mode flags, and initializes utility registries before loading library configurations [src/karta_manual_anchor.py:107-158].

### Command-Line Arguments

* `bin`: Path to the disassembler's database or binary file [src/karta_manual_anchor.py:117-118].
* `name`: Case-sensitive name of the target open-source library [src/karta_manual_anchor.py:119-120].
* `version`: Version string used by the identifier [src/karta_manual_anchor.py:121-122].
* `config`: Path to the `*.json` configuration directory [src/karta_manual_anchor.py:123-124].
* `-D`, `--debug`: Enables `logging.DEBUG` level [src/karta_manual_anchor.py:125].
* `-W`, `--windows`: Signals Windows platform compilation conventions [src/karta_manual_anchor.py:126].

```mermaid
graph TD
    CLI["CLIArguments"] --> Main["main"]
    Main --> PrompterInit["PrompterInitialization"]
    PrompterInit --> WinMode["SetWindowsModeIfRequired"]
    WinMode --> InitUtils["initUtilsAndRegisterContexts"]
    InitUtils --> LoadConfig["constructConfigPathAndLoadJSON"]

    sub6["Sources"]
    style sub6 fill:none,stroke:none
    classDef src fill:none,stroke:none
    class CLI,Main,PrompterInit,WinMode,InitUtils,LoadConfig src
```
Sources: `[src/karta_manual_anchor.py:107-158]()`

---

## Knowledge Configuration Schema & Manual Anchors

Manual anchors are serialized into the shared knowledge JSON structure. When the script records an anchor, it structures the entry inside `JSON_TAG_MANUAL_ANCHORS` mapped to the specific library name:

```json
{
  "manual_anchors": {
    "libname": {
      "source_index": ["file_name.c", "function_name", "0x12345678", 305419896]
    }
  }
}
```

Each entry stores:
1. The source file path (`src_ctx.file`) [src/karta_manual_anchor.py:101].
2. The source function name (`src_ctx.name`) [src/karta_manual_anchor.py:101].
3. The string representation of the binary address (`hex(bin_ea)`) [src/karta_manual_anchor.py:101].
4. The integer representation of the binary address (`bin_ea`) [src/karta_manual_anchor.py:101].

Sources: `[src/karta_manual_anchor.py:90-104]()`

---

## Automatic vs. Manual Anchors

While manual anchors provide explicit human-in-the-loop overrides, automated anchors are derived via heuristic criteria implemented in `src/config/anchor.py`. The automated anchor engine evaluates properties such as unique huge strings, function names embedded within strings, long/medium string frequency, and high-entropy numeric constants (`rankConst`) [src/config/anchor.py:4-50]. 

```mermaid
graph TD
    AnchorEval["isAnchor"] --> HugeStr["CheckHugeStrings"]
    AnchorEval --> StrWithFunc["CheckStringContainingFunctionName"]
    AnchorEval --> LongStr["CheckUniqueLongStrings"]
    AnchorEval --> MedStr["CheckUniqueMediumStrings"]
    AnchorEval --> ComplexConst["CheckComplexConstants"]
    
    ManualOverride["recordManualAnchors"] --> KnowledgeJSON["JSON_TAG_MANUAL_ANCHORS"]
    KnowledgeJSON --> MatcherEngine["KartaMatcherSeed"]

    sub7["Sources"]
    style sub7 fill:none,stroke:none
    classDef src fill:none,stroke:none
    class AnchorEval,HugeStr,StrWithFunc,LongStr,MedStr,ComplexConst,ManualOverride,KnowledgeJSON,MatcherEngine src
```
Sources: `[src/karta_manual_anchor.py:90-104]`, `[src/config/anchor.py:4-50]()`

---

# Page: Matching Engine Core

# Matching Engine Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/__init__.py](src/core/__init__.py)
- [src/core/matching_engine.py](src/core/matching_engine.py)

</details>



The Matching Engine Core (`src/core`) coordinates the core structural matching process between compiled binary functions and source-level function definitions [src/core/__init__.py:1-3](). It manages global book-keeping, file boundary representation, function context abstractions, and the sequence of anchor identification, candidate scoring, and propagation [src/core/matching_engine.py:6-52](). 

This page provides a high-level architectural overview of the core matching modules. For specific implementation details, consult the linked child pages.

---

## 3.1 Matching Engine

The matching engine acts as the primary orchestrator and state container during library identification and mapping. The `MatchEngine` class maintains state for source functions (`src_functions_ctx`), binary functions (`bin_functions_ctx`), established matches (`function_matches`), and floating file scopes (`_floating_files`) [src/core/matching_engine.py:13-27]().

It drives the workflow by loading and matching anchors, evaluating candidate scoring heuristics, and propagating file boundaries across the binary's address space [src/core/matching_engine.py:142-155]().

For deep technical details on the matching algorithm, anchor selection, candidate scoring, and propagation passes, see [Matching Engine](#3.1).

**Sources:**
- `src/core/matching_engine.py:6-52`, `src/core/matching_engine.py:142-155`
- `src/core/__init__.py:1-4`

---

## 3.2 File Layer

The File Layer abstracts source file boundaries and tracks how individual source files map to contiguous regions within the binary. Because compilation order and linking can fragment or reorder functions, the file layer maintains representations of active source files (`_match_files`), unused functions, and floating file windows.

For details on source file boundary representation and how files are pinned to locations in the binary, see [File Layer](#3.2).

**Sources:**
- `src/core/matching_engine.py:16-22`
- `src/core/file_layer.py:1-1` (imported via `src/core/__init__.py:1`)

---

## 3.3 Function Contexts

Function contexts normalize metadata between source files and compiled binaries. Karta defines distinct context types for source functions, binary functions, and "islands" (groups of correlated functions), exposing canonical attributes and comparison interfaces to evaluate structural similarity.

For details on canonical attributes, context structures, and comparison logic, see [Function Contexts](#3.3).

**Sources:**
- `src/core/function_context.py:1-1` (imported via `src/core/__init__.py:2`)

---

## 3.4 Configuration & Scoring Settings

Configuration and scoring settings govern the weights, thresholds, and anchor policies used by the matching engine. Located primarily under `src/config`, these modules handle score configuration, anchor configurations, library-specific heuristics (such as libc rules), and utility functions for setting up matching parameters.

For details on scoring weights, anchor config parsing, and utility settings, see [Configuration & Scoring Settings](#3.4).

**Sources:**
- `src/core/matching_engine.py:1-3`

---

## Core Architecture & State Management

The following diagrams illustrate the architectural relationships within the matching engine core, bridging natural language concepts to underlying code entities.

### Diagram: Core Engine Components and Code Entities

```mermaid
graph TD
    A["MatchEngine Class"] --> B["MatchEngine.__init__ src/core/matching_engine.py:29"]
    A --> C["FileLayer Module src/core/file_layer.py:1"]
    A --> D["FunctionContext Module src/core/function_context.py:1"]
    A --> E["Config Utils src/config/utils.py:1"]
    
    B --> F["MatchEngine.loadAndMatchAnchors src/core/matching_engine.py:142"]
    B --> G["MatchEngine.shrinkFloatingBinFunctions src/core/matching_engine.py:109"]
    B --> H["MatchEngine.markUnused src/core/matching_engine.py:99"]
```
*Sources: `src/core/matching_engine.py:6-52`, `src/core/__init__.py:1-4`*

### Diagram: Matching State Flow and Book-keeping

```mermaid
graph TD
    sub5["Load Anchors"]
    sub6["Search Binary"]
    sub7["Floating Files Scope"]
    sub8["File Pinning"]

    sub5 -->|"MatchEngine._src_anchor_list src/core/matching_engine.py:25"| sub6
    sub6 -->|"MatchEngine._bin_anchor_list src/core/matching_engine.py:26"| sub7
    sub7 -->|"MatchEngine._floating_files src/core/matching_engine.py:17"| sub8
    sub8 -->|"MatchEngine.locatedFile src/core/matching_engine.py:134"| sub8
```
*Sources: `src/core/matching_engine.py:16-52`, `src/core/matching_engine.py:134-155`*

---

# Page: Matching Engine

# Matching Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/matching_engine.py](src/core/matching_engine.py)
- [src/matching_engine.py](src/matching_engine.py)

</details>



## Purpose and Scope

The Matching Engine is the core algorithmic component of Karta, responsible for locating open-source library functions within compiled binaries. It bridges source-level semantic representations (compiled from source files or configurations) with binary-level control flow graphs and features. 

The primary implementation resides in `KartaMatcher`, which extends the book-keeping foundation provided by `MatchEngine`. It orchestrates anchor matching, candidate score evaluation, constraint checking, and code propagation across floating files and isolated binary regions.

Sources: `[src/matching_engine.py:10-31]`, `[src/core/matching_engine.py:6-27]()`

---

## Core Architecture and Class Hierarchy

The matching architecture splits responsibilities between generic book-keeping (`MatchEngine`) and concrete Karta heuristic evaluation (`KartaMatcher`). 

```mermaid
classDiagram
    direction TB
    class MatchEngine {
        +logger logger
        +disas disas
        +dict function_matches
        +list src_functions_ctx
        +dict bin_functions_ctx
        +binMatched(ea)
        +matchedSrcIndices()
        +floatingBinFunctions()
        +floatingRepresentative()
        +markUnused(src_indices)
        +shrinkFloatingBinFunctions(lower_cut, upper_cut)
        +locatedFile(file_match)
        +loadAndMatchAnchors(anchors_config, manual_anchors_config)
    }

    class KartaMatcher {
        +list _match_round_candidates
        +dict _match_round_src_index
        +dict _match_round_bin_ea
        +list _match_round_losers
        +dict _matching_reasons
        +dict _src_external_functions
        +set _ext_unused_functions
        +dict _changed_functions
        +list _anchor_hints
        +dict _bin_suggested_names
        +criticalError()
        +declareMatch(src_index, func_ea, reason)
    }

    MatchEngine <|-- KartaMatcher : inherits
```
*Figure 1: Class hierarchy bridging abstract matching book-keeping (`MatchEngine`) to concrete Karta heuristics (`KartaMatcher`).*

Sources: `[src/matching_engine.py:10-31]`, `[src/core/matching_engine.py:6-52]()`

---

## The Matching Pipeline Algorithm

The Karta matching process executes in sequential phases: initialization, anchor matching, candidate generation, scoring, and iterative propagation.

```mermaid
graph TD
    sub: "Natural Language Space to Code Entity Space Mapping"
    A["InitializeMatchEngine"] --> B["MatchEngine.__init__"]
    B --> C["KartaMatcher.__init__"]
    C --> D["MatchEngine.loadAndMatchAnchors"]
    D --> E["KartaMatcher.declareMatch"]
    E --> F["MatchEngine.shrinkFloatingBinFunctions"]
    F --> G["KartaMatcher.updateHints"]
```
*Figure 2: Execution flow mapping high-level matching stages to corresponding class methods.*

### 1. Anchor Matching Phase
The engine begins by locating known, high-confidence functions (anchors) within the binary. Anchors are loaded via configuration files and matched against binary addresses (`bin_ea`). 
* `loadAndMatchAnchors` processes configuration lists and populates anchor tracking registers `[src/core/matching_engine.py:142-155]()`.
* Anchor matches are declared via `declareMatch` with specific reasons like `REASON_ANCHOR` or `REASON_MANUAL_ANCHOR` `[src/matching_engine.py:81-82]`.

### 2. Candidate Evaluation and Validation
When potential function matches are evaluated, `KartaMatcher.declareMatch` validates candidate consistency:
* It looks up the source context (`SourceContext`) and binary context (`BinaryContext`) `[src/matching_engine.py:83-86]()`.
* It verifies candidates using `SourceContext.isValidCandidate(bin_ctx)` unless the binary context is partial `[src/matching_engine.py:88]()`.
* If a match fails verification or violates assumptions, an `AssumptionException` is raised or the match is discarded `[src/matching_engine.py:89-90]()`.

Sources: `[src/matching_engine.py:72-128]`, `[src/core/matching_engine.py:142-155]()`

---

## State Management and Bookkeeping

`MatchEngine` and `KartaMatcher` maintain several internal dictionaries and sets to track matching rounds, candidates, and propagation history.

| State Attribute | Type | Description |
| :--- | :--- | :--- |
| `self.function_matches` | `dict` | Maps matched source indices to binary effective addresses (`src_index => bin_ea`) `[src/core/matching_engine.py:38]` |
| `self._bin_matched_ea` | `dict` | Reverse mapping of matched binary effective addresses to source indices or external contexts `[src/core/matching_engine.py:48]` |
| `self._match_round_candidates` | `list` | Active match records for the current matching round `[src/matching_engine.py:42]` |
| `self._changed_functions` | `dict` | Hints derived during the current round: `src_index => set of bin function eas` `[src/matching_engine.py:53]` |
| `self._floating_files` | `list` | Ordered list of currently unpinned source file representations (`FileMatch` instances) `[src/core/matching_engine.py:42]` |
| `self._src_unused_functions` | `set` | Indices of source functions identified as unused, inlined, or ifdeffed out `[src/core/matching_engine.py:43]` |

Sources: `[src/matching_engine.py:41-63]`, `[src/core/matching_engine.py:29-52]()`

---

## Error Handling and Critical Failures

The matching engine employs strict safety checks to prevent propagating corrupted state or false positives:
* **Critical Errors**: When an unrecoverable mismatch or structural assumption violation occurs, `criticalError()` logs the failure and immediately terminates execution via `sys.exit(1)` without exposing partial/corrupted results `[src/matching_engine.py:66-69]`.
* **False Positive Warnings**: If an unknown function (`sub_`, `nullsub_`, `j_`) or unmerged binary block is matched outside of anchor phases, the engine logs a warning indicating a potential false positive `[src/matching_engine.py:95-102]`.

Sources: `[src/matching_engine.py:65-102]()`

---

# Page: File Layer

# File Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/disassembler.md](docs/disassembler.md)
- [docs/file_layer.md](docs/file_layer.md)
- [src/core/file_layer.py](src/core/file_layer.py)
- [src/core/function_context.py](src/core/function_context.py)
- [src/disassembler/IDA/ida_cmd_api.py](src/disassembler/IDA/ida_cmd_api.py)
- [src/file_layer.py](src/file_layer.py)

</details>



The File Layer provides the core mechanism for source file boundary representation and maps compiled source files to binary locations within Karta. It serves as the foundation of Karta's location-driven matching strategy, allowing the engine to track which binary functions correspond to specific source files, maintain safety gaps, and manage contiguous match sequences.

The base file matching logic is defined in `src/core/file_layer.py` [src/core/file_layer.py:1-134](), while Karta-specific extensions and heuristic matching agents reside in `src/file_layer.py` [src/file_layer.py:1-114]().

Sources: `src/core/file_layer.py`, `src/file_layer.py`, `docs/file_layer.md` [docs/file_layer.md:1-11]()

---

## 1. Core Classes and Data Structures

Karta models file boundaries and match progressions through several key classes.

### `MatchSequence`
The `MatchSequence` class represents a geographic sequence of matched binary functions within a file [src/core/file_layer.py:14-26](). Because the list of binary functions within a file is dynamic, `MatchSequence` stores full `FunctionContext` references (`bin_lower_ctx` and `bin_upper_ctx`) rather than static array indices [src/core/file_layer.py:17-26]().

*   `__init__(bin_ctx)`: Initializes a sequence containing a single matched binary function [src/core/file_layer.py:28-35]().
*   `enlarge(bin_ctx, is_lower)`: Extends the sequence at the lower or upper boundary [src/core/file_layer.py:37-48]().
*   `merge(sequence, is_lower)`: Combines an adjacent match sequence into the current sequence [src/core/file_layer.py:49-60]().

### `FileMatch`
The `FileMatch` class (`src/core/file_layer.py`) tracks the state of a full source file during the matching process [src/core/file_layer.py:61-62](). 

*   Attributes include `name`, `located`, `valid`, source index ranges (`_src_index_start`, `_src_index_end`), candidate binary functions (`_bin_functions_ctx`), and match sequences (`_match_sequences`) [src/core/file_layer.py:64-85]().
*   During initialization (`__init__`), it calculates remaining unmatched sizes, binds candidate binary functions using `bin_ctx.linkFile(self)`, and identifies initial matched boundaries (`_lower_match_ctx`, `_upper_match_ctx`) [src/core/file_layer.py:87-134]().

### `FileMatcher`
Inheriting from `FileMatch` (`src/file_layer.py`), `FileMatcher` introduces advanced matching logic such as artifact extraction and neighbor analysis [src/file_layer.py:5-14]().

*   Extracts unique strings (`_unique_strings`) and numeric constants (`_unique_consts`) from source functions within the file scope [src/file_layer.py:30-48]().
*   Maintains neighbor maps (`_lower_neighbours`, `_upper_neighbours`) to track potential adjacent matches [src/file_layer.py:12-13]().
*   Implements `attemptMatches()` to resolve singletons, evaluate candidate validity via `src_ctx.isValidCandidate(singleton_ctx)`, and invoke scoring rules [src/file_layer.py:49-114]().

```mermaid
classDiagram
    class MatchSequence {
        +FunctionContext bin_lower_ctx
        +FunctionContext bin_upper_ctx
        +__init__(bin_ctx)
        +enlarge(bin_ctx, is_lower)
        +merge(sequence, is_lower)
    }

    class FileMatch {
        +str name
        +bool located
        +bool valid
        +int _src_index_start
        +int _src_index_end
        +list _bin_functions_ctx
        +list _match_sequences
        +__init__(name, src_index_start, src_index_end, fuzzy_bin_functions_ctx, bin_limit_lower, bin_limit_upper, src_scope, engine)
    }

    class FileMatcher {
        +set _unique_strings
        +set _unique_consts
        +dict _lower_neighbours
        +dict _upper_neighbours
        +attemptMatches() bool
    }

    FileMatch <|-- FileMatcher
    FileMatch --> MatchSequence : "contains"
```
Sources: `src/core/file_layer.py:14-134`, `src/file_layer.py:1-114`

---

## 2. File Boundary Representation and Ownership

Binary functions and source functions are mapped to each other through explicit ownership semantics defined in `src/core/function_context.py` and managed by `FileMatch` [src/core/file_layer.py:126-134]().

*   **Source Functions** are represented by `SrcFileFunction`, which holds a direct reference to its parent `FileMatch` instance [src/core/function_context.py:107-132]().
*   **Binary Functions** are represented by `BinFileFunction`, which maintains a `files` set of candidate `FileMatch` instances during the fuzzy phase, and a singular `file` attribute once ownership is locked [src/core/function_context.py:133-183]().
*   When `bin_ctx.linkFile(file_match)` is invoked the second time for a given file, total ownership is established, and all alternative candidate files are notified via `iter_file.remove(self)` [src/core/function_context.py:172-180]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SF["SourceFile: file.c"]
    end

    subgraph "CodeEntitySpace"
        FMATCH["FileMatch (src/core/file_layer.py)"]
        SRC_FN["SrcFileFunction (src/core/function_context.py)"]
        BIN_FN["BinFileFunction (src/core/function_context.py)"]
        MATCH_SEQ["MatchSequence (src/core/file_layer.py)"]
    end

    SF --> FMATCH
    FMATCH -->|"owns"| SRC_FN
    FMATCH -->|"links"| BIN_FN
    FMATCH -->|"contains"| MATCH_SEQ
```
Sources: `src/core/file_layer.py:126-134`, `src/core/function_context.py:107-191`

---

## 3. Matching Flow and Singleton Resolution

The `FileMatcher.attemptMatches()` routine controls how unassigned functions within a located file are matched [src/file_layer.py:49-55](). It handles distinct structural scenarios:

1.  **Full Singletons**: When remaining size equals `1` and exactly one active binary candidate remains, `FileMatcher` verifies hints and validity before declaring a match using `REASON_FILE_SINGLETON` [src/file_layer.py:67-78]().
2.  **Locked Bin Singletons**: When a single active binary candidate is locked between established matches, `FileMatcher` iterates over remaining source options, computes scores via `src_ctx.compare()`, applies neighbor bonuses, and declares the optimal match [src/file_layer.py:79-108]().
3.  **Sequence Scanning**: If neighbors are confirmed safe (`areNeighboursSafe()`), `FileMatcher` scans `_match_sequences` to propagate matches outward [src/file_layer.py:109-114]().

```mermaid
sequenceDiagram
    participant FM as "FileMatcher (src/file_layer.py)"
    participant ENG as "MatchEngine"
    participant BC as "BinFileFunction (src/core/function_context.py)"
    participant SC as "SourceCodeContext"

    FM->>FM: attemptMatches()
    FM->>BC: active_bins = [ctx for ctx in _bin_functions_ctx if ctx.active()]
    alt Full Singleton Match
        FM->>SC: isValidCandidate(singleton_ctx)
        SC-->>FM: True
        FM->>ENG: declareMatch(singleton_index, singleton_ctx.ea, REASON_FILE_SINGLETON)
    else Locked Bin Singleton Match
        FM->>SC: compare(singleton_ctx, logger)
        SC-->>FM: cur_score
        FM->>ENG: declareMatch(best_src_index, singleton_ctx.ea, REASON_FILE_SINGLETON)
    end
```
Sources: `src/file_layer.py:49-114`

---

## 4. Exception Handling

The file layer defines custom exception handling for internal validation errors. Specifically, `AssumptionException` is raised when internal state invariants—such as `_remain_size` failing to match the count of unmatched source options—are violated during matching operations [src/core/file_layer.py:5-8](), [src/file_layer.py:63-66]().

Sources: `src/core/file_layer.py:5-8]`, `src/file_layer.py:63-66`

---

# Page: Function Contexts

# Function Contexts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/file_layer.py](src/core/file_layer.py)
- [src/core/function_context.py](src/core/function_context.py)
- [src/function_context.py](src/function_context.py)

</details>



## Purpose and Scope
This page details the function context architecture in Karta (`src/core/function_context.py` and `src/function_context.py`). Function contexts provide standardized, canonical representations of source functions, binary functions, external functions, and binary fragments (islands). They encapsulate structural and artifact data (such as numeric constants, strings, and cross-references) to enable robust comparison between source files and disassembled binaries.

Sources: `src/core/function_context.py:1-191` [src/core/function_context.py:1-191](), `src/function_context.py:1-186` [src/function_context.py:1-186]()

---

## 1. Context Class Hierarchy
Karta models code chunks using an object-oriented hierarchy rooted at `CodeContext`. Every abstracted function or entity inherits from base classes that define matching state, indexing, and structural behavior.

*   `CodeContext`: Abstract base class representing any code chunk's canonical representation, tracking its `name` and matching state `match` [src/core/function_context.py:1-50]().
*   `MappedCodeContext`: Extends `CodeContext` to represent functions positioned within an indexed global array, adding an `index` attribute [src/core/function_context.py:51-68]().
*   `BinaryCodeContext`: Extends `MappedCodeContext` for binary code chunks (islands or full functions), introducing an effective address `ea` and methods for preprocessing and chunk verification (`isPartial`) [src/core/function_context.py:69-99]().
*   `SourceCodeContext`: Extends `MappedCodeContext` to represent source code functions with a `disable` method for inlined or ifdeffed-out code [src/core/function_context.py:100-106]().
*   `SrcFileFunction`: Couples a source function with its containing file (`FileMatch`) [src/core/function_context.py:107-132]().
*   `BinFileFunction`: Represents a binary function attempting to locate its source file, maintaining a set of candidate `FileMatch` instances (`files`) and a locked file assignment (`file`) [src/core/function_context.py:133-191]().
*   `ExternalFunction`: Describes a source-code perspective of an external function using match hints (`hints`) and references (`xrefs`) [src/function_context.py:6-82]().

Sources: `src/core/function_context.py:1-191` [src/core/function_context.py:1-191](), `src/function_context.py:6-82` [src/function_context.py:6-82]()

### Context Inheritance Architecture
```mermaid
graph TD
    CodeContext["CodeContext"] --> MappedCodeContext["MappedCodeContext"]
    CodeContext --> ExternalFunction["ExternalFunction"]
    MappedCodeContext --> BinaryCodeContext["BinaryCodeContext"]
    MappedCodeContext --> SourceCodeContext["SourceCodeContext"]
    MappedCodeContext --> SrcFileFunction["SrcFileFunction"]
    BinaryCodeContext --> BinFileFunction["BinFileFunction"]
```
Sources: `src/core/function_context.py:1-191` [src/core/function_context.py:1-191](), `src/function_context.py:6-82` [src/function_context.py:6-82]()

---

## 2. Comparable Contexts and Canonical Attributes
The `ComparableContext` class provides the canonical representation of code snippets and handles feature extraction and comparison mechanics [src/function_context.py:83-186]().

### Canonical Attributes
*   `consts`: A set of numeric constants extracted from the code chunk [src/function_context.py:83-93]().
*   `strings`: A set of string literals embedded or referenced [src/function_context.py:83-93]().
*   `calls`: A set of internal library or function calls [src/function_context.py:83-93]().
*   `externals`: A set of external function calls [src/function_context.py:83-93]().
*   `_const_ranks`: A dictionary mapping numeric constants to calculated specificity/rarity scores [src/function_context.py:83-93]().

### Comparison Heuristics
`ComparableContext` exposes static evaluation methods used by the matching engine:
*   `compareConsts(src_ctx, bin_ctx)`: Scores the intersection and symmetric differences of numeric constants, incorporating pre-calculated constant ranks (`_const_ranks`) and awarding bonuses for exact matches [src/function_context.py:135-158]().
*   `compareString(src_ctx, bin_ctx)`: Evaluates string matching, penalizing mismatches and rewarding string containment within function names [src/function_context.py:160-186]().

Sources: `src/function_context.py:83-186` [src/function_context.py:83-186]()

---

## 3. Function Matching and File Linkage Data Flow
Binary file functions (`BinFileFunction`) interact with source files (`FileMatch`) through explicit linking phases. When a binary function is evaluated, it transitions from floating candidates to file-owned contexts.

### File Linkage Flow
```mermaid
sequenceDiagram
    participant BinFileFunction as "BinFileFunction"
    participant FileMatch as "FileMatch"
    participant MatchEngine as "MatchEngine"

    MatchEngine->>BinFileFunction: "linkFile(file_match)"
    Note over BinFileFunction: "First invocation: adds file_match to self.files"
    BinFileFunction->>FileMatch: "Register candidate"
    MatchEngine->>BinFileFunction: "linkFile(file_match)"
    Note over BinFileFunction: "Second invocation: locks ownership to file_match"
    BinFileFunction->>FileMatch: "Remove other candidate files via expel()"
    BinFileFunction->>BinFileFunction: "selfCheck()"
```
Sources: `src/core/function_context.py:133-191` [src/core/function_context.py:133-191](), `src/core/file_layer.py:61-134` [src/core/file_layer.py:61-134]()

---

# Page: Configuration & Scoring Settings

# Configuration & Scoring Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/__init__.py](src/config/__init__.py)
- [src/config/libc_config.py](src/config/libc_config.py)
- [src/config/score_config.py](src/config/score_config.py)
- [src/config/utils.py](src/config/utils.py)

</details>



## Purpose & Scope

The `src/config` package provides global configuration variables, runtime paths, scoring heuristics, LibC function lists, and compiler-specific skip filters used across Karta's matching engine and analysis pipelines. This page details the implementation of these configuration modules (`utils.py`, `score_config.py`, `libc_config.py`) and how they govern matching parameters, GUI match reasons, and state initialization.

Sources: [src/config/__init__.py:1-4](), [src/config/utils.py:1-180]()

---

## Global Utilities and State Management (`src/config/utils.py`)

The `src/config/utils.py` module establishes foundational constants, runtime environment flags, GUI match reasons, and utility functions for managing config file paths and parsing file states.

### Key Globals and Initialization

Karta maintains operational state using global variables managed by `initUtils()` [src/config/utils.py:102-129](). These variables track the active disassembler layer, global logger, and parsed source file structures:

* `windows_config`: Boolean flag indicating whether the target binary is compiled for Windows [src/config/utils.py:66]().
* `matching_mode`: Boolean flag indicating whether the matching script is actively running [src/config/utils.py:67]().
* `global_logger`: Global logger instance linked to the disassembler log handler [src/config/utils.py:69]().
* `disas_layer`: Active disassembler API abstraction instance [src/config/utils.py:70]().
* `KartaException`: Custom exception class signaling that Karta cannot proceed with matching [src/config/utils.py:93-96]().

### File and Config Management Functions

* `constructConfigPath(library_name, library_version)`: Generates the JSON configuration file path based on library name, version, and architecture (`_windows` suffix if applicable) [src/config/utils.py:134-149]().
* `functionsToFile(file_name, contexts)`: Serializes a list of `FunctionContext` instances into a temporary JSON state file using `STATE_FILE_SUFFIX` [src/config/utils.py:151-161]().
* `parseFileStats(file_name, functions_config)`: Deserializes function configurations, accumulates artifact lists (`src_seen_consts`, `src_seen_strings`), and registers file mappings [src/config/utils.py:163-180]().

```mermaid
graph TD
    A["initUtils"] --> B["resetRatio"]
    A --> C["resetScoring"]
    A --> D["global_logger.linkHandler"]
    E["constructConfigPath"] --> F["isWindows"]
    G["functionsToFile"] --> H["c.serialize"]
    I["parseFileStats"] --> J["sourceContext.deserialize"]
```
Sources: [src/config/utils.py:66-180]()

---

## Scoring Configuration (`src/config/score_config.py`)

The `src/config/score_config.py` module defines numeric weights, thresholds, and boost factors used by the matching engine to evaluate function similarity and candidate pairings.

### Core Scoring Constants

* **Constants & Bit Boosts**: `NUM_BITS_IN_CONST = 32` [src/config/score_config.py:5](), `MIN_STR_SIZE = 4` [src/config/score_config.py:6](), `CONST_SPECIAL_VALUES = [0xFFFFFFFF, -1]` [src/config/score_config.py:7](), and specific boost factors (`CONST_BOOST_SPECIAL = 4`, `CONST_BOOST_BIT_FLAG = 6`) [src/config/score_config.py:8-9]().
* **Call & String Scores**: `CALL_COUNT_SCORE = 7` [src/config/score_config.py:11](), `MATCHED_CALL_SCORE = 3` [src/config/score_config.py:12](), `STRING_MATCH_SCORE = 4` [src/config/score_config.py:14](), `STRING_NAME_SCORE = 5` [src/config/score_config.py:16]().
* **Instruction & Block Scores**: `INSTR_COUNT_SCORE = 0.2` [src/config/score_config.py:17](), `INSTR_COUNT_THRESHOLD = 5` [src/config/score_config.py:18](), `BLOCK_MATCH_SCORE = 0.1` [src/config/score_config.py:22]().
* **Thresholds & Penalties**: `FUNC_HINT_SCORE = 20` [src/config/score_config.py:24](), `STATIC_VIOLATION_PENALTY = 20` [src/config/score_config.py:25](), `MINIMAL_MATCH_SCORE = 18.5` [src/config/score_config.py:33](), `MINIMAL_NEIGHBOUR_THRESHOLD = -150` [src/config/score_config.py:36]().

```mermaid
graph TD
    A["Score Evaluation"] --> B["STRING_MATCH_SCORE"]
    A --> C["CALL_COUNT_SCORE"]
    A --> D["INSTR_COUNT_SCORE"]
    A --> E["BLOCK_MATCH_SCORE"]
    B --> F["MINIMAL_MATCH_SCORE Threshold Check"]
    C --> F
    D --> F
    E --> F
```
Sources: [src/config/score_config.py:1-40]()

---

## LibC & Compiler Skip Configurations (`src/config/libc_config.py`)

The `src/config/libc_config.py` module defines standard C library function categories and platform-specific functions to skip during analysis.

### Function Categorization

* `libc_function_names`: Essential memory and string routines such as `memcpy`, `memset`, `strcmp`, `strlen`, `malloc`, and `free` [src/config/libc_config.py:6]().
* `libc_comp_function_names`: Common complementary routines such as `strtod`, `_setjmp`, `longjmp`, `qsort`, `fopen`, and `printf`-related or I/O helpers [src/config/libc_config.py:7]().
* `libc_functions`: Union of `libc_function_names` and `libc_comp_function_names` [src/config/libc_config.py:8]().

### Platform-Specific Skip Filters

* `gcc_skip_functions`: Includes math routines (`pow`, `exp`, `sqrt`, `floor`) and `__stack_chk_fail` [src/config/libc_config.py:10-11]().
* `windows_skip_functions`: Includes MSVC-specific helpers like `_allmul`, `___security_cookie`, `_assert_fail`, and `_alloca_probe` [src/config/libc_config.py:13-14]().
* `skip_function_names`: Combined list of `gcc_skip_functions` and `windows_skip_functions` [src/config/libc_config.py:16]().

```mermaid
graph TD
    A["libc_functions"] --> B["libc_function_names"]
    A --> C["libc_comp_function_names"]
    D["skip_function_names"] --> E["gcc_skip_functions"]
    D --> F["windows_skip_functions"]
```
Sources: [src/config/libc_config.py:1-16]()

---

## GUI Match Reasons and Parameters

Karta associates match rationales with UI feedback and reporting. `src/config/utils.py` defines `GUI_MATCH_REASONS` containing constants such as:

* `REASON_MANUAL_ANCHOR` ("Manual Anchor - matched by the user") [src/config/utils.py:31]()
* `REASON_ANCHOR` ("Anchor - Complex unique string / const") [src/config/utils.py:32]()
* `REASON_NEIGHBOUR` ("Neighbour matching") [src/config/utils.py:35]()
* `REASON_SCORE` ("Score-based Matching") [src/config/utils.py:42]()

These reasons are rendered in the GUI alongside color codes like `GUI_COLOR_GREEN` (`0x3C8E38`) [src/config/utils.py:57]() to distinguish high-confidence anchors from heuristic score matches.

Sources: [src/config/utils.py:28-61]()

---

# Page: Source Analysis & Config Compilation

# Source Analysis & Config Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/Compiling a configuration.md](docs/Compiling a configuration.md)
- [docs/Supporting a new library.md](docs/Supporting a new library.md)
- [src/karta_analyze_src.py](src/karta_analyze_src.py)

</details>



## Purpose & Scope

The **Source Analysis & Config Compilation** subsystem is responsible for translating compiled open-source libraries into structured, version-specific JSON configuration files used by Karta's matching engine [docs/Compiling a configuration.md:21-24](). Because Karta is a source-code assisted matching framework, it requires precise structural definitions of libraries—including function call graphs, file boundaries, and anchors—derived directly from compiled artifacts (`.o`, `.obj`, `.a`, or `.lib` files) [docs/Compiling a configuration.md:8-11]().

This parent page provides a high-level overview of the compilation pipeline, per-file analysis, archive parsing, and the resulting configuration storage format. For in-depth technical mechanics, refer to the child sections linked below:
- [karta_analyze_src Pipeline](#4.1) — Covers the CLI orchestrator script, archive and object file scanning, anchor selection, and final JSON output generation.
- [Per-File Analysis and Archive Parsing](#4.2) — Covers `analyze_src_file.py` state file generation and `ar_parser.py` static library parsing.
- [Configs and Compilation Guidelines](#4.3) — Covers the `configs/*.json` schema structure and `compilations/*.txt` build flag instructions.

```mermaid
graph TD
    sub-title["Compilation Pipeline Overview"]
    SourceArtifacts["StaticLibraryAndObjectFiles"] -->|locateFiles| Orchestrator["karta_analyze_src.py"]
    Orchestrator -->|getArchiveFiles| ArchiveParser["ar_parser.py"]
    Orchestrator -->|createDatabaseAndExecute| Disassembler["ida_cmd_api.IdaCMD"]
    Disassembler -->|emitState| StateFiles["StateJSONFiles"]
    StateFiles -->|parseFileStatsAndResolve| FunctionContexts["function_context.py"]
    FunctionContexts --> OutputConfig["JSONConfigs_configs_json"]
```
Sources: [src/karta_analyze_src.py:1-155](), [docs/Compiling a configuration.md:8-52]()

---

## 4.1. karta_analyze_src Pipeline

The pipeline is coordinated by `src/karta_analyze_src.py`, which acts as the primary command-line interface for compiling library configurations [docs/Compiling a configuration.md:16-24](). It accepts a target library name, version string, and a set of directories or static library archives [docs/Compiling a configuration.md:26-31](). 

The script iterates through archive members or directory listings using `locateFiles()`, invokes the disassembler backend to analyze individual object files, collects per-file metrics, resolves unknown cross-file references via `resolveUnknowns()`, and compiles the aggregate data into a versioned JSON config [src/karta_analyze_src.py:28-154]().

For details, see [karta_analyze_src Pipeline](#4.1).

Sources: [src/karta_analyze_src.py:28-154](), [docs/Compiling a configuration.md:16-38]()

---

## 4.2. Per-File Analysis and Archive Parsing

To process compiled libraries accurately, Karta must inspect individual translation units and unpack static archives [docs/Compiling a configuration.md:8-11](). Archive parsing is handled by `ar_parser.py` to extract member file lists from Unix static archives (`.a`) or compatible formats [src/karta_analyze_src.py:3](). 

Each object file is loaded into a disassembler database where helper scripts analyze functions, calculate metrics, and serialize intermediate state data [src/karta_analyze_src.py:48-56](). These state files are then read back by `karta_analyze_src.py` to construct unified function contexts [src/karta_analyze_src.py:129-144]().

For details, see [Per-File Analysis and Archive Parsing](#4.2).

Sources: [src/karta_analyze_src.py:3](), [src/karta_analyze_src.py:48-144]()

---

## 4.3. Configs and Compilation Guidelines

The ultimate output of the analysis pipeline is a structured JSON configuration file stored under the `configs/` directory, named according to the library and version [docs/Compiling a configuration.md:50-52](). These configurations supply the knowledge base required by Karta's matcher at runtime.

Additionally, because reproducible builds are critical for accurate anchor generation, developers maintain build documentation under `compilations/*.txt` specifying exact compiler flags, environment setups, and configuration options [docs/Supporting a new library.md:7]().

For details, see [Configs and Compilation Guidelines](#4.3).

```mermaid
graph TD
    sub-title["Analysis Subsystem Architecture"]
    CLI["karta_analyze_src.py"] --> ArchiveParser["ar_parser.py"]
    CLI --> DisasCmd["ida_cmd_api.IdaCMD"]
    DisasCmd --> StateFile["StateJSONFile"]
    StateFile --> ParseStats["parseFileStats"]
    ParseStats --> Resolve["resolveUnknowns"]
    Resolve --> OutputConfig["configs_json_files"]
```
Sources: [src/karta_analyze_src.py:28-154](), [docs/Compiling a configuration.md:50-52](), [docs/Supporting a new library.md:7]()

---

# Page: karta_analyze_src Pipeline

# karta_analyze_src Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/karta_analyze_src.py](src/karta_analyze_src.py)

</details>



## Purpose and Scope

The `karta_analyze_src` pipeline acts as the command-line orchestrator responsible for scanning compiled open-source library files (such as object files `*.o` / `*.obj` or static archives `*.ar`), running disassembly and per-file analysis scripts, resolving cross-file reference unknowns, selecting library anchors, and compiling the final JSON configuration artifact used by the Karta matching engine. 

The core implementation resides in `[src/karta_analyze_src.py:1-155]()`.

Sources: `[src/karta_analyze_src.py:1-155]()`

---

## Architecture & CLI Orchestration

The pipeline coordinates multiple subsystems including disassembler factories, archive parsers, elementals (such as `Prompter` and `ProgressBar`), and function context handlers (`SourceContext`, `BinaryContext`, `IslandContext`). 

```mermaid
graph TD
    CLI["karta_analyze_src.py"] -->|Calls| AF["locateFiles()"]
    AF -->|Walks bin_dir| OB["Compiled Objects (*.o/*.obj)"]
    CLI -->|Calls| AL["analyzeLibrary()"]
    AL -->|Iterates archives/dirs| AN["analyzeFile()"]
    AN -->|Invokes disassembler| DC["disas_cmd.createDatabase()"]
    DC -->|Executes script| SP["SCRIPT_PATH"]
    AN -->|Produces state file| SF["STATE_FILE_SUFFIX JSON"]
    AL -->|Reads and parses| PFS["parseFileStats()"]
    AL -->|Calls| RU["resolveUnknowns()"]
    RU -->|Updates| SFC["src_functions_ctx"]

    sub5["Sources: [src/karta_analyze_src.py:28-155]()"]
```
*Figure 1: High-level architectural flow of the `karta_analyze_src` pipeline.*

Sources: `[src/karta_analyze_src.py:28-155]()`

---

## Key Functions and Implementation Details

### File Location and Filtering: `locateFiles`
The `locateFiles` function traverses the target binary directory (`bin_dir`) to discover compiled object files [src/karta_analyze_src.py:28-47](). If a specific `file_list` filter is provided (e.g., extracted via archive parsing), it intersects available files with the filter list; otherwise, it filters by the target file suffix (`.o` or `.obj`) [src/karta_analyze_src.py:39-46]().

```python
def locateFiles(bin_dir, file_list, suffix):
    ...
```
*   **Parameters**: `bin_dir` (path), `file_list` (optional collection of filenames), `suffix` (`"o"` or `"obj"`).
*   **Yields**: `(abs_path, compiled_file)` tuples.

Sources: `[src/karta_analyze_src.py:28-47]()`

### Single-File Analysis: `analyzeFile`
The `analyzeFile` function interfaces with the global disassembler command handler (`disas_cmd`) to instantiate a temporary database for a given object file and execute the downstream analysis script (`SCRIPT_PATH`) [src/karta_analyze_src.py:48-57]().

```python
def analyzeFile(full_file_path, is_windows):
    database_path = disas_cmd.createDatabase(full_file_path, is_windows)
    disas_cmd.executeScript(database_path, SCRIPT_PATH)
```
*   **Parameters**: `full_file_path` (absolute path to object file), `is_windows` (boolean flag for Windows COFF objects).

Sources: `[src/karta_analyze_src.py:48-57]()`

### Cross-Reference Resolution: `resolveUnknowns`
Once individual file statistics are loaded, `resolveUnknowns` iterates through all collected source function contexts (`src_functions_ctx`) to resolve unresolved function calls (`unknown_funcs`) and function pointer references (`unknown_fptrs`) against the global set of known source functions (`src_functions_list`) [src/karta_analyze_src.py:58-69]().

```python
def resolveUnknowns():
    global src_functions_ctx
    for src_func_index, src_func_ctx in enumerate(src_functions_ctx):
        for resolved_call in src_func_ctx.unknown_funcs & set(src_functions_list):
            src_func_ctx.recordCall(resolved_call)
            ...
```

Sources: `[src/karta_analyze_src.py:58-69]()`

### Library Orchestration Loop: `analyzeLibrary`
The `analyzeLibrary` function drives the primary execution loop [src/karta_analyze_src.py:70-155](). It handles environment verifications (such as checking IDA compatibility with spaces in file paths) [src/karta_analyze_src.py:89-92](), manages progress bar rendering via `ProgressBar` when file counts exceed `PROGRESS_BAR_THRESHOLD` [src/karta_analyze_src.py:109-113](), and parses state output JSON files generated by individual analysis runs [src/karta_analyze_src.py:129-144]().

```mermaid
graph TD
    Start["analyzeLibrary()"] --> CheckAr{"ignore_archive?"}
    CheckAr -- Yes --> RangeBins["Range over bin_dirs"]
    CheckAr -- No --> ParseAr["getArchiveFiles(compiled_ar)"]
    RangeBins --> LoopFiles["locateFiles()"]
    ParseAr --> LoopFiles
    LoopFiles --> ProgressCheck{"len(archive_files) >= 25?"}
    ProgressCheck -- Yes --> StartBar["ProgressBar.start()"]
    ProgressCheck -- No --> NoBar["None"]
    StartBar --> IterFiles["For each file: analyzeFile()"]
    NoBar --> IterFiles
    IterFiles --> LoadJSON["Open full_file_path + STATE_FILE_SUFFIX"]
    LoadJSON --> ParseStats["parseFileStats(json.load(fd))"]
    ParseStats --> FinishBar["ProgressBar.finish()"]
    FinishBar --> CallResolve["resolveUnknowns()"]

    sub5["Sources: [src/karta_analyze_src.py:70-155]()"]
```
*Figure 2: Data flow and execution steps inside `analyzeLibrary`.*

Sources: `[src/karta_analyze_src.py:70-155]()`

---

# Page: Per-File Analysis and Archive Parsing

# Per-File Analysis and Archive Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analyze_src_file.py](src/analyze_src_file.py)
- [src/ar_parser.py](src/ar_parser.py)

</details>



This page details the implementation of individual source file analysis and static library archive parsing within the Karta configuration compilation pipeline. It covers `src/analyze_src_file.py`, which orchestrates the extraction of function contexts from compiled objects, and `src/ar_parser.py`, which parses Unix (`.ar`) and Windows (`.lib`) archive files into ordered lists of object files.

---

## 1. Per-File Source Analysis (`src/analyze_src_file.py`)

The script `src/analyze_src_file.py` acts as a per-file analyzer that runs inside a disassembler environment (such as IDA Pro) to inspect individual compiled object files or source files. It extracts function characteristics, marks functions as static or exported, and serializes the resulting contexts.

### Initialization and Setup
Upon execution, `src/analyze_src_file.py` initializes logging and creates a disassembler handler using `createDisassemblerHandler()` [src/analyze_src_file.py:35](). It sets up utility functions via `initUtils()` [src/analyze_src_file.py:41]() and registers core context classes (`SourceContext`, `BinaryContext`, `IslandContext`) via `registerContexts()` [src/analyze_src_file.py:43]().

### The `analyzeFile()` Workflow
The main analysis routine `analyzeFile()` [src/analyze_src_file.py:8-30]() performs the following operations:
1. Retrieves the disassembler instance and checks if the input file has a `.obj` extension [src/analyze_src_file.py:10-14](). If so, it activates Windows mode via `setWindowsMode()` [src/analyze_src_file.py:16]().
2. Fetches the list of exported symbols using `disas.exports()` [src/analyze_src_file.py:18]().
3. Iterates through all segments in the binary, filtering specifically for segments containing `.text` [src/analyze_src_file.py:19-21]().
4. For each function inside the `.text` segment, it invokes `disas.analyzeFunction(function_ea, True)` to build a `SourceContext` [src/analyze_src_file.py:22-23]().
5. Compares the function name against the exported symbols list; if the function is not exported, it calls `src_ctx.markStatic()` [src/analyze_src_file.py:25-26]().
6. Appends the context to a list and serializes them to disk using `functionsToFile()` [src/analyze_src_file.py:27-28]().

```mermaid
graph TD
    Start["Start Execution"] --> Init["createDisassemblerHandler & initUtils"]
    Init --> Reg["registerContexts SourceContext BinaryContext IslandContext"]
    Reg --> CheckWin["disas.inputFile ends with .obj"]
    CheckWin -->|Yes| WinMode["setWindowsMode"]
    CheckWin -->|No| ScanSeg["Iterate segments for .text"]
    WinMode --> ScanSeg
    ScanSeg --> LoopFunc["disas.segmentFunctions"]
    LoopFunc --> AnalFunc["disas.analyzeFunction function_ea True"]
    AnalFunc --> CheckExp["src_ctx.name in disas.exports"]
    CheckExp -->|No| MarkStat["src_ctx.markStatic"]
    CheckExp -->|Yes| AddCtx["Append to contexts list"]
    MarkStat --> AddCtx
    AddCtx --> Save["functionsToFile disas.inputFile contexts"]
    Save --> Exit["disas.exit"]

    Sources: src/analyze_src_file.py:10-51
```

Sources: `src/analyze_src_file.py:1-52`

---

## 2. Static Library Archive Parsing (`src/ar_parser.py`)

The `src/ar_parser.py` module provides archive parsing capabilities to extract the names and order of compiled object files contained within static libraries (`.ar` files on Unix and `.lib` files on Windows).

### Archive Format Handling
The core function `getArchiveFiles(ar_path)` [src/ar_parser.py:1-40]() reads the archive file in binary mode and branches based on whether the file extension is `.lib` (Windows) or `.ar` (Unix).

1. **Signature Verification**: It verifies the archive starts with the standard Unix archive magic header `!<arch>\n` [src/ar_parser.py:14]().
2. **Unix Archive Parsing (`.ar`)**: It splits the archive content using the archive record separator `b"\x60\x0A"` [src/ar_parser.py:20](). For each part, it verifies length constraints and extracts object filenames ending with `.o` [src/ar_parser.py:22-29]().
3. **Windows Library Parsing (`.lib`)**: When `is_windows` is true, it searches for `.obj` markers within the record parts, splitting and isolating the object file basenames [src/ar_parser.py:31-35]().
4. **Deduplication**: Valid and non-empty names are decoded to UTF-8 and appended to an ordered list of archive members without duplication [src/ar_parser.py:37-38]().

```mermaid
graph TD
    StartGet["getArchiveFiles ar_path"] --> Open["Open ar_path in rb mode"]
    Open --> CheckSig["Read 8 bytes == b'!<arch>\n'"]
    CheckSig --> ReadContent["Read remaining archive content"]
    ReadContent --> Split["Split content by b'\x60\x0A'"]
    Split --> Branch{"is_windows .lib"}
    
    Branch -->|False Unix| UnixParse["Verify length >= 58, extract name before '/' ending with .o"]
    Branch -->|True Windows| WinParse["Find .obj, extract base filename ending with .obj"]
    
    UnixParse --> Filter["Check name not in names and len > 0"]
    WinParse --> Filter
    Filter --> Append["Append decoded UTF-8 name"]
    Append --> Return["Return ordered names list"]

    Sources: src/ar_parser.py:1-40
```

Sources: `src/ar_parser.py:1-41`

---

# Page: Configs and Compilation Guidelines

# Configs and Compilation Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [compilations/OpenSSL.txt](compilations/OpenSSL.txt)
- [compilations/libpng.txt](compilations/libpng.txt)
- [compilations/libtiff.txt](compilations/libtiff.txt)
- [compilations/libvpx.txt](compilations/libvpx.txt)
- [compilations/zlib.txt](compilations/zlib.txt)
- [configs/OpenSSL_1.0.1j.json](configs/OpenSSL_1.0.1j.json)
- [configs/libpng_1.2.29.json](configs/libpng_1.2.29.json)
- [configs/libtiff_4.0.8.json](configs/libtiff_4.0.8.json)
- [configs/libtiff_4.0.8_windows.json](configs/libtiff_4.0.8_windows.json)
- [configs/zlib_1.2.11.json](configs/zlib_1.2.11.json)
- [configs/zlib_1.2.3.json](configs/zlib_1.2.3.json)
- [docs/Compiling a configuration.md](docs/Compiling a configuration.md)
- [docs/Supporting a new library.md](docs/Supporting a new library.md)

</details>



## Purpose and Scope

This page provides full technical specifications for Karta's pre-compiled library configuration files (`configs/*.json`) and build flag guidelines (`compilations/*.txt`). These artifacts form the core reference database that the `KartaMatcher` uses to perform location-driven binary matching against open-source libraries. Understanding their structure is required when adding support for new library versions or custom compilation profiles.

Sources: `[docs/Compiling a configuration.md:1-13](), [docs/Supporting a new library.md:1-8]()`

---

## 1. Configuration JSON Schema (`configs/*.json`)

Each compiled library configuration file is stored in the `configs/` directory and named following the convention `<lib-name>_<version>.json` (e.g., `zlib_1.2.3.json`, `OpenSSL_1.0.1j.json`). These files map source file boundaries, function characteristics, cryptographic constants, control flow structures, and anchoring indices.

### Root-Level JSON Structure

At the root level, a Karta configuration object contains exactly two primary keys:
1. `"Anchors (Src Index)"`: A list of integer indices representing selected anchor functions in the source index array. These functions exhibit high uniqueness and serve as reliable initial alignment points for the matching algorithm.
2. `"Files"`: A dictionary mapping compiled object file names (e.g., `adler32.o`, `crypto\aes\aes_cbc.o`) to arrays of function metadata dictionaries.

```json
{
  "Anchors (Src Index)": [72, 11],
  "Files": {
    "adler32.o": [
      {
        "Function Name": "adler32",
        "Instruction Count": 358,
        "Stack Frame Size": 24,
        "Hash": "c74ed1d8e59f2c8e7545a04e1d892b94",
        "Is Static": false,
        "Numeric Consts": [0, 1, 2, 5551, 65521],
        "Strings": [],
        "Calls": [],
        "Unknown Functions": [],
        "Unknown Globals": [],
        "Code Block Sizes": [115, 113, 20, 20],
        "Call Order": {}
      }
    ]
  }
}
```
Sources: `[configs/zlib_1.2.3.json:1]()`

### Function Metadata Attributes

Each function entry within a file object contains the feature metrics extracted during source analysis:

| Key | Type | Description |
| :--- | :--- | :--- |
| `Function Name` | `string` | Canonical symbol name of the function in the source base. |
| `Instruction Count` | `int` | Total instruction count emitted by the compiler for the function. |
| `Stack Frame Size` | `int` | Size of the local stack frame allocated by the function prologue. |
| `Hash` | `string` | Structural hash representing the instruction block makeup. |
| `Is Static` | `bool` | Boolean flag indicating internal (`static`) linkage. |
| `Numeric Consts` | `list[int]` | Immediate numeric constants utilized within the function body. |
| `Strings` | `list[str]` | Literal string references embedded in the function context. |
| `Calls` | `list[str]` | Names of other internal functions called by this routine. |
| `Unknown Functions` | `list[str]` | External or unresolved function references (e.g. libc calls). |
| `Unknown Globals` | `list[str]` | External global variable references. |
| `Code Block Sizes` | `list[int]` | Sorted sizes of individual basic blocks comprising the CFG. |
| `Call Order` | `dict` | Sequence and nested dependency tree of intra-procedural calls. |

Sources: `[configs/zlib_1.2.3.json:1-30], [configs/OpenSSL_1.0.1j.json:1]()`

```mermaid
graph TD
    Root["Root JSON Object"] --> Anchors["Anchors (Src Index)"]
    Root --> Files["Files Dictionary"]
    Files --> FileObj["Object File e.g. adler32.o"]
    FileObj --> FuncList["Function Metadata List"]
    FuncList --> FuncDict["Function Dict Record"]
    
    FuncDict --> FN["Function Name"]
    FuncDict --> IC["Instruction Count"]
    FuncDict --> Hash["Hash & Stack Frame"]
    FuncDict --> Consts["Numeric Consts & Strings"]
    FuncDict --> Calls["Calls & Call Order"]
    FuncDict --> Blocks["Code Block Sizes"]

    subgraph "Code Entity Space"
        FuncDict
        FN
        IC
        Hash
    end

    subgraph "Natural Language Space"
        Root
        Anchors
        Files
    end
```
*Diagram 1: Bridging configuration serialization schema (Natural Language Space) to internal function representation structures (Code Entity Space).*

Sources: `[configs/zlib_1.2.3.json:1]()`

---

## 2. Compilation Guidelines & Build Flags (`compilations/*.txt`)

Because Karta relies on structural source-to-binary correlation, standard compiler optimizations (such as aggressive function inlining, link-time code reordering, or builtin substitution) can drastically alter basic block layouts and obfuscate function boundaries. To ensure consistent feature extraction, each supported library includes a build guide in the `compilations/` directory.

### Build Flag Profiles

Compilation guide files (e.g., `compilations/zlib.txt`, `compilations/libtiff.txt`) document the precise configuration commands, preprocessor definitions, and optimization flags used to build the reference `.a` / `.lib` and `.o` / `.obj` artifacts.

#### Example: `compilations/zlib.txt`
```text
1. Executed the default configure script
2. Added flags to avoid inlining: -O0 -fno-inline-functions -fno-builtin
3. Compiled to 32 bits: -m32

Overall the added Makefile flags were:
CFLAGS ==> -O0 -m32 -fno-inline-functions -fno-builtin
```
Sources: `[compilations/zlib.txt:1-6]()`

#### Example: `compilations/libtiff.txt`
```text
Linux:
======
1. Executed the default configure script
2. Added flags to avoid inlining: -O0 -fno-inline-functions -fno-builtin
3. Compiled to 64 bits: no change needed

Overall the added Makefile flags were:
CFLAGS ==> -O0 -fno-inline-functions -fno-builtin

Windows:
========
1. Added flags to avoid inlining: /Ob0
2. Added flags to compile with symbols: /Zi
3. Added flags to disable asserts: /DNDEBUG

Overall the added nmake.opt flags were:
OPTFLAGS ==> /DNDEBUG /Ob0 /Zi
```
Sources: `[compilations/libtiff.txt:1-18]()`

### Summary of Recommended Build Constraints

| Target OS | Optimization Flag | Inlining Control | Symbol Generation | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| **Linux (GCC/Clang)** | `-O0` or `-O1` | `-fno-inline-functions -fno-builtin` | `-g` (default during object build) | Preserves explicit function boundaries and prevents compiler builtin transformations. |
| **Windows (MSVC)** | `/Od` or `/Ob0` | `/Ob0` (disable inline expansion) | `/Zi` (Program Database) | Maintains stack frame layouts and prevents collapsing small helper routines. |

Sources: `[compilations/zlib.txt:1-6], [compilations/libtiff.txt:1-18], [compilations/libvpx.txt:1-5]()`

```mermaid
graph TD
    SourceCode["Source Code Repository"] --> Configure["Build Configuration & Makefiles"]
    Configure --> ApplyFlags["Apply Compilation Guidelines e.g. compilations/zlib.txt"]
    
    ApplyFlags --> LinuxBuild["Linux: -O0 -fno-inline-functions"]
    ApplyFlags --> WinBuild["Windows: /Ob0 /Zi /DNDEBUG"]
    
    LinuxBuild --> ArtifactsLinux["Static Library (.a) & Object Files (.o)"]
    WinBuild --> ArtifactsWin["Static Library (.lib) & Object Files (.obj)"]

    subgraph "Compilation Pipeline Space"
        ApplyFlags
        LinuxBuild
        WinBuild
    end
```
*Diagram 2: Mapping build instructions from `compilations/*.txt` guidelines to target object artifacts.*

Sources: `[compilations/zlib.txt:1-6], [compilations/libtiff.txt:1-18], [docs/Compiling a configuration.md:1-13]()`

---

## 3. Compilation Pipeline Orchestration (`karta_analyze_src.py`)

Configuration files are generated automatically by running the `karta_analyze_src.py` orchestrator. This utility scans compiled object directories and archive files, initializes the disassembler backend, extracts canonical function signatures, selects anchor points, and serializes the result into the `configs/` directory.

### CLI Usage and Arguments

```bash
python karta_analyze_src.py [-h] [-D] [-N] [-W] lib-name lib-version dir archive [dir archive ...]
```

* `lib-name`: Case-sensitive name of the target library (e.g., `zlib`, `OpenSSL`).
* `lib-version`: Version identifier string recognized by Karta seekers.
* `dir`: Directory path containing compiled object files (`*.o` or `*.obj`).
* `archive`: Path to the static library archive (`*.a` or `*.lib`).
* `--no-archive` (`-N`): Skip archive dependency and extract directly from all object files in the directory.
* `--windows` (`-W`): Signal that objects were compiled under a Windows toolchain (adjusts symbol mangling and path separators).

Sources: `[docs/Compiling a configuration.md:14-38]()`

```mermaid
graph TD
    CLI["karta_analyze_src.py CLI Entrypoint"] --> LoadArgs["Parse Library Name, Version, Dirs, Archives"]
    LoadArgs --> InitDisas["Initialize Disassembler Backend / IDA"]
    InitDisas --> ScanObjs["Scan .o / .obj Files and Static Archive (.a/.lib)"]
    ScanObjs --> ExtractMeta["Extract Function Contexts & Signatures"]
    ExtractMeta --> SelectAnchors["Select High-Confidence Anchor Indices"]
    SelectAnchors --> SerializeJSON["Serialize to configs/lib_version.json"]

    subgraph "Analysis Pipeline Entities"
        CLI
        InitDisas
        ScanObjs
        ExtractMeta
        SelectAnchors
        SerializeJSON
    end
```
*Diagram 3: Execution pipeline of `karta_analyze_src.py` from raw object files to JSON configuration generation.*

Sources: `[docs/Compiling a configuration.md:14-53]()`

---

## Sources

* `.gitignore`
* `docs/Compiling a configuration.md`
* `configs/zlib_1.2.3.json`
* `configs/OpenSSL_1.0.1j.json`
* `configs/libpng_1.2.29.json`
* `configs/zlib_1.2.11.json`
* `configs/libtiff_4.0.8.json`
* `docs/Supporting a new library.md`
* `compilations/zlib.txt`
* `configs/libtiff_4.0.8_windows.json`
* `compilations/libtiff.txt`
* `compilations/libvpx.txt`

---

# Page: Library Fingerprints (src/libs)

# Library Fingerprints (src/libs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libs/__init__.py](src/libs/__init__.py)
- [src/libs/icu.py](src/libs/icu.py)
- [src/libs/lib_factory.py](src/libs/lib_factory.py)
- [src/libs/libjpeg.py](src/libs/libjpeg.py)
- [src/libs/libvpx.py](src/libs/libvpx.py)

</details>



The `src/libs` package implements Karta's library identification and version fingerprinting architecture [src/libs/__init__.py:1-19](). It provides a extensible framework of "Seekers" that inspect binary strings and metadata to detect the presence of open-source and closed-source libraries, determine their exact versions, and supply initialization handles to the matching engine.

---

## Seeker Template & Factory

Karta uses an abstract base class pattern combined with a dynamic registration factory to manage library identifiers. The `Seeker` base class defines the standard interface that every library module must implement, including methods for searching binary strings (`searchLib`) and extracting version identifiers (`identifyVersions`).

To make a library discoverable by the Karta identifier workflow, individual seeker classes register themselves with the global library factory via `lib_factory.registerLibrary()` [src/libs/lib_factory.py:7-16] or the `Seeker.register()` helper. The factory maintains a mapping from unique library names to their corresponding initialization handles [src/libs/lib_factory.py:5-24]().

```mermaid
graph TD
    sub51["Seeker Architecture"]
    sub51 --> Factory[""libraries_factory" [src/libs/lib_factory.py:5]"]
    sub51 --> Base[""Seeker" Base Class [src/libs/__init__.py:1]"]
    Base --> Subclasses[""icuSeeker" / "LibJPEGSeeker" [src/libs/icu.py:3, src/libs/libjpeg.py:4]"]
    Subclasses -->|Register| Factory
```

For detailed specifications on the base API, method overrides, and lookup mechanisms, see [Seeker Template & Factory](#5.1).

*Sources:* [src/libs/__init__.py:1-2](), [src/libs/lib_factory.py:1-24]()

---

## Supported Open-Source Libraries

The `src/libs` directory houses a comprehensive catalog of seekers tailored to popular open-source libraries, such as `libpng`, `zlib`, `openssl`, `libxml2`, `icu`, `libjpeg`, and `libvpx` [src/libs/__init__.py:4-17](). Each seeker employs library-specific heuristics—such as searching for distinctive copyright strings, anchor paths, configuration markers, or formatting patterns within the binary's string table—to locate library instances and parse their version strings.

For example, `icuSeeker` scans for the presence of `"ICU_TIMEZONE_FILES_DIR"` and evaluates neighboring strings for version patterns [src/libs/icu.py:19-38](), while `libvpxSeeker` checks for decoder prefix markers like `"WebM Project VP8 Decoder v"` [src/libs/libvpx.py:9-34]().

```mermaid
graph TD
    sub52["Open-Source Catalog"]
    sub52 --> ICU[""icuSeeker" [src/libs/icu.py:3]"]
    sub52 --> JPEG[""LibJPEGSeeker" [src/libs/libjpeg.py:4]"]
    sub52 --> VPX[""libvpxSeeker" [src/libs/libvpx.py:3]"]
    ICU -->|Matches| StrICU[""ICU_TIMEZONE_FILES_DIR" [src/libs/icu.py:19]"]
    JPEG -->|Matches| StrJPEG["", Thomas G. Lane, Guido Vollbeding [src/libs/libjpeg.py:10]"]
    VPX -->|Matches| StrVPX[""WebM Project VP8 Decoder v" [src/libs/libvpx.py:9]"]
```

For a complete catalog of supported libraries, detection heuristics, and version parsing strategies, see [Supported Open-Source Libraries](#5.2).

*Sources:* [src/libs/__init__.py:4-17](), [src/libs/icu.py:3-61](), [src/libs/libjpeg.py:4-69](), [src/libs/libvpx.py:3-62]()

---

## Closed-Source Libraries & Adding New Ones

In addition to open-source components, Karta supports specialized handling for proprietary or closed-source libraries through dedicated seekers like the Treck TCP/IP stack seeker (`treck`) [src/libs/__init__.py:18-19](). Because closed-source libraries lack easily accessible source code trees or standard configuration scripts, fingerprinting them often relies on structural byte patterns, unique error strings, or control-flow signatures.

Developers can extend Karta by writing custom seekers that inherit from `Seeker`, implementing the required search and version identification methods, and registering them with the library factory.

For guidance on implementing closed-source detectors, documentation guidelines, and step-by-step instructions for adding a new library, see [Closed-Source Libraries & Adding New Ones](#5.3).

*Sources:* [src/libs/__init__.py:18-19]()

---

# Page: Seeker Template & Factory

# Seeker Template & Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libs/lib_factory.py](src/libs/lib_factory.py)
- [src/libs/lib_template.py](src/libs/lib_template.py)
- [src/libs/zlib.py](src/libs/zlib.py)

</details>



## Purpose and Scope
The Seeker architecture provides a standardized mechanism for library presence detection and version fingerprinting across binary analysis targets. This page documents the abstract base class `Seeker` (`[src/libs/lib_template.py:4-97]()`), the global registry and lookup mechanism provided by `lib_factory` (`[src/libs/lib_factory.py:1-24]()`), and how concrete implementations utilize these components to locate open-source libraries.

---

## 1. Seeker Base Class API

The `Seeker` class acts as the abstract blueprint for all library fingerprinting modules in Karta. It defines a uniform interface for string-based scanning and version extraction, caching binary string representations to optimize performance.

### Key Attributes & Methods
* `__init__(all_strings)`: Initializes the seeker with a pre-extracted list of binary strings (`_all_strings`) to avoid redundant parsing [src/libs/lib_template.py:19-25]().
* `name()`: Returns the static `NAME` attribute representing the library identifier [src/libs/lib_template.py:27-33]().
* `openSource()`: Returns a boolean indicating whether the library is open-source (defaults to `True`) [src/libs/lib_template.py:35-41]().
* `searchLib(logger)`: Abstract method that scans `_all_strings` to determine if the library is present, returning the count of instances found [src/libs/lib_template.py:43-52]().
* `identifyVersions(logger)`: Abstract method that parses version identifiers for discovered instances [src/libs/lib_template.py:54-67]().
* `extractVersion(raw_version_string, start_index, legal_chars)`: Utility method that parses numeric and dot-separated version tokens from raw strings [src/libs/lib_template.py:69-87]().
* `register(name, init_fn)`: Static helper method that delegates registration to the global library factory [src/libs/lib_template.py:89-97]().

```mermaid
graph TD
    A["Seeker"] --> B["__init__"]
    A --> C["name"]
    A --> D["openSource"]
    A --> E["searchLib"]
    A --> F["identifyVersions"]
    A --> G["extractVersion"]
    A --> H["register"]
    
    style A fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Natural Language Space to Code Entity Space mapping for `Seeker` (`[src/libs/lib_template.py:4-97]()`).*

Sources: `[src/libs/lib_template.py:4-97]()`

---

## 2. Library Factory & Registration Mechanism

The `lib_factory` module manages the global catalog of available seekers, mapping library names to their corresponding initialization handles or class objects.

### Global State & Functions
* `libraries_factory`: A global dictionary mapping library names (`str`) to initialization/instantiation references [src/libs/lib_factory.py:5-5]().
* `registerLibrary(name, init_fn)`: Registers a new seeker by inserting its initializer into `libraries_factory` [src/libs/lib_factory.py:7-17]().
* `getLibFactory()`: Returns the complete `libraries_factory` mapping dictionary for lookup operations [src/libs/lib_factory.py:18-24]().

```mermaid
graph TD
    SubClass["ConcreteSeeker"] -->|Calls Seeker.register| RegMethod["Seeker.register"]
    RegMethod -->|Invokes| LibFactoryRegister["registerLibrary"]
    LibFactoryRegister -->|Populates| GlobalStore["libraries_factory"]
    Query["Consumer"] -->|Calls| GetFactory["getLibFactory"]
    GetFactory -->|Reads| GlobalStore
    
    style GlobalStore fill:none,stroke:#000,stroke-width:2px
    style RegMethod fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Registration and lookup data flow across `[src/libs/lib_template.py:89-97]()`, `[src/libs/lib_factory.py:7-17]()`, and `[src/libs/lib_factory.py:18-24]()`.*

Sources: `[src/libs/lib_template.py:89-97]()`, `[src/libs/lib_factory.py:1-24]()`

---

## 3. Concrete Seeker Implementation Example (`ZlibSeeker`)

Concrete seekers inherit from `Seeker` and implement the required `searchLib` and `identifyVersions` methods. For example, `ZlibSeeker` identifies `zlib` instances by scanning for specific copyright signatures and error strings [src/libs/zlib.py:4-81]().

* `NAME`: Set to `"zlib"` [src/libs/zlib.py:8-8]().
* `VERSION_STRING`: Set to `" deflate "` [src/libs/zlib.py:10-10]().
* `searchLib(logger)`: Iterates through `self._all_strings`, matching copyright markers and backup error strings [src/libs/zlib.py:13-52]().
* `identifyVersions(logger)`: Extracts version strings using `extractVersion` on identified copyright blocks [src/libs/zlib.py:55-77]().
* Self-Registration: Registers the seeker class via `ZlibSeeker.register(ZlibSeeker.NAME, ZlibSeeker)` [src/libs/zlib.py:80-81]().

Sources: `[src/libs/zlib.py:4-81]()`

---

# Page: Supported Open-Source Libraries

# Supported Open-Source Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libs/gsoap.py](src/libs/gsoap.py)
- [src/libs/libjpeg_turbo.py](src/libs/libjpeg_turbo.py)
- [src/libs/libpng.py](src/libs/libpng.py)
- [src/libs/libtiff.py](src/libs/libtiff.py)
- [src/libs/libxml2.py](src/libs/libxml2.py)
- [src/libs/mactelnet.py](src/libs/mactelnet.py)
- [src/libs/mdnsresponder.py](src/libs/mdnsresponder.py)
- [src/libs/netsnmp.py](src/libs/netsnmp.py)
- [src/libs/openssh.py](src/libs/openssh.py)
- [src/libs/openssl.py](src/libs/openssl.py)

</details>



## Purpose and Scope
This page provides a comprehensive catalog of individual open-source library seekers implemented within the Karta framework (`src/libs/`). Each seeker inherits from the base `Seeker` template and implements library-specific heuristics, string markers, fallback strategies, and version extraction algorithms to detect and fingerprint open-source components inside stripped binaries.

---

## Seeker Architecture & Entity Mapping

The following diagram bridges natural-language open-source library concepts to their corresponding Python class implementations and method interfaces under `src/libs/`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_PNG["Libpng Library"]
        NL_SSL["OpenSSL Library"]
        NL_XML["Libxml2 Library"]
        NL_TIFF["LibTIFF Library"]
    end

    subgraph "CodeEntitySpace"
        LS[src/libs/libpng.py] --> LPS["LibpngSeeker"]
        OSS[src/libs/openssl.py] --> OSSL["OpenSSLSeeker"]
        XMLS[src/libs/libxml2.py] --> XMLL["Libxml2Seeker"]
        TFS[src/libs/libtiff.py] --> TFF["LibTIFFSeeker"]

        LPS --> LPS_M1["searchLib(logger)"]
        LPS --> LPS_M2["identifyVersions(logger)"]

        OSSL --> OSSL_M1["searchLib(logger)"]
        OSSL --> OSSL_M2["identifyVersions(logger)"]

        XMLL --> XMLM1["searchLib(logger)"]
        XMLM2["identifyVersions(logger)"]

        TFF --> TFM1["searchLib(logger)"]
        TFM2["identifyVersions(logger)"]
    end

    NL_PNG --> LS
    NL_SSL --> OSS
    NL_XML --> XMLS
    NL_TIFF --> TFS
```
Sources: `src/libs/libpng.py:4-93` [src/libs/libpng.py:4-93](), `src/libs/openssl.py:4-74` [src/libs/openssl.py:4-74](), `src/libs/libxml2.py:3-66` [src/libs/libxml2.py:3-66](), `src/libs/libtiff.py:3-68` [src/libs/libtiff.py:3-68]()

---

## Catalog of Open-Source Seekers

### Libpng Seeker (`libpng.py`)
`LibpngSeeker` searches binaries for primary copyright signatures (`Copyright (c) 1995-1996 Guy Eric Schalnat, Group 42, Inc.`) containing `VERSION_STRING` (`libpng version `) [src/libs/libpng.py:8-38]. If only a placeholder string (`Incompatible libpng version in application and library`) is located, it falls back to inspecting cross-references (`drefsTo`) and collecting strings within caller functions to deduce the active version [src/libs/libpng.py:40-66].
Sources: `src/libs/libpng.py:4-93` [src/libs/libpng.py:4-93]()

### OpenSSL Seeker (`openssl.py`)
`OpenSSLSeeker` identifies OpenSSL instances by locating the ` part of OpenSSL ` signature combined with sanity-checking cryptographic keyword identifiers (e.g., `SHA1`, `SHA-256`, `RSA`, `EVP`) to eliminate false positives [src/libs/openssl.py:8-46]. Version numbers are extracted using custom legal character filtering on adjacent string tokens [src/libs/openssl.py:65-70].
Sources: `src/libs/openssl.py:4-74` [src/libs/openssl.py:4-74]()

### Libxml2 Seeker (`libxml2.py`)
`Libxml2Seeker` searches for the compilation format string `: program compiled against libxml %d using older %d\n`, then scans a sliding window of strings around the index for tags indicating version metadata containing `CVS`, `SVN`, or `GIT` [src/libs/libxml2.py:10-39].
Sources: `src/libs/libxml2.py:3-66` [src/libs/libxml2.py:3-66]()

### LibTIFF Seeker (`libtiff.py`)
`LibTIFFSeeker` looks for `LIBTIFF, Version ` markers. If explicit version strings are absent but the binary contains the sanity string `TIFFRasterScanlineSize64`, it falls back to reporting an unknown valid version instance (`VERSION_UNKNOWN`) [src/libs/libtiff.py:8-64].
Sources: `src/libs/libtiff.py:3-68` [src/libs/libtiff.py:3-68]()

### gSOAP Seeker (`gsoap.py`)
`gSOAPSeeker` scans all binary strings for entries starting with `gSOAP/2.` and extracts version segments following the prefix [src/libs/gsoap.py:3-54].
Sources: `src/libs/gsoap.py:3-58` [src/libs/gsoap.py:3-58]()

### Net-SNMP Seeker (`netsnmp.py`)
`NetSNMPSeeker` tracks down `NET-SNMP version: %s` anchors and searches surrounding string pools for major version indicators matching `5.` [src/libs/netsnmp.py:10-38].
Sources: `src/libs/netsnmp.py:3-65` [src/libs/netsnmp.py:3-65]()

### OpenSSH Seeker (`openssh.py`)
`OpensshSeeker` detects OpenSSH instances via `OpenSSH_` version markers, filtering out wildcards or duplicate nested matches [src/libs/openssh.py:7-36].
Sources: `src/libs/openssh.py:3-63` [src/libs/openssh.py:3-63]()

### MAC-Telnet Seeker (`mactelnet.py`)
`MACTelnetSeeker` checks for `MAC-Telnet ` combined with `MAC-Telnet Daemon ` markers to confirm library and daemon presence before extracting the version suffix [src/libs/mactelnet.py:7-58].
Sources: `src/libs/mactelnet.py:3-63` [src/libs/mactelnet.py:3-63]()

### mDNSResponder Seeker (`mdnsresponder.py`)
`mDNSSeeker` searches for strings containing `mDNSResponder`. Due to lack of structured semantic versioning strings in older builds, it confirms binary presence and returns `VERSION_UNKNOWN` [src/libs/mdnsresponder.py:7-48].
Sources: `src/libs/mdnsresponder.py:3-52` [src/libs/mdnsresponder.py:3-52]()

### Libjpeg-turbo Seeker (`libjpeg_turbo.py`)
`LibJPEGTurboSeeker` looks for `libjpeg-turbo version ` string segments across the binary string table to isolate version strings [src/libs/libjpeg_turbo.py:6-54].
Sources: `src/libs/libjpeg_turbo.py:3-58` [src/libs/libjpeg_turbo.py:3-58]()

---

## Seeker Execution Data Flow

The sequence below details how the Karta framework executes seeker modules during library identification.

```mermaid
sequenceDiagram
    participant KM as SeekerFactory / Matcher
    participant SK as Seeker Subclass (e.g., LibpngSeeker)
    participant DA as DisasAPI

    KM->>SK: searchLib(logger)
    SK->>DA: Access binary strings (_all_strings)
    DA-->>SK: Return string list
    SK->>SK: Match key_string / version markers
    alt Fallback Required (e.g. Libpng)
        SK->>DA: drefsTo(backup_string.ea)
        DA-->>SK: Caller functions
        SK->>DA: stringsInFunc(funcStart)
        DA-->>SK: Clue strings
    end
    SK-->>KM: Return instance count (>0 if found)
    
    KM->>SK: identifyVersions(logger)
    SK->>SK: extractVersion() on saved _version_strings
    SK-->>KM: Return list of version strings
```
Sources: `src/libs/lib_template.py` [src/libs/lib_template.py:1-1](), `src/libs/libpng.py:13-89` [src/libs/libpng.py:13-89]()

---

# Page: Closed-Source Libraries & Adding New Ones

# Closed-Source Libraries & Adding New Ones

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/Compiling a configuration.md](docs/Compiling a configuration.md)
- [docs/Installation.md](docs/Installation.md)
- [docs/Open Source Fingerprinting.md](docs/Open Source Fingerprinting.md)
- [docs/Supporting a new library.md](docs/Supporting a new library.md)
- [docs/matching_basics.md](docs/matching_basics.md)
- [docs/scoring_tips.md](docs/scoring_tips.md)
- [src/libs/treck.py](src/libs/treck.py)

</details>



### Purpose and Scope
This page details how Karta handles closed-source libraries—specifically through binary artifact fingerprinting via specialized seeker classes such as `TreckSeeker`—and outlines the complete developer workflow for adding support for new libraries (both open-source configuration compilation and custom finder scripts).

---

### 1. Closed-Source Library Fingerprinting (`TreckSeeker`)
Unlike open-source libraries, closed-source libraries cannot be compiled from source to generate structural JSON configuration files for function-level matching. Instead, Karta identifies their presence inside a binary using specific signature artifacts, such as unique version or debugging strings. 

The canonical example of a closed-source seeker implementation is `TreckSeeker`, which targets the Treck network stack. It inherits from the base `Seeker` class [src/libs/treck.py:1-3]().

```python
class TreckSeeker(Seeker):
    NAME = 'Treck'
    def openSource(self): return False
    def searchLib(self, logger): ...
    def identifyVersions(self, logger): ...
```

The seeker performs binary presence detection by scanning all binary strings for specific key indicators (e.g., `"tfRecvFromTo"` for Treck) [src/libs/treck.py:28-40](). Because source code is unavailable, version resolution typically falls back to `VERSION_UNKNOWN` unless explicit binary pattern offsets map to specific patch levels [src/libs/treck.py:45-59]().

```mermaid
graph TD
    A["BinaryStrings"] --> B["TreckSeeker.searchLib"]
    B --> C["KeyStringSearch: tfRecvFromTo"]
    C -->|MatchFound| D["RecordAddress: bin_str.ea"]
    D --> E["TreckSeeker.identifyVersions"]
    E --> F["Return: VERSION_UNKNOWN"]

    sub:CodeEntitySpace
    B -->|Calls| G["Seeker.openSource"]
    end
```
*Sources: [src/libs/treck.py:1-62]()*, *[docs/Open Source Fingerprinting.md:1-43]()*

---

### 2. Adding Support for a New Open-Source Library
Adding a new open-source library requires two fundamental components: a fingerprinting Python module under `src/libs/` to locate the library, and a compiled `.json` configuration file representing a specific version [docs/Supporting a new library.md:1-6]().

#### Fingerprint Module Implementation Steps:
1. Copy an existing template (e.g., `src/libs/libpng.py`) to a new file in `src/libs/` named after the library [docs/Supporting a new library.md:9-10]().
2. Register the module import at the end of `src/libs/__init__.py` [docs/Supporting a new library.md:11]().
3. Define a subclass of `Seeker` updating the `NAME` string attribute (case-sensitive) [docs/Supporting a new library.md:12-13]().
4. Implement `searchLib(self, logger)` to locate the library using distinctive string or constant signatures [docs/Supporting a new library.md:14]().
5. Implement `identifyVersions(self, logger)` to parse version strings from binary artifacts [docs/Supporting a new library.md:15]().

```mermaid
graph TD
    A["NewLibraryModule"] --> B["SeekerSubclass"]
    B --> C["Set NAME attribute"]
    C --> D["Implement searchLib"]
    D --> E["Implement identifyVersions"]
    E --> F["Register in libs/__init__.py"]
```
*Sources: [docs/Supporting a new library.md:1-17]()*

---

### 3. Compiling Configurations (`karta_analyze_src.py`)
To enable function-level matching for a new open-source library version, Karta requires a static library (`.a` on Linux, `.lib` on Windows) alongside a directory containing individual object files (`.o` or `.obj`) [docs/Compiling a configuration.md:1-11]().

Compilation is orchestrated by `src/karta_analyze_src.py`, which parses the object files using an underlying archive parser (`ar_parser.py`) and extracts structural function contexts via IDA [docs/Compiling a configuration.md:14-48]().

```
C:\Users\user\Documents\Karta\src>python karta_analyze_src.py lib-name lib-version dir archive
```

The resulting schema is serialized into a `.json` configuration file stored in the `configs/` directory [docs/Compiling a configuration.md:50-53](). Build flag guidelines for individual libraries must be documented in the `compilations/` directory using a corresponding `.txt` file [docs/Supporting a new library.md:7]().

```mermaid
graph TD
    A["StaticLibraryArchive: .a/.lib"] --> B["karta_analyze_src.py"]
    C["ObjectFilesDirectory: .o/.obj"] --> B
    B --> D["IDA Disassembler Analysis"]
    D --> E["JSON Configuration Output"]
    E --> F["configs/*.json"]
```
*Sources: [docs/Compiling a configuration.md:1-57]*, *[docs/Supporting a new library.md:1-8]()*

---

# Page: Disassembler Abstraction Layer

# Disassembler Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/disassembler.md](docs/disassembler.md)
- [docs/file_layer.md](docs/file_layer.md)
- [src/disassembler/IDA/ida_analysis_api.py](src/disassembler/IDA/ida_analysis_api.py)
- [src/disassembler/IDA/ida_api.py](src/disassembler/IDA/ida_api.py)
- [src/disassembler/__init__.py](src/disassembler/__init__.py)
- [src/disassembler/disas_api.py](src/disassembler/disas_api.py)

</details>



The purpose of the Disassembler Abstraction Layer is to decouple Karta's matching engine and feature extractors from any specific reverse engineering tool or disassembler. By utilizing a unified interface defined in `src/disassembler/disas_api.py` [src/disassembler/disas_api.py:7-15](), Karta can interact with binary databases, extract functions, resolve strings, and record canonical representations consistently regardless of the underlying backend [docs/disassembler.md:7-16](). 

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AbstractDisassemblerAPI"]
        B["IDAProBackend"]
        C["CanonicalRepresentationEngine"]
    end
    subgraph "CodeEntitySpace"
        D["DisasAPI src/disassembler/disas_api.py"]
        E["AnalyzerIDA src/disassembler/IDA/ida_analysis_api.py"]
        F["IdaLogHandler src/disassembler/IDA/ida_api.py"]
    end
    A --> D
    B --> F
    C --> E
```
Sources: `src/disassembler/disas_api.py`, `src/disassembler/IDA/ida_analysis_api.py`, `src/disassembler/IDA/ida_api.py`, `docs/disassembler.md`

## Architecture Overview

The abstraction layer is partitioned into four primary functional components, which any supported disassembler backend must implement or adapt [docs/disassembler.md:11-15]():

1. **Basic API**: Provides fundamental operations such as listing functions, retrieving segments, querying string definitions, and resolving symbol exports [src/disassembler/disas_api.py:32-104]().
2. **Command-Line (Cmd) API**: Exposes execution routines allowing Karta scripts to be invoked headlessly or via command-line arguments.
3. **Verifier API**: Serves as a detection mechanism for the disassembler factory to determine the active environment at runtime.
4. **Analysis API**: Implements core logic for parsing instructions, basic blocks, and constructing Karta's canonical function representations via tools like `sark` [src/disassembler/IDA/ida_analysis_api.py:6-16]() [docs/disassembler.md:15-17]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        G["FactoryHandlerSelection"]
        H["DisassemblerVerification"]
    end
    subgraph "CodeEntitySpace"
        I["DisasAPI src/disassembler/disas_api.py"]
        J["AnalyzerIDA src/disassembler/IDA/ida_analysis_api.py"]
    end
    I --> J
    G --> I
    H --> I
```
Sources: `src/disassembler/disas_api.py`, `src/disassembler/IDA/ida_analysis_api.py`, `docs/disassembler.md`

---

## 6.1 IDA Backend

The IDA backend is Karta's primary reference implementation, leveraging `sark` and native IDA Pro SDK modules (`idautils`, `idaapi`, `idc`) [src/disassembler/IDA/ida_api.py:1-10](). It defines concrete realizations of the abstract disassembler interface, custom logging handlers like `IdaLogHandler` [src/disassembler/IDA/ida_api.py:16-26](), and interactive graphical components including `ConfigForm` and `ChooseForm` [src/disassembler/IDA/ida_api.py:47-120]().

For details, see [IDA Backend](#6.1).

Sources: `src/disassembler/IDA/ida_api.py`, `src/disassembler/IDA/ida_analysis_api.py`

---

## 6.2 Disassembler Factory & Verification

The factory pattern manages disassembler instantiation and dynamic handler selection. Through verification routines, Karta checks the execution runtime and routes requests to the appropriate backend implementation (such as IDA) [docs/disassembler.md:11-14](). Adding a new disassembler requires implementing a subclass of `DisasAPI` [src/disassembler/disas_api.py:7-15]() along with corresponding verification logic.

For details, see [Disassembler Factory & Verification](#6.2).

Sources: `src/disassembler/disas_api.py`, `src/disassembler/__init__.py`, `docs/disassembler.md`

---

# Page: IDA Backend

# IDA Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/disassembler/IDA/ida_analysis_api.py](src/disassembler/IDA/ida_analysis_api.py)
- [src/disassembler/IDA/ida_api.py](src/disassembler/IDA/ida_api.py)
- [src/disassembler/IDA/ida_cmd_api.py](src/disassembler/IDA/ida_cmd_api.py)
- [src/disassembler/disas_api.py](src/disassembler/disas_api.py)
- [src/file_layer.py](src/file_layer.py)

</details>



## Purpose and Scope

The IDA Backend provides the integration layer between Karta and the IDA Pro disassembler. It implements the abstract disassembler interfaces (`DisasAPI` and `DisasCMD`), houses the canonical representation analyzer (`AnalyzerIDA`), manages headless batch processing, and supplies PyQt/IDA-native GUI dialogs (`ChooseForm`, `ConfigForm`) for viewing and applying matching results.

Sources: `[src/disassembler/IDA/ida_api.py:1-188]()`, `[src/disassembler/IDA/ida_analysis_api.py:1-24]()`, `[src/disassembler/IDA/ida_cmd_api.py:1-62]()`, `[src/disassembler/disas_api.py:1-30]()`

---

## Core API & Disassembler Integration (`ida_api.py` & `disas_api.py`)

The IDA backend builds upon `DisasAPI` from `disas_api.py` to abstract binary exploration. Logging output is bridged directly into the IDA output window using `IdaLogHandler`.

```
+------------------------------------+
| DisasAPI (Abstract Base Class)     |
+------------------------------------+
                  ^
                  | subclass
+------------------------------------+
| IdaAPI (IDA Implementation)        |
+------------------------------------+
                  | uses
                  v
+------------------------------------+
| Sark / IDA SDK (idautils, idc)     |
+------------------------------------+
```

### Key Classes
* `IdaLogHandler`: Subclasses `logging.Handler` to route application log records into IDA's interactive output widget via `idc.msg()`. [src/disassembler/IDA/ida_api.py:16-26]()
* `DisasAPI`: Abstract base class enforcing singleton caching for binary functions, strings, and exported symbols. [src/disassembler/disas_api.py:7-104]()

Sources: `[src/disassembler/IDA/ida_api.py:16-26]()`, `[src/disassembler/disas_api.py:7-104]()`

---

## Analysis Engine & Canonical Representation (`ida_analysis_api.py`)

The heart of Karta's binary representation resides in `AnalyzerIDA`. It inspects functions, blocks, instructions, data references, and code references using the `sark` wrapper over IDA Pro.

### Key Methods in `AnalyzerIDA`
* `funcNameInner(raw_func_name)`: Cleans raw function symbols, handling Windows name decoration edge cases (such as `__imp_` prefixes and leading underscores when matching is disabled). [src/disassembler/IDA/ida_analysis_api.py:26-43]()
* `funcNameEA(func_ea)`: Resolves function names at a given effective address (`ea`). [src/disassembler/IDA/ida_analysis_api.py:44-57]()
* `analyzeFunctionBlock(block_ea)`: Scans basic block instructions for data references (strings, function pointers) and code references (calls), returning an ordered list of instruction position tuples and destination addresses. [src/disassembler/IDA/ida_analysis_api.py:58-100]()
* `analyzeFunction(func_ea, src_mode)`: Constructs a canonical `FunctionContext` (source or binary mode) by traversing lines, collecting numeric constants, strings, internal/external call targets, and computing instruction hashes. [src/disassembler/IDA/ida_analysis_api.py:102-169]()

### Natural Language to Code Entity Space: Analysis Mapping

```mermaid
graph TD
    UserQuery[""Analyze Binary Function at EA""] --> AnalyzerIDA[""AnalyzerIDA.analyzeFunction()""]
    AnalyzerIDA --> SarkFunc[""sark.Function()""]
    AnalyzerIDA --> BinContext[""binaryContext()""]
    AnalyzerIDA --> FuncBlock[""AnalyzerIDA.analyzeFunctionBlock()""]
    FuncBlock --> SarkBlock[""sark.CodeBlock()""]
```

Sources: `[src/disassembler/IDA/ida_analysis_api.py:6-169]()`

---

## Command-Line Interface (`ida_cmd_api.py`)

Headless batch operations are handled by `IdaCMD`, which implements `DisasCMD` to automate database generation and script execution via IDA Pro's command-line switches.

### Key Methods in `IdaCMD`
* `identify(path)`: Checks if the executable path points to an IDA binary (e.g., matching names starting with `ida`). [src/disassembler/IDA/ida_cmd_api.py:10-20]()
* `createDatabase(binary_file, is_windows)`: Invokes IDA in headless mode with flags `-A -B` (automatic analysis and batch mode), generating `.idb` or `.i64` databases based on file architecture (`elf` or `coff`). [src/disassembler/IDA/ida_cmd_api.py:32-49]()
* `executeScript(database, script)`: Runs a Python script against a pre-existing IDA database using the `-S` flag. [src/disassembler/IDA/ida_cmd_api.py:51-59]()

```mermaid
graph TD
    IdaCMD[""IdaCMD.createDatabase()""] --> CLI[""os.system: ida -A -B -Ttype -o database binary""]
    CLI --> HeadlessIDA[""IDA Pro Headless Analysis Engine""]
    HeadlessIDA --> DB[""Database File (.idb / .i64)""]
    DB --> ExecScript[""IdaCMD.executeScript() (-A -Sscript)""]
```

Sources: `[src/disassembler/IDA/ida_cmd_api.py:5-62]()`

---

## GUI Forms and Dialogs (`ida_api.py`)

Karta provides native IDA GUI forms built on top of `idaapi.Form` and `idaapi.Choose` to interact with users and display matching metrics.

### Key UI Components
* `MessageBox`: Simple dialog wrapper displaying `LIBRARY_NAME` alerts. [src/disassembler/IDA/ida_api.py:27-46]()
* `ConfigForm`: Input dialog requesting the path to configuration JSON directories and target platform toggles (Windows binary flags). [src/disassembler/IDA/ida_api.py:47-76]()
* `ChooseForm`: Table view displaying match results across 6 columns (`Line`, `File Name`, `Source Function Name`, `Binary Address`, `Binary Function Name`, `Matching Rule \ Information`). Supports multi-selection and command handlers (`GUI_CMD_IMPORT_SELECTED`, `GUI_CMD_IMPORT_MATCHED`). [src/disassembler/IDA/ida_api.py:77-188]()

### Natural Language to Code Entity Space: UI Mapping

```mermaid
graph TD
    UserAction[""User Selects Config Directory""] --> ConfigForm[""ConfigForm (_config_path, _is_windows)""]
    MatchingComplete[""Engine Produces Matches""] --> ChooseForm[""ChooseForm (prepared_entries, suggested_names)""]
    ChooseForm --> Commands[""OnCommand() -> _import_selected / _import_matched""]
    Commands --> RenameHandler[""rename_fn (Apply Renames to Binary)""]
```

Sources: `[src/disassembler/IDA/ida_api.py:27-188]()`

---

# Page: Disassembler Factory & Verification

# Disassembler Factory & Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/disassembler.md](docs/disassembler.md)
- [docs/file_layer.md](docs/file_layer.md)
- [src/disassembler/IDA/__init__.py](src/disassembler/IDA/__init__.py)
- [src/disassembler/IDA/ida_verifier_api.py](src/disassembler/IDA/ida_verifier_api.py)
- [src/disassembler/factory.py](src/disassembler/factory.py)

</details>



The purpose and scope of this section is to detail `src/disassembler/factory.py`, which provides the indirection layer for handler selection and verifier registration across different disassembler backends. It explains how Karta determines the active host disassembler environment at runtime, how command-line handlers are registered, and how developers can add support for a new disassembler.

## Disassembler Factory Architecture

The disassembler factory module (`src/disassembler/factory.py`) maintains two primary global registries [src/disassembler/factory.py:11-12]():
1. `disassembler_factory`: A dictionary mapping disassembler names to their respective `DisasVerifier` implementation classes.
2. `disassembler_cmd_factory`: A list containing tuples of static identifier functions and class initializers (`(identifier_fn, init_fn)`) used for command-line driven disassembler execution.

```
Sources: [src/disassembler/factory.py:1-80](), [docs/disassembler.md:1-17]()
```

### Handler Selection & Registration Flow

When Karta executes inside an interactive disassembler or a headless environment, `createDisassemblerHandler()` iterates through all registered verifiers in `disassembler_factory` [src/disassembler/factory.py:35-61](). It invokes each verifier's `.identify()` method to test the runtime environment, and upon a successful match, instantiates and returns the underlying disassembler API via `.disas()` [src/disassembler/factory.py:44-59]().

```
Title: "Disassembler Handler Selection and Verification Flow"

graph TD
    A["createDisassemblerHandler(logger)"] --> B["Iterate disassembler_factory"]
    B --> C["verifier.identify()"]
    C -->|False| B
    C -->|True| D["verifier.disas()"]
    C -->|Exception| E["Log Error & Continue"]
    D -->|Success| F["Return Disassembler Handler"]
    D -->|Exception| G["Log Error & Return None"]
    
    subgraph "Factory State"
        H["disassembler_factory"]
        I["registerDisassembler(disas_verifier)"]
    end
    
    H -.-> B
    I -.-> H
```

```
Sources: [src/disassembler/factory.py:14-61](), [src/disassembler/IDA/ida_verifier_api.py:5-47]()
```

## Verifier Implementation and Registration

Each disassembler backend implements the `DisasVerifier` interface and registers itself with the factory upon module import. For example, the IDA backend registers `IdaVerifier` in `src/disassembler/IDA/ida_verifier_api.py` [src/disassembler/IDA/ida_verifier_api.py:47]().

```
Title: "Verifier Registration and API Mapping"

classDiagram
    class DisasVerifier {
        <<interface>>
        +identify() bool
        +name() str
        +disas() DisasAPI
    }
    class IdaVerifier {
        +identify() bool
        +name() str
        +disas() IDA
    }
    class factory {
        +registerDisassembler(disas_verifier)
        +createDisassemblerHandler(logger)
        +identifyDisassemblerHandler(program_path, logger)
    }
    DisasVerifier <|-- IdaVerifier
    factory --> DisasVerifier : "Queries .identify() & calls .disas()"
```

```
Sources: [src/disassembler/factory.py:14-61](), [src/disassembler/IDA/ida_verifier_api.py:1-47]()
```

## Adding a New Disassembler

To add support for a new disassembler backend in Karta, implement the following components under `src/disassembler/<backend_name>/`:

1. **Basic API & Analysis API**: Implement functions covering symbol resolution, segment enumeration, and function artifact extraction using the interfaces specified in `src/disassembler/disas_api.py` [docs/disassembler.md:11-17]().
2. **Cmd API**: Provide command-line wrapper handlers if the disassembler supports headless or CLI execution [docs/disassembler.md:13]().
3. **Verifier API**: Create a verifier class inheriting from `DisasVerifier` that implements:
   - `identify()`: Returns `True` if running inside the target disassembler environment [src/disassembler/IDA/ida_verifier_api.py:9-22]().
   - `name()`: Returns the canonical string name of the disassembler [src/disassembler/IDA/ida_verifier_api.py:25-32]().
   - `disas()`: Instantiates and returns the backend disassembler API handler class [src/disassembler/IDA/ida_verifier_api.py:35-43]().
4. **Factory Registration**: Call `registerDisassembler(<Backend>Verifier)` at module load time so that `createDisassemblerHandler()` discovers the new backend [src/disassembler/factory.py:14-22](), [src/disassembler/IDA/ida_verifier_api.py:47]().

```
Sources: [docs/disassembler.md:1-17](), [src/disassembler/factory.py:14-22](), [src/disassembler/IDA/ida_verifier_api.py:5-47]()
```

---

# Page: Thumbs Up Analyzer

# Thumbs Up Analyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Thumbs Up.md](docs/Thumbs Up.md)
- [src/thumbs_up/README.md](src/thumbs_up/README.md)
- [src/thumbs_up/__init__.py](src/thumbs_up/__init__.py)

</details>



## Purpose and Scope

**Thumbs Up** is a machine-learning and heuristic-assisted preprocessing suite designed to drastically improve the quality of disassembler function analysis (specifically within IDA Pro) prior to running Karta matching [docs/Thumbs Up.md:1-10](), [src/thumbs_up/README.md:15-18](). Because Karta's library detection accuracy depends heavily on accurate function identification, boundaries, and code-region separation (especially for architectures like ARM), Thumbs Up runs as an automated preprocessing phase [docs/Thumbs Up.md:5-7](), [src/thumbs_up/README.md:18]().

The suite is divided into several modular components corresponding to child pages:
- [Analysis Pipelines (ELF & Firmware)](#7.1) — Pipeline orchestration via `thumbs_up_ELF.py` and `thumbs_up_firmware.py` [docs/Thumbs Up.md:22-28]().
- [Analyzer Utilities & Heuristics](#7.2) — Region correction, function scans, chunk resolution, and code metrics.
- [Architecture Analyzers](#7.3) — Base analyzer classes, specific ARM/MIPS/Intel implementations, and the analyzer factory.
- [Feature Identifiers](#7.4) — Machine learning classifiers, string finders, function pointers, local constants, switch tables, and code region identification [src/thumbs_up/README.md:16]().

For details, see the respective child pages.

Sources: [docs/Thumbs Up.md:1-28](), [src/thumbs_up/README.md:1-21](), [src/thumbs_up/__init__.py:1-2]()

---

## 7.1. Analysis Pipelines (ELF & Firmware)

The Thumbs Up execution flow is split depending on whether the target is a standard `ELF` binary or raw `firmware` [docs/Thumbs Up.md:15-28](). 

The pipeline coordinates segment categorization (executable code versus non-executable data), invokes architecture-specific analyzers, trains or applies machine-learning models on extracted features, and corrects function chunk boundaries or ARM/THUMB transitions [docs/Thumbs Up.md:17-24]().

Title: Thumbs Up Execution Pipelines to Code Entities
```mermaid
graph TD
    User["User Invocation"] --> ELF["thumbs_up_ELF.py"]
    User --> FW["thumbs_up_firmware.py"]
    ELF --> InitELF["Segment Setup (ELF Headers)"]
    FW --> InitFW["Segment Setup (Firmware Manual Segments)"]
    InitELF --> ArchSelect["analyzer_factory.get_analyzer()"]
    InitFW --> ArchSelect
    ArchSelect --> RunAnalysis["Run Pipeline Phases"]
```
*Sources: [docs/Thumbs Up.md:15-28]*, [src/thumbs_up/__init__.py:1-3]*

For details, see [Analysis Pipelines (ELF & Firmware)](#7.1).

Sources: [docs/Thumbs Up.md:15-28](), [src/thumbs_up/__init__.py:1-2]()

---

## 7.2. Analyzer Utilities & Heuristics

The analysis suite relies on lower-level utility modules to handle raw binary adjustments. These utilities execute region corrections, perform preliminary function scans, resolve fragmented function chunks, and compute code metrics used by the machine learning models [src/thumbs_up/README.md:16]().

For details, see [Analyzer Utilities & Heuristics](#7.2).

Sources: [docs/Thumbs Up.md:17-21](), [src/thumbs_up/README.md:15-18]()

---

## 7.3. Architecture Analyzers

Different CPU architectures present distinct challenges for disassembler analysis. Thumbs Up abstracts these differences using a base analyzer class coupled with specific architecture implementations (such as ARM, MIPS, and Intel) managed via an analyzer factory pattern [docs/Thumbs Up.md:7]().

Title: Architecture Analyzer Class Hierarchy
```mermaid
graph TD
    Base["BaseAnalyzer"] --> ArmAnalyzer["ArmAnalyzer"]
    Base --> MipsAnalyzer["MipsAnalyzer"]
    Base --> IntelAnalyzer["IntelAnalyzer"]
    Factory["analyzer_factory"] --> Base
    ArmAnalyzer --> ThumbTransition["ARM/THUMB Transition Logic"]
```
*Sources: [docs/Thumbs Up.md:7]*

For details, see [Architecture Analyzers](#7.3).

Sources: [docs/Thumbs Up.md:7]()

---

## 7.4. Feature Identifiers

Before applying corrective heuristics, the suite extracts structural and contextual features from the binary. This component implements machine learning classifiers alongside deterministic heuristics to locate functions, string references, function pointers (`fptr`), local constants, switch tables, and valid code regions [src/thumbs_up/README.md:16]().

For details, see [Feature Identifiers](#7.4).

Sources: [src/thumbs_up/README.md:15-18]()

---

# Page: Analysis Pipelines (ELF & Firmware)

# Analysis Pipelines (ELF & Firmware)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/thumbs_up/thumbs_up_ELF.py](src/thumbs_up/thumbs_up_ELF.py)
- [src/thumbs_up/thumbs_up_firmware.py](src/thumbs_up/thumbs_up_firmware.py)

</details>



## Purpose and Scope
This page details the implementation and execution flow of the ELF and firmware analysis pipelines located in `src/thumbs_up/thumbs_up_ELF.py` and `src/thumbs_up/thumbs_up_firmware.py`. These modules serve as orchestration drivers for the Thumbs Up ML-assisted analyzer suite, interacting with IDA Pro via `sark` and `idc` to systematically gather intelligence, handle multi-architecture code type transitions, scan and define functions, resolve code/data mixing, and fix up function chunks.

Sources: `src/thumbs_up/thumbs_up_ELF.py:1-179`, `src/thumbs_up/thumbs_up_firmware.py:1-178`

---

## Logging Integration
Both pipeline scripts define an `IdaLogHandler` class that subclasses `logging.Handler`. This class captures log records emitted during the analysis pipeline and forwards them directly to the IDA Pro output window using `idc.msg`.

* `IdaLogHandler.emit(record)`: Formats the log record and prints it to the IDA console. Defined in `src/thumbs_up/thumbs_up_ELF.py:11-20` and `src/thumbs_up/thumbs_up_firmware.py:11-20`.

Sources: `src/thumbs_up/thumbs_up_ELF.py:11-21`, `src/thumbs_up/thumbs_up_firmware.py:11-21`

---

## ELF Analysis Pipeline (`thumbs_up_ELF.py`)

The ELF pipeline (`analysisStart`) executes a 7-phase analysis workflow designed for structured ELF binaries where segment layouts and initial headers are well-defined.

```mermaid
graph TD
    Start["analysisStart"] --> Phase1["Phase 1: gatherIntel & Feature Location"]
    Phase1 --> Phase2["Phase 2: Code Type Transition (Conservative/Aggressive)"]
    Phase2 --> Phase3["Phase 3: Initial Function Scan"]
    Phase3 --> Phase4["Phase 4: Advanced Code Type Resolution & Negotiation"]
    Phase4 --> Phase5["Phase 5: Data Constants & Isolated Data Slices"]
    Phase5 --> Phase6["Phase 6: Aggressive Function Scan"]
    Phase6 --> Phase7["Phase 7: resolveFunctionChunks"]
    Phase7 --> End["Return True"]

    subcode1["gatherIntel(analyzer, scs, sds)"]
    subcode2["thumbsUp(analyzer, sc, aggressive)"]
    subcode3["functionScan(analyzer, scs)"]
    subcode4["negotiateRegions(analyzer, sc)"]
    subcode5["dataScan(analyzer, scs)"]
    subcode6["resolveFunctionChunks(analyzer, scs)"]

    Phase1 -.-> subcode1
    Phase2 -.-> subcode2
    Phase3 -.-> subcode3
    Phase4 -.-> subcode4
    Phase5 -.-> subcode5
    Phase6 -.-> subcode3
    Phase7 -.-> subcode6
```
*Figure 1: ELF Pipeline Phase Mapping to Code Entities*

### Phase-by-Phase Breakdown
1. **Phase 1 (Observe & Locate Features)**: Calls `gatherIntel` to build initial intelligence, locates global strings via `str_identifier.locateDataStrings`, function pointers via `fptr_identifier.locateDataPtrs`, and switch tables via `switch_identifier.locateSwitchTables`. (`src/thumbs_up/thumbs_up_ELF.py:35-55`)
2. **Phase 2 (Code Types - Easy & Aggressive)**: If active code types exist, invokes `thumbsUp` on code segments (`scs`) in conservative mode, waits for auto-analysis, then runs in aggressive mode. (`src/thumbs_up/thumbs_up_ELF.py:61-71`)
3. **Phase 3 (Define Functions)**: Re-runs `gatherIntel` if code types are active, then initiates function declarations via `functionScan`. (`src/thumbs_up/thumbs_up_ELF.py:77-85`)
4. **Phase 4 (Code Types - Refinement)**: Executes aggressive `thumbsUp`, negotiates region boundaries using `negotiateRegions`, re-aligns code types, and verifies switch table integrity. (`src/thumbs_up/thumbs_up_ELF.py:91-106`)
5. **Phase 5 (Data Constants)**: If code contains data cleanly, locates local constants and strings via `locals_identifier.locateLocalConstants`, marks switch tables non-aggressively, and runs `dataScan`. (`src/thumbs_up/thumbs_up_ELF.py:112-120`)
6. **Phase 6 (Function Definition Finalization)**: Runs standard `functionScan` followed by `aggressiveFunctionScan` to catch remaining code blocks. (`src/thumbs_up/thumbs_up_ELF.py:126-131`)
7. **Phase 7 (Function Chunks)**: Resolves split or fragmented function chunks across segments using `resolveFunctionChunks`. (`src/thumbs_up/thumbs_up_ELF.py:137-140`)

Sources: `src/thumbs_up/thumbs_up_ELF.py:22-143`

---

## Firmware Analysis Pipeline (`thumbs_up_firmware.py`)

The firmware pipeline (`analysisStart`) executes a 10-phase workflow tailored for raw binary blobs (firmware images) where initial IDA auto-analysis is often misleading or absent, requiring deep code cleaning and iterative re-analysis.

```mermaid
graph TD
    StartFirmware["analysisStart"] --> FPhase1["Phase 1: cleanStart (Initial Code Clean)"]
    FPhase1 --> FPhase2["Phase 2: gatherIntel & Feature Location"]
    FPhase2 --> FPhase3["Phase 3: cleanStart with undef=True"]
    FPhase3 --> FPhase4["Phase 4: Code Type Transitions"]
    FPhase4 --> FPhase5["Phase 5: Iterative False Fptr Removal"]
    FPhase5 --> FPhase6["Phase 6: Function Scan"]
    FPhase6 --> FPhase7["Phase 7: Advanced Code Type Resolution"]
    FPhase7 --> FPhase8["Phase 8: Data Constants & Data Slices"]
    FPhase8 --> FPhase9["Phase 9: Aggressive Function Scan"]
    FPhase9 --> FPhase10["Phase 10: resolveFunctionChunks"]
    FPhase10 --> FEnd["Return True"]

    f_clean["cleanStart(analyzer, scs)"]
    f_intel["gatherIntel(analyzer, scs, sds)"]
    f_undef["cleanStart(analyzer, scs, undef=True)"]
    f_check["fptr_identifier.checkPointedFunctions()"]
    f_func["functionScan(analyzer, scs)"]
    f_chunks["resolveFunctionChunks(analyzer, scs)"]

    FPhase1 -.-> f_clean
    FPhase2 -.-> f_intel
    FPhase3 -.-> f_undef
    FPhase5 -.-> f_check
    FPhase6 -.-> f_func
    FPhase10 -.-> f_chunks
```
*Figure 2: Firmware Pipeline Phase Mapping to Code Entities*

### Phase-by-Phase Breakdown
1. **Phase 1 (Clean Code)**: Forces IDA to analyze code segments from a clean slate via `cleanStart`. (`src/thumbs_up/thumbs_up_firmware.py:39-43`)
2. **Phase 2 (Observe & Locate)**: Gathers intelligence, locates strings, global pointers, and switch tables. (`src/thumbs_up/thumbs_up_firmware.py:49-65`)
3. **Phase 3 (Re-Analyze Code)**: Triggers `cleanStart` with `undef=True` to re-parse code segments utilizing newly discovered structural features. (`src/thumbs_up/thumbs_up_firmware.py:71-75`)
4. **Phase 4 (Code Type Handling)**: Re-gathers intel and executes conservative and aggressive `thumbsUp` passes. (`src/thumbs_up/thumbs_up_firmware.py:81-95`)
5. **Phase 5 (False Pointer Elimination)**: Iteratively cleans segments and invokes `fptr_identifier.checkPointedFunctions()` until zero false function pointers remain. (`src/thumbs_up/thumbs_up_firmware.py:101-110`)
6. **Phase 6 (Function Definition)**: Performs initial function scan via `functionScan`. (`src/thumbs_up/thumbs_up_firmware.py:116-123`)
7. **Phase 7 (Advanced Code Type Resolution)**: Runs aggressive `thumbsUp`, region negotiation (`negotiateRegions`), and switch table verification. (`src/thumbs_up/thumbs_up_firmware.py:129-144`)
8. **Phase 8 (Data Constants)**: Locates local constants and fixes isolated data chunks via `dataScan`. (`src/thumbs_up/thumbs_up_firmware.py:150-158`)
9. **Phase 9 (Aggressive Function Scan)**: Runs standard and aggressive function scans. (`src/thumbs_up/thumbs_up_firmware.py:164-169`)
10. **Phase 10 (Function Chunks)**: Finalizes layout by calling `resolveFunctionChunks`. (`src/thumbs_up/thumbs_up_firmware.py:175-178`)

Sources: `src/thumbs_up/thumbs_up_firmware.py:22-178`

---

## Initialization & Entrypoints (`main`)

Both pipelines share a common initialization structure in their respective `main()` functions:
* Initializes a file and console logger using `elementals.Logger` and hooks `IdaLogHandler` [src/thumbs_up/thumbs_up_ELF.py:147-149]().
* Identifies code and data segments using `sark.segments()` [src/thumbs_up/thumbs_up_ELF.py:151-152]().
* Instantiates the analyzer via `createAnalyzer(logger, True)` [src/thumbs_up/thumbs_up_ELF.py:164]().
* Links subsidiary identifiers: `linkFunctionClassifier`, `linkFptrIdentifier`, `linkStringIdentifier`, `linkLocalsIdentifier`, and `linkSwitchIdentifier` [src/thumbs_up/thumbs_up_ELF.py:170-174]().

Sources: `src/thumbs_up/thumbs_up_ELF.py:145-179`, `src/thumbs_up/thumbs_up_firmware.py:180-232`

---

# Page: Analyzer Utilities & Heuristics

# Analyzer Utilities & Heuristics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/thumbs_up/analyzer_utils.py](src/thumbs_up/analyzer_utils.py)
- [src/thumbs_up/utils/code_metric.py](src/thumbs_up/utils/code_metric.py)
- [src/thumbs_up/utils/code_regions.py](src/thumbs_up/utils/code_regions.py)
- [src/thumbs_up/utils/pattern_observer.py](src/thumbs_up/utils/pattern_observer.py)
- [src/thumbs_up/utils/strings.py](src/thumbs_up/utils/strings.py)

</details>



## Purpose & Scope

The `thumbs_up` analysis suite relies on a collection of low-level utilities, region management heuristics, pattern observers, and metric evaluators defined in `src/thumbs_up/analyzer_utils.py` and its accompanying submodules (`src/thumbs_up/utils/`). These components handle binary structure normalization, code region conversion and resizing, function boundary scanning, alignment detection, string heuristics, and code quality metric tracking during multi-phase ELF and firmware analysis.

Sources: `src/thumbs_up/analyzer_utils.py:1-28`, `src/thumbs_up/utils/code_regions.py:1-18`

---

## Region Correction & Segment Management

Binary blobs and firmware images frequently suffer from misaligned code types, overlapping regions, or incorrect chunk boundaries. Karta addresses this through `CodeRegion` and `CodeRegions` classes in `src/thumbs_up/utils/code_regions.py`, combined with higher-level manipulation functions like `convertRegion` and `resizeRegion` in `src/thumbs_up/analyzer_utils.py`.

### CodeRegion and CodeRegions

The `CodeRegions` container tracks a sorted list of memory segments (`CodeRegion` instances) encountered during a scan. It handles contiguous merging, type conversions, and boundary resizing:

* `CodeRegions.insert(region)`: Inserts a new `CodeRegion` into the sorted internal list or merges it with the preceding region if endpoints and code types match [src/thumbs_up/utils/code_regions.py:78-97]().
* `CodeRegions.convert(region, new_code_type)`: Changes a region's code type and propagates the modification by merging adjacent regions of the same target type [src/thumbs_up/utils/code_regions.py:98-136]().
* `CodeRegions.resizeStart(region, new_start)`: Adjusts the start boundary downward, removing or merging zero-sized predecessor fragments [src/thumbs_up/utils/code_regions.py:137-162]().

### Region Conversion & Resizing Utilities

When an analyzer needs to alter the interpretation of binary bytes between code and data or adjust chunk limits, it invokes conversion routines:

* `convertRegion(analyzer, start_ea, end_ea)`: Deletes IDA items across the address range using `ida_bytes.del_items`, sets the explicit target code type via `analyzer.setCodeType`, and triggers re-analysis via `idc.plan_and_wait` [src/thumbs_up/analyzer_utils.py:57-73]().
* `resizeRegion(analyzer, start_ea, end_ea, new_start_ea, new_end_ea)`: Evaluates shifts in boundaries, clears items in modified sub-ranges, updates code types across old and new spans, and re-analyzes transitions [src/thumbs_up/analyzer_utils.py:74-113]().

```mermaid
graph TD
    Start["Call convertRegion(analyzer, start_ea, end_ea)"] --> DelItems["ida_bytes.del_items(start_ea, 0, length)"]
    DelItems --> SetType["analyzer.setCodeType(start_ea, end_ea, wanted_code_type)"]
    SetType --> PlanWait["idc.plan_and_wait(transition_ea, end_ea)"]
    PlanWait --> End["Region Re-analyzed"]

    classDef default font-family:monospace;
```
*Figure 1: Region conversion data flow bridging natural language intent to `convertRegion` and IDA API calls.*

Sources: `src/thumbs_up/analyzer_utils.py:57-113`, `src/thumbs_up/utils/code_regions.py:1-170`

---

## Function Scans & Intelligence Gathering

Before executing heuristic matching or pattern extraction, the analyzer builds an internal model of program features using `gatherIntel` and scans for unindexed subroutines via `functionScan`.

### Intelligence Calibration

`gatherIntel(analyzer, scs, sds)` prepares feature classifiers across code segments (`scs`) and data segments (`sds`):
1. Prepares the function classifier by calling `analyzer.func_classifier.prepare(scs)` [src/thumbs_up/analyzer_utils.py:22-23]().
2. If code contains embedded data, it observes local constants via `analyzer.locals_identifier.observeLocalConstants(scs)` [src/thumbs_up/analyzer_utils.py:25-26]().

### Clean Starts & Function Scanning

* `cleanStart(analyzer, scs, undef)`: Optionally undefines raw bytes in code segments using `sark.data.undefine`, marks recognized switch tables and function pointers, and forces IDA to re-plan analysis across the segments (`idc.plan_and_wait`) [src/thumbs_up/analyzer_utils.py:30-55]().
* `functionScan(analyzer, scs)`: Iterates line-by-line through code segments using `sark.Line`, detecting boundaries where execution flows transition into unrecognized code blocks or switch cases, thereby declaring new functions [src/thumbs_up/analyzer_utils.py:114-154]().

Sources: `src/thumbs_up/analyzer_utils.py:10-154`

---

## Pattern Observation & Alignment Heuristics

To recognize structural characteristics of binary formats and string tables, Karta implements mathematical pattern extraction in `src/thumbs_up/utils/pattern_observer.py` and `src/thumbs_up/utils/strings.py`.

### AlignmentPattern & CodePattern

* `AlignmentPattern`: Collects effective address records, computes greatest common divisors (`gcd`), filters outliers using pseudo-random sampling seeded by binary MD5 hashes, and determines structural byte alignments and padding bytes [src/thumbs_up/utils/pattern_observer.py:44-127]().
* `CodePattern`: Extracts assembly instruction sequences (mnemonics and operand structures) to match recurrent patterns across code blocks [src/thumbs_up/utils/pattern_observer.py:128-191]().

### StringIdentifier

`StringIdentifier` validates local and global ASCII strings within binary segments based on alphabet constraints, alignment bounds, null termination, and padding bytes [src/thumbs_up/utils/strings.py:17-121](). Global string validation checks global alignment, printable character sets, null bytes, and minimum length thresholds [src/thumbs_up/utils/strings.py:86-121](). Local string validation incorporates reference checks (`isDataConstant`) and format-string length rules [src/thumbs_up/utils/strings.py:122-153]().

Sources: `src/thumbs_up/utils/pattern_observer.py:44-127`, `src/thumbs_up/utils/strings.py:17-153`

---

## Code Metrics Evaluation

To evaluate the health and correctness of parsed code regions, `CodeMetric` (`src/thumbs_up/utils/code_metric.py`) collects statistics during code traversal.

### CodeMetric Class

The `CodeMetric` class tracks:
* Unexplored unknown bytes (`_unknown_count`) and illegal instructions (`_illegal_count`) [src/thumbs_up/utils/code_metric.py:34-36]().
* Function containment status (`_contains_functions`, `_containing_function`, `_starting_function`) [src/thumbs_up/utils/code_metric.py:36-40]().
* Nested alignment metrics (`_align_metric`) when `measure_align=True` [src/thumbs_up/utils/code_metric.py:41-43]().

```mermaid
graph TD
    Init["CodeMetric.__init__(analyzer, start_ea)"] --> Start["CodeMetric.start(line)"]
    Start --> RecordLoop["CodeMetric.record(line)"]
    RecordLoop --> CheckLegal{"analyzer.isLegalInsn(line)?"}
    CheckLegal -- No --> IncIllegal["_illegal_count += line.size"]
    CheckLegal -- Yes --> CheckUnknown{"line.is_unknown?"}
    CheckUnknown -- Yes --> IncUnknown["_unknown_count += line.size"]
    CheckUnknown -- No --> CheckFunc["sark.Function(line.start_ea)"]
    CheckFunc --> Stop["CodeMetric.stop(end_ea)"]
    Stop --> Metrics["Query unknowns(), illegals(), containsFunctions()"]

    classDef default font-family:monospace;
```
*Figure 2: Code Metric measurement workflow linking natural language metric analysis to `CodeMetric` methods.*

Sources: `src/thumbs_up/utils/code_metric.py:3-160`

---

# Page: Architecture Analyzers

# Architecture Analyzers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/thumbs_up/analyzers/__init__.py](src/thumbs_up/analyzers/__init__.py)
- [src/thumbs_up/analyzers/analyzer.py](src/thumbs_up/analyzers/analyzer.py)
- [src/thumbs_up/analyzers/analyzer_factory.py](src/thumbs_up/analyzers/analyzer_factory.py)
- [src/thumbs_up/analyzers/arm.py](src/thumbs_up/analyzers/arm.py)
- [src/thumbs_up/analyzers/intel.py](src/thumbs_up/analyzers/intel.py)
- [src/thumbs_up/analyzers/mips.py](src/thumbs_up/analyzers/mips.py)

</details>



## Purpose and Scope

The architecture analyzers module (`src/thumbs_up/analyzers/`) provides CPU-specific abstraction layers for Karta's machine learning-assisted binary analysis suite (*Thumbs Up*). Different processor architectures have distinct bitness rules, instruction alignments, code/data mixing behaviors, multi-mode instruction sets (such as ARM/Thumb or MIPS/Mips16), and pointer tagging mechanisms. The architecture analyzers encapsulate these low-level CPU rules, serving as the bridge between IDA Pro's database state and Karta's architecture-agnostic feature identifiers (`FunctionClassifier`, `FptrIdentifier`, `StringIdentifier`, `LocalsIdentifier`, and `SwitchIdentifier`).

Sources: `src/thumbs_up/analyzers/__init__.py:1-6` [src/thumbs_up/analyzers/__init__.py:1-5]()

---

## 1. The Base Analyzer Class

The core abstraction is defined by the `Analyzer` base class in `src/thumbs_up/analyzers/analyzer.py`. It establishes the interface for address manipulation, bitness handling, alignment checking, and component linkage across all CPU implementations.

### Key Attributes and Initialization

During initialization (`Analyzer.__init__`), the base class inspects the CPU bitness (`num_bits`) and configures architecture-independent routines for parsing and serializing memory addresses (`_address_parse_fn` and `_address_make_fn`) [src/thumbs_up/analyzers/analyzer.py:26-51]():

* **64-bit**: Uses `idc.get_qword` and `ida_bytes.create_data` with `FF_QWORD` (`"Q"` packing format).
* **32-bit**: Uses `idc.get_wide_dword` and `ida_bytes.create_data` with `FF_DWORD` (`"L"` packing format).
* **16-bit**: Uses `idc.get_wide_word` and `ida_bytes.create_data` with `FF_WORD` (`"H"` packing format).

It also initializes placeholders for the five core feature identifiers:
* `func_classifier` [src/thumbs_up/analyzers/analyzer.py:53]()
* `fptr_identifier` [src/thumbs_up/analyzers/analyzer.py:54]()
* `str_identifier` [src/thumbs_up/analyzers/analyzer.py:55]()
* `locals_identifier` [src/thumbs_up/analyzers/analyzer.py:56]()
* `switch_identifier` [src/thumbs_up/analyzers/analyzer.py:57]()

### Core Methods

| Method | Role / Description |
| :--- | :--- |
| `linkFunctionClassifier()` | Abstract method to instantiate and link the architecture-specific `FunctionClassifier` [src/thumbs_up/analyzers/analyzer.py:61-63](). |
| `addressSize()` | Returns the word size in bytes (`self._num_bits // 8`) [src/thumbs_up/analyzers/analyzer.py:85-91](). |
| `parseAdderss(ea)` | Parses an address from its stored byte representation at effective address `ea` [src/thumbs_up/analyzers/analyzer.py:93-102](). |
| `makeAddress(ea)` | Serializes and creates a data reference at effective address `ea` [src/thumbs_up/analyzers/analyzer.py:104-113](). |
| `isCodeContainsData()` | Returns `True` if code sections may contain embedded data immediates (default: `False`) [src/thumbs_up/analyzers/analyzer.py:115-125](). |
| `isCodeMixedWithData()` | Returns `True` if read-only data constants reside within the `.text` section [src/thumbs_up/analyzers/analyzer.py:127-137](). |
| `isCodeAligned(ea, code_type)` | Verifies if an address `ea` meets instruction alignment constraints [src/thumbs_up/analyzers/analyzer.py:139-149](). |

Sources: `src/thumbs_up/analyzers/analyzer.py:5-170` [src/thumbs_up/analyzers/analyzer.py:5-170]()

---

## 2. Architecture-Specific Implementations

Subclasses implement CPU-specific requirements, such as dual instruction set modes (ARM/Thumb, MIPS/Mips16) and pointer tagging.

### Intel / Metapc (`IntelAnalyzer`)

The Intel analyzer (`src/thumbs_up/analyzers/intel.py`) targets x86 and x86_64 architectures registered under IDA's `"metapc"` string [src/thumbs_up/analyzers/intel.py:138](). 

* **Code Types**: Supports a single code type (`0 - Intel`) [src/thumbs_up/analyzers/intel.py:66-70]().
* **Alignment**: Instruction alignment checks (`isCodeAligned`, `isCodeTransitionAligned`) unconditionally return `True` because x86 has variable-length instructions without strict power-of-2 alignment requirements [src/thumbs_up/analyzers/intel.py:72-96]().
* **Identifiers**: Links standard feature classifiers with fixed offsets (`function_feature_size = 6`, `function_inner_offset = 64`) [src/thumbs_up/analyzers/intel.py:13-25, 41-64]().

### ARM (`ArmAnalyzer`)

The ARM analyzer (`src/thumbs_up/analyzers/arm.py`) handles 32-bit and 64-bit ARM binaries with dual instruction set support.

* **Code Types**: Supports two code types (`0 - ARM`, `1 - THUMB`) [src/thumbs_up/analyzers/arm.py:71-76]().
* **Alignment & Transitions**: Enforces boundary checks where ARM instructions require 4-byte alignment and Thumb instructions require 2-byte alignment [src/thumbs_up/analyzers/arm.py:88-101](). Transition gaps enforce 4-byte alignment (`alignTransitionAddress`) [src/thumbs_up/analyzers/arm.py:103-128]().
* **Pointer Tagging**: Implements `cleanPtr` and `annotatePtr` to mask and unmask the lowest bit of code pointers, which encodes the Thumb execution state (`ptr_ea % 2`) [src/thumbs_up/analyzers/arm.py:131-154]().

### MIPS (`MipsAnalyzer`)

The MIPS analyzer (`src/thumbs_up/analyzers/mips.py`) supports standard MIPS and Mips16 instruction sets.

* **Code Types**: Supports `0 - MIPS` and `1 - Mips16` [src/thumbs_up/analyzers/mips.py:71-76]().
* **Data Mixing**: Sets `mixed_code_and_data=is_elf` during initialization to handle position-independent code (PIC) architectures where read-only data constants are embedded within text segments [src/thumbs_up/analyzers/mips.py:35-44]().
* **Pointer Tagging**: Uses `cleanPtr`, `annotatePtr`, and `ptrCodeType` to handle Mips16 instruction set indicators stored in pointer low-bits [src/thumbs_up/analyzers/mips.py:131-180]().

Sources: 
`src/thumbs_up/analyzers/intel.py:1-139` [src/thumbs_up/analyzers/intel.py:1-138](),
`src/thumbs_up/analyzers/arm.py:1-180` [src/thumbs_up/analyzers/arm.py:1-180](),
`src/thumbs_up/analyzers/mips.py:1-178` [src/thumbs_up/analyzers/mips.py:1-178]()

---

## 3. Analyzer Factory and Registry

The factory module (`src/thumbs_up/analyzers/analyzer_factory.py`) dynamically instantiates the appropriate analyzer based on IDA Pro's loaded database configuration.

### Factory Workflow

```mermaid
graph TD
    A["IDA_API: idaapi.get_inf_structure"] --> B["Factory: createAnalyzer"]
    B --> C{Query: info.is_64bit}
    C -- "True" --> D["Bitness: 64"]
    C -- "False" --> E{Query: info.is_32bit}
    E -- "True" --> F["Bitness: 32"]
    E -- "False" --> G["Bitness: 16"]
    D --> H["Lookup: info.procName in analyzers_factory"]
    F --> H
    G --> H
    H -- "Supported" --> I["Instantiation: ArmAnalyzer / MipsAnalyzer / IntelAnalyzer"]
    H -- "Unsupported" --> J["Error: Log Unsupported Processor"]
```
Sources: `src/thumbs_up/analyzers/analyzer_factory.py:1-48` [src/thumbs_up/analyzers/analyzer_factory.py:1-47]()

### Registry Mapping

Analyzers register themselves via `registerAnalyzer(cpu, init_fn)` during module import [src/thumbs_up/analyzers/analyzer_factory.py:38-47](). 

```mermaid
graph LR
    subgraph "Code Entity Space"
        R1["registerAnalyzer('metapc', IntelAnalyzer)"]
        R2["registerAnalyzer('arm', ArmAnalyzer)"]
        R3["registerAnalyzer('mips', MipsAnalyzer)"]
        F["analyzers_factory: dict"]
    end
    subgraph "Natural Language Space"
        CPU1["Intel x86/x64 Binary"]
        CPU2["ARM Firmware / ELF"]
        CPU3["MIPS Router Binary"]
    end
    CPU1 -->|"IDA procName: metapc"| R1
    CPU2 -->|"IDA procName: arm"| R2
    CPU3 -->|"IDA procName: mips"| R3
    R1 --> F
    R2 --> F
    R3 --> F
```
Sources: 
`src/thumbs_up/analyzers/analyzer_factory.py:38-48` [src/thumbs_up/analyzers/analyzer_factory.py:38-47](),
`src/thumbs_up/analyzers/intel.py:138-138` [src/thumbs_up/analyzers/intel.py:138-138]()

---

## 4. Component Architecture & Feature Linkage

Each analyzer acts as a central aggregator for feature extractors, linking classifiers and identifiers upon initialization.

```mermaid
graph TB
    subgraph "Code Entity Space"
        Base["Analyzer"]
        Sub1["IntelAnalyzer"]
        Sub2["ArmAnalyzer"]
        Sub3["MipsAnalyzer"]
        FC["FunctionClassifier: utils.function"]
        FI["FptrIdentifier: utils.fptr"]
        SI["StringIdentifier: utils.strings"]
        LI["LocalsIdentifier: utils.local_constants"]
        SFI["SwitchIdentifier: utils.switch_table"]
    end
    
    Base <|-- Sub1
    Base <|-- Sub2
    Base <|-- Sub3
    
    Sub1 -->|"linkFunctionClassifier"| FC
    Sub1 -->|"linkFptrIdentifier"| FI
    Sub1 -->|"linkStringIdentifier"| SI
    Sub1 -->|"linkLocalsIdentifier"| LI
    Sub1 -->|"linkSwitchIdentifier"| SFI
    
    Sub2 -->|"linkFunctionClassifier"| FC
    Sub2 -->|"linkFptrIdentifier"| FI
    Sub2 -->|"linkStringIdentifier"| SI
    Sub2 -->|"linkLocalsIdentifier"| LI
    Sub2 -->|"linkSwitchIdentifier"| SFI
    
    Sub3 -->|"linkFunctionClassifier"| FC
    Sub3 -->|"linkFptrIdentifier"| FI
    Sub3 -->|"linkStringIdentifier"| SI
    Sub3 -->|"linkLocalsIdentifier"| LI
    Sub3 -->|"linkSwitchIdentifier"| SFI
```
Sources: 
`src/thumbs_up/analyzers/analyzer.py:53-79` [src/thumbs_up/analyzers/analyzer.py:53-79](),
`src/thumbs_up/analyzers/intel.py:41-64` [src/thumbs_up/analyzers/intel.py:41-64](),
`src/thumbs_up/analyzers/arm.py:46-68` [src/thumbs_up/analyzers/arm.py:46-68](),
`src/thumbs_up/analyzers/mips.py:46-68` [src/thumbs_up/analyzers/mips.py:46-68]()

---

# Page: Feature Identifiers

# Feature Identifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/thumbs_up/utils/__init__.py](src/thumbs_up/utils/__init__.py)
- [src/thumbs_up/utils/code_regions.py](src/thumbs_up/utils/code_regions.py)
- [src/thumbs_up/utils/fptr.py](src/thumbs_up/utils/fptr.py)
- [src/thumbs_up/utils/function.py](src/thumbs_up/utils/function.py)
- [src/thumbs_up/utils/local_constants.py](src/thumbs_up/utils/local_constants.py)
- [src/thumbs_up/utils/pattern_observer.py](src/thumbs_up/utils/pattern_observer.py)
- [src/thumbs_up/utils/strings.py](src/thumbs_up/utils/strings.py)
- [src/thumbs_up/utils/switch_table.py](src/thumbs_up/utils/switch_table.py)

</details>



## Purpose and Scope
This page details the utility modules under `src/thumbs_up/utils/` that support the Thumbs Up analyzer suite. These components perform machine learning-based classification of function features, string and alignment observation, local constant and function pointer (fptr) identification, switch table resolution, and dynamic code region management during binary analysis.

---

## 1. Machine Learning Function Classifiers

The `FeatureClassifier` class implements a Random Forest-based machine learning classifier to detect function-related features and byte patterns under varying architectures and endianness conditions [src/thumbs_up/utils/function.py:19-44]().

### Key Attributes and Implementation
- **`_classifier`**: Underlying scikit-learn `RandomForestClassifier` instance [src/thumbs_up/utils/function.py:2-29]().
- **`extractSample(ea)`**: Samples byte values at calibrated offsets relative to an effective address (`ea`) [src/thumbs_up/utils/function.py:69-79]().
- **`calibrate(scoped_functions)`**: Executes a two-round calibration and test split (70% train, 30% test) to identify the most impactful byte offsets, pruning the feature set down to `_feature_size` [src/thumbs_up/utils/function.py:99-141]().
- **`train(scoped_functions)`**: Trains the random forest estimator using scoped functions after calibration completes [src/thumbs_up/utils/function.py:80-98]().

```mermaid
graph TD
    A["scoped_functions"] --> B["FeatureClassifier.calibrate"]
    B --> C["RandomForestClassifier"]
    C --> D["FeatureImportances"]
    D --> E["SelectedOffsets"]
    E --> F["FeatureClassifier.train"]
    F --> G["TrainedClassifier"]

    sub-section-sources
```
Sources: [src/thumbs_up/utils/function.py:19-157]()

---

## 2. String and Alignment Identifiers

Karta employs specialized pattern observers to detect ascii strings, alignment rules, and assembly instruction patterns [src/thumbs_up/utils/strings.py:1-36](), [src/thumbs_up/utils/pattern_observer.py:44-191]().

### Pattern Observers
- **`AlignmentPattern`**: Collects effective address records, computes greatest common divisors (`gcd`), and derives memory alignment boundaries and padding bytes [src/thumbs_up/utils/pattern_observer.py:44-127]().
- **`CodePattern`**: Extracts mnemonic and operand signatures from `sark` instructions to identify recurring structural patterns (such as sequences preceding switch tables) [src/thumbs_up/utils/pattern_observer.py:128-191]().

### String Identification
The `StringIdentifier` class manages global and local string heuristics, validating boundaries, character alphabets (`valid_ascii_string_chars`), null-termination, and alignment constraints [src/thumbs_up/utils/strings.py:17-153]().

```mermaid
graph TD
    A["RawMemoryBytes"] --> B["AlignmentPattern"]
    B --> C["AlignmentAndPad"]
    A --> D["StringIdentifier"]
    D --> E["isGlobalAsciiString"]
    D --> F["isLocalAsciiString"]
    E --> G["ValidStringRecords"]
    F --> G

    sub-section-sources
```
Sources: [src/thumbs_up/utils/pattern_observer.py:44-191](), [src/thumbs_up/utils/strings.py:17-153]()

---

## 3. Function Pointers and Local Constants

Local data constants and function pointers (fptrs) within code segments are tracked and validated via dedicated identifier classes [src/thumbs_up/utils/fptr.py:26-44](), [src/thumbs_up/utils/local_constants.py:6-19]().

### Function Pointer Identifier (`FptrIdentifier`)
- Collects reference pointers and maintains mappings from target code addresses to source pointer references [src/thumbs_up/utils/fptr.py:26-54]().
- Enforces locality rules (`FPTR_LOCALITY_RANGE = 0x100`) and verifies that pointed addresses correspond to valid code segments, prologues, or instruction boundaries [src/thumbs_up/utils/fptr.py:15-44](), [src/thumbs_up/utils/fptr.py:174-177]().
- Supports persistence and debugging via pickle serialization (`ref_ptrs_path`, `ptr_mappings_path`) [src/thumbs_up/utils/fptr.py:23-64]().

### Local Constants Identifier (`LocalsIdentifier`)
- Uses local strings as representatives to deduce alignment and padding patterns for in-code numeric constants [src/thumbs_up/utils/local_constants.py:17-56]().
- Filters redundant code references via `filterCRefs()` and locates local ascii strings or typed numeric data constants (`FF_WORD`, `FF_DWORD`, `FF_QWORD`) [src/thumbs_up/utils/local_constants.py:58-142]().

```mermaid
graph TD
    A["CodeSegments"] --> B["LocalsIdentifier"]
    B --> C["StringIdentifier.observeLocalStrings"]
    C --> D["LocalConstantsAlignment"]
    D --> E["LocalsIdentifier.locateLocalConstants"]
    E --> F["FptrIdentifier.isValidCodePtr"]
    F --> G["MarkedCodePointers"]

    sub-section-sources
```
Sources: [src/thumbs_up/utils/fptr.py:26-177](), [src/thumbs_up/utils/local_constants.py:6-151]()

---

## 4. Switch Tables and Code Regions

Switch table structures and dynamic code regions are analyzed and maintained during execution phases [src/thumbs_up/utils/switch_table.py:15-32](), [src/thumbs_up/utils/code_regions.py:1-169]().

### Switch Identifier (`SwitchIdentifier`)
- Scans instructions for IDA-recognized switch structures using `idaapi.get_switch_info()` [src/thumbs_up/utils/switch_table.py:15-156]().
- Extracts table entry boundaries, validates jump table element sizes against target address sizes, and marks code pointers and cross-references aggressively (`markSwitchTables`) [src/thumbs_up/utils/switch_table.py:83-111]().

### Code Regions Manager (`CodeRegions` / `CodeRegion`)
- Maintains a sorted, memory-ordered list of active code regions and their associated CPU code types [src/thumbs_up/utils/code_regions.py:1-72]().
- Handles dynamic region merging, resizing, and type conversion propagation during iterative binary analysis passes [src/thumbs_up/utils/code_regions.py:98-169]().

```mermaid
graph TD
    A["CodeSegments"] --> B["SwitchIdentifier"]
    B --> C["idaapi.get_switch_info"]
    C --> D["SwitchTableEntries"]
    D --> E["SwitchIdentifier.markSwitchTables"]
    E --> F["CodeRegions"]
    F --> G["CodeRegions.convert"]
    G --> H["CodeRegions.resizeStart"]

    sub-section-sources
```
Sources: [src/thumbs_up/utils/switch_table.py:15-161](), [src/thumbs_up/utils/code_regions.py:1-169]()

---

## Natural Language to Code Entity Mapping

The following diagrams bridge conceptual feature extraction operations with their concrete implementations across the codebase.

```mermaid
graph LR
    MLClassifier["ML Function Classifier"] --> FeatureClassifier["FeatureClassifier"]
    RFEstimator["Random Forest Estimator"] --> RandomForestClassifier["RandomForestClassifier"]
    PtrTracker["Function Pointer Tracker"] --> FptrIdentifier["FptrIdentifier"]
    StringParser["Global/Local String Parser"] --> StringIdentifier["StringIdentifier"]

    sub-section-sources
```
Sources: [src/thumbs_up/utils/function.py:19-29](), [src/thumbs_up/utils/fptr.py:26-54](), [src/thumbs_up/utils/strings.py:17-53]()

```mermaid
graph LR
    ConstantLocator["In-Code Constant Locator"] --> LocalsIdentifier["LocalsIdentifier"]
    SwitchTableParser["Switch Table Parser"] --> SwitchIdentifier["SwitchIdentifier"]
    CodeRegionManager["Code Region Manager"] --> CodeRegions["CodeRegions"]
    PatternObserver["Alignment & Code Pattern Observer"] --> AlignmentPattern["AlignmentPattern"]

    sub-section-sources
```
Sources: [src/thumbs_up/utils/local_constants.py:6-31](), [src/thumbs_up/utils/switch_table.py:15-40](), [src/thumbs_up/utils/code_regions.py:59-76](), [src/thumbs_up/utils/pattern_observer.py:44-143]()

---

# Page: Project Infrastructure

# Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [setup.py](setup.py)

</details>



## Purpose and Scope

The Project Infrastructure subsystem governs the packaging, distribution, automated testing, code style enforcement, and documentation generation for the Karta codebase. Distribution and dependencies are defined via `[setup.py:1-25]()`, ensuring compatibility with Python 3 and modern IDA Pro environments. Automated checks, validation scripts, and documentation engines maintain code hygiene and user guides across releases.

As this is a parent page, high-level summaries are provided below. For deep technical details, consult the respective child pages:
- For testing procedures and CI pipelines, see [Testing & CI](#8.1).
- For documentation configuration and Sphinx building, see [Documentation Build](#8.2).

```mermaid
graph TD
    A["Project Infrastructure"] --> B["Testing & CI"]
    A --> C["Documentation Build"]
    B --> D["setup.py"]
    B --> E["CONTRIBUTING.md"]
    C --> F["docs/conf.py"]
    C --> G["docs/index.rst"]
```
Sources: [setup.py:1-25](), [docs/conf.py:41-83](), [docs/index.rst:6-40](), [CONTRIBUTING.md:30-43]()

---

## Infrastructure Architecture Mapping

The following diagram bridges natural language descriptions of the infrastructure components to their concrete implementation files and configuration entities within the repository.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Pkg["Python Package Setup"]
        Lint["Style & Docstring Linters"]
        CI["Continuous Integration"]
        Docs["Sphinx Documentation"]
    end

    subgraph "Code Entity Space"
        SP["setup.py"]
        TP["tests.py"]
        FL["flake8 src"]
        DC["docs/conf.py"]
        DR["docs/index.rst"]
    end

    Pkg --> SP
    Lint --> TP
    Lint --> FL
    CI --> TP
    Docs --> DC
    Docs --> DR
```
Sources: [setup.py:1-25](), [docs/conf.py:41-83](), [docs/index.rst:6-40](), [CONTRIBUTING.md:30-43]()

---

## 8.1 Testing & CI

Karta relies on a structured validation workflow combining local utility scripts and automated continuous integration services. Code style and docstring formatting standards are enforced using `pydocstyle` and `flake8` as outlined in `[CONTRIBUTING.md:30-43]()`. Package dependencies and metadata required for installation and testing are specified in `[setup.py:19-24]`.

For complete details on execution scripts, configuration files, and pipeline definitions, see [Testing & CI](#8.1).

Sources: [setup.py:19-24](), [CONTRIBUTING.md:30-43]()

---

## 8.2 Documentation Build

Documentation for Karta is generated using Sphinx and hosted on ReadTheDocs, referencing the master document structure defined in `[docs/index.rst:6-40]()`. The build environment is configured via `[docs/conf.py:41-83]()`, applying the `sphinx_rtd_theme` layout and parsing Markdown files via `recommonmark`.

For detailed information on writing guidelines, Sphinx extensions, and build commands, see [Documentation Build](#8.2).

Sources: [docs/conf.py:41-83](), [docs/index.rst:6-40]()

---

# Page: Testing & CI

# Testing & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sourceguard.yml](.github/workflows/sourceguard.yml)
- [.travis.yml](.travis.yml)
- [setup.cfg](setup.cfg)
- [tests.py](tests.py)

</details>



The testing and continuous integration infrastructure of Karta ensures code quality, adherence to style guidelines, and documentation standard compliance across the repository. This page covers the test script implementation (`tests.py`), the style and linting configuration (`setup.cfg`), and the automated CI pipelines (`.travis.yml` and `.github/workflows/sourceguard.yml`).

---

## Test Suite Implementation (`tests.py`)

The primary automated check is implemented in `tests.py`, which serves as a documentation style and docstring verification harness. It scans the `src` directory for Python modules and validates them using `pydocstyle`.

### Core Functions and Workflow

- `fileList()`: Recursively walks the `src` directory defined by `SRC_DIR` and aggregates all `.py` files while explicitly filtering out any `__init__.py` modules [tests.py:7-10]().
- **Docstring Compliance Check**: Iterates over the discovered file list and passes them to `pydocstyle.check()`, ignoring a specific set of rules (`D100`, `D104`, `D413`, `D213`, `D203`, `D402`, `D407`, `D416`, `D417`) [tests.py:13-18]().
- **Exit Status**: Collects any compliance failures, prints them to standard output, and exits with code `1` on failure or `0` on success [tests.py:15-23]().

```mermaid
graph TD
    A["Main Execution"] --> B["fileList()"]
    B --> C["src/ Directory Walk"]
    C --> D["Filter out __init__.py"]
    D --> E["file_list Collection"]
    E --> F["pydocstyle.check(file_list, ignore=...)"]
    F --> G{"Passed?"}
    G -- "Yes" --> H["exit(0)"]
    G -- "No" --> I["exit(1)"]

    sub5["Code Entity Mapping"]
    class B fileList
    class F pydocstyle
```
*Diagram 1: Docstring validation data flow mapping natural test requirements to `tests.py` routines.*

Sources: `tests.py:1-24`

---

## Linting & Style Configuration (`setup.cfg`)

Code style is enforced using `flake8`. The configuration is centrally located in `setup.cfg`, which defines specific style exceptions, error code ignores, and path exclusions to maintain codebase readability without breaking legacy patterns.

### Flake8 Settings

The `[flake8]` section specifies:
- **Exclusions**: Skips `.git` directories and all `__init__.py` files (`exclude = .git,__init__.py`) [setup.cfg:1-2]().
- **Ignored Errors**: Bypasses formatting warnings related to whitespace and spacing (`E272`, `E501`, `E502`, `E221`, `E302`, `E241`, `E126`, `E127`, `E128`, `E266`, `E731`, `F405`, `F403`) [setup.cfg:1-3]().

Sources: `setup.cfg:1-6`

---

## Continuous Integration Workflows

Karta utilizes two continuous integration systems: Travis CI for running tests and linter checks on every build, and GitHub Actions for executing security and code analysis scans.

### Travis CI Pipeline (`.travis.yml`)

The Travis CI environment is configured for Python 3.8 on an Ubuntu Xenial distribution with pip caching enabled [.travis.yml:1-6]().

The installation and execution pipeline consists of:
1. **Dependency Installation**: `pip install -r requirements.txt` [.travis.yml:7-8]().
2. **Linting Check**: Executes `flake8` to validate syntax and style rules [.travis.yml:9-10]().
3. **Docstring Test Suite**: Executes `python tests.py` to check docstring formatting [.travis.yml:9-10]().

### GitHub Actions Workflows (`.github/workflows/sourceguard.yml`)

Security and static analysis are handled via GitHub Actions. The `SourceGuard Code Analysis` workflow triggers on every `push` event [.github/workflows/sourceguard.yml:1-2]().

- **Containerized Execution**: Runs inside an `ubuntu-latest` runner utilizing the `sourceguard/sourceguard-cli` container image [.github/workflows/sourceguard.yml:4-7]().
- **Action Step**: Invokes the `CheckPointSW/sourceguard-action@main` step, securely passing `SG_CLIENT_ID` and `SG_SECRET_KEY` secrets for repository scanning [.github/workflows/sourceguard.yml:8-13]().

```mermaid
graph TD
    A["Push Event"] --> B[".travis.yml Pipeline"]
    A --> C[".github/workflows/sourceguard.yml"]

    B --> D["pip install -r requirements.txt"]
    D --> E["flake8 Linter"]
    E --> F["python tests.py"]

    C --> G["sourceguard/sourceguard-cli Container"]
    G --> H["CheckPointSW/sourceguard-action@main"]

    sub6["CI Pipeline Mapping"]
    class E flake8
    class F tests_py
    class H sourceguard
```
*Diagram 2: Continuous Integration build and validation pipelines.*

Sources: `.travis.yml:1-10`, `.github/workflows/sourceguard.yml:1-14`

---

# Page: Documentation Build

# Documentation Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/make.bat](docs/make.bat)
- [docs/requirements.txt](docs/requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope
This page details the documentation build infrastructure for the Karta codebase. Karta uses Sphinx with the ReadTheDocs theme (`sphinx_rtd_theme`) to generate its official documentation site (hosted at ReadTheDocs). The build system consists of Sphinx configuration parameters, a master reStructuredText `toctree` index, standard Makefile and batch build runners, and documentation-specific Python requirements.

Sources: [README.md:1-26](), [docs/conf.py:1-42](), [docs/index.rst:1-40](), [docs/requirements.txt:1-1]()

---

## Sphinx Configuration (`docs/conf.py`)
The documentation behavior, styling, extension loading, and project metadata are controlled by [docs/conf.py](). 

Key configuration components include:
* **Project Metadata**: Defines the project name as `Karta`, author (`Eyal Itkin`), version, and release identifiers (`2.1.0`) [docs/conf.py:22-29]().
* **Source Parsers & Suffixes**: Configures Sphinx to handle both reStructuredText (`.rst`) and Markdown (`.md`) files via `recommonmark.parser.CommonMarkParser` [docs/conf.py:47-56]().
* **HTML Theme**: Applies the `sphinx_rtd_theme` for the ReadTheDocs visual layout [docs/conf.py:82-82]().
* **Exclusions**: Ignores build artifacts (`_build`) and system files (`Thumbs.db`, `.DS_Store`) [docs/conf.py:68-71]().

```mermaid
graph TD
    conf["docs/conf.py"] --> meta["Project Metadata v2.1.0"]
    conf --> theme["html_theme = sphinx_rtd_theme"]
    conf --> parser["source_parsers = CommonMarkParser"]
    parser --> formats["Source Suffixes: .rst, .md"]
    
    sub: "Code Entity Space"
    class conf codeEntity;
    class meta,theme,parser,formats naturalSpace;
```
*Sources: [docs/conf.py:1-83]()*

---

## Master Table of Contents (`docs/index.rst`)
The landing page and root navigation tree are defined in [docs/index.rst](). It organizes the documentation into multiple hidden and visible `toctree` sections covering the User Guide, version support, matching guidelines, and modular architecture.

The structure incorporates four primary toctree blocks:
1. **User Guide**: `Installation`, `Thumbs Up`, `Open Source Fingerprinting`, `Matching supported libraries` [docs/index.rst:6-14]()
2. **Supporting new versions**: `Compiling a configuration`, `Compilation Guidelines`, `Supporting a new library` [docs/index.rst:16-24]()
3. **Matching Guidelines**: `matching_basics`, `scoring_tips` [docs/index.rst:25-32]()
4. **Modularity**: `disassembler`, `file_layer` [docs/index.rst:33-40]()

```mermaid
graph TD
    index["docs/index.rst"] --> ug["User Guide Toctree"]
    index --> sv["Supporting New Versions Toctree"]
    index --> mg["Matching Guidelines Toctree"]
    index --> mod["Modularity Toctree"]
    
    ug --> Inst["Installation"]
    ug --> TU["Thumbs Up"]
    ug --> OSF["Open Source Fingerprinting"]
    
    mod --> Dis["disassembler"]
    mod --> FL["file_layer"]

    sub: "Code Entity Space"
    class index codeEntity;
    class ug,sv,mg,mod,Inst,TU,OSF,Dis,FL naturalSpace;
```
*Sources: [docs/index.rst:1-40]()*

---

## Build Automation Scripts (`Makefile` & `make.bat`)
To compile the Sphinx documentation locally or in CI pipelines, Karta provides automation scripts for Unix (`docs/Makefile`) and Windows (`docs/make.bat`).

* **`docs/Makefile`**: Defines standard Sphinx make targets (`html`, `help`, clean builds) utilizing `sphinx-build` with `SOURCEDIR = .` and `BUILDDIR = _build` [docs/Makefile:5-19]().
* **`docs/make.bat`**: Provides equivalent command-line automation for Windows CMD environments, including error handling (errorlevel `9009`) if the `sphinx-build` executable is missing from the system `PATH` [docs/make.bat:7-35]().

```mermaid
graph TD
    CLI["CLI Command"] -->|Unix Make| MK["docs/Makefile"]
    CLI -->|Windows Batch| BAT["docs/make.bat"]
    
    MK --> SB["sphinx-build"]
    BAT --> SB
    
    SB --> Out["_build/html Output"]

    sub: "Code Entity Space"
    class MK,BAT,SB codeEntity;
    class CLI,Out naturalSpace;
```
*Sources: [docs/Makefile:1-19](), [docs/make.bat:1-35]()*

---

## Documentation Requirements (`docs/requirements.txt`)
The Python package dependencies required specifically for building the documentation pages are isolated in [docs/requirements.txt]().

* **`sphinx_rtd_theme`**: The primary theme package ensuring compatibility with ReadTheDocs rendering engines [docs/requirements.txt:1-1]().

Sources: [docs/requirements.txt:1-1]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [setup.py](setup.py)
- [src/core/matching_engine.py](src/core/matching_engine.py)
- [src/libs/__init__.py](src/libs/__init__.py)
- [src/libs/icu.py](src/libs/icu.py)
- [src/libs/libjpeg.py](src/libs/libjpeg.py)
- [src/libs/libvpx.py](src/libs/libvpx.py)
- [src/thumbs_up/analyzer_utils.py](src/thumbs_up/analyzer_utils.py)

</details>



## Purpose and Scope

This page defines the core terminology used across the Karta codebase and documentation. It maps high-level reverse engineering and matching concepts to their specific implementations, classes, functions, and modules within the repository.

Sources: `README.md:14-24](), [docs/index.rst:54-66]()

---

## Core Matching & Architecture Terms

### Anchor
An **anchor** is a highly reliable function matched early in the binary analysis process to serve as a fixed coordinate. Anchors establish rigid boundaries and alignment points, reducing the search space from $N$ (total binary functions) to $K$ (source functions within an isolated file or region).
* **Implementation:** Defined in configuration handlers (`config/anchor.py`) and processed by `MatchEngine.loadAndMatchAnchors()` in `[src/core/matching_engine.py:142-155]()`.

### Island
An **island** represents a contiguous sequence of unresolved functions located between established anchors or file boundaries. The matching engine processes islands iteratively to propagate matches outward from anchors.
* **Implementation:** Managed inside matching iteration routines within `[src/core/matching_engine.py:6-27]()`.

### File Layer
The **file layer** abstracts source file boundaries and maps how individual source files translate into compiled segments within a binary. It tracks file limits, offsets, and function arrays.
* **Implementation:** Represented via `FileMatch` structures and file mappings in `[src/core/matching_engine.py:16-47]()`.

### Canonical Representation
A **canonical representation** is the standardized signature or feature set of a function context used to score and compare functions across source and binary domains (e.g., call graphs, local constants, instruction mnemonics).
* **Implementation:** Built and compared through function context modules in `[src/core/matching_engine.py:6-52]()`.

### Effective Address (EA)
An **effective address** (`ea`) refers to a concrete memory address in the target binary being analyzed by the disassembler backend.
* **Implementation:** Tracked via `_bin_matched_ea` and `bin_functions_ctx` in `[src/core/matching_engine.py:14-48]()`.

### Diagram: Natural Language Space to Code Entity Space (Matching Engine)

```mermaid
graph TD
    Anchor["Anchor Function"] -->|MappedBy| MatchEngine["MatchEngine.loadAndMatchAnchors()"]
    Island["Island (Unresolved Region)"] -->|ProcessedBy| MatchEngine
    FileLayer["File Layer / FileMatch"] -->|TracksBoundaries| MatchEngine
    CanonicalRep["Canonical Representation"] -->|ScoresFunctions| MatchEngine
    EA["Effective Address (ea)"] -->|IndexedIn| BinMatched["MatchEngine._bin_matched_ea"]

    MatchEngine -->|Reference| SrcCtx["MatchEngine.src_functions_ctx"]
    MatchEngine -->|Reference| BinCtx["MatchEngine.bin_functions_ctx"]
```
Sources: `[src/core/matching_engine.py:6-52]()`, `[src/core/matching_engine.py:142-155]()`

---

## Library Fingerprinting & Identification Terms

### Seeker
A **seeker** is a modular component responsible for detecting the presence of a specific open-source or closed-source library within a binary and extracting its version strings.
* **Implementation:** Inherits from the base `Seeker` class in `[src/libs/lib_template.py:1-62]()`, with concrete implementations such as `icuSeeker` in `[src/libs/icu.py:3-61]()` and `LibJPEGSeeker` in `[src/libs/lib_factory.py:1-24]()`.

### Seeker Factory
The **seeker factory** is a centralized registry and lookup mechanism that instantiates and manages all available library seekers.
* **Implementation:** Defined in `[src/libs/lib_factory.py:1-24]()` and imported via `[src/libs/__init__.py:1-19]()`.

### Diagram: Natural Language Space to Code Entity Space (Seekers)

```mermaid
graph TD
    LibrarySeeker["Open-Source Seeker"] -->|InheritsFrom| SeekerBase["lib_template.Seeker"]
    SeekerRegistry["Seeker Factory"] -->|Registers| SeekerBase
    VersionFingerprint["Version Fingerprinting"] -->|ImplementedIn| SeekerIdentify["Seeker.identifyVersions()"]
    LibraryPresence["Library Detection"] -->|ImplementedIn| SeekerSearch["Seeker.searchLib()"]

    SeekerBase -->|FactoryLookup| LibFactory["lib_factory.py"]
```
Sources: `[src/libs/lib_template.py:1-62](), [src/libs/lib_factory.py:1-24](), [src/libs/icu.py:3-61]()`

---

## Analysis & Machine Learning Terms

### Thumbs Up
**Thumbs Up** is a machine learning-assisted analysis and improvement suite designed to correct disassembler shortcomings, identify code regions, classify functions, and resolve indirect control flows in complex firmware or stripped ELF binaries.
* **Implementation:** Located in `[src/thumbs_up/analyzer_utils.py:1-28]()`.

### Code Type
**Code type** defines the architectural state or compilation mode of a memory region (e.g., ARM vs. Thumb mode, or distinguishing code from data regions).
* **Implementation:** Managed via utilities like `convertRegion()` and `resizeRegion()` in `[src/thumbs_up/analyzer_utils.py:57-113]()`.

---

## Summary of Code Pointers

| Term | Primary Class / Function | File Reference |
| :--- | :--- | :--- |
| **MatchEngine** | `MatchEngine` | `[src/core/matching_engine.py:6-52]()` |
| **Anchor Loading** | `loadAndMatchAnchors()` | `[src/core/matching_engine.py:142-155]()` |
| **Seeker Base** | `Seeker` | `[src/libs/lib_template.py:1-62]()` |
| **Seeker Factory** | `lib_factory` | `[src/libs/lib_factory.py:1-24]()` |
| **Region Conversion** | `convertRegion()` | `[src/thumbs_up/analyzer_utils.py:57-73]()` |
| **Function Scan** | `functionScan()` | `[src/thumbs_up/analyzer_utils.py:114-154]()` |

Sources: `[src/core/matching_engine.py:6-52](), [src/libs/lib_template.py:1-62](), [src/thumbs_up/analyzer_utils.py:57-154]()`