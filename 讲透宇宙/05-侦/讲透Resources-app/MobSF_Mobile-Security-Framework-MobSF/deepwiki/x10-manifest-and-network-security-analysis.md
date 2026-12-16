<!-- source: DeepWiki mcp.deepwiki.com · repo MobSF/Mobile-Security-Framework-MobSF · extra page Manifest and Network Security Analysis · fetched 2026-11-16 -->

# Manifest and Network Security Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [mobsf/MobSF/init.py](mobsf/MobSF/init.py)
- [mobsf/MobSF/settings.py](mobsf/MobSF/settings.py)
- [mobsf/MobSF/urls.py](mobsf/MobSF/urls.py)
- [mobsf/MobSF/utils.py](mobsf/MobSF/utils.py)
- [mobsf/MobSF/views/helpers.py](mobsf/MobSF/views/helpers.py)
- [mobsf/MobSF/views/home.py](mobsf/MobSF/views/home.py)
- [mobsf/MobSF/views/scanning.py](mobsf/MobSF/views/scanning.py)
- [mobsf/StaticAnalyzer/views/android/cert_analysis.py](mobsf/StaticAnalyzer/views/android/cert_analysis.py)
- [mobsf/StaticAnalyzer/views/android/jar_aar.py](mobsf/StaticAnalyzer/views/android/jar_aar.py)
- [mobsf/StaticAnalyzer/views/android/manifest_analysis.py](mobsf/StaticAnalyzer/views/android/manifest_analysis.py)
- [mobsf/StaticAnalyzer/views/android/manifest_utils.py](mobsf/StaticAnalyzer/views/android/manifest_utils.py)
- [mobsf/StaticAnalyzer/views/android/network_security.py](mobsf/StaticAnalyzer/views/android/network_security.py)
- [mobsf/StaticAnalyzer/views/android/static_analyzer.py](mobsf/StaticAnalyzer/views/android/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/common/shared_func.py](mobsf/StaticAnalyzer/views/common/shared_func.py)
- [mobsf/StaticAnalyzer/views/ios/static_analyzer.py](mobsf/StaticAnalyzer/views/ios/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/windows/windows.py](mobsf/StaticAnalyzer/views/windows/windows.py)
- [mobsf/templates/base/base_layout.html](mobsf/templates/base/base_layout.html)
- [mobsf/templates/general/home.html](mobsf/templates/general/home.html)
- [mobsf/templates/general/recent.html](mobsf/templates/general/recent.html)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page covers how MobSF parses `AndroidManifest.xml`, extracts structural metadata (activities, services, receivers, providers, permissions, SDK versions), and evaluates security posture at the manifest level. It also covers the analysis of the Android Network Security Configuration XML. This page is specific to Android static analysis; for iOS App Transport Security checks, see [2.2.2](#2.2.2).

---

## Overview

Manifest and network security analysis is a core sub-step of the Android static analysis pipeline. It operates on the parsed `AndroidManifest.xml` and the linked `network_security_config.xml` to produce a list of security findings, an inventory of exported components, and a summary of App Link configuration.

The two primary modules are:

| Module | Path | Role |
|---|---|---|
| `manifest_utils` | `mobsf/StaticAnalyzer/views/android/manifest_utils.py` | Locating, parsing, and structuring raw manifest data |
| `manifest_analysis` | `mobsf/StaticAnalyzer/views/android/manifest_analysis.py` | Security evaluation of manifest attributes |
| `network_security` | `mobsf/StaticAnalyzer/views/android/network_security.py` | Parsing and evaluating `network_security_config.xml` |

---

## Manifest Parsing Pipeline

Before security checks run, the manifest must be located and parsed into a DOM object that the analysis functions can traverse.

**Parsing Entry Point: `get_parsed_manifest`**

The function `get_parsed_manifest(app_dic)` in `manifest_utils.py` populates `app_dic` with three keys:

- `app_dic['manifest_file']` — path to the manifest on disk
- `app_dic['manifest_namespace']` — the XML namespace prefix (typically `android`)
- `app_dic['manifest_parsed_xml']` — a `defusedxml.minidom` DOM object

**Diagram: Manifest Parsing Fallback Chain**

```mermaid
flowchart TD
    A["get_parsed_manifest(app_dic)"]
    B["get_manifest_file(app_dic)"]
    C["run_apktool() → apktool_out/AndroidManifest.xml"]
    D["Fallback: androguard_manifest_xml bytes"]
    E["Fallback: bs4_xml_parser()"]
    F["Fallback: get_fallback() stub XML"]
    G["parseString() via defusedxml.minidom"]
    H["get_xml_namespace() → manifest_namespace"]

    A --> B
    B --> C
    C -->|"exists"| G
    C -->|"missing"| D
    D -->|"available"| G
    D -->|"unavailable"| E
    E -->|"success"| G
    E -->|"fail"| F
    F --> G
    G --> H
```

Sources: [mobsf/StaticAnalyzer/views/android/manifest_utils.py:30-167]()

**Manifest Location by File Type**

The `get_manifest_file(app_dic)` function selects the manifest path based on `app_dic['zipped']`:

| `zipped` value | Manifest Path |
|---|---|
| `apk` | `<app_dir>/apktool_out/AndroidManifest.xml` |
| `aar` | `<app_dir>/AndroidManifest.xml` |
| `eclipse` | `<app_dir>/AndroidManifest.xml` |
| `studio` | `<app_dir>/app/src/main/AndroidManifest.xml` |

For APK files, `run_apktool()` is invoked first to decode the binary manifest into human-readable XML. If apktool fails, androguard's pre-extracted XML bytes (stored in `app_dic['androguard_manifest_xml']`) are used.

Sources: [mobsf/StaticAnalyzer/views/android/manifest_utils.py:30-80]()

**Namespace Detection**

`get_xml_namespace(xml_str)` scans the manifest header with a regex for the `manifest` tag namespace prefix. It defaults to `android` if the standard namespace is found. Non-standard namespace prefixes are accepted but logged as warnings.

Sources: [mobsf/StaticAnalyzer/views/android/manifest_utils.py:83-98]()

---

## Manifest Data Extraction

`extract_manifest_data(app_dic)` in `manifest_utils.py` walks the parsed DOM and returns a `man_data_dic` dictionary used by downstream security checks and stored in the database.

**Extracted Fields**

| Field | Source Element / Attribute |
|---|---|
| `packagename` | `<manifest android:package>` |
| `mainactivity` | `<activity>` with `MAIN` action and `LAUNCHER` category |
| `min_sdk` | `<uses-sdk android:minSdkVersion>` |
| `target_sdk` | `<uses-sdk android:targetSdkVersion>` |
| `max_sdk` | `<uses-sdk android:maxSdkVersion>` |
| `androver` | `<manifest android:versionCode>` |
| `androvername` | `<manifest android:versionName>` |
| `activities` | All `<activity>` names |
| `services` | All `<service>` names |
| `receivers` | All `<receiver>` names |
| `providers` | All `<provider>` names |
| `libraries` | All `<uses-library>` names |
| `categories` | All `<category>` names |
| `perm` | `<uses-permission>` names mapped to DVM permission descriptions |
| `icons` | Icon resource references from `<application>` |

Permissions are enriched using `DVM_PERMISSIONS` from `mobsf/StaticAnalyzer/views/android/kb/dvm_permissions.py`, which maps Android permission names to human-readable descriptions.

Sources: [mobsf/StaticAnalyzer/views/android/manifest_utils.py:170-]()

---

## Manifest Security Analysis

`manifest_analysis(app_dic, man_data_dic)` in `manifest_analysis.py` is the main security evaluation function. It traverses the DOM, evaluates attribute values against known-bad patterns, and populates a list of findings.

**Call Context**

This function is called from the APK, AAR, and source-zip analysis pipelines. It expects `app_dic` to already contain `manifest_parsed_xml` and `manifest_namespace` (populated by `get_parsed_manifest`).

**Diagram: manifest_analysis() Check Flow**

```mermaid
flowchart TD
    MA["manifest_analysis(app_dic, man_data_dic)"]

    subgraph "SDK Level Checks"
        SDK1["min_sdk < 26 → vulnerable_os_version"]
        SDK2["min_sdk < 29 → vulnerable_os_version2"]
    end

    subgraph "Application Tag Checks"
        CT["usesCleartextTraffic=true → clear_text_traffic"]
        DB["debuggable=true → app_is_debuggable"]
        BA["allowBackup=true → app_allowbackup"]
        NS["networkSecurityConfig set → has_network_security, triggers do_netsec"]
        TM["testOnly=true → app_in_test_mode"]
        DA["directBootAware=true → direct_boot_aware"]
    end

    subgraph "Component Checks per child node"
        EXP["exported=true → exported_* findings"]
        BROWSE["BROWSABLE category → get_browsable_activities()"]
        TAFF["taskAffinity set → task_affinity_set"]
        LM["launchMode singleTask/singleInstance → non_standard_launchmode"]
        TH1["singleTask + targetSdk < 28 → task_hijacking"]
        TH2["exported + targetSdk < 29 + conditions → task_hijacking2"]
        ASSETL["http/https scheme in browsable → assetlinks_check()"]
    end

    MA --> SDK1
    MA --> SDK2
    MA --> CT
    MA --> DB
    MA --> BA
    MA --> NS
    MA --> TM
    MA --> DA
    MA --> EXP
    MA --> BROWSE
    MA --> TAFF
    MA --> LM
    MA --> TH1
    MA --> TH2
    MA --> ASSETL
```

Sources: [mobsf/StaticAnalyzer/views/android/manifest_analysis.py:212-]()

### SDK Version Checks

The API level thresholds used are defined as module-level constants:

```
ANDROID_4_2_LEVEL = 17
ANDROID_5_0_LEVEL = 21
ANDROID_8_0_LEVEL = 26
ANDROID_9_0_LEVEL = 28
ANDROID_10_0_LEVEL = 29
```

`ANDROID_API_LEVEL_MAP` maps integer API levels (as strings) to human-readable version strings (e.g. `'26'` → `'8.0'`).

Sources: [mobsf/StaticAnalyzer/views/android/manifest_analysis.py:26-69]()

### Exported Component Analysis

For each child node of `<application>` (activity, activity-alias, service, receiver, provider), if `android:exported="true"`, the function checks:

1. Whether a `android:permission` attribute is set at the component level.
2. If a permission exists, whether it is defined in the manifest and what its `protectionLevel` is (`normal`, `dangerous`, `signature`, `signatureOrSystem`).
3. Whether a permission is set at the application level.

**Exported Finding IDs by Scenario**

| Scenario | Finding ID |
|---|---|
| No permission, no app-level permission | `explicitly_exported` |
| Permission defined, protection level `normal` | `exported_protected_permission_normal` |
| Permission defined, protection level `dangerous` | `exported_protected_permission_dangerous` |
| Permission defined, protection level `signature` | `exported_protected_permission_signature` |
| Permission defined, protection level `signatureOrSystem` | `exported_protected_permission_signatureorsystem` |
| Permission referenced but not defined in manifest | `exported_protected_permission_not_defined` |

Exported activities are collected in an `exported` list and counted in `exp_count` by component type: `act`, `ser`, `bro`, `cnt`.

Sources: [mobsf/StaticAnalyzer/views/android/manifest_analysis.py:376-535]()

### Task Hijacking (StrandHogg) Checks

Two task hijacking variants are checked:

| Variant | Condition | Finding ID |
|---|---|---|
| StrandHogg 1.0 | `targetSdk < 28` and `launchMode == singleTask` | `task_hijacking` |
| StrandHogg 2.0 | `targetSdk < 29` and `exported=true` and `launchMode != singleInstance` or `taskAffinity != ''` | `task_hijacking2` |

Sources: [mobsf/StaticAnalyzer/views/android/manifest_analysis.py:356-373]()

---

## Browsable Activities and App Link Verification

`get_browsable_activities(node, ns)` identifies activities with intent filters containing `android.intent.category.BROWSABLE`. For each such activity, it collects:

- `schemes`, `hosts`, `ports`, `paths`, `path_prefixs`, `path_patterns`, `mime_types`
- A `well_known` dict mapping `<scheme>://<host>/.well-known/assetlinks.json` URLs to their hosts

**Diagram: App Link Verification Flow**

```mermaid
flowchart LR
    G["get_browsable_activities(node, ns)"]
    W["well_known dict: url → host"]
    A["assetlinks_check(act_name, well_knowns)"]
    C["_check_url(host, w_url) via ThreadPoolExecutor"]
    R["HTTP GET /.well-known/assetlinks.json"]
    F["finding: well_known_assetlinks if status=False"]

    G --> W
    W --> A
    A --> C
    C --> R
    R -->|"2xx + sha256_cert_fingerprints"| F
    R -->|"redirect or error"| F
```

`assetlinks_check` uses a `ThreadPoolExecutor` for concurrent URL checks. HTTP-to-HTTPS upgrading is attempted automatically. Redirects (301/302) are logged as warnings without producing a finding.

The finding `well_known_assetlinks` is appended to `ret_list` for each host where the assetlinks JSON is absent or invalid.

Sources: [mobsf/StaticAnalyzer/views/android/manifest_analysis.py:79-142](), [mobsf/StaticAnalyzer/views/android/manifest_analysis.py:144-210]()

---

## Network Security Configuration Analysis

When `manifest_analysis` detects `android:networkSecurityConfig` on the `<application>` tag, it sets `do_netsec` to the config resource name (e.g. `@xml/network_security_config`). Downstream, this triggers the `network_security.analysis()` function.

### Reading the Config File

`read_netsec_config(checksum, app_dir, config, src_type)` resolves the config XML file path:

| Source type | Search path |
|---|---|
| `studio` | `<app_dir>/app/src/main/res/xml/<config>.xml` |
| APK | `<app_dir>/apktool_out/res/xml/<config>.xml` |

If the specified file doesn't exist, it falls back to any XML file in that directory whose stem contains `network_security`.

Sources: [mobsf/StaticAnalyzer/views/android/network_security.py:20-55]()

### Security Checks in `analysis()`

`analysis(checksum, app_dir, config, is_debuggable, src_type)` parses the config XML and evaluates each element. The severity constants used are `HIGH`, `WARNING`, `INFO`, and `SECURE`.

**Diagram: Network Security Config Check Elements**

```mermaid
flowchart TD
    NSC["network_security_config XML"]
    BC["<base-config>"]
    DC["<domain-config>"]
    DO["<debug-overrides>"]

    BC --> CT["cleartextTrafficPermitted=true → HIGH"]
    BC --> TA["<trust-anchors> with user certs → WARNING"]
    BC --> STA["<trust-anchors> with system only → SECURE / INFO"]

    DC --> DCT["domain cleartext → HIGH"]
    DC --> DTA["domain user trust anchor → WARNING"]

    DO --> DOA["debug-overrides present → INFO (when debuggable)"]
    DO --> DOHT["debug user certs → WARNING"]
```

Sources: [mobsf/StaticAnalyzer/views/android/network_security.py:58-]()

The `analysis()` function returns a list of findings, each with severity, description, and which domain/scope it applies to. This list is stored as `network_security` in the result dict passed back from `manifest_analysis`.

---

## Output Structure

`manifest_analysis()` returns a dict with the following keys:

| Key | Type | Description |
|---|---|---|
| `manifest_anal` | list | Each entry is a resolved finding from `android_manifest_desc` keyed by finding ID |
| `exported_act` | list | Names of exported activities (for dynamic testing) |
| `exported_cnt` | dict | `{exported_activities, exported_services, exported_receivers, exported_providers}` |
| `browsable_activities` | dict | Activity name → `{schemes, hosts, ports, paths, ..., well_known}` |
| `permissions` | dict | Permission name → protection level string |
| `network_security` | list | Findings from `network_security.analysis()` |

Finding text is resolved through `android_manifest_desc` imported from `mobsf/StaticAnalyzer/views/android/kb/android_manifest_desc.py`. Each finding ID maps to a structured description entry.

Sources: [mobsf/StaticAnalyzer/views/android/manifest_analysis.py:212-240](), [mobsf/StaticAnalyzer/views/android/manifest_analysis.py:1-23]()

---

## Integration with the Android Static Analysis Pipeline

**Diagram: How Manifest Analysis Fits Into the Android Pipeline**

```mermaid
flowchart TD
    SA["static_analyzer() in static_analyzer.py"]
    APK["apk_analysis() in apk.py"]
    GPM["get_parsed_manifest(app_dic)"]
    EMD["extract_manifest_data(app_dic) → man_data_dic"]
    MA["manifest_analysis(app_dic, man_data_dic) → man_an_dic"]
    NSC["network_security.analysis() called internally by manifest_analysis"]
    DB["StaticAnalyzerAndroid model saved via db_interaction"]

    SA --> APK
    APK --> GPM
    GPM --> EMD
    EMD --> MA
    MA --> NSC
    MA --> DB
```

The same pipeline applies to AAR files via `aar_analysis()` in `mobsf/StaticAnalyzer/views/android/jar_aar.py`. For JAR files, no manifest is present and `man_data_dic` is populated with empty defaults.

Sources: [mobsf/StaticAnalyzer/views/android/static_analyzer.py:50-133](), [mobsf/StaticAnalyzer/views/android/jar_aar.py:67-115]()

---

## Permission Analysis

Permissions declared with `<permission>` in the manifest are collected into `permission_dict` mapping names to protection levels. Numeric protection level hex values are normalized:

| Hex value | Normalized string |
|---|---|
| `0x00000000` | `normal` |
| `0x00000001` | `dangerous` |
| `0x00000002` | `signature` |
| `0x00000003` | `signatureOrSystem` |

Permissions declared via `<uses-permission>` go into `man_data_dic['perm']` and are enriched with descriptions from `DVM_PERMISSIONS`. For malware permission checking, the `perm` dict is separately passed to `permissions.check_malware_permission()` (see [2.4](#2.4)).

Sources: [mobsf/StaticAnalyzer/views/android/manifest_analysis.py:239-258](), [mobsf/StaticAnalyzer/views/android/manifest_utils.py:19-20]()

---

