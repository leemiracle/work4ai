<!-- source: DeepWiki mcp.deepwiki.com · repo kevoreilly/CAPEv2 · page 6 File Analysis and Integrations · fetched 2026-11-16 -->

# File Analysis and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/cuckoo/common/cape_utils.py](lib/cuckoo/common/cape_utils.py)
- [lib/cuckoo/common/integrations/file_extra_info.py](lib/cuckoo/common/integrations/file_extra_info.py)
- [lib/cuckoo/common/load_extra_modules.py](lib/cuckoo/common/load_extra_modules.py)
- [lib/downloaders/__init__.py](lib/downloaders/__init__.py)
- [modules/processing/CAPE.py](modules/processing/CAPE.py)
- [web/templates/analysis/generic/_file_info.html](web/templates/analysis/generic/_file_info.html)

</details>



This page provides a high-level overview of how CAPEv2 performs static file analysis on submitted files, dropped artifacts, memory dumps, and payloads, as well as how it integrates with external tools and parsers to extract configurations, metadata, and capabilities.

This is a parent page. Detailed documentation is available on the child pages linked below. For behavioral analysis, see [Behavioral Analysis Processing](#5.3). For unpacking submitted archives prior to task creation, see [Sample Processing and Demultiplexing](#5.1).

---

## Overview

All static file analysis in CAPEv2 is orchestrated through the central function `static_file_info()` [lib/cuckoo/common/integrations/file_extra_info.py:153-163](). This function inspects files based on their type, package, or extension, dispatches them to format-specific parsers, invokes external tool integrations, and executes concurrent generic file extractors.

Title: High-Level Static Analysis Pipeline
```mermaid
flowchart TD
    FileObj["File(file_path)"] --> SFI["static_file_info()\nlib/cuckoo/common/integrations/file_extra_info.py"]
    SFI --> Parsers["PortableExecutable / Office / PDF / LnkShortcut"]
    SFI --> ExtTools["TrID / DIE / ClamAV / vt_lookup"]
    SFI --> GFE["generic_file_extractors()\npebble.ProcessPool"]
    Parsers --> Result["results / DataDictionary"]
    ExtTools --> Result
    GFE --> Result
```
Sources: [lib/cuckoo/common/integrations/file_extra_info.py:153-163]()

---

## 6.1 Static File Analysis

Static file analysis handles parsing structure headers without executing code. CAPEv2 implements a robust `File` class and specialized parsers for various file formats including Portable Executables (PE), Microsoft Office documents, PDFs, LNK shortcuts, Java archives, Windows Script Files (WSF), and MSI installers. The `static_file_info` function [lib/cuckoo/common/integrations/file_extra_info.py:153]() is the entry point for this process, populating a `data_dictionary` with extracted information.

For detailed information on format-specific parsers and the `File` class, see [Static File Analysis](#6.1).

Sources: [lib/cuckoo/common/integrations/file_extra_info.py:31-34](), [lib/cuckoo/common/integrations/file_extra_info.py:153]()

---

## 6.2 Configuration Extraction

When specific YARA rules match a file, CAPEv2 triggers its configuration extraction framework via `static_config_parsers()` [lib/cuckoo/common/cape_utils.py:176-195](). This system coordinates native CAPE extractors (`cape_malware_parsers`), DC3-MWCP integration (`mwcp_decoders`), and Malwareconfigs/RATDecoders (`rat_decoders`) through a fallback chain to extract Command and Control (C2) servers, encryption keys, and malware settings. The `load_cape_parsers`, `load_malwareconfig_parsers`, and `load_mwcp_parsers` functions [lib/cuckoo/common/cape_utils.py:26]() are responsible for loading these parsers.

Title: Configuration Extraction Flow
```mermaid
graph TD
    A[YARA Match] --> B{static_config_parsers\nlib/cuckoo/common/cape_utils.py};
    B --> C{HAVE_CAPE_EXTRACTORS?};
    C -- Yes --> D[cape_malware_parsers];
    C -- No --> E{HAS_MWCP?};
    E -- Yes --> F[mwcp_decoders];
    E -- No --> G{HAS_MALWARECONFIGS?};
    G -- Yes --> H[rat_decoders];
    D --> I[Extract Config];
    F --> I;
    H --> I;
    I --> J[Return cape_config];
```
Sources: [lib/cuckoo/common/cape_utils.py:26](), [lib/cuckoo/common/cape_utils.py:32-34](), [lib/cuckoo/common/cape_utils.py:60-66](), [lib/cuckoo/common/cape_utils.py:92-104](), [lib/cuckoo/common/cape_utils.py:176-195]()

---

## 6.3 Generic File Extractors

Generic file extractors (`file_extra_info_load_modules` [lib/cuckoo/common/load_extra_modules.py:146]()) run concurrently using a `pebble.ProcessPool` [lib/cuckoo/common/integrations/file_extra_info.py:15]() to unpack self-extracting archives, installers, and encoded scripts (such as UPX, Inno Setup, RarSFX, 7zip, VBE, and Batch deobfuscators). The `extractor_ctx` context manager manages temporary directories for extracted files, and `collect_extracted_filenames` gathers the results. Extracted payloads are recursively processed back through the analysis pipeline.

For detailed information on concurrent extraction workflows, see [Generic File Extractors](#6.3).

Sources: [lib/cuckoo/common/integrations/file_extra_info.py:15](), [lib/cuckoo/common/load_extra_modules.py:146]()

---

## 6.4 External Tool Integrations

CAPEv2 integrates with numerous external tools and threat intelligence providers to enrich file metadata and classification. These include TrID, Detect It Easy (DIE), ClamAV, VirusTotal (`vt_lookup` [lib/cuckoo/common/integrations/file_extra_info.py:144]()), FLOSS (`Floss` [lib/cuckoo/common/integrations/file_extra_info.py:81]()), ReversingLabs, MCRIT, and ThreatFox/Malpedia providers, executed either statically or on-demand. The `Downloaders` class [lib/downloaders/__init__.py:15]() also manages downloading samples from various services.

For detailed documentation on external tool providers and configuration options, see [External Tool Integrations](#6.4).

Sources: [lib/cuckoo/common/integrations/file_extra_info.py:81](), [lib/cuckoo/common/integrations/file_extra_info.py:127-146](), [lib/downloaders/__init__.py:15]()

---

## 6.5 YARA Integration

YARA rules are compiled and cached centrally. Rules are organized into categories, enabling fast family detection (`cape_name_from_yara` [modules/processing/CAPE.py:25]()), packer identification, and payload categorization. CAPEv2 also supports modern YARA-X scanning engines alongside standard YARA.

For detailed rule organization, compilation caching, and matching logic, see [YARA Integration](#6.5).

Sources: [modules/processing/CAPE.py:25]()

---

## 6.6 FLARE CAPA Integration

Integration with Mandiant's FLARE CAPA (`flare_capa_details` [lib/cuckoo/common/integrations/file_extra_info.py:77]()) provides automated capability detection, mapping binary behaviors to MITRE ATT&CK and Malware Behavior Catalog (MBC) classifications. This integration is enabled based on `integration_conf.flare_capa.enabled` and `integration_conf.flare_capa.on_demand` settings [lib/cuckoo/common/integrations/file_extra_info.py:76]().

For detailed information on capability backends and framework mapping, see [FLARE CAPA Integration](#6.6).

Sources: [lib/cuckoo/common/integrations/file_extra_info.py:74-78](), [lib/cuckoo/common/integrations/file_extra_info.py:189-192]()

---

