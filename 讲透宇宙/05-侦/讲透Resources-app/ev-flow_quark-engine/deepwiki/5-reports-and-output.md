<!-- source: DeepWiki mcp.deepwiki.com · repo ev-flow/quark-engine · page 5 Reports and Output · fetched 2026-11-16 -->

# Reports and Output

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



This section documents all output formats that quark-engine can produce from an APK analysis run. It covers the types of reports available, the internal methods and data structures that produce them, and how they are triggered. For details on specific output modes, see the child pages:

- For text-based report formats (summary, detail, JSON, label), see [Report Types](#5.1).
- For the HTML web report, see [Web Report Generation](#5.2).
- For call graph and rule classification output, see [Call Graphs and Classification Output](#5.3).

---

## Output Overview

Every output type is derived from two sources:

1. **`QuarkAnalysis`** — an accumulator object attached to the `Quark` instance that collects per-rule analysis results across the five analysis stages.
2. **`RuleObject`** — the rule being evaluated, which records which of the five `check_item` stages passed.

After `Quark.run(rule_obj)` completes, one or more reporting methods on the `Quark` class are called to produce output. The following diagram maps each output type to the method that produces it.

**Diagram: Output types and their producing methods**

```mermaid
flowchart LR
    subgraph "QuarkAnalysis State"
        QA["QuarkAnalysis\n(result accumulator)"]
    end

    subgraph "Quark Reporting Methods"
        SM["show_summary_report()"]
        DM["show_detail_report()"]
        JM["generate_json_report()\n+ get_json_report()"]
        LM["show_label_report()"]
        CG["show_call_graph()"]
        RC["show_rule_classification()"]
    end

    subgraph "Output Targets"
        T1["Terminal table\n(summary_report_table)"]
        T2["Terminal stdout\n(stage-by-stage detail)"]
        T3["JSON dict / file\n(json_report list)"]
        T4["Terminal table\n(label_report_table)"]
        T5["Graphviz / Plotly\ncall graph image"]
        T6["Table + JSON + Graph\n(parent function classification)"]
        T7["HTML web report\n(ReportGenerator)"]
    end

    QA --> SM --> T1
    QA --> DM --> T2
    QA --> JM --> T3
    QA --> LM --> T4
    QA --> CG --> T5
    QA --> RC --> T6
    T3 --> T7
```

Sources: [quark/core/quark.py:580-857]()

---

## Report Method Reference

The following table lists every reporting method on the `Quark` class, the CLI flag that invokes it, and the output it produces.

| Method | CLI flag | Output |
|---|---|---|
| `show_summary_report(rule_obj, threshold)` | `-s` | Colored `prettytable` row per rule |
| `show_detail_report(rule_obj)` | `-d` | Per-stage stdout text |
| `generate_json_report(rule_obj)` | (internal step for `-o`, `-w`) | Appends to `quark_analysis.json_report` |
| `get_json_report()` | `-o` | Top-level JSON dict (md5, threat level, crimes) |
| `show_label_report(rule_path, all_labels, table_version)` | `-l` | Label-grouped `prettytable` |
| `show_call_graph(output_format)` | `-g` | Graphviz or Plotly call graph image |
| `show_rule_classification()` | `-c` | Table + JSON + graph for parent function categorization |
| `ReportGenerator` (in `quark/webreport/generate.py`) | `-w` | HTML report from JSON data |

Sources: [quark/core/quark.py:580-857]()

---

## Data Flow Through the Reporting Pipeline

The diagram below maps code entities to the data each reporting method reads from `QuarkAnalysis`.

**Diagram: QuarkAnalysis fields consumed by each reporter**

```mermaid
flowchart TD
    subgraph "QuarkAnalysis fields"
        F1["json_report\n(list of crime dicts)"]
        F2["summary_report_table\n(PrettyTable)"]
        F3["label_report_table\n(PrettyTable)"]
        F4["level_2_result\n(found API MethodObjects)"]
        F5["level_3_result\n(caller sets per API)"]
        F6["level_4_result\n(sequence parent methods)"]
        F7["level_5_result\n(register-sharing parents)"]
        F8["parent_wrapper_mapping\n(method → smali snippet)"]
        F9["call_graph_analysis_list\n(dicts for graph building)"]
        F10["score_sum / weight_sum"]
    end

    subgraph "Reporters"
        R1["generate_json_report()"]
        R2["get_json_report()"]
        R3["show_summary_report()"]
        R4["show_detail_report()"]
        R5["show_label_report()"]
        R6["show_call_graph()"]
        R7["show_rule_classification()"]
    end

    F4 --> R1
    F5 --> R1
    F6 --> R1
    F7 --> R1
    F8 --> R1
    F1 --> R2
    F10 --> R2
    F10 --> R3
    F4 --> R4
    F5 --> R4
    F6 --> R4
    F7 --> R4
    F9 --> R6
    F9 --> R7
    F2 --> R3
    F3 --> R5
```

Sources: [quark/core/quark.py:580-857]()

---

## Confidence and Threat Level in Output

Every report format expresses the confidence for a given rule as:

```
confidence = check_item.count(True) * 20  (as a percentage string)
```

Each `True` entry in `rule_obj.check_item` represents one of the five analysis stages that passed [quark/core/quark.py:613-615](). The maximum is 100%.

The overall **threat level** (`Low Risk`, `Moderate Risk`, `High Risk`) is computed by the `Weight` class in `quark/utils/weight.py` using the accumulated `score_sum` and `weight_sum` across all rules. This is reported in the JSON output under the `threat_level` key [quark/core/quark.py:580-604]().

For a full explanation of how scores map to risk categories, see [Scoring and Confidence](#2.3).

---

## JSON Report Structure

`get_json_report()` returns a single dictionary with the following top-level fields:

| Field | Source |
|---|---|
| `md5` | `apkinfo.md5` |
| `apk_filename` | `apkinfo.filename` |
| `size_bytes` | `apkinfo.filesize` |
| `threat_level` | Computed by `Weight.calculate()` |
| `total_score` | `quark_analysis.score_sum` (rounded) |
| `crimes` | `quark_analysis.json_report` (list of per-rule dicts) |

Each entry in `crimes` is built by `generate_json_report()` and contains:

| Field | Content |
|---|---|
| `rule` | Rule filename |
| `crime` | Human-readable crime description |
| `label` | Label tags from the rule |
| `score` | Rule base score |
| `weight` | Weighted score for this confidence level |
| `confidence` | e.g. `"80%"` |
| `permissions` | Permissions checked at stage 1 (empty if failed) |
| `native_api` | APIs found at stage 2 |
| `combination` | API pair from stage 3 |
| `sequence` | Parent methods from stage 4, mapped to their smali snippet |
| `register` | Parent methods from stage 5 |

Sources: [quark/core/quark.py:606-683]()

---

## Label Report

`show_label_report()` provides an aggregated view across all rules that share the same `label` value. It has two display modes controlled by the `table_version` parameter:

| Mode (`table_version`) | Columns displayed |
|---|---|
| `"max"` | Label, Description, Number of rules, MAX Confidence % |
| `"detail"` | Label, Description, Number of rules, MAX Confidence %, AVG Confidence, Std Deviation, # Rules ≥ 80% |

Descriptions for labels are optionally loaded from a `label_desc.csv` file placed in the same directory as the rule files [quark/core/quark.py:724-792](). The CSV format is `label,description`.

Sources: [quark/core/quark.py:724-792]()

---

## Summary of Output Subsystems

| Subsystem | Key file(s) | Page |
|---|---|---|
| Summary, detail, JSON, label reports | `quark/core/quark.py` | [Report Types](#5.1) |
| HTML web report | `quark/webreport/generate.py` | [Web Report Generation](#5.2) |
| Call graph + rule classification | `quark/utils/graph.py`, `quark/utils/output.py` | [Call Graphs and Classification Output](#5.3) |
| Risk level calculation | `quark/utils/weight.py` | [Scoring and Confidence](#2.3) |
| CLI flags that trigger output | `quark/cli.py` | [Command-Line Interface](#3.1) |

---

