<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · extra page Virtual Machine · fetched 2026-11-16 -->

# Virtual Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [include/zenkit/DaedalusScript.hh](include/zenkit/DaedalusScript.hh)
- [include/zenkit/DaedalusVm.hh](include/zenkit/DaedalusVm.hh)
- [src/DaedalusScript.cc](src/DaedalusScript.cc)
- [src/DaedalusVm.cc](src/DaedalusVm.cc)

</details>



The **DaedalusVm** is a stack-based virtual machine that executes compiled Daedalus bytecode. It interprets Daedalus instructions, manages script execution state, and provides bidirectional integration between C++ code and Daedalus scripts. The VM is responsible for function calls, instance initialization, and script-driven game logic execution.

For information about the Daedalus script file format and symbol tables, see [Script Format](#3.4.1). For details on integrating C++ code with scripts, see [C++ Integration](#3.4.3).

## Architecture Overview

The DaedalusVm extends the DaedalusScript class and adds runtime execution capabilities on top of the static script data structures.

**DaedalusVm Architecture**

```mermaid
graph TB
    subgraph VM["DaedalusVm (src/DaedalusVm.cc)"]
        PC["Program Counter (_m_pc)"]
        Stack["Value Stack<br/>DaedalusStackFrame[2048]<br/>(_m_stack, _m_stack_ptr)"]
        CallStack["Call Stack<br/>DaedalusCallStackFrame[]<br/>(_m_call_stack)"]
        Flags["Execution Flags<br/>(_m_flags)"]
        Instance["Current Instance<br/>(_m_instance)"]
    end
    
    subgraph Script["DaedalusScript (base class)"]
        Symbols["Symbol Table<br/>(_m_symbols)"]
        Text["Bytecode<br/>(_m_text)"]
        SymbolMaps["Symbol Lookup Maps"]
    end
    
    subgraph Integration["C++ Integration"]
        Externals["External Functions<br/>(_m_externals)"]
        Overrides["Function Overrides<br/>(_m_function_overrides)"]
        DefaultExt["Default External<br/>(_m_default_external)"]
        AccessTrap["Access Trap<br/>(_m_access_trap)"]
        ExceptionHandler["Exception Handler<br/>(_m_exception_handler)"]
    end
    
    subgraph Globals["Global Instance Variables"]
        Self["_m_self_sym"]
        Other["_m_other_sym"]
        Victim["_m_victim_sym"]
        Hero["_m_hero_sym"]
        Item["_m_item_sym"]
    end
    
    VM --> Script
    VM --> Integration
    VM --> Globals
    
    PC -.->|"reads instructions from"| Text
    Stack -.->|"references"| Symbols
    CallStack -.->|"tracks calls to"| Symbols
    Instance -.->|"bound to"| Symbols
```

**Sources:** [src/DaedalusVm.cc:1-1169](), [include/zenkit/DaedalusVm.hh:1-950]()

## Execution Model

The VM implements a **stack-based execution model** where operations manipulate a value stack and control flow is managed through a separate call stack. The program counter (`_m_pc`) tracks the current instruction address in the bytecode.

### Core Execution Components

| Component | Type | Purpose |
|-----------|------|---------|
| `_m_pc` | `uint32_t` | Current instruction address in bytecode |
| `_m_stack` | `DaedalusStackFrame[2048]` | Value stack for operands and results |
| `_m_stack_ptr` | `uint32_t` | Current position in value stack |
| `_m_call_stack` | `std::vector<DaedalusCallStackFrame>` | Function call context stack |
| `_m_instance` | `std::shared_ptr<DaedalusInstance>` | Current instance context |

**Execution Flow**

```mermaid
flowchart TD
    Start["call_function()"]
    PushParams["Push Parameters<br/>onto Stack"]
    PushCall["push_call()<br/>Save caller state"]
    Jump["jump(address)<br/>Set PC to function"]
    
    ExecLoop["exec()<br/>Execute one instruction"]
    DecodeInstr["Decode instruction<br/>at _m_pc"]
    ExecuteOp["Execute opcode<br/>switch(instr.op)"]
    UpdatePC["Increment _m_pc<br/>by instruction size"]
    CheckReturn{"Instruction<br/>is RSR?"}
    
    PopCall["pop_call()<br/>Restore caller state"]
    PopReturn["Pop return value<br/>if needed"]
    End["Return to caller"]
    
    Start --> PushParams
    PushParams --> PushCall
    PushCall --> Jump
    Jump --> ExecLoop
    
    ExecLoop --> DecodeInstr
    DecodeInstr --> ExecuteOp
    ExecuteOp --> UpdatePC
    UpdatePC --> CheckReturn
    
    CheckReturn -->|"No"| ExecLoop
    CheckReturn -->|"Yes"| PopCall
    
    PopCall --> PopReturn
    PopReturn --> End
```

**Sources:** [src/DaedalusVm.cc:106-115](), [src/DaedalusVm.cc:129-455](), [include/zenkit/DaedalusVm.hh:698-705]()

### Instruction Decoding and Execution

The `exec()` method reads one instruction from the bytecode at the current program counter, executes it, and advances the PC. It returns `false` when an `RSR` (return) instruction is encountered.

**Key Methods:**
- `exec()` - [src/DaedalusVm.cc:129-455]() - Main execution loop
- `instruction_at(uint32_t)` - [src/DaedalusScript.cc:121-124]() - Decodes instruction at given address
- `jump(uint32_t)` - [src/DaedalusVm.cc:797-803]() - Sets program counter to new address

**Sources:** [src/DaedalusVm.cc:129-455](), [src/DaedalusScript.cc:55-88]()

## Stack Management

The VM maintains two separate stacks: a **value stack** for operands and intermediate results, and a **call stack** for function invocation contexts.

### Value Stack

The value stack stores `DaedalusStackFrame` structures which can hold either immediate values or references to symbols.

**DaedalusStackFrame Structure**

```mermaid
classDiagram
    class DaedalusStackFrame {
        +shared_ptr~DaedalusInstance~ context
        +bool reference
        +variant value
        +uint16_t index
    }
    
    class ValueVariant {
        <<variant>>
        int32_t
        float
        DaedalusSymbol*
        shared_ptr~DaedalusInstance~
    }
    
    DaedalusStackFrame --> ValueVariant
```

| Field | Purpose |
|-------|---------|
| `context` | Instance context for member variable access |
| `reference` | `true` if frame contains a symbol reference, `false` for immediate value |
| `value` | Either an immediate value or a pointer to a symbol |
| `index` | Array index when accessing symbol array elements |

**Stack Operations:**

| Operation | Method | Purpose |
|-----------|--------|---------|
| Push int | `push_int(int32_t)` | [src/DaedalusVm.cc:646-652]() |
| Push float | `push_float(float)` | [src/DaedalusVm.cc:671-677]() |
| Push string | `push_string(string_view)` | [src/DaedalusVm.cc:662-669]() |
| Push instance | `push_instance(shared_ptr)` | [src/DaedalusVm.cc:679-685]() |
| Push reference | `push_reference(DaedalusSymbol*, uint8_t)` | [src/DaedalusVm.cc:654-660]() |
| Pop int | `pop_int()` | [src/DaedalusVm.cc:687-703]() |
| Pop float | `pop_float()` | [src/DaedalusVm.cc:705-730]() |
| Pop string | `pop_string()` | [src/DaedalusVm.cc:779-795]() |
| Pop instance | `pop_instance()` | [src/DaedalusVm.cc:761-777]() |
| Pop reference | `pop_reference()` | [src/DaedalusVm.cc:732-751]() |

**Sources:** [include/zenkit/DaedalusVm.hh:71-77](), [src/DaedalusVm.cc:646-795]()

### Call Stack

The call stack tracks function invocation state including the return address, stack frame boundaries, and instance context.

**DaedalusCallStackFrame Structure**

| Field | Type | Purpose |
|-------|------|---------|
| `function` | `DaedalusSymbol const*` | Symbol of the function being called |
| `program_counter` | `uint32_t` | Return address after function completes |
| `stack_ptr` | `uint32_t` | Value stack position before function call |
| `context` | `shared_ptr<DaedalusInstance>` | Instance context to restore after return |

**Call Stack Operations:**

- `push_call(DaedalusSymbol const*)` - [src/DaedalusVm.cc:457-463]() - Pushes a new call frame, saves local variables for recursion if needed
- `pop_call()` - [src/DaedalusVm.cc:465-501]() - Pops call frame, restores stack pointer, fixes return values, restores local variables
- `push_local_variables(DaedalusSymbol const*)` - [src/DaedalusVm.cc:503-586]() - Saves local variables for recursive calls
- `pop_local_variables(DaedalusSymbol const*)` - [src/DaedalusVm.cc:588-644]() - Restores local variables after recursive return

**Sources:** [include/zenkit/DaedalusVm.hh:79-85](), [src/DaedalusVm.cc:457-644]()

### Stack Corruption Prevention

The `StackGuard` helper class prevents stack corruption when operations might fail to push expected values. If not explicitly inhibited, the guard pushes a default value when destroyed.

**Stack Guard Usage Example:**

```mermaid
sequenceDiagram
    participant VM as DaedalusVm
    participant Guard as StackGuard
    participant Stack as Value Stack
    
    VM->>Guard: Create guard with type
    VM->>VM: Attempt operation
    alt Operation succeeds
        VM->>Stack: Push actual value
        VM->>Guard: inhibit()
        Guard->>Guard: _m_inhibited = true
    else Operation fails
        Note over VM: Exception thrown
    end
    Guard->>Guard: Destructor called
    alt Not inhibited
        Guard->>Stack: Push default value
        Note over Stack: Prevents stack underflow
    end
```

**Sources:** [src/DaedalusVm.cc:10-76]()

## Instruction Execution

The `exec()` method implements a large switch statement over opcodes. Each opcode performs specific operations on the stack.

### Arithmetic and Logic Operations

**Arithmetic Opcodes:**

| Opcode | Operation | Stack Effect |
|--------|-----------|--------------|
| `ADD` | Addition | `[a, b] → [a + b]` |
| `SUB` | Subtraction | `[a, b] → [a - b]` |
| `MUL` | Multiplication | `[a, b] → [a * b]` |
| `DIV` | Division | `[a, b] → [a / b]` |
| `MOD` | Modulo | `[a, b] → [a % b]` |

**Bitwise and Logic Opcodes:**

| Opcode | Operation | Stack Effect |
|--------|-----------|--------------|
| `OR` | Bitwise OR | `[a, b] → [a \| b]` |
| `ANDB` | Bitwise AND | `[a, b] → [a & b]` |
| `ORR` | Logical OR | `[a, b] → [a \|\| b]` |
| `AND` | Logical AND | `[a, b] → [a && b]` |
| `NOT` | Logical NOT | `[a] → [!a]` |
| `CMPL` | Complement | `[a] → [~a]` |
| `LSL` | Left shift | `[a, b] → [a << b]` |
| `LSR` | Right shift | `[a, b] → [a >> b]` |

**Comparison Opcodes:**

| Opcode | Operation | Stack Effect |
|--------|-----------|--------------|
| `LT` | Less than | `[a, b] → [a < b]` |
| `GT` | Greater than | `[a, b] → [a > b]` |
| `LTE` | Less than or equal | `[a, b] → [a <= b]` |
| `GTE` | Greater than or equal | `[a, b] → [a >= b]` |
| `EQ` | Equal | `[a, b] → [a == b]` |
| `NEQ` | Not equal | `[a, b] → [a != b]` |

**Sources:** [src/DaedalusVm.cc:137-227](), [include/zenkit/DaedalusScript.hh:84-266]()

### Memory Operations

**Assignment Operations:**

| Opcode | Operation | Implementation |
|--------|-----------|----------------|
| `MOVI` | Move int to variable | [src/DaedalusVm.cc:296-303]() |
| `MOVF` | Move float to variable | [src/DaedalusVm.cc:304-310]() |
| `MOVS` | Move string to variable | [src/DaedalusVm.cc:311-317]() |
| `MOVVI` | Move instance to variable | [src/DaedalusVm.cc:395-399]() |
| `MOVVF` | Move function ref to variable | [src/DaedalusVm.cc:296-303]() |

**In-place Arithmetic:**

| Opcode | Operation | Implementation |
|--------|-----------|----------------|
| `ADDMOVI` | Add to variable | [src/DaedalusVm.cc:320-337]() |
| `SUBMOVI` | Subtract from variable | [src/DaedalusVm.cc:338-354]() |
| `MULMOVI` | Multiply variable | [src/DaedalusVm.cc:355-371]() |
| `DIVMOVI` | Divide variable | [src/DaedalusVm.cc:373-394]() |

**Sources:** [src/DaedalusVm.cc:296-399]()

### Stack Manipulation

**Push Operations:**

| Opcode | Operation | Implementation |
|--------|-----------|----------------|
| `PUSHI` | Push immediate int | [src/DaedalusVm.cc:281-283]() |
| `PUSHV` | Push variable reference | [src/DaedalusVm.cc:284-295]() |
| `PUSHVI` | Push instance variable | [src/DaedalusVm.cc:284-295]() |
| `PUSHVV` | Push array element | [src/DaedalusVm.cc:417-425]() |

**Instance Management:**

| Opcode | Operation | Implementation |
|--------|-----------|----------------|
| `GMOVI` | Set global instance | [src/DaedalusVm.cc:409-416]() |

**Sources:** [src/DaedalusVm.cc:281-425]()

### Control Flow

**Branch Operations:**

| Opcode | Operation | Implementation |
|--------|-----------|----------------|
| `B` | Unconditional branch | [src/DaedalusVm.cc:400-403]() |
| `BZ` | Branch if zero | [src/DaedalusVm.cc:404-408]() |
| `BL` | Branch and link (call) | [src/DaedalusVm.cc:233-252]() |
| `BE` | Branch to external | [src/DaedalusVm.cc:253-280]() |
| `RSR` | Return from subroutine | [src/DaedalusVm.cc:231-232]() |

**Call Handling:**

```mermaid
flowchart TD
    BL["BL instruction<br/>(Branch and Link)"]
    CheckOverride{"Function<br/>overridden?"}
    CallOverride["Call override from<br/>_m_function_overrides"]
    FindSymbol["find_symbol_by_address()"]
    UnsafeCall["unsafe_call(sym)"]
    
    BE["BE instruction<br/>(Branch External)"]
    FindExternal["find_symbol_by_index()"]
    CheckRegistered{"External<br/>registered?"}
    CallExternal["Call from<br/>_m_externals"]
    CallDefault["Call<br/>_m_default_external"]
    Error["Throw exception"]
    
    BL --> CheckOverride
    CheckOverride -->|"Yes"| CallOverride
    CheckOverride -->|"No"| FindSymbol
    FindSymbol --> UnsafeCall
    
    BE --> FindExternal
    FindExternal --> CheckRegistered
    CheckRegistered -->|"Yes"| CallExternal
    CheckRegistered -->|"No, has default"| CallDefault
    CheckRegistered -->|"No"| Error
```

**Sources:** [src/DaedalusVm.cc:231-280](), [src/DaedalusVm.cc:400-408]()

## C++ Integration

The VM provides three mechanisms for integrating C++ code with Daedalus scripts: **external functions**, **function overrides**, and **member bindings**.

### External Functions

External functions allow scripts to call C++ implementations. The VM performs strict type checking to ensure the C++ signature matches the script declaration.

**Type Mapping (Script → C++ Arguments):**

| Daedalus Type | C++ Type Options |
|---------------|------------------|
| `int` | `int32_t`, `bool` |
| `func` | `int32_t`, `DaedalusFunction` |
| `float` | `float` |
| `string` | `std::string_view` |
| `instance` | `std::shared_ptr<T>`, `T*` (where T derives from DaedalusInstance) |

**Type Mapping (C++ Return → Script):**

| C++ Return Type | Daedalus Type |
|-----------------|---------------|
| `int8_t` - `uint64_t`, `bool` | `int`/`func` |
| `float`, `double` | `float` |
| `std::string` | `string` |
| `std::shared_ptr<T>` | `instance` |
| `void` | `void` |

**External Registration:**

- `register_external(name, callback)` - [include/zenkit/DaedalusVm.hh:414-474]() - Registers external with type validation
- `register_default_external(callback)` - [src/DaedalusVm.cc:805-836]() - Fallback for unregistered externals

**Sources:** [include/zenkit/DaedalusVm.hh:334-488](), [src/DaedalusVm.cc:253-280](), [src/DaedalusVm.cc:805-841]()

### Function Overrides

Function overrides replace script implementations with C++ code. When a `BL` instruction targets an overridden function, the C++ handler executes instead.

**Override Registration:**

- `override_function(name, callback)` - [include/zenkit/DaedalusVm.hh:502-563]() - Replaces function with C++ implementation
- Naked overrides - [include/zenkit/DaedalusVm.hh:572-578]() - Direct VM manipulation without automatic stack management

**Storage:** Overrides are stored in `_m_function_overrides` map keyed by function address.

**Sources:** [include/zenkit/DaedalusVm.hh:502-592](), [src/DaedalusVm.cc:233-252]()

### Member Bindings

Member bindings connect Daedalus class members to C++ struct fields, allowing direct memory access without function calls.

**Registration Method:**

- `register_member(name, field_pointer)` - [include/zenkit/DaedalusScript.hh:771-800]() - Binds script member to C++ field offset

**Type Validation:**

The registration process validates:
1. Symbol is a member variable
2. Array size matches (if applicable)
3. Data type matches
4. Parent class is registered to correct C++ type

**Sources:** [include/zenkit/DaedalusScript.hh:765-800](), [src/DaedalusScript.cc:218-267]()

## Instance Management

The VM manages the relationship between script instances and C++ objects through the `DaedalusInstance` base class.

### Instance Types

**Instance Type Hierarchy:**

```mermaid
classDiagram
    class DaedalusInstance {
        #uint32_t _m_symbol_index
        #type_info* _m_type
        +void* user_ptr
        #virtual uint8_t* data()
    }
    
    class DaedalusOpaqueInstance {
        -unique_ptr~uint8_t[]~ _m_storage
        -vector~string*~ _m_strings
        #uint8_t* data()
    }
    
    class DaedalusTransientInstance {
        #virtual set_int()
        #virtual get_int()
        #virtual set_float()
        #virtual get_float()
        #virtual set_string()
        #virtual get_string()
    }
    
    class UserDefinedInstance {
        +type_specific_members
    }
    
    DaedalusInstance <|-- DaedalusOpaqueInstance
    DaedalusInstance <|-- DaedalusTransientInstance
    DaedalusInstance <|-- UserDefinedInstance
```

**Instance Types:**

| Type | Purpose | Storage |
|------|---------|---------|
| User-defined | Custom C++ classes registered with VM | Members stored directly in C++ object |
| `DaedalusOpaqueInstance` | Instances without custom C++ class | Dynamically allocated byte array |
| `DaedalusTransientInstance` | Virtual instances with no backing memory | Getter/setter methods for dynamic data |

**Sources:** [include/zenkit/DaedalusScript.hh:270-353](), [src/DaedalusScript.cc:622-684]()

### Instance Initialization

**Initialization Methods:**

| Method | Description | Implementation |
|--------|-------------|----------------|
| `init_instance<T>(name)` | Creates and initializes instance by calling script constructor | [include/zenkit/DaedalusVm.hh:174-229]() |
| `allocate_instance<T>(name)` | Creates instance without calling script constructor | [include/zenkit/DaedalusVm.hh:241-318]() |
| `init_opaque_instance(sym)` | Creates opaque instance for unregistered classes | [src/DaedalusVm.cc:89-104]() |

**Initialization Flow:**

```mermaid
sequenceDiagram
    participant User
    participant VM as DaedalusVm
    participant Sym as DaedalusSymbol
    participant Inst as DaedalusInstance
    
    User->>VM: init_instance<T>("NPC_NAME")
    VM->>VM: find_symbol_by_name()
    VM->>Inst: Create shared_ptr<T>
    VM->>Inst: Set _m_symbol_index
    VM->>Inst: Set _m_type = &typeid(T)
    VM->>Sym: Set symbol's instance = inst
    
    VM->>VM: Save old _m_instance
    VM->>VM: Set _m_instance = inst
    VM->>VM: Set SELF = inst
    
    VM->>VM: unsafe_call(sym)
    Note over VM: Execute script constructor
    
    VM->>VM: Restore old _m_instance
    VM->>VM: Restore old SELF
    VM->>User: Return inst
```

**Sources:** [include/zenkit/DaedalusVm.hh:174-318](), [src/DaedalusVm.cc:89-104]()

### Global Instance Variables

The VM maintains references to special global instance symbols used by scripts:

| Global | Symbol Name | Purpose |
|--------|-------------|---------|
| `_m_self_sym` | `"SELF"` | Current NPC in context |
| `_m_other_sym` | `"OTHER"` | Interaction partner NPC |
| `_m_victim_sym` | `"VICTIM"` | Target of action |
| `_m_hero_sym` | `"HERO"` | Player character |
| `_m_item_sym` | `"ITEM"` | Current item in context |

**Accessor Methods:**

- `global_self()` - [include/zenkit/DaedalusVm.hh:646-648]()
- `global_other()` - [include/zenkit/DaedalusVm.hh:650-653]()
- `global_victim()` - [include/zenkit/DaedalusVm.hh:655-658]()
- `global_hero()` - [include/zenkit/DaedalusVm.hh:660-663]()
- `global_item()` - [include/zenkit/DaedalusVm.hh:665-668]()

**Sources:** [src/DaedalusVm.cc:78-87](), [include/zenkit/DaedalusVm.hh:645-668]()

## Error Handling and Debugging

The VM provides comprehensive error handling and debugging facilities including exception handling strategies, stack traces, and runtime validation.

### Exception Handling

**Exception Types:**

| Exception | Cause | Thrown By |
|-----------|-------|-----------|
| `DaedalusVmException` | General VM errors (stack overflow, invalid jump, etc.) | [src/DaedalusVm.cc:129-455]() |
| `DaedalusIllegalConstAccess` | Attempting to modify constant symbol | [src/DaedalusVm.cc:1100-1146]() |
| `DaedalusNoContextError` | Accessing member without instance context | [src/DaedalusVm.cc:1061-1098]() |
| `DaedalusIllegalExternalDefinition` | External registration type mismatch | [include/zenkit/DaedalusVm.hh:32-53]() |

**Exception Strategy:**

The `DaedalusVmExceptionStrategy` enum determines how to handle script errors:

| Strategy | Behavior |
|----------|----------|
| `CONTINUE` | Fix stack and continue execution |
| `RETURN` | Return from current function |
| `FAIL` | Re-throw exception and halt |

**Lenient Exception Handler:**

The `lenient_vm_exception_handler()` function [src/DaedalusVm.cc:988-1058]() implements a permissive strategy that attempts to recover from most errors by pushing default values or skipping problematic instructions.

**Sources:** [include/zenkit/DaedalusVm.hh:55-69](), [src/DaedalusVm.cc:428-453](), [src/DaedalusVm.cc:988-1058]()

### Stack Trace Debugging

The `print_stack_trace()` method provides detailed debugging information when errors occur.

**Stack Trace Components:**

```mermaid
graph TB
    StackTrace["print_stack_trace()"]
    
    CallStack["Call Stack Trace"]
    CallFrame1["Function name"]
    CallAddr1["Instruction address"]
    
    ValueStack["Value Stack Trace"]
    StackFrame["For each frame:"]
    FrameRef["Reference:<br/>symbol[index] = value"]
    FrameImm["Immediate:<br/>type = value"]
    
    Globals["Global Variables"]
    Self["SELF"]
    Other["OTHER"]
    Victim["VICTIM"]
    Hero["HERO"]
    Item["ITEM"]
    This["__THIS__"]
    
    StackTrace --> CallStack
    StackTrace --> ValueStack
    StackTrace --> Globals
    
    CallStack --> CallFrame1
    CallStack --> CallAddr1
    
    ValueStack --> StackFrame
    StackFrame --> FrameRef
    StackFrame --> FrameImm
    
    Globals --> Self
    Globals --> Other
    Globals --> Victim
    Globals --> Hero
    Globals --> Item
    Globals --> This
```

**Output Format:**

1. **Call Stack** - Most recent call first, showing function names and instruction addresses
2. **Value Stack** - Most recent push first, showing immediate values or symbol references with current values
3. **Global Variables** - Current values of SELF, OTHER, VICTIM, HERO, ITEM, and __THIS__ (current instance)

**Sources:** [src/DaedalusVm.cc:854-967](), [include/zenkit/DaedalusVm.hh:671-672]()

### Execution Flags

The VM behavior can be modified with execution flags passed to the constructor:

| Flag | Effect |
|------|--------|
| `NONE` | Default strict behavior |
| `ALLOW_NULL_INSTANCE_ACCESS` | Allow accessing members with null instance context (logs warning) |
| `IGNORE_CONST_SPECIFIER` | Allow modifying const symbols |

**Usage:** These flags enable compatibility with scripts that contain errors or non-standard patterns.

**Sources:** [include/zenkit/DaedalusVm.hh:87-100](), [src/DaedalusVm.cc:78]()

## Implementation Details

### Temporary String Management

The VM allocates a virtual symbol for storing temporary string values that don't have an associated variable. This symbol grows dynamically as needed.

**String Management:**

- `add_temporary_strings_symbol()` - [src/DaedalusScript.cc:269-279]() - Creates virtual string container symbol
- `get_free_string()` - [src/DaedalusVm.cc:1152-1167]() - Allocates next available string slot
- `mark_free_string(index)` - [src/DaedalusVm.cc:1148-1150]() - Marks string slot as reusable

The temporary strings symbol (`_m_temporary_strings`) maintains a free list (`_m_temporary_strings_free`) and grows exponentially when exhausted.

**Sources:** [src/DaedalusVm.cc:78-81](), [src/DaedalusScript.cc:269-279](), [src/DaedalusVm.cc:1148-1167]()

### Unsafe Operations

The VM exposes several "unsafe" operations for advanced use cases:

| Method | Purpose | Use Case |
|--------|---------|----------|
| `unsafe_call(sym)` | Call function without type checking | [src/DaedalusVm.cc:106-115]() - C interface compatibility |
| `unsafe_jump(address)` | Jump to arbitrary address | [src/DaedalusVm.cc:117-119]() - Manual control flow |
| `unsafe_get_gi()` | Get global instance | [src/DaedalusVm.cc:121-123]() - Direct state access |
| `unsafe_set_gi(inst)` | Set global instance | [src/DaedalusVm.cc:125-127]() - Direct state manipulation |

**Warning:** These methods bypass safety checks and can corrupt VM state if used incorrectly.

**Sources:** [src/DaedalusVm.cc:106-127](), [include/zenkit/DaedalusVm.hh:640-644]()

### Recursion Support

The VM supports recursive function calls by saving and restoring local variables on the call stack when recursion is detected.

**Recursion Detection:**

When `push_call()` is invoked, the VM checks if the function already exists in `_m_call_stack`. If recursion is detected and the function has local variables enabled (`has_local_variables_enabled()`), the VM:

1. Saves current local variable values to the value stack
2. Moves function parameters past the saved locals
3. Restores local variables on `pop_call()` after recursive return

**Enabling Local Variables:**

Functions must have the `FUNC_LOCALS` flag set via `set_local_variables_enable(true)` to enable this feature.

**Sources:** [src/DaedalusVm.cc:503-644](), [include/zenkit/DaedalusVm.hh:721-730]()

---

