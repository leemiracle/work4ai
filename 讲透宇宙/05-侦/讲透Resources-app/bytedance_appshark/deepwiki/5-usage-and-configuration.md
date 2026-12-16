<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/appshark · page 5 Usage and Configuration · fetched 2026-11-16 -->

# Usage and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [appshark-lark.png](appshark-lark.png)
- [config/config.json5](config/config.json5)
- [doc/en/overview.md](doc/en/overview.md)
- [doc/en/startup.md](doc/en/startup.md)
- [doc/zh/startup.md](doc/zh/startup.md)
- [run.sh](run.sh)
- [src/main/kotlin/net/bytedance/security/app/EngineInfo.kt](src/main/kotlin/net/bytedance/security/app/EngineInfo.kt)

</details>



This document provides a comprehensive guide on how to set up, configure, and run AppShark for detecting security vulnerabilities in Android applications. It covers the basic setup requirements, configuration options, execution steps, and analysis configuration to help you effectively use the AppShark static analysis platform.

For information about the core architecture of AppShark, see [Core Architecture](#2). For details about defining custom rules, see [Rule Definition](#4).

## Prerequisites

Before running AppShark, ensure your environment meets the following requirements:

- **Java Development Kit (JDK) 11** - AppShark is specifically tested with JDK 11 and may not work properly with other versions due to dependency compatibility issues.
- **Sufficient Memory** - Analyzing large applications requires significant memory resources, particularly for whole-program analysis.

Sources: [README.md:18-22]()

## Installation

AppShark can be built from source using Gradle or downloaded as a pre-built JAR file.

### Building from Source

```bash
# Clone the repository
git clone https://github.com/bytedance/appshark

# Navigate to the project directory
cd appshark

# Build the project
./gradlew build -x test
```

After building, the JAR file will be located at `build/libs/AppShark-0.1.2-all.jar`.

Sources: [README.md:24-33]()

## Configuration File

AppShark uses a JSON5 configuration file to specify analysis parameters. A minimal configuration file only requires the path to the APK file, but additional options can be specified for more control over the analysis process.

### Basic Configuration

Here's a minimal configuration file example:

```json
{
  "apkPath": "/path/to/your/app.apk"
}
```

### Complete Configuration Options

The following table lists all available configuration options:

| Option | Type | Description | Default |
|--------|------|-------------|---------|
| `apkPath` | String | Path to the APK file to analyze | *Required* |
| `out` | String | Directory for output results | `"out"` |
| `rules` | String | Comma-separated list of rule files to apply | All JSON files in `rulePath` |
| `rulePath` | String | Directory containing rule files | `"./config/rules"` |
| `debugRule` | String | Rule name to enable detailed logging for debugging | *None* |
| `logLevel` | Integer | Detail level for logging (0-4) | `1` |
| `javaSource` | Boolean | Include decompiled Java code in results | `false` |
| `maxPointerAnalyzeTime` | Integer | Timeout in seconds for pointer analysis from an entry point | `60` |
| `callBackTimeOut` | Integer | Timeout in seconds for callback analysis | `60` |
| `waitTimeForAndroidEnvironment` | Integer | Timeout in seconds for setting up Android environment | `60` |
| `maxPathLength` | Integer | Maximum length of vulnerability paths to report | `40` |
| `skipAnalyzeClasses` | String | Comma-separated list of classes to skip during analysis | *None* |

Sources: [README.md:42-60](), [config/config.json5:1-22]()

## Configuration Workflow

The following diagram illustrates how configuration is processed by AppShark:

```mermaid
flowchart TD
    A["config.json5"] --> B["ArgumentConfig"]
    B --> C["StaticAnalyzeMain"]
    
    C --> D["Initialize Components"]
    D --> E["Parse APK"]
    E --> F["Load Rules"]
    F --> G["Create PreAnalyzeContext"]
    
    G --> H{"Analysis Mode"}
    H -->|Whole Program| I["WholeProcessAnalyzeWrapper"]
    H -->|Slice Based| J["SliceAnalyzeWrapper"]
    
    I --> K["TwoStagePointerAnalyze"]
    J --> K
    
    K --> L["TaintPathFinder"]
    L --> M["OutputSecResults"]
    M --> N["results.json"]
    
    classDef configFile fill:#f9f9f9,stroke:#999
    class A configFile
```

Sources: [README.md:36-41]()

## Analysis Modes

AppShark supports different analysis modes to balance accuracy and performance:

### Whole Program Analysis

This mode analyzes the entire application, providing the most comprehensive results but requiring more time and resources.

### Slice-Based Analysis

This mode focuses only on the code relevant to specific sources and sinks, significantly improving performance for large applications.

### Constant String/Number Mode

This mode focuses on specific constant values that may indicate vulnerabilities.

The analysis mode is determined by the rule definition. For more information about rule types, see [Analysis Modes](#4.1).

Sources: [README.md:57-60]()

## Running AppShark

You can run AppShark by executing the JAR file with your configuration file as an argument:

```bash
java -jar AppShark-0.1.2-all.jar path/to/your/config.json5
```

For systems requiring specific Java environments, you may need to set JAVA_HOME:

```bash
export JAVA_HOME=/path/to/jdk11
export PATH=$JAVA_HOME/bin:$PATH
java -jar AppShark-0.1.2-all.jar config/config.json5
```

Sources: [README.md:36-41](), [run.sh:1-4]()

## Execution Process

The following diagram illustrates the execution flow of AppShark:

```mermaid
sequenceDiagram
    participant User
    participant AppShark
    participant APK as "APK Processor"
    participant Rules as "Rules Engine"
    participant Analyzer as "Pointer Analyzer"
    participant PathFinder as "Taint Path Finder"
    participant Results as "Results Generator"
    
    User->>AppShark: java -jar AppShark.jar config.json5
    AppShark->>APK: Parse APK
    APK->>AppShark: APK Components & Code
    AppShark->>Rules: Load Rules
    Rules->>AppShark: Taint Rules
    AppShark->>Analyzer: Initialize Analysis
    
    Analyzer->>Analyzer: Two-Stage Pointer Analysis
    Analyzer->>PathFinder: Analysis Context
    PathFinder->>PathFinder: Find Taint Paths
    PathFinder->>Results: Vulnerability Paths
    Results->>User: results.json and HTML reports
```

Sources: [README.md:66-146](), [doc/en/startup.md:1-27]()

## Performance Tuning

AppShark provides several configuration options to tune performance based on your requirements and available resources:

### Timeout Settings

- `maxPointerAnalyzeTime`: Limits the time spent on pointer analysis for an entry point.
- `callBackTimeOut`: Limits the time spent analyzing callback methods.
- `waitTimeForAndroidEnvironment`: Limits the time spent initializing the Android environment.

### Analysis Scope Limitations

- `maxPathLength`: Restricts the reported paths to a manageable length.
- `skipAnalyzeClasses`: Excludes specified classes from the analysis to reduce scope.

### Memory Usage

AppShark can be memory-intensive for large applications. You can adjust Java heap size using the `-Xmx` parameter:

```bash
java -Xmx8g -jar AppShark-0.1.2-all.jar config/config.json5
```

Sources: [README.md:57-60]()

## Configuration Component Architecture

The following diagram shows the relationship between configuration components and the analysis system:

```mermaid
classDiagram
    class ArgumentConfig {
        +String apkPath
        +String out
        +String rules
        +String rulePath
        +String debugRule
        +int logLevel
        +boolean javaSource
        +int maxPointerAnalyzeTime
        +parseConfig(String configPath)
    }
    
    class StaticAnalyzeMain {
        +main(String[] args)
        +init()
        +run()
    }
    
    class TaintConfig {
        +String[] sourceRules
        +String[] sinkRules
        +String[] sanitizerRules
    }
    
    class AnalyzeConfig {
        +WholeProcessMode
        +SliceMode
        +ConstStringMode
        +setAnalysisMode(String mode)
    }
    
    class AnalysisResult {
        +List vulnerabilities
        +generateReport()
    }
    
    ArgumentConfig --> StaticAnalyzeMain
    StaticAnalyzeMain --> TaintConfig
    StaticAnalyzeMain --> AnalyzeConfig
    StaticAnalyzeMain --> AnalysisResult
```

## Common Configuration Scenarios

### Basic Vulnerability Scanning

For a quick scan with default settings:

```json
{
  "apkPath": "/path/to/your/app.apk",
  "out": "output_folder"
}
```

### Focused Rule Analysis

To scan with specific rules only:

```json
{
  "apkPath": "/path/to/your/app.apk",
  "rules": "fileRisk.json,webviewRisk.json",
  "out": "output_folder"
}
```

### Debugging Configuration

For troubleshooting a specific rule:

```json
{
  "apkPath": "/path/to/your/app.apk",
  "debugRule": "unZipSlip",
  "logLevel": 3,
  "javaSource": true,
  "out": "debug_output"
}
```

### Large Application Analysis

For analyzing large applications with resource constraints:

```json
{
  "apkPath": "/path/to/your/app.apk",
  "maxPointerAnalyzeTime": 120,
  "maxPathLength": 30,
  "skipAnalyzeClasses": "com.google.android,androidx",
  "out": "large_app_analysis"
}
```

Sources: [config/config.json5:1-22]()

## Results Interpretation

After running AppShark, the analysis results are stored in the specified output directory. The main results file is `results.json`, which contains detailed information about detected vulnerabilities.

For more information about the results format and how to interpret findings, see [Results and Reporting](#6).

Sources: [README.md:66-146](), [doc/en/startup.md:25-27]()

## Troubleshooting

If you encounter issues with AppShark configuration or execution, see [Troubleshooting and FAQ](#8) for common problems and solutions.

Common issues include:
- JDK compatibility problems (use JDK 11 specifically)
- Memory limitations for large applications
- Timeouts during analysis
- Rule parsing errors

Sources: [README.md:18-22]()

---

