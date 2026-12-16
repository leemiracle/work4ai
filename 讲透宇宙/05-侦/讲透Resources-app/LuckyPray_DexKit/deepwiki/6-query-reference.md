<!-- source: DeepWiki mcp.deepwiki.com · repo LuckyPray/DexKit · page 6 Query Reference · fetched 2026-11-16 -->

# Query Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt](dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt](dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/FindClass.kt](dexkit/src/main/java/org/luckypray/dexkit/query/FindClass.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt](dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt](dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt](dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParameterMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParameterMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/StringMatchersGroup.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/StringMatchersGroup.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt](dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt)

</details>



This document provides a comprehensive reference for constructing queries in DexKit to find classes, methods, and fields within DEX files. The query system uses a fluent API with matcher objects to specify search criteria ranging from simple name matches to complex bytecode pattern analysis.

For information about executing queries and processing results, see [Data Reference](#7). For practical examples and usage patterns, see [Getting Started](#5).

## Query System Architecture

DexKit's query system is built around composable matcher objects that define search criteria. The system supports both simple property-based matching and complex pattern analysis including bytecode opcodes, string usage, and cross-references.

```mermaid
graph TB
    subgraph "Query Construction Layer"
        FindClass["FindClass"]
        FindMethod["FindMethod"] 
        FindField["FindField"]
        BatchFind["BatchFindXxx"]
    end
    
    subgraph "Core Matcher Types"
        ClassMatcher["ClassMatcher"]
        MethodMatcher["MethodMatcher"]
        FieldMatcher["FieldMatcher"]
        ParameterMatcher["ParameterMatcher"]
    end
    
    subgraph "Specialized Matchers"
        AnnotationsMatcher["AnnotationsMatcher"]
        StringMatcher["StringMatcher"]
        OpCodesMatcher["OpCodesMatcher"]
        AccessFlagsMatcher["AccessFlagsMatcher"]
    end
    
    subgraph "Collection Matchers"
        MethodsMatcher["MethodsMatcher"]
        FieldsMatcher["FieldsMatcher"]
        InterfacesMatcher["InterfacesMatcher"]
        ParametersMatcher["ParametersMatcher"]
    end
    
    FindClass --> ClassMatcher
    FindMethod --> MethodMatcher
    FindField --> FieldMatcher
    BatchFind --> ClassMatcher
    BatchFind --> MethodMatcher
    BatchFind --> FieldMatcher
    
    ClassMatcher --> MethodsMatcher
    ClassMatcher --> FieldsMatcher
    ClassMatcher --> InterfacesMatcher
    ClassMatcher --> AnnotationsMatcher
    
    MethodMatcher --> ParametersMatcher
    MethodMatcher --> AnnotationsMatcher
    MethodMatcher --> OpCodesMatcher
    MethodMatcher --> MethodsMatcher
    
    FieldMatcher --> AnnotationsMatcher
    FieldMatcher --> MethodsMatcher
    
    ParametersMatcher --> ParameterMatcher
    MethodsMatcher --> MethodMatcher
    FieldsMatcher --> FieldMatcher
    
    AnnotationsMatcher --> StringMatcher
    ClassMatcher --> StringMatcher
    MethodMatcher --> StringMatcher
    FieldMatcher --> StringMatcher
    ParameterMatcher --> StringMatcher
    
    MethodMatcher --> AccessFlagsMatcher
    ClassMatcher --> AccessFlagsMatcher
    FieldMatcher --> AccessFlagsMatcher
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:39-58](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:47-74](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:39-54]()

## Matcher Composition Patterns

The query system supports deep composition where matchers can contain other matchers to create complex search criteria. This enables queries like "find methods that invoke other methods with specific signatures" or "find classes that implement interfaces with certain annotations."

```mermaid
graph TD
    subgraph "Method Search Example"
        MethodQuery["MethodMatcher"]
        MethodQuery --> DeclaredClass["declaredClass(ClassMatcher)"]
        MethodQuery --> ReturnType["returnType(ClassMatcher)"] 
        MethodQuery --> Parameters["params(ParametersMatcher)"]
        MethodQuery --> InvokeMethods["invokeMethods(MethodsMatcher)"]
        MethodQuery --> UsingStrings["usingStrings(StringMatcher[])"]
        MethodQuery --> OpCodes["opCodes(OpCodesMatcher)"]
        
        DeclaredClass --> ClassNameMatcher["className(StringMatcher)"]
        DeclaredClass --> SuperClassMatcher["superClass(ClassMatcher)"]
        
        Parameters --> ParamMatcher["ParameterMatcher[]"]
        ParamMatcher --> ParamType["type(ClassMatcher)"]
        ParamMatcher --> ParamAnnotations["annotations(AnnotationsMatcher)"]
        
        InvokeMethods --> InvokedMethod["MethodMatcher"]
        InvokedMethod --> InvokedMethodName["name(StringMatcher)"]
        InvokedMethod --> InvokedMethodClass["declaredClass(ClassMatcher)"]
    end
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:369-413](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:507-530](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:1095-1121]()

## Core Matcher Classes

### ClassMatcher

`ClassMatcher` is used to find classes based on various criteria including name patterns, inheritance relationships, annotations, and contained members.

**Key Properties:**
- `classNameMatcher: StringMatcher?` - Class name pattern matching
- `modifiersMatcher: AccessFlagsMatcher?` - Access flags (public, private, static, etc.)
- `superClassMatcher: ClassMatcher?` - Parent class criteria
- `interfacesMatcher: InterfacesMatcher?` - Implemented interfaces
- `annotationsMatcher: AnnotationsMatcher?` - Class annotations
- `fieldsMatcher: FieldsMatcher?` - Required fields
- `methodsMatcher: MethodsMatcher?` - Required methods
- `usingStringsMatcher: MutableList<StringMatcher>?` - String literals used in class

**Example Usage:**
```kotlin
ClassMatcher()
    .className("MainActivity", StringMatchType.Contains)
    .superClass("androidx.appcompat.app.AppCompatActivity")
    .addAnnotation(AnnotationMatcher().type("Router"))
    .usingStrings("onCreate", "findViewById")
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:39-58](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:109-116](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:247-254]()

### MethodMatcher

`MethodMatcher` provides the most comprehensive search capabilities for finding methods based on signatures, bytecode patterns, string usage, and method invocations.

**Key Properties:**
- `nameMatcher: StringMatcher?` - Method name pattern
- `modifiersMatcher: AccessFlagsMatcher?` - Method modifiers
- `classMatcher: ClassMatcher?` - Declaring class criteria
- `returnTypeMatcher: ClassMatcher?` - Return type criteria
- `paramsMatcher: ParametersMatcher?` - Parameter list criteria
- `annotationsMatcher: AnnotationsMatcher?` - Method annotations
- `opCodesMatcher: OpCodesMatcher?` - Bytecode instruction patterns
- `usingStringsMatcher: MutableList<StringMatcher>?` - String literals used
- `usingFieldsMatcher: MutableList<UsingFieldMatcher>?` - Field accesses
- `usingNumbersMatcher: MutableList<NumberEncodeValueMatcher>?` - Number literals
- `invokeMethodsMatcher: MethodsMatcher?` - Methods called by this method
- `callerMethodsMatcher: MethodsMatcher?` - Methods that call this method

**Prototype Shorty Matching:**
The `protoShorty` feature provides compact method signature matching using single characters:
- 'V': void, 'Z': boolean, 'B': byte, 'S': short, 'C': char
- 'I': int, 'J': long, 'F': float, 'D': double, 'L': Object/Object[]

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:47-74](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:415-447](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:793-816]()

### FieldMatcher

`FieldMatcher` is used to find fields based on name, type, modifiers, and usage patterns.

**Key Properties:**
- `nameMatcher: StringMatcher?` - Field name pattern
- `modifiersMatcher: AccessFlagsMatcher?` - Field modifiers
- `classMatcher: ClassMatcher?` - Declaring class criteria
- `typeMatcher: ClassMatcher?` - Field type criteria
- `annotationsMatcher: AnnotationsMatcher?` - Field annotations
- `getMethodsMatcher: MethodsMatcher?` - Methods that read the field
- `putMethodsMatcher: MethodsMatcher?` - Methods that write the field

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:39-54](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:415-427](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:459-471]()

### ParameterMatcher

`ParameterMatcher` is used within `ParametersMatcher` to specify criteria for individual method parameters.

**Key Properties:**
- `typeMatcher: ClassMatcher?` - Parameter type criteria
- `annotationsMatcher: AnnotationsMatcher?` - Parameter annotations

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParameterMatcher.kt:32-37](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParameterMatcher.kt:62-100]()

## String Matching Patterns

All text-based criteria in DexKit use `StringMatcher` objects that support multiple matching strategies:

| Match Type | Description | Example |
|------------|-------------|---------|
| `StringMatchType.Equals` | Exact string match | `"onCreate"` matches only `"onCreate"` |
| `StringMatchType.Contains` | Substring match | `"Create"` matches `"onCreate"`, `"createView"` |
| `StringMatchType.StartsWith` | Prefix match | `"on"` matches `"onCreate"`, `"onResume"` |
| `StringMatchType.EndsWith` | Suffix match | `"View"` matches `"createView"`, `"findViewById"` |
| `StringMatchType.Regex` | Regular expression | `"on.*"` matches any string starting with "on" |

**Case Sensitivity:**
All string matchers support case-insensitive matching via the `ignoreCase` parameter.

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/enums/StringMatchType.kt](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/StringMatcher.kt]()

## Descriptor Format Reference

DexKit uses standard DEX descriptor formats for precise type and member identification. The `DexSignUtil` class provides conversion utilities between Java reflection types and DEX descriptors.

### Type Descriptors

| Java Type | Descriptor | Example |
|-----------|------------|---------|
| `boolean` | `Z` | Method returning boolean |
| `int` | `I` | Integer field or parameter |
| `String` | `Ljava/lang/String;` | String field or parameter |
| `int[]` | `[I` | Integer array |
| `String[][]` | `[[Ljava/lang/String;` | 2D String array |

### Method Descriptors

Method descriptors combine class, method name, and signature:
```
Ljava/lang/String;->length()I
Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V
```

### Field Descriptors

Field descriptors specify class, field name, and type:
```
Ljava/lang/String;->CASE_INSENSITIVE_ORDER:Ljava/util/Comparator;
Landroid/widget/TextView;->mText:Ljava/lang/CharSequence;
```

**Utility Methods:**
- `DexSignUtil.getDescriptor(Method)` - Convert reflection Method to descriptor
- `DexSignUtil.getDescriptor(Field)` - Convert reflection Field to descriptor
- `DexSignUtil.getTypeName(String)` - Convert descriptor to readable type name

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt:75-87](), [dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt:280-298](), [dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt:350-369]()

## Collection Matchers

Collection matchers manage lists of related matchers and provide count-based criteria.

### Common Collection Types

| Collection Class | Purpose | Count Methods |
|------------------|---------|---------------|
| `MethodsMatcher` | Multiple method criteria | `count(int)`, `count(IntRange)` |
| `FieldsMatcher` | Multiple field criteria | `count(int)`, `count(IntRange)` |
| `ParametersMatcher` | Method parameter list | `count(int)`, `count(IntRange)` |
| `AnnotationsMatcher` | Multiple annotations | `count(int)`, `count(IntRange)` |
| `InterfacesMatcher` | Implemented interfaces | `count(int)`, `count(IntRange)` |

### Specialized Collection Types

- `StringMatcherList` - String pattern collections with convenient add methods
- `UsingFieldMatcherList` - Field usage patterns in methods
- `NumberEncodeValueMatcherList` - Numeric literal matching
- `StringMatchersGroupList` - Grouped string patterns for batch operations

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt:35-60](), [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt:148-253]()

## DSL Syntax and Builder Patterns

DexKit provides both traditional builder methods and Kotlin DSL syntax for constructing queries.

### Traditional Builder Syntax
```kotlin
ClassMatcher()
    .className("MainActivity")
    .superClass(ClassMatcher().className("AppCompatActivity"))
    .addMethod(MethodMatcher().name("onCreate"))
```

### Kotlin DSL Syntax
```kotlin
ClassMatcher().apply {
    className("MainActivity")
    superClass {
        className("AppCompatActivity")
    }
    addMethod {
        name("onCreate")
        paramCount(1)
    }
}
```

### Property Assignment Syntax
```kotlin
MethodMatcher().apply {
    name = "onCreate"
    modifiers = Modifier.PROTECTED
    paramCount = 1
    usingStrings = listOf("setContentView", "findViewById")
}
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:883-964](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:110-117](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:274-281]()

---

