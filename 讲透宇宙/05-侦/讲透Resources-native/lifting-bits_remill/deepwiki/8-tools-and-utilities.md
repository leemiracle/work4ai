<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/remill · page 8 Tools and Utilities · fetched 2026-11-16 -->

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/lift/Lift.cpp](bin/lift/Lift.cpp)
- [docs/ADD_AN_INSTRUCTION.md](docs/ADD_AN_INSTRUCTION.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/DESIGN.md](docs/DESIGN.md)
- [docs/INTRINSICS.md](docs/INTRINSICS.md)
- [docs/LIFE_OF_AN_INSTRUCTION.md](docs/LIFE_OF_AN_INSTRUCTION.md)
- [docs/OPERATORS.md](docs/OPERATORS.md)
- [docs/README.md](docs/README.md)
- [docs/XED/xed.txt](docs/XED/xed.txt)
- [docs/images/instruction_life_block.png](docs/images/instruction_life_block.png)
- [tests/AArch64/Lift.cpp](tests/AArch64/Lift.cpp)
- [tests/X86/Lift.cpp](tests/X86/Lift.cpp)

</details>



This document covers the command-line tools and utilities provided by Remill for lifting machine code to LLVM bitcode, testing instruction semantics, and developing new instruction support. For information about the core lifting pipeline, see [Instruction Lifting System](#3). For details on testing semantics, see [Testing Framework](#5).

## Overview of Remill Tools

Remill provides several command-line utilities organized by purpose:

| Tool Category | Tools | Purpose |
|--------------|-------|---------|
| **Lifting** | `remill-lift` | Convert machine code bytes to LLVM bitcode |
| **Test Lifting** | `lift-x86-tests`, `lift-aarch64-tests` | Generate bitcode from test definitions |
| **Test Execution** | `run-x86-tests`, `run-aarch64-tests` | Execute and validate lifted code |

```mermaid
graph TB
    subgraph "Production Tools"
        LIFT["remill-lift<br/>Main lifting utility"]
    end
    
    subgraph "Development Tools"
        LIFT_TEST["lift-*-tests<br/>Test lifter"]
        RUN_TEST["run-*-tests<br/>Test runner"]
    end
    
    subgraph "Helper Utilities"
        GENOPMAP["GenOpMap.py<br/>AArch64 code generator"]
        XED["XED tables<br/>X86 reference"]
    end
    
    BYTES["Raw Bytes"] --> LIFT
    LIFT --> BITCODE["LLVM Bitcode"]
    
    TESTS["Test Definitions"] --> LIFT_TEST
    LIFT_TEST --> TEST_BC["Test Bitcode"]
    TEST_BC --> RUN_TEST
    RUN_TEST --> RESULTS["Pass/Fail Results"]
    
    style LIFT fill:#f9f9f9
    style RUN_TEST fill:#f9f9f9
```

**Sources:** [bin/lift/Lift.cpp](), [tests/X86/Lift.cpp](), [tests/AArch64/Lift.cpp]()

## remill-lift Tool

The `remill-lift` tool is Remill's primary command-line interface for lifting raw machine code bytes to LLVM bitcode. It accepts hex-encoded bytes and produces optimized LLVM IR or bitcode.

**Sources:** [bin/lift/Lift.cpp]()

### Command-Line Arguments

#### Required Arguments

- `--bytes` - Hex-encoded byte string to lift (must be even number of nibbles)
- `--arch` - Target architecture: `x86`, `amd64`, `amd64_avx`, `amd64_avx512`, `aarch64`, `aarch32`

#### Address Configuration

- `--address` - Virtual address where bytes are located (default: 0)
- `--entry_address` - Entry point address (default: same as `--address`)
- `--os` - Operating system: `linux`, `macos`, `windows`, `solaris` (default: current OS)

#### Output Configuration

- `--ir_out` - Path for LLVM IR output (human-readable text format)
- `--bc_out` - Path for LLVM bitcode output (binary format)
- `--ir_pre_out` - Path for pre-optimization IR (for debugging)

#### Advanced Options

- `--signature` - Function signature for wrapper generation: `"return_reg(input_reg1, input_reg2, ...)"`
- `--mute_state_escape` - Prevent state pointer escape to enable more aggressive optimizations
- `--symbolic_regs` - Initialize registers with symbolic values for symbolic execution

**Sources:** [bin/lift/Lift.cpp:55-86]()

### Basic Usage Examples

#### Example 1: Simple Instruction Lifting

```bash
# Lift x86-64 mov instruction
remill-lift \
  --arch amd64 \
  --bytes "4889c3" \
  --address 0x400000 \
  --ir_out mov.ll
```

This lifts the instruction `mov rbx, rax` at address 0x400000.

#### Example 2: Lifting Multiple Instructions

```bash
# Lift a basic block
remill-lift \
  --arch amd64 \
  --bytes "b80100000053488b5c2408cd80" \
  --entry_address 0x804b7a3 \
  --ir_out block.ll \
  --bc_out block.bc
```

This lifts the example block from [LIFE_OF_AN_INSTRUCTION.md](docs/LIFE_OF_AN_INSTRUCTION.md:8-9)():
```asm
mov eax, 1
push ebx
mov ebx, dword [esp+8]
int 0x80
```

**Sources:** [bin/lift/Lift.cpp:295-326](), [docs/LIFE_OF_AN_INSTRUCTION.md:8-41]()

### Lifting Pipeline Architecture

```mermaid
graph TB
    INPUT["Command-Line Input<br/>--bytes, --arch, etc."]
    UNHEX["UnhexlifyInputBytes()<br/>Parse hex string"]
    ARCH_GET["Arch::Get()<br/>Create architecture"]
    LOAD_SEM["LoadArchSemantics()<br/>Load semantics module"]
    MANAGER["SimpleTraceManager<br/>Memory map & trace management"]
    INTRINSICS["IntrinsicTable<br/>Intrinsic function table"]
    TRACELIFT["TraceLifter::Lift()<br/>Decode and lift instructions"]
    CLEANUP["Cleanup<br/>Remove unused semantics"]
    OPTIMIZE["OptimizeModule()<br/>LLVM optimization passes"]
    TRANSFER["MoveFunctionIntoModule()<br/>Create clean module"]
    WRAPPER["Generate Wrapper<br/>(if --signature provided)"]
    OUTPUT["Output IR/BC Files<br/>StoreModuleToFile()"]
    
    INPUT --> UNHEX
    INPUT --> ARCH_GET
    UNHEX --> MANAGER
    ARCH_GET --> LOAD_SEM
    LOAD_SEM --> INTRINSICS
    LOAD_SEM --> MANAGER
    MANAGER --> TRACELIFT
    INTRINSICS --> TRACELIFT
    TRACELIFT --> CLEANUP
    CLEANUP --> OPTIMIZE
    OPTIMIZE --> TRANSFER
    TRANSFER --> WRAPPER
    WRAPPER --> OUTPUT
    
    style TRACELIFT fill:#f9f9f9
    style OPTIMIZE fill:#f9f9f9
```

**Sources:** [bin/lift/Lift.cpp:295-694]()

### SimpleTraceManager Implementation

The `SimpleTraceManager` class manages the lifting process by providing memory access and trace function management:

```mermaid
graph TB
    MANAGER["SimpleTraceManager"]
    MEMORY["memory<br/>map&lt;uint64_t, uint8_t&gt;"]
    TRACES["traces<br/>map&lt;uint64_t, Function*&gt;"]
    
    MANAGER --> MEMORY
    MANAGER --> TRACES
    
    BYTE_READ["TryReadExecutableByte()<br/>Returns byte at address"]
    SET_TRACE["SetLiftedTraceDefinition()<br/>Store lifted function"]
    GET_DECL["GetLiftedTraceDeclaration()<br/>Get function declaration"]
    GET_DEF["GetLiftedTraceDefinition()<br/>Get or create extern"]
    
    MEMORY --> BYTE_READ
    TRACES --> SET_TRACE
    TRACES --> GET_DECL
    TRACES --> GET_DEF
    
    style MANAGER fill:#f9f9f9
```

Key features [bin/lift/Lift.cpp:128-194]():
- **Entry Point Handling**: Returns `nullptr` for entry address to force lifting
- **External Traces**: Creates declarations for non-entry targets (kept as external calls)
- **Memory Access**: Provides byte-level access via `TryReadExecutableByte()`
- **Trace Tracking**: Maps addresses to lifted `llvm::Function*` objects

**Sources:** [bin/lift/Lift.cpp:128-194]()

### Post-Lifting Cleanup

After lifting, the tool performs several cleanup operations to prepare the module [bin/lift/Lift.cpp:371-427]():

#### 1. Remove Unused Semantics Metadata

```mermaid
graph LR
    MODULE["LLVM Module"]
    COMPILER_USED["llvm.compiler.used<br/>global"]
    ISEL_GLOBALS["ISEL_* globals<br/>semantic function pointers"]
    INTRINSICS_FUNC["__remill_intrinsics<br/>reference function"]
    
    MODULE --> COMPILER_USED
    MODULE --> ISEL_GLOBALS
    MODULE --> INTRINSICS_FUNC
    
    COMPILER_USED -.->|"eraseFromParent()"| REMOVED1[" "]
    ISEL_GLOBALS -.->|"eraseFromParent()"| REMOVED2[" "]
    INTRINSICS_FUNC -.->|"eraseFromParent()"| REMOVED3[" "]
    
    style REMOVED1 fill:#fff,stroke:#fff
    style REMOVED2 fill:#fff,stroke:#fff
    style REMOVED3 fill:#fff,stroke:#fff
```

**Sources:** [bin/lift/Lift.cpp:371-392]()

#### 2. Intrinsic Function Cleanup

The tool sanitizes intrinsic functions [bin/lift/Lift.cpp:394-427]():

- **Replace `__remill_sync_hyper_call`**: Creates declaration-only version to prevent inlining issues
- **Remove `ReadNone` attributes**: Prevents optimizer from making invalid assumptions about intrinsics
- Applies to all functions starting with `__remill_`

**Sources:** [bin/lift/Lift.cpp:394-427]()

#### 3. Optimization

```cpp
remill::OptimizationGuide guide = {};
remill::OptimizeModule(arch, module, manager.traces, guide);
```

Optimization focuses on actually lifted code (functions in `manager.traces`) rather than semantic definitions [bin/lift/Lift.cpp:438-439]().

**Sources:** [bin/lift/Lift.cpp:438-439]()

#### 4. Module Transfer

The tool creates a clean destination module and moves lifted functions [bin/lift/Lift.cpp:444-467]():

- Prepares module with architecture-specific data layout
- Moves only lifted functions (excludes semantic definitions)
- Results in smaller, cleaner module suitable for JIT compilation
- Sets internal linkage and inlining attributes if wrapper will be generated

**Sources:** [bin/lift/Lift.cpp:444-467]()

### Wrapper Function Generation

When `--signature` is provided, `remill-lift` generates a callable wrapper function that provides a clean interface to lifted code.

#### Signature Format

Format: `return_reg(input_reg1, input_reg2, ...)`

Examples:
```bash
# Return RAX, inputs from RDI and RSI
--signature "RAX(RDI, RSI)"

# No return value, inputs from RCX and RDX
--signature "void(RCX, RDX)"

# Memory operand: read from [ESP+8]
--signature "EAX([ESP+8], EBX)"

# Explicit size: 32-bit read from [ESP]
--signature "EAX(32:[ESP], 64:[RBX+16])"
```

Memory operand format [bin/lift/Lift.cpp:239-293]():
- `[REG]` - Memory at register address
- `[REG+offset]` - Memory at register + signed offset (hex with +/- prefix)
- `size:[REG+offset]` - Size in bytes (8, 16, 32, 64) followed by address

**Sources:** [bin/lift/Lift.cpp:239-293](), [bin/lift/Lift.cpp:470-507]()

#### Wrapper Generation Process

```mermaid
graph TB
    PARSE["Parse Signature<br/>Extract return/input regs"]
    FUNC_TYPE["Build Function Type<br/>llvm::FunctionType::get()"]
    CREATE_FUNC["Create Wrapper Function<br/>call_&lt;trace_name&gt;"]
    ALLOC_STATE["Allocate State<br/>ir.CreateAlloca(state_type)"]
    INIT_PC["Store Program Counter<br/>FLAGS_entry_address"]
    SYMBOLIC["Initialize Symbolic Values<br/>__remill_symbolic_* calls"]
    STORE_ARGS["Store Function Args<br/>to State registers"]
    HANDLE_MEM["Handle Memory Args<br/>__remill_write_memory_N"]
    CALL_TRACE["Call Lifted Trace<br/>entry_trace(state, pc, memory)"]
    LOAD_RET["Load Return Register<br/>ir.CreateLoad()"]
    RETURN["Return Value<br/>ir.CreateRet()"]
    
    PARSE --> FUNC_TYPE
    FUNC_TYPE --> CREATE_FUNC
    CREATE_FUNC --> ALLOC_STATE
    ALLOC_STATE --> INIT_PC
    INIT_PC --> SYMBOLIC
    SYMBOLIC --> STORE_ARGS
    STORE_ARGS --> HANDLE_MEM
    HANDLE_MEM --> CALL_TRACE
    CALL_TRACE --> LOAD_RET
    LOAD_RET --> RETURN
    
    style CALL_TRACE fill:#f9f9f9
```

**Sources:** [bin/lift/Lift.cpp:470-676]()

#### Symbolic Register Initialization

When `--symbolic_regs` is enabled, the wrapper calls symbolic functions for each register [bin/lift/Lift.cpp:579-602]():

```cpp
// Example generated calls:
__remill_symbolic_RAX()  // Returns symbolic i64 for RAX
__remill_symbolic_RBX()  // Returns symbolic i64 for RBX
__remill_symbolic_STACK()  // Returns symbolic address for stack pointer
__remill_symbolic_GSBASE()  // Returns symbolic segment base
```

These functions are declared with attributes [bin/lift/Lift.cpp:567-571]():
- `doesNotAccessMemory()` - Pure function
- `doesNotThrow()` - No exceptions
- `willReturn()` - Always returns

This enables symbolic execution engines to hook these functions and return symbolic values.

**Sources:** [bin/lift/Lift.cpp:562-602]()

#### State Escape Optimization

The `--mute_state_escape` flag enables aggressive optimization by preventing the `State*` pointer from escaping [bin/lift/Lift.cpp:655-664]():

```cpp
// Replace state pointer with undef in control-flow intrinsics
MuteStateEscape(&dest_module, "__remill_error");
MuteStateEscape(&dest_module, "__remill_function_call");
MuteStateEscape(&dest_module, "__remill_function_return");
MuteStateEscape(&dest_module, "__remill_jump");
MuteStateEscape(&dest_module, "__remill_missing_block");
```

This allows LLVM's scalar replacement (SROA) and mem2reg passes to eliminate the `State` structure entirely, converting it to SSA registers.

**Note**: This breaks intrinsic implementations, so use only when not implementing helpers.

**Sources:** [bin/lift/Lift.cpp:196-212](), [bin/lift/Lift.cpp:655-664]()

### Address Validation

The tool validates addresses against architecture constraints [bin/lift/Lift.cpp:328-346]():

```cpp
const uint64_t addr_mask = ~0ULL >> (64UL - arch->address_size);

if (FLAGS_address != (FLAGS_address & addr_mask)) {
  std::cerr << "Address does not fit into " << arch->address_size << " bits\n";
  return EXIT_FAILURE;
}
```

Checks performed:
1. `--address` fits in architecture address size (32 or 64 bits)
2. `--entry_address` fits in address space
3. Byte addresses don't overflow when adding offsets

**Sources:** [bin/lift/Lift.cpp:328-346]()

### Tool Output Formats

#### LLVM IR (Text Format)

Generated by `--ir_out`, produces human-readable LLVM assembly:

```llvm
; Function signature: Memory* @sub_400000(State*, i64, Memory*)
define %struct.Memory* @sub_400000(%struct.State* dereferenceable(2688) %state, 
                                    i64 %pc, 
                                    %struct.Memory* %memory) {
  ; Register access via getelementptr
  %1 = getelementptr inbounds %struct.State, %struct.State* %state, i64 0, i32 6, i32 1, i32 0, i32 0
  
  ; Store immediate value
  store i64 42, i64* %1, align 8
  
  ; Return memory pointer
  ret %struct.Memory* %memory
}
```

#### LLVM Bitcode (Binary Format)

Generated by `--bc_out`, compact binary representation suitable for:
- Linking with other LLVM modules
- JIT compilation with LLVM's ORC or MCJIT
- Further optimization passes
- Distribution without source code

#### Pre-Optimization IR

Generated by `--ir_pre_out`, shows IR immediately after lifting [bin/lift/Lift.cpp:430-434]():
- Includes all semantic function calls before inlining
- Shows memory intrinsics explicitly
- Useful for debugging lifting issues
- Demonstrates one-to-one correspondence with instructions

**Sources:** [bin/lift/Lift.cpp:430-434](), [bin/lift/Lift.cpp:680-691]()

## Test Utilities

Remill provides specialized test utilities for validating instruction semantics through dual execution (native vs lifted).

### Test Lifter Architecture

Test lifters are architecture-specific tools that convert test assembly into bitcode:

```mermaid
graph TB
    TEST_S["Tests.S<br/>Assembly test definitions"]
    TEST_TABLE["__test_table<br/>Linker section"]
    TEST_BEGIN["TEST_BEGIN macros<br/>Register tests"]
    
    LIFT_TOOL["lift-*-tests<br/>Test lifter executable"]
    MANAGER["TestTraceManager"]
    MEMORY_MAP["memory map<br/>Test instruction bytes"]
    TRACES_MAP["traces map<br/>Lifted functions"]
    
    ARCH["Arch::Get()"]
    SEMANTICS["LoadArchSemantics()"]
    TRACELIFT["TraceLifter"]
    
    OUTPUT_BC["tests_*.bc<br/>Lifted test bitcode"]
    
    TEST_S --> TEST_TABLE
    TEST_BEGIN --> TEST_TABLE
    TEST_TABLE --> LIFT_TOOL
    
    LIFT_TOOL --> MANAGER
    MANAGER --> MEMORY_MAP
    MANAGER --> TRACES_MAP
    
    LIFT_TOOL --> ARCH
    ARCH --> SEMANTICS
    SEMANTICS --> TRACELIFT
    MANAGER --> TRACELIFT
    
    TRACELIFT --> OUTPUT_BC
    
    style TRACELIFT fill:#f9f9f9
```

**Sources:** [tests/X86/Lift.cpp:102-157](), [tests/AArch64/Lift.cpp:101-156]()

### TestTraceManager Implementation

The `TestTraceManager` provides test-specific memory and trace management [tests/X86/Lift.cpp:63-99]():

```cpp
class TestTraceManager : public remill::TraceManager {
  std::unordered_map<uint64_t, uint8_t> memory;
  std::unordered_map<uint64_t, llvm::Function *> traces;
  
  void SetLiftedTraceDefinition(uint64_t addr, llvm::Function *lifted_func) override;
  llvm::Function *GetLiftedTraceDeclaration(uint64_t addr) override;
  llvm::Function *GetLiftedTraceDefinition(uint64_t addr) override;
  bool TryReadExecutableByte(uint64_t addr, uint8_t *byte) override;
};
```

Key differences from `SimpleTraceManager`:
- Returns same function for both declaration and definition (no external calls)
- Populates memory map from test instruction bytes
- Stores all lifted traces in the same module

**Sources:** [tests/X86/Lift.cpp:63-99](), [tests/AArch64/Lift.cpp:62-98]()

### Test Lifting Process

The test lifter iterates through all tests in the `__test_table` section [tests/X86/Lift.cpp:108-147]():

```cpp
// Iterate through test table
for (auto i = 0U;; ++i) {
  const auto &test = test::__x86_test_table_begin[i];
  if (&test >= &(test::__x86_test_table_end[0])) break;
  
  // Populate memory map with test bytes
  for (auto addr = test->test_begin; addr < test->test_end; ++addr) {
    manager.memory[addr] = *reinterpret_cast<uint8_t *>(addr);
  }
  
  // Lift the test
  if (!trace_lifter.Lift(test->test_begin)) {
    LOG(ERROR) << "Unable to lift test " << test->test_name;
    continue;
  }
  
  // Rename to <test_name>_lifted
  auto lifted_trace = manager.GetLiftedTraceDefinition(test->test_begin);
  lifted_trace->setName(SYMBOL_PREFIX + test->test_name + "_lifted");
}
```

The output bitcode contains all lifted tests as separate functions with standardized names.

**Sources:** [tests/X86/Lift.cpp:108-147](), [tests/AArch64/Lift.cpp:108-146]()

### Test Runner Utilities

For detailed information on test execution and validation, see [Test Execution and State Comparison](#5.3).

The test runner tools (`run-x86-tests`, `run-aarch64-tests`) execute both native and lifted versions of each test and compare results. See [Testing Framework](#5) for complete details.

## Development Workflow Tools

### Building and Running Tests

Build system targets for test development:

```bash
# Build all test dependencies
make test_dependencies

# Run all tests
make test

# Run specific architecture tests
./tests/X86/run-x86-tests
./tests/AArch64/run-aarch64-tests
```

### Rapid Iteration Workflow

When developing new instruction semantics, use this workflow for faster iteration [docs/ADD_AN_INSTRUCTION.md:206-218]():

```bash
#!/bin/bash
# Touch runtime files to force recompilation
touch lib/Arch/AArch64/Runtime/BasicBlock.cpp
touch lib/Arch/AArch64/Runtime/Instructions.cpp

# Remove old test executables
rm -f tests/AArch64/lift-*
rm -f tests/AArch64/run-*

# Rebuild and run tests
make
make test_dependencies
make test
```

This avoids full rebuilds while ensuring test executables are regenerated.

**Sources:** [docs/ADD_AN_INSTRUCTION.md:206-218]()

### Debugging Test Failures with GDB

Set up GDB with state structure aliases [docs/ADD_AN_INSTRUCTION.md:246-266]():

```bash
# Manual GDB setup
gdb ./tests/X86/run-x86-tests
(gdb) set $native = (State *)&gNativeState
(gdb) set $lifted = (State *)&gLiftedState
(gdb) run

# Or automated breakpoint on mismatch
bp_line=$(grep -n "Lifted and native states did not match." tests/X86/Run.cpp | cut -f1 -d:)
gdb ./tests/X86/run-x86-tests \
  -ex "b tests/X86/Run.cpp:$bp_line" \
  -ex "set \$native = (State *)&gNativeState" \
  -ex "set \$lifted = (State *)&gLiftedState" \
  -ex run
```

Then compare register states:

```gdb
(gdb) p/x $native->gpr.rax
$1 = 0x42
(gdb) p/x $lifted->gpr.rax
$2 = 0x0

(gdb) p/x $native->simd.v[3]
# Compare SIMD register contents
```

For complex state structures, copy/paste to [DiffChecker](https://www.diffchecker.com) for visual comparison [docs/ADD_AN_INSTRUCTION.md:296]().

**Sources:** [docs/ADD_AN_INSTRUCTION.md:222-296]()

### Architecture-Specific Development Tools

#### AArch64 Code Generator

`lib/Arch/AArch64/Etc/GenOpMap.py` - Generates instruction extraction and decoding code from ARM XML specifications [docs/ADD_AN_INSTRUCTION.md:184-192]().

Generates:
- `lib/Arch/AArch64/Extract.cpp` - Bit pattern extraction and ISEL selection
- `lib/Arch/AArch64/Decode.cpp` - Operand decoding function skeletons

Developers fill in skeleton functions in `Arch.cpp` to complete instruction support.

**Sources:** [docs/ADD_AN_INSTRUCTION.md:180-192]()

#### X86 Instruction Reference

`docs/XED/xed.txt` - Intel XED instruction tables [docs/ADD_AN_INSTRUCTION.md:14]().

Provides reference information for X86 instruction development:
- Instruction mnemonic and category (determines which file to edit)
- ISEL names (e.g., `AND_GPRv_MEMv`)
- Operand types and access patterns (R, W, RW, IMPLICIT, SUPPRESSED)
- SCALABLE attribute indicating multiple operand sizes

Example XED entry [docs/ADD_AN_INSTRUCTION.md:18-30]():
```text
1191 AND AND_GPRv_MEMv LOGICAL BASE I86 ATTRIBUTES: SCALABLE 
 3
  0 REG0 EXPLICIT RW NT_LOOKUP_FN INVALID GPRV_R
  1 MEM0 EXPLICIT R IMM_CONST INT
  2 REG1 SUPPRESSED W NT_LOOKUP_FN INVALID RFLAGS
```

**Sources:** [docs/ADD_AN_INSTRUCTION.md:12-45]()

## Advanced Usage Patterns

### Pattern 1: Examining Optimization Effects

Compare pre- and post-optimization IR:

```bash
remill-lift \
  --arch amd64 \
  --bytes "b801000000" \
  --ir_pre_out pre.ll \
  --ir_out post.ll
```

`pre.ll` shows full semantic function calls; `post.ll` shows optimized result.

### Pattern 2: Creating JIT-Compilable Functions

Generate a callable function with explicit signature:

```bash
remill-lift \
  --arch amd64 \
  --bytes "4801f8c3" \
  --signature "RAX(RAX,RDI)" \
  --bc_out add_func.bc
```

Link and JIT compile `add_func.bc` with LLVM's ORC or MCJIT:
```cpp
llvm::Function *func = module->getFunction("call_sub_<address>");
// JIT compile func
```

### Pattern 3: Symbolic Execution Preparation

Generate code with symbolic register initialization:

```bash
remill-lift \
  --arch amd64 \
  --bytes "4801f8" \
  --signature "RAX(RAX,RDI)" \
  --symbolic_regs \
  --ir_out symbolic.ll
```

Implement symbolic functions in your execution engine:
```cpp
extern "C" uint64_t __remill_symbolic_RAX() {
  return my_symbolic_engine.create_symbolic_value("RAX", 64);
}
```

### Pattern 4: Aggressive Optimization

Enable maximum optimization by preventing state escape:

```bash
remill-lift \
  --arch amd64 \
  --bytes "4889c348ffc3" \
  --signature "RBX()" \
  --mute_state_escape \
  --ir_out optimized.ll
```

Warning: This breaks control-flow intrinsics, so use only when you don't need them.

**Sources:** [bin/lift/Lift.cpp](), [docs/LIFE_OF_AN_INSTRUCTION.md]()

## Tool Extensibility

### Custom TraceManager

Implement custom trace discovery and memory access by extending `TraceManager`:

```cpp
class CustomTraceManager : public remill::TraceManager {
  std::unique_ptr<MyBinaryLoader> loader;
  
  bool TryReadExecutableByte(uint64_t addr, uint8_t *byte) override {
    // Read from your binary format
    return loader->ReadByte(addr, byte);
  }
  
  llvm::Function *GetLiftedTraceDefinition(uint64_t addr) override {
    // Custom trace discovery logic
    if (is_library_function(addr)) {
      return CreateLibraryStub(addr);
    }
    return nullptr; // Lift normally
  }
};
```

The `SimpleTraceManager` [bin/lift/Lift.cpp:128-194]() demonstrates the minimal implementation.

**Sources:** [bin/lift/Lift.cpp:128-194]()

### Custom Optimization Configuration

Control optimization passes via `OptimizationGuide`:

```cpp
remill::OptimizationGuide guide = {};
guide.slp_vectorize = true;      // Enable SLP vectorization
guide.loop_vectorize = true;     // Enable loop vectorization

remill::OptimizeModule(arch, module, traces, guide);
```

Apply custom passes before or after Remill's optimization.

**Sources:** [bin/lift/Lift.cpp:438-439](), [bin/lift/Lift.cpp:667-675]()

### Custom Intrinsic Implementations

Replace Remill intrinsics with custom implementations:

```cpp
// After lifting, before optimization
auto read_mem = module->getFunction("__remill_read_memory_64");
for (auto user : read_mem->users()) {
  if (auto call = dyn_cast<CallInst>(user)) {
    // Replace with custom implementation
    auto addr = call->getArgOperand(1);
    auto replacement = CreateCustomMemoryRead(addr);
    call->replaceAllUsesWith(replacement);
    call->eraseFromParent();
  }
}
```

This specializes memory model for your use case (e.g., concrete memory, symbolic memory, taint tracking).

**Sources:** [bin/lift/Lift.cpp:394-427]()

## Summary

Remill provides comprehensive tooling for binary lifting and instruction semantic development:

| Capability | Tool | Key Features |
|------------|------|--------------|
| **Production Lifting** | `remill-lift` | Hex bytes → LLVM IR/BC, wrapper generation, optimization |
| **Test Development** | `lift-*-tests` | Assembly tests → bitcode for validation |
| **Test Validation** | `run-*-tests` | Native vs lifted execution comparison |
| **Debug Support** | GDB integration | State comparison, register inspection |
| **Code Generation** | `GenOpMap.py` | Auto-generate AArch64 decoder skeletons |

The tool ecosystem supports:
- Multiple architectures: X86, AMD64 (with AVX variants), AArch64, AArch32
- Multiple output formats: LLVM IR, LLVM bitcode, pre-optimization IR
- Wrapper function generation for testing and JIT compilation
- Symbolic execution preparation
- Custom trace management and intrinsic implementations

For more information:
- Core lifting process: [Instruction Lifting System](#3)
- Instruction semantics: [Instruction Semantics](#4)
- Testing framework: [Testing Framework](#5)
- Development workflow: [Development Workflow](#8.2)

**Sources:** [bin/lift/Lift.cpp](), [tests/X86/Lift.cpp](), [tests/AArch64/Lift.cpp](), [docs/LIFE_OF_AN_INSTRUCTION.md](), [docs/ADD_AN_INSTRUCTION.md](), [docs/CONTRIBUTING.md]()

---

