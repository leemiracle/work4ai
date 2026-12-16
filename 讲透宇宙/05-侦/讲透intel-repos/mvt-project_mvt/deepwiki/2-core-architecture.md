<!-- source: DeepWiki mcp.deepwiki.com · repo mvt-project/mvt · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mvt/common/alerts.py](src/mvt/common/alerts.py)
- [src/mvt/common/cli_plugins.py](src/mvt/common/cli_plugins.py)
- [src/mvt/common/command.py](src/mvt/common/command.py)
- [src/mvt/common/indicators.py](src/mvt/common/indicators.py)
- [src/mvt/common/module.py](src/mvt/common/module.py)
- [src/mvt/common/utils.py](src/mvt/common/utils.py)
- [tests/artifacts/generate_stix.py](tests/artifacts/generate_stix.py)
- [tests/common/test_cli_plugins.py](tests/common/test_cli_plugins.py)
- [tests/common/test_command.py](tests/common/test_command.py)
- [tests/common/test_indicators.py](tests/common/test_indicators.py)
- [tests/test_cli_startup.py](tests/test_cli_startup.py)
- [tests/utils.py](tests/utils.py)

</details>



This page documents the foundational architectural patterns that enable Mobile Verification Toolkit (MVT) to orchestrate forensic data acquisition, threat intelligence matching, and structured alerting across iOS and Android platforms. MVT follows a modular, three-layer design: the **Command Execution Framework** orchestrates workflows, the **Indicators of Compromise System** handles threat intelligence matching, and the **Module Architecture** extracts platform-specific forensic artifacts.

For detailed information about specific subsystems, see:
- [Indicators of Compromise System](#2.1) for STIX2 parsing, indicator collections, URL unshortening, and matching algorithms.
- [Command Execution Framework](#2.2) for command lifecycle methods, topological sorting, and platform workflows.
- [Module Architecture](#2.3) for plugin loading, `MVTModule` interfaces, and execution lifecycles.
- [Alerts, Results and Output Files](#2.4) for `AlertStore`, severity levels, and generated artifacts (`timeline.csv`, `alerts.json`, results JSON).

## Architectural Overview

The core architecture coordinates commands, indicators, modules, and alert stores through well-defined Python interfaces. 

Title: "Command Execution and Module Integration Architecture"
```mermaid
graph TB
    subgraph "Command Execution Layer"
        Command["Command<br/>(src/mvt/common/command.py)"]
        AlertStore["AlertStore<br/>(src/mvt/common/alerts.py)"]
    end
    
    subgraph "Intelligence Layer"
        Indicators["Indicators<br/>(src/mvt/common/indicators.py)"]
    end
    
    subgraph "Module Layer"
        MVTModule["MVTModule<br/>(src/mvt/common/module.py)"]
    end
    
    Command -->|"self.iocs"| Indicators
    Command -->|"self.alertstore"| AlertStore
    Command -->|"self.modules"| MVTModule
    MVTModule -->|"self.indicators"| Indicators
    MVTModule -->|"self.alertstore"| AlertStore
```
**Sources:** [src/mvt/common/command.py:39-92](), [src/mvt/common/indicators.py:45-55](), [src/mvt/common/module.py:42-88](), [src/mvt/common/alerts.py:35-39]()

---

## 2.1 Indicators of Compromise System

The indicators subsystem parses STIX2-formatted threat intelligence bundles and matches extracted forensic artifacts against known indicators of compromise (IOCs). The core logic resides in the `Indicators` class [src/mvt/common/indicators.py:45-48](), which loads indicator files from disk or environment settings, categorizes them into typed collections (such as domains, file hashes, app IDs, and URLs), and provides high-performance matching via Aho-Corasick automata and parallelized URL unshortening [src/mvt/common/indicators.py:56-113]().

For details, see [Indicators of Compromise System](#2.1).

**Sources:** [src/mvt/common/indicators.py:45-113]()

---

## 2.2 Command Execution Framework

Commands serve as the primary orchestration layer for MVT analysis workflows. Implemented via the `Command` base class [src/mvt/common/command.py:39-40](), they manage output storage, logging initialization, shared timeline aggregation, and module iteration. Specialized subclasses adapt this template method pattern to specific acquisition sources, such as iTunes backups, filesystem dumps, Android bugreports, and Quick Forensics packages.

For details, see [Command Execution Framework](#2.2).

**Sources:** [src/mvt/common/command.py:39-194]()

---

## 2.3 Module Architecture

MVT relies on a plugin-based module system where individual forensic parsers inherit from the `MVTModule` base class [src/mvt/common/module.py:42-43](). Each module defines its slug, metadata, and dependencies [src/mvt/common/module.py:45-48](). The execution runner manages module lifecycles, resolves dependency trees topologically, executes data extraction and indicator checks, and serializes results to structured JSON files and CSV timelines [src/mvt/common/module.py:89-176]().

For details, see [Module Architecture](#2.3).

**Sources:** [src/mvt/common/module.py:42-176]()

---

## 2.4 Alerts, Results and Output Files

Detection and logging are centralized through the `AlertStore` class [src/mvt/common/alerts.py:35-36]() and `AlertLevel` severity enumeration [src/mvt/common/alerts.py:17-23](). Modules record forensic findings and security alerts, which are subsequently serialized into standardized output artifacts including module results JSON, detected IOC JSON files, unified timeline CSVs, alert logs, and execution metadata [src/mvt/common/command.py:134-193]().

For details, see [Alerts, Results and Output Files](#2.4).

Title: "Threat Intelligence and Alerting Architecture"
```mermaid
graph LR
    subgraph "Artifact Extraction"
        MVTModule["MVTModule"]
        Indicators["Indicators"]
    end
    
    subgraph "Alerting and Results"
        AlertStore["AlertStore<br/>(src/mvt/common/alerts.py)"]
        AlertLevel["AlertLevel<br/>(INFORMATIONAL to CRITICAL)"]
    end
    
    subgraph "Output Artifacts"
        results_json["module.json"]
        detected_json["module_detected.json"]
        alerts_json["alerts.json"]
        timeline_csv["timeline.csv"]
    end
    
    MVTModule -->|checks against| Indicators
    MVTModule -->|records findings| AlertStore
    AlertStore -->|uses severity| AlertLevel
    MVTModule -->|serializes| results_json
    MVTModule -->|serializes| detected_json
    AlertStore -->|exports| alerts_json
    MVTModule -->|builds| timeline_csv
```
**Sources:** [src/mvt/common/alerts.py:17-39](), [src/mvt/common/module.py:137-176](), [src/mvt/common/command.py:134-178]()

---

