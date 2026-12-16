<!-- source: DeepWiki mcp.deepwiki.com · repo ReClassNET/ReClass.NET · page 7 Code Generation · fetched 2026-11-16 -->

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs](ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs)
- [ReClass.NET/CodeGenerator/CppCodeGenerator.cs](ReClass.NET/CodeGenerator/CppCodeGenerator.cs)
- [ReClass.NET/Nodes/VirtualMethodNode.cs](ReClass.NET/Nodes/VirtualMethodNode.cs)
- [ReClass.NET/Project/CppTypeMapping.cs](ReClass.NET/Project/CppTypeMapping.cs)

</details>



This page describes how ReClass.NET translates its in-memory node graph into human-readable source code for C++ and C#. It covers the `ICodeGenerator` interface, the two built-in generators, the `CppTypeMapping` configuration object, and the plugin extensibility hooks provided by `CustomCppCodeGenerator`.

For details on the node types that are the *input* to code generation, see [Node System](#3). For how code generation is triggered from the UI, see [Main Window](#4.2).

---

## Overview

Code generation takes a `ReClassNetProject`'s list of `ClassNode` and `EnumDescription` objects and converts them into a string of compilable source code. The generated code is language-specific and is accessed through a single shared interface.

**Core interface:** `ICodeGenerator` (in `ReClass.NET/CodeGenerator/`)

```
ICodeGenerator
  Language   Language { get; }
  string     GenerateCode(IReadOnlyList<ClassNode> classes,
                          IReadOnlyList<EnumDescription> enums,
                          ILogger logger)
```

Both built-in generators implement this interface. The `Language` property returns a `Language` enum value (`Language.Cpp` or `Language.CSharp`) that identifies the generator to the UI.

**Data flow diagram:**

```mermaid
flowchart TD
    project["ReClassNetProject"]
    classes["IReadOnlyList&lt;ClassNode&gt;"]
    enums["IReadOnlyList&lt;EnumDescription&gt;"]
    iface["ICodeGenerator"]
    cpp["CppCodeGenerator"]
    csharp["CSharpCodeGenerator"]
    output["string (source code)"]

    project --> classes
    project --> enums
    classes --> iface
    enums --> iface
    iface --> cpp
    iface --> csharp
    cpp --> output
    csharp --> output
```

Sources: [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:72-229](), [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:14-119]()

---

## Language Enum and Generator Selection

The `Language` enum identifies each generator. The `MainForm` uses this to dispatch to the correct generator when a user requests code output. There are two values:

| `Language` value | Generator class        |
|-----------------|------------------------|
| `Language.Cpp`  | `CppCodeGenerator`     |
| `Language.CSharp` | `CSharpCodeGenerator` |

---

## C++ Code Generator

**File:** [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:72-651]()

`CppCodeGenerator` is the primary and more feature-complete generator. It is constructed with a `CppTypeMapping` instance that controls what C++ type names are used for each node type.

### CppTypeMapping

**File:** [ReClass.NET/Project/CppTypeMapping.cs:1-96]()

`CppTypeMapping` is a plain data class holding configurable string properties. All properties have defaults that follow C99/C++11 standard types.

| Property | Default value |
|---|---|
| `TypeBool` | `bool` |
| `TypeInt8` | `int8_t` |
| `TypeInt16` | `int16_t` |
| `TypeInt32` | `int32_t` |
| `TypeInt64` | `int64_t` |
| `TypeNInt` | `ptrdiff_t` |
| `TypeUInt8` | `uint8_t` |
| `TypeUInt16` | `uint16_t` |
| `TypeUInt32` | `uint32_t` |
| `TypeUInt64` | `uint64_t` |
| `TypeNUInt` | `size_t` |
| `TypeFloat` | `float` |
| `TypeDouble` | `double` |
| `TypeVector2` | `Vector2` |
| `TypeVector3` | `Vector3` |
| `TypeVector4` | `Vector4` |
| `TypeMatrix3x3` | `Matrix3x3` |
| `TypeMatrix3x4` | `Matrix3x4` |
| `TypeMatrix4x4` | `Matrix4x4` |
| `TypeUtf8Text` | `char` |
| `TypeUtf16Text` | `wchar_t` |
| `TypeUtf32Text` | `char32_t` |
| `TypeFunctionPtr` | `void*` |

The mapping is XML-serializable via `Serialize(string name)` / `Deserialize(XElement element)` and is persisted as part of the `.rcnet` project file. Users can change these values in the Settings UI (see [Application Startup and Settings](#4.1)).

Sources: [ReClass.NET/Project/CppTypeMapping.cs:1-96]()

### GenerateCode Pipeline

`CppCodeGenerator.GenerateCode` [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:157-229]() performs the following steps:

1. **Header comment** — writes a `// Created with ...` line.
2. **Enums** — calls `WriteEnum` for each `EnumDescription`.
3. **Class ordering** — computes a dependency-ordered sequence via `GetReversedClassHierarchy`, then calls `WriteClass` for each class.

**Class ordering diagram:**

```mermaid
flowchart TD
    gen["GenerateCode()"]
    filter["Filter: skip classes with FunctionNode children"]
    hierarchy["GetReversedClassHierarchy(node)"]
    alreadySeen["HashSet&lt;ClassNode&gt; alreadySeen"]
    wrappers["Traverse BaseWrapperNode children\n(skip PointerNode chains)"]
    recurse["Recursive call on each referenced ClassNode"]
    append["Append current node last (post-order)"]
    distinct["Distinct() deduplication"]
    write["WriteClass() per class"]

    gen --> filter
    filter --> hierarchy
    hierarchy --> alreadySeen
    alreadySeen --> wrappers
    wrappers --> recurse
    recurse --> hierarchy
    recurse --> append
    append --> distinct
    distinct --> write
```

The key rule: classes that are only referenced by *pointer* (`PointerNode`) do not need to be defined first — they can be forward-declared. Classes embedded *by value* (non-pointer wrappers) must appear before the class that embeds them. The `GetReversedClassHierarchy` local function ([ReClass.NET/CodeGenerator/CppCodeGenerator.cs:184-206]()) enforces this by filtering out `PointerNode` chains.

Sources: [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:157-229]()

### WriteClass

[ReClass.NET/CodeGenerator/CppCodeGenerator.cs:283-355]()

Outputs a `class` block. Key behaviors:

- **Inheritance detection**: if the first child node is a `ClassInstanceNode`, the generator emits `: public <ParentClassName>` and skips that node in the member list.
- **VTable methods**: all `VirtualMethodTableNode` children produce `virtual void <MethodName>();` declarations.
- **Function signatures**: `FunctionNode` instances that declare `BelongsToClass == @class` are collected from all project classes and written as method stubs (`{ }`).
- **Size assertion**: every class ends with `static_assert(sizeof(<Name>) == 0x<Size>);`.

### WriteNodes and Padding

[ReClass.NET/CodeGenerator/CppCodeGenerator.cs:363-412]()

`WriteNodes` iterates child nodes and handles `BaseHexNode` instances specially: consecutive hex nodes are accumulated into a single `pad_XXXX` member of type `char[N]` (using the internal `Utf8CharacterNode` helper). This replaces un-typed raw bytes with a padding array.

`VirtualMethodTableNode` nodes are skipped in the member list because they are handled separately by `WriteClass`.

### WriteNode Dispatch

[ReClass.NET/CodeGenerator/CppCodeGenerator.cs:420-486]()

For each node, `WriteNode` uses the following resolution order:

```mermaid
flowchart TD
    wn["WriteNode(node)"]
    custom["CustomCppCodeGenerator.WriteNode()?"]
    customHandled["Return (handled by plugin)"]
    transform["TransformNode(node)"]
    simple["GetTypeDefinition(node) → type string?"]
    simpleOut["Write: &lt;type&gt; &lt;name&gt;; //0xOFFSET"]
    wrapper["node is BaseWrapperNode?"]
    wrapperOut["Write: ResolveWrappedType() result"]
    union["node is UnionNode?"]
    unionOut["Write: union { ... };"]
    error["Log error: unhandled type"]

    wn --> custom
    custom -- yes --> customHandled
    custom -- no --> transform
    transform --> simple
    simple -- non-null --> simpleOut
    simple -- null --> wrapper
    wrapper -- yes --> wrapperOut
    wrapper -- no --> union
    union -- yes --> unionOut
    union -- no --> error
```

Sources: [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:420-486]()

### TransformNode

[ReClass.NET/CodeGenerator/CppCodeGenerator.cs:493-546]()

Before type resolution, nodes are optionally transformed into simpler equivalents:

| Input node type | Transformed to |
|---|---|
| `BaseTextNode` (inline text) | `ArrayNode` with `Utf8/16/32CharacterNode` inner node |
| `BaseTextPtrNode` (text pointer) | `PointerNode` with character inner node |
| `BitFieldNode` | The underlying integer node (via `GetUnderlayingNode()`) |
| `BaseHexNode` | `ArrayNode<char>` (handled earlier by padding logic) |

The three private helper classes — `Utf8CharacterNode`, `Utf16CharacterNode`, `Utf32CharacterNode` — exist solely as sentinel types for the `nodeTypeToTypeDefinationMap` lookup. They implement no real drawing or memory logic.

Sources: [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:99-123](), [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:493-546]()

### ResolveWrappedType

[ReClass.NET/CodeGenerator/CppCodeGenerator.cs:587-649]()

Handles `PointerNode` and `ArrayNode` chains, building a C++ type expression by traversal. Examples of what it produces:

| Node chain | Output |
|---|---|
| `PointerNode → null` | `void* name` |
| `PointerNode → Int32Node` | `int32_t* name` |
| `ArrayNode[4] → FloatNode` | `float name[4]` |
| `PointerNode → ArrayNode[4] → FloatNode` | `float (*name)[4]` |

The parenthesization rule (`(*name)`) triggers when an array follows a pointer, which requires C++ grouping syntax.

Sources: [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:587-649]()

---

## C# Code Generator

**File:** [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:14-277]()

`CSharpCodeGenerator` is simpler than the C++ generator. It has a static, non-configurable `nodeTypeToTypeDefinationMap` and generates `struct` types using `[StructLayout(LayoutKind.Explicit)]`.

### Key Differences from C++ Generator

| Aspect | C++ | C# |
|---|---|---|
| Type mapping | Configurable via `CppTypeMapping` | Static dictionary |
| Class output | `class` keyword | `public struct` with `[StructLayout]` |
| Pointer types | Full pointer syntax | `IntPtr` |
| Hex nodes | Coalesced into padding array | **Skipped entirely** |
| Inheritance | Detected via first `ClassInstanceNode` | Not supported |
| Class ordering | Dependency-ordered via `GetReversedClassHierarchy` | `Distinct()` only |
| Plugin extensibility | `CustomCppCodeGenerator` | None |

### Struct Output

[ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:172-222]()

Each class becomes a `public struct` annotated with:
```
[StructLayout(LayoutKind.Explicit, CharSet = CharSet.Ansi)]
```

Each field is annotated with `[FieldOffset(0xOFFSET)]`. Fields use `public readonly` access.

### Unicode String Helper Structs

[ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:260-275]()

`Utf16TextNode` fields cannot be expressed as a plain `string` with `[StructLayout(LayoutKind.Explicit)]`. Instead, `CSharpCodeGenerator` generates a dedicated helper struct named `__UnicodeString<length>` for each distinct length found across all classes:

```
[StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode)]
public struct __UnicodeString16
{
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 16)]
    public string Value;

    public static implicit operator string(__UnicodeString16 value) => value.Value;
}
```

This collection step happens in `GenerateCode` [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:82-106]() by scanning all `Utf16TextNode` instances via `FindUnicodeStringClasses`.

### C# Type Mapping Table

| Node type | C# type | Attribute |
|---|---|---|
| `DoubleNode` | `double` | — |
| `FloatNode` | `float` | — |
| `BoolNode` | `bool` | — |
| `Int8Node` | `sbyte` | — |
| `Int16Node` | `short` | — |
| `Int32Node` | `int` | — |
| `Int64Node` | `long` | — |
| `NIntNode` | `IntPtr` | — |
| `UInt8Node` | `byte` | — |
| `UInt16Node` | `ushort` | — |
| `UInt32Node` | `uint` | — |
| `UInt64Node` | `ulong` | — |
| `NUIntNode` | `UIntPtr` | — |
| `FunctionPtrNode` | `IntPtr` | — |
| `Utf8TextPtrNode` | `IntPtr` | — |
| `Utf16TextPtrNode` | `IntPtr` | — |
| `Utf32TextPtrNode` | `IntPtr` | — |
| `PointerNode` | `IntPtr` | — |
| `VirtualMethodTableNode` | `IntPtr` | — |
| `Vector2Node` | `Vector2` | — |
| `Vector3Node` | `Vector3` | — |
| `Vector4Node` | `Vector4` | — |
| `EnumNode` | enum name | — |
| `Utf8TextNode` | `string` | `[MarshalAs(UnmanagedType.ByValTStr, SizeConst=N)]` |
| `Utf16TextNode` | `__UnicodeStringN` | `[MarshalAs(UnmanagedType.Struct)]` |

Sources: [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:16-42](), [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:229-252]()

---

## Plugin Extensibility: CustomCppCodeGenerator

**File:** [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:26-70]()

Plugins can extend C++ code generation by subclassing `CustomCppCodeGenerator` and registering via the static `CppCodeGenerator.Add` / `CppCodeGenerator.Remove` methods. The registered set is a `HashSet<CustomCppCodeGenerator>`.

### Extension Points

| Method | Behavior when overridden |
|---|---|
| `CanHandle(BaseNode node)` | Return `true` to claim a node type. **Required.** |
| `WriteNode(writer, node, defaultWriteNodeFunc, logger)` | Emit custom output. Return `true` to suppress default. |
| `TransformNode(BaseNode node)` | Return a replacement node before type resolution. |
| `GetTypeDefinition(node, defaultGetTypeDefinitionFunc, defaultResolveWrappedTypeFunc, logger)` | Return a custom C++ type string, or `null` to fall through. |

The lookup `GetCustomCodeGeneratorForNode` [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:88-91]() uses `FirstOrDefault`, so only one plugin may handle a given node type.

### Delegate Types

Three delegate types expose the generator's internal functions to plugins:

| Delegate | Signature | Purpose |
|---|---|---|
| `WriteNodeFunc` | `(IndentedTextWriter, BaseNode, ILogger)` | Default node output |
| `GetTypeDefinitionFunc` | `(BaseNode, ILogger) → string` | Default type name resolution |
| `ResolveWrappedTypeFunc` | `(BaseNode, bool, ILogger) → string` | Default pointer/array resolution |

Sources: [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:17-21](), [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:74-93]()

---

## Component Relationship Diagram

```mermaid
classDiagram
    class ICodeGenerator {
        +Language Language
        +string GenerateCode(classes, enums, logger)
    }

    class CppCodeGenerator {
        -Dictionary nodeTypeToTypeDefinationMap
        -HashSet~CustomCppCodeGenerator~ customGenerators$
        +CppCodeGenerator(CppTypeMapping)
        +GenerateCode(classes, enums, logger) string
        -WriteEnum(writer, enum)
        -WriteClass(writer, class, classes, logger)
        -WriteNodes(writer, nodes, logger)
        -WriteNode(writer, node, logger)
        -TransformNode(node) BaseNode
        -GetTypeDefinition(node, logger) string
        -ResolveWrappedType(node, isAnon, logger) string
        +Add(CustomCppCodeGenerator)$
        +Remove(CustomCppCodeGenerator)$
    }

    class CSharpCodeGenerator {
        -Dictionary nodeTypeToTypeDefinationMap$
        +GenerateCode(classes, enums, logger) string
        -WriteEnum(writer, enum)
        -WriteClass(writer, class, logger)
        -GetTypeDefinition(node) Tuple
        -WriteUnicodeStringClass(writer, length)
    }

    class CustomCppCodeGenerator {
        +CanHandle(node) bool
        +WriteNode(writer, node, defaultFunc, logger) bool
        +TransformNode(node) BaseNode
        +GetTypeDefinition(node, defaultFunc, resolveFunc, logger) string
    }

    class CppTypeMapping {
        +TypeBool string
        +TypeInt8 string
        +TypeInt16 string
        +TypeFloat string
        +TypeDouble string
        +Serialize(name) XElement
        +Deserialize(element)
    }

    ICodeGenerator <|.. CppCodeGenerator
    ICodeGenerator <|.. CSharpCodeGenerator
    CppCodeGenerator --> CppTypeMapping : uses
    CppCodeGenerator --> CustomCppCodeGenerator : delegates to
```

Sources: [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:17-70](), [ReClass.NET/CodeGenerator/CppCodeGenerator.cs:72-155](), [ReClass.NET/CodeGenerator/CSharpCodeGenerator.cs:14-44](), [ReClass.NET/Project/CppTypeMapping.cs:1-96]()

---

