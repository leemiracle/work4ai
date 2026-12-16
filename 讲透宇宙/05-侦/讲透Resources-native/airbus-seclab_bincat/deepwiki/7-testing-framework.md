<!-- source: DeepWiki mcp.deepwiki.com · repo airbus-seclab/bincat · page 7 Testing Framework · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/conftest.py](test/conftest.py)
- [test/eggloader_powerpc.c](test/eggloader_powerpc.c)
- [test/powerpc.ini.in](test/powerpc.ini.in)
- [test/test_armv7_isn.py](test/test_armv7_isn.py)
- [test/test_armv8_isn.py](test/test_armv8_isn.py)
- [test/test_coverage.py](test/test_coverage.py)
- [test/test_powerpc_isn.py](test/test_powerpc_isn.py)
- [test/util.py](test/util.py)

</details>



The BinCAT Testing Framework provides comprehensive validation of instruction semantics across multiple architectures by comparing BinCAT's abstract interpretation results against real CPU execution. This framework ensures that BinCAT's analysis engine correctly models the behavior of actual processors for each supported instruction set architecture.

For information about configuring BinCAT analyses, see [Configuration System](#5). For details about the core analysis engine being tested, see [Core Analysis Engine](#2).

## Test Architecture Overview

The testing framework employs a multi-layered architecture that coordinates assembly compilation, BinCAT execution, CPU emulation, and result comparison across different processor architectures.

```mermaid
graph TB
    subgraph "Test Discovery & Execution"
        pytest["pytest Framework"]
        conftest["conftest.py<br/>Test Parameterization"]
        coverage["Coverage Levels<br/>Large/Medium/Small/Smoke"]
    end
    
    subgraph "Architecture-Specific Tests"
        test_ppc["test_powerpc_isn.py<br/>PowerPC Instructions"]
        test_arm7["test_armv7_isn.py<br/>ARMv7 Instructions"]
        test_arm8["test_armv8_isn.py<br/>ARMv8 Instructions"]
        test_other["Other ISA Tests<br/>x86/RISC-V"]
    end
    
    subgraph "Test Execution Framework"
        util["util.py<br/>Core Framework"]
        arch_classes["Architecture Classes<br/>ARM/PowerPC/X86/RISCV64"]
        bctest["BCTest Class<br/>Test Coordination"]
        bincat_class["Bincat Class<br/>Analysis Execution"]
    end
    
    subgraph "CPU Emulation"
        eggloader_ppc["eggloader_powerpc.c<br/>Native PowerPC"]
        eggloader_arm["eggloader_armv7.c<br/>Native ARM"]
        qemu["QEMU Emulation<br/>Cross-platform"]
        toolchain["GNU Toolchain<br/>Assembly/Compilation"]
    end
    
    subgraph "BinCAT Integration"
        ini_templates["*.ini.in Templates<br/>Configuration"]
        bincat_core["BinCAT Core<br/>Analysis Engine"]
        cfa_results["CFA Results<br/>Abstract States"]
    end
    
    pytest --> conftest
    conftest --> coverage
    coverage --> test_ppc
    coverage --> test_arm7
    coverage --> test_arm8
    coverage --> test_other
    
    test_ppc --> util
    test_arm7 --> util
    test_arm8 --> util
    test_other --> util
    
    util --> arch_classes
    arch_classes --> bctest
    bctest --> bincat_class
    bctest --> toolchain
    
    toolchain --> eggloader_ppc
    toolchain --> eggloader_arm
    toolchain --> qemu
    
    bincat_class --> ini_templates
    ini_templates --> bincat_core
    bincat_core --> cfa_results
    
    cfa_results --> util
    eggloader_ppc --> util
    qemu --> util
```

**Sources**: [test/util.py:1-576](), [test/conftest.py:1-125](), [test/test_powerpc_isn.py:1-821](), [test/test_armv7_isn.py:1-798]()

## Test Execution Flow

Each test follows a standardized execution flow that assembles code, runs it through both BinCAT and real CPU execution, then compares the results to validate instruction semantics.

```mermaid
graph TD
    start["Test Function<br/>test_*()"]
    asm_gen["Assembly Generation<br/>Template + Parameters"]
    bctest_create["BCTest.make_bc_test()<br/>Test Object Creation"]
    
    subgraph "Parallel Execution"
        bincat_path["BinCAT Path"]
        cpu_path["CPU Emulation Path"]
        
        assemble["Arch.assemble()<br/>GNU Toolchain"]
        ini_create["InitFile Creation<br/>Configuration Template"]
        bincat_run["Bincat.run()<br/>Analysis Execution"]
        cfa_extract["CFA State Extraction<br/>getReg() / getLastNode()"]
        
        cpu_assemble["Assembly Compilation<br/>Same GNU Toolchain"]
        eggloader["EggLoader Execution<br/>Native CPU / QEMU"]
        reg_extract["Register Extraction<br/>CPU State Parsing"]
    end
    
    compare["Result Comparison<br/>arch.compare()"]
    validation["Validation Logic<br/>Value/Top/Taint Checking"]
    report["Test Report<br/>Pass/Fail with Details"]
    
    start --> asm_gen
    asm_gen --> bctest_create
    bctest_create --> bincat_path
    bctest_create --> cpu_path
    
    bincat_path --> assemble
    assemble --> ini_create
    ini_create --> bincat_run
    bincat_run --> cfa_extract
    
    cpu_path --> cpu_assemble
    cpu_assemble --> eggloader
    eggloader --> reg_extract
    
    cfa_extract --> compare
    reg_extract --> compare
    compare --> validation
    validation --> report
```

**Sources**: [test/util.py:269-325](), [test/util.py:183-232](), [test/util.py:119-143]()

## Architecture Support Matrix

The testing framework supports multiple processor architectures through dedicated classes that handle architecture-specific assembly, execution, and result interpretation.

| Architecture | Test Class | Assembler | CPU Emulation | Flags Extracted |
|-------------|------------|-----------|---------------|------------------|
| **x86** | `X86` | `nasm` | `eggloader_x86` | `cf, pf, af, zf, sf, df, of` |
| **x64** | `X64` | `nasm` | `eggloader_x64` | `cf, pf, af, zf, sf, df, of` |
| **ARMv7** | `ARM` | `arm-linux-gnueabi-as` | `qemu-arm + eggloader_armv7` | `n, z, c, v` |
| **ARMv7 Thumb** | `Thumb` | `arm-linux-gnueabi-as` | `qemu-arm + eggloader_armv7thumb` | `n, z, c, v` |
| **ARMv8** | `AARCH64` | `aarch64-linux-gnu-as` | `qemu-aarch64 + eggloader_armv8` | `n, z, c, v` |
| **PowerPC** | `PowerPC` | `powerpc-linux-gnu-as` | `qemu-ppc + eggloader_powerpc` | `so, ov, ca, tbc` |
| **PowerPC64** | `PowerPC64` | `powerpc64-linux-gnu-as` | `qemu-ppc64 + eggloader_powerpc64` | `so, ov, ca, tbc` |
| **RISC-V 64** | `RISCV64` | `riscv64-linux-gnu-as` | `qemu-riscv64 + eggloader_riscv64` | None |

**Sources**: [test/util.py:359-435](), [test/util.py:444-502](), [test/util.py:510-553](), [test/util.py:562-576]()

## Test Parameterization System

The framework uses pytest parameterization with configurable coverage levels to control test thoroughness and execution time.

```mermaid
graph LR
    subgraph "Coverage Levels"
        smoke["Smoke Tests<br/>hash_single=True<br/>CI/Fast Validation"]
        small["Small Coverage<br/>Minimal Value Sets<br/>Quick Development"]
        medium["Medium Coverage<br/>Representative Values<br/>Default Level"]
        large["Large Coverage<br/>Comprehensive Values<br/>Full Validation"]
    end
    
    subgraph "Test Value Generation"
        conftest_meta["TestValues_Meta<br/>Dynamic Parameterization"]
        value_sets["Value Categories<br/>op8/op16/op32/op64<br/>shifts/flags/immediates"]
        hash_selection["Hash-based Selection<br/>Deterministic Subsets"]
    end
    
    subgraph "Architecture-Specific Values"
        arm_values["ARMv7/ARMv8 Values<br/>armv7op/armv8shift<br/>bitmasks/offsets"]
        x86_values["x86 Values<br/>carry operations<br/>flag combinations"]
        ppc_values["PowerPC Values<br/>register ranges<br/>condition codes"]
    end
    
    smoke --> conftest_meta
    small --> conftest_meta
    medium --> conftest_meta
    large --> conftest_meta
    
    conftest_meta --> value_sets
    value_sets --> hash_selection
    
    value_sets --> arm_values
    value_sets --> x86_values
    value_sets --> ppc_values
```

**Sources**: [test/conftest.py:25-125](), [test/conftest.py:59-91](), [test/conftest.py:113-124]()

## CPU Emulation Infrastructure

The framework employs native CPU emulation programs that execute the same assembly code as BinCAT to provide ground truth for comparison.

### EggLoader Architecture

```mermaid
graph TB
    subgraph "EggLoader Components"
        source_asm["Assembly Source<br/>Test Instructions"]
        compilation["GNU Toolchain<br/>Architecture-specific"]
        binary_code["Binary Opcodes<br/>Raw Machine Code"]
        
        eggloader["EggLoader Program<br/>eggloader_*.c"]
        mmap_exec["Memory Mapping<br/>PROT_EXEC regions"]
        context_save["Register Context<br/>Save/Restore"]
        execution["Native Execution<br/>Direct CPU"]
        
        result_extract["Result Extraction<br/>Register Dump"]
        flag_parsing["Flag Interpretation<br/>Architecture-specific"]
    end
    
    subgraph "PowerPC Example"
        ppc_backup["Backup Zone<br/>0x1000 fixed address"]
        ppc_inline_asm["Inline Assembly<br/>stm/lmw instructions"]
        ppc_special_regs["Special Registers<br/>CR/XER/CTR/LR"]
    end
    
    source_asm --> compilation
    compilation --> binary_code
    binary_code --> eggloader
    
    eggloader --> mmap_exec
    mmap_exec --> context_save
    context_save --> execution
    execution --> result_extract
    result_extract --> flag_parsing
    
    eggloader --> ppc_backup
    ppc_backup --> ppc_inline_asm
    ppc_inline_asm --> ppc_special_regs
```

**Sources**: [test/eggloader_powerpc.c:1-117](), [test/util.py:340-349]()

### QEMU Integration

For cross-platform testing, the framework integrates with QEMU user-mode emulation to execute binaries for non-native architectures.

**Sources**: [test/util.py:452](), [test/util.py:494](), [test/util.py:520](), [test/util.py:572]()

## Test Categories and Coverage

The testing framework organizes tests into functional categories that systematically validate different aspects of instruction behavior.

### PowerPC Instruction Categories

```mermaid
graph LR
    subgraph "Arithmetic Operations"
        basic_arith["Basic Arithmetic<br/>add/sub/addc/subfc<br/>with/without flags"]
        mul_div["Multiplication/Division<br/>mulhw/divw variants<br/>overflow handling"]
        immediate["Immediate Operations<br/>addi/addis/mulli<br/>sign extension"]
    end
    
    subgraph "Logical Operations"
        bitwise["Bitwise Logic<br/>and/or/xor/andc<br/>flag setting variants"]
        shifts["Shift Operations<br/>slw/srw/sraw<br/>immediate/register"]
        rotate["Rotate Operations<br/>rlwimi/rlwinm/rlwnm<br/>mask generation"]
    end
    
    subgraph "Control Flow"
        branches["Branch Instructions<br/>b/bl/bc variants<br/>condition codes"]
        compare["Compare Operations<br/>cmp/cmpl/cmpi<br/>condition register"]
        special["Special Registers<br/>mtspr/mfspr<br/>CR/XER operations"]
    end
    
    subgraph "Memory Operations"
        load_store["Load/Store<br/>lbz/lhz/lwz variants<br/>update forms"]
        string_ops["String Operations<br/>lswi/stswi<br/>multiple registers"]
        indexed["Indexed Operations<br/>lbzx/stwx<br/>base+index addressing"]
    end
```

**Sources**: [test/test_powerpc_isn.py:49-220](), [test/test_powerpc_isn.py:229-316](), [test/test_powerpc_isn.py:375-533](), [test/test_powerpc_isn.py:543-725]()

### ARM Instruction Categories

The ARM tests cover both ARMv7 and ARMv8 instruction sets with comprehensive data processing, memory, and control flow validation.

**Sources**: [test/test_armv7_isn.py:49-333](), [test/test_armv7_isn.py:405-785](), [test/test_armv8_isn.py:10-236]()

### Test Validation Logic

The comparison logic validates multiple aspects of instruction execution:

1. **Register Values**: Primary computation results
2. **Flag States**: Condition code updates
3. **Top Values**: Abstract interpretation precision 
4. **Taint Propagation**: Information flow tracking

**Sources**: [test/util.py:283-325](), [test/util.py:145-156]()

## Configuration Template System

Each architecture uses INI configuration templates that define the analysis environment, memory layout, and initial register states.

### PowerPC Configuration Structure

```mermaid
graph TB
    subgraph "Configuration Sections"
        analyzer["[analyzer]<br/>unroll/loglevel<br/>analysis_ep/cut"]
        program["[program]<br/>mode/call_conv<br/>architecture/format"]  
        arch_specific["[powerpc]<br/>endianness<br/>processor_version"]
        state["[state]<br/>register initialization<br/>memory mapping"]
    end
    
    subgraph "Dynamic Content"
        templates["Template Variables<br/>{filepath}/{code_length}"]
        regmem["Register/Memory<br/>{regmem} substitution"]
        overrides["Analysis Overrides<br/>{overrides} section"]
    end
    
    analyzer --> templates
    program --> templates
    arch_specific --> templates
    state --> regmem
    state --> overrides
```

**Sources**: [test/powerpc.ini.in:1-94](), [test/util.py:61-117]()

The testing framework provides comprehensive validation of BinCAT's instruction semantics across multiple architectures, ensuring reliable binary analysis through systematic comparison with real CPU execution behavior.

---

