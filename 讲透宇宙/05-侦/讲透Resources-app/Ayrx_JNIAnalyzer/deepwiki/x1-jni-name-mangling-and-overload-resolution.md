<!-- source: DeepWiki mcp.deepwiki.com · repo Ayrx/JNIAnalyzer · extra page JNI Name Mangling and Overload Resolution · fetched 2026-11-16 -->

# JNI Name Mangling and Overload Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JNIAnalyzer/data/jni_all.gdt](JNIAnalyzer/data/jni_all.gdt)
- [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java](JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java)
- [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/MethodInformation.java](JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/MethodInformation.java)

</details>



## Purpose and Scope

This page details the implementation of JNI (Java Native Interface) name mangling and overload resolution within the `JNIAnalyzer` Ghidra extension. Specifically, it examines how Java method names, package paths, class names, and type signatures are transformed into C/C++ native symbol names (such as `Java_com_example_MyClass_nativeMethod`) during signature application.

Sources: `[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:168-183]()`

---

## Native Method Name Generation

When `JNIAnalyzer` processes an APK file, it extracts native method declarations via `ParseJNIMethods.parse()` [[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:41]()] and builds a mapping of method names to their respective `MethodInformation` structures [[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:79-89]()]. 

To match these Java methods against the native functions discovered in the Ghidra listing (which typically start with `Java_`), the script invokes `generateNativeMethodName(MethodInformation methodInfo, boolean isOverloaded)` [[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:97](), [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:105]()].

### Transformation Rules

The mangling process applies sequential character replacements and structural formatting:
1. **Underscore Escaping**: All literal underscores (`_`) in the method name are replaced with `_1` [[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:171]()].
2. **Unicode Escape Mangling**: Non-standard characters or unicode sequences are processed via `mangleUnicode` [[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:172]()].
3. **Component Separation**: Package names, class names, and the method name (separated by dots in fully qualified representations) are split and joined using single underscores, prefixed with `Java_` [[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:174-175]()].

Sources: `[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:168-176]()`

---

## Overload Resolution and Argument Signatures

Java allows method overloading (multiple methods with the same name but different parameter types). Because native C/C++ linkers do not natively support function overloading based on parameter types in this context, JNI appends an argument signature suffix when overloads exist.

### Overload Suffix Construction

If the `isOverloaded` flag is evaluated as `true` (determined by checking if multiple `MethodInformation` records share the same `methodName` in `methodMap`) [[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:95-111]()], the native name appends `__` followed by a mangled version of the method's argument signature:
* Underscores (`_`) are replaced with `_1` [[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:180]()].
* Semicolons (`;`) representing end of object types are replaced with `_2` [[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:181]()].
* Array brackets (`[`) are replaced with `_3` [[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:182]()].
* Unicode escapes are applied via `mangleUnicode` [[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:183]()].

```mermaid
graph TD
    A["MethodInformation"] --> B{IsOverloaded}
    B -- "False" --> C["Java_Package_Class_Method"]
    B -- "True" --> D["Java_Package_Class_Method__ArgumentSignature"]
    C --> E["Ghidra Function Lookup"]
    D --> E
```
Sources: `[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:95-112](), [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:177-183]()`

---

## Unicode Escape Sequences (`_0XXXX`)

Java identifiers and signatures can contain characters outside the standard ASCII range. JNI specification requires these characters to be encoded using escape sequences starting with `_0`, followed by the 4-digit hexadecimal representation of the unicode value (e.g., `_0000` or custom unicode transformations handled by `mangleUnicode`).

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
    J["Java Method Name & Signature"]
    end
    
    subgraph "CodeEntitySpace"
    M["MethodInformation.java"] --> N["JNIAnalyzer.java:generateNativeMethodName()"]
    N --> O["_1 (Underscore Escape)"]
    N --> P["_2 (Semicolon Escape)"]
    N --> Q --> R["_0XXXX (Unicode Escape)"]
    end

    J --> M
```
Sources: `[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:168-183](), [src/main/java/me/ayrx/jnianalyzer/MethodInformation.java:1-21]()`

---

