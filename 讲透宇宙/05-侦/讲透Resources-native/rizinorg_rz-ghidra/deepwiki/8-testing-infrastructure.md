<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/rz-ghidra · page 8 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/db/extras/analysis_ghidra](test/db/extras/analysis_ghidra)
- [test/db/extras/asm_ghidra](test/db/extras/asm_ghidra)
- [test/db/extras/ghidra](test/db/extras/ghidra)

</details>



## Purpose and Scope

This document describes the comprehensive test infrastructure for rz-ghidra, which validates decompilation, disassembly, and analysis functionality across multiple architectures. The testing system ensures that changes do not break functionality through automated test execution in CI/CD pipelines.

For information about the CI/CD pipeline configuration and automation, see [Continuous Integration](#9.1). For information about the build system that compiles the code being tested, see [Build and Installation](#7).

---

## Test Framework Structure

The rz-ghidra test suite uses a structured text-based format where each test case is defined by several key sections. Tests are executed by Rizin's test runner, which compares actual output against expected output.

### Test Case Format

Each test case follows a consistent structure with the following components:

| Component | Purpose | Required |
|-----------|---------|----------|
| `NAME` | Unique identifier for the test case | Yes |
| `FILE` | Path to binary file in rizin-testbins | Yes |
| `ARGS` | Optional command-line arguments | No |
| `CMDS` | Rizin commands to execute | Yes |
| `EXPECT` | Expected output for comparison | Yes |
| `RUN` | Marker indicating end of test case | Yes |
| `BROKEN` | Flag indicating known broken test | No |

**Example Test Structure:**

```
NAME=x86_32
FILE=rizin-testbins/elf/crackme0x05
EXPECT=<<EOF
x86:LE:32:default:gcc

undefined4 main(void)
{
    int32_t var_88h;
    int32_t var_7ch;
    
    sym.imp.printf("IOLI Crackme Level 0x05\n");
    sym.imp.printf("Password: ");
    sym.imp.scanf(0x80486b2, &var_7ch);
    sym.check((int32_t)&var_7ch);
    return 0;
}
EOF
CMDS=<<EOF
pdgss
s main
af
pdg
EOF
RUN
```

Sources: [test/db/extras/ghidra:1-24]()

### Test Execution Flow

```mermaid
graph TB
    TestFile["Test File<br/>(test/db/extras/ghidra)"]
    Parser["Test Parser"]
    LoadBin["Load Binary<br/>(rizin-testbins)"]
    ExecCmds["Execute CMDS<br/>Sequence"]
    CaptureOut["Capture Output"]
    Compare["Compare with<br/>EXPECT"]
    Result["Test Result<br/>(Pass/Fail)"]
    
    TestFile --> Parser
    Parser --> LoadBin
    LoadBin --> ExecCmds
    ExecCmds --> CaptureOut
    CaptureOut --> Compare
    Compare --> Result
    
    Parser -.parses.-> NAME["NAME field"]
    Parser -.parses.-> FILE["FILE field"]
    Parser -.parses.-> CMDS["CMDS block"]
    Parser -.parses.-> EXPECT["EXPECT block"]
    
    NAME -.identifies.-> Result
    FILE -.locates.-> LoadBin
    CMDS -.drives.-> ExecCmds
    EXPECT -.defines.-> Compare
```

**Test Execution Process:**

1. **Parsing**: Test runner parses test file sections (NAME, FILE, CMDS, EXPECT)
2. **Binary Loading**: Loads binary from `rizin-testbins` collection
3. **Command Execution**: Executes Rizin commands in CMDS block sequentially
4. **Output Capture**: Captures all output produced by commands
5. **Comparison**: Compares captured output with EXPECT block content
6. **Result Reporting**: Reports pass/fail status with differences if any

Sources: [test/db/extras/ghidra:1-52]()

### Test Binary Collection

Tests rely on the `rizin-testbins` repository, which contains binaries across multiple architectures and formats:

| Format | Architectures | Example Binaries |
|--------|---------------|------------------|
| ELF | x86, x86_64, ARM, MIPS, PowerPC, AARCH64 | crackme0x05, hello_world, syscall_mips |
| MZ | x86_16 | unzip.exe |
| Mach-O | x86_64, ARM64 | arg |
| PRG | 6502 | t01.prg |
| DOL | PowerPC BE 32 | sqrxz4-gc.dol |
| Z64 | MIPS BE 64 | demo.z64 |

Sources: [test/db/extras/ghidra:2,55,92,192,228](), [test/db/extras/asm_ghidra:2,38,94]()

---

## Decompilation Test Suite

The decompilation test suite contains 370+ test cases validating the `pdg` command family and associated decompilation functionality. These tests cover a wide range of architectures, features, and edge cases.

### Architecture Coverage

```mermaid
graph LR
    subgraph "Decompilation Tests"
        x86_32["x86_32<br/>32-bit Intel"]
        x86_64["x86_64<br/>64-bit Intel"]
        x86_16["x86_16<br/>Real Mode"]
        ARM["ARM_LE_32<br/>32-bit ARM"]
        ARM64["AARCH64<br/>64-bit ARM"]
        MIPS32["MIPS_BE_32<br/>MIPS Big-Endian"]
        MIPS64["MIPS_BE_64<br/>MIPS 64-bit"]
        PPC32["PowerPC_BE_32<br/>PowerPC 32-bit"]
        PPC64["PowerPC_LE_64<br/>PowerPC 64-bit"]
        M68K["68000_BE_32<br/>Motorola 68000"]
        Sparc["sparc_BE_32<br/>SPARC"]
        AVR["avr8_LE_16<br/>AVR 8-bit"]
        Proc6502["6502<br/>6502 Processor"]
        V850["v850<br/>Renesas V850"]
    end
    
    subgraph "Test Files"
        GhidraTests["test/db/extras/ghidra"]
    end
    
    GhidraTests --> x86_32
    GhidraTests --> x86_64
    GhidraTests --> x86_16
    GhidraTests --> ARM
    GhidraTests --> ARM64
    GhidraTests --> MIPS32
    GhidraTests --> MIPS64
    GhidraTests --> PPC32
    GhidraTests --> PPC64
    GhidraTests --> M68K
    GhidraTests --> Sparc
    GhidraTests --> AVR
    GhidraTests --> Proc6502
    GhidraTests --> V850
```

Sources: [test/db/extras/ghidra:1,54,91,191](), [test/db/extras/asm_ghidra:1,37,93,122,184,246,269,330,391,455,516,577,640]()

### Feature Coverage

The decompilation tests validate specific functionality areas:

#### Variable and Type Handling

| Feature | Test Name | Commands Used |
|---------|-----------|---------------|
| Global variables | `global variables` | `avga`, `pdg` |
| Global flags | `global flag` | `pdg`, `e ghidra.rawptr` |
| Raw pointers | `rawptr` | `e ghidra.rawptr=1/0`, `pdg` |
| Function variables | `function variable annotations` | `pdgj` (JSON output) |
| Typedef support | `typedef` | `to`, `afvs`, `pdg` |

Sources: [test/db/extras/ghidra:228-328,330-1037,1039-1126,1991-2192]()

#### Annotation System

Tests validate the `RzAnnotatedCode` annotation system, which provides rich metadata about decompiled code:

```mermaid
graph TB
    DecompOut["Decompiled Output"]
    Annotations["Annotations Array"]
    
    DecompOut --> CodeText["code field:<br/>Plain C text"]
    DecompOut --> Annotations
    
    Annotations --> OffsetAnnot["offset annotations:<br/>Maps code to addresses"]
    Annotations --> TypeAnnot["type annotations:<br/>function_name, local_variable,<br/>global_variable, etc."]
    Annotations --> SyntaxAnnot["syntax_highlight:<br/>keyword, datatype, comment,<br/>function_name, etc."]
    
    OffsetAnnot -.example.-> Offset1["start: 137, end: 141<br/>offset: 4198782"]
    TypeAnnot -.example.-> Type1["function_parameter<br/>name: argc"]
    SyntaxAnnot -.example.-> Syntax1["syntax_highlight: keyword"]
```

**JSON Annotation Test Example:**
```json
{
  "code": "undefined4 main(void)\n{ ... }",
  "annotations": [
    {
      "start": 137,
      "end": 141,
      "type": "function_name",
      "name": "main",
      "offset": 4198782
    },
    {
      "start": 146,
      "end": 150,
      "type": "function_parameter",
      "name": "argc"
    }
  ]
}
```

Sources: [test/db/extras/ghidra:330-1037,1039-1126,1128-1660]()

#### Output Format Tests

| Format | Command | Purpose |
|--------|---------|---------|
| Default C | `pdg` | Standard C output |
| JSON | `pdgj` | Structured output with annotations |
| XML | `pdgx` | Ghidra XML format |
| Debug XML | `pdgxx` | Detailed XML with internal state |
| Offset-annotated | `pdgo` | C code with address offsets |
| Comment commands | `pdgc` | Rizin commands as comments |

Sources: [test/db/extras/ghidra:18-23,44-51,83-88,182-187,1032-1036]()

#### Complex Scenario Tests

**aeropause Test Cases**: These tests validate comprehensive decompilation with multiple advanced features:

- **Struct member access**: `bright->morning->saved_argc`
- **Type conversion**: `RizinTypeFactory` handling custom types
- **Switch statements**: Multi-case switch with jump tables
- **Enum values**: `AMBASSADOR_PURE`, `AMBASSADOR_REASON`, etc.
- **String handling**: Pointer comparisons and string operations
- **Multiple calling conventions**: With and without base pointer

```mermaid
graph TB
    subgraph "aeropause32 Test"
        Input32["bins/dectest32<br/>32-bit x86 binary"]
        Types32["bins/types.h<br/>Type definitions"]
        Cmds32["Commands:<br/>aaa, to types.h,<br/>afvs (set vars),<br/>pdg"]
        Output32["Decompiled Output<br/>with custom types"]
    end
    
    subgraph "aeropause64 Test"
        Input64["bins/dectest64<br/>64-bit x86 binary"]
        Types64["bins/types.h<br/>Type definitions"]
        Cmds64["Commands:<br/>aaa, afvr (registers),<br/>to types.h, pdg"]
        Output64["Decompiled Output<br/>with overlap warnings"]
    end
    
    Input32 --> Cmds32
    Types32 --> Cmds32
    Cmds32 --> Output32
    
    Input64 --> Cmds64
    Types64 --> Cmds64
    Cmds64 --> Output64
    
    Output32 -.validates.-> Structs["Struct access:<br/>Bright, Morning, Window"]
    Output32 -.validates.-> Enums["Enum constants:<br/>AMBASSADOR_*"]
    Output32 -.validates.-> Switch["Switch tables:<br/>5 cases at 0x804a070"]
    
    Output64 -.validates.-> Warnings["Overlap warnings"]
    Output64 -.validates.-> RegParams["Register parameters"]
```

Sources: [test/db/extras/ghidra:1663-1814,1816-1900,1902-1988]()

---

## Disassembly Test Suite

The disassembly test suite validates Sleigh-based disassembly across 14 architectures through the `asm_ghidra` plugin. Tests verify instruction mnemonics, operand formatting, and multi-architecture support.

### Architecture-Specific Tests

```mermaid
graph TB
    subgraph "Disassembly Test Suite"
        direction TB
        TestFile["test/db/extras/asm_ghidra"]
        
        TestFile --> x86Tests["x86 Tests"]
        TestFile --> ARMTests["ARM Tests"]
        TestFile --> MIPSTests["MIPS Tests"]
        TestFile --> PPCTests["PowerPC Tests"]
        TestFile --> OtherTests["Other Architectures"]
        
        x86Tests --> x86_32T["x86_32:<br/>crackme0x05"]
        x86Tests --> x86_64T["x86_64:<br/>hello_world"]
        x86Tests --> x86_16T["x86_16:<br/>unzip.exe"]
        
        ARMTests --> ARM32T["ARM_LE_32:<br/>dwarf_load"]
        ARMTests --> ARM64T["AARCH64_LE_64:<br/>mtk-su"]
        
        MIPSTests --> MIPSBE32T["MIPS_BE_32:<br/>syscall_mips"]
        MIPSTests --> MIPSBE64T["MIPS_BE_64:<br/>demo.z64"]
        MIPSTests --> MIPSLE32T["MIPS_LE_32:<br/>jniO0-mips"]
        
        PPCTests --> PPCBE32T["PowerPC_BE_32:<br/>sqrxz4-gc.dol"]
        PPCTests --> PPCLE64T["PowerPC_LE_64:<br/>mosquito-ppc64le"]
        
        OtherTests --> SparcT["sparc_BE_32:<br/>elf-sparc-execstack"]
        OtherTests --> AVRT["avr8_LE_16:<br/>bugurtos-avr.elf"]
        OtherTests --> M68KT["68000_BE_32:<br/>busybox.m68k"]
    end
    
    x86_32T -.command.-> pdq1["pdq 24"]
    ARM32T -.command.-> pdq2["pdq 50"]
    MIPSBE64T -.command.-> pdq3["pdq 50"]
```

Sources: [test/db/extras/asm_ghidra:1-35,37-91,93-120,122-182,184-244,246-267,269-328,330-389,391-453,455-514,516-575,577-637,640-698]()

### Command-Line Tool Tests

Tests validate the `rz-asm` command-line interface for standalone disassembly:

**Standard Architecture Test:**
```bash
rz-asm -a ghidra -c x86:LE:32:default:gcc -d 89e1909090909090909090909090
# Expected output:
# MOV ecx,esp
# NOP
# NOP
# ...
```

**Short CPU Name Test:**
```bash
rz-asm -a ghidra -c v850 -b 32 -d 8100e009
# Expected output:
# zxb r1
# cmp r0, r1
```

Sources: [test/db/extras/asm_ghidra:700-720,722-756]()

### Configuration Tests

Tests validate architecture configuration through `asm.cpu` and `asm.bits` settings:

| Test | Configuration | Purpose |
|------|--------------|---------|
| `asm.cpu short` | `e asm.cpu=v850` | Short CPU name resolution |
| Architecture switching | `pdga` command | Verify correct Sleigh spec loaded |

Sources: [test/db/extras/asm_ghidra:722-745,747-756]()

---

## Analysis Test Suite

The analysis test suite validates instruction semantic analysis, ESIL generation, and instruction type classification through the `analysis_ghidra` plugin.

### Instruction Type Classification

```mermaid
graph LR
    subgraph "Instruction Type Tests"
        x86Inst["x86 Instructions"]
        ARM64Inst["AARCH64 Instructions"]
        V850Inst["V850 Instructions"]
    end
    
    subgraph "Instruction Types Validated"
        mov["mov: register moves"]
        load["load: memory reads"]
        store["store: memory writes"]
        cmp["cmp: comparisons"]
        acmp["acmp: arithmetic compare"]
        add["add/sub: arithmetic"]
        mul["mul/mod: multiplication"]
        shift["shr/shl/sar: shifts"]
        logic["or/and/xor: logic"]
        xchg["xchg: exchange"]
        call["icall: indirect calls"]
        push["rpush/upush/pop: stack ops"]
    end
    
    x86Inst --> mov
    x86Inst --> load
    x86Inst --> store
    x86Inst --> cmp
    x86Inst --> call
    x86Inst --> push
    
    ARM64Inst --> load
    ARM64Inst --> store
    
    V850Inst --> cmp
    V850Inst --> load
```

**Instruction Type Test Example:**
```
0x00000000 MOV ecx,esp
type: mov
----
0x00000000 MOV eax,[0x804a068]
type: load
----
0x00000000 MOV [0x804a068],eax
type: store
```

Sources: [test/db/extras/analysis_ghidra:1-175,177-197]()

### ESIL Generation Tests

Tests validate pcode-to-ESIL translation for semantic analysis:

**V850 CMP Instruction ESIL:**
```
address: 0x0
opcode: cmp r7, r6
type: cmp
esil: r7,NUM,r6,NUM,-,32,1,<<,1,SWAP,-,&,4294967287,psw,NUM,&,...
```

The ESIL (Evaluable Strings Intermediate Language) output enables Rizin's analysis framework to understand instruction semantics for:
- Emulation
- Symbolic execution
- Value tracking
- Control flow analysis

Sources: [test/db/extras/analysis_ghidra:199-232,234-266]()

### Architecture-Specific Analysis

| Architecture | Test Name | Validated Operations |
|--------------|-----------|---------------------|
| x86:LE:32:default:gcc | `x86:LE:32:default:gcc` | 23 instruction types |
| AARCH64:LE:64:v8A:gcc | `AARCH64:LE:64:v8A:gcc` | load/store operations |
| V850:LE:32:default | `v850cmp`, `v850load` | comparison, load operations |

Sources: [test/db/extras/analysis_ghidra:1-175,177-197,199-232,234-266]()

---

## CI/CD Integration

The test infrastructure integrates with continuous integration systems to automatically validate changes.

### Test Execution Pipeline

```mermaid
graph TB
    subgraph "GitHub Actions"
        GHPush["Push/PR Event"]
        GHCheckout["Checkout Code<br/>+ Submodules"]
        GHBuild["Build System:<br/>CMake + Make"]
        GHTest["Run Test Suite:<br/>make test"]
        GHReport["Report Results"]
    end
    
    subgraph "Travis CI"
        TRPush["Push/PR Event"]
        TRMatrix["Build Matrix:<br/>x86_64, ARM64,<br/>S390X, PPC64"]
        TRBuild["Build System:<br/>CMake + Make"]
        TRTest["Run Test Suite:<br/>make test"]
        TRReport["Report Results"]
    end
    
    subgraph "Test Suites Executed"
        DecompTests["370+ Decompilation<br/>Tests"]
        AsmTests["Multi-Architecture<br/>Disassembly Tests"]
        AnalysisTests["Instruction Analysis<br/>Tests"]
    end
    
    GHPush --> GHCheckout
    GHCheckout --> GHBuild
    GHBuild --> GHTest
    GHTest --> DecompTests
    GHTest --> AsmTests
    GHTest --> AnalysisTests
    DecompTests --> GHReport
    AsmTests --> GHReport
    AnalysisTests --> GHReport
    
    TRPush --> TRMatrix
    TRMatrix --> TRBuild
    TRBuild --> TRTest
    TRTest --> DecompTests
    TRTest --> AsmTests
    TRTest --> AnalysisTests
    DecompTests --> TRReport
    AsmTests --> TRReport
    AnalysisTests --> TRReport
```

### Platform Coverage

| Platform | CI System | Architectures Tested |
|----------|-----------|---------------------|
| Linux (Docker) | GitHub Actions | x86_64 |
| Windows | GitHub Actions | x86_64 |
| Linux Multi-Arch | Travis CI | x86_64, ARM64, S390X, PPC64 |

**CI Test Validation Flow:**

1. **Trigger**: Push or pull request event
2. **Environment Setup**: Clone repository with submodules (ghidra/, rizin-testbins/)
3. **Build**: Compile plugins via CMake build system
4. **Test Execution**: Run test suite with Makefile-based runner
5. **Result Comparison**: Compare actual vs. expected output for each test
6. **Reporting**: Report pass/fail status and differences

Sources: References to Diagram 6 in system architecture overview

---

## Test Maintenance

### Adding New Tests

To add a new test case:

1. Create test entry in appropriate file (`test/db/extras/ghidra`, `test/db/extras/asm_ghidra`, or `test/db/extras/analysis_ghidra`)
2. Provide required fields: `NAME`, `FILE`, `CMDS`, `EXPECT`
3. Ensure binary exists in `rizin-testbins` repository
4. Run test locally to verify correctness
5. Mark as `BROKEN=1` if test exposes known issue

### Test File Organization

```mermaid
graph TB
    TestRoot["test/db/extras/"]
    
    TestRoot --> GhidraFile["ghidra<br/>(Decompilation Tests)"]
    TestRoot --> AsmFile["asm_ghidra<br/>(Disassembly Tests)"]
    TestRoot --> AnalysisFile["analysis_ghidra<br/>(Analysis Tests)"]
    
    GhidraFile --> GhidraArch["Tests grouped by:<br/>- Architecture<br/>- Feature<br/>- Scenario"]
    AsmFile --> AsmArch["Tests grouped by:<br/>- Architecture<br/>- Binary format"]
    AnalysisFile --> AnalysisArch["Tests grouped by:<br/>- Architecture<br/>- Instruction type"]
    
    GhidraArch -.example.-> GEx1["x86_32 basic"]
    GhidraArch -.example.-> GEx2["global variables"]
    GhidraArch -.example.-> GEx3["aeropause32"]
    
    AsmArch -.example.-> AEx1["x86_32"]
    AsmArch -.example.-> AEx2["MIPS_BE_64"]
    AsmArch -.example.-> AEx3["rz-asm tool"]
    
    AnalysisArch -.example.-> AnEx1["x86 types"]
    AnalysisArch -.example.-> AnEx2["v850cmp"]
    AnalysisArch -.example.-> AnEx3["AARCH64 load"]
```

Sources: [test/db/extras/ghidra:1](), [test/db/extras/asm_ghidra:1](), [test/db/extras/analysis_ghidra:1]()

---

## Summary

The rz-ghidra testing infrastructure provides comprehensive coverage through:

- **370+ decompilation tests** validating the `pdg` command family across multiple architectures and feature sets
- **Multi-architecture disassembly tests** covering 14 different processor architectures through Sleigh
- **Instruction analysis tests** validating semantic analysis and ESIL generation
- **Automated CI/CD execution** on GitHub Actions and Travis CI across multiple platforms
- **Structured test format** enabling easy test case creation and maintenance

This testing infrastructure ensures reliability and prevents regressions as the codebase evolves.

---

