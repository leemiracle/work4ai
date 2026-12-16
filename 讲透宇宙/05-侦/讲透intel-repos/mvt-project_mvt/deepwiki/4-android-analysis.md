<!-- source: DeepWiki mcp.deepwiki.com · repo mvt-project/mvt · page 4 Android Analysis · fetched 2026-11-19 -->

# Android Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/android/adb.md](docs/android/adb.md)
- [docs/android/intrusion_logs.md](docs/android/intrusion_logs.md)
- [docs/android/methodology.md](docs/android/methodology.md)
- [src/mvt/android/artifacts/file_timestamps.py](src/mvt/android/artifacts/file_timestamps.py)
- [src/mvt/android/artifacts/getprop.py](src/mvt/android/artifacts/getprop.py)
- [src/mvt/android/cli.py](src/mvt/android/cli.py)
- [src/mvt/android/modules/androidqf/base.py](src/mvt/android/modules/androidqf/base.py)
- [src/mvt/android/modules/bugreport/base.py](src/mvt/android/modules/bugreport/base.py)
- [src/mvt/android/modules/bugreport/dumpsys_getprop.py](src/mvt/android/modules/bugreport/dumpsys_getprop.py)
- [src/mvt/android/modules/bugreport/fs_timestamps.py](src/mvt/android/modules/bugreport/fs_timestamps.py)
- [src/mvt/common/help.py](src/mvt/common/help.py)
- [src/mvt/ios/cli.py](src/mvt/ios/cli.py)
- [tests/android/test_artifact_getprop.py](tests/android/test_artifact_getprop.py)
- [tests/test_check_android_bugreport.py](tests/test_check_android_bugreport.py)

</details>



## Purpose and Scope

This page provides a high-level overview of Mobile Verification Toolkit's (MVT) Android forensic analysis capabilities, data acquisition methods, and artifact parser architecture. Android analysis centers on the `mvt-android` command-line interface, which orchestrates artifact processing from static archives, system dumps, and logs [src/mvt/android/cli.py:1-211](), [docs/android/methodology.md:1-24]().

Because Android device fragmentation and security architectures limit live direct access, MVT relies on structured static acquisitions and diagnostic exports [docs/android/methodology.md:1-6](). 

For detailed technical descriptions, refer to the child pages:
- **Android Data Sources**: [Android Data Sources](#4.1) — Acquisition methods, bugreports, AndroidQF archives, and the removal of live ADB inspection [docs/android/methodology.md:7-68]().
- **Android Backup Analysis**: [Android Backup Analysis](#4.2) — Decryption, decompression, tar extraction, and SMS/MMS parsing from `.ab` files.
- **Android System Parsing**: [Android System Parsing](#4.3) — Overview of dumpsys parsing, getprop, settings, mounts, processes, and crash analysis.
- **Android Quick Forensics**: [Android Quick Forensics (AndroidQF)](#4.4) — Composite archive analysis workflow, file collections, and VirusTotal APK hash checking [docs/android/methodology.md:9-55]().
- **Android Intrusion Logs**: [Android Intrusion Logs](#4.5) — Analysis of security events, DNS resolution, and outbound connections from structured Advanced Protection logs [docs/android/intrusion_logs.md:1-82]().

Sources: [src/mvt/android/cli.py:1-211](), [docs/android/methodology.md:1-68](), [docs/android/intrusion_logs.md:1-82]()

---

## Android Forensic Capabilities & Architecture

The `mvt-android` execution engine processes forensic inputs through registered modular parsers, cross-referencing extracted artifacts against STIX2-formatted Indicators of Compromise (IOCs). 

```mermaid
graph TB
    CLI["cli.py (mvt-android)"]
    
    subgraph "Commands"
        CB["check-bugreport<br/>CmdAndroidCheckBugreport"]
        CQF["check-androidqf<br/>CmdAndroidCheckAndroidQF"]
        CIL["check-intrusion-logs<br/>CmdAndroidCheckIntrusionLogs"]
        CAB["check-backup<br/>CmdAndroidCheckBackup"]
    end
    
    subgraph "Artifact Parsers"
        GP["GetProp<br/>getprop.py"]
        TS["Tombstones<br/>BugReportModule"]
        FS["FileTimestampsArtifact<br/>fs_timestamps.py"]
    end
    
    CLI --> CB
    CLI --> CQF
    CLI --> CIL
    CLI --> CAB
    
    CB --> GP
    CB --> TS
    CB --> FS
    CQF --> CB
    CQF --> CAB
```
*Figure 1: Architectural bridge from CLI entry points in `src/mvt/android/cli.py` to artifact parsers.*

Sources: [src/mvt/android/cli.py:120-211](), [src/mvt/android/modules/bugreport/base.py:17-156]()

---

## Android Data Sources

MVT supports multiple standardized archival formats for Android forensics. Direct inspection over ADB (`check-adb`) has been deprecated and removed in favor of offline reproducible acquisitions using [AndroidQF](https://github.com/mvt-project/androidqf) and bugreport dumps [docs/android/methodology.md:65-68](), [docs/android/adb.md:1-29]().

```mermaid
graph LR
    subgraph "Acquisition Inputs"
        AB[".ab Backup Archive"]
        BR["Bugreport ZIP Archive"]
        AQF["AndroidQF Composite Archive"]
        IL["Intrusion Logs Directory/ZIP"]
    end
    
    subgraph "MVT Commands"
        CmdAB["check-backup"]
        CmdBR["check-bugreport"]
        CmdQF["check-androidqf"]
        CmdIL["check-intrusion-logs"]
    end
    
    AB --> CmdAB
    BR --> CmdBR
    AQF --> CmdQF
    IL --> CmdIL
    AQF -.-> CmdAB
    AQF -.-> CmdBR
```
*Figure 2: Data source mapping to underlying `mvt-android` extraction subcommands.*

For comprehensive details on backup formats, bugreport layouts, and wrapper archives, see [Android Data Sources](#4.1).

Sources: [docs/android/methodology.md:7-39](), [docs/android/adb.md:1-29](), [docs/android/intrusion_logs.md:23-50]()

---

## Artifact Parser Architecture

The artifact parsing layer transforms raw system dump sections, logs, and properties into normalized dictionary representations that are evaluated against `Indicators` [src/mvt/android/artifacts/getprop.py:28-73]().

```mermaid
graph TD
    RawContent["Raw System Output<br/>(e.g., dumpstate.txt)"] --> Parser["AndroidArtifact Subclass<br/>(e.g., GetProp.parse)"]
    Parser --> Structured["Structured Results List<br/>self.results"]
    Structured --> IndicatorCheck["check_indicators()<br/>Match vs STIX2 IOCs"]
    IndicatorCheck --> AlertStore["AlertStore<br/>Critical / Medium Alerts"]
    IndicatorCheck --> Serialization["Timeline & JSON Output"]
```
*Data Processing Flow in Android Artifact Parsers.*

For detailed breakdowns of individual system parsers, see [Android System Parsing](#4.3), [Dumpsys Artifact Parsers](#4.3.1), [Settings, Getprop and System State](#4.3.2), and [Tombstone Crash Analysis](#4.3.3).

Sources: [src/mvt/android/artifacts/getprop.py:28-73](), [src/mvt/android/modules/bugreport/base.py:108-156]()

---

## Quick Forensics and Intrusion Logging

Modern Android triage in MVT strongly emphasizes composite data sources:
1. **AndroidQF**: Gathers raw package information, file attributes, running processes, and settings into a standard structure [docs/android/methodology.md:9-26](). Optional VirusTotal lookups allow APK hash validation [docs/android/methodology.md:41-55]().
2. **Advanced Protection Intrusion Logs**: Structured JSON logs tracking DNS queries, network connections, and security events [docs/android/intrusion_logs.md:1-38]().

For details on configuration options, module registries, and scanning workflows, refer to [Android Quick Forensics (AndroidQF)](#4.4) and [Android Intrusion Logs](#4.5).

Sources: [docs/android/methodology.md:9-64](), [docs/android/intrusion_logs.md:1-78]()

---

