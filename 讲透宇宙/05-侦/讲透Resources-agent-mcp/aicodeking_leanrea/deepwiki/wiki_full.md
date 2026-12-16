# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench/BENCHMARK.md](bench/BENCHMARK.md)
- [leanrea/SKILL.md](leanrea/SKILL.md)

</details>



leanrea is a lightweight, 8 KB reverse-engineering skill (`leanrea/SKILL.md`) designed to replace heavy Model Context Protocol (MCP) tool servers like REA (Reverse Engineer Anything) [README.md:1-6]. Instead of provisioning hundreds of specialized MCP tools that bloat context windows and increase token costs, leanrea provides the agent with direct, highly-optimized CLI command recipes and evidence discipline rules [README.md:5-12, leanrea/SKILL.md:1-19]. The agent leverages standard local shell tools (such as `file`, `otool`, `nm`, `asar`, and `rg`) to inspect binaries, web bundles, and packages directly [README.md:5-6].

Sources: [README.md:1-13](), [leanrea/SKILL.md:1-19]()

```mermaid
graph TD
    sub0["Natural Language Space"]
    sub1["Code Entity Space"]
    sub0 --> sub1
    
    sub0 --- A["User Prompt '/leanrea'"]
    sub1 --- B["leanrea/SKILL.md"]
    sub1 --- C["bench/run_all.sh"]
    
    A -->|"Invokes Skill"| B
    B -->|"Executes Local Shell via Bash"| D["System CLI Tools (otool, asar, rg)"]
    C -->|"Orchestrates Matrix"| E["bench/run.py"]

    style sub0 fill:none,stroke:none
    style sub1 fill:none,stroke:none
```
Sources: [README.md:5-74](), [leanrea/SKILL.md:1-30](), [bench/BENCHMARK.md:79]()

## Headline Benchmark Results

Evaluated via Claude Code headless (`claude -p`) using Sonnet 5.5 on macOS arm64 across 4 reverse-engineering tasks (`electron`, `native`, `go`, `deep`), leanrea achieves parity or superiority in accuracy while radically reducing resource consumption compared to the full REA MCP server [README.md:14-24, bench/BENCHMARK.md:1-15].

| Arm | Total Wall Time | Cost | Turns | Tokens | Score |
|---|---|---|---|---|---|
| **leanrea** | **388 s** | **$2.17** | **55** | **2.40 M** | 74/75 [README.md:20] |
| no skill | 479 s | $2.21 | 81 | 3.11 M | 67/75 [README.md:21] |
| REA (MCP + skill) | 627 s | $3.36 | 124 | 5.93 M | 75/75 [README.md:22] |

Compared to REA, leanrea achieves **38% less wall time, 35% lower cost, 56% fewer turns, and 60% fewer tokens** at equivalent task accuracy [README.md:24]. Furthermore, context overhead telemetry indicates that loading REA's 207 MCP tools inflates context windows up to `400.7k tokens` ($1.60), whereas leanrea's single skill file maintains a lean footprint of `34.5k tokens` ($0.09) [README.md:7-13, bench/BENCHMARK.md:55-65].

Sources: [README.md:14-41](), [bench/BENCHMARK.md:1-74]()

```mermaid
graph TD
    sub0["Natural Language Space"]
    sub1["Code Entity Space"]
    sub0 --> sub1

    sub0 --- F["High-Level Evaluation Task"]
    sub1 --- G["bench/tasks.json"]
    sub1 --- H["bench/results/final.jsonl"]

    F -->|"Executes Matrix"| G
    G -->|"Logs Telemetry"| H
    H -->|"Measures Efficiency"| I["leanrea vs REA MCP"]

    style sub0 fill:none,stroke:none
    style sub1 fill:none,stroke:none
```
Sources: [README.md:16-24](), [bench/BENCHMARK.md:10-40](), [bench/results/final.jsonl]()

## Goals and Repository Layout

The repository is structured to provide both the standalone skill definition and a rigorous benchmarking framework [README.md:1-6, README.md:97-106]. 

- `leanrea/`: Contains the primary standalone skill package (`leanrea/SKILL.md`) that can be integrated into any agent supporting skills [README.md:9, README.md:64-70].
- `bench/`: Contains the end-to-end benchmark suite, including setup scripts (`bench/setup.sh`), run orchestration (`bench/run_all.sh`, `bench/run.py`), task definitions (`bench/tasks.json`), context probes (`bench/ctx.sh`), and raw metric outputs (`bench/results/final.jsonl`) [README.md:97-108, bench/BENCHMARK.md:79-80].

Sources: [README.md:1-13](), [README.md:97-108]()

## Child Pages

For detailed information regarding installation workflows, repository structure, and operational mechanics, please refer to the child pages:

- **[Installation and Usage](#1.1)** — Covers installation via `npx skills add aicodeking/leanrea`, global and agent-specific CLI flags, manual copying to `~/.claude/skills`, updating mechanisms, and invoking `/leanrea` within chat sessions [README.md:48-74].
- **[Repository Layout and Licensing](#1.2)** — Covers file distributions across `leanrea/` and `bench/`, ignored local working directories (`bench/work/`, `bench/rea_tools.json`, `__pycache__`), and MIT license terms [README.md:110-113].

Sources: [README.md:48-74](), [README.md:110-113]()

---

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the installation, configuration, updating procedures, and runtime invocation patterns for `leanrea`. It covers automated installation via the `skills` CLI with various global and agent-specific flags, manual deployment to `~/.claude/skills/`, fallback strategies for agents lacking direct skill support, and chat-based invocation using the `/leanrea` command interface.

Sources: [README.md:48-75]()

---

## Installation Methods

`leanrea` is distributed as a lightweight skill package containing a single `SKILL.md` file [README.md:1-11](). It can be installed automatically using the `skills` CLI or manually copied into agent skill directories.

### Automated Installation via `skills` CLI

The standard installation path uses `npx skills add` [README.md:51](), which queries the registry, locates `aicodeking/leanrea`, and prompts for target agent integration [README.md:53-55]().

Common configuration flags control scope and interactivity:
* Default local project install: `npx skills add aicodeking/leanrea` [README.md:51]()
* Global user-level install (available in all projects): `npx skills add aicodeking/leanrea -g` [README.md:58]()
* Targeted non-interactive install for Claude Code: `npx skills add aicodeking/leanrea -a claude-code -y` [README.md:59]()
* Universal install across all supported agents globally: `npx skills add aicodeking/leanrea -g -a '*' -y` [README.md:60]()

### Manual Installation

For environments without CLI tool access, `leanrea` can be installed by cloning the repository and moving the skill directory to the local Claude skills path [README.md:64-68]():

```sh
git clone https://github.com/aicodeking/leanrea
mkdir -p ~/.claude/skills && cp -R leanrea/leanrea ~/.claude/skills/
```

### Fallback System Prompt Integration

For agents that do not natively support skill loading directories, the contents of `leanrea/SKILL.md` can be copied directly into the agent's system prompt or workspace rules file as plain text [README.md:69]().

```mermaid
graph TD
    A["UserCommand"] -->|npx skills add| B["skills_cli_resolver"]
    B --> C["GitHubRegistry_aicodeking_leanrea"]
    C --> D["LocalSkillTarget"]
    D --> E["UserGlobalDir_dotclaude_skills"]
    D --> F["ProjectLocalDir_dot_skills"]
    
    sub>Natural Language Space to Code Entity Space]
    style sub fill:none,stroke:none
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [README.md:48-70]()*

---

## Updating the Skill

Keeping `leanrea` synchronized with upstream updates depends on the chosen installation method. 

* For automated installations managed by the `skills` CLI, run the update command [README.md:61]():
  ```sh
  npx skills update leanrea
  ```
* For manual installations, update via `git pull` inside the repository clone and re-copy the skill directory:
  ```sh
  cd leanrea && git pull
  cp -R leanrea ~/.claude/skills/
  ```

Sources: [README.md:61-68]()

---

## Invoking `/leanrea` in Chat

Once installed, agents parse the frontmatter and rules defined in `SKILL.md`, enabling slash-command invocation in chat interfaces such as Claude Code [README.md:71-74]().

### Invocation Syntax

Invoking the skill requires passing a target query or investigation objective [README.md:73]():

```text
/leanrea How does the search feature in Foo.app work? Show the evidence.
```

### Execution and Data Flow

When `/leanrea` is triggered, the agent intercepts the prompt, loads the embedded tool router and first-move recipes from `SKILL.md`, and directly executes native shell commands (such as `rg`, `otool`, `asar`, and `nm`) without routing through an intermediate Model Context Protocol (MCP) server layer [README.md:5-6, 76-95]().

```mermaid
sequenceDiagram
    participant User as UserChat
    participant Agent as ClaudeAgent
    participant Skill as SKILL_md_Router
    participant Shell as BashEnvironment

    User->>Agent: "/leanrea How does Foo.app work?"
    Agent->>Skill: Load rules, fast-paths, and first-move commands
    Skill-->Agent: Return target recon recipe (e.g., asar extract + rg -uu)
    Agent->>Shell: Execute direct command (e.g., otool, nm, rg)
    Shell-->Agent: Raw CLI output
    Agent->>User: Synthesized findings with evidence discipline
```
*Sources: [README.md:5-6, 71-95]()*

---

## Summary of Configuration Flags

| Flag Combination | Scope | Interactivity | Target Agent |
|------------------|-------|---------------|--------------|
| `npx skills add aicodeking/leanrea` | Project-local | Interactive prompt | User choice |
| `-g` | Global user-level (`~/.skills` or equivalent) | Interactive prompt | User choice |
| `-a claude-code -y` | Project-local | Non-interactive (`-y`) | Claude Code (`claude-code`) |
| `-g -a '*' -y` | Global user-level | Non-interactive (`-y`) | All supported agents (`'*'`) |

Sources: [README.md:56-62]()

---

# Page: Repository Layout and Licensing

# Repository Layout and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This page details the structural organization of the `leanrea` repository, the role of ignored runtime artifacts governed by `.gitignore`, and the terms of the MIT license under which the software is distributed.

## Purpose and Scope

The scope of this page is to document the file system footprint of the `leanrea` repository, explain why certain directories and files are excluded from version control to maintain a clean workspace and prevent credential or artifact leakage, and outline the legal permissions granted by the project's open-source licensing.

Sources: [.gitignore:1-4](), [LICENSE:1-21]()

---

## Repository Artifacts and Ignored Files

The root level of the `leanrea` repository contains configuration, documentation, and benchmark suites. To prevent ephemeral runtime files, benchmark workspaces, and Python build caches from polluting git history, standard exclusion patterns are enforced via [.gitignore:1-4]().

The following table summarizes the primary ignored paths and their operational purposes:

| Ignored Path / Pattern | Target Entity in Codebase | Purpose & Description |
| :--- | :--- | :--- |
| `bench/work/` | `[bench/work/]()` | Ephemeral directory used by benchmark run scripts to unpack and analyze target binaries (`app.asar`, Mach-O files, etc.) during execution. |
| `rea_tools.json` | `[rea_tools.json]()` | Dynamically generated Model Context Protocol (MCP) tool manifest file produced during environment setup or tool enumeration. |
| `__pycache__/` | `[__pycache__/]()` | Compiled Python bytecode cache generated when executing benchmark orchestration scripts like `[bench/run.py]()` or `[bench/mcp_list.py]()`. |
| `.DS_Store` | System Metadata | macOS Finder metadata file ignored across all directories. |

Sources: [.gitignore:1-4]()

---

## Artifact Exclusion and Workspace Isolation Architecture

The following diagram bridges natural language concepts of build isolation with the concrete file entities managed by `.gitignore`:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["IgnoredArtifacts"] --> B["BenchmarkWorkspace"]
        A --> C["DynamicToolManifest"]
        A --> D["PythonBytecode"]
    end

    subgraph "CodeEntitySpace"
        B --> E[".gitignore: bench/work/"]
        C --> F[".gitignore: rea_tools.json"]
        D --> G[".gitignore: __pycache__/"]
    end

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```

Sources: [.gitignore:1-4]()

---

## Licensing Terms

The repository is open-source software licensed under the MIT License [LICENSE:1-1](). The copyright is held by AICodeKing [LICENSE:3-3]().

### Key Legal Provisions

1. **Grant of Rights**: Permission is granted, free of charge, to any person obtaining a copy of the software and associated documentation files (`[LICENSE:5-10]()`) to deal in the software without restriction, including rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies.
2. **Conditions**: The copyright notice and permission notice must be included in all copies or substantial portions of the software (`[LICENSE:12-14]()`).
3. **Disclaimer of Warranty**: The software is provided "as is", without warranty of any kind, express or implied, including but not limited to warranties of merchantability, fitness for a particular purpose, and non-infringement (`[LICENSE:15-21]()`).

Sources: [LICENSE:1-21]()

---

# Page: The leanrea Skill

# The leanrea Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [leanrea/SKILL.md](leanrea/SKILL.md)

</details>



The purpose of this page is to provide an overview of the `SKILL.md` structure within `leanrea`, detailing its frontmatter definition, operational rules, first-move reconnaissance recipes, and the comprehensive target router table. 

For granular technical guides on agent constraints, see [Agent Rules and Evidence Discipline](#2.1). For specialized commands across various binary formats and platforms, see [Target Router: Formats and Fast Paths](#2.2).

Sources: `[leanrea/SKILL.md:1-58]()`

---

## SKILL.md Frontmatter and Core Philosophy

The `leanrea/SKILL.md` file acts as a standalone prompt/skill file designed to guide AI coding assistants in reverse-engineering compiled or bundled software using plain local CLI tools, avoiding heavy Model Context Protocol (MCP) tool servers `[leanrea/SKILL.md:1-4]()`. The frontmatter defines the `leanrea` skill name and its broad scope covering Electron/JS bundles, native Mach-O/ELF/PE binaries, Go, Rust, .NET, Flutter, WASM, APKs, SQLite databases, pcaps, firmware, and websites `[leanrea/SKILL.md:1-4]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL["Reverse engineer shipped software without MCP servers"]
    end
    subgraph "CodeEntitySpace"
        FM["leanrea/SKILL.md Frontmatter"] --> DESC["description: Reverse engineer shipped software with plain local CLI tools"]
        FM --> NAME["name: leanrea"]
    end
    NL --> FM
```
Sources: `[leanrea/SKILL.md:1-4]()`

---

## Agent Rules and Evidence Discipline

The skill mandates strict working-copy and evidence rules to optimize turn count and prevent context bloat. Agents must operate on local copies (such as `cp -c` on APFS), use `rg -uu` to search hidden or ignored bundler directories like `.webpack/` or `.vite/`, batch independent shell probes, and cap console outputs `[leanrea/SKILL.md:10-15]()`. 

Furthermore, strict evidence discipline is enforced: claims must be categorized as **seen** (with file/offset or symbol citations), **inferred**, or **unknown** rather than assumed absent `[leanrea/SKILL.md:16]()`.

For full details on working-copy rules, tool usage, output capping, and evidence marking, see [Agent Rules and Evidence Discipline](#2.1).

Sources: `[leanrea/SKILL.md:10-19]()`

---

## First-Move Recon Commands & Target Router

To minimize turn consumption (aiming for 2–4 tool calls per investigation), `SKILL.md` provides copy-pasteable first-move recon commands for Native Mach-O binaries, Electron archives, and Go binaries `[leanrea/SKILL.md:20-34]()`. 

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Analyze Native Binary"] --> B["Extract Electron App"]
        A --> C["Inspect Go Build Metadata"]
    end
    subgraph "CodeEntitySpace"
        B1["file / lipo -info / otool -L / nm -gU"] --> B2["otool -tV > dis.txt"]
        E1["npx -y @electron/asar extract"] --> E2["rg -uu -o ipcMain.handle"]
        G1["go version -m T"] --> G2["go tool nm T"]
    end
    A --> B1
    B --> E1
    C --> G1
```
Sources: `[leanrea/SKILL.md:20-34]()`

The core component of the skill is the **Target Router table**, which matches target signatures against high-performance, single-line extraction and analysis commands `[leanrea/SKILL.md:35-56]`.

```mermaid
graph LR
    Target["Shipped Software Target"] --> Magic["file -b T & Magic Bytes"]
    Magic --> Electron["Electron app.asar"]
    Magic --> Native["Mach-O / ELF / PE"]
    Magic --> Compiled["Go / Rust / .NET"]
    Electron --> EPath["npx -y @electron/asar extract"]
    Native --> NPath["otool -L / xcrun dyld_info / nm"]
    Compiled --> CPath["go version -m / cargo audit / ilspycmd"]
```
Sources: `[leanrea/SKILL.md:35-56]()`

For deep-dive instructions on per-format fast paths (including Electron, minified JS, Hermes/bytenode, Mach-O, ELF/PE, Go, Rust, and .NET), see [Target Router: Formats and Fast Paths](#2.2).

Sources: `[leanrea/SKILL.md:35-58]()`

---

# Page: Agent Rules and Evidence Discipline

# Agent Rules and Evidence Discipline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [leanrea/SKILL.md](leanrea/SKILL.md)

</details>



This page covers the core operational rules, evidence classification standards, and performance constraints defined in `leanrea/SKILL.md` [leanrea/SKILL.md:10-19](). These principles govern how AI agents interact with file systems, execute shell probes, parse source code and binaries, and attribute findings without hallucinating or exhausting token/turn budgets.

---

## 1. Working-Copy and Resource Isolation

To protect host environments and ensure fast execution, agents must never operate directly on original target files or build artifacts in place. 

- **Copy-on-Write Optimization**: On APFS file systems (macOS), agents utilize clone files via `cp -c` for instantaneous, zero-cost file duplication [leanrea/SKILL.md:11]().
- **Directory Layout**: All extractions and temporary workspaces are routed under `$TMPDIR/re/<name>` [leanrea/SKILL.md:11]().
- **Workspace Reuse**: Before performing a new extraction, agents must check if a directory under `$TMPDIR/re/<name>` already exists and reuse it to minimize disk I/O and latency [leanrea/SKILL.md:11]().

```
+------------------------------------------------------------+
|                  Original Target Artifact                  |
|          (e.g., app.asar, binary, archive, source)         |
+------------------------------------------------------------+
                              |
                              | cp -c (APFS clone) / extraction
                              v
+------------------------------------------------------------+
|              Isolated Temporary Workspace                  |
|                  $TMPDIR/re/<target_name>                  |
+------------------------------------------------------------+
           |                                       |
           v                                       v
+-----------------------+               +-----------------------+
|  Inventory Probes     |               |  Target Extraction    |
|  (file, lipo, otool)  |               |  (asar, unzip, etc)   |
+-----------------------+               +-----------------------+
```

Sources: [leanrea/SKILL.md:10-12]()

---

## 2. Search Discipline (`rg -uu`) and Output Capping

Modern software bundlers and build systems routinely generate hidden directories or files that are ignored by default version-control filters.

- **Unrestricted Grepping (`rg -uu`)**: Standard `ripgrep` skips hidden files and patterns matching `.gitignore`. Because bundlers like Electron hide compiled code inside `.webpack/` or `.vite/`, agents must always execute searches using `rg -uu` combined with explicit globs (e.g., `--glob '!node_modules'`) [leanrea/SKILL.md:13](), [leanrea/SKILL.md:29]().
- **Output Capping**: Agents are strictly prohibited from reading entire large or minified source files via `cat` [leanrea/SKILL.md:14](). Instead, files must be sliced using targeted regex offsets or line limits:
  ```sh
  rg -o '.{0,200}NEEDLE.{0,200}' target_file | head
  ```
- **Disassembly Dumps**: Large binary disassemblies must be written to disk once (e.g., `$D/dis.txt`), after which agents grep or slice the static file rather than re-running native tools [leanrea/SKILL.md:14]().

Sources: [leanrea/SKILL.md:13-14]()

---

## 3. Batching Probes and Shell Execution Flow

To minimize round-trips and conversational overhead, agents must batch independent diagnostic commands into a single atomic shell invocation [leanrea/SKILL.md:15]().

- **Command Separators**: Use semicolon (`;`) or logical chaining to sequence commands.
- **Output Markers**: Separate distinct output streams using explicitly quoted headers (e.g., `echo '--- EXPORTS'`) [leanrea/SKILL.md:15](). Quoting headers is critical to prevent syntax expansion errors in shells like `zsh` [leanrea/SKILL.md:15]().
- **Mandatory Capping**: Every batched probe must cap its output volume using `-m`, `head`, or record count limits to prevent context saturation [leanrea/SKILL.md:15]().

```
+---------------------------------------------------------------+
|                      Single Shell Invocation                  |
| file T; lipo -info T; echo '--- EXPORTS'; nm -gU T | head -150|
+---------------------------------------------------------------+
       |                          |                    |
       v                          v                    v
+--------------+           +--------------+     +---------------+
| Target Magic |           | Architecture |     | Capped Exports|
| & File Type  |           | & Fat Slice  |     | Symbol Stream |
+--------------+           +--------------+     +---------------+
```

Sources: [leanrea/SKILL.md:15]()

---

## 4. Evidence Discipline and Claim Classification

To prevent hallucinations and speculative reasoning, every claim made by the agent must be classified and grounded in concrete evidence [leanrea/SKILL.md:16]().

### Evidence Classification Matrix

| Category | Definition | Validation Requirement |
| :--- | :--- | :--- |
| **Seen** | Explicitly observed code, string literal, symbol, or configuration value. | Must cite specific file path and offset, symbol name, or string match [leanrea/SKILL.md:16](). |
| **Inferred** | Logical deduction derived from architectural patterns, imports, or framework conventions. | Must be explicitly labeled as inferred rather than observed [leanrea/SKILL.md:16](). |
| **Unknown** | Information not present or not uncovered during inspection. | Must be labeled **unknown**, never assumed to be "absent" or nonexistent [leanrea/SKILL.md:16](). |

> **Important Rule**: Static code reading does not constitute observed runtime execution. Dynamic execution behavior must be qualified accordingly [leanrea/SKILL.md:16]().

```
+-------------------------------------------------------------------+
|                     Evidence Extraction Phase                     |
|                (rg -uu, otool, jq package.json)                   |
+-------------------------------------------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
|                        Classification Engine                      |
+-------------------------------------------------------------------+
       |                          |                        |
       v                          v                        v
+------------------+      +------------------+     +------------------+
|      Seen        |      |     Inferred     |     |     Unknown      |
| file:offset cited|      | Framework logic  |     | Unchecked / void |
+------------------+      +------------------+     +------------------+
```

Sources: [leanrea/SKILL.md:16]()

---

## 5. Turn Budget and Tool Efficiency

Conversational turns incur compounding token costs and latency penalties. The agent operating model prioritizes minimal, high-signal interactions [leanrea/SKILL.md:18]().

- **Turn Target**: Complete the entire analysis within **2 to 4 tool calls**:
  1. *Turn 1*: One batched reconnaissance call (inventory, file magic, structure).
  2. *Turn 2–3*: One or two targeted slices or pattern searches.
  3. *Turn 4*: Synthesize and answer [leanrea/SKILL.md:18]().
- **Early Stopping**: Agents must terminate investigation immediately once every requested item has verified evidence [leanrea/SKILL.md:18](). Re-verifying previously observed facts is strictly prohibited [leanrea/SKILL.md:18]().
- **Missing Tools**: A missing CLI utility is not a blocker. Agents must use the designated fallback command from the target router or request user permission via `brew install <x>` [leanrea/SKILL.md:17]().

```
+---------------------------------------------------------------+
|                       Agent Turn Lifecycle                    |
+---------------------------------------------------------------+
       |
       +---> [Turn 1] Batched Recon (file, inventory, structure)
       |
       +---> [Turn 2-3] Targeted Slices (rg -uu, symbol extraction)
       |
       +---> [Turn 4] Evidence Synthesis & Answer Generation
       |
       v
  [STOP: Evidence Complete / Budget Met]
```

Sources: [leanrea/SKILL.md:17-18]()

---

# Page: Target Router: Formats and Fast Paths

# Target Router: Formats and Fast Paths

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [leanrea/SKILL.md](leanrea/SKILL.md)

</details>



## Purpose and Scope

The Target Router is the core dispatch mechanism of `leanrea`, designed to identify the format of a target binary or application bundle and immediately execute the single fastest local CLI command to extract its inventory [leanrea/SKILL.md:12-35](). Instead of relying on intermediate Model Context Protocol (MCP) servers or heavy tool suites like REA, `leanrea` uses magic bytes and file type signatures (`file -b`) to route the agent directly to optimized shell recipes [README.md:5](), [leanrea/SKILL.md:12](). 

This page provides a high-level overview of the target classification and routing strategy. Detailed technical deep dives into specific formats are covered in the child pages:
- For electron applications, asar archives, web bundles, and source maps, see [Electron and JavaScript Bundle Analysis](#2.2.1).
- For compiled binaries, Mach-O inspection, native disassembly, ELF/PE files, Go, Rust, and .NET targets, see [Native and Compiled Binary Analysis](#2.2.2).

Sources: [README.md:1-6](), [leanrea/SKILL.md:10-35]()

---

## Router Dispatch and Fast-Path Architecture

When an agent encounters a reverse-engineering target, it avoids decompiling or reading raw source code blindly [leanrea/SKILL.md:12](). Instead, it routes through a structured priority table that maps file signatures to lightweight inspection commands [leanrea/SKILL.md:36-56](). 

The following diagram illustrates how natural language queries and raw target files are mapped to specific CLI code entities and routines within the routing architecture:

```mermaid
graph TD
    A["UserQuery"] --> B["TargetRouterTable"]
    B --> C["ElectronAppASAR"]
    B --> D["NativeBinaryMachO"]
    B --> E["GoBinary"]
    B --> F["MinifiedJSBundle"]
    
    C --> G["AsarExtractCmd"]
    D --> H["OtoolNmCmd"]
    E --> I["GoVersionM"

---

# Page: Electron and JavaScript Bundle Analysis

# Electron and JavaScript Bundle Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [leanrea/SKILL.md](leanrea/SKILL.md)

</details>



This page details the specialized fast-path commands and analytical workflows for reverse engineering Electron applications and complex JavaScript bundles using local command-line utilities. It covers ASAR archive extraction, IPC channel sweeping, `contextBridge` surface auditing, Electron fuses verification, and sourcemap reconstruction.

Sources: [leanrea/SKILL.md:27-39]()

---

## ASAR Extraction and Manifest Parsing

Electron applications package their source code into ASAR (Atom Shell Archive) format archives, typically located at `Contents/Resources/app.asar` inside macOS application bundles or `resources/app.asar` on Linux and Windows. Because standard file utilities cannot parse ASAR archives directly without mounting, the extraction workflow utilizes `@electron/asar` via `npx` to materialize the archive into a temporary workspace.

```sh
A=./app.asar; X=$TMPDIR/re/asar; rm -rf $X; npx -y @electron/asar extract $A $X && jq '{name,version,main}' $X/package.json; find $X -path '*/node_modules' -prune -o -type f \( -name '*.js' -o -name '*.node' \) -print | head -60; ls ${A}.unpacked/node_modules 2>/dev/null; rg -uu -l --glob '!node_modules' 'exposeInMainWorld' $X
```

Key operational steps in this phase:
- **Archive Extraction**: Extracts the `.asar` payload to `$TMPDIR/re/asar` without requiring manual unpacking scripts [leanrea/SKILL.md:29]().
- **Manifest Inspection**: Parses `package.json` using `jq` to extract the application name, version, and entry point (`main`) [leanrea/SKILL.md:29]().
- **Native Addon Location**: Checks for binary Node.js native addons (`.node`) inside `${A}.unpacked/node_modules`, which are excluded from the main ASAR archive due to execution requirements [leanrea/SKILL.md:29]().

```mermaid
title "Electron Artifact Extraction and Inspection Flow"
graph TD
    AppAsar["app.asar"] --> AsarExtract["npx @electron/asar extract"]
    AsarExtract --> TargetDir["$TMPDIR/re/asar"]
    TargetDir --> PkgJson["package.json"]
    PkgJson --> JqParser["jq '{name,version,main}'"]
    TargetDir --> UnpackedDir["app.asar.unpacked/node_modules"]
    TargetDir --> FileInventory["find JS and .node files"]
    
    Sources: [leanrea/SKILL.md:27-30]()
```

Sources: [leanrea/SKILL.md:27-30]()

---

## IPC Channel Sweeps and Security Surface

Electron's security model relies heavily on the isolation boundary between the main process and renderer processes. Auditing the inter-process communication (IPC) surface requires scanning the codebase for specific bindings, preload scripts, and exposed APIs.

The surface scanner executes an un-ignored recursive grep (`rg -uu`) across the extracted bundle, excluding dependency directories like `node_modules`:

```sh
rg -n -o '.{0,120}(ipcMain\.(handle|handleOnce|on|once)|ipcRenderer\.(invoke|send|sendSync|on)|contextBridge\.exposeIn(Main|Isolated)World|webPreferences|preload:|nodeIntegration|contextIsolation|sandbox|\.node\b).{0,160}' -uu X --glob '!node_modules'
```

For applications utilizing custom wrapper abstractions that obfuscate raw IPC channel names, an additional pattern match targets string literals within the main entry point:

```sh
rg -uu -o '"[a-z]+:[a-z0-9:-]+"' X/<main> | sort -u
```

```mermaid
title "IPC and Security Surface Code Entity Mapping"
graph TD
    Codebase["$TMPDIR/re/asar"] --> RgSearch["rg -uu --glob '!node_modules'"]
    RgSearch --> IpcMainAPI["ipcMain.handle / ipcMain.on"]
    RgSearch --> IpcRendererAPI["ipcRenderer.invoke / ipcRenderer.send"]
    RgSearch --> ContextBridgeAPI["contextBridge.exposeInMainWorld"]
    RgSearch --> WebPrefs["webPreferences / contextIsolation / nodeIntegration"]
    RgSearch --> CustomWrappers["rg -uu -o '[a-z]+:[a-z0-9:-]+'"]
    
    Sources: [leanrea/SKILL.md:38]()
```

Sources: [leanrea/SKILL.md:38]()

---

## Electron Fuses Inspection

Electron fuses are binary flags embedded within the Electron binary (`Electron Framework` or the app executable) that enable or disable specific security features and runtime behaviors (e.g., Node.js integration via CLI flags, run-as-node capabilities, and snapshot validation) at compile or packaging time.

To inspect the fuse states of a target macOS application bundle without launching it, the analysis command invokes the official fuses utility:

```sh
npx -y @electron/fuses read --app A.app
```

The output indicates whether critical hardening flags—such as `RunAsNode`, `EnableNodeOptions`, `EnableNodeCliInspectEnvironment`, and `GrantKeychainAccess`—are enabled or disabled, directly informing whether runtime debugging flags like `--inspect` can be attached to the target binary [leanrea/SKILL.md:55]().

Sources: [leanrea/SKILL.md:38,55]()

---

## JavaScript Bundles and Sourcemap Processing

Minified JavaScript bundles and Webpack artifacts obscure business logic through identifier mangling and code compaction. Reverse-engineering these files requires locating sourcemaps or applying structured pretty-printing techniques.

| Target / Artifact | Analytical Objective | Fastest Command / Recipe |
|---|---|---|
| Web Bundle with Sourcemap | Reconstruct original source tree | Locate `sourceMappingURL`, extract `sourcesContent` via `jq -r '.sources[]'` [leanrea/SKILL.md:39]() |
| Webpack Build | Identify module boundaries and chunks | Grep for module IDs using `rg`, then slice context windows around hits [leanrea/SKILL.md:39]() |
| Minified Single File JS | Read control flow and logic | Pretty-print using `npx -y prettier --parser babel F > F.pretty.js`, followed by targeted line-range reads [leanrea/SKILL.md:39]() |

When dealing with large minified files, avoid viewing them in full via `cat`. Instead, slice needles across the bundle using bounded regex searches:

```sh
rg -uu -o --glob '!node_modules' '.{0,250}NEEDLE.{0,250}' $X | head -20
```

Sources: [leanrea/SKILL.md:31,39]()

---

# Page: Native and Compiled Binary Analysis

# Native and Compiled Binary Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [leanrea/SKILL.md](leanrea/SKILL.md)

</details>



## Purpose and Scope

This section covers the methodology, command recipes, and rapid evidence-gathering strategies employed by `leanrea` when analyzing native and compiled binary targets across platforms (Mach-O on macOS, ELF on Linux, PE on Windows, alongside language-specific runtimes like Go, Rust, and .NET). Rather than launching heavy interactive debuggers or heavyweight decompilers (such as full Ghidra projects or interactive Radare2 sessions) immediately, `leanrea` relies on fast local CLI utilities (`otool`, `nm`, `dyld_info`, `codesign`, `readelf`, `objdump`, `lipo`, and `go`) to extract architectural info, exports, imports, linkage, and structural strings within a strict turn budget.

Sources: [leanrea/SKILL.md:21-25](), [leanrea/SKILL.md:41-46]()

---

## Mach-O and Apple Platform Analysis

For macOS, iOS, and other Apple platform binaries, Mach-O inspection forms the primary recon vector. Binaries frequently contain multiple architectures or complex dynamic library dependencies that must be unpacked or mapped before reading code.

### Universal Binaries and Architectural Thinning
Universal binaries combine multiple CPU architectures (e.g., `x86_64` and `arm64`) into a single file. Before deep analysis, `leanrea` inspects and thins the binary if necessary [leanrea/SKILL.md:23](), [leanrea/SKILL.md:41]():
- `file -b <target>`: Inspects magic bytes and binary container type.
- `lipo -info <target>`: Reports available architectures within a universal binary.
- `lipo -thin <arch> -o <output> <target>`: Extracts a single-architecture slice for downstream tools that expect un-fattened inputs.

### Linkage and Dynamic Loader Info
Dynamic libraries (`LC_LOAD_DYLIB`) and export/import namespaces define the runtime capability surface of a Mach-O binary [leanrea/SKILL.md:23](), [leanrea/SKILL.md:41]():
- `otool -L <target>`: Lists dependent dynamic libraries and install names.
- `xcrun dyld_info -exports -imports <target>`: Dumps all exported symbols (functions/data exposed to the system) and imported symbols (symbols resolved dynamically at load time via `dyld`).
- `otool -l <target> | rg -A3 'LC_(RPATH|BUILD_VERSION)'`: Inspects runtime search paths and target OS build versions.
- `codesign -d --entitlements :- <target>`: Extracts code signature details and sandbox entitlements embedded in the binary.

### Symbol Tables and Objective-C/Swift Metadata
Native binaries retain rich symbol tables unless fully stripped. `leanrea` queries these tables using `nm` [leanrea/SKILL.md:23](), [leanrea/SKILL.md:41]():
- `nm -gU <target>`: Dumps global (external) definitions (exports).
- `nm -u <target>`: Dumps undefined symbols (imports), acting as a capability map.
- `otool -ov <target>`: Inspects Objective-C class definitions, method lists, and selectors.
- `xcrun swift-demangle --compact`: Demangles mangled Swift symbols to human-readable signatures.

```mermaid
graph TD
    TargetBinary["Mach-O Binary T"] --> FileCheck["file -b T"]
    TargetBinary --> LipoCheck["lipo -info T"]
    LipoCheck --> Thin["lipo -thin arm64 -o T1 T"]
    Thin --> OtoolL["otool -L T1"]
    Thin --> Dyld["xcrun dyld_info -exports -imports T1"]
    Thin --> NmExp["nm -gU T1"]
    Thin --> NmImp["nm -u T1"]
    Thin --> CodeSign["codesign -d --entitlements :- T1"]
    NmExp --> Evidence["Export/Import Evidence Map"]
    NmImp --> Evidence
    Dyld --> Evidence

    Sources: leanrea/SKILL.md:21-25, leanrea/SKILL.md:41-42
```

Sources: [leanrea/SKILL.md:21-25](), [leanrea/SKILL.md:41-42]()

---

## ELF and PE Binary Analysis

For Linux (ELF) and Windows (PE) targets, `leanrea` utilizes standard system utilities to extract headers, dynamic sections, and security mitigations without invoking heavyweight IDAs [leanrea/SKILL.md:43]():

### ELF Analysis (Linux)
- `readelf -hlSW <target>`: Inspects ELF header, section headers, and program segments.
- `readelf -dW <target>`: Displays dynamic section entries, including `NEEDED` shared libraries.
- `nm -D --defined-only <target>`: Dumps dynamic symbols defined in the binary.
- `objdump -d -M intel <target>`: Disassembles text sections using Intel syntax.
- `pwn checksec --file=<target>`: Evaluates security mitigations (NX, PIE, Stack Canaries, RELRO, RPATH).

### PE Analysis (Windows)
- `objdump -x <target>`: Dumps PE headers, import tables, and export tables.
- `pefile` / `wrestool`: Inspects resources, version info, and embedded manifests.

```mermaid
graph TD
    PEELF["Compiled Binary ELF/PE"] --> Checksec["pwn checksec --file=T"]
    PEELF --> Readelf["readelf -hlSW / objdump -x"]
    PEELF --> Dynamic["readelf -dW / Import Table"]
    PEELF --> Disasm["objdump -d -M intel"]
    Checksec --> MitigationReport["Mitigations NX/PIE/RELRO"]
    Readelf --> SectionEvidence["Sections & Segments"]
    Dynamic --> LinkEvidence["NEEDED Libraries & Imports"]

    Sources: leanrea/SKILL.md:43
```

Sources: [leanrea/SKILL.md:43]()

---

## Language-Specific Build Artifacts (Go, Rust, .NET)

Modern compilers embed metadata, build flags, and dependency graphs directly into compiled binaries. `leanrea` leverages these artifacts to bypass standard disassembly entirely when investigating dependencies and versions [leanrea/SKILL.md:33](), [leanrea/SKILL.md:44-46]():

### Go Binaries
Go embeds a complete build information chunk (`__go_buildinfo` or `.go.buildinfo`) containing the Go toolchain version, module path, direct/indirect dependencies, and build flags [leanrea/SKILL.md:44]():
- `go version -m <target>`: Single command retrieving full toolchain, module versions, and build tags.
- Fallback without Go installed: `strings -a <target> | rg -m1 -A200 'Go buildinf'`.
- Symbol survival: Even when stripped, Go binaries retain package paths in symbol tables queryable via `go tool nm <target> | rg main\.`.

### Rust Binaries
Rust binaries include crate dependency trees and compiler provenance strings [leanrea/SKILL.md:45]():
- `cargo audit bin <target>`: Extracts dependencies via `cargo-auditable` metadata if embedded.
- Section extraction: Extracts `.dep-v0` or `__DATA,.dep-v0` and zlib-inflatres it to recover crate dependency graphs.
- Provenance: `strings -a <target> | rg -o '/rustc/[0-9a-f]{40}' | sort -u` identifies the exact compiler commit.
- Crate identification: `strings -a <target> | rg -o '[a-z0-9_-]+-[0-9]+\.[0-9]+\.[0-9]+/src' | sort -u`.

### .NET Assemblies
For compiled Mono or .NET Core assemblies [leanrea/SKILL.md:46]():
- `ilspycmd -p -o <output_dir> <target.dll>`: Decompiles IL bytecode back into readable C# project trees.
- P/Invoke surface: `rg DllImport <output_dir>` identifies native interop boundaries.
- NativeAOT / IL2CPP targets are treated as native binaries and routed through Mach-O or ELF native inspection pipelines.

Sources: [leanrea/SKILL.md:33](), [leanrea/SKILL.md:44-46]()

---

## Disassembly Reading and Fast-Path Strategies

When static metadata and strings are insufficient to explain a mechanism, `leanrea` reads native disassembly without loading full GUI decompilers. The workflow prioritizes grep-based slicing over linear reading [leanrea/SKILL.md:14](), [leanrea/SKILL.md:23](), [leanrea/SKILL.md:42]():

1. **Dump Once, Grep Many**: Dump the entire disassembly to a scratch file once, then perform regex searches against that file [leanrea/SKILL.md:14](), [leanrea/SKILL.md:23]():
   ```sh
   otool -tV <target> > $TMPDIR/re/dis.txt
   ```
2. **Function Indexing**: Find functions and entry points using anchored regular expressions [leanrea/SKILL.md:23](), [leanrea/SKILL.md:42]():
   ```sh
   rg '^[_a-zA-Z].*:$' $TMPDIR/re/dis.txt | rg -v '^_?_?Z?N?St3' | head -150
   ```
3. **Targeted Slicing**: Extract individual function bodies using `awk` or `sed` and inspect instruction trails (branching, comparisons, and stub calls) [leanrea/SKILL.md:25](), [leanrea/SKILL.md:42]():
   ```sh
   awk '/^FUNC_LABEL:$/{p=1;next} p&&/^[_a-zA-Z].*:$/{exit} p' $TMPDIR/re/dis.txt | rg 'bl|b\.|cmp|literal|mov\s+w2'
   ```
4. **Interactive Decompiler Fallbacks**: Only if high-level pseudo-code is strictly required, `leanrea` invokes headless Ghidra or Radare2 scripts [leanrea/SKILL.md:42]():
   ```sh
   Ghidra: analyzeHeadless $D p -import T -postScript DecompileAll.java -deleteProject
   Radare2: r2 -qc 'aaa; pdc @ sym.X' T
   ```

```mermaid
graph TD
    RawBinary["Native Binary"] --> OtoolDump["otool -tV T > dis.txt"]
    OtoolDump --> FindFunc["rg '^[_a-zA-Z].*:$' dis.txt"]
    FindFunc --> SliceFunc["awk extraction of target function"]
    SliceFunc --> InspectInstr["rg 'bl|call|literal|cmp'"]
    InspectInstr --> EvidenceMatch["Verified Evidence: Seen/Inferred"]

    Sources: leanrea/SKILL.md:23, leanrea/SKILL.md:42
```

Sources: [leanrea/SKILL.md:14](), [leanrea/SKILL.md:23](), [leanrea/SKILL.md:25](), [leanrea/SKILL.md:42]()

---

# Page: Benchmark Harness

# Benchmark Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/BENCHMARK.md](bench/BENCHMARK.md)
- [bench/run_all.sh](bench/run_all.sh)

</details>



The benchmark harness provides an empirical evaluation framework for comparing the performance, cost, token consumption, and accuracy of the `/leanrea` skill against a bare Claude Code baseline (`none`) and the full Reverse-Engineer-Anything MCP tool suite (`rea`). The harness automates workspace provisioning, parallel execution across test arms, deterministic grading via regular expression scoring keys, and context overhead measurement.

For details on how the benchmark environment is initialized, see [Environment Setup](#3.1). For orchestration details, see [Run Orchestration and Execution](#3.2). For task definitions, see [Task Definitions and Scoring Keys](#3.3). For telemetry analysis, see [Context Overhead Measurement](#3.4).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Benchmark Orchestrator"] --> B["Environment Setup"]
        A --> C["Parallel Execution Matrix"]
        A --> D["Task Scoring & Grading"]
        A --> E["Context Overhead Prober"]
    end
    subgraph "Code Entity Space"
        B --> F["bench/setup.sh"]
        C --> G["bench/run_all.sh"]
        C --> H["bench/run.py"]
        D --> I["bench/tasks.json"]
        E --> J["bench/ctx.sh"]
        E --> K["bench/mcp_list.py"]
    end
    classDef default stroke:#333,fill:#fff;
```
Sources: [bench/run_all.sh:1-7](), [bench/BENCHMARK.md:1-79]()

## Benchmark Architecture and Arms

The benchmark suite evaluates three distinct execution arms across four diverse reverse-engineering tasks, repeated across multiple iterations [bench/BENCHMARK.md:3-15]:
- **`none`**: Bare Claude Code headless invocation with no custom skills and no MCP tools [bench/BENCHMARK.md:6].
- **`leanrea`**: Invocation using the lightweight 8 KB `/leanrea` skill (`leanrea/SKILL.md`) with no MCP servers [bench/BENCHMARK.md:7].
- **`rea`**: Invocation using the REA MCP server (`rea-agents@6.5.0` with 207 tools) alongside the `/reverse-engineer-anything` skill [bench/BENCHMARK.md:3,8].

The four tasks cover distinct binary and bundle formats:
- **`electron`**: Tracing microphone and meeting detection in Notion's `app.asar` [bench/BENCHMARK.md:11].
- **`native`**: Analyzing exports, TCC permission checks, and single-instance locks in `mac_utils.node` [bench/BENCHMARK.md:12].
- **`go`**: Extracting toolchain versions, main paths, and dependencies from the `gh` binary [bench/BENCHMARK.md:13].
- **`deep`**: Deep disassembly analysis of `mac_utils.node` for socket path formats, wire protocols, and peer authentication [bench/BENCHMARK.md:14].

Sources: [bench/BENCHMARK.md:1-79]()

## Sub-Components and Child Pages

The harness is modularized into dedicated setup, execution, task configuration, and measurement components:

```mermaid
graph LR
    subgraph "Child Pages"
        L1["3.1 Environment Setup"] --> M1["bench/setup.sh"]
        L2["3.2 Run Orchestration"] --> M2["bench/run_all.sh & bench/run.py"]
        L3["3.3 Task Definitions"] --> M3["bench/tasks.json"]
        L4["3.4 Context Overhead"] --> M4["bench/ctx.sh & bench/mcp_list.py"]
    end
    classDef default stroke:#333,fill:#fff;
```
Sources: [bench/BENCHMARK.md:79]()

### Environment Setup
Staging of target binaries (`Notion app.asar`, `mac_utils.node`, `gh` binary), installation of `rea-agents@6.5.0`, and generation of `rea-mcp.json`. 
For details, see [Environment Setup](#3.1).
Sources: [bench/BENCHMARK.md:3,79]()

### Run Orchestration and Execution
Matrix loops and concurrency controls managed by shell scripts, workspace provisioning per task repetition, headless `claude` CLI invocation per arm, output parsing, and scoring.
For details, see [Run Orchestration and Execution](#3.2).
Sources: [bench/run_all.sh:1-7](), [bench/BENCHMARK.md:3,79]()

### Task Definitions and Scoring Keys
Prompt definitions for electron, native, go, and deep tasks paired with regex answer keys for automated grading.
For details, see [Task Definitions and Scoring Keys](#3.3).
Sources: [bench/BENCHMARK.md:10-15]()

### Context Overhead Measurement
Token and cost telemetry comparing base prompt overhead against deferred tool search and fully loaded MCP servers using probe functions and JSON-RPC enumeration scripts.
For details, see [Context Overhead Measurement](#3.4).
Sources: [bench/BENCHMARK.md:55-66]()

Sources: [bench/BENCHMARK.md:1-79](), [bench/run_all.sh:1-7]()

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/setup.sh](bench/setup.sh)

</details>



## Purpose and Scope

The environment setup phase prepares the isolated benchmark workspace required for executing comparative evaluations across the benchmark arms (`none`, `leanrea`, and `rea`). This process is orchestrated by `bench/setup.sh` [bench/setup.sh:1-18](). The script handles directory provisioning, target application artifact staging (extracting components from Notion and the GitHub CLI binary), standalone installation of the `rea-agents` dependency, and automatic generation of the Model Context Protocol configuration file (`rea-mcp.json`).

---

## Workspace Initialization and Target Validation

The setup script initializes execution using strict bash error handling (`set -euo pipefail`) and switches context to the directory containing the script [bench/setup.sh:1-5](). 

It provisions a workspace path `W`, governed by the `LEANREA_WORK` environment variable or falling back to `$PWD/work` [bench/setup.sh:6](). Within this workspace, it creates two primary directories: `$W/targets` for application binaries and `$W/rea-install` for the agent framework package [bench/setup.sh:6]().

Target validation ensures that required host applications are present before attempting file operations:
- **Notion Target**: Verifies the existence of `$NOTION/app.asar` where `NOTION` points to `/Applications/Notion.app/Contents/Resources` [bench/setup.sh:7-9]().
- **GitHub CLI Target**: Resolves the executable path of `gh` using `command -v gh` [bench/setup.sh:8]().

If either target validation check fails, the script terminates with an error status [bench/setup.sh:9-10]().

```mermaid
graph TD
    Start["bench/setup.sh"] --> CheckEnv["Check LEANREA_WORK or fallback to work/"]
    CheckEnv --> MkDirs["Create work/targets and work/rea-install"]
    MkDirs --> ValidateNotion["Verify /Applications/Notion.app/Contents/Resources/app.asar"]
    ValidateNotion --> ValidateGH["Verify gh binary via command -v gh"]
    ValidateGH --> Success["Proceed to Staging"]
```
Sources: `[bench/setup.sh:1-10]()`

---

## Artifact Staging Implementation

Once host validation passes, `bench/setup.sh` copies the designated target binaries and assets into the workspace staging directory `$W/targets/` [bench/setup.sh:11-14]():

1. **`app.asar`**: Copied from Notion's resource directory [bench/setup.sh:11]().
2. **`app.asar.unpacked`**: Recursively copied to preserve native module dependencies [bench/setup.sh:12]().
3. **`mac_utils.node`**: Located dynamically via `find` inside the unpacked directory structure and copied to the target root [bench/setup.sh:13]().
4. **`gh`**: Copied from the host's `gh` binary path [bench/setup.sh:14]().

| Artifact Name | Source Path | Destination Path | Purpose |
| :--- | :--- | :--- | :--- |
| `app.asar` | `/Applications/Notion.app/Contents/Resources/app.asar` | `$W/targets/app.asar` | Electron application archive |
| `app.asar.unpacked` | `/Applications/Notion.app/Contents/Resources/app.asar.unpacked` | `$W/targets/app.asar.unpacked/` | Unpacked native modules and assets |
| `mac_utils.node` | Found via `find` in unpacked resources | `$W/targets/mac_utils.node` | Native Node.js addon binary |
| `gh` | Resolved via `command -v gh` | `$W/targets/gh` | Compiled Go binary for native CLI analysis |

Sources: `[bench/setup.sh:11-14]()`

---

## Agent Installation and MCP Configuration

To support the `rea` benchmark arm, `bench/setup.sh` provisions an isolated Node.js environment [bench/setup.sh:15-16]():

1. **Package Initialization**: Changes directory to `$W/rea-install`, initializes a blank `package.json` using `npm init -y`, and installs `rea-agents@6.5.0` with `--ignore-scripts` to suppress arbitrary post-install execution [bench/setup.sh:15]().
2. **MCP Generation**: Executes a Node one-liner script that outputs `rea-mcp.json` [bench/setup.sh:16](). This configuration file defines the `rea` MCP server configuration, mapping `mcpServers.rea` to execute `node` with the `rea.mjs` script and the `--mcp` CLI flag [bench/setup.sh:16]().

```mermaid
graph TD
    SetupScript["bench/setup.sh"] --> NPMInit["npm init -y in work/rea-install"]
    NPMInit --> NPMInstall["npm install rea-agents@6.5.0 --ignore-scripts"]
    NPMInstall --> NodeGen["Node script generator"]
    NodeGen --> WriteJSON["Write work/rea-mcp.json"]
    WriteJSON --> MCPDef["mcpServers.rea = node rea.mjs --mcp"]
```
Sources: `[bench/setup.sh:15-16]()`

---

## Version Compatibility and Completion

The script concludes by echoing the absolute workspace path (`ready: $W`) and logging a compatibility warning regarding version alignment [bench/setup.sh:17-18](). Answer keys hardcoded in `tasks.json` expect specific binary versions—specifically Notion `7.35.1` and `gh` built with `go1.27.1`—meaning alternative versions require regenerated task keys [bench/setup.sh:18]().

Sources: `[bench/setup.sh:17-18]()`

---

# Page: Run Orchestration and Execution

# Run Orchestration and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/run.py](bench/run.py)
- [bench/run_all.sh](bench/run_all.sh)

</details>



This page details the implementation of the benchmark runner infrastructure in `leanrea`, focusing on concurrency and matrix generation via `bench/run_all.sh` [bench/run_all.sh:1-7](), and single-cell workspace provisioning, Claude CLI invocation, output parsing, and evaluation telemetry logging via `bench/run.py` [bench/run.py:1-51]().

---

## 1. Matrix Orchestration and Concurrency (`bench/run_all.sh`)

The benchmark harness executes a 3D test matrix consisting of benchmark arms (`none`, `leanrea`, `rea`), evaluation tasks (`electron`, `native`, `go`, `deep`), and multiple test repetitions (`REPS`, defaulting to 3). 

`bench/run_all.sh` sets strict shell execution parameters (`set -euo pipefail`) and iterates through the matrix concurrently [bench/run_all.sh:3-7](). For each repetition and task combination, the three arms are executed in parallel background processes using shell job control (`&`), synchronized via the `wait` primitive [bench/run_all.sh:5-6](). The resulting standard outputs are streamed and appended to `results/run.jsonl` [bench/run_all.sh:7]().

```mermaid
graph TD
    A[""run_all.sh Entry Point""] -->|"reads REPS env var"| B[""Repetition Loop (seq 1..REPS)""]
    B -->|"iterates tasks"| C[""Task Loop (electron, native, go, deep)""]
    C -->|"forks background jobs (&)"| D[""Arm Loop (none, leanrea, rea)""]
    D -->|"executes"| E[""python3 -I run.py ARM TID REP""]
    E -->|"synchronizes"| F[""wait Command""]
    F -->|"pipes stream"| G[""results/run.jsonl Append""]

    classDef default stroke:#000,fill:none;
```
*Sources: [bench/run_all.sh:1-7]()*

---

## 2. Workspace Provisioning and Isolation (`bench/run.py`)

Each benchmark cell runs in an isolated temporary directory to prevent cross-contamination between arms and task repetitions. `bench/run.py` accepts three command-line arguments: `arm`, `task_id`, and `rep` [bench/run.py:1,7]().

The script derives its working directory from the `LEANREA_WORK` environment variable (defaulting to `./work`) and provisions a dedicated run folder (`ws`) [bench/run.py:6,10](). Pre-staged target artifacts—including `app.asar`, `mac_utils.node`, `gh`, and the unpacked directory `app.asar.unpacked`—are copied using copy-on-write mechanisms (`cp -c`) into the workspace [bench/run.py:12-14]().

```mermaid
graph TD
    H[""bench/run.py Initialization""] -->|"reads sys.argv"| I[""Load tasks.json by TID""]
    I -->|"resolving workspace"| J[""ws = $LEANREA_WORK/runs/ARM-TID-REP""]
    J -->|"shutil.rmtree / os.makedirs"| K[""Clean Workspace Directory""]
    K -->|"subprocess.run cp -c"| L[""Stage targets (app.asar, gh, mac_utils.node)""]
    L -->|"branching on ARM"| M[""Configure Skills & MCP Config""]

    classDef default stroke:#000,fill:none;
```
*Sources: [bench/run.py:1-26]()*

Depending on the specified `ARM` value, the environment configures distinct agent runners:
* **`rea`**: Copies the `reverse-engineer-anything` skill directory into the workspace `.claude/skills/`, appends `--mcp-config` pointing to `rea-mcp.json`, and prefixes the prompt with `/reverse-engineer-anything` [bench/run.py:20-23]().
* **`leanrea`**: Copies the lightweight `leanrea` skill folder into the workspace `.claude/skills/` and prefixes the prompt with `/leanrea` [bench/run.py:24-26]().
* **`none`**: Runs vanilla Claude Code without any specialized reverse-engineering skills or MCP configurations.

*Sources: [bench/run.py:1-52]*

---

## 3. Claude CLI Invocation and Stream Parsing

The benchmarking framework invokes the `claude` CLI in print mode (`-p`) with streaming JSON output (`--output-format stream-json`) and strict safety/budget constraints [bench/run.py:15-17]().

| CLI Flag | Value / Purpose | Source Reference |
| :--- | :--- | :--- |
| `--model` | Configured via `BENCH_MODEL` env var (default: `sonnet`) | `[bench/run.py:8,15]()` |
| `--output-format` | `stream-json` for line-by-line event parsing | `[bench/run.py:15]()` |
| `--strict-mcp-config` | Enforces strict MCP server configuration loading | `[bench/run.py:15]()` |
| `--no-session-persistence`| Disables conversation history retention between runs | `[bench/run.py:16]()` |
| `--max-budget-usd` | Hard spending cap set to `4` USD | `[bench/run.py:16]()` |
| `--allowedTools` | Restricted to `Bash,Read,Grep,Glob,Write,Skill,mcp__rea` | `[bench/run.py:17]()` |

The execution is wrapped in a `subprocess.run` call with a 1,500-second timeout [bench/run.py:27-28](). Output streaming stdout lines are decoded iteratively via `json.loads()` to capture telemetry events [bench/run.py:31-35](). Assistant tool invocations are tracked, recording specific tool names and truncating Bash commands for micro-benchmarking [bench/run.py:38-42]().

*Sources: [bench/run.py:15-42]*

---

## 4. Automated Scoring and Telemetry Logging

Once the `claude` process terminates, `bench/run.py` extracts the final result message and executes automated validation against regular expression keys defined in `tasks.json` [bench/run.py:9,43-44]().

The evaluation metrics and extracted regex match status (`hits`) are structured into a standardized result dictionary:
* **`wall_s`**: Execution wall-clock duration rounded to 1 decimal place [bench/run.py:46]().
* **`turns`**: Total interaction turns taken by the agent [bench/run.py:46]().
* **`cost`**: Total monetary cost incurred in USD (`total_cost_usd`) [bench/run.py:47]().
* **`in` / `out` / `cache_w` / `cache_r`**: Token consumption metrics including input, output, and cache creation/read tokens [bench/run.py:47-48]().
* **`score`**: Fractional evaluation score representing matched keys (e.g., `3/3`) [bench/run.py:49]().
* **`miss`**: List of assertion keys that failed regex validation [bench/run.py:49]().
* **`tools`**: Ordered sequence of tool usages executed during the run [bench/run.py:49]().

The final record is serialized to disk at `{ws}.json` containing the full answer context, and printed as a compact JSON string to stdout for aggregation by `run_all.sh` [bench/run.py:50-51]().

*Sources: [bench/run.py:43-52]*

---

# Page: Task Definitions and Scoring Keys

# Task Definitions and Scoring Keys

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/run.py](bench/run.py)
- [bench/tasks.json](bench/tasks.json)

</details>



## Purpose and Scope
This document details the benchmark task definitions and automated scoring keys maintained in `bench/tasks.json`, along with how evaluation scripts like `bench/run.py` consume them to perform regex-based grading of agent outputs. The benchmark suite exercises different reverse engineering capabilities across diverse target types: Electron/Node asar archives, compiled native addons, Go binaries, and deep binary protocol analysis.

Sources: [bench/tasks.json:1-51](), [bench/run.py:1-51]()

---

## 1. Task Definitions Schema (`bench/tasks.json`)

The benchmark harness defines its evaluation matrix in `bench/tasks.json`. Each task entry is a JSON object containing a unique string identifier (`id`), a detailed natural language prompt (`prompt`), and a scoring dictionary (`key`) mapping evaluation criteria to case-insensitive regular expression patterns.

```json
[
 {
  "id": "electron",
  "prompt": "app.asar in this folder is the Notion desktop app (Electron)...",
  "key": {
   "native fn": "getRunningInputAudioProcesses",
   "module": "mac_utils",
   ...
  }
 },
 ...
]
```

Sources: [bench/tasks.json:1-51]()

---

## 2. Benchmark Task Suite

The benchmark suite contains four core task profiles designed to stress-test binary inspection, static analysis, string/symbol extraction, and protocol reverse engineering.

### 2.1. Electron Desktop Application (`electron`)
* **Target Artifact:** Notion desktop app packaged as an `app.asar` archive [bench/tasks.json:4] alongside a native Node addon (`mac_utils.node`) [bench/tasks.json:7].
* **Prompt Objectives:** Identify meeting detection mechanisms, native module file names, internal functions, main-process classes, and specific IPC channel identifiers used for audio process monitoring [bench/tasks.json:4].
* **Scoring Key (`key`):**
  * `native fn`: `"getRunningInputAudioProcesses"` [bench/tasks.json:6]
  * `module`: `"mac_utils"` [bench/tasks.json:7]
  * `class`: `"AudioController"` [bench/tasks.json:8]
  * `start ch`: `"notion:initialize-running-input-audio-process-detection"` [bench/tasks.json:9]
  * `event ch`: `"notion:running-input-audio-processes-changed-v2"` [bench/tasks.json:10]

Sources: [bench/tasks.json:3-12]()

### 2.2. Native Node Addon (`native`)
* **Target Artifact:** `mac_utils.node`, a compiled macOS Node native addon (`.node` shared library) [bench/tasks.json:15].
* **Prompt Objectives:** Enumerate JS-callable exported functions, analyze TCC (Transparency, Consent, and Control) audio capture permission preflight checks, and inspect the single-instance lock implementation mechanism and filesystem path [bench/tasks.json:15].
* **Scoring Key (`key`):**
  * `TCC fw`: `"TCC\\.framework|TCC framework"` [bench/tasks.json:17]
  * `preflight`: `"TCCAccessPreflight"` [bench/tasks.json:18]
  * `service`: `"kTCCServiceAudioCapture"` [bench/tasks.json:19]
  * `socket`: `"(unix|domain|AF_UNIX|local) ?(domain )?socket"` [bench/tasks.json:20]
  * `path`: `"/tmp/com\\.notion\\.singleinstance"` [bench/tasks.json:21]
  * `fn1`: `"isWindowOccluded"` [bench/tasks.json:22]
  * `fn2`: `"getProcessesAccessingSpeakersWithResult"` [bench/tasks.json:23]
  * `fn3`: `"isSchemeHandlerPresent"` [bench/tasks.json:24]

Sources: [bench/tasks.json:13-26]()

### 2.3. Compiled Go Binary (`go`)
* **Target Artifact:** `gh` CLI compiled Go binary [bench/tasks.json:29].
* **Prompt Objectives:** Extract toolchain metadata without execution, identify toolchain/Go versions, locate the main package path, and report exact dependency versions for `github.com/cli/go-gh/v2` and `golang.org/x/crypto` [bench/tasks.json:29].
* **Scoring Key (`key`):**
  * `go ver`: `"go1\\.27\\.1"` [bench/tasks.json:31]
  * `path`: `"github\\.com/cli/cli/v2/cmd/gh"` [bench/tasks.json:32]
  * `go-gh`: `"v2\\.16\\.1"` [bench/tasks.json:33]
  * `crypto`: `"v0\\.57\\.0"` [bench/tasks.json:34]

Sources: [bench/tasks.json:27-36]()

### 2.4. Deep Binary Protocol Analysis (`deep`)
* **Target Artifact:** `mac_utils.node` (advanced binary inspection) [bench/tasks.json:38].
* **Prompt Objectives:** Reverse-engineer the single-instance locking protocol precisely: socket path format and variable components, inter-instance wire protocol payload framing, and peer authentication logic [bench/tasks.json:38-39].
* **Scoring Key (`key`):**
  * `prefix`: `"/tmp/com\\.notion\\.singleinstance\\."` [bench/tasks.json:41]
  * `euid`: `"geteuid|effective (user|uid)|euid"` [bench/tasks.json:42]
  * `hash`: `"hash"` [bench/tasks.json:43]
  * `exe`: `"proc_pidpath|executable('s)? path|exe(cutable)? path|binary path"` [bench/tasks.json:44]
  * `sock`: `"\\.sock"` [bench/tasks.json:45]
  * `len`: `"length[- ]prefix|4[- ]byte|uint32|size prefix|length header"` [bench/tasks.json:46]
  * `peer`: `"getpeereid"` [bench/tasks.json:47]
  * `json`: `"JSON"` [bench/tasks.json:48]

Sources: [bench/tasks.json:37-50]()

---

## 3. Scoring Key Execution and Evaluation Pipeline

The evaluation engine implemented in `bench/run.py` executes each agent task and measures success by evaluating the agent's final text output against the regular expression patterns defined in `tasks.json`.

```mermaid
graph TD
    A["tasks.json"] -->|load task| B["bench/run.py"]
    C["Agent Output (ans)"] --> B
    B -->|Iterate key dict| D["re.search(v, ans, re.I)"]
    D -->|Match found| E["hits[k] = True"]
    D -->|No match| F["hits[k] = False"]
    E & F --> G["Score Calculation (sum(hits)/len(hits))"]
    G --> H["bench/runs/{ARM}-{TID}-{REP}.json"]

    subschained["Sources"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [bench/run.py:9-49]()

### Scoring Implementation Details
When the agent completes its run, `bench/run.py` extracts the text answer `ans` and iterates through the dictionary of regular expression keys defined for that task [bench/tasks.json:5-49], [bench/run.py:43-49]:

```python
ans = r.get("result") or ""
hits = {k: bool(re.search(v, ans, re.I)) for k, v in task["key"].items()}
row = {
    "arm": ARM,
    "task": TID,
    "rep": REP,
    ...
    "score": f"{sum(hits.values())}/{len(hits)}",
    "miss": [k for k, v in hits.items() if not v],
    ...
}
```
Sources: [bench/run.py:43-49]()

---

## 4. Bridging Natural Language Space to Code Entity Space

To understand how high-level benchmark prompts correspond to actual codebase symbols and binary structures, the mapping between natural language criteria and binary entities is illustrated below.

### 4.1. Electron and Native Addon Task Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        P1["Notion meeting detection prompt"]
        P2["mac_utils.node permission & lock prompt"]
    end

    subgraph "CodeEntitySpace"
        E1["AudioController class"]
        E2["getRunningInputAudioProcesses native function"]
        E3["TCCAccessPreflight call"]
        E4["kTCCServiceAudioCapture service constant"]
        E5["/tmp/com.notion.singleinstance socket path"]
    end

    P1 --> E1
    P1 --> E2
    P2 --> E3
    P2 --> E4
    P2 --> E5

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [bench/tasks.json:4-25]()

### 4.2. Deep Protocol Analysis Task Mapping
```mermaid
graph LR
    subgraph "PromptCriteria"
        D1["Socket path format & variables"]
        D2["Wire protocol payload framing"]
        D3["Peer authentication mechanism"]
    end

    subgraph "BinarySymbolsAndFunctions"
        B1["proc_pidpath / geteuid"]
        B2["uint32 size prefix / length header"]
        B3["getpeereid system call"]
    end

    D1 --> B1
    D2 --> B2
    D3 --> B3

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [bench/tasks.json:38-48]()

---

# Page: Context Overhead Measurement

# Context Overhead Measurement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/ctx.sh](bench/ctx.sh)
- [bench/mcp_list.py](bench/mcp_list.py)

</details>



This section details the context overhead measurement subsystem of the `leanrea` benchmark harness. The primary purpose of this subsystem is to quantify the token, cost, and latency penalty imposed by heavy Model Context Protocol (MCP) tool servers versus the lightweight 8KB file-based approach used by `leanrea`. It relies on two core scripts: `bench/ctx.sh`, which runs black-box prompt probes across different agent configurations, and `bench/mcp_list.py`, which performs low-level JSON-RPC enumeration to inspect MCP tool definitions and payload footprints.

---

## 1. Context Probe Script (`bench/ctx.sh`)

The `bench/ctx.sh` script measures baseline context overhead by invoking the `claude` CLI under five distinct configurations [bench/ctx.sh:1-15](). It isolates the prompt token consumption, cache states, and execution cost of loading skills versus initializing an MCP server with dozens of tool schemas.

### Implementation and Data Flow

The script initializes a localized benchmark workspace at `$W/ctx` and populates separate subdirectories with the `leanrea` skill (`../leanrea`) and the alternative REA MCP skill (`rea-agents`) [bench/ctx.sh:4-7](). 

The core mechanism is the `probe()` shell function [bench/ctx.sh:8-10](). It navigates to the target configuration directory, feeds a test prompt to `claude -p`, enforces strict MCP configurations and JSON output formats, and pipes the result into `jq` to extract financial cost and aggregated context tokens (`input_tokens` + `cache_creation_input_tokens` + `cache_read_input_tokens`) [bench/ctx.sh:9-10]().

```
+-------------------------------------------------------------------+
|                        bench/ctx.sh                               |
|                                                                   |
|  +-------------------+      +----------------------------------+  |
|  | probe()           | ---> | claude -p --strict-mcp-config    |  |
|  +-------------------+      +----------------------------------+  |
|               |                                                   |
|               v                                                   |
|  +-------------------------------------------------------------+  |
|  | jq extraction: cost + input_tokens + cache tokens           |  |
|  +-------------------------------------------------------------+  |
+-------------------------------------------------------------------+
```

Sources: `bench/ctx.sh:1-16`

### Probe Configurations

Five specific prompt scenarios are evaluated sequentially:
1. **nothing**: Runs against an empty skill directory to establish raw baseline overhead [bench/ctx.sh:11]().
2. **leanrea skill invoked**: Invokes `/leanrea` with a minimal prompt [bench/ctx.sh:12]().
3. **REA skill + MCP**: Invokes `/reverse-engineer-anything` with `--mcp-config` [bench/ctx.sh:13]().
4. **REA MCP, tool search auto**: Tests the MCP server with automatic tool searching enabled [bench/ctx.sh:14]().
5. **REA MCP, tool search OFF**: Disables tool search (`ENABLE_TOOL_SEARCH=false`) to force full schema injection into the initial system prompt [bench/ctx.sh:15]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["NothingConfig"] --> B["ProbeNone"]
    C["LeanreaInvocation"] --> D["ProbeLeanrea"]
    E["ReaSistungsMCP"] --> F["ProbeREAWithConfig"]
    end

    subgraph "CodeEntitySpace"
    B --> G["bench/ctx.sh:11"]
    D --> H["bench/ctx.sh:12"]
    F --> I["bench/ctx.sh:13"]
    I --> J["bench/ctx.sh:14"]
    I --> K["bench/ctx.sh:15"]
    end

    G --> L["claude CLI Process"]
    H --> L
    J --> L
    K --> L
    L --> M["jq JSON Parsing"]
    M --> N["Cost and Token Telemetry"]
```
Sources: `bench/ctx.sh:1-16`

---

## 2. MCP Tool Enumeration & Telemetry (`bench/mcp_list.py`)

While `ctx.sh` measures macro-level token consumption, `bench/mcp_list.py` provides micro-level telemetry on the MCP server itself. It spawns the MCP server process, executes a raw JSON-RPC 2.0 handshake, paginates through all available tools via `tools/list`, and dumps the entire toolset to `rea_tools.json` while calculating precise schema byte sizes [bench/mcp_list.py:1-25]().

### JSON-RPC Protocol Handling

The script interacts with the MCP server over standard input/output using `subprocess.Popen` [bench/mcp_list.py:5](). 

1. **Initialization**: Sends an `initialize` request with protocol version `2025-06-18` and measures handshake latency (`t1 - t0`) [bench/cp_list.py:13-14]().
2. **Notification**: Dispatches a `notifications/initialized` notification [bench/mcp_list.py:15]().
3. **Tool Pagination**: Loops using `tools/list` with cursor-based pagination (`nextCursor`) until all tools are retrieved, measuring listing duration (`t2 - t1`) [bench/mcp_list.py:17-20]().
4. **Artifact Generation**: Serializes the results to `rea_tools.json` containing both tool definitions and server instructions [bench/mcp_list.py:22-24]().

```
+-------------------------------------------------------------------+
|                        bench/mcp_list.py                          |
|                                                                   |
|  +-------------------+      +----------------------------------+  |
|  | subprocess.Popen  | ---> | MCP Server (stdin/stdout jsonrpc)|  |
|  +-------------------+      +----------------------------------+  |
|               |                                                   |
|               v                                                   |
|  +-------------------------------------------------------------+  |
|  | send({"method": "initialize"}) -> recv()                    |  |
|  | send({"method": "tools/list"}) -> pagination loop           |  |
|  +-------------------------------------------------------------+  |
|               |                                                   |
|               v                                                   |
|  +-------------------------------------------------------------+  |
|  | Dump rea_tools.json & Print Telemetry Metrics               |  |
|  +-------------------------------------------------------------+  |
+-------------------------------------------------------------------+
```

Sources: `bench/mcp_list.py:1-26`

### Collected Telemetry Metrics

The script computes and prints the following metrics to stdout upon completion [bench/mcp_list.py:25]():
* `tools`: Total number of exposed tools.
* `defs_bytes`: Total byte size of all serialized tool definitions.
* `input_schema_bytes`: Combined byte size of all tool input JSON schemas.
* `output_schema_bytes`: Combined byte size of all tool output JSON schemas.
* `desc_bytes`: Cumulative length of all tool description strings.
* `instructions_bytes`: Length of server instructions returned during initialization.
* `startup_s`: Initialization handshake wall-clock time.
* `list_s`: Complete tool enumeration wall-clock time.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["ToolEnumerationRequest"] --> B["StartMCPServerProcess"]
    C["SchemaSizeAnalysis"] --> D["SerializeArtifacts"]
    end

    subgraph "CodeEntitySpace"
    B --> E["bench/mcp_list.py:5"]
    E --> F["bench/mcp_list.py:13"]
    F --> G["bench/mcp_list.py:18"]
    G --> H["bench/mcp_list.py:24"]
    H --> I["bench/mcp_list.py:25"]
    end

    I --> J["rea_tools.json"]
    I --> K["Stdout Metrics Telemetry"]
```
Sources: `bench/mcp_list.py:1-26`

---

## 3. Comparative Context Overhead

By combining `ctx.sh` and `mcp_list.py`, the benchmark harness proves that heavy MCP servers inflict significant, recurring context overhead on every LLM turn. 

When tool search is disabled, injecting dozens of MCP tool schemas directly into the system prompt consumes thousands of tokens before the agent even reads the user prompt. In contrast, `leanrea` relies on a static 8KB `SKILL.md` file [1. Overview](), which loads only essential routing instructions and delegates file exploration directly to standard shell utilities (`rg`, `find`, `cat`) without maintaining stateful tool wrappers.

Sources: `bench/ctx.sh:1-16`, `bench/mcp_list.py:1-26`

---

# Page: Results and Analysis

# Results and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/BENCHMARK.md](bench/BENCHMARK.md)

</details>



## Purpose and Scope
This page provides a high-level overview of the measured outcomes comparing `leanrea` against the REA MCP tool server (`rea`) and a baseline with no auxiliary tools or skills (`none`). The evaluation is driven by the benchmark harness in `bench/` [bench/BENCHMARK.md:1-3]. 

For comprehensive schema details of individual run records, see [Results Data Format](#4.1). For detailed aggregate comparisons, context overhead tables, and tool-level microbenchmarks, see [Findings and Tool-Level Microbenchmarks](#4.2).

```mermaid
graph TD
    BenchmarkExecution["Benchmark Execution"] --> NoneArm["Baseline Arm: none"]
    BenchmarkExecution --> LeanreaArm["Leanrea Arm: leanrea"]
    BenchmarkExecution --> ReaArm["REA Arm: rea"]
    NoneArm --> ClaudeCLI["claude -p headless"]
    LeanreaArm --> LeanSkill["SKILL.md /leanrea"]
    ReaArm --> ReaMCP["rea --mcp (207 tools)"]
```
*Sources: [bench/BENCHMARK.md:1-9]*

---

## Benchmark Overview and Headline Results
The benchmark harness evaluates all three arms across four distinct reverse-engineering tasks (`electron`, `native`, `go`, and `deep`) with 3 repetitions per arm per task [bench/BENCHMARK.md:10-15]. Across 12 runs per arm, `leanrea` achieves significant efficiency gains over the heavy REA MCP setup while maintaining equivalent accuracy [bench/BENCHMARK.md:33-40].

Compared to REA MCP, `leanrea` delivers:
- 38% less wall time (388s vs 627s total).
- 35% lower cost ($2.17 vs $3.36 total).
- 56% fewer agent turns (55 vs 124 total).
- 60% fewer tokens (2.40M vs 5.93M total).
- Identical correctness (74/75 vs 75/75 score) [bench/BENCHMARK.md:37-39, 43-48].

```mermaid
graph TD
    TaskOperation["Task Operations"] --> GoTask["Go Task: go version -m"]
    TaskOperation --> NativeTask["Native Task: otool/nm"]
    TaskOperation --> ElectronTask["Electron Task: asar + rg -uu"]
    GoTask --> CodeGo["BinaryTarget: gh"]
    NativeTask --> CodeNative["BinaryTarget: mac_utils.node"]
    ElectronTask --> CodeElectronicon["ArchiveTarget: Notion app.asar"]
```
*Sources: [bench/BENCHMARK.md:11-14, 67-74]*

---

## Results Data Format
Raw execution telemetry from every benchmark repetition is logged into structured JSONL files. Each record captures performance indicators including wall clock time, turn counts, financial cost, token usage metrics, final task score, missing answer keys, and invoked tools [bench/BENCHMARK.md:3, 79].

For a complete breakdown of the JSONL schema, field definitions, and record parsing logic, see [Results Data Format](#4.1).

*Sources: [bench/BENCHMARK.md:3, 79]*

---

## Findings and Tool-Level Microbenchmarks
Microbenchmarks reveal that loading heavy MCP tool suites introduces substantial token overhead and context bloat. While deferred tool search mitigates some costs, native CLI invocation patterns consistently outperform MCP tool wrappers in speed and token economy. Furthermore, complex MCP tools frequently encounter strict failure modes such as `artifact_integrity_mismatch` when analyzing compiled binary or archive targets without explicit policy flags [bench/BENCHMARK.md:55-77].

For detailed tables of context token overhead, raw command versus REA CLI timing breakdowns, and failure mode analyses, see [Findings and Tool-Level Microbenchmarks](#4.2).

*Sources: [bench/BENCHMARK.md:55-77]*

---

# Page: Results Data Format

# Results Data Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/results/final.jsonl](bench/results/final.jsonl)

</details>



## Purpose and Scope

This page documents the schema and structure of benchmark output records stored in `bench/results/final.jsonl`. The `leanrea` benchmarking framework logs granular execution metrics for every agent run into this JSON Lines file [bench/results/final.jsonl:1-25](). These records enable comparative performance analysis across different evaluation arms (`lean`, `rea`, and `none`), various tasks (`electron`, `native`, `go`, `deep`), and multiple execution repetitions.

---

## Record Schema Specification

Each line in `bench/results/final.jsonl` represents a self-contained JSON object capturing the end-to-end metrics of a single benchmark trial. Below is the breakdown of all fields present in a record [bench/results/final.jsonl:1-25]():

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `arm` | String | The evaluation variant: `"lean"` (leanrea SKILL.md), `"rea"` (REA MCP server), or `"none"` (baseline). |
| `task` | String | The target task profile: `"electron"`, `"native"`, `"go"`, or `"deep"`. |
| `rep` | String | The repetition identifier or run index (e.g., `"11"`, `"12"`). |
| `wall_s` | Float | Total wall-clock execution time in seconds. |
| `turns` | Integer | Total agent dialogue turns consumed during the task. |
| `cost` | Float | Incurred API cost in US Dollars. |
| `in` | Integer | Number of billable standard input tokens. |
| `cache_w` | Integer | Number of tokens written to prompt cache. |
| `cache_r` | Integer | Number of tokens read from prompt cache. |
| `out` | Integer | Number of generated output tokens. |
| `score` | String | Evaluated score fraction representing successful extraction (e.g., `"5/5"`, `"8/8"`). |
| `miss` | Array[String] | List of expected answer keys or constraints that were missed during evaluation. |
| `err` | Boolean | Flag indicating whether a runtime error or exception occurred (`true`/`false`). |
| `tools` | Array[String] | Ordered sequence of tool invocations or bash commands executed by the agent. |

Sources: [bench/results/final.jsonl:1-25]()

---

## Data Flow and Record Generation Architecture

The following diagram bridges the natural language conceptual view of benchmark execution to the concrete code entities responsible for writing and formatting `bench/results/final.jsonl`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Task Prompt"] --> B["Execution Workspace"]
        B --> C["Automated Grading Script"]
    end

    subgraph "Code Entity Space"
        B --> D["run.py:run_rep()"]
        C --> E["run.py:evaluate_output()"]
        D --> F["bench/results/final.jsonl"]
        E --> F
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

Sources: [bench/results/final.jsonl:1-25]()

---

## JSONL Record Structure and Mapping

To better understand how metrics map to underlying metrics structures, the internal composition of a single record line is visualized below.

```mermaid
graph LR
    subgraph "JSON Record Structure"
        R["final.jsonl Record"] --> S1["arm & task identifiers"]
        R --> S2["wall_s & turns"]
        R --> S3["cost & token telemetry"]
        R --> S4["score & miss arrays"]
        R --> S5["tools invocation trace"]
    end

    subgraph "Code Entity Space"
        S1 --> T1["run.py:parse_args()"]
        S2 --> T2["run.py:measure_time()"]
        S3 --> T3["run.py:extract_usage()"]
        S4 --> T4["run.py:grade_results()"]
        S5 --> T5["run.py:collect_tools()"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

Sources: [bench/results/final.jsonl:1-25]()

---

# Page: Findings and Tool-Level Microbenchmarks

# Findings and Tool-Level Microbenchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bench/BENCHMARK.md](bench/BENCHMARK.md)
- [bench/results/final.jsonl](bench/results/final.jsonl)

</details>



## Purpose and Scope

This page aggregates empirical findings, telemetry, and tool-level microbenchmarks from the `leanrea` evaluation harness (`bench/`) [bench/BENCHMARK.md:1-79](). It compares three execution arms:
- **`none`**: Bare Claude Code headless instance (`claude -p`) with no custom skills and no MCP servers [bench/BENCHMARK.md:5-6]().
- **`leanrea`** (recorded as `lean`): The lightweight 8 KB `/leanrea` skill (`leanrea/SKILL.md`) utilizing raw shell commands and zero MCP servers [bench/BENCHMARK.md:5-7, bench/results/final.jsonl:1-25]().
- **`rea`**: The REA MCP ecosystem (`rea-agents@6.5.0` providing 207 MCP tools via `rea --mcp`) paired with its native reverse-engineering skill [bench/BENCHMARK.md:3, 5-8]().

The analysis covers aggregate wall time, token consumption, financial cost, context window overhead, direct tool-level execution speeds, and failure modes such as `artifact_integrity_mismatch`.

Sources: `bench/BENCHMARK.md:1-80`, `bench/results/final.jsonl:1-25`

---

## Aggregate Performance and Cost Metrics

Evaluations were conducted across four distinct reverse-engineering targets (`electron`, `native`, `go`, `deep`) with 3 repetitions per arm per task (12 runs per arm, 36 total runs) [bench/BENCHMARK.md:3, 10](). Answers were graded automatically via regular expression answer keys (`bench/tasks.json`) [bench/BENCHMARK.md:3]().

### Total Performance Across All Runs

| Arm | Wall Time (Total) | Cost (USD) | Turns (Total) | Tokens (Total) | Score |
|---|---|---|---|---|---|
| **`leanrea`** | **388 s** | **$2.17** | **55** | **2.40 M** | 74/75 |
| `none` | 479 s | $2.21 | 81 | 3.11 M | 67/75 |
| `rea` | 627 s | $3.36 | 124 | 5.93 M | 75/75 |

*Key comparative takeaways:*
- **leanrea vs rea**: The lean skill achieves **38% less wall time**, **35% lower cost**, **56% fewer turns**, and **60% fewer tokens** while maintaining near-identical grading accuracy [bench/BENCHMARK.md:43-48]().
- **leanrea vs none**: The lean skill is **19% faster**, uses **32% fewer turns**, consumes **23% fewer tokens**, and successfully avoids model refusals encountered by bare prompts on complex binary analysis [bench/BENCHMARK.md:50-53]().

### Benchmark Orchestration Architecture

```mermaid
graph TD
    sub5["Natural Language Space"] --> CodeSpace

    subgraph CodeSpace ["Code Entity Space"]
        A["run_all.sh"] --> B["run.py"]
        B --> C["bench/tasks.json"]
        B --> D["bench/results/final.jsonl"]
        B --> E["claude CLI (-p)"]
    end

    E --> F["Arm: leanrea (/leanrea)"]
    E --> G["Arm: none (bare)"]
    E --> H["Arm: rea (rea --mcp)"]

    style CodeSpace fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Mapping high-level evaluation concepts to execution scripts (`run_all.sh`, `run.py`, `tasks.json`) and output telemetry (`final.jsonl`).*

Sources: `bench/BENCHMARK.md:1-80`, `bench/results/final.jsonl:1-25`

---

## Context Overhead Telemetry

Model context windows are heavily impacted by how tools are declared and initialized. The evaluation measures baseline context tokens and financial cost for a minimal prompt (`"Reply with exactly OK"`) across different tool configurations [bench/BENCHMARK.md:55-64]().

| Configuration | Context Tokens | Cost (USD) |
|---|---|---|
| Nothing (Default CLI) | 31.4k | $0.08 |
| Lean skill invoked (`/leanrea`) | 34.5k (+3.1k) | $0.09 |
| REA MCP, deferred tool search (Claude Code default) | 34.9k (+3.5k) | $0.09 |
| REA skill invoked + MCP | 42.7k (+11.3k) | $0.13 |
| **REA MCP, tool search disabled (all 207 tools loaded)** | **400.7k (+369k)** | **$1.60** |

### Tool Schema Bloat Analysis
The REA MCP server exposes 207 tools, generating a raw `tools/list` JSON payload of **3.35 MB** [bench/BENCHMARK.md:65](). This payload breaks down into:
- Input schemas: **745 KB** [bench/BENCHMARK.md:65]().
- Output schemas: **2.46 MB** [bench/BENCHMARK.md:65]().
- Descriptions: **90 KB** [bench/BENCHMARK.md:65]().

Loading all tools forces a massive upfront context tax of **369,000 tokens** per turn, multiplying execution cost by nearly 20x prior to executing any task logic [bench/BENCHMARK.md:63]().

Sources: `bench/BENCHMARK.md:55-66`

---

<div></div>

## Tool-Level Microbenchmarks

Direct operation comparisons between REA CLI abstractions and raw command-line utilities demonstrate significant divergence in execution time and payload sizes [bench/BENCHMARK.md:67-74]().

| Operation | REA CLI Execution | Raw Command Execution |
|---|---|---|
| Go build info (`gh`) | 0.56 s, 62.5 KB | `go version -m`: **0.06 s, 15.6 KB** [bench/BENCHMARK.md:71]() |
| Mach-O overview (`mac_utils.node`) | 3.32 s, 52.8 KB | `otool`/`dyld_info`/`nm`: **0.04 s, 28.3 KB** [bench/BENCHMARK.md:72]() |
| Electron app analysis (`Notion app.asar`) | Fails unless `--integrity-policy record-and-continue` is passed; then **47.9 s, 140 MB** [bench/BENCHMARK.md:73]() | `asar extract` + `rg -uu`: **4.8 s, 24 KB** [bench/BENCHMARK.md:73]() |

### Tool Execution Routing

```mermaid
graph TD
    subgraph NaturalLanguage ["Natural Language & Agent Prompts"]
        NL1["Analyze Go binary"]
        NL2["Inspect Mach-O binary"]
        NL3["Analyze Electron asar"]
    end

    subgraph CodeSpace ["Code Entity Space (CLI / Raw Commands)"]
        RC1["go version -m"]
        RC2["otool / dyld_info / nm"]
        RC3["asar extract + rg -uu"]
        RA1["mcp__rea__inspect_go_binary"]
        RA2["mcp__rea__open_binary"]
        RA3["mcp__rea__analyze_javascript_application"]
    end

    NL1 --> RC1 & RA1
    NL2 --> RC2 & RA2
    NL3 --> RC3 & RA3

    style CodeSpace fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Execution path divergence between direct system shell commands (`Code Entity Space`) and heavyweight MCP wrappers.*

Sources: `bench/BENCHMARK.md:67-74`

---

## Failure Modes and Edge Cases

The benchmark suite logs several recurring failure modes and edge cases during headless agent execution:

### 1. Artifact Integrity Mismatch
When processing Electron `.asar` archives or packaged application binaries via automated wrappers, REA triggers strict verification checks. Without explicitly configuring the integrity policy flag (`--integrity-policy record-and-continue`), tool execution halts with an `artifact_integrity_mismatch` error [bench/BENCHMARK.md:73](). Raw shell execution (`asar extract` followed by ripgrep `rg -uu`) completely bypasses these verification bottlenecks [bench/BENCHMARK.md:73]().

### 2. Grader False Negatives
Automated regex scoring keys occasionally encounter strict formatting mismatches. For example, during the `go` task evaluation, a baseline model answer outputted `Go 1.27.1` while the strict regex expected `go1.27.1` [bench/BENCHMARK.md:41](). This required manual normalization in benchmark aggregation scripts [bench/BENCHMARK.md:41]().

### 3. Model Refusals
On complex binary analysis tasks (such as the `deep` task against `mac_utils.node`), unassisted base models (`arm: none`) occasionally exhibited safety or capability refusals (resulting in `16/24` scores and explicit refusal logs), whereas structured skills successfully framed the system context to complete the analysis [bench/BENCHMARK.md:30]().

Sources: `bench/BENCHMARK.md:30, 41, 73`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench/BENCHMARK.md](bench/BENCHMARK.md)
- [bench/run.py](bench/run.py)
- [leanrea/SKILL.md](leanrea/SKILL.md)

</details>



This page serves as a technical reference defining core concepts, terms, file formats, environment variables, configuration files, and benchmark metrics used throughout the `leanrea` codebase and its evaluation framework.

## Core Terminology and Architecture Concepts

- **REA (Reverse Engineer Anything)**: An upstream multi-tool reverse-engineering ecosystem (`morluto/rea`) providing 207 MCP tools, a 25 MB npm package (`rea-agents`), and dedicated agent skills [README.md:3-5]().
- **MCP (Model Context Protocol)**: An open protocol allowing AI models to communicate with external tool servers. In the context of the benchmark, REA uses MCP to expose hundreds of tool schemas [README.md:5]().
- **arm**: A distinct experimental configuration tested in the benchmark harness (`none`, `leanrea`, and `rea`) [bench/BENCHMARK.md:5-9](). Defined and executed via `bench/run.py` [bench/run.py:1-7]().
- **task**: A specific benchmark target evaluation workload (`electron`, `native`, `go`, `deep`) paired with a regex evaluation key [bench/BENCHMARK.md:10-15](), [bench/run.py:9]().
- **ToolSearch**: Claude Code's deferred tool-loading mechanism. When active, it loads MCP tools dynamically on demand, mitigating part of the context overhead [README.md:44](), [bench/BENCHMARK.md:61]().
- **probe**: A batched or singular shell exploration command executed via Bash tool calls to inspect target structures, magic bytes, or file inventories [leanrea/SKILL.md:12-15]().
- **hits/key**: The automated validation mechanism where regular expressions defined in task definitions (`task["key"]`) are matched against the agent's final text output to score correctness (`hits`) [bench/run.py:44]().
- **miss**: A verification failure where an expected regex assertion (`task["key"]`) fails to match, or a partial identification occurs (e.g., naming an older IPC channel version) [README.md:24](), [bench/run.py:49]().
- **ctx_tokens**: Token usage telemetry measuring context size, input tokens, cache read/write tokens, and output tokens during execution and overhead probes [bench/BENCHMARK.md:55-64](), [bench/run.py:45-49]().

Sources: [README.md:3-5](), [bench/BENCHMARK.md:5-9](), [bench/run.py:1-49](), [leanrea/SKILL.md:12-18]()

### Diagram: Benchmark Execution and Tool Routing
The following diagram bridges natural language benchmark configurations to concrete code entities in `bench/run.py` and `leanrea/SKILL.md`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Benchmark Arm (none, leanrea, rea)"]
        B["Evaluation Task (electron, native, go, deep)"]
        C["Skill Prompt & Instructions"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        D["bench/run.py:ARM, TID, REP"]:::code
        E["bench/tasks.json:task['prompt'], task['key']"]:::code
        F["leanrea/SKILL.md:Router & Rules"]:::code
        G["bench/run.py:subprocess.run(cmd)"]:::code
    end

    A --> D
    B --> E
    C --> F
    D --> G
    E --> G
    F --> G

    classDef code font-family:monospace;
```
Sources: [bench/run.py:1-28](), [leanrea/SKILL.md:1-58]()

---

## File Formats and Runtimes

- **asar**: Electron archive format (`.asar`). An uncompressed tar-like archive format used to bundle web assets and JavaScript code in desktop Electron applications [README.md:27](), [leanrea/SKILL.md:38](). Extracted using `@electron/asar` [leanrea/SKILL.md:29]() or analyzed via unpacked directories (`app.asar.unpacked/`) [README.md:13-14]().
- **Mach-O**: The standard binary executable, library, and object code format on macOS. Analyzed in `leanrea` using `otool`, `nm`, `lipo`, and `codesign` [README.md:37](), [leanrea/SKILL.md:41]().
- **TCC (Transparency, Consent, and Control)**: The macOS subsystem responsible for enforcing privacy permissions and access control. Referenced in native binary analysis tasks [README.md:28]().
- **IPC (Inter-Process Communication)**: Communication channels within Electron applications (`ipcMain`, `ipcRenderer`, `contextBridge`) linking the main and renderer processes [README.md:27](), [leanrea/SKILL.md:38]().
- **Hermes / bytenode**: JavaScript bytecode engines and packaging formats used in React Native (`index.android.bundle`) and Node.js (`.jsc`) [leanrea/SKILL.md:40](). Hermes bytecode requires decompilers like `hermes-dec`, while `bytenode` requires string extraction and runtime hooks.
- **ELF/PE**: Standard executable and linkable formats for Linux (ELF) and Windows PE (Portable Executable) binaries. Inspected via `readelf`, `objdump`, and `checksec` [leanrea/SKILL.md:43]().
- **WASM (WebAssembly)**: Binary instruction format for stack-based virtual machines, analyzed using WABT tools (`wasm-objdump`, `wasm2wat`, `wasm-decompile`) [leanrea/SKILL.md:49]().

Sources: [README.md:27-29](), [leanrea/SKILL.md:38-49]()

---

## Configuration and Environment Variables

- **`LEANREA_WORK`**: Environment variable specifying the working directory for benchmark target staging and workspace execution [README.md:102](), [bench/run.py:6](). Defaults to `./work` relative to the `bench/` directory [bench/run.py:6]().
- **`BENCH_MODEL`**: Environment variable determining the model identifier passed to Claude Code during benchmark runs (`claude -p --model <BENCH_MODEL>`) [bench/run.py:8](). Defaults to `sonnet` [bench/run.py:8]().
- **`rea-mcp.json`**: JSON configuration file defining the Model Context Protocol server parameters for loading upstream REA tools [README.md:105](), [bench/run.py:22]().
- **`rea_tools.json`**: Ignored local repository artifact representing serialized REA tool definitions (207 tools, ~3.35 MB) [README.md:11](), [bench/BENCHMARK.md:65]().

Sources: [README.md:11](), [bench/BENCHMARK.md:65](), [bench/run.py:6-22]()

### Diagram: Target Routing and Extraction Pipeline
The following diagram maps high-level target formats to concrete shell commands and file extraction paths executed during agent reconnaissance.

```mermaid
graph TD
    subgraph TargetInput["Target Format Detection"]
        H["Electron app.asar"]:::code
        I["Mach-O Binary"]:::code
        J["Go Binary"]:::code
    end

    subgraph CommandRouting["Fast-Path Execution"]
        K["npx -y @electron/asar extract app.asar X"]:::code
        L["otool -L / nm -gU / codesign -d"]:::code
        M["go version -m T"]:::code
    end

    subgraph OutputWorkspace["Workspace / Evidence Artifacts"]
        N["$TMPDIR/re/asar (Extracted JS/Node)"]:::code
        O["$TMPDIR/re/bin/dis.txt (Disassembly)"]:::code
        P["stdout Build Info & Modules"]:::code
    end

    H --> K --> N
    I --> L --> O
    J --> M --> P

    classDef code font-family:monospace;
```
Sources: [leanrea/SKILL.md:21-33](), [leanrea/SKILL.md:38-44]()

---

## Summary of Key Metrics and Entities

| Identifier / Symbol | Category | Description / Role | Source Citation |
| :--- | :--- | :--- | :--- |
| `LEANREA_WORK` | Env Variable | Staging directory path for targets and run workspaces | [bench/run.py:6]() |
| `BENCH_MODEL` | Env Variable | Target model selector for Claude Code headless runs | [bench/run.py:8]() |
| `rea-mcp.json` | Config File | MCP server registration file for REA tool integration | [bench/run.py:22]() |
| `tasks.json` | Benchmark Asset | Defines benchmark prompt text and regex evaluation keys | [bench/run.py:9]() |
| `SKILL.md` | Skill Definition | Core prompt definition containing rules, fast paths, and router | [leanrea/SKILL.md:1-58]() |
| `final.jsonl` | Results Output | Per-run telemetry recording wall time, turns, cost, and hits | [README.md:40](), [bench/run.py:46-50]() |

Sources: [README.md:40](), [bench/run.py:6-50](), [leanrea/SKILL.md:1-58]()