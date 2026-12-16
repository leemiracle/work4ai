<!-- source: DeepWiki mcp.deepwiki.com · repo 0cyn/ktool · extra page Type Encoding & Struct Reconstruction · fetched 2026-11-16 -->

# Type Encoding & Struct Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/structs.rst](docs/source/structs.rst)
- [src/ktool/objc.py](src/ktool/objc.py)

</details>



## Purpose and Scope
This page details the Objective-C type encoding parser and struct reconstruction subsystem within `ktool`. Specifically, it covers the `TypeProcessor` tokenizer, the abstract type and structure representations (`Type_Representation` and `Struct_Representation`), and the struct caching mechanisms utilized during header generation [src/ktool/objc.py:38-42]().

---

## Objective-C Type Encodings & Primitive Mapping

The Objective-C runtime encodes method signatures, ivar types, and return values into compact string representations (e.g., `i` for `int`, `@` for `id`, `{CGRect={CGPoint=ff}{CGSize=ff}}` for nested structures). `ktool` maps these primitive encodings using a dictionary lookup table [src/ktool/objc.py:38-41]().

```python
type_encodings = {
    "c": "char", "i": "int", "s": "short", "l": "long", "q": "NSInteger",
    "C": "unsigned char", "I": "unsigned int", "S": "unsigned short",
    "L": "unsigned long", "A": "uint8_t", "Q": "NSUInteger", "f": "float",
    "d": "CGFloat", "b": "BOOL", "@": "id", "B": "BOOL", "v": "void",
    "*": "char *", "#": "Class", ":": "SEL", "?": "unk", "T": "unk"
}
```

Sources: [src/ktool/objc.py:38-41]()

---

## The TypeProcessor Tokenizer & Representations

Complex types—such as pointers, arrays, bitfields, vectors, and nested structs—require lexical analysis beyond simple dictionary lookups. The `TypeProcessor` class tokenizes encoding strings, breaking them down into structured AST-like nodes represented by `Type_Representation` and `Struct_Representation`.

### Natural Language Space to Code Entity Space Bridge

The following diagram maps the high-level conceptual components of type decoding to their corresponding code entities within `ktool`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["ObjC Type Encoding String"] --> B["Tokenization & Lexing"]
        B --> C["Struct Layout Reconstruction"]
        C --> D["Header Generation Cache"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        A_CODE["ObjCImage / Method.types [src/ktool/objc.py:49-143]()"] --> B_CODE["TypeProcessor [src/ktool/objc.py:158-166]()"]
        B_CODE --> C_CODE["Type_Representation / Struct_Representation"]
        C_CODE --> D_CODE["HeaderGenerator Struct Cache"]
    end

    A -.-> A_CODE
    B -.-> B_CODE
    C -.-> C_CODE
    D -.-> D_CODE
```
Sources: [src/ktool/objc.py:49-166]()

---

## Data Flow: Type Parsing & Reconstruction

When an Objective-C class, category, or protocol is parsed from a Mach-O binary, method types and ivar layouts are passed through the type processing pipeline.

```mermaid
graph TD
    E_START["Method / Ivar Encoding String"] --> E_TOKENIZE["TypeProcessor.process()"]
    E_TOKENIZE --> E_CHECK{{"Is Primitive or Pointer?"}}
    E_CHECK -- Yes --> E_MAP["Lookup type_encodings [src/ktool/objc.py:38-41]()"]
    E_CHECK -- No --> E_STRUCT{{"Is Struct / Union?"}}
    E_STRUCT -- Yes --> E_PARSE_STRUCT["Parse Struct Field Defs"]
    E_PARSE_STRUCT --> E_REG_CACHE["Register in Struct Cache"]
    E_MAP --> E_EMIT["Emit C/ObjC Type Signature"]
    E_REG_CACHE --> E_EMIT

    subgraph SourcesRef
        S1["[src/ktool/objc.py:38-42]()"]
    end
```
Sources: [src/ktool/objc.py:38-166]()

---

## Struct Caching & Header Generation Integration

As `ktool` encounters anonymous or inline structures within method signatures and ivar lists, it builds `Struct_Representation` objects. To prevent duplicate definitions and resolve forward declarations correctly during header generation:

1. **Cache Registration**: Reconstructed structs are registered in a context-local struct dictionary managed by `TypeProcessor`.
2. **Dependency Ordering**: Prior to outputting a header file via `HeaderGenerator`, cached structs are topologically sorted or declared via forward declarations (`typedef struct name name;`) to prevent compilation errors in generated C/Objective-C code.
3. **Recursive Resolution**: Nested structs (e.g., rects containing points and sizes) are recursively unpacked, assigning unique identifiers when field names are omitted by the compiler.

Sources: [src/ktool/objc.py:158-175]()

---

