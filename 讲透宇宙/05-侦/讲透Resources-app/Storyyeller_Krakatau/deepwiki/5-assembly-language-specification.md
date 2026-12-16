<!-- source: DeepWiki mcp.deepwiki.com · repo Storyyeller/Krakatau · page 5 Assembly Language Specification · fetched 2026-11-16 -->

# Assembly Language Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assembly_specification.md](docs/assembly_specification.md)
- [docs/assembly_tutorial.md](docs/assembly_tutorial.md)

</details>



This document provides a complete technical specification of the Krakatau assembly language syntax used in `.j` files. The assembly language allows direct manipulation of Java bytecode through a human-readable text format that maps closely to the underlying class file structure.

For a practical introduction to writing assembly code, see [Assembly Tutorial](#5.1). For information about the assembler implementation that processes this syntax, see [Assembler](#3.2).

## Language Overview

The Krakatau assembly language is designed as a low-level representation of Java class files, providing direct access to all bytecode instructions, constant pool entries, attributes, and metadata. Each `.j` file can contain zero or more complete class definitions with full control over the binary output.

### Language Structure

```mermaid
graph TB
    subgraph "Assembly File Structure"
        SOURCEFILE["source_file"]
        CLASSDEF["class_def"]
        CLSITEM["clsitem (fields, methods, attributes)"]
        
        subgraph "Method Body"
            CODEATTR["code_attr"]
            INSTRUCTION["instruction"]
            CODEDIR["code_directive (.catch, .stack)"]
        end
        
        subgraph "Constant System"
            CONSTDEF[".const REF = tagged_const"]
            BSDEF[".bootstrap BSREF = bootstrap"]
            REFUSAGE["ref_or_tagged_const"]
        end
    end
    
    SOURCEFILE --> CLASSDEF
    CLASSDEF --> CLSITEM
    CLSITEM --> CODEATTR
    CODEATTR --> INSTRUCTION
    CODEATTR --> CODEDIR
    CLSITEM --> CONSTDEF
    CLSITEM --> BSDEF
    INSTRUCTION --> REFUSAGE
    CODEDIR --> REFUSAGE
```

Sources: [docs/assembly_specification.md:59-100]()

### Parsing Pipeline

```mermaid
flowchart LR
    subgraph "Lexical Analysis"
        INPUT["Assembly Text"]
        TOKENIZE["tokenize function"]
        TOKENS["Token Stream<br/>WORD, REF, STRING_LITERAL, etc."]
    end
    
    subgraph "Syntactic Analysis"
        BASEPARSER["BaseParser<br/>Token Management"]
        CLASSPARSER["ClassParser<br/>Grammar Rules"]
        AST["Parse Tree"]
    end
    
    subgraph "Semantic Analysis"
        POOL["Pool<br/>Constant Collection"]
        POOLRESOLVER["PoolResolver<br/>Reference Resolution"]
        RESOLVED["Resolved References"]
    end
    
    subgraph "Code Generation"
        POOLBUILDER["PoolBuilder<br/>Binary Generation"]
        CLASSFILE["Class File Output"]
    end
    
    INPUT --> TOKENIZE
    TOKENIZE --> TOKENS
    TOKENS --> BASEPARSER
    BASEPARSER --> CLASSPARSER
    CLASSPARSER --> AST
    AST --> POOL
    POOL --> POOLRESOLVER
    POOLRESOLVER --> RESOLVED
    RESOLVED --> POOLBUILDER
    POOLBUILDER --> CLASSFILE
```

Sources: [docs/assembly_specification.md:5-48]()

## Token Definitions

The assembly language uses several categories of tokens for different syntactic elements:

| Token Type | Pattern | Purpose |
|------------|---------|---------|
| `WORD` | `[a-zA-Z_$\(<][\\w$;/\\[\\(\\)<>*+-]*` | Identifiers and keywords |
| `REF` | `\\[[a-z0-9_]+\\]` | Constant pool references |
| `BSREF` | `\\[bs:[a-z0-9_]+\\]` | Bootstrap method references |
| `LABEL_DEF` | `L\\w+:` | Code label definitions |
| `STRING_LITERAL` | `b?"[^"\\n\\\\]*(?:\\\\.[^"\\n\\\\]*)*"` | String constants |
| `INT_LITERAL` | `[+-]?(?:0x[0-9a-fA-F]+\\|[1-9][0-9]*\\|0)` | Integer constants |
| `DOUBLE_LITERAL` | Various float formats | Floating point constants |

Special token rules:
- `WORD` tokens starting with `[` followed by uppercase letters represent array type descriptors
- `BSREF` tokens are distinguished from `REF` by the `bs:` prefix
- Hexadecimal float literals support precise bit-level representation
- NaN values can specify exact binary representation with `<0xHEXDIGITS>` suffix

Sources: [docs/assembly_specification.md:10-48]()

## Class Definition Structure

### Basic Class Syntax

```mermaid
graph TD
    subgraph "Class Definition Components"
        VERSION[".version u16 u16 (optional)"]
        CLASSLINE[".class flags clsref"]
        SUPERLINE[".super clsref"] 
        INTERFACES[".implements clsref (multiple)"]
        ITEMS["Class Items"]
        ENDCLASS[".end class"]
        
        subgraph "Class Items"
            CONSTDEF[".const REF = constant"]
            BSDEF[".bootstrap BSREF = bootstrap"]
            FIELD[".field definition"]
            METHOD[".method definition"]
            ATTR[".attribute definition"]
        end
    end
    
    VERSION --> CLASSLINE
    CLASSLINE --> SUPERLINE
    SUPERLINE --> INTERFACES
    INTERFACES --> ITEMS
    ITEMS --> CONSTDEF
    ITEMS --> BSDEF
    ITEMS --> FIELD
    ITEMS --> METHOD
    ITEMS --> ATTR
    ITEMS --> ENDCLASS
```

### Access Flags System

The `flags` production accepts any combination of Java access modifiers:

```mermaid
graph LR
    subgraph "Access Flags Categories"
        VISIBILITY["public, private, protected"]
        MODIFIERS["static, final, abstract"]
        SPECIAL["synchronized, native, strictfp"]
        META["synthetic, annotation, enum"]
        MODULE["module, open, transitive"]
        ADVANCED["bridge, varargs, mandated"]
    end
```

Flags are context-sensitive - not all combinations are valid for all contexts (classes vs methods vs fields).

Sources: [docs/assembly_specification.md:54-100]()

## Method and Code Structure

### Method Definition Syntax

```mermaid
graph TD
    subgraph "Method Structure"
        METHODLINE[".method flags utfref : utfref"]
        ATTRS["Method Attributes"]
        ENDMETHOD[".end method"]
        
        subgraph "Code Attribute"
            CODELINE[".code [long] stack u16 locals u16"]
            CODEITEMS["Code Items"]
            CODEATTRS["Code Attributes"]
            ENDCODE[".end code"]
            
            subgraph "Code Items"
                LABELS["LABEL_DEF:"]
                INSTRUCTIONS["Bytecode Instructions"]
                CATCH[".catch exception handlers"]
                STACK[".stack map frames"]
            end
        end
    end
    
    METHODLINE --> ATTRS
    ATTRS --> ENDMETHOD
    ATTRS --> CODELINE
    CODELINE --> CODEITEMS
    CODEITEMS --> LABELS
    CODEITEMS --> INSTRUCTIONS
    CODEITEMS --> CATCH
    CODEITEMS --> STACK
    CODEITEMS --> CODEATTRS
    CODEATTRS --> ENDCODE
```

### Stack Map Frame Types

```mermaid
graph LR
    subgraph "Stack Map Frame Types"
        SAME["same"]
        STACK1["stack_1 vtype"]
        STACK1EXT["stack_1_extended vtype"]
        CHOP["chop u8"]
        SAMEEXT["same_extended"]
        APPEND["append vtype+"]
        FULL["full (complete frame)"]
    end
    
    subgraph "Verification Types"
        PRIMITIVES["Integer, Float, Long, Double"]
        REFERENCES["Object clsref, Null"]
        SPECIAL["Top, UninitializedThis"]
        UNINIT["Uninitialized lbl"]
    end
```

Sources: [docs/assembly_specification.md:214-249]()

## Bytecode Instructions

### Instruction Categories

```mermaid
graph TD
    subgraph "Bytecode Instruction Categories"
        LOAD["Load Instructions<br/>aload, iload, fload, dload, lload"]
        STORE["Store Instructions<br/>astore, istore, fstore, dstore, lstore"]
        ARITH["Arithmetic<br/>add, sub, mul, div, rem, neg"]
        COMPARE["Comparison<br/>cmp, cmpl, cmpg"]
        CONVERT["Type Conversion<br/>i2f, f2d, d2i, etc."]
        CONTROL["Control Flow<br/>if*, goto, jsr, ret"]
        INVOKE["Method Invocation<br/>invoke*, ldc"]
        OBJECT["Object Operations<br/>new, checkcast, instanceof"]
        ARRAY["Array Operations<br/>*aload, *astore, newarray"]
        STACK["Stack Manipulation<br/>pop, dup, swap"]
        SWITCH["Switch Instructions<br/>tableswitch, lookupswitch"]
        WIDE["Wide Instructions<br/>wide prefix"]
    end
```

### Instruction Syntax Patterns

| Pattern | Example | Description |
|---------|---------|-------------|
| Simple | `nop`, `return`, `aaload` | No operands |
| Index | `aload 3`, `istore 5` | Local variable index |
| Constant | `bipush 42`, `sipush 1000` | Inline constant value |
| Reference | `getstatic [field1]`, `new java/lang/String` | Constant pool reference |
| Label | `goto LOOP`, `ifeq EXIT` | Branch target |
| Complex | `lookupswitch`, `tableswitch` | Multi-line structure |

### Switch Instruction Syntax

```mermaid
graph TD
    subgraph "Switch Instructions"
        LOOKUP["lookupswitch"]
        TABLE["tableswitch"]
        
        subgraph "lookupswitch Structure"
            LCASE["case_value : label"]
            LDEFAULT["default : label"]
        end
        
        subgraph "tableswitch Structure"
            TLOW["low_value"]
            TTARGETS["label (for each consecutive value)"]
            TDEFAULT["default : label"]
        end
    end
    
    LOOKUP --> LCASE
    LOOKUP --> LDEFAULT
    TABLE --> TLOW
    TABLE --> TTARGETS
    TABLE --> TDEFAULT
```

Sources: [docs/assembly_specification.md:251-480]()

## Constant Pool System

### Constant Types and References

```mermaid
graph TB
    subgraph "Constant Pool Architecture"
        DEFINE["Constant Definitions"]
        REFERENCE["Constant References"]
        RESOLUTION["Reference Resolution"]
        
        subgraph "Definition Types"
            TAGGED["tagged_const<br/>(Utf8, Int, Float, Class, etc.)"]
            BOOTSTRAP["Bootstrap Methods"]
            INLINE["Inline Constants"]
        end
        
        subgraph "Reference Types"
            REF_CONST["REF (constant pool)"]
            BSREF_BS["BSREF (bootstrap methods)"]
            DIRECT["Direct Values"]
        end
    end
    
    DEFINE --> TAGGED
    DEFINE --> BOOTSTRAP
    DEFINE --> INLINE
    REFERENCE --> REF_CONST
    REFERENCE --> BSREF_BS
    REFERENCE --> DIRECT
    TAGGED --> RESOLUTION
    REF_CONST --> RESOLUTION
```

### Constant Pool Entry Types

| Type | Syntax | Purpose |
|------|--------|---------|
| `Utf8` | `Utf8 "string"` | String constants |
| `Int` | `Int 42` | Integer constants |
| `Float` | `Float 3.14f` | Float constants |
| `Long` | `Long 123L` | Long constants |
| `Double` | `Double 2.718` | Double constants |
| `Class` | `Class java/lang/Object` | Class references |
| `String` | `String [utf8_ref]` | String object references |
| `Field` | `Field class_ref name_type_ref` | Field references |
| `Method` | `Method class_ref name_type_ref` | Method references |
| `InterfaceMethod` | `InterfaceMethod class_ref name_type_ref` | Interface method references |
| `NameAndType` | `NameAndType name_ref type_ref` | Name and type pairs |
| `MethodHandle` | `MethodHandle kind ref` | Method handles |
| `MethodType` | `MethodType descriptor_ref` | Method type descriptors |
| `Dynamic` | `Dynamic bootstrap_ref name_type_ref` | Dynamic constants |
| `InvokeDynamic` | `InvokeDynamic bootstrap_ref name_type_ref` | Dynamic method calls |

Sources: [docs/assembly_specification.md:484-563]()

## Attributes System

### Standard Attributes

```mermaid
graph LR
    subgraph "Attribute Categories"
        CORE["Core Attributes<br/>.code, .constantvalue, .exceptions"]
        DEBUG["Debug Info<br/>.linenumbertable, .localvariabletable"]
        META["Metadata<br/>.signature, .deprecated, .synthetic"]
        ANNOTATIONS["Annotations<br/>.runtime visible/invisible"]
        NEST["Nesting<br/>.nesthost, .nestmembers, .innerclasses"]
        MODULE["Modules<br/>.module, .modulepackages"]
        RECORDS["Records<br/>.record, .permittedsubclasses"]
        CUSTOM["Custom<br/>.attribute name raw_data"]
    end
```

### Annotation Syntax

```mermaid
graph TD
    subgraph "Annotation Structure"
        RUNTIME[".runtime visible/invisible"]
        ANNOTSECTION["annotations/paramannotations/typeannotations"]
        
        subgraph "Annotation Definition"
            ANNOTTYPE["annotation_type_ref"]
            ELEMENTS["Element-Value Pairs"]
            ENDANNOT[".end annotation"]
            
            subgraph "Element Values"
                PRIMITIVES["boolean, byte, char, short, int, long, float, double"]
                STRING["string utf8_ref"]
                CLASS["class utf8_ref"]
                ENUM["enum type_ref const_ref"]
                NESTED["annotation (nested)"]
                ARRAY["array of element_values"]
            end
        end
    end
    
    RUNTIME --> ANNOTSECTION
    ANNOTSECTION --> ANNOTTYPE
    ANNOTTYPE --> ELEMENTS
    ELEMENTS --> PRIMITIVES
    ELEMENTS --> STRING
    ELEMENTS --> CLASS
    ELEMENTS --> ENUM
    ELEMENTS --> NESTED
    ELEMENTS --> ARRAY
    ELEMENTS --> ENDANNOT
```

Sources: [docs/assembly_specification.md:102-211]()

## Advanced Language Features

### Module System Support

The assembly language provides complete support for Java 9+ module system features:

```mermaid
graph TB
    subgraph "Module Definition Structure"
        MODULEATTR[".module name flags version"]
        REQUIRES[".requires module flags version"]
        EXPORTS[".exports package flags to modules"]
        OPENS[".opens package flags to modules"]
        USES[".uses service_class"]
        PROVIDES[".provides service with implementations"]
        ENDMODULE[".end module"]
    end
    
    MODULEATTR --> REQUIRES
    REQUIRES --> EXPORTS
    EXPORTS --> OPENS
    OPENS --> USES
    USES --> PROVIDES
    PROVIDES --> ENDMODULE
```

### Record Support

Java 14+ record types are fully supported with component definitions and attributes:

```mermaid
graph LR
    subgraph "Record Component Structure"
        RECORD[".record"]
        COMPONENT["component_name component_type"]
        COMPATTRS[".attributes ... .end attributes"]
        ENDRECORD[".end record"]
    end
    
    RECORD --> COMPONENT
    COMPONENT --> COMPATTRS
    COMPATTRS --> ENDRECORD
```

### Bootstrap Methods

Bootstrap methods for `invokedynamic` and dynamic constants use a specialized reference syntax:

```mermaid
graph TD
    subgraph "Bootstrap Method Definition"
        BSDEF[".bootstrap [bs:name] = bootstrap_spec"]
        
        subgraph "Bootstrap Specification"
            BSREF["Bootstrap REF args:"]
            BSMH["Bootstrap method_handle args:"]
            ARGS["Constant Arguments"]
        end
        
        subgraph "Usage"
            INVOKEDYN["invokedynamic [bs:name]"]
            DYNAMIC["Dynamic [bs:name] name_type"]
        end
    end
    
    BSDEF --> BSREF
    BSDEF --> BSMH
    BSREF --> ARGS
    BSMH --> ARGS
    BSDEF --> INVOKEDYN
    BSDEF --> DYNAMIC
```

Sources: [docs/assembly_specification.md:155-211](), [docs/assembly_specification.md:542-553]()

---

