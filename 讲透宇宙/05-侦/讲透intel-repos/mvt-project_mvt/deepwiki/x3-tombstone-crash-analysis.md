<!-- source: DeepWiki mcp.deepwiki.com · repo mvt-project/mvt · extra page Tombstone Crash Analysis · fetched 2026-11-19 -->

# Tombstone Crash Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Makefile](Makefile)
- [src/mvt/android/artifacts/tombstone_crashes.py](src/mvt/android/artifacts/tombstone_crashes.py)
- [src/mvt/android/modules/bugreport/tombstones.py](src/mvt/android/modules/bugreport/tombstones.py)
- [src/mvt/android/parsers/proto/__init__.py](src/mvt/android/parsers/proto/__init__.py)
- [src/mvt/android/parsers/proto/tombstone.proto](src/mvt/android/parsers/proto/tombstone.proto)
- [src/mvt/android/parsers/proto/tombstone.py](src/mvt/android/parsers/proto/tombstone.py)
- [src/mvt/common/version.py](src/mvt/common/version.py)
- [tests/android/test_artifact_tombstone_caused_by.py](tests/android/test_artifact_tombstone_caused_by.py)
- [tests/android/test_artifact_tombstones.py](tests/android/test_artifact_tombstones.py)
- [tests/artifacts/android_data/bugreport/FS/data/tombstones/tombstone_00](tests/artifacts/android_data/bugreport/FS/data/tombstones/tombstone_00)
- [tests/artifacts/android_data/bugreport/FS/data/tombstones/tombstone_01](tests/artifacts/android_data/bugreport/FS/data/tombstones/tombstone_01)
- [tests/artifacts/android_data/tombstone_process.pb](tests/artifacts/android_data/tombstone_process.pb)
- [tests/artifacts/android_data/tombstone_process.txt](tests/artifacts/android_data/tombstone_process.txt)

</details>



## Purpose and Scope
This document details the architecture and implementation of Android tombstone crash parsing within the Mobile Verification Toolkit (MVT). Android tombstones capture vital diagnostic information when a process crashes, including system signals, register states, backtraces, and abort messages. MVT parses both legacy plaintext tombstones and modern Protocol Buffer (`.pb`) tombstones extracted from Android bugreport archives or filesystem dumps. This page covers artifact parsing models, protocol buffer bindings, text reconciliation logic, robust caused-by handling, and automated indicator matching that generates security alerts.

Sources: `src/mvt/android/artifacts/tombstone_crashes.py:1-82`, `src/mvt/android/modules/bugreport/tombstones.py:1-121`

---

## 1. Tombstone Artifact & Parser Architecture

The core parsing logic resides in `TombstoneCrashArtifact`, which inherits from `AndroidArtifact` (`[src/mvt/android/artifacts/tombstone_crashes.py:76-82]()`). To ensure data consistency across text and protobuf formats, records are validated and structured using the `TombstoneCrashResult` Pydantic model (`[src/mvt/android/artifacts/tombstone_crashes.py:48-75]()`).

```mermaid
graph TD
    A["RawTombstoneFile"] --> B["TombstoneCrashArtifact"]
    B --> C{"Format Type"}
    C -->|Text Log| D["parse_text_record()"]
    C -->|Protobuf File| E["parse_protobuf_record()"]
    D --> F["TombstoneCrashResult"]
    E --> F
    F --> G["ModuleAtomicResult"]
    
    sub5["Sources: src/mvt/android/artifacts/tombstone_crashes.py:48-186"]
    style sub5 fill:none,stroke:none
```
*Figure 1: Tombstone parsing data flow.*

Sources: `src/mvt/android/artifacts/tombstone_crashes.py:48-186`

---

## 2. Text vs. Protobuf Parsing & Source Reconciliation

Android bugreports frequently contain dual representations of the same crash event: a legacy plaintext tombstone (`tombstone_XX`) and a structured protobuf tombstone (`tombstone_XX.pb`). The `Tombstones` bugreport module coordinates the extraction, parsing, and merging of both formats (`[src/mvt/android/modules/bugreport/tombstones.py:14-120]()`).

### Reconciliation Workflow
1. **Grouping**: Files matching `*/tombstone_*` are grouped by their base crash identifier (`[src/mvt/android/modules/bugreport/tombstones.py:46-52]()`).
2. **Independent Parsing**: Each available source format is parsed independently into dictionary records (`[src/mvt/android/modules/bugreport/tombstones.py:53-85]()`).
3. **Canonical Merging**: Protobuf records are preferred as the base canonical structure, while missing fields are backfilled from the text record (`[src/mvt/android/modules/bugreport/tombstones.py:89-96]()`).
4. **Difference Tracking**: Discrepancies between text and protobuf fields are captured under a `"differences"` dictionary in the final result (`[src/mvt/android/modules/bugreport/tombstones.py:97-115]()`).

Sources: `src/mvt/android/modules/bugreport/tombstones.py:14-121`

---

## 3. Protocol Buffer Bindings & `tombstone.proto`

Modern Android builds serialize tombstones into Protocol Buffer messages defined in `tombstone.proto`. MVT generates Python dataclass bindings using `python-betterproto2` (`[src/mvt/android/parsers/proto/tombstone.py:1-87]()`). 

The compilation step is integrated into the development workflow via the project's build automation (`[Makefile:24-28]()`):
```bash
PROTO_FILES=$(find src/mvt/android/parsers/proto/ -iname "*.proto"); \
uv run protoc -Isrc/mvt/android/parsers/proto/ --python_betterproto2_out=src/mvt/android/parsers/proto/ $PROTO_FILES
```

Key generated structures include:
- `Tombstone`: Root message containing build fingerprint, architecture, PID/TID/UID, thread maps, and memory mappings (`[src/mvt/android/parsers/proto/tombstone.py:57-86]()`).
- `Signal`: Signal metadata including code names and fault addresses (`[src/mvt/android/parsers/proto/tombstone.py:89-102]()`).
- `Cause`: Human-readable explanations and structured memory errors (`[src/mvt/android/parsers/proto/tombstone.py:122-126]()`).

Sources: `src/mvt/android/parsers/proto/tombstone.py:1-102`, `Makefile:24-28`

---

## 4. Caused-By Detection & Robust Line Mapping

Plaintext tombstones often include verbose stack traces and abort messages containing substrings like `Caused by: …` (`[tests/android/test_artifact_tombstone_caused_by.py:5-37]()`). 

To prevent lines matching `Caused by:` inside abort messages from triggering false positive key comparisons or causing parsing exceptions that drop entire tombstone records, MVT employs strict prefix mapping via `TOMBSTONE_TEXT_KEY_MAPPINGS` (`[src/mvt/android/artifacts/tombstone_crashes.py:22-38]()`). This ensures real `Cause:` keys are correctly parsed while inner stack traces are safely preserved (`[tests/android/test_artifact_tombstone_caused_by.py:38-54]()`).

Sources: `src/mvt/android/artifacts/tombstone_crashes.py:22-38`, `tests/android/test_artifact_tombstone_caused_by.py:1-55`

---

## 5. Indicator Matching and Crash-Derived Alerts

Once records are parsed, `TombstoneCrashArtifact.check_indicators()` evaluates each crash against loaded STIX2 indicators (`[src/mvt/android/artifacts/tombstone_crashes.py:94-129]()`).

```mermaid
graph TD
    A["TombstoneCrashResult"] --> B["check_indicators()"]
    B --> C{"Check Process Name in IOCs?"}
    C -->|Match Found| D["alertstore.critical()"]
    C -->|No Match| E{"Check Command Line Arguments?"}
    E -->|Match Found| D
    E -->|No Match| F{"Check Suspicious UID?"}
    F -->|UID in 0, 1000, 2000| G["alertstore.medium()"]
    F -->|Standard UID| H["No Alert Generated"]

    sub6["Sources: src/mvt/android/artifacts/tombstone_crashes.py:94-129"]
    style sub6 fill:none,stroke:none
```
*Figure 2: Indicator matching and alert evaluation flow.*

### Alert Severity Rules
- **Critical Alerts**: Triggered when a crashing process name or the base binary path extracted from `command_line` matches a known indicator of compromise (`[src/mvt/android/artifacts/tombstone_crashes.py:98-114]()`).
- **Medium Alerts**: Triggered when a process crashes under highly privileged system UIDs (`0` for root, `1000` for system, or `2000` for shell), signaling potentially suspicious behavior (`[src/mvt/android/artifacts/tombstone_crashes.py:115-128]()`).

Sources: `src/mvt/android/artifacts/tombstone_crashes.py:94-129`

---

## Component Architecture Mapping

The following diagram bridges natural language concepts to concrete code entities within the MVT codebase for tombstone analysis:

```mermaid
graph TB
    subgraph NaturalLanguageSpace
        A["Text Tombstone Parser"]
        B["Protobuf Tombstone Parser"]
        C["Bugreport Integration Module"]
        D["Indicator Matching Engine"]
    end

    subgraph CodeEntitySpace
        E["TombstoneCrashArtifact.parse_text_record()"]
        F["TombstoneCrashArtifact.parse_protobuf_record()"]
        G["Tombstones (BugReportModule)"]
        H["TombstoneCrashArtifact.check_indicators()"]
    end

    A --> E
    B --> F
    C --> G
    D --> H

    sub7["Sources: src/mvt/android/artifacts/tombstone_crashes.py:76-186, src/mvt/android/modules/bugreport/tombstones.py:14-121"]
    style sub7 fill:none,stroke:none
```
*Figure 3: Natural language to code entity mapping.*

Sources: `src/mvt/android/artifacts/tombstone_crashes.py:76-186`, `src/mvt/android/modules/bugreport/tombstones.py:14-121`

---

