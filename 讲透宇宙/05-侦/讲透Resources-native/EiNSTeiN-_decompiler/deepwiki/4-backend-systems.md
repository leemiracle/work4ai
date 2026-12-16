<!-- source: DeepWiki mcp.deepwiki.com · repo EiNSTeiN-/decompiler · page 4 Backend Systems · fetched 2026-11-16 -->

# Backend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/filters/simplify_expressions.py](src/filters/simplify_expressions.py)
- [src/host/capstone/dis/intel.py](src/host/capstone/dis/intel.py)
- [src/host/dis.py](src/host/dis.py)
- [src/host/ida/dis/__init__.py](src/host/ida/dis/__init__.py)
- [src/host/ida/dis/intel.py](src/host/ida/dis/intel.py)
- [src/host/ida/ui/browser.py](src/host/ida/ui/browser.py)
- [src/ir/intel.py](src/ir/intel.py)
- [tests/common/disassembler.py](tests/common/disassembler.py)
- [tests/common/ply/ir_parser.py](tests/common/ply/ir_parser.py)
- [tests/data/fib-x86-objdump](tests/data/fib-x86-objdump)
- [tests/unit/test_capstone.py](tests/unit/test_capstone.py)
- [tests/unit/test_prune.py](tests/unit/test_prune.py)

</details>



This document covers the disassembler backend architecture, host environment integration, and platform-specific functionality that enables the decompiler to work with different input sources and target architectures. For information about the intermediate representation generation and instruction semantics, see [Intel Architecture Support](#4.2). For calling convention analysis, see [Calling Convention Analysis](#4.3).

## Overview

The backend systems provide a modular architecture for integrating with different disassembly frameworks and host environments. The system supports multiple input sources including IDA Pro databases, Capstone disassembly engine, and text-based IR for testing, while maintaining a unified interface for the core decompilation pipeline.

**Backend Architecture**
```mermaid
graph TB
    subgraph "Host Discovery"
        A1[available_disassemblers] --> A2[Backend Registration]
        A2 --> A3[Factory Creation]
    end
    
    subgraph "IDA Pro Backend"
        B1[ida.dis.create] --> B2[intel.disassembler]
        B2 --> B3[IDA API Integration]
        B3 --> B4[idaapi.DecodeInstruction]
    end
    
    subgraph "Capstone Backend" 
        C1[capstone.dis.create] --> C2[intel.disassembler]
        C2 --> C3[Capstone API Integration]
        C3 --> C4[md.disasm]
    end
    
    subgraph "Test Backend"
        D1[parser_disassembler] --> D2[ir_parser.parse]
        D2 --> D3[Text-based IR]
    end
    
    subgraph "Architecture Layer"
        E1[ir_intel_x86] --> E2[ir_intel]
        E3[ir_intel_x64] --> E2
        E2 --> E4[Instruction Semantics]
    end
    
    A3 --> B1
    A3 --> C1
    B2 --> E1
    C2 --> E1
    C2 --> E3
    D1 --> E2
    
    E4 --> F1[decompiler_t]
```

Sources: [src/host/dis.py:1-33](), [src/host/ida/dis/__init__.py:8-43](), [src/host/capstone/dis/intel.py:8-118](), [tests/common/disassembler.py:31-163]()

## Backend Discovery and Registration

The backend system uses automatic discovery to detect available disassembly frameworks at runtime. The registry attempts to import each backend module and registers successfully loaded backends in the `available_disassemblers` dictionary.

| Backend | Module | Requirements |
|---------|---------|-------------|
| IDA Pro | `ida.dis` | IDA Python environment |
| Capstone | `capstone.dis` | Capstone Python bindings |
| Parser | `tests.common.disassembler` | Test environment only |

**Backend Discovery Process**
```mermaid
flowchart TD
    A[Module Import] --> B{IDA Available?}
    B -->|Yes| C[Register ida backend]
    B -->|No| D{Capstone Available?}
    C --> D
    D -->|Yes| E[Register capstone backend]
    D -->|No| F[No backend warning]
    E --> G[available_disassemblers dict]
    F --> H[System unusable]
    
    subgraph "Backend Factories"
        I[ida.dis.create]
        J[capstone.dis.create] 
        K[parser_disassembler]
    end
    
    G --> I
    G --> J
    G --> K
```

The discovery mechanism in [src/host/dis.py:5-32]() uses exception handling to gracefully detect missing dependencies:

```python
try:
    import idaapi
    import ida.dis
    available_disassemblers['ida'] = ida.dis
except ImportError:
    pass

try:
    import capstone
    from .capstone import dis
    available_disassemblers['capstone'] = dis
except ImportError:
    pass
```

Sources: [src/host/dis.py:1-33]()

## Multiple Inheritance Architecture

Each backend combines host-specific functionality with architecture-specific IR generation through multiple inheritance. The pattern allows separation of concerns between instruction access (host) and instruction semantics (architecture).

**Class Hierarchy**
```mermaid
classDiagram
    class ir_intel {
        +address_size: int
        +stackreg: regloc_t
        +resultreg: regloc_t
        +generate_statements(ea)
        +evaluate_flags(expr, flags)
    }
    
    class ir_intel_x86 {
        +address_size: 32
        +get_register_size(which)
    }
    
    class ir_intel_x64 {
        +address_size: 64
        +get_register_size(which)
    }
    
    class ida_disassembler {
        +get_operand_expression(ea, n)
        +get_mnemonic(ea)
        +get_instruction_size(ea)
    }
    
    class capstone_disassembler {
        +instructions: dict
        +add_name(ea, name)
        +add_string(ea, string)
    }
    
    class combined_disassembler {
        <<Multiple Inheritance>>
    }
    
    ir_intel <|-- ir_intel_x86
    ir_intel <|-- ir_intel_x64
    ida_disassembler <|-- combined_disassembler
    ir_intel_x86 <|-- combined_disassembler
    capstone_disassembler <|-- combined_disassembler
    ir_intel_x64 <|-- combined_disassembler
```

The factory pattern in [src/host/ida/dis/__init__.py:33-42]() creates the combined class:

```python
class disassembler(dis_cls, ir_cls):
    def __init__(self, ir_id):
        self.ir_id = ir_id
        dis_cls.__init__(self)
        ir_cls.__init__(self)
```

Sources: [src/host/ida/dis/__init__.py:23-43](), [src/ir/intel.py:79-142]()

## Host Environment Integration

### IDA Pro Backend

The IDA Pro backend provides deep integration with IDA's analysis capabilities, leveraging existing function boundaries, operand analysis, and symbol information.

**IDA Integration Components**
```mermaid
graph TB
    subgraph "IDA APIs"
        A1[idautils.DecodeInstruction] --> A2[Operand Analysis]
        A3[idc.GetMnem] --> A4[Mnemonic Access]
        A5[idc.Name] --> A6[Symbol Resolution]
        A7[idaapi.get_func] --> A8[Function Boundaries]
    end
    
    subgraph "IDA Disassembler"
        B1[get_operand_expression] --> B2[Operand Type Mapping]
        B3[get_call_expression] --> B4[Function Call Analysis]
        B5[get_instruction_size] --> B6[Size Calculation]
    end
    
    subgraph "Operand Types"
        C1[o_reg - Register]
        C2[o_mem - Memory Reference]
        C3[o_phrase - Base+Index]
        C4[o_displ - Base+Index+Disp]
        C5[o_imm - Immediate]
        C6[o_near - Address]
    end
    
    A2 --> B2
    A4 --> B1
    A6 --> B4
    A8 --> B5
    
    B2 --> C1
    B2 --> C2
    B2 --> C3
    B2 --> C4
    B2 --> C5
    B2 --> C6
```

The IDA backend in [src/host/ida/dis/intel.py:101-148]() handles complex addressing modes using IDA's operand analysis:

```python
if op.type == idaapi.o_displ:
    addr = self.as_signed(op.addr)
    expr = regloc_t(op.reg, self.get_register_size(op.reg), name=self.get_regname(op.reg))
    expr = add_t(expr, value_t(addr, self.address_size))
    expr = deref_t(expr, self.get_operand_size(op))
```

Sources: [src/host/ida/dis/intel.py:1-198]()

### Capstone Backend

The Capstone backend provides standalone disassembly without requiring IDA Pro, making the decompiler usable in automated environments and custom toolchains.

**Capstone Integration Flow**
```mermaid
sequenceDiagram
    participant C as "Client Code"
    participant D as "capstone_disassembler"
    participant CS as "Capstone Engine"
    participant IR as "IR Generator"
    
    C->>D: create(md, code, ea)
    D->>CS: md.disasm(code, ea)
    CS->>D: instruction objects
    D->>D: build instruction cache
    
    C->>D: get_operand_expression(ea, n)
    D->>D: lookup cached instruction
    D->>IR: convert operand types
    IR->>D: expression tree
    D->>C: expr_t object
```

The Capstone backend maintains a pre-computed instruction cache in [src/host/capstone/dis/intel.py:14]():

```python
self.instructions = {i.address: i for i in self.md.disasm(self.code, self.ea)}
```

And provides extensibility for custom symbol resolution [src/host/capstone/dis/intel.py:17-23]():

```python
def add_name(self, ea, name):
    self.names[ea] = name

def add_string(self, ea, string):
    self.strings[ea] = string
```

Sources: [src/host/capstone/dis/intel.py:1-118](), [README.md:51-70]()

### Test Backend

The test backend enables unit testing by parsing text-based IR expressions instead of binary instructions, allowing precise control over test scenarios.

**Test Backend Architecture**
```mermaid
graph LR
    subgraph "Input Text"
        A1["100: a = 1;<br/>101: if (a > 0) goto 200;<br/>200: return a;"]
    end
    
    subgraph "Parser Components"
        B1[ir_lexer] --> B2[ir_parser]
        B2 --> B3[AST Generation]
    end
    
    subgraph "Test Disassembler"
        C1[parser_disassembler] --> C2[Line to EA Mapping]
        C2 --> C3[Statement Generation]
        C3 --> C4[Branch Analysis]
    end
    
    A1 --> B1
    B3 --> C1
    C4 --> D1[decompiler_t]
```

The test backend in [tests/common/disassembler.py:98-114]() converts parsed statements to the expected backend interface:

```python
def generate_statements(self, ea):
    stmt = self.__stmt(ea)
    if type(stmt) == ir_parser.conditional_goto_t:
        true = value_t(self.__lineno_to_ea(stmt.loc), 32)
        false = value_t(self.next_instruction_ea(ea), 32)
        cond = stmt.cond
        yield branch_t(ea, cond, true, false)
```

Sources: [tests/common/disassembler.py:1-163](), [tests/common/ply/ir_parser.py:1-268]()

## Backend Interface Contracts

All backends must implement a common interface that provides the core decompilation pipeline with instruction access, operand analysis, and control flow information.

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_operand_expression(ea, n)` | Convert operand to expression tree | `expr_t` |
| `get_mnemonic(ea)` | Get instruction mnemonic | `str` |
| `get_instruction_size(ea)` | Get instruction byte length | `int` |
| `has_jump(ea)` | Check if instruction is jump | `bool` |
| `jump_branches(ea)` | Get jump destinations | `generator[expr_t]` |
| `is_return(ea)` | Check if instruction returns | `bool` |
| `get_call_expression(ea)` | Convert call to expression | `(expr_t, list)` |

**Backend Interface Contract**
```mermaid
classDiagram
    class Backend_Interface {
        <<interface>>
        +get_operand_expression(ea, n) expr_t
        +get_mnemonic(ea) str
        +get_instruction_size(ea) int
        +has_jump(ea) bool
        +jump_branches(ea) generator
        +is_return(ea) bool
        +get_call_expression(ea) tuple
        +get_function_items(ea) list
        +get_ea_name(ea) str
        +get_string(ea) str
    }
    
    class IDA_Backend {
        +registers_32: list
        +registers_64: list
        +get_operand_size(op) int
        +has_sib_byte(op) bool
        +get_sib_scale(op) int
    }
    
    class Capstone_Backend {
        +instructions: dict
        +names: dict
        +strings: dict
        +__reg_index(which) int
    }
    
    class Parser_Backend {
        +tree: list
        +__lineno_to_ea(lineno) int
        +__ea_to_lineno(ea) int
        +__stmt(ea) object
    }
    
    Backend_Interface <|.. IDA_Backend
    Backend_Interface <|.. Capstone_Backend  
    Backend_Interface <|.. Parser_Backend
```

The interface ensures that architectural IR generators can work with any backend implementation, enabling the modular design.

Sources: [src/host/ida/dis/intel.py:26-198](), [src/host/capstone/dis/intel.py:25-118](), [tests/common/disassembler.py:71-163]()

---

