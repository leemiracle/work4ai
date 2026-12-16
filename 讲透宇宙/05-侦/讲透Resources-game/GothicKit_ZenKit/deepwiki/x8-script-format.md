<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · extra page Script Format · fetched 2026-11-16 -->

# Script Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [include/zenkit/DaedalusScript.hh](include/zenkit/DaedalusScript.hh)
- [include/zenkit/DaedalusVm.hh](include/zenkit/DaedalusVm.hh)
- [src/DaedalusScript.cc](src/DaedalusScript.cc)
- [src/DaedalusVm.cc](src/DaedalusVm.cc)

</details>



This page documents the Daedalus compiled script file format (`.DAT`) and the structure of the symbol table contained within it. For information about executing scripts using the virtual machine, see [Virtual Machine](#3.4.2). For information about integrating C++ code with scripts, see [C++ Integration](#3.4.3).

## File Structure Overview

Daedalus scripts are compiled into a binary `.DAT` file containing metadata, a symbol table, and executable bytecode. The file structure is parsed by the `DaedalusScript::load` method and consists of five main sections in sequential order.

**File Layout Diagram**

```mermaid
graph TB
    File["DAT File"]
    
    File --> Version["Version<br/>(1 byte)"]
    File --> SymCount["Symbol Count<br/>(4 bytes)"]
    File --> SortTable["Sort Table<br/>(symbol_count × 4 bytes)"]
    File --> Symbols["Symbol Definitions<br/>(variable length)"]
    File --> Text["Text Section<br/>(bytecode)"]
    
    SortTable --> SortDesc["Lexicographically sorted<br/>symbol indices"]
    
    Symbols --> Sym1["Symbol 1"]
    Symbols --> Sym2["Symbol 2"]
    Symbols --> SymN["Symbol N"]
    
    Sym1 --> SymStruct["Name, Type, Flags<br/>Debug Info, Value"]
    
    Text --> TextSize["Text Size<br/>(4 bytes)"]
    Text --> Bytecode["Instruction Bytecode<br/>(text_size bytes)"]
```

Sources: [src/DaedalusScript.cc:90-119]()

The file format parsing sequence:

| Offset | Field | Type | Description |
|--------|-------|------|-------------|
| 0x00 | Version | `uint8_t` | Script version identifier |
| 0x01 | Symbol Count | `uint32_t` | Total number of symbols |
| 0x05 | Sort Table | `uint32_t[]` | Indices sorted by symbol name (lexicographic) |
| Variable | Symbols | `Symbol[]` | Symbol definitions (count = Symbol Count) |
| Variable | Text Size | `uint32_t` | Size of bytecode section in bytes |
| Variable | Bytecode | `byte[]` | Instruction bytecode (size = Text Size) |

The sort table is skipped during parsing but provides efficient symbol lookup by name. The actual symbol lookup is performed using `_m_symbols_by_name`, a hash map populated during load.

Sources: [src/DaedalusScript.cc:91-118]()

## Symbol Structure

Each symbol in the script represents a variable, function, class, prototype, or instance. Symbols are loaded sequentially and stored in `_m_symbols` with lookup indices maintained in `_m_symbols_by_name` and `_m_symbols_by_address`.

**Symbol Binary Format**

```mermaid
graph LR
    subgraph "Symbol Header"
        NameFlag["Name Flag<br/>(4 bytes)"]
        Vary["Vary Field<br/>(4 bytes)"]
        Props["Properties<br/>(4 bytes)"]
    end
    
    subgraph "Debug Information"
        FileIdx["File Index<br/>(4 bytes, 19 bits)"]
        LineStart["Line Start<br/>(4 bytes, 19 bits)"]
        LineCount["Line Count<br/>(4 bytes, 19 bits)"]
        CharStart["Char Start<br/>(4 bytes, 24 bits)"]
        CharCount["Char Count<br/>(4 bytes, 24 bits)"]
    end
    
    subgraph "Value Storage"
        Value["Type-Specific Value<br/>(variable length)"]
    end
    
    subgraph "Parent"
        Parent["Parent Index<br/>(4 bytes)"]
    end
    
    NameFlag --> Vary
    Vary --> Props
    Props --> FileIdx
    FileIdx --> LineStart
    LineStart --> LineCount
    LineCount --> CharStart
    CharStart --> CharCount
    CharCount --> Value
    Value --> Parent
```

Sources: [src/DaedalusScript.cc:308-410]()

**Property Bit Packing**

The properties field is a 32-bit value with the following bit layout:

| Bits | Field | Description |
|------|-------|-------------|
| 0-11 | Count | Number of elements (0-4095) |
| 12-15 | Type | `DaedalusDataType` enum value |
| 16-21 | Flags | Symbol flags (CONST, RETURN, MEMBER, etc.) |
| 22-31 | Unused | Reserved |

```cpp
this->_m_count = (properties >> 0U) & 0xFFFU;                              // 12 bits
this->_m_type = static_cast<DaedalusDataType>((properties >> 12U) & 0xFU); // 4 bits
this->_m_flags = properties >> 16U & 0x3FU;                                // 6 bits
```

Sources: [src/DaedalusScript.cc:322-324]()

**Vary Field Interpretation**

The vary field is context-dependent based on symbol type:

| Symbol Type | Vary Field Contains |
|-------------|---------------------|
| MEMBER | `_m_member_offset` - Byte offset within instance |
| CLASS | `_m_class_size` - Total size of class in bytes |
| FUNCTION | `_m_return_type` - Return type as `DaedalusDataType` |
| Other | Not used |

Sources: [src/DaedalusScript.cc:326-332]()

**Symbol Name Encoding**

Symbol names are null-terminated strings. Compiler-generated symbols have names starting with `0xFF`, which is converted to `$` during load. Generated symbols are marked with `_m_generated = true`.

Sources: [src/DaedalusScript.cc:309-317]()

## Data Types and Storage

The `DaedalusDataType` enum defines eight fundamental types. Storage format varies by type and whether the symbol is a member or standalone variable.

**Data Type Enumeration**

| Value | Name | Description | Storage Type |
|-------|------|-------------|--------------|
| 0 | VOID | No value | N/A |
| 1 | FLOAT | 32-bit floating point | `float[]` |
| 2 | INT | 32-bit signed integer | `int32_t[]` |
| 3 | STRING | Windows-1252 encoded text | `std::string[]` |
| 4 | CLASS | Structure definition | Offset to class |
| 5 | FUNCTION | Function definition/pointer | Address or `int32_t[]` |
| 6 | PROTOTYPE | Prototype definition | Address |
| 7 | INSTANCE | Instance definition/reference | `shared_ptr<DaedalusInstance>` |

Sources: [include/zenkit/DaedalusScript.hh:22-41]()

**Value Storage by Type**

Non-member symbols store values directly in `_m_value`, a variant type:

```mermaid
graph TB
    Symbol["DaedalusSymbol"]
    
    Symbol --> Value["_m_value<br/>(variant)"]
    
    Value --> IntArray["unique_ptr<int32_t[]>"]
    Value --> FloatArray["unique_ptr<float[]>"]
    Value --> StringArray["unique_ptr<string[]>"]
    Value --> Instance["shared_ptr<DaedalusInstance>"]
    
    IntArray --> IntUse["INT, FUNCTION<br/>(non-const)"]
    FloatArray --> FloatUse["FLOAT"]
    StringArray --> StringUse["STRING"]
    Instance --> InstUse["INSTANCE"]
    
    Symbol --> ClassOff["_m_class_offset<br/>(CLASS)"]
    Symbol --> Address["_m_address<br/>(FUNCTION, PROTOTYPE,<br/>INSTANCE)"]
```

Sources: [src/DaedalusScript.cc:340-382](), [include/zenkit/DaedalusScript.hh:709-713]()

**Member Symbol Storage**

Member symbols store values within instance data. The `_m_member_offset` field indicates the byte offset from the instance start. Member access requires a context instance.

| Member Type | Offset Calculation |
|-------------|-------------------|
| FLOAT | `offset + index * sizeof(float)` |
| INT | `offset + index * sizeof(int32_t)` |
| STRING | `offset + index * sizeof(std::string)` (aligned) |

Member value access is performed via `get_member_ptr<T>()` template methods that validate instance type compatibility.

Sources: [include/zenkit/DaedalusScript.hh:686-704]()

## Symbol Flags

Flags are stored in bits 16-21 of the properties field and control symbol behavior during VM execution.

**Flag Definitions**

| Flag | Bit | Purpose |
|------|-----|---------|
| `CONST` | 16 | Symbol value is immutable |
| `RETURN` | 17 | Function has a return value |
| `MEMBER` | 18 | Symbol is a class member variable |
| `EXTERNAL` | 19 | Function is implemented in C++ |
| `MERGED` | 20 | Unused (purpose unknown) |
| `TRAP_ACCESS` | 22 | VM triggers callback on access |
| `FUNC_LOCALS` | 23 | Function saves local variables during recursion |

Sources: [include/zenkit/DaedalusScript.hh:55-71]()

**Flag Usage Examples**

- **CONST**: Prevents writes via `MOVI`, `MOVF`, `MOVS` instructions in the VM
- **RETURN**: Instructs VM to expect a value on stack after function execution
- **MEMBER**: Requires context instance for value access; uses `_m_member_offset`
- **EXTERNAL**: Routes `BE` opcode to registered C++ function callback
- **TRAP_ACCESS**: Invokes `_m_access_trap` callback before value access
- **FUNC_LOCALS**: Enables stack frame preservation for recursive function calls

Sources: [src/DaedalusVm.cc:458-495](), [include/zenkit/DaedalusScript.hh:568-612]()

## Instruction Format

Instructions are stored sequentially in the text section. Each instruction begins with a single opcode byte followed by optional parameter bytes. The `DaedalusInstruction::decode` method parses instructions from the bytecode stream.

**Instruction Structure**

```mermaid
graph LR
    Instr["DaedalusInstruction"]
    
    Instr --> Op["op: DaedalusOpcode<br/>(1 byte)"]
    Instr --> Size["size: uint8_t<br/>(total bytes)"]
    
    Instr --> Addr["address: uint32_t<br/>(optional 4 bytes)"]
    Instr --> Sym["symbol: uint32_t<br/>(optional 4 bytes)"]
    Instr --> Imm["immediate: int32_t<br/>(optional 4 bytes)"]
    Instr --> Idx["index: uint8_t<br/>(optional 1 byte)"]
    
    Op --> B["B, BZ, BL"]
    Op --> PUSHI["PUSHI"]
    Op --> BE["BE, PUSHV, PUSHVI, GMOVI"]
    Op --> PUSHVV["PUSHVV"]
    Op --> Other["ADD, SUB, MUL, ...<br/>(no parameters)"]
    
    B --> Addr
    PUSHI --> Imm
    BE --> Sym
    PUSHVV --> Sym
    PUSHVV --> Idx
```

Sources: [src/DaedalusScript.cc:55-88]()

**Opcode Parameter Table**

| Opcode(s) | Parameters | Size (bytes) | Description |
|-----------|------------|--------------|-------------|
| `ADD`, `SUB`, `MUL`, etc. | None | 1 | Stack operations |
| `PUSHI` | immediate (4) | 5 | Push integer constant |
| `B`, `BZ` | address (4) | 5 | Branch instructions |
| `BL` | address (4) | 5 | Call function at address |
| `BE` | symbol (4) | 5 | Call external function |
| `PUSHV`, `PUSHVI`, `GMOVI` | symbol (4) | 5 | Symbol reference operations |
| `PUSHVV` | symbol (4), index (1) | 6 | Push array element reference |

The `size` field is calculated during decode and represents the total instruction byte count including opcode and parameters.

Sources: [src/DaedalusScript.cc:55-88](), [include/zenkit/DaedalusScript.hh:84-266]()

## Symbol Lookup and Indexing

The `DaedalusScript` class maintains three symbol lookup structures populated during load:

**Symbol Lookup Structures**

```mermaid
graph TB
    Script["DaedalusScript"]
    
    Script --> Symbols["_m_symbols<br/>vector<DaedalusSymbol>"]
    Script --> ByName["_m_symbols_by_name<br/>unordered_map<string, uint32_t>"]
    Script --> ByAddr["_m_symbols_by_address<br/>unordered_map<uint32_t, uint32_t>"]
    
    Symbols --> IndexAccess["find_symbol_by_index()"]
    ByName --> NameAccess["find_symbol_by_name()"]
    ByAddr --> AddrAccess["find_symbol_by_address()"]
    
    NameAccess --> Upper["Name converted to uppercase"]
    
    ByAddr --> AddrCond["Only PROTOTYPE, INSTANCE,<br/>const FUNCTION"]
```

Sources: [src/DaedalusScript.cc:94-112]()

**Symbol Indexing Logic**

Only specific symbol types are indexed by address in `_m_symbols_by_address`:

- Symbols with type `PROTOTYPE`
- Symbols with type `INSTANCE`
- Symbols with type `FUNCTION` that are `const` and not `member`

This optimization allows fast lookup of callable functions and instantiable types during VM execution.

Sources: [src/DaedalusScript.cc:108-111]()

## Class Member Registration

C++ types can be bound to Daedalus classes by registering member offsets. The `register_member` template method validates type compatibility and calculates the byte offset of C++ struct members.

**Registration Process Flow**

```mermaid
graph TB
    Register["register_member<br/>(name, field)"]
    
    Register --> FindSym["find_symbol_by_name()"]
    FindSym --> Check["_check_member()"]
    
    Check --> ValidateMember["Verify is_member == true"]
    Check --> ValidateCount["Verify count matches array size"]
    Check --> FindParent["find_symbol_by_index(parent)"]
    
    FindParent --> RegisterClass["Set parent._m_registered_to<br/>= typeid(Class)"]
    FindParent --> ValidateType["Verify existing registration<br/>matches"]
    
    Check --> TypeCheck["Validate DaedalusDataType<br/>matches C++ type"]
    
    Register --> CalcOffset["Calculate member offset<br/>via pointer arithmetic"]
    CalcOffset --> Store["Set _m_member_offset<br/>Set _m_registered_to"]
```

Sources: [include/zenkit/DaedalusScript.hh:771-800](), [include/zenkit/DaedalusScript.hh:914-949]()

**Supported Registration Types**

| C++ Type | Daedalus Type | Validation |
|----------|---------------|------------|
| `std::string` | `STRING` | Exact match |
| `float` | `FLOAT` | Exact match |
| `int32_t` | `INT` or `FUNCTION` | Either accepted |
| Enum (4 bytes) | `INT` or `FUNCTION` | Either accepted |

Array members use the template specialization `register_member(name, field[N])` which validates that `N` matches `symbol.count()`.

Sources: [include/zenkit/DaedalusScript.hh:771-800]()

## Opaque Instance Storage

When a class is registered as opaque via `register_as_opaque()`, its instances are backed by `DaedalusOpaqueInstance` with dynamically allocated storage. This allows instantiation without defining a C++ class.

**Opaque Instance Structure**

```mermaid
graph TB
    Opaque["DaedalusOpaqueInstance"]
    
    Opaque --> Storage["_m_storage<br/>unique_ptr<uint8_t[]>"]
    Opaque --> Strings["_m_strings<br/>vector<string*>"]
    
    Storage --> Layout["Contiguous memory<br/>size = class_size"]
    
    Layout --> Floats["Float members<br/>(4 bytes each)"]
    Layout --> Ints["Int members<br/>(4 bytes each)"]
    Layout --> StringObjs["String members<br/>(sizeof(string), aligned)"]
    
    Strings --> StringPtrs["Pointers to string<br/>objects for cleanup"]
```

Sources: [src/DaedalusScript.cc:622-666]()

**Class Size Calculation**

The `_m_class_size` field stores the total byte size required for instance storage. During registration, member offsets are calculated with alignment:

1. Float and int members: 4-byte aligned, `offset += 4 * count`
2. String members: `alignof(std::string)` aligned, `offset += sizeof(std::string) * count`
3. Final class size includes all member padding

String pointers are tracked in `_m_strings` to ensure proper destructor invocation during cleanup.

Sources: [src/DaedalusScript.cc:229-267]()

---

