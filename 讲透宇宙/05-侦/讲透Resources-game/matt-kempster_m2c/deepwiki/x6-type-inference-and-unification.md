<!-- source: DeepWiki mcp.deepwiki.com · repo matt-kempster/m2c · extra page Type Inference and Unification · fetched 2026-11-16 -->

# Type Inference and Unification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m2c/types.py](m2c/types.py)
- [run_tests.py](run_tests.py)
- [tests/end_to_end/union_override/ctx.h](tests/end_to_end/union_override/ctx.h)
- [tests/end_to_end/union_override/test-flags.txt](tests/end_to_end/union_override/test-flags.txt)
- [tests/end_to_end/union_override/test-out.c](tests/end_to_end/union_override/test-out.c)
- [tests/end_to_end/union_override/test.s](tests/end_to_end/union_override/test.s)
- [tests/end_to_end/union_override_samesize/ctx.h](tests/end_to_end/union_override_samesize/ctx.h)
- [tests/end_to_end/union_override_samesize/test-flags.txt](tests/end_to_end/union_override_samesize/test-flags.txt)
- [tests/end_to_end/union_override_samesize/test-out.c](tests/end_to_end/union_override_samesize/test-out.c)
- [tests/end_to_end/union_override_samesize/test.s](tests/end_to_end/union_override_samesize/test.s)

</details>



## Purpose and Scope

This page describes m2c's type inference and unification system, which progressively refines type information during decompilation. The system uses a union-find data structure to track type equivalences and a constraint-based unification algorithm to merge compatible types.

For information about how types are initially parsed from C header files, see [Type Parsing from C Headers](#3.3.1). For the broader type system architecture, see [Type System](#3.3).

## Type Inference Overview

Type inference in m2c is a constraint-based system that starts with minimal type information and progressively refines it through multiple passes. Each operation on an expression (arithmetic, memory access, function call) adds constraints that narrow down the possible types.

```mermaid
flowchart TB
    Initial["Initial Type Assignment<br/>Type.any() or Type.any_reg()"]
    
    subgraph Constraints["Type Constraints from Operations"]
        ArithOp["Arithmetic Operations<br/>add/sub → intish<br/>fadd/fsub → floatish"]
        MemOp["Memory Operations<br/>lw → s32<br/>lbu → u8"]
        ShiftOp["Shift Operations<br/>logical shift → unsigned<br/>arithmetic shift → signed"]
        FuncCall["Function Calls<br/>Match parameter types<br/>from signature"]
    end
    
    Unify["Type.unify()<br/>Merge compatible types"]
    
    Representative["TypeData.get_representative()<br/>Follow union-find links"]
    
    Refined["Refined Type<br/>More specific kind/size/sign"]
    
    MultiPass["Multiple Passes<br/>--passes N"]
    
    Initial --> Constraints
    Constraints --> Unify
    Unify --> Representative
    Representative --> Refined
    Refined --> MultiPass
    MultiPass --> Constraints
    
    style Unify fill:#ffcccc,stroke:#333,stroke-width:2px
    style Representative fill:#ccffcc,stroke:#333,stroke-width:2px
```

**Sources:** [m2c/types.py:190-295]()

## Union-Find Data Structure

m2c uses a union-find (disjoint-set) data structure to efficiently track type equivalences. When two types are unified, they become permanently equal, sharing the same underlying `TypeData`.

### TypeData Structure

```mermaid
classDiagram
    class TypeData {
        +int kind
        +int likely_kind
        +int size_bits
        +TypeData uf_parent
        +int sign
        +Type ptr_to
        +FunctionSignature fn_sig
        +int array_dim
        +StructDeclaration struct
        +Enum enum
        +Set new_field_within
        +get_representative() TypeData
    }
    
    class Type {
        -TypeData _data
        +unify(Type other) bool
        +data() TypeData
        +is_float() bool
        +is_pointer() bool
        +is_int() bool
        +get_field(int offset) GetFieldResult
    }
    
    TypeData --> TypeData : uf_parent
    Type --> TypeData : _data
    
    note for TypeData "Union-Find Representative:\nFollows uf_parent links\nuntil reaching root"
```

**Sources:** [m2c/types.py:137-185](), [m2c/types.py:190-301]()

The `uf_parent` field implements path compression: when `get_representative()` is called, it follows parent links and updates all intermediate nodes to point directly to the root:

| Initial State | After get_representative() |
|---------------|---------------------------|
| TypeData A → B → C → D (root) | TypeData A → D (root) |
|  | TypeData B → D (root) |
|  | TypeData C → D (root) |

**Sources:** [m2c/types.py:171-184]()

## Type Unification Algorithm

The `Type.unify()` method attempts to merge two types by finding their common constraints. If successful, it updates one `TypeData` to be the parent of the other in the union-find structure.

### Unification Process Flow

```mermaid
flowchart TD
    Start["unify(self, other)"]
    
    GetReps["x = self.data()<br/>y = other.data()"]
    
    CheckSame{"x is y?"}
    SameReturn["return True"]
    
    CheckSeen{"x or y in seen?"}
    CycleReturn["return False<br/>(cycle detected)"]
    
    AddSeen["seen = seen | {x, y}"]
    
    CheckSize{"Size compatible?<br/>size_bits match or<br/>at least one is None"}
    SizeReturn["return False"]
    
    ComputeKind["kind = x.kind & y.kind<br/>likely_kind = x.likely_kind & y.likely_kind<br/>sign = x.sign & y.sign"]
    
    MergeFields["Merge fields:<br/>size_bits, ptr_to, fn_sig,<br/>array_dim, struct, enum"]
    
    ValidateKind{"kind == 0 or<br/>sign == 0?"}
    InvalidReturn["return False"]
    
    RecursiveUnify["Recursively unify:<br/>ptr_to types<br/>fn_sig signatures<br/>struct declarations"]
    
    RecursiveFail{"Recursive<br/>unify failed?"}
    RecFailReturn["return False"]
    
    UpdateX["Update x with merged values"]
    SetParent["y.uf_parent = x"]
    SuccessReturn["return True"]
    
    Start --> GetReps
    GetReps --> CheckSame
    CheckSame -->|Yes| SameReturn
    CheckSame -->|No| CheckSeen
    CheckSeen -->|Yes| CycleReturn
    CheckSeen -->|No| AddSeen
    AddSeen --> CheckSize
    CheckSize -->|No| SizeReturn
    CheckSize -->|Yes| ComputeKind
    ComputeKind --> MergeFields
    MergeFields --> ValidateKind
    ValidateKind -->|Yes| InvalidReturn
    ValidateKind -->|No| RecursiveUnify
    RecursiveUnify --> RecursiveFail
    RecursiveFail -->|Yes| RecFailReturn
    RecursiveFail -->|No| UpdateX
    UpdateX --> SetParent
    SetParent --> SuccessReturn
```

**Sources:** [m2c/types.py:204-295]()

### Type Kind Constraints

The `kind` field uses bit flags to represent possible type categories. Unification computes the bitwise AND to find compatible kinds:

| TypeData Field | Possible Values | Description |
|----------------|-----------------|-------------|
| `kind` | `K_INT`, `K_PTR`, `K_FLOAT`, `K_FN`, `K_VOID`, `K_ARRAY`, `K_STRUCT` | Allowed type categories |
| `likely_kind` | Subset of `kind` | Preferred type categories based on usage |
| `sign` | `SIGNED`, `UNSIGNED`, `ANY_SIGN` | Signedness for integer types |
| `size_bits` | `8`, `16`, `32`, `64`, `128`, or `None` | Type size in bits |

**Sources:** [m2c/types.py:139-153]()

### Unification Examples

```python
# Example 1: Unifying any_reg() with s32()
Type.any_reg()    # kind=K_ANYREG (int|ptr|float), size=None
Type.s32()        # kind=K_INT, size=32, sign=SIGNED
# Result: kind=K_INT, size=32, sign=SIGNED

# Example 2: Incompatible unification
Type.u32()        # kind=K_INT, size=32, sign=UNSIGNED
Type.s16()        # kind=K_INT, size=16, sign=SIGNED
# Result: False (size mismatch)

# Example 3: Pointer type refinement
Type.ptr()                    # kind=K_PTR, ptr_to=None
Type.ptr(Type.s32())         # kind=K_PTR, ptr_to=s32
# Result: kind=K_PTR, ptr_to=s32
```

**Sources:** [m2c/types.py:204-295](), [m2c/types.py:838-940]()

## Type Refinement During Decompilation

Types are refined iteratively as the decompiler processes instructions and expressions. Each operation provides additional constraints that narrow the type.

### Refinement Through Instructions

```mermaid
flowchart LR
    subgraph "Register v0"
        R1["Type.any_reg()"]
        R2["Type.intish()"]
        R3["Type.s32()"]
    end
    
    Load["lw v0, 0(a0)<br/>(load word)"]
    Add["add v0, v0, 1<br/>(integer add)"]
    
    R1 --> Load
    Load --> R2
    R2 --> Add
    Add --> R3
```

**Sources:** [m2c/types.py:154-169]()

### Multi-Pass Refinement

The `--passes` flag enables multiple decompilation passes. Later passes benefit from type information gathered in earlier passes, leading to better struct field resolution and more accurate type annotations.

| Pass | Type Information | Field Resolution |
|------|------------------|------------------|
| Pass 1 | Minimal (from context headers) | Generic offsets like `struct->unk_4` |
| Pass 2 | Constraints from Pass 1 operations | Some fields resolved based on size/usage |
| Pass 3+ | Accumulated constraints | Most fields correctly identified |

**Sources:** Implied by the testing infrastructure in [run_tests.py:1-507]()

## Struct Field Access and Type Inference

When accessing memory through a pointer, m2c uses type inference to resolve struct fields and infer pointer target types.

### Field Resolution Algorithm

```mermaid
flowchart TD
    Start["get_deref_field(offset, target_size)"]
    
    GetTarget["target = self.get_pointer_target()"]
    CheckTarget{"target != None?"}
    NoTarget["return (None, Type.any(), 0)"]
    
    ComputeIndex["array_index = offset // target.size<br/>field_offset = offset % target.size"]
    
    CallGetField["target.get_field(field_offset,<br/>target_size, exact)"]
    
    CheckPath{"field_path != None?"}
    NoPath["return (None, Type.any(), 0)"]
    
    PrependIndex["field_path.insert(0, array_index)"]
    Return["return (field_path, field_type,<br/>remaining_offset)"]
    
    Start --> GetTarget
    GetTarget --> CheckTarget
    CheckTarget -->|No| NoTarget
    CheckTarget -->|Yes| ComputeIndex
    ComputeIndex --> CallGetField
    CallGetField --> CheckPath
    CheckPath -->|No| NoPath
    CheckPath -->|Yes| PrependIndex
    PrependIndex --> Return
```

**Sources:** [m2c/types.py:562-604]()

### Field Lookup in Structs

The `get_field()` method recursively searches for fields at a given offset within a struct:

1. **Array access:** Divides offset by element size to compute array index
2. **Union handling:** Uses `union_field_overrides` to disambiguate fields
3. **Nested structs:** Recursively searches within struct fields
4. **Unknown fields:** Inserts new fields like `unk_0x4` when exact match not found

**Sources:** [m2c/types.py:436-560]()

### Field Path Representation

Access paths use `AccessPath = List[Union[str, int]]` to represent field chains:

| C Expression | Access Path | Description |
|--------------|-------------|-------------|
| `obj.field` | `["field"]` | Direct field access |
| `obj.arr[3]` | `["arr", 3]` | Array element access |
| `obj.nested.field` | `["nested", "field"]` | Nested struct access |
| `ptr->arr[0].field` | `[0, "arr", 0, "field"]` | Pointer dereference + nested access |

**Sources:** [m2c/types.py:26-28]()

## Union Field Disambiguation

When a union has multiple fields of the same size, m2c cannot automatically determine which field is being accessed. The `--union-field` flag allows manual disambiguation.

### Union Override Mechanism

```mermaid
graph TD
    Load["Memory Load Operation"]
    
    CheckType["Type is struct with union?"]
    
    GetFields["Get fields at offset<br/>fields_containing_offset()"]
    
    CheckOverride{"union_field_override<br/>specified?"}
    
    FilterFields["Filter to only<br/>override field"]
    
    AllFields["Use all fields"]
    
    SelectField["Select field based on:<br/>1. Exact size match<br/>2. First available"]
    
    Load --> CheckType
    CheckType --> GetFields
    GetFields --> CheckOverride
    CheckOverride -->|Yes| FilterFields
    CheckOverride -->|No| AllFields
    FilterFields --> SelectField
    AllFields --> SelectField
```

**Sources:** [m2c/types.py:508-513](), [m2c/types.py:32-47]()

### Union Override Example

Given this context:

```c
union TestUnion {
    float float_field;    // 4 bytes
    void *ptr_field;      // 4 bytes  
    int int_field;        // 4 bytes
};

struct TestStruct {
    union TestUnion data;
};
```

Without `--union-field`, m2c cannot determine which field is accessed:

```assembly
lw $v0, 0($a0)    # Load from struct->data (offset 0)
```

Using `--union-field TestUnion:int_field` tells m2c to prefer `int_field`:

```c
s32 test(struct TestStruct *arg0) {
    return arg0->data.int_field;  // Not float_field or ptr_field
}
```

**Sources:** [tests/end_to_end/union_override/ctx.h:1-16](), [tests/end_to_end/union_override/test-flags.txt:1](), [tests/end_to_end/union_override/test-out.c:1-8]()

### Union Override Format

The `TypePool.union_field_overrides` dictionary maps union names to preferred field names:

```python
union_field_overrides: Dict[str, str] = {
    "TestUnion": "int_field",
    "SameSizeUnion": "ints"
}
```

This is populated from the `--union-field` command-line flags in the format:
```
--union-field UnionName:field_name
```

**Sources:** [m2c/types.py:46](), [tests/end_to_end/union_override_samesize/test-flags.txt:1]()

## Type Inference Limitations

The constraint-based type inference system has several limitations:

1. **Recursive structures:** The unification algorithm prevents recursive type definitions by tracking `new_field_within` and rejecting circular dependencies
2. **Bitfield access:** Fields using bitfields cannot be automatically inferred and are skipped during field resolution
3. **Unknown struct sizes:** Incomplete struct types cannot be used as function parameters or in certain operations
4. **Union ambiguity:** Same-size union fields require manual disambiguation via `--union-field`

**Sources:** [m2c/types.py:280-283](), [m2c/types.py:496-497](), [m2c/types.py:356-362]()

---

