<!-- source: DeepWiki mcp.deepwiki.com · repo cea-sec/miasm · page 4 Emulation System · fetched 2026-11-16 -->

# Emulation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [example/jitter/unpack_generic.py](example/jitter/unpack_generic.py)
- [miasm/analysis/sandbox.py](miasm/analysis/sandbox.py)
- [miasm/arch/aarch64/sem.py](miasm/arch/aarch64/sem.py)
- [miasm/jitter/jitcore_cc_base.py](miasm/jitter/jitcore_cc_base.py)
- [miasm/jitter/jitcore_gcc.py](miasm/jitter/jitcore_gcc.py)
- [miasm/jitter/jitcore_llvm.py](miasm/jitter/jitcore_llvm.py)
- [miasm/jitter/loader/pe.py](miasm/jitter/loader/pe.py)
- [miasm/os_dep/win_api_x86_32.py](miasm/os_dep/win_api_x86_32.py)
- [miasm/os_dep/win_api_x86_32_seh.py](miasm/os_dep/win_api_x86_32_seh.py)
- [optional_requirements.txt](optional_requirements.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [test/arch/x86/unit/mn_seh.py](test/arch/x86/unit/mn_seh.py)
- [test/os_dep/common.py](test/os_dep/common.py)

</details>



The Emulation System in Miasm provides facilities for executing binary code within a controlled environment. It enables dynamic analysis of binaries, testing code behaviors, and observing runtime characteristics without running code natively on the host system. This allows for safer analysis of potentially malicious code and extensive instrumentation capabilities.

For related systems, see [Symbolic Execution](#3.3) for static analysis using symbolic values and [Dynamic Symbolic Execution](#3.4) for combining concrete execution with symbolic constraints.

## Architecture Overview

```mermaid
graph TD
    IRBlock["IR Block"] --> JIT["JIT Compilation"]
    JIT --> VM["Virtual Machine Manager"]
    Binary["Binary File"] --> Loader["Binary Loader"]
    Loader --> Sandbox["Sandbox Environment"]
    VM --> Sandbox
    Sandbox --> OSEmulation["OS API Emulation"]
```

The Emulation System consists of several interconnected components:

1. **JIT Compilation**: Converts IR blocks to executable native code
2. **Virtual Machine Manager (VmMngr)**: Handles memory management and CPU state
3. **Sandbox Environment**: Provides a controlled execution context
4. **OS API Emulation**: Simulates operating system functions
5. **Binary Loaders**: Handle different executable formats (PE, ELF)

Sources: [miasm/jitter/jitcore_cc_base.py](), [miasm/jitter/jitcore_gcc.py](), [miasm/jitter/jitcore_llvm.py](), [setup.py:154-277]()

## JIT Compilation System

The Just-In-Time (JIT) compilation system converts Miasm's IR to native executable code for efficient execution. Miasm provides multiple JIT backends to balance performance and compatibility across platforms.

```mermaid
graph TD
    IRBlock["IR Block"] --> JitCore["JitCore"] 
    JitCore --> JitCc["JitCore_Cc_Base"]
    JitCore --> JitPython["Python JIT"]
    JitCc --> JitGcc["JitCore_Gcc"]
    JitCc --> JitLLVM["JitCore_LLVM"]
    
    JitGcc --> GCC["GCC Compiler"]
    JitLLVM --> LLVM["LLVM Library"]
    
    GCC --> SharedLib["Shared Library (.so/.dll)"]
    LLVM --> LLVMFunc["LLVM Function"]
    
    SharedLib --> Exec["Execute Native Code"]
    LLVMFunc --> Exec
    JitPython --> Exec
```

### JIT Backends

Miasm offers three JIT backends:

| Backend | Class | Description | Performance | Platform Support |
|---------|-------|-------------|------------|------------------|
| GCC | `JitCore_Gcc` | Uses system GCC to compile | Fast | All with GCC |
| LLVM | `JitCore_LLVM` | Uses LLVM for optimized compilation | Fast | All with LLVM |
| Python | Built-in | Pure Python implementation | Slow | All |

The GCC and LLVM backends both inherit from `JitCore_Cc_Base`, which provides common functionality for C compiler-based backends.

Sources: [miasm/jitter/jitcore_cc_base.py](), [miasm/jitter/jitcore_gcc.py](), [miasm/jitter/jitcore_llvm.py]()

### JIT Core Implementation 

```mermaid
graph TD
    JitCore_Gcc["JitCore_Gcc Class"] --> init["__init__(lifter, bin_stream)"]
    JitCore_Gcc --> deleteCB["deleteCB(offset)"]
    JitCore_Gcc --> load_code["load_code(label, fname_so)"]
    JitCore_Gcc --> add_block["add_block(block)"]
    JitCore_Gcc --> gen_C_source["gen_C_source(lifter, func_code)"]
    
    add_block --> gen_c_code["gen_c_code(block)"]
    gen_c_code --> compile["Compile with GCC"]
    compile --> cache["Cache in tempdir"]
    
    JitCore_Gcc --> Jitgcc["Jitgcc Module"]
    Jitgcc --> gcc_exec_block["gcc_exec_block"]
    
    load_code --> ctypes["ctypes.cdll.LoadLibrary"]
```

The JIT compilation process:

1. IR blocks are converted to C code
2. The C code is compiled to a shared library using the selected backend
3. The compiled code is loaded and executed
4. Compiled functions are cached to avoid recompilation

The JIT system supports multiple CPU architectures through architecture-specific modules:
- JitCore_x86 (x86/x64)
- JitCore_arm (ARM)
- JitCore_aarch64 (AArch64)
- JitCore_msp430 (MSP430)
- JitCore_mips32 (MIPS32)
- JitCore_ppc32 (PowerPC32)
- JitCore_m68k (Motorola 68000)

Sources: [setup.py:155-277](), [miasm/jitter/jitcore_gcc.py:16-142](), [miasm/jitter/jitcore_llvm.py:18-145]()

## Virtual Machine Management

The Virtual Machine Manager (`VmMngr`) provides memory management and CPU state tracking for the emulation environment.

```mermaid
graph TD
    VmMngr["VmMngr"] --> MemoryMgmt["Memory Management"]
    VmMngr --> ExcHandling["Exception Handling"]
    VmMngr --> CPUState["CPU State"]
    
    MemoryMgmt --> PagesMgmt["Page Management"]
    MemoryMgmt --> Permissions["Page Permissions (R/W/X)"]
    
    ExcHandling --> MemFault["Memory Access Fault"]
    ExcHandling --> DivZero["Division by Zero"]
    ExcHandling --> BadInstr["Invalid Instruction"]
    
    CPUState --> Registers["Register State"]
    CPUState --> Flags["CPU Flags"]
```

### Memory Management

VmMngr implements a paged memory model with the following features:

- Pages with read, write, and execute permissions
- Memory protection exceptions
- Memory mapping functions

Memory permissions are defined in [miasm/jitter/csts.py]():

| Constant | Value | Description |
|----------|-------|-------------|
| PAGE_READ | 1 | Read permission |
| PAGE_WRITE | 2 | Write permission |
| PAGE_EXEC | 4 | Execute permission |

Sources: [setup.py:156-162](), [miasm/jitter/csts.py]()

## Sandbox Environment

The Sandbox component provides a high-level interface for emulation, handling execution flow, system call emulation, and execution control.

```mermaid
graph TD
    SandboxBase["Sandbox"] --> OS["OS"]
    SandboxBase --> Arch["Arch"]
    
    OS --> OS_Win["OS_Win"]
    OS --> OS_Linux["OS_Linux"]
    
    Arch --> ArchX86["x86 Architecture"]
    Arch --> ArchARM["ARM Architecture"]
    Arch --> ArchMIPS["MIPS Architecture"]
    
    OS_Win --> WinAPI["Windows API Emulation"]
    OS_Win --> SEH["SEH Handling"]
    OS_Win --> PELoader["PE Loader"]
    
    OS_Linux --> LinuxAPI["Linux API Emulation"]
    OS_Linux --> ELFLoader["ELF Loader"]
```

The Sandbox class hierarchy provides:

- OS-specific functionality (Windows/Linux)
- Architecture-specific capabilities
- Binary loading and execution
- Debugging interfaces

### Sandbox Usage

The Sandbox class provides methods for:

- Loading binaries (`__init__`)
- Running emulation (`run`)
- Direct function calls (`call`)
- Debugging and tracing (`set_trace_log`)
- Command-line argument handling (`parser`)

Sources: [miasm/analysis/sandbox.py:18-149](), [miasm/analysis/sandbox.py:185-283](), [example/jitter/unpack_generic.py:1-54]()

## OS API Emulation

The emulation system includes OS API emulation, particularly for Windows, to allow binaries to execute as they would in their native environment.

```mermaid
graph TD
    winobjs["c_winobjs Class"] --> heap["heap Object"]
    winobjs --> handle_pool["handle_generator"]
    winobjs --> allocated_pages["allocated_pages Dict"]
    winobjs --> files_hwnd["files_hwnd Dict"]
    winobjs --> cryptcontext["cryptcontext Dict"]
    
    kernel32["Win32 API Functions"] --> kernel32_CreateFile["CreateFile"]
    kernel32 --> kernel32_ReadFile["ReadFile"]
    kernel32 --> kernel32_VirtualAlloc["VirtualAlloc"]
    kernel32 --> kernel32_GlobalAlloc["GlobalAlloc"]
    
    advapi32["Advapi32 Functions"] --> advapi32_CryptAcquireContext["CryptAcquireContext"]
    advapi32 --> advapi32_CryptCreateHash["CryptCreateHash"]
    
    SEH["SEH Handling"] --> set_win_fs_0["set_win_fs_0"]
    SEH --> fake_seh_handler["fake_seh_handler"]
    SEH --> build_teb["build_teb"]
```

### Windows API Emulation

Windows API emulation is implemented in `win_api_x86_32.py` and includes emulation for:

- Memory management (HeapAlloc, VirtualAlloc, GlobalAlloc)
- File operations (CreateFile, ReadFile)
- Process and thread management
- Cryptographic functions
- Registry operations

### Structured Exception Handling (SEH)

Windows SEH is emulated in `win_api_x86_32_seh.py`, allowing binaries with exception handling to execute properly.

Sources: [miasm/os_dep/win_api_x86_32.py:89-1040](), [miasm/os_dep/win_api_x86_32_seh.py:51-590](), [test/arch/x86/unit/mn_seh.py:1-109]()

## Binary Loading

The emulation system includes loaders for various binary formats, primarily PE (Windows) and ELF (Linux).

```mermaid
graph TD
    BinaryFile["Binary File"] --> Loader["Binary Loader"]
    
    Loader --> PE["PE Loader"]
    Loader --> ELF["ELF Loader"]
    
    PE --> LoadPE["vm_load_pe"]
    PE --> LoadPEDeps["vm_load_pe_and_dependencies"]
    
    LoadPE --> SetupMemory["Setup Memory Pages"]
    LoadPE --> ResolveImports["Resolve Imports"]
    
    PE --> ImportRec["Import Reconstruction"]
    ImportRec --> ImpRecStrategy["ImpRecStrategy Class"]
    
    ELF --> LoadELF["vm_load_elf"]
```

### PE Loading

PE loading is implemented in `miasm/jitter/loader/pe.py` and provides:

- Loading PE headers and sections
- Import resolution
- DLL dependency handling
- Import reconstruction for packed binaries

### Key Functions

| Function | Description |
|----------|-------------|
| `vm_load_pe` | Loads a PE file into the virtual memory |
| `vm_load_pe_libs` | Loads DLL dependencies |
| `vm_load_pe_and_dependencies` | Recursively loads a PE and all its dependencies |
| `preload_pe` | Resolves imports for a loaded PE |
| `get_pe_dependencies` | Extracts DLL dependencies from a PE |

Sources: [miasm/jitter/loader/pe.py:24-800](), [example/jitter/unpack_generic.py:1-54]()

## Putting It All Together

The complete emulation flow typically involves:

1. **Loading the binary**: Using the appropriate loader for the file format
2. **Setting up the sandbox**: Configuring the OS environment and architecture
3. **JIT compilation**: Converting code blocks to executable native code
4. **Execution**: Running the code with appropriate hooks and callbacks
5. **Analysis**: Collecting execution data and handling results

### Example: Unpacking a Windows Binary

Here's how the various components interact in a typical use case:

```mermaid
graph TD
    PE["PE Binary"] --> Sandbox["Sandbox_Win_x86_32"]
    Sandbox --> JIT["JitCore_Gcc"]
    Sandbox --> APIEmul["Windows API Emulation"]
    Sandbox --> VmMngr["VmMngr"]
    
    JIT --> IRBlocks["IR Blocks"]
    IRBlocks --> NativeCode["Native Code"]
    
    Sandbox --> Run["sandbox.run()"]
    Run --> Error["Exception Handling"]
    
    Error --> ImpRec["Import Reconstruction"]
    ImpRec --> Dump["Dump Unpacked Binary"]
```

This example shows how the emulation system can be used to unpack a packed Windows binary, allowing for further static analysis.

Sources: [example/jitter/unpack_generic.py:1-54](), [miasm/jitter/loader/pe.py:700-790]()

## Limitations and Considerations

- Performance trade-offs between different JIT backends
- Incomplete API emulation for complex OS interactions
- Memory usage for large binaries or extensive emulation

The emulation system provides a powerful framework for dynamic analysis, but complete OS emulation is an ongoing development effort.

---

