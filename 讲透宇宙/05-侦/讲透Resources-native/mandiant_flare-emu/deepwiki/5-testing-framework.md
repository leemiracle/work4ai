<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-emu · page 5 Testing Framework · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/README.md](tests/README.md)
- [tests/flare_emu_test.py](tests/flare_emu_test.py)

</details>



## Purpose and Scope

The Testing Framework provides comprehensive validation of flare-emu's emulation capabilities across multiple analysis frameworks and binary formats. This framework tests core emulation functions, API hook implementations, and advanced features like code discovery. The testing suite ensures compatibility with IDA Pro, Radare2, and Rizin analysis frameworks while validating emulation accuracy across different architectures.

For information about the core emulation APIs being tested, see [Emulation APIs](#2.3). For details about the hook system validation, see [Hook System](#4).

## Test Categories

The testing framework is organized into four primary test categories, each targeting specific functionality:

```mermaid
graph TB
    subgraph "Core Tests"
        BASIC["flare_emu_test.py<br/>Basic Emulation Testing"]
        HOOKS["flare_emu_test_hooks.py<br/>API Hook Validation"]
        DISCOVERY["flare_emu_test_discovery.py<br/>Code Discovery Testing"] 
        OBJC["objc2_analyzer_test.py<br/>Objective-C Analysis"]
    end
    
    subgraph "Test Targets"
        EMU_RANGE["emulateRange Testing"]
        ITERATE["iterate Testing"]
        MEM_ACCESS["Memory Access Hooks"]
        API_HOOKS["CRT/Windows API Hooks"]
        CODE_DISC["Anti-Disassembly Fixes"]
        OBJC_FEAT["Objective-C Features"]
    end
    
    subgraph "Analysis Framework Support"
        IDA["IDA Pro Testing"]
        R2["Radare2 Testing"] 
        RIZIN["Rizin Testing"]
    end
    
    BASIC --> EMU_RANGE
    BASIC --> ITERATE
    BASIC --> MEM_ACCESS
    HOOKS --> API_HOOKS
    DISCOVERY --> CODE_DISC
    OBJC --> OBJC_FEAT
    
    BASIC --> IDA
    BASIC --> R2
    BASIC --> RIZIN
    HOOKS --> IDA
    DISCOVERY --> IDA
    OBJC --> IDA
```

Sources: [tests/README.md:3-8](), [tests/flare_emu_test.py:1-121]()

### Test Categories Overview

| Test Script | Purpose | Target Features |
|-------------|---------|-----------------|
| `flare_emu_test.py` | Basic emulation validation | `emulateRange`, `iterate`, memory access hooks |
| `flare_emu_test_hooks.py` | API hook correctness | CRT functions, Windows API hooks |
| `flare_emu_test_discovery.py` | Code discovery capabilities | `emulateFrom` with strict mode disabled |
| `objc2_analyzer_test.py` | Objective-C analysis | Objective-C runtime analysis features |

Sources: [tests/README.md:5-8]()

## Test Architecture and Execution Flow

The testing framework follows a structured execution pattern that validates emulation accuracy through multiple verification mechanisms:

```mermaid
flowchart TD
    subgraph "Test Initialization"
        INIT["Test Script Launch"]
        FRAMEWORK["Analysis Framework Detection"]
        BINARY["Test Binary Loading"]
    end
    
    subgraph "EmuHelper Setup"
        EH_INIT["EmuHelper(samplePath)"]
        ARCH_CHECK["Architecture Validation"] 
        FRAMEWORK_BIND["Framework Binding"]
    end
    
    subgraph "Test Execution"
        EMU_RANGE_TEST["emulateRange Validation"]
        ITERATE_TEST["iterate Testing"]
        HOOK_TEST["Hook Function Testing"]
        MEM_HOOK_TEST["Memory Access Hook Testing"]
    end
    
    subgraph "Validation Logic"
        RESULT_CHECK["Result Validation"]
        STRING_MATCH["String Matching"]
        HOOK_VERIFY["Hook Invocation Verification"]
        MEM_ACCESS_VERIFY["Memory Access Pattern Verification"]
    end
    
    INIT --> FRAMEWORK
    FRAMEWORK --> BINARY
    BINARY --> EH_INIT
    EH_INIT --> ARCH_CHECK
    ARCH_CHECK --> FRAMEWORK_BIND
    
    FRAMEWORK_BIND --> EMU_RANGE_TEST
    FRAMEWORK_BIND --> ITERATE_TEST
    FRAMEWORK_BIND --> HOOK_TEST
    FRAMEWORK_BIND --> MEM_HOOK_TEST
    
    EMU_RANGE_TEST --> RESULT_CHECK
    ITERATE_TEST --> STRING_MATCH
    HOOK_TEST --> HOOK_VERIFY
    MEM_HOOK_TEST --> MEM_ACCESS_VERIFY
```

Sources: [tests/flare_emu_test.py:104-121](), [tests/flare_emu_test.py:26-36]()

### Framework Detection Logic

The test framework supports multiple analysis frameworks through conditional initialization:

```mermaid
graph LR
    subgraph "Command Line Arguments"
        NO_ARGS["No Arguments<br/>Default IDA Pro"]
        ONE_ARG["Sample Path<br/>Radare2 Mode"]
        TWO_ARGS["Sample + Flag<br/>Rizin Mode"]
    end
    
    subgraph "EmuHelper Initialization"
        IDA_INIT["EmuHelper()"]
        R2_INIT["EmuHelper(samplePath)"] 
        RIZIN_INIT["EmuHelper(samplePath, isRizin=True)"]
    end
    
    NO_ARGS --> IDA_INIT
    ONE_ARG --> R2_INIT
    TWO_ARGS --> RIZIN_INIT
```

Sources: [tests/flare_emu_test.py:106-114]()

## Test Binaries and Target Architecture

The testing framework includes specialized binaries designed to validate specific emulation capabilities:

| Binary Type | Architecture | Purpose | Test Script |
|-------------|--------------|---------|-------------|
| `flare_emu_test_<arch>` | Mach-O (multi-arch) | Basic emulation testing | `flare_emu_test.py` |
| `flare_emu_winhooks_test_x86.exe` | PE x86 | Windows API hook validation | `flare_emu_test_hooks.py` |
| `objc2_analyzer_test_<arch>` | Mach-O (multi-arch) | Objective-C analysis | `objc2_analyzer_test.py` |
| `flare_emu_test_discovery` | Mach-O | Anti-disassembly testing | `flare_emu_test_discovery.py` |

Sources: [tests/README.md:10-16]()

### Test Function Mapping

```mermaid
graph TB
    subgraph "Test Binary Functions"
        XORCRYPT["_xorCrypt<br/>Decryption Function"]
        PRINTF["printf/_printf<br/>Format String Function"]
        MAIN["_main<br/>Entry Point Function"]
    end
    
    subgraph "Test Validation"
        DECODE_VALID["decode() Validation<br/>testStrings Comparison"]
        PRINTF_VALID["Format String Validation<br/>Pattern Matching"]
        MEM_VALID["Memory Access Validation<br/>get_mov_types Comparison"]
    end
    
    subgraph "Test Hooks"
        CH_HOOK["ch() Call Hook<br/>Function Interception"]
        ITERATE_HOOK["iterateHook()<br/>Printf Monitoring"]
        MEM_ACCESS_HOOK["get_mov_types_hook()<br/>Memory Access Monitoring"]
    end
    
    XORCRYPT --> DECODE_VALID
    PRINTF --> PRINTF_VALID
    MAIN --> MEM_VALID
    
    XORCRYPT --> CH_HOOK
    PRINTF --> ITERATE_HOOK
    MAIN --> MEM_ACCESS_HOOK
```

Sources: [tests/flare_emu_test.py:24](), [tests/flare_emu_test.py:38-47](), [tests/flare_emu_test.py:48-53](), [tests/flare_emu_test.py:69-81]()

## Core Test Implementation Details

### emulateRange Testing

The `emulateRange` functionality is validated through the `_xorCrypt` function test, which verifies correct parameter passing and result extraction:

- **Function**: `decode()` [tests/flare_emu_test.py:26-36]()
- **Validation**: Compares decrypted output against `testStrings` array [tests/flare_emu_test.py:24]()
- **Hook Integration**: Uses `ch()` call hook for verification [tests/flare_emu_test.py:38-47]()

### iterate Testing  

The `iterate` feature validation targets `printf` function calls to ensure proper argument handling:

- **Hook Function**: `iterateHook()` [tests/flare_emu_test.py:48-53]()
- **Validation Logic**: Verifies format string patterns (starts with `%`, ends with `\n`)
- **Framework Adaptation**: Uses `_printf` for IDA Pro, `printf` for Radare2/Rizin [tests/flare_emu_test.py:108-114]()

### Memory Access Hook Testing

Advanced memory access validation compares static analysis results with dynamic emulation hooks:

- **Hook Implementation**: `get_mov_types_hook()` [tests/flare_emu_test.py:69-81]()
- **Static Analysis**: `get_mov_types()` [tests/flare_emu_test.py:83-101]()
- **Validation**: Ensures dynamic hook results match static analysis of `mov` instructions

Sources: [tests/flare_emu_test.py:56-66]()

## Running Tests and Result Interpretation

### Test Execution

Tests are executed as standalone Python scripts with optional command-line arguments for framework selection:

```bash
# IDA Pro testing (default)
python flare_emu_test.py

# Radare2 testing  
python flare_emu_test.py <sample_path>

# Rizin testing
python flare_emu_test.py <sample_path> rizin
```

### Expected Output Patterns

Successful test execution produces specific validation messages:

- **emulateRange Success**: `"emulateRange xorCrypt passed"`
- **iterate Success**: `"printf test passed"`  
- **Memory Hook Success**: `"memory access hook test passed"`
- **Failure Indicators**: Messages starting with `"FAILED:"` followed by specific error descriptions

### Architecture Limitations

Memory access hook testing is currently restricted to x86/AMD64 architectures due to instruction analysis requirements [tests/flare_emu_test.py:118-120]().

Sources: [tests/flare_emu_test.py:104-121](), [tests/README.md:18-19]()

---

