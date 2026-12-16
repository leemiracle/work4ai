<!-- source: DeepWiki mcp.deepwiki.com · repo mentebinaria/readpe · page 6 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [tests/run.sh](tests/run.sh)
- [tests/samples/helloworld.exe](tests/samples/helloworld.exe)
- [tests/samples_src/Makefile](tests/samples_src/Makefile)
- [tests/samples_src/helloworld.c](tests/samples_src/helloworld.c)
- [tests/test_build.sh](tests/test_build.sh)
- [tests/valgrind_pedis.sh](tests/valgrind_pedis.sh)
- [tests/valgrind_pepack.sh](tests/valgrind_pepack.sh)
- [tests/valgrind_pesec.sh](tests/valgrind_pesec.sh)
- [tests/valgrind_readpe.sh](tests/valgrind_readpe.sh)

</details>



The testing infrastructure provides comprehensive validation for all PE analysis tools in the readpe toolkit through automated test orchestration, memory leak detection, and regression testing capabilities. This system ensures code quality, validates tool functionality across different output formats, and maintains compatibility across PE file variations.

For information about the build system that supports testing, see [Build System](#4). For details about individual analysis tools being tested, see [Core PE Analysis Tools](#2).

## Test Framework Overview

The testing framework is built around a shell-based orchestration system that coordinates multiple testing methodologies:

```mermaid
graph TB
    subgraph "Test Orchestration"
        TestRunner["test_runner<br/>(run.sh)"]
        BuildTest["build_test<br/>(test_build.sh)"]
        ValgrindSuite["valgrind_suite<br/>(valgrind_*.sh)"]
    end
    
    subgraph "Test Samples"
        SampleSrc["sample_sources<br/>(samples_src/)"]
        HelloWorld["helloworld.c"]
        TestBinaries["test_binaries<br/>(samples/)"]
    end
    
    subgraph "Test Execution"
        BinaryTests["binary_tests<br/>(test_binary)"]
        FormatTests["format_tests<br/>(test_binary_using_all_formats)"]
        RegressionTests["regression_tests<br/>(test_binary_output_against_expected_output)"]
    end
    
    subgraph "Validation Types"
        MemoryValidation["memory_validation<br/>(valgrind)"]
        FunctionalValidation["functional_validation<br/>(output_comparison)"]
        BuildValidation["build_validation<br/>(compilation)"]
    end
    
    subgraph "Test Results"
        Reports["test_reports<br/>(running_report/)"]
        ExpectedOutputs["expected_outputs<br/>(expected_outputs/)"]
        Logs["test_logs<br/>(*.log)"]
    end
    
    TestRunner --> BuildTest
    TestRunner --> BinaryTests
    TestRunner --> FormatTests
    TestRunner --> RegressionTests
    
    BinaryTests --> MemoryValidation
    FormatTests --> FunctionalValidation
    BuildTest --> BuildValidation
    
    SampleSrc --> HelloWorld
    HelloWorld --> TestBinaries
    TestBinaries --> BinaryTests
    
    BinaryTests --> Reports
    RegressionTests --> ExpectedOutputs
    ValgrindSuite --> Logs
    
    style TestRunner fill:#e1f5fe
    style MemoryValidation fill:#fff3e0
    style FunctionalValidation fill:#f3e5f5
```

Sources: [tests/run.sh:1-324](), [tests/test_build.sh:1-47](), [tests/valgrind_pedis.sh:1-22]()

## Test Orchestration System

The main test orchestration is handled by the `run.sh` script which provides multiple test execution modes and coordinates testing across all PE analysis tools.

### Core Test Functions

The test framework implements several key testing functions that handle different aspects of validation:

```mermaid
graph LR
    subgraph "Test Function Hierarchy"
        TestBinary["test_binary<br/>(lines 25-47)"]
        TestAllFormats["test_binary_using_all_formats<br/>(lines 49-73)"]
        TestRegression["test_binary_output_against_expected_output<br/>(lines 75-118)"]
        
        TestBinary --> SingleExecution["single_execution<br/>(basic validation)"]
        TestAllFormats --> TestBinary
        TestAllFormats --> FormatIteration["format_iteration<br/>(csv, html, json, text, xml)"]
        TestRegression --> OutputComparison["output_comparison<br/>(diff validation)"]
    end
    
    subgraph "Tool-Specific Runners"
        RunPepack["run_pepack<br/>(lines 120-126)"]
        RunPehash["run_pehash<br/>(lines 128-138)"]
        RunPescan["run_pescan<br/>(lines 140-147)"]
        RunPestr["run_pestr<br/>(lines 149-158)"]
        RunPeres["run_peres<br/>(lines 171-180)"]
        RunPesec["run_pesec<br/>(lines 193-201)"]
        RunReadpe["run_readpe<br/>(lines 203-215)"]
    end
    
    TestAllFormats --> RunPepack
    TestAllFormats --> RunPehash
    TestAllFormats --> RunPescan
    TestBinary --> RunPestr
    TestAllFormats --> RunPesec
    TestAllFormats --> RunReadpe
    
    style TestAllFormats fill:#e1f5fe
    style TestRegression fill:#f3e5f5
```

Sources: [tests/run.sh:25-47](), [tests/run.sh:49-73](), [tests/run.sh:75-118](), [tests/run.sh:120-215]()

### Test Execution Modes

The framework supports multiple execution modes controlled via command-line arguments:

| Mode | Command | Purpose | Key Functions |
|------|---------|---------|---------------|
| Build Testing | `run.sh build` | Validates compilation | `test_build()` |
| PE32 Testing | `run.sh pe32 <file>` | Tests with 32-bit PE files | `test_pe32()` |
| PE64 Testing | `run.sh pe64 <file>` | Tests with 64-bit PE files | `test_pe64()` |
| Regression Testing | `run.sh regression <file>` | Output validation | `test_regression()` |
| Cleanup | `run.sh clean` | Removes test artifacts | `clean()` |

The system uses the following directory structure for test organization:

```mermaid
graph TD
    subgraph "Test Directory Structure"
        TestsDir["tests/"]
        RunScript["run.sh"]
        BuildScript["test_build.sh"]
        ValgrindScripts["valgrind_*.sh"]
        SamplesDir["samples/"]
        SamplesSrcDir["samples_src/"]
        ReportsDir["running_report/"]
        ExpectedDir["expected_outputs/"]
        
        TestsDir --> RunScript
        TestsDir --> BuildScript
        TestsDir --> ValgrindScripts
        TestsDir --> SamplesDir
        TestsDir --> SamplesSrcDir
        TestsDir --> ReportsDir
        TestsDir --> ExpectedDir
        
        SamplesSrcDir --> HelloWorldC["helloworld.c"]
        SamplesSrcDir --> SampleMakefile["Makefile"]
        SamplesDir --> HelloWorldExe["helloworld.exe"]
        
        ReportsDir --> ToolReports["<tool>/<timestamp>_<tool>_<test>.txt"]
        ExpectedDir --> ExpectedOutputs["<sample>/<tool>_<test>.txt"]
    end
    
    style TestsDir fill:#e1f5fe
    style ReportsDir fill:#f3e5f5
    style ExpectedDir fill:#fff3e0
```

Sources: [tests/run.sh:3-12](), [.gitignore:30-36]()

## Memory Testing with Valgrind

The testing infrastructure includes dedicated memory validation scripts that run each PE analysis tool under Valgrind to detect memory leaks, buffer overflows, and other memory-related issues.

### Valgrind Test Scripts

Each major tool has a corresponding Valgrind test script that validates memory usage patterns:

```mermaid
graph TB
    subgraph "Memory Testing Scripts"
        ValgrindPedis["valgrind_pedis.sh<br/>(pedis memory testing)"]
        ValgrindPepack["valgrind_pepack.sh<br/>(pepack memory testing)"]
        ValgrindPesec["valgrind_pesec.sh<br/>(pesec memory testing)"]
        ValgrindReadpe["valgrind_readpe.sh<br/>(readpe memory testing)"]
    end
    
    subgraph "Valgrind Configuration"
        QuietMode["-q (quiet mode)"]
        SampleIteration["samples iteration"]
        FormatTesting["format testing"]
        ErrorCounting["error counting"]
    end
    
    subgraph "Memory Test Execution"
        ValgrindPedis --> DisassemblyTesting["disassembly_memory_testing<br/>(entry point analysis)"]
        ValgrindPepack --> PackerTesting["packer_detection_testing<br/>(basic analysis)"]
        ValgrindPesec --> SecurityTesting["security_features_testing<br/>(format validation)"]
        ValgrindReadpe --> HeaderTesting["header_parsing_testing<br/>(comprehensive options)"]
    end
    
    QuietMode --> ValgrindPedis
    QuietMode --> ValgrindPepack
    QuietMode --> ValgrindPesec
    QuietMode --> ValgrindReadpe
    
    SampleIteration --> DisassemblyTesting
    SampleIteration --> PackerTesting
    SampleIteration --> SecurityTesting
    SampleIteration --> HeaderTesting
    
    style ValgrindPedis fill:#fff3e0
    style ValgrindReadpe fill:#fff3e0
```

Sources: [tests/valgrind_pedis.sh:1-22](), [tests/valgrind_pepack.sh:1-16](), [tests/valgrind_pesec.sh:1-20](), [tests/valgrind_readpe.sh:1-39]()

### Memory Testing Coverage

The Valgrind scripts provide comprehensive coverage of tool functionality:

| Tool | Script | Test Coverage | Key Validations |
|------|--------|---------------|-----------------|
| `pedis` | `valgrind_pedis.sh` | Disassembly with entry point detection | Memory during disassembly operations |
| `pepack` | `valgrind_pepack.sh` | Basic packer detection | Memory during pattern analysis |
| `pesec` | `valgrind_pesec.sh` | Security features across formats | Memory during certificate parsing |
| `readpe` | `valgrind_readpe.sh` | Header parsing with multiple options | Memory during PE structure analysis |

The memory testing follows this execution pattern:

```mermaid
sequenceDiagram
    participant Script as "Valgrind Script"
    participant Valgrind as "Valgrind Process"
    participant Tool as "PE Analysis Tool"
    participant Sample as "Test Sample"
    
    Script->>Script: "Initialize counters (n=0, err=0)"
    
    loop "For each sample in ../samples/*"
        Script->>Valgrind: "valgrind -q ../src/build/<tool>"
        Valgrind->>Tool: "Execute with sample"
        Tool->>Sample: "Parse PE file"
        Sample-->>Tool: "PE data"
        Tool-->>Valgrind: "Analysis results"
        Valgrind-->>Script: "Memory validation results"
        
        alt "Memory errors detected"
            Script->>Script: "let err++"
        end
        
        Script->>Script: "let n++"
    end
    
    Script->>Script: "echo '$n samples analyzed. $err errors.'"
```

Sources: [tests/valgrind_readpe.sh:10-38](), [tests/valgrind_pesec.sh:8-16]()

## Test Sample Generation

The testing infrastructure includes a sample generation system that creates controlled PE files for testing purposes using cross-compilation.

### Sample Build System

```mermaid
graph LR
    subgraph "Sample Generation"
        HelloWorldC["helloworld.c<br/>(test program source)"]
        SampleMakefile["Makefile<br/>(cross-compilation rules)"]
        MingwCompiler["x86_64-w64-mingw32-gcc<br/>(cross compiler)"]
        
        HelloWorldC --> SampleMakefile
        SampleMakefile --> MingwCompiler
        MingwCompiler --> HelloWorldExe["helloworld.exe<br/>(test PE file)"]
    end
    
    subgraph "Compilation Flags"
        OptimizationFlags["-DNDEBUG -Oz"]
        TargetFlags["-mtune=generic -march=x86-64"]
        LinkingFlags["-s -Wl,-s -Wl,--gc-sections"]
    end
    
    subgraph "Test Sample Properties"
        BasicPE["basic_pe_structure"]
        MinimalDeps["minimal_dependencies"]
        SimpleFlow["simple_execution_flow"]
        KnownBehavior["known_behavior"]
    end
    
    OptimizationFlags --> MingwCompiler
    TargetFlags --> MingwCompiler
    LinkingFlags --> MingwCompiler
    
    HelloWorldExe --> BasicPE
    HelloWorldExe --> MinimalDeps
    HelloWorldExe --> SimpleFlow
    HelloWorldExe --> KnownBehavior
    
    style HelloWorldC fill:#e1f5fe
    style HelloWorldExe fill:#f3e5f5
```

Sources: [tests/samples_src/Makefile:1-14](), [tests/samples_src/helloworld.c:39-42]()

The test sample generation uses specific compilation flags to create predictable PE files:

- **Debug flags**: `-DNDEBUG` removes debug information for consistent output
- **Optimization**: `-Oz` optimizes for size to minimize binary complexity  
- **Target specification**: `-march=x86-64` ensures x64 compatibility
- **Linking optimization**: `--gc-sections` removes unused sections

## Regression Testing and Output Validation

The framework implements comprehensive regression testing through output comparison mechanisms that validate tool behavior against known-good results.

### Output Comparison System

```mermaid
graph TB
    subgraph "Regression Test Flow"
        TestExecution["test_binary_output_against_expected_output<br/>(lines 75-118)"]
        OutputGeneration["tool_execution<br/>(JSON format)"]
        OutputComparison["diff_comparison<br/>(expected vs actual)"]
        ResultValidation["result_validation<br/>(success/failure)"]
    end
    
    subgraph "Output File Management"
        TempOutput["_tmp/<sample>/<tool>_<test>.txt<br/>(actual output)"]
        ExpectedOK["<sample>/<tool>_<test>.txt<br/>(expected success)"]
        ExpectedFail["<sample>/<tool>_<test>_fail.txt<br/>(expected failure)"]
    end
    
    subgraph "Test Result Paths"
        SuccessPath["return_code == 0"]
        FailurePath["return_code != 0"]
        ComparisonResult["diff_result"]
    end
    
    TestExecution --> OutputGeneration
    OutputGeneration --> TempOutput
    OutputGeneration --> SuccessPath
    OutputGeneration --> FailurePath
    
    SuccessPath --> ExpectedOK
    FailurePath --> ExpectedFail
    
    ExpectedOK --> OutputComparison
    ExpectedFail --> OutputComparison
    TempOutput --> OutputComparison
    
    OutputComparison --> ComparisonResult
    ComparisonResult --> ResultValidation
    
    style TestExecution fill:#e1f5fe
    style OutputComparison fill:#f3e5f5
    style ResultValidation fill:#fff3e0
```

Sources: [tests/run.sh:75-118](), [tests/run.sh:83-102]()

### Format Testing Coverage

The testing system validates all supported output formats for tools that support multiple output formats:

| Format | Variable | Tools Tested | Validation Method |
|--------|----------|--------------|-------------------|
| `text` | `SUPPORTED_FORMATS` | All format-capable tools | Default format comparison |
| `csv` | `SUPPORTED_FORMATS` | All format-capable tools | Structured data validation |
| `xml` | `SUPPORTED_FORMATS` | All format-capable tools | XML structure validation |
| `html` | `SUPPORTED_FORMATS` | All format-capable tools | HTML markup validation |
| `json` | `SUPPORTED_FORMATS` | All format-capable tools | JSON structure validation |

The format testing follows this pattern for each tool:

```mermaid
sequenceDiagram
    participant Runner as "Test Runner"
    participant Tool as "PE Analysis Tool"
    participant Validator as "Output Validator"
    
    Runner->>Tool: "Execute with default format"
    Tool-->>Runner: "Default output"
    Runner->>Validator: "Validate default output"
    
    loop "For each format in SUPPORTED_FORMATS"
        Runner->>Tool: "Execute with -f <format>"
        Tool-->>Runner: "Formatted output"
        Runner->>Validator: "Validate <format> output"
        
        alt "Validation successful"
            Validator-->>Runner: "echo OK"
        else "Validation failed"
            Validator-->>Runner: "echo NOK + err=1"
            Runner->>Runner: "break (stop at first error)"
        end
    end
```

Sources: [tests/run.sh:10](), [tests/run.sh:61-72]()

---

