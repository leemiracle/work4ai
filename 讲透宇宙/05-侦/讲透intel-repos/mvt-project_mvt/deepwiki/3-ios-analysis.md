<!-- source: DeepWiki mcp.deepwiki.com · repo mvt-project/mvt · page 3 iOS Analysis · fetched 2026-11-19 -->

# iOS Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/img/macos-backup.jpg](docs/img/macos-backup.jpg)
- [docs/img/macos-backup2.png](docs/img/macos-backup2.png)
- [docs/img/macos-backups.png](docs/img/macos-backups.png)
- [docs/ios/backup/check.md](docs/ios/backup/check.md)
- [docs/ios/backup/itunes.md](docs/ios/backup/itunes.md)
- [src/mvt/android/artifacts/dumpsys_battery_history.py](src/mvt/android/artifacts/dumpsys_battery_history.py)
- [src/mvt/android/artifacts/dumpsys_dbinfo.py](src/mvt/android/artifacts/dumpsys_dbinfo.py)
- [src/mvt/android/cli.py](src/mvt/android/cli.py)
- [src/mvt/android/parsers/backup.py](src/mvt/android/parsers/backup.py)
- [src/mvt/common/help.py](src/mvt/common/help.py)
- [src/mvt/ios/cli.py](src/mvt/ios/cli.py)
- [src/mvt/ios/modules/base.py](src/mvt/ios/modules/base.py)
- [src/mvt/ios/modules/fs/analytics.py](src/mvt/ios/modules/fs/analytics.py)
- [src/mvt/ios/modules/net_base.py](src/mvt/ios/modules/net_base.py)
- [tests/android/test_artifact_dumpsys_battery_history.py](tests/android/test_artifact_dumpsys_battery_history.py)
- [tests/android/test_artifact_dumpsys_dbinfo.py](tests/android/test_artifact_dumpsys_dbinfo.py)

</details>



## Purpose and Scope

This document provides a high-level overview of MVT's iOS forensic capabilities, including data acquisition methods, module organization, version tracking, and sysdiagnose analysis. iOS analysis in MVT operates through specialized command-line interfaces and extraction pipelines that process SQLite databases, property lists, and system logs from various Apple device acquisitions.

For detailed technical documentation, implementation specifics, and deep-dives, please refer to the child pages:
- **Data Acquisition**: See [iOS Data Sources](#3.1)
- **Forensic Modules**: See [iOS Forensic Modules](#3.2)
- **Version Tracking**: See [iOS Version Management](#3.3)
- **Sysdiagnose Parsing**: See [iOS Sysdiagnose Analysis](#3.4)

```mermaid
graph TB
    subgraph "CLI Entry Points [src/mvt/ios/cli.py]"
        CLI["cli()"] --> CheckBackup["CmdIOSCheckBackup"]
        CLI --> CheckFS["CmdIOSCheckFS"]
        CLI --> DecryptCmd["decrypt_backup()"]
        CLI --> ExtractKey["extract-key"]
    end

    subgraph "Extraction Base Classes [src/mvt/ios/modules/base.py]"
        DecryptCmd --> Decrypt["DecryptBackup"]
        CheckBackup --> IOSExt["IOSExtraction"]
        CheckFS --> IOSExt
        IOSExt --> MVTMod["MVTModule"]
    end

    subgraph "Sysdiagnose Analysis [src/mvt/ios/modules/sysdiagnose/]"
        SysCmd["check-sysdiagnose"] --> SysExt["SysdiagnoseExtraction"]
        SysExt --> MVTMod
    end
```
Sources: [src/mvt/ios/cli.py:94-199](), [src/mvt/ios/modules/base.py:38-64]()

---

## iOS Data Acquisition Methods

MVT supports multiple acquisition vectors for iOS devices, ranging from user-generated iTunes backups to full filesystem dumps and `libimobiledevice`-based live extractions. Decryption utilities like `decrypt.py` handle password-protected or key-file-secured backups.

For comprehensive instructions on acquiring backups, handling encryption keys, and performing filesystem extractions, see [iOS Data Sources](#3.1).

Sources: [src/mvt/ios/cli.py:131-199](), [docs/ios/backup/itunes.md:1-41]()

---

## iOS Forensic Modules

The iOS forensic architecture relies on specialized modules categorized into backup-only, filesystem-only, and mixed modules. These modules inherit from `IOSExtraction` [src/mvt/ios/modules/base.py:38-40]() or `NetBase`, providing robust SQLite connection management, malformed database recovery via `.clone`, and property list parsing.

```mermaid
graph LR
    subgraph "Data Source Input"
        Backup["iTunes Backup Folder"]
        FS["Filesystem Dump"]
        Sys["Sysdiagnose Archive"]
    end

    subgraph "Extraction Logic [src/mvt/ios/modules/base.py]"
        Base["IOSExtraction"] --> DB["_open_sqlite_db()"]
        Base --> Rec["_recover_sqlite_db_if_needed()"]
        DB --> Mod["MVTModule.run()"]
    end

    subgraph "Matching and Output"
        Mod --> Ind["Indicators.check_app_id()"]
        Ind --> Alert["AlertStore"]
        Alert --> JSON["ModuleResults Serialization"]
    end

    Backup --> Base
    FS --> Base
    Sys --> Base
```
Sources: [src/mvt/ios/modules/base.py:65-144]()

For a detailed breakdown of available modules, data availability matrices, and JSON output schemas, see [iOS Forensic Modules](#3.2).

Sources: [src/mvt/ios/modules/base.py:38-184]()

---

## iOS Version Management

MVT tracks iOS builds and version histories automatically using internal databases (`ios_versions.json` and `ios_models.json`). An automated GitHub Actions workflow queries Apple's RSS feed to update version mappings regularly, allowing MVT to correlate forensic findings with specific platform vulnerabilities and security patches.

For details on the version database structure and update automation, see [iOS Version Management](#3.3).

Sources: [README.md:1-20]()

---

## iOS Sysdiagnose Analysis

In addition to backups and filesystem dumps, MVT supports the analysis of iOS `sysdiagnose` diagnostic archives via the `check-sysdiagnose` command. The `SysdiagnoseExtraction` base class orchestrates a dedicated module registry (such as `sysdiagnose_info`) to extract system logs, diagnostic state files, and execution traces.

For instructions on analyzing sysdiagnose packages and parsing diagnostic logs, see [iOS Sysdiagnose Analysis](#3.4).

Sources: [src/mvt/common/help.py:51-54]()

---

