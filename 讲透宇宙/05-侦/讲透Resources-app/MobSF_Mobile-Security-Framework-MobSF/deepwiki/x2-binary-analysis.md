<!-- source: DeepWiki mcp.deepwiki.com · repo MobSF/Mobile-Security-Framework-MobSF · extra page Binary Analysis · fetched 2026-11-16 -->

# Binary Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSES/backsmali.txt](LICENSES/backsmali.txt)
- [mobsf/DynamicAnalyzer/views/common/device.py](mobsf/DynamicAnalyzer/views/common/device.py)
- [mobsf/DynamicAnalyzer/views/common/frida/views.py](mobsf/DynamicAnalyzer/views/common/frida/views.py)
- [mobsf/MalwareAnalyzer/views/Trackers.py](mobsf/MalwareAnalyzer/views/Trackers.py)
- [mobsf/StaticAnalyzer/forms.py](mobsf/StaticAnalyzer/forms.py)
- [mobsf/StaticAnalyzer/tools/baksmali-3.0.8-dev-fat.jar](mobsf/StaticAnalyzer/tools/baksmali-3.0.8-dev-fat.jar)
- [mobsf/StaticAnalyzer/views/android/converter.py](mobsf/StaticAnalyzer/views/android/converter.py)
- [mobsf/StaticAnalyzer/views/android/views/view_source.py](mobsf/StaticAnalyzer/views/android/views/view_source.py)
- [mobsf/StaticAnalyzer/views/android/xapk.py](mobsf/StaticAnalyzer/views/android/xapk.py)
- [mobsf/StaticAnalyzer/views/ios/binary_analysis.py](mobsf/StaticAnalyzer/views/ios/binary_analysis.py)
- [mobsf/StaticAnalyzer/views/ios/plist_analysis.py](mobsf/StaticAnalyzer/views/ios/plist_analysis.py)
- [mobsf/StaticAnalyzer/views/ios/views/view_source.py](mobsf/StaticAnalyzer/views/ios/views/view_source.py)

</details>



## Purpose and Scope

This document describes the iOS binary analysis subsystem within MobSF's static analysis engine. Binary analysis examines Mach-O executables extracted from IPA files to identify security features, extract symbols and libraries, detect the programming language (Swift vs Objective-C), perform class dumping, and apply pattern-based security rules.

For iOS package extraction and orchestration, see page 2.2.1. For Info.plist and entitlements analysis, see page 2.2.2. For overall iOS static analysis workflow, see page 2.2.

## Binary Analysis Workflow

The binary analysis process is orchestrated by the `binary_analysis()` function in [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:78-146]().

```mermaid
flowchart TD
    Start["binary_analysis()"] --> LocateApp["Locate .app directory\nPath(src).glob('**/*.app')"]
    LocateApp --> FindBin["Resolve executable name\ndot_app_path.stem or executable_name"]
    FindBin --> CheckExists{"Binary file\nexists?"}

    CheckExists -->|No| SkipAnalysis["Log warning\nappend_scan_status()\nReturn empty bin_dict"]
    CheckExists -->|Yes| MachoAnalysis["ipa_macho_analysis(bin_path)\nMachOChecksec"]

    MachoAnalysis --> GetBinInfo["get_bin_info(bin_path)\nmacholib.MachO"]
    GetBinInfo --> DetectType["detect_bin_type(libraries)\nSwift vs Objective-C"]
    DetectType --> ClassDump["get_class_dump()\nclassdump module"]
    ClassDump --> RuleMatcher["binary_rule_matcher()\nbinary_rule_matcher module"]
    RuleMatcher --> Strings["strings_on_binary()\nbinary.strings module"]
    Strings --> BuildDict["Populate bin_dict\nchecksec, libraries,\nbin_code_analysis, strings"]
    BuildDict --> Return["Return bin_dict"]
    SkipAnalysis --> Return
```
</thinking>

Sources: [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:78-146]()

**Sources:** [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:78-146]()

## Mach-O Binary Processing

The `ipa_macho_analysis()` function at [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:58-75]() orchestrates Mach-O analysis by instantiating `MachOChecksec` (from `mobsf.StaticAnalyzer.views.common.binary.lib_analysis`) on the located binary. It calls three methods in sequence — `checksec()`, `get_symbols()`, and `get_libraries()` — and returns their results under fixed keys in a dictionary.

The function returns three key data structures:

| Key | Type | Description |
|-----|------|-------------|
| `checksec` | `dict` | Security feature flags |
| `symbols` | `list` | Exported symbols from the binary |
| `libraries` | `list` | Linked dynamic libraries (`.dylib`) |

The following diagram shows the module-level relationships involved in binary analysis:

**Module and Class Dependencies**

```mermaid
graph LR
    BA["binary_analysis.py"] --> MachOChecksec["MachOChecksec\ncommon/binary/lib_analysis.py"]
    BA --> get_class_dump["get_class_dump()\nios/classdump.py"]
    BA --> strings_on_binary["strings_on_binary()\ncommon/binary/strings.py"]
    BA --> binary_rule_matcher["binary_rule_matcher()\nios/binary_rule_matcher.py"]
    BA --> MachO["MachO\nmacholib.MachO"]
    BA --> CPU_TYPE_NAMES["CPU_TYPE_NAMES\nmacholib.mach_o"]

    MachOChecksec --> checksec["checksec()"]
    MachOChecksec --> get_symbols["get_symbols()"]
    MachOChecksec --> get_libraries["get_libraries()"]
```

Sources: [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:1-27](), [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:58-75]()

## Binary Information Extraction

The `get_bin_info()` function at [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:39-55]() uses `macholib.MachO` and `macholib.mach_o` to extract architecture and endianness information from the Mach-O header. It iterates over headers in the binary and reads the magic value, CPU type, and CPU subtype fields.

| `bin_info` Key | Description | Source |
|---|---|---|
| `endian` | Byte order (little/big endian) | `header.endian` |
| `bit` | Architecture width (`'32-bit'` or `'64-bit'`) | Checked against `MH_MAGIC_64` / `MH_CIGAM_64` magic values |
| `arch` | CPU architecture name | `CPU_TYPE_NAMES.get(header.header.cputype)` |
| `subarch` | CPU subtype | `get_cpu_subtype(cputype, cpusubtype)` |

Magic value mapping used for `bit` detection:
- `MH_MAGIC_64` or `MH_CIGAM_64` → `'64-bit'`
- Any other magic → `'32-bit'`

Sources: [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:39-55](), [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:8-9]()

## Checksec Security Analysis

The `MachOChecksec` class (imported from `mobsf.StaticAnalyzer.views.common.binary.lib_analysis` at [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:15-17]()) performs security feature detection on Mach-O binaries. It is instantiated with the path to the binary and exposes three methods called from `ipa_macho_analysis()`.

**MachOChecksec Methods and Outputs**

```mermaid
graph LR
    Binary["Mach-O binary file"] --> CS["MachOChecksec(binary)\nlib_analysis.py"]
    CS --> checksec_m["checksec()"]
    CS --> get_symbols_m["get_symbols()"]
    CS --> get_libraries_m["get_libraries()"]

    checksec_m --> PIE["PIE\nASLR support"]
    checksec_m --> NX["NX\nno-execute stack/heap"]
    checksec_m --> StackCanary["Stack Canary\nbuffer overflow protection"]
    checksec_m --> ARC["ARC\nmemory management"]
    checksec_m --> Encryption["Encryption\nApp Store encryption"]

    get_symbols_m --> SymbolList["list of exported symbols"]
    get_libraries_m --> LibraryList["list of linked .dylib paths"]
```

Security features detected by `checksec()`:

| Feature | Security Purpose |
|---|---|
| PIE (Position Independent Executable) | Enables ASLR |
| NX (No-Execute) | Prevents code execution on stack/heap |
| Stack Canary | Buffer overflow protection |
| ARC (Automatic Reference Counting) | Memory management security |
| Encryption | App Store encryption status |

Sources: [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:15-17](), [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:58-75]()

## Binary Type Detection

The `detect_bin_type()` function at [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:31-36]() determines the primary programming language by inspecting the list of linked libraries returned by `get_libraries()`. It searches the library paths for the string `'libswiftCore.dylib'`:

- If found → returns `'Swift'`
- Otherwise → returns `'Objective C'`

This classification is passed to `get_class_dump()` and influences how class header extraction is performed downstream.

Sources: [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:31-36](), [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:123-124]()

## Class Dumping

The `get_class_dump()` function (imported from `mobsf.StaticAnalyzer.views.ios.classdump` at [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:12-14]()) extracts class headers from the binary. It is called at [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:124-129]() with the following arguments:

| Parameter | Description |
|---|---|
| `checksum` | MD5 hash of the IPA — used for scan status updates |
| `tools_dir` | Path to MobSF tools directory |
| `bin_path` | `Path` object to the Mach-O executable |
| `app_dir` | Application analysis working directory |
| `bin_type` | `'Swift'` or `'Objective C'` from `detect_bin_type()` |

The output is class dump text containing Objective-C/Swift class declarations, method signatures, and properties. This text is subsequently passed to `binary_rule_matcher()` for pattern-based security analysis.

Sources: [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:12-14](), [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:124-129]()

## String Extraction

The `strings_on_binary()` function (imported from `mobsf.StaticAnalyzer.views.common.binary.strings` at [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:18-20]()) is called with the binary path at [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:139-140](). Its output is stored in `bin_dict['strings']` as a list of human-readable strings extracted from the Mach-O binary.

These strings are surfaced in the report and may indicate:
- Hardcoded credentials or API keys
- Embedded URLs or endpoints
- File system paths
- Debug or error messages

Sources: [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:18-20](), [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:139-140]()

## Binary Rule Matching

The `binary_rule_matcher()` function (imported from `mobsf.StaticAnalyzer.views.ios.binary_rule_matcher` at [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:21-23]()) is called at [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:130-133](). It mutates the `binary_findings` dictionary in-place and does not return a value.

| Argument | Description |
|---|---|
| `checksum` | Scan identifier used by `append_scan_status()` |
| `binary_findings` | Empty `dict` populated with security findings |
| `macho['symbols']` | Exported symbols from `MachOChecksec.get_symbols()` |
| `classdump` | Class header text from `get_class_dump()` |

The rule matcher scans both inputs for security-sensitive patterns:
- **Exported symbols**: Identifies dangerous APIs, debug functions, and insecure cryptography usage
- **Class dump text**: Detects insecure configurations and security bypass patterns

The populated `binary_findings` dict is stored in `bin_dict['bin_code_analysis']` and included in the final report. See page 2.2.4 for the rule file structures that define these patterns.

Sources: [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:21-23](), [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:130-136]()

## Binary Analysis Data Structure

The `binary_analysis()` function returns a `bin_dict` dictionary. The dictionary is initialized with empty/default values at [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:80-88]() and populated as each sub-analysis step succeeds.

**`bin_dict` structure returned by `binary_analysis()`**

```mermaid
graph TD
    bin_dict["bin_dict"] --> checksec["checksec: dict\nfrom MachOChecksec.checksec()"]
    bin_dict --> libraries["libraries: list\nfrom MachOChecksec.get_libraries()"]
    bin_dict --> bin_code_analysis["bin_code_analysis: dict\nfrom binary_rule_matcher()"]
    bin_dict --> strings["strings: list\nfrom strings_on_binary()"]
    bin_dict --> bin_info["bin_info: dict\nfrom get_bin_info()"]
    bin_dict --> bin_type["bin_type: str\nfrom detect_bin_type()"]
    bin_dict --> bin_path["bin_path: Path\nexecutable location"]

    bin_info --> endian["endian"]
    bin_info --> bit["bit: '32-bit' or '64-bit'"]
    bin_info --> arch["arch: CPU type name"]
    bin_info --> subarch["subarch: CPU subtype"]
```

The dictionary is returned with empty defaults when:

| Condition | Location |
|---|---|
| `.app` directory not found | [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:97-99]() |
| Binary executable file missing | [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:114-119]() |
| Unhandled exception during analysis | [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:142-145]() |

Sources: [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:80-88](), [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:134-141]()

## Error Handling and Status Updates

The binary analysis process calls `append_scan_status()` (from `mobsf.MobSF.utils`) at key points to record progress in the scan log.

| Event | Message | Location |
|---|---|---|
| Analysis start | `'Starting Binary Analysis'` | [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:91-93]() |
| No `.app` directory | Warning logged, no status update | [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:98]() |
| Binary file not found | `'Skipping binary analysis'` with path detail | [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:115-119]() |
| Unhandled exception | `'Failed to run IPA Binary Analysis'` with `repr(exp)` | [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:143-145]() |

In all failure cases, the function returns the `bin_dict` initialized at the start of the function (empty defaults), so the caller always receives a dictionary with the expected keys.

Sources: [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:89-146]()

## Integration with iOS Static Analysis

Binary analysis is invoked as part of the broader iOS static analysis pipeline. The results are aggregated with:
- Plist analysis findings
- Entitlements evaluation
- Code analysis results
- Firebase configuration checks

The `bin_dict` returned by `binary_analysis()` is stored in the database and used to generate the final iOS static analysis report.

**Sources:** [mobsf/StaticAnalyzer/views/ios/binary_analysis.py:78-146]()

---

