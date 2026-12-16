<!-- source: DeepWiki mcp.deepwiki.com · repo bitdefender/bddisasm · page 6 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bdshemu_fuzz/CMakeLists.txt](bdshemu_fuzz/CMakeLists.txt)
- [bdshemu_fuzz/bdshemu_fuzzer.c](bdshemu_fuzz/bdshemu_fuzzer.c)
- [isagenerator/instructions/cpuid.dat](isagenerator/instructions/cpuid.dat)

</details>



This section covers advanced features and specialized components designed for power users, security researchers, and developers working on malware analysis or low-level system programming. These topics include the fuzzing infrastructure for security testing, deep instruction set architecture (ISA) definitions, and advanced configuration options.

For basic usage of the core libraries, see [Core Libraries](#2). For development and build information, see [Build System and Development](#5).

## Fuzzing Infrastructure

The bddisasm project includes a comprehensive fuzzing infrastructure built around the `bdshemu_fuzzer` tool, designed to discover potential vulnerabilities and edge cases in the shellcode emulation engine through automated testing with both AFL and libFuzzer frameworks.

### Fuzzer Architecture

The fuzzing system operates by feeding randomized or mutated shellcode to the `bdshemu` emulator and monitoring for crashes, hangs, or unexpected behavior:

```mermaid
graph TB
    subgraph "Fuzzing Frameworks"
        afl["AFL/AFL++<br/>American Fuzzy Lop"]
        libfuzzer["libFuzzer<br/>LLVM Framework"]
    end
    
    subgraph "bdshemu_fuzzer"
        main_afl["__AFL_LOOP()<br/>AFL Integration"]
        main_libfuzz["LLVMFuzzerTestOneInput()<br/>libFuzzer Integration"]
        run_shemu["run_shemu()<br/>Core Fuzzing Logic"]
    end
    
    subgraph "Emulation Environment"
        shemu_context["SHEMU_CONTEXT<br/>Execution State"]
        stack_mem["Stack Memory<br/>0x2000 bytes"]
        intbuf["Internal Buffer<br/>Size + 0x2000"]
        shellcode["Shellcode Buffer<br/>Test Input"]
    end
    
    subgraph "bdshemu Core"
        shemu_emulate["ShemuEmulate()<br/>Emulation Engine"]
        access_shellcode["access_shellcode()<br/>Memory Handler"]
    end
    
    afl --> main_afl
    libfuzzer --> main_libfuzz
    main_afl --> run_shemu
    main_libfuzz --> run_shemu
    
    run_shemu --> shemu_context
    run_shemu --> stack_mem
    run_shemu --> intbuf
    run_shemu --> shellcode
    
    shemu_context --> shemu_emulate
    shemu_emulate --> access_shellcode
    access_shellcode --> shellcode
```

The fuzzer supports both x86 and x64 architectures through compile-time configuration, creating separate executables `shfuzzx86` and `shfuzzx64`.

Sources: [bdshemu_fuzz/bdshemu_fuzzer.c:1-216](), [bdshemu_fuzz/CMakeLists.txt:1-41]()

### Emulation Context Setup

The fuzzer creates a complete x86 execution environment for shellcode testing:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `ShellcodeBase` | `0x200000` | Base address for injected code |
| `StackBase` | `0x100000` | Stack segment base |
| `StackSize` | `0x2000` | 8KB stack allocation |
| `RegRsp` | `0x101000` | Initial stack pointer |
| `RegFlags` | `NDR_RFLAG_IF \| 2` | Interrupt flag enabled |
| `MaxInstructionsCount` | `4096` | Execution limit |

The emulation environment includes realistic segment setup with selectors and bases, particularly for `FS` and `GS` segments pointing to `0x7FFF0000` to simulate typical Windows Thread Information Block (TIB) structures.

Sources: [bdshemu_fuzz/bdshemu_fuzzer.c:97-122]()

### Fuzzer Configuration Options

The build system provides several configuration options for fuzzing:

```mermaid
graph LR
    subgraph "Build Options"
        logs["BDD_FUZZ_WITH_LOGS<br/>Enable fuzzer logging"]
        direct["BDD_FUZZ_DIRECT_MAP<br/>Direct shellcode mapping"]
    end
    
    subgraph "Compiler Detection"
        clang["Clang Compiler<br/>libFuzzer support"]
        afl_gcc["AFL-wrapped GCC<br/>AFL support"]
    end
    
    subgraph "Fuzzing Modes"
        libfuzz_mode["libFuzzer Mode<br/>-fsanitize=fuzzer"]
        afl_mode["AFL Mode<br/>__AFL_LOOP()"]
        standalone["Standalone Mode<br/>File input"]
    end
    
    logs --> libfuzz_mode
    logs --> afl_mode
    direct --> libfuzz_mode
    direct --> afl_mode
    
    clang --> libfuzz_mode
    afl_gcc --> afl_mode
```

The `ENABLE_LOGGING` macro controls verbose output during fuzzing, while `DIRECT_MAP` enables the `SHEMU_OPT_DIRECT_MAPPED_SHELL` option for alternative memory access patterns.

Sources: [bdshemu_fuzz/CMakeLists.txt:3-4](), [bdshemu_fuzz/CMakeLists.txt:16-24]()

### Default Emulation Options

The fuzzer operates with the following default `SHEMU_OPTIONS`:

```
SHEMU_OPT_TRACE_EMULATION  |
SHEMU_OPT_SUPPORT_AES      |
SHEMU_OPT_SUPPORT_APX
```

These options enable instruction tracing, AES instruction support, and Intel APX (Advanced Performance Extensions) support for comprehensive testing coverage.

Sources: [bdshemu_fuzz/bdshemu_fuzzer.c:28-30]()

## Instruction Set Architecture

The bddisasm project includes a sophisticated ISA definition system that maps processor features to specific CPUID bits and generates instruction lookup tables. This system enables precise feature detection and instruction availability checking.

### CPUID Feature Detection System

The ISA system uses a comprehensive mapping of processor features to CPUID leaf/subleaf/register/bit combinations:

```mermaid
graph TB
    subgraph "CPUID Structure"
        leaf["CPUID Leaf<br/>EAX Input"]
        subleaf["CPUID Subleaf<br/>ECX Input"]
        register["Output Register<br/>EAX/EBX/ECX/EDX"]
        bit["Feature Bit<br/>0-31"]
    end
    
    subgraph "Feature Categories"
        basic["Basic Features<br/>Leaf 0x00000001"]
        extended["Extended Features<br/>Leaf 0x00000007"]
        xsave["XSAVE Features<br/>Leaf 0x0000000D"]
        amd["AMD Features<br/>Leaf 0x80000001"]
    end
    
    subgraph "ISA Extensions"
        sse["SSE/SSE2/SSE3/SSE4<br/>SIMD Instructions"]
        avx["AVX/AVX2/AVX512<br/>Vector Extensions"]
        security["Security Features<br/>CET/SGX/MPX"]
        crypto["Cryptographic<br/>AES/SHA/GFNI"]
    end
    
    leaf --> basic
    leaf --> extended
    leaf --> xsave
    leaf --> amd
    
    basic --> sse
    extended --> avx
    extended --> security
    extended --> crypto
    
    subleaf --> extended
    register --> bit
```

The system defines over 150 processor features, each mapped to specific CPUID locations for runtime detection.

Sources: [isagenerator/instructions/cpuid.dat:1-160]()

### Core ISA Feature Mappings

Key processor feature categories and their CPUID mappings:

| Feature Category | Example Features | CPUID Leaf | Register |
|------------------|------------------|------------|----------|
| Basic x86 | `FPU`, `MSR`, `CX8`, `CMOV` | `0x00000001` | `EDX` |
| SIMD Extensions | `SSE`, `SSE2`, `SSE3`, `SSE4` | `0x00000001` | `ECX/EDX` |
| Advanced Vector | `AVX`, `AVX2`, `AVX512F` | `0x00000007` | `EBX` |
| Security Features | `CET_SS`, `CET_IBT`, `SGX` | `0x00000007` | `ECX/EDX` |
| AMD Extensions | `XOP`, `FMA4`, `TBM`, `3DNOW` | `0x80000001` | `ECX/EDX` |

### Modern Processor Extensions

Recent processor extensions supported by the ISA system:

```mermaid
graph LR
    subgraph "Intel Extensions"
        apx["APX_F<br/>Advanced Performance"]
        amx["AMX Family<br/>Advanced Matrix"]
        avx512fp16["AVX512FP16<br/>Half Precision"]
        fred["FRED<br/>Flexible Return"]
    end
    
    subgraph "Security Extensions"
        cet["CET<br/>Control Flow"]
        uintr["UINTR<br/>User Interrupts"]
        user_msr["USER_MSR<br/>User MSR Access"]
        kl["KL<br/>Key Locker"]
    end
    
    subgraph "Cryptographic"
        sha512["SHA512<br/>Hash Extensions"]
        sm3["SM3<br/>Chinese Standard"]
        sm4["SM4<br/>Chinese Cipher"]
        vaes["VAES<br/>Vector AES"]
    end
    
    subgraph "CPUID Leaf 0x07"
        subleaf0["Subleaf 0<br/>Primary Features"]
        subleaf1["Subleaf 1<br/>Extended Features"]
    end
    
    subleaf0 --> cet
    subleaf0 --> uintr
    subleaf0 --> amx
    subleaf1 --> apx
    subleaf1 --> fred
    subleaf1 --> sha512
    subleaf1 --> sm3
```

The feature detection system supports cutting-edge processor extensions including Intel's APX (Advanced Performance Extensions), AMX (Advanced Matrix Extensions), and Chinese cryptographic standards SM3/SM4.

Sources: [isagenerator/instructions/cpuid.dat:97-121](), [isagenerator/instructions/cpuid.dat:120-135]()

### ISA Extension Syntax

The CPUID feature definition format follows a structured syntax:

```
NAME : leaf, subleaf, register, bit
```

Where:
- `NAME`: ISA extension identifier matching instruction definitions
- `leaf`: CPUID EAX input value (hexadecimal)
- `subleaf`: CPUID ECX input value (`0xFFFFFFFF` if unused)
- `register`: Output register containing the feature bit (`EAX`/`EBX`/`ECX`/`EDX`)
- `bit`: Bit position (0-31) indicating feature presence

Example entries:
```
AVX512F     : 0x00000007, 0x00000000, EBX, 16
APX_F       : 0x00000007, 0x00000001, EDX, 21
RDRAND      : 0x00000001, 0xFFFFFFFF, ECX, 30
```

Sources: [isagenerator/instructions/cpuid.dat:7-12]()

## Advanced Emulation Configuration

The bdshemu emulator supports sophisticated configuration options for specialized use cases, particularly in malware analysis and security research contexts.

### Memory Access Modes

The emulator provides two primary memory access modes:

| Mode | Option Flag | Description |
|------|-------------|-------------|
| Callback Mode | Default | Uses `AccessShellcode` callback for memory operations |
| Direct Mapping | `SHEMU_OPT_DIRECT_MAPPED_SHELL` | Direct memory access to shellcode buffer |

The direct mapping mode bypasses callback overhead for performance-critical applications, while callback mode provides fine-grained control over memory access patterns.

### Emulation Limits and Safety

The fuzzer implements several safety mechanisms to prevent runaway emulation:

- **Instruction Limit**: Maximum 4096 instructions per emulation session
- **Memory Bounds**: Shellcode confined to allocated buffer with bounds checking
- **Stack Protection**: Dedicated stack space with overflow detection
- **Timeout Protection**: Implicit through instruction counting

These limits ensure that fuzzing operations complete within reasonable time bounds while providing comprehensive coverage of realistic shellcode execution patterns.

Sources: [bdshemu_fuzz/bdshemu_fuzzer.c:119](), [bdshemu_fuzz/bdshemu_fuzzer.c:74-77]()

---

