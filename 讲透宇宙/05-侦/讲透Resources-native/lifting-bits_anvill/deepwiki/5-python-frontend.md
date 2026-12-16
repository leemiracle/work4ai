<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/anvill · page 5 Python Frontend · fetched 2026-11-16 -->

# Python Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/anvill/__init__.py](python/anvill/__init__.py)
- [python/anvill/__main__.py](python/anvill/__main__.py)
- [python/anvill/arch.py](python/anvill/arch.py)
- [python/anvill/binja/bnvariable.py](python/anvill/binja/bnvariable.py)
- [python/anvill/function.py](python/anvill/function.py)
- [python/anvill/ida/idavariable.py](python/anvill/ida/idavariable.py)
- [python/anvill/loc.py](python/anvill/loc.py)
- [python/anvill/mem.py](python/anvill/mem.py)
- [python/anvill/os.py](python/anvill/os.py)
- [python/anvill/program.py](python/anvill/program.py)
- [python/anvill/type.py](python/anvill/type.py)
- [python/anvill/var.py](python/anvill/var.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

The Python Frontend is the specification generation layer of Anvill, responsible for extracting metadata from binary executables using reverse engineering platforms (Binary Ninja or IDA Pro) and converting it into a structured JSON/Protobuf specification format. This specification serves as the input to the C++ backend for LLVM IR lifting.

This page provides an overview of the Python layer's architecture, core abstractions, and platform integration mechanisms. For detailed documentation on specific subsystems:
- Type system and encoding: See [Type System](#5.1)
- Architecture-specific abstractions: See [Architecture Abstractions](#5.2)
- Function and variable representation: See [Function and Variable Representation](#5.3)
- Central data model: See [Program Specification Class](#5.4)
- Binary Ninja integration details: See [Binary Ninja Integration](#5.5)
- IDA Pro integration details: See [IDA Pro Integration](#5.6)

**Sources:** [python/anvill/program.py:1-286](), [python/anvill/__init__.py:1-22](), [setup.py:1-35]()

## Architecture Overview

The Python Frontend implements a two-tier architecture: platform-agnostic abstractions and platform-specific implementations. The abstract base classes (`Specification`, `Function`, `Variable`) define the contract for metadata extraction, while platform-specific subclasses (`BNFunction`, `IDAFunction`, etc.) implement these contracts using Binary Ninja or IDA Pro APIs.

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["__main__.py<br/>CLI Entry Point"]
        INIT["__init__.py<br/>Platform Detection"]
    end
    
    subgraph "Core Abstractions"
        SPEC["Specification<br/>Abstract Base Class<br/>program.py"]
        FUNC["Function<br/>Abstract Base Class<br/>function.py"]
        VAR["Variable<br/>Abstract Base Class<br/>var.py"]
        TYPE["Type Hierarchy<br/>type.py"]
        ARCH["Arch Hierarchy<br/>arch.py"]
        LOC["Location<br/>loc.py"]
        MEM["Memory<br/>mem.py"]
        OS["OS<br/>os.py"]
    end
    
    subgraph "Binary Ninja Integration"
        BNPROG["BNProgram<br/>extends Specification"]
        BNFUNC["BNFunction<br/>extends Function"]
        BNVAR["BNVariable<br/>extends Variable"]
        BNCACHE["TypeCache<br/>BN Type Mapping"]
    end
    
    subgraph "IDA Pro Integration"
        IDAPROG["IDAProgram<br/>extends Specification"]
        IDAFUNC["IDAFunction<br/>extends Function"]
        IDAVAR["IDAVariable<br/>extends Variable"]
        IDAUTILS["IDA Utilities"]
    end
    
    subgraph "Output"
        JSON["JSON Specification<br/>proto() methods"]
    end
    
    CLI --> INIT
    INIT --> SPEC
    INIT --> BNPROG
    INIT --> IDAPROG
    
    SPEC --> FUNC
    SPEC --> VAR
    SPEC --> MEM
    SPEC --> OS
    FUNC --> LOC
    FUNC --> TYPE
    FUNC --> ARCH
    VAR --> TYPE
    
    BNPROG -.->|implements| SPEC
    BNFUNC -.->|implements| FUNC
    BNVAR -.->|implements| VAR
    BNPROG --> BNCACHE
    BNFUNC --> BNCACHE
    
    IDAPROG -.->|implements| SPEC
    IDAFUNC -.->|implements| FUNC
    IDAVAR -.->|implements| VAR
    IDAFUNC --> IDAUTILS
    IDAVAR --> IDAUTILS
    
    SPEC --> JSON
    FUNC --> JSON
    VAR --> JSON
    TYPE --> JSON
    LOC --> JSON
```

**Sources:** [python/anvill/__init__.py:9-21](), [python/anvill/program.py:31-46](), [python/anvill/function.py:18-30](), [python/anvill/var.py:15-23]()

## Core Abstractions

### Abstract Base Classes

The Python Frontend defines five primary abstract base classes that platform integrations must implement:

| Class | File | Purpose | Key Methods |
|-------|------|---------|-------------|
| `Specification` | [program.py:31-286]() | Central data model for program metadata | `get_function_impl()`, `get_variable_impl()`, `get_symbols_impl()`, `proto()` |
| `Function` | [function.py:18-126]() | Represents function signatures and metadata | `visit()`, `parameters()`, `return_values()`, `proto()` |
| `Variable` | [var.py:15-42]() | Represents global variables | `visit()`, `type()`, `address()`, `proto()` |
| `Type` | [type.py:16-598]() | Base class for type hierarchy | `size()`, `serialize()`, `flatten()`, `proto()` |
| `Arch` | [arch.py:17-1186]() | Architecture-specific details | `register_family()`, `pointer_size()`, `return_address_proto()` |

**Sources:** [python/anvill/program.py:31-46](), [python/anvill/function.py:18-30](), [python/anvill/var.py:15-23](), [python/anvill/type.py:16-29](), [python/anvill/arch.py:17-55]()

### Type Hierarchy

The `Type` class hierarchy represents all data types encountered in binary analysis. Each type implements serialization to a compact ASCII encoding format:

```mermaid
graph TB
    TYPE["Type<br/>Abstract Base"]
    
    VOID["VoidType<br/>singleton"]
    PTR["PointerType<br/>size = arch.pointer_size()"]
    INT["IntegerType<br/>size, is_signed<br/>cached instances"]
    FLOAT["FloatingPointType<br/>size, cached instances"]
    STRUCT["StructureType<br/>_elem_types list"]
    UNION["UnionType<br/>_elem_types list"]
    ARRAY["ArrayType<br/>extends SequentialType"]
    VECTOR["VectorType<br/>extends SequentialType"]
    FUNC["FunctionType<br/>_param_types, _return_type"]
    ALIAS["AliasType<br/>_underlying_type"]
    ENUM["EnumType<br/>extends AliasType"]
    TYPEDEF["TypedefType<br/>extends AliasType"]
    CHAR["CharacterType<br/>extends IntegerType"]
    BOOL["BoolType<br/>extends AliasType"]
    PADDING["PaddingType<br/>extends SequentialType"]
    MMX["MMXType<br/>8 bytes"]
    
    TYPE --> VOID
    TYPE --> PTR
    TYPE --> INT
    TYPE --> FLOAT
    TYPE --> STRUCT
    TYPE --> UNION
    TYPE --> ARRAY
    TYPE --> VECTOR
    TYPE --> FUNC
    TYPE --> ALIAS
    TYPE --> PADDING
    TYPE --> MMX
    
    ALIAS --> ENUM
    ALIAS --> TYPEDEF
    ALIAS --> BOOL
    INT --> CHAR
```

Each type implements three critical methods:
- `size(arch: Arch) -> int`: Returns the byte size of the type
- `serialize(arch: Arch, ids: Dict) -> str`: Converts to ASCII type encoding
- `flatten(arch: Arch, out_list: List)`: Decomposes composite types into primitive elements

**Sources:** [python/anvill/type.py:16-598]()

### Architecture Abstractions

Concrete architecture classes implement platform-specific details:

```mermaid
graph LR
    ARCH["Arch<br/>Abstract Base"]
    
    AMD64["AMD64Arch<br/>64-bit x86<br/>_has_avx<br/>_has_avx512"]
    X86["X86Arch<br/>32-bit x86<br/>_has_avx<br/>_has_avx512"]
    AARCH64["AArch64Arch<br/>ARMv8 64-bit"]
    AARCH32["AArch32Arch<br/>ARMv7 32-bit"]
    SPARC32["SPARC32Arch<br/>32-bit SPARC"]
    SPARC64["SPARC64Arch<br/>64-bit SPARC"]
    
    ARCH --> AMD64
    ARCH --> X86
    ARCH --> AARCH64
    ARCH --> AARCH32
    ARCH --> SPARC32
    ARCH --> SPARC64
```

Each architecture implementation provides:
- **Register families**: Mapping register names to their aliased variants (e.g., `RAX` → `EAX` → `AX` → `AL`/`AH`)
- **Pointer size**: Native pointer width in bytes
- **Stack conventions**: Stack pointer name, return address location, stack growth direction
- **Program counter**: Instruction pointer register name

**Sources:** [python/anvill/arch.py:57-1186]()

## Platform Integration Model

Platform integrations implement the abstract base classes to extract metadata from Binary Ninja or IDA Pro. The `Specification` class caches extracted entities to avoid redundant queries:

```mermaid
graph TB
    subgraph "Specification Caching"
        SPEC["Specification<br/>Abstract Base"]
        FUNC_DEFS["_func_defs: Dict[int, Function]<br/>Function definitions"]
        FUNC_DECLS["_func_decls: Dict[int, Function]<br/>Function declarations"]
        VAR_DEFS["_var_defs: Dict[int, Variable]<br/>Variable definitions"]
        VAR_DECLS["_var_decls: Dict[int, Variable]<br/>Variable declarations"]
        SYMBOLS["_symbols: Dict[int, Set[str]]<br/>Symbol names by address"]
        MEMORY["_memory: Memory<br/>Byte-level memory map"]
        CF_REDIRECT["_control_flow_redirections<br/>Indirect jump targets"]
        CF_TARGETS["_control_flow_targets<br/>Branch destination lists"]
    end
    
    subgraph "Query Interface"
        GET_FUNC["get_function(ea: int)<br/>Returns cached or calls<br/>get_function_impl()"]
        GET_VAR["get_variable(ea: int)<br/>Returns cached or calls<br/>get_variable_impl()"]
        GET_SYMS["get_symbols(ea: int)<br/>Returns cached or calls<br/>get_symbols_impl()"]
    end
    
    subgraph "Platform Implementation"
        IMPL["Platform Subclass<br/>BNProgram or IDAProgram"]
        IMPL_FUNC["get_function_impl(ea)<br/>Query disassembler API"]
        IMPL_VAR["get_variable_impl(ea)<br/>Query disassembler API"]
        IMPL_SYM["get_symbols_impl(ea)<br/>Query disassembler API"]
    end
    
    SPEC --> FUNC_DEFS
    SPEC --> FUNC_DECLS
    SPEC --> VAR_DEFS
    SPEC --> VAR_DECLS
    SPEC --> SYMBOLS
    SPEC --> MEMORY
    SPEC --> CF_REDIRECT
    SPEC --> CF_TARGETS
    
    SPEC --> GET_FUNC
    SPEC --> GET_VAR
    SPEC --> GET_SYMS
    
    GET_FUNC --> FUNC_DEFS
    GET_FUNC --> FUNC_DECLS
    GET_FUNC -.->|cache miss| IMPL_FUNC
    
    GET_VAR --> VAR_DEFS
    GET_VAR --> VAR_DECLS
    GET_VAR -.->|cache miss| IMPL_VAR
    
    GET_SYMS --> SYMBOLS
    GET_SYMS -.->|cache miss| IMPL_SYM
    
    IMPL -.->|implements| IMPL_FUNC
    IMPL -.->|implements| IMPL_VAR
    IMPL -.->|implements| IMPL_SYM
```

**Sources:** [python/anvill/program.py:34-99]()

### Visitor Pattern for Reference Tracking

Functions and variables implement a `visit()` method that allows them to recursively discover referenced entities during specification generation:

```python
# Function.visit() in function.py
def visit(self, program, is_definition: bool, add_refs_as_defs: bool):
    # Platform-specific implementation discovers:
    # - Called functions (via call instructions)
    # - Referenced global variables (via memory operands)
    # - Type dependencies

# Variable.visit() in var.py  
def visit(self, program, is_definition: bool, add_refs_as_defs: bool, ignore_no_refs: bool):
    # Platform-specific implementation discovers:
    # - Memory contents (for initialized data)
    # - Referenced functions (via function pointers)
    # - Referenced variables (via pointer fields)
```

**Sources:** [python/anvill/function.py:80-82](), [python/anvill/var.py:31-33]()

## Specification Generation Workflow

The specification generation process follows a systematic workflow driven by the CLI entry point or programmatic API:

```mermaid
sequenceDiagram
    participant CLI as __main__.py
    participant BV as Binary View<br/>(Binary Ninja/IDA)
    participant SPEC as Specification<br/>(BNProgram/IDAProgram)
    participant FUNC as Function<br/>(BNFunction/IDAFunction)
    participant VAR as Variable<br/>(BNVariable/IDAVariable)
    participant MEM as Memory
    
    CLI->>BV: Load binary executable
    BV-->>CLI: Return binary view
    CLI->>SPEC: Create Specification(arch, os)
    
    loop For each function
        CLI->>SPEC: add_function_definition(ea, add_refs_as_defs=True)
        SPEC->>SPEC: get_function(ea)
        SPEC->>BV: Query function metadata
        BV-->>SPEC: Return function info
        SPEC->>FUNC: Create Function instance
        SPEC->>FUNC: visit(program, is_definition=True)
        FUNC->>SPEC: Discover called functions
        FUNC->>SPEC: Discover referenced variables
        SPEC->>SPEC: Cache in _func_defs
    end
    
    loop For each symbol
        CLI->>SPEC: add_symbol(ea, name)
        alt Symbol is function
            CLI->>SPEC: add_function_declaration(ea)
        else Symbol is variable
            CLI->>SPEC: add_variable_definition(ea)
            SPEC->>VAR: Create Variable instance
            SPEC->>VAR: visit(program, is_definition=True)
            VAR->>MEM: map_byte(ea, val, writable, executable)
        end
    end
    
    CLI->>SPEC: proto()
    SPEC->>SPEC: Serialize to JSON
    SPEC-->>CLI: Return JSON specification
    CLI->>CLI: Write to output file
```

**Sources:** [python/anvill/__main__.py:27-178](), [python/anvill/program.py:140-220]()

### Entity Addition Methods

The `Specification` class provides several methods for adding entities, distinguishing between definitions (with implementation details) and declarations (external references):

| Method | Purpose | Caching Behavior |
|--------|---------|------------------|
| `add_function_definition(ea, add_refs_as_defs)` | Add function with body | Stores in `_func_defs`, removes from `_func_decls` if present |
| `add_function_declaration(ea, add_refs_as_defs)` | Add external function reference | Stores in `_func_decls` only if not already a definition |
| `add_variable_definition(ea, add_refs_as_defs, ignore_no_refs)` | Add global variable with data | Stores in `_var_defs`, removes from `_var_decls` if present |
| `add_variable_declaration(ea, add_refs_as_defs, ignore_no_refs)` | Add external variable reference | Stores in `_var_decls` only if not already a definition |
| `try_add_referenced_entity(ea, add_refs_as_defs, ignore_no_refs)` | Attempt to add entity (function or variable) | Tries function first, then variable; catches exceptions |

**Sources:** [python/anvill/program.py:105-220]()

## Serialization to JSON

All Python abstractions implement a `proto()` method that converts them to JSON-serializable dictionaries. The specification format is consumed by the C++ backend's protobuf parser.

### Specification Proto Structure

```python
{
  "arch": "amd64_avx",              # Architecture name
  "os": "linux",                    # Operating system
  "functions": [                     # List of function descriptors
    {
      "address": 0x401000,
      "parameters": [...],           # List of Location protos
      "return_values": [...],        # List of Location protos
      "return_address": {...},       # Location proto
      "return_stack_pointer": {...}, # Location proto
      "is_variadic": false,
      "is_noreturn": false,
      "calling_convention": 78       # CC enum value
    }
  ],
  "variables": [                     # List of variable descriptors
    {
      "address": 0x404000,
      "type": "=0{LLLL}"            # Type encoding string
    }
  ],
  "symbols": [                       # List of [address, name] tuples
    [0x401000, "main"],
    [0x401100, "helper_func_401100"]
  ],
  "memory": [                        # Memory map entries
    {
      "address": 0x404000,
      "data": "48656c6c6f",         # Hex-encoded bytes
      "is_writeable": true,
      "is_executable": false
    }
  ],
  "control_flow_redirections": [    # Indirect jump targets
    [0x401050, 0x401100]            # [source_ea, destination_ea]
  ],
  "control_flow_targets": [         # Branch destination lists
    {
      "source": 0x401060,
      "destinations": [              # List of [target_ea, context_assignments]
        [0x401070, {"REG_X": 5}],
        [0x401080, {"REG_X": 10}]
      ],
      "is_complete": true            # Whether list is exhaustive
    }
  ]
}
```

**Sources:** [python/anvill/program.py:225-286]()

### Type Encoding Format

Types are serialized to a compact ASCII encoding. The `Type.proto()` method delegates to `Type.serialize()` which builds the encoding string:

| Type | Encoding Example | Description |
|------|------------------|-------------|
| Void | `v` | No type |
| Integers | `b`, `B`, `h`, `H`, `i`, `I`, `l`, `L` | Signed/unsigned 1/2/4/8-byte integers |
| Floats | `e`, `f`, `F`, `d`, `D`, `Q` | Half/single/double/extended/quad precision |
| Pointers | `*` | Pointer (size determined by architecture) |
| Arrays | `[Ix10]` | 10-element array of unsigned 4-byte integers |
| Vectors | `<fx4>` | 4-element SIMD vector of floats |
| Structures | `=0{IILL}` | Structure with ID 0, containing 2 ints and 2 longs |
| Functions | `(IIIv)` | Function taking 3 ints, returning void |
| Padding | `pppp` | 4 bytes of padding |

Recursive structures use back-references: `=0{*%0}` represents a structure containing a pointer to itself.

**Sources:** [python/anvill/type.py:23-28](), [python/anvill/type.py:153-598]()

### Location Proto Structure

The `Location` class represents where values (parameters, return values) are stored:

```python
# Register location
{"register": "RDI", "type": "L", "name": "param1"}

# Memory location relative to register
{"memory": {"register": "RSP", "offset": 8}, "type": "I"}

# Absolute memory location
{"memory": {"register": "MEMORY", "offset": 0x404000}, "type": "*"}
```

**Sources:** [python/anvill/loc.py:15-104]()

## Command-Line Interface

The `__main__.py` module provides a CLI for generating specifications from binaries using Binary Ninja:

```bash
python -m anvill \
  --bin_in /path/to/binary \
  --spec_out /path/to/spec.json \
  --entrypoint main \
  --base_address 0x400000 \
  --ignore_no_refs \
  --verbose
```

### CLI Workflow

1. **Binary Loading**: Load binary using Binary Ninja's `BinaryView` API
2. **Function Discovery**: If `--entrypoint` specified, perform transitive closure over callees; otherwise process all functions
3. **Function Addition**: Call `add_function_definition()` for each discovered function
4. **Symbol Processing**: Iterate symbols to add declarations and determine names
5. **Variable Addition**: For non-function symbols, call `add_variable_definition()`
6. **Serialization**: Call `proto()` on the specification and write JSON to output file

**Sources:** [python/anvill/__main__.py:27-178]()

## Platform Detection and Initialization

The package initialization automatically detects the available reverse engineering platform:

```python
# From __init__.py
try:
    import ida_idp
    from .ida import *
except ImportError:
    try:
        import binaryninja
        from .binja import *
    except ImportError:
        raise NotImplementedError("Could not find either IDA or Binary Ninja APIs")
```

This allows the same Python API to work seamlessly with either Binary Ninja or IDA Pro, with the platform-specific implementation selected at runtime.

**Sources:** [python/anvill/__init__.py:12-21]()

## Memory Management

The `Memory` class maintains a byte-level map of initialized data with permission flags:

```python
# From mem.py
class Memory(object):
    def __init__(self):
        self._bytes: Dict[int, Tuple[int, bool, bool]] = {}
    
    def map_byte(self, ea: int, val: int, can_write: bool, can_exec: bool):
        self._bytes[ea] = (int(val & 0xFF), can_write, can_exec)
```

The `proto()` method coalesces consecutive bytes with identical permissions into contiguous memory regions to reduce JSON size.

**Sources:** [python/anvill/mem.py:12-39]()

## Control Flow Override System

The specification supports overriding control flow analysis for indirect branches:

### Control Flow Redirections

Map source addresses to their resolved indirect targets:
```python
add_control_flow_redirection(source_ea=0x401050, destination_ea=0x401100)
```

### Control Flow Target Lists

Specify complete or partial sets of possible destinations for computed branches:
```python
set_control_flow_targets(
    source_ea=0x401060,
    destination_list=[0x401070, 0x401080, 0x401090],
    complete=True  # Indicates this list is exhaustive
)
```

These overrides guide the C++ backend's control flow reconstruction, enabling accurate handling of switch statements, virtual function calls, and other indirect control flow constructs.

**Sources:** [python/anvill/program.py:116-186]()

---

