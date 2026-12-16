<!-- source: DeepWiki mcp.deepwiki.com · repo mstrobel/procyon · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.idea/.name](.idea/.name)
- [.idea/inspectionProfiles/Project_Default.xml](.idea/inspectionProfiles/Project_Default.xml)
- [Procyon.CompilerTools/.gitignore](Procyon.CompilerTools/.gitignore)
- [Procyon.Core/.gitignore](Procyon.Core/.gitignore)
- [Procyon.Core/src/main/java/com/strobel/Procyon.java](Procyon.Core/src/main/java/com/strobel/Procyon.java)
- [Procyon.Decompiler/.gitignore](Procyon.Decompiler/.gitignore)
- [Procyon.Decompiler/build.gradle](Procyon.Decompiler/build.gradle)
- [Procyon.Expressions/.gitignore](Procyon.Expressions/.gitignore)
- [Procyon.Reflection/.gitignore](Procyon.Reflection/.gitignore)
- [README.md](README.md)
- [build.gradle](build.gradle)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)

</details>



This page introduces the Procyon repository: what it is, the five modules it contains, how those modules relate to each other, and where to start depending on your goal. Detailed treatment of each module is in the linked sub-pages.

---

## What Procyon Is

Procyon is a suite of Java metaprogramming tools focused on code generation and analysis. It is built as five Gradle subprojects that share a common version string and group ID (`com.github.mstrobel`). The version is read at build time from the constant `VERSION` in [Procyon.Core/src/main/java/com/strobel/Procyon.java:17]().

The five modules are:

| Gradle subproject | Artifact ID | Purpose |
|---|---|---|
| `Procyon.Core` | `procyon-core` | Shared utilities: strings, collections, freezable objects, path helpers, attached data stores |
| `Procyon.Reflection` | `procyon-reflection` | Rich generic type inspection (`Type<T>`), `TypeBuilder`, bytecode emitter |
| `Procyon.Expressions` | `procyon-expressions` | Declarative expression tree API compiled to executable `Delegate`s |
| `Procyon.CompilerTools` | `procyon-compilertools` | `.class` bytecode reader, IR AST + Java AST, decompiler framework |
| `Procyon.Decompiler` | `procyon-decompiler` | CLI front-end; self-contained fat JAR embedding all dependencies |

Artifacts for the first four modules are published to Maven Central. `procyon-decompiler` is not published as a library; its fat JAR is intended for direct execution.

Sources: [README.md:1-134](), [build.gradle:1-221](), [Procyon.Decompiler/build.gradle:1-17](), [Procyon.Core/src/main/java/com/strobel/Procyon.java:1-22]()

---

## Module Dependency Structure

**Module dependency graph:**

```mermaid
graph TD
    Core["procyon-core\nProcyon.Core"]
    Reflection["procyon-reflection\nProcyon.Reflection"]
    Expressions["procyon-expressions\nProcyon.Expressions"]
    CompilerTools["procyon-compilertools\nProcyon.CompilerTools"]
    Decompiler["procyon-decompiler\nProcyon.Decompiler"]
    JCommander["com.beust:jcommander:1.78\n(external CLI parsing)"]

    Core --> Reflection
    Core --> Expressions
    Core --> CompilerTools
    Reflection --> Expressions
    Reflection --> CompilerTools
    CompilerTools --> Decompiler
    JCommander --> Decompiler
```

Key points:
- `procyon-core` has no internal dependencies; everything else depends on it.
- `procyon-expressions` requires both `procyon-core` and `procyon-reflection` (it uses `TypeBuilder`/`MethodBuilder` for bytecode emission during lambda compilation).
- `procyon-compilertools` contains the full decompiler framework. `procyon-decompiler` is only the CLI wrapper around it.
- `procyon-decompiler`'s `build.gradle` bundles all `compile` dependencies into a single fat JAR via `zipTree` [Procyon.Decompiler/build.gradle:8-10](), with `DecompilerDriver` as `Main-Class` [Procyon.Decompiler/build.gradle:5]().

Sources: [Procyon.Decompiler/build.gradle:1-17](), [build.gradle:35-54]()

---

## Module Summaries

### procyon-core

Provides foundational support used by all other modules. Notable facilities include freezable objects and collections, string/path utilities, and an attached data store mechanism. Has no dependencies on other Procyon modules.

For full build and artifact details, see [Module Structure and Build](#2).

### procyon-reflection

Addresses shortcomings of `java.lang.reflect` for generics inspection. The central abstraction is `Type<T>`, which represents any Java type including parameterized types, wildcards, and arrays. Code generation is available via `TypeBuilder`, `MethodBuilder`, and a low-level bytecode emitter. The API design is based on .NET's `System.Reflection` and `System.Reflection.Emit`.

Example of the generic type API (from [README.md:24-45]()):

```java
final Type<Map> map = Type.of(Map.class);
final Type<Map<String, Integer>> boundMap = map.makeGenericType(Types.String, Types.Integer);
System.out.println(boundMap.getDeclaredMethods().get(1));
// public abstract Integer put(String, Integer)
```

For full documentation, see [Reflection Framework](#4).

### procyon-expressions

Provides a declarative expression tree API for code composition. Expression trees are constructed using factory methods on `Expression`, then compiled into executable callbacks via `LambdaCompiler`. The API is modeled after .NET's `System.Linq.Expressions`.

Example of constructing and compiling a lambda (from [README.md:58-109]()):

```java
final LambdaExpression<Runnable> runnable = lambda(
    Type.of(Runnable.class),
    forEach(item, items, call(...))
);
final Runnable delegate = runnable.compile();
```

For full documentation, see [Expressions Framework](#5).

### procyon-compilertools

The core decompilation library. It reads `.class` bytecode files, constructs a two-layer AST (IR AST → Java AST), applies a transformation pipeline, and renders Java source text. This is the heaviest module and is described in detail in [Java Decompiler](#3).

### procyon-decompiler

A thin CLI wrapper around `procyon-compilertools`. The entry point is `DecompilerDriver.main()`. It packages all dependencies into a single executable JAR.

For CLI usage and programmatic API details, see [CLI Usage and Programmatic API](#3.1).

Sources: [README.md:13-124](), [Procyon.Decompiler/build.gradle:1-17]()

---

## End-to-End Decompilation Flow

For users interested in the decompiler specifically, the following diagram maps the pipeline from command-line invocation to emitted Java source, with the relevant class names at each stage.

**Decompilation pipeline (class-level):**

```mermaid
flowchart TD
    CLI["DecompilerDriver.main()"]
    Opts["CommandLineOptions\n(jcommander parsing)"]
    Settings["DecompilerSettings"]

    subgraph TypeLoading["Type Loading"]
        ITypeLoader["ITypeLoader"]
        Input["InputTypeLoader"]
        Classpath["ClasspathTypeLoader"]
        Jar["JarTypeLoader"]
        ITypeLoader --> Input
        ITypeLoader --> Classpath
        ITypeLoader --> Jar
    end

    MetaSys["MetadataSystem\n(resolves + caches TypeDefinitions)"]
    ClassFileReader["ClassFileReader"]
    TypeDef["TypeDefinition"]

    subgraph Decompile["JavaLanguage decompilation"]
        AstBuilder2["java.ast.AstBuilder"]
        AstMethodBodyBuilder["AstMethodBodyBuilder"]
        IrAstBuilder["ast.AstBuilder.build()"]
        AstOptimizer["AstOptimizer"]
        Pipeline["TransformationPipeline"]
        OutputVisitor["JavaOutputVisitor"]
    end

    CLI --> Opts --> Settings
    Settings --> ITypeLoader
    Settings --> MetaSys
    ITypeLoader --> MetaSys
    MetaSys --> ClassFileReader --> TypeDef
    TypeDef --> AstBuilder2
    AstBuilder2 --> AstMethodBodyBuilder --> IrAstBuilder --> AstOptimizer
    AstOptimizer --> Pipeline --> OutputVisitor
    OutputVisitor --> Out["ITextOutput"]
```

Sources: [README.md:111-124](), [Procyon.Decompiler/build.gradle:1-17]()

---

## Where to Start

| Goal | Starting point |
|---|---|
| Decompile `.class` files from the command line | [CLI Usage and Programmatic API](#3.1) |
| Embed the decompiler in a Java application | [CLI Usage and Programmatic API](#3.1) |
| Understand the full decompilation pipeline | [Java Decompiler](#3) |
| Inspect generic types at runtime | [Type System](#4.1) |
| Generate bytecode or new class types | [Dynamic Type Generation](#4.2) |
| Compose and compile expression trees to callbacks | [Lambda Compilation](#5.2) |
| Understand module builds and artifact publishing | [Module Structure and Build](#2) |

Sources: [README.md:1-134]()

---

## License and Build

All modules are licensed under the **Apache Software License, Version 2.0** [build.gradle:188-190]().

The project uses **Gradle 6.9** [gradle/wrapper/gradle-wrapper.properties:1-6](). The version string for all artifacts is derived at build time from the `VERSION` field in `Procyon.java` [Procyon.Core/src/main/java/com/strobel/Procyon.java:17](), currently `1.0-SNAPSHOT`. Artifacts are deployed to **Maven Central** via Sonatype OSS [build.gradle:154-159]().

Sources: [build.gradle:1-221](), [gradle/wrapper/gradle-wrapper.properties:1-6](), [Procyon.Core/src/main/java/com/strobel/Procyon.java:17]()

---

