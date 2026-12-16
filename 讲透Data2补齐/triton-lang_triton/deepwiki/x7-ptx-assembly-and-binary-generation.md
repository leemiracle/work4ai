<!-- source: DeepWiki mcp.deepwiki.com · repo triton-lang/triton · extra page PTX Assembly and Binary Generation · fetched 2026-11-22 -->

# PTX Assembly and Binary Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [bin/triton-llvm-opt.cpp](bin/triton-llvm-opt.cpp)
- [include/triton/Dialect/TritonNvidiaGPU/Transforms/Passes.h](include/triton/Dialect/TritonNvidiaGPU/Transforms/Passes.h)
- [include/triton/Dialect/TritonNvidiaGPU/Transforms/Passes.td](include/triton/Dialect/TritonNvidiaGPU/Transforms/Passes.td)
- [lib/Dialect/TritonNvidiaGPU/Transforms/CMakeLists.txt](lib/Dialect/TritonNvidiaGPU/Transforms/CMakeLists.txt)
- [lib/Target/LLVMIR/CMakeLists.txt](lib/Target/LLVMIR/CMakeLists.txt)
- [lib/Target/LLVMIR/LLVMPasses.h](lib/Target/LLVMIR/LLVMPasses.h)
- [python/src/llvm.cc](python/src/llvm.cc)
- [python/test/unit/runtime/test_bindings.py](python/test/unit/runtime/test_bindings.py)
- [third_party/nvidia/backend/compiler.py](third_party/nvidia/backend/compiler.py)
- [third_party/nvidia/triton_nvidia.cc](third_party/nvidia/triton_nvidia.cc)

</details>



## Purpose and Scope

This page documents the final stages of the NVIDIA CUDA compilation pipeline: the translation of LLVM IR to PTX assembly and the subsequent assembly of PTX into executable cubin binaries. This covers the `make_ptx()` and `make_cubin()` methods in the CUDA backend, the invocation of LLVM's code generation machinery, and the `ptxas` assembler integration.

For information about the earlier stages that produce LLVM IR, see [TritonGPU to LLVM Lowering Framework](#5.1). For NVIDIA-specific optimizations applied before reaching LLVM IR, see [NVIDIA-Specific Optimizations and Passes](#5.6.1).

## Compilation Flow Overview

The PTX assembly and binary generation phase consists of two sequential transformations:

```mermaid
graph LR
    A["LLVM IR<br/>(string)"] --> B["make_ptx()"]
    B --> C["PTX Assembly<br/>(string)"]
    C --> D["make_cubin()"]
    D --> E["cubin Binary<br/>(bytes)"]
    
    B --> F["llvm.translate_to_asm()"]
    F --> G["LLVM CodeGen"]
    G --> H["PTX Backend"]
    
    D --> I["ptxas Assembler"]
    I --> J["Optimization"]
    J --> K["Binary Output"]
```

**Diagram: PTX Assembly and Binary Generation Pipeline**

The LLVM IR (produced by the lowering passes) is first translated to PTX assembly text, then assembled into a cubin binary that can be loaded by the CUDA driver.

Sources: [third_party/nvidia/backend/compiler.py:440-543]()

## LLVM IR to PTX Translation

### Translation Process

The `make_ptx()` method orchestrates the translation from LLVM IR to PTX assembly:

```mermaid
graph TB
    A["make_ptx(src, metadata, opt, capability)"] --> B["Determine PTX Version<br/>get_ptx_version_from_options()"]
    B --> C["Determine Target Features<br/>get_features()"]
    C --> D["Call llvm.translate_to_asm()"]
    D --> E["Extract Kernel Name<br/>regex: .visible .entry"]
    E --> F["Post-process PTX<br/>Version & Target Injection"]
    F --> G["Optional: Debug Dump<br/>NVPTX_ENABLE_DUMP"]
    G --> H["Return PTX String"]
    
    D --> I["Python/C++ Binding<br/>python/src/llvm.cc"]
    I --> J["translateLLVMIRToASM()"]
    J --> K["Create TargetMachine"]
    K --> L["Set Module Triple"]
    L --> M["Run LLVM PassManager"]
    M --> N["Emit Assembly"]
```

**Diagram: LLVM IR to PTX Translation Flow**

Sources: [third_party/nvidia/backend/compiler.py:440-464](), [python/src/llvm.cc:327-407]()

### Key Parameters and Configuration

The translation requires several configuration parameters:

| Parameter | Description | Source Function |
|-----------|-------------|-----------------|
| `triple` | Target triple (`nvptx64-nvidia-cuda`) | Hardcoded in `make_ptx()` |
| `proc` | SM architecture (e.g., `sm_80a`) | `sm_arch_from_capability()` |
| `features` | PTX version feature string (e.g., `+ptx86`) | `get_features()` |
| `flags` | LLVM flags (e.g., `nvptx-mad-wide-opt`) | Hardcoded list |
| `enable_fp_fusion` | Enable FP operation fusion | From `CUDAOptions` |

Sources: [third_party/nvidia/backend/compiler.py:440-464]()

### PTX Version Determination

PTX version selection follows a specific algorithm:

```mermaid
graph TB
    A["PTX Version Selection"] --> B{"opt.ptx_version<br/>specified?"}
    B -->|Yes| C["Use Specified Version"]
    B -->|No| D["Get CUDA Version<br/>from ptxas"]
    D --> E["ptx_get_version()"]
    E --> F{"CUDA Version?"}
    F -->|"12.x"| G["Return 80 + minor<br/>(with adjustment)"]
    F -->|"11.x"| H["Return 70 + minor"]
    F -->|"10.x"| I["Return 63 + minor"]
    F -->|"13.x+"| J["Return 90 + offset"]
    
    C --> K["LLVM PTX Cap<br/>min(90, version)"]
    G --> K
    H --> K
    I --> K
    J --> K
    
    K --> L["Return +ptxXX feature"]
```

**Diagram: PTX Version Determination Logic**

The LLVM backend is currently capped at PTX 9.0 support [third_party/nvidia/backend/compiler.py:99](). The actual PTX version in the output is adjusted via post-processing.

Sources: [third_party/nvidia/backend/compiler.py:48-95]()

### Code Implementation Details

The `make_ptx()` method implementation:

```python
def make_ptx(self, src, metadata, opt, capability):
    ptx_version = get_ptx_version_from_options(opt, self.target.arch)
    
    triple = 'nvptx64-nvidia-cuda'
    proc = sm_arch_from_capability(capability)
    features = get_features(opt, self.target.arch)
    flags = ["nvptx-mad-wide-opt"]
    ret = llvm.translate_to_asm(src, triple, proc, features, flags, 
                                opt.enable_fp_fusion, False)
```

Key aspects:
- The `isObject` parameter is set to `False` to request assembly text rather than object code.
- The `nvptx-mad-wide-opt` flag enables multiply-add optimizations.
- The returned PTX is then post-processed.

Sources: [third_party/nvidia/backend/compiler.py:440-464]()

## PTX Post-Processing

### Metadata Extraction and Injection

After receiving raw PTX from LLVM, several post-processing steps occur:

```mermaid
graph LR
    A["Raw PTX from LLVM"] --> B["Extract Kernel Name<br/>regex pattern"]
    B --> C["Store in metadata['name']"]
    C --> D["Format PTX Version<br/>XX.Y format"]
    D --> E["Replace .version directive"]
    E --> F["Replace .target directive"]
    F --> G{"Debug Info<br/>Enabled?"}
    G -->|No| H["Strip debug flags"]
    G -->|Yes| I["Keep debug flags"]
    H --> J["Final PTX"]
    I --> J
```

**Diagram: PTX Post-Processing Steps**

Sources: [third_party/nvidia/backend/compiler.py:448-464]()

### Version and Target Rewriting

The PTX version and target SM are injected via regex replacement:

| Directive | Regex Pattern | Replacement |
|-----------|---------------|-------------|
| `.version` | `\.version \d+\.\d+` | `.version {ptx_major}.{ptx_minor}` |
| `.target` | `\.target sm_\d+` | `.target sm_{capability}` |

These replacements ensure the PTX matches the requested target configuration even if LLVM's PTX backend has version limitations.

Sources: [third_party/nvidia/backend/compiler.py:453-455]()

### Debug Information Handling

Debug information is conditionally removed based on compilation flags:

- When `TRITON_DISABLE_LINE_INFO` is not set AND `TRITON_LLVM_EXTRACT_DI_LOCAL_VARIABLES` is not set, the `debug` flag is stripped from PTX to allow `ptxas` optimizations [third_party/nvidia/backend/compiler.py:456-460]().
- When debug flags are preserved, source variable names and types remain available in `cuda-gdb`.

Sources: [third_party/nvidia/backend/compiler.py:456-460]()

## PTX to Cubin Assembly

### Ptxas Invocation

The `make_cubin()` method assembles PTX into cubin binary format using NVIDIA's `ptxas` assembler:

```mermaid
graph TB
    A["make_cubin(src, metadata, opt, capability)"] --> B["Get ptxas Path<br/>get_ptxas(arch)"]
    B --> C["Create Temp Files<br/>.ptx, .log"]
    C --> D["Write PTX to File"]
    D --> E["Build ptxas Command"]
    E --> F["Construct Debug Flags"]
    F --> G["Construct FP Fusion Flags"]
    G --> H["Construct Optimization Flags"]
    H --> I["Add Extra Options"]
    I --> J["Execute ptxas<br/>subprocess.run()"]
    J --> K{"Success?"}
    K -->|Yes| L["Read Binary Output"]
    K -->|No| M["Parse Error Log"]
    M --> N["Raise PTXASError"]
    L --> O["Cleanup Temp Files"]
    N --> P["Include Reproducer"]
    O --> Q["Return cubin bytes"]
    P --> Q
```

**Diagram: PTX to Cubin Assembly Process**

Sources: [third_party/nvidia/backend/compiler.py:466-543]()

### Ptxas Tool Selection

Different versions of `ptxas` are used based on the target architecture:

```python
def get_ptxas(arch: int) -> knobs.NvidiaTool:
    return knobs.nvidia.ptxas_blackwell if arch >= 100 else knobs.nvidia.ptxas
```

Blackwell (SM 100+) requires a specialized `ptxas` version. The tool path is obtained from the `knobs` configuration system.

Sources: [third_party/nvidia/backend/compiler.py:41-42]()

### Command-Line Construction

The `ptxas` command is constructed with multiple option categories:

```mermaid
graph LR
    A["Ptxas Command"] --> B["Base: ptxas path"]
    B --> C["Debug Info Flags"]
    B --> D["FP Fusion Flags"]
    B --> E["Verbosity: -v"]
    B --> F["Optimization Level"]
    B --> G["Register Allocation"]
    B --> H["Extra Options"]
    B --> I["GPU Architecture"]
    B --> J["Input/Output Files"]
    
    C --> C1["-lineinfo<br/>-suppress-debug-info<br/>OR -g"]
    D --> D1["--fmad=false<br/>(if disabled)"]
    F --> F1["--opt-level 0<br/>(if disabled)"]
    G --> G1["--regAllocOptLevel=2<br/>(ptxas 13.x bug fix)"]
    H --> H1["User-specified<br/>ptx_options"]
    I --> I1["--gpu-name=sm_XX"]
```

**Diagram: Ptxas Command-Line Structure**

Sources: [third_party/nvidia/backend/compiler.py:474-500]()

### Debug Information Options

Three debug information modes are supported:

| Mode | Condition | Flags | Purpose |
|------|-----------|-------|---------|
| No debug info | `TRITON_DISABLE_LINE_INFO=1` | `-lineinfo -suppress-debug-info` | Minimal metadata only |
| Line info only | Default | `-lineinfo` | Line numbers for profiling |
| Full debug info | `DISABLE_PTXAS_OPT=1` | `-g` | Complete debug symbols |

Full debug information synthesis (`-g`) is only enabled when `ptxas` optimizations are disabled, as the two are incompatible.

Sources: [third_party/nvidia/backend/compiler.py:474-483]()

### Optimization Control

`ptxas` optimization level can be controlled:

```python
disable_opt = ['--opt-level', '0'] if knobs.nvidia.disable_ptxas_opt else []
```

When `DISABLE_PTXAS_OPT` environment variable is set, `ptxas` runs with `--opt-level 0`, preventing register allocation and instruction scheduling optimizations. This is useful for debugging but produces slower code.

Sources: [third_party/nvidia/backend/compiler.py:488-489]()

### Register Allocation Workaround

A specific workaround is applied for `ptxas` 13.x:

```python
reg_alloc = ['--regAllocOptLevel=2']
```

This flag works around a register allocation bug in `ptxas` version 13.x series. The option is always included in the command line.

Sources: [third_party/nvidia/backend/compiler.py:494-495]()

## Debug Information and LLVM Pass Pipeline

The backend utilizes specialized LLVM passes to generate and preserve debug information throughout the compilation process.

### LLVM Debug Info Passes

The C++ backend initializes several passes specifically for debug information:

- **LLVMDIScopePass**: Adds debug info scopes to `LLVM::LLVMFuncOp` operations. It handles inlined functions by creating `LLVM::DISubprogramAttr` and `LLVM::DICompileUnitAttr` based on the operation's `Location` [lib/Target/LLVMIR/LLVMDIScope.cpp:26-147]().
- **LLVMDILocalVariablePass**: Fuses local variable information into the LLVM IR. It inserts `LLVM::DbgValueOp` (the `llvm.intr.dbg.value` intrinsic) after operations that define values, associating them with `LLVM::DILocalVariableAttr` [lib/Target/LLVMIR/LLVMDILocalVariable.cpp:32-96]().

Sources: [lib/Target/LLVMIR/LLVMDIScope.cpp:26-147](), [lib/Target/LLVMIR/LLVMDILocalVariable.cpp:32-96]()

### MIR Dump and Scheduling DAGs

For advanced hardware-level debugging, Triton supports dumping Machine IR (MIR) and Scheduling DAGs:

- **TRITON_DUMP_MIR**: When this environment variable is set, the compiler dumps MIR content into files, including Scheduling Units (SU) and predecessor/successor info [python/src/llvm.cc:144-153]().
- **Machine Scheduler Control**: The compiler can force LLVM to stop after the machine-scheduler and print DAGs using `ScopedLLVMOptions` for options like `stop-after` and `misched-print-dags` [python/src/llvm.cc:121-128](). The `LLVMOptionSettings` struct manages these options [python/src/llvm.cc:126-159]().
- **TritonDAGScheduler**: Triton can install a custom DAG scheduler, `createTritonDAGScheduler`, which can be configured to use `createBURRListDAGScheduler` if `scheduleForRegisters` is enabled [python/src/llvm.cc:163-170](). This allows for specific scheduling policies, particularly for NVIDIA targets.

Sources: [python/src/llvm.cc:121-170](), [lib/Target/LLVMIR/LLVMDIScope.cpp:26-147](), [lib/Target/LLVMIR/LLVMDILocalVariable.cpp:32-96]()

## Error Handling and Debugging

### PTXASError Exception

When `ptxas` fails, a detailed error report is generated:

```mermaid
graph TB
    A["ptxas Subprocess Fails"] --> B["Read Error Log File"]
    B --> C{"Return Code?"}
    C -->|255| D["Internal Triton PTX<br/>codegen error"]
    C -->|SIGSEGV| E["ptxas raised SIGSEGV"]
    C -->|Other| F["ptxas failed with<br/>error code X"]
    
    D --> G["Format Error Message"]
    E --> G
    F --> G
    
    G --> H["Include ptxas stderr"]
    H --> I["Include Reproducer Command"]
    I --> J["Include Full PTX Source"]
    K["Raise PTXASError"]
    I --> K
```

**Diagram: PTXASError Generation Flow**

The error includes:
- The error classification (internal error, segfault, or other).
- The complete `ptxas` stderr output.
- A reproducer command that can be run standalone.
- The full PTX source that caused the failure.

Sources: [third_party/nvidia/backend/compiler.py:511-537]()

### Debug Output Options

Several environment variables control debug output:

| Environment Variable | Effect | Implementation |
|---------------------|--------|----------------|
| `NVPTX_ENABLE_DUMP` | Dumps generated PTX to stdout | `knobs.nvidia.dump_nvptx` |
| `DISABLE_PTXAS_OPT` | Disables `ptxas` optimizations | `knobs.nvidia.disable_ptxas_opt` |
| `TRITON_DISABLE_LINE_INFO` | Disables line info generation | `knobs.compilation.disable_line_info` |
| `TRITON_LLVM_EXTRACT_DI_LOCAL_VARIABLES` | Keeps variable debug info | `knobs.compilation.dump_ir_extract_di_local_variables` |
| `TRITON_DUMP_PTXAS_LOG` | Dumps `ptxas` verbose output | `knobs.nvidia.dump_ptxas_log` |
| `TRITON_DUMP_MIR` | Dumps LLVM MIR and Sched DAGs | `mlir::triton::tools::getStrEnv("TRITON_DUMP_MIR")` [python/src/llvm.cc:144]() |

Sources: [third_party/nvidia/backend/compiler.py:461-463](), [third_party/nvidia/backend/compiler.py:503-505](), [python/src/llvm.cc:144]()

## Architecture-Specific Considerations

### SM Architecture Suffix

The SM architecture string includes a suffix for certain generations:

```python
def sm_arch_from_capability(capability: int):
    # TODO: Handle non-"a" sms
    suffix = "a" if capability >= 90 else ""
    return f"sm_{capability}{suffix}"
```

Hopper (SM 90) and later architectures use the "a" suffix (e.g., `sm_90a`). This distinguishes different sub-variants of the same SM generation.

Sources: [third_party/nvidia/backend/compiler.py:110-113]()

### Capability-Specific Features

PTX features are determined based on capability:

- Capabilities are passed through to determine PTX version support via `ptx_get_version()`.
- The `get_features()` function translates this to LLVM feature strings (e.g., `+ptx86`).
- LLVM's PTX backend is currently capped at version 9.0 support in the feature string [third_party/nvidia/backend/compiler.py:99]().

Sources: [third_party/nvidia/backend/compiler.py:84-95]()

## Integration with Compilation Pipeline

### Stage Registration

The PTX and cubin stages are registered in the `CUDABackend` compilation pipeline:

```python
def add_stages(self, stages, options, language):
    capability = self._parse_arch(options.arch)
    # ... other stages ...
    stages["ptx"] = lambda src, metadata: self.make_ptx(src, metadata, options, self.target.arch)
    stages["cubin"] = lambda src, metadata: self.make_cubin(src, metadata, options, self.target.arch)
```

These stages are executed sequentially after the LLVM IR stage. The `stages` dictionary allows for intermediate inspection and override via the `ir_override` option.

Sources: [third_party/nvidia/backend/compiler.py:545-557]()

### Cache Hash Contribution

The backend hash includes the `ptxas` version:

```python
@functools.lru_cache()
def hash(self):
    version = get_ptxas_version(self.target.arch)
    return f'{version}-{self.target.arch}'
```

This ensures that changing `ptxas` versions invalidates the cache, preventing binary incompatibilities.

Sources: [third_party/nvidia/backend/compiler.py:558-561]()

---

