<!-- source: DeepWiki mcp.deepwiki.com · repo CYB3RMX/Qu1cksc0pe · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/apkAnalyzer.py](Modules/apkAnalyzer.py)
- [README.md](README.md)
- [Systems/Android/libScanner.conf](Systems/Android/libScanner.conf)
- [qu1cksc0pe.py](qu1cksc0pe.py)

</details>



Qu1cksc0pe is an all-in-one malware analysis toolkit designed to provide comprehensive static and dynamic analysis of various file types. It serves as a rapid triage and in-depth analysis tool for security researchers examining potentially malicious files.

For installation instructions, see [Installation and Setup](#1.1). For usage examples, see [Usage](#1.2).

## Purpose and Scope

Qu1cksc0pe extracts critical information from suspicious files to help researchers understand their capabilities and behaviors:

- DLL dependencies and API calls
- Function signatures and code patterns
- Embedded resources and executables
- Network indicators (URLs, IP addresses, emails)
- Security permissions and configurations
- Malware family identification through YARA rule matching

The tool supports multiple file formats including Windows executables, Linux ELF binaries, Android APKs, document files, archives, and more.

Sources: [README.md:7-19]()

## System Architecture

Qu1cksc0pe implements a modular architecture with a central dispatcher (`qu1cksc0pe.py`) that routes analysis tasks based on file type detection:

```mermaid
graph TD
    User(["User"]) -->|"Input"| Main["qu1cksc0pe.py"]
    Main -->|"File Type Detection"| BasicAnalyzer["BasicAnalyzer()"]
    
    BasicAnalyzer -->|"Windows"| WinAnalyzer["windows_static_analyzer.py"]
    BasicAnalyzer -->|"Linux"| LinuxAnalyzer["linux_static_analyzer.py"]
    BasicAnalyzer -->|"MacOS"| AppleAnalyzer["apple_analyzer.py"]
    BasicAnalyzer -->|"Android"| APKAnalyzer["apkAnalyzer.py"]
    BasicAnalyzer -->|"Document"| DocAnalyzer["document_analyzer.py"]
    BasicAnalyzer -->|"Archive"| ArchiveAnalyzer["archiveAnalyzer.py"]
    BasicAnalyzer -->|"PCAP"| PcapAnalyzer["pcap_analyzer.py"]
    BasicAnalyzer -->|"PowerShell"| PSAnalyzer["powershell_analyzer.py"]
    BasicAnalyzer -->|"Email"| EmailAnalyzer["email_analyzer.py"]
    
    Main -->|"--resource"| ResourceChecker["resourceChecker.py"]
    Main -->|"--hashscan"| HashScanner["hashScanner.py"]
    Main -->|"--sigcheck"| SigChecker["sigChecker.py"]
    Main -->|"--domain"| DomainCatcher["domainCatcher.py"]
    Main -->|"--packer"| PackerAnalyzer["packerAnalyzer.py"]
    Main -->|"--vtFile"| VTWrapper["VTwrapper.py"]
    Main -->|"--watch"| Emulator["emulator.py"]
    
    Emulator -->|"Windows"| WinDynamic["windows_dynamic_analyzer.py"]
    Emulator -->|"Android"| AndroidDynamic["android_dynamic_analyzer.py"]
```

Sources: [qu1cksc0pe.py:138-199](), [qu1cksc0pe.py:201-377]()

## Core Components

### File Type Detection and Analysis Dispatch

The `BasicAnalyzer` function in [qu1cksc0pe.py:138-199]() determines file type using the `puremagic` library and routes to specialized analyzers:

```mermaid
flowchart TD
    InputFile["Input File"] --> FileTypeDetection["fileType = pr.magic_file(analyzeFile)"]
    FileTypeDetection --> FileTypeCheck{"File Type Check"}
    
    FileTypeCheck -->|"Windows Executable"| WindowsAnalysis["windows_static_analyzer.py"]
    FileTypeCheck -->|"ELF"| LinuxAnalysis["linux_static_analyzer.py"]
    FileTypeCheck -->|"Mach-O"| MacOSAnalysis["apple_analyzer.py"]
    FileTypeCheck -->|"Java/Dalvik"| AndroidAnalysis["apkAnalyzer.py"]
    FileTypeCheck -->|"PCAP"| PCAPAnalysis["pcap_analyzer.py"]
    FileTypeCheck -->|"PowerShell"| PowerShellAnalysis["powershell_analyzer.py"]
    FileTypeCheck -->|"Email"| EmailAnalysis["email_analyzer.py"]
    FileTypeCheck -->|"Unsupported"| ErrorExit["err_exit()"]
```

Sources: [qu1cksc0pe.py:138-199]()

### Command Line Interface

Qu1cksc0pe provides a comprehensive CLI through the `argparse` module with the following key arguments:

| Argument | Function | Implementation |
|----------|----------|----------------|
| `--file` | Specify target file | `args.file` |
| `--analyze` | Perform basic analysis | `BasicAnalyzer(analyzeFile=args.file)` |
| `--resource` | Resource analysis | `execute_module("resourceChecker.py")` |
| `--hashscan` | Hash database check | `execute_module("hashScanner.py")` |
| `--sigcheck` | File signature scan | `execute_module("sigChecker.py")` |
| `--domain` | Extract URLs/IPs | `execute_module("domainCatcher.py")` |
| `--packer` | Packer detection | `execute_module("packerAnalyzer.py")` |
| `--vtFile` | VirusTotal integration | `execute_module("VTwrapper.py")` |
| `--watch` | Dynamic analysis | `execute_module("emulator.py")` |
| `--mitre` | MITRE ATT&CK mapping | `execute_module("mitre.py")` |
| `--console` | Interactive shell | `execute_module("console.py")` |

Sources: [qu1cksc0pe.py:108-129](), [qu1cksc0pe.py:234-350]()

## Analysis Modules

### Android Application Analysis

The Android analysis module (`apkAnalyzer.py`) demonstrates Qu1cksc0pe's comprehensive analysis capabilities:

```mermaid
graph TD
    APKFile(["Android APK File"]) --> APKAnalyzer["APKAnalyzer class"]
    
    APKAnalyzer --> MetadataExtraction["GeneralInformation()
    - App name
    - Package name
    - SDK version
    - Main activity"]
    
    APKAnalyzer --> PermissionAnalysis["Analyzer()
    - Extract permissions
    - Categorize risks"]
    
    APKAnalyzer --> ComponentAnalysis["DeepScan()
    - Activities
    - Services
    - Receivers
    - Providers"]
    
    APKAnalyzer --> MalwareDetection["yara_rule_scanner()
    - Pattern matching
    - Malware signatures"]
    
    APKAnalyzer --> SourceCodeAnalysis["ScanSource()
    - Code pattern detection
    - Security issues"]
    
    APKAnalyzer --> NetworkIndicators["Get_IP_URL()
    - URL extraction
    - IP address detection"]
    
    APKAnalyzer --> FamilyDetection["andro_familydetect.py
    - Malware family identification"]
    
    MetadataExtraction --> JSONReport["Analysis Report (JSON)"]
    PermissionAnalysis --> JSONReport
    ComponentAnalysis --> JSONReport
    MalwareDetection --> JSONReport
    SourceCodeAnalysis --> JSONReport
    NetworkIndicators --> JSONReport
    FamilyDetection --> JSONReport
```

Sources: [Modules/apkAnalyzer.py:109-612](), [Modules/apkAnalyzer.py:613-686]()

The `APKAnalyzer` class implements a comprehensive set of analysis methods:
- `GeneralInformation()`: Extracts app metadata and Google Play Store presence
- `Analyzer()`: Evaluates permissions and categorizes them by risk level
- `DeepScan()`: Identifies app components (activities, services, receivers, providers)
- `yara_rule_scanner()`: Applies YARA rules from `Systems/Android/YaraRules/`
- `ScanSource()`: Analyzes decompiled source code for security issues
- `MultiYaraScanner()`: Performs YARA analysis on library files
- `Get_IP_URL()`: Extracts network indicators including IPs and URLs

Sources: [Modules/apkAnalyzer.py:109-443]()

## Key Analysis Components

Qu1cksc0pe implements several critical analysis mechanisms:

1. **File Type Detection**: Uses `puremagic` library to identify file types
   ```python
   fileType = str(pr.magic_file(analyzeFile))
   ```

2. **Static Analysis**: Type-specific analyzers extract metadata, structure, and indicators
   - Windows: PE headers, imports/exports, API calls
   - Android: Permissions, components, decompiled code
   - Linux: ELF headers, sections, symbols

3. **Dynamic Analysis**: Runtime behavior monitoring
   - Windows: Process monitoring, memory analysis, network connections
   - Android: Application runtime behavior, logcat monitoring

4. **Utility Analysis**:
   - Hash checking against malware databases
   - Resource extraction and analysis
   - Domain and URL extraction
   - File signature scanning and carving
   - Packer detection
   - YARA rule matching

Sources: [qu1cksc0pe.py:138-199](), [Modules/apkAnalyzer.py:148-190]()

## Supported File Types and Features

| File Type | Main Analyzer | Analysis Capabilities |
|-----------|--------------|------------------------|
| Windows Executables (.exe, .dll, .msi) | `windows_static_analyzer.py` | PE Headers, Import/Export Tables, API Categorization, YARA Scanning, Process Monitoring (Dynamic) |
| Linux Executables (.elf) | `linux_static_analyzer.py` | ELF Headers, Sections, Symbols, Function Analysis |
| MacOS Executables (mach-o) | `apple_analyzer.py` | Mach-O Headers, Load Commands, Symbol Analysis |
| Android Files (.apk, .jar, .dex) | `apkAnalyzer.py` | Permissions, Components, Decompiled Source, Malware Family Detection, Runtime Monitoring (APK only) |
| Document Files | `document_analyzer.py` | Embedded Objects, Macros, Links, Extraction of Hidden Content |
| Archive Files (.zip, .rar, .ace) | `archiveAnalyzer.py` | Content Extraction, Embedded File Detection |
| PCAP Files (.pcap) | `pcap_analyzer.py` | URL Extraction, DNS Queries, Traffic Analysis |
| PowerShell Scripts | `powershell_analyzer.py` | Obfuscation Detection, Payload Extraction |
| Email Files (.eml) | `email_analyzer.py` | Header Analysis, Attachment Analysis, Domain Checking |

Sources: [README.md:21-34](), [qu1cksc0pe.py:142-198]()

## Analysis Workflow

A typical analysis workflow in Qu1cksc0pe follows these steps:

```mermaid
flowchart TD
    Start(["Begin Analysis"]) --> FileInput["python qu1cksc0pe.py --file suspicious_file --analyze"]
    
    FileInput --> BasicAnalyzer["BasicAnalyzer()"]
    BasicAnalyzer --> FileTypeDetection["File Type Detection (puremagic)"]
    
    FileTypeDetection --> SpecificAnalyzer["Type-Specific Analyzer"]
    SpecificAnalyzer --> BasicResults["Basic Analysis Results"]
    
    BasicResults --> AdditionalOptions{"Additional Analysis?"}
    
    AdditionalOptions -->|"--resource"| ResourceAnalysis["Resource Analysis
    - Extract embedded files
    - Analyze resources"]
    
    AdditionalOptions -->|"--hashscan"| HashAnalysis["Hash Analysis
    - Compare with malware DB
    - Identify known threats"]
    
    AdditionalOptions -->|"--sigcheck"| SignatureAnalysis["Signature Analysis
    - Detect file signatures
    - Extract embedded executables"]
    
    AdditionalOptions -->|"--domain"| DomainAnalysis["Domain Analysis
    - Extract URLs
    - Identify IP addresses"]
    
    AdditionalOptions -->|"--watch"| DynamicAnalysis["Dynamic Analysis
    - Monitor process behavior
    - Track network activity"]
    
    AdditionalOptions -->|"--mitre"| MitreAnalysis["MITRE ATT&CK Mapping
    - Identify techniques
    - Map to tactics"]
    
    ResourceAnalysis --> FinalResults["Complete Analysis Results"]
    HashAnalysis --> FinalResults
    SignatureAnalysis --> FinalResults
    DomainAnalysis --> FinalResults
    DynamicAnalysis --> FinalResults
    MitreAnalysis --> FinalResults
    
    FinalResults -->|"--report"| JSONReport["JSON Report Generation"]
```

Sources: [qu1cksc0pe.py:138-199](), [qu1cksc0pe.py:234-350](), [README.md:103-160]()

## Execution Flow

The main execution flow in Qu1cksc0pe begins with the `main()` function in `qu1cksc0pe.py`:

```mermaid
sequenceDiagram
    participant Main as main()
    participant QScope as Qu1cksc0pe()
    participant BA as BasicAnalyzer()
    participant TypeAnalyzer as Type-Specific Analyzer
    participant Utilities as Utility Modules
    
    Main->>QScope: Call Qu1cksc0pe()
    QScope->>QScope: Parse command-line arguments
    
    alt --analyze flag
        QScope->>BA: BasicAnalyzer(args.file)
        BA->>BA: Detect file type with puremagic
        BA->>TypeAnalyzer: Dispatch to appropriate analyzer
        TypeAnalyzer->>TypeAnalyzer: Perform static analysis
    end
    
    alt Additional analysis flags
        QScope->>Utilities: Execute additional analysis modules
        Utilities->>Utilities: Perform specialized analysis
    end
    
    alt --report flag
        TypeAnalyzer->>TypeAnalyzer: Generate JSON report
    end
    
    QScope->>Main: Return to main
    Main->>Main: Call cleanup_junks()
```

Sources: [qu1cksc0pe.py:387-398](), [qu1cksc0pe.py:202-350]()

## Configuration and Resources

Qu1cksc0pe uses configuration files and resources to support its analysis capabilities:

- **Android Analysis**: Configuration file at `Systems/Android/libScanner.conf` specifies paths for YARA rules and the decompiler
- **YARA Rules**: Located in system-specific directories like `Systems/Android/YaraRules/`
- **Detection Patterns**: JSON files containing regex patterns for code analysis
- **Malware Hash Database**: For identifying known malicious files

The system handles path resolution across different operating systems and can be installed system-wide or run from any directory.

Sources: [Modules/apkAnalyzer.py:1-101](), [Systems/Android/libScanner.conf:1-6]()

## Summary

Qu1cksc0pe provides a comprehensive framework for malware analysis with both static and dynamic capabilities. Its modular design allows for easy extension and customization, while the built-in analysis features cover a wide range of file types and techniques. The tool is targeted at security researchers and malware analysts who need to rapidly assess suspicious files and understand their capabilities.

For more detailed information about specific components, please refer to the following pages:
- [Installation and Setup](#1.1)
- [Usage](#1.2)
- [Static Analysis Capabilities](#3)
- [Dynamic Analysis](#4)
- [Utility Modules](#5)

Sources: [README.md:7-19](), [README.md:103-228]()

---

