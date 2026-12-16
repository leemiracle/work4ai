<!-- source: DeepWiki mcp.deepwiki.com · repo MobSF/Mobile-Security-Framework-MobSF · page 2 Static Analysis · fetched 2026-11-16 -->

# Static Analysis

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
- [mobsf/StaticAnalyzer/models.py](mobsf/StaticAnalyzer/models.py)
- [mobsf/StaticAnalyzer/views/android/cert_analysis.py](mobsf/StaticAnalyzer/views/android/cert_analysis.py)
- [mobsf/StaticAnalyzer/views/android/code_analysis.py](mobsf/StaticAnalyzer/views/android/code_analysis.py)
- [mobsf/StaticAnalyzer/views/android/db_interaction.py](mobsf/StaticAnalyzer/views/android/db_interaction.py)
- [mobsf/StaticAnalyzer/views/android/jar_aar.py](mobsf/StaticAnalyzer/views/android/jar_aar.py)
- [mobsf/StaticAnalyzer/views/android/manifest_analysis.py](mobsf/StaticAnalyzer/views/android/manifest_analysis.py)
- [mobsf/StaticAnalyzer/views/android/manifest_utils.py](mobsf/StaticAnalyzer/views/android/manifest_utils.py)
- [mobsf/StaticAnalyzer/views/android/network_security.py](mobsf/StaticAnalyzer/views/android/network_security.py)
- [mobsf/StaticAnalyzer/views/android/so.py](mobsf/StaticAnalyzer/views/android/so.py)
- [mobsf/StaticAnalyzer/views/android/static_analyzer.py](mobsf/StaticAnalyzer/views/android/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/common/appsec.py](mobsf/StaticAnalyzer/views/common/appsec.py)
- [mobsf/StaticAnalyzer/views/common/shared_func.py](mobsf/StaticAnalyzer/views/common/shared_func.py)
- [mobsf/StaticAnalyzer/views/ios/db_interaction.py](mobsf/StaticAnalyzer/views/ios/db_interaction.py)
- [mobsf/StaticAnalyzer/views/ios/static_analyzer.py](mobsf/StaticAnalyzer/views/ios/static_analyzer.py)
- [mobsf/StaticAnalyzer/views/windows/windows.py](mobsf/StaticAnalyzer/views/windows/windows.py)
- [mobsf/templates/base/base_layout.html](mobsf/templates/base/base_layout.html)
- [mobsf/templates/general/home.html](mobsf/templates/general/home.html)
- [mobsf/templates/general/recent.html](mobsf/templates/general/recent.html)
- [mobsf/templates/pdf/android_report.html](mobsf/templates/pdf/android_report.html)
- [mobsf/templates/pdf/ios_report.html](mobsf/templates/pdf/ios_report.html)
- [mobsf/templates/static_analysis/android_binary_analysis.html](mobsf/templates/static_analysis/android_binary_analysis.html)
- [mobsf/templates/static_analysis/android_source_analysis.html](mobsf/templates/static_analysis/android_source_analysis.html)
- [mobsf/templates/static_analysis/ios_binary_analysis.html](mobsf/templates/static_analysis/ios_binary_analysis.html)
- [mobsf/templates/static_analysis/ios_source_analysis.html](mobsf/templates/static_analysis/ios_source_analysis.html)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



Static Analysis in the Mobile Security Framework (MobSF) involves examining mobile application binaries or source code without executing them. This page documents the static analysis capabilities, workflow, and architecture of MobSF. For information about dynamic analysis, see [Dynamic Analysis](#3).

## Overview

MobSF's static analyzer examines mobile applications to identify security vulnerabilities, privacy concerns, and potential malware. It supports multiple platforms and file formats including:

- **Android**: APK, AAB, JAR, AAR, SO files, and zipped source code
- **iOS**: IPA, DYLIB, A files, and zipped source code
- **Windows**: APPX files

Static analysis extracts app information, analyzes app components, identifies security issues, and generates comprehensive reports.

Sources: [mobsf/StaticAnalyzer/views/android/static_analyzer.py:50-133](), [mobsf/StaticAnalyzer/views/ios/static_analyzer.py:36-102](), [mobsf/StaticAnalyzer/views/windows/windows.py:68-183]()

## Static Analysis Architecture

The static analysis process follows a structured workflow from file submission to report generation. The following diagram illustrates the high-level architecture and workflow of the static analysis system:

### Static Analysis Workflow

```mermaid
flowchart TD
    subgraph "User Interaction"
        Upload["File Upload"]
        API["REST API"]
        WebUI["Web UI"]
    end
    
    subgraph "File Processing"
        FileType["File Type Detection"]
        Extraction["File Extraction & Preparation"]
    end
    
    subgraph "Platform-Specific Analysis"
        AndroidAnalysis["Android Analysis"]
        iOSAnalysis["iOS Analysis"]
        WindowsAnalysis["Windows Analysis"]
    end
    
    subgraph "Analysis Components"
        ManifestAnalysis["Manifest/Info.plist Analysis"]
        CodeAnalysis["Code Analysis"]
        BinaryAnalysis["Binary Analysis"]
        CertAnalysis["Certificate Analysis"]
        PermissionAnalysis["Permission Analysis"]
        TrackerAnalysis["Tracker Analysis"]
        MalwareAnalysis["Malware Analysis"]
    end
    
    subgraph "Results Processing"
        DBStorage["Database Storage"]
        ReportGeneration["Report Generation"]
        ScoreCalculation["Security Score Calculation"]
    end
    
    Upload --> FileType
    API --> FileType
    WebUI --> FileType
    
    FileType --> Extraction
    
    Extraction --> AndroidAnalysis
    Extraction --> iOSAnalysis
    Extraction --> WindowsAnalysis
    
    AndroidAnalysis --> ManifestAnalysis
    AndroidAnalysis --> CodeAnalysis
    AndroidAnalysis --> BinaryAnalysis
    AndroidAnalysis --> CertAnalysis
    AndroidAnalysis --> PermissionAnalysis
    AndroidAnalysis --> TrackerAnalysis
    AndroidAnalysis --> MalwareAnalysis
    
    iOSAnalysis --> ManifestAnalysis
    iOSAnalysis --> CodeAnalysis
    iOSAnalysis --> BinaryAnalysis
    iOSAnalysis --> PermissionAnalysis
    iOSAnalysis --> TrackerAnalysis
    iOSAnalysis --> MalwareAnalysis
    
    WindowsAnalysis --> BinaryAnalysis
    WindowsAnalysis --> MalwareAnalysis
    
    ManifestAnalysis --> DBStorage
    CodeAnalysis --> DBStorage
    BinaryAnalysis --> DBStorage
    CertAnalysis --> DBStorage
    PermissionAnalysis --> DBStorage
    TrackerAnalysis --> DBStorage
    MalwareAnalysis --> DBStorage
    
    DBStorage --> ReportGeneration
    DBStorage --> ScoreCalculation
    
    ReportGeneration --> PDFReport["PDF Report"]
    ReportGeneration --> JSONReport["JSON Report"]
    ReportGeneration --> WebReport["Web Report"]
    
    ScoreCalculation --> AppSecDashboard["AppSec Dashboard"]
```

Sources: [mobsf/StaticAnalyzer/views/android/static_analyzer.py:50-133](), [mobsf/StaticAnalyzer/views/ios/static_analyzer.py:36-102](), [mobsf/StaticAnalyzer/models.py:16-186]()

## File Type Handling

The static analyzer first identifies the file type and routes it to the appropriate analyzer. This routing is handled by platform-specific entry point functions.

```mermaid
flowchart TD
    subgraph "Entry Points"
        StaticAnalyzerAndroid["static_analyzer(request, checksum)"]
        StaticAnalyzeriOS["static_analyzer_ios(request, checksum)"]
        StaticAnalyzerWindows["staticanalyzer_windows(request, checksum)"]
    end
    
    subgraph "Android File Handlers"
        APK["apk_analysis()"]
        JAR["jar_analysis()"]
        AAR["aar_analysis()"]
        SO["so_analysis()"]
        SRC["src_analysis()"]
        XAPK["handle_xapk()"]
        SplitAPK["handle_split_apk()"]
        AAB["handle_aab()"]
    end
    
    subgraph "iOS File Handlers"
        IPA["ipa_analysis()"]
        DYLIB["dylib_analysis()"]
        A["a_analysis()"]
        iOSSRC["ios_analysis()"]
    end
    
    subgraph "Windows File Handler"
        APPX["windows_binary_analysis"]
    end
    
    StaticAnalyzerAndroid -->|APK| APK
    StaticAnalyzerAndroid -->|JAR| JAR
    StaticAnalyzerAndroid -->|AAR| AAR
    StaticAnalyzerAndroid -->|SO| SO
    StaticAnalyzerAndroid -->|ZIP| SRC
    StaticAnalyzerAndroid -->|XAPK| XAPK
    StaticAnalyzerAndroid -->|APKS| SplitAPK
    StaticAnalyzerAndroid -->|AAB| AAB
    
    XAPK --> APK
    SplitAPK --> APK
    AAB --> APK
    
    StaticAnalyzeriOS -->|IPA| IPA
    StaticAnalyzeriOS -->|DYLIB| DYLIB
    StaticAnalyzeriOS -->|A| A
    StaticAnalyzeriOS -->|ZIP/iOS| iOSSRC
    
    StaticAnalyzerWindows -->|APPX| APPX
```

Sources: [mobsf/StaticAnalyzer/views/android/static_analyzer.py:50-133](), [mobsf/StaticAnalyzer/views/ios/static_analyzer.py:36-102](), [mobsf/StaticAnalyzer/views/windows/windows.py:68-183]()

## Analysis Process

The static analysis process consists of several key stages, each focusing on different aspects of the application:

### 1. File Extraction and Preparation

- Validates the file hash and ensures the file exists
- Extracts the file contents to a temporary directory
- Creates necessary structures for analysis

### 2. Platform-Specific Analysis

#### Android Analysis

For Android applications, the analyzer performs:

- APK/AAB/XAPK file extraction
- Manifest analysis
- Code analysis (Java/Kotlin)
- Certificate analysis
- Binary analysis (for native components)
- Permissions analysis
- API usage analysis
- Firebase configuration analysis
- Tracker detection

#### iOS Analysis

For iOS applications, the analyzer performs:

- IPA file extraction
- Info.plist analysis
- Binary analysis
- Code analysis (Swift/Objective-C)
- Permissions analysis
- Transport security analysis
- Tracker detection

#### Windows Analysis

For Windows applications, the analyzer performs:

- APPX file extraction
- XML manifest parsing
- Binary analysis
- Strings extraction and analysis

### 3. Database Storage

Analysis results are stored in the database with platform-specific models:

1. `StaticAnalyzerAndroid`: For Android analysis results
2. `StaticAnalyzerIOS`: For iOS analysis results
3. `StaticAnalyzerWindows`: For Windows analysis results

Each model stores comprehensive information about the analysis, including security findings, app metadata, and various analysis results.

Sources: [mobsf/StaticAnalyzer/models.py:34-160]()

## Analysis Components

### Manifest Analysis

Manifest analysis examines the application's manifest file (AndroidManifest.xml for Android or Info.plist for iOS) to extract crucial information such as:

- Package name/Bundle identifier
- App permissions
- Components (activities, services, receivers, providers)
- Intent filters
- URL schemes
- Minimum/target SDK versions
- Security configurations

For Android, this analysis also checks for security issues like:
- Exported components that could lead to unauthorized access
- Insecure network security configurations
- Insecure backup settings
- Missing security attributes

```mermaid
flowchart TD
    subgraph "Android Manifest Analysis"
        GetManifestFile["get_manifest_file()"]
        ParseManifest["get_parsed_manifest()"]
        ExtractData["extract_manifest_data()"]
        AnalyzeManifest["manifest_analysis()"]
    end
    
    GetManifestFile --> ParseManifest
    ParseManifest --> ExtractData
    ExtractData --> AnalyzeManifest
    
    AnalyzeManifest --> ManifestDataDic["man_data_dic: Activities, Services, etc."]
    AnalyzeManifest --> ManifestAnalysisDic["man_an_dic: Security Findings"]
```

Sources: [mobsf/StaticAnalyzer/views/android/manifest_utils.py:30-326]()

### Certificate Analysis

Certificate analysis examines the code signing certificates to identify security issues like:

- Unsigned apps
- Debug certificates used in production apps
- Weak signing algorithms
- Certificate validity periods
- Signature verification

For Android, it also checks for Janus vulnerability by analyzing signature schemes (v1, v2, v3, v4).

```mermaid
flowchart TD
    subgraph "Certificate Analysis Process"
        GetCertData["get_cert_data() / apksigtool_cert()"]
        AnalyzeCert["cert_info()"]
    end
    
    GetCertData --> ExtractCertDetails["get_cert_details()"]
    GetCertData --> ExtractPubKeyDetails["get_pub_key_details()"]
    GetCertData --> GetSignatureVersions["get_signature_versions()"]
    
    ExtractCertDetails --> AnalyzeCert
    ExtractPubKeyDetails --> AnalyzeCert
    GetSignatureVersions --> AnalyzeCert
    
    AnalyzeCert --> Findings["certificate_findings"]
    AnalyzeCert --> Summary["certificate_summary"]
```

Sources: [mobsf/StaticAnalyzer/views/android/cert_analysis.py:45-419]()

### Code Analysis

Code analysis is a core component that searches for security vulnerabilities, API misuse, and insecure coding practices. It uses a rule-based SAST (Static Application Security Testing) engine to identify issues.

The code analysis process includes:

1. Analyzing source code files for security issues
2. Detecting API usage patterns
3. Mapping permissions to code usage
4. Extracting URLs, emails, and sensitive information
5. Firebase configuration analysis
6. Behavior analysis to detect potential malicious functionality

```mermaid
flowchart TD
    subgraph "Code Analysis Process"
        InitAnalysis["code_analysis()"]
        ReadFiles["sast.read_files()"]
        RunRules["sast.run_rules()"]
        APIAnalysis["API Analysis"]
        PermMapping["Permission Mapping"]
        NIAPScan["NIAP Scan"]
        ExtractURLs["Extract URLs and Emails"]
    end
    
    InitAnalysis --> ReadFiles
    ReadFiles --> RunRules
    ReadFiles --> APIAnalysis
    ReadFiles --> PermMapping
    ReadFiles --> NIAPScan
    ReadFiles --> ExtractURLs
    
    RunRules --> Findings["code_findings"]
    APIAnalysis --> APIResults["api_results"]
    PermMapping --> PermResults["perm_mappings"]
    NIAPScan --> NIAPResults["niap_results"]
    ExtractURLs --> URLResults["urls_emails_list"]
```

Sources: [mobsf/StaticAnalyzer/views/android/code_analysis.py:72-201]()

### Binary Analysis

Binary analysis examines the compiled binary components of an application, including:

- Native libraries (.so files for Android, dylibs for iOS)
- Shared libraries
- Executable binaries

The analysis identifies:
- Insecure functions
- Hardcoded secrets
- Missing security protections (ASLR, PIE, Stack Canaries)
- Symbols and strings that might reveal sensitive information

Sources: [mobsf/StaticAnalyzer/views/android/so.py:43-174]()

### Tracker Analysis

Tracker analysis identifies third-party tracking libraries and services in the application that might compromise user privacy. It compares code signatures and network endpoints against known trackers.

The system maintains a database of tracking libraries and their signatures to detect their presence in applications, helping identify potential privacy concerns.

### Malware Analysis

Malware analysis includes:

1. Domain analysis to identify communication with malicious servers
2. Permission analysis to identify potentially abused permissions
3. Behavioral analysis to detect malicious patterns
4. Optional VirusTotal integration for additional malware checks

## Rule-Based Analysis

The static analyzer uses a rule-based approach to identify security issues. Rules are defined in YAML files and processed by the SAST engine.

### SAST Engine

The SAST (Static Application Security Testing) engine processes files and applies rules to identify security issues. It supports:

1. Pattern matching using regular expressions
2. Multiple rule types and severity levels
3. Detailed metadata for each finding, including references and remediation advice

### Rule Structure

Rules are defined in YAML files with the following structure:

```yaml
- id: rule_id
  description: Description of the issue
  type: regex/choice
  pattern: |
    regular expression pattern
  severity: high/warning/info/good
  input_case: exact/lower
  cvss: CVSS score
  cwe: CWE ID
  owasp-mobile: OWASP Mobile Top 10 reference
  masvs: MASVS reference
  reference: External reference URL or description
```

The analyzer includes rule files for:
- Android code analysis
- iOS code analysis 
- Android API analysis
- iOS API analysis
- Android permissions
- NIAP compliance checks

Sources: [mobsf/StaticAnalyzer/views/android/code_analysis.py:72-201]()

## Results Storage and Retrieval

Analysis results are stored in Django models, with platform-specific models for Android, iOS, and Windows analyses.

### Database Models

```mermaid
flowchart TD
    subgraph "Database Models"
        RecentScansDB["RecentScansDB: Track recent scans"]
        StaticAnalyzerAndroid["StaticAnalyzerAndroid: Android results"]
        StaticAnalyzerIOS["StaticAnalyzerIOS: iOS results"]
        StaticAnalyzerWindows["StaticAnalyzerWindows: Windows results"]
        SuppressFindings["SuppressFindings: Suppress specific findings"]
        EnqueuedTask["EnqueuedTask: Track async analysis tasks"]
    end
    
    RecentScansDB --> StaticAnalyzerAndroid
    RecentScansDB --> StaticAnalyzerIOS
    RecentScansDB --> StaticAnalyzerWindows
    
    SuppressFindings -.-> StaticAnalyzerAndroid
    SuppressFindings -.-> StaticAnalyzerIOS
    
    EnqueuedTask -.-> RecentScansDB
```

Sources: [mobsf/StaticAnalyzer/models.py:17-186]()

### Android Result Structure

The Android results model stores comprehensive information including:

- App metadata (name, package, version)
- Components (activities, services, receivers, providers)
- Permissions and their mappings
- Security analysis results (manifest, code, binary)
- Certificate information
- Strings, URLs, and emails found
- Tracker details
- Firebase URLs
- NIAP analysis results

Similar structures exist for iOS and Windows results, tailored to their specific analysis requirements.

Sources: [mobsf/StaticAnalyzer/models.py:34-86](), [mobsf/StaticAnalyzer/views/android/db_interaction.py:27-276]()

## Reporting and Visualization

Analysis results are presented in several formats:

### Web Interface

The web interface displays analysis results in an organized, interactive format with sections for:

- App information
- Security scores
- Component listings
- Security findings
- Permissions
- API usage
- Network endpoints
- Trackers

Sources: [mobsf/templates/static_analysis/android_binary_analysis.html:1-1500](), [mobsf/templates/static_analysis/ios_binary_analysis.html:1-450]()

### PDF Reports

PDF reports provide a comprehensive, printable summary of the analysis results, including:

- App details
- Security scores
- Component listings
- Security findings
- Certificate information
- Permissions

Sources: [mobsf/templates/pdf/android_report.html:1-450](), [mobsf/templates/pdf/ios_report.html:1-169]()

### Security Scoring

MobSF calculates security scores based on the findings from different analysis components. Scores are categorized by severity:

- High: Critical security issues
- Warning: Moderate security concerns
- Info: Informational findings
- Secure: Security best practices implemented
- Hotspot: Areas that need manual review

The security score is calculated based on the number and severity of findings, providing an overall assessment of the application's security posture.

Sources: [mobsf/StaticAnalyzer/views/common/appsec.py:31-187]()

## Asynchronous Analysis

For large applications or high-load environments, MobSF supports asynchronous analysis through a task queue system:

1. Tasks are submitted to a queue
2. Worker processes handle analysis in the background
3. Results are stored in the database
4. Users can view results when analysis completes

This approach improves scalability and user experience for time-consuming analyses.

## Conclusion

The static analysis system in MobSF provides a comprehensive security assessment of mobile applications across multiple platforms. It combines various analysis techniques to identify security vulnerabilities, privacy concerns, and malicious behavior in mobile applications without executing them.

For information on dynamic analysis capabilities that complement static analysis by examining running applications, see [Dynamic Analysis](#3).

---

