<!-- source: DeepWiki mcp.deepwiki.com · repo mvt-project/mvt · extra page Settings, Getprop and System State · fetched 2026-11-19 -->

# Settings, Getprop and System State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mvt/android/artifacts/file_timestamps.py](src/mvt/android/artifacts/file_timestamps.py)
- [src/mvt/android/artifacts/getprop.py](src/mvt/android/artifacts/getprop.py)
- [src/mvt/android/artifacts/mounts.py](src/mvt/android/artifacts/mounts.py)
- [src/mvt/android/artifacts/processes.py](src/mvt/android/artifacts/processes.py)
- [src/mvt/android/artifacts/settings.py](src/mvt/android/artifacts/settings.py)
- [src/mvt/android/modules/androidqf/aqf_settings.py](src/mvt/android/modules/androidqf/aqf_settings.py)
- [src/mvt/android/modules/androidqf/base.py](src/mvt/android/modules/androidqf/base.py)
- [src/mvt/android/modules/androidqf/mounts.py](src/mvt/android/modules/androidqf/mounts.py)
- [src/mvt/android/modules/bugreport/base.py](src/mvt/android/modules/bugreport/base.py)
- [src/mvt/android/modules/bugreport/dumpsys_getprop.py](src/mvt/android/modules/bugreport/dumpsys_getprop.py)
- [src/mvt/android/modules/bugreport/fs_timestamps.py](src/mvt/android/modules/bugreport/fs_timestamps.py)
- [src/mvt/android/modules/bugreport/mounts.py](src/mvt/android/modules/bugreport/mounts.py)
- [src/mvt/android/modules/bugreport/processes.py](src/mvt/android/modules/bugreport/processes.py)
- [src/mvt/android/modules/bugreport/settings.py](src/mvt/android/modules/bugreport/settings.py)
- [tests/android/test_artifact_getprop.py](tests/android/test_artifact_getprop.py)
- [tests/android/test_artifact_processes.py](tests/android/test_artifact_processes.py)
- [tests/android/test_artifact_settings.py](tests/android/test_artifact_settings.py)
- [tests/android_androidqf/test_mounts.py](tests/android_androidqf/test_mounts.py)
- [tests/android_androidqf/test_settings.py](tests/android_androidqf/test_settings.py)
- [tests/android_bugreport/test_bugreport.py](tests/android_bugreport/test_bugreport.py)
- [tests/artifacts/android_data/bugreport/dumpstate.txt](tests/artifacts/android_data/bugreport/dumpstate.txt)
- [tests/test_check_android_bugreport.py](tests/test_check_android_bugreport.py)

</details>



## Purpose and Scope
This page documents the artifact parser architecture for Android system state components in the Mobile Verification Toolkit (MVT). It covers the `Settings` provider parser (namespaces, change history, and dangerous settings heuristics), the `GetProp` system properties parser, mount tables, process listings, and file/log timestamp extraction mechanisms used across bug reports and Android Quick Forensics (`AndroidQF`) datasets.

---

## 1. Settings Artifact Parser (`src/mvt/android/artifacts/settings.py`)

The `Settings` artifact parser processes the output of `dumpsys settings` from Android bug reports or dedicated SQLite/JSON dumps [src/mvt/android/artifacts/settings.py:91-100](). It handles multiple namespaces (`CONFIG`, `GLOBAL`, `SECURE`, `SYSTEM`) across different user IDs [src/mvt/android/artifacts/settings.py:85-88]().

### Namespaces and Record Fields
The parser uses regular expressions (`NAMESPACE_PATTERN`) to detect namespace headings and user IDs [src/mvt/android/artifacts/settings.py:85-88](). Each setting record prints fields in a strict order defined by `SETTING_FIELDS`:
* `_id`: Unique row identifier within the settings provider database [src/mvt/android/artifacts/settings.py:73-82]()
* `name`: The dot-separated or slash-separated setting key [src/mvt/android/artifacts/settings.py:73-82]()
* `pkg`: The package name that last recorded or modified the setting [src/mvt/android/artifacts/settings.py:73-82]()
* `value`: The current string value of the setting (supporting multiline payloads) [src/mvt/android/artifacts/settings.py:73-82]()
* `default`, `defaultSystemSet`, `tag`, `isValuePreservedInRestore`: Metadata tokens accompanying vendor-specific and AOSP default configurations [src/mvt/android/artifacts/settings.py:73-82]()

Change history entries are parsed according to `HISTORY_FIELDS` (`time`, `mode`, `oldValue`, `newValue`, `package`), tracking historical transitions of individual keys [src/mvt/android/artifacts/settings.py:83]().

### Change History Serialization and Timestamps
The `Settings.serialize()` method converts historical setting modifications into timeline-ready records [src/mvt/android/artifacts/settings.py:101-121](). Each history entry matching a valid timestamp produces a timeline event with the `settings_change` event type, detailing the namespace, key, old value, new value, and modifying package [src/mvt/android/artifacts/settings.py:101-121]().

### `ANDROID_DANGEROUS_SETTINGS` Detection
MVT defines a built-in heuristic security policy via `ANDROID_DANGEROUS_SETTINGS` [src/mvt/android/artifacts/settings.py:15-66](). This structure flags insecure configurations such as:
* Disabled Google Play Services or APK package verification (`verifier_verify_adb_installs`, `package_verifier_enable`, `package_verifier_state`) [src/mvt/android/artifacts/settings.py:15-35]()
* Disabled ADB installation confirmation (`adb_install_need_confirm`) [src/mvt/android/artifacts/settings.py:42-45]()
* Enabled accessibility services (`accessibility_enabled` set to an unsafe value) [src/mvt/android/artifacts/settings.py:62-65]()

When `Settings.check_indicators()` encounters an unsafe value for any monitored setting, it generates a medium-severity alert via the `AlertStore`, recording the final change timestamp and associated package history [src/mvt/android/artifacts/settings.py:123-141]().

```mermaid
graph TD
  A["dumpsys settings output"] -->|Settings.parse| B["NAMESPACE_PATTERN Match"]
  B --> C["_build_record List"]
  C -->|Settings.check_indicators| D{"Matches ANDROID_DANGEROUS_SETTINGS?"}
  D -->|Yes & Unsafe Value| E["AlertStore.medium Alert"]
  C -->|Settings.serialize| F["Timeline Event: settings_change"]
```
*Sources: [src/mvt/android/artifacts/settings.py:15-141](), [tests/android/test_artifact_settings.py:24-170]()*

---

## 2. System Properties (`getprop`) Parser (`src/mvt/android/artifacts/getprop.py`)

The `GetProp` artifact parser processes system property dumps (typically sourced from `------ SYSTEM PROPERTIES (getprop) ------` or standalone property files) [src/mvt/android/artifacts/getprop.py:28-41]().

### Property Extraction and Multiline Values
Properties follow the standard `[name]: [value]` format [src/mvt/android/artifacts/getprop.py:34-37](). Because certain property values (such as boot history or reason logs in `persist.sys.boot.reason.history`) span multiple lines, `GetProp.parse()` utilizes multiline and dot-all regular expressions to capture complex payloads up to the closing bracket [src/mvt/android/artifacts/getprop.py:31-41]().

### Timezone Extraction and Security Patch Level Warnings
* `GetProp.get_device_timezone()` scans property results for `persist.sys.timezone`, providing critical timezone context needed by other forensic modules (e.g., tombstone and timestamp parsers) to resolve local device times [src/mvt/android/artifacts/getprop.py:42-51]().
* `GetProp.check_indicators()` inspects `ro.build.version.security_patch` against known patch evaluation utilities (`warn_android_patch_level`), raising medium-severity alerts for outdated or anomalous security patch levels [src/mvt/android/artifacts/getprop.py:53-62]().
* Indicator matching checks property names against loaded STIX2 indicator collections (`android_property_names`), generating critical alerts when malicious property names are detected [src/mvt/android/artifacts/getprop.py:63-73]().

*Sources: [src/mvt/android/artifacts/getprop.py:13-73](), [tests/android/test_artifact_getprop.py:13-67]()*

---

## 3. Mounts, Processes and File Timestamps

Android system state analysis extends beyond settings and properties to include mount points, active processes, and filesystem metadata timestamps.

### Mounts and Processes Artifact Parsers
* **Mounts (`Mounts`)**: Parses `/proc/mounts` or `mountinfo` structures (such as `/proc/mounts` entries like `/dev/block/by-name/system on /system type ext4`) to track active filesystem mounts, mount options (`ro`, `rw`, `noatime`), and mount IDs [tests/android_androidqf/test_mounts.py:16-88](). Supports IOC path matching against mount points [tests/android_androidqf/test_mounts.py:89-120]().
* **Processes (`Processes`)**: Parses process listing tables (e.g., `ps` outputs or process registry snapshots) to inventory running binaries, process IDs (PIDs), user IDs, and command-line arguments.

### File and Log Timestamp Artifacts (`BugReportTimestamps`)
Bug reports and composite archives contain deep filesystem metadata. The `BugReportTimestamps` module (inheriting from `FileTimestampsArtifact` and `BugReportModule`) scans filesystem trees (such as `FS/*` within bug report archives) to harvest modification times [src/mvt/android/modules/bugreport/fs_timestamps.py:15-68]().

Depending on acquisition format, timestamps are derived from zip archive metadata (reflecting the device's wall clock) or filesystem metadata (`os.stat().st_mtime` read as UTC) [src/mvt/android/modules/bugreport/fs_timestamps.py:43-67]().

```mermaid
graph TD
  subgraph CodeEntitySpace
    A["Settings (src/mvt/android/artifacts/settings.py)"]
    B["GetProp (src/mvt/android/artifacts/getprop.py)"]
    C["Mounts (src/mvt/android/artifacts/mounts.py)"]
    D["Processes (src/mvt/android/artifacts/processes.py)"]
    E["BugReportTimestamps (src/mvt/android/modules/bugreport/fs_timestamps.py)"]
  end
  subgraph SystemStateArtifacts
    S1["dumpsys settings"]
    S2["system properties getprop"]
    S3["proc/mounts & mountinfo"]
    S4["Process Tables / ps"]
    S5["Filesystem & Zip Timestamps"]
  end
  S1 -->|parsed by| A
  S2 -->|parsed by| B
  S3 -->|parsed by| C
  S4 -->|parsed by| D
  S5 -->|parsed by| E
```
*Sources: [src/mvt/android/artifacts/settings.py:91](), [src/mvt/android/artifacts/getprop.py:28](), [src/mvt/android/artifacts/mounts.py](), [src/mvt/android/artifacts/processes.py](), [src/mvt/android/modules/bugreport/fs_timestamps.py:15-68]()*

---

