# Page: Graphify Overview

# Graphify Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/how-it-works.md](docs/how-it-works.md)
- [docs/node-summaries-rfc.md](docs/node-summaries-rfc.md)
- [graphify/__main__.py](graphify/__main__.py)
- [graphify/cpp_resolution.py](graphify/cpp_resolution.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_confidence_score_output.py](tests/test_confidence_score_output.py)
- [tests/test_cpp_alias_member_resolution.py](tests/test_cpp_alias_member_resolution.py)
- [tests/test_cpp_anonymous_namespace_receivers.py](tests/test_cpp_anonymous_namespace_receivers.py)
- [tests/test_cpp_forward_receiver_completion.py](tests/test_cpp_forward_receiver_completion.py)
- [tests/test_cpp_incremental_type_resolution.py](tests/test_cpp_incremental_type_resolution.py)
- [tests/test_cpp_inherited_member_resolution.py](tests/test_cpp_inherited_member_resolution.py)
- [tests/test_edge_also_seen.py](tests/test_edge_also_seen.py)
- [tests/test_path_type_member.py](tests/test_path_type_member.py)
- [uv.lock](uv.lock)

</details>



Graphify is a technical tool designed to bridge the gap between "Natural Language Space" (how developers and AI assistants think, query, and prompt) and "Code Entity Space" (the actual files, classes, methods, functions, and relational edges in a codebase) [pyproject.toml:5-13](), [README.md:29-34](). It transforms any folder containing source code, documentation, papers, images, or audio/video into a queryable, persistent knowledge graph [README.md:29-34]().

By combining deterministic AST parsing (`tree-sitter`) for code structures with semantic LLM extraction for documentation and binary assets, Graphify enables AI coding assistants to reason about complex architectures, trace execution flows, and reduce redundant context token overhead [README.md:31-38](), [docs/how-it-works.md:5-16](). Minimum Python requirement is version 3.11 [pyproject.toml:13]().

Sources: [pyproject.toml:5-13](), [README.md:29-34](), [docs/how-it-works.md:5-16]()

## Core Extraction Pipeline

Graphify processes corpora through a multi-stage pipeline managed by core modules such as `graphify.detect`, `graphify.extract`, `graphify.build`, and `graphify.cluster`. Because this parent page provides a high-level summary, detailed breakdowns of pipeline stages are covered in subsequent child sections.

### Pipeline Stage Architecture

```mermaid
graph TD
    subgraph Ingestion_And_Detection ["Ingestion & Detection Layer"]
        A["Filesystem / URLs"] --> B["detect.detect_files()"]
    end

    subgraph Extraction_Layer ["Multi-Pass Extraction"]
        B --> C["extract.extract()"]
        B --> D["llm.extract_semantic()"]
        B --> E["transcribe.transcribe()"]
    end

    subgraph Assembly_And_Analysis ["Assembly & Analysis Layer"]
        C --> F["build.build_from_json()"]
        D --> F
        E --> F
        F --> G["cluster.partition_graph()"]
        G --> H["analyze.analyze_graph()"]
    end

    subgraph Export_Layer ["Export & Serving Layer"]
        H --> I["export.to_json()"]
        H --> J["serve.serve_http()"]
        H --> K["report.generate_report()"]
    end

    B -.-> Manifest["manifest.json"]
    F -.-> GraphJSON["graph.json"]
```

Sources: [docs/how-it-works.md:5-23](), [graphify/__main__.py:28-141]()

## Bridging Natural Language Space to Code Entity Space

Graphify connects natural language prompts from developers and AI agents directly to concrete code symbols (`classes`, `methods`, `files`) using the Model Context Protocol (MCP) query engine (`graphify.serve`) and the underlying NetworkX graph structure (`graph.json`) [README.md:36-40](), [tests/test_path_type_member.py:21-30]().

### Natural Language to Code Entity Mapping

```mermaid
graph LR
    subgraph Natural_Language_Space ["Natural Language Space"]
        User["DeveloperPromptQuery"]
        Agent["AIAssistant"]
    end

    subgraph MCP_Execution_Layer ["MCP Execution Layer"]
        MCP["serve.serve()"]
        PathEngine["serve._shortest_path_text()"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        JSONGraph["graph.json"]
        NodeClass["NodeClassMethod"]
        NodeEdge["EdgeCallsDispatchesTo"]
        SourceFiles["SourceCodeFiles"]
    end

    User --> Agent
    Agent -->|"/graphify query / path"| MCP
    MCP --> PathEngine
    PathEngine -->|Loads graph| JSONGraph
    JSONGraph --> NodeClass
    JSONGraph --> NodeEdge
    SourceFiles -.-> NodeClass
    NodeClass & NodeEdge --> MCP
    MCP --> Agent
    Agent --> User
```

Sources: [graphify/__main__.py:130-141](), [tests/test_path_type_member.py:21-30](), [tests/test_confidence_score_output.py:23-29]()

## Key Concepts

- **Structural vs. Semantic Extraction:** Code files are parsed deterministically via `tree-sitter` (supporting ~40 languages) to extract exact AST nodes, imports, and call relationships labeled as `EXTRACTED` [docs/how-it-works.md:7-11](). Non-code documents, PDFs, images, and transcripts are processed via semantic subagents or LLM backends, yielding `INFERRED` edges with confidence scores [docs/how-it-works.md:15-22](), [tests/test_confidence_score_output.py:37-49]().
- **Community Detection:** Using the Leiden or Louvain algorithms in `cluster.py`, Graphify partitions nodes into tightly connected communities representing architectural modules without requiring vector database embeddings [docs/how-it-works.md:26-30]().
- **Core Output Artifacts:** Runs generate artifacts under `graphify-out/`, including `graph.json` (complete serialized NetworkX graph), `graph.html` (interactive force-directed browser visualization), and `GRAPH_REPORT.md` (high-level highlights, god nodes, and surprising connections) [README.md:63-74](), [docs/how-it-works.md:83-102]().

Sources: [README.md:63-74](), [docs/how-it-works.md:7-30](), [docs/how-it-works.md:83-102]()

## Navigating the Wiki

This page provides a high-level overview. For implementation details and comprehensive technical documentation, refer to the child pages:

- **[Getting Started & Installation](#1.1):** How to install Graphify via `uv` or `pipx`, configure projects, run extractions, and interpret `graphify-out/` artifacts.
- **[Agent Skill Integration](#1.2):** How Graphify integrates with AI coding assistants using `SKILL.md` runbooks, platform-specific skill bundles, and PreToolUse hook mechanisms.

Sources: [README.md:50-77](), [graphify/__main__.py:32-129]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/translations/README.ar-SA.md](docs/translations/README.ar-SA.md)
- [docs/translations/README.de-DE.md](docs/translations/README.de-DE.md)
- [docs/translations/README.es-ES.md](docs/translations/README.es-ES.md)
- [docs/translations/README.fr-FR.md](docs/translations/README.fr-FR.md)
- [docs/translations/README.hi-IN.md](docs/translations/README.hi-IN.md)
- [docs/translations/README.pt-BR.md](docs/translations/README.pt-BR.md)
- [docs/translations/README.ru-RU.md](docs/translations/README.ru-RU.md)
- [docs/translations/README.uk-UA.md](docs/translations/README.uk-UA.md)
- [docs/translations/README.uz-UZ.md](docs/translations/README.uz-UZ.md)
- [graphify/__main__.py](graphify/__main__.py)
- [graphify/install.py](graphify/install.py)
- [graphify/rcfile.py](graphify/rcfile.py)
- [pyproject.toml](pyproject.toml)
- [tests/test_atomic_version_stamp.py](tests/test_atomic_version_stamp.py)
- [tests/test_cli_help.py](tests/test_cli_help.py)
- [tests/test_install.py](tests/test_install.py)
- [tests/test_install_references.py](tests/test_install_references.py)
- [tests/test_language_overrides.py](tests/test_language_overrides.py)
- [tests/test_opencode_plugin_refresh.py](tests/test_opencode_plugin_refresh.py)
- [tests/test_query_cli.py](tests/test_query_cli.py)
- [tests/test_query_source_first.py](tests/test_query_source_first.py)
- [tests/test_skill_auto_refresh.py](tests/test_skill_auto_refresh.py)
- [tests/test_uninstall_global_registration.py](tests/test_uninstall_global_registration.py)
- [tests/test_uninstall_scope.py](tests/test_uninstall_scope.py)
- [tests/test_wheel_packaging.py](tests/test_wheel_packaging.py)
- [tests/test_workers_by_work_size.py](tests/test_workers_by_work_size.py)
- [uv.lock](uv.lock)

</details>



This page provides a technical guide for installing `graphify`, configuring it for various AI coding assistant platforms, executing the initial extraction pipeline, interpreting output artifacts in `graphify-out/`, utilizing internationalized documentation under `docs/translations/`, and reviewing worked examples under `worked/`.

---

## Purpose and Scope

The scope of this document covers the end-to-end bootstrap lifecycle of `graphify` (packaged as `graphifyy`) [pyproject.toml:5-13]():
1. **Installation & Distribution**: Package installation via `uv`, `pipx`, or `pip`, along with console script entrypoints and optional dependency extras (`[mcp]`, `[neo4j]`, `[video]`, `[leiden]`, etc.).
2. **Platform Integration**: Registering AI coding assistant skills (`graphify install`) using `graphify/install.py` [graphify/install.py:1-11](), progressive `references/` sidecar staging [tests/test_install_references.py:1-11](), and process-level file locking [graphify/install.py:50-148]().
3. **Configuration, Localization & Worked Examples**: Environment variables (`GRAPHIFY_OUT`, `CLAUDE_CONFIG_DIR`, `GRAPHIFY_NO_AUTO_REFRESH`), localized documentation via `docs/translations/`, and worked sample corpora under `worked/`.
4. **Output Artifacts**: Structure and consumption of `graphify-out/` assets (`graph.json`, `graph.html`, `GRAPH_REPORT.md`).

Sources: [pyproject.toml:1-13](), [graphify/install.py:1-11](), [README.md:50-70]()

---

## Package Distribution & Installation

`graphify` is distributed on PyPI under the project name `graphifyy` (requiring Python 3.11+) [pyproject.toml:5-13](). 

### Installation Methods & CLI Entrypoints

| Method | Command | Code Reference |
| :--- | :--- | :--- |
| **uv (Recommended)** | `uv tool install graphifyy` | [pyproject.toml:143-145]() |
| **pipx** | `pipx install graphifyy` | [README.md:53-55]() |
| **pip** | `pip install graphifyy` | [README.md:92-93]() |

Console scripts are exposed via `pyproject.toml`: `graphify` binds to `graphify.__main__:main` and `graphify-mcp` binds to `graphify.serve:_main`.

### Optional Dependency Extras
Heavy runtimes and protocol bridges are partitioned into optional extras:
- **MCP Server**: `mcp` (`mcp>=1`, `starlette>=1.3.1`, `anyio>=4.14.2`) [pyproject.toml:74-74]()
- **Graph Backends**: `neo4j`, `falkordb` [pyproject.toml:75-76]()
- **Parsing & Office**: `pdf` (`pypdf`, `markdownify`), `office` (`python-docx`, `openpyxl`) [pyproject.toml:77,84]()
- **Clustering**: `leiden` (`graspologic` / `graspologic-native`) [pyproject.toml:80-83]()
- **Media Ingestion**: `video` (`faster-whisper`, `av`, `yt-dlp`) [pyproject.toml:99-103]()

Sources: [pyproject.toml:14-142](), [README.md:50-55]()

---

## Platform Integration & Skill Registration

Executing `graphify install` or targeting a specific platform via `graphify install --platform <name>` invokes the skill registration subsystem defined in `graphify/install.py` [graphify/install.py:1-11]() and re-exported through `graphify/__main__.py` [graphify/__main__.py:30-128]().

### Progressive Disclosure & Sidecar Architecture
Modern platform integrations (such as Claude Code and related bundles) deploy a progressive disclosure architecture where a lean `SKILL.md` is accompanied by a `references/` sidecar directory containing on-demand fragments (`extraction-spec.md`, `query.md`) [tests/test_install_references.py:1-11]().

```mermaid
graph TD
    subgraph "PackageRoot"
        SKILL_SRC["skills_claude_SKILL_md"]
        REFS_SRC["skills_claude_references"]
    end

    subgraph "InstallerSubsystem"
        LOCK["_skill_lock"]
        REPLACE["_os_replace_with_fallback"]
        STAMP["_write_version_stamp"]
    end

    subgraph "TargetEnvironment"
        SKILL_DST["SKILL_md"]
        REFS_DST["references_dir"]
        VERSION["graphify_version"]
    end

    SKILL_SRC --> LOCK
    REFS_SRC --> LOCK
    LOCK --> REPLACE
    REPLACE --> SKILL_DST
    REPLACE --> REFS_DST
    REPLACE --> STAMP
    STAMP --> VERSION
```

Sources: [graphify/install.py:50-181](), [tests/test_install_references.py:111-134]()

### Concurrency and Robustness
- **Process-Level Locking**: `_skill_lock()` acquires an exclusive OS lock (`fcntl.flock` on POSIX, `msvcrt.locking` on Windows) via a lock file stored in `~/.cache/graphify/skill-locks/` to prevent concurrent installer or uninstaller processes from corrupting shared skill directories [graphify/install.py:50-148]().
- **Atomic Replacements**: File updates stage through temporary files before swapping destinations via `_os_replace_with_fallback()`, with built-in fallback for Windows `WinError 17` ("cannot move to a different disk drive") [graphify/install.py:150-181](), [tests/test_install.py:45-72]().
- **Auto-Refresh on Upgrade**: When package upgrades occur (e.g. `uv tool upgrade graphifyy`), the CLI automatically refreshes stale user-scope skill copies on its first run unless opted out via `GRAPHIFY_NO_AUTO_REFRESH=1` [tests/test_skill_auto_refresh.py:1-69]().

Sources: [graphify/install.py:50-181](), [tests/test_install.py:45-72](), [tests/test_skill_auto_refresh.py:1-115]()

---

## Configuration, Environment Variables & Translations

`graphify` behavior is customized via environment variables, local configuration files, and localized documentation assets:

- `GRAPHIFY_OUT`: Overrides the default `graphify-out/` output directory. Accepts relative names or absolute paths [graphify/__main__.py:24-28]().
- `CLAUDE_CONFIG_DIR`: Redirects the target configuration profile directory for Claude Code always-on rule injection [tests/test_install.py:76-101]().
- `GRAPHIFY_NO_AUTO_REFRESH`: Disables automatic background refreshing of installed assistant skills after package upgrades [tests/test_skill_auto_refresh.py:30-115]().
- `GRAPHIFY_NO_TIPS` / `GRAPHIFY_NO_CTA`: Suppresses the interactive console suggestion after local graph builds [graphify/cli.py:116-117]().
- **Documentation & Translations**: User-facing guides and README translations are maintained under `docs/translations/` supporting numerous locales (e.g., `README.zh-CN.md`, `README.uk-UA.md` [docs/translations/README.uk-UA.md:1-15](), `README.ja-JP.md`).
- **Worked Examples**: Sample corpora and end-to-end extraction scenarios reside under the `worked/` directory, providing reference configurations for testing pipeline outputs.

Sources: [graphify/__main__.py:24-28](), [tests/test_install.py:76-101](), [docs/translations/README.uk-UA.md:1-15]()

---

## Extraction Pipeline & Data Flow

When an agent or user invokes `graphify <path>`, the corpus flows through classification, AST extraction, semantic analysis, network assembly, and Leiden community partitioning.

```mermaid
graph TD
    subgraph "CorpusSpace"
        FILES["SourceFilesAndDocs"]
    end

    subgraph "CorePipeline"
        DETECT["detect_py"]
        EXTRACT["extract_py"]
        LLM["llm_py"]
        BUILD["build_py"]
        CLUSTER["cluster_py"]
        EXPORT["export_py"]
    end

    subgraph "OutputArtifacts"
        GJ["graph_json"]
        GH["graph_html"]
        GR["GRAPH_REPORT_md"]
    end

    FILES --> DETECT
    DETECT --> EXTRACT
    DETECT --> LLM
    EXTRACT --> BUILD
    LLM --> BUILD
    BUILD --> CLUSTER
    CLUSTER --> EXPORT
    EXPORT --> GJ
    EXPORT --> GH
    EXPORT --> GR
```

Sources: [graphify/__main__.py:1-140](), [pyproject.toml:1-143]()

---

## Bridging Natural Language to Code Entity Space

`graphify` translates natural language prompts and file paths into structured code entities with explicit extraction confidence tiers. The following diagrams illustrate the mapping between execution concepts and core code symbols.

### Diagram 1: Skill Installation & Locking Mapping
```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
      NL_LOCK["UserSkillLockRequest"]
      NL_INSTALL["CliInstallCommand"]
  end

  subgraph "CodeEntitySpace"
      CE_LOCK["_skill_lock()"]
      CE_DISPATCH["dispatch_install_cli()"]
      CE_STAMP["_write_version_stamp()"]
  end

  NL_LOCK --> CE_LOCK
  NL_INSTALL --> CE_DISPATCH
  CE_LOCK --> CE_STAMP
```

Sources: [graphify/install.py:50-181](), [graphify/__main__.py:30-40]()

### Diagram 2: Query Resolution & Graph Scoring Mapping
```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
      NL_QUERY["SearchQueryTerm"]
      NL_PATH["ShortestPathRequest"]
  end

  subgraph "CodeEntitySpace"
      CE_TERMS["_query_terms()"]
      CE_SCORE["_score_query()"]
      CE_PATH["_query_path_weight()"]
  end

  NL_QUERY --> CE_TERMS
  CE_TERMS --> CE_SCORE
  NL_PATH --> CE_PATH
```

Sources: [tests/test_query_source_first.py:13-21](), [graphify/serve.py:10-25]()

---

## Interpreting Output Artifacts (`graphify-out/`)

Running an extraction produces the `graphify-out/` directory with persistent assets for agents and visualization:

| Artifact | Description |
| :--- | :--- |
| `graph.json` | Complete node-link graph representation containing schema versioning (`schema.version`), engine release metadata (`graphify_version`), nodes, edges, and hyperedges [README.md:66-74](). |
| `graph.html` | Interactive force-directed visualization (vis.js) with cluster coloring, node inspection, and search filters [README.md:67-67](). |
| `GRAPH_REPORT.md` | Executive summary detailing key concepts, god nodes, surprising connections, and suggested query paths [README.md:68-68](). |
| `.graphify_python` | Sidecar recording the absolute interpreter path used for corpus parsing [graphify/skill.md:98-98](). |
| `.graphify_root` | Trusted sidecar storing the resolved absolute scan root path used by downstream extraction steps and secure runbooks [CHANGELOG.md:7-7](). |

Sources: [README.md:63-75](), [CHANGELOG.md:5-10](), [graphify/skill.md:95-100]()

---

## CLI Fast-Path Execution Flow

```mermaid
graph TD
    CLI_START["UserOrAgentInvokesQuery"]
    CHECK_GRAPH["LocateGraphJson"]
    EXISTS{GraphExists}
    RUN_QUERY["RunQueryEngine"]
    RUN_PIPELINE["TriggerExtractionPipeline"]
    
    CLI_START --> CHECK_GRAPH
    CHECK_GRAPH --> EXISTS
    EXISTS -->|Yes| RUN_QUERY
    EXISTS -->|No| RUN_PIPELINE
```

Sources: [graphify/cli.py:18-70](), [tests/test_query_cli.py:29-57]()

---

# Page: Agent Skill Integration

# Agent Skill Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/skill-aider.md](graphify/skill-aider.md)
- [graphify/skill-amp.md](graphify/skill-amp.md)
- [graphify/skill-claw.md](graphify/skill-claw.md)
- [graphify/skill-codex.md](graphify/skill-codex.md)
- [graphify/skill-copilot.md](graphify/skill-copilot.md)
- [graphify/skill-droid.md](graphify/skill-droid.md)
- [graphify/skill-kilo.md](graphify/skill-kilo.md)
- [graphify/skill-kiro.md](graphify/skill-kiro.md)
- [graphify/skill-opencode.md](graphify/skill-opencode.md)
- [graphify/skill-pi.md](graphify/skill-pi.md)
- [graphify/skill-trae.md](graphify/skill-trae.md)
- [graphify/skill-vscode.md](graphify/skill-vscode.md)
- [graphify/skill-windows.md](graphify/skill-windows.md)
- [graphify/skill.md](graphify/skill.md)
- [graphify/skills/amp/references/update.md](graphify/skills/amp/references/update.md)
- [graphify/skills/claude/references/update.md](graphify/skills/claude/references/update.md)
- [graphify/skills/claw/references/update.md](graphify/skills/claw/references/update.md)
- [graphify/skills/codex/references/update.md](graphify/skills/codex/references/update.md)
- [graphify/skills/copilot/references/update.md](graphify/skills/copilot/references/update.md)
- [graphify/skills/droid/references/update.md](graphify/skills/droid/references/update.md)
- [graphify/skills/kilo/references/update.md](graphify/skills/kilo/references/update.md)
- [graphify/skills/kiro/references/update.md](graphify/skills/kiro/references/update.md)
- [graphify/skills/opencode/references/update.md](graphify/skills/opencode/references/update.md)
- [graphify/skills/pi/references/update.md](graphify/skills/pi/references/update.md)
- [graphify/skills/trae/references/update.md](graphify/skills/trae/references/update.md)
- [tests/test_hook_guard.py](tests/test_hook_guard.py)
- [tests/test_hook_guard_token_match.py](tests/test_hook_guard_token_match.py)
- [tests/test_hook_nudge_wording.py](tests/test_hook_nudge_wording.py)
- [tests/test_hook_out_of_project_paths.py](tests/test_hook_out_of_project_paths.py)
- [tests/test_hook_strict.py](tests/test_hook_strict.py)
- [tests/test_hook_strict_grep.py](tests/test_hook_strict_grep.py)

</details>



Graphify integrates deeply with various AI coding assistants—such as Claude Code, Cursor, Codex, Aider, and others—by providing standardized skill bundles expressed in Markdown runbooks (`SKILL.md` files), per-platform reference bundles, and persistent "always-on" hooks. This framework enables these agents to autonomously install, configure, and operate graphify tools on projects, seamlessly initiating extraction and answering complex graph queries. The integration also includes a specialized shell-agnostic PreToolUse guard (`hook-guard`) and a build-time tool (`skillgen`) that composes these skill files from reusable fragments, ensuring consistency and maintainability across platforms.

Sources: `[graphify/skill-windows.md:1-4]()`, `[tests/test_install_strings.py:1-10]()`

---

## Skill Architecture

The agent integration is layered across several Markdown-based artifacts and Python components that convey instructions, operational policies, and command workflows to the AI assistants. They define how agents find graphify, invoke it correctly, and handle large or sensitive corpora safely.

### Platform Skill Files

For different AI assistant platforms, graphify maintains tailored skill files named `skill-<platform>.md` (e.g., `skill-aider.md`, `skill-claude.md`, `skill-windows.md`). These skill files have the following characteristics:

- **Standardized Command Sequences:** Each skill file documents a canonical sequence of `/graphify` CLI commands that agents run to execute full extraction pipelines, clone GitHub repos, update incrementally, produce visualizations, or execute queries `[graphify/skill-windows.md:12-43]()`.
- **Ordered Steps (0–5):** To guarantee environment fidelity and correctness, these skill files instruct agents to strictly follow initialization steps, locate interpreters, run corpus detection, and utilize graph queries `[graphify/skill-windows.md:61-99]()`.
- **"Fast Path" Optimization:** Agents are instructed to first check if a built graph already exists at `graphify-out/graph.json`. If present and the user's request is a natural language question (not an explicit rebuild), agents skip extraction entirely and jump immediately to running `graphify query` `[graphify/skill-windows.md:53-54]()`.

Sources: `[graphify/skill-windows.md:12-99]()`

---

## Always-On Hooks & The `hook-guard` Mechanism

To guide assistant tool use dynamically, graphify exports always-on instruction blocks and runs a shell-agnostic PreToolUse/BeforeTool guard (`graphify hook-guard`), implemented via `_run_hook_guard()` in `graphify/__main__.py` and tested rigorously in `tests/test_hook_guard.py`:

- **Search & Read Nudges:** The hook guard inspects tool payloads (`tool_input` commands and file paths). If an agent attempts to run a raw search utility (e.g., `grep`, `ripgrep`, `rg`, `ag`) or read code files directly without querying the graph first, the guard intercepts the tool call and injects a nudge pointing to `graphify query` `[tests/test_hook_guard.py:52-137]()`.
- **Query-First Policy:** All install-time instruction strings (tested by `test_every_install_surface_recommends_graphify_query`) ensure agents prioritize graph queries over raw file crawling, minimizing token overhead `[tests/test_install_strings.py:50-63]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["UserCodebaseQuestion"]
        AgentPrompt["AgentInstructionContext"]
    end

    subgraph "CodeEntitySpace"
        HookGuard["_run_hook_guard"]
        SearchNudge["SearchNudgeMatcher"]
        ReadNudge["ReadNudgeMatcher"]
        QueryEngine["graphify.serve.query_graph"]
    end

    UserQuery --> AgentPrompt
    AgentPrompt --> HookGuard
    HookGuard -- "Matches grep/rg" --> SearchNudge
    HookGuard -- "Matches src/*.py" --> ReadNudge
    SearchNudge --> QueryEngine
    ReadNudge --> QueryEngine
```
Sources: `[graphify/skill-windows.md:12-99]()`, `[tests/test_hook_guard.py:1-68]()`, `[tests/test_install_strings.py:34-63]()`

---

## Installation and Platform Routing

The management of install surfaces and routing of these skill and hook instructions is governed centrally and verified by regression tests in `tests/test_install_strings.py`.

### Platform-Specific Instruction Mapping

Each AI platform or environment receives a dedicated instruction artifact to ensure best compatibility and behavior:

| Platform / Agent          | Instruction Artifact                | Purpose / File Reference                                            |
|--------------------------|-----------------------------------|-------------------------------------------------------------------|
| Claude Code              | `_CLAUDE_MD_SECTION` (CLAUDE.md)  | Full agent rules and usage pattern for Claude-based sessions       |
| GitHub Copilot / Generic | `_AGENTS_MD_SECTION` (AGENTS.md)  | Generic skill instructions apt for multiple assistants             |
| VS Code / Cursor         | `_VSCODE_INSTRUCTIONS_SECTION` + `_CURSOR_RULE` | VS Code extension guidance and injection rules                |
| Antigravity / Kiro       | `_ANTIGRAVITY_RULES`, `_KIRO_STEERING` | Rules and steering for these specialized platforms                |

This mapping ensures that each platform’s unique operational details (like CLI execution environment or always-on hook handling) are respected `[tests/test_install_strings.py:1-124]()`.

Sources: `[tests/test_install_strings.py:1-124]()`

---

## PreToolUse Hook & Interaction Lifecycle

Graphify defines a "PreToolUse" integration pattern by which agents perform graded environment and corpus discovery before invoking any graph-related operation.

### Step-by-Step Lifecycle

1. **Environment Discovery:** Agents find the installed Python interpreter that has graphify accessible (`Find-GraphifyPython` or Unix shebang/`uv` checks), persisting the path in `graphify-out/.graphify_python` `[graphify/skill-windows.md:72-104]()`.
2. **Corpus Detection:** Agents invoke corpus detection to analyze the target corpus and produce counts `[graphify/skill-aider.md:104-127]()`.
3. **Execution Routing:** Depending on whether `graphify-out/graph.json` exists, the agent either triggers the extraction pipeline or utilizes the fast-path query interface.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Agent as "AI Coding Assistant"
    participant Guard as "_run_hook_guard"
    participant FS as "graphify-out/graph.json"
    participant Tool as "query_graph"

    User->>Agent: "How does the auth flow work?"
    Agent->>Guard: PreToolUse/BeforeTool Check
    Guard-->>Agent: Nudge: Use graphify query
    Agent->>FS: Check if graph.json exists
    alt Graph Exists (Fast Path)
        Agent->>Tool: Invoke 'graphify query'
    else Graph Missing
        Agent->>Agent: Run Environment Discovery & Detect
        Agent->>Agent: Run Full Extraction Pipeline
        Agent->>Tool: Invoke 'graphify query'
    end
    Tool-->>Agent: Returns Subgraph Context
    Agent-->>User: Provides Architecture Explanation
```
Sources: `[graphify/skill-windows.md:53-108]()`, `[tests/test_hook_guard.py:1-46]()`

---

## Skill Generation Tool (`skillgen`)

The multiple skill files and hooks must be kept in sync and updated as the codebase evolves. To automate this, graphify offers a build-time tool named `skillgen`, located under `tools/skillgen/gen.py`, which renders platform-specific `SKILL.md` files and hook bundles from smaller modular fragments.

### Implementation Details

- Source fragments are organized into modular directories (e.g., core, always-on, shared snippets).
- `platforms.toml` declares which fragments compose each platform's final skill file.
- `skillgen` renders these compositions into the `graphify/skill-*.md` files and generates always-on files consumed at runtime.
- Regression tests verify consistency and coverage across all generated outputs `[tests/test_install_strings.py:34-47]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        FCore["CoreFragments"]
        FAlwaysOn["AlwaysOnFragments"]
        FShared["SharedFragments"]
    end

    subgraph "CodeEntitySpace"
        SkillGen["tools/skillgen/gen.py"]
        PlatformConfig["platforms.toml"]
        TestsStrings["tests/test_install_strings.py"]
    end

    subgraph "OutputArtifacts"
        SkillFiles["graphify/skill-*.md"]
        AlwaysOnHooks["graphify/always_on/*.md"]
    end

    FCore --> SkillGen
    FAlwaysOn --> SkillGen
    FShared --> SkillGen
    PlatformConfig --> SkillGen
    SkillGen --> SkillFiles
    SkillGen --> AlwaysOnHooks
    AlwaysOnHooks -- "Referenced in" --> TestsStrings
    SkillFiles -- "Used by" --> Agent
```
Sources: `[tests/test_install_strings.py:34-47]()`, `[graphify/skill-windows.md:1-4]()`

---

## Key Skill Components at a Glance

| Component               | Role / Description                                                                                 | Code Reference                          |
|-------------------------|--------------------------------------------------------------------------------------------------|---------------------------------------|
| `Find-GraphifyPython`   | PowerShell function (Windows) to locate the correct Python interpreter running graphify.          | `[graphify/skill-windows.md:72-104]()`  |
| Fast Path Check         | Instruction to skip re-extraction if `graphify-out/graph.json` exists for codebase queries.       | `[graphify/skill-windows.md:53-54]()`   |
| `_CLAUDE_MD_SECTION`    | Persistent always-on instruction block for Claude Code assistants steering query behavior.         | `[tests/test_install_strings.py:18]()`  |
| Corpus Detection        | Routine used to scan the corpus and enforce file/word count bounds before extraction.            | `[graphify/skill-aider.md:104-106]()`   |
| `_run_hook_guard`       | Subcommand implementation handling PreToolUse/BeforeTool search and read interceptions.             | `[tests/test_hook_guard.py:40-46]()`    |
| PreToolUse Guard        | Defined agent contract to run environment discovery and corpus detection before tool use.         | `[tests/test_hook_guard.py:1-46]()`     |

Sources: `[graphify/skill-windows.md:72-104]()`, `[tests/test_install_strings.py:18-47]`, `[tests/test_hook_guard.py:40-46]()`

---

# Page: Core Extraction Pipeline

# Core Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/build.py](graphify/build.py)
- [graphify/cli.py](graphify/cli.py)
- [graphify/extract.py](graphify/extract.py)
- [graphify/extractors/engine.py](graphify/extractors/engine.py)
- [graphify/serve.py](graphify/serve.py)
- [graphify/validate.py](graphify/validate.py)
- [tests/bench_query_scoring.py](tests/bench_query_scoring.py)
- [tests/test_build.py](tests/test_build.py)
- [tests/test_build_merge_hyperedges_and_prune.py](tests/test_build_merge_hyperedges_and_prune.py)
- [tests/test_explain_cli.py](tests/test_explain_cli.py)
- [tests/test_explain_same_file_tie.py](tests/test_explain_same_file_tie.py)
- [tests/test_extract.py](tests/test_extract.py)
- [tests/test_languages.py](tests/test_languages.py)
- [tests/test_lookup_exit_codes.py](tests/test_lookup_exit_codes.py)
- [tests/test_path_cli.py](tests/test_path_cli.py)
- [tests/test_serve.py](tests/test_serve.py)
- [tests/test_validate.py](tests/test_validate.py)

</details>



The **Core Extraction Pipeline** orchestrates the transformation of heterogeneous source files, codebases, documents, and assets into a unified, queryable knowledge graph. This parent page provides a high-level overview of the multi-stage pipeline sequence (`detect` → `extract` → `build` → `cluster` → `analyze` → `report` → `export`). For deep technical details, refer to the respective child pages linked below.

Sources: [graphify/extract.py:1-30](), [graphify/build.py:1-23]()

## Pipeline Flow Overview

The pipeline executes sequentially, passing structured JSON fragments and `networkx` graph objects between modules.

### Pipeline Flow Diagram
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        FileSystem["FileSystem_or_URLs"]
        FileSystem --> DetectMod["detect.py:detect"]
    end

    subgraph "CodeEntitySpace"
        DetectMod -- "Discovered_Files_List" --> ExtractMod["extract.py:extract"]
        ExtractMod -- "Fragments_of_Nodes_and_Edges" --> BuildMod["build.py:build_from_json"]
        BuildMod -- "Assembled_MultiDiGraph" --> ClusterMod["cluster.py:cluster"]
    end

    subgraph "OutputSpace"
        ClusterMod -- "Enriched_Knowledge_Graph" --> ReportMod["report.py:generate"]
        ReportMod --> Artifacts["graph.json_or_graph.html"]
    end

    style FileSystem stroke-dasharray: 5 5
    style Artifacts stroke-dasharray: 5 5
```
Sources: [graphify/extract.py:1-30](), [graphify/build.py:1-50]()

---

## 2.1 File Detection & Classification

The pipeline initiates by discovering and categorizing repository files, filtering sensitive credentials via `graphify/security.py:redact_secrets()`, and managing incremental tracking caches via `manifest.json`.

For a comprehensive breakdown of `.graphifyignore` handling, office conversion, and Google Workspace ingestion, see [File Detection & Classification](#2.1).

Sources: [graphify/extract.py:20-22](), [graphify/security.py:1-18]()

---

## 2.2 Structural AST Extraction

Source files are parsed deterministically by `graphify/extract.py` using [tree-sitter](https://tree-sitter.github.io/tree-sitter/) across 36+ programming languages [tests/test_languages.py:1-13](). It extracts precise AST nodes (`LanguageConfig`, `_DISPATCH`) and relational edges like `contains`, `method`, `inherits`, `imports`, and `calls` [tests/test_extract.py:10-74]().

For detailed language coverage and cross-file resolution workflows, see [Structural AST Extraction](#2.2).

Sources: [graphify/extract.py:1-170](), [tests/test_languages.py:1-13](), [tests/test_extract.py:10-74]()

### 2.2.1 Language-Specific Extraction Details

Per-language extractors handle specialized syntax across the `graphify/extractors/` package, verified by test suites under `tests/fixtures/`. 

For details on individual language schemas, see [Language-Specific Extraction Details](#2.2.1).

Sources: [tests/test_languages.py:1-194]()

### 2.2.2 Symbol Resolution & Dispatch Inference

Handles cross-file symbol resolution, interface/protocol dispatch inference (such as Go interface dispatch and C# interface resolution), and phantom edge prevention [graphify/extract.py:23-34]().

For details, see [Symbol Resolution & Dispatch Inference](#2.2.2).

Sources: [graphify/extract.py:23-34](), [graphify/extractors/resolution.py:1-170]()

---

## 2.3 Semantic LLM Extraction

Non-code assets, Markdown notes, research papers, and media transcripts are parsed using `graphify/llm.py`. This stage invokes multi-backend LLM adapters with adaptive bisection and retry logic to extract conceptual knowledge graph fragments.

For details on prompt injection defenses, vision models, and community labeling, see [Semantic LLM Extraction](#2.3).

Sources: [graphify/extract.py:1-30]()

---

## 2.4 Graph Assembly & Validation

`graphify/build.py` aggregates structural and semantic fragments into a unified `networkx` graph. It executes node and edge deduplication [tests/test_build.py:11-36](), ghost merging, ID normalization [graphify/build.py:33-36](), and shrink-guard safety checks (`_lost_saved_semantic_nodes`) [graphify/build.py:69-94](). Schema correctness is enforced via `graphify/validate.py` [graphify/build.py:36]().

For details on incremental `build_merge` and hyperedge preservation, see [Graph Assembly & Validation](#2.4).

Sources: [graphify/build.py:1-150](), [tests/test_build.py:1-50](), [graphify/validate.py:1-25]()

---

## 2.5 Community Detection & Graph Analysis

Once assembled, `cluster.py` applies Leiden and Louvain partitioning algorithms to identify functional clusters [tests/test_build.py:62-84](). Subsequent analysis in `analyze.py` identifies high-connectivity "God Nodes" and surprising cross-domain connections.

For details, see [Community Detection & Graph Analysis](#2.5).

Sources: [tests/test_build.py:62-84](), [graphify/serve.py:114-121]()

---

## System Entity Mapping Diagram

The following diagram bridges the natural language ingestion space to concrete codebase implementation entities across the pipeline stages:

### Pipeline Entity Mapping Diagram
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawCorpus["Raw_Files_and_Corpus"]
    end

    subgraph "PipelineStages"
        PipelineDetect["File_Detection"]
        PipelineExtract["Structural_Extraction"]
        PipelineLLM["Semantic_LLM_Extraction"]
        PipelineBuild["Graph_Assembly"]
        PipelineCluster["Community_Detection"]
        PipelineExport["Reporting_and_Export"]
    end

    subgraph "CodeImplementation"
        DetectFunc["detect.py:detect"]
        ExtractFunc["extract.py:extract"]
        LLMFunc["llm.py:dispatch"]
        BuildFunc["build.py:build_from_json"]
        ClusterFunc["cluster.py:cluster"]
        AnalyzeFunc["analyze.py:god_nodes"]
        ReportFunc["report.py:generate"]
    end

    RawCorpus --> PipelineDetect
    PipelineDetect --> DetectFunc
    PipelineExtract --> ExtractFunc
    PipelineLLM --> LLMFunc
    PipelineBuild --> BuildFunc
    PipelineCluster --> ClusterFunc
    PipelineCluster --> AnalyzeFunc
    PipelineExport --> ReportFunc
```
Sources: [graphify/extract.py:1-30](), [graphify/build.py:1-50]()

---

## Extraction Confidence Schema

Graphify tags all edges with confidence tiers to preserve auditability:

| Tag          | Description                                                                                 | Code Source                          |
|--------------|---------------------------------------------------------------------------------------------|------------------------------------|
| `EXTRACTED`  | Directly parsed from source AST or explicit document content.                               | `extract.py`, AST extractors [tests/test_extract.py:67-74]() |
| `INFERRED`   | Added via cross-file type resolution or heuristic graph inference.                          | `build.py`, resolution modules [tests/test_build.py:108-112]() |
| `AMBIGUOUS`  | Potential or overlapping relationships flagged for reviewer attention.                      | Advanced resolution logic [tests/test_build.py:113-117]() |

Sources: [graphify/extract.py:1-163](), [graphify/build.py:36-117](), [tests/test_extract.py:67-74](), [tests/test_build.py:108-117]()

---

# Page: File Detection & Classification

# File Detection & Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/detect.py](graphify/detect.py)
- [graphify/extractors/yaml_config.py](graphify/extractors/yaml_config.py)
- [graphify/file_slice.py](graphify/file_slice.py)
- [graphify/google_workspace.py](graphify/google_workspace.py)
- [graphify/watch.py](graphify/watch.py)
- [tests/test_5072_splittable_under_cap_retry.py](tests/test_5072_splittable_under_cap_retry.py)
- [tests/test_detect.py](tests/test_detect.py)
- [tests/test_detect_jinja.py](tests/test_detect_jinja.py)
- [tests/test_file_slice.py](tests/test_file_slice.py)
- [tests/test_google_workspace.py](tests/test_google_workspace.py)
- [tests/test_language_override_lifecycle.py](tests/test_language_override_lifecycle.py)
- [tests/test_oversized_document_slicing.py](tests/test_oversized_document_slicing.py)
- [tests/test_pdf_slicing.py](tests/test_pdf_slicing.py)
- [tests/test_slice_checkpoint_completeness.py](tests/test_slice_checkpoint_completeness.py)
- [tests/test_watch.py](tests/test_watch.py)
- [tests/test_watch_pruned.py](tests/test_watch_pruned.py)
- [tests/test_yaml_extraction.py](tests/test_yaml_extraction.py)

</details>



The detection stage is the entry point of the Graphify pipeline, implemented primarily in `graphify/detect.py`, with specialized ingestion modules for package manifests (`graphify/manifest_ingest.py`), intra-file slicing (`graphify/file_slice.py`), and structural configuration parsing (`graphify/extractors/yaml_config.py`). It performs comprehensive file discovery, security/secret filtering, file type classification, zip-bomb safety checks, package manifest parsing, document slicing, and conversion of binary/pointer formats. Furthermore, it manages the `manifest.json` lifecycle to support efficient incremental updates and corpus health checks.

Sources: [graphify/detect.py:1-142](), [graphify/manifest_ingest.py:1-45](), [graphify/file_slice.py:1-45](), [graphify/extractors/yaml_config.py:1-30]()

---

## File Discovery & Type Classification

Graphify recursively traverses the target directory, excluding noise directories and applying classification rules based on filename extensions and content heuristics. The resulting classification determines which downstream extraction subsystem processes each file:

- **CODE**: Parsed locally via tree-sitter or structural config extractors (such as `extract_yaml` in `graphify/extractors/yaml_config.py`) for abstract syntax tree (AST) and key-value extraction.
- **DOCUMENT**: Passed to LLM semantic extraction or sliced via boundary-aware text slicing in `graphify/file_slice.py`.
- **PAPER**: PDF files and Markdown files displaying academic/research signals, routed to LLM semantic extraction.
- **IMAGE**: Image files processed via LLM vision capabilities.
- **VIDEO**: Audio/video files transcribed locally using `faster-whisper`.

### Classification Extensions and Categories

File classification relies on predefined extension sets defined in `graphify/detect.py`:

- `CODE_EXTENSIONS`: Contains over 36 language extensions including `.py`, `.ts`, `.go`, `.rs`, `.java`, `.cpp`, `.psm1`, `.psd1`, `.vh`, plus structural config formats like `.json`, `.yaml`, `.yml` [graphify/detect.py:48]()
- `DOC_EXTENSIONS`: Includes `.md`, `.mdx`, `.qmd`, `.skill`, `.txt`, `.rst`, `.html`, `.j2`, `.jinja`, `.jinja2` [graphify/detect.py:49]()
- `PAPER_EXTENSIONS`: Restricted to `.pdf` (with heuristic upgrades for Markdown) [graphify/detect.py:50]()
- `IMAGE_EXTENSIONS`: Includes `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.svg` [graphify/detect.py:51]()
- `OFFICE_EXTENSIONS`: Includes `.docx`, `.xlsx` [graphify/detect.py:52]()
- `VIDEO_EXTENSIONS`: Includes `.mp4`, `.mov`, `.webm`, `.mkv`, `.avi`, `.mp3`, `.wav`, `.m4a`, `.ogg` [graphify/detect.py:53-54]()

### Classification Implementation

The core coordination function is `classify_file(path: Path) -> FileType | None`, which determines the `FileType` enum value (`CODE`, `DOCUMENT`, `PAPER`, `IMAGE`, `VIDEO`) [graphify/detect.py:29-35](). Special heuristics apply:
- PDFs located inside asset catalogs (e.g., Xcode `.xcassets` folders) are filtered out as vector icons rather than research papers [tests/test_detect.py:91-99]().
- Markdown documents containing sufficient academic markers (such as citation patterns, "Abstract", or "ArXiv") are upgraded to `FileType.PAPER` via `_looks_like_paper` [tests/test_detect.py:155-164]().

Diagram: Classification Flow and Routing

```mermaid
graph TD
    classDef default stroke:#000,fill:#none,color:#000;
    A["classify_file(path)"] --> B{"Extension Match?"}
    B -- "CODE_EXTENSIONS" --> C["FileType.CODE"]
    B -- "DOC_EXTENSIONS" --> D["FileType.DOCUMENT"]
    B -- "PAPER_EXTENSIONS" --> E["FileType.PAPER"]
    B -- "Markdown" --> F["_looks_like_paper(path)?"]
    F -- "Yes" --> E
    F -- "No" --> D
    B -- "IMAGE_EXTENSIONS" --> G["FileType.IMAGE"]
    B -- "VIDEO_EXTENSIONS" --> H["FileType.VIDEO"]
    B -- "OFFICE_EXTENSIONS" --> I["convert_office_file(path)"]
    I --> D
```

Sources: [graphify/detect.py:29-54](), [tests/test_detect.py:91-164]()

---

## Security & Secret Filtering

To prevent sensitive credentials or secret material from being indexed or transmitted to LLM backends, Graphify enforces security filters across directory hierarchies and filenames in `graphify/detect.py`.

- **Credential Store Directories**: Paths residing under dedicated credential directories such as `.ssh`, `.gnupg`, `.aws`, or `.gcloud` in `_CREDENTIAL_STORE_DIRS` are ignored outright because they exclusively contain sensitive keys or config material [graphify/detect.py:127-129]().
- **Ambiguous Sensitive Directories**: Directories named `secrets`, `.secrets`, or `credentials` in `_AMBIGUOUS_SENSITIVE_DIRS` are treated as sensitive unless they contain genuine programming source files [graphify/detect.py:135-137]().
- **Sensitive Patterns**: Regular expressions in `_SENSITIVE_PATTERNS` match environment files (`.env`, `.envrc`), private keys, keyrings, and token-holding dotfiles [graphify/detect.py:139-142]().

The helper function `_is_sensitive(path: Path) -> bool` evaluates these rules during recursive traversal.

Sources: [graphify/detect.py:123-142]()

---

## Resource Safety: Office & Zip Bomb Protections

Office files (`.docx`, `.xlsx`) are zip-based XML archives that present potential zip-bomb vulnerabilities. Graphify applies strict pre-filters and streamed validation before passing any office archive to parsers in `graphify/detect.py`:

- **Size Caps**: Files exceeding `_OFFICE_MAX_RAW_BYTES` (50 MiB) on disk are immediately rejected via `_file_within_size_cap` [graphify/detect.py:72-80]().
- **Decompression Ceiling**: Declared uncompressed sizes exceeding `_OFFICE_MAX_DECOMPRESSED_BYTES` (512 MiB) or compression ratios exceeding `_OFFICE_MAX_COMPRESSION_RATIO` (200:1) are blocked [graphify/detect.py:73-107]().
- **Streamed Validation**: `_zip_within_caps(path: Path)` opens the archive via `zipfile.ZipFile` and reads members in chunks up to a cumulative hard limit to ensure malicious archives cannot bypass central-directory metadata declarations [graphify/detect.py:85-120]().

Sources: [graphify/detect.py:67-120]()

---

## Package Manifest & Structural Ingestion

Package manifests (`apm.yml`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `pom.xml`) declare packages and dependencies. To prevent duplicate nodes caused by fragmented file-anchored IDs, `graphify/manifest_ingest.py` parses these manifests deterministically into a single canonical package node keyed by name via `make_id("pkg", name)` plus `depends_on` edges [graphify/manifest_ingest.py:1-24]().

- **Routing**: Recognized package manifests are classified as `FileType.CODE` and routed to deterministic AST ingestion rather than the LLM document path [tests/test_manifest_ingest.py:22-29]().
- **Ecosystem Parsers**: Parsers handle APM (YAML/fallback), Python (`pyproject.toml` via `tomllib`/`tomli`), Cargo (`Cargo.toml`), Go (`go.mod`), and Maven (`pom.xml`) [graphify/manifest_ingest.py:88-180]().

Sources: [graphify/manifest_ingest.py:1-140](), [tests/test_manifest_ingest.py:20-100]()

---

## Oversized Document Slicing

Oversized text documents and papers exceeding `_FILE_CHAR_CAP` (20,000 characters) are split into contiguous `FileSlice` units by `graphify/file_slice.py` at heading (`\n#`), paragraph (`\n\n`), or line (`\n`) boundaries using `slice_boundaries` and `_best_cut` [graphify/file_slice.py:1-118]().

- **Splittable Text Suffixes**: Covers Markdown, plain text, reStructuredText, HTML, Quarto (`.qmd`), agent skills (`.skill`), and Jinja templates (`.j2`, `.jinja`, `.jinja2`) defined in `_SPLITTABLE_TEXT_SUFFIXES` [graphify/file_slice.py:40-48]().
- **Converted Text Suffixes**: PDFs are extracted via `extract_pdf_text` and cached memoized in `_CONVERTED_TEXT_CACHE` on `(path, size, mtime_ns)` before slicing, ensuring character offsets match the exact string shown to the LLM via `unit_source_text` [graphify/file_slice.py:50-100]().
- **Node Cohesion**: Every slice reports the parent file path as its source, ensuring nodes merge by `source_file` cleanly during assembly [graphify/file_slice.py:9-15]().

Sources: [graphify/file_slice.py:1-155](), [tests/test_pdf_slicing.py:25-115]()

---

## Incremental Updates & Manifest Tracking

Graphify tracks corpus state via `manifest.json` stored in `graphify-out/` [graphify/detect.py:37](). The manifest records paths, modification timestamps, and content hashes.

- **Incremental Detection**: `detect_incremental()` compares current file stats and content hashes against stored manifest entries to isolate modified, new, or deleted files [tests/test_detect.py:56-72]().
- **Timestamp Granularity**: Accommodates coarse filesystem timestamp behaviors using thresholds like `_MTIME_COARSE_S` (2.0s) and `_MTIME_SUBSECOND_S` (0.05s) to avoid false-positive changes [graphify/detect.py:39-46]().
- **Corpus Health Warnings**: Calculates total word counts and file counts, warning users via `CORPUS_WARN_THRESHOLD` (<50k words) or `CORPUS_UPPER_THRESHOLD` (>500k words) regarding token costs or graph utility [graphify/detect.py:56-65]().

Sources: [graphify/detect.py:37-65](), [tests/test_detect.py:56-72]()

---

## Office & Google Workspace File Conversion

Non-plaintext office documents and cloud pointers are normalized into Markdown sidecars prior to extraction.

### Office Document Conversion
- `.docx` and `.xlsx` files are converted into Markdown sidecars under `graphify-out/converted/`.
- Conversion is incremental: sidecars are regenerated only if the source file mtime is newer than the existing sidecar [tests/test_office_incremental.py:33-51]().

### Google Workspace Shortcuts
- Cloud pointers (`.gdoc`, `.gsheet`, `.gslides`) are JSON files referencing Google Drive resources [graphify/google_workspace.py:1-7]().
- When enabled via `GRAPHIFY_GOOGLE_WORKSPACE=1` (`google_workspace_enabled()`), Graphify invokes the `gws` CLI via `_run_gws_export()` to export files into Markdown sidecars containing YAML frontmatter metadata (file ID, source URL, account hash) [graphify/google_workspace.py:25-161]().

Sources: [graphify/google_workspace.py:20-180](), [tests/test_google_workspace.py:7-54]()

---

## Bridging Natural Language and Code Entities

The following diagrams connect high-level requirements to specific code symbols in the detection and classification implementation.

### Diagram 1: Natural Language Concepts to Detection Code Entities

```mermaid
graph TD
    classDef default stroke:#000,fill:#none,color:#000;
    A["FileDiscovery"] -->|"directory traversal"| B["detect()"]
    B -->|"ignore rules"| C["_is_ignored()"]
    B -->|"secret security check"| D["_is_sensitive()"]
    B -->|"type classification"| E["classify_file()"]
    E -->|"returns enum"| F["FileType"]
    E -->|"office security limit"| G["_zip_within_caps()"]
    E -->|"google cloud pointers"| H["convert_google_workspace_file()"]
```

Sources: [graphify/detect.py:28-142](), [graphify/google_workspace.py:25-161]()

### Diagram 2: Incremental Tracking and Conversion Flow

```mermaid
graph TD
    classDef default stroke:#000,fill:#none,color:#000;
    A["IncrementalRebuild"] -->|"load manifest state"| B["detect_incremental()"]
    B -->|"check timestamp & hash"| C["_stat_and_hash()"]
    C -->|"unchanged"| D["SkipExtraction"]
    C -->|"modified source"| E["convert_office_file()"]
    E --> F["MarkdownSidecar"]
    F --> G["LLMSemanticExtraction"]
```

Sources: [graphify/detect.py:37-65](), [tests/test_office_incremental.py:33-51]()

---

# Page: Structural AST Extraction

# Structural AST Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/extract.py](graphify/extract.py)
- [graphify/extractors/MIGRATION.md](graphify/extractors/MIGRATION.md)
- [graphify/extractors/__init__.py](graphify/extractors/__init__.py)
- [graphify/extractors/base.py](graphify/extractors/base.py)
- [graphify/extractors/engine.py](graphify/extractors/engine.py)
- [graphify/extractors/erlang.py](graphify/extractors/erlang.py)
- [graphify/extractors/json_config.py](graphify/extractors/json_config.py)
- [graphify/extractors/verilog.py](graphify/extractors/verilog.py)
- [graphify/ids.py](graphify/ids.py)
- [graphify/mcp_ingest.py](graphify/mcp_ingest.py)
- [tests/fixtures/new_languages/sample.erl](tests/fixtures/new_languages/sample.erl)
- [tests/fixtures/sample.mcp.json](tests/fixtures/sample.mcp.json)
- [tests/test_case_only_decl_ids_4904.py](tests/test_case_only_decl_ids_4904.py)
- [tests/test_cpp_nested_and_cli.py](tests/test_cpp_nested_and_cli.py)
- [tests/test_cpp_type_alias.py](tests/test_cpp_type_alias.py)
- [tests/test_erlang_extractor.py](tests/test_erlang_extractor.py)
- [tests/test_extract.py](tests/test_extract.py)
- [tests/test_extraction_spec_ids.py](tests/test_extraction_spec_ids.py)
- [tests/test_go_builtin_call_targets.py](tests/test_go_builtin_call_targets.py)
- [tests/test_id_normalization_contract.py](tests/test_id_normalization_contract.py)
- [tests/test_json_schema_config.py](tests/test_json_schema_config.py)
- [tests/test_languages.py](tests/test_languages.py)
- [tests/test_mcp_ingest.py](tests/test_mcp_ingest.py)
- [tests/test_module_level_underscore_decl_ids.py](tests/test_module_level_underscore_decl_ids.py)
- [tests/test_read_path_imports.py](tests/test_read_path_imports.py)
- [tests/test_scan_root_contextvar.py](tests/test_scan_root_contextvar.py)

</details>



Structural AST Extraction is the foundational phase of Graphify’s code analysis pipeline, transforming raw source code from 36+ languages into a unified graph structure representing code entities (`nodes`) and their relationships (`edges`) [graphify/extract.py:1-2](). It leverages **tree-sitter** parsers to produce deterministic and language-aware Abstract Syntax Trees (ASTs), which are processed to identify classes, functions, imports, calls, inheritance, and other structural elements.

The core coordination is implemented in `graphify/extract.py`, which manages language dispatch, cross-file symbol resolution, and integration with modular extractors under `graphify/extractors/` [graphify/extract.py:31-40]().

---

## Core Extraction Engine

At the heart of structural extraction is the `extract()` function in `graphify/extract.py` [graphify/extract.py:1-2](). It accepts file lists and consults the `_DISPATCH` mapping and `LanguageConfig` structures to select appropriate language-specific extraction functions [tests/test_extract.py:10-11]().

Key features of the core engine include:
- **Language Dispatch**: Mapping file extensions (e.g., `.py`, `.ts`, `.cpp`) to extractor functions like `extract_python`, `extract_js`, and `extract_cpp` [tests/test_extract.py:10-11]().
- **Safe Extraction Wrappers**: Isolating parse failures or unexpected exceptions per file.
- **Content-Addressable Caching**: Utilizing `load_cached` and `save_cached` to skip unchanged files [graphify/extract.py:17-22]().
- **Manifest & Config Ingestion**: Parsing metadata files like `package.json` and `tsconfig.json` via `extract_package_manifest` and `extract_mcp_config` [graphify/extract.py:18-22]().

Pipeline Dispatch Diagram:
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        File["SourceFile: sample.py"]
        Config["Config: tsconfig.json"]
    end

    subgraph "CodeEntitySpace"
        Dispatch["_DISPATCH Table"]
        ExtPy["extract_python()"]
        ExtJS["extract_js()"]
        ResPy["_collect_python_symbol_resolution_facts()"]
        ResJS["_resolve_js_import_path()"]
        NodesEdges["Nodes & Edges JSON"]
    end

    File --> Dispatch
    Config --> Dispatch
    Dispatch -- ".py" --> ExtPy
    Dispatch -- ".ts/.js" --> ExtJS
    ExtPy --> ResPy
    ExtJS --> ResJS
    ResPy --> NodesEdges
    ResJS --> NodesEdges
```
Sources: [graphify/extract.py:1-40](), [tests/test_extract.py:10-11]()

---

## Node and ID Specification

Graphify employs a robust ID generation and disambiguation scheme to represent code entities uniquely across files and languages [graphify/ids.py:1-41]():
- **File Nodes**: Root nodes derived from normalized path stems [tests/test_extract.py:83-107]().
- **Symbol Nodes**: Identifiers generated via `_make_id()` combining namespaces or scopes [graphify/ids.py:86-93]().
- **Disambiguation**: `_disambiguate_colliding_node_ids` handles same-named symbols across different directories by appending source file paths [graphify/extractors/resolution.py:102-102](), [tests/test_extract.py:83-117]().
- **Built-in Globals Filtering**: `_LANGUAGE_BUILTIN_GLOBALS` filters standard library types and language built-ins (`String`, `int`, `list`) to prevent the creation of spurious god-nodes [graphify/extractors/base.py:61-100]().

Entity Mapping Diagram:
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SourceClass["class DataProcessor"]
        SourceMethod["def process(items):"]
        SourceImport["import { queue } from './server/queue'"]
    end

    subgraph "CodeEntitySpace"
        NodeClass["NodeID: pkg_models_dataprocessor<br/>Label: DataProcessor"]
        NodeMethod["NodeID: pkg_models_dataprocessor_process<br/>Label: process()"]
        NodeImport["NodeID: server_queue_index<br/>Relation: imports_from"]
    end

    SourceClass --> NodeClass
    SourceMethod --> NodeMethod
    SourceImport --> NodeImport
    NodeClass -- "method" --> NodeMethod
    NodeImport -- "contains" --> NodeClass
```
Sources: [graphify/extractors/base.py:61-100](), [tests/test_extract.py:31-42](), [graphify/extractors/engine.py:28-30]()

---

## Cross-File Symbol Resolution & Dispatch

Structural extraction resolves references across file boundaries and handles complex dispatch semantics:
- **JavaScript/TypeScript**: ESM module resolution, directory `index.ts` fallbacks, and `.tsconfig.json` path aliases [graphify/extractors/resolution.py:35-144](), [tests/test_js_import_resolution.py:92-114]().
- **C++ Header Merging**: Combining `.cpp` implementation files with `.h` headers via `_merge_decl_def_classes` [graphify/extractors/resolution.py:122-122]().
- **Dispatch Inference**: Resolving interface and protocol conformance in C#, Go, and Swift [graphify/extract.py:29-31]().

For detailed mechanics on symbol resolution, cycle handling, and confidence tiers, see [Symbol Resolution & Dispatch Inference](#2.2.2).

Sources: [graphify/extract.py:23-35](), [graphify/extractors/resolution.py:1-170]()

---

## Extractor Plugin Architecture

Graphify modularizes extraction logic under the `graphify/extractors/` package:
- **Modular Extractors**: Individual modules handle language-specific tree-sitter grammars (e.g., `extract_go`, `extract_php`, `extract_sql`) [graphify/extract.py:55-95]().
- **Shared Base Utilities**: Constants and helper functions (`_make_id`, `_read_text`, `_LANGUAGE_BUILTIN_GLOBALS`) are hosted in `extractors/base.py` [graphify/extractors/base.py:1-100]().
- **Config & Template Support**: Specialized extractors exist for configuration files (`extract_json`, `extract_yaml`) and template languages (`extract_blade`, `extract_razor`) [graphify/extract.py:57-82]().

For per-language extraction nuances and fixture coverage, see [Language-Specific Extraction Details](#2.2.1).

Sources: [graphify/extract.py:36-98](), [graphify/extractors/__init__.py:1-76]()

---

### References and Sources

- `graphify/extract.py:1-170`
- `graphify/extractors/engine.py:1-164`
- `graphify/extractors/resolution.py:1-160`
- `graphify/extractors/base.py:1-124`
- `tests/test_extract.py:1-122`
- `tests/test_languages.py:1-134`

For detailed language-specific extraction nuances, see the child page: **[Language-Specific Extraction Details](#2.2.1)**. For symbol resolution and dispatch mechanics, see **[Symbol Resolution & Dispatch Inference](#2.2.2)**.

---

# Page: Language-Specific Extraction Details

# Language-Specific Extraction Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/extractors/apex.py](graphify/extractors/apex.py)
- [graphify/extractors/bash.py](graphify/extractors/bash.py)
- [graphify/extractors/blade.py](graphify/extractors/blade.py)
- [graphify/extractors/cobol.py](graphify/extractors/cobol.py)
- [graphify/extractors/csharp.py](graphify/extractors/csharp.py)
- [graphify/extractors/dart.py](graphify/extractors/dart.py)
- [graphify/extractors/dm.py](graphify/extractors/dm.py)
- [graphify/extractors/elixir.py](graphify/extractors/elixir.py)
- [graphify/extractors/fortran.py](graphify/extractors/fortran.py)
- [graphify/extractors/go.py](graphify/extractors/go.py)
- [graphify/extractors/julia.py](graphify/extractors/julia.py)
- [graphify/extractors/markdown.py](graphify/extractors/markdown.py)
- [graphify/extractors/objc.py](graphify/extractors/objc.py)
- [graphify/extractors/ocaml.py](graphify/extractors/ocaml.py)
- [graphify/extractors/pascal.py](graphify/extractors/pascal.py)
- [graphify/extractors/pascal_forms.py](graphify/extractors/pascal_forms.py)
- [graphify/extractors/powershell.py](graphify/extractors/powershell.py)
- [graphify/extractors/r.py](graphify/extractors/r.py)
- [graphify/extractors/razor.py](graphify/extractors/razor.py)
- [graphify/extractors/rust.py](graphify/extractors/rust.py)
- [graphify/extractors/sln.py](graphify/extractors/sln.py)
- [graphify/extractors/solidity.py](graphify/extractors/solidity.py)
- [graphify/extractors/sql.py](graphify/extractors/sql.py)
- [graphify/extractors/vbnet.py](graphify/extractors/vbnet.py)
- [graphify/extractors/zig.py](graphify/extractors/zig.py)
- [graphify/go_dispatch.py](graphify/go_dispatch.py)
- [graphify/markdown_resolution.py](graphify/markdown_resolution.py)
- [graphify/symbol_resolution.py](graphify/symbol_resolution.py)
- [tests/fixtures/new_languages/sample.cob](tests/fixtures/new_languages/sample.cob)
- [tests/fixtures/new_languages/sample.r](tests/fixtures/new_languages/sample.r)
- [tests/fixtures/new_languages/sample.vb](tests/fixtures/new_languages/sample.vb)
- [tests/fixtures/sample.ex](tests/fixtures/sample.ex)
- [tests/fixtures/sample.sv](tests/fixtures/sample.sv)
- [tests/fixtures/sample_inherited.dfm](tests/fixtures/sample_inherited.dfm)
- [tests/fixtures/sample_inherited.lfm](tests/fixtures/sample_inherited.lfm)
- [tests/fixtures/sample_transaction.sql](tests/fixtures/sample_transaction.sql)
- [tests/test_blade_extractor.py](tests/test_blade_extractor.py)
- [tests/test_c_include_resolution.py](tests/test_c_include_resolution.py)
- [tests/test_cobol_extractor.py](tests/test_cobol_extractor.py)
- [tests/test_confidence.py](tests/test_confidence.py)
- [tests/test_cpp_preprocess.py](tests/test_cpp_preprocess.py)
- [tests/test_csharp_enum_members.py](tests/test_csharp_enum_members.py)
- [tests/test_csharp_extension_keyword_types.py](tests/test_csharp_extension_keyword_types.py)
- [tests/test_csharp_member_nodes.py](tests/test_csharp_member_nodes.py)
- [tests/test_csharp_overloads.py](tests/test_csharp_overloads.py)
- [tests/test_csharp_partial_classes.py](tests/test_csharp_partial_classes.py)
- [tests/test_csharp_type_resolution.py](tests/test_csharp_type_resolution.py)
- [tests/test_dart.py](tests/test_dart.py)
- [tests/test_dart_typedef.py](tests/test_dart_typedef.py)
- [tests/test_dart_underscore_ids.py](tests/test_dart_underscore_ids.py)
- [tests/test_dotnet.py](tests/test_dotnet.py)
- [tests/test_elixir_defdelegate.py](tests/test_elixir_defdelegate.py)
- [tests/test_elixir_keyword_def_calls.py](tests/test_elixir_keyword_def_calls.py)
- [tests/test_elixir_qualified_calls.py](tests/test_elixir_qualified_calls.py)
- [tests/test_elixir_unqualified_call_scope.py](tests/test_elixir_unqualified_call_scope.py)
- [tests/test_extractor_scan_root_context.py](tests/test_extractor_scan_root_context.py)
- [tests/test_file_id_collision_4854.py](tests/test_file_id_collision_4854.py)
- [tests/test_file_node_id_spec.py](tests/test_file_node_id_spec.py)
- [tests/test_frontmatter_and_ssrf_hardening.py](tests/test_frontmatter_and_ssrf_hardening.py)
- [tests/test_go_interface_dispatch.py](tests/test_go_interface_dispatch.py)
- [tests/test_go_interface_methods.py](tests/test_go_interface_methods.py)
- [tests/test_go_method_value_indirect_calls.py](tests/test_go_method_value_indirect_calls.py)
- [tests/test_go_qualified_resolution.py](tests/test_go_qualified_resolution.py)
- [tests/test_go_receiver_member_calls.py](tests/test_go_receiver_member_calls.py)
- [tests/test_go_same_file_receiver_calls.py](tests/test_go_same_file_receiver_calls.py)
- [tests/test_incremental.py](tests/test_incremental.py)
- [tests/test_java_nested_type_identity.py](tests/test_java_nested_type_identity.py)
- [tests/test_kotlin_java_call_edges_4935.py](tests/test_kotlin_java_call_edges_4935.py)
- [tests/test_markdown_code_spans.py](tests/test_markdown_code_spans.py)
- [tests/test_multilang.py](tests/test_multilang.py)
- [tests/test_node_id_canonical.py](tests/test_node_id_canonical.py)
- [tests/test_objc_callable_markers.py](tests/test_objc_callable_markers.py)
- [tests/test_objc_category_interfaces.py](tests/test_objc_category_interfaces.py)
- [tests/test_objc_enum_declarations.py](tests/test_objc_enum_declarations.py)
- [tests/test_objc_member_calls.py](tests/test_objc_member_calls.py)
- [tests/test_objc_property_ivar_receivers.py](tests/test_objc_property_ivar_receivers.py)
- [tests/test_ocaml.py](tests/test_ocaml.py)
- [tests/test_office_limits.py](tests/test_office_limits.py)
- [tests/test_ollama.py](tests/test_ollama.py)
- [tests/test_ollama_native_chat.py](tests/test_ollama_native_chat.py)
- [tests/test_ollama_retry_cap.py](tests/test_ollama_retry_cap.py)
- [tests/test_pascal.py](tests/test_pascal.py)
- [tests/test_paths.py](tests/test_paths.py)
- [tests/test_r_extractor.py](tests/test_r_extractor.py)
- [tests/test_rust_case_collisions.py](tests/test_rust_case_collisions.py)
- [tests/test_rust_macro_argument_calls.py](tests/test_rust_macro_argument_calls.py)
- [tests/test_rust_scoped_call_resolution.py](tests/test_rust_scoped_call_resolution.py)
- [tests/test_rust_self_member_calls.py](tests/test_rust_self_member_calls.py)
- [tests/test_rust_type_alias_union.py](tests/test_rust_type_alias_union.py)
- [tests/test_rust_use_trees.py](tests/test_rust_use_trees.py)
- [tests/test_solidity_extractor.py](tests/test_solidity_extractor.py)
- [tests/test_solidity_inherited_calls.py](tests/test_solidity_inherited_calls.py)
- [tests/test_source_file_encoding.py](tests/test_source_file_encoding.py)
- [tests/test_sql_comma_joins_and_dblink.py](tests/test_sql_comma_joins_and_dblink.py)
- [tests/test_sql_oracle_editionable.py](tests/test_sql_oracle_editionable.py)
- [tests/test_sql_oracle_packages.py](tests/test_sql_oracle_packages.py)
- [tests/test_sql_tsql_procedures.py](tests/test_sql_tsql_procedures.py)
- [tests/test_symbol_resolution.py](tests/test_symbol_resolution.py)
- [tests/test_variadic_param_refs.py](tests/test_variadic_param_refs.py)
- [tests/test_vbnet_extractor.py](tests/test_vbnet_extractor.py)

</details>



This page provides a deep dive into the language-specific nuances of the `graphify` extraction pipeline across the `graphify/extractors/` plugin package and fixture-based test coverage. While the core engine uses a generic tree-sitter approach via `extract.py` and the `extractors/` plugin package, high-fidelity graph construction requires handling language-specific patterns such as TypeScript/JSX advanced handling, C++/Objective-C header pairing, C#/.NET type resolution (`graphify/extractors/csharp.py`), Ruby mixin-aware member call resolution (`graphify/ruby_resolution.py`), Rust prelude filtering (`graphify/extractors/rust.py`), Go predeclared handling (`graphify/extractors/go.py`), Solidity contract/free function parsing (`graphify/extractors/solidity.py`), and specialized plugin extractors for SQL (`graphify/extractors/sql.py`), Bash (`graphify/extractors/bash.py`), Terraform, Elixir (`graphify/extractors/elixir.py`), and others.

---

## TypeScript, JSX & Svelte

TypeScript extraction handles modern frontend patterns, complex module resolution, and closure-scoped binding analysis. This includes support for `.ts`, `.tsx`, and `.svelte` files with layered extension resolution:

- **Import Resolution**: Extensionless imports and directory `index.ts` files are resolved by attempting known extension order (`.ts`, `.tsx`, `.js`, `.jsx`, `.svelte.ts`, `.svelte.js`). The latter extensions are relevant for Svelte framework 5 'rune' files [tests/test_multilang.py:47-97]().
- **Callback Body Extraction**: The extractor tracks the topmost closure node in initializers to capture function calls inside callback bodies passed to module-level wrappers such as `wrapper(async () => { ... })`. This is key to capturing call relations inside async callbacks or event handlers wrapped by higher-order functions [tests/test_js_callback_calls.py:1-114]().
- **Dynamic Imports**: It supports detecting dynamic `await import('...')` usage even inside nested named functions, avoiding missing these important dependencies critical for understanding module boundaries and dynamic loading behaviors. To handle cases where dynamic imports cannot attach call edges structurally, a rescue pass at the file level emits `dynamic_import` edges [tests/test_js_dynamic_imports.py:38-140]().

Sources: [tests/test_multilang.py:47-97](), [tests/test_js_callback_calls.py:1-114](), [tests/test_js_dynamic_imports.py:38-140]()

---

## Ruby Type-Aware Resolution

Ruby's dynamic and untyped nature makes naive resolution by globally unique method names brittle. Graphify addresses this by basing resolution on inferred receiver types extracted from local variable assignments [graphify/ruby_resolution.py:1-21]():

- **Member Call Typing**: When a call `p.run` appears, the extractor infers the receiver's type by looking at bindings of the form `p = ClassName.new`. The `receiver_type` is annotated on the extracted `raw_call`, enabling the resolver to map calls precisely to the correct class' method node, even amidst method name collisions [graphify/ruby_resolution.py:1-21](), [tests/test_ruby_resolution.py:128-142]().
- **Mixin Resolution**: For Ruby mixins (`include`, `extend`, `prepend`), the resolver tries to resolve the module reference under each enclosing lexical scope of the including class, moving innermost outward, followed by a top-level lookup, to capture mixin imports realistically [graphify/ruby_resolution.py:77-170]().
- **Constant Receivers**: Constant paths like `Billing::Rounding` are resolved to module or class nodes even when they own no methods themselves, enabling accurate call resolution to constants as receivers [graphify/ruby_resolution.py:55-60]().

All resolved edges are at `EXTRACTED` confidence (1.0) ensuring high precision. This approach prevents false positives from name collisions or ambiguous calls [graphify/ruby_resolution.py:10-12]().

Sources: [graphify/ruby_resolution.py:1-170](), [tests/test_ruby_resolution.py:1-211]()

---

## C# / .NET Project Resolution

C# presents complex project structures, requiring detailed extraction and resolution strategies via `graphify/extractors/csharp.py`:

- **Partial Class Merging**: Partial classes split across files are unified by indexing canonical nodes by `(assembly, namespace, label)` keys [graphify/extractors/csharp.py:19-84](). This collapses multiple partial declarations into a single node, associating all their members correctly, as verified by tests [tests/test_csharp_type_resolution.py:36-55]().
- **Receiver-Typed Member-Call Resolution**: Calls such as `_server.Save()` resolve by receiver type (field/property/parameter/local variable), not by naive name matching. This avoids misbinding to unrelated types sharing the same method name, e.g., avoids `_server.Save()` resolving to `Cache.Save()` [tests/test_csharp_type_resolution.py:57-88]().
- **Namespace Awareness**: Using directives and namespaces disambiguate types with identical simple names [graphify/extractors/csharp.py:103-176](). For example, if `WeaponData` is defined in `Game.Core` and `Game.UI`, a caller with `using Game.Core;` resolves `WeaponData` to `Game.Core.WeaponData` rather than `Game.UI` [tests/test_csharp_type_resolution.py:70-87]().
- **Project Files Support**: `.sln`, `.slnx`, and `.csproj` files are extracted to capture project dependency graphs and NuGet package references. Solution folders are abstracted as virtual groups with relative path IDs, avoiding leakage of local absolute directory paths [tests/test_dotnet.py:28-74]().
- **XAML & Razor**: The system maps XAML's `x:Class` attributes to code-behind partial classes and extracts embedded C# blocks in Razor `.razor` files to integrate UI-project knowledge [tests/test_dotnet.py:178-186]().

Sources: [tests/test_csharp_type_resolution.py:36-162](), [tests/test_dotnet.py:1-186](), [graphify/extractors/csharp.py:19-197]()

---

## Rust Extraction Nuances

Rust extraction in `graphify/extractors/rust.py` manages prelude types and macro/use-tree structures:

- **Built-in Type Filtering**: Without definition-aware filtering, standard library primitives like `String`, `Vec`, `Result`, and `Option` become top god nodes. The `_RUST_BUILTIN_TYPES` set filters out bare stdlib names unless a file shadows them by defining its own local type (e.g., a local `struct Result<T>`), ensuring user types survive [graphify/extractors/rust.py:28-62]().
- **Type Reference Collection**: `_rust_collect_type_refs` walks Rust type expressions (`type_identifier`, `scoped_type_identifier`, `generic_type`) to extract precise type and generic argument references [graphify/extractors/rust.py:49-108]().
- **Use Trees**: `_rust_use_bindings` processes complex nested use statements (`a::{b, c as d, e::{self}, f::*}`) into individual import specifications [graphify/extractors/rust.py:158-168]().

Sources: [graphify/extractors/rust.py:1-168](), [tests/test_rust_use_trees.py:1-50]()

---

## Go Extraction Nuances

Go extraction in `graphify/extractors/go.py` handles predeclared symbols and generic type parameters:

- **Predeclared Functions & Types**: Go predeclared types (`_GO_PREDECLARED_TYPES`) and functions (`_GO_PREDECLARED_FUNCS` like `append`, `len`, `make`) are filtered when they appear as bare identifiers to prevent unexported methods sharing builtin names from absorbing hundreds of phantom `calls` edges [graphify/extractors/go.py:18-51]().
- **Generic Type Parameters**: `_go_type_param_names` collects local parameter bindings from function/type parameter lists and receiver type arguments so signature usages do not mint sourceless stubs [graphify/extractors/go.py:75-112]().
- **Alias Re-exports**: `_go_alias_re_exports` identifies type re-exports (`type A = pkg.A`) to prevent duplicate nodes and maintain correct resolution targets [graphify/extractors/go.py:60-73]().

Sources: [graphify/extractors/go.py:1-157](), [tests/test_multilang.py:98-166]()

---

## Solidity Extraction

Solidity extraction in `graphify/extractors/solidity.py` parses contracts, interfaces, libraries, and free functions:

- **Free Functions**: Supports file-level (free) functions introduced in Solidity 0.7, ensuring they and their internal calls are extracted outside of contracts [tests/test_solidity_extractor.py:73-90]().
- **Using Directives**: Handles both `using Lib for T;` and newer free-function sets `using {f1, f2} for T;` by inspecting `using_alias` nodes [tests/test_solidity_extractor.py:133-136](), [tests/test_solidity_extractor.py:169-190]().
- **Signatures & Overloads**: Constructs callable signatures (`arity:types`) for functions, modifiers, and constructors to keep overloads distinct [graphify/extractors/solidity.py:82-118]().

Sources: [graphify/extractors/solidity.py:1-166](), [tests/test_solidity_extractor.py:1-190]()

---

## Plugin Extractors: SQL, Bash, Terraform, Elixir

Graphify integrates various plugin extractors for languages with special parsing or structural patterns:

- **SQL**: Uses recovery regexes (`_ROUTINE_RECOVERY_RX`, `_TRIGGER_RECOVERY_RX`, `_TABLE_RECOVERY_RX`) to extract `CREATE PROCEDURE`, `CREATE FUNCTION`, `CREATE TRIGGER`, and `CREATE TABLE` statements missed by the grammar, handling delimited identifiers and bracketed T-SQL names [graphify/extractors/sql.py:35-76](). `_scan_sql` blanks comments and single-quoted strings while preserving delimited identifiers [graphify/extractors/sql.py:113-125]().
- **Bash**: Extracts functions and `source` / `.` imports. It tracks variable-built paths via `_bash_source_suffix` and `_bash_assignment_base` (resolving idioms like `"${DIR}/lib/x.sh"` or `$(dirname "${BASH_SOURCE[0]}")`) while enforcing lexical tree bounds (`_within_tree`) to prevent directory traversal vulnerabilities [graphify/extractors/bash.py:16-103]().
- **Terraform**: Parses `.tf` block structures and captures provider, resource, variable, module, and output declarations [tests/test_terraform.py:60-76]().
- **Elixir**: Recognizes `defmodule` nesting, expands multi-alias brace forms (`alias Foo.{Bar, Baz}`), and handles custom scoping rules for keyword arguments [graphify/extractors/elixir.py:71-128]().

Sources: [graphify/extractors/sql.py:35-125](), [graphify/extractors/bash.py:16-103](), [graphify/extractors/elixir.py:71-128](), [tests/test_terraform.py:29-57]()

---

## Fixture-Based Test Coverage

Graphify maintains an extensive fixture framework to verify language-specific extraction and resolution behaviors:

| Language/Feature             | Test File                          | Coverage Highlights                                    |
|-----------------------------|----------------------------------|-------------------------------------------------------|
| C# Type and Resolution      | `tests/test_csharp_type_resolution.py` | Partial classes, namespace `using` disambiguation, cross-file inheritance [36-162]() |
| Java Type Resolution        | `tests/test_java_type_resolution.py` | Cross-file imports, repointing, pruning phantom nodes [19-130]() |
| Java Member Calls           | `tests/test_java_member_calls.py` | Receiver-typed call resolution, `this` qualifier [1-187]() |
| Swift Cross-File Calls      | `tests/test_swift_cross_file_calls.py` | Singleton vars, inferred confidence, ambiguity bail [31-163]() |
| .NET Solution & Project     | `tests/test_dotnet.py`            | `.sln`, `.csproj`, `.xaml` extraction and partial merging [1-186]() |
| Ruby Type Resolution        | `tests/test_ruby_resolution.py`  | Receiver-type inference and mixin lexical resolution [1-211]() |

Sources: [tests/test_csharp_type_resolution.py:36-162](), [tests/test_java_type_resolution.py:19-130](), [tests/test_java_member_calls.py:1-187](), [tests/test_swift_cross_file_calls.py:31-163](), [tests/test_dotnet.py:1-186](), [tests/test_ruby_resolution.py:1-211]()

---

# Diagrams Bridging Natural Language Documents to Code Entity Space

### 1. TypeScript Module Import Resolution

```mermaid
graph TD
    subgraph "Natural Language Space (Files)"
        F1["scan.tsx"]
        F2["ScanScreen.tsx"]
    end

    subgraph "Code Entity Space (Nodes)"
        N1["src_components_scanscreen"]
        N2["src_components_scanscreen_scanscreen"]
    end

    F2 -- "defines" --> N2
    F1 -- "imports" --> N2
    F1 -- "contains" --> N1
    
    style N1 stroke-width:2px
    style N2 stroke-width:2px
```

Sources: [tests/test_multilang.py:47-97]()

### 2. Ruby Receiver-Type Resolution

```mermaid
graph TD
    subgraph "Natural Language Space (Files)"
        F_H["helper.rb"]
        F_M["main.rb"]
        F_W["worker.rb"]
    end

    subgraph "Code Entity Space (Nodes)"
        C_Proc["class: Processor"]
        C_Work["class: Worker"]
        M_Run_Proc["Processor#run()"]
        M_Run_Work["Worker#run()"]
        F_call["process_all() call edge"]
    end

    F_H -- "defines" --> C_Proc
    F_H -- "owns" --> M_Run_Proc
    F_W -- "defines" --> C_Work
    F_W -- "owns" --> M_Run_Work
    F_M -- "calls" --> F_call
    F_call -- "resolved to" --> M_Run_Proc

    style C_Proc stroke-width:2px
    style M_Run_Proc stroke-width:2px
    style F_call stroke-dasharray:5
```

Sources: [graphify/ruby_resolution.py:77-170](), [tests/test_ruby_resolution.py:165-200]()

---

# References

All citations are to the following source files and line ranges indicated:

- TypeScript/Multi-language: [tests/test_multilang.py:47-97](), [tests/test_js_callback_calls.py:1-114](), [tests/test_js_dynamic_imports.py:38-140]()
- Ruby: [graphify/ruby_resolution.py:1-170](), [tests/test_ruby_resolution.py:1-211]()
- C#: [tests/test_csharp_type_resolution.py:36-162](), [tests/test_dotnet.py:1-186](), [graphify/extractors/csharp.py:19-197]()
- Rust: [graphify/extractors/rust.py:1-168](), [tests/test_rust_use_trees.py:1-50]()
- Go: [graphify/extractors/go.py:1-157](), [tests/test_multilang.py:98-166]()
- Solidity: [graphify/extractors/solidity.py:1-166](), [tests/test_solidity_extractor.py:1-190]()
- SQL: [graphify/extractors/sql.py:35-125]()
- Bash: [graphify/extractors/bash.py:16-103]()
- Terraform: [tests/test_terraform.py:29-57]()
- Elixir: [graphify/extractors/elixir.py:71-128]()

---

# Page: Symbol Resolution & Dispatch Inference

# Symbol Resolution & Dispatch Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/cargo_introspect.py](graphify/cargo_introspect.py)
- [graphify/csharp_dispatch.py](graphify/csharp_dispatch.py)
- [graphify/extractors/models.py](graphify/extractors/models.py)
- [graphify/extractors/resolution.py](graphify/extractors/resolution.py)
- [graphify/interface_dispatch.py](graphify/interface_dispatch.py)
- [graphify/pg_introspect.py](graphify/pg_introspect.py)
- [graphify/ruby_resolution.py](graphify/ruby_resolution.py)
- [graphify/swift_dispatch.py](graphify/swift_dispatch.py)
- [tests/fixtures/sample.cs](tests/fixtures/sample.cs)
- [tests/fixtures/sample.java](tests/fixtures/sample.java)
- [tests/test_cargo_introspect.py](tests/test_cargo_introspect.py)
- [tests/test_csharp_explicit_interface.py](tests/test_csharp_explicit_interface.py)
- [tests/test_csharp_interface_dispatch.py](tests/test_csharp_interface_dispatch.py)
- [tests/test_ejs_extractor.py](tests/test_ejs_extractor.py)
- [tests/test_import_extension_resolution.py](tests/test_import_extension_resolution.py)
- [tests/test_indirect_dispatch.py](tests/test_indirect_dispatch.py)
- [tests/test_js_import_resolution.py](tests/test_js_import_resolution.py)
- [tests/test_pg_introspect.py](tests/test_pg_introspect.py)
- [tests/test_phantom_external_import.py](tests/test_phantom_external_import.py)
- [tests/test_python_import_resolution.py](tests/test_python_import_resolution.py)
- [tests/test_python_imported_call_caller_collision.py](tests/test_python_imported_call_caller_collision.py)
- [tests/test_ruby_resolution.py](tests/test_ruby_resolution.py)
- [tests/test_rust_crate_use_scope.py](tests/test_rust_crate_use_scope.py)
- [tests/test_semantic_fragment_sanitize.py](tests/test_semantic_fragment_sanitize.py)
- [tests/test_src_layout_import_resolution.py](tests/test_src_layout_import_resolution.py)
- [tests/test_swift_protocol_dispatch.py](tests/test_swift_protocol_dispatch.py)
- [tests/test_ts_import_require.py](tests/test_ts_import_require.py)
- [tests/test_type_only_import_cycles.py](tests/test_type_only_import_cycles.py)

</details>



## Purpose and Scope

This page covers the mechanics of cross-file symbol resolution, interface and protocol dispatch inference, namespace isolation, phantom edge prevention, and confidence scoring tiers within `graphify`. When static AST extraction (`graphify/extract.py`) parses individual files in isolation, many relationships remain dangling or ambiguous—such as calls to callback functions passed by name, method calls through injected interfaces (`IReport.Build()`), or external package imports (`tailwindcss/colors`) that risk colliding with local files (`colors.py`). 

Graphify resolves these ambiguities using multi-pass graph rewriting, strict single-owner guards, ref-namespaced stubs, and confidence tiers (`EXTRACTED` vs `INFERRED`).

---

## 1. Cross-File Symbol Resolution & Indirect Dispatch

A function passed by name as a call argument (e.g., `pool.submit(handler)`, `threading.Thread(target=handler)`, or `map(handler, xs)`) represents a real dependency that a pure callee-only call scan misses `[tests/test_indirect_dispatch.py:1-11]()`. Graphify captures these dependencies by emitting a distinct `indirect_call` edge while leaving the precise `calls` relation untouched `[tests/test_indirect_dispatch.py:1-11]()`.

### Soundness Guards and Shadows
To prevent false positives where local variables or parameters share names with module-level functions, graphify implements strict soundness checks during indirect dispatch resolution:
- **Parameter Shadowing**: If `handler` is declared as a function parameter in the enclosing scope, it is treated as a local value rather than the module-level function `[tests/test_indirect_dispatch.py:101-118]()`.
- **Local Variable Binding**: If `handler` is assigned via a local statement (e.g., `handler = make()`), it does not trigger an indirect call edge to the module-level `handler()` `[tests/test_indirect_dispatch.py:119-140]()`.
- **Non-Callable Matching**: Data variables matching function names (e.g., a local dictionary `config = {"k": "v"}` matching `def config()`) are filtered out `[tests/test_indirect_dispatch.py:141-162]()`.

```mermaid
graph TD
    A["ExtractPython"] --> B["ScanCallArguments"]
    B --> C{"IsLocalBindingOrParam?"}
    C -- Yes --> D["SkipIndirectEdge"]
    C -- No --> E{"ResolvesToSingleCallable?"}
    E -- Yes --> F["EmitIndirectCallEdge"]
    E -- No --> G["DeferToCrossFileResolver"]

    subgraph "Sources"
      S1["tests/test_indirect_dispatch.py:1-179"]
      S2["graphify/extract.py:18-18"]
    end
```
**Figure 1**: Natural Language Space to Code Entity Space mapping for indirect dispatch evaluation in `extract_python` and `test_indirect_dispatch.py`.

Sources: `tests/test_indirect_dispatch.py:1-179`, `graphify/extract.py:18-18`

---

## 2. Interface & Protocol Dispatch Inference

Object-oriented codebases frequently invoke methods through interfaces or protocols (e.g., C# `_report.Build()` where `_report` is typed as `IReport`, or Swift `store.fetch()` where `store` is a `Store` protocol). Direct AST scans link call sites to the interface/protocol requirement node rather than the concrete implementation. Graphify bridges this gap using member-level interface dispatch inference (`graphify/interface_dispatch.py`, `graphify/csharp_dispatch.py` and `graphify/swift_dispatch.py`) `[graphify/interface_dispatch.py:1-38]`, `[tests/test_csharp_interface_dispatch.py:1-13]`, `[tests/test_swift_protocol_dispatch.py:1-14]`.

### The Single-Owner Guard & Confidence Tiers
The resolver links each interface or protocol requirement method to every implementing or conforming class's corresponding method, subject to these rules:
1. **Single-Owner Requirement**: An implementer is linked only if it owns exactly one method of that name (overloads matching parameter counts are paired correctly). Ambiguous implementers are skipped without suppressing clean siblings `[tests/test_csharp_interface_dispatch.py:129-155]()`.
2. **Confidence Degradation**: Confidence scores decrease as the number of competing implementers increases to reflect higher ambiguity, snapped to discrete extraction tiers (`_dispatch_confidence` in `graphify/interface_dispatch.py`) `[graphify/interface_dispatch.py:53-60]()`:
   - 1 Implementer: `0.85` confidence ("strong inference") `[graphify/interface_dispatch.py:49-49]()`.
   - 2 Implementers: `0.75` confidence `[graphify/interface_dispatch.py:49-49]()`.
   - 3+ Implementers: `0.65` confidence (weak inference floor) `[graphify/interface_dispatch.py:50-50]()`.

```mermaid
graph TD
    A["IReport.Build()"] -->|dispatches_to| B["Report.Build()"]
    C["Store.fetch()"] -->|dispatches_to| D["RemoteStore.fetch()"]
    C -->|dispatches_to| E["LocalStore.fetch()"]

    subgraph "Sources"
      S1["graphify/interface_dispatch.py:43-60"]
      S2["graphify/csharp_dispatch.py:1-40"]
      S3["graphify/swift_dispatch.py:1-47"]
    end
```
**Figure 2**: Natural Language Space to Code Entity Space mapping for interface and protocol method dispatch resolution (`resolve_interface_dispatch`, `_dispatch_confidence`).

Sources: `graphify/interface_dispatch.py:43-60`, `graphify/csharp_dispatch.py:1-40`, `graphify/swift_dispatch.py:1-47`

---

## 3. Type-Aware Resolution (Ruby & Dynamic Languages)

Languages lacking static type annotations like Ruby require type inference to prevent false positives and collisions on common method names like `run` or `transform` (`graphify/ruby_resolution.py`) `[graphify/ruby_resolution.py:1-22]`.

### Local Bindings and Receiver Types
- **`ClassName.new` Binding**: Extraction scans local assignments such as `p = Processor.new` and attaches `receiver_type = "Processor"` to the resulting raw call data structure `[graphify/ruby_resolution.py:1-15]()`.
- **Ambiguity Reassignment**: If a variable is reassigned to a different class (`p = Processor.new; p = Worker.new`), the receiver type is cleared to `None` to prevent unsafe dispatch `[tests/test_ruby_resolution.py:144-160]()`.
- **Ancestry Lookup**: The cross-file Ruby resolver (`resolve_ruby_member_calls`) verifies inheritance chains (`class Child < Parent`) to resolve instance methods safely at `EXTRACTED` confidence (`1.0`) when unique `[graphify/ruby_resolution.py:77-102]()`.

```mermaid
graph TD
    A["RubySourceCode"] --> B["ExtractRuby"]
    B --> C["CaptureRawCallReceiver"]
    C --> D{"AssignedOnceFromNew?"}
    D -- Yes --> E["AttachReceiverType"]
    D -- No --> F["ClearReceiverType"]
    E --> G["ResolveMemberCallByAncestorType"]

    subgraph "Sources"
      S1["graphify/ruby_resolution.py:1-22"]
      S2["tests/test_ruby_resolution.py:128-143"]
    end
```
**Figure 3**: Data flow for type-aware receiver resolution in Ruby.

Sources: `graphify/ruby_resolution.py:1-22`, `tests/test_ruby_resolution.py:128-143`

---

## 4. Phantom Edge Prevention & Namespace Guards

A frequent failure mode in multi-language or large monorepos is **phantom edge creation**: an unresolved bare import (e.g., `import colors from "tailwindcss/colors"` in a TypeScript file) shares a name with a local file (`backend/utils/colors.py`). Pre-migration alias indices register local file stems, causing dangling external imports to alias onto unrelated local files `[tests/test_phantom_external_import.py:1-13]`.

### Ref-Namespaced Stubs and TSConfig Resolution
Graphify prevents this by assigning a `ref` prefix to all external, unresolvable import targets (`graphify/extractors/resolution.py`) `[tests/test_phantom_external_import.py:31-40]()`:
- External specifiers (like `tailwindcss/colors` or `fs`) are transformed into stub identifiers starting with `ref` and marked `external = True` `[tests/test_phantom_external_import.py:189]()`.
- TypeScript path aliases are resolved recursively via `_read_tsconfig_aliases`, supporting `extends` chains, project references, and JSONC stripping (`_strip_jsonc`) for configurations generated by frameworks like SvelteKit and Vite `[graphify/extractors/resolution.py:99-155]()`.
- Module path resolution (`_resolve_js_import_path`) handles extensionless imports, directory index files (`index.ts`, `index.js`), and Svelte 5 rune files (`.svelte.ts`) with strict precedence `[graphify/extractors/resolution.py:53-97]()`.

```mermaid
graph TD
    A["ImportSpecifier"] --> B{"IsLocalFileOrDir?"}
    B -- Yes --> C["ResolveModulePathWithExtensions"]
    B -- No --> D{"MatchesTsConfigAlias?"}
    D -- Yes --> E["TranslateAliasPath"]
    D -- No --> F["AssignRefNamespacedStub"]
    F --> G["MarkExternalTrue"]

    subgraph "Sources"
      S1["graphify/extractors/resolution.py:53-155"]
      S2["tests/test_phantom_external_import.py:31-40"]
    end
```
**Figure 4**: Data flow for phantom edge prevention and TSConfig alias resolution.

Sources: `graphify/extractors/resolution.py:53-155`, `tests/test_phantom_external_import.py:31-40`

---

## 5. Crate & Module Scope Resolution (Rust & TypeScript)

In multi-crate Rust workspaces, a `use` statement referencing an external crate or a workspace member must not bind to a same-named local definition in an unrelated crate `[tests/test_rust_crate_use_scope.py:1-12]()`. 

Graphify inspects `Cargo.toml` manifests (`graphify/cargo_introspect.py`) to discover internal workspace dependencies and scope stub resolutions:
- **Workspace Crates**: `use a::Value;` successfully resolves to crate `a` when `a` is a declared path dependency or workspace member `[graphify/cargo_introspect.py:84-142]()`.
- **Crate Renaming**: Honors `package = "..."` dependency table overrides (e.g., `db = { path = "../storage", package = "internal-storage" }`), preventing dropped edges for renamed workspace deps `[graphify/cargo_introspect.py:157-167]()`.
- **External Stubs**: `use serde_json::Value;` remains an unbound, sourceless stub because `serde_json` is outside the scanned workspace crates, preventing false namespace binding to local structs `[tests/test_rust_crate_use_scope.py:65-72]()`.

Sources: `graphify/cargo_introspect.py:1-191`, `tests/test_rust_crate_use_scope.py:1-165`

---

# Page: Semantic LLM Extraction

# Semantic LLM Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/llm.py](graphify/llm.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_backend_env_isolation.py](tests/test_backend_env_isolation.py)
- [tests/test_backend_opt_in.py](tests/test_backend_opt_in.py)
- [tests/test_chunking.py](tests/test_chunking.py)
- [tests/test_claude_cli_backend.py](tests/test_claude_cli_backend.py)
- [tests/test_home_sandbox.py](tests/test_home_sandbox.py)
- [tests/test_image_vision.py](tests/test_image_vision.py)
- [tests/test_label_retry.py](tests/test_label_retry.py)
- [tests/test_labeling.py](tests/test_labeling.py)
- [tests/test_llm_ambiguous_fragments.py](tests/test_llm_ambiguous_fragments.py)
- [tests/test_llm_backends.py](tests/test_llm_backends.py)
- [tests/test_llm_parser.py](tests/test_llm_parser.py)
- [tests/test_provider_registry.py](tests/test_provider_registry.py)

</details>



## Purpose and Scope

The semantic extraction stage in `graphify` leverages Large Language Models (LLMs) to ingest non-code files (Markdown, PDFs, images, etc.) and convert them into knowledge graph fragments. While the structural AST stage handles programming languages with high precision, the semantic stage uses `graphify/llm.py` to identify entities, relationships, and design rationales within unstructured documentation and visual diagrams.

Sources: [graphify/llm.py:1-4]()

---

## Multi-Backend Dispatch

`graphify/llm.py` implements a flexible dispatch system supporting a broad array of LLM providers. It abstracts provider-specific SDKs, command-line tools, or REST APIs behind a unified extraction interface.

### Supported Backends

The `BACKENDS` dictionary maps backend names to configuration details such as base URLs, default models, environment keys for API credentials, pricing, token limits, and vision capabilities [graphify/llm.py:140-168](), [tests/test_llm_backends.py:119-127]():

- **Anthropic (`claude`):** Supports vision and large contexts; configurable with `ANTHROPIC_API_KEY`, `ANTHROPIC_BASE_URL`, and `ANTHROPIC_MODEL` [graphify/llm.py:141-154]().
- **Kimi (`kimi`):** Native multimodal model supporting image inputs; configured by `MOONSHOT_API_KEY` [graphify/llm.py:155-167]().
- **Ollama (`ollama`):** A local/self-hosted LLM inferred from environment variables `OLLAMA_BASE_URL` or normalized from `OLLAMA_HOST` [graphify/llm.py:82-119]().
- **Gemini (`gemini`):** Google’s Gemini models, accessible via `GEMINI_API_KEY` or `GOOGLE_API_KEY` [tests/test_llm_backends.py:59-73]().
- **OpenAI (`openai`):** Standard GPT-style interaction; can be overridden via provider configuration and environment variables [tests/test_llm_backends.py:85-91]().
- **Claude CLI (`claude-cli`):** A command-line interface invoking the `claude` binary locally via subprocess [tests/test_claude_cli_backend.py:44-50]().

### Custom Providers & Registry

Graphify also supports custom LLM providers defined in `providers.json` (globally or project-locally with explicit opt-in via `GRAPHIFY_ALLOW_LOCAL_PROVIDERS`) [tests/test_provider_registry.py:6-106](). Custom base URLs undergo strict URL scheme validation (`http`/`https`) to prevent credential exfiltration or path traversal vectors [tests/test_provider_registry.py:112-139]().

Sources: [graphify/llm.py:82-168](), [tests/test_llm_backends.py:31-91](), [tests/test_provider_registry.py:6-140]()

---

## Extraction Pipeline Data Flow

The semantic extraction pipeline transforms files and images into graph fragments through several key processing stages.

### Diagram: Natural Language and Image Space to Code Entity Space

Title: "Semantic Extraction Pipeline Data Flow"

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        F1["README.md"]
        F2["diagram.png"]
        F3["paper.pdf"]
    end

    subgraph "graphify/llm.py"
        DP["_partition_semantic_files"]
        SL["expand_oversized_files"]
        PK["_pack_chunks_by_tokens"]
        DIS["extract_files_direct"]
        PRS["_parse_llm_json"]
    end

    subgraph "CodeEntitySpace"
        N1["Node: AuthSystem"]
        N2["Node: LoginFlow"]
        E1["Edge: AuthSystem -> LoginFlow"]
    end

    F1 --> DP
    F2 --> DP
    F3 --> DP
    DP --> SL
    SL --> PK
    PK --> DIS
    DIS --> PRS
    PRS --> N1
    PRS --> N2
    PRS --> E1
```

Sources: [graphify/llm.py:20-64](), [graphify/file_slice.py:20-29](), [tests/test_chunking.py:22-98](), [tests/test_image_vision.py:89-96]()

### 1. File Partitioning & Vision Handling

Input files are divided into text and image sets using `_partition_semantic_files()` [tests/test_image_vision.py:89-96]():
- Textual files include Markdown, SVG (treated as XML source, not images), and PDFs (pre-extracted via `extract_pdf_text` to raw text rather than binary processing) [tests/test_image_vision.py:47-64, 89-96]().
- Raster images (PNG, JPEG, WEBP) are converted into `ImageRef` structures via `_build_image_refs()`, capturing byte content or bypassing inline buffers for tool-based CLI execution [tests/test_image_vision.py:97-140]().

Sources: [tests/test_image_vision.py:33-140]()

### 2. Token-Aware Chunking

Files are packed into chunks by `_pack_chunks_by_tokens()` to fit within model context windows [tests/test_chunking.py:22-34]():
- Uses `tiktoken` (`cl100k_base`) for accurate token estimation or falls back to a coarse heuristic of 4 characters/token (`_CHARS_PER_TOKEN`) [graphify/llm.py:46-79](), [tests/test_chunking.py:110-140]().
- Files are capped at 20,000 characters via `_FILE_CHAR_CAP` before joining into user messages [graphify/llm.py:31-36]().
- The packer groups files by directory locality and starts a new chunk if the token budget would be exceeded [tests/test_chunking.py:58-84]().

Sources: [graphify/llm.py:31-79](), [tests/test_chunking.py:22-140]()

---

## Robustness, Security, and Adaptive Retry

### Prompt Injection Defense

LLM inputs wrap each file's content inside `<untrusted_source path="..." sha256="..."> ... </untrusted_source>` tags in order to prevent untrusted file content from injecting instructions or prompt manipulations that could hijack system behavior [graphify/llm.py:37-40](), [tests/test_llm_backends.py:108-113]().

### Robust JSON Parsing (`_parse_llm_json`)

LLM responses are often wrapped in markdown code fences, preceded by preambles, or contain conversational prose. `_parse_llm_json()` uses robust fallback parsing to extract JSON objects or arrays safely without failing on preamble or trailing commentary [tests/test_llm_parser.py:22-83](). It also protects against ambiguous multi-fragment outputs, failing closed on independent fragments to trigger corrective bisection [tests/test_llm_ambiguous_fragments.py:31-43]().

### Adaptive Retry: Split and Retry on Malformed JSON

When JSON parsing fails for a batch of files or communities, the system retries by bisecting the batch and calling smaller chunks via `_label_batch_with_retry()` or adaptive extraction retry loops, recovering labels or extraction results for as many parts as possible [tests/test_label_retry.py:14-49](), [tests/test_llm_ambiguous_fragments.py:105-140]().

Sources: [graphify/llm.py:37-40](), [tests/test_llm_ambiguous_fragments.py:31-140](), [tests/test_label_retry.py:14-146](), [tests/test_llm_parser.py:22-83]()

---

## Community Labeling with LLMs

`graphify/llm.py` supports labeling graph communities via LLM calls:
- The set of nodes in each community is described by listing real node labels [tests/test_labeling.py:28-46]().
- The LLM is prompted to provide semantic labels naming the groups [tests/test_labeling.py:33-36]().
- The labeling function `label_communities()` and its underlying batch retry logic (`_label_batch_with_retry()`) ensure partial recovery on malformed output or token limit truncations [tests/test_labeling.py:14-190](), [tests/test_label_retry.py:14-49]().

### Diagram: Community Labeling Mapping Natural Language to Code Entities

Title: "Community Labeling Pipeline Mapping"

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CM["Community: order_place, StripeClient"]
    end

    subgraph "graphify/llm.py"
        LC["label_communities"]
        BR["_label_batch_with_retry"]
        CL["_call_llm"]
    end

    subgraph "CodeEntitySpace"
        ID1["CommunityID_0: Order_Management"]
        ID2["CommunityID_1: Payment_Flow"]
    end

    CM --> LC
    LC --> BR
    BR --> CL
    CL --> ID1
    CL --> ID2
```

Sources: [graphify/llm.py:1-4](), [tests/test_labeling.py:14-46](), [tests/test_label_retry.py:14-49]()

---

## Configuration Summary

| Feature | Environment Variable / Config | Default |
|:|:---|:---|
| **Max output tokens** | `GRAPHIFY_MAX_OUTPUT_TOKENS` | 16,384 [graphify/llm.py:152]() |
| **File character cap** | `_FILE_CHAR_CAP` | 20,000 [graphify/llm.py:33]() |
| **Ollama base URL host normalization** | `OLLAMA_BASE_URL`, `OLLAMA_HOST` | Port 11434 default, `/v1` appended [graphify/llm.py:82-119]() |
| **Vision capability toggling** | `GRAPHIFY_OLLAMA_VISION` (opt-in) | Disabled by default for Ollama [tests/test_image_vision.py:167-171]() |

Sources: [graphify/llm.py:33-152](), [tests/test_image_vision.py:167-171]()

---

# Page: Graph Assembly & Validation

# Graph Assembly & Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/build.py](graphify/build.py)
- [graphify/dedup.py](graphify/dedup.py)
- [graphify/diagnostics.py](graphify/diagnostics.py)
- [graphify/semantic_cleanup.py](graphify/semantic_cleanup.py)
- [graphify/validate.py](graphify/validate.py)
- [tests/test_build.py](tests/test_build.py)
- [tests/test_build_merge_hyperedges_and_prune.py](tests/test_build_merge_hyperedges_and_prune.py)
- [tests/test_dedup.py](tests/test_dedup.py)
- [tests/test_dedup_shrink_refuses_force_write.py](tests/test_dedup_shrink_refuses_force_write.py)
- [tests/test_evidence_binding.py](tests/test_evidence_binding.py)
- [tests/test_hollow_chunks_arm_shrink_guard.py](tests/test_hollow_chunks_arm_shrink_guard.py)
- [tests/test_hypergraph.py](tests/test_hypergraph.py)
- [tests/test_incomplete_build_guard.py](tests/test_incomplete_build_guard.py)
- [tests/test_merge_chunks_validation.py](tests/test_merge_chunks_validation.py)
- [tests/test_multigraph_diagnostics.py](tests/test_multigraph_diagnostics.py)
- [tests/test_semantic_cleanup.py](tests/test_semantic_cleanup.py)
- [tests/test_validate.py](tests/test_validate.py)

</details>



The graph assembly and validation stage transforms raw, disconnected extraction fragments—produced by structural AST parsing and semantic LLM passes—into a unified, coherent `networkx` graph. This process encompasses rigorous deduplication, ID normalization, path normalization, ghost node and external stub merging, hyperedge support, diagnostic reporting, schema validation via `validate.py`, and incremental graph reconstruction with shrink-guard protection.

---

## Graph Assembly Overview and Data Flow

Graph assembly is implemented primarily in `graphify/build.py` [graphify/build.py:1-22](). This module consumes lists of extracted nodes, edges, and hyperedges, normalizes them, merges duplicates, manages external stub nodes, and constructs a `networkx.MultiDiGraph`. 

The sequence of operations in the build process includes:
- Deduplicating nodes and edges through exact and fuzzy merging passes [graphify/build.py:3-21]().
- Migrating legacy keys and normalizing file paths [tests/test_build.py:118-152]().
- Creating stub nodes for external dependencies [graphify/build.py:98-129]().
- Managing hyperedges and remapping their member references [tests/test_hypergraph.py:58-92]().
- Incrementally merging new extraction chunks into existing graphs [graphify/build.py:1-21]().
- Normalizing edge weights and relation fields to ensure clusterability [tests/test_build.py:62-101]().
- Validating the assembled graph against schema constraints before persistence [graphify/validate.py:1-95]().

Title: "Assembly Logic Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Deduplication"]
        B["Path Normalization"]
        C["Incremental Merge"]
        D["Schema Validation"]
        E["Hyperedge Canonicalization"]
        F["Atomic Persistence"]
    end

    subgraph "Code Entity Space (graphify/build.py)"
        A --> func_dedupe["dedupe_nodes() / dedupe_edges()"]
        B --> func_norm["_norm_source_file()"]
        C --> func_merge["build_merge()"]
        E --> func_he["_normalize_hyperedge_members()"]
    end

    subgraph "Code Entity Space (graphify/validate.py)"
        D --> func_val["validate_extraction()"]
    end

    subgraph "Code Entity Space (graphify/paths.py)"
        F --> func_atomic["write_json_atomic()"]
    end

    func_dedupe --> nx["networkx.Graph"]
    func_norm --> nx
    func_merge --> nx
    func_he --> nx
    nx --> func_atomic
```
Sources: [graphify/build.py:1-152](), [graphify/validate.py:10-95](), [graphify/dedup.py:1-53]()

---

## Deduplication Strategy

Deduplication prevents node fragmentation across the knowledge graph via three principal layers:

1. **Intra-file (AST) Deduplication:** Each extractor maintains a `seen_ids` set ensuring node IDs are emitted at most once per source file [graphify/build.py:5-7]().
2. **Inter-file (Build) Deduplication:** NetworkX graph addition (`G.add_node()`) is idempotent. Nodes are added in extraction order (AST first, then semantic), allowing semantic nodes to overwrite AST nodes when matching IDs occur, prioritizing richer labels and cross-file context [graphify/build.py:9-16]().
3. **Fuzzy Deduplication:** Implemented in `graphify/dedup.py`, this applies exact normalization, Shannon entropy gating, MinHash/LSH blocking, Jaro-Winkler verification, content richness scoring, and union-find merging [graphify/dedup.py:1-160](), [tests/test_dedup.py:16-113]().

### Fuzzy Deduplication Pipeline Key Points

- **Entropy Gate:** Low-entropy labels (e.g., short abbreviations under specific entropy thresholds) bypass fuzzy merging to avoid false positives [tests/test_dedup.py:71-76]().
- **Blocking & Similarity:** MinHash LSH blocking groups candidate pairs before Jaro-Winkler similarity computation [graphify/dedup.py:1-80]().
- **Survivor Richness:** Survivorship is decided by content richness rather than ID length or placement, preventing shallow mentions from wiping out dedicated deep pages [graphify/dedup.py:1-169](). Loser-only fields are automatically folded into the winning node [graphify/dedup.py:1-169]().
- **Guards:** Heuristics block merges for pairs differing in embedded numeric tokens or content token swaps [graphify/dedup.py:98-160]().

Sources: [graphify/build.py:3-21](), [graphify/dedup.py:1-169](), [tests/test_dedup.py:16-113]()

---

## Node ID Normalization and Contract

Node IDs provide identity consistency across diverse extraction passes. Graphify enforces a strict ID normalization contract shared across extractors and builders (`graphify/ids.py`).

### Normalization Recipe

The `normalize_id` function executes:
- An iterative fixpoint loop applying `casefold` followed by `NFKC` Unicode normalization up to 6 times to ensure caseless stability [graphify/ids.py:1-83]().
- Collapsing consecutive non-word characters into underscores.
- Stripping leading and trailing underscores.

Sources: [graphify/ids.py:1-83](), [tests/test_build.py:118-152]()

---

## Path Normalization & Legacy Key Handling

### File Path Normalization

The builder normalizes file paths in node and edge dictionaries via `_norm_source_file()` to ensure consistent relative paths in the graph, relativizing absolute paths against a provided `root` directory [graphify/build.py:69-159]().

### Legacy Field Migration

To maintain backward compatibility with older extraction formats, the builder canonicalizes legacy keys in nodes and edges prior to assembly [tests/test_build.py:118-152]().

### Relation Deduplication and Weighting

Generic relations (`references`, `uses`, `mentions`) are suppressed when specific relations (`calls`, `imports`) target the same node pair [graphify/build.py:1-159](). Edge weights coerced from malformed values (`null`, `NaN`, negative numbers) fall back to `1.0` [tests/test_build.py:62-101]().

Sources: [graphify/build.py:1-159](), [tests/test_build.py:62-152]()

---

## Ghost Node Merging & External Stub Nodes

Import-family targets residing outside the scanned corpus (e.g. stdlib, third-party libraries) are minted as typed external stub nodes via `_mint_external_stub()` and `mint_external_stubs_in_data()` [graphify/build.py:69-159](). These nodes carry `file_type="concept"`, `type="external"`, and `external=True` attributes to prevent dangling edge endpoints while remaining excluded from god-node ranking [graphify/build.py:69-159]().

Sources: [graphify/build.py:69-159]()

---

## Hyperedge Support and Member Remapping

Graphify supports hyperedges (relations connecting multiple nodes simultaneously):
- Stored under `G.graph["hyperedges"]` [tests/test_hypergraph.py:58-63]().
- Member lists are coerced and normalized, supporting both raw string IDs and object representations [tests/test_hypergraph.py:1-173]().
- During fuzzy deduplication and merges, hyperedge member IDs are automatically remapped to reference surviving deduplicated nodes [tests/test_hypergraph.py:55-92]().

Sources: [tests/test_hypergraph.py:1-173]()

---

## Incremental Build, Shrink Guards & Merge Logic

Graphify supports incremental graph building via `build_merge()`, allowing existing graphs to integrate new extraction chunks or prune deleted sources. To prevent data loss from incomplete extractions or unintentional entity folding, export and build pipelines incorporate strict shrink guards (`_lost_saved_semantic_nodes`) [graphify/build.py:69-159]().

Title: "Incremental Merge & Shrink Guard Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Load["Load Existing Graph"]
        NL_Prune["Prune Deleted Sources"]
        NL_Merge["Merge New Extractions"]
        NL_Guard["Check Saved vs New Node Counts"]
        NL_Write["Atomic Graph Write"]
    end

    subgraph "Code Entity Space (graphify/build.py)"
        NL_Load --> func_build_merge["build_merge()"]
        func_build_merge --> func_lost["_lost_saved_semantic_nodes()"]
        func_lost --> func_dedup_remap["_dedup_remap / folded check"]
    end

    subgraph "Code Entity Space (graphify/export.py)"
        func_lost --> func_to_json["to_json() / _check_shrink()"]
    end

    subgraph "Code Entity Space (graphify/paths.py)"
        func_to_json --> func_write["write_json_atomic()"]
    end

    func_write --> NL_Write
```
Sources: [graphify/build.py:69-159](), [tests/test_dedup_shrink_refuses_force_write.py:1-136]()

---

## Diagnostics & Validation (`graphify/diagnostics.py` & `graphify/validate.py`)

Validation ensures extractions meet schema requirements before graph construction:
- **`validate_extraction()`:** Inspects node and edge dictionaries for missing fields, invalid `file_type` or `confidence` enums, dangling edge endpoints, and non-hashable ID types [graphify/validate.py:1-95]().
- **`diagnose_extraction()`:** Provides read-only integrity summaries for graphs and extraction dicts, quantifying exact duplicates, self-loops, missing endpoints, and unverified LLM semantic symbols [graphify/diagnostics.py:122-206](), [tests/test_multigraph_diagnostics.py:87-104]().

Sources: [graphify/validate.py:1-95](), [graphify/diagnostics.py:122-206](), [tests/test_multigraph_diagnostics.py:87-104]()

---

# References

- Core assembly logic and deduplication: `graphify/build.py` [lines 1-159]()
- Entity fuzzy deduplication pipeline: `graphify/dedup.py` [lines 1-169]()
- Node ID normalization and contract: `graphify/ids.py` [lines 1-83]()
- Validation and schema checker: `graphify/validate.py` [lines 1-95]()
- Diagnostics and MultiDiGraph integrity checks: `graphify/diagnostics.py` [lines 122-206]()

---

# Page: Community Detection & Graph Analysis

# Community Detection & Graph Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/analyze.py](graphify/analyze.py)
- [graphify/cluster.py](graphify/cluster.py)
- [graphify/report.py](graphify/report.py)
- [tests/test_analyze.py](tests/test_analyze.py)
- [tests/test_backend_extras.py](tests/test_backend_extras.py)
- [tests/test_cluster.py](tests/test_cluster.py)
- [tests/test_community_hub_labels.py](tests/test_community_hub_labels.py)
- [tests/test_report.py](tests/test_report.py)
- [tests/test_report_gap_thresholds.py](tests/test_report_gap_thresholds.py)
- [tests/test_transcribe.py](tests/test_transcribe.py)

</details>



This wiki page details the community partitioning and graph analysis stages of the graphify pipeline. These components transform the assembled `nx.Graph` structure into architectural insights, dense module partitions, core abstraction rankings, and cross-domain connections.

The implementation is split across two core modules:
- **`graphify/cluster.py`**: Modularity-optimized community partitioning via Leiden (using a direct Rust native binding path or a graspologic fallback) or NetworkX Louvain, cohesion scoring, recursive splitting, deterministic hub labeling, and partition remapping [graphify/cluster.py:1-165]().
- **`graphify/analyze.py`**: God node identification (ranking core abstractions while suppressing library noise and file hubs), surprising cross-community and cross-language link discovery, and structural metrics [graphify/analyze.py:1-158]().

---

## Community Detection (`graphify/cluster.py`)

### Purpose & Overview

The community detection subsystem groups network nodes into tightly knit clusters characterized by high internal edge density and sparse inter-cluster links. This reveals structural boundaries, multi-language modules, and functional subsystems.

### Key Functions & Implementation Details

#### `_partition(G: nx.Graph, resolution: float = 1.0) -> dict[str, int]`
- **Input**: A NetworkX graph `G` and a `resolution` float (`>1.0` produces smaller, more numerous clusters; `<1.0` produces larger, coarser partitions) [graphify/cluster.py:106-118]().
- **Output**: A dictionary mapping node identifiers (`str`) to integer community IDs [graphify/cluster.py:106]().
- **Execution Workflow**:
  1. **Graph Canonicalization**: Constructs an undirected `stable` graph. Edges are canonicalized by sorting their endpoint pairs and serializing attributes to JSON strings to ensure deterministic insertion orders independent of Python's process-dependent hash seeds [graphify/cluster.py:119-141]().
  2. **Native Leiden Execution**: Attempts direct invocation of `graspologic_native.leiden()` [graphify/cluster.py:23-104](). This bypasses the heavy layout-import dependency tree of full `graspologic` (which imports UMAP and triggers Numba JIT compilation), offering fast execution particularly on Python 3.13+ [graphify/cluster.py:23-35]().
  3. **Wrapper Fallback**: If `graspologic_native` is unavailable, falls back to `graspologic.partition.leiden()`, suppressing standard streams to avoid terminal buffer corruption on Windows [graphify/cluster.py:146-164]().
  4. **Louvain Fallback**: If neither Leiden implementation is installed, falls back to NetworkX's built-in Louvain implementation [graphify/cluster.py:109-111]().

Sources: [graphify/cluster.py:23-164]()

---

#### Cohesion Scoring & Oversized Splitting
- **`cohesion_score(G: nx.Graph, members: list[str]) -> float`** calculates the ratio of existing internal edges against the maximum possible edges for the given subset, correctly omitting recursive self-loops [tests/test_cluster.py:24-75]().
- Oversized communities are recursively split using `_partition()` until sub-communities satisfy structural size and cohesion requirements [graphify/cluster.py:1-8]().

Sources: [graphify/cluster.py:1-8](), [tests/test_cluster.py:24-75]()

---

#### Deterministic Hub Labeling & Remapping
- **`label_communities_by_hub(G: nx.Graph, communities: dict[int, list[str]]) -> dict[int, str]`** assigns deterministic, LLM-free labels based on each community's highest-degree node, stripping punctuation like `()` [tests/test_community_hub_labels.py:1-58](). Ties break deterministically by node ID [tests/test_community_hub_labels.py:39-44]().
- **`remap_communities_to_previous(new_communities, previous_map)`** aligns new community IDs with previous graph executions using node-overlap heuristics to preserve stable naming across updates [tests/test_cluster.py:107-130]().

Sources: [tests/test_community_hub_labels.py:1-83](), [tests/test_cluster.py:107-130]()

---

### Community Detection Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CommunityGroupings"]
        B["CohesionAudit"]
        C["CommunityLabels"]
    end

    subgraph "CodeEntitySpace"
        A --> partition["_partition(G, resolution)"]
        A --> native["_native_leiden(stable, resolution)"]
        B --> cohesion["cohesion_score(G, members)"]
        C --> hubLabel["label_communities_by_hub(G, communities)"]
        C --> remap["remap_communities_to_previous(new, prev)"]
    end

    subgraph "NetworkXAndRuntimes"
        partition --> nxGraph["nx.Graph()"]
        native --> rustLeiden["graspologic_native.leiden()"]
        cohesion --> edgeIter["G.edges(data=True)"]
    end
```
Sources: [graphify/cluster.py:23-165](), [tests/test_cluster.py:24-75](), [tests/test_community_hub_labels.py:1-58]()

---

## Graph Analysis (`graphify/analyze.py`)

### Purpose & Overview

The analysis subsystem inspects the assembled network topology to extract high-level architectural insights, surface foundational domain models, and flag anomalous connections across community or language boundaries.

### Key Functions & Implementation Details

#### God Node Ranking (`god_nodes`)
- **`god_nodes(G: nx.Graph, top_n: int = 10, exclude_hubs_percentile: float | None = None) -> list[dict]`** ranks graph nodes by degree connectivity to locate core abstractions [graphify/analyze.py:116-136]().
- **Noise Suppression**: Discards primitive types, standard library symbols, mock classes, and framework identifiers via `_BUILTIN_NOISE_LABELS` (covering Python, Swift/Foundation, and other runtimes) [graphify/analyze.py:11-29]().
- **Structural Filters**: Excludes synthetic file-level hub nodes, AST method stubs via `_is_file_node()`, and generic JSON keys via `_is_json_key_node()` to ensure rankings represent business logic rather than syntactic boilerplate [graphify/analyze.py:66-114]().

Sources: [graphify/analyze.py:11-152](), [tests/test_analyze.py:18-38]()

---

#### Surprising Connections (`surprising_connections`)
- **`surprising_connections(G: nx.Graph, communities: dict[int, list[str]] | None = None, top_n: int = 5) -> list[dict]`** surfaces non-obvious cross-community or cross-language edges using `_surprise_score` [tests/test_analyze.py:40-146]().
- **Language Families**: Uses `_LANG_FAMILY` and `_cross_language(src_a, src_b)` to identify links traversing different language runtimes (e.g., Python backend calling TypeScript frontend) [graphify/analyze.py:31-59]().
- **Confidence Scoring**: `AMBIGUOUS` and `INFERRED` edges bridging distant communities or disparate entity types (such as code linking to design documents) receive higher surprise weighting than mundane intra-file calls [tests/test_analyze.py:90-147]().

Sources: [graphify/analyze.py:31-160](), [tests/test_analyze.py:40-147]()

---

### Graph Analysis Architecture

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["GodNodesOrCoreAbstractions"]
        B["SurprisingCrossLinks"]
        C["CorpusStructuralHealth"]
    end

    subgraph "CodeEntitySpace"
        A --> godFn["god_nodes(G, top_n, exclude_hubs_percentile)"]
        A --> filterBuiltin["_BUILTIN_NOISE_LABELS check"]
        A --> filterFile["_is_file_node(G, node_id)"]
        B --> surpriseFn["surprising_connections(G, communities, top_n)"]
        B --> crossLang["_cross_language(src_a, src_b)"]
        B --> scoreSurprise["_surprise_score(...)"]
    end

    subgraph "UnderlyingGraphQueries"
        godFn --> degQuery["G.degree()"]
        surpriseFn --> edgeQuery["G.edges(data=True)"]
        crossLang --> extQuery["Path(src).suffix"]
    end
```
Sources: [graphify/analyze.py:1-160](), [tests/test_analyze.py:18-147]()

---

## Pipeline Integration Flow

```mermaid
graph LR
    nxG["AssembledGraph"] --> clusterStep["cluster.py:_partition()"]
    clusterStep --> commDict["CommunityPartitionMap"]
    commDict --> analyzeStep["analyze.py:surprising_connections()"]
    nxG --> analyzeGod["analyze.py:god_nodes()"]
    commDict --> reportGen["report.py:generate()"]
    analyzeGod --> reportGen
    analyzeStep --> reportGen
```
Sources: [graphify/cluster.py:106-165](), [graphify/analyze.py:112-160](), [graphify/report.py:111-126]()

---

# Page: Graph Output & Export

# Graph Output & Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/export.py](graphify/export.py)
- [graphify/exporters/html.py](graphify/exporters/html.py)
- [tests/test_cli_export.py](tests/test_cli_export.py)
- [tests/test_export.py](tests/test_export.py)
- [tests/test_html_script_breakout.py](tests/test_html_script_breakout.py)
- [tests/test_html_theme.py](tests/test_html_theme.py)

</details>



## Purpose and Scope

The final stage of the Graphify pipeline is the persistence and transformation of the assembled network graph into formats suitable for both human inspection and automated machine-readable workflows. This stage is coordinated primarily in `graphify/export.py`, which converts the internal `networkx` graph (`G`) into export artifacts optimized for different consumers.

The export architecture targets three main consumers:
1. **AI Agents and Integrations:** Through GraphRAG-compatible JSON files, Markdown wiki entries, and Model Context Protocol (MCP) data structures.
2. **Developers and Analysts:** Via interactive HTML visualizations (`to_html()`), Obsidian vault exports (`to_obsidian()`), collapsible D3 trees (`build_tree()`), and documentation reports.
3. **Graph Databases and Query Engines:** Using Cypher query generation (`to_cypher()`) pushed to Neo4j or FalkorDB backends via `graphify/exporters/graphdb.py`.

Sources: [graphify/export.py:1-28](), [graphify/exporters/html.py:1-12](), [graphify/tree_html.py:187-193]()

---

### System Architecture: Export Pipeline

The following diagram bridges user-facing export commands and environment options (Natural Language/Control Space) with the underlying serialization functions (Code Entity Space) and output files (Artifact Space).

Title: "Export Pipeline Architecture"
```mermaid
graph TD
    subgraph "Natural Language & Control Space"
        CLI["CLI Command: graphify export html"]
        CFG["Env Var: GRAPHIFY_VIZ_NODE_LIMIT"]
    end

    subgraph "Code Entity Space"
        EXP["export.py graphify/export.py"]
        HTML_MOD["html.py graphify/exporters/html.py"]
        BKUP["backup_if_protected() graphify/export.py"]
    end

    subgraph "Artifact Space (graphify-out/)"
        AR1["graph.json graphify-out/graph.json"]
        AR2["graph.html graphify-out/graph.html"]
        AR3["obsidian/ graphify-out/obsidian/"]
    end

    CLI --> EXP
    CFG --> HTML_MOD
    EXP -->|"to_json()"| AR1
    HTML_MOD -->|"to_html()"| AR2
    EXP -->|"to_obsidian()"| AR3
    EXP --> BKUP
```

Sources: [graphify/export.py:1-120](), [graphify/exporters/html.py:1-31](), [tests/test_export.py:15-55]()

---

### Export Formats & Persistence Protection

Graphify supports a comprehensive set of export formats, designed for different consumption scenarios:

| Format            | Description                                                                             | Key Function & Module         |
|-------------------|-----------------------------------------------------------------------------------------|-------------------------------|
| **JSON**          | The core GraphRAG exchange format, emitting a stable, canonicalized `graph.json`.      | `to_json()` [tests/test_export.py:15-21]()        |
| **HTML (vis.js)** | Interactive graph visualization in a self-contained HTML file using `vis.js`.          | `to_html()` [graphify/exporters/html.py:1-12]()   |
| **Tree HTML**     | Collapsible D3-based hierarchical view of the graph, facilitating folder and symbol drill-down. | `build_tree()` [graphify/tree_html.py:187-193]()    |
| **Obsidian Vault**| A full Obsidian vault export of Markdown files for nodes plus an Obsidian Canvas graph. | `to_obsidian()` [tests/test_export.py:8-8]()      |
| **Cypher**        | Cypher scripts to push nodes and edges to Neo4j or FalkorDB graph databases.            | `to_cypher()` [graphify/export.py:1-28]()           |

Before overwriting an existing graph output (especially `graph.json`), Graphify protects valuable semantic enrichments generated by LLMs or human curation. The function `backup_if_protected()` creates date-stamped backups when a `.graphify_semantic_marker` file is present or `.graphify_labels.json` contains custom community labels [graphify/export.py:42-120](). Furthermore, `_BACKUP_ARTIFACTS` ensures sidecars like `manifest.json` and `cost.json` are preserved [graphify/export.py:31-39]().

For detailed coverage of each export format implementation, safety sanitization (such as `_yaml_str()` in [graphify/export.py:148-176]() and script breakout guards in [tests/test_html_script_breakout.py:20-47]()), please see the child page: **[Export Formats](#3.1)**.

Sources: [graphify/export.py:31-120](), [tests/test_export.py:15-55](), [tests/test_html_script_breakout.py:20-47]()

---

### Reports & Work-Memory Reflection

Besides raw graph data, Graphify produces rich human-readable reports and implements a reflective memory system tracking prior knowledge and learning outcomes.

#### Graph Reporting
The module `graphify/report.py` creates `GRAPH_REPORT.md`, summarizing file counts, code tokens, semantic extraction costs, highlighted god nodes, surprising edges, and community statistics.

#### Work-Memory & Reflective Learning
Graphify introduces a work-memory layer, implemented in `graphify/reflect.py`, that monitors history of questions, verdicts on node relevance, and semantic learnings through a learning sidecar.

The following diagram bridges natural language query ingestion and feedback (Natural Language Space) to code entity space analytics and report generation functions:

Title: "Work-Memory and Reflection Flow"
```mermaid
graph LR
    subgraph "Natural Language Space"
        UQ["User Query: How is X used?"]
        OT["Outcome Tag: Useful / Dead-end"]
    end

    subgraph "Code Entity Space"
        MEM["memory/ directory"]
        REF["reflect.py graphify/reflect.py"]
        SIDE[".graphify_learning.json sidecar"]
        REP["report.py graphify/report.py"]
    end

    subgraph "Artifact Space (graphify-out/)"
        RPT["GRAPH_REPORT.md graphify-out/GRAPH_REPORT.md"]
    end

    UQ --> MEM
    OT --> MEM
    MEM --> REF
    REF -->|"aggregate_lessons()"| SIDE
    SIDE -->|"load_learning_for_report()"| REP
    REP -->|"_learning_section()"| RPT
```

For a deep dive into report generation and work-memory architecture, see the child page: **[Report Generation & Work-Memory Reflection](#3.2)**.

Sources: [graphify/export.py:1-28]()

---

### Multi-Repository Graph Merging & Cross-Repo Resolution

In large organizations or multi-repository projects, combining extracted graphs across repositories into a unified global graph is supported via `merge-graphs` tooling, `graphify/global_graph.py`, and cross-repo resolver modules (`cross_repo_calls.py` and `cross_repo_types.py`).

For more details on this merging and cross-resolution strategy, see the child page: **[Multi-Repo Merging & Cross-Repo Resolution](#3.3)**.

Sources: [graphify/export.py:1-28]()

---

### Next Steps

- **[Export Formats](#3.1)** — Detailed specifications and examples of all supported output formats.
- **[Report Generation & Work-Memory Reflection](#3.2)** — Inside the report and learning sidecar systems.
- **[Multi-Repo Merging & Cross-Repo Resolution](#3.3)** — Strategies for combining graphs across multiple repositories.

Sources: [graphify/export.py:1-120]()

---

# Page: Export Formats

# Export Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/export.py](graphify/export.py)
- [graphify/exporters/html.py](graphify/exporters/html.py)
- [graphify/tree_html.py](graphify/tree_html.py)
- [graphify/wiki.py](graphify/wiki.py)
- [tests/test_alias_folding.py](tests/test_alias_folding.py)
- [tests/test_cli_export.py](tests/test_cli_export.py)
- [tests/test_export.py](tests/test_export.py)
- [tests/test_export_path_length.py](tests/test_export_path_length.py)
- [tests/test_html_script_breakout.py](tests/test_html_script_breakout.py)
- [tests/test_html_theme.py](tests/test_html_theme.py)
- [tests/test_lost_saved_semantic_nodes.py](tests/test_lost_saved_semantic_nodes.py)
- [tests/test_tree_html.py](tests/test_tree_html.py)
- [tests/test_wiki.py](tests/test_wiki.py)
- [tests/test_wiki_case_only_relabel.py](tests/test_wiki_case_only_relabel.py)
- [tests/test_wiki_link_filename_parity.py](tests/test_wiki_link_filename_parity.py)

</details>



The purpose and scope of this page is to document all export targets supported by `graphify`. The export pipeline transforms the assembled in-memory `networkx` graph (`G`) into formats optimized for machine-readable storage, interactive visualization, personal knowledge management (Obsidian), graph databases (Neo4j and FalkorDB), GraphML exchange, Mermaid-driven callflow documentation, D3 tree views, and agent-crawlable Markdown wikis.

All persistence and export logic is orchestrated through `graphify/export.py`, delegating to specialized modules under `graphify/exporters/`, `graphify/wiki.py`, `graphify/callflow_html.py`, and `graphify/tree_html.py`.

---

### Export Pipeline Architecture

The export pipeline consumes an assembled `networkx.Graph` (`G`) enriched with community partitioning data and semantic labels, emitting diverse downstream persistence artifacts.

```mermaid
graph TD
    subgraph Graph_Assembly["graphify/build.py"]
        G["networkx.Graph (G)"]
        COMM["Community Map"]
        LABELS[".graphify_labels.json"]
    end

    G -->|"to_json()"| J["graph.json"]
    G -->|"to_html()"| H["graph.html"]
    G -->|"to_obsidian()"| O["Obsidian Vault"]
    G -->|"to_canvas()"| CN["graph.canvas"]
    G -->|"to_cypher()"| C["cypher.txt"]
    G -->|"to_graphml()"| GM["graph.graphml"]
    G -->|"write_callflow_html()"| CF["architecture.html"]
    G -->|"build_tree()"| TR["tree.html"]
    G -->|"to_wiki()"| W["Wiki Markdown Articles"]

    J -.->|"backup_if_protected()"| B["Dated Backup Directory"]

    style J stroke-width:2px
    style B stroke-dasharray:5 5
```

**Legend:**
- `G`: Assembled knowledge graph containing nodes, edges, and hyperedges.
- `COMM`: Community partitioning structure mapping node IDs to integer communities.
- `LABELS`: Curated community titles loaded from `.graphify_labels.json`.

Sources: [graphify/export.py:1-25](), [graphify/export.py:30-47](), [graphify/wiki.py:1-40](), [graphify/callflow_html.py:1-18](), [graphify/tree_html.py:50-80](), [tests/test_export.py:12-75]()

---

## Core Export Formats

### 1. graph.json — Canonical JSON Export with Shrink-Guard

- **Purpose:** Serializes nodes, links, hyperedges, and schema metadata into a stable JSON document.
- **Determinism & Stability:** The serialization enforces a canonical key ordering where `id` leads every node dictionary, and `source` / `target` lead every link dictionary [tests/test_export.py:88-135](). This eliminates spurious git diff churn across builds.
- **Shrink-Guard & Backup Protection:** `backup_if_protected()` snapshots high-value artifacts (`graph.json`, `GRAPH_REPORT.md`, `.graphify_labels.json`, `manifest.json`, etc.) to a dated subfolder under the output directory if the graph contains real LLM token costs (`.graphify_semantic_marker`) or human/skill-curated community labels [graphify/export.py:30-105]().

Sources: [graphify/export.py:25-121](), [tests/test_export.py:15-165]()

---

### 2. Interactive graph.html (vis.js Visualization)

- **Function:** `to_html()` emits a self-contained HTML file rendering the graph using the `vis-network` force-directed layout engine [graphify/exporters/html.py:1-30]().
- **Features:** Dark-themed UI, live search input with autocomplete, node metadata inspector sidebar, and hyperedge rendering via client-side convex hull computation [graphify/exporters/html.py:32-120]().
- **Limits & Safety:** Capped by `_viz_node_limit()` (default 5,000 nodes, or overridden via `GRAPHIFY_VIZ_NODE_LIMIT`) [graphify/exporters/html.py:17-30](). All displayed node labels are sanitized to prevent cross-site scripting (XSS) vulnerabilities.

Sources: [graphify/exporters/html.py:1-129](), [tests/test_export.py:8-8](), [tests/test_cli_export.py:78-125]()

---

### 3. Obsidian Vault & Obsidian Canvas (`to_obsidian`, `to_canvas`)

- **Obsidian Vault (`to_obsidian`):** Generates Markdown notes per community with Obsidian-compatible YAML frontmatter and wikilinks. Community labels are scrubbed via `_obsidian_tag()` to allow Unicode letters/digits, hyphens, and slashes while stripping illegal punctuation [graphify/export.py:122-138](). String properties are escaped via `_yaml_str()` to prevent scalar breakouts [graphify/export.py:148-176]().
- **Obsidian Canvas (`to_canvas`):** Produces a spatial `.canvas` JSON file mapping nodes and markdown notes into visual card nodes.

Sources: [graphify/export.py:122-176](), [tests/test_export.py:8-8](), [tests/test_cli_export.py:130-148]()

---

## Advanced and Database Export Formats

| Export Format | Implementation Function / Module | Description & Key Characteristics |
| -------------- | -------------------------------- | --------------------------------- |
| **Neo4j Cypher Push** | `push_to_neo4j()` [graphify/exporters/graphdb.py:22-101]() | Upserts nodes and relationships directly into a running Neo4j instance using `MERGE`. Automatically creates `IF NOT EXISTS` indexes on `(n.id)` for performance [graphify/exporters/graphdb.py:58-66](); sanitizes labels and relation types to prevent Cypher injection [graphify/exporters/graphdb.py:45-52](). Requires `pip install neo4j`. |
| **FalkorDB Cypher Push** | `push_to_falkordb()` [graphify/exporters/graphdb.py:103-210]() | Pushes graph state to FalkorDB via OpenCypher queries. Connects via the `falkordb` SDK, selects a named graph (`db.select_graph()`), and handles optional authentication [graphify/exporters/graphdb.py:150-163](). |
| **GraphML** | `to_graphml()` [graphify/export.py:1-15]() | Exports a standard XML GraphML file for consumption in Gephi or Cytoscape. |
| **Callflow HTML** | `write_callflow_html()` [graphify/callflow_html.py:3-18]() | Generates a dark-themed HTML report embedding interactive Mermaid.js architecture flowcharts and call detail tables from `graph.json`. |
| **Tree HTML** | `build_tree()` [graphify/tree_html.py:187-196]() | Transforms flat code graphs into a hierarchical JSON tree representing directories and symbols, rendering a collapsible D3 v7 tree (`tree.html`) with truncation guards (`max_children`) [graphify/tree_html.py:28-33](). |
| **Wiki Markdown Articles** | `to_wiki()` [graphify/wiki.py:1-10]() | Generates an agent-crawlable static wiki containing `index.md`, community summaries, audit trails, and "God Node" articles. Uses `_safe_filename()` and `_md_link()` for filename/link parity [graphify/wiki.py:39-97](). |

Sources: [graphify/export.py:1-15](), [graphify/exporters/graphdb.py:22-210](), [graphify/callflow_html.py:1-18](), [graphify/tree_html.py:28-196](), [graphify/wiki.py:1-97]()

---

## Bridging Natural Language to Code Entity Space: Wiki Export

This diagram illustrates how high-level natural language semantics (community labels) map to concrete code entities during wiki generation.

```mermaid
graph LR
    subgraph Natural_Language_Space
        NL_COMM["Community Label: 'Parsing Layer'"]
        NL_DESC["Community Audit Trail & Cohesion Metrics"]
    end

    subgraph Code_Entity_Space
        CE_NODE["Node ID: 'n1' (label: 'parse()')"]
        CE_FILE["Source File: 'parser.py'"]
        CE_COMM["Community ID: 0"]
    end

    NL_COMM -->|"community_labels[0]"| CE_COMM
    CE_COMM -->|"contains"| CE_NODE
    CE_NODE -->|"source_file"| CE_FILE

    subgraph Export_Layer["graphify/wiki.py"]
        E_SAFE["_safe_filename('Parsing Layer') -> 'Parsing_Layer.md'"]
        E_LINK["_md_link('Parsing Layer') -> '[Parsing Layer](Parsing_Layer.md)'"]
    end

    CE_NODE --> E_SAFE --> E_LINK
```

- Natural language labels (e.g., `"Parsing Layer"`) are assigned to community clusters [tests/test_wiki.py:42]().
- The wiki exporter (`graphify/wiki.py`) translates these into file slugs via `_safe_filename()` and relative links via `_md_link()` [graphify/wiki.py:39-96]().

Sources: [graphify/wiki.py:39-96](), [tests/test_wiki.py:29-50]()

---

## Bridging Natural Language to Code Entity Space: Graph Database Push

This diagram demonstrates how semantic graph components and natural language descriptors are translated into structured database nodes and Cypher statements during graph database export.

```mermaid
graph LR
    subgraph Natural_Language_Space
        NL_LABEL["Community Label / File Type: 'Code'"]
        NL_REL["Edge Relation: 'calls'"]
    end

    subgraph Code_Entity_Space
        CE_NODE["Node ID: 'parser.py:parse_tokens'"]
        CE_PROP["Node Properties: {id, community, file_type}"]
        CE_EDGE["Edge: (parser)-(r:CALLS)->(ast)"]
    end

    NL_LABEL -->|"_distinct_node_labels()"| CE_PROP
    NL_REL -->|"_safe_rel()"| CE_EDGE
    CE_PROP -->|"MERGE (n:Code {id: $id})"| DB_NODE[(Neo4j / FalkorDB)]
    CE_EDGE -->|"MERGE (a)-[r:CALLS]->(b)"| DB_EDGE[(Graph Database)]

    subgraph Exporter_Layer["graphify/exporters/graphdb.py"]
        DB_INDEX["CREATE INDEX IF NOT EXISTS FOR (n:Code) ON (n.id)"]
    end

    DB_NODE --> DB_INDEX
```

- Node types and file categories (`file_type`) are sanitized via `_safe_label()` and `_distinct_node_labels()` [graphify/exporters/graphdb.py:9-20,48-52]().
- Relationships are normalized via `_safe_rel()` into uppercase Cypher relationship identifiers [graphify/exporters/graphdb.py:45-46]().
- Performance indexes are applied to `(n.id)` prior to executing `MERGE` upsert queries [graphify/exporters/graphdb.py:58-66]().

Sources: [graphify/exporters/graphdb.py:9-101](), [tests/test_export.py:12-20]()

---

## Key Export Functions and Concepts Reference

| Function / Class | Description | Location / Lines |
| ---------------- | ----------- | ---------------- |
| `to_json()` | Serializes graph collections with canonical sorting and schema versioning [tests/test_export.py:34-135](). | [graphify/export.py:1-25]() |
| `backup_if_protected()` | Snapshots protected semantic or human-curated graph artifacts before overwriting [graphify/export.py:42-104](). | [graphify/export.py:42-121]() |
| `to_html()` | Emits the interactive vis.js force-directed HTML graph visualization [graphify/exporters/html.py:1-30](). | [graphify/exporters/html.py:1-129]() |
| `to_obsidian()` | Exports community notes and frontmatter for Obsidian vaults [graphify/export.py:122-176](). | [graphify/export.py:122-176]() |
| `_obsidian_tag()` | Sanitizes community names into valid Obsidian tags [graphify/export.py:122-138](). | [graphify/export.py:122-138]() |
| `_yaml_str()` | Escapes YAML scalars to prevent frontmatter injection [graphify/export.py:148-176](). | [graphify/export.py:148-176]() |
| `push_to_neo4j()` | Upserts nodes and edges into Neo4j with idempotent Cypher queries [graphify/exporters/graphdb.py:22-101](). | [graphify/exporters/graphdb.py:22-101]() |
| `push_to_falkordb()` | Pushes graph to FalkorDB via OpenCypher [graphify/exporters/graphdb.py:103-210](). | [graphify/exporters/graphdb.py:103-210]() |
| `write_callflow_html()` | Generates architecture HTML reports with Mermaid diagrams [graphify/callflow_html.py:3-18](). | [graphify/callflow_html.py:3-18]() |
| `build_tree()` | Builds a hierarchical directory and symbol tree for D3 rendering [graphify/tree_html.py:187-196](). | [graphify/tree_html.py:187-196]() |
| `to_wiki()` | Generates Wikipedia-style Markdown documentation articles [graphify/wiki.py:1-10](). | [graphify/wiki.py:1-10]() |
| `_safe_filename()` | Produces cross-platform, link-safe filenames for wiki notes [graphify/wiki.py:39-62](). | [graphify/wiki.py:39-62]() |

All file writes across export modules utilize atomic write primitives (`write_text_atomic`, `write_json_atomic`) to guarantee crash safety [graphify/paths.py:20-25]().

Sources: [graphify/export.py:20-176](), [graphify/exporters/graphdb.py:22-210](), [graphify/callflow_html.py:3-18](), [graphify/tree_html.py:28-196](), [graphify/wiki.py:39-62](), [graphify/paths.py:20-25]()

---

# Page: Report Generation & Work-Memory Reflection

# Report Generation & Work-Memory Reflection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/analyze.py](graphify/analyze.py)
- [graphify/reflect.py](graphify/reflect.py)
- [graphify/report.py](graphify/report.py)
- [tests/test_analyze.py](tests/test_analyze.py)
- [tests/test_learning_overlay_input.py](tests/test_learning_overlay_input.py)
- [tests/test_reflect.py](tests/test_reflect.py)
- [tests/test_report.py](tests/test_report.py)
- [tests/test_report_gap_thresholds.py](tests/test_report_gap_thresholds.py)

</details>



The `graphify` system provides a dual-layer approach to project understanding:
- **Structural audit** via `GRAPH_REPORT.md` generated by `graphify/report.py` [graphify/report.py:1-194]().
- **Experiential layer** maintained through the work-memory reflection mechanism implemented in `graphify/reflect.py` [graphify/reflect.py:1-27]().

While the extracted graph captures the code’s factual structure, the reflection system aggregates past human and agent interactions to identify **preferred knowledge sources**, **known dead ends**, and **corrections**, enabling improved future querying and reasoning.

---

## 1. Report Generation (`graphify/report.py`)

`graphify/report.py` produces the Markdown audit trail file `GRAPH_REPORT.md` [graphify/report.py:1-194](). This report summarizes extraction results, graph quality, community structures, notable graph features, and optionally the work-memory lessons derived from prior interactions.

### Core Function: `generate()`

The main entry point is the `generate()` function [graphify/report.py:132-147]() which accepts:
- The assembled NetworkX graph `G`,
- Detected communities and their labels,
- Cohesion scores for communities,
- Community labels,
- Lists of god nodes (highly connected core abstractions),
- Surprising edges,
- Extraction corpus detection results,
- Token cost accounting,
- The root directory path,
- Optionally, suggested questions, minimum community size, built-at commit, learning data, and obsidian flags.

`generate()` builds the report as a series of Markdown sections:

| Section | Content and Purpose |
|---------|---------------------|
| **Header** | Project root label (portable basename without embedding absolute paths) plus generation date [graphify/report.py:9-30, 148]() |
| **Corpus Check** | Summarizes file count, word count, warns if corpus is too small, shows unclassified files for transparency [graphify/report.py:132-157]() |
| **Summary & Statistics** | Counts nodes, edges, isolated nodes, community counts, files, documents, and rationale nodes in the graph [graphify/report.py:132-452]() |
| **Extraction Confidence** | Detailing the fraction of `EXTRACTED`, `INFERRED`, and `AMBIGUOUS` edges with average confidence metric [graphify/report.py:154-157]() |
| **God Nodes** | Lists core "god nodes" — highly connected, essential abstractions discovered by `graphify/analyze.py` [graphify/analyze.py:116-152]() |
| **Surprising Connections** | Highlights edges that cross logical boundaries such as community or file boundaries [graphify/report.py:132-452]() |
| **Communities** | For each community above a minimum size threshold, shows key stats, cohesion scores, and node summaries [graphify/report.py:132-452]() |
| **Ambiguous Edges** | Lists edges with `AMBIGUOUS` confidence to flag extraction uncertainty [graphify/report.py:154-157]() |
| **Knowledge Gaps** | Nodes with low connectivity or no documentation hinting at missing code or documentation, plus dead ends from memory [graphify/report.py:132-452]() |
| **Token Cost Accounting** | Reports input and output token costs for LLM extraction phases [graphify/report.py:56-74]() |
| **Work-Memory Lessons** | Optional section showing preferred sources and query-scoped dead ends, incorporated from `.graphify_learning.json` and memory docs [graphify/report.py:101-130]() |

Sources: [graphify/report.py:1-452]()

### Portable Root Label

To keep the report reproducible across machines and avoid leaking absolute paths into the artifact git history, the project root path is shortened to its basename using `_portable_root_label()`, handling edge cases like trailing slashes or relative paths [graphify/report.py:9-30]().

```python
def _portable_root_label(root: str) -> str:
    # Strips absolute path, returns just the project folder basename.
    ...
```

Sources: [graphify/report.py:9-30]()

### Community Naming and Wiki Linking

Community labels are sanitized into safe filenames and wiki link targets via `_safe_community_name()`, which delegates to `graphify.export._obsidian_safe_stem()` ensuring file-system and markdown link compatibility [graphify/report.py:33-53]().

Sources: [graphify/report.py:33-53]()

### Integration with Work-Memory Reflection

The report optionally includes a **Work-memory lessons** section generated by `_learning_section()` summarizing agent/human verified knowledge states derived from `load_learning_for_report()` (`.graphify_learning.json` sidecar and `memory/` documents), providing a human- and agent-consumable experiential summary [graphify/report.py:76-130]().

Sources: [graphify/report.py:76-130]()

---

## 2. Work-Memory Reflection System (`graphify/reflect.py`)

The work-memory reflection layer captures past agent and user interactions over the knowledge graph and converts them into a deterministic lessons artifact `LESSONS.md` and a JSON sidecar `.graphify_learning.json` [graphify/reflect.py:1-47]().

### Purpose

- Track which nodes have been **preferentially useful** over multiple sessions (“preferred sources”).
- Identify **tentative** or **contested** status nodes based on aggregate feedback.
- Record **known dead ends** — questions leading to no fruitful results.
- Capture **corrections** — where prior answers were corrected by the user.
- Support time-decay to prioritize recent lessons.
- Provide stable, deterministic output for subsequent agent sessions without using LLMs during aggregation.

Sources: [graphify/reflect.py:1-27]()

### Data Flow Overview (Natural Language to Code Entity Space)

Title: "Natural Language to Code Entity Space Data Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["MemoryDocMarkdown"] -->|"parse_memory_doc()"| B["OutcomeTagAndQuestion"]
        B -->|"YAMLFrontmatter"| C["source_nodes"]
    end

    subgraph "CodeEntitySpace"
        C -->|"aggregate_lessons()"| D["TimeDecayedScoringEngine"]
        D -->|"reflect()"| E["NodeVerdictsPreferredTentativeContested"]
    end

    subgraph "PersistenceLayer"
        E -->|"write_json()"| F[".graphify_learning.json"]
        E -->|"render_markdown()"| G["LESSONS.md"]
    end
```
*Figure 1: Bridging Natural Language interaction logs to Code Entity Space scoring and reflections.*

Sources: [graphify/reflect.py:104-180](), [graphify/reflect.py:780-860]()

- **Memory docs**: Each query and its result are saved as Markdown files with YAML frontmatter, recording question, outcome (e.g. `useful`), source nodes, and timestamps [graphify/reflect.py:104-131]().
- `parse_memory_doc()` extracts these fields deterministically [graphify/reflect.py:104-131]().
- `load_memory_docs()` loads and sorts these docs [graphify/reflect.py:133-156]().
- `aggregate_lessons()` scores each node using time-decayed signed values per observation [graphify/reflect.py:152-180]().
- `reflect()` writes the aggregated lessons as a sidecar JSON and renders `LESSONS.md` grouped optionally by community labels [graphify/reflect.py:780-860]().

Sources: [graphify/reflect.py:104-180](), [graphify/reflect.py:780-860]()

### Time-Decayed Scoring

Each node’s score is computed as a sum over all interactions:
- Positive weights for `useful` outcomes.
- Negative weights for `dead_end` or `corrected` outcomes.
- Weights decay exponentially by age, defined by half-life in days (`_DEFAULT_HALF_LIFE_DAYS = 30.0`) [graphify/reflect.py:50-53]().
- Scores are rounded using `_SCORE_NDIGITS` to maintain stable ordering across platforms [graphify/reflect.py:54-56]().

The scoring function ensures that:
- Fresh dead-ends overshadow old useful marks.
- Nodes need more than one corroboration (distinct useful interactions) (`_DEFAULT_MIN_CORROBORATION = 2`) to be **preferred** [graphify/reflect.py:50-53]().

Sources: [graphify/reflect.py:50-56]()

### Node Verdicts Explained

| Verdict       | Condition                                                                                                         | Description                         |
|---------------|-------------------------------------------------------------------------------------------------------------------|-----------------------------------|
| **Preferred** | Positive score, uses count ≥ `_DEFAULT_MIN_CORROBORATION` (default 2) [graphify/reflect.py:50-53]()             | Trusted, corroborated sources     |
| **Tentative** | Positive score, but uses count < min corroboration                                                               | Seen useful, but not fully trusted|
| **Contested** | Mixed or contradictory signals detected (e.g. both positive and negative outcomes), recency breaks ties          | Conflicting evidence, unstable    |
| **Dead End**  | Explicit queries marked as `dead_end`; nodes to avoid                                                             | Known unproductive paths          |
| **Stale**     | Recorded lessons with code fingerprint changed since record (lesson possibly invalid) [graphify/reflect.py:1-47]()  | Indicates need for re-verification|

The verdicts are used to generate clear guidance in `LESSONS.md` and to mark nodes in `GRAPH_REPORT.md` as `_(code changed — re-verify)_` where appropriate [graphify/report.py:121]().

Sources: [graphify/report.py:101-130](), [graphify/reflect.py:1-47]()

### Aggregation and Grouping

If the graph and community labels are available, `reflect.py` groups preferred, contested, and tentative nodes by community to make the lessons organized and meaningful. If no graph is available, it falls back to a flat list [graphify/reflect.py:1-166]().

Sources: [graphify/reflect.py:1-166]()

### Summary Diagram: Work-Memory Artifacts Ecosystem

Title: "Work-Memory Artifacts Ecosystem"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        M["memory_dir/*.md"] -->|"load_memory_docs()"| REFLECT["graphify.reflect"]
    end

    subgraph "CodeEntitySpace"
        G["graph.json"] --> REFLECT
        COMM["CommunityLabels"] --> REFLECT
        REFLECT --> LS[".graphify_learning.json"]
        REFLECT --> LESSONS["LESSONS.md"]
    end

    subgraph "ReportingSpace"
        LS --> REPORT["graphify.report"]
        M --> REPORT
        REPORT --> GR["GRAPH_REPORT.md"]
    end
```
*Figure 2: Comprehensive mapping of natural language memory files and code entity graphs into final report generation artifacts.*

Sources: [graphify/report.py:76-130](), [graphify/reflect.py:1-166]()

---

## 3. Key Functions and Classes (Summary)

| File / Line Range                | Symbol / Function                | Description                                                                              |
|---------------------------------|--------------------------------|------------------------------------------------------------------------------------------|
| `graphify/report.py:132-453`     | `generate()`                   | Main function producing `GRAPH_REPORT.md`, integrating graph data and learning overlay  |
| `graphify/report.py:76-99`       | `load_learning_for_report()`    | Loads `.graphify_learning.json` and aggregates query dead ends from memory docs          |
| `graphify/report.py:101-130`     | `_learning_section()`           | Appends the work-memory lessons section to the generated report                          |
| `graphify/reflect.py:104-131`    | `parse_memory_doc(text)`        | Parses YAML frontmatter from memory doc Markdown files                                  |
| `graphify/reflect.py:133-156`    | `load_memory_docs(memory_dir)`  | Loads and sorts all memory docs for aggregation                                         |
| `graphify/reflect.py:152-180`    | `aggregate_lessons(docs, now)`  | Aggregates node-level scores from memory docs, applies time decay and categorizes verdicts |
| `graphify/reflect.py:780-860`    | `reflect(graph_path)`            | Top-level function: loads graph/communities, aggregates lessons, writes sidecar and `LESSONS.md` |

Sources: [graphify/report.py:76-130,132-452](), [graphify/reflect.py:104-180, 780-860]()

---

# Page: Multi-Repo Merging & Cross-Repo Resolution

# Multi-Repo Merging & Cross-Repo Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/cross_repo_calls.py](graphify/cross_repo_calls.py)
- [graphify/cross_repo_types.py](graphify/cross_repo_types.py)
- [graphify/global_graph.py](graphify/global_graph.py)
- [tests/test_cpp_conditional_initializers.py](tests/test_cpp_conditional_initializers.py)
- [tests/test_cpp_template_members.py](tests/test_cpp_template_members.py)
- [tests/test_cross_repo_external_call_guards.py](tests/test_cross_repo_external_call_guards.py)
- [tests/test_cross_repo_member_calls.py](tests/test_cross_repo_member_calls.py)
- [tests/test_cross_repo_shared_types.py](tests/test_cross_repo_shared_types.py)
- [tests/test_global_graph.py](tests/test_global_graph.py)
- [tests/test_global_manifest_shape.py](tests/test_global_manifest_shape.py)
- [tests/test_inferred_confidence_rubric.py](tests/test_inferred_confidence_rubric.py)
- [tests/test_merge_graphs_cli.py](tests/test_merge_graphs_cli.py)
- [tests/test_parked_call_site_file.py](tests/test_parked_call_site_file.py)
- [tests/test_php_object_creation.py](tests/test_php_object_creation.py)
- [tests/test_php_receiver_member_calls.py](tests/test_php_receiver_member_calls.py)
- [tests/test_php_static_call_resolution.py](tests/test_php_static_call_resolution.py)
- [tests/test_swift_cross_file_calls.py](tests/test_swift_cross_file_calls.py)
- [tests/test_ts_receiver_member_calls.py](tests/test_ts_receiver_member_calls.py)

</details>



This page covers the technical implementation of multi-repo graph composition and cross-repository resolution within *graphify*. It details how per-repository graphs (`graph.json`) are combined via the `merge-graphs` CLI command and `graphify/global_graph.py`, how global manifests and corrupted state are handled, and how cross-boundary relationships (such as member calls via `graphify/cross_repo_calls.py` and shared type contracts via `graphify/cross_repo_types.py`) are stitched together into a cohesive global graph.

---

## 3.3.1 Overview

When analyzing multi-repository software systems, each repository produces an isolated code graph. A naive merge encounters several failure modes:
- Node identifier collisions across repositories.
- Disagreements on graph topology flags (directed vs. undirected vs. multigraph).
- Reversed edge directions during networkx serialization/deserialization.
- Severed call chains and type relationships that cross repository boundaries.

*Graphify* addresses these challenges through repo-prefix isolation, deterministic pruning, and multi-pass resolution logic implemented across `graphify/global_graph.py`, `graphify/cross_repo_calls.py`, and `graphify/cross_repo_types.py`.

Sources: `[graphify/global_graph.py:1-94]()`, `[graphify/cross_repo_calls.py:1-27]()`

---

## 3.3.2 Merging Per-Repo Graphs & Global Manifest Management

### Implementation Mechanics

Per-repo graphs are loaded from `graphify-out/graph.json` files. The `merge-graphs` CLI command and `global_add()` function in `graphify/global_graph.py` execute the following pipeline:
1. **Manifest Recovery**: `_load_manifest()` reads `~/.graphify/global-manifest.json`, automatically backing up corrupted root JSON shapes while isolating and dropping malformed individual repo entries without discarding the entire manifest (`#5020`) `[graphify/global_graph.py:15-58]()`, `[tests/test_global_manifest_shape.py:10-44]()`.
2. **Normalization**: Input graphs with conflicting `directed` or `multigraph` settings are normalized into a unified undirected simple graph before composition `[tests/test_merge_graphs_cli.py:31-49]()`.
3. **Prefixing**: Node IDs are prefixed with a repo tag (e.g., `repo1::node_id`) via `prefix_graph_for_global()` to prevent collisions `[graphify/global_graph.py:139]()`, `[tests/test_global_graph.py:40-82]()`. Distinct or same-named repository directories are disambiguated via `distinct_repo_tags()` to prevent accidental merging of unrelated entities `[tests/test_merge_graphs_cli.py:51-95]()`.
4. **Direction Preservation**: Edge directionality markers (`_src` and `_tgt`) are updated during prefixing to ensure import relations (e.g., `imports_from`) do not invert due to node re-indexing `[tests/test_merge_graphs_cli.py:97-158]()`, `[tests/test_global_graph.py:69-82]()`.
5. **Pruning Stale Data**: When updating an existing global graph, `prune_repo_from_graph()` removes all nodes previously associated with the given `repo_tag` `[graphify/global_graph.py:143]()`, `[tests/test_global_graph.py:117-136]()`.
6. **External Node Dedup**: Sourceless external library nodes are deduplicated by their `label` to avoid redundancy across repositories `[graphify/global_graph.py:145-157]()`.

### Key Functions in `global_graph.py`

- `_load_global_graph()` / `_save_global_graph()`: Manage reading and writing the persistent global graph at `~/.graphify/global-graph.json` using atomic file writes (`write_json_atomic`) and file size cap enforcement (`check_graph_file_size_cap`) `[graphify/global_graph.py:67-89]()`.
- `global_add(source_path: Path, repo_tag: str) -> dict`: Orchestrates loading, hashing (`_file_hash`), prefixing, pruning, composing, and cross-repo call linking `[graphify/global_graph.py:97-168]()`.

### Diagram: Global Graph Composition Pipeline

Title: "Global Graph Composition Pipeline"

```mermaid
flowchart TD
  PerRepoJson["PerRepoGraphJson"] -->|CalledByGlobalAdd| LoadGraph["_load_global_graph()"]
  LoadGraph --> Prefix["prefix_graph_for_global()"]
  Prefix --> Prune["prune_repo_from_graph()"]
  Prune --> Dedup["ExternalNodeDedupByLabel"]
  Dedup --> Compose["nx.GraphComposition"]
  Compose --> LinkCalls["link_cross_repo_member_calls()"]
  LinkCalls --> SaveGraph["_save_global_graph()"]

  style PerRepoJson fill:#ffffff,stroke:#000,stroke-width:1px
  style SaveGraph fill:#ffffff,stroke:#000,stroke-width:1px
```

Sources: `[graphify/global_graph.py:15-168]`, `[tests/test_merge_graphs_cli.py:31-158]`, `[tests/test_global_graph.py:40-136]`, `[tests/test_global_manifest_shape.py:10-44]()`

---

## 3.3.3 Cross-Repository Member Call Stitching (`cross_repo_calls.py`)

### Problem & Solution

Member calls crossing repository boundaries (e.g., `obj.method()` where `obj`'s class lives in another repository) cannot be fully resolved at single-repo extraction time. Extractors park these unresolved calls in caller node metadata under `metadata.unresolved_calls` `[graphify/cross_repo_calls.py:1-27,37-38]()`. 

The `link_cross_repo_member_calls()` function in `graphify/cross_repo_calls.py` reads these parked entries after graph composition and emits `calls` edges when the receiver type resolves to exactly one unambiguous declaration in another repository, respecting the single-definition guard and language suffix checks (`_LANG_SUFFIXES`) `[graphify/cross_repo_calls.py:44-58,109-150]()`, `[tests/test_cross_repo_member_calls.py:95-152]()`.

### Key Functions in `cross_repo_calls.py`

- `_drop_previous_output(merged: nx.Graph)`: Clears stale cross-repo call edges marked with `CROSS_REPO_CALL_MARKER = "_cross_repo_call"` to ensure idempotency during incremental `global add` operations `[graphify/cross_repo_calls.py:37,97-107]()`.
- `_index_declarations(merged: nx.Graph)`: Indexes sourced type declarations (`_callable_class=True`) by bare identifier name via `_key()` normalization `[graphify/cross_repo_calls.py:71-124]()`.
- `_index_members(merged: nx.Graph, type_ids: set)`: Maps class/type owners to their member methods across `method` (and C++ `defines`) relations `[graphify/cross_repo_calls.py:126-150]()`.
- `link_cross_repo_member_calls(merged: nx.Graph) -> int`: Iterates over parked calls, matches receiver types across repos, and adds validated `calls` edges with `INFERRED` confidence and context metadata `[graphify/cross_repo_calls.py:1-150]()`.

### Diagram: Cross-Repo Call Resolution Workflow

Title: "Cross-Repo Call Resolution Workflow"

```mermaid
flowchart TD
  ParkedNode["UnresolvedCallsNode"] -->|ReadByLinkCalls| ParseParked["_parked_entries()"]
  ParseParked --> IndexDecl["_index_declarations()"]
  IndexDecl --> CheckMatch{"SingleMatchingDeclaration?"}
  CheckMatch -- "Yes" --> IndexMember["_index_members()"]
  IndexMember --> AddEdge["EmitCallsEdgeWithMarker"]
  CheckMatch -- "No" --> Skip["SkipAmbiguousOrAbsent"]

  style ParkedNode fill:#ffffff,stroke:#000,stroke-width:1px
  style AddEdge fill:#ffffff,stroke:#000,stroke-width:1px
```

Sources: `[graphify/cross_repo_calls.py:37-150]`, `[tests/test_cross_repo_member_calls.py:95-152]()`

---

## 3.3.4 Cross-Repository Shared Type Declaration Stitching (`cross_repo_types.py`)

### Implementation Mechanics

Services frequently share message contracts, DTOs, or event types declared independently across repositories. Because node IDs are repo-prefixed, these contracts arrive as separate nodes. 

The `link_shared_type_declarations()` function in `graphify/cross_repo_types.py` inspects all type declaration nodes (`_callable_class=True`), groups them by `(namespace, label)`, and inserts a `same_type_as` edge between pairs spanning distinct repositories `[tests/test_cross_repo_shared_types.py:26-71]()`.

### Key Functions in `cross_repo_types.py`

- `link_shared_type_declarations(merged: nx.Graph) -> int`: Groups sourced type nodes by namespace and name. If a group contains declarations from two or more distinct repositories, pairwise `same_type_as` edges (confidence `INFERRED`, score `0.85`) are added without modifying node bodies or hiding individual repo provenance `[tests/test_cross_repo_shared_types.py:60-71]()`.

Sources: `[graphify/cross_repo_types.py:1-75]`, `[tests/test_cross_repo_shared_types.py:26-146]()`

---

## 3.3.5 Important Classes/Functions Reference Table

| Component | Responsibility | Location and Lines |
| :--- | :--- | :--- |
| `global_add()` | Adds or updates a repository graph in the global store, handling prefixing, pruning, and linking. | `[graphify/global_graph.py:97-168]()` |
| `_load_global_graph()`, `_save_global_graph()` | Load and persist the global NetworkX graph using atomic JSON serialization and size caps. | `[graphify/global_graph.py:67-89]()` |
| `_load_manifest()` | Loads global repo manifest and safely backs up corrupted files or isolates malformed entries. | `[graphify/global_graph.py:15-58]()` |
| `link_cross_repo_member_calls()` | Resolves parked unresolved calls across repository boundaries and emits `calls` edges. | `[graphify/cross_repo_calls.py:1-150]()` |
| `link_shared_type_declarations()` | Connects identically named and namespaced type declarations across repos with `same_type_as` edges. | `[tests/test_cross_repo_shared_types.py:26-71]()` |
| `prefix_graph_for_global()` | Prefixes node IDs with repo tags and adjusts directional edge attributes. | `[tests/test_global_graph.py:40-82]()` |
| `prune_repo_from_graph()` | Removes stale nodes associated with a given repo tag from the graph. | `[tests/test_global_graph.py:117-136]()` |

Sources: `[graphify/global_graph.py:15-168]`, `[graphify/cross_repo_calls.py:1-150]`, `[tests/test_global_graph.py:40-136]`, `[tests/test_cross_repo_shared_types.py:26-71]()`

---

# Page: Querying & Serving the Graph

# Querying & Serving the Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/cli.py](graphify/cli.py)
- [graphify/rcfile.py](graphify/rcfile.py)
- [graphify/serve.py](graphify/serve.py)
- [tests/bench_query_scoring.py](tests/bench_query_scoring.py)
- [tests/test_cli_help.py](tests/test_cli_help.py)
- [tests/test_explain_cli.py](tests/test_explain_cli.py)
- [tests/test_explain_same_file_tie.py](tests/test_explain_same_file_tie.py)
- [tests/test_language_overrides.py](tests/test_language_overrides.py)
- [tests/test_lookup_exit_codes.py](tests/test_lookup_exit_codes.py)
- [tests/test_path_cli.py](tests/test_path_cli.py)
- [tests/test_query_cli.py](tests/test_query_cli.py)
- [tests/test_query_source_first.py](tests/test_query_source_first.py)
- [tests/test_serve.py](tests/test_serve.py)
- [tests/test_workers_by_work_size.py](tests/test_workers_by_work_size.py)

</details>



## Purpose and Scope

This section provides a high-level overview of how the constructed knowledge graph is interactively queried and served to AI agents and development workflows [graphify/serve.py:1-16](). Graphify features a layered serving architecture that connects the **Code Entity Space** represented by the graph (`graph.json`) to the **Natural Language Space** of AI assistant queries and developer prompts [graphify/cli.py:33-44](). It encompasses a Model Context Protocol (MCP) server [graphify/serve.py:1-16](), an interactive query engine, and specialized modules for PR impact analysis and upstream traversal [graphify/affected.py:12-32]().

As a parent page, this section introduces the core architectural concepts at a high level. For exhaustive technical specifications, algorithms, and parameter tunings, refer to the designated child pages.

Sources:
- `graphify/serve.py:1-16`
- `graphify/cli.py:33-44`
- `graphify/affected.py:12-32`

---

## Interaction Architecture

The core serving layer bridges conceptual user intent with structured program semantics by translating everyday questions into precise graph traversals:

- **Natural Language Space**: Where developers or AI agents (such as Claude via `serve.py`) pose queries through CLI commands (`graphify query`, `graphify explain`, `graphify path`) or tool results [graphify/cli.py:33-44]().
- **Code Entity Space**: The underlying network structure (`networkx` graph loaded from `graph.json`), containing nodes (functions, classes, files) and edges (`calls`, `imports`, `inheritance`) [graphify/serve.py:83-86]().

Graphify executes tokenization (`graphify/serve.py:_search_tokens`) and ranking (`graphify/serve.py:_score_query`), mapping natural language terms onto graph nodes via a trigram index (`graphify/serve.py:_get_trigram_index`) and IDF-based scoring [tests/bench_query_scoring.py:41-48](). Graph traversal functions (`_bfs`, `_dfs`) then extract relevant subgraphs to provide focused context back to the requester [tests/test_serve.py:21-41]().

Title: "Natural Language to Code Entity Mapping Flow"
```mermaid
graph TD
  subgraph "Natural-Language-Space"
    UserQuestion["User Question"]
    AIAgent["AI Agent via graphify/serve.py"]
  end

  subgraph "Serving-Layer-graphify-serve-py"
    SearchTokens["_search_tokens()"]
    ScoreQuery["_score_query()"]
    GetTrigramIndex["_get_trigram_index()"]
    TraverseGraph["_bfs() or _dfs()"]
  end

  subgraph "Code-Entity-Space-graph-json"
    Graph["nx.Graph graph.json"]
    Nodes["Nodes (Functions/Classes/Files)"]
    Edges["Edges (calls, imports, inherits)"]
  end

  UserQuestion --> AIAgent
  AIAgent -- "query_graph tool" --> SearchTokens
  SearchTokens -- "Tokenized keywords" --> ScoreQuery
  ScoreQuery -- "IDF weighting & trigram filtering" --> GetTrigramIndex
  GetTrigramIndex -- "Filtered candidates" --> Nodes
  Nodes -- "Related edges" --> Edges
  Edges -- "Graph traversal" --> TraverseGraph
  TraverseGraph -- "Context text" --> AIAgent
  AIAgent -- "Answer" --> UserQuestion
```

Sources:
- `graphify/serve.py:1-16`
- `graphify/cli.py:33-44`
- `tests/bench_query_scoring.py:41-48`
- `tests/test_serve.py:21-41`

---

## MCP Server & Query Engine

At the center of graph querying is the **Model Context Protocol (MCP)** stdio server (`graphify/serve.py`), which exposes graph query tools directly to AI assistants [graphify/serve.py:1-16](). The server loads and caches parsed graphs in a thread-safe `_GraphContextCache` containing a pinned default project graph alongside an LRU cache of multi-project contexts [graphify/serve.py:141-158]().

Queries are processed using advanced scoring techniques, including trigram pre-filtering, Inverse Document Frequency (IDF) term weighting, source-first node demotion rules, and contextual filters [tests/bench_query_scoring.py:41-48](). Additionally, the system incorporates a learning overlay sidecar that annotates nodes with historical utility metrics and validation verdicts [graphify/serve.py:95-99]().

**For details on MCP tools, trigram indexing, IDF scoring, BFS/DFS traversal mechanics, hub thresholds, context filters, query logging, and the learning overlay, see the child page [MCP Server & Query Engine](#4.1).**

Sources:
- `graphify/serve.py:1-16`
- `graphify/serve.py:95-99`
- `graphify/serve.py:141-158`
- `tests/bench_query_scoring.py:41-48`

---

## PR Triage & Affected Node Analysis

Graphify extends its serving infrastructure to support software development workflows by analyzing the upstream impact of proposed code changes via `graphify/prs.py` and `graphify/affected.py` [graphify/affected.py:12-32](). 

Title: "PR Impact Analysis Flow"
```mermaid
graph LR
  subgraph "Git-Space"
    GitDiff["git diff (changed files)"]
  end

  subgraph "Analysis-Engine-graphify-affected-py"
    ResolveSeed["resolve_seed()"]
    AffectedNodes["affected_nodes()"]
  end

  subgraph "Code-Entity-Space"
    TargetNode["Target Modified Node"]
    UpstreamCallers["Upstream Affected Callers"]
  end

  GitDiff --> ResolveSeed
  ResolveSeed -- "Find graph node for modified file/function" --> TargetNode
  TargetNode -- "Reverse dependency traversal" --> AffectedNodes
  AffectedNodes -- "Affected callers and dependents" --> UpstreamCallers
```

Key capabilities include seed resolution (`resolve_seed()`) to map file paths or symbols to canonical graph nodes, recursive upstream dependency traversal (`affected_nodes()`) across relations like `calls`, `imports`, and `requires`, and dashboard-level triage ranking for conflict detection and blast radius estimation [graphify/affected.py:12-183]().

**For a deep dive on blast radius algorithms, upstream code traversal, community impact metrics, and triage ranking dashboards, see the child page [PR Triage & Affected Node Analysis](#4.2).**

Sources:
- `graphify/affected.py:12-32`
- `graphify/affected.py:138-183`

---

# Summary Diagram: Natural Language Query to Code Entity Interaction

This diagram illustrates how natural language queries and git diff changes converge onto the underlying graph structure to serve AI agents and developers.

Title: "Querying and Serving Architecture Overview"
```mermaid
graph TD
  NL[/"Natural Language Query"/]
  AI[/"AI Agent Interface"/]

  MCPServer["graphify/serve.py MCP Server & Query Engine"]
  GraphDB["graph.json as nx.Graph"]
  PRModules["graphify/prs.py & graphify/affected.py Impact Analysis"]

  NL --> AI
  AI --> MCPServer
  MCPServer --> GraphDB
  PRModules --> GraphDB
  AI --> PRModules
  PRModules --> AI
```

Sources:
- `graphify/serve.py:1-16`
- `graphify/affected.py:12-32`

---

# Link to Child Pages

- **[MCP Server & Query Engine](#4.1)** — Deep dive into `serve.py`: MCP tools, trigram index, IDF scoring, BFS/DFS traversal, hub threshold, context filters, query logging, learning overlay.
- **[PR Triage & Affected Node Analysis](#4.2)** — `graphify/prs.py` graph-aware PR dashboard (blast radius, community impact, conflict detection, triage ranking) and `affected.py` upstream traversal.

---

# References

- `graphify/serve.py`
- `graphify/cli.py`
- `graphify/affected.py`
- `tests/test_serve.py`
- `tests/test_serve_http.py`
- `tests/bench_query_scoring.py`
- `tests/test_affected_cli.py`

---

# Page: MCP Server & Query Engine

# MCP Server & Query Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [graphify/benchmark.py](graphify/benchmark.py)
- [graphify/cli.py](graphify/cli.py)
- [graphify/serve.py](graphify/serve.py)
- [tests/bench_query_scoring.py](tests/bench_query_scoring.py)
- [tests/test_benchmark.py](tests/test_benchmark.py)
- [tests/test_benchmark_real_query.py](tests/test_benchmark_real_query.py)
- [tests/test_explain_cli.py](tests/test_explain_cli.py)
- [tests/test_explain_same_file_tie.py](tests/test_explain_same_file_tie.py)
- [tests/test_lookup_exit_codes.py](tests/test_lookup_exit_codes.py)
- [tests/test_path_cli.py](tests/test_path_cli.py)
- [tests/test_serve.py](tests/test_serve.py)
- [tests/test_serve_http.py](tests/test_serve_http.py)

</details>



The **Model Context Protocol (MCP)** server and its accompanying query engine form the core interactive layer to query, explore, and contextualize the knowledge graph produced by Graphify [graphify/serve.py:1-16](). Its main responsibilities include handling natural language queries, identifying relevant graph nodes via character trigram indexing and IDF scoring, performing BFS/DFS graph traversals, respecting hub thresholds and context filters, enforcing project-level configuration defaults via `.graphifyrc`, and surfacing agent learning overlays [graphify/serve.py:44-90](), [graphify/rcfile.py:1-11]().

This page provides a comprehensive technical deep dive into `graphify/serve.py`, `graphify/benchmark.py`, and `graphify/rcfile.py`, detailing MCP tool execution, scoring mechanics, caching strategies, and transport security.

---

## Architecture Overview and Data Flow

The MCP server accepts structured queries from AI assistants and translates natural language questions into precise graph traversals and summaries. It supports two primary transports:

- **Standard I/O (stdio)**: Designed for direct CLI or agent process integration [graphify/serve.py:1]() [tests/test_serve_http.py:4-5]().
- **HTTP Transport**: A Starlette-based ASGI server supporting Streamable HTTP / SSE transports [tests/test_serve_http.py:1-5]().

### Diagram: Natural Language Space to Code Entity Space Data Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["UserQuery: 'what calls extract()'"] --> MCPServer["MCPServer: serve.py"]
    end

    subgraph "QueryAndTraversalEngine"
        MCPServer --> ScoreQuery["_score_query(G, terms)"]
        ScoreQuery --> TrigramIndex["_get_trigram_index(G)"]
        ScoreQuery --> IDF["IDF Scoring & _score_nodes()"]
        IDF --> PickSeeds["_pick_seeds()"]
        PickSeeds --> Traversal["_bfs() / _dfs()"]
    end

    subgraph "CodeEntitySpace"
        GraphJSON["graph.json on disk"] --> LoadGraph["_load_graph(path)"]
        LoadGraph --> NXGraph["nx.Graph instance"]
        NXGraph -.-> LearningOverlay["_learning_overlay (.graphify_learning.json)"]
        Traversal --> NXGraph
    end

    TrigramIndex -- "prunes candidate nids" --> NXGraph
    Traversal -- "traverses edges relation=calls" --> NXGraph
    LearningOverlay -- "annotates NODE lines" --> MCPServer
```
Sources: [graphify/serve.py:44-155](), [tests/test_serve.py:12-40]()

---

## MCP Server: Loading and Managing Graph Contexts

The server maintains project graph contexts via a thread-safe LRU cache (`_GraphContextCache`) to handle multiple loaded graphs efficiently without reloading from disk on every invocation [graphify/serve.py:124-160]().

### Graph Loading (`_read_graph` / `_load_graph`)

- Resolves and validates filesystem paths, ensuring files end with `.json` [graphify/serve.py:45-51]().
- Enforces file size limits via `check_graph_file_size_cap` to protect memory [graphify/serve.py:54]().
- Loads graph data into NetworkX using `json_graph.node_link_graph` with normalized edge representation (`links` / `edges`) [graphify/serve.py:83-85]().
- Forces internal `directed: True` semantics while preserving logical on-disk direction flags (`_logical_directed`) [graphify/serve.py:63-64]().
- Attaches the work-memory sidecar (`_learning_overlay`) by calling `load_learning_overlay` [graphify/serve.py:95-99]().

```python
def _load_graph(graph_path: str) -> nx.Graph:
    try:
        return _read_graph(graph_path)
    except json.JSONDecodeError as exc:
        ...
```
Sources: [graphify/serve.py:44-112]()

### Context Cache (`_GraphContextCache`)

- Capacity is bounded by `GRAPHIFY_MAX_CONTEXTS` (default 8, minimum 1) [graphify/serve.py:124-138]().
- Thread-safe caching using `threading.Lock` [graphify/serve.py:148]().
- Pre-warms the trigram index upon loading so initial queries incur no cold-start index build penalty [graphify/serve.py:141-160]().

Sources: [graphify/serve.py:124-160]()

---

## Query Tools & Scoring Engine

The MCP server exposes search, explanation, and path-finding tools backed by an optimized scoring and trigram candidate selection pipeline.

### Query Tools Overview

| Tool Name | Handler / Function | Description |
| :--- | :--- | :--- |
| `query_graph` | `_query_graph_text` | Natural language text search over graph nodes, returning Markdown summaries. |
| `get_node` | `_find_node` | Detailed metadata and neighbor listing for a specific node ID or label. |
| `shortest_path` | `_shortest_path_text` | Finds directed/undirected dependency chains between two entities. |

### Scoring & IDF Ranking

Nodes are ranked against query terms using Inverse Document Frequency (IDF) scoring combined with multi-tier bonuses:
- **Exact Label Match**: Boosted via `_EXACT_MATCH_BONUS` when a node label matches query terms [tests/test_serve.py:19]().
- **Source File Match**: Boosted via `_SOURCE_MATCH_BONUS` when path fragments match [tests/test_serve.py:20]().
- **Multi-Term Coverage**: Multiplied by squared term coverage to prevent single generic word matches (e.g., `list()`) from outranking multi-term queries [tests/test_serve.py:139-151]().

### Trigram Indexing

`_get_trigram_index(G)` builds or retrieves a cached character trigram mapping (`str -> set[node_id]`) attached to `G.graph["_trigram_index"]`. This enables sub-linear candidate pruning before full scoring [graphify/serve.py:27]().

Sources: [tests/bench_query_scoring.py:1-50](), [tests/test_serve.py:12-176]()

---

## Graph Traversals & Context Filters

Neighborhood exploration uses Breadth-First Search (`_bfs`) and Depth-First Search (`_dfs`) starting from resolved seed nodes [tests/test_serve.py:22-23]().

### Traversal Controls & Hub Thresholds
- **Hub Threshold**: High-degree nodes (hubs) are throttled or truncated during expansion to prevent output explosion and context window exhaustion [tests/test_explain_cli.py:155-159]().
- **Context Filters**: Traversals accept edge relation filters (`calls`, `imports`, `references`, etc.) either explicitly specified or inferred from query semantics (`_infer_context_filters`) [tests/test_serve.py:29-30]().

### Diagram: Query Engine Execution Pipeline

```mermaid
graph LR
    UserQ["UserQuery terms"] --> Tokenize["_query_terms()"]
    Tokenize --> Trigram["_trigram_candidates()"]
    Trigram --> Score["_score_query() / _score_nodes()"]
    Score --> Pick["_pick_seeds()"]
    Pick --> Trav["_bfs() or _dfs() traversal"]
    Trav --> Filter["_filter_graph_by_context()"]
    Filter --> Output["Formatted Markdown Summary"]
```
Sources: [graphify/serve.py:1-16](), [tests/test_serve.py:12-40]()

---

## Learning Overlay Integration

The server loads a work-memory sidecar (`.graphify_learning.json`) representing the learning overlay [graphify/serve.py:95-99](). 
- Annotates node explanations (`explain`) with status labels such as `preferred`, `contested`, or `stale` [tests/test_explain_cli.py:119-144]().
- Tracks usage scores and agent feedback verdicts, guiding future agent interactions toward validated code paths [tests/test_explain_cli.py:119-144]().

Sources: [graphify/serve.py:95-99](), [tests/test_explain_cli.py:119-144]()

---

## Query Logging

Graphify provides opt-in, fail-silent JSONL query logging via `graphify/querylog.py` [graphify/querylog.py:1-80]().

- **Opt-in Only**: Disabled by default to protect proprietary query contents. Enabled via `GRAPHIFY_QUERY_LOG=<path>` or `GRAPHIFY_QUERY_LOG_ENABLE=1` (logging to `~/.cache/graphify-queries.log`) [graphify/querylog.py:15-32]().
- **Fail-Silent**: Exceptions during log writing are caught silently to prevent server downtime [graphify/querylog.py:53-80]().
- **Captured Fields**: Records timestamp (`ts`), kind (`query`, `mcp_query`), question, corpus path, nodes returned, and execution duration [graphify/querylog.py:60-75]().

Sources: [graphify/querylog.py:1-80](), [tests/test_querylog.py:1-190]()

---

## HTTP Transport & Security

The MCP server can also serve requests over HTTP via Starlette [tests/test_serve_http.py:1-25]().

- **Authentication**: Supports bearer tokens (`Authorization: Bearer <token>`) and custom headers (`X-API-Key`) [tests/test_serve_http.py:81-122]().
- **Host Security**: Enforces DNS-rebinding guardrails (defaulting to `127.0.0.1`) [tests/test_serve_http.py:57-60]().
- **Graph Safety**: Enforces file size caps and sanitizes input labels against control characters [graphify/serve.py:17](), [graphify/serve.py:54]().

Sources: [tests/test_serve_http.py:1-187]()

---

## Token Reduction Benchmarking

Graphify includes a dedicated token-reduction benchmark module (`graphify/benchmark.py`) that measures context efficiency gains of graph queries over full-corpus file reading [graphify/benchmark.py:1-10]().

- **Estimation Logic**: Approximates tokens using a standard character ratio (`_CHARS_PER_TOKEN = 4`) [graphify/benchmark.py:10-33]().
- **Sample Queries**: Evaluates standard questions such as entry points, authentication flow, and error handling (`_SAMPLE_QUESTIONS`) [graphify/benchmark.py:46-52]().
- **Execution Pipeline**: `run_benchmark` loads the graph via `_read_graph`, evaluates subgraph token costs using `_query_subgraph_tokens`, and calculates overall reduction multipliers [graphify/benchmark.py:55-102]().

Sources: [graphify/benchmark.py:1-102](), [tests/test_benchmark.py:1-176]()

---

**Sources:**  
- [graphify/serve.py:1-162]()  
- [graphify/rcfile.py:1-11]()  
- [graphify/benchmark.py:1-102]()  
- [graphify/querylog.py:1-80]()  
- [tests/test_serve.py:12-176]()  
- [tests/test_serve_http.py:1-187]()  
- [tests/test_explain_cli.py:87-144]()  
- [tests/test_benchmark.py:1-176]()

---

# Page: PR Triage & Affected Node Analysis

# PR Triage & Affected Node Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/affected.py](graphify/affected.py)
- [graphify/prs.py](graphify/prs.py)
- [tests/test_affected_cli.py](tests/test_affected_cli.py)
- [tests/test_affected_member_seed.py](tests/test_affected_member_seed.py)
- [tests/test_affected_overrides.py](tests/test_affected_overrides.py)
- [tests/test_affected_seed_reference_forms.py](tests/test_affected_seed_reference_forms.py)
- [tests/test_prs.py](tests/test_prs.py)

</details>



This page details the graph-aware Pull Request (PR) management and dependency traversal systems in Graphify (`graphify/prs.py` and `graphify/affected.py`) [graphify/prs.py:1-14](), [graphify/affected.py:1-50](). These modules leverage the knowledge graph to provide high-fidelity impact analysis, identifying the "blast radius" of code changes and ranking PRs based on structural and semantic properties.

---

## 1. PR Dashboard & Triage (`prs.py`)

The `graphify/prs.py` module implements a terminal-based dashboard for managing open PRs with graph-aware context and triage capabilities [graphify/prs.py:1-14](). It presents fast overviews of PRs, integrating GitHub CI status, review decisions, and relationships between changed files and knowledge graph communities.

### Data Model and Classification

PR metadata from GitHub is fetched using the GitHub CLI (`gh`) via `_gh()` [graphify/prs.py:141-155]() and parsed into a structured form represented by the `PRInfo` dataclass [graphify/prs.py:63-80](). This class encapsulates PR attributes relevant for triage:

- `number`, `title`, `branch`, `base_branch`, `author` [graphify/prs.py:65-69]()
- `is_draft`, `review_decision` (e.g., `APPROVED`, `CHANGES_REQUESTED`) [graphify/prs.py:70-71]()
- `ci_status` (`SUCCESS`, `FAILURE`, `PENDING`, `NONE`) [graphify/prs.py:72]()
- `updated_at` timestamp [graphify/prs.py:73]()
- `worktree_path` (optional local path mapping) [graphify/prs.py:75]()
- Graph impact metrics:
  - `communities_touched`: list of community IDs touched by changed files [graphify/prs.py:77]()
  - `nodes_affected`: total number of graph nodes affected by the PR's changes [graphify/prs.py:78]()
  - `files_changed`: list of modified source files [graphify/prs.py:79]()

Classification of PR status is performed by the `_classify()` function [graphify/prs.py:104-120](), evaluating conditions in a strict precedence order:

| Status        | Condition                                                        |
|---------------|-----------------------------------------------------------------|
| `WRONG-BASE`  | PR targets a branch other than the expected/default base branch [graphify/prs.py:105-106]() |
| `CI-FAIL`     | CI status indicates failure (`FAILURE`, `CANCELLED`, etc.) [graphify/prs.py:107-108]() |
| `CHANGES-REQ` | Review decision is `CHANGES_REQUESTED` [graphify/prs.py:109-110]() |
| `DRAFT`       | PR is marked as a draft [graphify/prs.py:111-112]() |
| `STALE`       | PR has not been updated for 14 or more days [graphify/prs.py:113-114]() |
| `APPROVED`    | Review decision is `APPROVED` [graphify/prs.py:115-116]() |
| `PENDING`     | CI status is `PENDING` [graphify/prs.py:117-118]() |
| `READY`       | Otherwise considered ready for merge [graphify/prs.py:119]() |

The `_parse_ci()` helper aggregates workflow conclusions from GitHub Actions rollups into normalized status categories [tests/test_prs.py:105-180]().

Sources: [graphify/prs.py:1-192](), [tests/test_prs.py:27-194]()

### Graph-Aware Impact Analysis

When `graph.json` is available, PR triage incorporates structural impact metrics:

- **Blast Radius Calculation:** Using PR file lists, the system matches files against nodes in `graph.json`, counting total affected nodes [tests/test_prs.py:167-178]().
- **Community Impact Detection:** Computes which graph communities these changed nodes inhabit, revealing cross-community footprint via `compute_pr_impact` and `build_community_labels` [tests/test_prs.py:18-20]().
- **Conflict Detection:** Identifies overlapping communities across multiple open PRs to flag potential merge-order risks.

Sources: [graphify/prs.py:1-192](), [tests/test_prs.py:27-194]()

---

## 2. Affected Node Analysis (`affected.py`)

The `graphify/affected.py` module computes the *blast radius* of a change—identifying all upstream nodes in the dependency graph that depend on given seed nodes or files [graphify/affected.py:1-50]().

### Core Traversal Logic

The upstream traversal follows incoming edges (`predecessors` in NetworkX directed graphs) to find all dependents. It is implemented as a breadth-first search yielding `AffectedHit` dataclass instances containing:

- `node_id`: ID of the affected dependent node [graphify/affected.py:48-50]()
- `depth`: hop distance from the seed [graphify/affected.py:48-51]()
- `via_relation`: edge relation type [graphify/affected.py:48-52]()
- `via_file` and `via_location`: exact call/import site location in the dependent file [graphify/affected.py:48-57]()

Sources: [graphify/affected.py:1-58](), [tests/test_affected_cli.py:25-46]()

### Relation Filtering

Traversals respect `DEFAULT_AFFECTED_RELATIONS`, a curated whitelist of dependency-bearing edges [graphify/affected.py:12-40]() including:
- Calls: `calls`, `indirect_call` [graphify/affected.py:13-14]()
- References & Imports: `references`, `imports`, `imports_from`, `dynamic_import`, `re_exports` [graphify/affected.py:15-24]()
- Type & Inheritance: `inherits`, `extends`, `implements`, `mixes_in`, `requires`, `defines` [graphify/affected.py:25-40]()

Supertype relations are managed via `_SUPERTYPE_RELATIONS` to track method overrides across subtypes [graphify/affected.py:43-45]().

Sources: [graphify/affected.py:12-45](), [tests/test_affected_cli.py:47-63]()

### Seed Resolution

The seed resolution functions handle arbitrary queries (labels, callable names, or file paths) and resolve them to unique graph nodes via a fallback sequence:
1. Exact node ID match
2. Exact case-insensitive label match
3. Bare callable name match (stripping trailing `()`) via `_bare_name()` [graphify/affected.py:73-76]()
4. Repo-relative source file path match via `_as_repo_relative()` [graphify/affected.py:83-113]()
5. File-level node preference (`source_location == "L1"`) via `_prefer_file_node()` [graphify/affected.py:116-171]()

Sources: [graphify/affected.py:73-171](), [tests/test_affected_cli.py:128-180]()

---

## 3. Implementation Diagrams

### Data Flow: PR Triage Pipeline (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        PRUserQuery["CLI 'graphify prs --triage'"]
        PRTitleDesc["PR Title & Description"]
    end

    subgraph CodeEntitySpacePRS["Code Entity Space: graphify/prs.py"]
        Fetch["_gh()"]
        Classify["_classify()"]
        PRData["PRInfo"]
        DetectBranch["_detect_default_branch()"]
        Impact["compute_pr_impact()"]
    end

    subgraph GraphSpace["Graph Space"]
        GraphJSON["graph.json"]
        CommunityData["Community membership"]
    end

    PRUserQuery --> Fetch
    PRTitleDesc --> PRData
    Fetch --> PRData
    DetectBranch --> PRData
    GraphJSON --> CommunityData
    PRData --> Impact
    Impact --> CommunityData
    PRData --> Classify
    Classify --> TerminalDashboard["Terminal Dashboard Display"]
```

Sources: [graphify/prs.py:1-192](), [tests/test_prs.py:27-194]()

---

### Logic Flow: Query Resolution & Affected Analysis (Natural Language to Code Entity Space)

```mermaid
graph LR
    subgraph NaturalLanguageSpaceAffected["Natural Language Space"]
        UserQuery["Query String or Path 'Foo()'"]
    end

    subgraph CodeEntitySpaceAffected["Code Entity Space: graphify/affected.py"]
        Resolve["resolve_seed()"]
        Normalize["_normalize_label()"]
        BareName["_bare_name()"]
        PrefFile["_prefer_file_node()"]
        Hit["AffectedHit"]
    end

    subgraph GraphEntitySpace["Graph Space"]
        TargetNode["Seed Node"]
        EdgeRel["Edge Relation"]
        CallerNode["Dependent Node"]
    end

    UserQuery --> Resolve
    Resolve --> Normalize
    Resolve --> BareName
    Resolve --> PrefFile
    Resolve --> TargetNode
    TargetNode -- "incoming edges" --> EdgeRel
    EdgeRel --> CallerNode
    CallerNode --> Hit
    Hit --> UserQuery
```

Sources: [graphify/affected.py:1-187](), [tests/test_affected_cli.py:25-125]()

---

## 4. Path & Search Infrastructure

- **Path Normalization:** `_as_repo_relative()` normalizes absolute or relative filesystem paths against repository roots to prevent false misses during file-to-node mapping [graphify/affected.py:83-113]().
- **Directionality Enforcement:** Graph queries (`path`, `explain`, `affected`) explicitly enforce directed traversal (`directed=True`) even if underlying JSON graphs are persisted as undirected, preserving caller-callee semantics [tests/test_affected_cli.py:63-95]().

Sources: [graphify/affected.py:83-113](), [tests/test_affected_cli.py:63-95]()

---

# Page: Incremental Updates, Watching & Automation

# Incremental Updates, Watching & Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/detect.py](graphify/detect.py)
- [graphify/watch.py](graphify/watch.py)
- [tests/test_detect.py](tests/test_detect.py)
- [tests/test_update_incremental.py](tests/test_update_incremental.py)
- [tests/test_watch.py](tests/test_watch.py)
- [tests/test_watch_pruned.py](tests/test_watch_pruned.py)

</details>



## Purpose and Scope

Graphify maintains an up-to-date knowledge graph of a codebase with minimal manual intervention and computational overhead. Instead of performing full re-scans on every change, graphify uses incremental updates, automated file watching, and integration with version control hooks to keep the graph synchronized efficiently [graphify/watch.py:1-18]().

This page provides a high-level overview of the automation mechanisms in graphify, introducing the main pillars of the system and how they work together. For implementation specifics, operational details, and low-level code mechanics, please refer to the child pages:
- [File Watcher & Incremental Rebuild](#5.1) — covers `graphify/watch.py` monitoring, debouncing, advisory locks, graph reconciliation, shrink-guard, and atomic writes.
- [Git Hooks & Content-Addressable Cache](#5.2) — covers `graphify/hooks.py` version control integration and `graphify/cache.py` two-tier content-addressable cache.

Sources: [graphify/watch.py:1-18](), [graphify/detect.py:1-48]()

---

## Automation Architecture

Graphify’s automation revolves around three key components:

1. **Filesystem Watching**:  
   Using the `watchdog` library, graphify continuously monitors project folders for changes across supported file types (including source files under `CODE_EXTENSIONS` and documentation under `DOC_EXTENSIONS`) [tests/test_watch.py:44-64](). Rapid file events are batched and debounced to prevent excessive rebuilds.

2. **Git Integration**:  
   Background automation integrates directly into Git via post-commit and post-checkout hooks managed through `graphify/hooks.py`. These hooks trigger graphify rebuilds after commits or when switching branches.

3. **Content-Addressable Cache**:  
   To avoid redundant re-extraction work, graphify uses a two-tier cache comprising an AST cache keyed by file content and extractor version, alongside a semantic cache keyed by prompt fingerprints [graphify/detect.py:39-46]().

### System Automation Flow: Natural Language to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserEdits["Developer Edits Source Files"]
        GitOps["Git Commit / Checkout"]
    end

    subgraph "CodeEntitySpace"
        UserEdits --> WatchObserver["graphify.watch.watch()"]
        GitOps --> HooksInstall["graphify.hooks.install()"]
        WatchObserver --> RebuildCode["graphify.watch._rebuild_code()"]
        HooksInstall --> RebuildCode
        RebuildCode --> FileHash["graphify.cache.file_hash()"]
        FileHash --> StatIndex["graphify.cache._stat_index"]
    end
```

Sources: [graphify/watch.py:1-34](), [graphify/detect.py:39-46](), [tests/test_watch.py:44-64]()

### Incremental Reconciliation Flow: Git & Watcher State Management

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        FileChanges["File Modifications & Deletions"]
        BranchSwitching["Branch Switching (Checkout)"]
    end

    subgraph "CodeEntitySpace"
        FileChanges --> QueuePending["graphify.watch._queue_pending()"]
        BranchSwitching --> QueueFull["graphify.watch._queue_pending_full()"]
        QueuePending --> DrainPending["graphify.watch._drain_pending()"]
        QueueFull --> DrainFull["graphify.watch._drain_pending_full()"]
        DrainPending --> RebuildCode["graphify.watch._rebuild_code()"]
        DrainFull --> RebuildCode
        RebuildCode --> ManifestCheck["graphify.detect.detect_incremental()"]
    end
```

Sources: [graphify/watch.py:34-133](), [tests/test_update_incremental.py:98-145]()

---

## File Watcher & Incremental Rebuild

The file watcher component (`graphify/watch.py`) runs continuously during development to detect file changes in monitored directories using the `watchdog` library. It tracks relevant file extensions defined in `_WATCHED_EXTENSIONS`, including source code, documentation, and image types [tests/test_watch.py:44-64]().

Key features managed by the watcher subsystem include:
- **Debounce Coalescing**: Groups rapid filesystem events to prevent redundant rebuild triggers.
- **Advisory Locking**: Coordinates execution via `_rebuild_lock` so that only one rebuild runs at a time per repository [tests/test_watch.py:14-18]().
- **Pending Changes Queue**: Records changes into `.pending_changes` via `_queue_pending` and `_drain_pending` during active rebuilds [graphify/watch.py:34-85]().
- **Build Config Persistence**: Saves corpus-shaping options like exclusion patterns and gitignore settings using `_write_build_config` under `.graphify_build.json` [graphify/watch.py:142-174]().
- **Smart Rebuild Dispatch**: Differentiates between AST-level rebuild requirements via `_batch_triggers_rebuild` and semantic re-extraction flags via `_batch_needs_llm_flag` [tests/test_watch.py:75-110]().

For implementation and operational details, see the child page: [File Watcher & Incremental Rebuild](#5.1).

Sources: [graphify/watch.py:34-174](), [tests/test_watch.py:44-110]()

---

## Git Hooks & Content-Addressable Cache

Graphify ties graph updates directly into the Git lifecycle via shell hooks and leverages a robust content-addressable caching layer to maximize performance.

| Automation Mechanism | Core Module / Functions | Primary Responsibility |
|---|---|---|
| **Post-Commit Hook** | `graphify/hooks.py` | Triggers background rebuilds for files changed in the HEAD commit, ensuring the graph stays current with new code changes. |
| **Post-Checkout Hook** | `graphify/hooks.py` | Handles branch changes by incrementally reconciling the graph state with newly checked-out files. |
| **AST & Semantic Cache** | `graphify/cache.py` | Two-tier content-addressable cache with stat indexing and portable path scrubbing to avoid redundant extractions [graphify/detect.py:39-46](). |
| **Pending Queues** | `graphify/watch.py` | `_queue_pending`, `_queue_pending_full`, and `_queue_pending_incremental` handle concurrent updates when locks are contested [graphify/watch.py:34-133](). |

For complete coverage of hook installation, background process management, and cache internals, see the child page: [Git Hooks & Content-Addressable Cache](#5.2).

Sources: [graphify/watch.py:34-133](), [graphify/detect.py:39-46]()

---

## Summary

Graphify's incremental updates and automation combine **file watching**, **git hook triggers**, and **content-addressable caching**. Together, these enable accurate, efficient, and mostly invisible knowledge graph synchronization aligned to developer workflows and repository events.

For more details about each pillar, explore the related child pages:
- [File Watcher & Incremental Rebuild](#5.1)  
- [Git Hooks & Content-Addressable Cache](#5.2)

Sources:  
- [graphify/watch.py:1-174]()  
- [graphify/detect.py:25-55]()  
- [tests/test_watch.py:44-110]()

---

# Page: File Watcher & Incremental Rebuild

# File Watcher & Incremental Rebuild

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/detect.py](graphify/detect.py)
- [graphify/paths.py](graphify/paths.py)
- [graphify/watch.py](graphify/watch.py)
- [tests/fixtures/4978/expected_nodes.json](tests/fixtures/4978/expected_nodes.json)
- [tests/test_4978_reconcile_cost.py](tests/test_4978_reconcile_cost.py)
- [tests/test_atomic_writes.py](tests/test_atomic_writes.py)
- [tests/test_detect.py](tests/test_detect.py)
- [tests/test_incremental_mtime_collision.py](tests/test_incremental_mtime_collision.py)
- [tests/test_install_roundtrip.py](tests/test_install_roundtrip.py)
- [tests/test_watch.py](tests/test_watch.py)
- [tests/test_watch_pruned.py](tests/test_watch_pruned.py)

</details>



The file watcher and incremental rebuild subsystem in `graphify` ensures that the knowledge graph stays up-to-date with changes in the underlying file system with minimal recomputation. Key goals include avoiding full re-scans on every edit, correctly handling concurrent updates (e.g., from git hooks or multiple concurrent processes) via advisory locking and queue markers, and preserving graph correctness through cautious merge, shrink-guard validation, and atomic writes.

This subsystem is implemented primarily in `graphify/watch.py` and integrates tightly with file detection (`graphify/detect.py`), structural extraction (`graphify/extract.py`), and graph assembly (`graphify/build.py`).

Sources: `graphify/watch.py:1-184](), [tests/test_watch.py:1-170]()

---

## Architecture & Data Flow

At a high level, `graphify/watch.py` bridges filesystem activity with the incremental change-set derivation from `manifest.json` and core AST/LLM extraction. It coordinates concurrency via advisory locks (`.rebuild.lock`), debounces rapid filesystem changes, and persists corpus configuration via `.graphify_build.json`.

### System Overview Diagram

```mermaid
graph TD
    subgraph "Natural Language Space (Filesystem)"
        FS["FilesystemEvents"]
        PC[".pending_changes"]
        PF[".pending_full"]
        PI[".pending_incremental"]
        RL[".rebuild.lock"]
        BC[".graphify_build.json"]
    end

    subgraph "Code Entity Space (Code Logic)"
        W["watch()"]
        DB["DebounceLogic"]
        RC["_rebuild_code()"]
        DP["_drain_pending()"]
        MN["manifest.json"]
        GJ["graph.json"]
    end

    FS -->|notify| W
    W -->|debounce events| DB
    DB -->|trigger rebuild| RC
    RC -->|acquire lock| RL
    RC -->|drain queues| DP
    DP -->|read/clear| PC
    DP -->|read/clear| PF
    DP -->|read/clear| PI
    RC -->|persist options| BC
    RC -->|diff & reconcile| MN
    RC -->|atomic write| GJ
```

Sources: `graphify/watch.py:34-175](), [tests/test_watch.py:23-142]()

---

## Monitoring, Filtering & Debouncing

### File System Monitoring with `watchdog`

The `watch()` function initializes an observable using the `watchdog` library to monitor file system modifications, creations, deletions, and renames within the project corpus.

### Filtering by Watched Extensions

Events are filtered using extension checks to avoid triggering rebuilds for irrelevant files. Code extensions, documentation formats (`.md`, `.skill`), images, and config files are tracked, while noise (like `.pyc` and log files) is ignored [tests/test_watch.py:44-73]().

### Distinguishing Deletions and Document vs Code Changes

- **Code changes** trigger incremental AST re-extraction.
- **Document modifications** update the `needs_update` flag without forcing an immediate AST rebuild.
- **Document/File deletions** explicitly trigger a rebuild to evict corresponding nodes from `graph.json`, preventing stale phantom entries [tests/test_watch.py:75-118]().

### Persisting Build Configuration

To ensure corpus-shaping options like `--exclude` patterns, gitignore settings, and `--code-only` scopes survive across automatic watch or hook-triggered rebuilds, options are persisted via `_write_build_config()` into `_BUILD_CONFIG_FILENAME` (`.graphify_build.json`) [graphify/watch.py:142-175]().

Sources: `graphify/watch.py:142-184](), [tests/test_watch.py:44-118]()

---

## Advisory Locking & Multi-Marker Queue Subsystem

When multiple processes attempt to trigger a graph rebuild concurrently (e.g., `graphify watch` running alongside a git post-commit hook), `graphify` uses a per-repo advisory lock and a robust multi-marker queue system.

### The Rebuild Lock (`_rebuild_lock`)

- Implemented via platform-appropriate advisory locking primitives on `.rebuild.lock` inside the output directory.
- Ensures only one worker executes extraction and reconciliation at a time.

### Queue Markers for Contended Rebuild Requests

If a background process or hook fails to acquire the advisory lock, it leaves a persistent marker so its request is not silently dropped:
1. **`.pending_changes`**: Appended with specific changed file paths via `_queue_pending()` [graphify/watch.py:34-54](). Drained via `_drain_pending()` [graphify/watch.py:56-85]().
2. **`.pending_full`**: Indicates a full-corpus rebuild was requested but could not run immediately; consumed via `_queue_pending_full()` and `_drain_pending_full()` [graphify/watch.py:88-110]().
3. **`.pending_incremental`**: Indicates an incremental rebuild request without explicit path arguments (derived from the manifest inside the lock) [graphify/watch.py:112-133]().

Sources: `graphify/watch.py:34-133](), [tests/test_watch.py:144-170]()

---

## Incremental Rebuild & Graph Reconciliation

### Core Incremental Update Function: `_rebuild_code`

`_rebuild_code()` coordinates the incremental pipeline:
- Drains pending queues (`.pending_changes`, `.pending_full`, `.pending_incremental`).
- Loads `manifest.json` to compute file diffs based on content hashing and mtime heuristics [tests/test_incremental_mtime_collision.py:1-40]().
- Re-extracts only modified or added files, while pruning nodes belonging to deleted files [tests/test_watch.py:119-142]().
- Protects against catastrophic node shrinkage via shrink-guards and writes updated artifacts atomically using `write_text_atomic()` and `os_replace_with_fallback()` [graphify/paths.py:84-160]().

### Incremental Rebuild Sequence Diagram

```mermaid
sequenceDiagram
    participant RC as _rebuild_code()
    participant RL as _rebuild_lock()
    participant DP as _drain_pending()
    participant MN as manifest.json
    participant EX as extract.py
    participant GJ as graph.json

    RC->>RL: Acquire advisory lock
    RC->>DP: Drain .pending_changes & markers
    RC->>MN: Load manifest & diff modified files
    RC->>EX: Run extraction on change set only
    RC->>GJ: Reconcile nodes & write atomically
    RC->>RL: Release advisory lock
```

Sources: `graphify/watch.py:1-184](), [graphify/paths.py:84-160]()

---

## Summary Table of Key Functions

| Function                  | Role / Description                                                 | Source Lines          |
|---------------------------|-------------------------------------------------------------------|-----------------------|
| `_queue_pending()`        | Append changed paths into `.pending_changes` safely               | [graphify/watch.py:34-54]() |
| `_drain_pending()`        | Read, clear, and deduplicate `.pending_changes`                   | [graphify/watch.py:56-85]() |
| `_queue_pending_full()`   | Record a blocked full-corpus rebuild request                      | [graphify/watch.py:88-110]() |
| `_queue_pending_incremental()` | Record a blocked incremental rebuild request                 | [graphify/watch.py:112-133]() |
| `_write_build_config()`   | Persist corpus-shaping options to `.graphify_build.json`           | [graphify/watch.py:142-175]() |
| `_read_build_excludes()`  | Retrieve persisted `--exclude` patterns                            | [graphify/watch.py:177-184]() |

Sources: `graphify/watch.py:34-184]()

---

## Illustrative Code Entity Mapping Diagram

```mermaid
graph LR
    "FilesystemChange" -->|watchdog| W["watch() [graphify/watch.py]"]
    W -->|trigger| RC["_rebuild_code() [graphify/watch.py]"]
    RC -->|advisory lock| RL["_rebuild_lock() [graphify/watch.py]"]
    RC -->|queue management| QP["_queue_pending() [graphify/watch.py]"]
    RC -->|drain queues| DP["_drain_pending() [graphify/watch.py]"]
    RC -->|config persistence| BC["_write_build_config() [graphify/watch.py]"]
```

Sources: `graphify/watch.py:19-184]()

---

### Sources
- `graphify/watch.py:1-184` (pending changes queues, marker files, build config persistence, lock helpers)
- `graphify/paths.py:84-160` (atomic write fallbacks and replacement mechanisms)
- `tests/test_watch.py:23-142` (watched extensions, rebuild triggers, deletion eviction tests)
- `tests/test_incremental_mtime_collision.py:1-40` (incremental re-extraction logic, mtime/content hashing assertions)

---

# Page: Git Hooks & Content-Addressable Cache

# Git Hooks & Content-Addressable Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [graphify/cache.py](graphify/cache.py)
- [graphify/hooks.py](graphify/hooks.py)
- [tests/test_cache.py](tests/test_cache.py)
- [tests/test_extract_cli.py](tests/test_extract_cli.py)
- [tests/test_hooks.py](tests/test_hooks.py)
- [tests/test_long_path_hashing.py](tests/test_long_path_hashing.py)
- [tests/test_office_incremental.py](tests/test_office_incremental.py)
- [tests/test_stat_index_portability.py](tests/test_stat_index_portability.py)
- [tests/test_unverified_semantic_shrink.py](tests/test_unverified_semantic_shrink.py)
- [tests/test_word_count_cache.py](tests/test_word_count_cache.py)

</details>



Graphify integrates with Git hooks to trigger background graph rebuilds automatically when code or documentation changes occur. To prevent redundant processing, it employs a two-tier content-addressable cache in `graphify/cache.py` with a stat index and portable path scrubbing.

This page covers the implementation of Git hook installation and background execution in `graphify/hooks.py`, the content-addressable cache layering, versioning, frontmatter scrubbing, and stat-index portability in `graphify/cache.py`.

Sources:
* [graphify/hooks.py:1-136]()
* [graphify/cache.py:1-40]()

---

## Git Hook Integration via `graphify/hooks.py`

The `graphify/hooks.py` module handles the installation, removal, and reporting of Git hooks under `.git/hooks`.

### Hook Types and Markers

Graphify manages four distinct Git hooks to cover various code movement workflows:
- **`post-commit`**: Governed by `_HOOK_MARKER` [graphify/hooks.py:8](), runs after a commit to rebuild updated paths.
- **`post-checkout`**: Governed by `_CHECKOUT_MARKER` [graphify/hooks.py:10](), runs after switching branches or checking out commits.
- **`post-merge`**: Governed by `_MERGE_HOOK_MARKER` [graphify/hooks.py:12](), heals symbols resurrected by union merge drivers [tests/test_hooks.py:120-147]().
- **`post-rewrite`**: Governed by `_REWRITE_HOOK_MARKER` [graphify/hooks.py:14](), handles rebases and `pull --rebase` operations [tests/test_hooks.py:169-188]().

Sources:
* [graphify/hooks.py:8-15]()
* [tests/test_hooks.py:120-188]()

### Interpreter Pinning and Detection Logic

To execute correctly across isolated environments (such as `uv tool`, `pipx`, or virtual environments), hook installers pin the absolute path of `sys.executable` into the hook script at install time by replacing `__PINNED_PYTHON__` [graphify/hooks.py:17-37](). 

The runtime hook script uses `_PYTHON_DETECT` to probe interpreters sequentially [graphify/hooks.py:23-136]():
1. Checks the pinned absolute interpreter path (`_PINNED`) [graphify/hooks.py:38-40]().
2. Reads `graphify-out/.graphify_python` [graphify/hooks.py:41-54]().
3. Resolves the `graphify` launcher on `PATH` and parses its shebang or sibling binary paths [graphify/hooks.py:55-110]().
4. Scans isolated `uv` tool environment roots (`UV_TOOL_DIR`, `~/.local/share/uv/tools`, snap directories) [graphify/hooks.py:114-130]().
5. Falls back to system `python3` or `python` [graphify/hooks.py:131-136]().

Probes validate package availability using a lightweight import check via `importlib.util.find_spec('graphify')` instead of importing the package wholesale, avoiding startup stalls [graphify/hooks.py:28-35]().

Sources:
* [graphify/hooks.py:23-136]()

---

## Two-Tier Content-Addressable Cache in `graphify/cache.py`

Graphify divides its caching layer into AST-specific and semantic LLM tiers to avoid costly re-parsing and re-billing.

### Cache Tiers and Versioning

| Tier | Directory Path | Versioning Strategy | Purpose |
|---|---|---|---|
| **AST Cache** | `cache/ast/v{_EXTRACTOR_VERSION}-s{_AST_CACHE_SCHEMA}-g{_GRAMMAR_VERSIONS}/` | **Version-Locked** — Cleared on package, schema, or tree-sitter grammar updates. | Caches structural AST extraction outputs from `graphify/extract.py` [graphify/cache.py:23-40](). |
| **Semantic Cache** | `cache/semantic/p{prompt_fingerprint}/` | **Prompt Fingerprinted** — Unaffected by package releases. | Caches LLM-generated document fragments to prevent redundant billing [graphify/cache.py:23-40](). |

Sources:
* [graphify/cache.py:23-40]()

### Stat-Index Portability and Frontmatter Scrubbing

- **Stat-Index**: `stat-index.json` maps file stat metadata (`size`, `mtime_ns`) to content hashes. Keys are stored relative to the corpus root, ensuring cache portability when repositories are moved or mounted across different absolute paths [tests/test_stat_index_portability.py:1-40]().
- **Frontmatter Scrubbing**: Markdown file hashes exclude YAML frontmatter via `_body_content()` [tests/test_cache.py:120-130](). This ensures review date changes or metadata edits do not trigger unnecessary LLM re-extraction [tests/test_cache.py:81-90]().

Sources:
* [tests/test_cache.py:81-130]()
* [tests/test_stat_index_portability.py:1-40]()

---

## Data Flow: Git Hook to Cache Pipeline

```mermaid
graph TD
    GitSpace["git commit or checkout"] --> HookExec["hooks.py post-commit / post-checkout"]
    HookExec --> PythonDetect["_PYTHON_DETECT script"]
    PythonDetect --> BackgroundLaunch["Detached background launch of graphify watcher"]
    BackgroundLaunch --> RebuildCode["graphify.watch._rebuild_code"]
    RebuildCode --> FileHash["graphify.cache.file_hash"]
    FileHash --> CacheCheck{"Stat-index size+mtime match?"}
    CacheCheck -- "yes" --> LoadCached["graphify.cache.load_cached"]
    CacheCheck -- "no" --> ReadContent["Read file content, compute hash"]
    LoadCached -- "cached hit" --> SkipExt["Skip extraction"]
    LoadCached -- "cache miss" --> RunExt["Run extraction on file"]
    RunExt --> SaveCached["graphify.cache.save_cached"]
    SaveCached --> AstStore["cache/ast/v{version}/"]
    SaveCached --> SemStore["cache/semantic/p{fingerprint}/"]
```

Sources:
* [graphify/hooks.py:1-136]()
* [graphify/cache.py:1-40]()

---

## Code Entity Mapping

The following diagram bridges system concepts to their concrete functions and classes in `graphify/hooks.py` and `graphify/cache.py`.

```mermaid
classDiagram
    class GitHookManager {
        +install(repo: Path) str
        +uninstall(repo: Path) str
        +status(repo: Path) str
        +_PYTHON_DETECT: str
    }
    class ContentCache {
        +file_hash(path: Path, root: Path) str
        +load_cached(path: Path, root: Path, kind: str) dict
        +save_cached(path: Path, result: dict, root: Path) int
        +prompt_fingerprint(prompt: str) str
        +_body_content(content: bytes) bytes
    }
    class PathHandler {
        +os_long_path(path: str) str
        +os_replace_with_fallback(src: str, dst: str) void
    }

    GitHookManager ..> "graphify/hooks.py" : implements
    ContentCache ..> "graphify/cache.py" : implements
    PathHandler ..> "graphify/paths.py" : implements
    GitHookManager --> ContentCache : triggers rebuilds
```

Sources:
* [graphify/hooks.py:1-15]()
* [graphify/cache.py:1-40]()
* [graphify/paths.py:56-107]()

---

## Summary

`graphify/hooks.py` enables automatic background graph synchronization on repository changes, while `graphify/cache.py` provides a high-performance content-addressable caching mechanism with stat indexing, version-locked AST caching, and portable path relativization.

Sources:
* [graphify/hooks.py:1-136]()
* [graphify/cache.py:1-40]()

---

# Page: Security, Ingestion & Utilities

# Security, Ingestion & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [graphify/__init__.py](graphify/__init__.py)
- [graphify/extractors/commonlisp.py](graphify/extractors/commonlisp.py)
- [graphify/extractors/terraform.py](graphify/extractors/terraform.py)
- [graphify/ingest.py](graphify/ingest.py)
- [graphify/security.py](graphify/security.py)
- [tests/test_ingest.py](tests/test_ingest.py)
- [tests/test_ingest_capture_race.py](tests/test_ingest_capture_race.py)
- [tests/test_ingest_url_type.py](tests/test_ingest_url_type.py)
- [tests/test_rationale.py](tests/test_rationale.py)
- [tests/test_security.py](tests/test_security.py)
- [tests/test_terraform.py](tests/test_terraform.py)
- [tests/test_terraform_modules.py](tests/test_terraform_modules.py)

</details>



This page provides a high-level overview of the system’s cross-cutting concerns focused on security validation, URL ingestion, multimedia transcription, and miscellaneous utility modules. These modules support the safe intake of data from diverse sources (local files, remote URLs, multimedia) and ensure proper sanitization and normalization before integration into the knowledge graph [graphify/security.py:1-33](), [graphify/ingest.py:1-15]().

It acts as a foundational layer behind the core pipeline stages by safeguarding against malicious inputs, expanding ingestion capabilities across media formats, and providing supporting helpers that unify common tasks [SECURITY.md:23-45]().

The details and implementation specifics of each concern are covered in the child pages linked below.

---

## Security & Input Validation

The `graphify/security.py` module is the core security enforcement layer. It prevents attacks such as Server-Side Request Forgery (SSRF), path traversal, memory exhaustion via oversized graph inputs, and prompt injection risks during LLM pipeline operations [graphify/security.py:1-33](), [SECURITY.md:27-45]().

Key features include:
- **URL Validation and SSRF Protection**: Uses allowlisted URI schemes (`http`, `https`) and DNS resolution combined with IP address filtering in `validate_url()` to reject private, reserved, loopback, or cloud metadata source IPs before opening any network connection [graphify/security.py:20-158]().
- **Resource Size Caps**: Strict caps protect against memory bombs: binary fetches are limited to 50MB (`_MAX_FETCH_BYTES`), text fetches to 10MB (`_MAX_TEXT_BYTES`), and graph JSON files default to a 512 MiB limit governed by `_max_graph_file_bytes()` and `GRAPHIFY_MAX_GRAPH_BYTES` [graphify/security.py:21-66]().
- **Path Guards**: Enforces that all graph file paths reside within the intended `graphify-out` directory subtree using `validate_graph_path()` [graphify/security.py:18-19](), [SECURITY.md:34]().
- **Label and Metadata Sanitization**: Strips control characters and enforces length caps on node labels and metadata [graphify/security.py:1-12](), [SECURITY.md:35-36]().

### Security Validation Pipeline

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        URLInput["URL Input String"] --> ValidateUrl["validate_url()"]
        SizeInput["Graph JSON File"] --> SizeCheck["_max_graph_file_bytes()"]
    end

    subgraph "Code_Entity_Space"
        ValidateUrl --> Guard["_SSRFGuardedHTTPConnection"]
        Guard --> SafeFetch["safe_fetch()"]
        SizeCheck --> LoadGraph["build_from_json()"]
    end
```
*Figure 1: Bridging natural language and URL inputs to secure fetch routines and graph loading validations.*

Sources: [graphify/security.py:20-66](), [graphify/security.py:105-158](), [SECURITY.md:27-45]()

For full details on all security validations and defenses, see the child page: **[Security & Input Validation](#6.1)**.

---

## URL Ingestion & Multimedia Transcription

The ingestion pipeline enables graphify to extend its analysis beyond local files by downloading, normalizing, and annotating content from diverse URL types and media formats [graphify/ingest.py:1-15]():

- **URL Ingestion**: The `graphify/ingest.py` module detects URL types (e.g., arXiv, Twitter/X, generic web pages) via `_detect_url_type()` and dispatches to specialized fetchers that convert resources into annotated Markdown files containing YAML frontmatter metadata generated with `_yaml_str()` [graphify/ingest.py:17-92]().
- **Audio/Video Transcription**: Multimedia files and streams are converted into text transcripts using `faster-whisper`, integrating spoken content into the knowledge graph.
- **Query/Memory Logging**: Persistent query logs and AI interaction data are handled via helper routines like `save_query_result()` to support iterative learning [tests/test_ingest.py:1-112]().

### Ingestion and Transcription Flow

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        RemoteURL["Remote URL Input"] --> Detect["_detect_url_type()"]
        MediaFile["Audio/Video Stream"] --> Transcribe["transcribe()"]
    end

    subgraph "Code_Entity_Space"
        Detect --> ArxivFetch["_fetch_arxiv()"]
        Detect --> TweetFetch["_fetch_tweet()"]
        ArxivFetch --> YamlWriter["_yaml_str()"]
        TweetFetch --> YamlWriter
        Transcribe --> Whisper["faster-whisper"]
        YamlWriter --> MarkdownOut["Annotated Markdown"]
    end
```
*Figure 2: Flow from natural language URLs and media streams into specialized ingestion handlers and normalized Markdown outputs.*

Sources: [graphify/ingest.py:1-190](), [tests/test_ingest.py:1-112]()

For comprehensive information about ingestion workflows and multimedia transcription, see the child page: **[URL Ingestion, Transcription & Utility Modules](#6.2)**.

---

## Utility Modules

Several supplementary utility modules operate across the codebase to streamline common concerns and enforce consistency:

| Module                      | Purpose                                                  | Important Symbols/Functions                                  |
|-----------------------------|----------------------------------------------------------|-------------------------------------------------------------|
| `paths.py`                  | Centralizes filesystem path conventions (e.g., output dirs) | `GRAPHIFY_OUT`, `GRAPHIFY_OUT_NAME` [graphify/security.py:18]() |
| `ids.py`                    | Deterministic node/edge ID generation and management     | `hash_id()`, `path_to_id()` [graphify/extractors/base.py:10]() |
| `file_slice.py`             | Read and manage file content slices for context queries  | `read_lines()`                                              |
| `querylog.py`               | Persists user query logs and AI interaction data         | `save_query_result()` [tests/test_ingest.py:1-10]()          |
| `manifest_ingest.py`        | Handles manifest format ingestion                         | -                                                           |
| `mcp_ingest.py`             | Supports MCP protocol ingestion/serving aspects          | -                                                           |
| `semantic_cleanup.py`       | Post-processing of semantic extraction results           | Sanitization utils                                          |
| `benchmark.py`              | Tracks time/resource usage for pipeline phases            | `BenchmarkContext`                                          |
| `security.py`               | Core security validation (covered above)                  | `validate_url()`, `safe_fetch()`, `sanitize_label()` [graphify/security.py:1-18](). |

Sources: [graphify/security.py:18](), [graphify/extractors/base.py:10](), [tests/test_ingest.py:1-10]()

---

For detailed technical information on each topic presented here, consult the corresponding child pages:

- **[Security & Input Validation](#6.1)** — Deep dive into URL validation, SSRF-safe fetches, path guards, label & metadata sanitization, graph file size limits, and prompt injection defenses.
- **[URL Ingestion, Transcription & Utility Modules](#6.2)** — Detailed explanation of URL content fetching and normalization, multimedia transcription with faster-whisper, and auxiliary utilities supporting ingestion and query logging.

---

# Page: Security & Input Validation

# Security & Input Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/extractors/commonlisp.py](graphify/extractors/commonlisp.py)
- [graphify/extractors/terraform.py](graphify/extractors/terraform.py)
- [graphify/security.py](graphify/security.py)
- [tests/test_phantom_external_import.py](tests/test_phantom_external_import.py)
- [tests/test_rationale.py](tests/test_rationale.py)
- [tests/test_security.py](tests/test_security.py)
- [tests/test_semantic_fragment_sanitize.py](tests/test_semantic_fragment_sanitize.py)
- [tests/test_terraform.py](tests/test_terraform.py)
- [tests/test_terraform_modules.py](tests/test_terraform_modules.py)
- [tests/test_ts_import_require.py](tests/test_ts_import_require.py)

</details>



The `graphify` security model is designed for a local development tool interacting with untrusted source code, fetching external URLs during ingestion, and serving graph data to LLM agents or via skill runbooks. Security enforcement is centralized primarily in `graphify/security.py`, providing robust protections for URL validation, safe fetching with SSRF protection, path guards against directory traversal, label sanitization, prompt injection defenses, command injection guards for skill execution, and memory-bomb prevention via graph file size caps [graphify/security.py:1-173](), [SECURITY.md:23-44]().

Sources: [graphify/security.py:1-173](), [SECURITY.md:23-44]()

## URL Validation & SSRF Protection

Graphify employs a defense-in-depth approach to prevent Server-Side Request Forgery (SSRF), especially relevant to ingesting data from external URLs via `graphify/ingest.py` and `graphify/security.py` [graphify/security.py:20-173]().

### Pre-flight URL Validation

The core validation is performed by the `validate_url` function defined in `graphify/security.py`, which strictly enforces:

- Allowed schemes limited to `http` and `https`, rejecting others (`file://`, `ftp://`, `data:`, etc.) to eliminate unsafe or local file access vectors [graphify/security.py:20-20](), [graphify/security.py:105-119]().
- Rejection of embedded credentials (`username`/`password` in URL objects) and port `0` or invalid ports [graphify/security.py:120-129]().
- Hostname-based blocking of known cloud metadata endpoints such as `metadata.google.internal` and `metadata.google.com` to defend cloud-hosted environments [graphify/security.py:69-69](), [graphify/security.py:134-140]().
- DNS resolution of the hostname via `socket.getaddrinfo` followed by IP address checks (`_ip_is_blocked`) that reject private, reserved, loopback, link-local, multicast, unspecified, and Carrier-Grade NAT (RFC 6598) ranges (`_CGN_NETWORK`), providing protection from internal network SSRF attacks [graphify/security.py:71-72](), [graphify/security.py:83-102](), [graphify/security.py:143-157]().

These checks employ the helper `_ip_is_blocked` which also unwraps IPv6 NAT64 addresses (`_NAT64_WKP`) to their embedded IPv4 before checking [graphify/security.py:74-76](), [graphify/security.py:83-102]().

Sources: [graphify/security.py:20-173](), [tests/test_security.py:102-145]()

### DNS Rebinding Defenses via SSRF-Guarded Connections

To mitigate DNS rebinding attacks (where DNS changes occur between validation and connection), `graphify` uses connection handlers that resolve the hostname exactly once, perform IP block validation, and connect directly to the validated IP address [graphify/security.py:162-173]().

Sources: [graphify/security.py:162-173]()

### Resource Limits on Fetching

Network fetches are resource-capped to prevent memory exhaustion:

- A global maximum of 50 MiB (`_MAX_FETCH_BYTES`) for all binary downloads [graphify/security.py:21-21]().
- A stricter 10 MiB (`_MAX_TEXT_BYTES`) limit for text-based fetches such as HTML or Markdown content [graphify/security.py:22-22]().

The fetching functions stream response data in chunks, aborting immediately by raising an error if the fetched content exceeds the configured byte limit [tests/test_security.py:128-145]().

Sources: [graphify/security.py:21-22](), [tests/test_security.py:128-145]()

### URL Validation & SSRF-Safe Fetch Pipeline

```mermaid
graph TD
    UserReq["User Input URL"] --> ValidateURL["validate_url(url) graphify/security.py"]
    ValidateURL --> CheckScheme{"Parsed Scheme in _ALLOWED_SCHEMES"}
    CheckScheme -- "No" --> ErrScheme["Raise ValueError"]
    CheckScheme -- "Yes" --> CheckHost{"Hostname in _BLOCKED_HOSTS"}
    CheckHost -- "Yes" --> ErrHost["Raise ValueError"]
    CheckHost -- "No" --> ResolveDNS["socket.getaddrinfo()"]
    ResolveDNS --> IpBlocked{"_ip_is_blocked(ip)"}
    IpBlocked -- "True (Private/CGN/Loopback)" --> ErrIP["Raise ValueError"]
    IpBlocked -- "False" --> SafeFetch["safe_fetch() graphify/security.py"]
    SafeFetch --> StreamCheck{"Chunk count bytes > _MAX_FETCH_BYTES"}
    StreamCheck -- "Exceeded" --> ErrSize["Raise OSError size limit"]
    StreamCheck -- "Valid" --> ReturnBytes["Return Payload Bytes"]

    subgraph "Natural Language Space"
        UserReq
        ErrScheme
        ErrHost
        ErrIP
        ErrSize
        ReturnBytes
    end

    subgraph "Code Entity Space"
        ValidateURL
        CheckScheme
        CheckHost
        ResolveDNS
        IpBlocked
        SafeFetch
        StreamCheck
    end
```

Sources: [graphify/security.py:20-173](), [tests/test_security.py:102-145]()

---

## Path Guards & File System Security

Graphify enforces strict path validation to prevent directory traversal and access outside allowed output folders, which is critical to mitigate attacks from LLM agents requesting arbitrary paths on disk via the MCP server [SECURITY.md:34-34]().

### Graph Path Validation

Path validation ensures that requested files reside within permitted directory bounds. Traversal attempts using relative components like `../` are intercepted and rejected with a `ValueError` [tests/test_security.py:186-192](). Base directories must exist, and target files must be verified before access.

Sources: [tests/test_security.py:186-192](), [SECURITY.md:34-34]()

### Memory-Bomb Protection on Graph Files

Graphify protects against memory exhaustion caused by loading oversized or specially crafted `graph.json` files [graphify/security.py:24-32]():

- Enforces a default cap of 512 MiB (`_MAX_GRAPH_FILE_BYTES`) on the raw JSON file size before attempting to parse it into process memory [graphify/security.py:32-32]().
- Supports a configurable environment override `GRAPHIFY_MAX_GRAPH_BYTES`, supporting numeric values with suffixes `MB` or `GB` (binary multipliers) [graphify/security.py:38-66]().
- Resolved via `_max_graph_file_bytes`, falling back safely when environment variables are unset or unparseable [graphify/security.py:35-67]().

Sources: [graphify/security.py:24-67](), [tests/test_security.py:175-192](), [SECURITY.md:34-34]()

---

## Label, Metadata, and Secret Sanitization

Since graph nodes and edges may contain user-controlled or untrusted text, sanitization is crucial to prevent XSS vulnerabilities in exported HTML, maintain clean MCP responses, and prevent credential leakage [SECURITY.md:35-42]().

### Label & Metadata Sanitization

- `sanitize_label` removes ASCII control characters via regex filtering, truncates strings to a safe maximum length (256 characters), and protects against injection in web viewers [SECURITY.md:35-36]().
- `sanitize_metadata` limits list lengths and string lengths (`_METADATA_MAX_LIST_ITEMS`, `_METADATA_MAX_VALUE_LEN`), recursively applying limits to nested structures and escaping control characters [tests/test_security.py:14-28]().
- `redact_secrets` replaces credential-shaped substrings (passwords, tokens, API keys) in node labels and attributes before persistence to `graph.json` [SECURITY.md:42-42](), [graphify/extractors/terraform.py:29-34]().

Sources: [graphify/security.py:1-461](), [graphify/extractors/terraform.py:23-71](), [tests/test_security.py:14-28]()

### Sanitization and Secret Scrubbing Pipeline

```mermaid
graph TD
    RawInput["Raw Node Attributes / Metadata / Labels"] --> SanitizerChoice{{"Select Sanitization Function"}}
    SanitizerChoice -- "Node Label" --> SanitizeLabel["sanitize_label() graphify/security.py"]
    SanitizerChoice -- "Node Metadata" --> SanitizeMeta["sanitize_metadata() graphify/security.py"]
    SanitizerChoice -- "Terraform / Extractor Attributes" --> RedactSec["redact_secrets() graphify/extractors/"]

    SanitizeLabel --> StripCtrl["Strip Control Characters"] --> Truncate["Truncate to 256 Chars"] --> SafeLabel["Safe Label String"]
    SanitizeMeta --> Recurse["Recursively Traverse Dict/List"] --> LimitSizes["Enforce _METADATA_MAX_VALUE_LEN"] --> SafeMeta["Safe Metadata Dict"]
    RedactSec --> MatchRegex["Match _SENSITIVE_KEY_RE"] --> ReplaceVal["Substitute REDACTED_MARKER"] --> SafeAttr["Scrubbed Attributes"]

    subgraph "Natural Language Space"
        RawInput
        SafeLabel
        SafeMeta
        SafeAttr
    end

    subgraph "Code Entity Space"
        SanitizerChoice
        SanitizeLabel
        SanitizeMeta
        RedactSec
        StripCtrl
        Truncate
        Recurse
        LimitSizes
        MatchRegex
        ReplaceVal
    end
```

Sources: [graphify/security.py:1-461](), [graphify/extractors/terraform.py:23-71](), [tests/test_security.py:12-28]()

---

## Prompt Injection & Input Path Injection Defenses

Since the LLM pipeline and skill runbooks process source files and user inputs, injection attacks must be systematically neutralized [SECURITY.md:37-37]().

### Untrusted Source Wrapping & Sentinel Neutralization

When feeding source files into the model during semantic extraction passes, contents are wrapped inside special XML-like delimiters with cryptographic hashes (`<untrusted_source path=... sha256=...>`) to ensure integrity and explicitly mark them as untrusted data [SECURITY.md:37-37](). Known LLM injection sentinels (such as `[INST]`, `<<SYS>>`, `<|im_start|>`, or forged closing tags) are neutralized via `_neutralise_injection_sentinels()` to prevent instruction hijacking [SECURITY.md:37-37]().

Sources: [SECURITY.md:37-37]()

### Skill Input Path Injection Protection

Generated skill files (such as `SKILL.md`, `skill-aider.md`, and `skill-devin.md`) accept an `INPUT_PATH` placeholder [SECURITY.md:37-37](). Contract tests verify that hostile payloads containing shell metacharacters (e.g. command substitution `$()`, backticks ` `` `, semicolons `;`, `&&`, or newlines) injected via `INPUT_PATH` do not execute as shell code when agents run the generated bash runbooks. Monolith watch blocks rely on trusted configuration files (`graphify-out/.graphify_root` and `graphify-out/.graphify_python`) rather than raw string substitution [SECURITY.md:37-37]().

Sources: [SECURITY.md:37-37]()

---

## Security Model Summary

| Security Vector | Mitigation Techniques | Key Code Entities / Functions |
|---|---|---|
| **SSRF** | Pre-flight URL validation; IP blocklists; DNS-rebind defense | `validate_url`, `_ip_is_blocked`, `_resolve_and_validate` [graphify/security.py:83-173]() |
| **Resource Limits on Fetch** | Streaming with max byte caps (50 MB binary, 10 MB text) | `safe_fetch`, `safe_fetch_text`, `_MAX_FETCH_BYTES` [graphify/security.py:21-22]() |
| **Path Traversal Prevention** | Absolute path resolution and base dir restriction | `validate_graph_path` [graphify/security.py:339-378]() |
| **Memory Exhaustion (Memory Bombs)** | Pre-parse file size checks; configurable max graph size | `_MAX_GRAPH_FILE_BYTES`, `_max_graph_file_bytes` [graphify/security.py:32-67]() |
| **Label and Metadata Injection** | Control-char stripping, truncation, HTML escape | `sanitize_label`, `sanitize_metadata` [graphify/security.py:408-460]() |
| **Credential Leakage** | Regex-based secret key matching and substitution | `redact_secrets`, `_SENSITIVE_KEY_RE` [graphify/extractors/terraform.py:29-71]() |

Sources: [graphify/security.py:1-461](), [graphify/extractors/terraform.py:23-71](), [tests/test_security.py:1-183](), [SECURITY.md:23-45]()

---

# Page: URL Ingestion, Transcription & Utility Modules

# URL Ingestion, Transcription & Utility Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [graphify/__init__.py](graphify/__init__.py)
- [graphify/extractors/base.py](graphify/extractors/base.py)
- [graphify/extractors/yaml_config.py](graphify/extractors/yaml_config.py)
- [graphify/file_slice.py](graphify/file_slice.py)
- [graphify/ids.py](graphify/ids.py)
- [graphify/ingest.py](graphify/ingest.py)
- [graphify/manifest_ingest.py](graphify/manifest_ingest.py)
- [graphify/mcp_ingest.py](graphify/mcp_ingest.py)
- [graphify/paths.py](graphify/paths.py)
- [graphify/semantic_cleanup.py](graphify/semantic_cleanup.py)
- [tests/fixtures/sample.mcp.json](tests/fixtures/sample.mcp.json)
- [tests/test_5072_splittable_under_cap_retry.py](tests/test_5072_splittable_under_cap_retry.py)
- [tests/test_apm_fallback_version.py](tests/test_apm_fallback_version.py)
- [tests/test_atomic_writes.py](tests/test_atomic_writes.py)
- [tests/test_case_only_decl_ids_4904.py](tests/test_case_only_decl_ids_4904.py)
- [tests/test_cpp_nested_and_cli.py](tests/test_cpp_nested_and_cli.py)
- [tests/test_cpp_type_alias.py](tests/test_cpp_type_alias.py)
- [tests/test_detect_jinja.py](tests/test_detect_jinja.py)
- [tests/test_extraction_spec_ids.py](tests/test_extraction_spec_ids.py)
- [tests/test_file_slice.py](tests/test_file_slice.py)
- [tests/test_go_builtin_call_targets.py](tests/test_go_builtin_call_targets.py)
- [tests/test_hypergraph.py](tests/test_hypergraph.py)
- [tests/test_id_normalization_contract.py](tests/test_id_normalization_contract.py)
- [tests/test_incremental_mtime_collision.py](tests/test_incremental_mtime_collision.py)
- [tests/test_ingest.py](tests/test_ingest.py)
- [tests/test_ingest_capture_race.py](tests/test_ingest_capture_race.py)
- [tests/test_ingest_url_type.py](tests/test_ingest_url_type.py)
- [tests/test_install_roundtrip.py](tests/test_install_roundtrip.py)
- [tests/test_language_override_lifecycle.py](tests/test_language_override_lifecycle.py)
- [tests/test_manifest_ingest.py](tests/test_manifest_ingest.py)
- [tests/test_manifest_tomli_required.py](tests/test_manifest_tomli_required.py)
- [tests/test_mcp_ingest.py](tests/test_mcp_ingest.py)
- [tests/test_merge_chunks_validation.py](tests/test_merge_chunks_validation.py)
- [tests/test_module_level_underscore_decl_ids.py](tests/test_module_level_underscore_decl_ids.py)
- [tests/test_oversized_document_slicing.py](tests/test_oversized_document_slicing.py)
- [tests/test_pdf_slicing.py](tests/test_pdf_slicing.py)
- [tests/test_read_path_imports.py](tests/test_read_path_imports.py)
- [tests/test_scan_root_contextvar.py](tests/test_scan_root_contextvar.py)
- [tests/test_semantic_cleanup.py](tests/test_semantic_cleanup.py)
- [tests/test_slice_checkpoint_completeness.py](tests/test_slice_checkpoint_completeness.py)
- [tests/test_yaml_extraction.py](tests/test_yaml_extraction.py)

</details>



## Purpose and Scope

This section covers cross-cutting modules that extend graphify's knowledge graph beyond local source directories and supply essential infrastructure. It details `graphify/ingest.py` for fetching and sanitizing external URLs [graphify/ingest.py:1-15](), `graphify/transcribe.py` for audio and video transcription, `graphify/file_slice.py` for splitting oversized documents [graphify/file_slice.py:1-18](), `graphify/manifest_ingest.py` for deterministic package dependency parsing [graphify/manifest_ingest.py:1-15](), and a suite of supporting utility modules (`paths.py`, `ids.py`, `querylog.py`, `mcp_ingest.py`, `semantic_cleanup.py`, `rcfile.py`, and `benchmark.py`).

---

## 1. URL Ingestion & Document Sidecars (`graphify/ingest.py`)

The ingestion pipeline fetches content from external sources (arXiv papers, PDFs, tweets, and web pages) and serializes them into annotated Markdown sidecar files equipped with YAML frontmatter for downstream semantic extraction [graphify/ingest.py:1-15]().

### URL Classification and Dispatching

The helper function `_detect_url_type(url: str) -> str` inspects the parsed hostname and path to categorize incoming requests [graphify/ingest.py:73-91]():
- **tweet**: Matches `twitter.com` and `x.com` domains, normalizing `x.com` to `twitter.com` for oEmbed lookups [graphify/ingest.py:77-79]() [graphify/ingest.py:117-122]().
- **arxiv**: Matches `arxiv.org` [graphify/ingest.py:80-81]().
- **github**: Matches `github.com` [graphify/ingest.py:82-83]().
- **youtube**: Matches `youtube.com` and `youtu.be` [graphify/ingest.py:84-85]().
- **pdf**: Identifies paths terminating in `.pdf` [graphify/ingest.py:86-88]().
- **image**: Detects raster image extensions (`.png`, `.jpg`, `.jpeg`, `.webp`, `.gif`) [graphify/ingest.py:89-90]().
- **webpage**: Fallback category for general HTTP/HTTPS URLs [graphify/ingest.py:91]().

Sources: `graphify/ingest.py:73-92()`

### Security, Fetching, and Frontmatter

All network requests are gated through SSRF-safe wrappers from `graphify/security.py` (`safe_fetch`, `safe_fetch_text`, `validate_url`) [graphify/ingest.py:14]() [SECURITY.md:31](). Extracted content is formatted with robust string sanitization:
- `_yaml_str(s: str) -> str`: Escapes backslashes, double quotes, newlines, carriage returns, tabs, null bytes, and Unicode line/paragraph separators (`U+2028`, `U+2029`) to prevent YAML injection attacks via hostile page titles or metadata [graphify/ingest.py:17-56]().
- `_fetch_tweet()` queries the Twitter oEmbed API to pull body content and author details, building a structured Markdown document with frontmatter keys (`source_url`, `type: tweet`, `author`, `captured_at`, `contributor`) [graphify/ingest.py:113-150]().
- `_fetch_webpage()` strips script and style blocks, converts HTML to clean ATX-heading Markdown via `markdownify`, and formats frontmatter metadata [graphify/ingest.py:94-111]() [graphify/ingest.py:153-179]().

Sources: `graphify/ingest.py:17-179()`, `graphify/security.py:1()`

### Diagram: URL Ingestion Flow

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ExtURL["ExternalURL"]
        RawHTML["RemoteHTMLOrAPIResponse"]
    end

    subgraph "Code_Entity_Space"
        Detect["_detect_url_type() [graphify/ingest.py:73-91]"]
        SafeFetch["safe_fetch_text() [graphify/security.py]"]
        FetchWeb["_fetch_webpage() [graphify/ingest.py:153-179]"]
        YamlEsc["_yaml_str() [graphify/ingest.py:17-56]"]
        SafeFile["_safe_filename() [graphify/ingest.py:59-65]"]
        Sidecar["MarkdownSidecarFile"]
    end

    ExtURL --> Detect
    Detect -->|webpage| FetchWeb
    FetchWeb --> SafeFetch
    SafeFetch --> YamlEsc
    YamlEsc --> SafeFile
    SafeFile --> Sidecar
```

Sources: `graphify/ingest.py:17-179()`, `graphify/security.py:1()`

---

## 2. Multimedia Transcription (`graphify/transcribe.py`)

The transcription module processes audio and video streams into text transcripts.

### Pipeline Steps
1. **Download:** `download_audio()` uses `yt-dlp` to fetch audio streams from video hosting links, outputting hashed filenames.
2. **Context Prompting:** `build_whisper_prompt()` retrieves god-node labels from the current graph corpus to prime Whisper on repository-specific terminology.
3. **Transcription:** `transcribe()` initializes `faster-whisper` (defaulting to the `"base"` model under CPU int8 quantized mode) and writes out clean text transcripts.

Sources: `graphify/transcribe.py:50-186()`

### Diagram: Multimedia Transcription Pipeline

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Media["MediaURLOrFile"]
        GraphCorpus["GodNodeLabelsCorpus"]
    end

    subgraph "Code_Entity_Space"
        Down["download_audio() [graphify/transcribe.py]"]
        Prompt["build_whisper_prompt() [graphify/transcribe.py]"]
        Exec["transcribe() [graphify/transcribe.py]"]
        Txt["TranscriptTextFile"]
    end

    Media -->|URL| Down
    Media -->|File| Exec
    Down --> Exec
    GraphCorpus --> Prompt
    Prompt -.->|InitialPrompt| Exec
    Exec --> Txt
```

Sources: `graphify/transcribe.py:50-186()`

---

## 3. Oversized Document Slicing (`graphify/file_slice.py`)

To prevent token limit exhaustion during semantic LLM extraction, `graphify/file_slice.py` splits oversized text documents into contiguous `FileSlice` intervals [graphify/file_slice.py:1-18]().

### Mechanisms
- **Splittable Types:** Restricted to plain text, Markdown (`.md`, `.mdx`, `.markdown`), reStructuredText (`.rst`), HTML, Jinja templates, and converted PDFs. Code files are explicitly excluded to preserve whole-symbol context [graphify/file_slice.py:44-54]().
- **Boundary Selection:** `_best_cut(text, start, end)` searches backward from slice windows for Markdown headings (`\n#`), paragraph breaks (`\n\n`), or newlines (`\n`) to preserve semantic coherence [graphify/file_slice.py:101-155]().
- **Anti-Fragmentation:** Every slice retains a reference to its parent file path (`unit_path`), ensuring that nodes extracted from across multiple slices merge correctly under the parent file during graph assembly [graphify/file_slice.py:12-14]() [graphify/file_slice.py:108-122]().

Sources: `graphify/file_slice.py:1-155()`

---

## 4. Package Manifest Ingestion (`graphify/manifest_ingest.py`)

`graphify/manifest_ingest.py` parses package dependency manifests (`apm.yml`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `pom.xml`) deterministically [graphify/manifest_ingest.py:1-35]().

### Canonical Package Resolution
Manifests are classified as code files rather than unstructured documents [tests/test_manifest_ingest.py:97-104](). Each package is assigned a canonical ID via `make_id("pkg", name)`, ensuring that references from dependent manifests converge onto a single hub node [graphify/manifest_ingest.py:73-78]() [tests/test_manifest_ingest.py:67-75](). Declared dependencies emit `depends_on` edges [graphify/manifest_ingest.py:117-140]().

Sources: `graphify/manifest_ingest.py:1-140()`, `tests/test_manifest_ingest.py:1-109()`

---

## 5. Core Utility & Support Modules

### Paths & Atomic Writes (`graphify/paths.py`)
- **Output Directory:** Centralizes management of the graph output folder via `GRAPHIFY_OUT` (defaulting to `graphify-out`), validating against project root overrides [graphify/paths.py:30-54]().
- **Windows Long Paths:** `os_long_path()` adds extended-length prefixes (`\\?\`) on Windows to support deeply nested file paths without stat/open failures [graphify/paths.py:56-82]().
- **Atomic Operations:** `os_replace_with_fallback()`, `write_text_atomic()`, and `write_json_atomic()` guarantee crash-safe writes by writing to temporary files in the target directory and swapping them atomically via `os.replace` (with robust fallbacks for Windows lock quirks and cross-device moves) [graphify/paths.py:84-160]() [tests/test_atomic_writes.py:1-53]().

Sources: `graphify/paths.py:1-160()`, `tests/test_atomic_writes.py:1-53()`

### Node ID Normalization (`graphify/ids.py`)
Provides the single source of truth for identifier normalization across AST extractors, semantic LLMs, and graph builders [graphify/ids.py:1-41]() [tests/test_id_normalization_contract.py:1-16]().
- `normalize_id(s: str) -> str`: Iterates `casefold` and Unicode `NFKC` normalization in a fixpoint loop to handle combining marks and length-changing case folding correctly. Replaces non-word runs with underscores and strips boundaries [graphify/ids.py:52-85]().
- `make_id(*parts: str) -> str`: Joins name parts and applies canonical normalization [graphify/ids.py:48-93]().
- `DeclIdRegistry`: Tracks and assigns unique declaration IDs within a file, handling collisions and underscored variants [graphify/ids.py:95-146]().

Sources: `graphify/ids.py:1-146()`, `tests/test_id_normalization_contract.py:1-53()`

### Additional Utilities
- **`querylog.py`**: Manages query history logs for graph searches and MCP tool executions.
- **`mcp_ingest.py`**: Ingestion parser for Model Context Protocol configuration files and schema definitions.
- **`semantic_cleanup.py`**: Post-processes extracted LLM fragments and node properties to enforce graph schema consistency [tests/test_semantic_cleanup.py:1-63]().
- **`rcfile.py`**: Discovers and loads project configuration settings and environment profiles.
- **`benchmark.py`**: Computes token reduction metrics and evaluates corpus compression efficiency.

Sources: `graphify/benchmark.py:1-121()`, `tests/test_semantic_cleanup.py:1-63()`

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [tests/fixtures/sample.go](tests/fixtures/sample.go)
- [tests/fixtures/sample.kt](tests/fixtures/sample.kt)
- [tests/fixtures/sample.php](tests/fixtures/sample.php)
- [tests/fixtures/sample.rs](tests/fixtures/sample.rs)
- [tests/fixtures/sample.swift](tests/fixtures/sample.swift)
- [tests/test_backend_env_isolation.py](tests/test_backend_env_isolation.py)
- [tests/test_backend_opt_in.py](tests/test_backend_opt_in.py)
- [tests/test_home_sandbox.py](tests/test_home_sandbox.py)
- [tests/test_image_vision.py](tests/test_image_vision.py)

</details>



The Graphify test suite is designed to ensure the robustness and correctness of the codebase across its multi-language extraction capabilities, semantic LLM pipeline, graph assembly, and CLI. The testing infrastructure is built upon `pytest` combined with a rich fixture library covering 36+ programming languages, making it possible to confidently validate complex parsing, resolution, and incremental graph updates [tests/test_languages.py:1-13](), [tests/test_extract.py:31-50]().

---

### Testing Architecture Overview

At a high level, the test suite comprises:

- **Unit tests** verifying individual modules and functions (e.g., deterministic ID generation and node disambiguation in `[tests/test_extract.py:15-28]()`).
- **Integration tests** exercising larger parts of the extraction and graph assembly pipeline.
- **Fixture-driven tests** validating the correctness of language-specific parsing by running extractors on representative source files (`[tests/test_languages.py:90-112]()`).
- **End-to-end CLI and extraction tests** ensuring the core functions and commands work correctly and produce expected results (`[tests/test_extract.py:76-81]()`).

The entire test asset collection resides under the top-level `tests/` directory. This setup enables isolated testing of extractors, graph builders, and helper utilities.

**Figure 1: Test Validation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Test Artifacts)"
        A_pytest_spec["pytest Specification Files"]
        B_fixtures["Fixture Files (tests/fixtures/sample.go, tests/fixtures/sample.rs, etc.)"]
    end

    subgraph "Code Entity Space (Testing Logic)"
        C_test_langs["tests/test_languages.py"]
        D_test_extract["tests/test_extract.py"]
    end

    subgraph "System Under Test"
        F_extract_py["graphify/extract.py"]
        G_engine_py["graphify/extractors/engine.py"]
        H_dicts["Node/Edge Dicts"]
    end

    A_pytest_spec --> C_test_langs
    B_fixtures --> F_extract_py
    C_test_langs --> F_extract_py
    D_test_extract --> F_extract_py
    F_extract_py --> G_engine_py
    G_engine_py --> H_dicts
```
Sources: [tests/test_languages.py:1-13](), [tests/test_extract.py:15-50](), [graphify/extract.py:1-35](), [graphify/extractors/engine.py:1-25]()

---

### Language Matrix and Fixture Library

Testing the multi-language extraction capability is critical due to Graphify’s support for over three dozen languages.

- Language extractors are tested against representative sample files located under `tests/fixtures/`, such as Rust (`[tests/fixtures/sample.rs:1-68]()`), Go (`[tests/fixtures/sample.go:1-55]()`), PHP (`[tests/fixtures/sample.php:1-79]()`), and Swift (`[tests/fixtures/sample.swift:1-83]()`).
- Tests assert that key structural elements (classes, methods, calls, inheritance) are extracted with correct labels, relationships, and extraction confidence levels.
- Environment isolation and fixtures like `_sandbox_home` (`[tests/conftest.py:50-66]()`) and `_cold_stat_index` (`[tests/conftest.py:80-99]`) ensure clean test states across runs.

This fixture-driven approach enables regression tests for all languages and facilitates adding new language extractors with high confidence.

For full detail on fixture organization, language-specific testing patterns, and pytest idioms, see [Test Suite & Fixtures](#7.1).

Sources: [tests/test_languages.py:1-194](), [tests/fixtures/sample.rs:1-68](), [tests/fixtures/sample.go:1-55](), [tests/conftest.py:50-99]()

---

### Integration and CLI Testing

Beyond unit and language tests, the suite validates pipeline merging, cross-file references, and disambiguation contracts.

- **Pipeline integration tests** ensure multiple extracted files merge correctly, preserving graph connectivity and handling incremental updates (`[tests/test_extract.py:76-81]()`). They test cross-file resolution, duplicate node ID disambiguation based on source path (`[tests/test_extract.py:83-122]()`), and stub separation (`[tests/test_extract.py:124-154]()`).
- **Cross-file resolution tests** check that same-named entities in different files do not collide, and references correctly point to canonical definitions to avoid duplication (`[tests/test_extract.py:155-166]()`).
- **Environment and backend isolation tests** (e.g. `[tests/test_backend_env_isolation.py:19-37]()`, `[tests/test_backend_opt_in.py:25-50]()`) verify that LLM configuration options and ambient keys do not interfere with deterministic test executions.

This layer of testing confirms that independent components compose correctly into a working system.

For comprehensive coverage of pipeline-level tests, CLI export, case-sensitivity contracts, and benchmarking, see [Integration & End-to-End Tests](#7.2).

Sources: [tests/test_extract.py:76-166](), [tests/test_backend_env_isolation.py:1-51](), [tests/test_backend_opt_in.py:1-78]()

---

### Continuous Integration (CI) and Automation

Graphify employs automated workflows to maintain code quality, correctness, and security across multiple Python versions and test targets.

**Figure 2: Test Suite Execution Flow**
```mermaid
graph LR
    subgraph "CI & Local Test Runner"
        CLI_Pytest["pytest Execution"]
        Lang_Matrix["tests/test_languages.py Matrix"]
        Extract_Tests["tests/test_extract.py Unit Tests"]
    end

    subgraph "Target Modules"
        Extract_Py["graphify/extract.py"]
        Engine_Py["graphify/extractors/engine.py"]
    end

    CLI_Pytest --> Lang_Matrix
    CLI_Pytest --> Extract_Tests
    Lang_Matrix --> Extract_Py
    Extract_Tests --> Extract_Py
    Extract_Py --> Engine_Py
```
This test workflow guarantees that changes pass tests across environments, generated files are in sync, and regressions are caught early.

Sources: [tests/test_languages.py:1-47](), [tests/test_extract.py:1-50](), [graphify/extract.py:1-35]()

---

### Child Pages

* **[Test Suite & Fixtures](#7.1)**: A deep dive into the test suite organization, including the layout of fixture directories for language pairs, the language matrix tests, and pytest conventions used throughout.
* **[Integration & End-to-End Tests](#7.2)**: Focused coverage of the pipeline-level and CLI integration tests, CLI export validation, hook installation verification, benchmarks, and resolution contract testing.

---

This high-level overview introduces the testing infrastructure components and their interactions ensuring reliability in Graphify’s complex multi-language and multi-stage extraction system.

Sources: [tests/test_languages.py:1-47](), [tests/test_extract.py:1-50](), [graphify/extract.py:1-35]()

---

# Page: Test Suite & Fixtures

# Test Suite & Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/csharp_extension_harness.py](tests/csharp_extension_harness.py)
- [tests/fixtures/sample.go](tests/fixtures/sample.go)
- [tests/fixtures/sample.kt](tests/fixtures/sample.kt)
- [tests/fixtures/sample.php](tests/fixtures/sample.php)
- [tests/fixtures/sample.rs](tests/fixtures/sample.rs)
- [tests/fixtures/sample.swift](tests/fixtures/sample.swift)
- [tests/fixtures/sample_cte.sql](tests/fixtures/sample_cte.sql)
- [tests/test_cpp_member_declaration_identity.py](tests/test_cpp_member_declaration_identity.py)
- [tests/test_cpp_receiver_chains.py](tests/test_cpp_receiver_chains.py)
- [tests/test_cpp_split_header_owner.py](tests/test_cpp_split_header_owner.py)
- [tests/test_cpp_underscore_ids.py](tests/test_cpp_underscore_ids.py)
- [tests/test_csharp_extension_calls.py](tests/test_csharp_extension_calls.py)
- [tests/test_csharp_extension_resolution.py](tests/test_csharp_extension_resolution.py)
- [tests/test_csharp_member_chain_calls.py](tests/test_csharp_member_chain_calls.py)
- [tests/test_csharp_method_owner_labels.py](tests/test_csharp_method_owner_labels.py)
- [tests/test_csharp_object_creation.py](tests/test_csharp_object_creation.py)
- [tests/test_csharp_underscore_collisions.py](tests/test_csharp_underscore_collisions.py)
- [tests/test_js_callback_calls.py](tests/test_js_callback_calls.py)
- [tests/test_js_dynamic_import_affected.py](tests/test_js_dynamic_import_affected.py)
- [tests/test_js_dynamic_imports.py](tests/test_js_dynamic_imports.py)
- [tests/test_kotlin_grammar.py](tests/test_kotlin_grammar.py)
- [tests/test_partial_extraction_warning.py](tests/test_partial_extraction_warning.py)
- [tests/test_relation_collapse_precedence.py](tests/test_relation_collapse_precedence.py)
- [tests/test_ts_parse_warning.py](tests/test_ts_parse_warning.py)
- [tests/test_unmapped_at_alias_resolution.py](tests/test_unmapped_at_alias_resolution.py)

</details>



The purpose of this page is to document the structure and operation of Graphify's test suite under `tests/`, which comprises ~660 files ensuring correctness across 36+ programming languages, semantic extractors, image-vision pipelines, and graph assembly routines. It relies on `pytest`, specialized language fixtures, advanced test harnesses, and strict process/environment sandboxing.

---

## Suite Organization & Conftest Infrastructure

The test infrastructure is located under the `tests/` directory and partitioned into module-level unit tests, language matrix verification, semantic backend mocks, and integration drivers. Global configuration and setup fixtures are managed in `tests/conftest.py` [tests/conftest.py:1-113]().

Key mechanisms established in `conftest.py`:
- **Symlink Probe (`_can_symlink`, `requires_symlinks`)**: Probes OS symlink creation capabilities at runtime using temporary directories, safely skipping symlink-dependent tests on Windows environments lacking elevated privileges or Developer Mode [tests/conftest.py:10-48]().
- **Home Sandbox (`_sandbox_home`)**: Allocates a throwaway temporary home directory via `tmp_path_factory` and overrides `HOME`, `USERPROFILE`, `LOCALAPPDATA`, and `Path.home()` to prevent tests from modifying a developer's real configuration folders [tests/conftest.py:50-65]().
- **Backend Environment Isolation (`_isolate_backend_env`)**: Clears backend-detection environment variables prior to every test execution to prevent ambient API keys or user settings from altering LLM routing tests [tests/conftest.py:67-78]().
- **Cold Stat Index (`_cold_stat_index`)**: Resets the module-global stat index in `graphify/cache.py` before every test to prevent stale file hashes across test roots [tests/conftest.py:80-97]().
- **Warning Filtering**: Configures pytest filter warnings for specific diagnostic libraries via `pytest_collection_modifyitems` [tests/conftest.py:108-113]().

Sources: [tests/conftest.py:1-113](), [tests/test_home_sandbox.py:1-64]()

---

## Language Matrix & Fixture Directory Structure

The test suite validates language parsers against individual source fixtures in `tests/fixtures/` and dedicated parser test modules.

### Specialized Language & Feature Test Modules

| Test Module Path | Purpose |
|------------------|-----------------------------------------------------------------|
| `tests/test_kotlin_grammar.py` | Validates Kotlin grammar node-type handling (#2526 import edges, #2550 fully-qualified call expressions, #2551 ERROR recovery parsing) [tests/test_kotlin_grammar.py:1-193](). |
| `tests/test_csharp_extension_resolution.py` | Validates C# extension-call binding production behavior across 3 stages of strictness (#4828) [tests/test_csharp_extension_resolution.py:1-163](). |
| `tests/test_cpp_member_declaration_identity.py` | Ensures zero-argument C++ member pairs share identity without overload guessing across splits [tests/test_cpp_member_declaration_identity.py:1-147](). |
| `tests/test_csharp_object_creation.py` | Verifies C# `new Foo(...)` construction expressions link constructing methods to the constructed type [tests/test_csharp_object_creation.py:1-182](). |
| `tests/test_js_dynamic_imports.py` | Verifies dynamic `import('…')` resolution across nested named functions and module scopes in JavaScript/TypeScript (#2575, #2584) [tests/test_js_dynamic_imports.py:1-165](). |
| `tests/test_relation_collapse_precedence.py` | Pins edge relation collapse precedence, ensuring generic relations (e.g. `references`) never overwrite specific ones (e.g. `calls`) (#1061) [tests/test_relation_collapse_precedence.py:1-168](). |

### Fixture Directory Layout

| Directory / File Path | Purpose |
|----------------------|-----------------------------------------------------------------|
| `tests/fixtures/` | Flat single-file fixtures for 36+ supported languages (`sample.rs`, `sample.kt`, `sample.cpp`, etc.) [tests/fixtures/sample.rs:1-68](), [tests/fixtures/sample.kt:1-49]() |
| `tests/fixtures/cpp_paired/` | C++ header and implementation pairing tests for symbol merging. |
| `tests/fixtures/swift_cross_file/` | Multi-file Swift call and protocol resolution scenarios. |
| `tests/fixtures/xaml_viewmodel/` | .NET XAML and ViewModel type binding fixtures. |

Sources: [tests/test_kotlin_grammar.py:1-193](), [tests/test_csharp_extension_resolution.py:1-163](), [tests/test_cpp_member_declaration_identity.py:1-147](), [tests/test_csharp_object_creation.py:1-182](), [tests/test_js_dynamic_imports.py:1-165](), [tests/test_relation_collapse_precedence.py:1-168](), [tests/fixtures/sample.rs:1-68](), [tests/fixtures/sample.kt:1-49]()

---

## Advanced Test Harnesses & Resolution Verification

Graphify includes sophisticated A/B harnesses to evaluate complex symbol binding strategies against decidable ground-truth fixtures.

### C# Extension Binding Harness (`tests/csharp_extension_harness.py`)
Issue `#4828` required testing multiple extension-call binding strategies (`S0` through `S9`). The harness (`tests/csharp_extension_harness.py`) pairs these candidates with fixtures defining `expect` edges (compile-time certain), `forbid` edges, and `optional` entries [tests/csharp_extension_harness.py:1-57](). The test suite executes `graph_bindings(name)` to verify that production rules avoid false positives while maximizing recall [tests/test_csharp_extension_resolution.py:40-57]().

Sources: [tests/csharp_extension_harness.py:1-57](), [tests/test_csharp_extension_resolution.py:1-163]()

---

## Semantic & Specialized Test Suites (Vision, Warnings, Security)

Beyond structural AST parsing, the suite includes comprehensive modules for LLM features, semantic warnings, and sandbox isolation:

- **Image Vision (`tests/test_image_vision.py`)**: Mocks multi-backend vision dispatch (Anthropic base64 blocks, OpenAI/Gemini data URIs, Bedrock Converse blocks, and `claude-cli` Read-tool paths), PDF text routing vs raster image partitioning, oversized image dropping, and symlink security checks [tests/test_image_vision.py:1-180]().
- **Partial Extraction Warnings (`tests/test_partial_extraction_warning.py`)**: Asserts that partial-parse diagnostics are actionable, carry no hardcoded issue numbers, correctly report error region lines, and gracefully handle cross-drive paths [tests/test_partial_extraction_warning.py:1-167]().
- **Home Sandbox Regression (`tests/test_home_sandbox.py`)**: Proves that global installer/uninstaller routines are strictly contained within temporary directories, safeguarding user configuration paths like `~/.claude` [tests/test_home_sandbox.py:1-64]().

Sources: [tests/test_image_vision.py:1-180](), [tests/test_partial_extraction_warning.py:1-167](), [tests/test_home_sandbox.py:1-64]()

---

## Data Flow & Architecture Diagrams

### Diagram 1: Natural Language Space to Code Entity Space (Kotlin Grammar Test Pipeline)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        T1["test_kotlin_imports_resolve_to_real_nodes()"]
        T2["test_kotlin_fully_qualified_calls_resolve()"]
    end

    subgraph "CodeEntitySpace"
        F1["tests/test_kotlin_grammar.py"]
        EX["graphify.extract.extract()"]
        KC["tests/fixtures/sample.kt"]
        RES["dict { nodes: list, edges: list }"]
    end

    T1 -->|invokes| EX
    T2 -->|invokes| EX
    EX -->|parses corpus| KC
    EX -->|returns graph dictionary| RES
    RES -->|asserts import FQN resolution| T1
    RES -->|asserts receiver-chained calls| T2
```

Sources: [tests/test_kotlin_grammar.py:34-113](), [tests/fixtures/sample.kt:1-49]()

### Diagram 2: Natural Language Space to Code Entity Space (C# Extension Resolution Harness)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TS1["test_production_never_emits_a_forbidden_edge()"]
        TS2["test_production_binds_the_decidable_extension_calls()"]
    end

    subgraph "CodeEntitySpace"
        TH["tests/csharp_extension_harness.py"]
        GB["csharp_extension_harness.graph_bindings()"]
        TC["tests/test_csharp_extension_resolution.py"]
        FX["FIXTURES dictionary"]
    end

    TS1 -->|invokes| TC
    TS2 -->|invokes| TC
    TC -->|calls| GB
    GB -->|loads fixture definition| TH
    TH -->|evaluates rules against| FX
```

Sources: [tests/test_csharp_extension_resolution.py:40-57](), [tests/csharp_extension_harness.py:60-163]()

---

# Summary

Graphify's test suite under `tests/` integrates conftest-driven sandboxing, language grammar verification matrices (such as Kotlin, C#, and TypeScript suites), semantic image-vision mock tests, and robust test harnesses. Through isolated process state, automated temp home allocations, and comprehensive fixtures, it guarantees structural and semantic correctness across all core modules.

---

# Page: Integration & End-to-End Tests

# Integration & End-to-End Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [tests/test_claude_md.py](tests/test_claude_md.py)
- [tests/test_cli_export.py](tests/test_cli_export.py)
- [tests/test_cloud_cta.py](tests/test_cloud_cta.py)
- [tests/test_codebuddy.py](tests/test_codebuddy.py)
- [tests/test_extract_code_only_cli.py](tests/test_extract_code_only_cli.py)
- [tests/test_gemini_hook.py](tests/test_gemini_hook.py)
- [tests/test_god_nodes_cli.py](tests/test_god_nodes_cli.py)
- [tests/test_install_strings.py](tests/test_install_strings.py)
- [tests/test_install_upgrade.py](tests/test_install_upgrade.py)
- [tests/test_read_hook.py](tests/test_read_hook.py)
- [tests/test_search_hook.py](tests/test_search_hook.py)
- [tests/test_serve_http.py](tests/test_serve_http.py)

</details>



## Purpose and Scope

The integration and end-to-end (E2E) test suite validates the complete operation of the `graphify` system across its pipeline stages, command-line interface (CLI), HTTP/MCP transport servers, export pipelines, hook-guard interceptors, installer upgrade routines, and benchmark modules. These tests ensure that components—such as AST extractors, semantic LLM extractors, Starlette ASGI apps, MCP transports, hook guards, export targets, and watcher reconciliation loops—interoperate correctly, handle error conditions gracefully, and preserve contract invariants across upgrades.

---

## Pipeline & CLI Integration Tests

Pipeline-level integration tests verify end-to-end workflows using subprocess executions and programmatic entrypoints against real corpus directories and mock environments.

### Core Extract CLI and Flag Validation

The CLI extraction path handles failures and flags across AST and semantic passes. For example, `tests/test_extract_code_only_cli.py` exercises:
- The `--code-only` flag, which allows mixed repositories (code + docs) to build code-only graphs without requiring LLM API keys `[tests/test_extract_code_only_cli.py:38-51]()`.
- Output directory overrides via `--output` (acting as an alias for `--out`) `[tests/test_extract_code_only_cli.py:83-105]()`.
- VCS ignore toggles via `--no-gitignore`, ensuring that persisted settings survive subsequent flagless runs `[tests/test_extract_code_only_cli.py:107-158]()`.

### Export CLI Behavioral Tests

Export integration tests (`tests/test_cli_export.py`) verify subcommands that transform `graph.json` into visualization targets:
- Interactive Vis.js `graph.html`, verifying top-level hyperedge prioritization over nested copies and `--no-viz` cleanup behavior `[tests/test_cli_export.py:78-126]()`.
- Obsidian vault notes and canvas boards via `export obsidian` with custom directory targets `[tests/test_cli_export.py:130-147]()`.
- Wiki markdown generation via `export wiki` supporting edges-only graph structures `[tests/test_cli_export.py:150-171]()`.
- Cypher query file generation for Neo4j and FalkorDB via `export neo4j` and `export falkordb` `[tests/test_cli_export.py:188-208]()`.

### God Nodes CLI Subcommand

The `god-nodes` subcommand is tested via `tests/test_god_nodes_cli.py`, which validates text and JSON outputs, top-node ranking limits, and the exclusion of file-type nodes from ranking calculations `[tests/test_god_nodes_cli.py:39-76]()`.

```mermaid
graph TD
    TestScript["tests/test_extract_code_only_cli.py"] --> RunCLI["subprocess.run(graphify extract)"]
    RunCLI --> CLIEntry["graphify.__main__.main()"]
    CLIEntry --> CheckCodeOnly{"--code-only passed?"}
    CheckCodeOnly -->|Yes| ASTPass["graphify.extract.extract_code()"]
    CheckCodeOnly -->|No & No API Key| RaiseError["Error with --code-only hint"]
    ASTPass --> Build["graphify.build.build_from_json()"]
    Build --> WriteOut["Write graphify-out/graph.json"]

    style TestScript fill:#fff,stroke:#000
    style RunCLI fill:#fff,stroke:#000
    style CLIEntry fill:#fff,stroke:#000
    style CheckCodeOnly fill:#fff,stroke:#000
    style ASTPass fill:#fff,stroke:#000
    style RaiseError fill:#fff,stroke:#000
    style Build fill:#fff,stroke:#000
    style WriteOut fill:#fff,stroke:#000
```

Sources: `[tests/test_extract_code_only_cli.py:1-163]`, `[tests/test_cli_export.py:1-208]`, `[tests/test_god_nodes_cli.py:1-76]()`

---

## HTTP Transport & MCP Serving Tests

The Streamable HTTP transport and MCP server components are tested in-process using Starlette's `TestClient` (`tests/test_serve_http.py`), avoiding raw socket overhead while validating ASGI wiring.

### ASGI Wire Tests

`tests/test_serve_http.py` exercises:
- Application building via `graphify.serve._build_http_app()` and successful JSON-RPC initialization requests `[tests/test_serve_http.py:63-72]()`.
- Authentication layers, checking bearer tokens and `X-API-Key` header validation (`401 Unauthorized` on missing/wrong keys, `200 OK` on valid keys) `[tests/test_serve_http.py:81-140]()`.
- Custom mount path routing (`/graph` vs `/mcp`) `[tests/test_serve_http.py:142-149]()`.
- Full `initialize` -> `notifications/initialized` -> `tools/list` roundtrips over HTTP `[tests/test_serve_http.py:151-173]()`.

```mermaid
graph TD
    TestClient["tests/test_serve_http.py:TestClient"] --> SendPost["POST /mcp"]
    SendPost --> BuildApp["graphify.serve._build_http_app()"]
    BuildApp --> AuthCheck{"API Key Configured?"}
    AuthCheck -->|Valid Token| StarletteApp["Starlette ASGI Application"]
    AuthCheck -->|Invalid Token| Return401["HTTP 401 Unauthorized"]
    StarletteApp --> MCPHandler["MCP JSON-RPC Dispatcher"]
    MCPHandler --> Return200["HTTP 200 OK & Session Header"]

    style TestClient fill:#fff,stroke:#000
    style SendPost fill:#fff,stroke:#000
    style BuildApp fill:#fff,stroke:#000
    style AuthCheck fill:#fff,stroke:#000
    style StarletteApp fill:#fff,stroke:#000
    style Return401 fill:#fff,stroke:#000
    style MCPHandler fill:#fff,stroke:#000
    style Return200 fill:#fff,stroke:#000
```

Sources: `[tests/test_serve_http.py:1-188]()`

---

## Agent Install, Hook Roundtrips & Upgrade Tests

Integration tests ensure that AI coding assistant integrations (Claude Code, Gemini CLI, Codebuddy, etc.) adhere to the query-first policy (issue #580) and correctly invoke shell-agnostic subcommands (`graphify hook-guard`) rather than brittle inline shell scripts.

### Instruction Strings and Query-First Policy

`tests/test_install_strings.py` validates that all install surfaces (`_SEARCH_NUDGE`, `_READ_NUDGE`, `_CLAUDE_MD_SECTION`, `_AGENTS_MD_SECTION`, etc. in `graphify/__main__.py`) recommend `graphify query` as the primary action and ban outdated report-first phrasing (`ALWAYS read GRAPH_REPORT.md before...`) `[tests/test_install_strings.py:50-97]()`.

### PreToolUse Hook Guard Tests

Hook guards are tested via `tests/test_read_hook.py`, `tests/test_search_hook.py`, and `tests/test_gemini_hook.py`:
- `hook-guard read` intercepts `Read|Glob` calls, nudging assistants toward `graphify query` when a graph exists, while failing open on malformed input or missing graphs `[tests/test_read_hook.py:31-154]()`.
- `hook-guard search` intercepts `Bash|Grep` tool inputs (such as `grep`, `rg`, `find`, `fd`) without blocking execution (`permissionDecision` is never `deny`) `[tests/test_search_hook.py:27-148]()`.
- `hook-guard gemini` returns `{"decision":"allow"}` with optional `additionalContext` for the Gemini CLI `[tests/test_gemini_hook.py:22-71]()`.

### Installer Upgrade-in-Place Tests

`tests/test_install_upgrade.py` and `tests/test_claude_md.py` verify that running `graphify claude install` or project initializers on an existing codebase with stale report-first instructions or legacy bash pipelines successfully upgrades them to shell-agnostic `hook-guard` commands while preserving non-graphify user content `[tests/test_install_upgrade.py:93-157]()`.

```mermaid
graph TD
    HookTest["tests/test_read_hook.py / test_search_hook.py"] --> SubprocessRun["subprocess.run(graphify hook-guard)"]
    SubprocessRun --> MainEntry["graphify.__main__.main()"]
    MainEntry --> ReadStdin["Read JSON Tool Input from Stdin"]
    ReadStdin --> CheckGraph{"graphify-out/graph.json Exists?"}
    CheckGraph -->|Yes| OutputNudge["Output JSON with graphify query Nudge"]
    CheckGraph -->|No| ExitSilent["Exit 0 Silently (Fail Open)"]

    style HookTest fill:#fff,stroke:#000
    style SubprocessRun fill:#fff,stroke:#000
    style MainEntry fill:#fff,stroke:#000
    style ReadStdin fill:#fff,stroke:#000
    style CheckGraph fill:#fff,stroke:#000
    style OutputNudge fill:#fff,stroke:#000
    style ExitSilent fill:#fff,stroke:#000
```

Sources: `[tests/test_install_strings.py:1-149]()`, `[tests/test_claude_md.py:1-169]()`, `[tests/test_read_hook.py:1-154]()`, `[tests/test_search_hook.py:1-195]()`, `[tests/test_gemini_hook.py:1-71]()`, `[tests/test_install_upgrade.py:1-277]()`

---

## Resolution Contract Tests

Resolution contract tests guard against phantom nodes and ensure cross-file and sibling references map correctly to extracted node identifiers.

### Module & Sibling Import Resolution

Issue #3430 regression tests (`tests/test_loose_sibling_import_resolution.py`) verify loose/namespace-style sibling module imports below the scan root `[tests/test_loose_sibling_import_resolution.py:1-50]()`. They assert that relative imports between sibling files (e.g., `import greeter` inside `scripts/main.py`) resolve to correctly prefixed node identifiers (`scripts_main` -> `scripts_greeter`) while maintaining package isolation rules under PEP 328 `[tests/test_loose_sibling_import_resolution.py:152-184]()`.

Sources: `[tests/test_loose_sibling_import_resolution.py:1-184]()`

---

## Token-Reduction Benchmarks & Query Testing

The token-reduction benchmarking system (`graphify/benchmark.py`) measures the context savings achieved by graphify queries compared to a naive full-corpus approach `[graphify/benchmark.py:1-121]()`. Tests in `tests/test_benchmark.py` and `tests/test_benchmark_real_query.py` verify:
- Subgraph token estimation via `_query_subgraph_tokens()` using MCP query graph defaults (`graphify.serve._query_graph_text`) `[tests/test_benchmark_real_query.py:39-45]()`.
- Budget enforcement and truncation handling (`[!] TRUNCATED` markers when token budgets are exceeded) `[tests/test_benchmark_real_query.py:47-56]()`.

Sources: `[graphify/benchmark.py:1-121]()`, `[tests/test_benchmark.py:1-198]()`, `[tests/test_benchmark_real_query.py:1-74]()`

---

## Key Data Flow and Components

```mermaid
flowchart TD
    subgraph CLI & Server Entrypoints
        CLIExtract["graphify.__main__.main() -> extract"]
        CLIExport["graphify.__main__.main() -> export"]
        HTTPBuild["graphify.serve._build_http_app()"]
        HookGuard["graphify.__main__.main() -> hook-guard"]
    end

    subgraph Integration Test Suite
        TestExtractCLI["tests/test_extract_code_only_cli.py"]
        TestExportCLI["tests/test_cli_export.py"]
        TestServeHTTP["tests/test_serve_http.py"]
        TestHooks["tests/test_read_hook.py\ntests/test_search_hook.py"]
        TestUpgrade["tests/test_install_upgrade.py"]
    end

    TestExtractCLI --> CLIExtract
    TestExportCLI --> CLIExport
    TestServeHTTP --> HTTPBuild
    TestHooks --> HookGuard
    TestUpgrade --> CLIExtract

    style CLIExtract fill:#fff,stroke:#000
    style CLIExport fill:#fff,stroke:#000
    style HTTPBuild fill:#fff,stroke:#000
    style HookGuard fill:#fff,stroke:#000
    style TestExtractCLI fill:#fff,stroke:#000
    style TestExportCLI fill:#fff,stroke:#000
    style TestServeHTTP fill:#fff,stroke:#000
    style TestHooks fill:#fff,stroke:#000
    style TestUpgrade fill:#fff,stroke:#000
```

Sources: `[tests/test_extract_code_only_cli.py:1-163]()`, `[tests/test_cli_export.py:1-208]()`, `[tests/test_serve_http.py:1-188]()`, `[tests/test_read_hook.py:1-154]()`, `[tests/test_install_upgrade.py:1-277]()`

---

# Page: Developer Guide & Contributing

# Developer Guide & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/DISCUSSION_TEMPLATE/q-a.yml](.github/DISCUSSION_TEMPLATE/q-a.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/welcome.yml](.github/workflows/welcome.yml)
- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-MIT](LICENSE-MIT)
- [NOTICE](NOTICE)
- [RELEASING.md](RELEASING.md)
- [SUPPORT.md](SUPPORT.md)
- [graphify/pi/index.ts](graphify/pi/index.ts)
- [graphify/pi/package.json](graphify/pi/package.json)
- [tests/pi.test.ts](tests/pi.test.ts)
- [tests/test_msbuild_dir_evidence.py](tests/test_msbuild_dir_evidence.py)
- [tests/test_pi_guard_install.py](tests/test_pi_guard_install.py)

</details>



This page outlines the technical processes for extending, contributing to, and maintaining the `graphify` codebase. It covers adding support for new programming languages, managing cross-platform AI agent skill files, handling documentation translations, coordinating continuous integration and release workflows, issue templates, and containerized deployment infrastructure [CONTRIBUTING.md:1-111]().

As a parent page, this overview provides high-level architectural summaries. For detailed technical procedures, refer to the child pages:
- [Adding Language Extractors](#8.1) — Step-by-step guide for adding a new language: `extract_<lang>`, `_DISPATCH` registration, `CODE_EXTENSIONS`, fixtures, and migration invariants.
- [Skill Generation & Platform Manifests](#8.2) — `tools/skillgen/gen.py` rendering per-platform `SKILL.md` files and `skills/` bundles from fragments and `platforms.toml`; split vs monolith buckets, `--check`/`--bless`/`--audit-coverage`, and CI drift detection.
- [CI, Release & Repo Governance](#8.3) — GitHub Actions workflows (`ci.yml`, `release-graph.yml`, `welcome.yml`), issue/PR templates, `CODEOWNERS`, `RELEASING.md`, Docker packaging, and documentation translation maintenance.

---

## Adding Language Extractors

Graphify leverages `tree-sitter` for high-performance structural AST extraction across 36+ programming languages. To add support for a new language, contributors implement language-specific extractors within the `graphify/extractors/` package and register them in the global dispatch table [CONTRIBUTING.md:88-94]().

- **Extraction Logic**: Write an extraction function in `graphify/extractors/` that parses source code into knowledge graph nodes and edges using `tree_sitter` parsers [graphify/extractors/solidity.py:72-117]().
- **Dispatch Registration**: Register the extractor in `_DISPATCH` inside `graphify/extract.py` alongside its canonical file extensions.
- **Testing and Fixtures**: Provide comprehensive test coverage with per-language fixtures under `tests/fixtures/` and integration tests [tests/test_solidity_extractor.py:52-70]().

For an in-depth, step-by-step guide including migration invariants and local development setup using `uv`, see the child page [Adding Language Extractors](#8.1).

Sources: `[CONTRIBUTING.md:88-94](), [graphify/extractors/solidity.py:72-117](), [tests/test_solidity_extractor.py:52-70]()`

---

## Skill Generation & Platform Manifests

Graphify integrates with various AI coding assistants via platform-specific skill files (`SKILL.md`) and bundled references under `graphify/skills/`. Because core instructions are shared while platform-specific syntaxes differ, these files are compiled directly from authoritative source fragments [CONTRIBUTING.md:32-33]().

- **Source Fragments**: Markdown fragments live under `tools/skillgen/fragments/`, categorized into core rules, shared sections, and platform overrides [CONTRIBUTING.md:32-33]().
- **Platform Configuration**: `tools/skillgen/platforms.toml` maps fragments to target AI platforms.
- **Generator Execution**: Contributors run `uv run python -m tools.skillgen --bless` to regenerate manifests rather than editing them by hand [CONTRIBUTING.md:66-66]().

For detailed practices on fragment composition, validation flags (`--check`), and CI drift detection, see the child page [Skill Generation & Platform Manifests](#8.2).

Sources: `[CONTRIBUTING.md:32-33](), [CONTRIBUTING.md:66-66]()`

---

## CI, Release & Repo Governance

The CI and release pipelines automate validation, linting, testing, and graph distribution across versions. Workflows under `.github/workflows/ci.yml` enforce rigorous checks including skillgen drift detection (`--check`), per-host coverage audits, pytest test matrices across Python versions, Pi guard integration tests, and static security analysis [.github/workflows/ci.yml:11-129]().

Repository governance is maintained via structured issue and PR templates, automated welcome comments (`.github/workflows/welcome.yml`), code owners (`.github/CODEOWNERS`), and strict contribution guidelines enforcing deterministic extraction and provenance preservation [CONTRIBUTING.md:3-27](), [.github/workflows/welcome.yml:1-56](), [.github/CODEOWNERS:1-21]().

For comprehensive details on GitHub Actions workflows, release scripts (`RELEASING.md`), containerized packaging, and documentation translation maintenance, see the child page [CI, Release & Repo Governance](#8.3).

Sources: `[.github/workflows/ci.yml:11-129](), [CONTRIBUTING.md:3-27](), [.github/workflows/welcome.yml:1-56](), [.github/CODEOWNERS:1-21]()`

---

## Architecture Diagrams Bridging Concepts to Code

### Extraction Dispatch & Contributor Workflow

This diagram bridges natural language feature requests to the exact parser dispatch and test validation routines in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIssue["UserReportsParserBugOrMissingLanguage"]
        PRReview["PRSubmittedWithTestFixtureAndExtractor"]
    end

    subgraph "CodeEntitySpace"
        ExtractorMod["graphify/extractors/solidity.py"]
        DispatchTab["graphify/extract.py"]
        TestRunner["tests/test_solidity_extractor.py"]
        BaseUtil["graphify/extractors/base.py"]
    end

    UserIssue -->|writes test| TestRunner
    PRReview -->|registers in| DispatchTab
    DispatchTab -->|invokes| ExtractorMod
    ExtractorMod -->|uses| BaseUtil
    TestRunner -->|asserts nodes/edges| ExtractorMod
```

Sources: `[CONTRIBUTING.md:88-94](), [graphify/extractors/solidity.py:72-117](), [tests/test_solidity_extractor.py:52-70]()`

---

### Skill Generation & Release Pipeline

This diagram maps the high-level release and skill generation commands executed by maintainers and CI to their underlying generator scripts and CI workflows.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        DocEdit["EditFragmentTemplatesOrReleaseTags"]
        CIEvent["TriggerGitHubActionsWorkflow"]
    end

    subgraph "CodeEntitySpace"
        GenScript["tools/skillgen/gen.py"]
        PlatformsToml["tools/skillgen/platforms.toml"]
        WorkflowCI[".github/workflows/ci.yml"]
        WorkflowRelease[".github/workflows/release-graph.yml"]
    end

    DocEdit -->|updates fragments| PlatformsToml
    CIEvent -->|runs job| WorkflowCI
    WorkflowCI -->|executes check| GenScript
    WorkflowRelease -->|generates asset| WorkflowCI
```

Sources: `[CONTRIBUTING.md:32-33](), [.github/workflows/ci.yml:11-48]()`

---

## Summary

The developer guide and contributing ecosystem establish strict invariants for determinism, provenance preservation, and automated verification across extractors, skills, tests, and CI pipelines. 

For detailed technical procedures, refer to the child pages:
- [Adding Language Extractors](#8.1)
- [Skill Generation & Platform Manifests](#8.2)
- [CI, Release & Repo Governance](#8.3)

Sources: `[CONTRIBUTING.md:1-111](), [.github/workflows/ci.yml:1-129]()`

---

# Page: Adding Language Extractors

# Adding Language Extractors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/extract.py](graphify/extract.py)
- [graphify/extractors/MIGRATION.md](graphify/extractors/MIGRATION.md)
- [graphify/extractors/__init__.py](graphify/extractors/__init__.py)
- [graphify/extractors/base.py](graphify/extractors/base.py)
- [graphify/extractors/engine.py](graphify/extractors/engine.py)
- [graphify/extractors/erlang.py](graphify/extractors/erlang.py)
- [graphify/extractors/json_config.py](graphify/extractors/json_config.py)
- [graphify/extractors/verilog.py](graphify/extractors/verilog.py)
- [graphify/ids.py](graphify/ids.py)
- [graphify/mcp_ingest.py](graphify/mcp_ingest.py)
- [tests/fixtures/new_languages/sample.erl](tests/fixtures/new_languages/sample.erl)
- [tests/fixtures/sample.mcp.json](tests/fixtures/sample.mcp.json)
- [tests/test_case_only_decl_ids_4904.py](tests/test_case_only_decl_ids_4904.py)
- [tests/test_cpp_nested_and_cli.py](tests/test_cpp_nested_and_cli.py)
- [tests/test_cpp_type_alias.py](tests/test_cpp_type_alias.py)
- [tests/test_erlang_extractor.py](tests/test_erlang_extractor.py)
- [tests/test_extract.py](tests/test_extract.py)
- [tests/test_extraction_spec_ids.py](tests/test_extraction_spec_ids.py)
- [tests/test_go_builtin_call_targets.py](tests/test_go_builtin_call_targets.py)
- [tests/test_id_normalization_contract.py](tests/test_id_normalization_contract.py)
- [tests/test_json_schema_config.py](tests/test_json_schema_config.py)
- [tests/test_languages.py](tests/test_languages.py)
- [tests/test_mcp_ingest.py](tests/test_mcp_ingest.py)
- [tests/test_module_level_underscore_decl_ids.py](tests/test_module_level_underscore_decl_ids.py)
- [tests/test_read_path_imports.py](tests/test_read_path_imports.py)
- [tests/test_scan_root_contextvar.py](tests/test_scan_root_contextvar.py)

</details>



## Purpose and Scope
This guide details the process of extending `graphify` with support for new programming languages. The extraction pipeline relies on **tree-sitter** for deterministic structural analysis, converting source files into a unified knowledge graph of nodes (files, classes, functions, types) and edges (calls, inheritance, imports, references) [graphify/extract.py:1-30]().

Sources: [graphify/extract.py:1-30]()

---

## Extraction Architecture & Data Flow

The extraction process splits into two distinct phases: local structural extraction per file, followed by corpus-wide cross-file resolution. The system supports 36+ languages via modular extractors located under `graphify/extractors/` [graphify/extract.py:32-74](), [graphify/extractors/__init__.py:42-76]().

### Extraction Dispatch and Resolution Flow
```mermaid
%% Title: Extraction Dispatch and Resolution Flow
graph TD
    subgraph "Local_Extraction_Phase"
        A["graphify/extract.py:extract()"] --> B["_DISPATCH in graphify/extract.py"]
        B --> C["graphify/extractors/solidity.py:extract_solidity()"]
        B --> D["graphify/extractors/rust.py:extract_rust()"]
        B --> E["graphify/extractors/erlang.py:extract_erlang()"]
        C & D & E --> F["Raw nodes and edges dict"]
    end

    subgraph "Cross_File_Resolution_Phase"
        F --> G["graphify/extractors/solidity.py:resolve_solidity_type_references()"]
        G --> H["Final merged and resolved graph"]
    end
```
Sources: [graphify/extract.py:32-74](), [graphify/extractors/__init__.py:42-76]()

---

## Step 1: Writing the Extractor Function

Each language extractor is implemented as a module inside `graphify/extractors/` [graphify/extractors/__init__.py:1-76](). An extractor function accepts a `Path` object and returns a dictionary containing `"nodes"`, `"edges"`, and optional `"error"` keys [graphify/extractors/json_config.py:86-116]().

### Extractor Function Signature and Pattern
```python
def extract_<lang>(path: Path) -> dict:
    """Parses source path, returns nodes and edges dicts."""
```

Key responsibilities during extraction:
1. **Safe Byte Reading**: Use `_read_source_bytes(path)` or `path.open("rb")` with bounded limits from `graphify.extractors.base` to handle encodings and prevent silent parsing failures [graphify/extractors/json_config.py:104-110]().
2. **Parser Initialization**: Load the corresponding tree-sitter grammar and parse source bytes into a syntax tree [graphify/extractors/json_config.py:97-114]().
3. **Node Emitting**: Create unique node IDs using `_make_id()` and `_file_stem(path)` to avoid collisions between identically named files in different directories [graphify/extractors/base.py:8-10](), [graphify/extractors/json_config.py:118-135]().
4. **Edge Emission**: Populate structural relationships (`contains`, `calls`, `inherits`, `imports_from`) with `confidence: "EXTRACTED"` [graphify/extractors/json_config.py:136-146]().

Sources: [graphify/extractors/base.py:1-142](), [graphify/extractors/json_config.py:86-146]()

---

## Step 2: Registering the Extractor

To integrate the new extractor into the dispatch mechanism:
1. Import the extractor function in `graphify/extract.py` [graphify/extract.py:35-95]().
2. Register the language in the internal `_DISPATCH` mapping or the `LANGUAGE_EXTRACTORS` registry in `graphify/extractors/__init__.py` associating file extensions and names to the `extract_<lang>` handler [graphify/extractors/__init__.py:42-76]().
3. Ensure file classification rules in `graphify/detect.py` recognize the new extension via `CODE_EXTENSIONS` or `DOC_EXTENSIONS` [graphify/extractors/markdown.py:10]().

Sources: [graphify/extract.py:35-95](), [graphify/extractors/__init__.py:42-76]()

---

## Step 3: Cross-File Resolution Integration

For languages supporting multi-file references, implement a resolver function (e.g., `resolve_solidity_type_references` or `resolve_rust_member_calls`) that inspects global nodes and edges to bind unresolved context-dependent references across file boundaries [graphify/extract.py:23-34](), [tests/test_languages.py:1-13]().

### Natural Language Space to Code Entity Space
```mermaid
%% Title: Natural Language Space to Code Entity Space Solidity
graph LR
    subgraph "Natural_Language_Space"
        NL["'Find where Counter contract increments count'"]
    end

    subgraph "Code_Entity_Space"
        direction TB
        FILE["Counter.sol"] --> C["contract Counter"]
        C --> M["function increment()"]
        C --> H["function record()"]
        M -- "calls (EXTRACTED)" --> H
    end

    NL -.-> C
    NL -.-> M
```
Sources: [tests/test_languages.py:90-134](), [graphify/extract.py:86-90]()

### Natural Language Space to Code Entity Space (Rust Cross-File Resolution)
```mermaid
%% Title: Natural Language Space to Code Entity Space Rust
graph LR
    subgraph "Natural_Language_Space"
        NL["'Trace self method call across split impl blocks'"]
    end

    subgraph "Code_Entity_Space"
        direction TB
        F1["state.rs"] --> ST["struct BlockchainState"]
        F2["apply.rs"] --> IM["impl BlockchainState"]
        IM --> M1["fn apply_block()"]
        F3["rollback.rs"] --> IM2["impl BlockchainState"]
        IM2 --> M2["fn rollback_one_block()"]
        M2 -- "calls (EXTRACTED)" --> M1
    end

    NL -.-> M2
    NL -.-> M1
```
Sources: [tests/test_languages.py:1-14](), [graphify/extract.py:86-90]()

---

## Step 4: Testing with Fixtures

New extractors require comprehensive test coverage and fixture files under `tests/fixtures/` or language-specific test modules [tests/test_languages.py:1-13]().

### Key Testing Patterns
- **Zero-Error Parsing**: Verify valid sample files parse without error keys [tests/test_languages.py:90-92]().
- **Symbol Discovery**: Assert expected AST nodes (classes, functions, structs, traits) appear in node labels [tests/test_languages.py:94-107]().
- **Edge Correctness**: Validate that call graphs, inheritance trees, and import links have `confidence: "EXTRACTED"` [tests/test_extract.py:67-74]().
- **Malformed Guard**: Test resilience against malformed tail comments or string literals [graphify/extractors/json_config.py:103-116]().

Sources: [tests/test_languages.py:90-134](), [tests/test_extract.py:67-74]()

---

## Package Migration Playbook: `extractors/` Invariants (MIGRATION.md)

When adding or refactoring extractors under `graphify/extractors/`, adhere strictly to these architectural invariants:
1. **Leaf Module Status**: Extractors in `extractors/` must remain leaf modules. **Do not** import from `graphify.extract` inside an extractor module to prevent circular dependencies [graphify/extractors/base.py:1-2]().
2. **Shared Base Utilities**: Use `_read_text`, `_make_id`, `_file_stem`, and `_read_source_bytes` from `graphify.extractors.base` [graphify/extractors/base.py:7-12](), [graphify/extractors/json_config.py:6]().
3. **Global Builtin Filtering**: Consult `_LANGUAGE_BUILTIN_GLOBALS` to prevent standard library constructors or builtins from generating polluting god-nodes [graphify/extractors/base.py:56-99]().
4. **Local Builtin Shadowing**: Define language-specific preprocessing or blocklists locally within the extractor module to handle language prelude types correctly [graphify/extractors/base.py:56-111]().
5. **Deterministic Execution**: Avoid ambient environment dependencies or shell calls during extraction [graphify/extract.py:1-3]().

Sources: [graphify/extractors/base.py:1-142](), [graphify/extractors/__init__.py:1-7](), [graphify/extract.py:1-3]()

---

## Summary Diagram: Multi-Language Extraction Pipeline

```mermaid
%% Title: Multi-Language Extraction and Resolution Pipeline
graph TB
    subgraph "Natural_Language_Space"
        NL2["User Query: 'Trace dependency graph for Counter'"]
    end

    subgraph "Extraction_Phase"
        DETECT["File Discovery & Classification"]
        DISPATCH["_DISPATCH Routing"]
        EXTRACT["extract_solidity()"]
        RAW["Raw Nodes & Edges"]
    end

    subgraph "Resolution_Phase"
        RESOLVE["resolve_solidity_type_references()"]
        BUILD["build_from_json()"]
        FINAL["Global Knowledge Graph"]
    end

    NL2 -.-> FINAL
    DETECT --> DISPATCH --> EXTRACT --> RAW --> RESOLVE --> BUILD --> FINAL
```
Sources: [graphify/extract.py:32-74](), [graphify/extractors/solidity.py:26-90]()

---

# Page: Skill Generation & Platform Manifests

# Skill Generation & Platform Manifests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/always_on/agents-md.md](graphify/always_on/agents-md.md)
- [graphify/always_on/claude-md.md](graphify/always_on/claude-md.md)
- [graphify/always_on/gemini-md.md](graphify/always_on/gemini-md.md)
- [graphify/skill-devin.md](graphify/skill-devin.md)
- [graphify/skills/claw/references/extraction-spec.md](graphify/skills/claw/references/extraction-spec.md)
- [graphify/skills/kiro/references/extraction-spec.md](graphify/skills/kiro/references/extraction-spec.md)
- [graphify/skills/pi/references/extraction-spec.md](graphify/skills/pi/references/extraction-spec.md)
- [tests/test_skillgen.py](tests/test_skillgen.py)
- [tools/skillgen/expected/graphify__always_on__agents-md.md](tools/skillgen/expected/graphify__always_on__agents-md.md)
- [tools/skillgen/expected/graphify__always_on__claude-md.md](tools/skillgen/expected/graphify__always_on__claude-md.md)
- [tools/skillgen/expected/graphify__always_on__gemini-md.md](tools/skillgen/expected/graphify__always_on__gemini-md.md)
- [tools/skillgen/expected/graphify__skill-aider.md](tools/skillgen/expected/graphify__skill-aider.md)
- [tools/skillgen/expected/graphify__skill-amp.md](tools/skillgen/expected/graphify__skill-amp.md)
- [tools/skillgen/expected/graphify__skill-claw.md](tools/skillgen/expected/graphify__skill-claw.md)
- [tools/skillgen/expected/graphify__skill-codex.md](tools/skillgen/expected/graphify__skill-codex.md)
- [tools/skillgen/expected/graphify__skill-copilot.md](tools/skillgen/expected/graphify__skill-copilot.md)
- [tools/skillgen/expected/graphify__skill-devin.md](tools/skillgen/expected/graphify__skill-devin.md)
- [tools/skillgen/expected/graphify__skill-droid.md](tools/skillgen/expected/graphify__skill-droid.md)
- [tools/skillgen/expected/graphify__skill-kilo.md](tools/skillgen/expected/graphify__skill-kilo.md)
- [tools/skillgen/expected/graphify__skill-kiro.md](tools/skillgen/expected/graphify__skill-kiro.md)
- [tools/skillgen/expected/graphify__skill-opencode.md](tools/skillgen/expected/graphify__skill-opencode.md)
- [tools/skillgen/expected/graphify__skill-pi.md](tools/skillgen/expected/graphify__skill-pi.md)
- [tools/skillgen/expected/graphify__skill-trae.md](tools/skillgen/expected/graphify__skill-trae.md)
- [tools/skillgen/expected/graphify__skill-vscode.md](tools/skillgen/expected/graphify__skill-vscode.md)
- [tools/skillgen/expected/graphify__skill-windows.md](tools/skillgen/expected/graphify__skill-windows.md)
- [tools/skillgen/expected/graphify__skill.md](tools/skillgen/expected/graphify__skill.md)
- [tools/skillgen/expected/graphify__skills__claw__references__extraction-spec.md](tools/skillgen/expected/graphify__skills__claw__references__extraction-spec.md)
- [tools/skillgen/expected/graphify__skills__kiro__references__extraction-spec.md](tools/skillgen/expected/graphify__skills__kiro__references__extraction-spec.md)
- [tools/skillgen/expected/graphify__skills__pi__references__extraction-spec.md](tools/skillgen/expected/graphify__skills__pi__references__extraction-spec.md)
- [tools/skillgen/fragments/always-on/agents-md.md](tools/skillgen/fragments/always-on/agents-md.md)
- [tools/skillgen/fragments/always-on/claude-md.md](tools/skillgen/fragments/always-on/claude-md.md)
- [tools/skillgen/fragments/always-on/gemini-md.md](tools/skillgen/fragments/always-on/gemini-md.md)
- [tools/skillgen/fragments/core/aider.md](tools/skillgen/fragments/core/aider.md)
- [tools/skillgen/fragments/core/core.md](tools/skillgen/fragments/core/core.md)
- [tools/skillgen/fragments/core/devin.md](tools/skillgen/fragments/core/devin.md)
- [tools/skillgen/fragments/references/shared/extraction-spec-compact-disk.md](tools/skillgen/fragments/references/shared/extraction-spec-compact-disk.md)
- [tools/skillgen/gen.py](tools/skillgen/gen.py)
- [tools/skillgen/platforms.toml](tools/skillgen/platforms.toml)

</details>



Skill generation is a build-time subsystem located in `tools/skillgen/gen.py` that renders per-platform `SKILL.md` files, always-on instruction blocks, and progressive `skills/` bundles from human-edited fragment templates and platform declarations in `platforms.toml` [tools/skillgen/gen.py:1-44](). This architecture enables `graphify` to support diverse AI coding assistants while maintaining a single, testable source of truth.

## System Overview & Fragment Architecture

The human-edited source of truth lives under `tools/skillgen/fragments/`, containing core instructions, dispatch logic, platform extractions, and shared references [tools/skillgen/gen.py:3-42](). The generator `tools/skillgen/gen.py` composites these fragments according to manifest declarations in `platforms.toml` to produce committed artifacts inside the `graphify/` package and expected snapshots in `tools/skillgen/expected/` [tools/skillgen/gen.py:35-43]().

```mermaid
graph TD
    NaturalLanguageSpace["NaturalLanguageSpace"] --> CoreFrag["tools/skillgen/fragments/core/core.md"]
    NaturalLanguageSpace --> RefFrags["tools/skillgen/fragments/references/"]
    CoreFrag --> GenRender["tools/skillgen/gen.py::render_all()"]
    RefFrags --> GenRender
    
    ConfigurationSpace["ConfigurationSpace"] --> PlatformsToml["tools/skillgen/platforms.toml"]
    PlatformsToml --> GenLoad["tools/skillgen/gen.py::load_platforms()"]
    GenLoad --> GenRender

    CodeEntitySpace["CodeEntitySpace"] --> GenRender
    GenRender --> ArtifactSkill["graphify/skill.md"]
    GenRender --> ArtifactBundle["graphify/skills/claude/references/"]
    GenRender --> ArtifactExpected["tools/skillgen/expected/"]
```

**Sources:** [tools/skillgen/gen.py:1-44](), [tests/test_skillgen.py:1-30]()

---

## Platform Manifest (`platforms.toml`) & Bucket Models

Platform behavior, file layouts, and fragment compositions are governed by `tools/skillgen/platforms.toml`. `skillgen` supports two primary bucket models for output distribution:

1. **Split Buckets**: The core `SKILL.md` holds a lean, primary instruction set that executes the default extraction pipeline with zero reference reads, while an accompanying `references/` directory contains on-demand deep-dive fragments (e.g., incremental updates, complex queries) [tests/test_skillgen.py:86-110]().
2. **Monolith Buckets**: All instructions, core logic, and references are rendered into a single self-contained Markdown file for platforms that do not support progressive sidecar directories [tools/skillgen/gen.py:116-118]().

Install-time routing and progressive sidecar staging are managed in `graphify/install.py`, which copies bundles atomically using tempfiles and `os.replace` or fallback mechanisms [graphify/install.py:150-181]().

```mermaid
graph TD
    ConfigSpace["ConfigurationSpace"] --> PlatformsTomlFile["tools/skillgen/platforms.toml"]
    PlatformsTomlFile --> LoadPlatformsFunc["tools/skillgen/gen.py::load_platforms()"]
    
    RuntimeInstallationSpace["RuntimeInstallationSpace"] --> LoadPlatformsFunc
    LoadPlatformsFunc --> SplitModel["Split Bucket Model"]
    LoadPlatformsFunc --> MonolithModel["Monolith Bucket Model"]
    
    SplitModel --> StageFunc["graphify/install.py::_stage_fake_package()"]
    MonolithModel --> InstallFunc["graphify/install.py::install()"]
    
    StageFunc --> DeploysSidecar[".claude/skills/graphify/references/"]
    InstallFunc --> DeploysMonolith[".aider/graphify/SKILL.md"]
```

**Sources:** [tools/skillgen/gen.py:120-136](), [graphify/install.py:150-189](), [tests/test_install_references.py:39-78]()

---

## CLI Interface & CI Drift Detection

The generator provides a robust CLI interface via `tools/skillgen/gen.py` to enforce anti-drift guarantees and maintain structural integrity during continuous integration [tools/skillgen/gen.py:10-23]().

| CLI Flag | Functionality & Purpose |
| :--- | :--- |
| `--check` | Performs a byte-diff of freshly rendered artifacts against committed files and `expected/` snapshots, exiting with status `1` if drift is detected [tools/skillgen/gen.py:13](). |
| `--bless` | Overwrites `expected/` snapshots using output from the current render, used when intentionally approving updates [tools/skillgen/gen.py:18](). |
| `--audit-coverage` | Compares per-host new renders against the immutable pre-split Git baseline `_V8_BASELINE_SHA` to ensure every heading is covered exactly once across the core and references [tools/skillgen/gen.py:48-70](). |
| `--schema-singleton` | Asserts that core enums (e.g., `file_type`) remain byte-identical across all generated variants [tools/skillgen/gen.py:15](). |
| `--always-on-roundtrip` | Validates that packaged always-on instruction blocks under `graphify/always_on/` reproduce their former constant string representations with sanctioned edits applied [tools/skillgen/gen.py:72-124](). |

**Sources:** [tools/skillgen/gen.py:12-23](), [tests/test_skillgen.py:25-50]()

---

## Implementation Details & Key Functions

The code structure of `tools/skillgen/gen.py` centres around template loading, fragment substitution, and validation mechanisms.

### Key Components

* `load_platforms()`: Parses `platforms.toml` to load platform definitions and fragment mappings [tools/skillgen/gen.py:35-45]().
* `render_all()`: Coordinates fragment combination, slot replacement (such as `{dispatch}` and `{extraction}`), and outputs structured `Artifact` dataclass instances [tools/skillgen/gen.py:100-140]().
* `audit_coverage()`: Implements per-host heading verification against `_V8_BASELINE_SHA` to guarantee no instructional regressions occur during split maintenance [tools/skillgen/gen.py:48-70]().
* `_write_version_stamp()` (`graphify/install.py`): Atomically generates a `.graphify_version` version stamp alongside installed `SKILL.md` paths using temp files and fallback mechanisms [graphify/install.py:150-181]().

**Sources:** [tools/skillgen/gen.py:27-140](), [graphify/install.py:150-181]()

---

# Page: CI, Release & Repo Governance

# CI, Release & Repo Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/DISCUSSION_TEMPLATE/q-a.yml](.github/DISCUSSION_TEMPLATE/q-a.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/welcome.yml](.github/workflows/welcome.yml)
- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE-MIT](LICENSE-MIT)
- [NOTICE](NOTICE)
- [RELEASING.md](RELEASING.md)
- [SUPPORT.md](SUPPORT.md)
- [docs/translations/README.fa-IR.md](docs/translations/README.fa-IR.md)
- [docs/translations/README.fil-PH.md](docs/translations/README.fil-PH.md)
- [docs/translations/README.he-IL.md](docs/translations/README.he-IL.md)
- [docs/translations/README.ja-JP.md](docs/translations/README.ja-JP.md)
- [docs/translations/README.ko-KR.md](docs/translations/README.ko-KR.md)
- [docs/translations/README.zh-CN.md](docs/translations/README.zh-CN.md)
- [graphify/pi/index.ts](graphify/pi/index.ts)
- [graphify/pi/package.json](graphify/pi/package.json)
- [tests/pi.test.ts](tests/pi.test.ts)
- [tests/test_msbuild_dir_evidence.py](tests/test_msbuild_dir_evidence.py)
- [tests/test_pi_guard_install.py](tests/test_pi_guard_install.py)

</details>



## Purpose and Scope
This page details repository governance, continuous integration (CI) pipelines, release automation workflows, and translation maintenance strategies for the Graphify codebase. It covers the GitHub Actions execution model defined in `[.github/workflows/ci.yml]()`, asset packaging in `[.github/workflows/release-graph.yml]()`, community engagement via `[.github/workflows/welcome.yml]()`, contribution guardrails in `[CONTRIBUTING.md]()`, and multi-language documentation parity.

---

## 1. GitHub Actions Continuous Integration (`ci.yml`)

The primary CI pipeline is defined in `[.github/workflows/ci.yml]()`. It executes across push events, pull requests, and manual dispatches on active release branches (`v1` through `v8`, `main`) `[.github/workflows/ci.yml:1-9]()`. The pipeline is structured into four concurrent verification jobs optimized with `astral-sh/setup-uv` and frozen dependency resolution.

### Job Breakdown and Implementation
1. **`skillgen-check`**: Acts as a fast lint guard ensuring generated skill artifacts under `graphify/skills/` match authoritative source fragments in `tools/skillgen/` `[.github/workflows/ci.yml:11-16]()`. Requires `fetch-depth: 0` to enable historical baseline diffs `[.github/workflows/ci.yml:22-25]()`. It executes validation scripts via `uv run --frozen python -m tools.skillgen` with flags `--check` `[.github/workflows/ci.yml:34-35]()`, `--audit-coverage` `[.github/workflows/ci.yml:37-38]()`, `--schema-singleton` `[.github/workflows/ci.yml:40-41]()`, `--monolith-roundtrip` `[.github/workflows/ci.yml:43-44]`, and `--always-on-roundtrip` `[.github/workflows/ci.yml:46-47]()`.
2. **`test`**: Executes the pytest suite across a matrix of Python versions (`3.11`, `3.12`, `3.13`, `3.14`) `[.github/workflows/ci.yml:49-54]()`. Installs dependencies with `uv sync --all-extras --frozen` `[.github/workflows/ci.yml:70-71]()` and executes `pytest tests/ -q --tb=short` `[.github/workflows/ci.yml:73-74]()`, followed by end-to-end install verification (`graphify install`) `[.github/workflows/ci.yml:76-80]()`.
3. **`pi-guard`**: Tests the Node-based Pi/Oh My Pi extension runtime (`graphify/pi/index.ts`) using Bun against the real installed Python CLI (`GRAPHIFY_TEST_CLI=$PWD/.venv/bin/graphify bun test tests/pi.test.ts`) `[.github/workflows/ci.yml:81-103]()`.
4. **`security-scan`**: Executes `bandit` for static analysis (`bandit -r graphify -ll`) and `pip-audit --strict` for dependency vulnerabilities (`[.github/workflows/ci.yml:104-129]()`).

```mermaid
graph TD
    Trigger["Push / PR / Dispatch event"] --> JobSkillGen["job: skillgen-check"]
    Trigger --> JobTest["job: test (matrix py3.11-3.14)"]
    Trigger --> JobPi["job: pi-guard"]
    Trigger --> JobSec["job: security-scan"]

    JobSkillGen --> RunSkillGen["python -m tools.skillgen --check"]
    JobTest --> RunSync["uv sync --all-extras --frozen"]
    RunSync --> RunPytest["pytest tests/ -q --tb=short"]
    JobPi --> RunBun["bun test tests/pi.test.ts"]
    JobSec --> RunBandit["bandit -r graphify -ll"]
    JobSec --> RunAudit["pip-audit --strict"]

    sub5["Sources"]
    style sub5 fill:none,stroke:none
    classDef codeStyle fill:#f9f,stroke:#333,stroke-width:2px;
    class Trigger,JobSkillGen,JobTest,JobPi,JobSec,RunSkillGen,RunSync,RunPytest,RunBun,RunBandit,RunAudit codeStyle
```
*Sources: [.github/workflows/ci.yml:1-130]*

---

## 2. Release Automation & Graph Asset Packaging (`release-graph.yml`)

The release asset generation pipeline (`[.github/workflows/release-graph.yml]()`) triggers upon publishing a GitHub Release or via manual `workflow_dispatch` `[.github/workflows/release-graph.yml:3-7]()`. It builds a self-hosting knowledge graph of the Graphify repository itself without incurring external API costs.

### Pipeline Execution Flow
1. **Checkout & Setup**: Checks out the repository with full history and configures Python 3.12 via `astral-sh/setup-uv` `[.github/workflows/release-graph.yml:15-20]()`.
2. **AST-Only Extraction**: Temporarily appends `*.md` and `*.txt` to `.graphifyignore` so extraction remains pure AST, then executes `graphify extract graphify/ --out .` `[.github/workflows/release-graph.yml:25-32]()`.
3. **Clustering & Reporting**: Runs `graphify cluster-only . --no-label` to partition communities numerically and generate `GRAPH_REPORT.md` `[.github/workflows/release-graph.yml:34-37]()`.
4. **Viewer Export**: Generates the interactive visualization via `graphify export html --graph graphify-out/graph.json` `[.github/workflows/release-graph.yml:39-40]()`.
5. **Archiving & Upload**: Bundles `graph.json`, `graph.html`, and `GRAPH_REPORT.md` into `graphify-self-graph.tar.gz`, uploading it to GitHub Releases (`softprops/action-gh-release@v2`) or saving workflow artifacts `[.github/workflows/release-graph.yml:42-64]()`.

```mermaid
graph TD
    Start["Workflow Trigger: release:published"] --> Checkout["actions/checkout@v6"]
    Checkout --> SetupUV["setup-uv (Python 3.12)"]
    SetupUV --> IgnoreMD["Append markdown to .graphifyignore"]
    IgnoreMD --> Extract["graphify extract graphify/ --out ."]
    Extract --> Cluster["graphify cluster-only . --no-label"]
    Cluster --> ExportHTML["graphify export html --graph graphify-out/graph.json"]
    ExportHTML --> Bundle["Tarball Bundle: graphify-self-graph.tar.gz"]
    Bundle --> Release["github.rest / action-gh-release"]

    sub5["Sources"]
    style sub5 fill:none,stroke:none
```
*Sources: [.github/workflows/release-graph.yml:1-65]*

---

## 3. Repository Governance & Welcome Automation (`welcome.yml`)

Repository interactions and community onboarding are governed by automated workflows, standardized templates, and explicit ownership boundaries.

### Welcome Automation Implementation (`welcome.yml`)
The workflow in `[.github/workflows/welcome.yml]()` listens to `issues: [opened]` and `pull_request_target: [opened]` events `[.github/workflows/welcome.yml:9-13]()`. Using `actions/github-script@v7` `[.github/workflows/welcome.yml:23]`, it inspects the author login:
- Bot accounts (ending in `[bot]`, such as Dependabot) are ignored `[.github/workflows/welcome.yml:31-34]()`.
- Human contributors receive a standardized greeting pointing to the real-time Discord server (`https://discord.gg/graphify`) and GitHub Discussions (`[.github/workflows/welcome.yml:36-49]()`).
- PR comments emphasize test suite passing on Python versions and deterministic extraction; issue comments request reproduction steps.

### Governance Files
- **`CODEOWNERS`**: Defines administrative ownership and review requirements for critical modules, workflows, and core extraction logic (`[.github/CODEOWNERS]()`).
- **`CONTRIBUTING.md`**: Establishes mandatory architectural invariants, data integrity rules, and development workflows (`[CONTRIBUTING.md:1-111]()`).
- **Issue & PR Templates**: Located under `.github/` directories (`[/.github/ISSUE_TEMPLATE/bug_report.yml]()`, `[/.github/PULL_REQUEST_TEMPLATE.md]()`) to capture expected behavior, reproduction steps, and platform context.

```mermaid
graph TD
    Event["GitHub Event: issues / pull_request_target"] --> ScriptEval["github-script@v7 Execution"]
    ScriptEval --> CheckBot{"payload.user.login endsWith '[bot]'?"}
    CheckBot -- Yes --> Exit["Return without comment"]
    CheckBot -- No --> CheckType{"context.eventName === 'pull_request_target'?"}
    CheckType -- Yes --> BuildPRMsg["Compose PR Welcome Body"]
    CheckType -- No --> BuildIssueMsg["Compose Issue Welcome Body"]
    BuildPRMsg --> PostComment["github.rest.issues.createComment"]
    BuildIssueMsg --> PostComment

    sub5["Sources"]
    style sub5 fill:none,stroke:none
    classDef codeStyle2 fill:#f9f,stroke:#333,stroke-width:2px;
    class Event,ScriptEval,CheckBot,CheckType,BuildPRMsg,BuildIssueMsg,PostComment codeStyle2
```
*Sources: [.github/workflows/welcome.yml:1-57], [.github/CODEOWNERS](), [CONTRIBUTING.md:1-111]*

---

## 4. Contribution Policy & Release Governance (`CONTRIBUTING.md`)

Contributors must adhere to strict data integrity and architecture rules outlined in `[CONTRIBUTING.md]()`.

### Core Invariants & Data Integrity Rules
1. **Preserve Correctness over Execution**: Partial or failed extractions must never overwrite valid persisted state or corrupt incremental caches (`[CONTRIBUTING.md:3]()`).
2. **Provenance Preservation**: Real source-backed records must not lose to richer sourceless stubs (`[CONTRIBUTING.md:15]()`).
3. **Deterministic Extraction**: AST extraction, symbol identity, and merge behavior must remain strictly deterministic regardless of ambient filesystem ordering or environment state (`[CONTRIBUTING.md:15]()`).
4. **Zero-Node & Shrink Guards**: Zero-node guards and shrink guards must prevent persisting smaller or corrupted graphs (`[CONTRIBUTING.md:103-104]()`).
5. **Generated Artifacts**: Never hand-edit generated skill files under `graphify/skills/`; instead, edit source fragments under `tools/skillgen/fragments/` and run `python -m tools.skillgen --bless` (`[CONTRIBUTING.md:66]()`).

---

## 5. Localization & Documentation Maintenance (`docs/translations/`)

Graphify maintains translated README headers across numerous locales (e.g., Hebrew `[docs/translations/README.he-IL.md]()`, Persian `[docs/translations/README.fa-IR.md]()`, Filipino `[docs/translations/README.fil-PH.md]()`, Simplified Chinese `[docs/translations/README.zh-CN.md]()`).

### Translation Parity Structure
- Each translation file contains a standard HTML dropdown header linking all supported language variants `[docs/translations/README.he-IL.md:10-15]()`.
- Badge links point to the active release branch (`v8`), PyPI package (`graphifyy`), and CI status `[docs/translations/README.he-IL.md:17-28]()`.
- Maintenance of translations requires synchronized updates to core quickstart snippets and link targets across all language files when CLI commands or cloud offerings change.

```mermaid
graph TD
    RootREADME["Root README.md"] --> TranslationDir["docs/translations/ directory"]
    TranslationDir --> HE["README.he-IL.md"]
    TranslationDir --> FA["README.fa-IR.md"]
    TranslationDir --> FIL["README.fil-PH.md"]
    TranslationDir --> ZH["README.zh-CN.md"]

    HE --> Dropdown["HTML details dropdown element"]
    FA --> Dropdown
    FIL --> Dropdown
    ZH --> Dropdown

    sub5["Sources"]
    style sub5 fill:none,stroke:none
```
*Sources: [docs/translations/README.he-IL.md:1-15], [docs/translations/README.fa-IR.md:1-15], [docs/translations/README.fil-PH.md:1-15], [docs/translations/README.zh-CN.md:1-15]*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [graphify/__main__.py](graphify/__main__.py)
- [graphify/build.py](graphify/build.py)
- [graphify/cache.py](graphify/cache.py)
- [graphify/cli.py](graphify/cli.py)
- [graphify/extract.py](graphify/extract.py)
- [graphify/extractors/engine.py](graphify/extractors/engine.py)
- [graphify/serve.py](graphify/serve.py)
- [graphify/validate.py](graphify/validate.py)
- [pyproject.toml](pyproject.toml)
- [tests/bench_query_scoring.py](tests/bench_query_scoring.py)
- [tests/test_build.py](tests/test_build.py)
- [tests/test_build_merge_hyperedges_and_prune.py](tests/test_build_merge_hyperedges_and_prune.py)
- [tests/test_cache.py](tests/test_cache.py)
- [tests/test_explain_cli.py](tests/test_explain_cli.py)
- [tests/test_explain_same_file_tie.py](tests/test_explain_same_file_tie.py)
- [tests/test_extract.py](tests/test_extract.py)
- [tests/test_extract_cli.py](tests/test_extract_cli.py)
- [tests/test_languages.py](tests/test_languages.py)
- [tests/test_long_path_hashing.py](tests/test_long_path_hashing.py)
- [tests/test_lookup_exit_codes.py](tests/test_lookup_exit_codes.py)
- [tests/test_office_incremental.py](tests/test_office_incremental.py)
- [tests/test_path_cli.py](tests/test_path_cli.py)
- [tests/test_serve.py](tests/test_serve.py)
- [tests/test_stat_index_portability.py](tests/test_stat_index_portability.py)
- [tests/test_unverified_semantic_shrink.py](tests/test_unverified_semantic_shrink.py)
- [tests/test_validate.py](tests/test_validate.py)
- [tests/test_word_count_cache.py](tests/test_word_count_cache.py)
- [uv.lock](uv.lock)

</details>



This page provides technical definitions for codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the `graphify` project. It serves as a comprehensive bridge between high-level documentation and the underlying implementation, detailing core concepts, pipeline stages, data structures, and terminology with precise code pointers.

---

## Core System Entities

### Extraction Pipeline
The multi-stage process that transforms raw files into a structured knowledge graph. The pipeline stages are fixed and sequential:

- **Detect:** Identifies all relevant files in the target corpus, classifies them into types (`CODE`, `DOCUMENT`, `PAPER`, `IMAGE`, `VIDEO`), and filters secrets or ignored files. It tracks file hashes for incremental builds in `manifest.json` [graphify/detect.py:20-60]().

- **Extract:** Converts files into graph fragments (nodes, edges). This is split into:
  - **Structural AST Extraction:** Uses `tree-sitter` parsers across 36+ languages to extract deterministic grammar-level fragments like classes, functions, and explicit calls [graphify/extract.py:1-45]().
  - **Semantic LLM Extraction:** Uses large language models to extract knowledge from non-code files or to infer higher-level semantic relations [graphify/llm.py:1-32]().

- **Build:** Assembles raw node and edge fragments into a fully resolved *NetworkX* directed graph `G`, handling node deduplication, ID normalization, ghost node merging, and external stub creation [graphify/build.py:1-120]().

- **Cluster:** Applies community detection algorithms (Leiden, Louvain) to partition the graph into clusters of related nodes, aiding visualization and query efficiency [graphify/cluster.py:1-55]().

- **Analyze:** Annotates the graph with analytics such as god nodes (high-degree hubs), surprising connections, and suggests questions for exploration [graphify/analyze.py:1-60]().

- **Report:** Generates human-readable summaries (`GRAPH_REPORT.md`) describing key findings and clusters [graphify/report.py:1-50]().

- **Export:** Serializes graph and metadata to multiple formats, including JSON, HTML visualization, GraphML, Neo4j Cypher scripts, and Obsidian vaults [graphify/export.py:1-100]().

Sources: [graphify/detect.py:20-60](), [graphify/extract.py:1-45](), [graphify/build.py:1-120](), [graphify/cluster.py:1-55](), [graphify/analyze.py:1-60](), [graphify/report.py:1-50](), [graphify/export.py:1-100]()

---

### Graph Artifacts

Files generated by the pipeline are stored under a configurable output directory, defaulting to `graphify-out/`. These artifacts enable querying, visualization, and integration:

| Artifact          | File Name        | Description                                                                                           |
|-------------------|------------------|---------------------------------------------------------------------------------------------------|
| **Full Graph**    | `graph.json`     | Serialized knowledge graph in NetworkX node-link JSON format, containing all nodes and edges [graphify/build.py:33]() |
| **Human Report**  | `GRAPH_REPORT.md`| Summarizes key concepts, communities, and surprising graph features [README.md:66-67]()         |
| **Manifest**      | `manifest.json`  | File hash and extraction status tracker for incremental builds [graphify/detect.py:30-45]()     |
| **Interactive Viz** | `graph.html`   | Browser-based force-directed graph using Vis.js for interactive exploration [README.md:64-65]() |
| **Build Config**  | `.graphify_build.json` | Persisted build options such as excludes and gitignore adherence for watch/update runs [graphify/watch.py:80-140]() |

Sources: [graphify/detect.py:20-45](), [graphify/build.py:33](), [graphify/export.py:1-100](), [graphify/watch.py:80-140](), [README.md:64-67]()

---

## Technical Jargon & Concepts

### Node and Edge Terminology

- **Node:** The fundamental entity representing code concepts (functions, classes), documents, layout elements, or semantic concepts. Each node has a unique stable `id`, `label`, type, and metadata such as source file and position [graphify/build.py:30-50]().

- **Edge:** A directed labeled relation connecting two nodes, indicating calls, inheritance, imports, semantic references, or grouping relationships. Edges carry a `relation` label and a confidence tier (`EXTRACTED`, `INFERRED`, `AMBIGUOUS`) [graphify/build.py:60-80](), [graphify/extractors/engine.py:44-62]().

- **Hyperedge:** A relation connecting more than two nodes collectively (e.g., semantic grouping of related concepts). These are keyed as `hyperedges` in the extraction JSON and normalized to connect member nodes logically [graphify/build.py:100-118]().

- **Ghost Node / Stub Node:** Nodes referenced in edges but missing declarative definitions in the corpus. Handled by minting external stub nodes with the `external` flag to avoid dangling edges, used especially for external dependency modules [graphify/build.py:80-105](), [tests/test_extract.py:124-154]().

- **God Node:** Nodes with exceptionally high degree (many connections), acting as hubs for core concepts or widely-referenced utilities. They provide query context but may be filtered or treated with heuristics to avoid clutter [README.md:45-47]().

Sources: [graphify/build.py:30-137](), [graphify/extractors/engine.py:44-62](), [tests/test_extract.py:124-154](), [README.md:45-47]()

---

### Extraction & Cache Concepts

- **AST Extraction:** Deterministic parsing with `tree-sitter` grammars producing precise `source_location`-tagged nodes and edges, e.g., function definitions and calls within code files [graphify/extract.py:1-45]().

- **Semantic Extraction:** LLM-powered inference generating higher-level or non-code nodes/edges, often from documents, PDFs, or plain text. These nodes have less precise `source_location` and carry semantic confidence tiers [graphify/llm.py:1-32]().

- **Content-Addressable Cache:** Per-file cache keyed by SHA-256 over content plus extractor version and grammar namespaces, enabling skipping redundant extractions on unchanged files [graphify/cache.py:1-40]().

- **Shrink Guard:** Safety mechanism that prevents overwriting an existing healthy graph when incremental or partial builds produce empty or incomplete chunks. It preserves graph integrity during rebuild failures [CHANGELOG.md:30-32]().

Sources: [graphify/extract.py:1-45](), [graphify/cache.py:1-40](), [CHANGELOG.md:30-32]()

---

### Graph Management and Querying

- **Community Detection:** The use of the Leiden or Louvain clustering algorithms to partition nodes into communities, improving insight and facilitating report generation [graphify/cluster.py:10-45]().

- **Confidence Levels:** Edge confidence reflects evidence strength: `EXTRACTED` for explicit AST-based data, `INFERRED` for semantic or LLM-inferred edges, and `AMBIGUOUS` for uncertain or conflicting relations [graphify/build.py:36-37](), [graphify/extractors/engine.py:44-62]().

- **Path Normalization:** Stable normalization of file and node IDs by scrubbing platform-specific path separators or drive roots to maintain consistent cross-platform identifiers [graphify/ids.py:1-25](), [graphify/build.py:30-54]().

- **Advisory Lock:** A process-level lock using OS-native file locking (e.g., `fcntl.flock`) to serialize rebuild operations and prevent concurrent graph update races [graphify/watch.py:160-185]().

- **Trigram Index:** Fast fuzzy search over node labels, supporting character sets with multilingual tokenizer fallbacks (e.g., `jieba` for Chinese). Supports query features like prefix matching and allows scalable natural language queries to the graph [graphify/serve.py:1-33]().

- **Bisection:** When LLM context limits or processing timeouts occur, large files or text chunks are recursively split into smaller slices using `bisect_slice`, allowing semantic extraction to complete progressively [graphify/llm.py:20-40]().

Sources: [graphify/cluster.py:10-45](), [graphify/build.py:30-70](), [graphify/extractors/engine.py:44-62](), [graphify/watch.py:160-185](), [graphify/serve.py:1-33]()

---

## Data Flow & Architecture Diagrams

### Diagram: Natural Language Space to Code Entity Space Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["UserQuery: 'How does the Auth logic work?'"]
    end

    subgraph "CodeEntitySpace"
        File["File: auth.py"]
        TS["graphify.extract.extract_python"]
        RawNode["RawExtractedNode: auth_py"]
        Build["graphify.build.build_from_json"]
        NXNode["networkx.DiGraph: Node auth_py"]
        Trigram["graphify.serve.TrigramIndex"]
        Engine["graphify.serve._read_graph"]
    end

    UserQuery -->|IssuesQuery| Engine
    File -->|ParsedBy| TS
    TS -->|Extracts| RawNode
    RawNode -->|AssembledBy| Build
    Build --> NXNode
    Engine --> Trigram
    Trigram --> NXNode
```
**Explanation:**  
Bridging natural language queries to underlying code entities by processing source files through `graphify.extract` and `graphify.build.build_from_json()` into a NetworkX graph, queried via the serving layer `graphify.serve`.

Sources: [graphify/extract.py:1-45](), [graphify/build.py:1-50](), [graphify/serve.py:45-100](), [graphify/detect.py:20-60]()

---

### Diagram: Watcher and Manifest Interaction for Incremental Updates
```mermaid
graph LR
    subgraph "Filesystem"
        Change["FileChangeDetected"]
    end

    subgraph "CodeEntitySpace"
        Watcher["graphify.watch"]
        Pending[".pending_changes"]
        Lock[".rebuild.lock"]
        Manifest["graphify.detect.manifest.json"]
        RebuildCmd["graphify.watch.check_update"]
        BuildGraph["graphify.build.build_merge"]
    end

    Change --> Watcher
    Watcher -->|QueuesChangedFiles| Pending
    Pending -->|DrainedPaths| RebuildCmd
    RebuildCmd -->|ComparesHashes| Manifest
    RebuildCmd -->|Triggers| BuildGraph
    BuildGraph -->|Updates| Manifest
    RebuildCmd -->|Releases| Lock
```
**Explanation:**  
Demonstrates how the file watcher monitors file changes, utilizes `.pending_changes` and `.rebuild.lock`, coordinates with `manifest.json`, and triggers `graphify.build.build_merge()` for efficient incremental updates.

Sources: [graphify/detect.py:20-60](), [graphify/build.py:1-50](), [graphify/watch.py:80-140]()

---

## Domain Concept Table

| Term                 | Code Reference                   | Explanation |
| -------------------- | ------------------------------- | ----------- |
| **Confidence Level**  | `graphify/build.py`              | Edge confidence labels represent evidence strength: `EXTRACTED` (directly from code), `INFERRED` (derived or semantic), `AMBIGUOUS` (uncertain). This affects reporting and edge filtering [graphify/build.py:36-37](). |
| **Community**         | `graphify/cluster.py`            | Graph partitions detected by algorithms like Leiden, grouping related nodes to reflect subsystems or logical components [graphify/cluster.py:10-45](). |
| **Path Normalization**| `graphify/ids.py`, `graphify/build.py` | Normalizes file and node IDs to a portable, stable form readable across OS and repo layouts, scrubbing drive roots and case differences [graphify/build.py:30-54](). |
| **Advisory Lock**     | `graphify/watch.py`              | Uses OS-level exclusive file locks to guarantee a single rebuild at a time, storing locking PID in `.rebuild.lock` [graphify/watch.py:160-185](). |
| **Bisection**         | `graphify/llm.py`                | File content is split into smaller chunks when extraction timeouts or token limits occur, enabling graceful retry of semantic extraction [graphify/llm.py:20-40](). |

Sources: [graphify/build.py:30-70](), [graphify/cluster.py:10-45](), [graphify/watch.py:160-185](), [graphify/llm.py:20-40]()

---

## Summary

This glossary links high-level terminology with concrete codebase implementations to aid understanding of `graphify` internals. It is essential for contributors implementing new extractors, debugging graph assembly, or extending query capabilities.

Sources: [graphify/build.py:1-120](), [graphify/extract.py:1-45](), [graphify/detect.py:20-60](), [graphify/serve.py:1-100](), [README.md:60-100](), [CHANGELOG.md:20-40]()