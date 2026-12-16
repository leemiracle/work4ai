<!-- source: DeepWiki mcp.deepwiki.com · repo mvt-project/mvt · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/android/backup.md](docs/android/backup.md)
- [docs/ios/records.md](docs/ios/records.md)
- [src/mvt/android/artifacts/dumpsys_battery_history.py](src/mvt/android/artifacts/dumpsys_battery_history.py)
- [src/mvt/android/artifacts/dumpsys_dbinfo.py](src/mvt/android/artifacts/dumpsys_dbinfo.py)
- [src/mvt/android/artifacts/file_timestamps.py](src/mvt/android/artifacts/file_timestamps.py)
- [src/mvt/android/artifacts/getprop.py](src/mvt/android/artifacts/getprop.py)
- [src/mvt/android/modules/androidqf/base.py](src/mvt/android/modules/androidqf/base.py)
- [src/mvt/android/modules/bugreport/base.py](src/mvt/android/modules/bugreport/base.py)
- [src/mvt/android/modules/bugreport/dumpsys_getprop.py](src/mvt/android/modules/bugreport/dumpsys_getprop.py)
- [src/mvt/android/modules/bugreport/fs_timestamps.py](src/mvt/android/modules/bugreport/fs_timestamps.py)
- [src/mvt/android/parsers/backup.py](src/mvt/android/parsers/backup.py)
- [src/mvt/common/alerts.py](src/mvt/common/alerts.py)
- [src/mvt/common/command.py](src/mvt/common/command.py)
- [src/mvt/common/indicators.py](src/mvt/common/indicators.py)
- [src/mvt/common/module.py](src/mvt/common/module.py)
- [src/mvt/common/module_types.py](src/mvt/common/module_types.py)
- [src/mvt/ios/modules/base.py](src/mvt/ios/modules/base.py)
- [src/mvt/ios/modules/fs/analytics.py](src/mvt/ios/modules/fs/analytics.py)
- [src/mvt/ios/modules/net_base.py](src/mvt/ios/modules/net_base.py)
- [tests/android/test_artifact_dumpsys_battery_history.py](tests/android/test_artifact_dumpsys_battery_history.py)
- [tests/android/test_artifact_dumpsys_dbinfo.py](tests/android/test_artifact_dumpsys_dbinfo.py)
- [tests/android/test_artifact_getprop.py](tests/android/test_artifact_getprop.py)
- [tests/artifacts/generate_stix.py](tests/artifacts/generate_stix.py)
- [tests/common/test_command.py](tests/common/test_command.py)
- [tests/common/test_indicators.py](tests/common/test_indicators.py)
- [tests/test_check_android_bugreport.py](tests/test_check_android_bugreport.py)
- [tests/utils.py](tests/utils.py)

</details>



## Purpose and Scope
This page defines codebase-specific terms, architectural jargon, core classes, data structures, and external forensic concepts used across the Mobile Verification Toolkit (MVT) codebase. Each entry includes technical context and code citations to help developers map natural language concepts to concrete code entities in `mvt`, `mvt-ios`, and `mvt-android`.

---

## Core Architectural & Framework Concepts

### MVT (Mobile Verification Toolkit)
The overarching forensic framework and command-line toolset designed to parse artifacts from mobile devices to detect signs of compromise. It splits execution into platform-specific entry points (`mvt-ios`, `mvt-android`) managed via Click command groups [src/mvt/common/command.py:39-92]().

### IOC (Indicator of Compromise)
A forensic artifact (such as a malicious domain, file hash, or URL) indicating potential unauthorized access or malware presence. IOCs are ingested into MVT via STIX2 threat intelligence bundles [src/mvt/common/indicators.py:45-48]().

### STIX2
Structured Threat Information Expression version 2. MVT parses `.stix2` JSON bundles to extract pattern-based indicators [src/mvt/common/indicators.py:56-63](). MVT supports standard STIX pattern selectors (e.g., `domain-name:value`, `file:hashes.'SHA-256'`) [src/mvt/common/indicators.py:122-191]() and custom extensions like `android-property:name` [tests/artifacts/generate_stix.py:73-78]().

### Indicators
The core class responsible for loading, parsing, and caching STIX2 indicator files, and executing artifact matching logic [src/mvt/common/indicators.py:45-55](). It organizes indicators into collections containing domain lists, hashes, emails, file paths, and URLs [src/mvt/common/indicators.py:85-113]().

### IndicatorMatch
A dataclass pairing a matched `Indicator` instance with a descriptive alert message when an artifact successfully triggers an IOC check [src/mvt/common/indicators.py:40-44]().

### AlertStore / AlertLevel
`AlertStore` manages collections of detected security alerts across modules, converting them to JSON formats [src/mvt/common/command.py:91](), while `AlertLevel` defines severity classifications (e.g., info, warning, high) for recorded alerts [src/mvt/common/command.py:19]().

### MVTModule
The base class for all forensic extraction and analysis modules [src/mvt/common/module.py:42-43](). Defines standard lifecycle hooks including `run()`, `check_indicators()`, and result serialization [src/mvt/common/module.py:117-178]().

### slug
A canonical string identifier for an MVT module, automatically generated in snake_case from the module class name (e.g., `Applications` becomes `applications`) or overridden via `slug` [src/mvt/common/module.py:110-116](). Slugs dictate the filenames of output JSON reports (`<slug>.json`) [src/mvt/common/module.py:141-155]().

### Command
The base execution orchestrator class handling directory creation, logging setup (`command.log`), indicator loading, module dependency sorting, and artifact stores (`timeline.csv`, `alerts.json`, `urls.json`, `info.json`) [src/mvt/common/command.py:39-194]().

### module replacement
An extension mechanism where a custom or subclass module declares a `replaces` attribute pointing to another module class [src/mvt/common/module.py:53](). When both are available during a command execution, the target module is dropped and replaced by the overriding module, preserving dependency chains [tests/common/test_command.py:76-78]().

### plugin group
Python setuptools entry point groups used for dynamic discovery and extension loading, such as `mvt.modules` for forensic modules [src/mvt/common/module_loader.py]() and `cli_plugins` for command line expansions.

### unshortening
The process of recursively resolving shortened URLs (using HTTP HEAD/GET requests) to uncover their ultimate redirection targets during indicator matching [src/mvt/common/indicators.py]() [src/mvt/common/url.py]().

### appdir
Platform-specific user data directory management handled via the `appdirs` library to store downloaded default indicators and update states [src/mvt/common/indicators.py:16-23]().

### timeline
A chronological stream of forensic events collected across modules, serialized into `timeline.csv` for analysis [src/mvt/common/command.py:85]().

### mactime conversion
Utility functions converting raw filesystem timestamps (Modified, Accessed, Changed, Created) into standardized ISO format timelines.

```mermaid
title "Core Architecture to Code Mapping"
graph TD
    A["CLI Entry Point"] --> B["Command class\nsrc/mvt/common/command.py:39"]
    B --> C["Indicators class\nsrc/mvt/common/indicators.py:45"]
    B --> D["AlertStore class\nsrc/mvt/common/alerts.py"]
    B --> E["MVTModule base class\nsrc/mvt/common/module.py:42"]
    E -->|Subclass| F["IOSExtraction\nsrc/mvt/ios/modules/base.py:38"]
    E -->|Subclass| G["BugReportModule\nsrc/mvt/android/modules/bugreport/base.py:17"]
    C -->|Produces| H["IndicatorMatch dataclass\nsrc/mvt/common/indicators.py:40"]
```
*Sources: [src/mvt/common/command.py:39-92](), [src/mvt/common/indicators.py:40-55](), [src/mvt/common/module.py:42-43](), [src/mvt/ios/modules/base.py:38-41](), [src/mvt/android/modules/bugreport/base.py:17-19]()*

---

## iOS-Specific Terms

### IOSExtraction
The base class for all iOS filesystem and iTunes backup extraction modules, providing SQLite database recovery (`_recover_sqlite_db_if_needed`), secure read-only querying, and Manifest parsing [src/mvt/ios/modules/base.py:38-64]().

### SysdiagnoseExtraction
The base class for analyzing iOS diagnostic system archives (`sysdiagnose`), providing access to unified logs, crash reports, and system configurations.

### sysdiagnose
A diagnostic collection package generated on iOS containing logs, configuration states, and diagnostics.

### libimobiledevice
A cross-platform native software library suite used by MVT to communicate with iOS devices over USB/Wi-Fi for tasks such as remote acquisition and diagnostics.

### usbmuxd
The USB multiplexer daemon that facilitates multiplexed connections between a host machine and iOS devices over USB.

```mermaid
title "iOS Forensic Processing Pipeline"
graph TD
    I["ios subcommand"] --> J["IOSExtraction\nsrc/mvt/ios/modules/base.py:38"]
    J --> K["TemporarySQLiteConnection\nsrc/mvt/ios/modules/base.py:24"]
    J --> L["_recover_sqlite_db_if_needed\nsrc/mvt/ios/modules/base.py:65"]
    J --> M["_get_backup_files_from_manifest\nsrc/mvt/ios/modules/base.py:146"]
    K --> N["SQLite Database / Plist Artifacts"]
```
*Sources: [src/mvt/ios/modules/base.py:24-146]()*.

---

## Android-Specific Terms & Artifacts

### AndroidQF
Android Quick Forensics (`AndroidQF`), a composite archive format containing gathered Android system files, dumps, logs, and backups.

### AndroidQFModule
Base class for modules parsing artifacts extracted via Android Quick Forensics packages [src/mvt/android/modules/androidqf/base.py]().

### BugReportModule
The base class for all Android Bug Report modules, providing ZIP/directory traversal helpers, pattern matching for file sections, and timestamp extraction [src/mvt/android/modules/bugreport/base.py:17-41]().

### AndroidBackupModule
The base class for modules analyzing Android backup archives (`.ab`).

### ABE (Android Backup Extractor)
An external Java utility (`abe.jar`) frequently used to unpack and decrypt proprietary Android backup archives into standard POSIX tarballs [docs/android/backup.md:46-55]().

### .ab backup
Android Backup file format. MVT includes a built-in parser supporting uncompressed and AES-256 encrypted backups via PBKDF2 key derivation [src/mvt/android/parsers/backup.py:44-200]().

### dumpsys
An Android tool running on the device that dumps system service information. MVT parses individual `dumpsys` sections (e.g., `appops`, `packages`, `dbinfo`) for anomalies [src/mvt/android/artifacts/dumpsys_dbinfo.py]().

### dumpstate
A comprehensive Android diagnostic report containing system service dumps (`dumpsys`), kernel logs, process states, and bugreport metadata [src/mvt/android/modules/bugreport/base.py:89-107]().

### tombstone
An Android native crash log file generated when a native process crashes (segmentation fault, abort, etc.), containing register dumps and stack traces.

### getprop
An Android shell utility used to read system property values (`getprop`). MVT parses system property dumps to detect custom indicators or anomalous configuration changes [src/mvt/android/artifacts/getprop.py]().

```mermaid
title "Android Artifact Parser Architecture"
graph TD
    O["mvt-android check-bugreport"] --> P["BugReportModule\nsrc/mvt/android/modules/bugreport/base.py:17"]
    P --> Q["_get_dumpsys_file\nsrc/mvt/android/modules/bugreport/base.py:89"]
    P --> R["extract_command_section\nsrc/mvt/android/modules/bugreport/base.py:109"]
    P --> S["Artifact Parsers\nsrc/mvt/android/artifacts/"]
    S --> T["getprop.py"]
    S --> U["dumpsys_dbinfo.py"]
    S --> V["file_timestamps.py"]
```
*Sources: [src/mvt/android/modules/bugreport/base.py:17-156](), [src/mvt/android/artifacts/getprop.py](), [src/mvt/android/artifacts/dumpsys_dbinfo.py](), [src/mvt/android/artifacts/file_timestamps.py]()*.