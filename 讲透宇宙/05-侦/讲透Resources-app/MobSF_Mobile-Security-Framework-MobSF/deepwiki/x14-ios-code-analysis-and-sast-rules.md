<!-- source: DeepWiki mcp.deepwiki.com · repo MobSF/Mobile-Security-Framework-MobSF · extra page iOS Code Analysis and SAST Rules · fetched 2026-11-16 -->

# iOS Code Analysis and SAST Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py](mobsf/MalwareAnalyzer/views/MalwareDomainCheck.py)
- [mobsf/StaticAnalyzer/models.py](mobsf/StaticAnalyzer/models.py)
- [mobsf/StaticAnalyzer/views/android/code_analysis.py](mobsf/StaticAnalyzer/views/android/code_analysis.py)
- [mobsf/StaticAnalyzer/views/android/db_interaction.py](mobsf/StaticAnalyzer/views/android/db_interaction.py)
- [mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml](mobsf/StaticAnalyzer/views/android/rules/android_niap.yaml)
- [mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml](mobsf/StaticAnalyzer/views/android/rules/android_rules.yaml)
- [mobsf/StaticAnalyzer/views/android/so.py](mobsf/StaticAnalyzer/views/android/so.py)
- [mobsf/StaticAnalyzer/views/common/appsec.py](mobsf/StaticAnalyzer/views/common/appsec.py)
- [mobsf/StaticAnalyzer/views/ios/db_interaction.py](mobsf/StaticAnalyzer/views/ios/db_interaction.py)
- [mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml](mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml)
- [mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml](mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml)
- [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml](mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml)
- [mobsf/install/windows/setup.py](mobsf/install/windows/setup.py)
- [mobsf/templates/pdf/android_report.html](mobsf/templates/pdf/android_report.html)
- [mobsf/templates/pdf/ios_report.html](mobsf/templates/pdf/ios_report.html)
- [mobsf/templates/static_analysis/android_binary_analysis.html](mobsf/templates/static_analysis/android_binary_analysis.html)
- [mobsf/templates/static_analysis/android_source_analysis.html](mobsf/templates/static_analysis/android_source_analysis.html)
- [mobsf/templates/static_analysis/ios_binary_analysis.html](mobsf/templates/static_analysis/ios_binary_analysis.html)
- [mobsf/templates/static_analysis/ios_source_analysis.html](mobsf/templates/static_analysis/ios_source_analysis.html)

</details>



## Purpose and Scope

This page documents the iOS static code analysis (SAST) engine: the three YAML rule files that drive it, how they are structured, how findings are produced, and how they are stored and surfaced in the report. It covers analysis of Swift source files, Objective-C source files, and iOS API usage pattern detection.

This page is limited to source-level and extracted-code analysis. For the binary-level security checks performed on MachO binaries (checksec, symbol extraction, binary rule matching), see [Binary Analysis](#2.2.3). For plist and ATS analysis, see [Plist and Configuration Analysis](#2.2.2). For the overall iOS analysis orchestration, see [iOS Static Analysis](#2.2).

---

## How iOS Code Analysis Fits Into the Pipeline

**iOS Code Analysis Flow**

```mermaid
flowchart TD
    ipa_analysis["ipa_analysis()"]
    zip_analysis["zip source analysis"]
    sast_engine["SastEngine"]
    swift_rules["swift_rules.yaml"]
    objc_rules["objective_c_rules.yaml"]
    ios_apis["ios_apis.yaml"]
    CODE_ANALYSIS["StaticAnalyzerIOS.CODE_ANALYSIS"]
    IOS_API["StaticAnalyzerIOS.IOS_API"]
    report_ctx["get_context_from_analysis()"]
    ui_src["ios_source_analysis.html"]
    ui_bin["ios_binary_analysis.html"]

    ipa_analysis --> sast_engine
    zip_analysis --> sast_engine
    sast_engine --> |".swift files"| swift_rules
    sast_engine --> |".m files"| objc_rules
    sast_engine --> |"API scan"| ios_apis
    swift_rules --> CODE_ANALYSIS
    objc_rules --> CODE_ANALYSIS
    ios_apis --> IOS_API
    CODE_ANALYSIS --> report_ctx
    IOS_API --> report_ctx
    report_ctx --> ui_src
    report_ctx --> ui_bin
```

Sources: [mobsf/StaticAnalyzer/views/ios/db_interaction.py:84-160](), [mobsf/StaticAnalyzer/models.py:88-130](), [mobsf/templates/static_analysis/ios_source_analysis.html:79-122](), [mobsf/templates/static_analysis/ios_binary_analysis.html:100-107]()

---

## Rule Files

iOS code analysis uses three YAML rule files, all located in `mobsf/StaticAnalyzer/views/ios/rules/`.

| File | Purpose | Applied To |
|---|---|---|
| `swift_rules.yaml` | Vulnerability detection in Swift source | `.swift` files |
| `objective_c_rules.yaml` | Vulnerability detection in Objective-C source | `.m` files |
| `ios_apis.yaml` | API usage pattern detection | All iOS source files |

Sources: [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml:1-10](), [mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml:1-10](), [mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml:1-10]()

---

## SAST Rule Structure (`swift_rules.yaml` and `objective_c_rules.yaml`)

Each entry in the vulnerability rule files follows this schema:

```yaml
- id: <unique_rule_id>
  message: <human-readable finding description>
  input_case: exact | lower
  pattern: <regex string> | [list of regex strings]
  severity: high | warning | info | good
  type: Regex | RegexOr | RegexAnd | RegexAndOr
  metadata:
    cvss: <float>
    cwe: <cwe-id or ''>
    masvs: <masvs-id>
    owasp-mobile: <owasp-id or ''>
    ref: <optional documentation URL>
```

### Field Definitions

| Field | Description |
|---|---|
| `id` | Unique string identifier for suppression and deduplication |
| `message` | The finding title displayed in the report |
| `input_case` | `exact` uses the file content as-is; `lower` lowercases it before matching |
| `pattern` | Regex string, or a list of regexes (semantics depend on `type`) |
| `severity` | `high` / `warning` / `info` / `good` — `good` indicates a positive security control |
| `type` | Controls how multiple patterns in `pattern` are combined (see below) |
| `metadata.cvss` | CVSS score used in security scoring |
| `metadata.cwe` | Associated CWE identifier |
| `metadata.masvs` | OWASP MASVS control reference |
| `metadata.owasp-mobile` | OWASP Mobile Top 10 reference |

### Rule Types

| Type | Match Logic |
|---|---|
| `Regex` | Single pattern; matches if the regex is found anywhere in the file |
| `RegexOr` | List of patterns; matches if **any** pattern is found |
| `RegexAnd` | List of patterns; matches only if **all** patterns are found in the same file |
| `RegexAndOr` | First element must match AND at least one element from the second list must match |

Sources: [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml:1-52](), [mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml:1-55]()

---

## Vulnerability Rules Catalog

Both `swift_rules.yaml` and `objective_c_rules.yaml` define the same set of rule IDs, with patterns tuned for their respective language syntax.

### Shared Rules (Swift and Objective-C)

| Rule ID | Severity | Type | CWE | Description |
|---|---|---|---|---|
| `ios_ip_disclosure` | warning | `Regex` | CWE-200 | IP address literals hardcoded in source |
| `ios_hardcoded_info` | high | `Regex` | CWE-312 | Hardcoded passwords, keys, secrets |
| `ios_sqlite` | info | `RegexOr` | — | SQLite API usage (`sqlite3_exec`, `sqlite3_finalize`) |
| `ios_load_html_string` | warning | `RegexAnd` | CWE-95 | `loadHTMLString` + `webView` — JavaScript injection risk |
| `ios_jailbreak_detect` | good | `RegexOr` | — | Known jailbreak artifact path checks |

### Additional Objective-C Rules

| Rule ID | Severity | Type | CWE | Description |
|---|---|---|---|---|
| `ios_banned_api` | high | `Regex` | CWE-676 | Unsafe C functions: `strcpy`, `memcpy`, `strcat`, `sprintf`, `gets` |
| `ios_self_signed_ssl` | high | `Regex` | CWE-295 | `kCFStreamSSLAllowsAnyRoot`, `allowInvalidCertificates=YES`, etc. |
| `ios_webview_ignore_ssl` | high | `Regex` | CWE-295 | UIWebView configured to accept any HTTPS certificate |
| `ios_app_logging` | info | `Regex` | CWE-532 | `NSLog(`, `NSAssert(`, `fprintf(` |
| `ios_clipboard_listen` | warning | `Regex` | — | `UIPasteboardChangedNotification`, `generalPasteboard].string` |
| `ios_temp_dir` | warning | `Regex` | — | Untrusted input to `NSTemporaryDirectory()` (path traversal) |

> **Note:** The Swift rules file contains additional rules beyond those shown in the truncated view above. Both files are substantially longer and cover additional vulnerability categories consistent with the Objective-C set.

Sources: [mobsf/StaticAnalyzer/views/ios/rules/objective_c_rules.yaml:1-182](), [mobsf/StaticAnalyzer/views/ios/rules/swift_rules.yaml:1-103]()

---

## API Usage Rules (`ios_apis.yaml`)

`ios_apis.yaml` is a separate rule file used exclusively for API detection — it identifies which iOS framework APIs are in use. All rules have `severity: info`. Results are stored in `IOS_API` rather than `CODE_ANALYSIS`.

### API Rule Schema

API rules follow the same YAML schema as SAST rules but omit `metadata` fields (no CWE, CVSS, or MASVS):

```yaml
- id: <api_rule_id>
  message: <display label>
  input_case: exact
  pattern: <regex or list>
  type: Regex | RegexAnd
  severity: info
```

### API Rules Catalog

| Rule ID | Pattern(s) | Description |
|---|---|---|
| `api_network_calls` | `URLSession\|CFStream\|NSStream` | Network communication APIs |
| `api_keychain_access` | `Keychain\|SecItemAdd\|SecItemUpdateSecItemCopy\|kSecAttr` | Keychain read/write operations |
| `api_webview` | `UIWebView\|WKWebView` | WebView component usage |
| `api_safari_view` | `SFSafariViewController` | In-app browser component |
| `api_encryption` | `CommonCrypto\|CryptoKit` | Encryption framework usage |
| `api_webview_load` | `loadRequest` + `webView` | WebView URL load calls |
| `api_webview_load_string` | `loadHTMLString` + `webView` | WebView HTML string load |
| `api_cookie` | `HTTPCookieStorage` + `shared\|sharedHTTPCookieStorage` | Cookie storage access |
| `api_ui_pasteboard` | `UIPasteboard` | Pasteboard/clipboard access |
| `api_userdefaults` | `UserDefaults` | UserDefaults storage |
| `api_core_data` | `CoreData` | CoreData persistence |
| `api_local_auth` | `LAContext` | Biometric/local authentication |
| `api_uiactivity_share` | `UIActivity` | Share sheet invocation |

Sources: [mobsf/StaticAnalyzer/views/ios/rules/ios_apis.yaml:1-85]()

---

## SAST Engine Integration

The iOS code analysis runs through the shared `SastEngine` class (from `mobsf/StaticAnalyzer/views/sast_engine.py`), the same engine used by Android analysis. The Android code analysis in [mobsf/StaticAnalyzer/views/android/code_analysis.py]() demonstrates the pattern:

```
options = {
    'match_rules': <rule_file_path>,
    'match_extensions': {'.swift'} or {'.m'},
    'ignore_paths': skp,
}
sast = SastEngine(options, src)
file_data = sast.read_files()
findings = sast.run_rules(file_data, rule_file_path)
```

For iOS, the engine is invoked twice: once with `swift_rules.yaml` or `objective_c_rules.yaml` to produce vulnerability `findings`, and once with `ios_apis.yaml` to produce `ios_api` results.

**Engine and Storage Mapping**

```mermaid
flowchart LR
    SastEngine["SastEngine.run_rules()"]
    swift_rules["swift_rules.yaml\n(.swift files)"]
    objc_rules["objective_c_rules.yaml\n(.m files)"]
    ios_apis_yaml["ios_apis.yaml\n(all iOS source)"]

    CODE_ANALYSIS["StaticAnalyzerIOS\n.CODE_ANALYSIS"]
    IOS_API["StaticAnalyzerIOS\n.IOS_API"]

    code_analysis_ctx["context['code_analysis']\n['findings']"]
    ios_api_ctx["context['ios_api']"]

    SastEngine --> swift_rules
    SastEngine --> objc_rules
    SastEngine --> ios_apis_yaml

    swift_rules --> CODE_ANALYSIS
    objc_rules --> CODE_ANALYSIS
    ios_apis_yaml --> IOS_API

    CODE_ANALYSIS --> code_analysis_ctx
    IOS_API --> ios_api_ctx
```

Sources: [mobsf/StaticAnalyzer/views/android/code_analysis.py:86-130](), [mobsf/StaticAnalyzer/models.py:118-119](), [mobsf/StaticAnalyzer/views/ios/db_interaction.py:62-63]()

---

## Findings Data Structure

After rules are matched, each finding is keyed by rule `id` and contains:

```
{
  "<rule_id>": {
    "metadata": {
      "description": "<message>",
      "severity": "high|warning|info|good",
      "cvss": <float>,
      "cwe": "<cwe-id>",
      "masvs": "<masvs-id>",
      "owasp-mobile": "<owasp-id>",
      "ref": "<optional url>"
    },
    "files": {
      "<relative_file_path>": "<matching_line_numbers>"
    }
  }
}
```

This dictionary is stored as JSON in `StaticAnalyzerIOS.CODE_ANALYSIS` and retrieved via `python_dict()` in `get_context_from_db_entry()`.

The `appsec.py` `common_fields()` function iterates `data['code_analysis']['findings'].values()` to build the AppSec scorecard, mapping `good` severity to `secure` and all other severities directly to score buckets.

Sources: [mobsf/StaticAnalyzer/views/common/appsec.py:31-56](), [mobsf/StaticAnalyzer/views/ios/db_interaction.py:22-80](), [mobsf/StaticAnalyzer/models.py:119]()

---

## Severity Levels and Score Impact

| Severity | Display Color | AppSec Bucket | Score Effect |
|---|---|---|---|
| `high` | Danger (red) | `high` | Negative (weight 1.0) |
| `warning` | Warning (yellow) | `warning` | Negative (weight 0.5) |
| `info` | Info (blue) | `info` | Neutral |
| `good` | Success (green) | `secure` | Positive (weight −0.2) |

The security score formula in `common_fields()` is:

```
score = int(100 - (((high * 1) + (warning * 0.5) - (secure * 0.2)) / total) * 100)
```

Sources: [mobsf/StaticAnalyzer/views/common/appsec.py:188-199]()

---

## Suppression of Findings

Code analysis findings can be suppressed per-rule or per-file using the `SuppressFindings` model. When the context is assembled from the database, `process_suppression()` filters the `CODE_ANALYSIS` dict before it is passed to templates or returned by the API.

```
get_context_from_db_entry()
  → process_suppression(CODE_ANALYSIS, bundle_id)
  → context['code_analysis']
```

Similarly, `binary_analysis` results are also passed through `process_suppression()`.

Sources: [mobsf/StaticAnalyzer/views/ios/db_interaction.py:27-33](), [mobsf/StaticAnalyzer/models.py:162-170]()

---

## Report Rendering

Code analysis results appear in two iOS report templates:

- **`ios_source_analysis.html`** — used for ZIP source scans; renders a `#code_analysis` section and a separate `#ios_api` section.
- **`ios_binary_analysis.html`** — used for IPA/DYLIB/`.a` scans; renders a `#binary_code_analysis` section.

Both templates iterate `code_analysis.findings` with severity-colored badges and link each finding to its source file via the view-source URL.

Sources: [mobsf/templates/static_analysis/ios_source_analysis.html:104-122](), [mobsf/templates/static_analysis/ios_binary_analysis.html:100-107]()

---

