<!-- source: DeepWiki mcp.deepwiki.com · repo redcanaryco/atomic-red-team · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/assign-labels.yml](.github/workflows/assign-labels.yml)
- [.github/workflows/generate-docs.yml](.github/workflows/generate-docs.yml)
- [.github/workflows/validate-atomics.yml](.github/workflows/validate-atomics.yml)
- [Gemfile](Gemfile)
- [README.md](README.md)
- [atomic-red-team.gemspec](atomic-red-team.gemspec)
- [atomic_red_team/guid.py](atomic_red_team/guid.py)
- [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer-windows.json](atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer-windows.json)
- [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer.json](atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer.json)
- [atomics/Indexes/Indexes-CSV/index.csv](atomics/Indexes/Indexes-CSV/index.csv)
- [atomics/Indexes/Indexes-CSV/windows-index.csv](atomics/Indexes/Indexes-CSV/windows-index.csv)
- [atomics/Indexes/Indexes-Markdown/index.md](atomics/Indexes/Indexes-Markdown/index.md)
- [atomics/Indexes/Indexes-Markdown/windows-index.md](atomics/Indexes/Indexes-Markdown/windows-index.md)
- [atomics/Indexes/Matrices/matrix.md](atomics/Indexes/Matrices/matrix.md)
- [atomics/Indexes/Matrices/windows-matrix.md](atomics/Indexes/Matrices/windows-matrix.md)
- [atomics/Indexes/index.yaml](atomics/Indexes/index.yaml)
- [atomics/Indexes/windows-index.yaml](atomics/Indexes/windows-index.yaml)
- [atomics/T1003/T1003.md](atomics/T1003/T1003.md)
- [atomics/T1020/T1020.yaml](atomics/T1020/T1020.yaml)
- [atomics/T1033/T1033.yaml](atomics/T1033/T1033.yaml)
- [atomics/T1083/T1083.md](atomics/T1083/T1083.md)
- [atomics/T1112/T1112.md](atomics/T1112/T1112.md)
- [atomics/used_guids.txt](atomics/used_guids.txt)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



Atomic Red Team is a comprehensive security testing framework that provides a library of "atomic tests" mapped to the MITRE ATT&CK® framework. This document introduces the core components, architecture, and workflow of the Atomic Red Team framework, helping security professionals understand how to use it to test their defenses against known adversary tactics and techniques.

The purpose of this page is to provide a high-level understanding of the Atomic Red Team system, its components, and how they interrelate. For detailed information about specific aspects, refer to the relevant sections in the documentation.

Sources: [README.md:8-11]()

## What is Atomic Red Team?

Atomic Red Team is an open-source project that enables security teams to test their detection and response capabilities against real-world attack techniques. It provides a collection of small, highly portable, and community-developed detection tests that can be executed to validate security controls.

The framework organizes tests according to the MITRE ATT&CK matrix, which categorizes adversary tactics and techniques based on real-world observations. This allows security teams to:

1. Test specific attack techniques
2. Validate that their security monitoring is detecting malicious behaviors
3. Measure response times and effectiveness
4. Identify gaps in detection coverage

Sources: [README.md:8-20](), [atomic-red-team.gemspec:7-8]()

## Core Components and Architecture

The Atomic Red Team framework consists of four main components that work together to provide a comprehensive testing experience.

```mermaid
graph TD
    subgraph "Core Components"
        IndexSystem["Atomic Test Indexing System"] --> AtomicTests["Atomic Test Definitions"]
        AtomicTests --> ValidationSystem["Test Management & Validation"]
        ValidationSystem --> DocumentationSystem["Documentation Generation"]
        DocumentationSystem --> IndexSystem
    end
    
    subgraph "Test Categories by Platform"
        AtomicTests --> Windows["Windows Tests\n(427+ Tests)"]
        AtomicTests --> Linux["Linux Tests\n(143+ Tests)"]
        AtomicTests --> MacOS["macOS Tests\n(131+ Tests)"]
        AtomicTests --> Cloud["Cloud Platform Tests\n(89+ Tests)"]
        AtomicTests --> Container["Container Tests\n(42+ Tests)"]
    end
    
    subgraph "User Interaction"
        Users["Security Teams"] --> ExecutionFramework["Execution Framework\n(e.g., Invoke-Atomic)"]
        ExecutionFramework --> AtomicTests
        Users --> CommandLine["Direct Command Line Execution"]
        CommandLine --> AtomicTests
    end
```

### Atomic Test Definitions

At the core of the framework are the atomic test definitions, which are individual YAML files organized by MITRE ATT&CK technique ID. Each test represents a specific implementation of an attack technique and includes metadata, input arguments, dependencies, and execution commands.

### Atomic Test Indexing System

The indexing system organizes all the atomic tests and makes them discoverable through various formats (YAML, CSV, Markdown) and visualizations (ATT&CK Navigator Layers, Matrices).

### Test Management & Validation

This component ensures that all tests adhere to the required format and standards. It includes CI/CD workflows that validate tests when they are contributed or modified.

### Documentation Generation

The documentation generation system automatically creates documentation from the test definitions, making it easy to understand and use the tests.

Sources: [atomics/Indexes/index.yaml:1-201](), [README.md:8-46]()

## Atomic Test Structure

Each atomic test is defined in a structured YAML format that includes all the information needed to understand and execute the test.

```mermaid
graph TD
    YAML["Atomic Test YAML"] --> Technique["ATT&CK Technique ID"]
    YAML --> DisplayName["Display Name"]
    YAML --> AtomicTests["Atomic Tests Array"]
    
    AtomicTests --> Test["Atomic Test"]
    Test --> Name["Name"]
    Test --> GUID["Auto-Generated GUID"]
    Test --> Description["Description"]
    Test --> Platforms["Supported Platforms"]
    Test --> InputArgs["Input Arguments"]
    Test --> Dependencies["Dependencies"]
    Test --> Executor["Executor"]
    
    InputArgs --> ArgName["Argument Name"]
    InputArgs --> ArgDesc["Argument Description"]
    InputArgs --> ArgType["Argument Type"]
    InputArgs --> ArgDefault["Default Value"]
    
    Dependencies --> DepDesc["Dependency Description"]
    Dependencies --> PrereqCmd["Prerequisite Check Command"]
    Dependencies --> GetPrereqCmd["Get Prerequisite Command"]
    
    Executor --> ExecName["Executor Name\n(command_prompt, powershell, sh, etc.)"]
    Executor --> ExecCommand["Command to Execute"]
    Executor --> CleanupCmd["Cleanup Command"]
    Executor --> Elevation["Elevation Required (True/False)"]
```

### Key Components of an Atomic Test

- **Technique ID**: The MITRE ATT&CK technique ID that the test implements
- **Display Name**: Human-readable name of the technique
- **Atomic Tests**: Array of individual test implementations for a technique
- **GUID**: A unique identifier for each test
- **Supported Platforms**: The platforms on which the test can be run (Windows, macOS, Linux, etc.)
- **Input Arguments**: Parameters that can be customized when running the test
- **Dependencies**: Required software or configurations needed for the test
- **Executor**: Defines how to run the test, including the command and cleanup

Here's an example of a simple atomic test structure:

```yaml
attack_technique: T1033
display_name: System Owner/User Discovery
atomic_tests:
- name: System Owner/User Discovery
  auto_generated_guid: 4c4959bf-addf-4b4a-be86-8d09cc1857aa
  description: |
    Identify System owner or users on an endpoint.
  supported_platforms:
  - windows
  input_arguments:
    computer_name:
      description: Name of remote computer
      type: string
      default: localhost
  executor:
    command: |
      cmd.exe /C whoami
      wmic useraccount get /ALL
      quser /SERVER:"#{computer_name}"
    name: command_prompt
```

Sources: [atomics/T1033/T1033.yaml:1-28](), [atomics/Indexes/index.yaml:102-136]()

## Test Execution Flow

When an atomic test is executed, it follows a specific flow to ensure that dependencies are met and cleanup is performed properly.

```mermaid
graph TD
    Start["Start Test Execution"] --> CheckDeps["Check Dependencies"]
    CheckDeps -->|"Dependencies Satisfied"| ExecuteTest["Execute Test Command"]
    CheckDeps -->|"Dependencies Missing"| InstallDeps["Install Dependencies"]
    InstallDeps --> ExecuteTest
    ExecuteTest --> Cleanup["Run Cleanup Commands"]
    Cleanup --> End["End Test Execution"]
```

1. **Check Dependencies**: Verify that all required dependencies are present
2. **Install Dependencies**: If dependencies are missing, attempt to install them
3. **Execute Test**: Run the main test command
4. **Cleanup**: Perform any necessary cleanup actions

This flow ensures that tests can be run consistently across different environments and that they leave the system in a clean state after execution.

Sources: [atomics/Indexes/index.yaml:102-136]()

## Indexing System

The Atomic Red Team indexing system is crucial for organizing and providing access to all the atomic tests. It creates various index formats to make tests discoverable and usable in different contexts.

```mermaid
graph TD
    AtomicYAML["Atomic Test YAML Files"] --> MasterIndex["Master Index\n(index.yaml)"]
    
    MasterIndex --> PlatformIndexes["Platform-Specific Indexes"]
    PlatformIndexes --> WindowsIndex["Windows Index\n(windows-index.yaml)"]
    PlatformIndexes --> LinuxIndex["Linux Index\n(linux-index.yaml)"]
    PlatformIndexes --> MacOSIndex["macOS Index\n(macos-index.yaml)"]
    PlatformIndexes --> CloudIndex["Cloud Index\n(iaas-index.yaml)"]
    
    MasterIndex --> OutputFormats["Output Formats"]
    OutputFormats --> CSVIndex["CSV Indexes\n(index.csv, windows-index.csv, etc.)"]
    OutputFormats --> MDIndex["Markdown Indexes\n(index.md, windows-index.md, etc.)"]
    OutputFormats --> NavigatorLayers["ATT&CK Navigator Layers\n(art-navigator-layer.json, etc.)"]
    OutputFormats --> Matrices["ATT&CK Matrices\n(matrix.md, windows-matrix.md, etc.)"]
    
    GUIDTracker["GUID Tracking\n(used_guids.txt)"] --- MasterIndex
```

### Master Index

The master index (`index.yaml`) aggregates all atomic tests from individual YAML files. It serves as the source of truth for all test data.

### Platform-Specific Indexes

Platform-specific indexes filter the master index to include only tests relevant to specific platforms:
- `windows-index.yaml`: Windows-specific tests
- `linux-index.yaml`: Linux-specific tests
- `macos-index.yaml`: macOS-specific tests
- `iaas-index.yaml`: Cloud platform tests

### Output Formats

The indexing system generates multiple output formats for different use cases:

- **CSV Indexes**: Tabular representation of tests for spreadsheet applications
- **Markdown Indexes**: Human-readable documentation of tests
- **ATT&CK Navigator Layers**: Visualization files for the MITRE ATT&CK Navigator
- **ATT&CK Matrices**: Matrix-style representation of techniques and tests

### GUID Tracking

Each atomic test has a unique GUID (Globally Unique Identifier) that is tracked in the `used_guids.txt` file to prevent duplication.

Sources: [atomics/Indexes/index.yaml:1-201](), [atomics/used_guids.txt:1-100](), [atomics/Indexes/Indexes-CSV/index.csv:1-30](), [atomics/Indexes/Indexes-Markdown/index.md:1-150](), [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer.json:1-50](), [atomics/Indexes/Matrices/matrix.md:1-6]()

## ATT&CK Coverage and Relationships

The Atomic Red Team framework is mapped to the MITRE ATT&CK framework, which categorizes adversary tactics and techniques based on real-world observations.

```mermaid
graph TD
    subgraph "MITRE ATT&CK Tactics"
        TA0001["Initial Access"]
        TA0002["Execution"]
        TA0003["Persistence"]
        TA0004["Privilege Escalation"]
        TA0005["Defense Evasion"]
        TA0006["Credential Access"]
        TA0007["Discovery"]
        TA0008["Lateral Movement"]
        TA0009["Collection"]
        TA0011["Command and Control"]
        TA0010["Exfiltration"]
        TA0040["Impact"]
    end
    
    subgraph "Example Techniques"
        T1055["Process Injection"]
        T1055.011["T1055.011: Extra Window Memory Injection"]
        T1218["Signed Binary Proxy Execution"]
        T1218.011["T1218.011: Rundll32"]
        T1003["OS Credential Dumping"]
        T1033["System Owner/User Discovery"]
    end
    
    TA0005 --> T1055
    T1055 --> T1055.011
    TA0005 --> T1218
    T1218 --> T1218.011
    TA0006 --> T1003
    TA0007 --> T1033
```

### ATT&CK Matrix Coverage

The framework currently covers a wide range of MITRE ATT&CK techniques across all tactics:

| Tactic | Number of Atomic Tests |
|--------|------------------------|
| Initial Access | 12+ tests |
| Execution | 89+ tests |
| Persistence | 103+ tests |
| Privilege Escalation | 76+ tests |
| Defense Evasion | 146+ tests |
| Credential Access | 57+ tests |
| Discovery | 107+ tests |
| Lateral Movement | 24+ tests |
| Collection | 37+ tests |
| Exfiltration | 18+ tests |
| Command and Control | 45+ tests |
| Impact | 27+ tests |

> Note: The numbers above represent approximate counts and may change as new tests are added.

Sources: [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer.json:1-50](), [atomics/Indexes/Matrices/matrix.md:1-6](), [atomics/Indexes/Indexes-CSV/index.csv:1-30]()

## Execution Methods

There are two primary ways to execute Atomic Red Team tests:

### 1. Direct Command Line Execution

Tests can be executed directly from the command line by copying and running the commands defined in the test. This method requires no installation but offers limited functionality.

### 2. Execution Frameworks

For a more robust testing experience, several execution frameworks are available:

- **Invoke-Atomic**: A PowerShell framework for executing Atomic Red Team tests
- **Other community-developed frameworks**

These frameworks provide additional features such as:
- Parameter substitution
- Dependency handling
- Test filtering
- Reporting

Sources: [README.md:14-19]()

## Contribution and Development

Atomic Red Team is an open-source, community-driven project that welcomes contributions from security professionals.

### Contribution Process

1. **Fork the repository**: Create your own copy of the repository
2. **Make changes**: Add or modify atomic tests
3. **Submit a pull request**: Request that your changes be incorporated
4. **Automated validation**: CI/CD workflows validate your changes
5. **Review and merge**: Maintainers review and approve your changes

### Validation System

The project uses a validation system to ensure that all contributions meet the required standards:

```mermaid
graph TD
    PR["Pull Request Created"] --> ValidateWorkflow["validate-atomics Workflow"]
    ValidateWorkflow --> ValidateFormat["Validate Test Format"]
    ValidateFormat -->|"Valid"| AssignLabels["Assign Labels"]
    ValidateFormat -->|"Invalid"| FailWorkflow["Workflow Fails"]
    AssignLabels --> ReviewPR["PR Review"]
    ReviewPR -->|"Approved"| MergePR["Merge PR"]
    MergePR --> GenerateDocs["Generate Documentation"]
    GenerateDocs --> UpdateCounter["Update Test Counter"]
```

The validation system ensures that:
- Tests follow the correct YAML structure
- GUIDs are unique
- Required fields are present
- Syntax is correct

Sources: [.github/workflows/validate-atomics.yml:1-31](), [.github/workflows/generate-docs.yml:1-36](), [.github/workflows/assign-labels.yml:1-20]()

## Conclusion

Atomic Red Team provides a comprehensive framework for testing security controls against real-world attack techniques. Its well-organized structure, extensive test library, and strong community support make it an invaluable tool for security teams looking to validate their defenses.

By understanding the core components and architecture of Atomic Red Team, security professionals can effectively leverage this framework to improve their security posture and ensure they are prepared to detect and respond to various attack techniques.

For more detailed information about specific aspects of the framework, refer to the other sections of the documentation.

---

