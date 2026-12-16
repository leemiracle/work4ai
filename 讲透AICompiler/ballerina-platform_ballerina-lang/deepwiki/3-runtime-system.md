<!-- source: DeepWiki mcp.deepwiki.com · repo ballerina-platform/ballerina-lang · page 3 Runtime System · fetched 2026-11-17 -->

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/creators/TypeCreator.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/creators/TypeCreator.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/HandleType.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/HandleType.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/Type.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/Type.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/semtype/Core.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/semtype/Core.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/semtype/ShapeAnalyzer.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/semtype/ShapeAnalyzer.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/JsonUtils.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/JsonUtils.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/StringUtils.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/StringUtils.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/TypeUtils.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/TypeUtils.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/ValueUtils.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/ValueUtils.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BFutureType.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BFutureType.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BHandleType.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BHandleType.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BType.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BType.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BTypeReferenceType.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BTypeReferenceType.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BTypedescType.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BTypedescType.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/SimpleTypeCheckFlyweightStore.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/SimpleTypeCheckFlyweightStore.java)
- [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/TypeWithShape.java](bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/TypeWithShape.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BConstantSymbol.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/semantics/model/symbols/BConstantSymbol.java)
- [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/CloneWithType.java](langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/CloneWithType.java)
- [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/EnsureType.java](langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/EnsureType.java)
- [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromBalString.java](langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromBalString.java)
- [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonDecimalString.java](langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonDecimalString.java)
- [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonFloatString.java](langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonFloatString.java)
- [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonString.java](langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonString.java)
- [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonStringWithType.java](langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonStringWithType.java)
- [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonWithType.java](langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonWithType.java)
- [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/ToJson.java](langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/ToJson.java)
- [langlib/langlib-test/src/test/java/org/ballerinalang/langlib/test/LangLibValueTest.java](langlib/langlib-test/src/test/java/org/ballerinalang/langlib/test/LangLibValueTest.java)
- [langlib/langlib-test/src/test/resources/test-src/valuelib_fromBalString_test.bal](langlib/langlib-test/src/test/resources/test-src/valuelib_fromBalString_test.bal)
- [langlib/langlib-test/src/test/resources/test-src/valuelib_fromJson_test.bal](langlib/langlib-test/src/test/resources/test-src/valuelib_fromJson_test.bal)
- [langlib/langlib-test/src/test/resources/test-src/valuelib_test.bal](langlib/langlib-test/src/test/resources/test-src/valuelib_test.bal)
- [langlib/langlib-test/src/test/resources/test-src/valuelib_test_negative.bal](langlib/langlib-test/src/test/resources/test-src/valuelib_test_negative.bal)
- [langlib/langlib-test/src/test/resources/test-src/valuelib_toBalString_test.bal](langlib/langlib-test/src/test/resources/test-src/valuelib_toBalString_test.bal)
- [misc/testerina/LICENSE](misc/testerina/LICENSE)
- [misc/testerina/modules/testerina-core/src/main/java/Builder.java](misc/testerina/modules/testerina-core/src/main/java/Builder.java)
- [misc/testerina/modules/testerina-core/src/main/java/org/ballerinalang/testerina/natives/Executor.java](misc/testerina/modules/testerina-core/src/main/java/org/ballerinalang/testerina/natives/Executor.java)
- [tests/jballerina-unit-test/src/test/java/org/ballerinalang/nativeimpl/jvm/runtime/api/tests/JsonValues.java](tests/jballerina-unit-test/src/test/java/org/ballerinalang/nativeimpl/jvm/runtime/api/tests/JsonValues.java)
- [tests/jballerina-unit-test/src/test/java/org/ballerinalang/nativeimpl/jvm/runtime/api/tests/Stream.java](tests/jballerina-unit-test/src/test/java/org/ballerinalang/nativeimpl/jvm/runtime/api/tests/Stream.java)
- [tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/bala/types/UnionTypeWithNullLiteralBalaTest.java](tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/bala/types/UnionTypeWithNullLiteralBalaTest.java)
- [tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/types/any/BAnyTypeSuccessScenariosTest.java](tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/types/any/BAnyTypeSuccessScenariosTest.java)
- [tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/types/json/BJSONValueTest.java](tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/types/json/BJSONValueTest.java)
- [tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/types/json/JSONLibraryTest.java](tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/types/json/JSONLibraryTest.java)
- [tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/types/json/JSONTest.java](tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/types/json/JSONTest.java)
- [tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/types/string/StringUtilsTest.java](tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/types/string/StringUtilsTest.java)
- [tests/jballerina-unit-test/src/test/resources/test-src/bala/test_bala/types/union_type_with_null_literal_test.bal](tests/jballerina-unit-test/src/test/resources/test-src/bala/test_bala/types/union_type_with_null_literal_test.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/bala/test_bala/types/union_type_with_null_literal_test_negative.bal](tests/jballerina-unit-test/src/test/resources/test-src/bala/test_bala/types/union_type_with_null_literal_test_negative.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/bala/test_projects/test-union-type-with-null-literal/test_type.bal](tests/jballerina-unit-test/src/test/resources/test-src/bala/test_projects/test-union-type-with-null-literal/test_type.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/expressions/template-expr.bal](tests/jballerina-unit-test/src/test/resources/test-src/expressions/template-expr.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/json/Ballerina.toml](tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/json/Ballerina.toml)
- [tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/json/main.bal](tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/json/main.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/stream/largeJsonString.bal](tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/stream/largeJsonString.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/stream/main.bal](tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/stream/main.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/utils/Ballerina.toml](tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/utils/Ballerina.toml)
- [tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/utils/main.bal](tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/utils/main.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/utils/modules/jsons/jsons.bal](tests/jballerina-unit-test/src/test/resources/test-src/runtime/api/utils/modules/jsons/jsons.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/types/jsontype/json-test.bal](tests/jballerina-unit-test/src/test/resources/test-src/types/jsontype/json-test.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/types/jsontype/json-value-negative.bal](tests/jballerina-unit-test/src/test/resources/test-src/types/jsontype/json-value-negative.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/types/jsontype/json-value.bal](tests/jballerina-unit-test/src/test/resources/test-src/types/jsontype/json-value.bal)
- [tests/jballerina-unit-test/src/test/resources/test-src/types/string/string-utils.bal](tests/jballerina-unit-test/src/test/resources/test-src/types/string/string-utils.bal)

</details>



The Ballerina Runtime System provides the execution environment for Ballerina programs. It is responsible for managing the Ballerina Virtual Machine (BVM), executing code, performing runtime type checking, handling value conversions, and providing essential utilities for working with Ballerina values. This page explains the core components of the runtime system and how they interact to execute Ballerina code efficiently.

## Overview

The Ballerina Runtime System implements the dynamic behavior of the language at runtime, providing facilities to execute code, check types, and manipulate values. It sits between the compiled bytecode produced by the [Compiler Pipeline](#2) and the actual execution of the program.

```mermaid
graph TD
    subgraph "Ballerina Runtime System"
        BVM["Ballerina Virtual Machine"]
        TC["TypeChecker"]
        TCon["TypeConverter"]
        VU["Value Utilities"]
        JU["JSON Utilities"]
        SU["String Utilities"]
        TS["Type System"]
    end
    
    Bytecode --> BVM
    BVM --> TC
    BVM --> TCon
    BVM --> VU
    BVM --> JU
    BVM --> SU
    TC --> TS
    TCon --> TS
```

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java](), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java](), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/JsonUtils.java](), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/StringUtils.java](), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/ValueUtils.java]()

## Type System

Ballerina's runtime type system is rich and comprehensive, supporting a variety of types including primitive types, structured types, and special types like unions and intersections. The type system is based on a hierarchical structure with `BType` as the base class.

```mermaid
classDiagram
    class Type {
        <<interface>>
        +getTag() int
        +getZeroValue() Object
        +getEmptyValue() Object
        +getName() String
        +getPackage() Module
        +isNilable() boolean
        +getBasicType() BasicTypeBitSet
    }
    
    class BType {
        #String typeName
        #Module pkg
        #Class valueClass
        +getReferredType() Type
        +getImpliedType() Type
    }
    
    class PredefinedTypes {
        <<static>>
        +TYPE_ANY
        +TYPE_ANYDATA
        +TYPE_INT
        +TYPE_FLOAT
        +TYPE_DECIMAL
        +TYPE_STRING
        +TYPE_BOOLEAN
        +TYPE_BYTE
        +TYPE_JSON
        +TYPE_XML
        +TYPE_NULL
    }
    
    Type <|-- BType
    BType <|-- BArrayType
    BType <|-- BMapType
    BType <|-- BRecordType
    BType <|-- BObjectType
    BType <|-- BUnionType
    BType <|-- BIntersectionType
    BType <|-- BTupleType
    BType <|-- BTypedescType
    BType <|-- BFutureType
    BType <|-- BTableType
```

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/Type.java](), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BType.java](), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/creators/TypeCreator.java]()

Each type in Ballerina has a unique tag that identifies its kind. These tags are defined in the `TypeTags` class and are used throughout the runtime system for type-based operations.

The type system also includes semantic types (`SemType`) that provide more detailed type information for complex types. These are used extensively in the type checker for accurate type checking.

## Type Checking

The `TypeChecker` class is the heart of runtime type checking in Ballerina. It provides methods to check if values conform to types, compare values, and determine value types.

```mermaid
flowchart TD
    A["Value"] --> B["TypeChecker.checkIsType()"]
    B --> C{"Belongs to\nBasic Type?"}
    C -->|No| D["false"]
    C -->|Yes| E["Check with SemType"]
    E --> F{"Is Subtype?"}
    F -->|Yes| G["true"]
    F -->|No| H{"Can optimize\nInherent Check?"}
    H -->|Yes| D
    H -->|No| I["Check with\nInherent Type"]
    I --> J{"Is Subtype?"}
    J -->|Yes| G
    J -->|No| D
```

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:263-270](), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeChecker.java:304-309]()

Key methods in the `TypeChecker` class include:

1. `checkIsType(Object sourceVal, Type targetType)` - Checks if a value belongs to a given type
2. `checkIsLikeType(Object sourceValue, Type targetType)` - Checks if a value has the same shape as a given type
3. `isEqual(Object lhsValue, Object rhsValue)` - Checks if two values are equal
4. `isReferenceEqual(Object lhsValue, Object rhsValue)` - Checks if two values are reference equal
5. `getType(Object value)` - Gets the type of a value

The type checker uses an optimization technique that first checks basic type compatibility before performing more expensive checks. It maintains caches to improve performance for frequently checked types.

## Value Conversion

The `TypeConverter` class handles converting values between different types in Ballerina. It works closely with the type checker to ensure that conversions are valid.

```mermaid
flowchart TD
    A["Source Value"] --> B["TypeConverter.convertValues()"]
    B --> C{"Target Type?"}
    C -->|int| D["anyToInt()"]
    C -->|float| E["anyToFloat()"]
    C -->|decimal| F["anyToDecimal()"]
    C -->|string| G["anyToString()"]
    C -->|boolean| H["anyToBoolean()"]
    C -->|byte| I["anyToByte()"]
    C -->|other| J["Error"]
    
    D --> K["Converted Value"]
    E --> K
    F --> K
    G --> K
    H --> K
    I --> K
```

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/TypeConverter.java:117-141]()

The conversion process takes into account numeric conversions (e.g., int to float), type widening, and special conversions like XML to string. The `TypeConverter` also handles casting (preserving the original value when type compatible) as opposed to conversion (changing the representation).

The lang.value module provides higher-level functions that use the `TypeConverter`:

1. `cloneWithType` - Clones a value with a specific type
2. `fromJsonWithType` - Converts JSON to a value with a specific type
3. `toJson` - Converts a value to JSON

Sources: [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/CloneWithType.java](), [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/FromJsonWithType.java](), [langlib/lang.value/src/main/java/org/ballerinalang/langlib/value/ToJson.java]()

## JSON Handling

The Ballerina Runtime provides robust support for working with JSON data through the `JsonUtils` class. This class offers methods for parsing JSON from various sources and converting between JSON and Ballerina values.

```mermaid
flowchart TD
    A["JSON String"] --> B["JsonUtils.parse()"]
    B --> C["JSON Value"]
    
    D["Ballerina Value"] --> E["JsonUtils.convertToJson()"]
    E --> F["JSON Value"]
    
    G["JSON Value"] --> H["JsonUtils.fromJsonWithType()"]
    H --> I["Typed Ballerina Value"]
```

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/JsonUtils.java]()

The JSON handling in Ballerina is type-aware. JSON values are mapped to appropriate Ballerina types:

- JSON strings → Ballerina strings
- JSON numbers → Ballerina int or float
- JSON boolean → Ballerina boolean
- JSON null → Ballerina nil
- JSON objects → Ballerina maps
- JSON arrays → Ballerina arrays

This mapping facilitates seamless integration between Ballerina and JSON data.

## String Handling

The `StringUtils` class provides utilities for working with strings in the Ballerina runtime. It handles conversion between Java strings and Ballerina strings, string representation of values, and string-related operations.

Key features include:

1. Converting between Java strings and Ballerina strings
2. Getting string representations of Ballerina values
3. Handling JSON string conversion
4. Working with string expressions

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/utils/StringUtils.java]()

## Execution Model

The Ballerina runtime uses a strand-based execution model that enables concurrent and asynchronous execution of Ballerina code.

```mermaid
flowchart TD
    A["Ballerina Program"] --> B["BVM"]
    B --> C["Scheduler"]
    C --> D["Strand 1"]
    C --> E["Strand 2"]
    C --> F["Strand N"]
    
    D --> G["Stack Frame 1.1"]
    D --> H["Stack Frame 1.2"]
    
    E --> I["Stack Frame 2.1"]
    
    F --> J["Stack Frame N.1"]
    F --> K["Stack Frame N.2"]
    F --> L["Stack Frame N.3"]
```

A strand is a lightweight execution unit in Ballerina, similar to a lightweight thread. Each strand has its own execution stack of frames, where each frame corresponds to a function call.

The execution model supports:

1. **Concurrent execution**: Multiple strands can execute in parallel
2. **Asynchronous execution**: Strands can yield control to allow other strands to execute
3. **Non-blocking I/O**: I/O operations don't block the entire program

This execution model is particularly well-suited for implementing Ballerina's network-oriented features and handling high concurrency.

## Runtime Type System Implementation

Ballerina's type system is implemented in a way that enables efficient runtime type checking and operations. The type system is based on a hierarchical structure with a sophisticated semantic typing layer on top.

```mermaid
flowchart TD
    A["BType"] --> B["Basic Type\nHandling"]
    A --> C["Type Structure\nHandling"]
    
    B --> D["Primitive Types\n(int, float, boolean, etc.)"]
    C --> E["Structured Types\n(record, object, map, etc.)"]
    C --> F["Union Types"]
    C --> G["Intersection Types"]
    
    H["SemType"] --> I["Type Checking"]
    H --> J["Subtyping"]
    
    A -.-> H
```

The type system implementation includes:

1. **Basic Types**: Primitive types like int, float, boolean, string, etc.
2. **Structured Types**: Complex types like records, objects, maps, arrays, etc.
3. **Union Types**: Types that can be one of several types
4. **Intersection Types**: Types that fulfill multiple type constraints
5. **Semantic Types**: An internal representation for efficient type checking

Sources: [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/internal/types/BType.java](), [bvm/ballerina-runtime/src/main/java/io/ballerina/runtime/api/types/semtype/Core.java]()

## Standard Library Integration

The Ballerina runtime provides mechanisms for standard library modules to integrate with the core runtime. These libraries make use of the runtime's type system, value conversion, and other utilities to implement their functionality.

The `lang.*` libraries, in particular, are tightly integrated with the runtime and provide basic operations on Ballerina values. Examples include:

1. `lang.value`: Operations on anydata values like cloning, conversion, and serialization
2. `lang.string`: String manipulation operations
3. `lang.int`: Integer-specific operations
4. `lang.array`: Array manipulation operations

Sources: [langlib/langlib-test/src/test/java/org/ballerinalang/langlib/test/LangLibValueTest.java](), [langlib/langlib-test/src/test/resources/test-src/valuelib_test.bal]()

## Conclusion

The Ballerina Runtime System provides a flexible, type-safe, and efficient execution environment for Ballerina programs. Its sophisticated type system, efficient type checking, and comprehensive value handling capabilities enable Ballerina to be both powerful and performant. The runtime system works closely with the [Compiler Pipeline](#2) to ensure that Ballerina programs run correctly and efficiently.

For more information on how Ballerina code is compiled into executable form before reaching the runtime system, see the [Compiler Pipeline](#2) page.

---

