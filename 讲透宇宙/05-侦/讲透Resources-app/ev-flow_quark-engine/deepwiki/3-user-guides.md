<!-- source: DeepWiki mcp.deepwiki.com · repo ev-flow/quark-engine · page 3 User Guides · fetched 2026-11-16 -->

# User Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [.github/workflows/smoke_test.yml](.github/workflows/smoke_test.yml)
- [Pipfile](Pipfile)
- [Pipfile.lock](Pipfile.lock)
- [README.md](README.md)
- [quark/cli.py](quark/cli.py)
- [quark/config.py](quark/config.py)
- [quark/freshquark.py](quark/freshquark.py)
- [setup.py](setup.py)

</details>



This section covers all task-oriented documentation for users interacting with quark-engine. It describes how to invoke each interface, what each one does, and when to use it.

For conceptual background (five-stage analysis theory, rule format, scoring), see the [Core Concepts](#2) section. For internal architecture details aimed at contributors, see [Architecture](#4).

---

## Overview of User Entry Points

Quark-engine exposes four distinct interaction modes. Each is a separate entry point with a different use case:

| Interface | Command / Module | Use Case |
|---|---|---|
| `quark` CLI | `quark/cli.py` → `entry_point` | Batch analysis, report generation |
| `freshquark` CLI | `quark/freshquark.py` → `entry_point` | Download / update rule database |
| Quark Script API | `quark/script/__init__.py` | Programmatic, scriptable detection |
| `runFridaHook` | `quark/script/frida/` | Runtime dynamic instrumentation |
| `quark-agent` | `quark/agent/quarkAgent.py` → `entryPoint` | LLM-assisted natural language queries |

All three console scripts are registered in [setup.py:46-52]() via `entry_points`:

```
quark        → quark.cli:entry_point
freshquark   → quark.freshquark:entry_point
quark-agent  → quark.agent.quarkAgent:entryPoint
```

---

## Entry Point Relationships

**Diagram: User Entry Points and Their Backing Code**

```mermaid
flowchart TD
    subgraph "User Commands"
        fq["freshquark"]
        q["quark -a &lt;apk&gt; [options]"]
        qs["Python script\n(import quark.script)"]
        frida["runFridaHook\n(quark.script.frida)"]
        agent["quark-agent"]
    end

    subgraph "Entry Point Functions"
        fq_ep["quark/freshquark.py\nentry_point()"]
        q_ep["quark/cli.py\nentry_point()"]
        qs_ep["quark/script/__init__.py\nrunQuarkAnalysis()"]
        frida_ep["quark/script/frida/__init__.py\nrunFridaHook()"]
        agent_ep["quark/agent/quarkAgent.py\nentryPoint()"]
    end

    subgraph "Core Engine"
        quark_cls["quark/core/quark.py\nQuark"]
        parallel["quark/core/parallelquark.py\nParallelQuark"]
        rules["~/.quark-engine/quark-rules/rules/\n*.json"]
    end

    fq --> fq_ep
    q --> q_ep
    qs --> qs_ep
    frida --> frida_ep
    agent --> agent_ep

    fq_ep -->|"git clone / git pull"| rules
    q_ep -->|"Quark(apk, core_library)"| quark_cls
    q_ep -->|"ParallelQuark(..., num_of_process)"| parallel
    qs_ep --> quark_cls
    frida_ep -.->|"dynamic instrumentation"| quark_cls
    agent_ep -.->|"LLM tool calls"| quark_cls
    rules -->|"RuleObject(path, json_data)"| q_ep
```

Sources: [setup.py:46-52](), [quark/cli.py:1-30](), [quark/freshquark.py:1-20]()

---

## How the Interfaces Differ

**Diagram: Interface Selection by Workflow**

```mermaid
flowchart LR
    start["I want to..."]

    start --> A["Analyze an APK\nfrom the command line"]
    start --> B["Keep rule database\nup to date"]
    start --> C["Write a custom\ndetection script"]
    start --> D["Monitor API calls\nat runtime"]
    start --> E["Ask questions in\nnatural language"]

    A --> A1["quark -a apk -s\nquark -a apk -d\nquark -a apk -o out.json"]
    B --> B1["freshquark"]
    C --> C1["from quark.script import\nrunQuarkAnalysis, QuarkResult"]
    D --> D1["from quark.script.frida import\nrunFridaHook"]
    E --> E1["quark-agent\n(requires QuarkAgent extras)"]
```

Sources: [quark/cli.py:28-170](), [quark/freshquark.py:91-98](), [setup.py:22-27]()

---

## Interface Summary

### `freshquark` — Rule Download

`freshquark` is a thin wrapper around `git clone` / `git pull`. It populates `~/.quark-engine/quark-rules/` with the community rule set. It must be run before using the `quark` CLI with its default rule directory.

- Rules are stored at the path defined in `config.DIR_PATH` ([quark/config.py:9]())
- `HOME_DIR = ~/.quark-engine/`, `DIR_PATH = ~/.quark-engine/quark-rules/rules` ([quark/config.py:7-9]())
- Source repository: `https://github.com/quark-engine/quark-rules` ([quark/config.py:8]())

See [Rule Management with freshquark](#3.2) for full details.

---

### `quark` CLI — Batch Analysis

The `quark` CLI is the primary interface for running analysis against one or more APKs. It drives the `Quark` or `ParallelQuark` engine ([quark/cli.py:285-290]()), loads `RuleObject` instances from JSON files ([quark/cli.py:446-454]()), and dispatches output to one or more report formats.

Key option groups:

| Group | Options | Effect |
|---|---|---|
| APK input | `-a` | Path to APK file(s), required, accepts multiple |
| Report type | `-s`, `-d`, `-o`, `-w` | Summary, detail, JSON file, HTML web report |
| Rule selection | `-r`, `-s <label>`, `-d <label>` | Rule directory or filter by name/label |
| Filtering | `-t` | Minimum confidence threshold (20/40/60/80/100) |
| Extras | `-g`, `-c`, `-l`, `-C`, `-i`, `-p` | Call graphs, classification, label reports, comparison radar, method listing, permissions |
| Backend | `--core-library` | `androguard` (default), `rizin`, `radare2`, `shuriken` |
| Parallelism | `--multi-process N` | Use `ParallelQuark` with N worker processes |
| Rule generation | `--generate-rule` | Auto-generate rules from APK |

See [Command-Line Interface](#3.1) for full flag documentation and examples.

---

### Quark Script API — Programmatic Analysis

The script API exposes `runQuarkAnalysis`, `QuarkResult`, `Method`, `Behavior`, and manifest wrapper classes through `quark/script/__init__.py`. It is intended for writing reusable Python detection scripts rather than one-off CLI invocations.

See [Quark Script API](#3.3) for usage patterns and class documentation.

---

### `runFridaHook` — Dynamic Analysis

`quark/script/frida/` provides a `runFridaHook` function that attaches Frida to a running Android process, intercepts method calls at runtime, and returns `FridaResult` and `Behavior` objects. This complements the static analysis path by tracking actual runtime behavior.

See [Dynamic Analysis with Frida](#3.4) for setup and usage.

---

### `quark-agent` — LLM Interface

`quark-agent` is an optional component that wraps the analysis engine behind a Flask server and LangChain tool interface, allowing natural-language queries. It requires the `QuarkAgent` extras (`langchain`, `langchain-openai`, `flask`) defined in [setup.py:22-27]().

Install with:
```
pip install quark-engine[QuarkAgent]
```

See [QuarkAgent](#3.5) for configuration and invocation details.

---

## Typical Workflow

```mermaid
sequenceDiagram
    participant U as "User"
    participant FQ as "freshquark\n(quark/freshquark.py)"
    participant GH as "github.com/quark-engine/quark-rules"
    participant CLI as "quark CLI\n(quark/cli.py)"
    participant E as "Quark\n(quark/core/quark.py)"
    participant R as "RuleObject\n(quark/core/struct/ruleobject.py)"

    U->>FQ: freshquark
    FQ->>GH: git clone / git pull
    GH-->>FQ: *.json rule files → ~/.quark-engine/quark-rules/rules/
    U->>CLI: quark -a sample.apk -s
    CLI->>R: RuleObject(path, json_data) for each *.json
    CLI->>E: Quark(apk, core_library)
    loop "for each rule"
        CLI->>E: Quark.run(rule_obj)
        E-->>CLI: confidence, results
    end
    CLI-->>U: summary table + threat level
```

Sources: [quark/cli.py:172-346](), [quark/freshquark.py:16-88](), [quark/config.py:7-9]()

---

