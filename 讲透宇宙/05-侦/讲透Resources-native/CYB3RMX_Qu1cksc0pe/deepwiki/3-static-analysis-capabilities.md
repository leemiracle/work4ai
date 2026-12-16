<!-- source: DeepWiki mcp.deepwiki.com · repo CYB3RMX/Qu1cksc0pe · page 3 Static Analysis Capabilities · fetched 2026-11-16 -->

# Static Analysis Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/apkAnalyzer.py](Modules/apkAnalyzer.py)
- [Modules/windows_static_analyzer.py](Modules/windows_static_analyzer.py)
- [README.md](README.md)
- [Systems/Windows/YaraRules_Windows/win.lumma_auto.yar](Systems/Windows/YaraRules_Windows/win.lumma_auto.yar)
- [qu1cksc0pe.py](qu1cksc0pe.py)
- [requirements.txt](requirements.txt)

</details>



This page documents the static analysis capabilities of Qu1cksc0pe, covering the various file types supported and the analysis methods employed. Static analysis refers to examining a file's content without executing it, allowing for safe inspection of potentially malicious files. For dynamic analysis features, see [Dynamic Analysis](#4).

## Overview of Static Analysis Support

Qu1cksc0pe provides comprehensive static analysis for multiple file types through a modular architecture that routes files to specialized analyzers based on their type. The static analysis system can identify malicious indicators, extract metadata, and generate detailed reports on a file's potential behavior and capabilities.

The following file types are supported for static analysis:

| File Type | Extensions | Specialized Analyzer |
|-----------|------------|----------------------|
| Windows Executables | .exe, .dll, .msi, .bin | windows_static_analyzer.py |
| Linux Executables | .elf, .bin | linux_static_analyzer.py |
| macOS Executables | .mach-o | apple_analyzer.py |
| Android Applications | .apk, .jar, .dex | apkAnalyzer.py |
| Documents | .doc, .docx, .pdf, .one, .rtf | document_analyzer.py |
| Archives | .zip, .rar, .ace | archiveAnalyzer.py |
| Network Captures | .pcap | pcap_analyzer.py |
| Scripts | .ps1 | powershell_analyzer.py |
| Email Files | .eml | email_analyzer.py |

Sources: [README.md:24-33](), [qu1cksc0pe.py:141-199]()

## Static Analysis Workflow

Below is a diagram illustrating the general static analysis workflow in Qu1cksc0pe:

```mermaid
flowchart TD
    A["Input File"] --> B["File Type Detection"]
    B --> C{"File Type Router"}
    
    C -->|Windows EXE/DLL| D["Windows Analyzer"]
    C -->|Linux ELF| E["Linux Analyzer"]
    C -->|MacOS Mach-O| F["macOS Analyzer"]
    C -->|Android APK/DEX/JAR| G["Android Analyzer"]
    C -->|Document Files| H["Document Analyzer"]
    C -->|Archive Files| I["Archive Analyzer"]
    C -->|PCAP Files| J["PCAP Analyzer"]
    C -->|PowerShell| K["PowerShell Analyzer"]
    C -->|Email Files| L["Email Analyzer"]
    
    D --> M["Common Analysis Features"]
    E --> M
    F --> M
    G --> M
    H --> M
    I --> M
    J --> M
    K --> M
    L --> M
    
    M --> N["API/Function Extraction"]
    M --> O["String Analysis"]
    M --> P["YARA Scanning"]
    M --> Q["Hash Calculation"]
    M --> R["File Structure Analysis"]
    
    N --> S["Categorized Findings"]
    O --> S
    P --> S
    Q --> S
    R --> S
    
    S --> T["JSON Report"]
```

Sources: [qu1cksc0pe.py:138-146](), [qu1cksc0pe.py:233-343]()

## File Type Detection and Analysis Routing

Qu1cksc0pe uses the `puremagic` library to determine the file type, then routes the analysis to specialized modules. The `BasicAnalyzer` function in `qu1cksc0pe.py` handles this routing process:

```mermaid
flowchart LR
    A["qu1cksc0pe.py"] --> B["puremagic.magic_file()"]
    B --> C{"File Type Check"}
    
    C -->|"Windows Executable"| D["windows_static_analyzer.py"]
    C -->|"ELF"| E["linux_static_analyzer.py"]
    C -->|"Mach-O"| F["apple_analyzer.py"]
    C -->|"Java archive/Dalvik"| G["apkAnalyzer.py"]
    C -->|"PCAP"| H["pcap_analyzer.py"]
    C -->|".ps1"| I["powershell_analyzer.py"]
    C -->|"email message"| J["email_analyzer.py"]
```

Sources: [qu1cksc0pe.py:138-199]()

## Windows Executable Analysis

The Windows analyzer (`windows_static_analyzer.py`) provides detailed static analysis for Windows PE (Portable Executable) files. It can analyze EXE, DLL, and MSI files and identify potential malicious indicators.

### Analysis Capabilities

- **PE Header Analysis**: Extracts information from PE headers
- **Import/Export Table Analysis**: Identifies and categorizes imported/exported functions
- **Section Analysis**: Analyzes PE sections, calculates entropy to detect obfuscation
- **API Categorization**: Categorizes Windows APIs by functionality
- **Debug Information Extraction**: Extracts PDB paths and debug signatures
- **YARA Rule Matching**: Scans files against predefined YARA rules
- **.NET Analysis**: Special capabilities for .NET executables
- **Embedded PE Detection**: Identifies embedded executable files
- **String Extraction**: Extracts and analyzes strings from the file
- **Registry Key Analysis**: Identifies registry keys that may indicate malicious behavior

### Windows API Categorization

Windows APIs are categorized into functional groups to help identify the file's capabilities:

| Category | Description | Security Significance |
|----------|-------------|------------------------|
| Registry | Registry manipulation functions | May indicate persistence or configuration changes |
| File | File operations | File creation, modification, deletion |
| Networking/Web | Network communication | Command & control, data exfiltration |
| Keyboard/Keylogging | Keyboard monitoring | Information theft |
| Process | Process manipulation | Code injection, anti-analysis |
| Memory Management | Memory operations | Buffer manipulation, injection |
| Dll/Resource Handling | DLL and resource operations | DLL injection, loading |
| Evasion/Bypassing | Security evasion techniques | Anti-analysis, sandbox evasion |
| System/Persistence | System configuration | Persistence mechanisms |
| Cryptography | Cryptographic operations | Encryption, decryption |
| Information Gathering | System information collection | Reconnaissance |

Sources: [windows_static_analyzer.py:95-109](), [windows_static_analyzer.py:138-228]()

### Windows Analysis Workflow

```mermaid
flowchart TD
    A["Windows PE File"] --> B["WindowsAnalyzer Class"]
    
    B --> C["File Type Detection"]
    C -->|".NET"| D["dotnet_file_analyzer()"]
    C -->|"MSI"| E["msi_file_analyzer()"]
    C -->|"Standard PE"| F["gather_windows_imports_and_exports()"]
    
    F --> G["api_categorizer()"]
    G --> H["dictcateg_parser()"]
    
    B --> I["dll_files()"]
    B --> J["get_debug_information()"]
    B --> K["scan_for_special_artifacts()"]
    B --> L["check_for_valid_registry_keys()"]
    B --> M["check_for_interesting_stuff()"]
    B --> N["detect_embedded_PE()"]
    B --> O["yara_rule_scanner()"]
    B --> P["section_parser()"]
    B --> Q["analyze_via_viv()"]
    B --> R["statistics_method()"]
    
    D --> S["YARA Scanning"]
    E --> S
    R --> S
    
    S --> T["report_writer()"]
```

Sources: [windows_static_analyzer.py:138-767]()

## Android Application Analysis

The Android analyzer (`apkAnalyzer.py`) provides comprehensive static analysis for Android applications, including APK, JAR, and DEX files.

### Analysis Capabilities

- **Manifest Analysis**: Extracts information from AndroidManifest.xml
- **Permission Analysis**: Categorizes permissions as normal or risky
- **Component Extraction**: Identifies activities, services, receivers, and providers
- **Library Analysis**: Analyzes native libraries in the APK
- **Source Code Analysis**: Decompiles and analyzes Java/Kotlin source code
- **YARA Rule Matching**: Scans files against predefined YARA rules
- **Malware Family Detection**: Identifies known malware families
- **URL and IP Extraction**: Extracts communication endpoints
- **Play Store Verification**: Checks if the app exists in Google Play Store

### Android Analysis Workflow

```mermaid
flowchart TD
    A["Android APK/JAR/DEX"] --> B["APKAnalyzer Class"]
    
    B --> C{"File Type Check"}
    C -->|"JAR"| D["PerformJAR()"]
    C -->|"DEX"| E["analyze_dex_file()"]
    C -->|"APK"| F["GeneralInformation()"]
    
    F --> G["Analyzer() - Permission Analysis"]
    G --> H["DeepScan() - Component Analysis"]
    H --> I["yara_rule_scanner()"]
    I --> J["MultiYaraScanner() - Library Analysis"]
    J --> K["Malware Family Detection"]
    K --> L["ScanSource() - Source Code Analysis"]
    L --> M["Get_IP_URL() - Endpoint Extraction"]
    
    D --> N["Decompilation"]
    E --> O["ScanSource()"]
    
    M --> P["report_writer()"]
```

Sources: [apkAnalyzer.py:109-585]()

## Document Analysis

The document analyzer can process various document formats to identify potentially malicious content.

### Supported Document Types

- Microsoft Office documents (.doc, .docx, .xls, .xlsx)
- PDF files (.pdf)
- OneNote documents (.one)
- HTML documents (.htm, .html)
- Rich Text Format documents (.rtf)

### Analysis Capabilities

- **Metadata Extraction**: Extracts document metadata
- **Macro Detection**: Identifies and extracts VBA macros
- **Embedded Object Detection**: Finds embedded files and objects
- **URL Extraction**: Identifies URLs and external links
- **Exploit Detection**: Identifies potential exploit indicators
- **File Carving**: Extracts embedded executables

Sources: [README.md:146-153]()

## Archive Analysis

The archive analyzer can extract and analyze content from archive files to identify malicious components.

### Supported Archive Types

- ZIP archives (.zip)
- RAR archives (.rar)
- ACE archives (.ace)

### Analysis Capabilities

- **Content Extraction**: Extracts archive contents for analysis
- **Malware Detection**: Analyzes extracted files for malicious content
- **Recursive Analysis**: Handles nested archives

Sources: [README.md:164-169]()

## Common Analysis Features

Several analysis capabilities are common across different file types:

### String Extraction

- Extracts human-readable strings from binary files
- Identifies interesting patterns like URLs, file paths, and commands
- Different string extraction methods for different file types

### YARA Rule Scanning

Qu1cksc0pe uses YARA rules to identify known malware patterns:

```mermaid
flowchart TD
    A["Target File"] --> B["yara_rule_scanner()"]
    B --> C["Compile YARA Rules"]
    C --> D["Match Rules Against File"]
    D --> E{"Matches Found?"}
    E -->|"Yes"| F["Report Matches with Offsets"]
    E -->|"No"| G["No Rules Matched"]
    F --> H["Add to JSON Report"]
```

Sources: [windows_static_analyzer.py:534-573](), [apkAnalyzer.py:148-190]()

### Hash Calculation

Generates and compares file hashes:

- **MD5**: Fast hash for basic file identification
- **SHA1**: More secure hash algorithm
- **SHA256**: Most secure hash for unique file identification
- **Imphash**: Import hash for Windows PE files

### Malware Family Detection

Qu1cksc0pe can identify malware families based on characteristic patterns:

- Analyzes code patterns and API usage
- Compares against known malware signatures
- Uses YARA rules for specific malware family detection

Sources: [apkAnalyzer.py:670-673]()

## Integration with External Systems

### VirusTotal Integration

Qu1cksc0pe can submit file hashes to VirusTotal to check for known malware:

- Requires a VirusTotal API key
- Provides detection rates and threat categories
- Shows CrowdSourced IDS reports

### Local Hash Database

Qu1cksc0pe maintains a local database of malware hashes for offline scanning:

- Compares file hashes against known malware
- Can be updated with the `--db_update` argument
- Supports folder scanning for multiple files

Sources: [qu1cksc0pe.py:262-269](), [qu1cksc0pe.py:308-324]()

## MITRE ATT&CK Mapping

Qu1cksc0pe can generate MITRE ATT&CK tables based on the analysis results:

- Maps identified APIs and behaviors to MITRE ATT&CK techniques
- Provides context for potential attack patterns
- Helps understand the malware's capabilities in standardized terms

Sources: [qu1cksc0pe.py:289-296](), [README.md:180-187]()

## Report Generation

Analysis results can be exported to JSON format for further processing:

```mermaid
flowchart TD
    A["Static Analysis Results"] --> B["JSON Reporting Structure"]
    B --> C["File Metadata"]
    B --> D["Hash Values"]
    B --> E["API Categorization"]
    B --> F["Matched YARA Rules"]
    B --> G["File Structure Analysis"]
    B --> H["Extracted Strings and Patterns"]
    
    C --> I["report_writer()"]
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J["JSON Report File"]
```

Sources: [windows_static_analyzer.py:574-577](), [apkAnalyzer.py:136-139]()

## Conclusion

Qu1cksc0pe's static analysis capabilities provide a comprehensive framework for analyzing various file types without executing them. The modular architecture allows for specialized analysis techniques tailored to each file type, while maintaining common analysis features across all modules. This approach enables efficient identification of potential threats and provides detailed insights into file behavior and capabilities.

---

