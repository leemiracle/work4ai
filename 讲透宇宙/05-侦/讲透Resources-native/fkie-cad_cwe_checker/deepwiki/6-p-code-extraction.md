<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/cwe_checker · page 6 P-code Extraction · fetched 2026-11-16 -->

# P-code Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/caller/src/main.rs](src/caller/src/main.rs)
- [src/cwe_checker_lib/src/analysis/interprocedural_fixpoint_generic.rs](src/cwe_checker_lib/src/analysis/interprocedural_fixpoint_generic.rs)
- [src/cwe_checker_lib/src/ghidra_pcode/ir_passes/fn_start_blocks.rs](src/cwe_checker_lib/src/ghidra_pcode/ir_passes/fn_start_blocks.rs)
- [src/cwe_checker_lib/src/pipeline/mod.rs](src/cwe_checker_lib/src/pipeline/mod.rs)
- [src/cwe_checker_lib/src/utils/debug.rs](src/cwe_checker_lib/src/utils/debug.rs)
- [src/cwe_checker_lib/src/utils/ghidra.rs](src/cwe_checker_lib/src/utils/ghidra.rs)
- [src/cwe_checker_lib/src/utils/mod.rs](src/cwe_checker_lib/src/utils/mod.rs)
- [src/ghidra/p_code_extractor/PcodeExtractor.java](src/ghidra/p_code_extractor/PcodeExtractor.java)

</details>



This document details the P-code extraction process in the cwe_checker system. P-code (Processor code) is Ghidra's intermediate representation of machine instructions that serves as the foundation for cwe_checker's analysis pipeline. This document explains how the system extracts P-code from binary files using Ghidra and transforms it into cwe_checker's internal intermediate representation (IR).

For information about the subsequent transformation and optimization of this IR, see [IR Optimization](#4).

## Overview of P-code Extraction

P-code extraction is the initial phase in the cwe_checker analysis pipeline. It involves disassembling a binary file using Ghidra, extracting the P-code representation, and converting it to cwe_checker's internal IR format. This extracted P-code provides a processor-independent representation of the program that enables cross-architecture analysis.

```mermaid
flowchart LR
    BinaryFile["Binary File"] --> GhidraExecution["Ghidra Execution"]
    GhidraExecution --> PcodeExtraction["P-code Extraction Plugin"]
    PcodeExtraction --> FIFOPipe["FIFO Pipe (JSON)"]
    FIFOPipe --> PcodeDeserialization["P-code Deserialization"]
    PcodeDeserialization --> IRConversion["Conversion to IR"]
    IRConversion --> IROptimization["IR Optimization"]
    
    subgraph GhidraProcessing ["Ghidra Processing"]
        GhidraExecution
        PcodeExtraction
    end
    
    subgraph cwe_checker ["cwe_checker Processing"]
        PcodeDeserialization
        IRConversion
        IROptimization
    end
```

Sources: [src/cwe_checker_lib/src/utils/ghidra.rs:19-69](), [src/cwe_checker_lib/src/pipeline/mod.rs:18-57]()

## P-code Extraction Components

The P-code extraction process involves several key components that work together to extract and transform the P-code representation.

```mermaid
classDiagram
    class get_project_from_ghidra {
        + Executes Ghidra
        + Reads P-code output
        + Converts to IR Project
    }
    
    class PcodeExtractor {
        + Extracts P-code
        + Collects function data
        + Collects register properties
        + Outputs JSON data
    }
    
    class parse_pcode_project_to_ir_project {
        + Converts PcodeProject to IR
        + Handles base address
        + Sets up memory image
    }
    
    class disassemble_binary {
        + Coordinates extraction
        + Reads binary file
        + Optimizes IR
    }
    
    disassemble_binary --> get_project_from_ghidra : calls
    get_project_from_ghidra --> execute_ghidra : invokes
    execute_ghidra --> PcodeExtractor : uses Ghidra plugin
    get_project_from_ghidra --> parse_pcode_project_to_ir_project : converts P-code
```

Sources: [src/cwe_checker_lib/src/utils/ghidra.rs:19-69](), [src/cwe_checker_lib/src/utils/ghidra.rs:73-109](), [src/cwe_checker_lib/src/pipeline/mod.rs:18-57]()

## Ghidra Integration and Execution

The system integrates with Ghidra through a custom plugin called `PcodeExtractor.java`. This plugin is executed by Ghidra to extract the P-code representation of the binary.

### PcodeExtractor Plugin

The `PcodeExtractor.java` plugin is responsible for:

1. Extracting P-code from all functions in the binary
2. Collecting register properties (names, sizes, etc.)
3. Identifying CPU architecture details
4. Determining stack pointer information
5. Collecting calling convention details
6. Identifying external functions

The plugin outputs a JSON structure containing all this information, which is then read by cwe_checker.

```mermaid
flowchart TB
    subgraph "PcodeExtractor.java Execution"
        direction LR
        Plugin["PcodeExtractor Plugin"] --> Collect["Collect Data"]
        Collect --> Serialize["JSON Serialization"]
        
        subgraph "Data Collection"
            direction TB
            Functions["Extract Function P-code"]
            Registers["Collect Register Properties"]
            Arch["Identify CPU Architecture"]
            Stack["Determine Stack Pointer"]
            CallingConv["Collect Calling Conventions"]
            ExternFuncs["Identify External Functions"]
        end
        
        Collect --- Functions
        Collect --- Registers
        Collect --- Arch
        Collect --- Stack
        Collect --- CallingConv
        Collect --- ExternFuncs
    end
    
    Serialize --> FIFO["Write to FIFO"]
```

Sources: [src/ghidra/p_code_extractor/PcodeExtractor.java:34-308]()

### Ghidra Execution Process

The integration with Ghidra is handled by the `execute_ghidra` function in the `ghidra.rs` module. The process involves:

1. Creating a named pipe (FIFO) for communication
2. Executing Ghidra with the PcodeExtractor plugin in a separate thread
3. Reading the JSON output from the FIFO
4. Parsing the JSON into a `PcodeProject` struct

The command to execute Ghidra is constructed by the `generate_ghidra_call_command` function, which sets up the necessary parameters for Ghidra and the plugin.

| Parameter | Description |
|-----------|-------------|
| `-import` | Imports the binary file into Ghidra |
| `-postScript` | Executes the PcodeExtractor plugin after analysis |
| `-scriptPath` | Path to the plugin directory |
| `-deleteProject` | Deletes the temporary project after extraction |
| `-analysisTimeoutPerFile` | Sets a timeout for analysis (3600 seconds) |

Additional parameters are added for bare metal binaries, including the base address and processor type.

Sources: [src/cwe_checker_lib/src/utils/ghidra.rs:114-167](), [src/cwe_checker_lib/src/utils/ghidra.rs:170-217]()

## P-code to IR Conversion

After the P-code is extracted, it needs to be converted to cwe_checker's internal IR format. This conversion is performed by the `parse_pcode_project_to_ir_project` function.

The conversion process involves:

1. Determining the base address of the binary
2. Converting the `PcodeProject` to a `Project` (IR)
3. Setting up memory addresses and offsets

### Base Address Handling

The system attempts to determine the base address of the binary in several ways:

1. Using the binary file's metadata
2. Using a provided bare metal configuration
3. Falling back to the Ghidra-determined base address

This base address is critical for correctly mapping memory addresses in the analysis.

```mermaid
flowchart TD
    PcodeProject["PcodeProject"] --> BaseAddressDetection["Base Address Detection"]
    
    BaseAddressDetection --> BinaryMetadata["From Binary Metadata"]
    BaseAddressDetection --> BareMetalConfig["From Bare Metal Config"]
    BaseAddressDetection --> GhidraOutput["From Ghidra Output"]
    
    BinaryMetadata --> Conversion["Convert to IR Project"]
    BareMetalConfig --> Conversion
    GhidraOutput --> Conversion
    
    Conversion --> Project["IR Project"]
    Project --> RuntimeMemoryImage["Create Runtime Memory Image"]
    RuntimeMemoryImage --> AdjustAddresses["Adjust Memory Addresses"]
    AdjustAddresses --> FinalProject["Final IR Project"]
```

Sources: [src/cwe_checker_lib/src/utils/ghidra.rs:73-109](), [src/cwe_checker_lib/src/pipeline/mod.rs:42-54]()

## Debug Options for P-code Extraction

The system provides several debugging options for the P-code extraction process, defined in the `debug.rs` module. These options allow developers to:

1. Output the raw P-code JSON from Ghidra
2. Output the parsed P-code structures
3. Skip Ghidra execution by reading from a saved P-code file
4. Debug various stages of the IR generation process

### Debug Stages

The debug system defines several stages that can be targeted for debugging:

| Stage | Description |
|-------|-------------|
| `PcodeForm::Raw` | The raw JSON output from Ghidra |
| `PcodeForm::Parsed` | The parsed P-code structures |
| `IrForm::Early` | The initial IR representation |
| `IrForm::Optimized` | The final optimized IR |

These stages can be selected using the `--debug` command-line option.

### Using Saved P-code

For faster debugging, the system allows using previously extracted P-code instead of running Ghidra again. This is done using the `--pcode-raw` command-line option, which specifies a file containing the raw P-code output.

```mermaid
flowchart LR
    CLI["CLI Arguments"] --> CheckPcodeRaw["Check for --pcode-raw"]
    
    CheckPcodeRaw -- "Set" --> ReadSavedPcode["Read Saved P-code File"]
    CheckPcodeRaw -- "Not Set" --> RunGhidra["Run Ghidra Extraction"]
    
    ReadSavedPcode --> ParsePcode["Parse P-code to Project"]
    RunGhidra --> ParsePcode
    
    subgraph "Debug Outputs"
        PrintRawPcode["Print Raw P-code"]
        PrintParsedPcode["Print Parsed P-code"]
        PrintEarlyIR["Print Early IR"]
        PrintOptimizedIR["Print Optimized IR"]
    end
    
    ParsePcode --> CheckDebugStage["Check Debug Stage"]
    CheckDebugStage --> Debug
    
    Debug -- "PcodeForm::Raw" --> PrintRawPcode
    Debug -- "PcodeForm::Parsed" --> PrintParsedPcode
    Debug -- "IrForm::Early" --> PrintEarlyIR
    Debug -- "IrForm::Optimized" --> PrintOptimizedIR
```

Sources: [src/caller/src/main.rs:27-173](), [src/cwe_checker_lib/src/utils/debug.rs:1-247]()

## Command-line Interface for P-code Extraction

The P-code extraction process can be controlled through several command-line options provided by the cwe_checker tool:

| Option | Description |
|--------|-------------|
| `--pcode-raw <FILE>` | Read the saved output of the Pcode Extractor plugin from a file |
| `--debug <MODE>` | Output for debugging purposes (includes several P-code related modes) |
| `--bare-metal-config <FILE>` | Path to a configuration file for analysis of bare metal binaries |

These options are particularly useful for debugging the P-code extraction process and for handling special binary types like bare metal binaries.

Sources: [src/caller/src/main.rs:115-178]()

## Integration with the Analysis Pipeline

The P-code extraction is the first step in the cwe_checker analysis pipeline. After the P-code is extracted and converted to IR, the IR undergoes optimization and is then used for various analyses.

The function `disassemble_binary` in the `pipeline` module orchestrates this process:

1. Reads the binary file
2. Gets the P-code via Ghidra
3. Optimizes the resulting IR
4. Creates a runtime memory image representation
5. Returns the binary and IR project for further analysis

This function is called by the main function of the cwe_checker tool, which then proceeds with the actual security analysis.

Sources: [src/cwe_checker_lib/src/pipeline/mod.rs:18-57](), [src/caller/src/main.rs:226-249]()

## Conclusion

The P-code extraction process is a critical component of the cwe_checker system, providing the foundation for all subsequent analyses. It leverages Ghidra's powerful disassembly capabilities to generate an abstract representation of the program that is independent of the processor architecture.

By extracting P-code and converting it to cwe_checker's internal IR, the system can perform sophisticated security analyses across a wide range of binary formats and architectures.