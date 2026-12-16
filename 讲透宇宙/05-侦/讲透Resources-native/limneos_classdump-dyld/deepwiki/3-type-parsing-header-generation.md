<!-- source: DeepWiki mcp.deepwiki.com · repo limneos/classdump-dyld · page 3 Type Parsing & Header Generation · fetched 2026-11-16 -->

# Type Parsing & Header Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ParsingFunctions.m](ParsingFunctions.m)

</details>



## Purpose and Scope

The type parsing and header generation engine is responsible for translating low-level Objective-C runtime type encoding strings (such as `@?`, `^{objc_object=}`, or complex struct/union definitions) into clean, compilable C and Objective-C header declarations. Because the standard `NSMethodSignature` API does not natively support unions or unknown/anonymous structs, `classdump-dyld` introduces robust wrapper categories and custom parsing routines to handle these edge cases gracefully.

For details, see the child pages:
- [Type Encoding Decoder](#3.1)
- [Structs, Unions, Properties and Protocols](#3.2)

---

## Architecture Overview

The translation pipeline takes raw runtime metadata—method types, ivar encodings, and property attributes—and normalizes them into valid header syntax. The subsystem relies heavily on regular expression rewriting, custom wrapper categories on `NSMethodSignature`, and specialized helper functions defined in `ParsingFunctions.m`.

```mermaid
graph TD
    A["RawRuntimeTypeEncodings"] --> B["NSMethodSignaturecd_category"]
    A --> C["PropertyAttributesString"]
    B --> D["cd_signatureWithObjCTypes"]
    C --> E["propertyLineGenerator"]
    D --> F["cd_getArgumentTypeAtIndex"]
    E --> G["NormalizedHeaderTypes"]
    F --> G
```
Sources: [ParsingFunctions.m:9-164]()

---

## 3.1 Type Encoding Decoder

The type decoding subsystem handles the conversion of encoded runtime strings into readable types. Because standard system APIs fail when encountering unions or complex nested structures within method signatures, `classdump-dyld` implements `NSMethodSignature (classdump_dyld_helper)` to mask, manipulate, and unmask these types.

For deep technical details, common type mappings, union masking strategies, bitfields, arrays, and block/function pointer parsing, see [Type Encoding Decoder](#3.1).

```mermaid
graph TD
    Subsys["TypeEncodingSubsystem"] --> Cat["NSMethodSignaturecd_category"]
    Cat --> Sig["cd_signatureWithObjCTypes"]
    Cat --> Arg["cd_getArgumentTypeAtIndex"]
    Sig --> Mask["UnionAndStructMasking"]
    Mask --> Decode["UnmaskedRuntimeOutput"]
```
Sources: [ParsingFunctions.m:9-120]()

---

## 3.2 Structs, Unions, Properties and Protocols

Beyond basic type encodings, `classdump-dyld` must synthesize complete declarations for custom structures, unions, properties, and protocol conformances. Functions like `propertyLineGenerator` parse attribute strings, extract type encodings, manage class references, and format property declarations for output headers.

For details on `representedStructFromStruct`, `representedUnionFromUnion`, `SCD_Struct_`/`SCD_Union_` naming conventions, property line generation, protocol file building, and method line generation, see [Structs, Unions, Properties and Protocols](#3.2).

```mermaid
graph TD
    PropEngine["PropertyParsingEngine"] --> Gen["propertyLineGenerator"]
    Gen --> Attr["AttributesParser"]
    Attr --> ClassRef["classesInClassTracking"]
    Attr --> TypeConv["commonTypesNormalization"]
```
Sources: [ParsingFunctions.m:127-164]()

---

