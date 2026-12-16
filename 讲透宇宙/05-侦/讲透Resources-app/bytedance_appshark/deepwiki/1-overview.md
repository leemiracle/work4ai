<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/appshark · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [appshark-lark.png](appshark-lark.png)
- [doc/en/overview.md](doc/en/overview.md)
- [doc/en/startup.md](doc/en/startup.md)
- [doc/zh/appshark_flow_chart.png](doc/zh/appshark_flow_chart.png)
- [doc/zh/overview.md](doc/zh/overview.md)
- [doc/zh/startup.md](doc/zh/startup.md)
- [run.sh](run.sh)
- [src/main/kotlin/net/bytedance/security/app/EngineInfo.kt](src/main/kotlin/net/bytedance/security/app/EngineInfo.kt)

</details>



AppShark is a static taint analysis platform for Android applications. It is designed to identify security vulnerabilities and privacy compliance issues by tracking data flow from sensitive sources to potentially dangerous sinks. This document provides a high-level overview of AppShark's architecture, workflow, and key components.

For information about specific usage instructions, see [Usage and Configuration](#5).
For information about writing custom rules, see [Rule Definition](#4).

## Purpose and Key Features

AppShark's primary goal is to analyze Android applications to detect potential security vulnerabilities and privacy compliance issues. It is specifically designed to handle large-scale applications (such as Douyin, which currently has approximately 1.5 million methods).

Key features include:

- JSON-based customizable rules for defining security and privacy checks
- Flexible configuration options to balance accuracy with analysis time and resource usage
- Multiple analysis modes to accommodate different use cases
- Comprehensive reporting of vulnerabilities with detailed paths

Sources: [README.md:13-17](), [doc/zh/overview.md:14-21](), [doc/en/overview.md:1-8]()

## System Architecture

AppShark follows a modular architecture with well-defined components that work together to perform static analysis:

```mermaid
flowchart TD
    subgraph "Input"
        A["Android APK"]
        B["Rule Definitions\n(JSON)"]
        C["Configuration\n(JSON5)"]
    end

    subgraph "Core Processing"
        D["APK Processor"]
        E["Code Preprocessor"]
        F["Rule Parser"]
        G["TaintAnalyzer"]
        H["Pointer/Data Flow Analyzer"]
        I["Vulnerability Path Finder"]
        J["Sanitizer"]
        K["Result Generator"]
    end

    subgraph "Output"
        L["results.json"]
        M["HTML Reports"]
    end

    A --> D
    B --> F
    C --> D
    C --> E
    C --> F
    C --> H

    D --> E
    E --> G
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    K --> M
```

Sources: [doc/zh/overview.md:22-25](), [doc/en/overview.md:9-12]()

## Analysis Workflow

The AppShark workflow can be broken down into the following stages:

```mermaid
sequenceDiagram
    participant User
    participant APKProcessor as "APK Processor"
    participant Preprocessor as "Code Preprocessor"
    participant RuleParser as "Rule Parser"
    participant TaintAnalyzer
    participant PointerAnalyzer as "Pointer/Data Flow Analyzer" 
    participant PathFinder as "Taint Path Finder"
    participant Sanitizer
    participant ResultGenerator as "Result Generator"

    User->>+APKProcessor: Provide APK, Rules, Config
    APKProcessor->>+Preprocessor: Extract app information
    Preprocessor->>-APKProcessor: Return component info, call graph
    APKProcessor->>+RuleParser: Pass rules and app info
    RuleParser->>+TaintAnalyzer: Create TaintAnalyzer with sources and sinks
    TaintAnalyzer->>+PointerAnalyzer: Perform analysis from entry points
    PointerAnalyzer->>-TaintAnalyzer: Return AnalyzeContext (points-to relations)
    TaintAnalyzer->>+PathFinder: Find paths from sources to sinks
    PathFinder->>+Sanitizer: Filter potential vulnerability paths
    Sanitizer->>-PathFinder: Return valid vulnerability paths
    PathFinder->>-TaintAnalyzer: Return vulnerability paths
    TaintAnalyzer->>+ResultGenerator: Generate results
    ResultGenerator->>-APKProcessor: Create JSON and HTML reports
    APKProcessor->>-User: Return vulnerability reports
```

Sources: [doc/zh/overview.md:28-67](), [doc/en/overview.md:14-52]()

## Key Components

### APK Processor

The APK Processor extracts basic information from Android APK files, including:
- Exported components
- Manifest information
- Potential manifest-related vulnerabilities
- Decompiled Java code using jadx for reference in vulnerability reports

Sources: [doc/zh/overview.md:28-30](), [doc/en/overview.md:14-16]()

### Code Preprocessor

The Code Preprocessor performs three main functions:
1. Generates Static Single Assignment (SSA) form
2. Builds the basic call graph
3. Patches various instructions according to configuration, including callback injection

Sources: [doc/zh/overview.md:32-38](), [doc/en/overview.md:18-24]()

### Rule Parser

The Rule Parser translates user-defined rules from JSON into concrete source and sink specifications. It then identifies relevant analysis entry points based on rule configuration and generates `TaintAnalyzer` objects, which represent a combination of source, sink, and entry point information.

Sources: [doc/zh/overview.md:40-43](), [doc/en/overview.md:26-28]()

### Pointer and Data Flow Analysis

This component performs an in-depth pointer analysis starting from specified entry points. It generates an `AnalyzeContext` that contains:
- Point-to relationships (which pointers can point to which memory locations)
- Data flow relationships (how data flows through the application)

The analysis is based on the academic paper: "P/Taint: unified points-to and taint analysis" (https://dl.acm.org/doi/10.1145/3133926).

Sources: [doc/zh/overview.md:45-49](), [doc/en/overview.md:30-34]()

### Vulnerability Detection

The vulnerability detection module uses:
1. The `TaintAnalyzer` to identify source and sink points
2. The `AnalyzeContext` to obtain data flow information
3. Rule-defined sanitizers to filter out false positives

It searches for paths from sources to sinks in the data flow graph. When a path is found that isn't filtered by sanitizers, it's recorded as a vulnerability.

Sources: [doc/zh/overview.md:51-59](), [doc/en/overview.md:36-44]()

### Result Generation

Each identified vulnerability is presented in a user-readable format. The system generates:
- A comprehensive `results.json` file containing all vulnerability information
- Detailed HTML reports for individual vulnerabilities with path information

Sources: [doc/zh/overview.md:66-67](), [doc/en/overview.md:50-52]()

## Configuration System

AppShark uses a JSON5-based configuration system. The basic configuration includes:

| Configuration Field | Description | Default |
|---------------------|-------------|---------|
| apkPath | Path to the APK file to analyze | Required |
| out | Path to the output directory | ./out |
| rules | Rules to apply (comma-separated) | All JSONs in rulePath |
| rulePath | Directory containing rule definitions | ./config/rules |
| maxPointerAnalyzeTime | Timeout in seconds for analysis from an entry point | - |
| debugRule | Rule name that enables logging for debugging | - |

Additional configuration options are available in `net.bytedance.security.app.ArgumentConfig`.

Sources: [README.md:42-60]()

## Rule System

The rule system allows defining what constitutes a vulnerability through JSON files. Rules typically include:

- Sources: Where sensitive data originates
- Sinks: Where data shouldn't flow to
- Sanitizers: Filters that can validate data, preventing false positives
- Analysis modes: Different approaches to analysis based on needs

Sources: [doc/zh/overview.md:40-43](), [doc/en/overview.md:26-28]()

## Results Format

The analysis results include:

- Basic app information (name, package name, SDK versions)
- Security vulnerabilities grouped by category
- Each vulnerability includes:
  - Category information
  - Severity and possibility ratings
  - Source and sink locations
  - Data flow path
  - URL to a detailed HTML report

Sources: [README.md:67-145]()

---

