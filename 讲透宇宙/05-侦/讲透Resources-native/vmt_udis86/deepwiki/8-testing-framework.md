<!-- source: DeepWiki mcp.deepwiki.com · repo vmt/udis86 · page 8 Testing Framework · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/manual/libudis86.rst](docs/manual/libudis86.rst)
- [tests/difftest.sh.in](tests/difftest.sh.in)
- [tests/libcheck.c](tests/libcheck.c)

</details>



The udis86 testing framework provides comprehensive validation of the disassembler library through multiple testing approaches: unit tests for library functionality, assembly validation tests that verify disassembly accuracy against reference outputs, and automated test generation from instruction definitions. This system ensures correctness across different x86 architectures (16/32/64-bit) and vendor-specific instruction sets.

For information about the specific test infrastructure scripts and execution flow, see [Test Infrastructure](#8.1). For details about the unit test implementation and library validation, see [Unit and Integration Tests](#8.2). For information about the assembly test files and architecture-specific validation, see [Assembly Test Suite](#8.3).

## Testing Architecture Overview

The testing framework consists of three primary components that work together to validate udis86's functionality across different dimensions:

```mermaid
graph TB
    subgraph "Test Generation"
        XML[docs/x86/optable.xml]
        OPRGEN[tests/oprgen.py]
        XML --> OPRGEN
    end
    
    subgraph "Unit Testing"
        LIBCHECK[tests/libcheck.c]
        TEST_DIS[tests/test_dis]
        SYM_RESOLVER[tests/sym_resolver]
        OVRRUN[tests/ovrrun]
    end
    
    subgraph "Assembly Validation Testing"
        DIFFTEST[tests/difftest.sh]
        ASM_16[tests/asm/16/]
        ASM_32[tests/asm/32/]
        ASM_64[tests/asm/64/]
        REF_FILES[".ref and .Sref files"]
    end
    
    subgraph "Test Execution Tools"
        YASM[yasm assembler]
        UDCLI[udcli disassembler]
        RESULTS[tests/_results/]
    end
    
    subgraph "Core Library"
        LIBUDIS86[libudis86]
    end
    
    OPRGEN --> ASM_16
    OPRGEN --> ASM_32
    OPRGEN --> ASM_64
    
    LIBCHECK --> LIBUDIS86
    TEST_DIS --> LIBUDIS86
    SYM_RESOLVER --> LIBUDIS86
    OVRRUN --> LIBUDIS86
    
    DIFFTEST --> YASM
    DIFFTEST --> UDCLI
    YASM --> UDCLI
    UDCLI --> RESULTS
    
    ASM_16 --> DIFFTEST
    ASM_32 --> DIFFTEST
    ASM_64 --> DIFFTEST
    REF_FILES --> DIFFTEST
    
    UDCLI --> LIBUDIS86
```

Sources: [tests/libcheck.c:1-233](), [tests/difftest.sh.in:1-145](), [.gitignore:27-38]()

## Test Data Flow

The testing process follows a systematic flow from instruction definitions through code generation, assembly, disassembly, and validation:

```mermaid
flowchart LR
    subgraph "Source Definitions"
        A[optable.xml<br/>"Instruction definitions"]
    end
    
    subgraph "Test Generation"
        B[oprgen.py<br/>"Assembly test generator"]
        C[".asm files<br/>Generated test cases"]
    end
    
    subgraph "Assembly Pipeline"
        D[yasm<br/>"YASM assembler"]
        E[".bin files<br/>Binary executables"]
    end
    
    subgraph "Disassembly Pipeline"
        F[udcli<br/>"udis86 CLI tool"]
        G[".out files<br/>Disassembly output"]
    end
    
    subgraph "Validation"
        H[".ref/.Sref files<br/>Reference outputs"]
        I[diff<br/>"Comparison tool"]
        J["PASS/FAIL results"]
    end
    
    subgraph "Unit Testing"
        K[libcheck.c<br/>"Unit test framework"]
        L[test execution<br/>"Direct library calls"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> I
    H --> I
    I --> J
    
    K --> L
    L --> J
    
    style A fill:#f9f9f9
    style E fill:#f9f9f9
    style G fill:#f9f9f9
    style J fill:#e6ffe6
```

Sources: [tests/difftest.sh.in:88-103](), [tests/libcheck.c:95-175]()

## Test Framework Components

### Unit Test Framework

The unit testing system is implemented in `libcheck.c` and provides a custom testing framework with macros for test case definition and assertion checking:

| Component | Purpose | Key Functions |
|-----------|---------|---------------|
| `TEST_DECL(name)` | Declares a test case name | Test identification |
| `TEST_CHECK(cond)` | Validates boolean conditions | Basic assertions |
| `TEST_CHECK_INT(expr, val)` | Validates integer equality | Numeric comparisons |
| `TEST_CHECK_OP_REG(o, n, r)` | Validates operand registers | Instruction validation |

The framework tracks test execution through global counters:
- `testcase_check_count` - Total number of checks executed
- `testcase_check_fails` - Number of failed checks

Sources: [tests/libcheck.c:30-75]()

### Assembly Diff Testing System

The `difftest.sh` script provides automated assembly validation testing across multiple architectures and vendors:

```mermaid
graph TB
    subgraph "Test Configuration"
        MODES["16/32/64-bit modes"]
        VENDORS["amd/intel/any vendors"]
        ORG_OPTS["org directives"]
    end
    
    subgraph "Test Execution Functions"
        FOR_EACH_ASM["for_each_asm()"]
        DIFF_TEST["diff_test()"]
        UPDATE_REF["update_ref()"]
        ASM_ORG["asm_org()"]
        VENDOR_OPT["vendor_opt()"]
        ORG_OPT["org_opt()"]
    end
    
    subgraph "File Processing"
        ASM_FILES[".asm source files"]
        BIN_FILES[".bin assembled files"]
        OUT_FILES[".out disassembly files"]
        REF_FILES[".ref/.Sref reference files"]
        DIFF_LOGS[".diff.log comparison results"]
    end
    
    MODES --> FOR_EACH_ASM
    VENDORS --> FOR_EACH_ASM
    FOR_EACH_ASM --> DIFF_TEST
    FOR_EACH_ASM --> UPDATE_REF
    
    DIFF_TEST --> ASM_ORG
    DIFF_TEST --> VENDOR_OPT
    DIFF_TEST --> ORG_OPT
    
    ASM_FILES --> DIFF_TEST
    DIFF_TEST --> BIN_FILES
    BIN_FILES --> OUT_FILES
    OUT_FILES --> REF_FILES
    REF_FILES --> DIFF_LOGS
```

Sources: [tests/difftest.sh.in:106-137](), [tests/difftest.sh.in:79-103]()

### Test Directory Structure

The testing system organizes test files in a hierarchical directory structure that maps to different x86 architectures and vendors:

| Directory Path | Contents | Purpose |
|----------------|----------|---------|
| `tests/asm/16/` | 16-bit assembly tests | Real mode validation |
| `tests/asm/32/` | 32-bit assembly tests | Protected mode validation |
| `tests/asm/64/` | 64-bit assembly tests | Long mode validation |
| `tests/asm/{mode}/amd/` | AMD-specific tests | Vendor-specific instructions |
| `tests/asm/{mode}/intel/` | Intel-specific tests | Vendor-specific instructions |
| `tests/_results/` | Test output files | Generated during test execution |

Sources: [tests/difftest.sh.in:110-118](), [.gitignore:33-35]()

## Test Execution Flow

The testing framework supports both automated batch testing and individual test case execution:

### Batch Test Execution

The `for_each_asm` function iterates through all test combinations:

1. **Mode Iteration**: Tests each architecture (16, 32, 64-bit)
2. **Vendor Iteration**: Tests each vendor configuration (amd, intel, any)
3. **File Discovery**: Finds all `.asm` files in relevant directories
4. **Test Execution**: Runs either `diff_test` or `update_ref` on each file

### Individual Test Validation

The `diff_test` function performs the complete validation cycle:

1. **Assembly**: Uses `yasm` to convert `.asm` to `.bin`
2. **Disassembly**: Uses `udcli` to convert `.bin` to `.out`
3. **Comparison**: Uses `diff` to compare `.out` with reference files
4. **Reporting**: Generates pass/fail results and difference logs

Sources: [tests/difftest.sh.in:79-103](), [tests/difftest.sh.in:106-137]()

## Integration with Build System

The testing framework integrates with the autotools build system through template processing and dependency management:

- **Template Processing**: `difftest.sh.in` is processed by autoconf to generate `difftest.sh`
- **Tool Detection**: Configure script detects required tools (`yasm`, `python`)
- **Path Configuration**: Build paths are substituted into test scripts
- **Dependency Tracking**: Test execution depends on successful library and tool builds

The `.gitignore` configuration excludes generated test artifacts while preserving source test files and reference outputs.

Sources: [tests/difftest.sh.in:27-31](), [.gitignore:27-38]()

---

