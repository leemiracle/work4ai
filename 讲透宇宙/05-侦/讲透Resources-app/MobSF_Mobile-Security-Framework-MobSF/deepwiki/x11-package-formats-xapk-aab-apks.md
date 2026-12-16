<!-- source: DeepWiki mcp.deepwiki.com · repo MobSF/Mobile-Security-Framework-MobSF · extra page Package Formats (XAPK, AAB, APKS) · fetched 2026-11-16 -->

# Package Formats (XAPK, AAB, APKS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/DynamicAnalyzer/views/common/device.py](mobsf/DynamicAnalyzer/views/common/device.py)
- [mobsf/DynamicAnalyzer/views/common/frida/views.py](mobsf/DynamicAnalyzer/views/common/frida/views.py)
- [mobsf/StaticAnalyzer/forms.py](mobsf/StaticAnalyzer/forms.py)
- [mobsf/StaticAnalyzer/views/android/cert_analysis.py](mobsf/StaticAnalyzer/views/android/cert_analysis.py)
- [mobsf/StaticAnalyzer/views/android/jar_aar.py](mobsf/StaticAnalyzer/views/android/jar_aar.py)
- [mobsf/StaticAnalyzer/views/android/manifest_utils.py](mobsf/StaticAnalyzer/views/android/manifest_utils.py)
- [mobsf/StaticAnalyzer/views/android/static_analyzer.py](mobsf/StaticAnalyzer/views/android/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/android/views/view_source.py](mobsf/StaticAnalyzer/views/android/views/view_source.py)
- [mobsf/StaticAnalyzer/views/android/xapk.py](mobsf/StaticAnalyzer/views/android/xapk.py)
- [mobsf/StaticAnalyzer/views/ios/binary_analysis.py](mobsf/StaticAnalyzer/views/ios/binary_analysis.py)
- [mobsf/StaticAnalyzer/views/ios/static_analyzer.py](mobsf/StaticAnalyzer/views/ios/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/ios/views/view_source.py](mobsf/StaticAnalyzer/views/ios/views/view_source.py)
- [mobsf/StaticAnalyzer/views/windows/windows.py](mobsf/StaticAnalyzer/views/windows/windows.py)
- [mobsf/templates/base/base_layout.html](mobsf/templates/base/base_layout.html)
- [mobsf/templates/general/home.html](mobsf/templates/general/home.html)

</details>



## Purpose and Scope

This page documents how MobSF preprocesses three non-standard Android package formats — **XAPK**, **APKS** (split APKs), and **AAB** (Android App Bundle) — before routing them into the standard APK analysis pipeline.

All three formats are converted to a single `.apk` file as an intermediate step. After conversion, analysis proceeds identically to a directly uploaded APK file. For documentation of what happens after that conversion (APK parsing, manifest analysis, code analysis), see:

- APK processing: [2.1.1](#2.1.1)
- Manifest analysis: [2.1.2](#2.1.2)
- Code analysis and SAST: [2.1.4](#2.1.4)

For the overall Android static analysis entry point and how file types are routed, see [2.1](#2.1).

---

## Where Format Preprocessing Fits

The `static_analyzer()` function in [mobsf/StaticAnalyzer/views/android/static_analyzer.py]() is the entry point for all Android scans. It reads the file type from `RecentScansDB` and dispatches to a format-specific handler before proceeding to APK analysis.

**Format routing diagram — `static_analyzer()` entry point**

```mermaid
flowchart TD
    A["static_analyzer(request, checksum)"] --> B{"typ from RecentScansDB"}
    B -->|"xapk"| C["handle_xapk(app_dic)"]
    B -->|"apks"| D["handle_split_apk(app_dic)"]
    B -->|"aab"| E["handle_aab(app_dic)"]
    B -->|"apk"| F["apk_analysis()"]
    C -->|"typ = 'apk'"| F
    D -->|"typ = 'apk'"| F
    E -->|"typ = 'apk'"| F
    C -->|"False"| ERR["raise Exception('Invalid XAPK File')"]
    D -->|"None"| ERR2["raise Exception('Invalid Split APK File')"]
    E -->|"None"| ERR3["raise Exception('Invalid AAB File')"]
```

Sources: [mobsf/StaticAnalyzer/views/android/static_analyzer.py:95-113]()

---

## Handler Functions

All three handler functions live in a single module:

**`mobsf/StaticAnalyzer/views/android/xapk.py`**

| Function | Input format | Output |
|---|---|---|
| `handle_xapk(app_dic)` | `.xapk` | `{checksum}.apk` (base APK) |
| `handle_split_apk(app_dic)` | `.apks` | `{checksum}.apk` (base APK) |
| `handle_aab(app_dic)` | `.aab` | `{checksum}.apk` (universal APK) |

All functions return `True` on success, `False` or `None` on failure.

Sources: [mobsf/StaticAnalyzer/views/android/xapk.py:1-127]()

---

## XAPK Processing (`handle_xapk`)

An XAPK is a zip archive that bundles multiple APKs along with a `manifest.json` descriptor.

**Processing steps:**

1. Unzip `{checksum}.xapk` into the app directory using `unzip()`.
2. Assert `manifest.json` is present in the extracted file list.
3. Parse `manifest.json` and extract the `split_apks` array.
4. Locate the entry where `id == 'base'`.
5. Validate the base APK path using `is_safe_path()` (path traversal guard).
6. Move the base APK to `{checksum}.apk`.

**`manifest.json` structure (relevant fields):**

```json
{
  "split_apks": [
    { "id": "base", "file": "base.apk" },
    { "id": "config.arm64_v8a", "file": "config.arm64_v8a.apk" }
  ]
}
```

Only the `base` entry is used. All other split APKs (architecture configs, density configs, etc.) are discarded.

**Sequence diagram — XAPK extraction**

```mermaid
sequenceDiagram
    participant SA as "static_analyzer()"
    participant HX as "handle_xapk(app_dic)"
    participant FS as "File System"
    SA->>HX: "call with app_dic"
    HX->>FS: "unzip({checksum}.xapk)"
    FS-->>HX: "file list"
    HX->>FS: "read manifest.json"
    FS-->>HX: "split_apks list"
    HX->>HX: "find id=='base'"
    HX->>FS: "is_safe_path() check"
    HX->>FS: "move base APK → {checksum}.apk"
    HX-->>SA: "True"
    SA->>SA: "typ = 'apk'"
```

Sources: [mobsf/StaticAnalyzer/views/android/xapk.py:22-51]()

---

## Split APK Processing (`handle_split_apk`)

`.apks` files are zip archives produced by tools like `bundletool` and contain multiple APK files split by ABI, density, and language. MobSF extracts only the base APK for analysis.

**Processing steps:**

1. Check if `AndroidManifest.xml` already exists in the app directory (indicates a prior extraction; return `True` immediately).
2. Unzip `{checksum}.apks` into the app directory using `unzip()`.
3. Iterate through extracted files looking for a base APK using this priority:
   - First match: filename ending in `base.apk`.
   - Fallback: any `.apk` file whose name does **not** contain `config.` (case-insensitive).
4. Validate path using `is_safe_path()`.
5. Move the matched file to `{checksum}.apk`.

**APK selection logic:**

```
for apk in extracted_files:
    if apk.endswith('base.apk') and safe_path → use this
    elif 'config.' not in apk.lower() and apk.endswith('.apk') and safe_path → use this
```

The `config.` prefix convention is how Android split APK sets name their non-base modules (e.g., `config.arm64_v8a.apk`, `config.xhdpi.apk`).

Sources: [mobsf/StaticAnalyzer/views/android/xapk.py:54-73]()

---

## AAB Processing (`handle_aab`)

An Android App Bundle (`.aab`) is Google's publishing format. It cannot be installed or analyzed directly as an APK. MobSF uses **bundletool** to convert it to a universal APK.

**Processing steps:**

1. Check if `AndroidManifest.xml` already exists (skip if prior conversion completed).
2. Locate the bundletool JAR:
   - If `settings.BUNDLE_TOOL` is set and the file exists, use that path.
   - Otherwise, fall back to `tools/bundletool-all-1.17.2.jar`.
3. Run bundletool with `--mode=universal` to produce a `{checksum}.apks` archive containing a single `universal.apk`.
4. Unzip the `.apks` archive.
5. Move `universal.apk` to `{checksum}.apk`.
6. Delete the intermediate `.apks` file.

**bundletool invocation:**

```
java -jar bundletool-all-1.17.2.jar build-apks \
    --bundle={checksum}.aab \
    --output={checksum}.apks \
    --mode=universal
```

The subprocess has a 300-second timeout. If it expires, a `subprocess.TimeoutExpired` exception is caught and logged, and the function returns `None`.

**Sequence diagram — AAB to APK conversion**

```mermaid
sequenceDiagram
    participant SA as "static_analyzer()"
    participant HA as "handle_aab(app_dic)"
    participant BT as "bundletool (subprocess)"
    participant FS as "File System"
    SA->>HA: "call with app_dic"
    HA->>FS: "check AndroidManifest.xml exists?"
    alt "already converted"
        HA-->>SA: "True"
    else "needs conversion"
        HA->>HA: "resolve bundletool path"
        HA->>BT: "java -jar bundletool build-apks --mode=universal"
        BT-->>FS: "write {checksum}.apks"
        HA->>FS: "unzip {checksum}.apks"
        FS-->>HA: "universal.apk in file list"
        HA->>FS: "is_safe_path() check"
        HA->>FS: "move universal.apk → {checksum}.apk"
        HA->>FS: "delete {checksum}.apks"
        HA-->>SA: "True"
    end
    SA->>SA: "typ = 'apk'"
```

Sources: [mobsf/StaticAnalyzer/views/android/xapk.py:76-127]()

---

## Bundletool Configuration

| Setting | Description | Default |
|---|---|---|
| `settings.BUNDLE_TOOL` | Optional path to a custom bundletool JAR | Not set |
| fallback path | `{tools_dir}/bundletool-all-1.17.2.jar` | Bundled in repo |

The `tools_dir` is resolved as `{BASE_DIR}/StaticAnalyzer/tools/` inside `static_analyzer()`.

Sources: [mobsf/StaticAnalyzer/views/android/xapk.py:91-97](), [mobsf/StaticAnalyzer/views/android/static_analyzer.py:90-91]()

---

## Idempotency / Re-scan Behavior

Both `handle_split_apk` and `handle_aab` include an early-exit check: if `AndroidManifest.xml` already exists in the app directory, they return `True` immediately without re-extracting. This avoids redundant work when a re-scan is triggered on an already-processed file.

`handle_xapk` does not include this shortcut; it re-extracts the XAPK on every call (the move operation is idempotent because the destination file is overwritten).

Sources: [mobsf/StaticAnalyzer/views/android/xapk.py:59-61](), [mobsf/StaticAnalyzer/views/android/xapk.py:85-87]()

---

## Security: Path Traversal Protection

All three handlers call `is_safe_path()` from `mobsf.MobSF.utils` before moving any extracted file. This guards against a malicious archive that contains a file path like `../../etc/passwd` as a split APK filename. If the path check fails, the handler skips that entry.

Sources: [mobsf/StaticAnalyzer/views/android/xapk.py:48](), [mobsf/StaticAnalyzer/views/android/xapk.py:64](), [mobsf/StaticAnalyzer/views/android/xapk.py:112]()

---

## Module and Import Map

**Code entity relationships for the format handling subsystem**

```mermaid
graph TD
    SA["static_analyzer.py\nstatic_analyzer()"] -->|"imports"| XA["xapk.py"]
    XA -->|"handle_xapk()"| HX["handle_xapk"]
    XA -->|"handle_split_apk()"| HS["handle_split_apk"]
    XA -->|"handle_aab()"| HA["handle_aab"]
    XA -->|"uses"| SHF["shared_func.py\nunzip()"]
    XA -->|"uses"| UTIL["utils.py\nappend_scan_status()\nfind_java_binary()\nis_file_exists()\nis_safe_path()"]
    XA -->|"uses"| BT["bundletool JAR\n(subprocess)"]
    SA -->|"on success"| APK["apk.py\napk_analysis()"]
```

Sources: [mobsf/StaticAnalyzer/views/android/xapk.py:1-18](), [mobsf/StaticAnalyzer/views/android/static_analyzer.py:22-26]()

---

