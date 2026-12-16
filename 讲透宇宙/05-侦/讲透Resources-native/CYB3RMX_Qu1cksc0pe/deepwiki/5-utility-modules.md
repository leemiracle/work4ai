<!-- source: DeepWiki mcp.deepwiki.com · repo CYB3RMX/Qu1cksc0pe · page 5 Utility Modules · fetched 2026-11-16 -->

# Utility Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/VTwrapper.py](Modules/VTwrapper.py)
- [Modules/apkSecCheck.py](Modules/apkSecCheck.py)
- [Modules/hashScanner.py](Modules/hashScanner.py)
- [Modules/packerAnalyzer.py](Modules/packerAnalyzer.py)

</details>



## Introduction

The Utility Modules in Qu1cksc0pe provide specialized analysis features that complement the main static and dynamic analysis capabilities. These modules perform targeted analyses that enhance the overall malware investigation process, including hash-based detection, packer identification, VirusTotal lookups, and more.

This page covers the key utility modules available in Qu1cksc0pe, their functionality, and how they integrate with the overall analysis workflow. For information about the core analysis system, see [Core System Architecture](#2), and for dynamic analysis capabilities, see [Dynamic Analysis](#4).

## Overview of Utility Modules

Qu1cksc0pe includes the following utility modules that can be invoked through command-line arguments:

| Module | Command Flag | Purpose |
|--------|-------------|---------|
| Hash Scanner | `--hashscan` | Compares file hashes against a database of known malware samples |
| Packer Analyzer | `--packer` | Detects common packing methods used in executables |
| VirusTotal Integration | `--vtFile` | Submits sample hashes to VirusTotal and parses results |
| Resource Checker | `--resource` | Extracts and analyzes embedded resources |
| Domain Catcher | `--domain` | Extracts URLs, IP addresses, and domain names from samples |
| Signature Checker | `--sigcheck` | Analyzes file signatures for tampering or anomalies |

The utility modules are designed to be used independently or in conjunction with the main analysis functions, providing additional context and detection capabilities.

## Module Architecture and Integration

The following diagram illustrates how utility modules integrate with the main Qu1cksc0pe analysis workflow:

```mermaid
flowchart TD
    User([User]) -->|"qu1cksc0pe.py --file sample.exe"| MainSystem["Main Analysis System"]
    MainSystem -->|"--hashscan flag"| HashScanner["hashScanner.py
    Hash Database Lookup"]
    MainSystem -->|"--packer flag"| PackerAnalyzer["packerAnalyzer.py
    Packer Detection"]
    MainSystem -->|"--vtFile flag"| VTWrapper["VTwrapper.py
    VirusTotal API Integration"]
    MainSystem -->|"--domain flag"| DomainCatcher["domainCatcher.py
    URL/Domain Extraction"]
    MainSystem -->|"--resource flag"| ResourceChecker["resourceChecker.py
    Resource Analysis"]
    MainSystem -->|"--sigcheck flag"| SigChecker["sigChecker.py
    Signature Analysis"]
    
    HashScanner -->|"Query"| HashDB[("HashDB SQLite Database")]
    PackerAnalyzer -->|"Match Against"| YaraRules["Packer YARA Rules"]
    VTWrapper -->|"API Queries"| VirusTotal["VirusTotal API"]
    
    subgraph "Utility Module Results"
        HashResults["Hash Match Results"]
        PackerResults["Packer Detection Results"]
        VTResults["VirusTotal Analysis"]
        DomainResults["Extracted Domains/URLs"]
        ResourceResults["Resource Analysis Results"]
        SigResults["Signature Analysis Results"]
    end
    
    HashScanner --> HashResults
    PackerAnalyzer --> PackerResults
    VTWrapper --> VTResults
    DomainCatcher --> DomainResults
    ResourceChecker --> ResourceResults
    SigChecker --> SigResults
```

Sources: 
- [Modules/hashScanner.py:1-183]()
- [Modules/packerAnalyzer.py:1-113]()
- [Modules/VTwrapper.py:1-200]()

## Hash Scanner

The Hash Scanner module compares file hashes against a local database of known malware samples to identify matches. It supports both single file and directory scanning modes.

### Features

- Calculates MD5 hashes of target files
- Compares hashes against a regularly updated malware hash database
- Generates reports with detailed information about matches
- Supports batch scanning of entire directories
- Provides database update functionality

### Architecture

```mermaid
flowchart TD
    subgraph "hashScanner.py"
        GetHash["GetHash(targetFile)
        Calculate MD5 Hash"]
        DatabaseCheck["DatabaseCheck()
        Verify DB Exists"]
        UpToDate["UpToDate()
        Check DB Version"]
        DatabaseUpdate["DatabaseUpdate()
        Update Hash Database"]
        NormalScan["NormalScan()
        Single File Scan"]
        MultipleScan["MultipleScan()
        Directory Scan"]
    end
    
    InputFile[["Target File/Directory"]] --> GetHash
    GetHash --> NormalScan
    GetHash --> MultipleScan
    
    DatabaseCheck -->|"If No DB"| Downloader["Downloader()
    Download DB from GitHub"]
    UpToDate -->|"If Outdated"| DatabaseUpdate
    DatabaseUpdate --> Downloader
    
    Downloader -->|"Save To"| LocalDB[("Local HashDB
    SQLite Database")]
    NormalScan -->|"Query"| LocalDB
    MultipleScan -->|"Query"| LocalDB
    
    NormalScan --> SingleResult["Single File Results"]
    MultipleScan --> Report["JSON Report
    sc0pe_hashscan_report.json"]
```

Sources:
- [Modules/hashScanner.py:74-146]() - Database handling functions
- [Modules/hashScanner.py:103-112]() - Hash calculation function
- [Modules/hashScanner.py:157-183]() - Single file scanning
- [Modules/hashScanner.py:184-324]() - Multiple file scanning

### Usage

The Hash Scanner is invoked with the `--hashscan` flag in Qu1cksc0pe:

1. Single file scan: `python qu1cksc0pe.py --file sample.exe --hashscan`
2. Directory scan: `python qu1cksc0pe.py --file /path/to/directory --hashscan`
3. Database update: `python qu1cksc0pe.py --db_update`

If the hash database is not found, the module will offer to download it automatically.

## Packer Analyzer

The Packer Analyzer module detects if a binary has been packed with known packers or protectors. It uses both string-based and YARA rule-based detection methods to identify common packing techniques.

### Features

- Detects common packers including UPX, AsPack, MPRESS, PEtite, and ConfuserEx
- Uses both string-based detection and YARA rules for comprehensive analysis
- Supports single file and directory scanning modes
- Displays matched strings and their offsets

### Architecture

```mermaid
flowchart TD
    subgraph "packerAnalyzer.py"
        Analyzer["Analyzer()
        Single File Analysis"]
        MultiAnalyzer["MultiAnalyzer()
        Directory Analysis"]
        YaraBased["YaraBased(target_file)
        YARA Rule Scanning"]
    end
    
    InputFile[["Target File/Directory"]] --> Analysis{"--single or --multiscan"}
    Analysis -->|"--single"| Analyzer
    Analysis -->|"--multiscan"| MultiAnalyzer
    
    Analyzer --> StringBasedScan["String-Based Scan
    against Known Signatures"]
    Analyzer --> YaraBased
    MultiAnalyzer --> StringBasedScan
    
    YaraBased -->|"Match Against"| PackerRules[["YARA Rules in
    Systems/Multiple/Packer_Rules/"]]
    
    StringBasedScan --> Results["Packer Detection Results"]
    YaraBased --> Results
```

Sources:
- [Modules/packerAnalyzer.py:40-42]() - Packer signatures
- [Modules/packerAnalyzer.py:45-81]() - YARA-based scanning
- [Modules/packerAnalyzer.py:83-112]() - String-based scanning
- [Modules/packerAnalyzer.py:114-154]() - Multi-file scanning

### Usage

The Packer Analyzer is invoked with the `--packer` flag in Qu1cksc0pe:

1. Single file scan: `python qu1cksc0pe.py --file sample.exe --packer`
2. Directory scan: `python qu1cksc0pe.py --file /path/to/directory --packer`

## VirusTotal Integration

The VirusTotal Integration module provides an interface to query the VirusTotal API for additional threat intelligence about analyzed files.

### Features

- Submits file hashes to VirusTotal for analysis
- Displays detection results from multiple antivirus engines
- Shows threat categorization and threat names
- Presents IDS alerts and network behavior associated with the sample
- Provides severity ratings for detected threats

### Architecture

```mermaid
flowchart TD
    subgraph "VTwrapper.py"
        Hasher["Hasher(targetFile)
        Calculate MD5 Hash"]
        DoRequest["DoRequest(targetFile)
        Query VirusTotal API"]
        ReportParser["ReportParser(reportStr)
        Parse VT Response"]
    end
    
    InputFile[["Target File"]] --> Hasher
    APIKey[["VirusTotal API Key"]] --> DoRequest
    Hasher --> DoRequest
    
    DoRequest -->|"HTTP Request"| VTAPI["VirusTotal API v3
    https://www.virustotal.com/api/v3/"]
    VTAPI -->|"JSON Response"| DoRequest
    
    DoRequest --> ReportParser
    
    ReportParser --> ThreatCategories["Threat Categories Table"]
    ReportParser --> ThreatNames["Threat Names Table"]
    ReportParser --> DetectionResults["AV Detection Results"]
    ReportParser --> IDSResults["IDS Alert Reports"]
```

Sources:
- [Modules/VTwrapper.py:31-48]() - AV engine listing
- [Modules/VTwrapper.py:50-53]() - Hash calculation
- [Modules/VTwrapper.py:56-65]() - VirusTotal API request
- [Modules/VTwrapper.py:68-196]() - Report parsing and display

### Usage

The VirusTotal Integration is invoked with the `--vtFile` flag in Qu1cksc0pe:

1. File analysis: `python qu1cksc0pe.py --file sample.exe --vtFile YOUR_API_KEY`

A valid VirusTotal API key is required to use this module.

## APK Security Checker

The APK Security Checker analyzes Android application security settings by examining the AndroidManifest.xml file for potential security issues.

### Features

- Analyzes security settings in AndroidManifest.xml
- Checks for insecure configurations like debuggable apps and cleartext traffic
- Identifies exported activities and content providers
- Examines permission levels and flags

### Architecture

```mermaid
flowchart TD
    subgraph "apkSecCheck.py"
        ManifestAnalysis["ManifestAnalysis()
        Main Analysis Function"]
    end
    
    APKFile[["Decompiled APK"]] --> XMLParsing["XML Parsing of
    AndroidManifest.xml"]
    XMLParsing --> ManifestAnalysis
    
    ManifestAnalysis --> SecurityCheck["Basic Security Options
    - debuggable
    - usesCleartextTraffic
    - allowBackup
    - networkSecurityConfig"]
    
    ManifestAnalysis --> PermissionCheck["Permission Flag Analysis
    - protectionLevel checks"]
    
    ManifestAnalysis --> ActivityCheck["Exported Activities Analysis
    - Check for exported=true"]
    
    ManifestAnalysis --> ProviderCheck["Exported Providers Analysis
    - Check for exported=true"]
    
    SecurityCheck --> Results["Security Analysis Results"]
    PermissionCheck --> Results
    ActivityCheck --> Results
    ProviderCheck --> Results
```

Sources:
- [Modules/apkSecCheck.py:24-148]() - Manifest analysis function
- [Modules/apkSecCheck.py:40-45]() - Security configuration dictionary
- [Modules/apkSecCheck.py:96-120]() - Exported activities analysis
- [Modules/apkSecCheck.py:123-148]() - Exported providers analysis

### Usage

The APK Security Checker is automatically invoked during APK analysis:

1. APK analysis: `python qu1cksc0pe.py --file sample.apk --analyze`

## Integration with Main Analysis Workflow

The utility modules integrate with the main Qu1cksc0pe analysis workflow through command-line arguments. The following diagram illustrates a typical analysis process using multiple utility modules:

```mermaid
sequenceDiagram
    participant User
    participant Main as "qu1cksc0pe.py"
    participant StaticAnalyzer as "Static Analyzer"
    participant HashScanner as "hashScanner.py"
    participant PackerAnalyzer as "packerAnalyzer.py"
    participant VTWrapper as "VTwrapper.py"
    participant DomainCatcher as "domainCatcher.py"
    
    User->>Main: qu1cksc0pe.py --file sample.exe --analyze --hashscan --packer --vtFile API_KEY
    Main->>StaticAnalyzer: Perform basic static analysis
    StaticAnalyzer-->>Main: Return static analysis results
    
    Main->>HashScanner: Check file hash against malware DB
    HashScanner-->>Main: Return hash match results
    
    Main->>PackerAnalyzer: Check for packer signatures
    PackerAnalyzer-->>Main: Return packer detection results
    
    Main->>VTWrapper: Submit hash to VirusTotal
    VTWrapper-->>Main: Return VirusTotal analysis
    
    Main->>DomainCatcher: Extract domains and URLs
    DomainCatcher-->>Main: Return extracted network indicators
    
    Main-->>User: Display combined analysis results
```

Sources:
- System Architecture Diagrams

## Conclusion

The Utility Modules in Qu1cksc0pe provide specialized analysis capabilities that enhance the main static and dynamic analysis features. These modules can be used individually or in combination to perform comprehensive malware analysis, detect known threats, identify packers, gather threat intelligence, and analyze security configurations.

By leveraging these utility modules, analysts can obtain a more complete understanding of potential threats, identify known malware through hash matching, determine if samples are packed, gather community intelligence through VirusTotal, and examine specific security aspects like Android application configurations.

---

