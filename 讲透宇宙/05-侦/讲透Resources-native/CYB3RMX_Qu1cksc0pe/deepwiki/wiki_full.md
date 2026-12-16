# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/andro_familydetect.py](Modules/andro_familydetect.py)
- [Modules/archiveAnalyzer.py](Modules/archiveAnalyzer.py)
- [Modules/windows_static_analyzer.py](Modules/windows_static_analyzer.py)
- [Systems/Windows/YaraRules_Windows/win.lumma_auto.yar](Systems/Windows/YaraRules_Windows/win.lumma_auto.yar)
- [requirements.txt](requirements.txt)
- [setup.ps1](setup.ps1)
- [setup.sh](setup.sh)

</details>



This document provides detailed instructions for installing and configuring Qu1cksc0pe, a comprehensive malware analysis tool. Qu1cksc0pe supports multiple operating systems including Linux, macOS, and Windows. For usage instructions after installation, see [Usage](#1.2).

## System Requirements

Before installing Qu1cksc0pe, ensure your system meets the following requirements:

| Operating System | Requirements |
|------------------|--------------|
| Linux            | - Python 3.x<br>- Package manager (apt, pacman)<br>- Git |
| macOS            | - Python 3.x<br>- Git |
| Windows          | - Python 3.10 or higher<br>- Git<br>- PowerShell |

Sources: [setup.ps1:17-21](), [setup.sh:16-26]()

## Installation Process Overview

The installation process for Qu1cksc0pe follows these general steps:

```mermaid
flowchart TD
    Start([Start Installation]) --> Clone["Clone Repository"]
    Clone --> CheckOS{Check Operating System}
    CheckOS -->|Linux/macOS| RunBash["Run setup.sh script"]
    CheckOS -->|Windows| RunPS["Run setup.ps1 script"]
    RunBash --> Dependencies["Install Dependencies"]
    RunPS --> Dependencies
    Dependencies --> Setup["Set up sc0pe_Base folder"]
    Setup --> ExternalTools["Install/Configure External Tools"]
    ExternalTools --> Complete([Installation Complete])
```

Sources: [setup.sh](), [setup.ps1]()

## Python Dependencies

Qu1cksc0pe relies on numerous Python libraries for its functionality. These dependencies are listed in the `requirements.txt` file and will be automatically installed during the setup process.

Key dependencies include:

| Category | Dependencies |
|----------|--------------|
| Core Analysis | puremagic, python-magic, pefile, lief, yara-python |
| Android Analysis | androguard, pyaxmlparser, frida-tools |
| Document Analysis | oletools, pdfminer.six |
| Archive Handling | rarfile, acefile |
| Network Analysis | dpkt, pyja3, requests, pydnsbl |
| UI & Formatting | rich, colorama, tqdm, prompt_toolkit |
| Code Analysis | flare-floss, vivisect, pycryptodome |

Sources: [requirements.txt]()

## Installation on Linux/macOS

### Step 1: Clone the Repository

```bash
git clone https://github.com/CYB3RMX/Qu1cksc0pe.git
cd Qu1cksc0pe
```

### Step 2: Run the Setup Script

The setup script will automatically install all required dependencies and configure the environment.

```bash
chmod +x setup.sh
./setup.sh
```

The setup process performs the following actions:

```mermaid
flowchart TD
    Start([Start setup.sh]) --> DetectPM["Detect Package Manager"]
    DetectPM --> CheckPip{"Check if pip3 exists"}
    CheckPip -->|Yes| InstallPyModules["Install Python modules"]
    CheckPip -->|No| InstallPip["Install pip3"] --> InstallPyModules
    InstallPyModules --> CreateSc0peBase["Create sc0pe_Base folder in home directory"]
    CreateSc0peBase --> CheckADB{"Check if ADB exists"}
    CheckADB -->|Yes| JadxCheck["Check for JADX"]
    CheckADB -->|No| InstallADB["Install ADB"] --> JadxCheck
    JadxCheck -->|Not found| DownloadJadx["Download and setup JADX"]
    JadxCheck -->|Found| CheckStrings["Check for strings command"]
    DownloadJadx --> CheckStrings
    CheckStrings -->|Not found| InstallStrings["Install binutils (strings)"]
    CheckStrings -->|Found| CheckDos2Unix["Check for dos2unix"]
    InstallStrings --> CheckDos2Unix
    CheckDos2Unix -->|Not found| InstallDos2Unix["Install dos2unix"]
    CheckDos2Unix -->|Found| CheckPyOneNote["Check for pyOneNote"]
    InstallDos2Unix --> CheckPyOneNote
    CheckPyOneNote -->|Not found| InstallPyOneNote["Install pyOneNote"]
    CheckPyOneNote -->|Found| InstallMono["Install mono-complete"]
    InstallPyOneNote --> InstallMono
    InstallMono --> Complete([Setup Complete])
```

Sources: [setup.sh:14-102]()

## Installation on Windows

### Step 1: Clone the Repository

```powershell
git clone https://github.com/CYB3RMX/Qu1cksc0pe.git
cd Qu1cksc0pe
```

### Step 2: Run the Setup Script

```powershell
.\setup.ps1
```

The Windows setup process performs the following actions:

```mermaid
flowchart TD
    Start([Start setup.ps1]) --> CheckPython{"Check Python"}
    CheckPython -->|Not found| Exit([Exit with error])
    CheckPython -->|Found| CheckPip{"Check pip"}
    CheckPip -->|Not found| ExitPip([Exit with error])
    CheckPip -->|Found| InstallModules["Install Python modules"]
    InstallModules --> CheckGit{"Check Git"}
    CheckGit -->|Not found| ExitGit([Exit with error])
    CheckGit -->|Found| CheckSc0peBase{"Check sc0pe_Base folder"}
    CheckSc0peBase -->|Not found| CreateFolder["Create sc0pe_Base folder"]
    CheckSc0peBase -->|Found| CheckJadx{"Check Jadx"}
    CreateFolder --> CheckJadx
    CheckJadx -->|Not found| InstallJadx["Download and setup Jadx"]
    CheckJadx -->|Found| CheckFile{"Check file command"}
    InstallJadx --> CheckFile
    CheckFile -->|Not found| InstallFile["Install file command"]
    CheckFile -->|Found| CheckStrings{"Check strings command"}
    InstallFile --> CheckStrings
    CheckStrings -->|Not found| InstallStrings["Install strings command"]
    CheckStrings -->|Found| CheckPyOneNote{"Check pyOneNote"}
    InstallStrings --> CheckPyOneNote
    CheckPyOneNote -->|Not found| InstallPyOneNote["Install pyOneNote"]
    CheckPyOneNote -->|Found| CheckPlatformTools{"Check Android Platform Tools"}
    InstallPyOneNote --> CheckPlatformTools
    CheckPlatformTools -->|Not found| InstallPlatformTools["Install Android Platform Tools"]
    CheckPlatformTools -->|Found| Complete([Setup Complete])
    InstallPlatformTools --> Complete
```

Sources: [setup.ps1:12-130]()

## Directory Structure

After installation, Qu1cksc0pe creates the following directory structure:

```mermaid
flowchart TD
    Root["Qu1cksc0pe Repository"] --> Modules["Modules/"]
    Root --> Systems["Systems/"]
    Root --> Tools["Tools/"]
    Root --> Scripts["setup scripts"]
    
    Modules --> Analyzers["Analysis Modules
    - windows_static_analyzer.py
    - linux_static_analyzer.py
    - apple_analyzer.py
    - apkAnalyzer.py
    - etc."]
    
    Systems --> OSSpecific["OS-Specific Components
    - Windows/
    - Linux/
    - Android/
    - Multiple/"]
    
    OSSpecific --> Rules["YARA Rules"]
    OSSpecific --> Config["Configuration Files"]
    OSSpecific --> Patterns["Detection Patterns"]
    
    External["External Directory
    (HOME/sc0pe_Base)"] --> Jadx["JADX Decompiler"]
    External --> PlatformTools["Android Platform Tools"]
```

Sources: [setup.sh:40-47](), [setup.ps1:43-50]()

## Tool Dependencies

Qu1cksc0pe depends on several external tools that are installed during the setup process:

| Tool | Purpose | Installation Location |
|------|---------|----------------------|
| JADX | Android APK decompiler | ~/sc0pe_Base/jadx/ |
| ADB | Android Debug Bridge | System package or ~/sc0pe_Base/platform-tools/ (Windows) |
| strings | String extraction utility | System package or C:\Windows\System32\ (Windows) |
| file | File type detection | System package or C:\Windows\System32\ (Windows) |
| pyOneNote | OneNote file parser | Installed via pip |
| mono-complete | .NET framework for Linux | System package |

Sources: [setup.sh:50-102](), [setup.ps1:52-130]()

## System Configuration

During installation, Qu1cksc0pe also configures system paths and settings to ensure proper operation of the analysis tools.

### Configuration Files

Key configuration files include:

| File | Purpose |
|------|---------|
| Systems/Windows/windows.conf | Configuration for Windows file analysis |
| Systems/Linux/linux.conf | Configuration for Linux file analysis |
| Systems/Android/libScanner.conf | Configuration for Android APK analysis |
| Systems/Multiple/multiple.conf | Configuration for multi-platform analysis |

Sources: [windows_static_analyzer.py:129-131](), [archiveAnalyzer.py:185-187]()

### Path Configuration

The tool creates a `.path_handler` file that stores the path to the Qu1cksc0pe installation directory, which is used by various modules to locate resources:

```mermaid
flowchart LR
    PathHandler[".path_handler file"] --> ModuleImports["Module Path Imports"]
    PathHandler --> ResourceLocations["Resource Locations"]
    PathHandler --> ConfigurationFiles["Configuration Files"]
    
    ModuleImports --> WindowsAnalyzer["windows_static_analyzer.py"]
    ModuleImports --> AndroidAnalyzer["apkAnalyzer.py"]
    ModuleImports --> OtherModules["Other Analysis Modules"]
    
    ResourceLocations --> YaraRules["YARA Rules"]
    ResourceLocations --> PatternFiles["Pattern Files"]
    ResourceLocations --> Databases["Detection Databases"]
```

Sources: [windows_static_analyzer.py:81-82](), [andro_familydetect.py:45-46](), [archiveAnalyzer.py:50]()

## Verification

After installation, you can verify that Qu1cksc0pe is properly set up by running:

```bash
python qu1cksc0pe.py --help
```

This should display the help menu with available commands and options.

## Troubleshooting

If you encounter issues during installation:

1. **Missing Python modules**: Ensure pip is properly installed and run:
   ```bash
   pip install -r requirements.txt
   ```

2. **External tools not found**: The setup scripts should install necessary tools, but if they fail, install them manually:
   - On Linux: `sudo apt install adb binutils dos2unix mono-complete`
   - On Windows: Download and install the tools from their official sources

3. **Permission issues**: Ensure you have proper permissions to install packages:
   - On Linux/macOS: Try running setup.sh with sudo
   - On Windows: Run PowerShell as Administrator

4. **Path issues**: If tools are installed but not found, ensure they are in your system PATH

## Next Steps

Once Qu1cksc0pe is installed and configured, you can proceed to [Usage](#1.2) to learn how to analyze different types of files with the tool.

---

# Page: Usage

# Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/apkAnalyzer.py](Modules/apkAnalyzer.py)
- [Modules/console.py](Modules/console.py)
- [Modules/email_analyzer.py](Modules/email_analyzer.py)
- [Modules/pcap_analyzer.py](Modules/pcap_analyzer.py)
- [README.md](README.md)
- [qu1cksc0pe.py](qu1cksc0pe.py)

</details>



This page documents how to use Qu1cksc0pe for analyzing suspicious files. Qu1cksc0pe is an all-in-one malware analysis tool that can analyze many file types, including Windows executables, Linux binaries, Android applications, document files, and more. For information about installation and setup, see [Installation and Setup](#1.1).

## Basic Command Syntax

Qu1cksc0pe's basic usage follows this syntax:

```
python qu1cksc0pe.py --file <filename> --<analysis_option>
```

Where `<analysis_option>` specifies what type of analysis to perform, such as `--analyze`, `--resource`, `--hashscan`, etc.

### Basic File Analysis

The most common command to analyze a suspicious file:

```
python qu1cksc0pe.py --file suspicious_file --analyze
```

This automatically detects the file type and runs the appropriate analyzer module.

Sources: [README.md:35-38](), [qu1cksc0pe.py:138-148]()

## Command Line Interface Overview

### Analysis Workflow

The diagram below shows the basic analysis workflow when using Qu1cksc0pe:

```mermaid
flowchart TD
    Start("User executes Qu1cksc0pe")
    FileInput("Specify file with --file")
    FileDetection("File type detection")
    AnalysisType("Select analysis type")
    AnalysisExecution("Execute appropriate analyzer")
    Results("View analysis results")
    
    Start --> FileInput
    FileInput --> FileDetection
    FileDetection --> AnalysisType
    AnalysisType --> AnalysisExecution
    AnalysisExecution --> Results
    
    subgraph "Analysis Options"
        Basic["--analyze: Basic analysis"]
        Resource["--resource: Resource analysis"]
        HashScan["--hashscan: Hash database check"]
        SigCheck["--sigcheck: File signature analysis"]
        Domain["--domain: Extract URLs/domains"]
        VT["--vtFile: VirusTotal scan"]
        Dynamic["--watch: Dynamic analysis"]
    end
    
    AnalysisType --> Basic
    AnalysisType --> Resource
    AnalysisType --> HashScan
    AnalysisType --> SigCheck
    AnalysisType --> Domain
    AnalysisType --> VT
    AnalysisType --> Dynamic
```

Sources: [qu1cksc0pe.py:131-135](), [qu1cksc0pe.py:202-376]()

### Available Command Line Arguments

Here's a table of the main command line arguments available in Qu1cksc0pe:

| Argument | Description |
|----------|-------------|
| `--file` | Specify a file to scan or analyze |
| `--folder` | Specify a folder to scan or analyze |
| `--analyze` | Analyze target file |
| `--archive` | Analyze archive files |
| `--console` | Use Qu1cksc0pe on interactive shell |
| `--db_update` | Update malware hash database |
| `--docs` | Analyze document files |
| `--domain` | Extract URLs and IP addresses from file |
| `--hashscan` | Scan target file's hash in local database |
| `--install` | Install or Uninstall Qu1cksc0pe |
| `--key_init` | Enter your VirusTotal API key |
| `--lang` | Detect programming language |
| `--mitre` | Generate MITRE ATT&CK table for target sample |
| `--packer` | Check if your file is packed with common packers |
| `--resource` | Analyze resources in target file |
| `--report` | Export analysis reports into a file (JSON Format) |
| `--watch` | Perform dynamic analysis against Windows/Android files |
| `--sigcheck` | Scan file signatures in target file |
| `--vtFile` | Scan your file with VirusTotal API |

Sources: [qu1cksc0pe.py:109-129]()

## Analysis Types

Qu1cksc0pe supports multiple types of analysis for different file formats.

### File Type Detection and Analysis Flow

```mermaid
flowchart TD
    File["Input File"] --> BasicAnalyzer["BasicAnalyzer()"]
    BasicAnalyzer --> FileTypeCheck{"File Type\nDetection"}
    
    FileTypeCheck --> |"Windows EXE/DLL"| WinAnalyzer["windows_static_analyzer.py"]
    FileTypeCheck --> |"Linux ELF"| LinuxAnalyzer["linux_static_analyzer.py"]
    FileTypeCheck --> |"MacOS Mach-O"| MacAnalyzer["apple_analyzer.py"]
    FileTypeCheck --> |"Android APK/JAR/DEX"| AndroidAnalyzer["apkAnalyzer.py"]
    FileTypeCheck --> |"PCAP"| PcapAnalyzer["pcap_analyzer.py"]
    FileTypeCheck --> |"PowerShell"| PSAnalyzer["powershell_analyzer.py"]
    FileTypeCheck --> |"Email"| EmailAnalyzer["email_analyzer.py"]
    
    subgraph "Additional Analysis Options"
        Documents["--docs: document_analyzer.py"]
        Archives["--archive: archiveAnalyzer.py"]
    end
    
    File --> Documents
    File --> Archives
```

Sources: [qu1cksc0pe.py:138-199]()

### Static Analysis

Static analysis examines a file without executing it. This is the primary function of Qu1cksc0pe and is invoked using the `--analyze` flag. Based on the file type, Qu1cksc0pe automatically selects the appropriate analysis module.

```
python qu1cksc0pe.py --file suspicious_file --analyze
```

For specific file types, you can use specialized analysis flags:

- Document files: `--docs`
- Archive files: `--archive`

Sources: [README.md:103-108](), [qu1cksc0pe.py:233-260]()

### Resource Analysis

Extract and analyze resources embedded in the file:

```
python qu1cksc0pe.py --file suspicious_file --resource
```

This is particularly effective for .NET executables and Android APKs, allowing you to detect and extract embedded payloads.

Sources: [README.md:110-118](), [qu1cksc0pe.py:280-287]()

### Hash Scanning

Check if the file's hash matches known malware in the built-in database:

```
python qu1cksc0pe.py --file suspicious_file --hashscan
```

You can also scan entire directories:

```
python qu1cksc0pe.py --folder suspicious_directory --hashscan
```

Sources: [README.md:120-132](), [qu1cksc0pe.py:262-269]()

### File Signature Analysis

Detect and extract embedded executable files:

```
python qu1cksc0pe.py --file suspicious_file --sigcheck
```

This is useful for detecting embedded malware and for analyzing large files (over 50MB) where traditional analysis might be slow.

Sources: [README.md:171-179](), [qu1cksc0pe.py:271-278]()

### Domain and URL Extraction

Extract URLs, IP addresses, and domains from a file:

```
python qu1cksc0pe.py --file suspicious_file --domain
```

Sources: [qu1cksc0pe.py:335-342]()

### VirusTotal Integration

Scan a file using the VirusTotal API:

```
python qu1cksc0pe.py --file suspicious_file --vtFile
```

Note: This requires setting up your VirusTotal API key first using:

```
python qu1cksc0pe.py --key_init
```

Sources: [README.md:134-141](), [qu1cksc0pe.py:307-324](), [qu1cksc0pe.py:356-369]()

### MITRE ATT&CK Technique Extraction

Generate a MITRE ATT&CK table for Windows executables:

```
python qu1cksc0pe.py --file suspicious_file --mitre
```

Sources: [README.md:180-187](), [qu1cksc0pe.py:289-296]()

### Programming Language Detection

Detect the programming language used to create the binary:

```
python qu1cksc0pe.py --file suspicious_file --lang
```

Sources: [README.md:189-193](), [qu1cksc0pe.py:298-305]()

## Dynamic Analysis

Dynamic analysis executes the file in a controlled environment to observe its behavior. This is invoked using the `--watch` flag:

```
python qu1cksc0pe.py --watch
```

Currently, dynamic analysis is supported for Windows executables and Android APK files.

Sources: [README.md:202-213](), [qu1cksc0pe.py:344-346]()

## Interactive Console

Qu1cksc0pe includes an interactive shell mode that provides a command-line interface for performing various analyses:

```
python qu1cksc0pe.py --console
```

The interactive shell allows you to set target files or folders and run different types of analyses without having to specify the full command line each time.

```mermaid
flowchart TD
    Start["qu1cksc0pe.py --console"] --> Shell["Interactive Shell"]
    Shell --> Commands{"Available\nCommands"}
    
    Commands --> |"set target-file"| SetFile["Specify file for analysis"]
    Commands --> |"set target-folder"| SetFolder["Specify folder for analysis"]
    Commands --> |"analyze windows/linux/android/osx"| AnalyzeOS["Analyze file for specific OS"]
    Commands --> |"document"| AnalyzeDoc["Analyze document files"]
    Commands --> |"domain"| ExtractDomain["Extract URLs/domains"]
    Commands --> |"language"| DetectLang["Detect programming language"]
    Commands --> |"packer"| CheckPacker["Check for packers"]
    Commands --> |"resource-scan"| ScanResource["Scan file resources"]
    Commands --> |"sigcheck"| CheckSig["Analyze file signatures"]
    Commands --> |"hash-scan"| ScanHash["Scan file hashes"]
    Commands --> |"virustotal"| ScanVT["Scan with VirusTotal"]
    Commands --> |"exit"| Exit["Exit shell"]
    Commands --> |"clear"| Clear["Clear screen"]
```

Sources: [README.md:195-199](), [Modules/console.py:98-355]()

## Report Generation

You can generate a JSON report of the analysis results by adding the `--report` flag:

```
python qu1cksc0pe.py --file suspicious_file --analyze --report
```

This creates a JSON file containing all the analysis results.

Sources: [qu1cksc0pe.py:125](), [qu1cksc0pe.py:144-147]()

## Specialized Analysis Examples

### Document File Analysis

Analyze document files (Word, Excel, PDF, OneNote, HTML, RTF):

```
python qu1cksc0pe.py --file suspicious_document --docs
```

This can detect and extract malicious links or embedded payloads from document files.

Sources: [README.md:143-159]()

### Archive File Analysis

Analyze archive files (ZIP, RAR, ACE):

```
python qu1cksc0pe.py --file suspicious_archive --archive
```

This checks for suspicious files within archives.

Sources: [README.md:160-169]()

### PCAP File Analysis

Analyze PCAP network capture files:

```
python qu1cksc0pe.py --file suspicious.pcap --analyze
```

This extracts URLs, DNS queries, and can detect embedded executables in network traffic.

Sources: [Modules/pcap_analyzer.py:48-230]()

### Email File Analysis

Analyze email files (.eml):

```
python qu1cksc0pe.py --file suspicious.eml --analyze
```

This extracts and analyzes attachments, checks sender domains against blacklists, and more.

Sources: [Modules/email_analyzer.py:42-159]()

### Android Application Analysis

Analyze Android APK files:

```
python qu1cksc0pe.py --file suspicious.apk --analyze
```

This analyzes permissions, activities, services, embedded URLs, and can detect malware families.

Sources: [README.md:202-208](), [Modules/apkAnalyzer.py:109-613]()

## Examples for Common Analysis Scenarios

### Basic Malware Triage

For basic analysis of a suspicious file:

```
python qu1cksc0pe.py --file suspicious_file --analyze
```

### Comprehensive Analysis

For a more comprehensive analysis including resources, domains, and VirusTotal:

```
python qu1cksc0pe.py --file suspicious_file --analyze --resource --domain --vtFile
```

### Analyzing Folders

For scanning multiple files in a directory:

```
python qu1cksc0pe.py --folder suspicious_directory --hashscan
```

### Dynamic Analysis

For performing dynamic analysis on a Windows executable:

```
python qu1cksc0pe.py --watch
```

Then follow the interactive prompts to select and execute the file.

Sources: [README.md:210-213]()

---

# Page: Core System Architecture

# Core System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/android_dynamic_analyzer.py](Modules/android_dynamic_analyzer.py)
- [Modules/apkAnalyzer.py](Modules/apkAnalyzer.py)
- [Modules/emulator.py](Modules/emulator.py)
- [Modules/utils.py](Modules/utils.py)
- [Modules/windows_dynamic_analyzer.py](Modules/windows_dynamic_analyzer.py)
- [Modules/windows_process_reader.py](Modules/windows_process_reader.py)
- [README.md](README.md)
- [Systems/Multiple/whitelist_domains.txt](Systems/Multiple/whitelist_domains.txt)
- [qu1cksc0pe.py](qu1cksc0pe.py)

</details>



This page provides a comprehensive overview of the Qu1cksc0pe's core architecture, including its main components, execution flows, and how different modules interact with each other. For information about specific analysis capabilities, see [Static Analysis Capabilities](#3) and [Dynamic Analysis](#4).

## System Overview

Qu1cksc0pe is built as a modular malware analysis framework that processes various file types through specialized analyzers. The architecture follows a dispatcher pattern, where the main module identifies file types and routes them to appropriate analysis modules.

```mermaid
flowchart TD
    subgraph "Core Architecture"
        Main["qu1cksc0pe.py
        Main Controller"]
        FileDetect["File Type
        Detection"]
        DispatchLogic["Dispatch Logic
        BasicAnalyzer()"]
        CLIParser["Command Line
        Parser"]
        Console["Interactive Console
        console.py"]
        
        Main --> CLIParser
        CLIParser --> DispatchLogic
        Main --> FileDetect
        FileDetect --> DispatchLogic
        Main --> Console
    end
    
    subgraph "Analysis Modules"
        WinAnalyzer["Windows Static Analyzer"]
        LinuxAnalyzer["Linux Static Analyzer"]
        AppleAnalyzer["Apple/macOS Analyzer"]
        AndroidAnalyzer["Android Analyzer"]
        DocumentAnalyzer["Document Analyzer"]
        OtherAnalyzers["Other Analyzers
        (Archive, PCAP, PowerShell, Email)"]
    end
    
    subgraph "Utility Modules"
        HashScanner["Hash Scanner"]
        ResourceChecker["Resource Checker"]
        DomainCatcher["Domain Catcher"]
        SignatureChecker["Signature Checker"]
        PackerAnalyzer["Packer Analyzer"]
        VTWrapper["VirusTotal Wrapper"]
    end
    
    subgraph "Dynamic Analysis"
        Emulator["emulator.py"]
        WinDynamic["Windows Dynamic Analyzer"]
        AndroidDynamic["Android Dynamic Analyzer"]
    end
    
    DispatchLogic --> WinAnalyzer
    DispatchLogic --> LinuxAnalyzer
    DispatchLogic --> AppleAnalyzer
    DispatchLogic --> AndroidAnalyzer
    DispatchLogic --> DocumentAnalyzer
    DispatchLogic --> OtherAnalyzers
    
    CLIParser --> HashScanner
    CLIParser --> ResourceChecker
    CLIParser --> DomainCatcher
    CLIParser --> SignatureChecker
    CLIParser --> PackerAnalyzer
    CLIParser --> VTWrapper
    
    CLIParser --> Emulator
    Emulator --> WinDynamic
    Emulator --> AndroidDynamic
```

Sources: [qu1cksc0pe.py:1-399](), [Modules/utils.py:1-105]()

## Main Execution Flow

Qu1cksc0pe's execution flow begins with parsing command-line arguments, detecting the file type, and dispatching to the appropriate analyzer or utility module.

```mermaid
sequenceDiagram
    participant User
    participant Main as "qu1cksc0pe.py"
    participant FileDetect as "File Type Detection"
    participant Analyzer as "Static Analyzer"
    participant Utility as "Utility Module"
    participant Dynamic as "Dynamic Analysis"

    User->>Main: Execute with arguments
    Main->>Main: Parse arguments
    
    alt Analyze file
        Main->>FileDetect: Detect file type
        FileDetect->>Main: Return file type
        Main->>Analyzer: Dispatch to appropriate analyzer
        Analyzer->>Main: Return analysis results
    else Execute utility
        Main->>Utility: Call utility module
        Utility->>Main: Return utility results
    else Perform dynamic analysis
        Main->>Dynamic: Initiate emulator
        Dynamic->>Main: Return monitoring results
    else Open interactive console
        Main->>Main: Start console interface
    end
    
    Main->>User: Display results
```

Sources: [qu1cksc0pe.py:202-397]()

### Command Line Interface

The command-line interface is defined in `qu1cksc0pe.py` and provides various options for analysis. The system uses `argparse` to handle command-line arguments and route them to appropriate functions.

```mermaid
classDiagram
    class ArgumentParser {
        +add_argument()
        +parse_args()
    }
    
    class CommandLineOptions {
        --file: Specify file to analyze
        --folder: Specify folder to analyze
        --analyze: Analyze target file
        --archive: Analyze archive files
        --console: Use interactive shell
        --docs: Analyze document files
        --domain: Extract URLs and IPs
        --hashscan: Scan file hash
        --resource: Analyze resources
        --sigcheck: Scan file signatures
        --vtFile: Scan with VirusTotal
        --packer: Check for packers
        --mitre: Generate MITRE table
        --watch: Perform dynamic analysis
        --report: Generate JSON report
    }
    
    ArgumentParser --> CommandLineOptions
```

Sources: [qu1cksc0pe.py:108-135]()

## File Type Detection and Analysis Dispatch

The core of Qu1cksc0pe is the file type detection and dispatch mechanism. The `BasicAnalyzer` function uses the `puremagic` library to detect the file type and routes it to the appropriate analyzer module.

```mermaid
flowchart TD
    Start([Start]) --> InputFile["Input File"]
    InputFile --> FileTypeDetection["File Type Detection
    (puremagic)"]
    
    FileTypeDetection -->|Windows EXE/DLL| WinAnalyzer["windows_static_analyzer.py"]
    FileTypeDetection -->|Linux ELF| LinuxAnalyzer["linux_static_analyzer.py"]
    FileTypeDetection -->|Mach-O| MacAnalyzer["apple_analyzer.py"]
    FileTypeDetection -->|APK/JAR/DEX| AndroidAnalyzer["apkAnalyzer.py"]
    FileTypeDetection -->|PCAP| PcapAnalyzer["pcap_analyzer.py"]
    FileTypeDetection -->|PowerShell| PSAnalyzer["powershell_analyzer.py"]
    FileTypeDetection -->|Email| EmailAnalyzer["email_analyzer.py"]
    
    WinAnalyzer --> Results["Analysis Results"]
    LinuxAnalyzer --> Results
    MacAnalyzer --> Results
    AndroidAnalyzer --> Results
    PcapAnalyzer --> Results
    PSAnalyzer --> Results
    EmailAnalyzer --> Results
```

The `BasicAnalyzer` function is responsible for determining file type and calling the appropriate analyzer:

Sources: [qu1cksc0pe.py:138-199]()

## Cross-Platform Path Management

Qu1cksc0pe is designed to work across multiple operating systems. The system uses path handlers and configuration files to manage paths across different platforms.

```mermaid
flowchart TD
    Start([Start]) --> CheckOS["Check Operating
    System"]
    
    CheckOS -->|Windows| WinPath["Set Windows
    Path Separator"]
    CheckOS -->|Linux/macOS| UnixPath["Set Unix
    Path Separator"]
    
    WinPath --> CheckInstall["Check if
    Qu1cksc0pe is installed"]
    UnixPath --> CheckInstall
    
    CheckInstall -->|Yes| ReadConfig["Read Configuration
    from /etc/qu1cksc0pe.conf"]
    CheckInstall -->|No| GetCWD["Get Current
    Working Directory"]
    
    ReadConfig --> WriteHandler["Write Path to
    .path_handler file"]
    GetCWD --> WriteHandler
    
    WriteHandler --> SetPath["Set sc0pe_path
    Variable"]
    
    SetPath --> End([End])
```

Sources: [qu1cksc0pe.py:62-91]()

## Module Execution System

Qu1cksc0pe uses a modular approach to execute different analysis components. The system is moving from direct Python script execution to module imports, with legacy support for direct execution.

```mermaid
flowchart LR
    Main["qu1cksc0pe.py"] -->|execute_module()| Target["Target Module"]
    
    subgraph ExecutionMethods["Execution Methods"]
        direction TB
        DirectExec["Direct Python
        Execution (Legacy)"]
        Import["Module Import
        (New Approach)"]
    end
    
    Target --> DirectExec
    Target --> Import
    
    DirectExec -->|System Call| PythonInterpreter["Python
    Interpreter"]
    Import -->|Function Call| ModuleFunction["Module
    Function"]
```

The `execute_module` function handles module execution:

Sources: [qu1cksc0pe.py:96-104]()

## Analysis Module Architecture

Each analyzer module follows a similar pattern, though implementation details vary based on file type. A typical analyzer module:

1. Imports necessary dependencies
2. Defines utility functions
3. Performs analysis on the target file
4. Provides formatted output
5. Optionally generates a JSON report

```mermaid
classDiagram
    class BaseAnalyzer {
        +analyze_file()
        +extract_strings()
        +identify_patterns()
        +generate_report()
        +display_results()
    }
    
    class WindowsAnalyzer {
        +analyze_imports()
        +analyze_exports()
        +analyze_sections()
    }
    
    class AndroidAnalyzer {
        +analyze_permissions()
        +analyze_components()
        +decompile_code()
    }
    
    class LinuxAnalyzer {
        +analyze_elf_header()
        +analyze_symbols()
    }
    
    BaseAnalyzer <|-- WindowsAnalyzer
    BaseAnalyzer <|-- AndroidAnalyzer
    BaseAnalyzer <|-- LinuxAnalyzer
```

Each analyzer uses specific techniques relevant to the target file type. For example, the Android analyzer has specialized methods for APK analysis:

Sources: [Modules/apkAnalyzer.py:109-610]()

## Dynamic Analysis System

The dynamic analysis system is orchestrated by the `emulator.py` module, which serves as a router to platform-specific dynamic analyzers.

```mermaid
flowchart TD
    User([User]) -->|--watch| Emulator["emulator.py"]
    
    Emulator -->|Select Platform| PlatformSelect{"Platform
    Selection"}
    
    PlatformSelect -->|Windows| WinDynamic["windows_dynamic_analyzer.py"]
    PlatformSelect -->|Android| AndroidDynamic["android_dynamic_analyzer.py"]
    PlatformSelect -->|Linux| LinuxDynamic["linux_dynamic_analyzer.py"]
    
    WinDynamic -->|Analyze Process| WindowsMonitor["Process
    Monitoring"]
    AndroidDynamic -->|Analyze App| AndroidMonitor["App
    Monitoring"]
    LinuxDynamic -->|Analyze Process| LinuxMonitor["Process
    Monitoring"]
    
    WindowsMonitor --> Results["Analysis
    Results"]
    AndroidMonitor --> Results
    LinuxMonitor --> Results
```

The emulator determines the appropriate dynamic analyzer based on the target environment:

Sources: [Modules/emulator.py:1-98](), [Modules/windows_dynamic_analyzer.py:76-490](), [Modules/android_dynamic_analyzer.py:115-531]()

### Windows Dynamic Analysis

The Windows dynamic analyzer monitors process behavior, network connections, memory, and API calls.

```mermaid
flowchart TD
    subgraph "Windows Dynamic Analyzer"
        Initialize["Initialize Analyzer"] -->|Target PID| ProcessMonitor["Process Monitor"]
        
        ProcessMonitor --> ChildProcesses["Child Process
        Tracking"]
        ProcessMonitor --> NetworkConnections["Network Connection
        Tracking"]
        ProcessMonitor --> APIMonitoring["API Call
        Monitoring"]
        ProcessMonitor --> MemoryDumping["Memory
        Dumping"]
        
        MemoryDumping --> URLExtraction["URL
        Extraction"]
        MemoryDumping --> TelegramToken["Telegram Token
        Detection"]
        MemoryDumping --> EmailFinding["Email Address
        Detection"]
        
        ChildProcesses --> Report["JSON Report"]
        NetworkConnections --> Report
        APIMonitoring --> Report
        URLExtraction --> Report
        TelegramToken --> Report
        EmailFinding --> Report
    end
```

Sources: [Modules/windows_dynamic_analyzer.py:76-490](), [Modules/windows_process_reader.py:1-72]()

### Android Dynamic Analysis

The Android dynamic analyzer monitors application behavior, file system changes, network connections, and memory.

```mermaid
flowchart TD
    subgraph "Android Dynamic Analyzer"
        Initialize["Initialize Analyzer"] -->|Target Package| AppMonitor["App Monitor"]
        
        AppMonitor --> LogcatMonitor["Logcat
        Monitor"]
        AppMonitor --> FileSystemMonitor["File System
        Monitor"]
        AppMonitor --> FridaInstrumentation["Frida
        Instrumentation"]
        AppMonitor --> MemoryDumping["Memory
        Dumping"]
        
        LogcatMonitor --> ActivityCalls["Activity
        Calls"]
        LogcatMonitor --> IntentCalls["Intent
        Calls"]
        LogcatMonitor --> ProviderCalls["Provider
        Calls"]
        
        MemoryDumping --> URLExtraction["URL
        Extraction"]
        
        ActivityCalls --> Report["JSON Report"]
        IntentCalls --> Report
        ProviderCalls --> Report
        FileSystemMonitor --> Report
        URLExtraction --> Report
    end
```

Sources: [Modules/android_dynamic_analyzer.py:115-531]()

## Configuration and Data Management

Qu1cksc0pe uses configuration files and data resources to support its analysis capabilities.

```mermaid
flowchart LR
    subgraph "Configuration Management"
        MainConfig["qu1cksc0pe.conf"]
        ScannerConfig["Analyzer-specific Configs"]
        UtilityConfig["Utility-specific Configs"]
    end
    
    subgraph "Data Resources"
        YaraRules["YARA Rules"]
        HashDB["Malware Hash Database"]
        PatternDB["Pattern Databases"]
        Whitelist["Whitelist Domains"]
    end
    
    Analysis["Analysis Modules"] <--> MainConfig
    Analysis <--> ScannerConfig
    Analysis <--> YaraRules
    Analysis <--> PatternDB
    
    Utilities["Utility Modules"] <--> UtilityConfig
    Utilities <--> HashDB
    Utilities <--> Whitelist
```

The system uses files like `whitelist_domains.txt` to filter out benign findings:

Sources: [Systems/Multiple/whitelist_domains.txt:1-114]()

## Data Flow in Analysis Process

The data flow across the system follows a pattern of file input, analysis, and result output.

```mermaid
flowchart TD
    InputFile["Input File"] -->|File Path| FileAnalysis["File Analysis"]
    
    FileAnalysis -->|Binary Content| StaticAnalysis["Static Analysis"]
    FileAnalysis -->|Process ID| DynamicAnalysis["Dynamic Analysis"]
    
    StaticAnalysis --> FileInfo["File Information"]
    StaticAnalysis --> StringExtraction["String Extraction"]
    StaticAnalysis --> PatternMatching["Pattern Matching"]
    StaticAnalysis --> YARAScanning["YARA Scanning"]
    
    DynamicAnalysis --> ProcessMonitoring["Process Monitoring"]
    DynamicAnalysis --> NetworkTracking["Network Tracking"]
    DynamicAnalysis --> APITracking["API Call Tracking"]
    DynamicAnalysis --> MemoryAnalysis["Memory Analysis"]
    
    FileInfo --> Results["Analysis Results"]
    StringExtraction --> Results
    PatternMatching --> Results
    YARAScanning --> Results
    ProcessMonitoring --> Results
    NetworkTracking --> Results
    APITracking --> Results
    MemoryAnalysis --> Results
    
    Results -->|Console Output| UserInterface["User Interface"]
    Results -->|JSON Format| ReportFile["Report File"]
```

Sources: [qu1cksc0pe.py:234-290](), [Modules/apkAnalyzer.py:614-685](), [Modules/windows_dynamic_analyzer.py:334-460]()

## Module Communication and State Management

Qu1cksc0pe modules communicate primarily through file-based mechanisms and command-line parameters. State is managed through temporary files and reports.

```mermaid
flowchart TD
    Main["qu1cksc0pe.py"] -->|Command Arguments| Analyzer["Analyzer Module"]
    Main -->|Create| TempFiles["Temporary Files"]
    
    Analyzer -->|Read| TempFiles
    Analyzer -->|Create| ReportFiles["Report Files"]
    
    Main -->|Read| ReportFiles
    Main -->|Clean Up| TempFiles
```

The cleanup process removes temporary files at the end of execution:

Sources: [qu1cksc0pe.py:378-385]()

## Interactive Console

The interactive console provides a command-line interface for using Qu1cksc0pe functions without having to specify command-line arguments each time.

```mermaid
flowchart TD
    User([User]) -->|--console| ConsoleModule["console.py"]
    
    ConsoleModule -->|Command Parsing| CommandHandler["Command Handler"]
    
    CommandHandler -->|analyze| AnalyzeCommand["Execute Analyze"]
    CommandHandler -->|hashscan| HashCommand["Execute Hash Scan"]
    CommandHandler -->|resource| ResourceCommand["Execute Resource Analysis"]
    CommandHandler -->|domain| DomainCommand["Execute Domain Extraction"]
    CommandHandler -->|Other Commands| OtherCommands["Execute Other Commands"]
    
    AnalyzeCommand --> Results["Display Results"]
    HashCommand --> Results
    ResourceCommand --> Results
    DomainCommand --> Results
    OtherCommands --> Results
```

Sources: [qu1cksc0pe.py:349-350]()

## Integration with External Tools

Qu1cksc0pe integrates with various external tools to enhance its analysis capabilities.

```mermaid
flowchart LR
    Qu1cksc0pe["Qu1cksc0pe"] -->|API Calls| VirusTotal["VirusTotal API"]
    Qu1cksc0pe -->|Process Instrumentation| Frida["Frida"]
    Qu1cksc0pe -->|Code Decompilation| JADX["JADX Decompiler"]
    Qu1cksc0pe -->|Device Communication| ADB["Android Debug Bridge"]
    Qu1cksc0pe -->|Memory Analysis| PyMem["PyMem"]
```

Sources: [Modules/windows_dynamic_analyzer.py:289-304](), [Modules/android_dynamic_analyzer.py:141-186]()

## Summary

Qu1cksc0pe employs a modular architecture that enables comprehensive static and dynamic analysis of various file types. The core system manages file type detection, dispatch to specialized analyzers, and integration of utility modules to provide a complete malware analysis framework. The system is designed to be cross-platform and extensible, with a consistent pattern for implementing new analyzers and utilities.

Sources: [qu1cksc0pe.py:1-399](), [README.md:1-228]()

---

# Page: Main Components

# Main Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/apkAnalyzer.py](Modules/apkAnalyzer.py)
- [README.md](README.md)
- [qu1cksc0pe.py](qu1cksc0pe.py)

</details>



This page documents the primary modules and components that make up the Qu1cksc0pe malware analysis framework. It explains their core responsibilities and how they interact within the system architecture to provide comprehensive analysis capabilities.

For information about specific command-line options, see [Command Line Interface](#2.2). For details on the interactive console mode, refer to [Interactive Console](#2.3).

## Core System Architecture

Qu1cksc0pe is built around a modular architecture where the main controller coordinates specialized analyzers and utility modules to perform various types of malware analysis.

### Component Organization Diagram

```mermaid
graph TD
    Main["qu1cksc0pe.py (Main Controller)"] --> FileDetection["File Type Detection"]
    FileDetection --> Analyzers["File-Specific Analyzers"]
    
    Analyzers --> WindowsAnalyzer["windows_static_analyzer.py"]
    Analyzers --> LinuxAnalyzer["linux_static_analyzer.py"]
    Analyzers --> AppleAnalyzer["apple_analyzer.py"]
    Analyzers --> AndroidAnalyzer["apkAnalyzer.py"]
    Analyzers --> DocAnalyzer["document_analyzer.py"]
    Analyzers --> ArchiveAnalyzer["archiveAnalyzer.py"]
    Analyzers --> PcapAnalyzer["pcap_analyzer.py"]
    Analyzers --> PowershellAnalyzer["powershell_analyzer.py"]
    Analyzers --> EmailAnalyzer["email_analyzer.py"]
    
    Main --> UtilityModules["Utility Modules"]
    
    UtilityModules --> ResourceChecker["resourceChecker.py"]
    UtilityModules --> HashScanner["hashScanner.py"]
    UtilityModules --> SigChecker["sigChecker.py"]
    UtilityModules --> DomainCatcher["domainCatcher.py"]
    UtilityModules --> PackerAnalyzer["packerAnalyzer.py"]
    UtilityModules --> VirusTotal["VTwrapper.py"]
    
    Main --> DynamicAnalysis["Dynamic Analysis"]
    
    DynamicAnalysis --> Emulator["emulator.py"]
    Emulator --> WindowsDynamic["windows_dynamic_analyzer.py"]
    Emulator --> AndroidDynamic["android_dynamic_analyzer.py"]
```

Sources: [qu1cksc0pe.py:138-199](), [qu1cksc0pe.py:202-376]()

## Main Controller

The main script (`qu1cksc0pe.py`) serves as the entry point and controller for the entire system. It has three primary components:

1. **Command-Line Argument Handling**: Processes user-provided arguments to determine what analysis should be performed.
2. **File Type Detection**: Uses the `puremagic` library to identify file types based on signatures.
3. **Module Dispatch System**: Routes analysis requests to the appropriate specialized modules.

### Main Controller Components

| Component | File | Function | Purpose |
|-----------|------|----------|---------|
| Argument Parser | qu1cksc0pe.py | `parser.add_argument()` | Defines command-line options |
| File Type Detector | qu1cksc0pe.py | `BasicAnalyzer()` | Determines file type for routing |
| Module Executor | qu1cksc0pe.py | `execute_module()` | Invokes specialized analyzers |
| Main Workflow | qu1cksc0pe.py | `Qu1cksc0pe()` | Controls overall analysis flow |

### Control Flow Diagram

```mermaid
flowchart TD
    Start["Start"] --> ParseArgs["Parse Command-Line Arguments"]
    ParseArgs --> CheckFile{"Check if file exists"}
    CheckFile -->|"Yes"| DetectFileType["Detect File Type"]
    CheckFile -->|"No"| Exit["Exit with Error"]
    
    DetectFileType --> FileTypeSwitch{"File Type?"}
    
    FileTypeSwitch -->|"Windows EXE/DLL"| WindowsAnalyzer["windows_static_analyzer.py"]
    FileTypeSwitch -->|"Linux ELF"| LinuxAnalyzer["linux_static_analyzer.py"]
    FileTypeSwitch -->|"Mac Mach-O"| AppleAnalyzer["apple_analyzer.py"]
    FileTypeSwitch -->|"Android APK/JAR/DEX"| ApkAnalyzer["apkAnalyzer.py"]
    FileTypeSwitch -->|"PCAP"| PcapAnalyzer["pcap_analyzer.py"]
    FileTypeSwitch -->|"PowerShell"| PowershellAnalyzer["powershell_analyzer.py"]
    FileTypeSwitch -->|"Email"| EmailAnalyzer["email_analyzer.py"]
    FileTypeSwitch -->|"Unsupported"| UnsupportedError["Exit with Error"]
    
    WindowsAnalyzer --> ReportCheck{"--report flag?"}
    LinuxAnalyzer --> ReportCheck
    AppleAnalyzer --> ReportCheck
    ApkAnalyzer --> ReportCheck
    PcapAnalyzer --> ReportCheck
    PowershellAnalyzer --> ReportCheck
    EmailAnalyzer --> ReportCheck
    
    ReportCheck -->|"Yes"| JsonReport["Generate JSON Report"]
    ReportCheck -->|"No"| ConsoleOutput["Display Results"]
```

Sources: [qu1cksc0pe.py:138-199](), [qu1cksc0pe.py:202-376]()

## File-Specific Analyzers

Qu1cksc0pe includes specialized analyzers for different file types, each designed to extract information specific to that file format.

### Windows Executable Analyzer

The Windows Executable Analyzer (`windows_static_analyzer.py`) processes Windows PE (Portable Executable) files, including EXE, DLL, and MSI files. It extracts:

- PE file headers
- Import/Export tables
- API functions categorized by functionality
- Sections and resources
- Strings and patterns
- YARA rule matches

### Linux Executable Analyzer

The Linux Executable Analyzer (`linux_static_analyzer.py`) processes ELF (Executable and Linkable Format) files, extracting:

- ELF headers and segments
- Symbol tables
- Dynamic linking information
- Sections and string data

### Android Application Analyzer

The Android Application Analyzer (`apkAnalyzer.py`) analyzes Android APK, JAR, and DEX files, with capabilities including:

- Manifest analysis
- Permission assessment
- Component extraction (activities, services, receivers, providers)
- Library identification
- Source code pattern matching
- YARA scanning
- URL and IP address extraction

The analyzer is implemented as a class-based module with methods for different analysis functions:

```mermaid
classDiagram
    class APKAnalyzer {
        +target_file
        +decompiler_path
        +rule_path
        +full_path_file
        +reportz
        +report_writer()
        +recursive_dir_scan()
        +yara_rule_scanner()
        +MultiYaraScanner()
        +ScanSource()
        +PerformJAR()
        +analyze_dex_file()
        +Get_IP_URL()
        +Analyzer()
        +DeepScan()
        +GeneralInformation()
    }
```

Sources: [Modules/apkAnalyzer.py:109-612]()

### Other File Analyzers

Qu1cksc0pe includes several other specialized analyzers:

| Analyzer | File | Target Format | Key Capabilities |
|----------|------|---------------|------------------|
| Document Analyzer | document_analyzer.py | Office, PDF, HTML, OneNote | Embedded content detection, macro extraction |
| Archive Analyzer | archiveAnalyzer.py | ZIP, RAR, ACE | Content extraction, malware detection |
| PCAP Analyzer | pcap_analyzer.py | Network captures | Protocol analysis, URL extraction |
| PowerShell Analyzer | powershell_analyzer.py | PowerShell scripts | Obfuscation detection, payload extraction |
| Email Analyzer | email_analyzer.py | Email files | Header analysis, attachment scanning |
| Apple Analyzer | apple_analyzer.py | Mach-O binaries | Header analysis, library extraction |

Sources: [qu1cksc0pe.py:142-199]()

## Utility Modules

Qu1cksc0pe includes several utility modules that enhance the core analysis capabilities by providing specialized functions.

### Utility Module Functions

```mermaid
graph TD
    Qu1cksc0pe["qu1cksc0pe.py"] --> ResourceChecker["resourceChecker.py: 
    Extract embedded resources"]
    
    Qu1cksc0pe --> HashScanner["hashScanner.py:
    Compare against malware database"]
    
    Qu1cksc0pe --> SigChecker["sigChecker.py:
    File signature detection"]
    
    Qu1cksc0pe --> DomainCatcher["domainCatcher.py:
    Extract URLs and IPs"]
    
    Qu1cksc0pe --> PackerAnalyzer["packerAnalyzer.py:
    Detect packing techniques"]
    
    Qu1cksc0pe --> VTwrapper["VTwrapper.py:
    VirusTotal API integration"]
    
    Qu1cksc0pe --> LanguageDetect["languageDetect.py:
    Programming language detection"]
    
    Qu1cksc0pe --> MitreAttack["mitre.py:
    MITRE ATT&CK mapping"]
```

Sources: [qu1cksc0pe.py:272-342]()

### Key Utility Modules

| Module | File | Command Flag | Purpose |
|--------|------|-------------|---------|
| Resource Checker | resourceChecker.py | `--resource` | Analyzes and extracts embedded resources |
| Hash Scanner | hashScanner.py | `--hashscan` | Checks file hashes against malware database |
| Signature Checker | sigChecker.py | `--sigcheck` | Detects file signatures, extracts embedded files |
| Domain Catcher | domainCatcher.py | `--domain` | Extracts URLs and IP addresses |
| Packer Analyzer | packerAnalyzer.py | `--packer` | Identifies common packing techniques |
| VirusTotal Wrapper | VTwrapper.py | `--vtFile` | Integrates with VirusTotal API |
| Language Detector | languageDetect.py | `--lang` | Identifies programming languages used |
| MITRE ATT&CK | mitre.py | `--mitre` | Maps capabilities to MITRE techniques |

Sources: [qu1cksc0pe.py:262-306]()

## Dynamic Analysis Components

Qu1cksc0pe provides dynamic analysis capabilities for monitoring runtime behavior of files.

```mermaid
graph TD
    Qu1cksc0pe["qu1cksc0pe.py"] --> Emulator["emulator.py:
    Dynamic analysis controller"]
    
    Emulator --> WindowsDynamic["windows_dynamic_analyzer.py:
    Process monitoring, Network tracking, 
    Memory dumping, Registry watching"]
    
    Emulator --> AndroidDynamic["android_dynamic_analyzer.py:
    Logcat monitoring, File system changes,
    Network connections, Memory analysis"]
```

Sources: [qu1cksc0pe.py:345-346]()

The dynamic analysis system is activated with the `--watch` flag and provides runtime monitoring capabilities for:

- Windows executables
- Android applications

The emulator module serves as the controller, detecting the file type and invoking the appropriate dynamic analyzer.

## Data Flow Architecture

The following diagram illustrates the data flow through the Qu1cksc0pe analysis pipeline:

```mermaid
flowchart LR
    Input["Input File"] --> FileDetection["File Type Detection"]
    FileDetection --> AnalyzerDispatch["Analyzer Dispatch"]
    
    AnalyzerDispatch --> StaticAnalysis["Static Analysis"]
    AnalyzerDispatch --> OptionalModules["Optional Modules"]
    AnalyzerDispatch --> DynamicAnalysis["Dynamic Analysis"]
    
    StaticAnalysis --> Metadata["Metadata Extraction"]
    StaticAnalysis --> StructureAnalysis["Structure Analysis"]
    StaticAnalysis --> StringExtraction["String Extraction"]
    
    OptionalModules --> HashCheck["Hash Checking"]
    OptionalModules --> ResourceAnalysis["Resource Analysis"]
    OptionalModules --> SignatureCheck["Signature Checking"]
    OptionalModules --> PatternMatching["Pattern Matching"]
    
    StringExtraction --> URLAnalysis["URL/IP Extraction"]
    
    Metadata --> Results["Analysis Results"]
    StructureAnalysis --> Results
    URLAnalysis --> Results
    HashCheck --> Results
    ResourceAnalysis --> Results
    SignatureCheck --> Results
    PatternMatching --> Results
    DynamicAnalysis --> Results
    
    Results --> Reporting["Reporting System"]
    Reporting --> ConsoleOutput["Console Output"]
    Reporting --> JSONReport["JSON Report"]
```

Sources: [qu1cksc0pe.py:138-199](), [qu1cksc0pe.py:202-376]()

## Configuration and System Integration

Qu1cksc0pe uses several configuration mechanisms to handle paths, settings, and system integration:

1. **Path Handler**: Manages paths across different operating systems using `.path_handler`
2. **Configuration Files**: Uses ini-style configuration files for system settings
3. **Home Directory**: Stores user-specific configurations in `~/sc0pe_Base/`
4. **Cross-Platform Support**: Adapts commands and behaviors for Windows, Linux, and macOS

The system also includes installation capabilities (`--install`) that can integrate Qu1cksc0pe into the operating system for easier access.

Sources: [qu1cksc0pe.py:62-92]()

## Summary

Qu1cksc0pe's architecture follows a modular design where:

1. The main controller (`qu1cksc0pe.py`) determines the file type and user-requested analysis
2. Specialized file analyzers extract format-specific information
3. Utility modules provide supplementary analysis capabilities
4. Dynamic analyzers monitor runtime behavior when requested
5. Results are consolidated and presented as console output or JSON reports

This design allows for flexible analysis workflows and makes it easy to extend the system with new capabilities by adding additional analyzer or utility modules.

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/apkAnalyzer.py](Modules/apkAnalyzer.py)
- [Modules/console.py](Modules/console.py)
- [Modules/email_analyzer.py](Modules/email_analyzer.py)
- [Modules/pcap_analyzer.py](Modules/pcap_analyzer.py)
- [README.md](README.md)
- [qu1cksc0pe.py](qu1cksc0pe.py)

</details>



The Qu1cksc0pe Command Line Interface (CLI) provides a comprehensive set of options for analyzing suspicious files. This page covers all available command-line arguments, their purpose, and how they can be combined to perform different types of analyses. For information about the interactive console mode, see [Interactive Console](#2.3).

## Overview of CLI Structure

Qu1cksc0pe's command-line interface follows a consistent pattern where you specify the target file or folder along with one or more analysis options:

```
python qu1cksc0pe.py --file <file_path> --<analysis_option>
```

The CLI is designed to support multiple file types and analysis techniques through a uniform interface, automatically dispatching to the appropriate analyzer modules based on file type detection.

### CLI Architecture

```mermaid
flowchart LR
    User(["User"]) -- "Command Line Arguments" --> MainScript["qu1cksc0pe.py"]
    MainScript -- "Parses Arguments" --> ArgParser["argparse Module"]
    ArgParser -- "Validated Arguments" --> AnalysisFunctions["Qu1cksc0pe() function"]
    AnalysisFunctions -- "Based on File Type" --> FileTypeDetection["File Type Detection"]
    FileTypeDetection -- "Windows PE" --> WinAnalysis["windows_static_analyzer.py"]
    FileTypeDetection -- "Linux ELF" --> LinuxAnalysis["linux_static_analyzer.py"]
    FileTypeDetection -- "Android APK" --> AndroidAnalysis["apkAnalyzer.py"]
    FileTypeDetection -- "macOS" --> MacAnalysis["apple_analyzer.py"]
    FileTypeDetection -- "Document" --> DocAnalysis["document_analyzer.py"]
    FileTypeDetection -- "Archive" --> ArchiveAnalysis["archiveAnalyzer.py"]
    FileTypeDetection -- "PCAP" --> PcapAnalysis["pcap_analyzer.py"]
    FileTypeDetection -- "PowerShell" --> PSAnalysis["powershell_analyzer.py"]
    FileTypeDetection -- "Email" --> EmailAnalysis["email_analyzer.py"]
    AnalysisFunctions -- "Utility Options" --> UtilityScan["Utility Modules"]
    UtilityScan -- "Hash Scan" --> HashScanner["hashScanner.py"]
    UtilityScan -- "Resource Check" --> ResourceChecker["resourceChecker.py"]
    UtilityScan -- "Signature Check" --> SigChecker["sigChecker.py"]
    UtilityScan -- "Domain Extraction" --> DomainCatcher["domainCatcher.py"]
    UtilityScan -- "Packer Detection" --> PackerAnalyzer["packerAnalyzer.py"]
    UtilityScan -- "VirusTotal" --> VTWrapper["VTwrapper.py"]
```

Sources: [qu1cksc0pe.py:108-135](), [qu1cksc0pe.py:138-199](), [qu1cksc0pe.py:202-376]()

## Target Specification Arguments

Qu1cksc0pe requires at least one target specification argument to identify what to analyze.

| Argument | Description | Compatible With |
|----------|-------------|----------------|
| `--file <path>` | Specifies a file to analyze | Most analysis options |
| `--folder <path>` | Specifies a folder to analyze | Limited options: `--hashscan`, `--packer` |

Sources: [qu1cksc0pe.py:109-110]()

## Analysis Type Arguments

These arguments determine what type of analysis will be performed on the target.

| Argument | Description | File Types |
|----------|-------------|------------|
| `--analyze` | Basic analysis of the file based on its type | All supported file types |
| `--archive` | Analyze archive files (.zip, .rar, .ace) | Archive files |
| `--docs` | Document analysis (.doc, .docx, .pdf, .one, .rtf, etc.) | Document files |
| `--hashscan` | Check file hash against malware database | Any file or folder |
| `--sigcheck` | Scan file signatures, detect embedded executables | Any file |
| `--resource` | Analyze resources in target file | Windows PE, Android files |
| `--mitre` | Generate MITRE ATT&CK table based on import/export tables | Windows PE files |
| `--lang` | Detect programming language used | Executable files |
| `--domain` | Extract URLs and IP addresses | Any file |
| `--packer` | Check if file is packed with common packers | Any file or folder |
| `--vtFile` | Scan file with VirusTotal API | Any file |

Sources: [qu1cksc0pe.py:112-128](), [README.md:103-186]()

### Analysis Workflow

```mermaid
flowchart TB
    Target["Target Specification Arguments"] --> |"--file/--folder"| Analysis["Analysis Type Arguments"]
    Analysis --> |"--analyze"| BasicAnalyzer["BasicAnalyzer()"]
    BasicAnalyzer --> FileType{"File Type Detection"}
    FileType --> |"Windows Executable"| WinAnalyzer["windows_static_analyzer.py"]
    FileType --> |"Linux ELF"| LinuxAnalyzer["linux_static_analyzer.py"]
    FileType --> |"Mach-O"| AppleAnalyzer["apple_analyzer.py"]
    FileType --> |"APK/JAR/DEX"| ApkAnalyzer["apkAnalyzer.py"]
    FileType --> |"PCAP"| PcapAnalyzer["pcap_analyzer.py"]
    FileType --> |"PowerShell"| PSAnalyzer["powershell_analyzer.py"]
    FileType --> |"Email"| EmailAnalyzer["email_analyzer.py"]
    Analysis --> |"--archive"| ArchiveAnalyzer["archiveAnalyzer.py"]
    Analysis --> |"--docs"| DocumentAnalyzer["document_analyzer.py"]
    Analysis --> |"--hashscan"| HashScanner["hashScanner.py"]
    Analysis --> |"--sigcheck"| SigChecker["sigChecker.py"]
    Analysis --> |"--resource"| ResourceChecker["resourceChecker.py"]
    Analysis --> |"--mitre"| MitreAnalyzer["mitre.py"]
    Analysis --> |"--lang"| LanguageDetector["languageDetect.py"]
    Analysis --> |"--domain"| DomainCatcher["domainCatcher.py"]
    Analysis --> |"--packer"| PackerAnalyzer["packerAnalyzer.py"]
    Analysis --> |"--vtFile"| VTWrapper["VTwrapper.py"]
```

Sources: [qu1cksc0pe.py:233-342]()

## Special Mode Options

Qu1cksc0pe provides special operational modes that change how the tool functions:

| Argument | Description |
|----------|-------------|
| `--console` | Launch interactive console mode |
| `--watch` | Perform dynamic analysis (Windows/Android files) |

Sources: [qu1cksc0pe.py:114](), [qu1cksc0pe.py:126](), [qu1cksc0pe.py:345-350]()

## Utility Arguments

These arguments provide additional functionality:

| Argument | Description |
|----------|-------------|
| `--install` | Install or uninstall Qu1cksc0pe on your system |
| `--key_init` | Configure your VirusTotal API key |
| `--db_update` | Update the malware hash database |
| `--report` | Export analysis results as JSON file |

Sources: [qu1cksc0pe.py:119-127](), [qu1cksc0pe.py:351-376]()

## Argument Compatibility Matrix

Not all arguments can be used together or with all file types. The table below shows key compatibility relationships:

| Argument | Works with `--file` | Works with `--folder` | Compatible File Types |
|----------|---------------------|----------------------|----------------------|
| `--analyze` | ✓ | ✗ | All supported types |
| `--archive` | ✓ | ✗ | Archive files |
| `--docs` | ✓ | ✗ | Document files |
| `--hashscan` | ✓ | ✓ | Any file |
| `--sigcheck` | ✓ | ✗ | Any file |
| `--resource` | ✓ | ✗ | Windows PE, APK |
| `--mitre` | ✓ | ✗ | Windows PE |
| `--lang` | ✓ | ✗ | Any file |
| `--domain` | ✓ | ✗ | Any file |
| `--packer` | ✓ | ✓ | Any file |
| `--vtFile` | ✓ | ✗ | Any file |

Sources: [qu1cksc0pe.py:233-342]()

## Large File Handling

The CLI includes special handling for large files (>50MB):

```mermaid
flowchart TD
    Start([Start]) --> CheckFile{"File Size Check"}
    CheckFile -- ">50MB" --> LargeFileWarning["Display Large File Warning"]
    LargeFileWarning --> UserChoice{"User Confirmation"}
    UserChoice -- "Yes" --> ContinueAnalysis["Continue with Analysis"]
    UserChoice -- "No" --> ExitProgram([Exit])
    CheckFile -- "≤50MB" --> NormalAnalysis["Proceed with Normal Analysis"]
```

Sources: [qu1cksc0pe.py:207-216]()

## Command Line Examples

Here are common usage examples of the Qu1cksc0pe CLI:

### Basic Analysis

```bash
# Basic analysis (auto-detects file type)
python qu1cksc0pe.py --file suspicious_file --analyze

# Document analysis
python qu1cksc0pe.py --file suspicious_document --docs

# Archive analysis
python qu1cksc0pe.py --file suspicious_archive.zip --archive
```

### Advanced Analysis

```bash
# Resource analysis
python qu1cksc0pe.py --file suspicious_file --resource

# Check against malware hash database
python qu1cksc0pe.py --file suspicious_file --hashscan

# Extract URLs and IP addresses
python qu1cksc0pe.py --file suspicious_file --domain

# Check for embedded executables
python qu1cksc0pe.py --file suspicious_file --sigcheck

# MITRE ATT&CK mapping
python qu1cksc0pe.py --file windows_executable --mitre
```

### VirusTotal Integration

```bash
# Configure VirusTotal API key
python qu1cksc0pe.py --key_init

# Scan file with VirusTotal
python qu1cksc0pe.py --file suspicious_file --vtFile
```

### Dynamic Analysis

```bash
# Perform dynamic analysis
python qu1cksc0pe.py --watch
```

### Folder Analysis

```bash
# Scan folder for malicious files
python qu1cksc0pe.py --folder suspicious_directory --hashscan

# Check for packed files in a directory
python qu1cksc0pe.py --folder suspicious_directory --packer
```

Sources: [README.md:35-38](), [README.md:103-200]()

## CLI Implementation Details

The CLI is implemented in the main `qu1cksc0pe.py` file, which:

1. Parses command-line arguments using Python's `argparse` module
2. Detects file types using the `puremagic` module
3. Dispatches to appropriate analysis modules based on file type and requested analysis
4. Handles errors, large files, and cleanup operations

The main execution flow is:
1. Parse arguments
2. Call the `Qu1cksc0pe()` function
3. Based on arguments, dispatch to specific analysis modules
4. Clean up temporary files

Sources: [qu1cksc0pe.py:108-135](), [qu1cksc0pe.py:202-397]()

## Error Handling and Exit Codes

The CLI includes error handling for common issues:

- File not found errors
- Unsupported file types
- Missing dependencies
- Incompatible argument combinations

Most errors result in informative messages being displayed and the program exiting with a non-zero status code.

Sources: [qu1cksc0pe.py:230-231](), [qu1cksc0pe.py:239-240](), [qu1cksc0pe.py:249-250](), [qu1cksc0pe.py:258-259]()

---

# Page: Interactive Console

# Interactive Console

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/console.py](Modules/console.py)
- [Modules/email_analyzer.py](Modules/email_analyzer.py)
- [Modules/pcap_analyzer.py](Modules/pcap_analyzer.py)

</details>



The Interactive Console in Qu1cksc0pe provides an alternative shell-based interface for performing malware analysis tasks. It offers a more interactive user experience compared to the command-line interface described in [Command Line Interface](#2.2), with features like command auto-completion, persistent target tracking, and a streamlined workflow for analyzing malicious files.

## Architecture and Integration

The Interactive Console integrates with Qu1cksc0pe's analysis modules by serving as a frontend dispatcher that routes commands to the appropriate analysis components.

### Console Architecture Diagram

```mermaid
flowchart TB
    User(["User"])
    Console["console.py"]
    TargetState["State Files
    - .target-file.txt
    - .target-folder.txt"]
    
    subgraph "Analysis Commands"
        WindowsAnalyzer["windows_static_analyzer.py"]
        LinuxAnalyzer["linux_static_analyzer.py"]
        AndroidAnalyzer["apkAnalyzer.py"]
        AppleAnalyzer["apple_analyzer.py"]
        DocumentAnalyzer["document_analyzer.py"]
    end
    
    subgraph "Utility Modules"
        DomainCatcher["domainCatcher.py"]
        LanguageDetect["languageDetect.py"]
        SigChecker["sigChecker.py"]
        PackerAnalyzer["packerAnalyzer.py"]
        ResourceChecker["resourceChecker.py"]
        HashScanner["hashScanner.py"]
        VTWrapper["VTwrapper.py"]
    end
    
    User -->|"Interactive Commands"| Console
    Console -->|"Reads/Writes"| TargetState
    Console -->|"dispatch"| Analysis Commands
    Console -->|"dispatch"| Utility Modules
```

Sources: [Modules/console.py:1-357]()

### Command Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant Console as "console.py"
    participant TargetState as "Target State Files"
    participant Analyzer as "Analysis Module"
    
    User->>Console: Enter command
    alt Target Selection
        Console->>TargetState: Write path to .target-file.txt or .target-folder.txt
        TargetState-->>Console: Confirm write
    else Analysis Command
        Console->>TargetState: Read target file/folder
        TargetState-->>Console: Return path
        Console->>Console: Validate file/folder exists
        Console->>Analyzer: Execute appropriate module with target
        Analyzer-->>User: Display analysis results
    else Utility Command
        Console->>Console: Execute utility function (clear/exit)
    end
    Console->>User: Display prompt with current target status
```

Sources: [Modules/console.py:124-156](), [Modules/console.py:158-173]()

## Features and Capabilities

### Command Auto-Completion

The console implements a hierarchical command completion system using the `NestedCompleter` from the `prompt_toolkit` library. This provides context-aware completion for commands and subcommands, making the interface more user-friendly and efficient.

### Path Completion

For commands that require file or folder paths, the console uses `PathCompleter` to provide filesystem-based completion, simplifying the process of specifying target files without typing full paths.

### State Persistence

The console maintains state between commands through temporary files that track the currently selected target file and folder. This allows for executing multiple analysis commands on the same target without respecifying it for each command.

### Cross-Platform Support

The Interactive Console is designed to work across different operating systems with appropriate adaptations for platform-specific behaviors:

```mermaid
flowchart LR
    Start["Platform Detection"]
    
    Start -->|"sys.platform == 'win32'"| Windows["Windows Settings
    - Path separator: \\
    - strings param: -a
    - clear: cls"]
    
    Start -->|"sys.platform == 'darwin'"| MacOS["macOS Settings
    - Path separator: /
    - strings param: -a
    - clear: clear"]
    
    Start -->|"else (Linux)"| Linux["Linux Settings
    - Path separator: /
    - strings param: --all
    - clear: clear"]
```

Sources: [Modules/console.py:61-71](), [Modules/console.py:151-156]()

## Command Reference

The Interactive Console provides access to all of Qu1cksc0pe's analysis capabilities through a structured command set.

### Target Selection Commands

| Command | Description | Implementation |
|---------|-------------|----------------|
| `set target-file` | Specify a file for analysis | [console.py:158-165]() |
| `set target-folder` | Specify a folder for batch operations | [console.py:167-174]() |

### Analysis Commands

| Command | Description | Implementation |
|---------|-------------|----------------|
| `analyze windows` | Analyze Windows PE files | [console.py:176-187]() |
| `analyze linux` | Analyze Linux ELF files | [console.py:189-205]() |
| `analyze android` | Analyze Android APK/DEX/JAR files | [console.py:226-245]() |
| `analyze osx` | Analyze macOS Mach-O files | [console.py:207-223]() |
| `document` | Analyze document files | [console.py:247-255]() |
| `domain` | Extract and analyze domains/URLs | [console.py:257-269]() |
| `language` | Detect programming language | [console.py:271-283]() |
| `packer` | Detect packers used in binaries | [console.py:285-292]() |
| `resource-scan` | Analyze embedded resources | [console.py:312-319]() |
| `sigcheck` | Analyze file signatures | [console.py:303-310]() |
| `hash-scan` | Scan against known malicious hashes | [console.py:294-301]() |
| `virustotal` | Submit to VirusTotal for analysis | [console.py:337-351]() |

### Utility Commands

| Command | Description | Implementation |
|---------|-------------|----------------|
| `exit` | Exit the console and clean up temporary files | [console.py:143-149]() |
| `clear` | Clear the console screen | [console.py:151-156]() |
| `key_init` | Initialize VirusTotal API key | [console.py:321-336]() |

Sources: [Modules/console.py:99-122]()

## Command Completion Structure

The Interactive Console implements a command completion system to facilitate user interaction.

```mermaid
flowchart TD
    Root["Console Commands"] --> AnalyzeCmd["analyze"]
    Root --> SetCmd["set"]
    Root --> SingleCommands["Single Commands"]
    
    AnalyzeCmd --> Windows["windows"]
    AnalyzeCmd --> Linux["linux"]
    AnalyzeCmd --> Android["android"]
    AnalyzeCmd --> OSX["osx"]
    
    SetCmd --> TargetFile["target-file"]
    SetCmd --> TargetFolder["target-folder"]
    
    SingleCommands --> Document["document"]
    SingleCommands --> Domain["domain"]
    SingleCommands --> Language["language"]
    SingleCommands --> Packer["packer"]
    SingleCommands --> ResourceScan["resource-scan"]
    SingleCommands --> SigCheck["sigcheck"]
    SingleCommands --> Health["health"]
    SingleCommands --> HashScan["hash-scan"]
    SingleCommands --> Exit["exit"]
    SingleCommands --> Clear["clear"]
    SingleCommands --> KeyInit["key_init"]
    SingleCommands --> VirusTotal["virustotal"]
```

Sources: [Modules/console.py:99-122]()

## Example Usage Workflow

A typical workflow for analyzing a suspicious file using the Interactive Console involves:

1. Starting the console
2. Setting a target file
3. Running various analysis commands
4. Reviewing results

The console displays the current target file and folder status before each command prompt, making it easy to keep track of the analysis context:

```
[Target File: suspicious.exe | Target Folder: Not specified]
[Qu1cksc0pe]>> set target-file
>>> Enter full path of target file: /path/to/suspicious.exe

[Target File: suspicious.exe | Target Folder: Not specified]
[Qu1cksc0pe]>> analyze windows

[Target File: suspicious.exe | Target Folder: Not specified]
[Qu1cksc0pe]>> domain

[Target File: suspicious.exe | Target Folder: Not specified]
[Qu1cksc0pe]>> packer
```

Sources: [Modules/console.py:138-140]()

## Technical Implementation

The Interactive Console utilizes several key libraries:

- `prompt_toolkit`: Provides the interactive command input with completion and styling
- `rich`: Enables colorful terminal output and formatted tables
- `colorama`: Ensures cross-platform color support
- `puremagic`: Used for file type detection

State management is handled through temporary files:
- `.target-file.txt`: Contains the path to the currently selected target file
- `.target-folder.txt`: Contains the path to the currently selected target folder

The console also handles platform-specific differences such as path separators and command variations across Windows, Linux, and macOS.

Sources: [Modules/console.py:10-39](), [Modules/console.py:52-71]()

## Integration with Analysis Modules

When a command is executed, the Interactive Console calls the appropriate module with the specified target file or folder. For example, the `analyze windows` command executes the Windows static analyzer module on the target file:

```mermaid
flowchart TD
    Console["console.py"] -->|"analyze windows"| TargetCheck{"Target File Set?"}
    TargetCheck -->|"Yes"| FileType{"Is Windows Executable?"}
    TargetCheck -->|"No"| Error["Error: Target not specified"]
    
    FileType -->|"Yes"| WindowsAnalyzer["Execute windows_static_analyzer.py"]
    FileType -->|"No"| TypeError["Error: Invalid file type"]
    
    WindowsAnalyzer --> Results["Display Analysis Results"]
```

Similar workflows exist for other analysis commands, with each dispatching to the corresponding module after validating the target file and its type.

Sources: [Modules/console.py:176-187](), [Modules/console.py:189-245]()

The Interactive Console streamlines the malware analysis workflow by providing a unified interface to all of Qu1cksc0pe's analysis capabilities, with intuitive command completion and consistent state management.

---

# Page: Static Analysis Capabilities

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

# Page: Windows Executable Analysis

# Windows Executable Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/windows_static_analyzer.py](Modules/windows_static_analyzer.py)
- [Systems/Windows/YaraRules_Windows/win.lumma_auto.yar](Systems/Windows/YaraRules_Windows/win.lumma_auto.yar)
- [requirements.txt](requirements.txt)

</details>



This document details the Windows executable analysis capabilities of Qu1cksc0pe, a versatile malware analysis framework. The Windows analyzer module provides comprehensive static analysis of Windows PE files, .NET executables, and MSI installers. This page covers the analysis techniques, features, and outputs produced when analyzing Windows-based files.

For dynamic analysis of Windows executables, see [Windows Dynamic Analysis](#4.1).

## Analysis Workflow

The Windows executable analyzer follows a structured workflow to extract and analyze various components of Windows binaries. The process begins with file type identification and branches into specialized analysis paths based on the detected file type.

```mermaid
flowchart TD
    FileInput["Input Windows File"] --> FileTypeCheck{File Type Detection}
    FileTypeCheck -->|PE Executable| PEAnalysis["PE Static Analysis"]
    FileTypeCheck -->|.NET Assembly| DotNetAnalysis["DotNet Analysis"]
    FileTypeCheck -->|MSI Installer| MSIAnalysis["MSI Analysis"]
    
    PEAnalysis --> CommonAnalysis["Common Analysis Components"]
    DotNetAnalysis --> CommonAnalysis
    MSIAnalysis --> CommonAnalysis
    
    subgraph "PE Static Analysis"
        PEHeaders["PE Headers Examination"]
        ImportExportAnalysis["Import/Export Tables"]
        SectionAnalysis["Section Analysis & Entropy"]
        DebugInfo["Debug Information"]
        ApiCategorization["API Categorization"]
    end
    
    subgraph "DotNet Analysis"
        AssemblyExamination["Assembly Examination"]
        ClassExtraction["Class Extraction"]
        MethodAnalysis["Method Analysis"]
        MalwareFamilyDetection["Malware Family Pattern Matching"]
    end
    
    subgraph "Common Analysis Components"
        YaraScanning["YARA Rule Matching"]
        StringExtraction["String Extraction & Analysis"]
        RegistryKeyDetection["Registry Key Detection"]
        ArtifactIdentification["Artifact Identification"]
        EmbeddedPEDetection["Embedded PE Detection"]
        FunctionAnalysis["Function Analysis via Vivisect"]
        HashCalculation["Hash Calculation"]
        Reporting["Report Generation"]
    end
```

Sources: [Modules/windows_static_analyzer.py:138-767]()

## File Type Handling

The Windows analyzer module can process three main types of Windows files:

| File Type | Detection Method | Primary Analysis Functions |
|-----------|-----------------|----------------------------|
| Standard PE | `file` command output | `gather_windows_imports_and_exports()`, `section_parser()` |
| .NET Executable | Detection of .NET headers | `dotnet_file_analyzer()` |
| MSI Installer | Detection of MSI signature | `msi_file_analyzer()` |

Upon file type detection, the analyzer routes the file to the appropriate analysis path while maintaining a common set of analysis features applicable to all file types.

Sources: [Modules/windows_static_analyzer.py:148-161]()

## Core Analysis Features

### API Import and Export Analysis

The Windows analyzer extracts and analyzes all imports and exports from the executable, providing insight into the file's capabilities and potential malicious behavior.

```mermaid
flowchart TD
    ImportExtraction["Import/Export Extraction"] --> ImportList["Windows Imports & Exports Array"]
    ImportList --> ApiCategorizer["API Categorizer"]
    
    ApiCategorizer --> Categories{API Categories}
    
    Categories -->|"Registry"| RegAPIs["Registry APIs"]
    Categories -->|"File"| FileAPIs["File Handling APIs"]
    Categories -->|"Networking/Web"| NetAPIs["Networking APIs"]
    Categories -->|"Keyboard/Keylogging"| KeyAPIs["Keylogging APIs"]
    Categories -->|"Process"| ProcAPIs["Process APIs"]
    Categories -->|"Memory Management"| MemAPIs["Memory Management APIs"]
    Categories -->|"Dll/Resource Handling"| DllAPIs["DLL/Resource APIs"]
    Categories -->|"Evasion/Bypassing"| EvasionAPIs["Evasion APIs"]
    Categories -->|"System/Persistence"| SysAPIs["System/Persistence APIs"]
    Categories -->|"COMObject"| COMAPIs["COM Object APIs"]
    Categories -->|"Cryptography"| CryptoAPIs["Cryptography APIs"]
    Categories -->|"Information Gathering"| InfoAPIs["Information Gathering APIs"]
    Categories -->|"Other/Unknown"| OtherAPIs["Other/Unknown APIs"]
    
    RegAPIs --> OutputTables["Category Tables"]
    FileAPIs --> OutputTables
    NetAPIs --> OutputTables
    KeyAPIs --> OutputTables
    ProcAPIs --> OutputTables
    MemAPIs --> OutputTables
    DllAPIs --> OutputTables
    EvasionAPIs --> OutputTables
    SysAPIs --> OutputTables
    COMAPIs --> OutputTables
    CryptoAPIs --> OutputTables
    InfoAPIs --> OutputTables
    OtherAPIs --> OutputTables
    
    OutputTables --> HighRiskHighlight["Highlight High-Risk Categories"]
    HighRiskHighlight --> Report["Results Table & Report"]
```

The API categorization process helps analysts quickly identify potential malicious capabilities. High-risk categories (such as Keylogging, Evasion, System/Persistence, Cryptography, and Information Gathering) are highlighted to draw attention to potential threats.

Sources: [Modules/windows_static_analyzer.py:163-214]()

### PE Section Analysis

The analyzer examines PE sections, providing information about each section's characteristics including entropy, which can indicate potential obfuscation or encryption.

| Section Information | Description |
|---------------------|-------------|
| Section Name | Identifies the purpose of the section (e.g., .text, .data, .rsrc) |
| Virtual Size | Size of the section when loaded into memory |
| Virtual Address | Address of the section when loaded into memory |
| Size of Raw Data | Size of the section in the file |
| Pointer to Raw Data | Location of the section in the file |
| Entropy | Measure of randomness (high entropy > 7.0 indicates potential obfuscation) |

High entropy sections (≥ 7.0) are flagged as potentially obfuscated, which is a common technique used by malware to hide malicious code.

Sources: [Modules/windows_static_analyzer.py:349-393]()

### String Analysis

The analyzer performs comprehensive string extraction and analysis, including:

1. Standard string extraction (`strings` command)
2. Advanced string extraction via FLARE FLOSS:
   - Stack strings - strings constructed on the stack at runtime
   - Tight strings - strings used in tight loops
   - Decoded strings - strings decoded at runtime via function emulation

This multi-layered approach helps identify strings that might be hidden by obfuscation techniques commonly used in malware.

Sources: [Modules/windows_static_analyzer.py:395-456](), [requirements.txt:22]()

### Registry and Artifact Analysis

The analyzer searches for registry keys and other artifacts that might indicate the file's behavior or intentions:

1. Registry key detection - matches known registry patterns against strings in the file
2. Special artifact detection - identifies specific patterns associated with malware
3. Interesting string pattern detection - finds file paths, privilege escalation attempts, and other suspicious strings

Known suspicious registry keys are highlighted, making potential persistence mechanisms or configuration changes easier to spot.

Sources: [Modules/windows_static_analyzer.py:264-333]()

### Debug Information Analysis

The analyzer extracts and examines debug information, which can reveal details about the development environment and sometimes attribution information:

1. PDB path extraction - can reveal compilation environment details
2. Debug signature analysis - matched against known malicious debug signatures
3. Check against malicious PDB database - identifies known malicious development signatures

This information can provide insight into the origin of the sample and help with attribution.

Sources: [Modules/windows_static_analyzer.py:613-653]()

## .NET-Specific Analysis

For .NET executables, the analyzer performs specialized analysis:

```mermaid
flowchart TD
    DotNetFile["Input .NET File"] --> AssemblyLoad["AssemblyDef.Load"]
    AssemblyLoad --> ClassExtract["Class Extraction"]
    ClassExtract --> MethodExtract["Method Extraction"]
    
    MethodExtract --> BlacklistCheck["Check Against Blacklisted Methods"]
    ClassExtract --> PatternMatch["Pattern Matching"]
    
    PatternMatch --> FamilyIdentify["Malware Family Identification"]
    BlacklistCheck --> SuspiciousHighlight["Highlight Suspicious Methods"]
    
    FamilyIdentify --> FamilyTable["Family Detection Table"]
    SuspiciousHighlight --> MethodTable["Methods Table"]
```

In addition to standard analysis features, .NET analysis includes:

1. Assembly examination using dnlib
2. Class and method extraction
3. Suspicious method identification by comparing against a blacklist
4. Malware family detection based on known patterns in class names

Sources: [Modules/windows_static_analyzer.py:655-700]()

## YARA Rule Scanning

YARA rules provide powerful pattern matching capabilities to identify known malware families and behaviors:

1. Rules are loaded from the configured rule path
2. Each rule is compiled and matched against the file
3. Matches include the rule name, matched strings, and their offsets in the file

YARA rules enhance detection capabilities by leveraging community and custom signatures for known threats.

Sources: [Modules/windows_static_analyzer.py:534-572](), [Systems/Windows/YaraRules_Windows/win.lumma_auto.yar:1-168]()

## Function Analysis with Vivisect

The analyzer leverages the Vivisect framework to perform in-depth function analysis:

1. Function information extraction - name, size, offset
2. Cross-reference analysis - identify code relationships
3. Stack and tight string extraction - reveal hidden strings
4. Function emulation - decode obfuscated strings

Functions with unusually large sizes (≥ 200 bytes) are highlighted as potentially significant, as they may contain complex logic or obfuscated code.

Sources: [Modules/windows_static_analyzer.py:419-506](), [requirements.txt:23]()

## Embedded PE Detection

The analyzer can detect additional PE files embedded within the main executable, which is a common technique used by droppers and installers:

1. Searches for MZ headers (4D5A9000) not at the beginning of the file
2. Reports the number of potential embedded PE files
3. Suggests using the `--sigcheck` option for extraction

This capability helps identify multi-stage malware where the initial executable contains additional payloads.

Sources: [Modules/windows_static_analyzer.py:335-347]()

## Report Generation

The analyzer can generate comprehensive JSON reports containing all analysis findings:

```mermaid
flowchart LR
    Analysis["Analysis Results"] --> ReportStructure["Report Structure"]
    
    ReportStructure --> BasicInfo["Basic Information"]
    ReportStructure --> HashInfo["File Hashes"]
    ReportStructure --> ImportInfo["Import/Export Information"]
    ReportStructure --> CategoryInfo["API Categories"]
    ReportStructure --> YaraInfo["YARA Matches"]
    ReportStructure --> DLLInfo["Linked DLLs"]
    ReportStructure --> DebugInfo["Debug Information"]
    ReportStructure --> SectionInfo["Section Information"]
    
    BasicInfo --> JSONReport["JSON Report File"]
    HashInfo --> JSONReport
    ImportInfo --> JSONReport
    CategoryInfo --> JSONReport
    YaraInfo --> JSONReport
    DLLInfo --> JSONReport
    DebugInfo --> JSONReport
    SectionInfo --> JSONReport
```

The report contains:

1. Basic file information (name, timestamp)
2. Cryptographic hashes (MD5, SHA1, SHA256, IMPHASH)
3. Import/export statistics
4. Categorized API functions
5. YARA rule matches
6. Linked DLLs
7. Debug information
8. Section details with entropy values

Reports are saved with the naming convention `sc0pe_windows_[SHA256]_report.json` for easy reference and integration with other tools.

Sources: [Modules/windows_static_analyzer.py:111-127](), [Modules/windows_static_analyzer.py:574-577]()

## Integration with Other Qu1cksc0pe Components

The Windows executable analyzer integrates with other Qu1cksc0pe components:

```mermaid
flowchart TD
    WinAnalyzer["Windows Static Analyzer"] --> HashScanner["Hash Scanner"]
    WinAnalyzer --> ResourceChecker["Resource Checker"]
    WinAnalyzer --> DomainCatcher["Domain Catcher"]
    WinAnalyzer --> SigChecker["Signature Checker"]
    WinAnalyzer --> PackerAnalyzer["Packer Analyzer"]
    WinAnalyzer --> VTWrapper["VirusTotal Wrapper"]
    WinAnalyzer --> WinDynamic["Windows Dynamic Analyzer"]
    
    HashScanner -->|"--hashscan option"| MalwareDB["Malware Hash Database"]
    ResourceChecker -->|"--resource option"| ResourceExtract["Resource Extraction"]
    DomainCatcher -->|"--domain option"| URLExtraction["URL Extraction"]
    SigChecker -->|"--sigcheck option"| EmbeddedExtract["Embedded File Extraction"]
    PackerAnalyzer -->|"--packer option"| PackerDetection["Packer Detection"]
    VTWrapper -->|"--vtFile option"| VirusTotal["VirusTotal Analysis"]
    WinDynamic -->|"--watch option"| DynamicAnalysis["Dynamic Analysis"]
```

These integrations allow for more comprehensive analysis by leveraging specialized modules for specific tasks:

1. Hash scanning - Compare file hashes against known malware databases
2. Resource checking - Extract and analyze embedded resources
3. Domain extraction - Find and analyze network indicators
4. Signature checking - Extract embedded files
5. Packer detection - Identify known packers and obfuscators
6. VirusTotal integration - Check results against VirusTotal database
7. Dynamic analysis - Observe behavior during execution

Sources: [Modules/windows_static_analyzer.py:608-612]()

## Conclusion

The Windows executable analyzer provides comprehensive static analysis capabilities for Windows PE files, .NET executables, and MSI installers. By combining traditional PE analysis with advanced techniques like API categorization, YARA scanning, and function analysis, it helps identify potential threats and understand file behavior without execution.

For deeper analysis of suspicious executables, the analyzer can be combined with other Qu1cksc0pe components, particularly the Windows Dynamic Analyzer, to provide a complete picture of the file's capabilities and intentions.

---

# Page: Android APK Analysis

# Android APK Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/apkAnalyzer.py](Modules/apkAnalyzer.py)
- [Modules/apkSecCheck.py](Modules/apkSecCheck.py)
- [Modules/hashScanner.py](Modules/hashScanner.py)
- [README.md](README.md)
- [Systems/Android/libScanner.conf](Systems/Android/libScanner.conf)
- [qu1cksc0pe.py](qu1cksc0pe.py)

</details>



## Purpose and Scope

This document details Qu1cksc0pe's Android application analysis capabilities. The system supports comprehensive static analysis of Android package files (APK), Java Archive files (JAR), and Dalvik Executable files (DEX). For dynamic analysis capabilities of Android applications, see [Dynamic Analysis: Android](#4.2).

Qu1cksc0pe's Android analyzer extracts extensive information from Android applications, including permissions, components, security configurations, and potential malicious behaviors, helping analysts quickly assess the security posture and functionality of Android applications.

Sources: [README.md:23-33](), [qu1cksc0pe.py:161-182]()

## Analysis Workflow

### Android Analysis Process

```mermaid
flowchart TD
    Start[Input Android File] --> Identification{"File Type\nIdentification"}
    Identification -->|APK| APKAnalysis["APK Analysis"]
    Identification -->|JAR| JARAnalysis["JAR Analysis"]
    Identification -->|DEX| DEXAnalysis["DEX Analysis"]
    
    APKAnalysis --> GeneralInfo["Extract General Information\n- Package Name\n- App Name\n- Main Activity\n- SDK Version"]
    GeneralInfo --> PermAnalysis["Permission Analysis"]
    PermAnalysis --> ComponentScan["Component Analysis\n- Activities\n- Services\n- Receivers\n- Providers"]
    ComponentScan --> YaraScan["YARA Rule Matching"]
    YaraScan --> LibAnalysis["Library Analysis"]
    LibAnalysis --> FamilyDetect["Malware Family Detection"]
    FamilyDetect --> SourceCodeAnalysis["Source Code Analysis"]
    SourceCodeAnalysis --> IPURLExtract["IP & URL Extraction"]
    IPURLExtract --> ReportGen["Report Generation"]
    
    JARAnalysis --> ManifestParse["Parse MANIFEST.MF"]
    ManifestParse --> JARSourceAnalysis["Source Code Analysis"]
    JARSourceAnalysis --> JARReportGen["Report Generation"]
    
    DEXAnalysis --> DEXSourceAnalysis["Source Code Analysis"]
    DEXSourceAnalysis --> DEXReportGen["Report Generation"]
    
    APKAnalysis -.->|Optional| SecurityCheck["Security Analysis\n- Debuggable\n- AllowBackup\n- CleartextTraffic\n- Exported Components"]
```

Sources: [Modules/apkAnalyzer.py:613-686](), [qu1cksc0pe.py:161-182]()

## APK Analysis Capabilities

The APK analyzer provides comprehensive static analysis of Android applications, extracting a wide range of information:

| Category | Information Extracted |
|----------|----------------------|
| General Information | App name, Package name, Main activity, SDK version |
| Package Verification | Google Play Store presence |
| Components | Activities, Services, Providers, Receivers |
| Security | Permissions (normal vs dangerous), Libraries, Signatures |
| Code Analysis | Code patterns, Malicious behaviors, Function detection |
| Network | URLs, IP addresses, Server locations |
| Malware Detection | YARA rule matching, Malware family detection |

Sources: [Modules/apkAnalyzer.py:109-135](), [README.md:114-116]()

### Core Analysis Components

```mermaid
flowchart TD
    subgraph "Android Analysis System"
        APKAnalyzer["APKAnalyzer Class"]
        YaraScanner["YARA Rule Scanner"]
        PatternMatcher["Code Pattern Matcher"]
        ManifestParser["Manifest Parser"]
        PermissionAnalyzer["Permission Analyzer"]
        MalwareFamilyDetector["Malware Family Detector"]
        SourceDecompiler["Source Decompiler"]
        SecurityChecker["Security Checker"]
        NetworkExtractor["Network Extractor"]
    end
    
    APKAnalyzer --> YaraScanner
    APKAnalyzer --> PatternMatcher
    APKAnalyzer --> ManifestParser
    APKAnalyzer --> PermissionAnalyzer
    APKAnalyzer --> MalwareFamilyDetector
    APKAnalyzer --> SourceDecompiler
    APKAnalyzer --> NetworkExtractor
    APKAnalyzer -.-> SecurityChecker
    
    SourceDecompiler -->|Uses| Jadx["External Tool: JADX"]
    ManifestParser -->|Parses| AndroidManifest["AndroidManifest.xml"]
    YaraScanner -->|Uses| YaraRules["YARA Rules"]
    PatternMatcher -->|Uses| Patterns["Detection Patterns JSON"]
    PermissionAnalyzer -->|Uses| PermissionsDB["Permissions Database"]
```

Sources: [Modules/apkAnalyzer.py:109-135](), [Systems/Android/libScanner.conf:1-6]()

## General Information Extraction

The analyzer extracts basic information about the Android application including:

- Application name
- Package name 
- Google Play Store presence verification
- SDK version
- Main activity
- Libraries
- Signatures

This information helps establish the identity and basic properties of the application.

```
App Name: ExampleApp
Package Name: com.example.app
Google Play Store: Found
SDK Version: 30
Main Activity: com.example.app.MainActivity
```

Sources: [Modules/apkAnalyzer.py:542-610]()

## Permission Analysis

The permission analyzer categorizes permissions into "Risky" and "Info" based on a predefined permissions database. This helps quickly identify applications requesting potentially dangerous permissions.

```mermaid
flowchart LR
    APK["APK File"] --> Permissions["Extract Permissions"]
    Permissions --> Analyzer["Permission Analyzer"]
    PermDB["Permissions Database"] --> Analyzer
    Analyzer --> Categorize{"Categorize"}
    Categorize -->|Found in Risk DB| Dangerous["Dangerous Permission"]
    Categorize -->|Normal| Regular["Regular Permission"]
```

Sources: [Modules/apkAnalyzer.py:444-478]()

## Component Analysis

Qu1cksc0pe extracts and analyzes different components of Android applications:

- **Activities**: User interface screens
- **Services**: Background processes
- **Receivers**: Components responding to broadcast announcements
- **Providers**: Components managing access to application data
- **Features**: Hardware or software features the app requires

This helps understand the application's structure and potential interaction points.

Sources: [Modules/apkAnalyzer.py:481-540]()

## Security Analysis

The security analyzer (`apkSecCheck.py`) examines the `AndroidManifest.xml` file for security-related configurations:

| Security Check | Purpose | Secure Setting |
|----------------|---------|---------------|
| `android:debuggable` | Determines if app can be debugged | `false` |
| `android:allowBackup` | Controls if app data can be backed up | `false` |
| `android:usesCleartextTraffic` | Controls if app can use unencrypted HTTP | `false` |
| `android:networkSecurityConfig` | Network security policy file | Present |
| Exported Activities | Activities accessible from other apps | `false` unless necessary |
| Exported Providers | Content providers accessible from other apps | `false` unless necessary |

Sources: [Modules/apkSecCheck.py:24-148]()

## Source Code Analysis

The source code analyzer decompiles the APK using JADX and analyzes the resulting source code for potentially malicious patterns defined in a detection patterns JSON file.

```mermaid
flowchart TD
    APK["APK File"] --> JADX["JADX Decompiler"]
    JADX --> Sources["Decompiled Source Code"]
    Sources --> PatternScanner["Pattern Scanner"]
    DetectionPatterns["Detection Patterns JSON"] --> PatternScanner
    PatternScanner --> Results["Detected Patterns"]
    Results --> Report["Analysis Report"]
```

The analyzer can detect various patterns related to:
- Command execution
- Cryptography operations
- File system operations
- Network communications
- Privacy-related functions
- Security bypasses

Sources: [Modules/apkAnalyzer.py:232-275](), [Modules/apkAnalyzer.py:399-442]()

## YARA Rule Scanning

The YARA rule scanner matches Android application components against a database of YARA rules to detect known malicious patterns:

1. Scans the APK file directly with YARA rules
2. Decompiles the APK and scans native libraries (.so files)
3. Reports matched rules with details about offsets and matched patterns

```mermaid
flowchart TD
    APK["APK File"] --> YaraScanner["YARA Scanner"]
    YaraRules["YARA Rules Database"] --> YaraScanner
    APK --> Decompiler["Decompiler"]
    Decompiler --> Libraries["Native Libraries (.so)"]
    Libraries --> LibScanner["Library YARA Scanner"]
    YaraRules --> LibScanner
    YaraScanner --> MatchReport["Match Report"]
    LibScanner --> MatchReport
```

Sources: [Modules/apkAnalyzer.py:148-190](), [Modules/apkAnalyzer.py:191-215]()

## Malware Family Detection

Qu1cksc0pe includes a malware family detection module (`andro_familydetect.py`) which is invoked during the analysis process. This module helps identify if the application belongs to a known malware family based on its characteristics.

Sources: [Modules/apkAnalyzer.py:671-673]()

## Network Indicators Extraction

The network indicators extraction functionality identifies and extracts:

1. IP addresses - With additional metadata like country, city, ISP
2. URLs - Full URLs found in the application code and resources

This information is valuable for understanding the application's communication endpoints and potential command and control servers.

Sources: [Modules/apkAnalyzer.py:400-442]()

## Report Generation

Qu1cksc0pe generates a comprehensive JSON report containing all the analyzed information. The report structure includes:

```json
{
  "target_file": "example.apk",
  "app_name": "Example App",
  "package_name": "com.example.app",
  "play_store": true,
  "sdk_version": "30",
  "main_activity": "com.example.app.MainActivity",
  "features": [],
  "activities": [],
  "services": [],
  "receivers": [],
  "providers": [],
  "libraries": [],
  "signatures": [],
  "permissions": [],
  "matched_rules": [],
  "code_patterns": {},
  "user": "username",
  "date": "25-06-2023"
}
```

Sources: [Modules/apkAnalyzer.py:115-134](), [Modules/apkAnalyzer.py:136-139]()

## JAR and DEX Analysis

In addition to APK analysis, Qu1cksc0pe can analyze:

- **JAR files**: Java Archive files often used by Android applications
  - Extracts and analyses MANIFEST.MF
  - Decompiles and analyzes Java source code

- **DEX files**: Dalvik Executable files containing compiled Android application code
  - Decompiles and analyzes source code
  - Detects suspicious patterns

Sources: [Modules/apkAnalyzer.py:277-344](), [Modules/apkAnalyzer.py:337-343]()

## Integration with Other Modules

Android APK analysis can be integrated with other Qu1cksc0pe modules:

- **Resource Analysis**: Extract and analyze resources from APK files
- **Hash Scanner**: Check application hash against known malware database
- **VirusTotal**: Submit application to VirusTotal for additional analysis

Sources: [README.md:110-118]()

## Usage Examples

To analyze an Android APK file:

```
python qu1cksc0pe.py --file suspicious.apk --analyze
```

To check the security of an Android APK after analysis:

```
# This will be prompted after initial analysis
Do you want to check target app's security? This process will take a while.[Y/n]: Y
```

To generate a report file (JSON format):

```
python qu1cksc0pe.py --file suspicious.apk --analyze --report
```

Sources: [qu1cksc0pe.py:161-182](), [README.md:36-38]()

---

# Page: Document Analysis

# Document Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/banners.py](Modules/banners.py)
- [Modules/document_analyzer.py](Modules/document_analyzer.py)
- [Systems/Windows/windows_debug_signatures](Systems/Windows/windows_debug_signatures)

</details>



The Document Analysis module in Qu1cksc0pe is designed to analyze various document file formats for potentially malicious content. This component can detect embedded malware, malicious macros, scripts, URLs, and other indicators of compromise that are commonly found in weaponized documents. For analysis of Windows executables, see [Windows Executable Analysis](#3.1), and for Android applications, see [Android APK Analysis](#3.2).

## Supported File Types

The Document Analysis module supports a wide range of document formats that are commonly used as attack vectors:

| File Type | Description | Detection Method |
|-----------|-------------|------------------|
| Office Documents | Microsoft Word, Excel (DOCX, XLSX, DOC, XLS) | Magic bytes, file signatures |
| PDF Files | Portable Document Format | Magic bytes |
| OneNote Files | Microsoft OneNote (.one) | File extension |
| HTML Files | Web documents | Magic bytes |
| RTF Files | Rich Text Format | Magic bytes |
| Archive-based documents | ZIP-based Office documents | Magic bytes |

Sources: [Modules/document_analyzer.py:134-150]()

## Analysis Architecture

The Document Analysis component follows a modular design that first identifies the file type and then applies type-specific analysis techniques. The system employs a range of detection methods including YARA rules, regular expression pattern matching, and structural analysis.

```mermaid
flowchart TB
    Input["Input Document File"] --> FileType{"File Type Detection"}
    
    FileType -->|Office Document| OfficeAnalysis["Office Document Analysis"]
    FileType -->|PDF| PDFAnalysis["PDF Analysis"]
    FileType -->|OneNote| OneNoteAnalysis["OneNote Analysis"]
    FileType -->|HTML| HTMLAnalysis["HTML Analysis"]
    FileType -->|RTF| RTFAnalysis["RTF Analysis"]
    
    OfficeAnalysis --> CommonAnalyses
    PDFAnalysis --> CommonAnalyses
    OneNoteAnalysis --> CommonAnalyses
    HTMLAnalysis --> CommonAnalyses
    RTFAnalysis --> CommonAnalyses
    
    subgraph CommonAnalyses["Common Analysis Techniques"]
        YARAScanning["YARA Rule Matching"]
        URLExtraction["URL Extraction"]
        EmbeddedContent["Embedded Content Detection"]
    end
    
    CommonAnalyses --> Results["Analysis Results"]
```

Sources: [Modules/document_analyzer.py:1059-1078]()

## Core Components and Process Flow

The Document Analyzer identifies the file type using both file extension and magic bytes, then routes the file to specialized analyzers based on the detected type.

```mermaid
classDiagram
    class DocumentAnalyzer {
        +CheckExt()
        +DocumentYara()
        +Structure()
        +MacroParser()
        +MacroHunter()
        +BasicInfoGa()
        +ole_stream_analysis()
        +OneNoteAnalysis()
        +PDFAnalysis()
        +HTMLanalysis()
        +RTFAnalysis()
    }
    
    DocumentAnalyzer --> "file type" CheckExt
    CheckExt --> "if doc/docx/xls/xlsx" BasicInfoGa
    CheckExt --> "if pdf" PDFAnalysis
    CheckExt --> "if onenote" OneNoteAnalysis
    CheckExt --> "if html" HTMLanalysis
    CheckExt --> "if rtf" RTFAnalysis
    
    BasicInfoGa --> Structure
    BasicInfoGa --> DocumentYara
    BasicInfoGa --> "if OLE file" ole_stream_analysis
    BasicInfoGa --> "if has macros" MacroHunter
```

Sources: [Modules/document_analyzer.py:81-416](), [Modules/document_analyzer.py:1059-1078]()

## Document Type-Specific Analysis

### Office Document Analysis

Office documents are analyzed for:

1. **Macro Detection and Analysis**: Identifies VBA and XLM macros, detects VBA stomping, and extracts macros for further analysis.
2. **OLE Object Analysis**: Analyzes embedded OLE objects that may contain malicious code.
3. **Structure Analysis**: Examines document structure, looking for suspicious components and embedded binaries.
4. **URL Extraction**: Identifies potentially malicious URLs embedded in the document.

```mermaid
flowchart TD
    OfficeDoc["Office Document"] --> BasicInfo["Basic Information Gathering"]
    
    BasicInfo --> OLECheck{"OLE File?"}
    BasicInfo --> EncryptionCheck{"Encrypted?"}
    BasicInfo --> Structure["Structure Analysis"]
    BasicInfo --> YARAScanning["YARA Rule Matching"]
    
    OLECheck -->|"Yes"| OLEAnalysis["OLE Stream Analysis"]
    
    Structure --> EmbeddedBinary{"Contains Embedded Binaries?"}
    EmbeddedBinary -->|"Yes"| BinaryAnalysis["Binary Analysis"]
    
    BasicInfo --> MacroCheck{"Contains Macros?"}
    MacroCheck -->|"Yes"| MacroHunter["Macro Hunter"]
    MacroHunter --> MacroParser["Macro Parser"]
    MacroHunter --> MacroExtraction["Macro Extraction"]
```

Sources: [Modules/document_analyzer.py:369-413](), [Modules/document_analyzer.py:294-367](), [Modules/document_analyzer.py:416-439]()

### PDF Analysis

PDF files are analyzed for:

1. **Metadata Extraction**: Extracts metadata for information about the document's creator and properties.
2. **PDF Catalog Analysis**: Identifies suspicious catalog entries like JavaScript, OpenAction, and EmbeddedFile.
3. **Suspicious String Detection**: Searches for strings commonly associated with malicious PDFs.
4. **URL Extraction**: Identifies potentially malicious URLs embedded in the document.
5. **PDF Stream Analysis**: Examines PDF streams for embedded files or malicious content.

```mermaid
flowchart TD
    PDFFile["PDF File"] --> PDFAnalysis["PDF Analysis"]
    
    PDFAnalysis --> MetadataExtraction["Metadata Extraction"]
    PDFAnalysis --> CatalogAnalysis["PDF Catalog Analysis"]
    PDFAnalysis --> SuspiciousStrings["Suspicious String Detection"]
    PDFAnalysis --> URLExtraction["URL Extraction"]
    PDFAnalysis --> StreamAnalysis["PDF Stream Analysis"]
    
    CatalogAnalysis --> SuspiciousKeys{"Suspicious Keys?"}
    SuspiciousKeys -->|"JavaScript, OpenAction, etc."| FlagSuspicious["Flag as Suspicious"]
    
    StreamAnalysis --> EmbeddedFile{"Contains Embedded Files?"}
    EmbeddedFile -->|"Yes"| FileExtraction["File Extraction"]
    
    StreamAnalysis --> URIObject{"Contains URI Objects?"}
    URIObject -->|"Yes"| ExtractURLs["Extract URLs"]
```

Sources: [Modules/document_analyzer.py:492-675]()

### OneNote Analysis

OneNote files are analyzed for:

1. **Embedded URL Detection**: Identifies potentially malicious URLs in the document.
2. **Embedded File Detection**: Locates and extracts embedded files for further analysis.
3. **YARA Rule Matching**: Applies YARA rules to detect known malicious patterns.

```mermaid
flowchart TD
    OneNoteFile["OneNote File"] --> OneNoteAnalysis["OneNote Analysis"]
    
    OneNoteAnalysis --> URLSearch["Search for URLs"]
    OneNoteAnalysis --> EncryptionCheck{"Contains Encrypted Data?"}
    OneNoteAnalysis --> EmbeddedFiles["Search for Embedded Files"]
    
    EmbeddedFiles --> FileExtraction["Embedded File Extraction"]
    OneNoteAnalysis --> YARAScanning["YARA Rule Matching"]
```

Sources: [Modules/document_analyzer.py:441-490]()

### HTML Analysis

HTML files are analyzed for:

1. **Malicious Code Pattern Detection**: Identifies patterns associated with malicious HTML code.
2. **URL Extraction**: Extracts URLs for further analysis.
3. **JavaScript Analysis**: Extracts and analyzes JavaScript for potentially malicious code.
4. **Input Point Analysis**: Examines input elements that might be used for phishing.
5. **IFrame Detection**: Identifies iframes that might load malicious content.
6. **PowerShell Code Detection**: Looks for PowerShell code patterns that might indicate malicious behavior.
7. **Base64 Decoding**: Decodes and analyzes base64-encoded content that might hide malicious code.

```mermaid
flowchart TD
    HTMLFile["HTML File"] --> HTMLAnalysis["HTML Analysis"]
    
    HTMLAnalysis --> MaliciousCode["Malicious Code Pattern Detection"]
    HTMLAnalysis --> URLExtraction["URL Extraction"]
    HTMLAnalysis --> JavaScriptDump["JavaScript Analysis"]
    HTMLAnalysis --> InputPoints["Input Point Analysis"]
    HTMLAnalysis --> IFrameDetection["IFrame Detection"]
    HTMLAnalysis --> PowerShellDetection["PowerShell Code Detection"]
    HTMLAnalysis --> Base64Analysis["Base64 Decoding"]
    HTMLAnalysis --> SuspiciousFiles["Suspicious File Detection"]
    
    JavaScriptDump --> Extraction{"Potential Malicious JS?"}
    Extraction -->|"Yes"| JSExtraction["Extract JavaScript"]
    
    Base64Analysis --> Decode{"Decodable Content?"}
    Decode -->|"Yes"| DecodedContent["Analyze Decoded Content"]
```

Sources: [Modules/document_analyzer.py:677-804]()

### RTF Analysis

RTF files are analyzed for:

1. **Malicious Code Pattern Detection**: Identifies patterns associated with malicious RTF files.
2. **Exploit Detection and Extraction**: Identifies and extracts potential exploits embedded in the RTF file.
3. **URL Extraction**: Extracts URLs for further analysis.
4. **YARA Rule Matching**: Applies YARA rules to detect known malicious patterns.

```mermaid
flowchart TD
    RTFFile["RTF File"] --> RTFAnalysis["RTF Analysis"]
    
    RTFAnalysis --> MaliciousPatterns["Malicious Pattern Detection"]
    RTFAnalysis --> ExploitDetection["Exploit Detection"]
    RTFAnalysis --> URLExtraction["URL Extraction"]
    RTFAnalysis --> YARAScanning["YARA Rule Matching"]
    
    MaliciousPatterns --> AttackTypeID["Identify Attack Types"]
    
    ExploitDetection --> ExploitCheck{"Contains Exploit?"}
    ExploitCheck -->|"Yes"| ExploitExtraction["Exploit Extraction"]
```

Sources: [Modules/document_analyzer.py:1000-1053]()

## Key Detection Capabilities

### YARA Rule Matching

The Document Analyzer uses YARA rules to identify known malicious patterns in document files. The `DocumentYara` method compiles and applies YARA rules from the specified directory to the target file.

```mermaid
flowchart LR
    YARAScanning["YARA Scanning"] --> CompileRules["Compile YARA Rules"]
    CompileRules --> MatchRules["Match Rules Against Document"]
    MatchRules --> Results{"Matches Found?"}
    Results -->|"Yes"| DisplayMatches["Display Match Information"]
    Results -->|"No"| NoMatches["Report No Matches"]
```

Sources: [Modules/document_analyzer.py:152-190]()

### Macro Analysis

For documents containing macros, the system can detect, analyze, and extract them for further examination. The macro hunter identifies both VBA and XLM macros and can detect VBA stomping techniques.

```mermaid
flowchart TD
    MacroHunter["Macro Hunter"] --> VBACheck{"Contains VBA Macros?"}
    MacroHunter --> XLMCheck{"Contains XLM Macros?"}
    
    VBACheck -->|"Yes"| StompingCheck{"VBA Stomping?"}
    VBACheck -->|"Yes"| VBAAnalysis["Analyze VBA Macros"]
    XLMCheck -->|"Yes"| XLMAnalysis["Analyze XLM Macros"]
    
    VBAAnalysis --> MacroParser["Macro Parser"]
    XLMAnalysis --> MacroParser
    
    MacroParser --> Categories["Categorize by Threat Level"]
    Categories --> Suspicious["Suspicious"]
    Categories --> IOC["IOC"]
    Categories --> AutoExec["AutoExec"]
    
    MacroHunter --> ExtractionOption{"Extract Macros?"}
    ExtractionOption -->|"Yes"| MacroExtraction["Extract Macros"]
```

Sources: [Modules/document_analyzer.py:294-367]()

### Embedded Binary Detection

The Document Analyzer can identify and analyze embedded binaries within document files, which are often used to deliver malware.

```mermaid
flowchart TD
    DocumentStructure["Document Structure Analysis"] --> Components["Extract Components"]
    Components --> BinaryCheck{"Contains Binary Files?"}
    
    BinaryCheck -->|"Yes"| BinaryAnalysis["Binary Analysis"]
    BinaryAnalysis --> JARCheck["Check for JAR Indicators"]
    BinaryAnalysis --> VBACheck["Check for VBA Indicators"]
    
    JARCheck --> JARDetection{"JAR Detected?"}
    JARDetection -->|"Yes"| ReportJAR["Report JAR Binary"]
    
    VBACheck --> VBADetection{"VBA Detected?"}
    VBADetection -->|"Yes"| ReportVBA["Report VBA Binary"]
```

Sources: [Modules/document_analyzer.py:237-247](), [Modules/document_analyzer.py:248-291]()

## Integration with Other Modules

The Document Analysis module integrates with other Qu1cksc0pe components to provide comprehensive analysis:

1. **YARA Rules**: Utilizes YARA rules for pattern matching, shared with other analysis modules.
2. **Domain Checking**: Leverages the Domain Catcher functionality to analyze extracted URLs.
3. **Strings Extraction**: Uses the strings utility to extract text from binary files for analysis.

```mermaid
flowchart LR
    DocumentAnalyzer["Document Analyzer"] --> YARAScanning["YARA Rule Matching"]
    DocumentAnalyzer --> DomainCatcher["Domain Checker"]
    DocumentAnalyzer --> StringsExtraction["Strings Extraction"]
    
    YARAScanning --> SharedRules["Shared YARA Rules"]
    DomainCatcher --> WhitelistCheck["Whitelist Check"]
    StringsExtraction --> RegexPatterns["Regex Pattern Matching"]
```

Sources: [Modules/document_analyzer.py:152-190](), [Modules/document_analyzer.py:152-190]()

## Malicious Pattern Detection

The Document Analyzer includes specialized detection for various malicious patterns:

### HTML Malicious Code Patterns

Detects patterns in HTML files that indicate potential malicious behavior, such as obfuscation techniques, JavaScript exploits, and phishing elements.

### RTF Exploit Patterns

Identifies patterns in RTF files associated with known exploits, including:
- `\bin` patterns used in RTF exploits
- `\objupdate` patterns associated with RTF exploits
- `\objdata` patterns used to embed malicious content
- `\ods` patterns that might contain exploits

The system can detect specific exploits like CVE-2017-11882 and VBScript-based attacks.

### PDF Suspicious Patterns

Looks for suspicious elements in PDF files, including:
- JavaScript and ActionScript code
- Auto-opening actions
- Launch actions for executing commands
- Embedded files
- Suspicious strings like system32, cmd.exe, and script tags

Sources: [Modules/document_analyzer.py:805-850](), [Modules/document_analyzer.py:90-131](), [Modules/document_analyzer.py:534-548]()

## Output and Reporting

The Document Analyzer provides detailed output organized in tables, making it easy to understand the analysis results:

1. **Document Structure**: Tables showing the document components and structure
2. **Embedded Links**: Tables of detected URLs and links
3. **Macro Information**: Tables categorizing macros by threat level with descriptions
4. **Suspicious Patterns**: Tables of detected suspicious patterns with counts
5. **Input Points**: Tables of form input elements (for HTML analysis)
6. **Embedded Files**: Tables of embedded files with identifiers and extensions

The system can also extract and save detected components for further analysis:
- Extracted macros
- Embedded files from OneNote documents
- Decoded JavaScript from HTML files
- Embedded exploits from RTF files
- Embedded files from PDF documents

Sources: [Modules/document_analyzer.py:256-264](), [Modules/document_analyzer.py:297-318](), [Modules/document_analyzer.py:468-477](), [Modules/document_analyzer.py:550-563](), [Modules/document_analyzer.py:567-591]()

## Analysis Example Flow

Below is a typical flow for analyzing an Office document:

```mermaid
sequenceDiagram
    participant User as "User"
    participant QS as "Qu1cksc0pe"
    participant DA as "Document Analyzer"
    participant YR as "YARA Rules"
    participant FS as "File System"
    
    User->>QS: "Submit Office Document"
    QS->>DA: "Document File"
    DA->>DA: "CheckExt() - Determine File Type"
    DA->>DA: "BasicInfoGa() - Gather Basic Info"
    
    DA->>DA: "Check if OLE File"
    DA->>DA: "Check if Encrypted"
    DA->>DA: "Structure() - Analyze Structure"
    
    DA->>YR: "DocumentYara() - Apply YARA Rules"
    YR-->>DA: "YARA Match Results"
    
    DA->>DA: "Check for Macros"
    
    alt Contains Macros
        DA->>DA: "MacroHunter() - Analyze Macros"
        DA->>DA: "MacroParser() - Parse Macro Results"
        
        alt User Wants to Extract Macros
            DA->>FS: "Extract Macros to Files"
            FS-->>DA: "Extraction Complete"
        end
    end
    
    alt Is OLE File
        DA->>DA: "ole_stream_analysis() - Analyze OLE Streams"
    end
    
    DA-->>QS: "Analysis Results"
    QS-->>User: "Display Results"
```

Sources: [Modules/document_analyzer.py:1059-1078](), [Modules/document_analyzer.py:369-413]()

## Conclusion

The Document Analysis module provides comprehensive analysis of various document formats that are commonly used as attack vectors. By combining multiple analysis techniques, including structure analysis, pattern matching, YARA rules, and format-specific analysis, the module can effectively identify potentially malicious content in document files and help analysts understand the threats they pose.

---

# Page: Linux Executable Analysis

# Linux Executable Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/go_binary_parser.py](Modules/go_binary_parser.py)
- [Modules/linux_static_analyzer.py](Modules/linux_static_analyzer.py)
- [Systems/Multiple/golang_categories.json](Systems/Multiple/golang_categories.json)

</details>



## Purpose and Scope

This page documents the Linux Executable Analysis component of Qu1cksc0pe, which provides static analysis capabilities for ELF (Executable and Linkable Format) binaries. The analyzer extracts and categorizes information about Linux executables, including their structure, security features, libraries, and potential malicious indicators.

For information about Windows executable analysis, see [Windows Executable Analysis](#3.1). For macOS analysis, see [macOS Analysis](#3.5).

Sources: [Modules/linux_static_analyzer.py:55-328]()

## Analysis Architecture

The Linux executable analysis is implemented primarily through the `LinuxAnalyzer` class, which uses the LIEF (Library to Instrument Executable Formats) library for parsing ELF files. The analyzer also includes special handling for Golang binaries.

```mermaid
flowchart TD
    subgraph "Linux Executable Analysis Flow"
        A["run()"] --> B["Extract Strings"]
        B --> C["Load Configuration"]
        C --> D["Initialize LinuxAnalyzer"]
        D --> E["General Information Analysis"]
        E --> F["Main Analysis Process"]
        F --> G["Check for Golang Binary"]
        G -->|"If Golang"| H["Golang-specific Analysis"]
        F --> I["Output Statistics"]
        I --> J["Save Report (optional)"]
    end
```

Sources: [Modules/linux_static_analyzer.py:330-358]()

## Main Components

The Linux analysis module consists of several interconnected components that work together to analyze ELF binaries:

```mermaid
classDiagram
    class "run()" {
        +Execute analysis pipeline
    }
    class "LinuxAnalyzer" {
        +base_path
        +target_file
        +rule_path
        +strings_output
        +report
        +symbol_names
        +binary
        +is_go_binary
        +categorized_func_count
        +parse_section_content()
        +check_bin_security()
        +calc_hashes()
        +save_report()
        +yara_scan()
        +emit_general_information()
        +parse_sections()
        +handle_debug_sections()
        +parse_segments()
        +list_libraries()
        +analyze()
    }
    class "GolangParser" {
        +target_file_name
        +golang_sections
        +all_patterns
        +section_buffer
        +pattern_categories
        +categorize_patterns()
        +record_analysis_summary()
        +golang_analysis_main()
    }
    class "CATEGORIES" {
        +Networking[]
        +File[]
        +Process[]
        +"Memory Management"[]
        +"Information Gathering"[]
        +"System/Persistence"[]
        +Cryptography[]
        +Evasion[]
        +"Other/Unknown"[]
    }
    
    "run()" --> "LinuxAnalyzer" : creates
    "LinuxAnalyzer" --> "GolangParser" : uses if Golang binary
    "LinuxAnalyzer" --> "CATEGORIES" : populates
    "GolangParser" --> "CATEGORIES" : populates
```

Sources: [Modules/linux_static_analyzer.py:55-328](), [Modules/go_binary_parser.py:36-66]()

## Analysis Capabilities

### 1. General Information Analysis

The analyzer extracts basic information about the ELF binary including:

- Machine type
- Entry point address
- Interpreter path
- Number of sections and segments
- File hashes (MD5, SHA1, SHA256)
- Security features (NX, PIE)

```mermaid
flowchart LR
    subgraph "General Information Analysis"
        A["emit_general_information()"] --> B["Extract Machine Type"]
        A --> C["Get Entry Point"]
        A --> D["Extract Interpreter"]
        A --> E["Count Sections/Segments"]
        A --> F["calc_hashes()"]
        A --> G["check_bin_security()"]
    end
```

Sources: [Modules/linux_static_analyzer.py:139-154]()

### 2. Section Analysis

Sections in ELF files contain different types of data (code, read-only data, etc.). The analyzer extracts and displays information about each section including:

- Section name
- Size
- Offset
- Virtual address
- Entropy

The analyzer also detects if the binary is a Golang binary by checking for Go-specific sections.

Sources: [Modules/linux_static_analyzer.py:156-181]()

### 3. Debug Section Analysis

The analyzer can identify and optionally analyze debug sections in the binary, which may contain useful information for understanding the binary's purpose and functionality.

Sources: [Modules/linux_static_analyzer.py:183-197]()

### 4. Segment Analysis

Segments are used by the loader to map portions of the file into memory. The analyzer extracts information about segments and their contained sections.

Sources: [Modules/linux_static_analyzer.py:199-212]()

### 5. Library Analysis

The analyzer lists the shared libraries that the ELF binary depends on.

Sources: [Modules/linux_static_analyzer.py:214-222]()

### 6. Function Categorization

The analyzer categorizes functions into predefined categories to help identify the binary's capabilities:

| Category | Purpose |
|----------|---------|
| Networking | Network-related functions |
| File | File manipulation functions |
| Process | Process creation and management |
| Memory Management | Memory allocation and manipulation |
| Information Gathering | System information collection |
| System/Persistence | System persistence mechanisms |
| Cryptography | Encryption/decryption functions |
| Evasion | Anti-analysis techniques |
| Other/Unknown | Uncategorized functions |

Sources: [Modules/linux_static_analyzer.py:44-53](), [Modules/linux_static_analyzer.py:224-268]()

### 7. YARA Scanning

The analyzer can scan the binary with YARA rules to detect known patterns associated with malicious behavior.

Sources: [Modules/linux_static_analyzer.py:114-137]()

### 8. Golang Binary Analysis

For Golang binaries, the analyzer performs special analysis using the `GolangParser` class, which identifies and categorizes Golang-specific patterns.

```mermaid
flowchart TD
    subgraph "Golang Binary Analysis"
        A["Detect Golang Binary"] -->|"If Golang"| B["Initialize GolangParser"]
        B --> C["golang_analysis_main()"]
        C --> D["categorize_patterns()"]
        D --> E["record_analysis_summary()"]
        E --> F["Merge Results with LinuxAnalyzer"]
    end
```

Sources: [Modules/linux_static_analyzer.py:256-268](), [Modules/go_binary_parser.py:36-66]()

## Data Flow and Integration

The Linux Executable Analysis component integrates with the broader Qu1cksc0pe system through a standardized reporting mechanism. The analysis results can be saved as a JSON report for further processing or integration with other tools.

```mermaid
flowchart LR
    subgraph "Data Flow in Linux Analysis"
        A["Input ELF File"] --> B["LinuxAnalyzer"]
        B --> C["Static Analysis"]
        C --> D["analysis.report{}"]
        D --> E["JSON Output"]
        
        subgraph "Report Contents"
            D --> F["File Metadata"]
            D --> G["Security Features"]
            D --> H["Sections & Segments"]
            D --> I["Libraries"]
            D --> J["Categorized Functions"]
            D --> K["YARA Matches"]
        end
    end
```

Sources: [Modules/linux_static_analyzer.py:109-112](), [Modules/linux_static_analyzer.py:305-327]()

## Categorization Details

The analysis engine uses predefined patterns to categorize functions and strings found in the binary. For Golang binaries, additional patterns are used to identify specific Golang functionality.

### Linux Function Categories

The analyzer uses a predefined set of function patterns organized by category in the `linux_func_categories.json` file. These patterns help identify the binary's capabilities and potential malicious behavior.

### Golang Categories

For Golang binaries, specific patterns are defined in `golang_categories.json` to identify Golang-specific functionality:

| Category | Examples |
|----------|----------|
| Networking | net/http, net.Dial, http.Get |
| Cryptography | crypto/aes, hex.Decode, sha256.New |
| Process | os/exec, exec.Command, syscall.StartProcess |
| File | os.File, ioutil.WriteFile, os.Open |
| Memory Management | syscall.Mprotect, unsafe.Pointer |
| Information Gathering | port-scanner, GetOpenedPort |
| System/Persistence | addPersistentCommand, CreateUser |
| Evasion | SandboxProc, pkillAv, syscall.Mprotect |
| Dll/Resource Handling | syscall.MustLoadDLL, windows.NewLazyDLL |

Sources: [Systems/Multiple/golang_categories.json:1-175]()

## Analysis Process Details

The complete analysis process for a Linux executable follows these steps:

1. Extract strings from the binary using the `strings` command
2. Load configuration and function categories
3. Initialize the `LinuxAnalyzer` with the target file and configuration
4. Extract and display general information about the binary
5. Perform YARA scanning to detect known patterns
6. Analyze sections and segments
7. List libraries used by the binary
8. Handle debug sections if present
9. Identify if the binary is a Golang binary
10. If Golang, perform Golang-specific analysis
11. Output statistics about categorized functions
12. Optionally save a JSON report

Sources: [Modules/linux_static_analyzer.py:330-358]()

## Security Features Analysis

The analyzer checks for important security features in the ELF binary:

- **NX (No-Execute)**: Marks memory regions as non-executable, preventing code execution from data sections
- **PIE (Position Independent Executable)**: Enables Address Space Layout Randomization (ASLR) for the executable

These security features are important indicators of how well the binary is protected against common exploitation techniques.

Sources: [Modules/linux_static_analyzer.py:73-81]()

## Integration with Qu1cksc0pe

The Linux Executable Analysis component is integrated with the main Qu1cksc0pe system through the `run` function, which is called when a Linux executable is detected. The component follows the same pattern as other file type analyzers in Qu1cksc0pe, using a consistent reporting format and interface.

```mermaid
flowchart TD
    subgraph "Qu1cksc0pe Integration"
        A["qu1cksc0pe.py"] --> B["File Type Detection"]
        B -->|"ELF File"| C["linux_static_analyzer.py"]
        C --> D["run()"]
        D --> E["LinuxAnalyzer"]
        E --> F["Analysis Results"]
        F --> G["JSON Report"]
        F --> H["Console Output"]
    end
```

Sources: [Modules/linux_static_analyzer.py:330-358]()

---

# Page: macOS Analysis

# macOS Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/apple_analyzer.py](Modules/apple_analyzer.py)

</details>



## Purpose and Scope

This document describes Qu1cksc0pe's capabilities for analyzing macOS-specific files, particularly Mach-O binaries and IPA files. It covers the static analysis features provided by the Apple Analyzer module, which extracts and presents information from macOS executables to aid in malware analysis and reverse engineering.

For Android-related analysis, see [Android APK Analysis](#3.2). For Windows executable analysis, see [Windows Executable Analysis](#3.1).

## Supported File Types

The macOS Analysis module supports the following file types:

| File Type | Description | Status |
|-----------|-------------|--------|
| Mach-O    | macOS executable format used for applications, libraries, and kernel extensions | Fully supported |
| IPA       | iOS application archive file | Future release (partially implemented) |

Sources: [Modules/apple_analyzer.py:55-84]()

## Analysis Architecture

The macOS analysis capability is implemented through the `AppleAnalyzer` class, which leverages the `wh1tem0cha` library for deep Mach-O binary inspection.

```mermaid
flowchart TD
    InputFile["Input File"] --> FileTypeCheck{"File Type\nDetection"}
    FileTypeCheck -->|"Mach-O Binary"| MachoAnalysis["Mach-O Analysis"]
    FileTypeCheck -->|"IPA File"| IPAAnalysis["IPA Analysis\n(Future Release)"]
    FileTypeCheck -->|"Unknown"| ErrorMsg["Error Message"]
    
    MachoAnalysis --> BinaryInfo["Binary Information\nExtraction"]
    MachoAnalysis --> SegmentAnalysis["Segment Analysis"]
    MachoAnalysis --> SectionAnalysis["Section Analysis"]
    MachoAnalysis --> LibraryAnalysis["Library Analysis"]
    MachoAnalysis --> PatternScanning["Pattern Scanning"]
    
    PatternScanning --> CategoryMatching["Categorize\nFunctionality"]
    CategoryMatching --> Statistics["Generate\nStatistics"]
```

Sources: [Modules/apple_analyzer.py:50-87](), [Modules/apple_analyzer.py:132-184]()

## Integration with Qu1cksc0pe

The Apple Analyzer integrates with the main Qu1cksc0pe system as follows:

```mermaid
flowchart LR
    User["User"] --> Main["qu1cksc0pe.py"]
    Main --> FileDetection["File Type\nDetection"]
    FileDetection -->|"Mach-O/IPA File"| AppleAnalyzer["apple_analyzer.py"]
    
    AppleAnalyzer --> Wh1teM0cha["wh1tem0cha\nLibrary"]
    AppleAnalyzer --> PatternDB["OSX Pattern\nDatabase"]
    
    AppleAnalyzer --> AnalysisResults["Analysis\nResults"]
    AnalysisResults --> CategoryTables["Category\nTables"]
    AnalysisResults --> Statistics["Statistics"]
```

Sources: [Modules/apple_analyzer.py:1-19]()

## Mach-O Binary Analysis Features

The `AppleAnalyzer` class provides several analysis capabilities for Mach-O binaries:

### Binary Information

Extracts and displays basic information about the Mach-O binary:
- File type
- Architecture
- Endianness
- Other binary metadata

Sources: [Modules/apple_analyzer.py:132-137]()

### Segment Analysis

Parses and displays information about the Mach-O segments:
- Segment name
- Offset
- Command and command size
- Virtual memory address and size
- File size

Segments in Mach-O files define regions of memory and their associated data when a binary is loaded.

Sources: [Modules/apple_analyzer.py:139-154]()

### Section Analysis

Analyzes and displays information about the Mach-O sections:
- Section name
- Parent segment
- Offset
- Size

The analyzer highlights potentially suspicious sections like `__gosymtab`, `__gopclntab`, and `__go_buildinfo`, which could indicate Go-compiled malware.

Sources: [Modules/apple_analyzer.py:156-175]()

### Library Analysis

Lists and analyzes dynamic libraries used by the binary:
- Lists all dynamic library dependencies
- Highlights potentially suspicious libraries like those in `/Security`, `/libresolv`, or `/libSystem` that might be used for malicious purposes

Sources: [Modules/apple_analyzer.py:88-98](), [Modules/apple_analyzer.py:177-179]()

### Pattern Scanning

Performs pattern scanning to identify potential functionality groups:

| Category | Description |
|----------|-------------|
| Networking/Web | Functions related to network communication and web access |
| Cryptography/SSL Handling | Cryptographic functions and SSL/TLS related operations |
| Information Gathering | System information gathering capabilities |
| Memory Management | Memory operations |
| Process/Execution | Process manipulation and execution capabilities |

Sources: [Modules/apple_analyzer.py:100-130](), [Modules/apple_analyzer.py:41-48]()

## Pattern Matching Mechanism

The pattern matching system works as follows:

1. Loads predefined patterns from the JSON file located at `Systems/OSX/osx_sym_categories.json`
2. Searches for these patterns in the binary using regular expressions
3. Categorizes findings by functionality groups
4. Displays the results in tables organized by category
5. Generates statistics about the findings

```mermaid
flowchart TD
    PatternDB["osx_sym_categories.json"] --> LoadPatterns["Load Pattern\nDefinitions"]
    BinaryBuffer["Binary Content"] --> PatternMatching["Pattern\nMatching"]
    LoadPatterns --> PatternMatching
    PatternMatching --> Categorization["Categorize\nFindings"]
    Categorization --> DisplayResults["Display Result\nTables"]
    Categorization --> GenStatistics["Generate\nStatistics"]
```

Sources: [Modules/apple_analyzer.py:100-130]()

## Technical Implementation

The `AppleAnalyzer` class uses the following key methods:

| Method | Purpose |
|--------|---------|
| `__init__` | Initializes the analyzer with the target file |
| `_check_ipa_file` | Detects if the file is an IPA package |
| `_check_macho_binary` | Verifies if the file is a Mach-O binary |
| `check_target_type` | Determines the type of file and routes to appropriate analyzer |
| `parse_libraries` | Extracts and analyzes dynamic libraries |
| `_perform_pattern_analysis` | Conducts pattern matching against known patterns |
| `_categ_parser` | Organizes and displays pattern findings by category |
| `_print_statistics` | Generates statistical summary of findings |
| `analyze_macho_binary` | Main method coordinating the analysis workflow |

The system heavily relies on the `wh1tem0cha` module for low-level Mach-O binary parsing, which is initialized and used throughout the analysis process.

Sources: [Modules/apple_analyzer.py:50-184]()

## IPA File Analysis

IPA file analysis is identified as a future feature in the codebase. The system currently has the capability to detect IPA files but does not fully implement the analysis functionality.

The `_check_ipa_file` method identifies an IPA file based on common patterns like:
- `Payload/` directories
- `META-INF/` entries
- `.plist` files

Sources: [Modules/apple_analyzer.py:55-66](), [Modules/apple_analyzer.py:82-84]()

## Usage Example

To analyze a macOS executable, use:

```bash
python3 qu1cksc0pe.py -f /path/to/macho_binary
```

The system will automatically detect the file type and invoke the Apple Analyzer if it's a Mach-O binary or IPA file.

## Limitations

The macOS analysis module has the following limitations:

1. Full IPA file analysis is not yet implemented
2. Code signing verification is not explicitly handled
3. The analyzer relies on pattern matching for functionality detection, which may have false positives/negatives

## Future Enhancements

Based on the code comments and implementation, planned enhancements include:

1. Complete IPA file analysis support
2. More detailed analysis of encryption and code protection mechanisms
3. Enhanced malware family detection for macOS threats

---

# Page: PowerShell Analysis

# PowerShell Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/powershell_analyzer.py](Modules/powershell_analyzer.py)
- [Systems/Multiple/ja3_fingerprints.lst](Systems/Multiple/ja3_fingerprints.lst)
- [Systems/Windows/powershell_code_patterns.json](Systems/Windows/powershell_code_patterns.json)

</details>



## Purpose and Scope

The PowerShell Analysis module in Qu1cksc0pe provides capabilities for statically analyzing PowerShell scripts to identify potentially malicious indicators, obfuscation techniques, and embedded payloads. This module is designed to detect common PowerShell-based attack techniques including code obfuscation, execution policy bypasses, system manipulation commands, and both XOR-encoded and non-encoded malicious payloads.

For analysis of other scripting languages or file types, see other analyzers such as [Windows Executable Analysis](#3.1), [Document Analysis](#3.3), or [Other File Types](#3.7).

Sources: [Modules/powershell_analyzer.py:45-46]()

## Key Features and Capabilities

The PowerShell analyzer provides the following key capabilities:

- Detection of obfuscation and encoding techniques (Base64, XOR, hex encoding)
- Identification of execution policy bypass attempts
- Recognition of filesystem manipulation commands
- Identification of suspicious networking activities
- Extraction and decoding of embedded payloads
- Detection of potential command execution patterns
- Path extraction for identifying targeted system locations

Sources: [Modules/powershell_analyzer.py:45-293](), [Systems/Windows/powershell_code_patterns.json:1-63]()

## Architecture and Components

### PowerShell Analysis Workflow

```mermaid
flowchart TD
    Input["PowerShell Script Input"] --> Analyzer["PowerShellAnalyzer Class"]
    
    Analyzer --> StringExtraction["String Extraction
    (Normal and 16-bit)"]
    
    StringExtraction --> Analysis["Analysis Operations"]
    
    subgraph Analysis
        PatternScan["scan_code_patterns()
        Pattern-based Detection"]
        
        PathExtraction["extract_path_values()
        Identify System Paths"]
        
        ExecutionCheck["check_executions()
        Detect Command Execution"]
        
        XORPayloads["find_payloads_xored()
        XOR Payload Detection"]
        
        NonXORPayloads["check_for_non_xored_payloads_presence()
        Non-XOR Payload Detection"]
        
        Base64Check["check_only_legit_base64()
        Plain Base64 Detection"]
    end
    
    Analysis --> Results["Analysis Results"]
    Results --> DecodedPayloads["Extracted and Decoded Payloads"]
    Results --> DetectionTables["Pattern Detection Tables"]
```

Sources: [Modules/powershell_analyzer.py:45-54](), [Modules/powershell_analyzer.py:285-293]()

### PowerShell Analyzer Class Structure

```mermaid
classDiagram
    class PowerShellAnalyzer {
        +target_file
        +all_strings
        +pattern_b64
        +pattern_ascii
        +pattern_hex
        +scan_code_patterns()
        +check_executions()
        +extract_path_values()
        +find_payloads_xored()
        +check_for_xor_key()
        +xor_decrypt_and_save()
        +detect_and_carve_base64_payloads_xored()
        +detect_and_carve_ascii_number_payloads_xored()
        +detect_and_carve_hex_values_payloads_xored()
        +check_for_non_xored_payloads_presence()
        +detect_and_carve_b64_non_xored()
        +check_only_legit_base64()
        +detect_and_carve_pe_executable_non_xored()
        +buffer_sanitizer()
        +save_data_into_file()
    }
```

Sources: [Modules/powershell_analyzer.py:45-283]()

## Detection Categories and Patterns

The PowerShell analyzer uses pattern-based detection to identify potentially malicious code. These patterns are categorized into four main groups defined in the `powershell_code_patterns.json` file:

| Category | Purpose | Example Patterns |
|----------|---------|-----------------|
| Obfuscation/Encoding | Detect encoding and obfuscation techniques | `FromBase64String`, `System.Convert`, `-bxor`, `fromHEXString` |
| Evasion/Bypass | Identify execution policy bypass attempts | `Microsoft.Win32.UnsafeNativeMethods`, `-EP BYPASS`, `-ExecutionPolicy` |
| FileSystem | Detect filesystem manipulation | `Remove-Item`, `New-Item`, `WriteAllText`, `IO.File` |
| Networking | Identify network communication | `TcpClient`, `WebRequest`, `DownloadFile`, `Invoke-WebRequest` |

When patterns are detected, they are organized into tables by category and displayed to the user, along with a count of occurrences.

Sources: [Systems/Windows/powershell_code_patterns.json:1-63](), [Modules/powershell_analyzer.py:64-76]()

## Pattern Scanning Implementation

The pattern scanning process works by:
1. Loading predefined patterns from the JSON configuration file
2. Extracting strings from the target PowerShell script (both normal and 16-bit strings)
3. Applying regular expression matching against these strings
4. Organizing matches into categories and reporting them

```mermaid
flowchart LR
    Input["PowerShell Script"] --> StringExtract["String Extraction"]
    Patterns["powershell_code_patterns.json"] --> PatternLoad["Load Pattern Definitions"]
    
    StringExtract --> RegexMatch["Regular Expression Matching"]
    PatternLoad --> RegexMatch
    
    RegexMatch --> ResultsOrganize["Organize Results by Category"]
    ResultsOrganize --> Display["Display Pattern Tables"]
```

Sources: [Modules/powershell_analyzer.py:64-76](), [Systems/Windows/powershell_code_patterns.json:1-63]()

## Payload Detection and Extraction

### XOR-encoded Payload Detection

The analyzer searches for XOR-encoded payloads, which are common in obfuscated malicious scripts. The process involves:

1. Identifying potential XOR keys using regular expression pattern matching
2. Checking for Base64-encoded content that might be XOR encrypted
3. Looking for ASCII number arrays that represent bytes of a payload
4. Searching for hexadecimal encoded data
5. Decrypting the payload using the identified XOR key
6. Saving the decoded payload to a file for further analysis

Sources: [Modules/powershell_analyzer.py:116-200]()

### Non-XOR Encoded Payload Detection

For payloads that are not XOR-encoded, the analyzer:

1. Checks for Base64-encoded content
2. Searches for compressed data (using deflate or gzip)
3. Decompresses the data if necessary
4. Looks for embedded PE executables (identified by the "4D5A90" MZ header)
5. Extracts and saves the decoded/decompressed payload

Sources: [Modules/powershell_analyzer.py:202-283]()

## Execution Command and Path Detection

### Execution Command Detection

The analyzer searches for patterns that indicate command execution, including:

- regsvr32 commands for DLL registration
- PowerShell execution bypass commands
- Process starting commands
- Command prompt invocations

When detected, these patterns are presented in a table for further investigation.

Sources: [Modules/powershell_analyzer.py:78-100]()

### Path Value Extraction

The tool extracts filesystem paths from the PowerShell script, which can help identify:

- Target locations for file operations
- Installation paths
- System directories being accessed
- Persistence locations

These paths are extracted using regular expression pattern matching and displayed to the user.

Sources: [Modules/powershell_analyzer.py:102-113]()

## PowerShell Analysis Data Flow

```mermaid
flowchart TD
    Input["PowerShell Script"] --> StringExtraction["Extract All Strings"]
    
    StringExtraction --> PatternAnalysis["Pattern Analysis"]
    StringExtraction --> PayloadAnalysis["Payload Analysis"]
    StringExtraction --> CommandAnalysis["Command Analysis"]
    StringExtraction --> PathAnalysis["Path Analysis"]
    
    PatternAnalysis --> PatternData["powershell_code_patterns.json"]
    
    PayloadAnalysis --> XORCheck{"XOR Key Present?"}
    XORCheck -->|Yes| XORDecode["Decode with XOR"]
    XORCheck -->|No| DirectDecode["Direct Decode"]
    
    XORDecode --> Base64XOR["Base64 XOR Payloads"]
    XORDecode --> AsciiXOR["ASCII Numbers XOR Payloads"]
    XORDecode --> HexXOR["Hex Values XOR Payloads"]
    
    DirectDecode --> Base64Direct["Base64 Payloads"]
    DirectDecode --> CompressCheck{"Compressed?"}
    DirectDecode --> PEExecutable["PE Executable Patterns"]
    
    CompressCheck -->|Deflate| DeflateDecompress["Deflate Decompression"]
    CompressCheck -->|GZip| GZipDecompress["GZip Decompression"]
    CompressCheck -->|No| DirectExtract["Direct Extraction"]
    
    DeflateDecompress --> SavePayload["Save Decoded Payload"]
    GZipDecompress --> SavePayload
    DirectExtract --> SavePayload
    Base64XOR --> SavePayload
    AsciiXOR --> SavePayload
    HexXOR --> SavePayload
    PEExecutable --> SavePayload
    Base64Direct --> SavePayload
```

Sources: [Modules/powershell_analyzer.py:115-283]()

## Usage and Integration with Qu1cksc0pe

The PowerShell analyzer is integrated into the Qu1cksc0pe framework and is automatically invoked when a PowerShell script is detected. The analyzer:

1. Loads the target PowerShell script
2. Performs string extraction
3. Executes all analysis methods in sequence:
   - Pattern scanning
   - Path extraction
   - Execution command detection
   - XOR payload detection
   - Non-XOR payload detection
   - Plain Base64 content detection

The results are displayed to the user in formatted tables, and any extracted payloads are saved to disk for further analysis.

Sources: [Modules/powershell_analyzer.py:285-293]()

---

# Page: Other File Types

# Other File Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/andro_familydetect.py](Modules/andro_familydetect.py)
- [Modules/archiveAnalyzer.py](Modules/archiveAnalyzer.py)
- [Modules/console.py](Modules/console.py)
- [Modules/email_analyzer.py](Modules/email_analyzer.py)
- [Modules/pcap_analyzer.py](Modules/pcap_analyzer.py)
- [setup.ps1](setup.ps1)
- [setup.sh](setup.sh)

</details>



## Purpose and Scope

This document details Qu1cksc0pe's capabilities for analyzing specialized file types beyond standard executables. Specifically, it covers analysis of network capture (PCAP) files, email files, and archive files. These analysis modules complement the primary file type analyzers covered in other sections ([Windows Executable Analysis](#3.1), [Linux Executable Analysis](#3.4), etc.) and provide specialized detection capabilities for forensic analysis.

Sources: [Modules/pcap_analyzer.py:1-230](), [Modules/email_analyzer.py:1-159](), [Modules/archiveAnalyzer.py:1-230]()

## PCAP Analysis

The PCAP analysis module provides comprehensive examination of network traffic captures to identify potential indicators of compromise or malicious activity.

### Features and Capabilities

| Feature | Description |
|---------|-------------|
| URL Extraction | Identifies URLs in packet contents and filters against whitelist domains |
| IP Address Extraction | Extracts source and destination IP addresses from packets |
| DNS Query Analysis | Extracts DNS query information to identify potential C2 communication |
| Pattern Matching | Identifies interesting patterns like file paths, executables, etc. |
| Executable Detection | Identifies potential executable content embedded in packets |
| JA3 Fingerprinting | Analyzes TLS client fingerprints to identify malicious connections |

### Architecture and Process Flow

```mermaid
flowchart TD
    subgraph "PcapAnalyzer Class"
        Init["__init__(pcap_file)"] --> LoadContent["Load PCAP content"]
        LoadContent --> PacketArray["Create packet content array"]
        
        Search1["search_urls()"] --> Regex1["Apply URL regex patterns"]
        Regex1 --> Filter["Filter against whitelist domains"]
        
        Search2["search_ip_addresses()"] --> ParsePacket1["Parse Ethernet/IP packets"]
        ParsePacket1 --> ExtractIP["Extract source/destination IPs"]
        
        Search3["search_dns_queries()"] --> ParsePacket2["Parse DNS packets"]
        ParsePacket2 --> ExtractDNS["Extract query domains"]
        
        Search4["find_interesting_stuff()"] --> Regex2["Apply patterns for exe/script files"]
        
        Search5["detect_executables()"] --> Regex3["Search for executable signatures"]
        Regex3 -->|Executable found| SigChecker["Call sigChecker.py"]
        
        Search6["lookup_ja3_digest()"] --> ExtractJA3["Extract JA3 fingerprints"]
        ExtractJA3 --> LookupJA3["Compare against known malicious fingerprints"]
    end
    
    PCAP["PCAP File"] --> Init
    Output["Analysis Results"]
    
    Search1 --> Output
    Search2 --> Output
    Search3 --> Output
    Search4 --> Output
    Search5 --> Output
    Search6 --> Output
```

Sources: [Modules/pcap_analyzer.py:48-221]()

### JA3 Fingerprinting

The PCAP analyzer includes JA3 fingerprinting capability to identify potentially malicious TLS connections. JA3 is a method for creating SSL/TLS client fingerprints that can be used to detect malware or other types of malicious network activity, regardless of the destination IP address or hostname.

```mermaid
sequenceDiagram
    participant User
    participant PcapAnalyzer
    participant JA3Command as "ja3 command"
    participant Database as "ja3_fingerprints.lst"
    
    User->>PcapAnalyzer: Analyze PCAP file
    PcapAnalyzer->>JA3Command: Generate JA3 digests
    JA3Command-->>PcapAnalyzer: Return JSON with digests
    PcapAnalyzer->>Database: Look up digest values
    Database-->>PcapAnalyzer: Return matched malware families
    PcapAnalyzer-->>User: Display malicious JA3 results
```

Sources: [Modules/pcap_analyzer.py:181-220]()

## Email Analysis

The Email Analyzer module provides capabilities to analyze email files (.eml), extract and analyze attachments, and check sender domains against blacklists.

### Features and Capabilities

| Feature | Description |
|---------|-------------|
| Sender Analysis | Extracts sender information and checks against domain blacklists |
| Attachment Extraction | Identifies and extracts email attachments for further analysis |
| Attachment Analysis | Automatically analyzes attachments based on file type |
| Domain Blacklist Check | Checks sender domains against multiple blacklist providers |

### Architecture and Process Flow

```mermaid
flowchart TD
    EML["Email (.eml) File"] --> EmailAnalyzer["EmailAnalyzer Class"]
    
    subgraph "EmailAnalyzer Workflow"
        Init["__init__(target_file)"] --> Load["Load email content"]
        Load --> Extract1["Extract sender information"]
        Extract1 --> BlacklistCheck["check_blacklist_domain()"]
        
        Load --> Extract2["extract_and_analyze_attachment_file_type()"]
        Extract2 --> CheckAttach{"Has attachments?"}
        CheckAttach -->|Yes| SaveAttach["Save attachments"]
        SaveAttach --> TypeCheck["attachment_type_check()"]
        
        TypeCheck --> CheckType{"Determine file type"}
        CheckType -->|Document| DocumentAnal["Document Analyzer"]
        CheckType -->|Windows Executable| WinAnal["Windows Analyzer"]
        CheckType -->|Linux Executable| LinuxAnal["Linux Analyzer"]
        CheckType -->|Archive| ArchiveAnal["Archive Analyzer"]
        CheckType -->|Other| SigCheck["Signature Analyzer"]
        
        CheckAttach -->|No| NoAttach["Report no attachments"]
    end
    
    BlacklistCheck --> Results["Analysis Results"]
    DocumentAnal --> Results
    WinAnal --> Results
    LinuxAnal --> Results
    ArchiveAnal --> Results
    SigCheck --> Results
    NoAttach --> Results
```

Sources: [Modules/email_analyzer.py:42-152]()

### Domain Blacklist Check

The email analyzer performs domain blacklist checking using multiple providers:

```mermaid
flowchart LR
    Domain["Sender Domain"] --> DNSBLChecker["DNSBLDomainChecker"]
    
    subgraph "Blacklist Providers"
        BaseProviders["BASE_DOMAIN_PROVIDERS"]
        CustomProviders["Custom Blacklists from blacklist_domains.txt"]
    end
    
    BaseProviders --> DNSBLChecker
    CustomProviders --> DNSBLChecker
    
    DNSBLChecker --> Check["Check domain"]
    Check --> Result{"Is blacklisted?"}
    Result -->|Yes| BlacklistTable["Display blacklist details"]
    Result -->|No| NoRecord["Report no record found"]
```

Sources: [Modules/email_analyzer.py:112-133]()

## Archive Analysis

The Archive Analyzer provides capabilities to analyze contents of archive files and detect potentially malicious content embedded within them.

### Supported Archive Formats

| Format | Library | Description |
|--------|---------|-------------|
| ZIP | `zipfile` | Standard ZIP archives |
| RAR | `rarfile` | RAR compressed archives |
| ACE | `acefile` | ACE compressed archives |

### Architecture and Process Flow

```mermaid
flowchart TD
    ArchiveFile["Archive File"] --> ArchiveAnalyzer["ArchiveAnalyzer Class"]
    
    ArchiveAnalyzer --> CheckType["check_archive_type()"]
    CheckType --> TypeDecision{"Archive Type?"}
    
    TypeDecision -->|ZIP| ZipAnalysis["zip_file_analysis()"]
    TypeDecision -->|RAR| RarAnalysis["rar_file_analysis()"]
    TypeDecision -->|ACE| AceAnalysis["ace_file_analysis()"]
    TypeDecision -->|Unsupported| Error["Exit with error"]
    
    ZipAnalysis --> CommonAnalysis["perform_basic_scans()"]
    RarAnalysis --> CommonAnalysis
    AceAnalysis --> CommonAnalysis
    
    subgraph "Basic Scans"
        EnumerateFiles["Enumerate archive contents"]
        ExtractFiles["Extract files"]
        URLExtraction["extract_urls()"]
        YARAScan["perform_yara_scan()"]
    end
    
    CommonAnalysis --> EnumerateFiles
    EnumerateFiles --> ExtractFiles
    ExtractFiles --> URLExtraction
    ExtractFiles --> YARAScan
    
    URLExtraction --> Results["Analysis Results"]
    YARAScan --> Results
```

Sources: [Modules/archiveAnalyzer.py:55-216]()

## Integration with the Qu1cksc0pe Framework

These specialized file analyzers are integrated with the main Qu1cksc0pe framework and can be accessed both through command-line arguments and the interactive console.

### Interactive Console Integration

The interactive console provides direct access to these analyzers:

```mermaid
flowchart LR
    Console["console.py"] --> Commands{"User Command"}
    
    Commands -->|"document"| DocAnalyzer["document_analyzer.py"]
    Commands -->|"domain"| DomainCatcher["domainCatcher.py"]
    
    subgraph "File Type Detection"
        FileType["File Type Check"]
        FileType -->|"Email files"| EmailAnalyzer["email_analyzer.py"]
        FileType -->|"Archive files"| ArchiveAnalyzer["archiveAnalyzer.py"]
        FileType -->|"PCAP files"| PcapAnalyzer["pcap_analyzer.py"]
    end
    
    TargetFile["Target File"] --> FileType
```

Sources: [Modules/console.py:98-120](), [Modules/console.py:247-255]()

## Additional Components

In addition to the primary analyzers, Qu1cksc0pe also includes components for processing and analyzing special file types:

### Android Family Detection

The Android Family Detection module (`andro_familydetect.py`) helps identify specific Android malware families in APK files. While primarily part of the Android APK analysis, it is mentioned here as it contributes to the broader file type analysis capabilities of Qu1cksc0pe.

Sources: [Modules/andro_familydetect.py:1-211]()

## Platform Compatibility

These file analyzers are designed to work across different platforms, with appropriate adjustments made for Windows, Linux, and macOS:

| Platform | Compatibility Adjustments |
|----------|---------------------------|
| Linux | Native support for necessary tools |
| Windows | Requires installation of utilities like `strings`, `file` |
| macOS | Parameter adjustments for system commands |

Sources: [setup.sh:1-103](), [setup.ps1:1-132]()

## Cross-Component Integration

The specialized file analyzers frequently call other Qu1cksc0pe components based on the content they discover:

1. PCAP analyzer can call the Signature Analyzer when finding executable content
2. Email analyzer can call various analyzers based on attachment types
3. Archive analyzer can call YARA scanning functionality based on extracted content

This integration allows for comprehensive analysis of complex file types that may contain multiple embedded components.

Sources: [Modules/pcap_analyzer.py:174-177](), [Modules/email_analyzer.py:82-110](), [Modules/archiveAnalyzer.py:140-158]()

---

# Page: Dynamic Analysis

# Dynamic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/android_dynamic_analyzer.py](Modules/android_dynamic_analyzer.py)
- [Modules/apkAnalyzer.py](Modules/apkAnalyzer.py)
- [Modules/emulator.py](Modules/emulator.py)
- [Modules/utils.py](Modules/utils.py)
- [Modules/windows_dynamic_analyzer.py](Modules/windows_dynamic_analyzer.py)
- [Modules/windows_process_reader.py](Modules/windows_process_reader.py)
- [README.md](README.md)
- [Systems/Multiple/whitelist_domains.txt](Systems/Multiple/whitelist_domains.txt)
- [qu1cksc0pe.py](qu1cksc0pe.py)

</details>



The Dynamic Analysis component of Qu1cksc0pe provides runtime monitoring and behavioral analysis capabilities for Windows executables and Android applications. Unlike static analysis (covered in [Static Analysis Capabilities](#3)), dynamic analysis observes the actual execution of malware samples in a controlled environment, revealing behaviors that static analysis might miss, such as encrypted strings, runtime-generated code, and actual network communications.

## Overview and Architecture

The dynamic analysis subsystem in Qu1cksc0pe uses a modular architecture that dispatches analysis tasks to platform-specific analyzers based on the target operating system and file type.

### Dynamic Analysis System Architecture

```mermaid
flowchart TD
    User([User]) -->|"--watch"| E[emulator.py]
    E -->|"User selects OS"| Choice{Target OS}
    Choice -->|"Windows"| WDA[windows_dynamic_analyzer.py]
    Choice -->|"Android"| ADA[android_dynamic_analyzer.py]
    
    subgraph Windows["Windows Dynamic Analysis"]
        WDA -->|"Memory operations"| WPR[windows_process_reader.py]
        WDA -->|"Hooks API calls"| Frida1["Frida"]
        WDA --> ProcMon["Process Monitoring"]
        WDA --> NetMon["Network Monitoring"]
        WDA --> APIMon["API Call Monitoring"]
        WDA --> MemDump["Memory Dumping/Analysis"]
        WDA --> IOPMon["File Operations Monitoring"]
    end
    
    subgraph Android["Android Dynamic Analysis"]
        ADA -->|"Instruments app"| Frida2["Frida"]
        ADA -->|"Communicates with device"| ADB["ADB"]
        ADA --> LogMon["Logcat Monitoring"]
        ADA --> FsMon["Filesystem Monitoring"]
        ADA --> AppMem["Memory Analysis"]
        ADA --> IntMon["Intent/Provider Monitoring"]
    end
    
    WDA -->|"Generates"| WReport["sc0pe_process-{PID}.json"]
    ADA -->|"Generates"| AReport["sc0pe_android-{package}.json"]
```

Sources: [Modules/emulator.py](), [Modules/windows_dynamic_analyzer.py](), [Modules/android_dynamic_analyzer.py](), [Modules/windows_process_reader.py]()

### Data Flow in Dynamic Analysis

```mermaid
flowchart LR
    subgraph "Input"
        Target["Target File/Process"]
    end
    
    subgraph "Analysis Process"
        direction TB
        Hook["API/Method Hooking"] --> Events["Event Capture"]
        Memory["Memory Analysis"] --> Extraction["Pattern Extraction"]
        Network["Network Monitoring"] --> Connections["Connection Tracking"]
        Process["Process Monitoring"] --> Hierarchy["Process Hierarchy"]
        FileOps["File Operations"] --> FileTracking["File Access Tracking"]
    end
    
    subgraph "Output"
        direction TB
        APIDB["API Call Log"]
        MemDump["Memory Dumps"]
        ExtURL["Extracted URLs/IPs"]
        IntFind["Interesting Findings"]
        ProcInfo["Process Information"]
        NetConn["Network Connections"]
        JsonReport["JSON Report"]
    end
    
    Target --> Analysis
    
    Events --> APIDB
    Extraction --> ExtURL
    Extraction --> IntFind
    Connections --> NetConn
    Hierarchy --> ProcInfo
    FileTracking --> ProcInfo
    
    APIDB --> JsonReport
    MemDump --> JsonReport
    ExtURL --> JsonReport
    IntFind --> JsonReport
    ProcInfo --> JsonReport
    NetConn --> JsonReport
```

Sources: [Modules/windows_dynamic_analyzer.py:60-457](), [Modules/android_dynamic_analyzer.py:75-331]()

## Usage

To perform dynamic analysis in Qu1cksc0pe, use the `--watch` command-line option:

```
python qu1cksc0pe.py --watch
```

This launches the dynamic analysis interface that guides you through selecting the target platform and file/process to analyze.

Sources: [qu1cksc0pe.py:345-346](), [README.md:200-213]()

## Windows Dynamic Analysis

The Windows dynamic analyzer monitors running processes, capturing various behaviors and artifacts that can help identify malicious activity.

### Key Features

1. **Process Monitoring**: Tracks target process and its child processes
2. **Network Connection Tracing**: Captures IP addresses, ports, and connection status
3. **API Call Hooking**: Intercepts and logs Windows API calls made by the target process
4. **Memory Analysis**: Dumps and analyzes process memory to extract interesting patterns
5. **Interesting Findings Extraction**:
   - Telegram bot tokens and chat IDs
   - Email addresses and potential passwords
   - URLs and IP addresses

### Windows Dynamic Analyzer Interface

```mermaid
graph TD
    subgraph "WindowsDynamicAnalyzer TUI"
        NetworkPanel["Network Connection Tracer Panel"]
        ProcessPanel["Process Information Panel"]
        MemDumpPanel["Memory Dumps Panel"]
        APIPanel["Windows API Tracer Panel"]
        URLPanel["Extracted URL Values Panel"]
        FindingsPanel["Interesting Findings Panel"]
    end
    
    Process["Target Process"] --> WindowsDynamicAnalyzer
    
    WindowsDynamicAnalyzer -->|"gather_processes"| ProcessPanel
    WindowsDynamicAnalyzer -->|"enumerate_network_connections"| NetworkPanel
    WindowsDynamicAnalyzer -->|"memory_dumper"| MemDumpPanel
    WindowsDynamicAnalyzer -->|"attach_process_to_frida"| APIPanel
    WindowsDynamicAnalyzer -->|"extract_url_and_interesting_from_memory"| URLPanel
    WindowsDynamicAnalyzer -->|"interesting_findings_monitor"| FindingsPanel
    
    WindowsDynamicAnalyzer -->|"create_log_file"| Report["sc0pe_process-{PID}.json"]
```

Sources: [Modules/windows_dynamic_analyzer.py:335-460](), [README.md:211-213]()

### Implementation Details

The Windows dynamic analyzer is centered around the `WindowsDynamicAnalyzer` class which uses a combination of:

- **psutil**: For process monitoring and information gathering
- **pymem**: For memory access and analysis
- **Frida**: For API hooking and instrumentation
- **Rich**: For the interactive TUI (Text User Interface)

Key asynchronous tasks run in parallel to monitor different aspects of the target process:

1. **Process Gathering**: Monitors the target process and its children
2. **Network Monitoring**: Captures network connections
3. **Memory Dumping**: Extracts and saves process memory
4. **Pattern Extraction**: Analyzes memory for interesting patterns
5. **API Hooking**: Intercepts API calls using Frida

The low-level memory operations are handled by the `WindowsProcessReader` class, which uses Windows API functions to access process memory.

Sources: [Modules/windows_dynamic_analyzer.py:76-333](), [Modules/windows_process_reader.py:1-72]()

## Android Dynamic Analysis

The Android dynamic analyzer monitors running applications on an Android device, capturing behaviors and artifacts that can help identify malicious activity.

### Key Features

1. **Application Installation & Monitoring**: Installs and monitors target APK files
2. **Logcat Monitoring**: Captures application logs and events
3. **File System Monitoring**: Tracks file changes and accesses
4. **Memory Analysis**: Dumps and analyzes application memory
5. **Frida Integration**: Uses Frida for application instrumentation
6. **ADB Integration**: Communicates with the Android device

### Android Dynamic Analyzer Interface

```mermaid
graph TD
    subgraph "AndroidDynamicAnalyzer TUI"
        MemoryPanel["Memory Analyzer Panel"]
        FilesPanel["Application Files Panel"]
        LogcatPanel["Logcat Outputs Panel"]
    end
    
    APK["Target APK/Package"] --> AndroidDynamicAnalyzer
    
    AndroidDynamicAnalyzer -->|"panel_updater"| MemoryPanel
    AndroidDynamicAnalyzer -->|"file_crawler"| FilesPanel
    AndroidDynamicAnalyzer -->|"logcat_parser"| LogcatPanel
    
    AndroidDynamicAnalyzer -->|"create_log_file"| Report["sc0pe_android-{package}.json"]
```

Sources: [Modules/android_dynamic_analyzer.py:468-526](), [README.md:203-208]()

### Implementation Details

The Android dynamic analyzer is centered around the `AndroidDynamicAnalyzer` class which uses:

- **ADB**: For device communication and application installation
- **Frida**: For application instrumentation
- **Rich**: For the interactive TUI

The analyzer follows these main steps:

1. **Preparation Phase**:
   - Enumerate and select ADB devices
   - Install/configure Frida server if needed
   - Install target application or select an existing one
   - Create a Frida session

2. **Monitoring Phase**:
   - Parse logcat output for application events
   - Monitor file system changes
   - Analyze application memory
   - Extract URLs and patterns

Key asynchronous tasks run in parallel to monitor different aspects of the target application:

1. **Logcat Parsing**: Monitors application logs for file operations, intents, providers, etc.
2. **File Crawling**: Tracks file system changes in the application's directories
3. **Memory Analysis**: Dumps and analyzes application memory

Sources: [Modules/android_dynamic_analyzer.py:115-459]()

## Report Generation

Both analyzers generate detailed JSON reports containing all captured information:

### Windows Process Report Structure
- Network connections
- API calls
- Command line arguments
- Process hierarchy
- Open files
- Loaded modules
- Extracted URLs
- Interesting findings (Telegram tokens, emails, etc.)

### Android Application Report Structure
- Extracted URLs
- Application files
- Logcat outputs (file operations, intents, providers, etc.)

These reports provide a comprehensive view of the target's runtime behavior and can be crucial for identifying malicious activities.

Sources: [Modules/windows_dynamic_analyzer.py:60-73](), [Modules/android_dynamic_analyzer.py:102-113]()

## Common Techniques and Implementation

Both analyzers share common techniques and implementation patterns:

1. **Asynchronous Task Execution**: Both use `asyncio` to run multiple monitoring tasks in parallel
2. **Rich TUI**: Both use the Rich library to create interactive, multi-panel interfaces
3. **Pattern Extraction**: Both use regular expressions to identify interesting patterns
4. **JSON Report Generation**: Both generate detailed JSON reports of findings
5. **Memory Analysis**: Both dump and analyze process/application memory

The dynamic analyzers complement Qu1cksc0pe's static analysis capabilities by revealing runtime behaviors that might be obfuscated or encrypted in the static code.

## Table: Dynamic Analysis Capabilities by Platform

| Feature | Windows | Android |
|---------|---------|---------|
| Process Monitoring | ✓ | ✓ |
| Memory Dumping | ✓ | ✓ |
| API/Method Hooking | ✓ | ✓ |
| Network Monitoring | ✓ | ✓ (via logcat) |
| File Operations | ✓ | ✓ |
| Pattern Extraction | ✓ | ✓ |
| Interesting Findings | Telegram tokens, emails, passwords | URL patterns |
| Implementation | Frida, psutil, pymem | Frida, ADB |
| Output Format | JSON, TUI | JSON, TUI |

Sources: [README.md:200-213](), [Modules/windows_dynamic_analyzer.py](), [Modules/android_dynamic_analyzer.py]()

## Conclusion

The dynamic analysis capabilities in Qu1cksc0pe provide powerful tools for observing malware behavior in controlled environments. By combining process monitoring, memory analysis, and API hooking techniques, these tools can reveal malicious behaviors that might be hidden or obfuscated in static analysis. The platform-specific analyzers for Windows and Android offer tailored approaches to the unique challenges of each environment, while sharing common techniques and patterns for consistency and code reuse.

---

# Page: Windows Dynamic Analysis

# Windows Dynamic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/android_dynamic_analyzer.py](Modules/android_dynamic_analyzer.py)
- [Modules/emulator.py](Modules/emulator.py)
- [Modules/utils.py](Modules/utils.py)
- [Modules/windows_dynamic_analyzer.py](Modules/windows_dynamic_analyzer.py)
- [Modules/windows_process_reader.py](Modules/windows_process_reader.py)
- [Systems/Multiple/whitelist_domains.txt](Systems/Multiple/whitelist_domains.txt)

</details>



Windows Dynamic Analysis in Qu1cksc0pe is a runtime analysis module designed to monitor and analyze the behavior of Windows executables during execution. It captures process activities, network connections, API calls, memory content, and other runtime behaviors to identify potential malicious indicators. This page describes the architecture, features, and usage of the Windows Dynamic Analysis module.

For information about analyzing Android applications at runtime, see [Android Dynamic Analysis](#4.2).

## Architecture Overview

The Windows Dynamic Analysis module consists of several components working together to provide comprehensive runtime monitoring of Windows processes.

```mermaid
flowchart TD
    User([User]) -->|"Provides PID/Process Name"| WDA["WindowsDynamicAnalyzer"]
    
    WDA --> ProcMon["Process Monitoring"]
    WDA --> NetMon["Network Monitoring"]
    WDA --> ApiHook["API Hooking (Frida)"]
    WDA --> MemDump["Memory Dumping"]
    WDA --> DataExtract["Data Extraction"]
    
    ProcMon -->|"Tracks parent/child processes"| LiveUI["Live UI Dashboard"]
    NetMon -->|"Captures connections"| LiveUI
    ApiHook -->|"Logs API calls"| LiveUI
    MemDump -->|"Creates memory dumps"| MemAnalysis["Memory Analysis"]
    MemAnalysis -->|"Extracts indicators"| DataExtract
    
    DataExtract -->|"URLs, tokens, credentials"| LiveUI
    
    WDA -->|"All collected data"| JsonReport["JSON Report"]
```

Sources: [Modules/windows_dynamic_analyzer.py:76-86](), [Modules/windows_dynamic_analyzer.py:334-460]()

## Core Components and Workflow

```mermaid
sequenceDiagram
    participant User
    participant Emulator as "emulator.py"
    participant WDA as "windows_dynamic_analyzer.py"
    participant ProcessReader as "windows_process_reader.py"
    participant Frida as "Frida Library"
    
    User->>Emulator: Select Windows dynamic analysis
    Emulator->>WDA: Launch with target PID/name
    
    WDA->>WDA: Initialize analyzer
    WDA->>+ProcessReader: Create for target PID
    
    loop Analysis Process
        WDA->>WDA: Monitor processes
        WDA->>WDA: Track network connections
        WDA->>ProcessReader: Request memory dump
        ProcessReader-->>WDA: Return memory dump
        WDA->>WDA: Extract data from memory
        WDA->>Frida: Hook API calls
        Frida-->>WDA: Return API call data
        WDA->>WDA: Update UI with findings
        WDA->>WDA: Write to JSON report
    end
```

Sources: [Modules/emulator.py:49-90](), [Modules/windows_dynamic_analyzer.py:76-195](), [Modules/windows_dynamic_analyzer.py:334-460]()

## Key Features

### Process Monitoring

The Windows Dynamic Analysis module tracks the target process and any child processes it spawns. It monitors these processes in real-time and detects potentially suspicious process creations such as command shells, PowerShell, or rundll32 executions.

```mermaid
flowchart LR
    TargetProc["Target Process"]-->|spawns|Child1["Child Process 1"]
    TargetProc-->|spawns|Child2["Child Process 2"]
    
    subgraph SuspiciousProcesses ["Highlighted Suspicious Processes"]
        direction TB
        SuspCmd["cmd.exe"]
        SuspPS["powershell.exe"]
        SuspRundll["rundll32.exe"]
    end
    
    Child1-.->|if matches|SuspiciousProcesses
    Child2-.->|if matches|SuspiciousProcesses
```

Sources: [Modules/windows_dynamic_analyzer.py:88-120]()

### Network Connection Monitoring

Monitors all network connections established by the target process and its child processes, capturing details such as:

- Remote IP addresses and ports
- Connection status
- Process information

This feature is particularly useful for identifying command and control (C2) connections or data exfiltration attempts.

Sources: [Modules/windows_dynamic_analyzer.py:122-136]()

### API Call Tracing

Uses Frida to hook into Windows API calls made by the target process. This allows for:

- Monitoring sensitive API calls
- Capturing function arguments
- Identifying potentially malicious behaviors
- Understanding the purpose and functionality of unknown executables

The module reads a predefined list of APIs to monitor from `windows_api_trace_list.txt` configuration file.

Sources: [Modules/windows_dynamic_analyzer.py:289-304](), [Modules/windows_dynamic_analyzer.py:417-424]()

### Memory Analysis

```mermaid
flowchart TD
    MemDump["Memory Dumping"]-->|creates|DumpFile["Memory Dump File"]
    DumpFile-->URLExtract["URL Extraction"]
    DumpFile-->TelegramToken["Telegram Bot Token Detection"]
    DumpFile-->TelegramChat["Telegram Chat ID Detection"]
    DumpFile-->EmailCredentials["Email Credential Detection"]
    
    URLExtract-->|filters with|Whitelist["Domain Whitelist"]
    
    URLExtract-->Results["Analysis Results"]
    TelegramToken-->Results
    TelegramChat-->Results
    EmailCredentials-->Results
```

The memory analysis component:

1. Dumps process memory to a file using the `WindowsProcessReader` class
2. Extracts URLs from memory using regular expressions
3. Filters out common legitimate domains using a whitelist
4. Identifies potential malicious indicators such as:
   - Telegram bot tokens
   - Telegram chat IDs
   - Email addresses and passwords

Sources: [Modules/windows_dynamic_analyzer.py:184-195](), [Modules/windows_dynamic_analyzer.py:195-266](), [Modules/windows_process_reader.py:20-72]()

### Additional Data Collection

The module also collects:

- Command line arguments of all monitored processes
- Open files
- Loaded modules (DLLs) within each process

This information helps build a comprehensive profile of process behavior.

Sources: [Modules/windows_dynamic_analyzer.py:147-183](), [Modules/windows_dynamic_analyzer.py:306-322]()

## Usage

The Windows Dynamic Analysis module can be invoked through the main emulator interface or directly from the command line:

1. Through the emulator:
   ```
   python qu1cksc0pe.py --watch
   ```
   Then select Windows as the target OS.

2. Directly:
   ```
   python Modules/windows_dynamic_analyzer.py
   ```

When launched, you can specify either:
- A process ID (PID) to attach to an already running process
- A process name to wait for it to start and then attach

The module will then display a live console interface showing the collected data in various panels.

Sources: [Modules/emulator.py:72-86](), [Modules/windows_dynamic_analyzer.py:462-489]()

## User Interface

The Windows Dynamic Analysis module uses a multi-panel interface created with the `rich` library to display information in real-time:

| Panel | Content |
|-------|---------|
| Network Connection Tracer | Shows network connections with PIDs, process names, remote addresses, and status |
| Process Information | Lists the target process and child processes with their PIDs |
| Memory Dumps | Displays information about dumped memory files |
| Windows API Tracer | Shows intercepted API calls and their arguments |
| Extracted URL Values | Lists URLs found in the process memory |
| Interesting Findings | Shows potential malicious indicators like Telegram tokens and credentials |

All this data is simultaneously written to a JSON report file named `sc0pe_process-{PID}.json` for later analysis.

Sources: [Modules/windows_dynamic_analyzer.py:334-360](), [Modules/windows_dynamic_analyzer.py:362-445]()

## Technical Implementation

### Process Attachment and Monitoring

The module uses `psutil` to attach to processes and monitor their activities. It maintains a list of target PIDs to monitor (the initial target and any child processes) and continuously checks for new child processes.

```python
# Example of process monitoring logic
async def gather_processes(self, table_object):
    # ... initialization ...
    while True:
        try:
            if self.proc_handler.children() != []:
                for chld in self.proc_handler.children():
                    # Add child to the monitoring list
                    if chld.pid not in self.target_processes:
                        # Check if child process is potentially suspicious
                        if "cmd.exe" in chld.name() or "powershell.exe" in chld.name() or "rundll32.exe" in chld.name():
                            # Highlight suspicious process in UI
                        else:
                            # Add normal process to UI
                        self.target_processes.append(chld.pid)
            # ...
        except psutil.NoSuchProcess:
            continue
```

Sources: [Modules/windows_dynamic_analyzer.py:88-120]()

### Memory Dumping

Memory dumping is handled by the `WindowsProcessReader` class, which uses Windows API functions through `ctypes` to:

1. Get a handle to the target process
2. Query memory information to find readable regions
3. Read memory contents
4. Write the memory to a dump file

This approach allows for scanning potentially interesting data in memory like hardcoded URLs, credentials, and other indicators.

Sources: [Modules/windows_process_reader.py:20-72]()

### API Hooking with Frida

The module uses Frida for API hooking, which involves:

1. Attaching to the target process
2. Loading a JavaScript hook script (`sc0pe_windows_dynamic.js`)
3. Hooking Windows API functions specified in the configuration file
4. Receiving callbacks when these functions are called
5. Extracting function arguments and results

```javascript
// Simplified representation of the Frida hook mechanism
function hook_windows_api(api_name) {
    try {
        Interceptor.attach(Module.getExportByName(null, api_name), {
            onEnter: function(args) {
                // Capture function arguments
            },
            onLeave: function(retval) {
                // Process return value
                send({
                    "target_api": api_name,
                    "args": captured_args
                });
            }
        });
    } catch(e) {}
}
```

Sources: [Modules/windows_dynamic_analyzer.py:289-304](), [Modules/windows_dynamic_analyzer.py:417-424]()

### Asynchronous Operation

The module uses Python's `asyncio` framework to run multiple monitoring tasks concurrently:

```python
# Create tasks
event_loop = asyncio.get_event_loop()
event_loop.create_task(wda.gather_processes(proc_info_table))
event_loop.create_task(wda.check_alive_process())
event_loop.create_task(wda.enumerate_network_connections(conn_table))
event_loop.create_task(wda.memory_dumper(mem_dumpy))
# ... more tasks ...
with Live(program_layout, refresh_per_second=1.8):
    event_loop.run_forever()
```

This design allows the module to simultaneously:
- Monitor processes
- Track network connections
- Dump and analyze memory
- Hook API calls
- Update the UI
- Write data to the JSON report

Sources: [Modules/windows_dynamic_analyzer.py:447-460]()

## Integration with Other Modules

The Windows Dynamic Analysis module integrates with:

1. The main emulator interface (`emulator.py`) - Which provides a unified entry point for all dynamic analysis capabilities
2. The general utilities module (`utils.py`) - For common functions like table updating and domain whitelisting
3. The Windows process reader module (`windows_process_reader.py`) - For memory dumping functionality

It's designed to complement the static analysis capabilities of Qu1cksc0pe, providing runtime behavior information that cannot be detected through static analysis alone.

Sources: [Modules/emulator.py:72-86](), [Modules/utils.py:98-105]()

## URL and Data Extraction

The module uses various regular expression patterns to extract interesting data from memory dumps:

| Data Type | Regular Expression Pattern | Purpose |
|-----------|----------------------------|---------|
| URLs | `r"http[s]?://[a-zA-Z0-9./?=_%:-]*"` | Find potential C2 servers or malicious URLs |
| Telegram Bot Tokens | `r"([0-9]{10}\:[a-zA-Z0-9\-\_]{35}\|bot[0-9]{10}\:[a-zA-Z0-9\-\_]+)"` | Identify malware using Telegram for C2 |
| Telegram Chat IDs | `r"chat_id=[\-0-9]+"` | Find communication channels for Telegram-based malware |
| Email Addresses | `r'[a-zA-Z0-9.-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'` | Identify potential data exfiltration targets or credentials |

Extracted URLs are filtered against a whitelist of known legitimate domains to reduce false positives.

Sources: [Modules/windows_dynamic_analyzer.py:195-266](), [Systems/Multiple/whitelist_domains.txt:1-114]()

## Conclusion

The Windows Dynamic Analysis module provides comprehensive runtime monitoring of Windows executables, capturing process behavior, network connections, API calls, and memory content. It's a powerful tool for understanding how potentially malicious software behaves on a system and can identify indicators that might not be visible through static analysis alone.

---

# Page: Android Dynamic Analysis

# Android Dynamic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/android_dynamic_analyzer.py](Modules/android_dynamic_analyzer.py)
- [Modules/apkAnalyzer.py](Modules/apkAnalyzer.py)
- [Modules/emulator.py](Modules/emulator.py)
- [Modules/utils.py](Modules/utils.py)
- [Modules/windows_dynamic_analyzer.py](Modules/windows_dynamic_analyzer.py)
- [Modules/windows_process_reader.py](Modules/windows_process_reader.py)
- [README.md](README.md)
- [Systems/Multiple/whitelist_domains.txt](Systems/Multiple/whitelist_domains.txt)
- [qu1cksc0pe.py](qu1cksc0pe.py)

</details>



## Purpose and Overview

Android Dynamic Analysis in Qu1cksc0pe provides runtime monitoring and analysis capabilities for Android applications. Unlike static analysis (see [Android APK Analysis](#3.2)), dynamic analysis examines application behavior during execution, allowing analysts to observe file interactions, network connections, memory usage, and system calls. This module is particularly valuable for detecting malicious behaviors that might be obfuscated or hidden in the static code.

Sources: [Modules/android_dynamic_analyzer.py:115-125](), [README.md:202-209]()

## Architecture and Components

The Android Dynamic Analysis system integrates multiple technologies to monitor application behavior:

```mermaid
flowchart TD
    subgraph "Qu1cksc0pe"
        Emulator["emulator.py"]
        AndroidDynamicAnalyzer["AndroidDynamicAnalyzer"]
    end
    
    subgraph "Device Components"
        ADB["Android Debug Bridge"]
        FridaServer["Frida Server"]
        TargetApp["Target Application"]
    end
    
    subgraph "Monitoring Components"
        LogcatMonitor["logcat_parser"]
        FileCrawler["file_crawler"]
        MemAnalyzer["memory_analyzer"]
    end
    
    subgraph "Reporting"
        JSONReport["sc0pe_android-{package}.json"]
    end
    
    User([User]) -->|"--watch"| Emulator
    Emulator -->|"Initializes"| AndroidDynamicAnalyzer
    AndroidDynamicAnalyzer -->|"Communicates with"| ADB
    AndroidDynamicAnalyzer -->|"Sets up"| FridaServer
    ADB -->|"Installs/Controls"| TargetApp
    FridaServer -->|"Instruments"| TargetApp
    
    AndroidDynamicAnalyzer -->|"Launches"| LogcatMonitor
    AndroidDynamicAnalyzer -->|"Launches"| FileCrawler
    AndroidDynamicAnalyzer -->|"Launches"| MemAnalyzer
    
    LogcatMonitor -->|"Feeds data to"| JSONReport
    FileCrawler -->|"Feeds data to"| JSONReport
    MemAnalyzer -->|"Feeds data to"| JSONReport
```

Sources: [Modules/android_dynamic_analyzer.py:115-532](), [Modules/emulator.py:49-91]()

## Requirements and Setup

### Prerequisites

Before using the Android Dynamic Analysis feature, ensure you have:

1. ADB (Android Debug Bridge) installed and properly configured
2. An Android device (physical or virtual) connected and detected by ADB
3. Required Python modules: frida, rich, prompt_toolkit, colorama

### Device Preparation

The tool automatically handles most device setup requirements, including:

- Detecting and connecting to available Android devices
- Installing and configuring Frida server if not present
- Installing the target application (if provided as an APK file)

Sources: [Modules/android_dynamic_analyzer.py:131-155](), [Modules/android_dynamic_analyzer.py:160-185]()

## Analysis Workflow

```mermaid
sequenceDiagram
    participant User
    participant Qu1cksc0pe
    participant ADB
    participant Device
    participant Frida
    
    User->>Qu1cksc0pe: Select "--watch" option
    Qu1cksc0pe->>Qu1cksc0pe: Start emulator.py
    Qu1cksc0pe->>User: Present OS options
    User->>Qu1cksc0pe: Select Android
    
    alt Install and analyze new APK
        User->>Qu1cksc0pe: Provide APK path
        Qu1cksc0pe->>ADB: Install APK on device
    else Analyze existing app
        Qu1cksc0pe->>ADB: List installed packages
        User->>Qu1cksc0pe: Select target package
    end
    
    Qu1cksc0pe->>ADB: Check for Frida server
    
    alt Frida not installed
        Qu1cksc0pe->>Device: Download and install Frida server
    end
    
    Qu1cksc0pe->>Device: Start Frida server
    Qu1cksc0pe->>Frida: Create monitoring session
    
    par Concurrent monitoring
        Qu1cksc0pe->>Device: Start logcat monitoring
        Qu1cksc0pe->>Device: Start file system monitoring
        Qu1cksc0pe->>Device: Start memory monitoring
    end
    
    loop Until user terminates
        Device->>Qu1cksc0pe: Send monitoring data
        Qu1cksc0pe->>User: Update live display
        Qu1cksc0pe->>Qu1cksc0pe: Update JSON report
    end
    
    User->>Qu1cksc0pe: Terminate (Ctrl+C)
```

Sources: [Modules/android_dynamic_analyzer.py:226-257](), [Modules/android_dynamic_analyzer.py:468-531]()

## Core Analysis Features

### 1. Logcat Monitoring

The `logcat_parser` function analyzes logcat output in real-time to capture important application activities:

- **File access patterns**: Tracks file operations in data directories
- **Intent calls**: Monitors Android intent usage
- **Provider calls**: Identifies content provider interactions
- **App role calls**: Detects permission and role requests
- **Method calls**: Captures component method invocations

```
Table: Logcat Monitoring Patterns

| Pattern Type    | Regular Expression                                       |
|-----------------|----------------------------------------------------------|
| File calls      | /data/user/0/{package}[a-zA-Z0-9_\-/]+                   |
| File calls      | /data/data/{package}[a-zA-Z0-9_\-/]+                     |
| Intent calls    | android.intent.*                                         |
| Provider calls  | android.provider.*                                       |
| App role calls  | android.app.role.*                                       |
| Method calls    | ActivityManager:.*cmp={package}/.*                       |
```

Sources: [Modules/android_dynamic_analyzer.py:259-346]()

### 2. File System Monitoring

The `file_crawler` function monitors application directories for changes:

- Directories monitored:
  - `/data/data/{package}/files`
  - `/data/data/{package}/shared_prefs`
  - `/data/data/{package}/app_DynamicOptDex`
  - `/data/data/{package}/cache`
  - `/data/data/{package}/app_apk`
  - `/data/data/{package}/code_cache`

- Tracks file creation, modification, and content changes
- Identifies file types and potentially malicious files

Sources: [Modules/android_dynamic_analyzer.py:347-377](), [Modules/android_dynamic_analyzer.py:71-97]()

### 3. Memory Analysis

The memory analysis feature dumps and analyzes the application's memory:

- **Memory dumping**: Extracts memory regions for analysis
- **URL extraction**: Identifies HTTP/HTTPS URLs in memory
- **Pattern matching**: Detects suspicious patterns in memory dumps
- **Whitelist filtering**: Filters common benign domains using whitelist

The analysis excludes domains listed in the whitelist file to reduce false positives.

Sources: [Modules/android_dynamic_analyzer.py:378-451](), [Systems/Multiple/whitelist_domains.txt:1-114]()

## Interactive TUI and Reporting

### Terminal User Interface

The Android Dynamic Analysis module features a rich terminal user interface (TUI) divided into multiple panels:

```mermaid
graph TD
    subgraph "Layout"
        RootLayout[RootLayout]
        Top[Top]
        Bottom[Bottom]
        TopLeft[top_left]
        TopRight[top_right]
    end
    
    RootLayout -->|"split_column"| Top
    RootLayout -->|"split_column"| Bottom
    Top -->|"split_row"| TopLeft
    Top -->|"split_row"| TopRight
    
    subgraph "Panels"
        MemoryPanel["Memory Analyzer Panel
        - Extracted URL values
        - Memory dump status"]
        
        FilePanel["Application Files Panel
        - File paths
        - File types"]
        
        LogcatPanel["Logcat Outputs Panel
        - Call types
        - Log entries"]
    end
    
    TopLeft --> MemoryPanel
    TopRight --> FilePanel
    Bottom --> LogcatPanel
```

The TUI uses the `rich` library to display color-coded, structured information in a dashboard format.

Sources: [Modules/android_dynamic_analyzer.py:480-514]()

### JSON Reporting

All analysis results are continuously saved to a JSON report file named `sc0pe_android-{package}.json` with the following structure:

```
{
    "extracted_urls": [],             // URLs found in memory
    "application_files": [],          // Files created or modified
    "logcat_outputs": {
        "file": [],                   // File access operations
        "intent": [],                 // Intent-related activities
        "provider": [],               // Provider interactions
        "app_role": [],               // App role operations
        "method": []                  // Method calls
    }
}
```

This report can be used for post-analysis investigation or integrated with other security tools.

Sources: [Modules/android_dynamic_analyzer.py:102-113](), [Modules/android_dynamic_analyzer.py:452-458]()

## Usage and Integration

The Android Dynamic Analysis is launched through Qu1cksc0pe's `--watch` argument, which invokes the `emulator.py` module:

```
$ python qu1cksc0pe.py --watch
```

After selecting Android as the target platform, users can choose to either:

1. Install and analyze a new APK file
2. Analyze an already installed application

Once the analysis starts, the tool runs until manually terminated with Ctrl+C, continuously updating the TUI and the JSON report.

Sources: [qu1cksc0pe.py:125-126](), [qu1cksc0pe.py:344-346](), [Modules/emulator.py:49-91]()

## Implementation Details

### Frida Integration

The Android Dynamic Analysis uses Frida for runtime instrumentation. The system:

1. Detects the device architecture
2. Downloads and installs the appropriate Frida server version
3. Launches the server with proper permissions
4. Uses a custom JavaScript instrumentation script for monitoring

The Frida script is loaded from `Systems/Android/FridaScripts/sc0pe_android_enumeration.js`.

Sources: [Modules/android_dynamic_analyzer.py:159-197]()

### Asynchronous Architecture

The system uses `asyncio` to run multiple monitoring tasks concurrently:

```
Key Asynchronous Tasks:
- logcat_parser: Parses logcat in real-time
- file_crawler: Monitors file system changes
- check_alive_process: Ensures target process is running
- panel_updater: Updates the TUI with new data
- create_log_file: Periodically saves the JSON report
```

This design allows for efficient monitoring of multiple aspects of the application simultaneously without blocking the main thread.

Sources: [Modules/android_dynamic_analyzer.py:517-525]()

## Comparison with Windows Dynamic Analysis

The Android Dynamic Analysis shares conceptual similarities with Windows Dynamic Analysis (see [Windows Dynamic Analysis](#4.1)) but differs in implementation:

```
Table: Comparison of Android vs Windows Dynamic Analysis

| Feature                | Android                       | Windows                         |
|------------------------|-------------------------------|--------------------------------|
| Target connection      | ADB                           | Direct process attachment       |
| Memory instrumentation | Frida                         | Frida + pymem                   |
| Process monitoring     | Package-based                 | PID-based with child tracking   |
| Network monitoring     | Via logcat                    | Via psutil net_connections      |
| File monitoring        | Directory polling             | Open handle monitoring          |
| UI approach            | TUI panels                    | TUI panels                      |
| Reporting              | JSON                          | JSON                            |
```

Both systems share a common design philosophy but are implemented with platform-specific technologies.

Sources: [Modules/android_dynamic_analyzer.py:115-532](), [Modules/windows_dynamic_analyzer.py:76-491]()

## Limitations and Best Practices

### Known Limitations

- Requires an Android device with ADB debugging enabled
- Some applications may implement anti-debugging measures
- Analysis is limited to user-installed applications
- May not detect deeply obfuscated or native code behaviors
- Depends on physical access to device memory

### Best Practices

1. Use a dedicated analysis device or emulator with a clean environment
2. Combine with static analysis for a more complete picture
3. Check the whitelist domains file to avoid filtering important domains
4. For suspicious applications, enable app security check during installation

Sources: [Modules/android_dynamic_analyzer.py:177-185](), [qu1cksc0pe.py:177-182]()

## Conclusion

The Android Dynamic Analysis module in Qu1cksc0pe provides a powerful set of tools for runtime analysis of Android applications. By combining logcat monitoring, file system tracking, and memory analysis with an easy-to-use interface, it enables security researchers to detect malicious behaviors that might be hidden from static analysis.

---

# Page: Utility Modules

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

# Page: Hash Scanner

# Hash Scanner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/apkSecCheck.py](Modules/apkSecCheck.py)
- [Modules/hashScanner.py](Modules/hashScanner.py)

</details>



The Hash Scanner module in Qu1cksc0pe is a utility that provides hash-based malware detection capabilities by comparing file hashes against a database of known malicious file signatures. This module allows for rapid initial assessment by identifying if a file matches known malware based on its MD5 hash.

This page documents the Hash Scanner functionality, database management, scanning capabilities, and integration with the Qu1cksc0pe framework. For related functionality, see [Signature Checker](#5.4) for file signature analysis and [VirusTotal Integration](#5.6) for cloud-based file scanning.

## Database Architecture and Management

The Hash Scanner relies on a SQLite database containing known malware hashes. This database is stored in the user's home directory and is managed within the module.

### Hash Database Structure

```mermaid
graph TD
    User["User"] -->|"Requests scan"| HashScanner["hashScanner.py"]
    HashScanner -->|"Reads/queries"| HashDB["HashDB SQLite Database"]
    HashScanner -->|"Computes MD5 hash"| TargetFile["Target File"]
    HashDB -->|"Contains"| HashEntries["Malware Hash Entries<br>(hash, malware name)"]
    GitHubRepo["GitHub MalwareHashDB Repository"] -->|"Updates"| HashDB
```

Sources: [Modules/hashScanner.py:68-76](), [Modules/hashScanner.py:114-120]()

### Database Location and Setup

The database is stored at:
- `~/sc0pe_Base/HashDB` on Unix-based systems
- `C:\Users\{username}\sc0pe_Base\HashDB` on Windows

If the database doesn't exist when attempting to use the Hash Scanner, the module performs the following actions:

```mermaid
flowchart TD
    Start["Start Hash Scanner"] --> CheckDB{"Does HashDB exist?"}
    CheckDB -->|"No"| UserPrompt["Prompt user to download database"]
    UserPrompt -->|"Yes"| DownloadDB["Download database from GitHub<br>(Downloader function)"]
    UserPrompt -->|"No"| ExitError["Exit with error:<br>Cannot proceed without database"]
    CheckDB -->|"Yes"| Continue["Continue with scan"]
    DownloadDB --> Continue
```

Sources: [Modules/hashScanner.py:95-101](), [Modules/hashScanner.py:77-93]()

### Database Update Process

The module provides functionality to check if the database is up-to-date and update it if necessary:

1. `UpToDate()` function checks the database state by comparing the local database size with the information in the GitHub repository.
2. `DatabaseUpdate()` function updates the database by downloading the latest version.

Users can manually update the database by using the `--db_update` flag with Qu1cksc0pe.

Sources: [Modules/hashScanner.py:121-135](), [Modules/hashScanner.py:136-154]()

## Scanning Capabilities

The Hash Scanner offers two primary scanning modes:

### Normal Scan

This mode scans a single file against the hash database:

```mermaid
sequenceDiagram
    participant User
    participant HashScanner as "hashScanner.py"
    participant TargetFile as "Target File"
    participant HashDB as "HashDB Database"
    
    User->>HashScanner: Request normal scan
    HashScanner->>HashDB: Check database state (UpToDate)
    HashScanner->>TargetFile: Calculate MD5 hash (GetHash)
    HashScanner->>HashDB: Query for hash match
    alt Hash found in database
        HashDB->>HashScanner: Return malware information
        HashScanner->>User: Display result table with match
    else Hash not found
        HashScanner->>User: Notify hash not in database
    end
```

Sources: [Modules/hashScanner.py:156-183]()

### Multiple Scan (Directory Scan)

This mode recursively scans all files in a directory and generates a comprehensive report:

```mermaid
flowchart TD
    Start["Start Multiple Scan"] --> CollectFiles["Recursively collect all files"]
    CollectFiles --> SetupUI["Set up rich UI with tables<br>and progress tracking"]
    SetupUI --> ProcessFiles["Process files one by one"]
    ProcessFiles --> Hash["Calculate file hash"]
    Hash --> CheckDB{"Hash in database?"}
    CheckDB -->|"Yes"| AddToReport["Add to malicious files report"]
    CheckDB -->|"No"| NextFile{"More files?"}
    AddToReport --> NextFile
    NextFile -->|"Yes"| ProcessFiles
    NextFile -->|"No"| GenerateJSON["Generate JSON report"]
```

The multiple scan mode features a sophisticated user interface built with the Rich library, providing real-time progress tracking and results display.

Sources: [Modules/hashScanner.py:184-324]()

## Technical Implementation Details

### Key Functions

| Function | Purpose |
|----------|---------|
| `GetHash(targetFile)` | Calculates MD5 hash of a file using chunked reading for memory efficiency |
| `DatabaseCheck()` | Verifies database existence and offers download if missing |
| `Downloader()` | Downloads hash database from GitHub repository |
| `UpToDate()` | Checks if local database is current with GitHub version |
| `DatabaseUpdate()` | Updates the local hash database |
| `NormalScan()` | Performs single file scanning |
| `MultipleScan()` | Performs recursive directory scanning |

Sources: [Modules/hashScanner.py:77-93](), [Modules/hashScanner.py:95-101](), [Modules/hashScanner.py:104-112](), [Modules/hashScanner.py:121-135](), [Modules/hashScanner.py:136-154](), [Modules/hashScanner.py:156-183](), [Modules/hashScanner.py:184-324]()

### User Interface Components

The multiple scan mode employs a complex UI layout:

```mermaid
graph TD
    subgraph "UI Layout"
        Root["RootLayout"] --> Top["Top Panel"]
        Root --> Bottom["Bottom Panel"]
        
        Top --> ScanFiles["Files To Scan Table"]
        Top --> MaliciousFiles["Malicious Files Table"]
        
        Bottom --> BottomLeft["Bottom Left"]
        Bottom --> BottomRight["Bottom Right"]
        
        BottomLeft --> Progress["Scan Progress Bar"]
        BottomLeft --> GeneralInfo["General Information"]
        
        BottomRight --> ReportStatus["Scan Report Status"]
        BottomRight --> LiveStatus["Live Scan Status"]
    end
```

Sources: [Modules/hashScanner.py:192-230](), [Modules/hashScanner.py:236-241](), [Modules/hashScanner.py:254-279]()

### Scan Report Format

The multiple scan generates a JSON report with the following structure:

```json
{
  "report": [
    {
      "file_name": "path/to/malicious/file",
      "file_hash": "md5hash",
      "threat_name": "malware_family_name"
    },
    // Additional detected files...
  ],
  "user": "username",
  "date": "date-of-scan"
}
```

Sources: [Modules/hashScanner.py:186-191](), [Modules/hashScanner.py:300-306](), [Modules/hashScanner.py:321-324]()

## Integration with Qu1cksc0pe

The Hash Scanner is invoked through the main Qu1cksc0pe interface using the following command-line flags:

```mermaid
graph LR
    MainInterface["qu1cksc0pe.py"] -->|"--file [path]"| TargetSpec["Target Specification"]
    MainInterface -->|"--hashscan"| HashScanner["hashScanner.py"]
    MainInterface -->|"--db_update"| DatabaseUpdate["Database Update Process"]
    
    HashScanner --> NormalScan["NormalScan()"]
    HashScanner --> MultipleScan["MultipleScan()"]
```

Usage examples:
- Update database: `python qu1cksc0pe.py --db_update`
- Scan single file: `python qu1cksc0pe.py --file malware.exe --hashscan`
- Scan directory: `python qu1cksc0pe.py --file malware_folder/ --hashscan`

Sources: [Modules/hashScanner.py:325-337]()

## Dependencies

The Hash Scanner relies on the following key dependencies:

- `sqlite3`: For database operations
- `hashlib`: For MD5 hash calculation
- `tqdm`: For progress bar functionality
- `rich`: For enhanced terminal output and UI components
- `requests`: For downloading database updates

Sources: [Modules/hashScanner.py:3-11](), [Modules/hashScanner.py:15-35]()

## Conclusion

The Hash Scanner module provides an efficient mechanism for identifying known malware through hash comparison. Its dual scanning modes accommodate both single file analysis and comprehensive directory scanning, making it a versatile component of the Qu1cksc0pe malware analysis toolkit.

By maintaining an updatable database of malware hashes, the module offers a quick first-pass analysis technique that can identify known threats before deeper analysis is conducted using other modules within the framework.

---

# Page: Resource Checker

# Resource Checker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/resourceChecker.py](Modules/resourceChecker.py)
- [Systems/Android/blacklist_patterns.txt](Systems/Android/blacklist_patterns.txt)
- [Systems/Android/detections.json](Systems/Android/detections.json)

</details>



The Resource Checker is a specialized component of Qu1cksc0pe that extracts and analyzes embedded resources from files, with a particular focus on uncovering hidden or obfuscated malicious content. It examines Windows executable files for concealed PE files (using multiple extraction techniques) and analyzes Android APK packages for suspicious resources and patterns.

This module serves as an important utility for advanced malware analysis, helping analysts discover hidden payloads that malware authors attempt to conceal through various obfuscation techniques.

## System Integration

Resource Checker is one of several utility modules in Qu1cksc0pe that can be invoked during file analysis. It integrates with the main system and can be activated using the `--resource` command-line flag.

```mermaid
flowchart TD
    User([User]) -->|"Input with --resource flag"| Main["qu1cksc0pe.py"]
    Main -->|"Passes target file"| ResourceChecker["resourceChecker.py"]
    
    subgraph "Resource Checker Module"
        ResourceChecker -->|"Creates"| Scanner["ResourceScanner class"]
        Scanner -->|"Detects file type"| FileTypeCheck{File Type Detection}
        FileTypeCheck -->|"Windows EXE/DLL"| WindowsAnalysis["Windows Resource Analysis"]
        FileTypeCheck -->|"Android APK"| AndroidAnalysis["Android Resource Analysis"]
        
        subgraph "Windows Analysis Methods"
            WindowsAnalysis --> StringsMethod["Hidden PE via strings\n(windows_resource_scanner_strings_method)"]
            WindowsAnalysis --> SplitMethod["Split data carving\n(windows_resource_scanner_split_data_carver_method)"]
            WindowsAnalysis --> BitmapMethod["Bitmap extraction\n(windows_resource_scanner_bitmap_carver_method)"]
            WindowsAnalysis --> EncryptedMethod["Encrypted PE detection\n(windows_resource_scanner_locate_encrypted)"]
        end
        
        subgraph "Android Analysis"
            AndroidAnalysis --> FileTypeCategorization["File type categorization"]
            AndroidAnalysis --> PatternMatching["Pattern matching"]
            AndroidAnalysis --> ResourceExtraction["Resource extraction"]
        end
    end
    
    WindowsAnalysis -->|"Extracts hidden PE files"| ExtractedFiles["Extracted resource files\n(saved to disk)"]
    AndroidAnalysis -->|"Outputs analysis results"| AnalysisResults["Analysis tables\n(displayed in console)"]
```

Sources: [Modules/resourceChecker.py:52-707]()

## Key Components

The Resource Checker consists of a single main class, `ResourceScanner`, which provides all the functionality for analyzing resources in different file types.

```mermaid
classDiagram
    class ResourceScanner {
        +__init__(target_file)
        +check_target_os()
        +android_resource_scanner()
        +windows_resource_scanner_strings_method(strings_type)
        +windows_resource_scanner_split_data_carver_method()
        +windows_resource_scanner_bitmap_carver_method()
        +windows_resource_scanner_locate_encrypted()
        +method_1_replace_split(r1, r2, sp1, executable_buffer)
        +method_2_double_replace(r1, r2, r3, r4, executable_buffer)
        +method_3_reverse_and_replace(r1, r2, executable_buffer)
        +method_4_reverse_and_double_replace(r1, r2, r3, r4, executable_buffer)
        +method_5_triple_replace(r1, r2, r3, r4, r5, r6, executable_buffer)
        +method_6_simple_reverse(executable_buffer)
        +method_7_base64_and_reverse(executable_buffer)
        +method_8_simple_replace(r1, r2, executable_buffer)
        +buffer_sanitizer(executable_buffer)
        +file_carver_for_method_2(file_handler, start_offset, end_offset, additional_bytes, partition_name)
        +bitmap_carver_1(image_handler)
        +bitmap_carver_2(image_handler)
        +save_data_into_file(output_name, save_buffer)
    }
```

Sources: [Modules/resourceChecker.py:52-687]()

## File Type Support and Workflow

The Resource Checker supports two primary file types: Windows executable files (PE format) and Android APK packages. The analysis process begins by detecting the file type and then applying appropriate analysis techniques.

```mermaid
flowchart TD
    Start(["Resource Checker Start"]) --> DetectOS["check_target_os()"]
    DetectOS -->|"Detects file type"| FileTypeDecision{"File Type?"}
    
    FileTypeDecision -->|"Windows PE"| WindowsFlow["Windows Analysis"]
    FileTypeDecision -->|"Android APK"| AndroidFlow["Android Analysis"]
    FileTypeDecision -->|"Unsupported"| UnsupportedType["Unsupported\nFile Type"]
    
    WindowsFlow --> Method1["Method 1:\nHidden PE via strings"]
    WindowsFlow --> Method2["Method 2:\nSplit data carving"]
    WindowsFlow --> Method3["Method 3:\nBitmap extraction"]
    WindowsFlow --> Method4["Method 4:\nEncrypted PE detection"]
    
    Method1 -->|"PE pattern found"| Deobfuscate["Deobfuscation\n(Multiple methods)"]
    Method2 -->|"Split data found"| MergeCarve["Merge split data"]
    Method3 -->|"Bitmap found"| ExtractBitmap["Extract from bitmap"]
    Method4 -->|"Encrypted data found"| DecryptPE["Decrypt data"]
    
    Deobfuscate --> SaveFile["Save extracted file"]
    MergeCarve --> SaveFile
    ExtractBitmap --> SaveFile
    DecryptPE --> SaveFile
    
    AndroidFlow --> ExtractResources["Extract APK resources"]
    ExtractResources --> CategoryTable["Generate file category table"]
    ExtractResources --> InterestingFiles["Identify interesting files"]
    ExtractResources --> PatternMatch["Match suspicious patterns"]
    
    CategoryTable --> DisplayResults["Display analysis results"]
    InterestingFiles --> DisplayResults
    PatternMatch --> DisplayResults
    
    SaveFile --> End(["End"])
    DisplayResults --> End
    UnsupportedType --> End
```

Sources: [Modules/resourceChecker.py:690-706](), [Modules/resourceChecker.py:56-65]()

## Windows Resource Scanning

For Windows executable files, the Resource Checker employs four distinct methods to detect and extract hidden PE files:

### Method 1: Hidden PE Signature Scan via Strings

This method searches for potential obfuscated PE file headers (MZ signatures) using string pattern matching. When a potential pattern is found, it applies one of eight deobfuscation techniques to recover the original PE file.

| Pattern Example | Deobfuscation Method |
|-----------------|----------------------|
| `4D!5A!90` | replace and split characters |
| `4D5A9ZZZ` | double replace |
| `~~~9A5D4` | reverse and replace |
| `09}A5}D4` | reverse and double replace |
| `4D~5A~90O~` | triple replace |
| `300009A5D4` | simple reverse |
| `ABjAHUAZABvAHIAUAABAAEAIgAAAAAAbABsAGQAL` | base64 and reverse |
| `4D5A9ZZZZ3` | simple replace |

Sources: [Modules/resourceChecker.py:167-308](), [Modules/resourceChecker.py:310-426]()

### Method 2: Split Data Carving

This method identifies and merges split resource data that might contain hidden PE files. It looks for specific signature patterns and extracts data between them.

```
Resource Signatures Table:
- Quartz: Start: 74656d61, End: 905a4d
- Versa: Start: 65725078, End: f8afcfc0
- Zinc: Start: abf4dbbf, End: abf4dbbf
- Zar: Start: 4d5a90, End: 4d5a90
- Yar: Start: 051f6d91208e, End: 01ff35f8
- Xar: Start: f7934c0931, End: f7934c0931
```

Sources: [Modules/resourceChecker.py:438-537](), [Modules/resourceChecker.py:539-564]()

### Method 3: Bitmap Carver

This method extracts PE files hidden within bitmap image data. It locates bitmap headers, extracts the image, and then applies two different techniques to recover hidden PE files from the pixel data.

Sources: [Modules/resourceChecker.py:565-641]()

### Method 4: Encrypted Resource Detection

This method searches for encrypted PE files by looking for specific signatures, extracting the encrypted data, and applying decryption (using Triple DES in this implementation).

Sources: [Modules/resourceChecker.py:644-679]()

## Windows Deobfuscation Process

The Resource Checker includes multiple deobfuscation methods to handle various obfuscation techniques encountered in malware. The workflow for handling a detected obfuscated PE file is:

```mermaid
flowchart TD
    Start(["Obfuscated PE Detected"]) --> PatternRecognition["Identify obfuscation pattern"]
    PatternRecognition --> MethodSelection{"Select\ndeobfuscation\nmethod"}
    
    MethodSelection -->|"Pattern: 4D!5A!90"| Method1["Method 1:\nReplace and split"]
    MethodSelection -->|"Pattern: 4D5A9ZZZ"| Method2["Method 2:\nDouble replace"]
    MethodSelection -->|"Pattern: ~~~9A5D4"| Method3["Method 3:\nReverse and replace"]
    MethodSelection -->|"Pattern: 09}A5}D4"| Method4["Method 4:\nReverse and double replace"]
    MethodSelection -->|"Pattern: 4D~5A~90O~"| Method5["Method 5:\nTriple replace"]
    MethodSelection -->|"Pattern: 300009A5D4"| Method6["Method 6:\nSimple reverse"]
    MethodSelection -->|"Pattern: ABjAHUAZABvAHIAUAABAAEAIgAAAAAAbABsAGQAL"| Method7["Method 7:\nBase64 and reverse"]
    MethodSelection -->|"Pattern: 4D5A9ZZZZ3"| Method8["Method 8:\nSimple replace"]
    
    Method1 --> Sanitize["Sanitize buffer\n(remove unwanted chars)"]
    Method2 --> Sanitize
    Method3 --> Sanitize
    Method4 --> Sanitize
    Method5 --> Sanitize
    Method6 --> Sanitize
    Method7 -->|"Special handling"| SaveData["Save extracted PE file"]
    Method8 --> Sanitize
    
    Sanitize --> SaveData
    
    SaveData --> End(["End"])
```

Sources: [Modules/resourceChecker.py:310-438](), [Modules/resourceChecker.py:681-687]()

## Android Resource Scanning

For Android APK packages, the Resource Checker extracts and analyzes resources to identify potentially suspicious or malicious content.

### Process Overview

1. Parse APK contents to extract files
2. Categorize files by type and display a table of file types
3. Identify interesting files (like JSON, DEX, BIN, SH)
4. Analyze file contents for suspicious patterns

### Pattern Categories

The Android resource scanner looks for the following categories of suspicious patterns:

| Category | Description |
|----------|-------------|
| Presence of Tor | Patterns indicating Tor network usage |
| URLs | URL patterns that might indicate C&C servers |
| IP Addresses | IP address patterns for potential connections |

Sources: [Modules/resourceChecker.py:67-166](), [Systems/Android/detections.json:1-625]()

## Usage

The Resource Checker is automatically invoked when using the `--resource` flag with the Qu1cksc0pe tool:

```
python3 qu1cksc0pe.py --file <target_file> --resource
```

For Windows executables, it will attempt all four scanning methods in sequence:
1. Hidden PE signature scan via strings
2. Split data carving method
3. Bitmap extraction method
4. Encrypted PE detection

For Android APKs, it will perform the resource extraction and pattern matching analysis.

Sources: [Modules/resourceChecker.py:690-706]()

## Example Output

### Windows Resource Analysis

When analyzing a Windows executable, the Resource Checker might produce output like:

```
[*] Target OS: Windows

[*] Using Method 1: Hidden PE signature scan via strings
[*] Found potential embedded PE executable pattern: 4D!5A!90
[*] Attempting to deobfuscate PE file data. Please wait...
[*] Data saved into: qu1cksc0pe_carved_deobfuscated.exe

[*] Using Method 2: Detecting and merging split data
[*] Locating start offsets...
[*] Locating end offsets...
[!] There is no split data found!

[*] Using Method 3: Extract PE file from Bitmap data
[*] Found a valid Bitmap file on: 0x24a80 | Size: 307200
[*] Performing extraction. Please wait...
[*] Extraction was successful. Performing PE extraction...
[*] Hidden PE file found. Extracting...
[*] Data saved into: qu1cksc0pe_hidden_pe.exe

[*] Using Method 4: Locate and decrypt hidden PE file
[!] There is no encrypted PE pattern found!
```

### Android Resource Analysis

For Android APKs, the output would include tables showing file categorization and any suspicious patterns found:

```
[*] Target OS: Android

[*] Parsing file contents...

┌────────────┬────────────────────┐
│ File Type  │ File Name          │
├────────────┼────────────────────┤
│ Dalvik dex │ classes.dex        │
│ C++ source │ jni/shellcode.cpp  │
│ ELF        │ lib/armeabi/libinj │
├────────────┼────────────────────┤
│ data       │ assets/config.bin  │
└────────────┴────────────────────┘

┌───────────────────┐
│ Interesting Files │
├───────────────────┤
│ assets/config.json│
│ classes.dex       │
│ assets/payload.bin│
└───────────────────┘

* URLs *
┌──────────────────────────┬─────────────────────┐
│ Pattern                  │ File                 │
├──────────────────────────┼─────────────────────┤
│ https://malicious.com/c2 │ assets/config.json  │
└──────────────────────────┴─────────────────────┘

* Presence of Tor *
┌───────────┬────────────────────┐
│ Pattern   │ File               │
├───────────┼────────────────────┤
│ obfs4     │ assets/config.json │
└───────────┴────────────────────┘
```

Sources: [Modules/resourceChecker.py:124-165]()

## Conclusion

The Resource Checker provides powerful capabilities for discovering hidden or obfuscated malicious content in executables and application packages. By implementing multiple detection and extraction techniques, it can uncover resources that malware authors have attempted to conceal using various obfuscation methods.

Its integration with the Qu1cksc0pe malware analysis framework makes it a valuable tool for security researchers and malware analysts seeking to perform comprehensive analysis of potentially malicious files.

---

# Page: Domain Catcher and Language Detection

# Domain Catcher and Language Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/domainCatcher.py](Modules/domainCatcher.py)
- [Modules/languageDetect.py](Modules/languageDetect.py)

</details>



## Purpose and Scope

This documentation covers two utility modules in the Qu1cksc0pe malware analysis framework: the Domain Catcher and Language Detection tools. These modules provide complementary static analysis capabilities that help analysts identify network indicators and programming languages used in suspicious files.

- **Domain Catcher**: Extracts and identifies URLs, domains, IP addresses, API keys, and other network-related indicators from binary and text files.
- **Language Detection**: Identifies the programming language used to create an executable file by analyzing string patterns.

For other utility modules like hash scanning or packer detection, see [Hash Scanner](#5.1) and [Packer Analyzer](#5.5).

Sources: [Modules/domainCatcher.py:1-78](), [Modules/languageDetect.py:1-138]()

## Domain Catcher

### Overview

The Domain Catcher module extracts network indicators and sensitive strings from files using regular expression pattern matching. It is particularly useful for identifying command and control (C2) servers, embedded API keys, cryptocurrency wallets, and other network artifacts that may indicate malicious behavior.

```mermaid
flowchart TD
    subgraph "Domain Catcher Workflow"
        A["Input File"] --> B["Extract Strings\nusing 'strings' command"]
        B --> C["Apply Regular Expression Patterns"]
        C --> D["Match Patterns Against Extracted Strings"]
        D --> E["Display Categorized Results"]
    end
```

Sources: [Modules/domainCatcher.py:27-33](), [Modules/domainCatcher.py:60-77]()

### Supported Pattern Types

The Domain Catcher module can detect a wide range of string patterns, including:

| Category | Description | Pattern Example |
|----------|-------------|----------------|
| URLs | Standard HTTP/HTTPS URLs | `http[s]?://...` |
| IP Addresses | IPv4 addresses | `((25[0-5]\|2[0-4][0-9]\|...)\.){3}...` |
| AWS Keys | Amazon Web Services access keys | `(AKIA\|A3T\|AGPA...)...` |
| AWS S3 Buckets | Amazon S3 storage URLs | `//s3-[a-z0-9-]+\.amazonaws\.com/...` |
| Discord Resources | Discord attachments and tokens | `discordapp\.net\/attachments\...` |
| Cryptocurrency | Bitcoin and Monero wallet addresses | `^(bc1\|[13])[a-zA-HJ-NP-Z0-9]{25,39}$` |
| API Keys | Various service API keys | Google, Facebook, Heroku, etc. |
| Tor | Onion services | `([a-z2-7]{16}\|[a-z2-7]{56}).onion` |
| MAC Addresses | Network hardware identifiers | `([0-9A-Fa-f]{2}[:]){5}[0-9A-Fa-f]{2}...` |

Sources: [Modules/domainCatcher.py:39-58]()

### Implementation Details

The Domain Catcher module follows these steps:

1. Extract all strings from the target file using the `strings` command
2. For UTF-16 encoded strings (common in Windows executables), perform an additional extraction
3. Process each string against a predefined dictionary of regular expressions
4. Display any matches with their corresponding category

```mermaid
flowchart LR
    subgraph "RegexScanner Function"
        A["Extract All Strings"] --> B["Iterate Through\nRegex Dictionary"]
        B --> C{"Match Found?"}
        C -->|"Yes"| D["Display Match with Category"]
        C -->|"No"| E["Continue to Next String"]
        D --> E
        E --> F{"More Strings?"}
        F -->|"Yes"| C
        F -->|"No"| G["End Analysis"]
    end
```

Sources: [Modules/domainCatcher.py:60-77]()

## Language Detection

### Overview

The Language Detection module analyzes executables to determine the programming language used to create them. This is valuable for malware analysis as it can provide insights into the attacker's toolchain and potential capabilities or limitations of the malware.

```mermaid
flowchart TD
    subgraph "Language Detection Workflow"
        A["Input File"] --> B["Check if\nExecutable"]
        B -->|"Not Executable"| C["Exit with Error"]
        B -->|"Is Executable"| D["Extract Strings"]
        D --> E["Match Language\nSignature Patterns"]
        E --> F["Calculate Pattern\nOccurrences"]
        F --> G["Determine Probability\nfor Each Language"]
        G --> H["Display Results Table"]
    end
```

Sources: [Modules/languageDetect.py:82-116](), [Modules/languageDetect.py:134-138]()

### Supported Programming Languages

The Language Detection module can identify the following programming languages:

| Language | Key Indicators |
|----------|---------------|
| Golang | GODEBUG, runtime.goexit, .gopclntab, .go.buildinfo |
| Nim | echoBinSafe, nimFrame, stdlib_system.nim.c |
| Python | Py_BuildValue, Py_Initialize, libpython |
| Zig | ZIG_DEBUG_COLOR, __zig_probe_stack |
| C# | #GUID, mscoree.dll, System.Runtime |
| C++ | std::, libstdc++.so.6, GLIBCXX |
| C | __libc_start_main, GLIBC, libc.so.6 |
| Rust | rustc, cargo |

Sources: [Modules/languageDetect.py:46-79]()

### Implementation Details

The Language Detection module follows these steps:

1. Verify that the input file is an executable using the `puremagic` library
2. Extract all strings from the executable using the `strings` command
3. Scan for language-specific patterns in the extracted strings
4. Count occurrences of each pattern for each language
5. Calculate probability scores based on pattern matches
6. Present results in a tabular format with language, probability, and match counts

```mermaid
flowchart LR
    subgraph "LanguageDetect Function"
        A["Extract Strings"] --> B["Iterate Through\nLanguage Signatures"]
        B --> C{"Pattern Match?"}
        C -->|"Yes"| D["Increment Language\nOccurrence Counter"]
        C -->|"No"| E["Continue to\nNext Pattern"]
        D --> E
        E --> F{"More Patterns?"}
        F -->|"Yes"| C
        F -->|"No"| G["Calculate\nProbability Scores"]
        G --> H["Display\nResults Table"]
    end
```

Sources: [Modules/languageDetect.py:82-116]()

## Integration with Qu1cksc0pe

These modules integrate with the main Qu1cksc0pe system as optional analysis utilities that can be invoked through command-line flags or the interactive console.

```mermaid
flowchart TD
    subgraph "Qu1cksc0pe Integration"
        A["Main System\n(qu1cksc0pe.py)"] --> B{"Analysis Options"}
        B -->|"--domain"| C["Domain Catcher\n(domainCatcher.py)"]
        B -->|"Language\nDetection Option"| D["Language Detection\n(languageDetect.py)"]
        C --> E["Extract Network\nIndicators"]
        D --> F["Identify\nProgramming Language"]
        E --> G["Analysis Results"]
        F --> G
    end
```

Sources: [Modules/domainCatcher.py:1-77](), [Modules/languageDetect.py:1-138]()

## Technical Implementation

### Domain Catcher

The Domain Catcher module uses a regular expression dictionary (`regex_dict`) that contains a comprehensive set of pattern matchers for various network indicators and sensitive strings. The main function, `RegexScanner()`, iterates through these patterns and applies them to all strings extracted from the target file.

The string extraction process is platform-aware, with special handling for Windows, macOS, and Linux to ensure compatibility across different environments. For non-Windows platforms, the module performs an additional extraction for little-endian UTF-16 encoded strings (common in Windows executables).

Sources: [Modules/domainCatcher.py:27-33](), [Modules/domainCatcher.py:39-58](), [Modules/domainCatcher.py:60-77]()

### Language Detection

The Language Detection module uses a dictionary (`language_dict`) that maps programming languages to their signature patterns. Each language entry contains an array of patterns and an occurrence counter.

The main detection function, `LanguageDetect()`, scans for these patterns in the extracted strings and counts their occurrences. It then calculates a probability score for each language based on the relative frequency of its patterns compared to the total matches found.

Before performing language detection, the module verifies that the input file is an executable using the `ExecutableCheck()` function, which leverages the `puremagic` library to identify file types based on their magic numbers.

Sources: [Modules/languageDetect.py:46-79](), [Modules/languageDetect.py:82-116](), [Modules/languageDetect.py:119-132]()

## Limitations

- **Domain Catcher**: May produce false positives when detecting certain patterns, especially for common string formats like IP addresses or UUIDs that might be used for purposes other than network communication.

- **Language Detection**: Limited to detecting the supported languages and may not accurately identify heavily obfuscated executables or those compiled with uncommon toolchains. The probability calculation is based on simple pattern matching rather than more sophisticated analysis of code structure.

Sources: [Modules/languageDetect.py:116-116](), [Modules/domainCatcher.py:73-74]()

---

# Page: Signature Checker

# Signature Checker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/sigChecker.py](Modules/sigChecker.py)
- [Systems/Multiple/file_sigs.json](Systems/Multiple/file_sigs.json)
- [Systems/Windows/YaraRules_Windows/rusty_stealer.yara](Systems/Windows/YaraRules_Windows/rusty_stealer.yara)
- [Systems/Windows/dotnet_blacklisted_methods.txt](Systems/Windows/dotnet_blacklisted_methods.txt)
- [Systems/Windows/dotnet_malware_patterns.json](Systems/Windows/dotnet_malware_patterns.json)
- [Systems/Windows/windows_api_categories.json](Systems/Windows/windows_api_categories.json)

</details>



## Purpose and Scope

The Signature Checker is a utility module in Qu1cksc0pe that performs file signature (magic number) analysis and file carving operations. It identifies file types based on binary signatures and can detect and extract embedded executables from container files, making it valuable for malware analysis where malicious code may be hidden within benign files. This module also provides functionality to detect and repair corrupted Windows executable headers.

For related functionality concerning hashing, see [Hash Scanner](#5.1), and for resource analysis, see [Resource Checker](#5.2).

Sources: [Modules/sigChecker.py:1-230]()

## Features and Capabilities

The Signature Checker provides four primary capabilities:

1. **File Signature Analysis**: Identifies file types by matching binary patterns against a signature database
2. **Embedded Executable Detection**: Locates Windows PE and Linux ELF executables embedded within other files
3. **File Carving**: Extracts embedded executables from container files
4. **Corrupted Header Repair**: Detects and repairs corrupted Windows executable headers

The module can handle both small and large files, with specialized processing for files larger than 50MB.

Sources: [Modules/sigChecker.py:89-139](), [Modules/sigChecker.py:141-166]()

## Class Architecture

The Signature Checker is implemented as a single class with methods for each core functionality.

**Class Diagram for SignatureChecker**

```mermaid
classDiagram
    class SignatureChecker {
        +target_file: string
        +target_file_size: int
        +getbins: file_handle
        +getbins_buffer: bytes
        +__init__(target_file)
        +signature_checker()
        +search_possible_corrupt_mz_headers()
        +file_carver_for_windows_executables(offset_array)
        +file_carver_for_elf_executables(offset_array)
        +pumped_file_carver()
        +parse_pe_size(pe_data)
    }
    note for SignatureChecker "Handles file signature analysis and carving"
```

Sources: [Modules/sigChecker.py:53-226]()

## Workflow and Operation

The Signature Checker follows a specific workflow depending on the file size and detected signatures:

**Signature Checker Workflow**

```mermaid
flowchart TD
    Start([Start]) --> FileSize{File Size?}
    FileSize -->|< 50MB| LoadFile["Load entire file\ninto memory"]
    FileSize -->|≥ 50MB| UseMMAP["Use memory-mapped\nprocessing (pumped_file_carver)"]
    
    LoadFile --> SigCheck["signature_checker():\nScan for file signatures"]
    SigCheck --> ReportSigs["Report detected\nfile signatures"]
    
    ReportSigs --> CheckExecutables{Found embedded\nexecutables?}
    CheckExecutables -->|Yes| UserPrompt{"User confirms\nextraction?"}
    UserPrompt -->|Yes| ExtractFiles["Extract embedded files\n(Windows PE or Linux ELF)"]
    UserPrompt -->|No| CheckCorrupt
    CheckExecutables -->|No| CheckCorrupt
    
    UseMMAP --> FindMZ["Find MZ signatures\nin large file"]
    FindMZ --> DetectPE["Detect PE files\nand calculate sizes"]
    DetectPE --> ExtractLarge["Extract detected\nexecutables"]
    ExtractLarge --> Exit
    
    CheckCorrupt["search_possible_corrupt_mz_headers():\nScan for corrupted headers"] 
    CheckCorrupt --> FoundCorrupt{Found corrupted\nheaders?}
    FoundCorrupt -->|Yes| FixHeaders["Fix headers and\nsave modified file"]
    FoundCorrupt -->|No| NoAction["Report no corrupted\nheaders found"]
    
    FixHeaders --> Exit
    NoAction --> Exit
    ExtractFiles --> Exit
    
    Exit([End])
```

Sources: [Modules/sigChecker.py:89-139](), [Modules/sigChecker.py:167-206]()

## Technical Implementation

### Initialization

The `SignatureChecker` class is initialized with a target file path. The initialization process handles files differently based on their size:

```python
def __init__(self, target_file):
    self.target_file = target_file
    self.target_file_size = os.path.getsize(self.target_file)
    if self.target_file_size < 52428800:  # Less than 50MB
        self.getbins = open(self.target_file, "rb")
        self.getbins_buffer = open(self.target_file, "rb").read()
    else:
        # Use memory-mapped approach for large files
        self.pumped_file_carver()
```

For files under 50MB, the entire file is loaded into memory. For larger files, the class uses memory mapping through the `pumped_file_carver()` method to efficiently process the file.

Sources: [Modules/sigChecker.py:54-62]()

### File Signature Analysis

The signature analysis is performed by the `signature_checker()` method, which uses a JSON database of known file signatures to identify file types:

**File Signature Analysis Process**

```mermaid
flowchart LR
    Target["Target File"] --> ReadSignatures["Load signature database\nfrom file_sigs.json"]
    ReadSignatures --> ScanPatterns["Scan target file for\nsignature patterns"]
    ScanPatterns --> DisplayResults["Display detected\nfile types and offsets"]
    ScanPatterns --> FindEmbedded["Identify embedded\nexecutables"]
    FindEmbedded --> |"Windows PE (MZ)"| RecordMZ["Record MZ signature\noffsets"]
    FindEmbedded --> |"Linux ELF"| RecordELF["Record ELF signature\noffsets"]
    RecordMZ --> ExtractOption["Offer extraction\noption to user"]
    RecordELF --> ExtractOption
```

The signature database (`file_sigs.json`) contains patterns for various file types, including:

| File Type | Hex Pattern | ASCII Representation |
|-----------|-------------|----------------------|
| Windows Executable | 4D5A9000 | MZ.. |
| ELF Executable | 7f454c4602010100 | .ELF.... |
| PDF Document | 255044462d | %PDF- |
| ZIP Archive | 504B0304 | PK.. |
| And many others... | | |

Sources: [Modules/sigChecker.py:89-139](), [Systems/Multiple/file_sigs.json:1-88]()

### File Carving

File carving is implemented differently for different executable types:

1. **Windows PE Files** - Uses the `pefile` library to parse and extract the executable
2. **Linux ELF Files** - Uses the `lief` library for parsing and extraction

For large files, a specialized memory-mapped approach is used:

**Memory-Mapped File Carving Process**

```mermaid
flowchart TD
    OpenFile["Open large target file"] --> CreateMMap["Create memory-mapped file object"]
    CreateMMap --> FindPatterns["Find all MZ signature patterns"]
    FindPatterns --> ProcessPatterns["Process each pattern location"]
    ProcessPatterns --> CheckValid["Check if valid PE file\nby parsing header"]
    CheckValid --> |Valid| ExtractExec["Extract executable using\npefile library"]
    CheckValid --> |Invalid| NextPattern["Process next pattern"]
    ExtractExec --> WriteFile["Write extracted file to disk"]
```

Sources: [Modules/sigChecker.py:64-88](), [Modules/sigChecker.py:167-206](), [Modules/sigChecker.py:218-224]()

### Corrupted Header Detection and Repair

The module can detect and repair corrupted Windows executable headers using the `search_possible_corrupt_mz_headers()` method:

```python
def search_possible_corrupt_mz_headers(self):
    # Look for MZ headers (4D5A) that might be corrupted
    POSSIBLE_HEADER = "4D5A"  # Just the MZ part of the header
    
    # Find all potential MZ headers at 512-byte aligned offsets
    mz_offsets = []
    find = re.finditer(binascii.unhexlify(POSSIBLE_HEADER), self.getbins_buffer)
    for pos in find:
        if pos.start() % 512 == 0:  # Check if the header is aligned
            mz_offsets.append(pos.start())
    
    # Check each potential header for corruption
    corrupted = 0
    for offset in mz_offsets:
        if self.getbins_buffer[offset+2:offset+4] != b"\x90\x00":
            # Fix the corrupted header
            new_buffer = self.getbins_buffer[:offset+2] + b"\x90\x00" + self.getbins_buffer[offset+4:]
            corrupted += 1
    
    # If corrupted headers were found, save the fixed file
    if corrupted > 0:
        with open("fixed_corrupted_headers.exe", "wb") as fx:
            fx.write(new_buffer)
```

This method specifically looks for the MZ signature (4D5A in hex) at 512-byte aligned offsets and checks if the following bytes match the expected pattern for a valid DOS header. If not, it repairs the header by inserting the correct bytes.

Sources: [Modules/sigChecker.py:141-166]()

## Integration with Qu1cksc0pe

The Signature Checker is designed to be used as an optional analysis module within the Qu1cksc0pe framework:

**Signature Checker in Qu1cksc0pe Architecture**

```mermaid
flowchart TB
    subgraph "Qu1cksc0pe Main System"
        Main["qu1cksc0pe.py"]
        CLI["Command Line Options"]
    end
    
    subgraph "File Type Analysis"
        FileType["File Type Detection"]
        FileAnalyzers["File Type-Specific Analyzers"]
    end
    
    subgraph "Utility Modules"
        HashScanner["Hash Scanner"]
        ResourceChecker["Resource Checker"]
        SigChecker["Signature Checker"]
        DomainCatcher["Domain Catcher"]
        PackerAnalyzer["Packer Analyzer"]
        VTWrapper["VirusTotal Integration"]
    end
    
    Main --> CLI
    CLI -->|"--sigcheck option"| SigChecker
    Main --> FileType
    FileType --> FileAnalyzers
    
    SigChecker --> |"Provides file type info"| FileType
    SigChecker --> |"Extracts embedded files"| Main
    SigChecker --> |"Uses"| SignatureDB["File Signature Database\n(file_sigs.json)"]
```

When invoked with the `--sigcheck` flag, Qu1cksc0pe runs the signature checking module against the target file. The results can help identify hidden or misrepresented files and extract embedded executables for further analysis.

Sources: [Modules/sigChecker.py:226-230]()

## Usage

To use the Signature Checker, run Qu1cksc0pe with the `--sigcheck` option:

```
python3 qu1cksc0pe.py --file malware_sample.bin --sigcheck
```

The module will:

1. Analyze the file for known signatures
2. Display a table of detected file types and their offsets
3. If embedded executables are found, offer to extract them
4. Check for corrupted Windows executable headers and offer to fix them

Extracted files are saved with names like `qu1cksc0pe_carved-<offset>.bin` for Windows executables and `qu1cksc0pe_carved_ELF-<offset>.bin` for Linux ELF executables.

Sources: [Modules/sigChecker.py:226-230]()

## Performance Considerations

The Signature Checker uses different approaches based on file size:

- **Small files (<50MB)**: The entire file is loaded into memory for faster processing
- **Large files (≥50MB)**: Memory mapping is used to efficiently process the file without loading it entirely into memory

This dual approach ensures that the module can handle files of various sizes efficiently, including large container files that might contain embedded malware.

Sources: [Modules/sigChecker.py:54-62](), [Modules/sigChecker.py:167-206]()

---

# Page: Packer Analyzer

# Packer Analyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/VTwrapper.py](Modules/VTwrapper.py)
- [Modules/packerAnalyzer.py](Modules/packerAnalyzer.py)

</details>



The Packer Analyzer is a utility module within Qu1cksc0pe designed to detect if executable files have been compressed, encrypted, or obfuscated using various packing tools. Packing is a technique commonly employed by malware authors to evade antivirus detection and complicate reverse engineering efforts. The module supports both signature-based detection and YARA rule-based detection methods to identify a wide range of packers.

## Overview

The Packer Analyzer can operate in two modes:
1. Single file analysis - analyzes a specific file for signs of packing
2. Multiple file analysis - scans all files in a specified directory

For each analysis, the module performs:
- String-based signature matching to identify common packers
- YARA rule-based scanning for more sophisticated detection

Sources: [Modules/packerAnalyzer.py:38-42](), [Modules/packerAnalyzer.py:45-112]()

## System Architecture

The following diagram illustrates how the Packer Analyzer fits into the Qu1cksc0pe system architecture:

```mermaid
flowchart TD
    User([User]) --> CLI["qu1cksc0pe.py CLI Interface"]
    CLI -->|"--packer option"| PackerAnalyzer["packerAnalyzer.py"]
    
    subgraph "Packer Analyzer Module"
        PackerAnalyzer --> SingleMode["Analyzer() Function"]
        PackerAnalyzer --> MultiMode["MultiAnalyzer() Function"]
        
        SingleMode --> SignatureDetection["String-based Detection<br>file_sigs Dictionary"]
        SingleMode --> YaraDetection["YARA Rule-based Detection<br>YaraBased() Function"]
        
        MultiMode --> DirectoryScanning["Directory Scanning<br>Iterates Through Files"]
        DirectoryScanning --> SignatureDetection
    end
    
    SignatureDetection --> Results["Analysis Results"]
    YaraDetection --> Results
```

Sources: [Modules/packerAnalyzer.py:38-112](), [Modules/packerAnalyzer.py:114-153](), [Modules/packerAnalyzer.py:155-168]()

## Detection Methods

The module employs two primary detection methods:

### 1. Signature-based Detection

Signature-based detection looks for specific strings commonly found in packed files. These signatures are defined in the `file_sigs` dictionary:

```mermaid
flowchart LR
    FileInput["Target File"] --> ReadBytes["Read File as Binary"]
    ReadBytes --> StringSearch["Search for Signature Strings"]
    StringSearch --> ResultsTable["Generate Results Table"]
    
    subgraph "file_sigs Dictionary"
        Signatures["
        UPX: 'UPX0'
        AsPack: '.aspack'
        ConfuserEx: 'ConfuserEx v0.6.0'
        UPX: 'UPX!'
        Confuser: 'Confuser v1.9.0.0'
        PEtite: 'petite'
        MPRESS_1: 'MPRESS1'
        MPRESS_2: 'MPRESS2H'
        "]
    end
    
    Signatures --> StringSearch
```

Sources: [Modules/packerAnalyzer.py:40-42](), [Modules/packerAnalyzer.py:98-109]()

### 2. YARA Rule-based Detection

YARA rule-based detection uses predefined YARA rules from the `Systems/Multiple/Packer_Rules/` directory to identify more complex packing patterns:

```mermaid
flowchart TD
    TargetFile["Target File"] --> YaraBased["YaraBased() Function"]
    YaraBased --> LoadRules["Load YARA Rules from<br>Packer_Rules Directory"]
    LoadRules --> CompileRules["Compile YARA Rules"]
    CompileRules --> MatchRules["Match Rules Against Target"]
    MatchRules --> |"Match Found"| DisplayResults["Display Match Results<br>including Offsets and Matched Data"]
    MatchRules --> |"No Match"| NoMatch["Display No Match Message"]
```

Sources: [Modules/packerAnalyzer.py:45-80]()

## Supported Packers

The module can detect the following common packers through signature-based detection:

| Packer | Signature |
|--------|-----------|
| UPX | 'UPX0', 'UPX!' |
| AsPack | '.aspack' |
| ConfuserEx | 'ConfuserEx v0.6.0' |
| Confuser | 'Confuser v1.9.0.0' |
| PEtite | 'petite' |
| MPRESS | 'MPRESS1', 'MPRESS2H' |

Additionally, the module supports detection of many other packers through YARA rules in the `Systems/Multiple/Packer_Rules/` directory.

Sources: [Modules/packerAnalyzer.py:40-42]()

## Usage

The Packer Analyzer can be invoked through Qu1cksc0pe's CLI using the following command-line options:

### Single File Analysis

```
python3 qu1cksc0pe.py --packer --file <path_to_file>
```

This command internally calls the Packer Analyzer module with `--single` option, which triggers the `Analyzer()` function.

### Multiple File Analysis (Directory Scanning)

```
python3 qu1cksc0pe.py --packer --directory <path_to_directory>
```

This command internally calls the Packer Analyzer module with `--multiscan` option, which triggers the `MultiAnalyzer()` function.

Sources: [Modules/packerAnalyzer.py:155-168]()

## Output Format

The Packer Analyzer produces results in a tabular format:

1. For signature-based detection:
   - Table showing detected packer signatures and their corresponding packer types

2. For YARA rule-based detection:
   - Rule name
   - Table showing the offset and matched string/byte for each match

Sources: [Modules/packerAnalyzer.py:69-76](), [Modules/packerAnalyzer.py:94-109]()

## Error Handling

The module includes error handling for common issues:
- File access errors
- YARA rule compilation errors
- Program termination errors

The module uses the `rich` library for formatted console output and `tqdm` for progress bars during multiple file analysis.

Sources: [Modules/packerAnalyzer.py:7-23](), [Modules/packerAnalyzer.py:84-91](), [Modules/packerAnalyzer.py:158-166]()

## Implementation Details

The Packer Analyzer module consists of three main functions:

1. `Analyzer()` - Handles single file analysis
2. `MultiAnalyzer()` - Handles multiple file analysis (directory scanning)
3. `YaraBased()` - Performs YARA rule-based detection

The module determines the appropriate path separator based on the operating system to ensure cross-platform compatibility.

Sources: [Modules/packerAnalyzer.py:25-28](), [Modules/packerAnalyzer.py:83](), [Modules/packerAnalyzer.py:114](), [Modules/packerAnalyzer.py:45]()

## Integration with Other Modules

The Packer Analyzer is a standalone utility module that can be used as part of a comprehensive analysis workflow in Qu1cksc0pe. It complements other analysis modules such as the Static Analyzers (see [Windows Executable Analysis](#3.1), [Android APK Analysis](#3.2)) by providing specific information about binary obfuscation techniques.

---

# Page: VirusTotal Integration

# VirusTotal Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/VTwrapper.py](Modules/VTwrapper.py)
- [Modules/packerAnalyzer.py](Modules/packerAnalyzer.py)

</details>



This document describes the VirusTotal integration capabilities in Qu1cksc0pe, which leverages the VirusTotal API to enhance malware analysis with external threat intelligence data. The integration allows users to submit file hashes to VirusTotal and retrieve comprehensive detection results from multiple antivirus engines.

## Overview

The VirusTotal integration is implemented through the `VTwrapper.py` module, which acts as a wrapper for the VirusTotal API v3. This module allows Qu1cksc0pe to query VirusTotal's database for information about potentially malicious files without needing to upload the files themselves.

```mermaid
flowchart TD
    subgraph "Qu1cksc0pe System"
        Main["qu1cksc0pe.py"]
        Main -->|"--vtFile option"| VTWrapper["VTwrapper.py"]
        VTWrapper --> Hasher["Hasher()"]
        VTWrapper --> DoRequest["DoRequest()"]
        VTWrapper --> ReportParser["ReportParser()"]
    end
    
    subgraph "External Services"
        VT["VirusTotal API v3"]
    end
    
    Hasher -->|"Calculate MD5"| DoRequest
    DoRequest -->|"API Request"| VT
    VT -->|"JSON Response"| DoRequest
    DoRequest -->|"Response Data"| ReportParser
```

Sources: [Modules/VTwrapper.py:1-200]()

## Working Process

The VirusTotal integration follows a straightforward workflow:

1. Calculate the MD5 hash of the target file
2. Submit the hash to the VirusTotal API
3. Parse the returned scan results
4. Display formatted results in multiple categories

```mermaid
sequenceDiagram
    participant User
    participant Main as "qu1cksc0pe.py"
    participant VT as "VTwrapper.py"
    participant API as "VirusTotal API"
    
    User->>Main: Invoke with --vtFile option
    Main->>VT: Execute with API key and target file
    VT->>VT: Calculate MD5 hash (Hasher)
    VT->>API: Send hash request (DoRequest)
    API->>VT: Return scan results
    VT->>VT: Parse report (ReportParser)
    VT->>User: Display formatted results
```

Sources: [Modules/VTwrapper.py:51-54](), [Modules/VTwrapper.py:56-65](), [Modules/VTwrapper.py:68-196]()

## Key Functions

The `VTwrapper.py` module contains three main functions:

1. **Hasher**: Calculates the MD5 hash of the target file
2. **DoRequest**: Sends an API request to VirusTotal with the file's hash
3. **ReportParser**: Parses and displays the API response data

### Hasher Function

The `Hasher` function takes a file path as input and returns the MD5 hash of the file's contents.

Sources: [Modules/VTwrapper.py:51-54]()

### DoRequest Function

The `DoRequest` function:
- Takes a file path as input
- Gets the file's MD5 hash by calling the `Hasher` function
- Creates an HTTP request with the API key in the headers
- Sends the request to the VirusTotal API
- Returns the JSON response if successful, or None if unsuccessful

Sources: [Modules/VTwrapper.py:56-65]()

### ReportParser Function

The `ReportParser` function is the most complex, handling the parsing and display of multiple data types:

- Threat categories and their prevalence
- Potential threat labels
- Detection results from various antivirus engines
- CrowdSourced IDS reports with network behavior information

Sources: [Modules/VTwrapper.py:68-196]()

## Data Output Format

The VirusTotal integration provides output in several structured tables:

### 1. Threat Categories Table

| Threat Categories | Count |
|-------------------|-------|
| Category 1        | X     |
| Category 2        | Y     |
| ...               | ...   |

### 2. Threat Names Table

| Threat Names | Count |
|--------------|-------|
| Name 1       | X     |
| Name 2       | Y     |
| ...          | ...   |

### 3. Antivirus Detection Table

| Detected By | Results  |
|-------------|----------|
| AV Engine 1 | Threat X |
| AV Engine 2 | Threat Y |
| ...         | ...      |

### 4. CrowdSourced IDS Reports Table

| Alert # | SRC IP | SRC Port | DST IP | DST Port | Alert Severity | Rule Category | Rule Source |
|---------|--------|----------|--------|----------|----------------|---------------|-------------|
| 1       | IP1    | Port1    | IP2    | Port2    | Level          | Category      | Source      |
| ...     | ...    | ...      | ...    | ...      | ...            | ...           | ...         |

Sources: [Modules/VTwrapper.py:73-100](), [Modules/VTwrapper.py:103-116](), [Modules/VTwrapper.py:121-191]()

## Data Flow Diagram

The following diagram illustrates the data flow through the VirusTotal integration:

```mermaid
flowchart LR
    subgraph "Input"
        TargetFile["Target File"]
        APIKey["VirusTotal API Key"]
    end
    
    subgraph "Processing"
        Hash["MD5 Hash Calculation (Hasher)"]
        Request["API Request Formation (DoRequest)"]
        Parser["Result Parsing (ReportParser)"]
    end
    
    subgraph "Output Categories"
        ThreatCat["Threat Categories"]
        ThreatNames["Threat Names"]
        Detection["AV Detection Results"]
        IDS["CrowdSourced IDS Reports"]
    end
    
    TargetFile --> Hash
    APIKey --> Request
    Hash --> Request
    Request --> VT["VirusTotal API"]
    VT --> Response["JSON Response"]
    Response --> Parser
    Parser --> ThreatCat
    Parser --> ThreatNames
    Parser --> Detection
    Parser --> IDS
```

Sources: [Modules/VTwrapper.py:199-200]()

## Requirements and Usage

To use the VirusTotal integration:

1. Obtain a VirusTotal API key from [VirusTotal](https://www.virustotal.com/)
2. Run the Qu1cksc0pe tool with the `--vtFile` option

The module requires the following Python dependencies:
- `rich` for formatted table output
- `requests` for HTTP API communication
- `hashlib` for MD5 calculation

Sources: [Modules/VTwrapper.py:3-15]()

## Antivirus Engine Coverage

The module specifically checks for results from an extensive list of antivirus engines defined in the `avArray` variable. This includes major vendors such as:

- Avast
- BitDefender
- ClamAV
- ESET-NOD32
- Kaspersky
- McAfee
- Microsoft
- Symantec
- And many others (70+ engines total)

Sources: [Modules/VTwrapper.py:32-47]()

## Limitations

- Only uses MD5 hash for VirusTotal queries (not SHA-1 or SHA-256)
- Requires a valid VirusTotal API key
- Subject to VirusTotal API rate limitations
- Only retrieves existing scan results; does not upload files for new analysis
- Reports "Nothing found harmful" if the file has no detections or hasn't been scanned before

Sources: [Modules/VTwrapper.py:114-115](), [Modules/VTwrapper.py:196]()

---

# Page: Developer Guide

# Developer Guide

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



This guide provides comprehensive information for developers who want to extend, modify, or contribute to the Qu1cksc0pe malware analysis system. It covers the technical architecture, module development guidelines, and integration methods for creating new analysis capabilities.

For user documentation on how to use Qu1cksc0pe, see [Usage](#1.2). For installation instructions, see [Installation and Setup](#1.1).

## Core Architecture for Developers

Qu1cksc0pe employs a modular architecture organized around specialized analyzers for different file types. The system dispatches analysis tasks to appropriate modules based on file type detection.

```mermaid
flowchart TB
    subgraph "Core System"
        main["qu1cksc0pe.py
        Main Controller"]
        
        filedet["File Type Detection
        puremagic/magic_file()"]
        
        modexec["Module Execution 
        execute_module()"]
    end
    
    subgraph "Static Analyzers"
        winana["windows_static_analyzer.py
        Windows PE Analysis"]
        
        linana["linux_static_analyzer.py
        Linux ELF Analysis"]
        
        apkana["apkAnalyzer.py
        Android APK Analysis"]
        
        docana["document_analyzer.py
        Document Analysis"]
        
        others["Other File Type
        Analyzers"]
    end
    
    subgraph "Utility Modules"
        hashscan["hashScanner.py
        Hash-based Detection"]
        
        yarascan["YARA Rule Scanning
        Multiple Modules"]
        
        domainscan["domainCatcher.py
        Domain/URL Extraction"]
        
        othutils["Other Utility
        Functions"]
    end
    
    main --> filedet
    filedet --> modexec
    modexec --> winana
    modexec --> linana
    modexec --> apkana
    modexec --> docana
    modexec --> others
    modexec --> hashscan
    modexec --> yarascan
    modexec --> domainscan
    modexec --> othutils
```

Sources: [qu1cksc0pe.py:138-199](), [qu1cksc0pe.py:94-104]()

### Module Execution Flow

Qu1cksc0pe uses a core dispatcher in the main script to route analysis based on file type. When extending the system, understanding this flow is essential:

```mermaid
sequenceDiagram
    participant User
    participant Main as "qu1cksc0pe.py"
    participant FileDetect as "File Type Detection"
    participant ModuleExec as "execute_module()"
    participant Analyzer as "Specific Analyzer Module"
    
    User->>Main: Invokes with arguments
    Main->>FileDetect: Detect file type
    FileDetect-->>Main: Return file type
    Main->>ModuleExec: Call with target module
    ModuleExec->>Analyzer: Execute module code
    Analyzer-->>User: Display analysis results
```

Sources: [qu1cksc0pe.py:385-397](), [qu1cksc0pe.py:202-377]()

## Adding New Analysis Modules

To extend Qu1cksc0pe with a new analysis module, follow these guidelines to maintain consistency with the existing architecture.

### Module Structure Template

New analyzer modules should follow this general structure:

1. Import required libraries
2. Set up color codes and standardized labels
3. Parse arguments passed from the main script
4. Implement an analyzer class with appropriate methods
5. Implement reporting functionality

```mermaid
classDiagram
    class BaseAnalyzerModule {
        +__init__(target_file)
        +analyze()
        +report_writer(target_os, report_object)
        +yara_rule_scanner(filename, report_object)
    }
    
    class NewFileTypeAnalyzer {
        +__init__(target_file)
        +analyze_specific_structures()
        +extract_features()
        +detect_suspicious_patterns()
        +categorize_findings()
        +generate_report()
    }
    
    BaseAnalyzerModule <|-- NewFileTypeAnalyzer
```

Sources: [Modules/apkAnalyzer.py:109-135](), [Modules/windows_static_analyzer.py:138-168]()

### Integration with the Main System

After creating your analyzer module, you need to integrate it with the main system by:

1. Adding file type detection in the `BasicAnalyzer` function in `qu1cksc0pe.py`
2. Creating a command-line argument in the `ARG_NAMES_TO_KWARG_OPTS` dictionary if needed
3. Implementing argument handling in the `Qu1cksc0pe` function

#### Adding File Type Detection

To add a new file type detector to the system, modify the `BasicAnalyzer` function by adding a new condition:

```
# Example of adding a new file type detection (pseudocode)
elif "YourFileType" in fileType:
    print(f"{infoS} Target Type: [bold green]YourFileType[white]\n")
    execute_module(f"your_analyzer.py \"{analyzeFile}\" {args.report}")
```

Sources: [qu1cksc0pe.py:138-199]()

#### Adding Command Line Arguments

To add a new command-line option, add an entry to the `ARG_NAMES_TO_KWARG_OPTS` dictionary:

```
# Example of adding a new argument (pseudocode)
"your_option": {"help": "Your option description.", "action": "store_true"}
```

Sources: [qu1cksc0pe.py:109-129]()

## YARA Rules Integration

YARA rules are a powerful component of Qu1cksc0pe's detection capabilities. Understanding how to add and manage rules is essential for extending the system's analysis abilities.

### YARA Rule Structure

Rules should follow standard YARA syntax and be organized in appropriate directories based on the target platform:

```
Systems/
    Windows/
        YaraRules_Windows/
            win.lumma_auto.yar
            ...
    Android/
        YaraRules_Android/
            ...
    Linux/
        YaraRules_Linux/
            ...
```

Sources: [Systems/Windows/YaraRules_Windows/win.lumma_auto.yar:1-169]()

### YARA Rule Integration Process

```mermaid
flowchart LR
    subgraph "Rule Development"
        create["Create YARA Rule"]
        test["Test on Samples"]
        refine["Refine and Optimize"]
    end
    
    subgraph "Integration"
        place["Place in Appropriate
        Directory"]
        config["Update Configuration
        If Needed"]
    end
    
    subgraph "Usage"
        scan["Rule Applied During
        File Analysis"]
        match["Matches Included
        in Reports"]
    end
    
    create --> test
    test --> refine
    refine -->|When ready| place
    place --> config
    config --> scan
    scan --> match
```

Sources: [Modules/windows_static_analyzer.py:534-572](), [Modules/apkAnalyzer.py:148-190]()

### Implementing YARA Rule Scanning

When implementing YARA rule scanning in a new analyzer module, follow this pattern:

```python
def yara_rule_scanner(self, filename, report_object):
    yara_match_indicator = 0
    finalpath = f"{sc0pe_path}{path_seperator}{self.rule_path}"
    allRules = os.listdir(finalpath)
    
    # Array for holding matched rules
    yara_matches = []
    for rul in allRules:
        try:
            rules = yara.compile(f"{finalpath}{rul}")
            tempmatch = rules.match(filename)
            if tempmatch != []:
                # Process matches
                # Add to report object
        except:
            continue

    # Format and print results
```

Sources: [Modules/windows_static_analyzer.py:534-572]()

## System Configuration

Qu1cksc0pe uses configuration files to manage paths, settings, and module-specific options. Understanding this structure is important for developers.

### Configuration File Organization

```mermaid
flowchart TD
    subgraph "Configuration Structure"
        main["Main Configuration
        /etc/qu1cksc0pe.conf"]
        
        subsys["Subsystem Configs
        Systems/*/config_files"]
        
        analyzer["Analyzer-Specific Configs
        Systems/*/module_name.conf"]
    end
    
    main --> subsys
    subsys --> analyzer
    
    subgraph "Usage"
        parse["ConfigParser
        Read Config Files"]
        
        apply["Apply Settings to
        Module Behavior"]
    end
    
    analyzer --> parse
    parse --> apply
```

Sources: [qu1cksc0pe.py:69-91](), [Modules/apkAnalyzer.py:105-112]()

### Configuration Parameters

Configuration files use the INI format with sections and key-value pairs. Example configuration parameters:

| Section | Key | Purpose |
|---------|-----|---------|
| Qu1cksc0pe_PATH | sc0pe | Stores installation path |
| Rule_PATH | rulepath | Path to YARA rules |
| Decompiler | decompiler | Path to decompiler (e.g., JADX) |

Sources: [qu1cksc0pe.py:72-74](), [Modules/apkAnalyzer.py:112-113]()

## Module Communication and Data Flow

Understanding how data flows between modules is essential for developing extensions that integrate well with the existing system.

```mermaid
flowchart TD
    subgraph "Data Flow"
        main["Main Controller
        qu1cksc0pe.py"]
        
        analyzer["Analyzer Module
        e.g., windows_static_analyzer.py"]
        
        utilmod["Utility Module
        e.g., hashScanner.py"]
        
        report["Report Generation
        JSON Format"]
    end
    
    main -->|"File Path, Args"| analyzer
    main -->|"Options, Paths"| utilmod
    analyzer -->|"Analysis Data"| report
    utilmod -->|"Extracted Info"| analyzer
    
    subgraph "Communication Methods"
        cmd["Command-Line Arguments"]
        tempf["Temporary Files"]
        jsonout["JSON Output"]
    end
    
    main --- cmd
    analyzer --- tempf
    analyzer --- jsonout
```

Sources: [qu1cksc0pe.py:201-377](), [Modules/windows_static_analyzer.py:574-577]()

## Developing Analyzer Classes

Analyzer classes form the backbone of Qu1cksc0pe's analysis capabilities. Here's a guide to developing effective analyzer classes:

### Standard Class Structure

```mermaid
classDiagram
    class WindowsAnalyzer {
        +__init__(target_file)
        +gather_windows_imports_and_exports()
        +api_categorizer()
        +dictcateg_parser()
        +dll_files()
        +gather_timestamp()
        +scan_for_special_artifacts()
        +yara_rule_scanner()
        +report_writer()
    }
    
    class APKAnalyzer {
        +__init__(target_file)
        +report_writer()
        +recursive_dir_scan()
        +yara_rule_scanner()
        +MultiYaraScanner()
        +ScanSource()
        +Get_IP_URL()
        +Analyzer()
    }
    
    WindowsAnalyzer -- "Windows PE Files"
    APKAnalyzer -- "Android APK Files"
```

Sources: [Modules/windows_static_analyzer.py:138-732](), [Modules/apkAnalyzer.py:109-607]()

### Key Implementation Patterns

1. **Initialization with target file:**
   ```python
   def __init__(self, target_file):
       self.target_file = target_file
       # Setup paths, load configurations
       # Initialize data structures
   ```

2. **Analysis methods:**
   ```python
   def analyze_specific_feature(self):
       # Implement analysis logic
       # Update report structures
       # Print results
   ```

3. **Report generation:**
   ```python
   def report_writer(self, target_os, report_object):
       with open(f"sc0pe_{target_os}_report.json", "w") as rp_file:
           json.dump(report_object, rp_file, indent=4)
       print(f"\n>>> Report file saved into: sc0pe_{target_os}_report.json\n")
   ```

Sources: [Modules/windows_static_analyzer.py:574-577](), [Modules/apkAnalyzer.py:136-139]()

## Dependencies Management

Qu1cksc0pe relies on numerous Python packages and external tools. When developing extensions, be mindful of these dependencies.

### Python Dependencies

Key Python dependencies from requirements.txt:

| Package | Purpose |
|---------|---------|
| puremagic | File type detection |
| python-magic | File content inspection |
| androguard | Android APK analysis |
| rich | Terminal formatting and tables |
| yara-python | YARA rule scanning |
| pefile | PE file analysis |
| lief | Binary format parsing |
| frida-tools | Dynamic analysis |
| vivisect | Binary analysis |
| psutil | Process monitoring |

Sources: [requirements.txt:1-29]()

### External Tool Dependencies

| Tool | Purpose | Used By |
|------|---------|---------|
| strings | Extract text from binaries | Multiple analyzers |
| jadx | Decompile Android APK files | apkAnalyzer.py |
| mono | .NET binary analysis | windows_static_analyzer.py |

Sources: [qu1cksc0pe.py:209-210](), [Modules/apkAnalyzer.py:112-113]()

## Testing and Debugging

When developing new modules or extensions, follow these testing approaches:

1. **Incremental Testing:** Test individual components before integration
2. **Sample Files:** Maintain a collection of sample files for testing different scenarios
3. **Verbose Output:** Use rich printing for detailed debugging information
4. **Exception Handling:** Implement proper error handling to prevent crashes

```python
# Example error handling pattern
try:
    # Your analysis code
except Exception as e:
    print(f"{errorS} An error occurred: {e}")
    # Continue with alternative approach or graceful failure
```

Sources: [Modules/apkAnalyzer.py:215-215](), [Modules/windows_static_analyzer.py:700-702]()

## Conclusion

This developer guide provides the essential information needed to extend and customize Qu1cksc0pe for additional analysis capabilities. By following the architectural patterns, code organization, and integration guidelines described here, you can develop modules that seamlessly integrate with the existing system.

When developing extensions:
1. Follow the established code structure and patterns
2. Maintain compatibility with the module execution system
3. Implement proper error handling and reporting
4. Contribute YARA rules for new threat detection

For specific details on individual analysis capabilities, refer to the corresponding module documentation in the Core System Architecture section.

---

# Page: Adding New Analysis Modules

# Adding New Analysis Modules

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



This document provides a comprehensive guide for developers who want to extend Qu1cksc0pe's analysis capabilities by creating new analysis modules. Qu1cksc0pe has a modular architecture designed to support different types of file analysis, and you can contribute to its functionality by adding new modules for additional file formats or analysis techniques.

For information about creating YARA rules for detection, see [YARA Rules Integration](#6.2). For configuring existing modules, see [System Configuration](#6.3).

## Understanding Qu1cksc0pe's Module System

Qu1cksc0pe uses a modular architecture where file analysis is handled by specialized modules based on file type. Understanding this architecture is essential before creating new modules.

```mermaid
flowchart TD
    subgraph "Module System Architecture"
        Main["qu1cksc0pe.py"]
        FileTypeCheck{"File Type Detection"}
        
        subgraph "FileType Analyzers"
            WinAnalyzer["windows_static_analyzer.py"]
            LinuxAnalyzer["linux_static_analyzer.py"]
            AppleAnalyzer["apple_analyzer.py"]
            ApkAnalyzer["apkAnalyzer.py"]
            DocAnalyzer["document_analyzer.py"]
            ArchiveAnalyzer["archiveAnalyzer.py"]
            PcapAnalyzer["pcap_analyzer.py"]
            PowershellAnalyzer["powershell_analyzer.py"]
            EmailAnalyzer["email_analyzer.py"]
            NewAnalyzer["Your New Analyzer"]
        end
        
        subgraph "Utility Modules"
            ResourceChecker["resourceChecker.py"]
            HashScanner["hashScanner.py"]
            SigChecker["sigChecker.py"]
            DomainCatcher["domainCatcher.py"]
            PackerAnalyzer["packerAnalyzer.py"]
        end
        
        Main -->|"Dispatches to"| FileTypeCheck
        FileTypeCheck -->|"File type match"| FileType Analyzers
        Main -->|"Optional analysis"| Utility Modules
        FileType Analyzers -->|"Uses"| Utility Modules
    end
```

Sources: [qu1cksc0pe.py:138-199](), [README.md:21-33]()

## Types of Modules in Qu1cksc0pe

In Qu1cksc0pe, modules fall into two main categories:

1. **File Type Analyzers**: Handle specific file formats (EXE, APK, PDF, etc.)
2. **Utility Modules**: Provide supplementary analysis features (hashing, resource checking, etc.)

When creating a new module, you'll need to determine which category it belongs to, as the integration process differs slightly.

| Module Type | Purpose | Integration Point | Examples |
|-------------|---------|-------------------|----------|
| File Type Analyzer | Analyzes a specific file format | `BasicAnalyzer` function | windows_static_analyzer.py, apkAnalyzer.py |
| Utility Module | Provides supplementary analysis | Command-line arguments | resourceChecker.py, hashScanner.py |

Sources: [qu1cksc0pe.py:202-377]()

## Creating a New File Type Analyzer

Follow these steps to create a new file type analyzer module:

### 1. Create the Module File

Create a new Python file in the `Modules` directory with a descriptive name (e.g., `new_format_analyzer.py`).

### 2. Import Required Dependencies

Start with proper imports to ensure your module has access to necessary functionality:

```
#!/usr/bin/python3

import os
import sys
import json
import yara
import subprocess
import configparser

from utils import err_exit  # Error handling utility

try:
    from rich import print
    from rich.table import Table
except:
    err_exit("Error: >rich< module not found.")

# Other required imports
```

### 3. Structure Your Module

Most analyzer modules in Qu1cksc0pe follow an object-oriented approach. Create a class for your analyzer:

```mermaid
classDiagram
    class NewFormatAnalyzer {
        +__init__(target_file)
        +analyze_file()
        +extract_metadata()
        +detect_patterns()
        +yara_rule_scanner()
        +report_writer()
    }
```

Sources: [apkAnalyzer.py:109-135](), [windows_static_analyzer.py:138-608]()

### 4. Implement Key Methods

Your analyzer should implement these key methods:

1. **Initialization method**: Set up the analyzer, load configurations and prepare the analysis
2. **Pattern detection**: Analyze the file for specific patterns or indicators
3. **YARA rule scanning**: Match the file against YARA rules
4. **Report generation**: Create a standardized report of findings

### 5. Create a Standard Report Structure

Define a structured report format for your findings, typically using a JSON structure:

```python
report = {
    "target_file": "",
    "file_type": "",
    "metadata": {},
    "detected_patterns": [],
    "matched_rules": [],
    "analysis_results": {}
}
```

Sources: [apkAnalyzer.py:115-134](), [windows_static_analyzer.py:112-127]()

## Integrating Your Module with Qu1cksc0pe

### 1. Update the File Type Detection

To integrate your module with Qu1cksc0pe's file type detection, modify the `BasicAnalyzer` function in `qu1cksc0pe.py`:

```python
# Add a new condition for your file type
elif "Your File Type" in fileType:
    print(f"{infoS} Target Format: [bold green]Your File Format[white]\n")
    if args.report:
        execute_module(f"new_format_analyzer.py \"{analyzeFile}\" True")
    else:
        execute_module(f"new_format_analyzer.py \"{analyzeFile}\" False")
```

Sources: [qu1cksc0pe.py:138-199]()

### 2. Add a Command-Line Argument (For Utility Modules)

If creating a utility module, add a new command-line argument in `qu1cksc0pe.py`:

```python
# Add to ARG_NAMES_TO_KWARG_OPTS dictionary
"new_feature": {"help": "Perform new analysis type.", "action": "store_true"},
```

And add handling for the new argument in the `Qu1cksc0pe` function:

```python
# Add to the Qu1cksc0pe function
if args.new_feature:
    # Handling --file argument
    if args.file is not None:
        execute_module(f"new_feature_module.py \"{args.file}\"")
    # Handling --folder argument
    if args.folder is not None:
        # Add folder handling or error message
```

Sources: [qu1cksc0pe.py:109-129](), [qu1cksc0pe.py:202-377]()

## Implementing YARA Rule Scanning

YARA rule scanning is a common feature in most analyzers. Implement it using this pattern:

```mermaid
flowchart TD
    yara_scanner[/"yara_rule_scanner() method"/]
    rules[/"Load YARA rules"/]
    compile[/"Compile rules"/]
    match[/"Match against file"/]
    process[/"Process matches"/]
    report[/"Add to report"/]
    
    yara_scanner --> rules
    rules --> compile
    compile --> match
    match --> process
    process --> report
```

Refer to existing modules for implementation details. Most analyzer modules use a similar pattern for YARA rule scanning.

Sources: [apkAnalyzer.py:148-190](), [windows_static_analyzer.py:534-572]()

## Best Practices for Module Development

### 1. Error Handling

- Use proper error handling with try/except blocks
- Give informative error messages using the `err_exit` utility function
- Check for required dependencies at the beginning of your module

### 2. Output Formatting

- Use the `rich` library for consistent and readable output
- Create tables for structured data with `rich.table.Table`
- Use color coding consistently (e.g., red for warnings, green for success)

### 3. Performance Considerations

- Use efficient data structures and algorithms
- For large files, consider implementing progress tracking
- Minimize memory usage when processing large files

### 4. Documentation

- Include clear comments in your code
- Document function parameters and return values
- Explain any complex logic or algorithms

## Example Module Structure

Below is a simplified structure of a typical analysis module:

```mermaid
flowchart TD
    subgraph "Module Structure"
        init["1. Initialize\n- Load configs\n- Prepare environment"]
        analyze["2. Analyze\n- Extract data\n- Detect patterns"]
        match["3. Match Rules\n- Run YARA scans\n- Pattern matching"]
        report["4. Report\n- Generate findings\n- Format output"]
        
        init --> analyze --> match --> report
    end
```

## Module Integration Workflow

When adding a new module to Qu1cksc0pe, follow this integration workflow:

```mermaid
flowchart LR
    create["Create Module File"]
    implement["Implement Analysis Logic"]
    test["Test on Sample Files"]
    integrate["Integrate with Main Script"]
    document["Document Your Module"]
    
    create --> implement --> test --> integrate --> document
```

Sources: [qu1cksc0pe.py](), [apkAnalyzer.py]()

## Testing Your Module

Before integrating your module, test it thoroughly with various sample files. Ensure it:

1. Correctly identifies relevant patterns
2. Properly handles edge cases
3. Fails gracefully when encountering errors
4. Produces consistent and reliable results

## Real-World Example: Understanding APK Analyzer

To better understand how to implement a new module, let's look at the structure of the APK analyzer module:

```mermaid
classDiagram
    class APKAnalyzer {
        +__init__(target_file)
        +report_writer(target_os, report_object)
        +recursive_dir_scan(target_directory)
        +yara_rule_scanner(filename, report_object)
        +MultiYaraScanner()
        +ScanSource()
        +PerformJAR()
        +analyze_dex_file()
        +Get_IP_URL()
        +Analyzer(parsed)
        +DeepScan(parsed)
        +GeneralInformation(targetAPK, axml_obj)
    }
```

The module:
1. Initializes with the target file
2. Extracts APK/JAR/DEX components
3. Analyzes the code structure and patterns
4. Looks for suspicious indicators
5. Generates a comprehensive report

Sources: [apkAnalyzer.py:109-607]()

## Conclusion

Adding new analysis modules to Qu1cksc0pe is a great way to extend its capabilities. By following the guidelines in this document, you can create modules that seamlessly integrate with the existing codebase and provide valuable analysis features.

Remember to:
1. Follow the existing code structure and conventions
2. Implement proper error handling
3. Format output consistently
4. Document your code thoroughly

Once your module is ready, consider contributing it back to the Qu1cksc0pe project to benefit the entire community.

---

# Page: YARA Rules Integration

# YARA Rules Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/sigChecker.py](Modules/sigChecker.py)
- [Modules/windows_static_analyzer.py](Modules/windows_static_analyzer.py)
- [Systems/Multiple/file_sigs.json](Systems/Multiple/file_sigs.json)
- [Systems/Windows/YaraRules_Windows/rusty_stealer.yara](Systems/Windows/YaraRules_Windows/rusty_stealer.yara)
- [Systems/Windows/YaraRules_Windows/win.lumma_auto.yar](Systems/Windows/YaraRules_Windows/win.lumma_auto.yar)
- [Systems/Windows/dotnet_blacklisted_methods.txt](Systems/Windows/dotnet_blacklisted_methods.txt)
- [Systems/Windows/dotnet_malware_patterns.json](Systems/Windows/dotnet_malware_patterns.json)
- [Systems/Windows/windows_api_categories.json](Systems/Windows/windows_api_categories.json)
- [requirements.txt](requirements.txt)

</details>



This document describes how Qu1cksc0pe integrates YARA rules for advanced pattern matching and malware detection capabilities. YARA rules are a powerful method for identifying malware through pattern-based detection, allowing analysts to create signatures for specific malware families or behaviors.

## Overview of YARA in Qu1cksc0pe

Qu1cksc0pe uses the YARA-Python library to implement rule-based pattern matching across various file types. The integration allows for:

- Automatic scanning of analyzed files against predefined YARA rule sets
- Detection of known malware families and suspicious code patterns
- Detailed reporting of matched rules with specific offsets and matching strings
- Organization of rules by platform and malware category
- Integration with the broader analysis reporting system

```mermaid
flowchart TD
    subgraph "YARA Integration Workflow"
        A["Target File"] --> B["Static Analyzer"]
        B --> C["YARA Rule Scanner"]
        D["YARA Rule Files"] --> C
        C --> E{"Match Found?"}
        E -->|"Yes"| F["Display Match Details"]
        E -->|"No"| G["No Rules Matched"]
        F --> H["Add to Analysis Report"]
    end
```

Sources: [Modules/windows_static_analyzer.py:534-573]()

## YARA Rule Organization

Qu1cksc0pe organizes YARA rules in a platform-specific directory structure, reflecting the multi-platform nature of the tool. Rules are typically organized by target platform and malware family.

```mermaid
flowchart TD
    subgraph "YARA Rules Directory Structure"
        A["Systems/"] --> B["Windows/"]
        A --> C["Android/"]
        A --> D["Linux/"]
        A --> E["MacOS/"]
        B --> F["YaraRules_Windows/"]
        C --> G["YaraRules_Android/"]
        D --> H["YaraRules_Linux/"]
        E --> I["YaraRules_MacOS/"]
        F --> J["win.lumma_auto.yar"]
        F --> K["rusty_stealer.yara"]
        F --> L["other_malware_rules..."]
    end
```

Sources: [Systems/Windows/YaraRules_Windows/win.lumma_auto.yar](), [Systems/Windows/YaraRules_Windows/rusty_stealer.yara]()

## YARA Rule Integration in Analysis Process

YARA rule scanning is integrated into the analysis workflows for different file types. For Windows executables, the process is handled by the `WindowsAnalyzer` class, which performs YARA scanning as part of its analysis.

```mermaid
sequenceDiagram
    participant User
    participant Main as "qu1cksc0pe.py"
    participant Analyzer as "WindowsAnalyzer"
    participant YARAScanner as "yara_rule_scanner()"
    participant Rules as "YARA Rules"
    
    User->>Main: Analyze file
    Main->>Analyzer: Create analyzer with target file
    Analyzer->>Analyzer: Perform basic analysis
    Analyzer->>YARAScanner: Call yara_rule_scanner()
    YARAScanner->>Rules: Load rules from configured path
    Rules->>YARAScanner: Return compiled rules
    YARAScanner->>YARAScanner: Match rules against file
    YARAScanner->>Analyzer: Return match results
    Analyzer->>Main: Add matches to report
    Main->>User: Display results
```

Sources: [Modules/windows_static_analyzer.py:743-766]()

## YARA Rule Scanner Implementation

The core of the YARA integration is the `yara_rule_scanner` method in the `WindowsAnalyzer` class. This method:

1. Loads the rule path from configuration
2. Compiles and applies each YARA rule to the target file
3. Processes matches and adds them to the analysis report
4. Displays match information to the user

The method returns detailed information about matched patterns, including offsets and the actual matched data, which helps analysts understand why a file was flagged.

### Code Structure

| Component | Purpose |
|-----------|---------|
| `yara_rule_scanner()` | Main method for YARA scanning |
| `rule_path` | Configured path to YARA rules directory |
| `yara.compile()` | Compiles YARA rule files |
| `rules.match()` | Applies compiled rules to target file |
| `matched_rules` | Array containing rule match information |
| Report integration | Adds match data to the analysis report |

Sources: [Modules/windows_static_analyzer.py:534-573]()

## YARA Rule Structure

YARA rules in Qu1cksc0pe follow the standard YARA rule format, consisting of:

1. Rule metadata (author, description, date, etc.)
2. Strings definitions (patterns to search for)
3. Condition logic (when the rule should match)

### Example Rule Structure

```
rule malware_family_name {
    meta:
        author = "Author Name"
        description = "Detection for MalwareX family"
        date = "YYYY-MM-DD"
    
    strings:
        $string1 = "suspicious string pattern"
        $bytes1 = { sequence of bytes }
        
    condition:
        any of them
}
```

Sources: [Systems/Windows/YaraRules_Windows/rusty_stealer.yara:1-28]()

## Adding Custom YARA Rules

Analysts can extend Qu1cksc0pe's detection capabilities by adding custom YARA rules to the appropriate platform-specific directory. When creating custom rules:

1. Place the rule file in the correct platform directory (e.g., `Systems/Windows/YaraRules_Windows/`)
2. Ensure the rule follows proper YARA syntax
3. Include relevant metadata for documentation
4. Test the rule against known samples

### YARA Rule Loading Process

```mermaid
flowchart LR
    subgraph "YARA Rule Loading"
        A["Scanner loads rule path from config"] --> B["Enumerates all rules in directory"]
        B --> C{"For each rule file"}
        C --> D["Compile rule"]
        D --> E{"Compilation successful?"}
        E -->|"Yes"| F["Add to active rules"]
        E -->|"No"| G["Skip rule"]
        C --> H["Return to loop"]
        F --> H
        G --> H
    end
```

Sources: [Modules/windows_static_analyzer.py:534-550]()

## Integration with Analysis Reports

When YARA rules match, the findings are integrated into the analysis report structure. This allows for programmatic access to the detection results through the report JSON.

### Report Structure for YARA Matches

```mermaid
classDiagram
    class AnalysisReport {
        +filename: string
        +hash_md5: string
        +hash_sha1: string
        +hash_sha256: string
        +matched_rules: array
    }
    
    class MatchedRule {
        +rule_name: string
        +matches: array
    }
    
    class Match {
        +offset: string
        +matched_pattern: string
    }
    
    AnalysisReport "1" --> "*" MatchedRule: contains
    MatchedRule "1" --> "*" Match: contains
```

Sources: [Modules/windows_static_analyzer.py:112-127](), [Modules/windows_static_analyzer.py:561-567]()

## Performance Considerations

YARA rule scanning can be resource-intensive, especially with large rule sets or large files. Qu1cksc0pe handles this by:

1. Using a modular approach to only load relevant rules for the detected file type
2. Processing each rule file individually to avoid memory issues with large rule sets
3. Using efficient rule compilation and caching where possible

## Best Practices for YARA Rules in Qu1cksc0pe

When working with YARA rules in Qu1cksc0pe:

1. **Organize rules logically**: Group related rules by malware family or behavior category
2. **Include comprehensive metadata**: Provide descriptions, references, and context in rule metadata
3. **Balance specificity and coverage**: Rules should be specific enough to avoid false positives but general enough to catch variants
4. **Test rules extensively**: Verify rules against known samples and clean files
5. **Document rule effectiveness**: Track detection rates and update rules as malware evolves

## Conclusion

YARA rule integration provides Qu1cksc0pe with flexible and powerful pattern-matching capabilities, enabling detection of known malware families and suspicious code patterns. By leveraging YARA's expressive rule language, Qu1cksc0pe can continuously expand its detection capabilities through new and updated rules, keeping pace with evolving threats.

For information on adding new analysis modules, see [Adding New Analysis Modules](#6.1). For details on system configuration, including YARA path settings, see [System Configuration](#6.3).

---

# Page: System Configuration

# System Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Modules/andro_familydetect.py](Modules/andro_familydetect.py)
- [Modules/archiveAnalyzer.py](Modules/archiveAnalyzer.py)
- [Systems/Android/libScanner.conf](Systems/Android/libScanner.conf)
- [setup.ps1](setup.ps1)
- [setup.sh](setup.sh)

</details>



This document details the configuration system of Qu1cksc0pe, including setup scripts, configuration files, and customization options. For information about extending Qu1cksc0pe with new analysis capabilities, see [Adding New Analysis Modules](#6.1). For information about working with detection rules, see [YARA Rules Integration](#6.2).

## Configuration System Overview

Qu1cksc0pe uses a configuration system consisting of:

1. Platform-specific setup scripts that prepare the environment
2. System-specific configuration files that define analysis settings
3. A path handler mechanism for locating resources
4. A standardized directory structure for external tools and dependencies

### Configuration System Architecture

```mermaid
graph TD
    User("User") -->|"Executes"| SetupScript["Setup Script\n(setup.sh/setup.ps1)"]
    SetupScript -->|"Creates"| BaseDir["sc0pe_Base Directory"]
    SetupScript -->|"Installs"| Tools["External Tools\n(Jadx, ADB, etc.)"]
    SetupScript -->|"Configures"| ConfigFiles["Configuration Files"]
    
    ConfigFiles --> AndroidConf["Android Config\n(libScanner.conf)"]
    ConfigFiles --> WindowsConf["Windows Config\n(windows.conf)"]
    ConfigFiles --> LinuxConf["Linux Config\n(linux.conf)"]
    
    Tools -->|"Referenced by"| ConfigFiles
    
    AnalysisModule["Analysis Module"] -->|"Reads"| PathHandler[".path_handler"]
    AnalysisModule -->|"Loads"| ConfigFiles
    AnalysisModule -->|"Accesses"| BaseDir
    AnalysisModule -->|"Uses"| Tools
```

Sources: [setup.sh](), [setup.ps1](), [Systems/Android/libScanner.conf]()

## Setup Scripts

Qu1cksc0pe provides two platform-specific setup scripts:

- `setup.sh`: For Linux and macOS systems
- `setup.ps1`: For Windows systems

These scripts detect the environment, install dependencies, create required directories, and configure system-specific settings.

### Setup Process Flow

```mermaid
flowchart TD
    Start("Start Setup") --> DetectOS{"Detect OS"}
    DetectOS -->|"Linux/macOS"| LinuxSetup["setup.sh"]
    DetectOS -->|"Windows"| WindowsSetup["setup.ps1"]
    
    LinuxSetup --> DetectPackageManager["Detect Package Manager\n(apt/pacman)"]
    DetectPackageManager --> InstallPythonModules["Install Python Modules"]
    
    WindowsSetup --> CheckPython["Check Python/pip"]
    CheckPython --> InstallPythonModules
    
    InstallPythonModules --> CreateSc0peBase["Create sc0pe_Base Directory"]
    CreateSc0peBase --> InstallTools["Install External Tools"]
    
    InstallTools --> InstallJadx["Install Jadx\n(Android Decompiler)"]
    InstallTools --> CheckADB["Install ADB\n(Android Debug Bridge)"]
    InstallTools --> InstallFileCmd["Install file Command\n(Windows only)"]
    InstallTools --> InstallStrings["Install strings Command"]
    InstallTools --> InstallPyOneNote["Install pyOneNote"]
    
    InstallJadx --> UpdateConfig["Update Configuration Files"]
    CheckADB --> UpdateConfig
    InstallFileCmd --> UpdateConfig
    InstallStrings --> UpdateConfig
    InstallPyOneNote --> UpdateConfig
    
    UpdateConfig --> Finish("Setup Complete")
```

Sources: [setup.sh:16-104](), [setup.ps1:13-132]()

### Linux/macOS Setup

The `setup.sh` script performs these key operations:

1. Detects the package manager (apt or pacman)
2. Installs Python modules from `requirements.txt`
3. Creates the `sc0pe_Base` directory in the user's home folder if it doesn't exist
4. Checks for and installs ADB if needed
5. Downloads and configures Jadx decompiler in `~/sc0pe_Base/jadx`
6. Updates the Jadx path in `Systems/Android/libScanner.conf`
7. Checks for and installs additional utilities:
   - `strings` command
   - `dos2unix`
   - `pyOneNote`
   - `mono-complete`

Sources: [setup.sh:19-26](), [setup.sh:40-47](), [setup.sh:59-73]()

### Windows Setup

The `setup.ps1` script performs these key operations:

1. Verifies Python and pip are installed
2. Installs Python modules from `requirements.txt`
3. Checks for Git installation
4. Creates the `sc0pe_Base` directory in the user's home folder if it doesn't exist
5. Downloads and configures Jadx decompiler in `%HOMEPATH%\sc0pe_Base\jadx`
6. Updates the Jadx path in `Systems/Android/libScanner.conf`
7. Installs Windows-specific utilities:
   - `file` command (Windows port)
   - `strings` command from Sysinternals
8. Installs `pyOneNote` 
9. Sets up Android Platform Tools in `%HOMEPATH%\sc0pe_Base\platform-tools`

Sources: [setup.ps1:13-32](), [setup.ps1:44-69](), [setup.ps1:71-104](), [setup.ps1:117-130]()

## Configuration Files

Qu1cksc0pe uses INI-format configuration files for different analysis target types. These files are located in system-specific directories within the repository.

### Configuration File Structure

```mermaid
graph TD
    Root["Qu1cksc0pe Repository"] --> Systems["Systems/"]
    Systems --> Windows["Windows/\nwindows.conf"]
    Systems --> Linux["Linux/\nlinux.conf"]
    Systems --> Android["Android/\nlibScanner.conf"]
    Systems --> Multiple["Multiple/\nmultiple.conf"]
    Root --> PathHandler[".path_handler"]
```

Sources: [Systems/Android/libScanner.conf]()

### Configuration File Format

All configuration files use a standard INI format with sections and key-value pairs:

```
[Section_Name]
key = value
```

Common sections include:
- `[Rule_PATH]`: Specifies the path to system-specific YARA rules
- Tool-specific sections (e.g., `[Decompiler]` for Android)

### Android Configuration Example

The Android configuration file (`Systems/Android/libScanner.conf`) contains:

```
[Rule_PATH]
rulepath = /Systems/Android/YaraRules/

[Decompiler]
decompiler = /usr/bin/jadx
```

During setup, the `decompiler` path is automatically updated to match the actual Jadx installation location on the user's system.

Sources: [Systems/Android/libScanner.conf:1-5](), [setup.sh:68-69](), [setup.ps1:67-68]()

## Path Handler Mechanism

Qu1cksc0pe uses a `.path_handler` file to store the absolute path to the installation directory. This file is read by analysis modules to locate resources relative to the installation directory:

```python
# Gathering Qu1cksc0pe path variable
sc0pe_path = open(".path_handler", "r").read()
```

This approach allows modules to locate resources regardless of where Qu1cksc0pe is installed.

Sources: [Modules/andro_familydetect.py:46](), [Modules/archiveAnalyzer.py:50]()

## Configuration Usage in Analysis Modules

Analysis modules read the path handler and configuration files to locate and access resources:

```mermaid
sequenceDiagram
    participant Module as "Analysis Module"
    participant ConfigParser as "configparser"
    participant ConfigFile as "Config File"
    participant PathHandler as ".path_handler"
    
    Module->>PathHandler: Read installation path
    PathHandler-->>Module: Return sc0pe_path
    Module->>ConfigParser: Initialize parser
    ConfigParser->>ConfigFile: Read config file
    ConfigFile-->>ConfigParser: Return raw configuration
    ConfigParser-->>Module: Return parsed configuration
    Module->>Module: Build absolute path (sc0pe_path + rule_path)
    Module->>Module: Use path for resource access
```

For example, the Archive Analyzer module reads the configuration to locate YARA rules:

```python
conf = configparser.ConfigParser()
conf.read(self.config_file)
rule_path = conf["Rule_PATH"]["rulepath"]
finalpath = f"{sc0pe_path}{path_seperator}{rule_path}"
```

Sources: [Modules/archiveAnalyzer.py:184-188]()

## Standard Directory Structure

The setup scripts create a standardized directory structure for external tools and resources:

```mermaid
graph TD
    HomeDir["User's Home Directory"] --> Sc0peBase["sc0pe_Base/"]
    Sc0peBase --> Jadx["jadx/\n(Android decompiler)"]
    Sc0peBase --> PlatformTools["platform-tools/\n(Android tools - Windows only)"]
```

This structure ensures that:
1. External tools are stored in a consistent location
2. Tools are separated from the main Qu1cksc0pe codebase
3. Configuration files can reference tools with predictable paths

Sources: [setup.sh:40-47](), [setup.ps1:44-50](), [setup.ps1:117-129]()

## Customizing Configuration

Users can customize Qu1cksc0pe's configuration in several ways:

### Modifying Configuration Files

Configuration files can be edited directly to change:
- Paths to YARA rules
- Paths to external tools
- Other system-specific settings

### Tool Installation

Additional or alternative versions of tools can be installed in the `sc0pe_Base` directory. The configuration files should be updated to reference these tools.

### Configuration Best Practices

1. Use the provided setup scripts for initial configuration
2. Backup configuration files before making changes
3. Test configuration changes with sample files
4. Update configuration when moving or updating tools

## Configuration Dependencies

The following table shows the primary dependencies configured by the setup scripts:

| Dependency | Purpose | Linux/macOS | Windows |
|------------|---------|-------------|---------|
| Python Modules | Core functionality | Installed via pip | Installed via pip |
| Jadx | Android decompilation | ~/sc0pe_Base/jadx | %HOMEPATH%\sc0pe_Base\jadx |
| ADB | Android debugging | System package | Platform Tools |
| strings | String extraction | System package | Sysinternals version |
| file | File type detection | System package | Windows port |
| pyOneNote | OneNote file analysis | Installed via pip | Installed via pip |
| mono-complete | .NET support | System package | N/A (built into Windows) |

Sources: [setup.sh:28-37](), [setup.sh:59-102](), [setup.ps1:24-31](), [setup.ps1:54-129]()

## Platform-Specific Configuration Differences

### Linux vs. Windows Differences

1. **Tool Installation**:
   - Linux: Uses package managers (apt/pacman)
   - Windows: Downloads binaries directly

2. **Directory Paths**:
   - Linux: Uses forward slashes (`/`)
   - Windows: Uses backslashes (`\`)

3. **Command Parameters**:
   - Linux: `strings --all`
   - Windows: `strings -a`

4. **ADB Configuration**:
   - Linux: Installed via package manager
   - Windows: Downloaded as part of Platform Tools

Sources: [Modules/archiveAnalyzer.py:40-46](), [setup.sh:19-26](), [setup.ps1:118-129]()

## Configuration Troubleshooting

Common configuration issues include:

1. **Incorrect Tool Paths**: Verify paths in configuration files match actual tool locations
2. **Missing Dependencies**: Run setup scripts to ensure all dependencies are installed
3. **Path Handler Issues**: Ensure `.path_handler` contains the correct absolute path
4. **Permission Problems**: Verify that tools in `sc0pe_Base` have correct execute permissions

Sources: [setup.sh](), [setup.ps1]()