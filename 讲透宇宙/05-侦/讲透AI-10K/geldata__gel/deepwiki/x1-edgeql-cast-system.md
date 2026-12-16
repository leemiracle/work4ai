<!-- source: DeepWiki mcp.deepwiki.com · repo geldata/gel · extra page EdgeQL Cast System · fetched 2026-11-19 -->

# EdgeQL Cast System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [edb/edgeql/compiler/casts.py](edb/edgeql/compiler/casts.py)
- [edb/lib/cal.edgeql](edb/lib/cal.edgeql)
- [edb/lib/std/20-genericfuncs.edgeql](edb/lib/std/20-genericfuncs.edgeql)
- [edb/lib/std/25-booloperators.edgeql](edb/lib/std/25-booloperators.edgeql)
- [edb/lib/std/25-numoperators.edgeql](edb/lib/std/25-numoperators.edgeql)
- [edb/lib/std/30-arrayfuncs.edgeql](edb/lib/std/30-arrayfuncs.edgeql)
- [edb/lib/std/30-bytesfuncs.edgeql](edb/lib/std/30-bytesfuncs.edgeql)
- [edb/lib/std/30-datetimefuncs.edgeql](edb/lib/std/30-datetimefuncs.edgeql)
- [edb/lib/std/30-jsonfuncs.edgeql](edb/lib/std/30-jsonfuncs.edgeql)
- [edb/lib/std/30-strfuncs.edgeql](edb/lib/std/30-strfuncs.edgeql)
- [edb/lib/std/30-uuidfuncs.edgeql](edb/lib/std/30-uuidfuncs.edgeql)
- [edb/lib/std/31-rangefuncs.edgeql](edb/lib/std/31-rangefuncs.edgeql)
- [edb/lib/std/70-converters.edgeql](edb/lib/std/70-converters.edgeql)
- [edb/server/compiler/errormech.py](edb/server/compiler/errormech.py)
- [edb/server/pgcon/errors.py](edb/server/pgcon/errors.py)
- [tests/test_edgeql_calls.py](tests/test_edgeql_calls.py)
- [tests/test_edgeql_casts.py](tests/test_edgeql_casts.py)
- [tests/test_edgeql_json.py](tests/test_edgeql_json.py)

</details>



The EdgeQL Cast System is responsible for converting values between different types in EdgeDB. This document explains how type casting works in EdgeQL, including the architecture, various casting mechanisms, and implementation details. For information about the EdgeQL expression system in general, see [EdgeQL Syntax and Expressions](#4.1.1).

## Overview

EdgeDB's cast system enables conversion between compatible data types using the `<type>value` syntax. The cast system implements both explicit user-requested type conversions and implicit conversions needed during query processing.

Key characteristics of the EdgeQL cast system:

- Type safety: Prevents invalid conversions between incompatible types
- Symmetry: Many casts are symmetric (if X can be cast to Y, Y can often be cast to X)
- Lossless vs. lossy casts: Some conversions are lossless (preserve all information), while others may lose precision
- Special handling for composite types (arrays, tuples) and JSON

Sources: [edb/edgeql/compiler/casts.py:19-67](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:19-67)

## Cast System Architecture

The cast system is integrated into the EdgeQL compiler infrastructure and works alongside the query processing pipeline. When a cast expression is encountered, the compiler resolves the appropriate cast implementation based on the source and target types.

```mermaid
flowchart TD
    subgraph "EdgeQL Query"
        CastExpr["Cast Expression <target_type>expr"]
    end
    
    subgraph "Compiler"
        TypeCheck["Type Checker"]
        CastResolver["Cast Resolver"]
        IRGen["IR Generator"]
    end
    
    subgraph "Backend"
        PGCodeGen["PostgreSQL Code Generation"]
        SQLCast["SQL CAST"]
        SQLFunc["SQL Function Call"]
    end
    
    CastExpr --> TypeCheck
    TypeCheck --> CastResolver
    CastResolver -- "Find appropriate cast" --> IRGen
    IRGen -- "Generate IR with TypeCast node" --> PGCodeGen
    PGCodeGen --> SQLCast
    PGCodeGen --> SQLFunc
```

Sources: [edb/edgeql/compiler/casts.py:67-174](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:67-174)

## Types of Casts

### Inheritance Casts

When the source and target types have an inheritance relationship, EdgeDB can perform an inheritance cast. These casts are generally simpler and more efficient.

```mermaid
flowchart TD
    subgraph "Inheritance Cast Examples"
        int16["int16"] --> int32["int32"]
        int32 --> int64["int64"]
        float32["float32"] --> float64["float64"]
        array_int16["array<int16>"] --> array_int32["array<int32>"]
    end
```

The implementation uses the `_inheritance_cast_to_ir` function which generates an IR representation for the cast operation. These casts typically use direct SQL casting in the backend.

Sources: [edb/edgeql/compiler/casts.py:256-274](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:256-274), [edb/edgeql/compiler/casts.py:460-484](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:460-484)

### Explicit Casts

Explicit casts are explicitly defined conversions between types that aren't in an inheritance relationship. These are registered in the schema and found using polymorphic resolution.

```mermaid
flowchart TD
    subgraph "Explicit Cast Examples"
        str["str"] --> int64["int64"]
        int64 --> str
        str --> bool["bool"]
        bool --> str
        json["json"] --> array["array<anytype>"]
    end
```

Explicit casts use the `_compile_cast` function and require a matching `Cast` object in the schema.

Sources: [edb/edgeql/compiler/casts.py:408-430](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:408-430), [edb/edgeql/compiler/casts.py:593-637](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:593-637)

### Special Case Casts

Several special case casts have custom handling:

1. **JSON Casts** - JSON can be cast to and from various types with special handling
2. **Array Casts** - Require element-wise casting for each array element
3. **Tuple Casts** - Need to handle each tuple element separately
4. **Range/MultiRange Casts** - Special considerations for range types

```mermaid
flowchart TD
    subgraph "Special Casts"
        json["json"] --> tuple["tuple<...>"]
        json --> array["array<...>"]
        json --> range["range<...>"]
        array_a["array<typeA>"] --> array_b["array<typeB>"]
    end
```

Sources: [edb/edgeql/compiler/casts.py:175-255](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:175-255), [edb/edgeql/compiler/casts.py:275-372](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:275-372)

## Cast Resolution Process

When a cast is requested, the system follows these steps to resolve it:

1. Check for trivial cases (casting to the same type, empty sets)
2. Handle special cases (UUID to object types, array literals, etc.)
3. Check for inheritance relationship (supertype or subtype)
4. Look for explicit cast definitions
5. Generate appropriate IR for the cast

```mermaid
flowchart TD
    Start["Cast Request: <target>value"] --> SameType{"Same Type?"}
    SameType -- "Yes" --> NoOp["Return original value"]
    SameType -- "No" --> EmptySet{"Empty Set?"}
    EmptySet -- "Yes" --> EmptyTarget["New empty set of target type"]
    EmptySet -- "No" --> Special{"Special Case?"}
    Special -- "Yes" --> SpecialCast["Handle special case"]
    Special -- "No" --> Inheritance{"Inheritance Relationship?"}
    Inheritance -- "Yes" --> InheritanceCast["Inheritance cast"]
    Inheritance -- "No" --> ExplicitCast{"Explicit Cast Available?"}
    ExplicitCast -- "Yes" --> CompileCast["Compile explicit cast"]
    ExplicitCast -- "No" --> Error["Error: Cannot cast"]
```

The cast resolution process is primarily implemented in the `compile_cast` function, with support from helpers like `_find_cast` for finding explicit casts.

Sources: [edb/edgeql/compiler/casts.py:67-150](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:67-150), [edb/edgeql/compiler/casts.py:593-637](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:593-637)

## Cast Registry and Polymorphic Resolution

EdgeQL uses a polymorphic resolution system to find the appropriate cast when multiple options exist. This is similar to function overload resolution.

```mermaid
classDiagram
    class Cast {
        from_type: Type
        to_type: Type
        sql_function: Optional[str]
        sql_cast: bool
        sql_expr: bool
    }
    
    class CastCallableWrapper {
        cast: Cast
        has_inlined_defaults()
        get_params()
        get_return_type()
        get_return_typemod()
    }
    
    class ParameterDesc {
        num: int
        name: str
        type: Type
        typemod: TypeModifier
        kind: ParameterKind
    }
    
    Cast -- CastCallableWrapper
    CastCallableWrapper -- ParameterDesc
```

The `CastCallableWrapper` adapts casts to the function-like interface expected by the polymorphic resolution system, allowing cast resolution to reuse the function resolution machinery.

Sources: [edb/edgeql/compiler/casts.py:486-592](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:486-592)

## Cast Behavior and Semantics

### Idempotence

Casting a value to its own type is idempotent (has no effect):

```edgeql
SELECT <int64><int64>42 = 42;  # true
```

Sources: [tests/test_edgeql_casts.py:194-301](https://github.com/geldata/gel/blob/master/tests/test_edgeql_casts.py:194-301)

### Lossless vs. Lossy Casts

Some casts preserve all information, while others may lose precision:

| Source Type | Target Type | Lossless? | Notes |
|-------------|-------------|-----------|-------|
| `int16` | `int32` | Yes | Smaller integer to larger |
| `int64` | `int32` | No | Potential overflow |
| `float64` | `int64` | No | Loses fractional part |
| Any scalar | `str` | Yes | String representation |
| `str` | Any scalar | Conditional | Only if string follows required format |

Sources: [tests/test_edgeql_casts.py:30-48](https://github.com/geldata/gel/blob/master/tests/test_edgeql_casts.py:30-48)

### Special Case: JSON Casting

JSON casting has particularly complex rules due to the flexible nature of JSON:

1. Casting FROM JSON to other types:
   - Can cast to scalars if JSON value has appropriate type
   - Can cast to arrays and tuples with recursive casting of elements
   - NULL JSON value becomes empty set in target type

2. Casting TO JSON:
   - All scalar types can be represented in JSON
   - Composite types (arrays, tuples) become JSON arrays/objects
   - Objects can be cast to JSON with their full shape

```mermaid
flowchart TD
    subgraph "JSON Casting"
        json_to_scalar["json -> scalar"]
        json_to_array["json -> array<T>"]
        json_to_tuple["json -> tuple<T1, T2, ...>"]
        
        scalar_to_json["scalar -> json"]
        array_to_json["array<T> -> json"]
        tuple_to_json["tuple<T1, T2, ...> -> json"]
        object_to_json["object -> json"]
    end
    
    json_to_scalar --> ValidateType["Validate JSON type"]
    json_to_array --> ArrayConversion["Convert JSON array elements"]
    json_to_tuple --> ExtractFields["Extract JSON object fields"]
    
    scalar_to_json --> SimpleConversion["Simple JSON conversion"]
    array_to_json --> ConvertElements["Convert array elements to JSON"]
    tuple_to_json --> CreateJSONObject["Create JSON object"]
    object_to_json --> Serialize["Serialize object shape"]
```

Sources: [edb/edgeql/compiler/casts.py:275-347](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:275-347), [edb/lib/std/30-jsonfuncs.edgeql:289-473](https://github.com/geldata/gel/blob/master/edb/lib/std/30-jsonfuncs.edgeql:289-473), [tests/test_edgeql_json.py:38-147](https://github.com/geldata/gel/blob/master/tests/test_edgeql_json.py:38-147)

## Error Handling

The cast system includes detailed error handling to provide meaningful feedback when casts fail:

1. Incompatible types: When no cast exists between source and target types
2. Invalid values: When the value isn't valid for the target type
3. Out of range errors: When numeric values exceed the target type's range
4. Format errors: When string values don't match expected format

Error messages provide context about what went wrong and sometimes hints on how to fix the issue.

```mermaid
flowchart TD
    CastAttempt["Cast Attempt"] --> ValidCast{"Valid Cast?"}
    ValidCast -- "No" --> IncompatibleTypes["Error: Cannot cast between types"]
    ValidCast -- "Yes" --> ValidValue{"Valid Value?"}
    ValidValue -- "No" --> InvalidValue["Error: Invalid value for target type"]
    ValidValue -- "Yes" --> InRange{"In Range?"}
    InRange -- "No" --> RangeError["Error: Value out of range"]
    InRange -- "Yes" --> Success["Successful Cast"]
```

Sources: [edb/edgeql/compiler/casts.py:408-430](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:408-430), [edb/server/compiler/errormech.py:432-540](https://github.com/geldata/gel/blob/master/edb/server/compiler/errormech.py:432-540)

## Implementation Details

### IR Generation

Cast operations generate `TypeCast` nodes in the IR (Intermediate Representation):

```mermaid
classDiagram
    class TypeCast {
        expr: Set
        from_type: TypeRef
        to_type: TypeRef
        cardinality_mod: Optional[CardinalityModifier]
        cast_name: Optional[str]
        sql_function: Optional[str]
        sql_cast: bool
        sql_expr: bool
    }
```

This IR node is later compiled to SQL expressions, either as SQL CAST operations or function calls, depending on the cast definition.

Sources: [edb/edgeql/compiler/casts.py:431-459](https://github.com/geldata/gel/blob/master/edb/edgeql/compiler/casts.py:431-459)

### Cast Registration in Schema

Casts are registered in the schema using `CREATE CAST` declarations. These definitions specify:

1. Source and target types
2. Implementation method (SQL function, SQL cast, or custom SQL expression)
3. Volatility (whether the cast gives the same result for the same input)
4. Additional properties like return value handling

For example, the cast from `array<anytype>` to `json` is defined in the standard library:

```edgeql
CREATE CAST FROM array<anytype> TO std::json {
    SET volatility := 'Stable';
    USING SQL FUNCTION 'to_jsonb';
};
```

Sources: [edb/lib/std/30-jsonfuncs.edgeql:289-304](https://github.com/geldata/gel/blob/master/edb/lib/std/30-jsonfuncs.edgeql:289-304)

## Conclusion

The EdgeQL Cast System provides a robust framework for type conversions in EdgeDB queries. It balances type safety with flexibility, offering explicit casting capabilities while preventing unsafe conversions. The system intelligently handles complex cases like JSON, arrays, and tuples, and provides clear error messages when casts cannot be performed.

Understanding the cast system is essential for writing effective EdgeQL queries, especially when working with heterogeneous data or when precise type control is required.

---

