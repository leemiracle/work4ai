<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/JADXecute · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxNodeRef.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxNodeRef.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeMetadata.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeMetadata.java)

</details>



## Purpose and Scope

This page serves as a comprehensive technical reference for the codebase-specific terminology, classes, interfaces, architectural components, and file formats used across the **JADXecute** project. It bridges high-level conceptual names (Natural Language Space) to their precise Java classes and structural modules (Code Entity Space) to assist developers and reverse engineers navigating the source tree.

---

## 1. JADXecute Runtime and GUI Terms

* **`JADXecute`**: The core plugin extension layered on top of JADX v1.4.7 that introduces IDAPython-style dynamic Java code execution capabilities directly inside the Swing GUI (`[README.md:1-49]()`).
* **`userCodeMain`**: The required entrypoint method signature (`public static void userCodeMain(MainWindow mainWindow)`) that user-written scripts must implement to be dynamically invoked by the runtime loader (`[README.md:1-49]()`).
* **`UserCodeLoader`**: The runtime compilation and execution pipeline manager that utilizes Java's `ToolProvider` compiler API to compile user scripts in-memory and invoke their entrypoints (`[README.md:1-49]()`).
* **`MainWindow`**: The primary top-level Swing application frame for `jadx-gui`, holding the tabbed panes, navigation trees, and hosting the JADXecute execution panel (`[README.md:1-49]()`).
* **`token maker`**: JFlex-generated syntax highlighting lexer implementations (such as `SmaliTokenMaker`) integrated with RSyntaxTextArea to provide syntax coloring for Smali and Java code (`[README.md:1-49]()`).
* **`dist/copyExe`**: Custom Gradle build tasks responsible for packaging distribution bundles, copying executables, and assembling platform-specific standalone outputs (`[README.md:1-49]()`).
* **`JADX_VERSION`**: The global version tracker constant used across core and build scripts to identify the underlying engine version (`[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:199-201]()`).

### Diagram: JADXecute Execution Flow

```mermaid
graph TD
    UI["JadxecuteDialog"] -->|"Submits Source"| ULoader["UserCodeLoader"]
    ULoader -->|"Compiles In-Memory"| Compiler["JavaCompiler"]
    Compiler -->|"Loads Bytecode"| ClassLoader["CompiledClassLoader"]
    ClassLoader -->|"Invokes"| Entry["userCodeMain"]
    Entry -->|"Accesses GUI"| Win["MainWindow"]
```
*Sources: `[README.md:1-49](), [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:199-201]()`*

---

## 2. Decompiler API and Metadata Terms

* **`JadxDecompiler`**: The primary public entrypoint facade for loading files, configuring options, managing plugins, and running decompilation passes (`[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:54-231]()`).
* **`JadxArgs`**: The central configuration container holding decompiler settings, input file lists, output directories, and plugin options (`[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:84-105]()`).
* **`ICodeWriter`**: An interface abstracting the emission of decompiled source code lines, indentation, and markup streams (`[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:1-231]()`).
* **`ICodeInfo`**: A data container holding both the generated source code string and its corresponding metadata mapping (`[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:1-231]()`).
* **`ICodeCache`**: Caching abstraction used to store and retrieve previously decompiled `ICodeInfo` objects to avoid redundant processing (`[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:1-231]()`).
* **`ICodeAnnotation`**: An interface representing metadata annotations attached to specific character ranges within generated code (`[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeMetadata.java:1-59]()`).
* **`JavaNode`**: The base API abstract class for high-level language constructs such as classes, methods, and fields exposed to users (`[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:1-231]()`).
* **`JadxNodeRef`**: A concrete reference implementation used to serialize and identify code nodes (classes, methods, fields, packages) across sessions (`[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxNodeRef.java:15-144]()`).

### Diagram: Decompiler API & Metadata Flow

```mermaid
graph TD
    Decompiler["JadxDecompiler"] -->|"Uses"| Args["JadxArgs"]
    Decompiler -->|"Produces"| JavaCls["JavaClass"]
    JavaCls -->|"Extends"| Node["JavaNode"]
    Node -->|"Referenced By"| NodeRef["JadxNodeRef"]
    Decompiler -->|"Writes Code via"| Writer["ICodeWriter"]
    Writer -->|"Outputs"| Info["ICodeInfo"]
    Info -->|"Contains"| Meta["ICodeMetadata"]
    Meta -->|"Stores"| Annot["ICodeAnnotation"]
```
*Sources: `[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:54-231](), [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxNodeRef.java:15-144](), [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeMetadata.java:1-59]()`*

---

## 3. Core IR, Analysis, and Deobfuscation Terms

* **`Deobfuscator`**: The core subsystem responsible for reversing obfuscated identifiers, applying renaming maps, and managing custom presets (`[README.md:1-49]()`).
* **`ClsSet/ClspGraph`**: The serialized classpath index (`.clst` binary format) and graph representation used for type resolution and inheritance analysis (`[README.md:1-49]()`).
* **`AType/AFlag`**: Attribute types (`AType`) and boolean flags (`AFlag`) attached dynamically to intermediate representation (IR) nodes to store compiler state and metadata (`[README.md:1-49]()`).
* **`IDexTreeVisitor`**: The visitor interface implemented by all analysis and transformation passes operating on DEX methods and classes (`[README.md:1-49]()`).
* **`RegionGen`**: The code generator pass that translates structured control flow regions (loops, conditions, blocks) into valid target language statements (`[README.md:1-49]()`).
* **`InsnNode`**: The base representation of an intermediate representation (IR) instruction within basic blocks (`[README.md:1-49]()`).
* **`SSA`**: Static Single Assignment form, an intermediate representation property where every variable is assigned exactly once, utilized during optimization passes (`[README.md:1-49]()`).

### Sources
*Sources: `[README.md:1-49]()`*

---

## 4. Binary Formats and Loaders

* **`smali`**: The human-readable assembly language representation for Dalvik bytecode, supported natively via parsing and generation modules (`[README.md:1-49]()`).
* **`dex`**: The Dalvik Executable format (`.dex`), containing compiled bytecode executed by Android runtime environments (`[README.md:1-49]()`).
* **`ARSC`**: Android Resource table binary format (`resources.arsc`), parsed to extract application resources, strings, and configuration values (`[README.md:1-49]()`).

### Sources
*Sources: `[README.md:1-49]()`*