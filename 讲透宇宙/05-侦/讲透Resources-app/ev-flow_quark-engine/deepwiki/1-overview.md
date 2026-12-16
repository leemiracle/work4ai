<!-- source: DeepWiki mcp.deepwiki.com · repo ev-flow/quark-engine · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [.github/workflows/smoke_test.yml](.github/workflows/smoke_test.yml)
- [Pipfile](Pipfile)
- [Pipfile.lock](Pipfile.lock)
- [README.md](README.md)
- [debian/changelog](debian/changelog)
- [debian/control](debian/control)
- [debian/source/format](debian/source/format)
- [docs/build/html/_sources/index.rst.txt](docs/build/html/_sources/index.rst.txt)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [quark/__init__.py](quark/__init__.py)
- [quark/logo.py](quark/logo.py)
- [setup.py](setup.py)

</details>



This page introduces quark-engine: what it is, why it exists, and how its major subsystems relate to each other. It is the starting point for understanding the codebase. For installation steps, see [Installation](#1.1). For a hands-on walkthrough, see [Quick Start](#1.2). For deeper architectural detail, see [Architecture](#4).

---

## What Is Quark-Engine?

Quark-Engine is an open-source **Android malware scoring system** written in Python. Given an APK or DEX file and a set of behavioral rules, it determines the probability that the application performs malicious behaviors, and reports a confidence percentage for each detected behavior.

Its core identity is captured in its tagline, printed at startup by `logo()` in [quark/logo.py]():

> *An Obfuscation-Neglect Android Malware Scoring System*

The word "obfuscation-neglect" is the central design commitment: the analysis pipeline works at the Dalvik bytecode level and identifies behavioral patterns based on method call sequences and register sharing, which remain detectable even when symbol names, class names, and string literals have been obfuscated.

The current version is `26.2.1`, defined in [quark/__init__.py:1-1]().

**Sources:** [README.md](), [quark/logo.py](), [debian/control](), [quark/__init__.py]()

---

## The Problem It Solves

Traditional signature-based Android malware detectors fail when an attacker repackages an APK with renamed classes and methods. Quark-Engine addresses this by:

1. Loading Dalvik bytecode through a backend-agnostic abstraction layer.
2. Searching for API call pairs specified by rules, regardless of how the surrounding code is named.
3. Confirming behavioral context by checking call order and shared data (registers).

This approach, described in the `debian/control` package description as ideas "decoded from criminal law," frames malware detection as identifying the sequence of actions that constitute a "crime," not just the identity of the actors.

**Sources:** [debian/control](), [README.md]()

---

## Major Subsystems at a Glance

| Subsystem | Primary Location | Role |
|---|---|---|
| CLI | `quark/cli.py` | User-facing command-line interface |
| Rule updater | `quark/freshquark.py` | Downloads/updates the `quark-rules` repository |
| Core analysis engine | `quark/core/quark.py` | Runs the five-stage analysis pipeline |
| APK info abstraction | `quark/core/interface/baseapkinfo.py` | Backend-agnostic API for querying APK data |
| Bytecode evaluator | `quark/evaluator/pyeval.py` | Simulates Dalvik register state |
| Rule objects | `quark/core/struct/ruleobject.py` | Represents a loaded JSON rule |
| Script API | `quark/script/__init__.py` | Programmatic interface for custom scripts |
| Frida integration | `quark/script/frida/` | Dynamic runtime instrumentation hooks |
| QuarkAgent | `quark/agent/quarkAgent.py` | Optional LLM + Flask interface |
| AXML reader | `quark/core/axmlreader/` | Parses binary Android manifest XML |
| APK patcher | `quark/core/apkpatcher.py` | Repairs semi-corrupted APKs before analysis |
| Weight calculator | `quark/utils/weight.py` | Maps rule scores to risk categories |
| Output utilities | `quark/utils/output.py` | Formats and prints reports |
| Web report generator | `quark/webreport/generate.py` | Produces HTML analysis reports |
| Call graph | `quark/utils/graph.py` | Builds and renders call graphs |

**Sources:** [setup.py](), [README.md](), [quark/__init__.py]()

---

## System Architecture

**Diagram: Entry Points, Core Engine, and Backend Layer**

```mermaid
graph TD
    subgraph "Entry Points"
        CLI["quark/cli.py\nentry_point()"]
        FQ["quark/freshquark.py\nentry_point()"]
        ScriptAPI["quark/script/__init__.py\nrunQuarkAnalysis()"]
        FridaHook["quark/script/frida/\nrunFridaHook()"]
        Agent["quark/agent/quarkAgent.py\nentryPoint()"]
    end

    subgraph "Rule Layer"
        RuleObject["quark/core/struct/ruleobject.py\nRuleObject"]
        QuarkRules["~/.quark-engine/quark-rules/\nJSON rule files"]
        FQ -->|"git clone / git pull"| QuarkRules
        QuarkRules -->|"loaded as"| RuleObject
    end

    subgraph "Core Engine"
        Quark["quark/core/quark.py\nQuark"]
        PyEval["quark/evaluator/pyeval.py\nPyEval"]
        QuarkAnalysis["QuarkAnalysis\nresult accumulator"]
        Quark --> PyEval
        Quark --> QuarkAnalysis
    end

    subgraph "APK Backend Layer"
        BaseApkinfo["quark/core/interface/baseapkinfo.py\nBaseApkinfo"]
        AndroguardImp["quark/core/apkinfo.py\nAndroguardImp"]
        RizinImp["quark/core/rzapkinfo.py\nRizinImp"]
        R2Imp["quark/core/r2apkinfo.py\nR2Imp"]
        ShurikenImp["ShurikenImp"]
        BaseApkinfo --> AndroguardImp
        BaseApkinfo --> RizinImp
        BaseApkinfo --> R2Imp
        BaseApkinfo --> ShurikenImp
    end

    subgraph "Supporting Utilities"
        Weight["quark/utils/weight.py\nWeight"]
        Graph["quark/utils/graph.py\ncall_graph()"]
        Output["quark/utils/output.py"]
        WebReport["quark/webreport/generate.py\nReportGenerator"]
        AxmlReader["quark/core/axmlreader/\nAxmlReader"]
        ApkPatcher["quark/core/apkpatcher.py\nApkPatcher"]
    end

    CLI -->|"creates RuleObject,\ncalls Quark.run()"| Quark
    CLI -->|"generates"| WebReport
    ScriptAPI -->|"runQuarkAnalysis()"| Quark
    FridaHook -.->|"dynamic instrumentation"| Quark
    Agent -.->|"natural language interface"| Quark

    RuleObject --> Quark
    Quark -->|"selects backend"| BaseApkinfo
    Quark --> Weight
    Quark --> Graph
    Quark --> Output

    RizinImp --> AxmlReader
    R2Imp --> AxmlReader
    BaseApkinfo --> ApkPatcher
```

**Sources:** [setup.py](), [quark/logo.py](), [README.md](), [debian/control]()

---

## The Five-Stage Analysis Theory

All analysis in quark-engine is driven by a five-stage pipeline implemented in `Quark.run()` in [quark/core/quark.py](). Each stage builds on the previous one and adds confidence. A rule that passes all five stages receives 100% confidence.

**Diagram: Five-Stage Pipeline**

```mermaid
flowchart TD
    Input(["APK File + RuleObject"])
    S1{"Stage 1\nPermission Check\nDoes APK declare required permissions?"}
    S2["Stage 2\nSingle API Check\nfind_api_usage(api[0])\nfind_api_usage(api[1])"]
    S3{"Stage 3\nBoth APIs Present?\nfirst_api_list AND second_api_list non-empty?"}
    S4["Stage 4\nSequence Check\nfind_intersection()\nfind_previous_method()\ncheck_sequence(mutual_parent)"]
    S5["Stage 5\nShared Register Check\ncheck_parameter(parent_method)\nvia PyEval bytecode simulation"]

    F0(["0% confidence"])
    F20(["20% confidence\ncheck_item[0]=True"])
    F40(["40% confidence\ncheck_item[1]=True"])
    F60(["60% confidence\ncheck_item[2]=True"])
    F80(["80% confidence\ncheck_item[3]=True"])
    F100(["100% confidence\ncheck_item[4]=True"])

    Input --> S1
    S1 -->|"fail"| F0
    S1 -->|"pass"| S2
    S2 -->|"both empty"| F20
    S2 -->|"at least one found"| S3
    S3 -->|"one missing"| F40
    S3 -->|"both found"| S4
    S4 -->|"no common caller"| F60
    S4 -->|"sequence confirmed"| S5
    S5 -->|"no shared register"| F80
    S5 -->|"shared register confirmed"| F100
```

The confidence percentage maps directly to which stages passed. For the full explanation of what each stage means and how the score translates to a risk level, see [The Five-Stage Analysis Theory](#2.1) and [Scoring and Confidence](#2.3).

**Sources:** [README.md](), [debian/control]()

---

## Design Philosophy

| Principle | Description |
|---|---|
| **Obfuscation-neglect** | Detection targets call sequences and register sharing at the bytecode level, not symbol names or string values. |
| **Rule-based** | Every behavior being detected is encoded in a separate JSON file. The engine and rules are fully decoupled. |
| **Backend-agnostic** | The `BaseApkinfo` abstract interface allows swapping between Androguard, Rizin, Radare2, or Shuriken as the underlying APK parser without changing the analysis logic. |
| **Composable output** | The engine produces structured `QuarkAnalysis` result objects that can be consumed by CLI reporters, web report generators, call graph tools, or user scripts. |

**Sources:** [debian/control](), [setup.py]()

---

## Entry Points and Console Scripts

Three console scripts are registered by [setup.py:46-52]():

| Command | Module | Purpose |
|---|---|---|
| `quark` | `quark.cli:entry_point` | Main analysis CLI |
| `freshquark` | `quark.freshquark:entry_point` | Downloads or updates the `quark-rules` rule set |
| `quark-agent` | `quark.agent.quarkAgent:entryPoint` | Optional LLM-powered interface (requires `QuarkAgent` extras) |

The `QuarkAgent` extras install `langchain`, `langchain-openai`, and `flask`, as defined in [setup.py:22-27]().

**Sources:** [setup.py]()

---

## Supported Platforms and Python Version

- **Python:** 3.10 or newer ([setup.py:59]())
- **OS:** Linux, macOS, Windows (tested in CI via GitHub Actions, see [.github/workflows/smoke_test.yml]())
- **Dependencies:** `androguard`, `rzpipe`, `r2pipe`, `graphviz`, `plotly`, `click`, `prettytable`, `tqdm`, `colorama`, `prompt-toolkit`, `pathvalidate`

Optional system-level tools for backend selection:

| Backend | Tool Required |
|---|---|
| `AndroguardImp` | None (Python only) |
| `RizinImp` | `rizin` binary |
| `R2Imp` | `radare2` binary |
| `ShurikenImp` | `shuriken` Python bindings |

**Sources:** [setup.py](), [Pipfile](), [.github/workflows/pytest.yml](), [debian/control]()

---

