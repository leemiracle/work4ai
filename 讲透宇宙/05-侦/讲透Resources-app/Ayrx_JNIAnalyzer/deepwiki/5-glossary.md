<!-- source: DeepWiki mcp.deepwiki.com · repo Ayrx/JNIAnalyzer · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JNIAnalyzer/data/jni_all.gdt](JNIAnalyzer/data/jni_all.gdt)
- [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java](JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java)
- [JNIAnalyzer/ghidra_scripts/RegisterNatives.java](JNIAnalyzer/ghidra_scripts/RegisterNatives.java)
- [JNIAnalyzer/src/main/java/me/ayrx/apat/decompiler/DecompilerHelper.java](JNIAnalyzer/src/main/java/me/ayrx/apat/decompiler/DecompilerHelper.java)
- [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIUtils.java](JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIUtils.java)
- [README.md](README.md)

</details>



This page provides comprehensive definitions of JNI, Ghidra, and project-specific terms used throughout the `JNIAnalyzer` codebase. It serves as a technical reference linking conceptual terminology to specific classes, functions, and data structures within the repository.

---

## 1. JNI & Android Runtime Terms

### `JNIEnv`
A pointer to the thread-local Java Native Interface environment structure. It provides the function table through which native code interacts with the Java Virtual Machine (e.g., calling methods, manipulating objects, handling exceptions). In `JNIAnalyzer`, `JNIEnv *` is explicitly injected as the first parameter of all recovered native functions [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:120-121]().

### `JNINativeMethod`
A C struct defined in JNI header files containing three fields: method name (`char* name`), method signature (`char* signature`), and function pointer (`void* fnPtr`). Android native libraries register dynamic native methods by passing arrays of this structure to `RegisterNatives`. The project applies type definitions for this structure via `JNIUtils.applyJNINativeMethodType()` [JNI/src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:44-54]().

### `JavaVM`
A pointer to the Java Virtual Machine invocation interface representation (`JavaVM *`), allowing native threads to attach/detach from the VM. In `JNIAnalyzer`, it is applied as the first parameter type when setting signatures for `JNI_OnLoad` and `JNI_OnUnload` functions [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:151-152]().

### DEX / smali
DEX (Dalvik Executable) is the compiled bytecode format executed by the Android Runtime (ART). Smali is the human-readable assembly representation of DEX bytecode. `JNIAnalyzer` interacts indirectly with DEX through `jadx`, which parses APK files to extract native method declarations [README.md:18-20]().

### Name Mangling & Unicode Mangling
The process of transforming fully qualified Java class and method names into valid C/C++ symbol names suitable for dynamic linking (e.g., converting `com.example.MyClass.myMethod` to `Java_com_example_MyClass_myMethod`). Because Java identifiers can contain characters not allowed in C symbols, special escape sequences are used: underscores are replaced with `_1`, and unicode characters are encoded as `_0XXXX` [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:168-183]().

```mermaid
graph TD
    JavaMethod["Java Method Name & Signature"] -->|Replace '_' with '_1'| EscapeUnderscore["Escaped Underscores"]
    EscapeUnderscore -->|Encode Unicode as '_0XXXX'| MangledName["Mangled Native Symbol Name"]
    MangledName -->|Matched Against| GhidraSymbol["Ghidra Function Listing"]
    
    subclass JavaMethod,EscapeUnderscore,MangledName,GhidraSymbol codeNode
```
*Sources: [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:168-183]()*

---

## 2. Ghidra & Decompiler Architecture

### `DataTypeManager`
Ghidra service and interface responsible for managing data types (structures, primitives, typedefs) within a program or archive context. Retrieved via `DataTypeManagerService` to load JNI type archives [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:27-42]().

### `jni_all.gdt`
A bundled Ghidra Data Type Archive (`.gdt`) stored in the module data directory. It contains pre-defined type definitions for JNI primitives and structures (`JNIEnv`, `JNINativeMethod`, `jobject`, `jint`, etc.) required by analysis scripts [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:39-42]().

### `DecompInterface`
Ghidra's primary interface for invoking the decompiler engine on functions. Configured via `DecompilerHelper.defaultDecompiler()` with syntax tree toggles and simplification styles to inspect intermediate representations [JNIAnalyzer/src/main/java/me/ayrx/apat/decompiler/DecompilerHelper.java:7-18]().

### Image Base
The virtual memory address where a native library (ELF shared object) is loaded in memory. `TraceRegisterNatives.java` uses the image base offset to rebase absolute memory addresses found in JSON trace logs.
*Sources: [README.md:29-33]()*

---

## 3. P-Code & Intermediate Representation

### P-Code
Ghidra's low-level, machine-independent intermediate language. P-code breaks down complex processor instructions into simple, atomic register and memory transfer operations, enabling architecture-agnostic analysis [JNIAnalyzer/ghidra_scripts/RegisterNatives.java:73-84]().

### `HighFunction`
The decompiler's high-level representation of a function, containing high-level variables, control flow graphs, and syntax trees of P-code operations (`PcodeOpAST`) [JNIAnalyzer/ghidra_scripts/RegisterNatives.java:71]().

### `VarnodeAST`
An abstract syntax tree node representing a specific instance of a variable, constant, or register in P-code operations. `RegisterNatives.java` recursively traverses `VarnodeAST` objects to trace the data origin of pointers passed to `RegisterNatives` [JNIAnalyzer/ghidra_scripts/RegisterNatives.java:138-173]().

### `HighParam`
A subclass of `Varnode` representing a function parameter within the high-level decompiler representation. Encountered when a `RegisterNatives` argument traces back to a caller's parameter rather than a static constant [JNIAnalyzer/ghidra_scripts/RegisterNatives.java:143-145]().

```mermaid
graph TD
    Decomp["DecompInterface.decompileFunction()"] --> HF["HighFunction"]
    HF --> Ops["PcodeOpAST (CALLIND)"]
    Ops --> CheckCall["checkRegisterNatives()"]
    CheckCall -->|Extract Arguments| Node["VarnodeAST (methods pointer)"]
    Node --> Process{"processVarnode()"}
    Process -->|Constant| Const["Constant Offset"]
    Process -->|HighParam| Param["VarnodeIsParamException"]
    Param --> TraverseCallers["RegisterNatives.processParam()"]
    
    subclass Decomp,HF,Ops,CheckCall,Node,Process,Const,Param,TraverseCallers codeNode
```
*Sources: [JNIAnalyzer/ghidra_scripts/RegisterNatives.java:69-173]()*

---

## 4. Project-Specific Entities

### `JNIAnalyzer:IGNORE`
A special comment string checked by `JNIAnalyzer.java` during function enumeration. If a function starting with `Java_` contains this tag in its comment, the script skips automated signature application [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:53-56]().

### `MethodsArrayPair`
A helper class defined within `RegisterNatives.java` that bundles a memory address (`addr`) and element count (`length`) representing a discovered `JNINativeMethod` array [JNIAnalyzer/ghidra_scripts/RegisterNatives.java:50-58]().

### `JNIUtils`
A core utility class (`me.ayrx.jnianalyzer.JNIUtils`) instantiated by Ghidra scripts to handle shared operations such as locating/opening the `jni_all` data type archive and applying `JNINativeMethod` array structures to listings [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:17-56]().

### `jadx`
An open-source DEX-to-Java decompiler integrated as a dependency library (`jadx-core`). It parses target APK files to extract native method signatures for `JNIAnalyzer.java` [README.md:18-20]().

---