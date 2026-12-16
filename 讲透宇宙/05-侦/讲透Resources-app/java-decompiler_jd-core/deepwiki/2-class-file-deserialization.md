<!-- source: DeepWiki mcp.deepwiki.com · repo java-decompiler/jd-core · page 2 Class File Deserialization · fetched 2026-11-16 -->

# Class File Deserialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/org/jd/core/v1/model/javasyntax/expression/LocalVariableReferenceExpression.java](src/main/java/org/jd/core/v1/model/javasyntax/expression/LocalVariableReferenceExpression.java)
- [src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/MergeMembersUtil.java](src/main/java/org/jd/core/v1/service/converter/classfiletojavasyntax/util/MergeMembersUtil.java)
- [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java](src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java)
- [src/main/java/org/jd/core/v1/service/deserializer/classfile/DeserializeClassFileProcessor.java](src/main/java/org/jd/core/v1/service/deserializer/classfile/DeserializeClassFileProcessor.java)
- [src/test/java/org/jd/core/v1/AnnotationConverterTest.java](src/test/java/org/jd/core/v1/AnnotationConverterTest.java)
- [src/test/java/org/jd/core/v1/ClassFileDeserializerTest.java](src/test/java/org/jd/core/v1/ClassFileDeserializerTest.java)

</details>



## Purpose and Scope

The Class File Deserialization subsystem is responsible for reading raw Java binary `.class` files into rich in-memory object models (`ClassFile`) that capture the structural layout of compiled types, constant pools, fields, methods, and attributes [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:10-124](). 

As the entry point for the decompilation pipeline when consuming binary classes, `DeserializeClassFileProcessor` integrates with the `Loader` interface to fetch class bytes and invokes `ClassFileDeserializer` to decode them [src/main/java/org/jd/core/v1/service/deserializer/classfile/DeserializeClassFileProcessor.java:21-31](), [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:27-36]().

### Deserialization Pipeline Architecture

```mermaid
graph TD
    Message["Message"] -->|header: loader, mainInternalTypeName| DeserializeClassFileProcessor["DeserializeClassFileProcessor"]
    DeserializeClassFileProcessor -->|loadClassFile| ClassFileDeserializer["ClassFileDeserializer"]
    Loader["Loader"] -->|load bytes| ClassFileDeserializer
    ClassFileDeserializer -->|ClassFileReader| ClassFileReader["ClassFileReader"]
    ClassFileReader -->|Binary parsing| ClassFileModel["ClassFile"]
    ClassFileModel -->|body| Message
    
    subgraph "ClassFile Components"
        ClassFileModel --> CP["ConstantPool"]
        ClassFileModel --> Fld["Field[]"]
        ClassFileModel --> Mtd["Method[]"]
        ClassFileModel --> Attr["HashMap<String, Attribute>"]
    end
```
Sources: [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:27-124](), [src/main/java/org/jd/core/v1/service/deserializer/classfile/DeserializeClassFileProcessor.java:21-31]()

---

## 2.1. ClassFileDeserializer and Constant Pool

The core parsing logic is handled by `ClassFileDeserializer` and `ClassFileReader`. It verifies the Java magic number (`0xCAFEBABE`), reads minor and major class file versions, and parses the constant pool table containing UTF-8 strings, numeric constants, class references, member references, and method handles [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:101-168](). 

Following the constant pool, it extracts access flags, this class reference, super class references, implemented interfaces, fields, methods, and class-level attributes [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:112-123](). It also handles inner classes by inspecting the `InnerClasses` attribute to discover synthetic inner types and nested structures [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:54-96]().

For detailed technical breakdowns of binary layout parsing, constant pool entry resolution, and inner class tree construction, see [ClassFileDeserializer and Constant Pool](#2.1).

Sources: [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:24-168]()

---

## 2.2. Attribute Model

Attributes provide extensible metadata attachments for classes, fields, and methods in the class file specification. The deserialization pipeline parses standard and specialized attributes into dedicated model classes. Key attributes include:
* **Code Attribute**: Contains bytecode instructions, exception handler tables, and line number tables for methods.
* **Signature Attributes**: Captures generic type signatures for classes, fields, and methods.
* **Annotations**: Parses `RuntimeVisibleAnnotations` and `RuntimeInvisibleAnnotations` for reflection and compiler metadata [src/test/java/org/jd/core/v1/AnnotationConverterTest.java:45-48]().
* **Module Attributes**: Supports Java Platform Module System (`module-info.class`) structures.

For complete coverage of all attribute implementations, their class hierarchies, and parsing structures, see [Attribute Model](#2.2).

Sources: [src/main/java/org/jd/core/v1/service/deserializer/classfile/ClassFileDeserializer.java:15-16](), [src/test/java/org/jd/core/v1/AnnotationConverterTest.java:45-48]()

---

