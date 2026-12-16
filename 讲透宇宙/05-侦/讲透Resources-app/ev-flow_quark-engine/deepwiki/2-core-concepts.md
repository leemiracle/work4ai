<!-- source: DeepWiki mcp.deepwiki.com · repo ev-flow/quark-engine · page 2 Core Concepts · fetched 2026-11-16 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debian/changelog](debian/changelog)
- [debian/control](debian/control)
- [debian/source/format](debian/source/format)
- [docs/build/html/addRules.html](docs/build/html/addRules.html)
- [docs/build/html/coding_style.html](docs/build/html/coding_style.html)
- [docs/build/html/contribution.html](docs/build/html/contribution.html)
- [docs/build/html/dev.html](docs/build/html/dev.html)
- [docs/build/html/dev_index.html](docs/build/html/dev_index.html)
- [docs/build/html/genindex.html](docs/build/html/genindex.html)
- [docs/build/html/install.html](docs/build/html/install.html)
- [docs/build/html/search.html](docs/build/html/search.html)
- [docs/source/conf.py](docs/source/conf.py)
- [quark/__init__.py](quark/__init__.py)
- [quark/core/quark.py](quark/core/quark.py)

</details>



This page establishes the vocabulary and foundational design decisions that all of quark-engine's behavior is built on. It is intended as a conceptual reference to read before the user guides or architecture documentation.

For the five-stage theory in detail, see [2.1]. For the rule JSON format and how to write rules, see [2.2]. For how confidence and threat levels are computed, see [2.3].

---

## Design Philosophy

quark-engine is positioned as an **obfuscation-neglect** analysis system. The key observation is that malware can rename classes and methods freely, but it cannot disguise the *sequence of native Android API calls* it must make to accomplish its goal. An APK that exfiltrates location data via SMS must call telephony APIs in a specific order, regardless of how much obfuscation surrounds that code.

Two design decisions follow from this:

1. **Rule-based behavioral detection.** Each suspicious behavior is described declaratively in a JSON rule file specifying which APIs must appear and in what order.
2. **Incremental confidence, not binary detection.** Analysis produces a confidence percentage (0–100%) based on how many behavioral indicators are confirmed, rather than a pass/fail result.

---

## Key Abstractions

The following table maps the central concepts to their concrete code representations.

| Concept | Class / Module | File |
|---|---|---|
| Core analysis engine | `Quark` | `quark/core/quark.py` |
| A single detection rule | `RuleObject` | `quark/core/struct/ruleobject.py` |
| Per-run analysis accumulator | `QuarkAnalysis` | `quark/core/analysis.py` |
| APK/DEX parsing interface | `BaseApkinfo` | `quark/core/interface/baseapkinfo.py` |
| Dalvik bytecode simulator | `PyEval` | `quark/evaluator/pyeval.py` |
| Threat level calculator | `Weight` | `quark/utils/weight.py` |

Sources: [quark/core/quark.py:46-68](), [quark/core/quark.py:580-683]()

---

## The Five-Stage Analysis Model

Detection is modeled as an ordered sequence of five tests, analogous to confirming progressive stages of a crime. Each test that passes increases the confidence that the behavior described by the rule is present in the APK.

The method `Quark.run(rule_obj)` implements all five stages. Results are stored in `rule_obj.check_item`, a five-element boolean list. The confidence percentage is computed as `check_item.count(True) * 20`.

### Stage Summary

| Stage | `check_item` index | What is confirmed | Confidence if last stage reached |
|---|---|---|---|
| 1. Permission Check | `[0]` | APK declares the required permissions | 20% |
| 2. Single Native API | `[1]` | At least one of the two specified APIs is present | 40% |
| 3. Both Native APIs | `[2]` | Both specified APIs are present | 60% |
| 4. Call Sequence | `[3]` | Both APIs are called in the correct order inside a shared parent function | 80% |
| 5. Shared Register | `[4]` | Both APIs operate on the same register (i.e., the same data value) | 100% |

Each stage is an early-exit gate: if a stage fails, `Quark.run()` returns immediately and no further stages are tested.

**Five-Stage Pipeline: Natural Language → Code**

```mermaid
flowchart TD
    R["RuleObject\n(rule JSON → crime, permission, api, score)"] --> run["Quark.run(rule_obj)"]
    APK["APK / DEX file"] --> apkinfo["self.apkinfo\n(BaseApkinfo instance)"]
    apkinfo --> run

    run --> L1["Stage 1: check_item[0]\napkinfo.permissions vs rule_obj.permission"]
    L1 -->|"fail → return"| F1["0% confidence"]
    L1 -->|"pass"| L2["Stage 2: check_item[1]\nfind_api_usage(api[0])\nfind_api_usage(api[1])"]
    L2 -->|"both empty → return"| F2["20% confidence"]
    L2 -->|"at least one found"| L3["Stage 3: check_item[2]\nboth first_api_list AND second_api_list non-empty?"]
    L3 -->|"one missing → return"| F3["40% confidence"]
    L3 -->|"both found"| L4["Stage 4: check_item[3]\nfind_intersection() + check_sequence(mutual_parent)"]
    L4 -->|"no common caller → return"| F4["60% confidence"]
    L4 -->|"sequence confirmed"| L5["Stage 5: check_item[4]\ncheck_parameter() via PyEval bytecode evaluation"]
    L5 -->|"register match"| QA["QuarkAnalysis updated\n100% confidence"]
```

Sources: [quark/core/quark.py:459-578]()

---

## Rules

A rule is a JSON file that describes one specific suspicious behavior. It is loaded and represented as a `RuleObject`, then passed to `Quark.run()`.

### Rule Fields

| Field | Type | Used in Stage | Purpose |
|---|---|---|---|
| `crime` | string | — | Human-readable behavior description |
| `permission` | list of strings | 1 | Android permissions the APK must declare |
| `api` | list of 2 objects | 2–5 | The two native Android APIs to track; each has `class`, `method`, `descriptor` |
| `score` | integer | — | Base severity weight used in threat level calculation |
| `label` | string (optional) | — | Category tag for grouping rules in label reports |

The `api` array always contains exactly two entries. Each entry's `class`, `method`, and `descriptor` fields together form a fully qualified Dalvik method signature.

Example structure (abbreviated):

```
crime       → "Send Location via SMS"
permission  → ["android.permission.SEND_SMS", ...]
api[0]      → class: "Landroid/telephony/TelephonyManager", method: "getCellLocation", descriptor: "()Landroid/telephony/CellLocation;"
api[1]      → class: "Landroid/telephony/SmsManager", method: "sendTextMessage", descriptor: "(Ljava/lang/String;...)V"
score       → 4
```

For the complete format specification and instructions on writing custom rules, see [2.2].

Sources: [quark/core/quark.py:479-486](), [quark/core/quark.py:606-678]()

---

## Confidence and Scoring

Confidence is computed per rule: `check_item.count(True) * 20`. This gives one of six discrete values: 0%, 20%, 40%, 60%, 80%, or 100%.

The overall threat level for an APK is derived from the accumulated scores across all evaluated rules. The `Weight` class in `quark/utils/weight.py` accepts a `score_sum` and a `weight_sum` and maps the ratio to one of three risk categories: **Low Risk**, **Moderate Risk**, or **High Risk**.

Each rule's contribution to `weight_sum` is a function of its base `score` and the number of stages it passed (`get_score(conf)` on `RuleObject`). These values are accumulated in `QuarkAnalysis.score_sum` and `QuarkAnalysis.weight_sum`.

For the exact formula, see [2.3].

Sources: [quark/core/quark.py:586-603](), [quark/core/quark.py:697-723]()

---

## The APK Info Backend

The `Quark` class does not parse APK or DEX files directly. It delegates all file access to an instance of `BaseApkinfo`, a well-defined abstract interface. Multiple backends implement this interface.

**Backend Selection: Natural Language → Code**

```mermaid
flowchart LR
    init["Quark.__init__(apk, core_library)"]
    init -->|"core_library == 'androguard'"| A["AndroguardImp\n(quark/core/apkinfo.py)"]
    init -->|"core_library == 'rizin'"| B["RizinImp\n(quark/core/rzapkinfo.py)"]
    init -->|"core_library == 'radare2'"| C["R2Imp\n(quark/core/r2apkinfo.py)"]
    init -->|"core_library == 'shuriken'"| D["ShurikenImp\n(quark/core/shurikenapkinfo.py)"]
    A --> base["self.apkinfo\n(BaseApkinfo interface)\n\nExposes: permissions, all_methods,\nupperfunc(), lowerfunc(),\nget_method_bytecode(), find_method()"]
    B --> base
    C --> base
    D --> base
```

| Backend | Class | Activated by |
|---|---|---|
| Androguard (default) | `AndroguardImp` | `--core-library androguard` |
| Rizin | `RizinImp` | `--core-library rizin` |
| Radare2 | `R2Imp` | `--core-library radare2` |
| Shuriken-Analyzer | `ShurikenImp` | `--core-library shuriken` |

All five-stage logic in `Quark.run()` interacts only with `self.apkinfo`—the backend is transparent to the detection algorithm.

Sources: [quark/core/quark.py:49-66]()

---

## Dalvik Bytecode Evaluation

Stage 5 requires determining whether the two target APIs receive the same value in their parameters—evidence that data produced by one API is consumed by the other. This cannot be determined from the call graph alone; it requires examining how Dalvik registers are populated.

`PyEval` in `quark/evaluator/pyeval.py` addresses this by simulating Dalvik bytecode execution: it processes instruction sequences (`invoke-*`, `move-result`, `const-*`, `aget`, binary operations, casts) and builds a register usage table tracking the lineage of values. `Quark._evaluate_method()` invokes `PyEval` on the parent function and passes the resulting table to `Quark.check_parameter()`.

Sources: [quark/core/quark.py:204-228](), [quark/core/quark.py:293-371]()

---

## How It All Fits Together

The diagram below shows the relationships between the core classes used throughout every analysis run.

**Class Relationships: `Quark`, `BaseApkinfo`, `RuleObject`, `QuarkAnalysis`**

```mermaid
classDiagram
    class Quark {
        +apkinfo BaseApkinfo
        +quark_analysis QuarkAnalysis
        +run(rule_obj)
        +find_api_usage(class_name, method_name, descriptor)
        +find_intersection(first_set, second_set)
        +find_previous_method(base_method, parent, wrapper)
        +check_sequence(mutual_parent, first_list, second_list)
        +check_parameter(parent_method, first_list, second_list)
        +_evaluate_method(method)
        +get_json_report()
        +show_summary_report(rule_obj)
    }

    class BaseApkinfo {
        <<abstract>>
        +permissions
        +all_methods
        +upperfunc(method)
        +lowerfunc(method)
        +get_method_bytecode(method)
        +find_method(class_name, method_name, descriptor)
        +superclass_relationships
    }

    class RuleObject {
        +crime str
        +permission list
        +api list
        +score int
        +label str
        +check_item list
        +firstApiKeywords
        +secondApiKeywords
        +get_score(conf) float
    }

    class QuarkAnalysis {
        +first_api
        +second_api
        +crime_description str
        +level_2_result list
        +level_3_result list
        +level_4_result list
        +level_5_result list
        +score_sum float
        +weight_sum float
        +json_report list
        +call_graph_analysis_list list
        +clean_result()
    }

    class PyEval {
        +eval dict
        +show_table()
        +get_method_pattern(class_name, method, descriptor)
    }

    class Weight {
        +score_sum float
        +weight_sum float
        +calculate() str
    }

    Quark --> BaseApkinfo : "self.apkinfo"
    Quark --> QuarkAnalysis : "self.quark_analysis"
    Quark ..> RuleObject : "parameter to run()"
    Quark --> PyEval : "instantiated in _evaluate_method()"
    Quark ..> Weight : "used in get_json_report()"
```

Sources: [quark/core/quark.py:46-68](), [quark/core/quark.py:459-604]()

---

