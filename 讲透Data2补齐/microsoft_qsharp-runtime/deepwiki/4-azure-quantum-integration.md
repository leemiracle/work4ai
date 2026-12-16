<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/qsharp-runtime · page 4 Azure Quantum Integration · fetched 2026-11-22 -->

# Azure Quantum Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Azure/Azure.Quantum.Client/SubmitterFactory.cs](src/Azure/Azure.Quantum.Client/SubmitterFactory.cs)
- [src/Simulation/Core/Submitters/SubmissionOptions.cs](src/Simulation/Core/Submitters/SubmissionOptions.cs)
- [src/Simulation/EntryPointDriver.Tests/Tests.fs](src/Simulation/EntryPointDriver.Tests/Tests.fs)
- [src/Simulation/EntryPointDriver/Azure/Azure.cs](src/Simulation/EntryPointDriver/Azure/Azure.cs)
- [src/Simulation/EntryPointDriver/Azure/AzureSettings.cs](src/Simulation/EntryPointDriver/Azure/AzureSettings.cs)
- [src/Simulation/EntryPointDriver/Driver.cs](src/Simulation/EntryPointDriver/Driver.cs)
- [src/Simulation/EntryPointDriver/DriverSettings.cs](src/Simulation/EntryPointDriver/DriverSettings.cs)
- [src/Simulation/Simulators.Tests/CoreTests.cs](src/Simulation/Simulators.Tests/CoreTests.cs)
- [src/Simulation/Simulators.Tests/TestProjects/QirExe/QirExe.csproj](src/Simulation/Simulators.Tests/TestProjects/QirExe/QirExe.csproj)

</details>



The Azure Quantum Integration system provides cloud quantum computing capabilities for the Q# runtime, enabling developers to submit Q# programs and QIR code to Azure Quantum services and various quantum hardware providers. This system handles workspace management, authentication, job submission, and target-specific optimizations for quantum cloud execution.

For information about local quantum simulation, see [Quantum Simulators](#2). For details about QIR compilation and execution infrastructure, see [QIR System](#3). For command-line testing and validation frameworks, see [Testing Infrastructure](#5).

## System Architecture

The Azure Quantum integration is built around the `EntryPointDriver` which provides a command-line interface for submitting quantum programs to cloud services. The system supports multiple execution targets including quantum hardware from IonQ, Quantinuum, QCI, and Rigetti, as well as Microsoft's quantum simulators and resource estimators.

```mermaid
graph TB
    subgraph "Command Line Interface"
        EPD["EntryPointDriver"] --> CMD["Commands"]
        CMD --> SIM["simulate"]
        CMD --> SUB["submit"] 
        CMD --> GEN["generateazurepayload"]
    end
    
    subgraph "Azure Integration Layer"
        AZURE["Azure.cs"] --> SETTINGS["AzureSettings"]
        AZURE --> SUBMITTER_FACTORY["SubmitterFactory"]
        SETTINGS --> WORKSPACE["Workspace"]
        SETTINGS --> AUTH["Authentication"]
    end
    
    subgraph "Submission Types"
        QS_SUB["QSharpSubmission"] 
        QIR_SUB["QirSubmission"]
        SUBMITTER_FACTORY --> QS_SUB
        SUBMITTER_FACTORY --> QIR_SUB
    end
    
    subgraph "Target Platforms"
        MS_EST["microsoft.estimator"]
        IONQ["ionq.*"]
        QUANTINUUM["quantinuum.*"] 
        QCI["qci.*"]
        RIGETTI["rigetti.*"]
    end
    
    EPD --> AZURE
    QS_SUB --> MS_EST
    QIR_SUB --> IONQ
    QIR_SUB --> QUANTINUUM
    QIR_SUB --> QCI
    QIR_SUB --> RIGETTI
    QIR_SUB --> MS_EST
```

Sources: [src/Simulation/EntryPointDriver/Driver.cs:1-602](), [src/Simulation/EntryPointDriver/Azure/Azure.cs:1-456](), [src/Azure/Azure.Quantum.Client/SubmitterFactory.cs:1-232]()

## Entry Point Driver Interface

The `Driver` class provides the main command-line interface with three primary commands. Each command supports different Azure Quantum submission options and target configurations.

```mermaid
graph LR
    subgraph "Driver Commands"
        DRIVER["Driver.Run()"] --> SIMULATE["simulate command"]
        DRIVER --> SUBMIT["submit command"] 
        DRIVER --> GENERATE["generateazurepayload command"]
    end
    
    subgraph "Command Options"
        SIMULATE --> SIM_OPTS["--simulator<br/>--target"]
        SUBMIT --> SUB_OPTS["--subscription<br/>--resource-group<br/>--workspace<br/>--target<br/>--location<br/>--shots<br/>--credential"]
        GENERATE --> GEN_OPTS["--target<br/>--verbose"]
    end
    
    subgraph "Option Validation"
        SUB_OPTS --> VAL["AddOptionIfAvailable()"]
        VAL --> MUTUAL["MarkOptionsAsMutuallyExclusive()"]
    end
```

The driver handles option conflicts and provides validation for mutually exclusive options like `--base-uri` and `--location`. Command-line arguments are processed through `System.CommandLine` with custom validators.

Sources: [src/Simulation/EntryPointDriver/Driver.cs:220-258](), [src/Simulation/EntryPointDriver/Driver.cs:475-509](), [src/Simulation/EntryPointDriver/Driver.cs:363-389]()

## Azure Workspace Management

The `AzureSettings` class manages Azure Quantum workspace configuration, authentication, and submission parameters. It supports multiple authentication methods and handles workspace creation with proper credentials.

| Setting | Purpose | Default |
|---------|---------|---------|
| `Subscription` | Azure subscription ID | Required |
| `ResourceGroup` | Azure resource group name | Required |
| `Workspace` | Azure Quantum workspace name | Required |
| `Target` | Quantum hardware or simulator target | None |
| `Location` | Azure region for the workspace | Extracted from BaseUri |
| `Credential` | Authentication method | `CredentialType.Default` |
| `Shots` | Number of program executions | 500 |

```mermaid
graph TB
    subgraph "Authentication Flow"
        SETTINGS["AzureSettings"] --> CRED_CHECK{"AadToken exists?"}
        CRED_CHECK -->|Yes| AAD_CRED["AADTokenCredential"]
        CRED_CHECK -->|No| CRED_FACTORY["CredentialFactory.CreateCredential()"]
        CRED_FACTORY --> DEFAULT["CredentialType.Default"]
        CRED_FACTORY --> CLI["CredentialType.CLI"]
        CRED_FACTORY --> VS["CredentialType.VisualStudio"]
        CRED_FACTORY --> INTERACTIVE["CredentialType.Interactive"]
    end
    
    subgraph "Workspace Creation"
        AAD_CRED --> WORKSPACE["Workspace()"]
        DEFAULT --> WORKSPACE
        CLI --> WORKSPACE
        VS --> WORKSPACE
        INTERACTIVE --> WORKSPACE
        WORKSPACE --> CLIENT_OPTS["CreateClientOptions()"]
    end
```

Sources: [src/Simulation/EntryPointDriver/Azure/AzureSettings.cs:139-149](), [src/Simulation/EntryPointDriver/Azure/AzureSettings.cs:177-190](), [src/Simulation/EntryPointDriver/Azure/AzureSettings.cs:27-41]()

## Target Platforms and Hardware Providers

The `SubmitterFactory` uses regex patterns to match target names to appropriate submitters for different quantum hardware providers. Each provider supports specific target capabilities and submission types.

```mermaid
graph TB
    subgraph "Target Pattern Matching"
        FACTORY["SubmitterFactory"] --> MS_PATTERN["microsoft\.simulator\.([\w-_]+\.)*[\w-_]+"]
        FACTORY --> MS_EST_PATTERN["microsoft\.estimator(\.[\w-_]+)?"]
        FACTORY --> IONQ_PATTERN["ionq\.([\w-_]+\.)*[\w-_]+"]
        FACTORY --> QUANTINUUM_PATTERN["quantinuum\.([\w-_]+\.)*[\w-_]+"]
        FACTORY --> QCI_PATTERN["qci\.([\w-_]+\.)*[\w-_]+"]
        FACTORY --> RIGETTI_PATTERN["rigetti\.([\w-_]+\.)*[\w-_]+"]
    end
    
    subgraph "Submitter Types"
        MS_PATTERN --> MS_SUBMITTER["MicrosoftSimulatorSubmitter"]
        MS_EST_PATTERN --> MS_EST_SUBMITTER["MicrosoftEstimatorSubmitter"] 
        IONQ_PATTERN --> IONQ_SUBMITTER["IonQQirSubmitter"]
        QUANTINUUM_PATTERN --> QUANTINUUM_SUBMITTER["QuantinuumQirSubmitter"]
        QCI_PATTERN --> QCI_SUBMITTER["QCIQirSubmitter"]
        RIGETTI_PATTERN --> RIGETTI_SUBMITTER["RigettiQirSubmitter"]
    end
    
    subgraph "Target Capabilities"
        MS_SUBMITTER --> FULL_COMP["FullComputation"]
        MS_EST_SUBMITTER --> FULL_COMP
        IONQ_SUBMITTER --> BASIC_EXEC["BasicExecution"]
        QUANTINUUM_SUBMITTER --> ADAPTIVE["AdaptiveExecution"]
        QUANTINUUM_SUBMITTER --> BASIC_EXEC
        QCI_SUBMITTER --> ADAPTIVE
        QCI_SUBMITTER --> BASIC_EXEC
        RIGETTI_SUBMITTER --> BASIC_EXEC
    end
```

Sources: [src/Azure/Azure.Quantum.Client/SubmitterFactory.cs:25-55](), [src/Azure/Azure.Quantum.Client/SubmitterFactory.cs:147-168]()

## Submission Workflow

The Azure submission process handles both Q# and QIR submissions through different pathways, with validation, authentication, and job management.

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant Driver as "Driver.Submit()"
    participant Azure as "Azure.Submit()"
    participant Factory as "SubmitterFactory"
    participant Submitter as "IQirSubmitter/IQSharpSubmitter"
    participant Workspace as "Azure Workspace"
    
    CLI->>Driver: submit command with args
    Driver->>Azure: Submit(settings, qsSubmission, qirSubmission)
    
    alt QIR submission available
        Azure->>Factory: QirSubmitter(settings)
        Factory-->>Azure: IQirSubmitter instance
        Azure->>Submitter: SubmitAsync(qirStream, entryPoint, args)
    else Q# submission only
        Azure->>Factory: QSharpSubmitter(settings) 
        Factory-->>Azure: IQSharpSubmitter instance
        Azure->>Submitter: SubmitAsync(entryPointInfo, argument)
    end
    
    Submitter->>Workspace: CreateWorkspace()
    Workspace-->>Submitter: Authenticated workspace
    Submitter->>Workspace: Submit job
    Workspace-->>Submitter: IQuantumMachineJob
    Submitter-->>Azure: Job result
    Azure-->>CLI: Display job URI or ID
```

The submission workflow includes dry run validation, error handling for Azure Quantum exceptions, and different output formats for job results.

Sources: [src/Simulation/EntryPointDriver/Azure/Azure.cs:67-108](), [src/Simulation/EntryPointDriver/Azure/Azure.cs:187-201](), [src/Simulation/EntryPointDriver/Azure/Azure.cs:209-260]()

## Submission Options and Job Parameters

The `SubmissionOptions` class encapsulates job configuration parameters that are passed to Azure Quantum services. These options control execution behavior and provide metadata for submitted jobs.

```mermaid
graph LR
    subgraph "SubmissionOptions Configuration"
        OPTIONS["SubmissionOptions"] --> FRIENDLY["FriendlyName"]
        OPTIONS --> SHOTS["Shots"] 
        OPTIONS --> INPUT_PARAMS["InputParams"]
        OPTIONS --> TARGET_CAP["TargetCapability"]
    end
    
    subgraph "Default Values"
        FRIENDLY --> EMPTY_NAME["\"\""]
        SHOTS --> DEFAULT_SHOTS["500"]
        INPUT_PARAMS --> EMPTY_DICT["ImmutableDictionary.Empty"]
        TARGET_CAP --> EMPTY_CAP["\"\""]
    end
    
    subgraph "Job Parameters Parsing" 
        CLI_PARAMS["--job-params key=value"] --> PARSE["Parsers.ParseDictionary()"]
        PARSE --> KEY_VALUE["KeyValuePair<string,string>"]
        KEY_VALUE --> INPUT_PARAMS
    end
```

Job parameters support key-value pairs passed through the `--job-params` command-line option, allowing target-specific configuration. The parsing handles extra equals signs in values as part of the value string.

Sources: [src/Simulation/Core/Submitters/SubmissionOptions.cs:1-66](), [src/Simulation/EntryPointDriver/Driver.cs:115-121](), [src/Simulation/EntryPointDriver.Tests/Tests.fs:985-1018]()

---

