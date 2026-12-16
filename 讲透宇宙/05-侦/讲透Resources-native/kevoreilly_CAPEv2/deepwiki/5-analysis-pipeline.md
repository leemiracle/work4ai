<!-- source: DeepWiki mcp.deepwiki.com · repo kevoreilly/CAPEv2 · page 5 Analysis Pipeline · fetched 2026-11-16 -->

# Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conf/default/processing.conf.default](conf/default/processing.conf.default)
- [cuckoo.py](cuckoo.py)
- [lib/cuckoo/common/logtbl.py](lib/cuckoo/common/logtbl.py)
- [lib/cuckoo/common/network_utils.py](lib/cuckoo/common/network_utils.py)
- [lib/cuckoo/common/suricata_detection.py](lib/cuckoo/common/suricata_detection.py)
- [lib/cuckoo/core/plugins.py](lib/cuckoo/core/plugins.py)
- [lib/cuckoo/core/startup.py](lib/cuckoo/core/startup.py)
- [modules/processing/behavior.py](modules/processing/behavior.py)
- [modules/processing/memory.py](modules/processing/memory.py)
- [tests/test_suricata_naming.py](tests/test_suricata_naming.py)
- [utils/process.py](utils/process.py)
- [web/analysis/templatetags/generic_tags.py](web/analysis/templatetags/generic_tags.py)
- [web/templates/analysis/behavior/_tree.html](web/templates/analysis/behavior/_tree.html)
- [web/templates/analysis/strace/_tree.html](web/templates/analysis/strace/_tree.html)

</details>



The Analysis Pipeline transforms raw artifacts from malware execution (behavioral logs, network captures, memory dumps, and dropped files) into structured intelligence reports. This pipeline executes after guest analysis completes and consists of multiple processing modules that run sequentially to extract, correlate, and enrich data.

This page provides a high-level overview of the pipeline architecture and execution flow. For detailed information on specific processing stages, refer to the child sections below:
- [Sample Processing and Demultiplexing](#5.1) — Document `demux_sample`, archive extraction (`sflock`), file type detection, office decryption, and nested files. [lib/cuckoo/common/integrations/file_extra_info.py:153-199]()
- [CAPE Processing Module](#5.2) — Detail `CAPE.py` processing: payload analysis, YARA scanning, configuration extraction pipeline, caching, and screenshot deduplication. [modules/processing/CAPE.py:86-170]()
- [Behavioral Analysis Processing](#5.3) — Explain behavioral log processing, BSON parsing, process tree reconstruction, and Summary/Enhanced events. [modules/processing/behavior.py:62-150]()
- [Memory Analysis](#5.4) — Document `procmemory.py`, PE extraction from memory, memory region parsing, and Volatility integration. [modules/processing/memory.py:88-147]()
- [Network Traffic Analysis](#5.5) — Detail PCAP processing, protocol dissection, TLS decryption (`httpreplay`), and ETW/Sysmon process-to-network attribution. [lib/cuckoo/common/network_utils.py:18-40]()

Sources: [lib/cuckoo/common/integrations/file_extra_info.py:153-199](), [modules/processing/CAPE.py:86-170](), [modules/processing/behavior.py:62-150](), [modules/processing/memory.py:88-147](), [lib/cuckoo/common/network_utils.py:18-40]()

## Pipeline Overview

The Analysis Pipeline is orchestrated by the `Processing` abstract base class [lib/cuckoo/common/abstracts.py:18-18]() and executed by the reporting and processing plugins framework [lib/cuckoo/core/plugins.py:113-115](). The main entry point for this post-analysis phase is the `process()` function located in the process utility [utils/process.py:101-190]().

### Analysis Execution Context

The processing phase is triggered once an analysis finishes. Execution is managed by `RunProcessing.run()` [utils/process.py:138-138](), which iterates through enabled modules defined in `processing.conf` [lib/cuckoo/core/plugins.py:39-39](). Results are aggregated into a shared dictionary used by subsequent stages.

### Processing Pipeline Execution Flow

Title: "Analysis Processing Flow"
```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        TaskFinished["Analysis_Task_Finished"] --> Orchestrator["Processing_Pipeline_Manager"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        ProcessUtil["utils.process.process()"] --> RunProcessing["lib.cuckoo.core.plugins.RunProcessing"]
        
        subgraph ProcessingModules ["Processing Modules"]
            Behavior["modules.processing.behavior.BehaviorAnalysis"]
            Memory["modules.processing.memory.VolatilityManager"]
            CAPE_Mod["modules.processing.CAPE.CAPE"]
            Network["modules.processing.network.NetworkAnalysis"]
        end
        
        RunProcessing -->|"Execute"| Behavior
        Behavior --> Memory
        Memory --> CAPE_Mod
        CAPE_Mod --> Network
    end

    Orchestrator -->|"Invokes"| ProcessUtil
    ProcessUtil -->|"Calls"| RunProcessing
```
Sources: [utils/process.py:137-158](), [lib/cuckoo/core/plugins.py:138-140](), [modules/processing/behavior.py:62-65](), [conf/default/processing.conf.default:35-41](), [conf/default/processing.conf.default:95-97]()

## Processing Module Architecture

All processing modules inherit from the `Processing` abstract base class [lib/cuckoo/common/abstracts.py:18-18]() and follow a uniform design pattern. They are dynamically loaded and registered during system startup via `load_plugins()` [lib/cuckoo/core/plugins.py:106-121]().

### Processing Class Hierarchy

Title: "Processing Class Hierarchy"
```mermaid
classDiagram
    class Processing {
        <<abstract>>
        +dict task
        +dict results
        +str analysis_path
        +dict run()*
    }
    
    class BehaviorAnalysis {
        +str key = "behavior"
        +dict run()
    }
    
    class VolatilityManager {
        +str key = "memory"
        +dict run()
    }
    
    class CAPE {
        +str key = "CAPE"
        +dict run()
    }

    class NetworkAnalysis {
        +str key = "network"
        +dict run()
    }
    
    Processing <|-- BehaviorAnalysis
    Processing <|-- VolatilityManager
    Processing <|-- CAPE
    Processing <|-- NetworkAnalysis
```
Sources: [lib/cuckoo/core/plugins.py:113-115](), [modules/processing/behavior.py:14-14](), [modules/processing/memory.py:147-166](), [modules/processing/CAPE.py:86-89](), [conf/default/processing.conf.default:35-41](), [conf/default/processing.conf.default:95-97]()

Each processing module accesses task metadata, shared result structures, and component-specific configuration options [utils/process.py:117-128](), [lib/cuckoo/core/plugins.py:39-39]().

Sources: [lib/cuckoo/common/abstracts.py:18-18](), [lib/cuckoo/core/plugins.py:106-121](), [utils/process.py:117-128]()

## Processing Stages Summary

### 5.1 Sample Processing and Demultiplexing
Raw submission packages and incoming files undergo demultiplexing and unpacking before core analysis begins. Functions like `demux_sample` and `sflock` handle archive extraction, file type identification, office document macro decryption, and recursive unpacking of nested payloads [lib/cuckoo/common/integrations/file_extra_info.py:153-199](). For details, see [Sample Processing and Demultiplexing](#5.1).

Sources: [lib/cuckoo/common/integrations/file_extra_info.py:153-199]()

### 5.2 CAPE Processing Module
The `CAPE.py` module orchestrates automated configuration extraction, payload classification via YARA scanning, and extraction caching [modules/processing/CAPE.py:86-170](). It extracts proprietary configuration data from known malware families and deduplicates extracted binaries [lib/cuckoo/common/cape_utils.py:145-205](). For details, see [CAPE Processing Module](#5.2).

Sources: [modules/processing/CAPE.py:86-170](), [lib/cuckoo/common/cape_utils.py:145-205]()

### 5.3 Behavioral Analysis Processing
Behavioral logs captured from the guest monitor are parsed from BSON binary structures (`ParseProcessLog`) [modules/processing/behavior.py:62-70](), processed for anomaly and loop detection, and translated into process trees and summary events [conf/default/processing.conf.default:38-41](). The `ParseProcessLog` class [modules/processing/behavior.py:62-108]() handles reading the BSON log, optionally using memory-mapping (`mmap`) for performance [modules/processing/behavior.py:133-136](). Process tree reconstruction is managed by the `processtree` configuration option [conf/default/processing.conf.default:39-39](), which is rendered directly in the web UI [web/templates/analysis/behavior/_tree.html:10-43](). For details, see [Behavioral Analysis Processing](#5.3).

Sources: [modules/processing/behavior.py:62-70](), [conf/default/processing.conf.default:38-41](), [modules/processing/behavior.py:62-108](), [modules/processing/behavior.py:133-136](), [conf/default/processing.conf.default:39-39](), [web/templates/analysis/behavior/_tree.html:10-43]()

### 5.4 Memory Analysis
Memory dumps captured during execution are parsed via `procmemory.py` and `VolatilityManager` to extract process memory regions, carve embedded PE files, and run Volatility plugins [modules/processing/memory.py:88-147](). The `VolatilityAPI` class [modules/processing/memory.py:88-102]() provides an interface to Volatility3, allowing plugins to be executed against memory dumps [modules/processing/memory.py:137-141](). YARA rules can also be evaluated against memory regions [modules/processing/memory.py:43-48](). For details, see [Memory Analysis](#5.4).

Sources: [modules/processing/memory.py:88-147](), [modules/processing/memory.py:88-102](), [modules/processing/memory.py:137-141](), [modules/processing/memory.py:43-48]()

### 5.5 Network Traffic Analysis
Network packet captures (`PCAP`) are dissected for protocol details, TLS master secrets (`tlslog_to_sslkeylogfile`), and matched against behavioral logs to attribute network streams to specific PIDs using ETW or Sysmon data [lib/cuckoo/common/network_utils.py:18-40](). The `NetworkAnalysis` module processes PCAP files, extracts HTTP/HTTPS requests, DNS queries, and other network telemetry. It integrates with auxiliary engines like `httpreplay` for traffic reconstruction and `Suricata` for intrusion detection. DNS and IP whitelisting are supported to filter out benign traffic [conf/default/processing.conf.default:112-118](). For details, see [Network Traffic Analysis](#5.5).

Sources: [lib/cuckoo/common/network_utils.py:18-40](), [conf/default/processing.conf.default:112-118]()

## Data Management and Persistence

After all processing modules finish, the aggregated `results` dictionary is passed to signature engines via `RunSignatures` and subsequently to reporting modules via `RunReporting` [utils/process.py:144-157](), [lib/cuckoo/core/plugins.py:18-18]().

Title: "Result Persistence Flow"
```mermaid
graph LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        AggregatedData["Aggregated_Results_Data"] --> PersistenceEngine["Persistence_and_Reporting_Engine"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        RunProcessing["lib.cuckoo.core.plugins.RunProcessing"] --> RunSignatures["lib.cuckoo.core.plugins.RunSignatures"]
        RunSignatures --> RunReporting["lib.cuckoo.core.plugins.RunReporting"]
        
        subgraph Reporters ["Reporters"]
            JsonDump["modules.reporting.jsondump.JsonDump"]
            MongoDB["MongoDB Reporter"]
        end
        
        RunReporting --> JsonDump
        RunReporting --> MongoDB
    end

    PersistenceEngine --> RunProcessing
```
Sources: [utils/process.py:137-161](), [lib/cuckoo/core/plugins.py:138-140](), [lib/cuckoo/core/plugins.py:18-18]()

---

