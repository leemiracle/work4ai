<!-- source: DeepWiki mcp.deepwiki.com · repo intelxed/xed · page 7 Testing Framework · fetched 2026-11-16 -->

## Instruction Decode/Encode Test Coverage

The XED testing framework provides comprehensive coverage of x86 instruction decoding and encoding functionality. The following diagram illustrates the relationship between test cases and the core XED runtime components they validate:

```mermaid
graph TD
    subgraph "Test Framework Components"
        BulkTests["Bulk Tests"]
        UnitTests["Unit Tests"]
        ReferenceTests["Reference Tests"]
    end
    
    subgraph "XED Runtime Components"
        ILD["Instruction Length Decoder<br/>xed_ild.c"]
        Decoder["Full Decoder<br/>xed-decoded-inst.c"]
        Encoder["Generic Encoder<br/>xed-encode.c"]
        ENC2["ENC2 Fast Encoder<br/>xed-encode-direct.c"]
        Disasm["Disassembler<br/>xed-disas.c"]
    end
    
    BulkTests --> |"Decode Tests"| ILD
    BulkTests --> |"Decode Tests"| Decoder
    BulkTests --> |"Encode Tests"| Encoder
    BulkTests --> |"Encode Tests"| ENC2
    
    UnitTests --> |"Specific Instruction Tests"| Decoder
    UnitTests --> |"Specific Instruction Tests"| Encoder
    UnitTests --> |"Disassembly Validation"| Disasm
    
    ReferenceTests --> |"Round-trip Validation"| Decoder
    ReferenceTests --> |"Round-trip Validation"| Encoder
    
    ILD --> Decoder
    Decoder --> Disasm
    Encoder --> ENC2
```

Sources: [tests/tests-base/test-00010/stdout.reference:1-16](), [tests/tests-base/test-00105/stdout.reference:1-20](), [tests/tests-base/test-00106/stdout.reference:1-20](), [tests/tests-base/test-00452/stdout.reference:1-6]()

## Test Case Structure and Implementation

The XED test cases follow a consistent structure that maps directly to the code entities being tested. The following diagram illustrates how test cases relate to specific XED data structures and functions:

```mermaid
graph LR
    subgraph "Test Case Structure"
        TestInput["Test Input<br/>Hex bytes or assembly"]
        TestCommand["Test Command<br/>xed -d/-e/-de options"]
        RefOutput["Reference Output<br/>stdout.reference"]
    end
    
    subgraph "XED Data Structures"
        XedDecode["xed_decoded_inst_t<br/>Instruction representation"]
        XedOperands["xed_operand_values_t<br/>Operand storage"]
        XedEncode["xed_encoder_request_t<br/>Encoding request"]
    end
    
    subgraph "XED Functions"
        DecodeFunc["xed_decode()<br/>Main decode function"]
        EncodeFunc["xed_encode()<br/>Main encode function"]
        DisasmFunc["xed_format_context()<br/>Disassembly formatter"]
    end
    
    TestInput --> |"Input to"| TestCommand
    TestCommand --> |"Executes"| DecodeFunc
    TestCommand --> |"Executes"| EncodeFunc
    TestCommand --> |"Executes"| DisasmFunc
    
    DecodeFunc --> |"Populates"| XedDecode
    XedDecode --> |"Contains"| XedOperands
    EncodeFunc --> |"Consumes"| XedEncode
    
    XedDecode --> |"Validated against"| RefOutput
    XedOperands --> |"Validated against"| RefOutput
    XedEncode --> |"Validated against"| RefOutput
    
    DisasmFunc --> |"Output compared to"| RefOutput
```

Sources: [tests/tests-base/test-00149/stdout.reference:1-31](), [tests/tests-base/test-00166/stdout.reference:1-31](), [tests/tests-base/test-00255/stdout.reference:1-31](), [tests/tests-base/test-00256/stdout.reference:1-31]()
# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/tests-base/test-00010/stdout.reference](tests/tests-base/test-00010/stdout.reference)
- [tests/tests-base/test-00105/stdout.reference](tests/tests-base/test-00105/stdout.reference)
- [tests/tests-base/test-00106/stdout.reference](tests/tests-base/test-00106/stdout.reference)
- [tests/tests-base/test-00149/stdout.reference](tests/tests-base/test-00149/stdout.reference)
- [tests/tests-base/test-00150/stdout.reference](tests/tests-base/test-00150/stdout.reference)
- [tests/tests-base/test-00166/stdout.reference](tests/tests-base/test-00166/stdout.reference)
- [tests/tests-base/test-00179/stdout.reference](tests/tests-base/test-00179/stdout.reference)
- [tests/tests-base/test-00253/stdout.reference](tests/tests-base/test-00253/stdout.reference)
- [tests/tests-base/test-00254/stdout.reference](tests/tests-base/test-00254/stdout.reference)
- [tests/tests-base/test-00255/stdout.reference](tests/tests-base/test-00255/stdout.reference)
- [tests/tests-base/test-00256/stdout.reference](tests/tests-base/test-00256/stdout.reference)
- [tests/tests-base/test-00452/stdout.reference](tests/tests-base/test-00452/stdout.reference)

</details>



The XED Testing Framework provides comprehensive validation of instruction encoding, decoding, and disassembly functionality across all supported x86 instruction sets and architectures. This framework ensures correctness of the generated runtime libraries and tools through automated test execution and result verification.

For information about the build system that orchestrates test execution, see [Build System](#2). For details about the example programs used in testing, see [Tools and Examples](#6).

## Test Organization Structure

The XED testing framework is organized into multiple layers, each serving different validation purposes:

```mermaid
graph TB
    subgraph "Test Categories"
        BulkTests["bulk-tests/"]
        BaseTests["tests-base/"]
        ExtTests["tests-ext/"]
    end
    
    subgraph "Bulk Test Types"
        NewTests["new-tests.txt"]
        AVX512Tests["avx512x-bulk-tests.txt"]
        OtherBulk["*.txt files"]
    end
    
    subgraph "Individual Tests"
        TestDirs["test-NNNNN/"]
        RefFiles["stdout.reference"]
        InputFiles["input files"]
    end
    
    subgraph "Test Execution Tools"
        XedTool["BUILDDIR/xed"]
        ExampleProgs["xed-ex* programs"]
        Asmparse["xed-asmparse"]
    end
    
    BulkTests --> NewTests
    BulkTests --> AVX512Tests
    BulkTests --> OtherBulk
    
    BaseTests --> TestDirs
    TestDirs --> RefFiles
    TestDirs --> InputFiles
    
    NewTests --> XedTool
    AVX512Tests --> XedTool
    TestDirs --> ExampleProgs
    TestDirs --> Asmparse
```

**Test Directory Structure**

Sources: [tests/bulk-tests/new-tests.txt:1-106](), [tests/bulk-tests/avx512x-bulk-tests.txt:1-47](), [tests/tests-base/test-00010/stdout.reference:1-16]()

## Test Categories and Types

### Bulk Tests

Bulk tests validate large sets of instructions using parameterized test commands. These tests are defined in text files with specific syntax patterns:

| Test Type | Description | Example Command |
|-----------|-------------|-----------------|
| `DEC` | Decode-only tests | `BUILDDIR/xed -d 0fbc00` |
| `ENC` | Encode-only tests | `BUILDDIR/xed -e PUSH RBP` |
| `DEC ENC` | Round-trip encode/decode | `BUILDDIR/xed -de f2480f38f1fa` |
| `AVX` | AVX instruction tests | `BUILDDIR/xed -d C4E2B192` |
| `AVX512X` | AVX-512 specific tests | `BUILDDIR/xed -64 -d 62F1742958DA` |

**Bulk Test Command Format:**
```
<TEST_TYPE> [<TAGS>] ; <COMMAND_LINE>
```

Sources: [tests/bulk-tests/new-tests.txt:18-105](), [tests/bulk-tests/avx512x-bulk-tests.txt:18-47]()

### Individual Unit Tests

Individual tests validate specific functionality with precise input/output verification:

```mermaid
graph LR
    TestInput["test-NNNNN/"] --> TestExec["Test Execution"]
    TestExec --> ActualOutput["Actual Output"]
    RefOutput["stdout.reference"] --> Compare["Output Comparison"]
    ActualOutput --> Compare
    Compare --> Result["Pass/Fail"]
```

**Test Structure Example:**
- `tests/tests-base/test-00010/` - Test directory
- `stdout.reference` - Expected output file
- Input provided via command line arguments

Sources: [tests/tests-base/test-00010/stdout.reference:1-16](), [tests/tests-base/test-00105/stdout.reference:1-20](), [tests/tests-base/test-00106/stdout.reference:1-20]()

## Test Execution Framework

### Integration with Build System

The testing framework integrates with the XED build system through `xed_mbuild.py`:

```mermaid
flowchart TD
    BuildSystem["xed_mbuild.py"] --> TestPrep["Test Preparation"]
    TestPrep --> BulkExec["Bulk Test Execution"]
    TestPrep --> UnitExec["Unit Test Execution"]
    
    BulkExec --> XedTool["xed command-line tool"]
    BulkExec --> ExampleTools["xed-ex* examples"]
    
    UnitExec --> IndividualTests["Individual test cases"]
    
    XedTool --> DecodeTests["Decode Validation"]
    XedTool --> EncodeTests["Encode Validation"]
    XedTool --> ChipTests["Chip-specific Tests"]
    
    ExampleTools --> FunctionalTests["Functional API Tests"]
    
    subgraph "Test Tools"
        XedMain["BUILDDIR/xed"]
        XedEx1["xed-ex1"]
        XedEx3["xed-ex3"] 
        XedAsmparse["xed-asmparse"]
        XedCpuid["xed-ex-cpuid"]
    end
    
    DecodeTests --> XedMain
    EncodeTests --> XedMain
    FunctionalTests --> XedEx1
    FunctionalTests --> XedEx3
    FunctionalTests --> XedAsmparse
    ChipTests --> XedCpuid
```

**Test Command Categories:**

| Tool | Purpose | Test Types |
|------|---------|------------|
| `xed` | Main disassembler/encoder | Decode, encode, round-trip |
| `xed-ex1` | Basic decode examples | Simple decode validation |
| `xed-ex3` | Encode examples | Encoding API validation |
| `xed-asmparse` | Assembly parsing | Assembly syntax validation |
| `xed-ex-cpuid` | CPUID validation | Feature set testing |

Sources: [tests/bulk-tests/new-tests.txt:78-82](), [tests/bulk-tests/avx512x-bulk-tests.txt:18-47](), [xed_mbuild.py:1-100]()

## Test Command Syntax and Options

### XED Tool Test Commands

The primary test tool supports various modes and options:

**Architecture and Mode Selection:**
```bash
BUILDDIR/xed -64    # 64-bit mode
BUILDDIR/xed -32    # 32-bit mode  
BUILDDIR/xed -16    # 16-bit mode
BUILDDIR/xed -r     # Real mode
```

**Decode Operations:**
```bash
BUILDDIR/xed -d <hex_bytes>           # Basic decode
BUILDDIR/xed -chip-check <CHIP> -d <hex>  # Chip-specific decode
```

**Encode Operations:**
```bash
BUILDDIR/xed -e <mnemonic> <operands>     # Basic encode
BUILDDIR/xed -64 -e <instruction>         # 64-bit encode
```

**Round-trip Testing:**
```bash
BUILDDIR/xed -de <hex_bytes>          # Decode then encode
```

**Feature Control:**
```bash
BUILDDIR/xed -set <FEATURE> 1 -d <hex>    # Enable feature
BUILDDIR/xed -set NO_VEX 1 -d <hex>       # Disable VEX
BUILDDIR/xed -set NO_EVEX 1 -d <hex>      # Disable EVEX
```

Sources: [tests/bulk-tests/new-tests.txt:18-105](), [tests/bulk-tests/avx512x-bulk-tests.txt:25-47]()

## Test Categories by Instruction Set

### Base Instruction Tests

Tests for fundamental x86 instructions and addressing modes:

```mermaid
graph TD
    BaseTests["Base Instruction Tests"] --> DecodeBasic["Basic Decode Tests"]
    BaseTests --> EncodeBasic["Basic Encode Tests"]
    BaseTests --> RoundTrip["Round-trip Tests"]
    
    DecodeBasic --> Legacy["Legacy Instructions"]
    DecodeBasic --> ModRM["ModR/M Variants"]
    DecodeBasic --> Prefixes["Prefix Combinations"]
    
    EncodeBasic --> Mnemonics["Mnemonic Parsing"]
    EncodeBasic --> Operands["Operand Encoding"]
    EncodeBasic --> Sizes["Size Variants"]
    
    RoundTrip --> Consistency["Encode/Decode Consistency"]
    RoundTrip --> Identical["Identical Re-encoding"]
```

Sources: [tests/bulk-tests/new-tests.txt:88-93](), [tests/tests-base/test-00010/stdout.reference:14-15]()

### Vector Instruction Tests

Specialized tests for SIMD and vector instructions:

**AVX/VEX Tests:**
- VEX prefix handling
- Vector length validation
- Broadcast operations
- Masking support

**AVX-512/EVEX Tests:**
- EVEX prefix validation
- 512-bit vector operations  
- Mask register operations
- Embedded rounding

Sources: [tests/bulk-tests/avx512x-bulk-tests.txt:18-47](), [tests/bulk-tests/new-tests.txt:36-53]()

## Test Result Validation

### Reference Output Format

Individual tests validate against reference output files containing:

```
#XED version: [v13.0.0-19-g53710a81]
<hex_instruction>
<instruction_details>
<operand_information>
<memory_operand_details>
<attribute_information>
YDIS: <disassembly_string>
ICLASS: <instruction_class>
CATEGORY: <instruction_category>
EXTENSION: <isa_extension>
IFORM: <instruction_form>
ISA_SET: <instruction_set>
ATTRIBUTES: <instruction_attributes>
SHORT: <short_disassembly>
Encodable! <re_encoded_hex>
Identical re-encoding
```

**Key Validation Points:**
- Instruction decoding accuracy
- Operand parsing correctness
- Memory addressing validation
- Attribute extraction
- Round-trip encoding consistency

Sources: [tests/tests-base/test-00010/stdout.reference:1-16](), [tests/tests-base/test-00105/stdout.reference:1-20](), [tests/tests-base/test-00149/stdout.reference:1-31]()

## Test Organization by Feature

### Chip-Specific Testing

Tests validate instruction availability and behavior across different processor generations:

| Chip Family | Test Focus | Example Command |
|-------------|------------|-----------------|
| `QUARK` | Embedded subset | `-chip-check QUARK -d F2E100` |
| `PENTIUM` | Basic x86 | `-chip-check PENTIUM -d E100` |
| `HASWELL` | AVX2 features | `-chip-check HASWELL -d f30fbc00` |
| `SKYLAKE_SERVER` | AVX-512 | `-chip-check SKYLAKE_SERVER -d 66 0fae 30` |

### Extension-Specific Testing

Tests organized by instruction set extensions:

```mermaid
graph LR
    Extensions["ISA Extensions"] --> SSE["SSE/SSE2/SSE3/SSE4"]
    Extensions --> AVX["AVX/AVX2"]
    Extensions --> AVX512["AVX-512 variants"]
    Extensions --> Specialized["Specialized Extensions"]
    
    SSE --> SseTests["SSE decode/encode tests"]
    AVX --> AvxTests["VEX prefix tests"]
    AVX512 --> Avx512Tests["EVEX prefix tests"]
    
    Specialized --> BMI["BMI/BMI2"]
    Specialized --> Monitor["MONITOR/MWAIT"]
    Specialized --> CET["CET instructions"]
    Specialized --> APX["APX extensions"]
```

Sources: [tests/bulk-tests/new-tests.txt:19-28](), [tests/bulk-tests/avx512x-bulk-tests.txt:18-47](), [tests/tests-base/test-00254/stdout.reference:1-27](), [tests/tests-base/test-00253/stdout.reference:1-27]()

## Integration with Build and Development Workflow

The testing framework integrates with the overall XED development process:

```mermaid
flowchart TB
    CodeChange["Code Changes"] --> BuildTrigger["Build Trigger"]
    BuildTrigger --> CodeGen["Code Generation"]
    CodeGen --> LibBuild["Library Build"]
    LibBuild --> TestExec["Test Execution"]
    
    TestExec --> BulkRun["Bulk Test Runner"]
    TestExec --> UnitRun["Unit Test Runner"]
    
    BulkRun --> Results["Test Results"]
    UnitRun --> Results
    
    Results --> Pass["All Pass"] 
    Results --> Fail["Test Failures"]
    
    Pass --> Success["Build Success"]
    Fail --> Analysis["Failure Analysis"]
    Analysis --> Debug["Debug/Fix"]
    Debug --> CodeChange
```

**Test Execution Phases:**
1. **Pre-test setup** - Build tools and libraries
2. **Bulk test execution** - Run parameterized test suites  
3. **Unit test validation** - Execute individual test cases
4. **Result aggregation** - Collect and report outcomes
5. **Failure analysis** - Debug test failures

Sources: [xed_mbuild.py:294-416](), [examples/xed_examples_mbuild.py:452-461](), [xed_build_common.py:1-558]()