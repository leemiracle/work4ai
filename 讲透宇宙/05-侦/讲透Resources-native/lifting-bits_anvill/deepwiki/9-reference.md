<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/anvill · page 9 Reference · fetched 2026-11-16 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/Decompile/Main.cpp](bin/Decompile/Main.cpp)
- [docs/SpecificationFormat.md](docs/SpecificationFormat.md)
- [include/anvill/Declarations.h](include/anvill/Declarations.h)
- [include/anvill/Specification.h](include/anvill/Specification.h)
- [lib/Specification.cpp](lib/Specification.cpp)
- [lib/Specification.h](lib/Specification.h)
- [python/anvill/__main__.py](python/anvill/__main__.py)
- [python/anvill/binja/bnfunction.py](python/anvill/binja/bnfunction.py)
- [python/anvill/binja/bnvariable.py](python/anvill/binja/bnvariable.py)
- [python/anvill/ida/idavariable.py](python/anvill/ida/idavariable.py)
- [python/anvill/program.py](python/anvill/program.py)
- [python/anvill/var.py](python/anvill/var.py)
- [setup.py](setup.py)

</details>



This section provides quick reference documentation for Anvill's command-line interfaces, programming APIs, and configuration options. It is organized as a lookup resource for developers and users working with Anvill.

For detailed explanations of underlying concepts and workflows, see:
- Specification format details: [Specification Format](#4.2)
- Type system implementation: [Type System](#5.1)
- Python integration examples: [Python Frontend](#5)
- C++ implementation details: [C++ Backend](#6)

---

## 9.1 Command-Line Tools

### anvill-decompile-spec

The primary decompilation tool that consumes JSON/Protobuf specifications and produces LLVM IR.

#### Synopsis

```bash
anvill-decompile-spec --spec <path> [options]
```

#### Required Flags

| Flag | Type | Description |
|------|------|-------------|
| `--spec` | string | Path to JSON or Protobuf specification file. Use `/dev/stdin` or `-` for standard input. |

#### Output Flags

| Flag | Type | Description |
|------|------|-------------|
| `--ir_out` | string | Path to save LLVM IR in text format (`.ll` file). |
| `--bc_out` | string | Path to save LLVM bitcode in binary format (`.bc` file). |
| `--stats_out` | string | Path to emit decompilation statistics in JSON format. Enables LLVM statistics tracking. |

#### Lifting Control Flags

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--add_breakpoints` | bool | false | Generate `breakpoint_XXXXXXXX` functions in the lifted bitcode for debugging. |
| `--add_names` | bool | false | Apply symbol names from the specification to lifted entities (functions and variables). |
| `--lift_list` | string | "" | Comma-separated list of function addresses (hex format) to lift. If empty, lifts all functions in specification. Example: `--lift_list=1040,1050,1060` |
| `--default_callable_spec` | string | "" | Path to a default callable specification for functions without type information. |

#### Example Usage

```bash
# Basic decompilation
anvill-decompile-spec --spec program.json --ir_out program.ll

# Selective lifting with symbols
anvill-decompile-spec \
  --spec program.json \
  --bc_out program.bc \
  --add_names \
  --lift_list=401000,401040,401080

# With statistics and default types
anvill-decompile-spec \
  --spec program.json \
  --ir_out output.ll \
  --stats_out stats.json \
  --default_callable_spec default_func.json
```

```mermaid
graph LR
    INPUT["Specification JSON/PB<br/>--spec"]
    DECOMPILER["anvill-decompile-spec"]
    IR_OUT["LLVM IR (.ll)<br/>--ir_out"]
    BC_OUT["LLVM Bitcode (.bc)<br/>--bc_out"]
    STATS["Statistics JSON<br/>--stats_out"]
    
    INPUT --> DECOMPILER
    DECOMPILER --> IR_OUT
    DECOMPILER --> BC_OUT
    DECOMPILER --> STATS
    
    LIFT_LIST["--lift_list<br/>Selective Lifting"] -.->|Controls| DECOMPILER
    DEFAULT_SPEC["--default_callable_spec<br/>Fallback Types"] -.->|Provides| DECOMPILER
    ADD_NAMES["--add_names<br/>Symbol Application"] -.->|Modifies| DECOMPILER
```

**Sources:** [bin/Decompile/Main.cpp:33-52](), [bin/Decompile/Main.cpp:79-276]()

---

### Python Command-Line Interface

The Python module provides a command-line interface for generating specifications from binary files using Binary Ninja.

#### Synopsis

```bash
python -m anvill --bin_in <binary> --spec_out <spec.json> [options]
```

#### Required Flags

| Flag | Type | Description |
|------|------|-------------|
| `--bin_in` | string | Path to input binary executable (ELF, PE, Mach-O). |
| `--spec_out` | string | Path to output JSON specification file. |

#### Optional Flags

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--log_file` | string | None | Path to log file. If not specified, logs to stderr. |
| `--verbose` | bool | false | Enable debug-level logging output. |
| `--base_address` | string | None | Load address for the binary (hex format, e.g., `0x10000`). Overrides default image base. |
| `--entrypoint` | string | None | Function name or address (hex) to use as entrypoint. Only functions reachable from this entrypoint will be included. |
| `--ignore_no_refs` | bool | false | Exclude global variables that have no code or data references. |

#### Example Usage

```bash
# Basic specification generation
python -m anvill --bin_in ./program --spec_out program.json

# With custom load address and verbose logging
python -m anvill \
  --bin_in firmware.bin \
  --spec_out firmware.json \
  --base_address 0x8000000 \
  --verbose

# Extract only main() and callees
python -m anvill \
  --bin_in ./app \
  --spec_out app.json \
  --entrypoint main \
  --ignore_no_refs
```

```mermaid
graph TB
    BINARY["Input Binary<br/>--bin_in"]
    PYTHON_CLI["python -m anvill"]
    BINJA["Binary Ninja Analysis"]
    SPEC_OUT["Specification JSON<br/>--spec_out"]
    
    BINARY --> PYTHON_CLI
    PYTHON_CLI --> BINJA
    BINJA --> SPEC_OUT
    
    BASE["--base_address"] -.->|Configures| BINJA
    ENTRY["--entrypoint"] -.->|Filters| BINJA
    VERBOSE["--verbose"] -.->|Controls| PYTHON_CLI
    IGNORE["--ignore_no_refs"] -.->|Filters| BINJA
```

**Sources:** [python/anvill/__main__.py:27-178]()

---

## 9.2 Python API Reference

The Python API provides classes for programmatically generating and manipulating Anvill specifications.

### Core Classes

```mermaid
classDiagram
    class Specification {
        +Arch _arch
        +OS _os
        +Memory _memory
        +get_function(ea) Function
        +get_variable(ea) Variable
        +add_function_definition(ea, add_refs_as_defs) bool
        +add_variable_definition(ea, add_refs_as_defs, ignore_no_refs) bool
        +add_symbol(ea, name)
        +proto() Dict
    }
    
    class Function {
        +int _address
        +List~Location~ _params
        +List~Location~ _returns
        +FunctionType _type
        +address() int
        +parameters() List~Location~
        +return_values() List~Location~
        +is_variadic() bool
        +is_noreturn() bool
        +proto() Dict
    }
    
    class Variable {
        +int _address
        +Type _type
        +address() int
        +type() Type
        +proto() Dict
    }
    
    class Location {
        +Type _type
        +set_register(name)
        +set_memory(reg, offset)
        +register() Optional~str~
        +extract_type() Type
    }
    
    class Type {
        <<abstract>>
        +size(arch) int
        +proto(arch) str
    }
    
    class Arch {
        <<abstract>>
        +name() str
        +pointer_size() int
        +stack_pointer_name() str
        +register_name(bn_name) str
    }
    
    Specification "1" --> "*" Function
    Specification "1" --> "*" Variable
    Function "*" --> "*" Location
    Variable "*" --> "1" Type
    Location "*" --> "1" Type
    Function --> "1" Arch
    Variable --> "1" Arch
```

**Sources:** [python/anvill/program.py:31-286](), [python/anvill/var.py:15-42]()

---

### Specification Class

The central class representing a program specification.

```python
class Specification(ABC):
    def __init__(self, arch: Arch, os: OS)
```

#### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `arch` | `Arch` | Target architecture (AMD64Arch, X86Arch, AArch64Arch, etc.) |
| `os` | `OS` | Operating system (Linux, Windows, macOS, Solaris) |

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `memory` | `Memory` | Memory map containing byte values and permissions |

#### Entity Access Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `get_function(ea: int)` | `Optional[Function]` | Retrieve function at address `ea`. Returns `None` if not found. |
| `get_variable(ea: int)` | `Optional[Variable]` | Retrieve variable at address `ea`. Returns `None` if not found. |
| `get_symbols(ea: int)` | `Iterator[str]` | Iterate over symbol names at address `ea`. |

#### Entity Addition Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `add_function_definition(ea: int, add_refs_as_defs: bool = False)` | `bool` | Add function at `ea` as a definition. If `add_refs_as_defs` is true, recursively add referenced entities as definitions. |
| `add_function_declaration(ea: int, add_refs_as_defs: bool = False)` | `bool` | Add function at `ea` as a declaration (external). |
| `add_variable_definition(ea: int, add_refs_as_defs: bool = False, ignore_no_refs: bool = False)` | `bool` | Add variable at `ea` as a definition. |
| `add_variable_declaration(ea: int, add_refs_as_defs: bool = False, ignore_no_refs: bool = False)` | `bool` | Add variable at `ea` as a declaration. |
| `add_symbol(ea: int, name: str)` | `None` | Associate symbol name with address `ea`. |

#### Control Flow Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `set_control_flow_targets(source_ea: int, destination_list: List[int], complete: bool)` | `bool` | Set indirect jump targets for instruction at `source_ea`. `complete` indicates if list is exhaustive. |
| `add_control_flow_redirection(source_ea: int, destination_ea: int)` | `None` | Redirect control flow from `source_ea` to `destination_ea`. |

#### Serialization Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `proto()` | `Dict[str, Any]` | Serialize specification to JSON-compatible dictionary. |

#### Abstract Methods (Must Implement)

| Method | Return Type | Description |
|--------|-------------|-------------|
| `get_context_assignments_for_addr(ea: int)` | `Dict[str, int]` | Get context register assignments at address `ea` (e.g., `{"TMReg": 1}` for Thumb mode). |
| `get_symbols_impl(ea: int)` | `Iterator[str]` | Implementation for retrieving symbols at `ea`. |
| `get_function_impl(ea: int)` | `Optional[Function]` | Implementation for retrieving function at `ea`. |
| `get_variable_impl(ea: int)` | `Optional[Variable]` | Implementation for retrieving variable at `ea`. |

**Sources:** [python/anvill/program.py:31-286]()

---

### Function Class

Represents a function with parameters, return values, and type information.

```python
class Function(ABC):
    def __init__(self, arch: Arch, address: int, parameters: List[Location],
                 returns: List[Location], func_type: Type, 
                 context_assignments: Dict[str, int] = None,
                 is_entrypoint: bool = False)
```

#### Properties and Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `address()` | `int` | Function entry address. |
| `parameters()` | `List[Location]` | List of parameter locations. |
| `return_values()` | `List[Location]` | List of return value locations. |
| `type()` | `Type` | Function type (usually `FunctionType`). |
| `calling_convention()` | `CC` | Calling convention ID (0=default, 64=stdcall, 78=SysV, etc.). |
| `is_variadic()` | `bool` | Whether function accepts variable arguments. |
| `is_noreturn()` | `bool` | Whether function never returns (like `abort()`). |
| `is_entrypoint()` | `bool` | Whether this is a program entrypoint. |
| `proto()` | `Dict[str, Any]` | Serialize to JSON-compatible dictionary. |
| `visit(program, is_definition, add_refs_as_defs)` | `None` | Visitor pattern for traversing references. |

**Sources:** Referenced in [python/anvill/program.py](), implemented in platform-specific modules like [python/anvill/binja/bnfunction.py:73-527]()

---

### Variable Class

Represents a global variable with type information.

```python
class Variable:
    def __init__(self, arch: Arch, address: int, type_: Type)
```

#### Properties and Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `address()` | `int` | Variable address in memory. |
| `type()` | `Type` | Variable type. |
| `proto()` | `Dict[str, Any]` | Serialize to JSON-compatible dictionary. |
| `visit(program, is_definition, add_refs_as_defs, ignore_no_refs)` | `None` | Visitor pattern for traversing references. |

**Sources:** [python/anvill/var.py:15-42]()

---

### Location Class

Represents a parameter or return value location (register or memory).

#### Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `set_register(name: str)` | `None` | Set location to register with given name. |
| `set_memory(register: str, offset: int)` | `None` | Set location to memory at `[register + offset]`. |
| `register()` | `Optional[str]` | Get register name if location is in register. |
| `memory_offset()` | `Optional[Tuple[str, int]]` | Get `(register, offset)` if location is in memory. |
| `set_type(type_: Type)` | `None` | Set the type of this location. |
| `extract_type()` | `Type` | Get the type of this location. |

---

### Type Hierarchy

```mermaid
graph TB
    Type["Type (Abstract)"]
    IntegerType["IntegerType"]
    BoolType["BoolType"]
    FloatType["FloatType"]
    VoidType["VoidType"]
    PointerType["PointerType"]
    ArrayType["ArrayType"]
    StructureType["StructureType"]
    FunctionType["FunctionType"]
    VectorType["VectorType"]
    
    Type --> IntegerType
    Type --> BoolType
    Type --> FloatType
    Type --> VoidType
    Type --> PointerType
    Type --> ArrayType
    Type --> StructureType
    Type --> FunctionType
    Type --> VectorType
    
    PointerType -.->|points to| Type
    ArrayType -.->|element type| Type
    StructureType -.->|field types| Type
    FunctionType -.->|param/return types| Type
    VectorType -.->|element type| Type
```

#### Key Type Methods

| Method | Description |
|--------|-------------|
| `size(arch: Arch)` | Size in bytes on target architecture. |
| `proto(arch: Arch)` | Serialize to type encoding string (e.g., `"i"` for int32, `"*b"` for char*). |

**Common Type Encodings:**
- `b` - `int8_t` / `char`
- `h` - `int16_t` / `short`
- `i` - `int32_t` / `int`
- `l` - `int64_t` / `long long`
- `B`, `H`, `I`, `L` - Unsigned variants
- `f` - `float`
- `d` - `double`
- `v` - `void`
- `*T` - Pointer to type T
- `[N:T]` - Array of N elements of type T

**Sources:** Referenced throughout, see [Type Encoding Scheme](#7.1) for full details.

---

### Arch Hierarchy

```mermaid
graph TB
    Arch["Arch (Abstract)"]
    AMD64["AMD64Arch"]
    X86["X86Arch"]
    AArch64["AArch64Arch"]
    AArch32["AArch32Arch"]
    SPARC32["SPARC32Arch"]
    SPARC64["SPARC64Arch"]
    
    Arch --> AMD64
    Arch --> X86
    Arch --> AArch64
    Arch --> AArch32
    Arch --> SPARC32
    Arch --> SPARC64
```

#### Key Arch Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `name()` | `str` | Architecture name (e.g., `"amd64"`, `"aarch64"`). |
| `pointer_size()` | `int` | Size of pointers in bytes. |
| `stack_pointer_name()` | `str` | Name of stack pointer register (e.g., `"RSP"`, `"SP"`). |
| `register_name(binja_name: str)` | `Optional[str]` | Convert Binary Ninja register name to Remill register name. |
| `return_address_proto()` | `Dict` | Protocol for where return address is stored. |

**Sources:** For architecture details, see [Architecture Abstractions](#5.2).

---

## 9.3 Configuration Options

### LifterOptions

Configuration structure for controlling the LLVM IR lifting process.

```cpp
struct LifterOptions {
  const remill::Arch *arch;
  llvm::Module &module;
  const TypeProvider &type_provider;
  const ControlFlowProvider &control_flow_provider;
  const MemoryProvider &memory_provider;
  
  // Metadata annotation names
  std::string pc_metadata_name;
  
  // Stack frame recovery options
  StackFrameRecoveryOptions stack_frame_recovery_options;
  
  // State structure initialization
  StateStructureInitializationProcedure state_struct_init_procedure;
};
```

#### Configuration Fields

| Field | Type | Description |
|-------|------|-------------|
| `arch` | `const remill::Arch*` | Target architecture for lifting. |
| `module` | `llvm::Module&` | LLVM module to populate with lifted code. |
| `type_provider` | `const TypeProvider&` | Source of type information for functions and variables. |
| `control_flow_provider` | `const ControlFlowProvider&` | Source of control flow override information. |
| `memory_provider` | `const MemoryProvider&` | Source of memory byte values. |
| `pc_metadata_name` | `std::string` | Name for PC metadata annotations (e.g., `"pc"`). Empty string disables. |
| `stack_frame_recovery_options` | `StackFrameRecoveryOptions` | Configuration for stack frame analysis. |
| `state_struct_init_procedure` | `StateStructureInitializationProcedure` | How to initialize register state structure. |

#### Example Usage in C++

```cpp
llvm::LLVMContext context;
llvm::Module module("lifted_code", context);

anvill::Specification spec = /* ... */;
anvill::SpecificationTypeProvider type_provider(spec);
anvill::SpecificationMemoryProvider memory_provider(spec);
anvill::SpecificationControlFlowProvider cf_provider(spec);

anvill::LifterOptions options(spec.Arch().get(), module, 
                               type_provider, cf_provider, memory_provider);

// Configure metadata
options.pc_metadata_name = "pc";
options.stack_frame_recovery_options.stack_offset_metadata_name = "stack_offset";

anvill::EntityLifter lifter(options);
```

**Sources:** [bin/Decompile/Main.cpp:158-175]()

---

### StackFrameRecoveryOptions

Configuration for stack frame analysis and recovery.

```cpp
struct StackFrameRecoveryOptions {
  std::string stack_offset_metadata_name;
  bool recover_stack_frame;
};
```

#### Configuration Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `stack_offset_metadata_name` | `std::string` | `""` | Name for stack offset metadata annotations. Empty string disables. |
| `recover_stack_frame` | `bool` | `true` | Whether to run stack frame recovery passes. |

#### Purpose

Stack frame recovery transforms low-level memory accesses through the stack pointer into high-level `alloca` operations and structured stack variables. The `stack_offset_metadata_name` enables tracking offsets relative to entry stack pointer.

**Example Metadata Output:**

```llvm
%1 = load i32, i32* %rsp_offset_4, !stack_offset !{i32 4}
```

**Sources:** [bin/Decompile/Main.cpp:172-173]()

---

### StateStructureInitializationProcedure

Enumeration controlling how the Remill register state structure is initialized at function entry.

```cpp
enum class StateStructureInitializationProcedure {
  kNone,           // No initialization
  kZeroes,         // Initialize all fields to zero
  kUndef           // Initialize all fields to undef
};
```

#### Values

| Value | Description |
|-------|-------------|
| `kNone` | Do not initialize state structure. Lifted code assumes register values are already set. |
| `kZeroes` | Initialize all state structure fields to zero before lifting. Useful for testing. |
| `kUndef` | Initialize all state structure fields to `undef`. Standard option for optimization. |

**Sources:** Referenced in configuration patterns throughout the codebase.

---

### Provider Interface Summary

The Provider system abstracts data sources for the lifting process.

```mermaid
graph TB
    TypeProvider["TypeProvider Interface"]
    MemoryProvider["MemoryProvider Interface"]
    ControlFlowProvider["ControlFlowProvider Interface"]
    
    SpecTypeProvider["SpecificationTypeProvider"]
    DefaultCallable["DefaultCallableTypeProvider"]
    ProxyTypeProvider["ProxyTypeProvider"]
    NullTypeProvider["NullTypeProvider"]
    
    SpecMemProvider["SpecificationMemoryProvider"]
    NullMemProvider["NullMemoryProvider"]
    
    SpecCFProvider["SpecificationControlFlowProvider"]
    NullCFProvider["NullControlFlowProvider"]
    
    TypeProvider -.->|implements| SpecTypeProvider
    TypeProvider -.->|implements| DefaultCallable
    TypeProvider -.->|implements| ProxyTypeProvider
    TypeProvider -.->|implements| NullTypeProvider
    
    MemoryProvider -.->|implements| SpecMemProvider
    MemoryProvider -.->|implements| NullMemProvider
    
    ControlFlowProvider -.->|implements| SpecCFProvider
    ControlFlowProvider -.->|implements| NullCFProvider
    
    DefaultCallable -->|wraps| TypeProvider
    ProxyTypeProvider -->|wraps| TypeProvider
```

#### TypeProvider

```cpp
class TypeProvider {
public:
  virtual Result<FunctionDecl, std::string> 
  TryGetFunctionType(uint64_t address) const;
  
  virtual Result<VariableDecl, std::string>
  TryGetVariableType(uint64_t address) const;
  
  virtual Result<CallSiteDecl, std::string>
  TryGetCallSiteType(uint64_t function_address, 
                     uint64_t callsite_address) const;
};
```

#### MemoryProvider

```cpp
class MemoryProvider {
public:
  virtual Result<std::pair<std::uint8_t, BytePermission>, std::string>
  Query(uint64_t address) const;
};
```

#### ControlFlowProvider

```cpp
class ControlFlowProvider {
public:
  virtual std::optional<ControlFlowOverride>
  GetControlFlowOverride(uint64_t address) const;
};
```

**Sources:** For detailed Provider architecture, see [Provider System](#6.1).

---

### Command-Line Flag Reference Summary

```mermaid
graph TB
    subgraph "Input Flags"
        SPEC["--spec<br/>Specification File"]
        BIN_IN["--bin_in<br/>Binary Input (Python)"]
    end
    
    subgraph "Output Flags"
        IR_OUT["--ir_out<br/>LLVM IR Text"]
        BC_OUT["--bc_out<br/>LLVM Bitcode"]
        SPEC_OUT["--spec_out<br/>Specification Output (Python)"]
        STATS["--stats_out<br/>Statistics JSON"]
    end
    
    subgraph "Control Flags"
        LIFT_LIST["--lift_list<br/>Selective Lifting"]
        ADD_NAMES["--add_names<br/>Apply Symbols"]
        DEFAULT_SPEC["--default_callable_spec<br/>Fallback Types"]
        ENTRYPOINT["--entrypoint<br/>Reachability Filter"]
        BASE_ADDR["--base_address<br/>Load Address"]
    end
    
    subgraph "Debug Flags"
        VERBOSE["--verbose<br/>Debug Logging"]
        LOG_FILE["--log_file<br/>Log Output"]
        ADD_BP["--add_breakpoints<br/>Debug Functions"]
    end
```

**Sources:** [bin/Decompile/Main.cpp:33-52](), [python/anvill/__main__.py:27-59]()

---

