<!-- source: DeepWiki mcp.deepwiki.com · repo ev-flow/quark-engine · page 4 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debian/changelog](debian/changelog)
- [debian/control](debian/control)
- [debian/source/format](debian/source/format)
- [docs/source/conf.py](docs/source/conf.py)
- [quark/__init__.py](quark/__init__.py)
- [quark/core/quark.py](quark/core/quark.py)

</details>



This section covers the internal design of quark-engine for contributors and integrators: how subsystems are organized, how data flows through the analysis pipeline, and how key abstractions fit together. For usage-oriented documentation, see the User Guides ([3](#3)). For the conceptual background behind the five-stage theory, see [2.1](#2.1).

---

## Subsystem Overview

The codebase is divided into six primary subsystems. Each is described in detail in a child page.

| Subsystem | Primary Locations | Role | Detail Page |
|---|---|---|---|
| Analysis Engine | `quark/core/quark.py` | Orchestrates the five-stage analysis pipeline | [4.1](#4.1) |
| APK Info Backend Layer | `quark/core/apkinfo.py`, `quark/core/rzapkinfo.py`, `quark/core/r2apkinfo.py`, `quark/core/shurikenapkinfo.py` | Abstracts APK/DEX parsing across multiple tools | [4.2](#4.2) |
| Bytecode Evaluator | `quark/evaluator/pyeval.py` | Simulates Dalvik register state | [4.3](#4.3) |
| Data Structures | `quark/core/struct/` | Shared domain objects used across all subsystems | [4.4](#4.4) |
| AXML Parser | `quark/core/axmlreader/` | Parses binary Android XML using Rizin or Radare2 | [4.5](#4.5) |
| APK Patcher | `quark/core/apkpatcher.py` | Corrects semi-corrupted APK files before analysis | [4.6](#4.6) |

---

## Component Map

The diagram below maps major code entities to their roles and shows how they communicate.

**Figure 1 — Subsystem and Class Map**

```mermaid
graph TD
    subgraph EntryPoints["Entry Points"]
        cli["quark/cli.py"]
        scriptapi["quark/script/__init__.py\nrunQuarkAnalysis()"]
        fridahook["quark/script/frida/\nrunFridaHook()"]
        agentmod["quark/agent/\nQuarkAgent"]
    end

    subgraph RuleLayer["Rule Layer"]
        ruleobj["RuleObject\nquark/core/struct/ruleobject.py"]
        freshquark["quark/freshquark.py\n~/.quark-engine/quark-rules/"]
    end

    subgraph EngineLayer["Analysis Engine"]
        quarkclass["Quark\nquark/core/quark.py"]
        quarkanalysis["QuarkAnalysis\nquark/core/analysis.py"]
        pyevalclass["PyEval\nquark/evaluator/pyeval.py"]
    end

    subgraph BackendLayer["APK Info Backends"]
        baseapkinfo["BaseApkinfo\nquark/core/interface/baseapkinfo.py"]
        androguardimp["AndroguardImp\napkinfo.py"]
        rizinimp["RizinImp\nrzapkinfo.py"]
        r2imp["R2Imp\nr2apkinfo.py"]
        shurikenimp["ShurikenImp\nshurikenapkinfo.py"]
        axmlreader["AxmlReader\nquark/core/axmlreader/"]
        apkpatcher["ApkPatcher\nquark/core/apkpatcher.py"]
    end

    subgraph UtilLayer["Utilities and Output"]
        weightclass["Weight\nquark/utils/weight.py"]
        callgraph["call_graph()\nquark/utils/graph.py"]
        outputfuncs["output_parent_function_*\nquark/utils/output.py"]
        webreportgen["ReportGenerator\nquark/webreport/generate.py"]
    end

    cli --> quarkclass
    scriptapi --> quarkclass
    fridahook -.->|"dynamic instrumentation"| quarkclass
    agentmod -.->|"natural language interface"| quarkclass

    freshquark --> ruleobj
    ruleobj --> quarkclass

    quarkclass --> baseapkinfo
    quarkclass --> quarkanalysis
    quarkclass --> pyevalclass
    quarkclass --> weightclass
    quarkclass --> callgraph
    quarkclass --> outputfuncs
    cli --> webreportgen

    baseapkinfo --> androguardimp
    baseapkinfo --> rizinimp
    baseapkinfo --> r2imp
    baseapkinfo --> shurikenimp

    rizinimp --> axmlreader
    r2imp --> axmlreader
    baseapkinfo --> apkpatcher
```

Sources: [quark/core/quark.py:1-45](), [quark/core/quark.py:46-68]()

---

## Five-Stage Analysis Pipeline

The `Quark.run(rule_obj)` method ([quark/core/quark.py:459-578]()) is the central analysis routine. It implements five sequential gates, each recording its pass/fail outcome into `rule_obj.check_item[0..4]`. Failure at any gate returns early; confidence is always `check_item.count(True) * 20%`.

**Figure 2 — Quark.run() Pipeline with Method Names**

```mermaid
flowchart TD
    input(["APK File + RuleObject"])
    clean["QuarkAnalysis.clean_result()"]

    s1{"Stage 1\napkinfo.permissions\nsubset of rule_obj.permission?"}
    s2["Stage 2\nfind_api_usage(api_1_class, api_1_method, api_1_descriptor)\nfind_api_usage(api_2_class, api_2_method, api_2_descriptor)"]
    s3{"Stage 3\nfirst_api_list AND\nsecond_api_list non-empty?"}
    s4["Stage 4\nupperfunc() on each API pair\nfind_intersection(first_xref, second_xref)\nfind_previous_method()\ncheck_sequence(mutual_parent)"]
    s5["Stage 5\ncheck_parameter(parent_method,\nfirst_wrapper, second_wrapper)\nvia PyEval.eval dispatch"]

    f0(["return — 0%\ncheck_item[0]=False"])
    f20(["return — 20%\ncheck_item[1]=False"])
    f40(["return — 40%\ncheck_item[2]=False"])
    f60(["return — 60%\ncheck_item[3]=False"])
    done(["80–100%\nresults in QuarkAnalysis"])

    input --> clean --> s1
    s1 -->|"fail"| f0
    s1 -->|"check_item[0]=True"| s2
    s2 -->|"both empty"| f20
    s2 -->|"check_item[1]=True"| s3
    s3 -->|"one missing"| f40
    s3 -->|"check_item[2]=True"| s4
    s4 -->|"no mutual parent"| f60
    s4 -->|"check_item[3]=True"| s5
    s5 --> done
```

Sources: [quark/core/quark.py:459-578]()

The results of each stage are stored in the `QuarkAnalysis` instance (`self.quark_analysis`) as `level_2_result`, `level_3_result`, `level_4_result`, and `level_5_result`. The `call_graph_analysis_list` is populated during stage 5 for subsequent call-graph output.

---

## Backend Selection

The `Quark.__init__` method ([quark/core/quark.py:49-68]()) selects the APK parsing backend at construction time. The selection is controlled by the `core_library` string argument, which maps to the `--core-library` CLI flag.

| `core_library` value | Class instantiated | Module |
|---|---|---|
| `"androguard"` *(default)* | `AndroguardImp` | `quark/core/apkinfo.py` |
| `"rizin"` | `RizinImp` | `quark/core/rzapkinfo.py` |
| `"radare2"` | `R2Imp` | `quark/core/r2apkinfo.py` |
| `"shuriken"` | `ShurikenImp` | `quark/core/shurikenapkinfo.py` |

The selected instance is stored as `self.apkinfo`. All remaining engine code calls only the interface defined by `BaseApkinfo` (`quark/core/interface/baseapkinfo.py`). An unrecognized value raises `ValueError`. See [4.2](#4.2) for the full `BaseApkinfo` interface contract and trade-offs between backends.

---

## Inter-Subsystem Data Flow

The following sequence diagram traces a single `Quark.run(rule_obj)` call across all subsystems, showing which objects are passed and returned.

**Figure 3 — Data Flow Across Subsystems During run()**

```mermaid
sequenceDiagram
    participant Caller as "CLI / Script API"
    participant Q as "Quark (quark/core/quark.py)"
    participant AI as "BaseApkinfo impl"
    participant PE as "PyEval (evaluator/pyeval.py)"
    participant QA as "QuarkAnalysis (analysis.py)"
    participant RO as "RuleObject (ruleobject.py)"

    Caller->>Q: "run(rule_obj: RuleObject)"
    Q->>QA: "clean_result()"
    Q->>AI: "permissions, find_method(), upperfunc(), lowerfunc()"
    AI-->>Q: "MethodObject list, bytecodes"
    Q->>QA: "level_2_result, level_3_result, level_4_result"
    Q->>RO: "check_item[0..3] = True"
    Q->>AI: "get_method_bytecode(parent_method)"
    AI-->>Q: "BytecodeObject sequence"
    Q->>PE: "eval[mnemonic](instruction) for each bytecode"
    PE-->>Q: "show_table() → usageTable"
    Q->>Q: "findMethodCallPairs(usageTable, ...)"
    Q->>QA: "call_graph_analysis_list.append(...)"
    Q->>QA: "level_5_result.append(parent_method)"
    Q->>RO: "check_item[4] = True"
    Q-->>Caller: "(results held in self.quark_analysis)"
```

Sources: [quark/core/quark.py:204-371](), [quark/core/quark.py:459-578]()

---

## Search Depth Limit

The constant `MAX_SEARCH_LAYER = 3` ([quark/core/quark.py:43]()) bounds the call-graph traversal in `find_intersection` ([quark/core/quark.py:102-153]()). When no direct common caller is found between the two API usage sets, `method_recursive_search` expands each set upward through caller chains up to `MAX_SEARCH_LAYER` levels. The same value is forwarded to `get_rule_classification_data()` in `show_rule_classification()` ([quark/core/quark.py:848-857]()).

---

## Module Layout

```
quark/
├── core/
│   ├── quark.py                # Quark — analysis orchestrator
│   ├── analysis.py             # QuarkAnalysis — result accumulator
│   ├── apkinfo.py              # AndroguardImp
│   ├── rzapkinfo.py            # RizinImp
│   ├── r2apkinfo.py            # R2Imp
│   ├── shurikenapkinfo.py      # ShurikenImp
│   ├── apkpatcher.py           # ApkPatcher
│   ├── interface/
│   │   └── baseapkinfo.py      # BaseApkinfo (abstract interface)
│   ├── axmlreader/             # AxmlReader
│   └── struct/
│       ├── ruleobject.py       # RuleObject
│       ├── methodobject.py     # MethodObject
│       ├── registerobject.py   # RegisterObject
│       ├── tableobject.py      # TableObject
│       └── valuenode.py        # ValueNode, MethodCall, Primitive, BytecodeOps
├── evaluator/
│   └── pyeval.py               # PyEval
├── utils/
│   ├── weight.py               # Weight
│   ├── graph.py                # call_graph()
│   └── output.py               # output_parent_function_*, get_rule_classification_data()
├── webreport/
│   └── generate.py             # ReportGenerator
├── script/
│   ├── __init__.py             # runQuarkAnalysis, QuarkResult, Method, Behavior
│   └── frida/                  # runFridaHook, FridaResult
├── cli.py                      # quark CLI entry point
└── freshquark.py               # freshquark CLI entry point
```

Sources: [quark/core/quark.py:1-42]()

---

