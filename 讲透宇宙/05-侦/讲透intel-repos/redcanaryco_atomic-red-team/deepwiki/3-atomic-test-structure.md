<!-- source: DeepWiki mcp.deepwiki.com · repo redcanaryco/atomic-red-team · page 3 Atomic Test Structure · fetched 2026-11-19 -->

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

