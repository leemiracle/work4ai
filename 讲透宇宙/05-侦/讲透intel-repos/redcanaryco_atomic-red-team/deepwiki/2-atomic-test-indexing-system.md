<!-- source: DeepWiki mcp.deepwiki.com · repo redcanaryco/atomic-red-team · page 2 Atomic Test Indexing System · fetched 2026-11-19 -->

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

