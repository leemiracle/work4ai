<!-- source: DeepWiki mcp.deepwiki.com · repo rednaga/APKiD · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.rst](README.rst)
- [apkid/__init__.py](apkid/__init__.py)

</details>



APKiD is a specialized tool designed to identify how Android applications (APKs) are made. It detects compilers, packers, obfuscators, and other modifications applied to Android applications by using signature-based scanning through YARA rules. This documentation describes the system architecture, components, and usage of the APKiD repository (https://github.com/rednaga/APKiD). For detailed information about the YARA rules system that powers APKiD, see [YARA Rules System](#3).

## What is APKiD?

APKiD is essentially "_PEiD for Android_" - a reference to the popular Windows executable identifier tool. It helps analysts, security researchers, and developers understand how an Android application was built, manipulated, or protected.

```mermaid
graph TD
    subgraph "APKiD Tool Functionality"
        A["APKiD Scanner"] --> B["Identifies Compilers"]
        A --> C["Detects Packers"]
        A --> D["Recognizes Obfuscators"]
        A --> E["Finds Anti-Analysis Features"]
        A --> F["Identifies Protection Solutions"]
    end
```

Sources: [README.md:9-9](), [README.md:15-19]()

## Core Components

APKiD consists of several key components that work together to analyze Android applications and identify their characteristics:

```mermaid
graph LR
    subgraph "APKiD System Architecture"
        User["User/Tool Consumer"] --> CLI["Command Line Interface"]
        CLI --> Scanner["Scanner Engine"]
        Scanner --> RuleSystem["YARA Rules System"]
        Scanner --> FileProcessor["File Processor"]
        FileProcessor --> TypeDetector["File Type Detector"]
        Scanner --> ResultCollector["Result Collector"]
        ResultCollector --> OutputFormatter["Output Formatter"]
    end
```

1. **YARA Rules System**: The heart of APKiD containing signatures for identifying various application characteristics
2. **Scanner Engine**: Processes files and applies YARA rules to detect matches
3. **File Processor**: Handles file extraction and preparation for scanning
4. **Output Formatter**: Presents results in user-friendly formats (console or JSON)
5. **Command Line Interface**: Provides user interaction with the system

Sources: [README.md:9-9](), [apkid/__init__.py:27-32]()

## Supported File Types

APKiD can analyze multiple file types found in Android applications:

| File Type | Description | What APKiD Detects |
|-----------|-------------|-------------------|
| APK | Android Package | Packers, protectors, obfuscators |
| DEX | Dalvik Executable | Compilers, packers, protectors, obfuscators, anti-VM techniques |
| ELF | Native Libraries | Packers, protectors, obfuscators, anti-VM techniques |
| Resources | Android resources | Signs of manipulation |

Sources: [README.md:54-79]()

## Scanning Process

The APKiD scanning process follows a clear workflow from input to results:

```mermaid
flowchart TB
    Start["Start Scan"] --> InputProcessing["Process Input Files"]
    InputProcessing --> IsDirectory{"Is Directory?"}
    IsDirectory -->|"Yes"| ProcessDirectory["Process Each File"]
    IsDirectory -->|"No"| ProcessFile["Process Single File"]
    ProcessDirectory --> FileTypeDetection
    ProcessFile --> FileTypeDetection["Detect File Type"]
    FileTypeDetection --> IsArchive{"Is ZIP/APK?"}
    IsArchive -->|"Yes"| ExtractContents["Extract Contents"]
    IsArchive -->|"No"| DirectScan["Direct Scan"]
    ExtractContents --> ScanEntries["Scan ZIP Entries"]
    ScanEntries --> IsNested{"Nested ZIP?"}
    IsNested -->|"Yes"| DepthLimit{"Within Depth Limit?"}
    DepthLimit -->|"Yes"| ScanEntries
    DepthLimit -->|"No"| ApplyRules
    IsNested -->|"No"| ApplyRules
    DirectScan --> ApplyRules["Apply YARA Rules"]
    ApplyRules --> CollectResults["Collect Results"]
    CollectResults --> FormatOutput["Format Output"]
    FormatOutput --> End["End Scan"]
```

The scanner processes input files, determines their type, extracts contents if necessary, applies the appropriate YARA rules, and formats the results.

Sources: [README.md:43-50](), [README.md:54-79]()

## Installation and Usage

APKiD can be installed and used in multiple ways:

1. **Python Package**: Install directly via pip
   ```
   pip install apkid
   ```

2. **Docker Container**: Run in an isolated environment
   ```
   docker build . -t rednaga:apkid
   docker/apkid.sh example.apk
   ```

3. **Development Mode**: For contributors and custom rule developers
   ```
   git clone https://github.com/rednaga/APKiD
   cd APKiD
   python prep-release.py
   pip install -e .[dev,test]
   ```

For detailed instructions on command-line usage options, see [Command Line Usage](#5.1).

Sources: [README.md:21-50](), [README.md:89-104]()

## License

APKiD is available under a dual license model:

1. **Commercial License**: For closed-source projects
2. **GPL License**: For open-source software

Users must choose one of these licenses depending on their needs and follow its policies. For full licensing details, see [Licensing](#6.4).

Sources: [README.md:83-88](), [apkid/__init__.py:10-25]()

## Use Cases

APKiD has several important applications in the Android security ecosystem:

1. **Malware Analysis**: Identifying suspicious compilation or protection patterns
2. **Piracy Detection**: Recognizing signs of app repackaging or tampering
3. **Vulnerability Research**: Understanding how an app is protected to guide analysis
4. **Competitive Analysis**: Learning about protection mechanisms used by other applications

Sources: [README.md:13-19](), [README.md:81-96]()

## Development and Contribution

APKiD welcomes contributions, particularly in the form of new detection rules. The project encourages submissions for new packers, protectors, obfuscators, and anti-analysis techniques. For detailed information on setting up a development environment and contributing to APKiD, see [Development & Contribution](#6).

Sources: [README.md:72-96](), [README.md:89-104]()

---

