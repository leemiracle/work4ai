<!-- source: DeepWiki mcp.deepwiki.com · repo mvt-project/mvt · extra page Dumpsys Artifact Parsers · fetched 2026-11-19 -->

# Dumpsys Artifact Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mvt/android/artifacts/artifact.py](src/mvt/android/artifacts/artifact.py)
- [src/mvt/android/artifacts/dumpsys_accessibility.py](src/mvt/android/artifacts/dumpsys_accessibility.py)
- [src/mvt/android/artifacts/dumpsys_adb.py](src/mvt/android/artifacts/dumpsys_adb.py)
- [src/mvt/android/artifacts/dumpsys_appops.py](src/mvt/android/artifacts/dumpsys_appops.py)
- [src/mvt/android/artifacts/dumpsys_battery_daily.py](src/mvt/android/artifacts/dumpsys_battery_daily.py)
- [src/mvt/android/artifacts/dumpsys_package_activities.py](src/mvt/android/artifacts/dumpsys_package_activities.py)
- [src/mvt/android/artifacts/dumpsys_packages.py](src/mvt/android/artifacts/dumpsys_packages.py)
- [src/mvt/android/artifacts/dumpsys_platform_compat.py](src/mvt/android/artifacts/dumpsys_platform_compat.py)
- [src/mvt/android/artifacts/dumpsys_receivers.py](src/mvt/android/artifacts/dumpsys_receivers.py)
- [src/mvt/android/artifacts/package_resolvers.py](src/mvt/android/artifacts/package_resolvers.py)
- [src/mvt/android/modules/bugreport/dumpsys_accessibility.py](src/mvt/android/modules/bugreport/dumpsys_accessibility.py)
- [src/mvt/android/modules/bugreport/dumpsys_adb_state.py](src/mvt/android/modules/bugreport/dumpsys_adb_state.py)
- [src/mvt/android/modules/bugreport/dumpsys_packages.py](src/mvt/android/modules/bugreport/dumpsys_packages.py)
- [src/mvt/android/modules/bugreport/dumpsys_platform_compat.py](src/mvt/android/modules/bugreport/dumpsys_platform_compat.py)
- [src/mvt/android/modules/bugreport/dumpsys_receivers.py](src/mvt/android/modules/bugreport/dumpsys_receivers.py)
- [src/mvt/ios/modules/backup/backup_info.py](src/mvt/ios/modules/backup/backup_info.py)
- [tests/android/test_artifact_dumpsys_accessibility.py](tests/android/test_artifact_dumpsys_accessibility.py)
- [tests/android/test_artifact_dumpsys_adb.py](tests/android/test_artifact_dumpsys_adb.py)
- [tests/android/test_artifact_dumpsys_appops.py](tests/android/test_artifact_dumpsys_appops.py)
- [tests/android/test_artifact_dumpsys_battery_daily.py](tests/android/test_artifact_dumpsys_battery_daily.py)
- [tests/android/test_artifact_dumpsys_package_activities.py](tests/android/test_artifact_dumpsys_package_activities.py)
- [tests/android/test_artifact_dumpsys_packages.py](tests/android/test_artifact_dumpsys_packages.py)
- [tests/android/test_artifact_dumpsys_platform_compat.py](tests/android/test_artifact_dumpsys_platform_compat.py)
- [tests/android/test_artifact_dumpsys_receivers.py](tests/android/test_artifact_dumpsys_receivers.py)
- [tests/artifacts/android_data/dumpsys_accessibility_v14_or_later.txt](tests/artifacts/android_data/dumpsys_accessibility_v14_or_later.txt)
- [tests/artifacts/android_data/dumpsys_adb_wifi.txt](tests/artifacts/android_data/dumpsys_adb_wifi.txt)
- [tests/artifacts/android_data/dumpsys_adb_xml.txt](tests/artifacts/android_data/dumpsys_adb_xml.txt)
- [tests/artifacts/android_data/dumpsys_battery.txt](tests/artifacts/android_data/dumpsys_battery.txt)
- [tests/artifacts/android_data/dumpsys_platform_compat.txt](tests/artifacts/android_data/dumpsys_platform_compat.txt)

</details>



## Purpose and Scope

This page details the implementation and internal architecture of individual `dumpsys` artifact parsers within the Android forensic subsystem of Mobile Verification Toolkit (MVT). These parsers process raw service state dumps, bug reports, and system state snapshots extracted from Android devices, converting unstructured text or binary-structured dumps into normalized atomic forensic records, timelines, and security alerts.

---

## 1. Base Android Artifact Architecture

All `dumpsys` parsers inherit from the abstract base class `AndroidArtifact` [src/mvt/android/artifacts/artifact.py]() (or specialized subclasses), which provides standard interfaces for parsing text input, matching STIX2 indicators of compromise (IOCs), and writing findings into an `AlertStore`.

```mermaid
graph TD
    A["AndroidArtifact"] --> B["DumpsysPackagesArtifact"]
    A --> C["DumpsysAppopsArtifact"]
    A --> D["DumpsysADBArtifact"]
    A --> E["DumpsysAccessibilityArtifact"]
    A --> F["DumpsysBatteryDailyArtifact"]
    A --> G["DumpsysReceiversArtifact"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Sources: `src/mvt/android/artifacts/artifact.py`*

---

## 2. Individual Dumpsys Parsers

### 2.1. Packages (`DumpsysPackagesArtifact`)

The package parser extracts installed application packages, permissions, signatures, installation timestamps, and user states from `dumpsys package` outputs.

* **Key Class**: `DumpsysPackagesArtifact` [src/mvt/android/artifacts/dumpsys_packages.py:26]()
* **Parsing Logic**: Iterates through output lines, identifying package blocks (`Package [name]`), extracting `versionCode`, `minSdk`, `target_sdk`, user installation states, and permission sub-sections (`declared permissions`, `install permissions`, `requested permissions`, `runtime permissions`) [src/mvt/android/artifacts/dumpsys_packages.py:86-178]().
* **Indicator & Heuristic Checks**: 
  * Checks package identifiers against loaded STIX2 IOC collections via `self.indicators.check_app_id(package_name)` [src/mvt/android/artifacts/dumpsys_packages.py:43]().
  * Inspects packages against known root/jailbreak package lists (`ROOT_PACKAGES`), issuing `MEDIUM` severity alerts if matched [src/mvt/android/artifacts/dumpsys_packages.py:31-40]().
* **Timeline Serialization**: Extracts installation and update timestamps (`package_install`, `package_last_update`, `package_first_install`) to populate module timelines [src/mvt/android/artifacts/dumpsys_packages.py:49-67]().

```mermaid
graph TD
    Raw["RawDumpsysPackageOutput"] --> Parse["DumpsysPackagesArtifact.parse_dumpsys_package_for_details"]
    Parse --> Records["ModuleAtomicResultRecords"]
    Records --> CheckIOC["check_indicators"]
    CheckIOC -->|IOC Match| Crit["AlertStore.critical"]
    CheckIOC -->|Root Package Match| Med["AlertStore.medium"]

    style Raw fill:none,stroke:#000,stroke-width:1px
    style Parse fill:none,stroke:#000,stroke-width:1px
    style Records fill:none,stroke:#000,stroke-width:1px
    style CheckIOC fill:none,stroke:#000,stroke-width:1px
    style Crit fill:none,stroke:#000,stroke-width:1px
    style Med fill:none,stroke:#000,stroke-width:1px
```
*Sources: `src/mvt/android/artifacts/dumpsys_packages.py`*

### 2.2. AppOps (`DumpsysAppopsArtifact`)

The AppOps parser tracks application operations, permission access modes, and state histories from `dumpsys appops`.

* **Key Class**: `DumpsysAppopsArtifact` [src/mvt/android/artifacts/dumpsys_appops.py:19]()
* **Parsing Logic**: Parses UID blocks (`Uid X:`), app attributes (`state`, `capability`), default modes, and nested package operations with timestamps and durations (e.g., camera/microphone usage, wake locks) [src/mvt/android/artifacts/dumpsys_appops.py:87-179]().
* **Indicator & Heuristic Checks**:
  * Evaluates package IDs against indicators [src/mvt/android/artifacts/dumpsys_appops.py:46-52]().
  * Flags high-risk permissions such as `REQUEST_INSTALL_PACKAGES` or sensitive packages like `com.android.shell` using heuristic rules [src/mvt/android/artifacts/dumpsys_appops.py:57-86]().

*Sources: `src/mvt/android/artifacts/dumpsys_appops.py`*

### 2.3. ADB State (`DumpsysADBArtifact`)

The ADB state parser processes debugging manager states, trusted user keys, and ADB keystores from `dumpsys adb`.

* **Key Class**: `DumpsysADBArtifact` [src/mvt/android/artifacts/dumpsys_adb.py:14]()
* **Parsing Logic**: Utilizes an indented dump parser (`indented_dump_parser`) to handle structured tree dumps generated by `DualDumpOutputStream` in Android [src/mvt/android/artifacts/dumpsys_adb.py:24-85](). Also includes XML and binary XML (ABX) recovery parsers to extract trusted public keys and MD5 fingerprints (`calculate_key_info`) [src/mvt/android/artifacts/dumpsys_adb.py:87-152]().
* **Indicator Checks**: Logs authorized ADB debugging keys and compares them against acquisition contexts (e.g., AndroidQF metadata) to identify unverified authorized hosts [src/mvt/android/artifacts/dumpsys_adb.py:153-162]().

*Sources: `src/mvt/android/artifacts/dumpsys_adb.py`*, `tests/android/test_artifact_dumpsys_adb.py`

### 2.4. Accessibility (`DumpsysAccessibilityArtifact`)

The accessibility service parser extracts registered, enabled, bound, or crashed accessibility services from `dumpsys accessibility`.

* **Key Class**: `DumpsysAccessibilityArtifact` [src/mvt/android/artifacts/dumpsys_accessibility.py:12]()
* **Parsing Logic**: Tracks per-user attributes (`attributes:{id=X}`) and scans service states (`installed services`, `enabled services`, `bound services`) to map service components (`package_name/service_name`) [src/mvt/android/artifacts/dumpsys_accessibility.py:29-102]().
* **Indicator Checks**: Accessibility services are frequently abused by malware for UI interaction and screen scraping. MVT flags any active accessibility service as a `MEDIUM` alert (or `CRITICAL` if matched against IOC app IDs) [src/mvt/android/artifacts/dumpsys_accessibility.py:13-28]().

*Sources: `src/mvt/android/artifacts/dumpsys_accessibility.py`*, `tests/android/test_artifact_dumpsys_accessibility.py`

### 2.5. Receivers (`DumpsysReceiversArtifact`)

The receiver resolver parser processes broadcast receiver tables from `dumpsys package` / receiver resolver sections.

* **Key Class**: `DumpsysReceiversArtifact` [src/mvt/android/artifacts/dumpsys_receivers.py:15]() (inheriting from `DumpsysReceiversArtifact` base parser).
* **Parsing Logic**: Parses intent filter tables, non-data actions, data actions, and MIME type resolvers, extracting target package names and registered broadcast actions [src/mvt/android/artifacts/dumpsys_receivers.py:1-60]().
* **Indicator Checks**: Cross-references resolved package names with indicator collections to flag malicious broadcast listeners.

*Sources: `src/mvt/android/artifacts/dumpsys_receivers.py`*, `tests/android/test_artifact_dumpsys_receivers.py`

### 2.6. Battery Daily (`DumpsysBatteryDailyArtifact`)

The battery history and daily update parser extracts historical package installation, update, downgrade, and uninstallation events recorded in battery statistics (`dumpsys batterystats`).

* **Key Class**: `DumpsysBatteryDailyArtifact` [src/mvt/android/artifacts/dumpsys_battery_daily.py:13]()
* **Parsing Logic**: Parses `Daily from [start] to [end]:` sections and `Update [package] vers=[code]` entries [src/mvt/android/artifacts/dumpsys_battery_daily.py:50-110]().
* **Downgrade & Uninstall Detection**: Maintains version history per package across daily periods. If a version drops to `0`, it records an `uninstall` action; if `current_vers < previous_vers`, it flags a `downgrade` action and generates `MEDIUM` severity alerts [src/mvt/android/artifacts/dumpsys_battery_daily.py:117-157]().

*Sources: `src/mvt/android/artifacts/dumpsys_battery_daily.py`*, `tests/android/test_artifact_dumpsys_battery_daily.py`

### 2.7. Platform Compat & Package Activities

Additional lightweight parsers handle system compatibility changes and package activity records:
* **Platform Compat (`DumpsysPlatformCompatArtifact`)**: Parses compatibility gating changes and enabled/disabled change IDs per package.
* **Package Activities (`DumpsysPackageActivitiesArtifact`)**: Extracts activity component resolvers, intents, and task histories.

*Sources: `src/mvt/android/artifacts/dumpsys_platform_compat.py`*, `src/mvt/android/artifacts/dumpsys_package_activities.py`

---

## 3. Data Flow and Code Entity Mapping

The following diagram illustrates how raw forensic artifacts flow from bug report archives and system dumps into specific parser classes and alert structures within MVT's codebase.

```mermaid
graph TD
    BugReport["BugReport Archive / Dump"] --> Extract["BugReportModule / _get_dumpstate_file"]
    Extract --> Sec["extract_dumpsys_section"]
    
    Sec -->|service package| Pkg["DumpsysPackagesArtifact"]
    Sec -->|service appops| Ops["DumpsysAppopsArtifact"]
    Sec -->|service adb| Adb["DumpsysADBArtifact"]
    Sec -->|service accessibility| Acc["DumpsysAccessibilityArtifact"]
    Sec -->|service batterystats| Bat["DumpsysBatteryDailyArtifact"]

    Pkg --> Store["AlertStore"]
    Ops --> Store
    Adb --> Store
    Acc --> Store
    Bat --> Store

    style BugReport fill:none,stroke:#000,stroke-width:1px
    style Extract fill:none,stroke:#000,stroke-width:1px
    style Sec fill:none,stroke:#000,stroke-width:1px
    style Pkg fill:none,stroke:#000,stroke-width:1px
    style Ops fill:none,stroke:#000,stroke-width:1px
    style Adb fill:none,stroke:#000,stroke-width:1px
    style Acc fill:none,stroke:#000,stroke-width:1px
    style Bat fill:none,stroke:#000,stroke-width:1px
    style Store fill:none,stroke:#000,stroke-width:1px
```
*Sources: `src/mvt/android/modules/bugreport/dumpsys_receivers.py`, `src/mvt/android/artifacts/artifact.py`*

---

