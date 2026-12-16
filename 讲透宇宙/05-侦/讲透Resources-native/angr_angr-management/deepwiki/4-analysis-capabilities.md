<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr-management · page 4 Analysis Capabilities · fetched 2026-11-16 -->

# Analysis Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angrmanagement/data/analysis_options.py](angrmanagement/data/analysis_options.py)
- [angrmanagement/data/jobs/__init__.py](angrmanagement/data/jobs/__init__.py)
- [angrmanagement/data/jobs/cfg_generation.py](angrmanagement/data/jobs/cfg_generation.py)
- [angrmanagement/data/jobs/code_tagging.py](angrmanagement/data/jobs/code_tagging.py)
- [angrmanagement/data/jobs/ddg_generation.py](angrmanagement/data/jobs/ddg_generation.py)
- [angrmanagement/data/jobs/deobfuscation.py](angrmanagement/data/jobs/deobfuscation.py)
- [angrmanagement/data/jobs/flirt_signature_recognition.py](angrmanagement/data/jobs/flirt_signature_recognition.py)
- [angrmanagement/data/jobs/job.py](angrmanagement/data/jobs/job.py)
- [angrmanagement/data/jobs/loading.py](angrmanagement/data/jobs/loading.py)
- [angrmanagement/data/jobs/prototype_finding.py](angrmanagement/data/jobs/prototype_finding.py)
- [angrmanagement/data/jobs/simgr_explore.py](angrmanagement/data/jobs/simgr_explore.py)
- [angrmanagement/data/jobs/simgr_step.py](angrmanagement/data/jobs/simgr_step.py)
- [angrmanagement/data/jobs/variable_recovery.py](angrmanagement/data/jobs/variable_recovery.py)
- [angrmanagement/data/jobs/vfg_generation.py](angrmanagement/data/jobs/vfg_generation.py)
- [angrmanagement/ui/dialogs/analysis_options.py](angrmanagement/ui/dialogs/analysis_options.py)
- [angrmanagement/ui/dialogs/load_binary.py](angrmanagement/ui/dialogs/load_binary.py)
- [angrmanagement/ui/toolbars/nav_toolbar.py](angrmanagement/ui/toolbars/nav_toolbar.py)

</details>



This document provides an overview of the binary analysis capabilities available in angr-management. It covers the various types of analyses that can be performed, how they are configured, and the workflow for executing them. For information about the user interface components used to visualize analysis results, see [User Interface](#3).

## Overview of Analysis Features

angr-management provides a comprehensive suite of binary analysis capabilities powered by the angr framework. These analyses help users understand program behavior, recover semantic information, and perform various security assessments. Analysis tasks run as background jobs to maintain UI responsiveness, with results integrated into the interactive display.

```mermaid
flowchart TD
    subgraph "Analysis Capabilities"
        BinaryLoading["Binary Loading"]
        CFG["Control Flow Analysis"]
        VarRec["Variable Recovery"]
        FuncSig["Function Signature Matching"]
        CodeTag["Code Tagging"]
        Decomp["Decompilation"]
        SymExec["Symbolic Execution"]
        Deobfuscation["API Deobfuscation"]
    end

    BinaryLoading --> |"Provides base"| CFG
    CFG --> |"Identifies functions"| VarRec
    CFG --> |"Identifies functions"| FuncSig
    CFG --> |"Identifies functions"| CodeTag
    CFG --> |"Provides control flow"| Decomp
    VarRec --> |"Enhances"| Decomp
    FuncSig --> |"Names functions"| Decomp
    Decomp --> |"Provides lifted code"| SymExec
    Decomp --> |"Provides pseudocode"| Deobfuscation
```

Sources: [angrmanagement/data/jobs/__init__.py:1-31]()

## Binary Loading Process

Before any analysis can be performed, a binary must be loaded. The loading process allows users to configure architecture, operating system, loading options, and dependencies through an interactive dialog.

```mermaid
sequenceDiagram
    participant User
    participant LoadBinary as "LoadBinary Dialog"
    participant LoadBinaryJob as "LoadBinaryJob"
    participant angr as "angr.Project"
    participant Instance as "Instance (Data Model)"
    
    User->>LoadBinary: Select file
    LoadBinary->>LoadBinaryJob: Create job with options
    LoadBinaryJob->>LoadBinary: Show configuration dialog
    User->>LoadBinary: Configure architecture, OS, etc.
    LoadBinary-->>LoadBinaryJob: Return configuration
    LoadBinaryJob->>angr: Create Project with options
    angr-->>LoadBinaryJob: Return Project instance
    LoadBinaryJob->>Instance: Update with new Project
    Instance-->>User: Update UI with loaded binary
```

The loading dialog allows configuration of:
- Binary architecture
- Operating system
- Base and entry addresses
- Debug information loading
- Library dependencies

Sources: [angrmanagement/ui/dialogs/load_binary.py:64-552](), [angrmanagement/data/jobs/loading.py:62-132]()

## Analysis System Architecture

Analyses in angr-management run as background jobs managed by the Job system. This allows the UI to remain responsive while computationally intensive analyses execute.

```mermaid
classDiagram
    class Job {
        +name: str
        +progress_percentage: float
        +state: JobState
        +run(ctx: JobContext)
        +finish()
    }
    
    class InstanceJob {
        +instance: Instance
    }
    
    class CFGGenerationJob {
        +cfg_args: dict
        +run(ctx: JobContext)
    }
    
    class VariableRecoveryJob {
        +variable_recovery_args: dict
        +run(ctx: JobContext)
    }
    
    class CodeTaggingJob {
        +run(ctx: JobContext)
    }
    
    class FlirtSignatureRecognitionJob {
        +run(ctx: JobContext)
    }
    
    Job <|-- InstanceJob
    InstanceJob <|-- CFGGenerationJob
    InstanceJob <|-- VariableRecoveryJob
    InstanceJob <|-- CodeTaggingJob
    InstanceJob <|-- FlirtSignatureRecognitionJob
```

The `JobContext` passed to each job's `run` method provides progress reporting and cancellation capabilities. Jobs update their progress and can be monitored from the UI while they run.

Sources: [angrmanagement/data/jobs/job.py:51-115](), [angrmanagement/data/jobs/cfg_generation.py:19-95](), [angrmanagement/data/jobs/variable_recovery.py:14-98](), [angrmanagement/data/jobs/code_tagging.py:12-32](), [angrmanagement/data/jobs/flirt_signature_recognition.py:17-32]()

## Analysis Configuration

angr-management provides a unified configuration system for analyses through the Analysis Options dialog. This dialog allows users to select which analyses to run and configure their parameters.

```mermaid
flowchart TD
    Start["Start Analysis"] --> AnalysisOptionsDialog["Analysis Options Dialog"]
    AnalysisOptionsDialog --> |"Configure"| CFGOptions["CFG Options"]
    AnalysisOptionsDialog --> |"Configure"| VarRecOptions["Variable Recovery Options"]
    AnalysisOptionsDialog --> |"Configure"| FlirtOptions["FLIRT Options"]
    AnalysisOptionsDialog --> |"Configure"| TaggingOptions["Code Tagging Options"]
    AnalysisOptionsDialog --> |"Configure"| DeobfOptions["API Deobfuscation Options"]
    
    CFGOptions --> |"Set parameters"| CFGConfigClass["CFGAnalysisConfiguration"]
    VarRecOptions --> |"Set parameters"| VarRecConfigClass["VariableRecoveryConfiguration"]
    FlirtOptions --> |"Set parameters"| FlirtConfigClass["FlirtAnalysisConfiguration"]
    TaggingOptions --> |"Set parameters"| TaggingConfigClass["CodeTaggingConfiguration"]
    DeobfOptions --> |"Set parameters"| DeobfConfigClass["APIDeobfuscationConfiguration"]
    
    CFGConfigClass --> RunAnalyses["Execute Selected Analyses"]
    VarRecConfigClass --> RunAnalyses
    FlirtConfigClass --> RunAnalyses
    TaggingConfigClass --> RunAnalyses
    DeobfConfigClass --> RunAnalyses
```

Each analysis has its own configuration class that defines available options:

| Analysis | Configuration Class | Key Options |
|----------|---------------------|------------|
| Control Flow Graph | CFGAnalysisConfiguration | Resolve indirect jumps, collect cross-references, scan mode |
| Variable Recovery | VariableRecoveryConfiguration | Number of workers, skip signature-matched functions |
| FLIRT Signature Matching | FlirtAnalysisConfiguration | (No specific options) |
| Code Tagging | CodeTaggingConfiguration | (No specific options) |
| API Deobfuscation | APIDeobfuscationConfiguration | (No specific options) |

Sources: [angrmanagement/data/analysis_options.py:171-339](), [angrmanagement/ui/dialogs/analysis_options.py:69-194]()

## Supported Analyses

### Control Flow Analysis (CFG)

The Control Flow Graph (CFG) analysis is a foundational analysis that identifies functions, basic blocks, and control flow within a binary. It serves as the basis for many other analyses.

```mermaid
flowchart TD
    CFGJob["CFGGenerationJob"] --> CFGAnalysis["angr.analyses.CFG"]
    CFGAnalysis --> CFModel["CFG Model"]
    CFGAnalysis --> CFB["Code Function Boundaries"]
    
    CFModel --> |"Stores"| Functions["Functions"]
    CFModel --> |"Stores"| Blocks["Basic Blocks"]
    CFModel --> |"Stores"| Edges["Control Flow Edges"]
    
    CFGJob --> |"Updates"| Instance["Instance"]
    Instance --> |"Notifies"| Views["UI Views"]
```

The CFG generation supports multiple configuration options:
- Scanning mode (disabled, smart scan, complete scan)
- Indirect jump resolution
- Cross-reference collection
- Data type inference
- Function start point specification

Sources: [angrmanagement/data/jobs/cfg_generation.py:19-95](), [angrmanagement/data/analysis_options.py:171-227]()

### Variable Recovery

The Variable Recovery analysis identifies stack variables, registers, and their relationships within functions. It also recovers calling conventions.

```mermaid
flowchart TD
    VarRecJob["VariableRecoveryJob"] --> CompleteCCC["CompleteCallingConventions Analysis"]
    CompleteCCC --> |"For each function"| VarRec["VariableRecovery Analysis"]
    
    VarRec --> StackVars["Stack Variables"]
    VarRec --> RegVars["Register Variables"]
    VarRec --> ArgTypes["Argument Types"]
    VarRec --> RetType["Return Type"]
    
    CompleteCCC --> |"Updates"| Instance["Instance"]
    Instance --> |"Enhances"| CodeView["Decompiler View"]
```

Variable recovery can be configured to:
- Run in parallel using multiple workers
- Skip functions already identified through signature matching
- Prioritize specific functions of interest

Sources: [angrmanagement/data/jobs/variable_recovery.py:14-98](), [angrmanagement/data/analysis_options.py:257-326]()

### Function Signature Matching (FLIRT)

FLIRT (Fast Library Identification and Recognition Technology) analysis identifies standard library functions in binaries by matching against known signatures.

```mermaid
flowchart TD
    FlirtJob["FlirtSignatureRecognitionJob"] --> FlirtAnalysis["angr.analyses.Flirt"]
    FlirtAnalysis --> |"Uses"| Signatures["FLIRT Signatures Database"]
    FlirtAnalysis --> |"Identifies"| LibFuncs["Library Functions"]
    
    LibFuncs --> |"Updates"| FunctionNames["Function Names"]
    LibFuncs --> |"Updates"| FunctionTypes["Function Prototypes"]
    
    FlirtJob --> |"Updates"| Instance["Instance"]
    Instance --> |"Improves"| FuncView["Functions View"]
```

FLIRT signature matching is architecture-dependent and automatically uses the signature database appropriate for the binary's architecture.

Sources: [angrmanagement/data/jobs/flirt_signature_recognition.py:17-32](), [angrmanagement/data/analysis_options.py:230-241]()

### Code Tagging

Code Tagging analysis adds semantic tags to functions based on features detected in their assembly code and referenced strings.

```mermaid
flowchart TD
    TaggingJob["CodeTaggingJob"] --> |"For each function"| CodeTaggingAnalysis["CodeTagging Analysis"]
    CodeTaggingAnalysis --> |"Analyzes"| Assembly["Assembly Instructions"]
    CodeTaggingAnalysis --> |"Analyzes"| Strings["Referenced Strings"]
    
    CodeTaggingAnalysis --> |"Produces"| Tags["Function Tags"]
    
    Tags --> |"Updates"| Functions["Function Objects"]
    Functions --> |"Enhances"| FuncView["Functions View"]
```

The Code Tagging analysis helps identify functions with specific behaviors such as:
- Cryptographic operations
- Networking functionality
- File operations
- Memory allocation
- String manipulation

Sources: [angrmanagement/data/jobs/code_tagging.py:12-32](), [angrmanagement/data/analysis_options.py:244-254]()

### Symbolic Execution

angr-management provides interfaces for symbolic execution through the Simulation Manager (SimgrStep and SimgrExplore jobs).

```mermaid
flowchart TD
    SimgrStepJob["SimgrStepJob"] --> |"Single step"| Simgr["Simulation Manager"]
    SimgrExploreJob["SimgrExploreJob"] --> |"Explore paths"| Simgr
    
    Simgr --> |"Contains"| States["Program States"]
    States --> |"Categorized as"| StateGroups["State Groups (active, found, etc.)"]
    
    Simgr --> |"Updates"| Instance["Instance"]
    Instance --> |"Visualized in"| SymexecView["Symbolic Execution View"]
```

Two main symbolic execution modes are supported:
1. **Step Mode**: Executes a single instruction or basic block
2. **Explore Mode**: Runs until specified target addresses are reached or avoided

Sources: [angrmanagement/data/jobs/simgr_step.py:12-41](), [angrmanagement/data/jobs/simgr_explore.py:12-48]()

### Other Analyses

Additional analyses available in angr-management include:

| Analysis | Purpose | Job Class |
|----------|---------|-----------|
| Decompilation | Produces pseudocode for functions | DecompileFunctionJob |
| API Deobfuscation | Identifies and clarifies obfuscated API calls | APIDeobfuscationJob |
| Dependency Analysis | Analyzes data dependencies between program elements | DependencyAnalysisJob |
| Value Flow Graph | Tracks value propagation through a function | VFGGenerationJob |
| Data Dependency Graph | Analyzes data dependencies between instructions | DDGGenerationJob |
| Function Prototype Finding | Recovers function declarations | PrototypeFindingJob |

These specialized analyses complement the primary analyses and provide deeper insights into specific aspects of the binary.

Sources: [angrmanagement/data/jobs/__init__.py:1-31](), [angrmanagement/data/jobs/deobfuscation.py:14-28](), [angrmanagement/data/jobs/vfg_generation.py:12-26](), [angrmanagement/data/jobs/ddg_generation.py:14-29](), [angrmanagement/data/jobs/prototype_finding.py:12-26]()

## Analysis Workflow

The typical workflow for analyzing a binary in angr-management follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant LoadBinary as "LoadBinary Dialog"
    participant Instance as "Instance"
    participant AnalysisOptions as "Analysis Options Dialog"
    participant JobManager as "Job Manager"
    participant Views as "UI Views"
    
    User->>LoadBinary: Load binary file
    LoadBinary->>Instance: Create project
    User->>AnalysisOptions: Configure analyses
    AnalysisOptions->>JobManager: Create and queue analysis jobs
    JobManager->>Instance: Update with analysis results
    Instance->>Views: Display analysis results
    User->>Views: Explore and interact with results
```

Each analysis builds upon previous analyses, with the CFG typically serving as the foundation. The user can choose which analyses to run based on their specific needs, and can run additional analyses later as needed.

Sources: [angrmanagement/ui/dialogs/analysis_options.py:69-194](), [angrmanagement/data/jobs/job.py:51-115]()

---

