<!-- source: DeepWiki mcp.deepwiki.com · repo MobSF/Mobile-Security-Framework-MobSF · extra page Plist and Configuration Analysis · fetched 2026-11-16 -->

# Plist and Configuration Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSES/backsmali.txt](LICENSES/backsmali.txt)
- [mobsf/MalwareAnalyzer/views/Trackers.py](mobsf/MalwareAnalyzer/views/Trackers.py)
- [mobsf/StaticAnalyzer/tools/baksmali-3.0.8-dev-fat.jar](mobsf/StaticAnalyzer/tools/baksmali-3.0.8-dev-fat.jar)
- [mobsf/StaticAnalyzer/views/android/converter.py](mobsf/StaticAnalyzer/views/android/converter.py)
- [mobsf/StaticAnalyzer/views/ios/plist_analysis.py](mobsf/StaticAnalyzer/views/ios/plist_analysis.py)

</details>



## Purpose and Scope

This page documents the iOS property list (plist) analysis subsystem within MobSF's static analysis engine. The plist analyzer extracts and validates application metadata, permissions, security configurations, and potential secrets from `Info.plist` and related configuration files. This analysis phase identifies the bundle identifier, version information, App Transport Security (ATS) settings, and permission declarations that govern iOS application behavior.

For information about the broader IPA extraction process that precedes plist analysis, see [2.2.1](#2.2.1). For binary security analysis of Mach-O executables, see [2.2.3](#2.2.3).

---

## Analysis Workflow Overview

The plist analysis subsystem processes iOS applications in both IPA (binary) and ZIP (source code) formats. The primary entry point is the `plist_analysis()` function, which orchestrates file discovery, parsing, permission checks, and security configuration validation.

```mermaid
flowchart TD
    Start["plist_analysis(checksum, src, scan_type)"]
    Start --> FileDiscovery{"scan_type"}
    
    FileDiscovery -->|"'zip'"| SourceScan["Walk source directory<br/>Find all .plist files<br/>Identify Info.plist"]
    FileDiscovery -->|"'ipa'"| BinaryScan["Locate .app directory<br/>Direct path to Info.plist"]
    
    SourceScan --> LoadPlist["load(fp) - plistlib<br/>Parse Info.plist"]
    BinaryScan --> LoadPlist
    
    LoadPlist --> ExtractMeta["Extract Metadata<br/>CFBundleDisplayName<br/>CFBundleExecutable<br/>CFBundleVersion"]
    
    ExtractMeta --> BundleID["get_bundle_id(plist_obj, src)<br/>Resolve Bundle Identifier"]
    
    BundleID --> IteratePlists["Iterate all .plist files"]
    
    IteratePlists --> PermCheck["check_permissions(plist_obj)<br/>Analyze iOS Permissions"]
    IteratePlists --> ATSCheck["check_transport_security(plist_obj)<br/>ATS Configuration Analysis"]
    
    PermCheck --> Aggregate["Aggregate Results"]
    ATSCheck --> Aggregate
    
    Aggregate --> Summary["get_summary(ats)<br/>Summarize by Severity"]
    
    Summary --> Return["Return plist_info dict<br/>bin_name, id, permissions<br/>inseccon, bundle_url_types"]
    
    style LoadPlist fill:#f9f9f9
    style BundleID fill:#f9f9f9
    style PermCheck fill:#f9f9f9
    style ATSCheck fill:#f9f9f9
```

**Sources:** [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:109-218]()

---

## File Discovery and Loading

The plist analyzer employs different discovery strategies based on the scan type:

### ZIP (Source Code) Analysis

For iOS source code analysis, the system recursively walks the source directory to locate all `.plist` files while excluding specific paths:

| Excluded Path | Reason |
|--------------|--------|
| `__MACOSX` | macOS metadata directory |
| `Pods` | CocoaPods dependency directory |

The analyzer prioritizes files named `Info.plist` or matching the pattern `*-Info.plist`, skipping `GoogleService-Info.plist` as it requires separate Firebase-specific analysis.

### IPA (Binary) Analysis

For compiled IPA files, the analyzer directly accesses the Info.plist within the `.app` bundle structure:

```
Payload/
└── ApplicationName.app/
    └── Info.plist
```

**Sources:** [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:135-160]()

---

## Bundle Identifier Resolution

Bundle identifier resolution employs a multi-source strategy to handle dynamic bundle IDs and Xcode build configurations. The `get_bundle_id()` function examines three sources in priority order:

```mermaid
flowchart TB
    Start["get_bundle_id(pobj, src)"]
    Start --> Source1["Source 1: Info.plist<br/>CFBundleIdentifier"]
    
    Source1 --> Check1{"Contains $( or ${ ?"}
    Check1 -->|No| Add1["Add to possible_ids set"]
    Check1 -->|Yes| Source2
    
    Add1 --> Source2["Source 2: Entitlements<br/>*.entitlements files"]
    
    Source2 --> Rglob1["path.rglob('*.entitlements')"]
    Rglob1 --> ParseEnt["Parse plist<br/>Extract application-groups"]
    ParseEnt --> Transform["Transform:<br/>'.group' → ''<br/>'group.' → ''"]
    Transform --> Add2["Add to possible_ids"]
    
    Add2 --> Source3["Source 3: Xcode Project<br/>*.pbxproj files"]
    
    Source3 --> Rglob2["path.rglob('*.pbxproj')"]
    Rglob2 --> ParseProj["OpenStepDecoder.ParseFromString<br/>Find PRODUCT_BUNDLE_IDENTIFIER"]
    ParseProj --> FilterVar["Filter template variables<br/>$( and ${"]
    FilterVar --> Add3["Add to possible_ids"]
    
    Add3 --> Dedupe["Filter None values"]
    Dedupe --> Select["min(possible_ids, key=len)<br/>Return shortest ID"]
    
    Select --> Return["Return Bundle Identifier"]
    
    style ParseEnt fill:#f9f9f9
    style ParseProj fill:#f9f9f9
    style Select fill:#f9f9f9
```

### Template Variable Handling

The function explicitly filters Xcode template variables to avoid returning unresolved identifiers:

| Pattern | Example | Filtered |
|---------|---------|----------|
| `$(VAR)` | `$(PRODUCT_BUNDLE_IDENTIFIER)` | Yes |
| `${VAR}` | `${BUNDLE_ID}` | Yes |
| Static value | `com.example.app` | No |

The "shortest bundle ID" heuristic assumes that the most specific (shortest) identifier is the actual app bundle ID, filtering out longer variants that may include additional suffixes for extensions or test targets.

**Sources:** [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:40-93]()

---

## Metadata Extraction

The analyzer extracts essential application metadata from the Info.plist dictionary structure:

```mermaid
graph LR
    Plist["plist_obj dictionary"]
    
    Plist --> Name["CFBundleDisplayName<br/>or CFBundleName<br/>→ bin_name"]
    Plist --> Exec["CFBundleExecutable<br/>→ bin"]
    Plist --> Version["CFBundleVersion<br/>→ build"]
    Plist --> ShortVer["CFBundleShortVersionString<br/>→ bundle_version_name"]
    Plist --> SDK["DTSDKName<br/>→ sdk"]
    Plist --> Platform["DTPlatformVersion<br/>→ pltfm"]
    Plist --> MinOS["MinimumOSVersion<br/>→ min"]
    Plist --> URLTypes["CFBundleURLTypes<br/>→ bundle_url_types"]
    Plist --> SupportPlat["CFBundleSupportedPlatforms<br/>→ bundle_supported_platforms"]
    
    style Name fill:#f9f9f9
    style Exec fill:#f9f9f9
    style Version fill:#f9f9f9
```

### Fallback Logic for App Name

The system implements fallback logic to ensure an application name is always available:

1. `CFBundleDisplayName` (user-facing display name)
2. `CFBundleName` (technical bundle name)
3. For IPA files: Extract from `.app` directory name

This ensures that even minimal or malformed plists produce usable metadata.

**Sources:** [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:177-197]()

---

## Permission Analysis

The plist analyzer delegates permission analysis to the `check_permissions()` function, which maps iOS usage description keys to their security implications. The system aggregates permission declarations across all plist files in the application bundle:

### Permission Dictionary Structure

Each analyzed plist contributes to a consolidated permission dictionary:

```python
{
    'permissions': {
        'NSCameraUsageDescription': {
            'status': 'dangerous',
            'info': 'Camera access',
            'description': 'Allows the app to access the device camera',
            'reason': 'User-provided reason string'
        },
        'NSLocationWhenInUseUsageDescription': {
            'status': 'dangerous',
            'info': 'Location when in use',
            'description': 'Allows location access while app is in use',
            'reason': 'User-provided reason string'
        }
        // ... additional permissions
    }
}
```

The `status` field categorizes permissions as:
- `dangerous`: Sensitive data or capabilities
- `normal`: Standard, low-risk permissions

**Sources:** [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:198-206](), [mobsf/StaticAnalyzer/views/ios/kb/permission_analysis.py]()

---

## App Transport Security (ATS) Analysis

App Transport Security analysis examines network security configurations declared in Info.plist. The `check_transport_security()` function evaluates ATS settings and identifies insecure configurations:

```mermaid
flowchart TD
    Start["check_transport_security(plist_obj)"]
    Start --> Extract["Extract NSAppTransportSecurity"]
    
    Extract --> CheckGlobal{"NSAllowsArbitraryLoads<br/>exists?"}
    CheckGlobal -->|Yes| GlobalInsecure["Finding: HIGH<br/>Arbitrary loads allowed globally"]
    
    CheckGlobal -->|No| CheckExceptions["Check NSExceptionDomains"]
    GlobalInsecure --> CheckExceptions
    
    CheckExceptions --> IterDomains["Iterate domains"]
    
    IterDomains --> DomainChecks{"Per-domain settings"}
    
    DomainChecks --> InsecureHTTP["NSExceptionAllowsInsecureHTTPLoads<br/>→ WARNING"]
    DomainChecks --> MinTLS["NSExceptionMinimumTLSVersion<br/>→ INFO"]
    DomainChecks --> ForwardSecrecy["NSExceptionRequiresForwardSecrecy<br/>→ WARNING if false"]
    
    InsecureHTTP --> Findings["ats_findings list"]
    MinTLS --> Findings
    ForwardSecrecy --> Findings
    
    Findings --> Summary["get_summary(ats)<br/>Count by severity:<br/>HIGH, WARNING, INFO, SECURE"]
    
    Summary --> Return["inseccon dict:<br/>ats_findings<br/>ats_summary"]
    
    style Extract fill:#f9f9f9
    style Summary fill:#f9f9f9
```

### ATS Finding Severity Levels

| Severity | Condition | Security Impact |
|----------|-----------|-----------------|
| `HIGH` | `NSAllowsArbitraryLoads: true` | Disables ATS globally, allows cleartext HTTP |
| `WARNING` | Domain-specific insecure HTTP | Allows HTTP for specific domains |
| `WARNING` | `NSExceptionRequiresForwardSecrecy: false` | Weakens cipher suite requirements |
| `INFO` | Minimum TLS version specified | Informational configuration detail |
| `SECURE` | Proper ATS configuration | No security issues detected |

The summary aggregator counts findings by severity to provide dashboard metrics:

```python
{
    'ats_findings': [
        {
            'severity': 'high',
            'issue': 'Arbitrary Loads Allowed',
            'description': '...',
            'affected': ['example.com']
        }
    ],
    'ats_summary': {
        'high': 1,
        'warning': 0,
        'info': 0,
        'secure': 0
    }
}
```

**Sources:** [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:199-212](), [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:220-234](), [mobsf/StaticAnalyzer/views/ios/app_transport_security.py]()

---

## Hardcoded Secret Detection

The `get_plist_secrets()` function scans all plist files in the application directory for potential hardcoded secrets. This analysis complements code-based secret detection by examining configuration files:

```mermaid
flowchart LR
    Start["get_plist_secrets(checksum, app_dir)"]
    
    Start --> Rglob["Path(app_dir).rglob('*.plist')"]
    
    Rglob --> ReadXML["Read as UTF-8 text<br/>xml_string = i.read_text()"]
    
    ReadXML --> ParseLines["Split into lines<br/>xml_list = xml_string.split('\\n')"]
    
    ParseLines --> IterLines["Iterate lines with index"]
    
    IterLines --> FindKey{"Line contains <key>?"}
    
    FindKey -->|Yes| RemoveTags["_remove_tags(line)<br/>Extract key name"]
    
    RemoveTags --> CheckSecret{"is_secret_key(key)?"}
    
    CheckSecret -->|Yes| NextLine["Get next line (index + 1)<br/>Extract value"]
    CheckSecret -->|No| IterLines
    
    NextLine --> ValidateValue{"value exists AND<br/>no spaces in value?"}
    
    ValidateValue -->|Yes| AddResult["Add 'key : value'<br/>to result_list set"]
    ValidateValue -->|No| IterLines
    
    AddResult --> IterLines
    
    IterLines --> Return["Return list(result_list)"]
    
    style RemoveTags fill:#f9f9f9
    style CheckSecret fill:#f9f9f9
```

### Secret Detection Logic

The analyzer uses the `is_secret_key()` function (imported from `shared_func`) to identify suspicious key names. Common patterns include:

- API keys: `api_key`, `apiKey`, `API_KEY`
- Tokens: `auth_token`, `access_token`, `token`
- Secrets: `secret`, `password`, `passwd`
- Credentials: `client_secret`, `app_secret`

### XML Tag Removal

The `_remove_tags()` helper function strips XML markup to extract plain text:

```python
def _remove_tags(data):
    """Remove tags from input."""
    return sub('<[^<]+>', '', data).strip()
```

This converts:
```xml
<key>api_key</key>
<string>AIzaSyABC123DEF456</string>
```

To:
```
api_key : AIzaSyABC123DEF456
```

### Validation Rules

To reduce false positives, the function applies validation:

1. **No spaces in value**: Filters out descriptive text
2. **Next line exists**: Prevents index errors
3. **Set deduplication**: Uses `set()` to eliminate duplicate findings

**Sources:** [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:237-261](), [mobsf/StaticAnalyzer/views/common/shared_func.py]()

---

## Binary Plist Conversion

iOS applications may contain binary-encoded plist files that require conversion before text-based analysis. The `convert_bin_xml()` function handles this transformation:

```mermaid
graph LR
    BinFile["Binary .plist file"]
    BinFile --> Load["plistlib.load(fp)<br/>Parse binary format"]
    Load --> Serialize["plistlib.dumps(plist_obj, fmt=FMT_XML)<br/>Serialize to XML"]
    Serialize --> Write["Path.write_bytes(data)<br/>Overwrite with XML"]
    Write --> Result["Readable XML .plist"]
    
    style Load fill:#f9f9f9
    style Serialize fill:#f9f9f9
```

The conversion is idempotent—XML plists remain unchanged, while binary plists are converted in-place. This ensures all subsequent analysis operates on human-readable XML format.

**Sources:** [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:96-107]()

---

## Data Structure and Database Persistence

The plist analyzer returns a comprehensive dictionary structure that integrates with the database layer:

### plist_info Dictionary Structure

```python
{
    'bin_name': str,                    # CFBundleDisplayName or CFBundleName
    'bin': str,                         # CFBundleExecutable
    'id': str,                          # Resolved bundle identifier
    'version': str,                     # (Unused in current implementation)
    'build': str,                       # CFBundleVersion
    'sdk': str,                         # DTSDKName
    'pltfm': str,                       # DTPlatformVersion
    'min': str,                         # MinimumOSVersion
    'plist_xml': str,                   # Full Info.plist as XML string
    'permissions': dict,                # Permission analysis results
    'inseccon': {                       # Insecure connection findings
        'ats_findings': list,
        'ats_summary': dict
    },
    'bundle_name': str,                 # CFBundleName
    'build_version_name': str,          # (Unused)
    'bundle_url_types': list,           # CFBundleURLTypes
    'bundle_supported_platforms': list, # CFBundleSupportedPlatforms
    'bundle_version_name': str          # CFBundleShortVersionString
}
```

### Database Mapping

The database interaction layer maps plist data to the `StaticAnalyzerIOS` model:

| plist_info Key | Database Field | Type |
|----------------|----------------|------|
| `bin_name` | `APP_NAME` | CharField |
| `id` | `BUNDLE_ID` | CharField |
| `build` | `BUILD` | CharField |
| `bundle_version_name` | `APP_VERSION` | CharField |
| `sdk` | `SDK_NAME` | CharField |
| `pltfm` | `PLATFORM` | CharField |
| `min` | `MIN_OS_VERSION` | CharField |
| `plist_xml` | `INFO_PLIST` | TextField |
| `permissions` | `PERMISSIONS` | TextField (JSON) |
| `inseccon` | `ATS_ANALYSIS` | TextField (JSON) |
| `bundle_url_types` | `BUNDLE_URL_TYPES` | TextField (JSON) |
| `bundle_supported_platforms` | `BUNDLE_SUPPORTED_PLATFORMS` | TextField (JSON) |

**Sources:** [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:115-132](), [mobsf/StaticAnalyzer/views/ios/db_interaction.py:148-195]()

---

## Integration with Analysis Pipeline

The plist analysis subsystem integrates with the broader iOS static analysis workflow:

```mermaid
flowchart TB
    IPA["IPA/ZIP Upload"]
    IPA --> Extract["IPA Extraction<br/>See 2.2.1"]
    
    Extract --> PlistAnalysis["plist_analysis(checksum, src, scan_type)"]
    
    PlistAnalysis --> BundleID["Bundle ID Resolution<br/>get_bundle_id()"]
    PlistAnalysis --> Permissions["Permission Analysis<br/>check_permissions()"]
    PlistAnalysis --> ATS["ATS Analysis<br/>check_transport_security()"]
    
    BundleID --> Context["get_context_from_analysis()"]
    Permissions --> Context
    ATS --> Context
    
    Context --> Suppression["Suppression Filtering<br/>process_suppression(bundle_id)"]
    
    Suppression --> DB["save_or_update()<br/>StaticAnalyzerIOS model"]
    
    DB --> Dashboard["AppSec Dashboard<br/>get_ios_dashboard()"]
    DB --> Report["Report Generation<br/>HTML/PDF/JSON"]
    
    PlistSecrets["get_plist_secrets(checksum, app_dir)"]
    PlistSecrets --> SecretsList["Secrets List"]
    SecretsList --> Context
    
    style PlistAnalysis fill:#f9f9f9
    style Context fill:#f9f9f9
    style DB fill:#f9f9f9
```

### Concurrent Analysis Components

Plist analysis executes alongside other iOS analysis modules:

1. **Binary Analysis** (see [2.2.3](#2.2.3)): Mach-O binary security checks
2. **Code Analysis**: SAST rule application on source/decompiled code
3. **File Analysis**: Special file detection (certificates, databases)
4. **Network Analysis**: URL and domain extraction

The bundle identifier resolved during plist analysis serves as the suppression key for filtering false positives across all analysis modules.

**Sources:** [mobsf/StaticAnalyzer/views/ios/db_interaction.py:84-146](), [mobsf/StaticAnalyzer/views/common/appsec.py:272-361]()

---

## Error Handling and Logging

The plist analysis subsystem implements comprehensive error handling with status tracking:

### Scan Status Updates

Key operations log progress messages via `append_scan_status()`:

```python
append_scan_status(checksum, 'iOS Info.plist Analysis Started')
append_scan_status(checksum, 'Finding Info.plist in iOS Source')
append_scan_status(checksum, 'Checking Permissions')
append_scan_status(checksum, 'Searching for secrets in plist files')
```

### Exception Handling Strategy

| Exception Type | Handler Location | Behavior |
|----------------|------------------|----------|
| `plist_analysis()` general | Line 214-217 | Log exception, append to scan status with repr |
| Bundle ID parsing | Line 67, 87 | Log warning, continue with empty string |
| Binary XML conversion | Line 105 | Log warning, skip conversion |

### Fallback Behavior

When Info.plist is missing or invalid:

1. Log warning: `Cannot find Info.plist file. Skipping Plist Analysis.`
2. Return empty `plist_info` dictionary with default values
3. Allow analysis pipeline to continue with minimal metadata

This defensive approach ensures that malformed applications don't block the entire static analysis workflow.

**Sources:** [mobsf/StaticAnalyzer/views/ios/plist_analysis.py:214-218](), [mobsf/MobSF/utils.py]()

---

