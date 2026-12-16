<!-- source: DeepWiki mcp.deepwiki.com · repo GrammaTech/ddisasm · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/Makefile](doc/Makefile)
- [src/Main.cpp](src/Main.cpp)

</details>



This guide covers the installation, basic usage, and core workflow of ddisasm. It provides practical instructions for disassembling binaries and understanding ddisasm's input/output formats. For details about the internal analysis algorithms, see [Analysis Engine](#3). For comprehensive information about binary format processing, see [Binary Processing Pipeline](#4).

## Overview

Ddisasm is a fast and accurate disassembler that converts binary executables into reassemblable assembly code. It uses Datalog-based static analysis to identify code locations, generate symbolic expressions, and infer function boundaries. The tool processes ELF and PE binaries across multiple architectures (x86, ARM, MIPS) and outputs results in the GTIRB intermediate representation format.

## Installation

### Docker Installation

The simplest way to run ddisasm is using the pre-built Docker image:

```bash
docker pull grammatech/ddisasm:latest
```

Start an interactive container with your files mounted:

```bash
docker run -v $PWD/examples:/examples -it grammatech/ddisasm:latest
```

The Docker image includes ddisasm along with `gtirb-pprinter` for generating assembly output and rewritten binaries.

Sources: [README.md:36-48]()

## Basic Workflow

### High-Level Process Flow

```mermaid
flowchart TD
    Binary["Binary File<br/>(ELF, PE)"] --> Docker["Docker Container<br/>grammatech/ddisasm"]
    Docker --> CLI["ddisasm command<br/>Main.cpp:main()"]
    CLI --> GtirbBuilder["GtirbBuilder::read()<br/>Binary Parsing"]
    GtirbBuilder --> IR["GTIRB IR<br/>(*.gtirb)"]
    IR --> Analysis["Analysis Pipeline<br/>Souffle Datalog"]
    Analysis --> Enhanced["Enhanced GTIRB<br/>with Analysis Results"]
    Enhanced --> Outputs{Output Options}
    Outputs --> IRFile["GTIRB File<br/>(--ir)"]
    Outputs --> JSONFile["JSON File<br/>(--json)"]
    Outputs --> ASMFile["Assembly File<br/>(--asm)"]
    Outputs --> PPrinter["gtirb-pprinter<br/>Binary Generation"]
    PPrinter --> NewBinary["Rewritten Binary"]
```

### Command-Line Interface Structure

```mermaid
flowchart LR
    subgraph "Main.cpp Command Processing"
        Args["Command Line Arguments"] --> BoostPO["boost::program_options<br/>Parser"]
        BoostPO --> VM["po::variables_map<br/>Parsed Options"]
        VM --> Validation["Parameter Validation<br/>checkOutputParamIsWritable()"]
    end
    
    subgraph "Core Processing Pipeline"
        Validation --> GtirbRead["GtirbBuilder::read()<br/>Binary Loading"]
        GtirbRead --> PipelineSetup["AnalysisPipeline<br/>Configuration"]
        PipelineSetup --> PassExecution["Analysis Pass Execution<br/>DisassemblyPass, SccPass, etc."]
    end
    
    subgraph "Output Generation"
        PassExecution --> IROutput["GTIRB IR Output<br/>(--ir flag)"]
        PassExecution --> JSONOutput["JSON Output<br/>(--json flag)"] 
        PassExecution --> ASMOutput["PrettyPrinter<br/>(--asm flag)"]
    end
```

Sources: [Main.cpp:126-456](), [README.md:58-87]()

## Command-Line Interface

### Essential Options

| Option | Purpose | Example |
|--------|---------|---------|
| `--ir <file>` | Output GTIRB intermediate representation | `ddisasm binary --ir output.gtirb` |
| `--asm <file>` | Output assembly listing | `ddisasm binary --asm output.s` |
| `--json <file>` | Output GTIRB in JSON format | `ddisasm binary --json output.json` |
| `--threads <n>` | Set number of analysis threads | `ddisasm binary --threads 4` |
| `--debug-dir <dir>` | Generate debugging CSV files | `ddisasm binary --debug-dir ./debug` |

### Analysis Control Options

| Option | Purpose | Impact |
|--------|---------|--------|
| `--no-analysis` | Skip disassembly, only parse binary | Fast GTIRB creation without analysis |
| `--skip-function-analysis` | Skip function boundary inference | Faster analysis, less precise functions |
| `--ignore-errors` | Continue on disassembly errors | Allows processing of problematic binaries |
| `--self-diagnose` | Use relocations for validation | Quality assessment using relocation data |

Sources: [Main.cpp:132-166]()

## Supported Formats

### Binary Formats and Architectures

| Binary Format | Architectures | Status |
|---------------|---------------|--------|
| ELF (Linux) | x86_32, x86_64, ARM32, ARM64, MIPS32 | Full support |
| PE (Windows) | x86_32, x86_64, ARM32, ARM64 | Full support |
| Archives | All supported architectures | Multi-module processing |

### Input/Output Format Flow

```mermaid
flowchart TD
    subgraph "Input Formats"
        ELF["ELF Binaries<br/>Executables, Libraries"]
        PE["PE Binaries<br/>Windows Executables, DLLs"]
        Archive["Archive Files<br/>Static Libraries"]
    end
    
    subgraph "Processing Pipeline" 
        LIEF["LIEF Library<br/>Binary Parsing"]
        Readers["Format Readers<br/>ElfReader, PeReader<br/>ArchiveReader"]
        GTIRB["GTIRB Creation<br/>GtirbBuilder::read()"]
    end
    
    subgraph "Output Formats"
        IROut["GTIRB IR<br/>Binary Format"]
        JSONOut["GTIRB JSON<br/>Human Readable"]
        ASMOut["Assembly Files<br/>Reassemblable Code"]
        BinaryOut["Rewritten Binaries<br/>via gtirb-pprinter"]
    end
    
    ELF --> LIEF
    PE --> LIEF
    Archive --> LIEF
    LIEF --> Readers
    Readers --> GTIRB
    GTIRB --> IROut
    GTIRB --> JSONOut
    GTIRB --> ASMOut
    ASMOut --> BinaryOut
```

Sources: [README.md:19-33](), [Main.cpp:91-102]()

## Basic Usage Examples

### Simple Disassembly

```bash
# Disassemble binary to GTIRB format
ddisasm /path/to/binary --ir binary.gtirb

# Generate assembly listing
ddisasm /path/to/binary --asm binary.s

# Output both GTIRB and assembly
ddisasm /path/to/binary --ir binary.gtirb --asm binary.s
```

### Complete Workflow Example

```bash
# Start container with examples
docker run -v $PWD/examples:/examples -it grammatech/ddisasm:latest

# Build example binary
cd /examples/ex1
gcc ex.c -o ex

# Disassemble to GTIRB
ddisasm ex --ir ex.gtirb

# Generate assembly listing
ddisasm ex --asm ex.s

# Create rewritten binary using gtirb-pprinter
gtirb-pprinter ex.gtirb -b ex_rewritten

# Manual reassembly from generated assembly
gcc -nostartfiles ex.s -o ex_manual
```

### Advanced Analysis Options

```bash
# Multi-threaded analysis with debugging
ddisasm large_binary --ir output.gtirb --threads 8 --debug-dir ./debug

# Skip function analysis for faster processing
ddisasm binary --ir output.gtirb --skip-function-analysis

# Generate JSON output for programmatic processing  
ddisasm binary --json output.json
```

Sources: [README.md:58-87](), [Main.cpp:276-327]()

## Analysis Pipeline Overview

### Main Execution Flow

The analysis pipeline in ddisasm follows this sequence controlled by `main()`:

1. **Binary Loading**: `GtirbBuilder::read()` parses the input binary using LIEF library
2. **Pipeline Configuration**: `AnalysisPipeline` is configured with analysis passes
3. **Pass Execution**: Sequential execution of analysis passes per module
4. **Output Generation**: Results written in requested formats (GTIRB, JSON, assembly)

### Key Analysis Passes

| Pass Class | Purpose | Controlled By |
|------------|---------|---------------|
| `DisassemblyPass` | Core Souffle-based analysis | Always executed |
| `SccPass` | Strongly connected component analysis | `--skip-function-analysis` |
| `NoReturnPass` | No-return function identification | `--skip-function-analysis` |  
| `FunctionInferencePass` | Function boundary refinement | `--skip-function-analysis` |

Sources: [Main.cpp:276-286](), [Main.cpp:319-327]()

## Output Options

### GTIRB Intermediate Representation

GTIRB (GrammaTech Intermediate Representation for Binaries) is ddisasm's primary output format. It contains:

- **Modules**: Binary components with associated metadata
- **Sections**: Code and data sections with addresses
- **Symbols**: Named locations and symbolic expressions  
- **AuxData**: Analysis results and auxiliary information

### Pretty-Printed Assembly

The `--asm` option generates reassemblable assembly code via integration with `gtirb_pprint::PrettyPrinter`. The assembly includes:

- Symbolic references instead of hard-coded addresses
- Proper section directives and alignment
- Debug information (with `--debug` flag)
- CFI directives (unless `--no-cfi-directives`)

Sources: [Main.cpp:359-448]()

## Next Steps

After completing basic disassembly, you can:

- **Programmatic Analysis**: Use GTIRB APIs to analyze the intermediate representation programmatically
- **Binary Rewriting**: Modify the GTIRB and regenerate binaries using gtirb-pprinter  
- **Custom Analysis**: Extend the analysis with custom Souffle rules (see [Analysis Engine](#3))
- **Advanced Features**: Explore function inference, exception handling, and architecture-specific analysis

For detailed information about the analysis algorithms, see [Analysis Engine](#3). For binary format specifics, see [Binary Processing Pipeline](#4). For development and customization, see [Development Guide](#6).

Sources: [README.md:64-88]()

---

