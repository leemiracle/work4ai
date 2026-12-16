# Page: Overview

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

# Page: Module Structure and Build

# Module Structure and Build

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



This page covers the five Gradle subprojects that make up the Procyon repository, how they depend on each other, how the build version is determined, and how artifacts are produced and published. For runtime usage of individual modules — such as the decompiler pipeline, the reflection API, or expression trees — see pages [3](#3), [4](#4), and [5](#5) respectively.

---

## Subprojects

The repository is a multi-project Gradle build. The root project performs no compilation itself; all meaningful build work is delegated to the five subprojects.

Sources: [build.gradle:56-61](), [.gitignore:1-16]()

| Repository Directory | Maven Artifact ID | Description |
|---|---|---|
| `Procyon.Core/` | `procyon-core` | String/collection utilities, freezable objects, path helpers, attached data stores |
| `Procyon.Reflection/` | `procyon-reflection` | `Type<T>` abstraction, `TypeBuilder`, bytecode emitter |
| `Procyon.Expressions/` | `procyon-expressions` | Declarative expression trees, `LambdaCompiler` → `Delegate` |
| `Procyon.CompilerTools/` | `procyon-compilertools` | `.class` file reading, metadata system, IR AST + Java AST, decompiler framework |
| `Procyon.Decompiler/` | `procyon-decompiler` | CLI front-end; self-contained fat JAR (not published to Maven Central) |

Artifact IDs are derived programmatically from the directory names in `build.gradle`:

[build.gradle:69]()

```
archivesBaseName = "procyon-${(it.name as String).split('\\.')[1].toLowerCase()}"
```

All subprojects share group ID `com.github.mstrobel` and are compiled with `sourceCompatibility = 1.7`.

Sources: [build.gradle:44-45](), [build.gradle:69]()

---

## Dependency Graph

**Subproject Dependency Graph**

```mermaid
graph TD
    ProcyonCore["Procyon.Core\n(procyon-core)"]
    ProcyonReflection["Procyon.Reflection\n(procyon-reflection)"]
    ProcyonExpressions["Procyon.Expressions\n(procyon-expressions)"]
    ProcyonCompilerTools["Procyon.CompilerTools\n(procyon-compilertools)"]
    ProcyonDecompiler["Procyon.Decompiler\n(procyon-decompiler)"]
    JCommander["com.beust:jcommander:1.78\n(external)"]

    ProcyonCore --> ProcyonReflection
    ProcyonCore --> ProcyonExpressions
    ProcyonCore --> ProcyonCompilerTools
    ProcyonReflection --> ProcyonExpressions
    ProcyonReflection --> ProcyonCompilerTools
    ProcyonCompilerTools --> ProcyonDecompiler
    ProcyonCore --> ProcyonDecompiler
    JCommander --> ProcyonDecompiler
```

Sources: [Procyon.Decompiler/build.gradle:13-17]()

`procyon-core` is a transitive dependency of every other module. `procyon-compilertools` does not directly depend on `procyon-expressions`. `procyon-decompiler` pulls in `procyon-compilertools` and `procyon-core` as compile dependencies (plus `jcommander`), but does **not** declare a direct dependency on `procyon-reflection` or `procyon-expressions` — those arrive only transitively through `procyon-compilertools`.

---

## Version Derivation

The build version is not hardcoded in `build.gradle`. Instead, the `getProcyonVersion` closure reads the `VERSION` constant out of the source file `Procyon.Core/src/main/java/com/strobel/Procyon.java` at build time using a regex match on `VERSION\s*=\s*"([^"]+)"`.

Sources: [build.gradle:10-31](), [Procyon.Core/src/main/java/com/strobel/Procyon.java:17]()

**Version Resolution Flow**

```mermaid
flowchart TD
    GradleBuild["build.gradle\ngetProcyonVersion()"]
    SourceFile["Procyon.Core/src/main/java/com/strobel/Procyon.java\nVERSION field"]
    Regex["regex: VERSION\\s*=\\s*\"([^\"]+)\""]
    Resolved["resolved version string\ne.g. 1.0-SNAPSHOT"]
    Fallback["fallback: 1.0-SNAPSHOT\n(if file missing or match fails)"]
    AllProjects["allprojects { version procyonVersion }"]

    GradleBuild --> SourceFile
    SourceFile --> Regex
    Regex -->|"match found"| Resolved
    Regex -->|"no match"| Fallback
    Resolved --> AllProjects
    Fallback --> AllProjects
```

Sources: [build.gradle:10-31](), [Procyon.Core/src/main/java/com/strobel/Procyon.java:17]()

The `Procyon` class exposes the same version string at runtime via its `version()` method, so the build artifact version and runtime-reported version stay in sync.

---

## Artifact Production

Each subproject produces a standard JAR. For all subprojects **except** `Procyon.Decompiler`, two additional JARs are produced:

- `javadocJar` — Javadoc, classifier `javadoc`
- `sourcesJar` — all source files, classifier `sources`

Every JAR includes `License.txt` and `README.md` in its `META-INF/` directory.

Sources: [build.gradle:71-86](), [build.gradle:124-138]()

| Subproject | `jar` | `javadocJar` | `sourcesJar` | Published to Maven Central |
|---|---|---|---|---|
| `Procyon.Core` | ✓ | ✓ | ✓ | ✓ |
| `Procyon.Reflection` | ✓ | ✓ | ✓ | ✓ |
| `Procyon.Expressions` | ✓ | ✓ | ✓ | ✓ |
| `Procyon.CompilerTools` | ✓ | ✓ | ✓ | ✓ |
| `Procyon.Decompiler` | ✓ (fat) | — | — | — |

---

## Fat JAR: `procyon-decompiler`

`Procyon.Decompiler/build.gradle` configures its `jar` task to embed all compile-time dependencies directly into the output JAR. This makes the artifact self-contained and executable without any external classpath.

Sources: [Procyon.Decompiler/build.gradle:1-17]()

The relevant `jar` task configuration:

[Procyon.Decompiler/build.gradle:3-11]()

```groovy
jar {
    manifest {
        attributes 'Main-Class': 'com.strobel.decompiler.DecompilerDriver'
    }
    from {
        configurations.compile.collect { it.isDirectory() ? it : zipTree(it) }
    }
}
```

The `Main-Class` manifest attribute points to `com.strobel.decompiler.DecompilerDriver`, so the JAR is runnable directly with `java -jar procyon-decompiler-<version>.jar`. Because `uploadArchives.enabled = false` is set at the top of `Procyon.Decompiler/build.gradle`, the fat JAR is **not** deployed to Maven Central.

Sources: [Procyon.Decompiler/build.gradle:1](), [Procyon.Decompiler/build.gradle:5]()

**Fat JAR Contents**

```mermaid
graph TD
    FatJar["procyon-decompiler-VERSION.jar\n(fat JAR / runnable)"]

    subgraph "Embedded at build time"
        CoreClasses["procyon-core classes"]
        CompilerClasses["procyon-compilertools classes"]
        ReflectionClasses["procyon-reflection classes\n(transitive)"]
        JCommanderClasses["com.beust:jcommander:1.78 classes"]
    end

    FatJar --> CoreClasses
    FatJar --> CompilerClasses
    FatJar --> ReflectionClasses
    FatJar --> JCommanderClasses
    FatJar --> DecompilerMain["DecompilerDriver (Main-Class)"]
```

Sources: [Procyon.Decompiler/build.gradle:3-17]()

---

## Maven Central Publication

For the four library subprojects, `uploadArchives` is configured to deploy to Sonatype OSSRH (the gateway to Maven Central).

Sources: [build.gradle:146-218]()

| Configuration key | Value / Source |
|---|---|
| Repository (release) | `https://oss.sonatype.org/service/local/staging/deploy/maven2` |
| Repository (snapshot) | `https://oss.sonatype.org/content/repositories/snapshots` |
| Credentials | `procyon.sonatype.username` / `procyon.sonatype.password` (Gradle properties) |
| Signing | Controlled by `-Dprocyon.signing.enabled=true` system property |
| `groupId` | `com.github.mstrobel` |
| License | Apache Software License 2.0 |

POM signing is applied via the Gradle `signing` plugin when `procyon.signing.enabled` is `true`. The root project's `uploadArchives` task is disabled entirely.

Sources: [build.gradle:61](), [build.gradle:67-68](), [build.gradle:140-162]()

---

## Build Output Layout

All subproject build outputs are placed under a single top-level `build/` directory in the repository root:

[build.gradle:40]()

```
buildDir = rootDir.canonicalPath + "/build/" + rootProject.relativePath(projectDir.canonicalPath)
```

This produces the layout:

```
build/
  Procyon.Core/
  Procyon.Reflection/
  Procyon.Expressions/
  Procyon.CompilerTools/
  Procyon.Decompiler/
```

Sources: [build.gradle:40]()

---

## Build Toolchain

| Tool | Version |
|---|---|
| Gradle | 6.9 (via wrapper) |
| Java source compatibility | 1.7 |
| Test framework | JUnit 4.13.2 |

Sources: [gradle/wrapper/gradle-wrapper.properties:1](), [build.gradle:45](), [build.gradle:52]()

---

# Page: Java Decompiler

# Java Decompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/.name](.idea/.name)
- [.idea/inspectionProfiles/Project_Default.xml](.idea/inspectionProfiles/Project_Default.xml)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/InputTypeLoader.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/InputTypeLoader.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/StackBehavior.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/StackBehavior.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClassFileReader.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClassFileReader.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClasspathTypeLoader.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClasspathTypeLoader.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CommonTypeReferences.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CommonTypeReferences.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CoreMetadataFactory.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CoreMetadataFactory.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/DeobfuscationUtilities.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/DeobfuscationUtilities.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/JarTypeLoader.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/JarTypeLoader.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataSystem.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataSystem.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodBinder.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodBinder.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/TypeDefinition.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/TypeDefinition.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/TypeReference.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/TypeReference.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/Decompiler.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/Decompiler.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerSettings.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerSettings.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstBuilder.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstBuilder.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstCode.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstCode.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizationStep.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizationStep.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizer.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizer.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Inlining.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Inlining.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/PatternMatching.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/PatternMatching.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/TypeAnalysis.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/TypeAnalysis.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeAstLanguage.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeAstLanguage.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeLanguage.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeLanguage.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/Languages.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/Languages.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaLanguage.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaLanguage.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/InsertParenthesesVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/InsertParenthesesVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/Keys.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/Keys.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ConditionalTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ConditionalTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/DecompilerTest.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/DecompilerTest.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/HandlerTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/HandlerTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SyncTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SyncTests.java)
- [Procyon.Decompiler/src/main/java/com/strobel/decompiler/CommandLineOptions.java](Procyon.Decompiler/src/main/java/com/strobel/decompiler/CommandLineOptions.java)
- [Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java](Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java)
- [README.md](README.md)

</details>



This page describes the decompiler subsystem as a whole: its overall architecture, the two-layer AST design, and the pipeline from a `.class` file to rendered Java source text. It serves as the entry point for the more detailed sub-pages that cover each individual stage.

For CLI usage and programmatic entry points, see [CLI Usage and Programmatic API](#3.1). For the type loading and metadata system, see [Type Loading and Metadata System](#3.2). For bytecode analysis, see [Bytecode Analysis](#3.3).

---

## Purpose

The Java decompiler reconstructs human-readable Java source from compiled `.class` bytecode. It is implemented primarily in the `procyon-compilertools` module, with the `procyon-decompiler` module providing a standalone CLI front-end. The decompiler accepts individual `.class` files, type names on the classpath, or entire `.jar` archives as input, and produces `.java` source either to stdout or to a directory tree.

---

## Module Boundaries

The decompiler spans two modules:

| Module | Role |
|---|---|
| `procyon-compilertools` | All decompilation logic: bytecode reading, IR AST, Java AST, transforms, rendering |
| `procyon-decompiler` | CLI driver only; packages all dependencies into a self-contained fat JAR |

The entry point is `DecompilerDriver.main()` in [Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java:44-155]().

---

## High-Level Pipeline

The decompilation process flows through five distinct stages, each of which is described in a dedicated sub-page.

**Diagram: End-to-End Decompilation Pipeline**

```mermaid
flowchart TD
    A["DecompilerDriver.main()"] --> B["CommandLineOptions\n(JCommander parse)"]
    B --> C["DecompilerSettings\n+ DecompilationOptions"]
    C --> D["ITypeLoader\n(InputTypeLoader / JarTypeLoader)"]
    D --> E["MetadataSystem\n.lookupType() / .resolve()"]
    E --> F["ClassFileReader\n(parses .class bytecode)"]
    F --> G["TypeDefinition\n(fields, methods, attributes)"]
    G --> H{"Language selection\n(DecompilerSettings.getLanguage())"}
    H -->|"Languages.java()"| I["JavaLanguage.decompileType()"]
    H -->|"Languages.bytecode()"| J["BytecodeLanguage.decompileType()"]
    H -->|"Languages.bytecodeAst()"| K["BytecodeAstLanguage.decompileType()"]
    I --> L["java.ast.AstBuilder\n(builds TypeDeclaration)"]
    L --> M["AstMethodBodyBuilder\n(bridges IR to Java AST)"]
    M --> N["ast.AstBuilder.build()\n(constructs IR Block)"]
    N --> O["AstOptimizer.optimize()\n(TypeAnalysis + passes)"]
    O --> P["transformBlock()\n(IR → Java AST nodes)"]
    P --> Q["TransformationPipeline\n.runTransformations()"]
    Q --> R["JavaOutputVisitor\n(renders Java source)"]
    R --> S["ITextOutput\n(stdout or file)"]
```

Sources: [Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java:44-155](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerSettings.java:27-220](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/Languages.java]()

---

## Two-Layer AST Architecture

The most important structural feature of the decompiler is its use of **two distinct, sequential AST representations**. Each layer has a defined purpose, and neither is bypassed.

**Diagram: Two-Layer AST Architecture (Class Names and Packages)**

```mermaid
graph LR
    subgraph IRLayer["Layer 1 — IR AST  (com.strobel.decompiler.ast)"]
        direction TB
        Block["Block"]
        BasicBlock["BasicBlock"]
        Loop["Loop"]
        Condition["Condition"]
        TryCatchBlock["TryCatchBlock"]
        CatchBlock["CatchBlock"]
        Expression["Expression"]
        AstCode["AstCode\n(~200 opcodes)"]
        Variable["Variable"]
        Block --> Loop & Condition & TryCatchBlock & BasicBlock & Expression
        TryCatchBlock --> CatchBlock
        Expression --> AstCode
        Expression --> Variable
    end

    subgraph JavaLayer["Layer 2 — Java AST  (com.strobel.decompiler.languages.java.ast)"]
        direction TB
        CompilationUnit["CompilationUnit"]
        TypeDeclaration["TypeDeclaration"]
        MethodDeclaration["MethodDeclaration"]
        BlockStatement["BlockStatement"]
        JavaExpr["Expression subtypes\n(BinaryOperatorExpression, etc.)"]
        CompilationUnit --> TypeDeclaration --> MethodDeclaration --> BlockStatement --> JavaExpr
    end

    IRLayer -->|"AstMethodBodyBuilder\n.createMethodBody()"| JavaLayer
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstBuilder.java:60-130](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstCode.java:24-321](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java:50-125]()

### Layer 1 — IR AST

The IR AST lives in the `com.strobel.decompiler.ast` package. It is a typed, tree-shaped representation of method bodies built directly from bytecode, with control flow already reconstructed into structured nodes.

| IR Node Type | Purpose |
|---|---|
| `Block` | Ordered list of child nodes; root of every method body |
| `BasicBlock` | A straight-line sequence with a leading `Label` and a trailing branch |
| `Loop` | `while`/`do-while` shape with an optional `condition` `Expression` |
| `Condition` | `if/else` shape with a condition `Expression` and true/false `Block`s |
| `TryCatchBlock` | try + `CatchBlock` list + optional finally `Block` |
| `Expression` | Leaf or composite node carrying an `AstCode` opcode and child `Expression` arguments |
| `Variable` | Represents a local variable or parameter; carries type information |

`Expression` nodes carry an `AstCode` operand (see [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstCode.java:24-321]()). The `AstCode` enum has two categories:

- **Raw opcodes** with a `__` prefix (e.g., `__IAdd`, `__ALoad0`) — these map directly to JVM instructions and are normalized away during optimization.
- **Virtual opcodes** without a prefix (e.g., `Add`, `Load`, `Store`, `InvokeVirtual`, `InitObject`) — these are the canonical high-level IR operations used by later stages.

#### IR Construction

`ast.AstBuilder.build()` (in [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstBuilder.java:60-130]()) is the static entry point. Given a `MethodBody`, it:

1. Copies and remaps instructions.
2. Inlines `jsr`/`ret` subroutines (`inlineSubroutines()`).
3. Runs `FinallyInlining`.
4. Builds a `ControlFlowGraph` using `ControlFlowGraphBuilder`.
5. Performs stack analysis (`performStackAnalysis()`).
6. Converts the flat bytecode list into a structured tree (`convertToAst()`).

#### IR Optimization

`AstOptimizer.optimize()` in [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizer.java:41-347]() applies an ordered sequence of passes enumerated in `AstOptimizationStep` ([Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizationStep.java:19-83]()). The major phase groups are:

| Phase | Key Steps |
|---|---|
| Pre-inference cleanup | `RemoveRedundantCode`, `ReduceBranchInstructionSet`, `InlineVariables`, `CopyPropagation` |
| Type inference | `TypeInference` → `TypeAnalysis.run()` |
| Block-level optimizations | `SimplifyShortCircuit`, `SimplifyTernaryOperator`, `TransformObjectInitializers`, `TransformArrayInitializers`, `IntroducePostIncrement`, `InlineLambdas` |
| Control flow | `FindLoops`, `FindConditions`, `FlattenNestedMovableBlocks` |
| Goto elimination | `GotoRemoval`, `GotoRemoval2` (via `GotoRemoval.removeGotos()`) |
| Post-cleanup | `RecombineVariables`, `CleanUpTryBlocks`, `InlineVariables3`, `TypeInference2` |

`TypeAnalysis.run()` ([Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/TypeAnalysis.java:74-96]()) infers types for every `Expression` and `Variable` in the IR tree by building a dependency graph and iterating to a fixed point. It respects existing metadata from `LocalVariableTable` and `LocalVariableTypeTable` attributes when present.

The `Inlining` class ([Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Inlining.java:38-500]()) handles variable inlining by tracking load and store counts per `Variable` and substituting the assigned expression directly at the single use site when safe to do so.

`PatternMatching` ([Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/PatternMatching.java:33-500]()) provides stateless helper methods (`match()`, `matchGetArgument()`, `matchStore()`, `matchLoad()`, etc.) used throughout the optimizer to recognize IR patterns structurally.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizer.java:41-347](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizationStep.java:19-83](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/TypeAnalysis.java:74-96](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Inlining.java:38-130]()

---

### Layer 2 — Java AST

The Java AST lives in the `com.strobel.decompiler.languages.java.ast` package and represents complete Java source constructs. It is not a transformation of the IR AST directly — the IR AST is used to build method bodies, while the Java AST is independently constructed from `TypeDefinition` metadata for the surrounding class structure.

`java.ast.AstBuilder` ([Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java:50-150]()) constructs the top-level tree:

- `addType(TypeDefinition)` → calls `createType()` → `createTypeNoCache()` → `createTypeCore()`, producing a `TypeDeclaration`.
- Method bodies are filled in by `AstMethodBodyBuilder.createMethodBody()`, which calls `ast.AstBuilder.build()` on the IR side and bridges the result into `BlockStatement` nodes.
- `runTransformations()` delegates to `TransformationPipeline.runTransformationsUntil()` and then applies `InsertParenthesesVisitor` for precedence-correct parenthesization.

AST nodes carry typed metadata via `Keys` ([Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/Keys.java]()) attached through a `putUserData`/`getUserData` mechanism. For example, a `TypeDeclaration` node carries a `Keys.TYPE_DEFINITION` key pointing back to its `TypeDefinition`.

After the transformation pipeline runs, `JavaOutputVisitor` traverses the final Java AST and writes text to an `ITextOutput`.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java:50-125](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/Keys.java]()

---

## Alternative Output Modes

`DecompilerSettings.getLanguage()` ([Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerSettings.java:105-111]()) defaults to `Languages.java()` but can be switched:

| Language | Class | Output |
|---|---|---|
| Java (default) | `JavaLanguage` | Decompiled `.java` source |
| Bytecode | `BytecodeLanguage` | Disassembled bytecode listing |
| Bytecode AST | `BytecodeAstLanguage` | IR AST dump (optimized or raw) |

`BytecodeLanguage` ([Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeLanguage.java:41-146]()) outputs a structured disassembly including the constant pool, type attributes, local variable tables, and raw instructions — all driven by the same `TypeDefinition` that `JavaLanguage` uses.

`BytecodeAstLanguage` dumps the IR AST after the `ast.AstBuilder` and optionally `AstOptimizer` have run, and is useful for debugging the decompiler pipeline itself.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeLanguage.java:41-146](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerSettings.java:105-111]()

---

## Component Map

**Diagram: Key Classes and Their Locations**

```mermaid
graph TD
    subgraph CLI["procyon-decompiler"]
        DDrv["DecompilerDriver\n(DecompilerDriver.java)"]
        CLO["CommandLineOptions\n(CommandLineOptions.java)"]
        DDrv --> CLO
    end

    subgraph Settings["Configuration"]
        DS["DecompilerSettings\n(DecompilerSettings.java)"]
        DO["DecompilationOptions\n(DecompilationOptions.java)"]
    end

    subgraph TypeLoad["Type Loading (assembler/metadata)"]
        ITL["ITypeLoader"]
        InTL["InputTypeLoader"]
        CPTL["ClasspathTypeLoader"]
        JTL["JarTypeLoader"]
        MS["MetadataSystem"]
        CFR["ClassFileReader"]
        TD["TypeDefinition"]
        ITL --> InTL & CPTL & JTL
        MS --> CFR --> TD
    end

    subgraph IRAST["IR AST (decompiler/ast)"]
        IRAst["ast.AstBuilder\n.build()"]
        AstOpt["AstOptimizer\n.optimize()"]
        TA["TypeAnalysis\n.run()"]
        GR["GotoRemoval\n.removeGotos()"]
        Inl["Inlining"]
        AstCode2["AstCode (enum)"]
        AstOptStep["AstOptimizationStep (enum)"]
        IRAst --> AstOpt
        AstOpt --> TA & GR & Inl
        AstOpt --> AstOptStep
    end

    subgraph JavaAST["Java AST (languages/java/ast)"]
        JAAst["java.ast.AstBuilder\n.addType()"]
        AMBB["AstMethodBodyBuilder\n.createMethodBody()"]
        TP["TransformationPipeline\n.runTransformations()"]
        IPV["InsertParenthesesVisitor"]
        JOV["JavaOutputVisitor"]
        JAAst --> AMBB --> IRAst
        JAAst --> TP --> IPV --> JOV
    end

    DDrv --> DS & DO
    DS --> ITL
    DS --> MS
    TD --> JAAst
```

Sources: [Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java:44-155](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstBuilder.java:60-130](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizer.java:41-347](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java:50-125]()

---

## Sub-Page Index

| Sub-page | Covers |
|---|---|
| [CLI Usage and Programmatic API](#3.1) | `DecompilerDriver`, `CommandLineOptions`, `Decompiler` convenience class, `DecompilerSettings`, `DecompilationOptions` |
| [Type Loading and Metadata System](#3.2) | `ITypeLoader`, `InputTypeLoader`, `ClasspathTypeLoader`, `JarTypeLoader`, `MetadataSystem`, `ClassFileReader`, `CommonTypeReferences`, `MethodBinder` |
| [Bytecode Analysis](#3.3) | `OpCode`, `Instruction`, `MethodReader`, `StackMappingVisitor`, `ControlFlowGraphBuilder`, `ExceptionHandlerMapper` |
| [IR AST: Construction, Type Analysis, and Optimization](#3.4) | `ast.AstBuilder.build()`, `TypeAnalysis`, `AstOptimizer`, `GotoRemoval`, `AstCode`, `PatternMatching`, `Variable` |
| [Java AST Construction](#3.5) | `java.ast.AstBuilder`, `AstMethodBodyBuilder`, `Keys`, `TransformationPipeline` invocation |
| [AST Transformation Pipeline](#3.6) | All transforms registered in `TransformationPipeline`, ordered overview |
| [Control Flow and Loop Transforms](#3.6.1) | `ConvertLoopsTransform`, `TryWithResourcesTransform`, `BreakTargetRelocation`, `DeclareVariablesTransform` |
| [Cast, Boxing, and Expression Simplification Transforms](#3.6.2) | `RemoveRedundantCastsTransform`, `RemoveImplicitBoxingTransform`, `SimplifyArithmeticExpressionsTransform`, `SimplifyAssignmentsTransform` |
| [Class Structure Transforms](#3.6.3) | `EliminateSyntheticAccessorsTransform`, `IntroduceInitializersTransform`, `EnumRewriterTransform`, `RewriteRecordClassesTransform` |
| [Java Source Output and Rendering](#3.7) | `JavaOutputVisitor`, `ITextOutput`, `DecompilerHelpers`, `AnsiTextOutput`, `InsertParenthesesVisitor`, `ConstantPoolPrinter` |

---

# Page: CLI Usage and Programmatic API

# CLI Usage and Programmatic API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/InputTypeLoader.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/InputTypeLoader.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/StackBehavior.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/StackBehavior.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClasspathTypeLoader.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClasspathTypeLoader.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CommonTypeReferences.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CommonTypeReferences.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/DeobfuscationUtilities.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/DeobfuscationUtilities.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/JarTypeLoader.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/JarTypeLoader.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataSystem.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataSystem.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodBinder.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodBinder.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/Decompiler.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/Decompiler.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerSettings.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerSettings.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeAstLanguage.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeAstLanguage.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/Languages.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/Languages.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaLanguage.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaLanguage.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/Keys.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/Keys.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/DecompilerTest.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/DecompilerTest.java)
- [Procyon.Decompiler/src/main/java/com/strobel/decompiler/CommandLineOptions.java](Procyon.Decompiler/src/main/java/com/strobel/decompiler/CommandLineOptions.java)
- [Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java](Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java)

</details>



This page covers the two entry points into Procyon's decompiler: the command-line interface provided by `DecompilerDriver` and the programmatic Java API centered on `Decompiler`, `DecompilerSettings`, and `DecompilationOptions`. It also describes how output languages are selected via the `Languages` factory.

For details on how types are resolved from `.class` files and JAR archives, see [Type Loading and Metadata System](#3.2). For how the decompiled AST is rendered to text, see [Java Source Output and Rendering](#3.7).

---

## CLI Entry Point

The decompiler's `main` method lives in `DecompilerDriver`.

**Flow from command line to decompiled output:**

```mermaid
flowchart TD
    A["main(args)"]
    B["CommandLineOptions\n(JCommander parse)"]
    C["DecompilerSettings\n(built from options)"]
    D["DecompilationOptions\n(wraps settings)"]
    E{"--jar-file\nor .jar input?"}
    F["decompileJar()\nIterates JarEntry list"]
    G["decompileType()\nResolves TypeDefinition"]
    H["Language.decompileType()\nvia settings.getLanguage()"]
    I["createWriter()\nstdout or FileOutputWriter"]
    J["LineNumberFormatter\n(if -ln or -sl)"]

    A --> B --> C --> D --> E
    E -- yes --> F --> G
    E -- no --> G
    G --> I --> H --> J
```

Sources: [Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java:44-155]()

### Input Specification

The positional arguments to `DecompilerDriver` accept any mix of:

| Input form | Example | Notes |
|---|---|---|
| Fully-qualified class name | `java.util.ArrayList` | Resolved via `MetadataSystem.lookupType()` |
| Internal (slash) name | `java/util/ArrayList` | Same resolution path |
| Path to `.class` file | `path/to/Foo.class` | Loaded directly by `InputTypeLoader` |
| Path to `.jar` file | `path/to/lib.jar` | Delegates to `decompileJar()` |

Single-character inputs are treated as primitive type descriptors and resolved via `MetadataParser.parseTypeDescriptor()` to work around a class-name collision with primitive descriptors.

Sources: [Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java:280-300]()

---

## CommandLineOptions Reference

`CommandLineOptions` is parsed by [JCommander](https://jcommander.org/) and holds all CLI flags. The class lives in:

[Procyon.Decompiler/src/main/java/com/strobel/decompiler/CommandLineOptions.java:25-444]()

**Output mode flags:**

| Flag(s) | Field | Effect |
|---|---|---|
| `-b`, `--bytecode-ast` | `_bytecodeAst` | Emit IR AST instead of Java |
| `-u`, `--unoptimized` | `_unoptimized` | Emit unoptimized IR AST (requires `-b`) |
| `-r`, `--raw-bytecode` | `_rawBytecode` | Emit raw JVM bytecode listing |

**Java output control flags:**

| Flag(s) | Field | Effect |
|---|---|---|
| `-ci`, `--collapse-imports` | `_collapseImports` | Wildcard imports |
| `-eta`, `--explicit-type-arguments` | `_forceExplicitTypeArguments` | Always emit generic type args |
| `-ec`, `--retain-explicit-casts` | `_retainRedundantCasts` | Suppress redundant cast removal |
| `-fsb`, `--flatten-switch-blocks` | `_flattenSwitchBlocks` | Drop braces on switch sections |
| `-ss`, `--show-synthetic` | `_showSyntheticMembers` | Emit `synthetic` members |
| `-ent`, `--exclude-nested` | `_excludeNestedTypes` | Skip nested type decompilation |
| `-ps`, `--retain-pointless-switches` | `_retainPointlessSwitches` | Keep single-case switch statements |
| `-sm`, `--simplify-member-references` | `_simplifyMemberReferences` | Drop redundant type qualifiers (experimental) |
| `-fq`, `--force-qualified-references` | `_forceFullyQualifiedReferences` | Always use fully-qualified names |
| `-mv`, `--merge-variables` | `_mergeVariables` | Merge variable slots aggressively |
| `--disable-foreach` | `_disableForEachTransforms` | Suppress for-each loop rewrites |
| `--text-block-line-min` | `_textBlockLineMinimum` | Min newlines before text block (default: 3; 0 to disable) |
| `--compiler-target` | `_compilerTargetOverride` | Override Java version target (e.g., `1.8`, `11`) |

**File and output flags:**

| Flag(s) | Field | Effect |
|---|---|---|
| `-o`, `--output-directory` | `_outputDirectory` | Write `.java` files to directory tree |
| `-jar`, `--jar-file` | `_jarFile` | (Deprecated) decompile an entire JAR |
| `-ln`, `--with-line-numbers` | `_includeLineNumbers` | Annotate with original line numbers |
| `-sl`, `--stretch-lines` | `_stretchLines` | Stretch output to match original lines (requires `-o`) |
| `-dl`, `--debug-line-numbers` | `_showDebugLineNumbers` | Inline line number comments |
| `--unicode` | `_isUnicodeOutputEnabled` | Allow non-ASCII characters unescaped |
| `-lc`, `--light` | `_useLightColorScheme` | ANSI colors for light terminal backgrounds |

**Raw bytecode detail flags** (only effective with `-r`):

| Flag(s) | Field |
|---|---|
| `-cp`, `--constant-pool` | `_showConstantPool` |
| `-lv`, `--local-variables` | `_showLocalVariableDetails` |
| `-ta`, `--type-attributes` | `_showTypeAttributes` |
| `-v`, `--verbose` | `_verbose` (enables all of the above) |

**Diagnostic and performance flags:**

| Flag(s) | Field | Effect |
|---|---|---|
| `-ll`, `--log-level` | `_logLevel` | 0=SEVERE, 1=FINE, 2=FINER, 3=FINEST |
| `-eml`, `--eager-method-loading` | `_isEagerMethodLoadingEnabled` | Pre-load all method bodies (faster for archives) |
| `--version` | `_printVersion` | Print version and exit |
| `-?`, `--help` | `_printUsage` | Print usage and exit |

### Output: File vs. Stdout

When `-o` is provided, each type is written to a file under the directory tree mirroring the package structure (e.g., `com/example/Foo.java`). The driver uses `FileOutputWriter` for this path. Without `-o`, a single `OutputStreamWriter` wrapping `System.out` is used, and ANSI color escapes are applied via `AnsiTextOutput`.

Sources: [Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java:308-414]()

---

## JAR Decompilation

Decompiling a JAR uses `decompileJar()`, which:
1. Opens the JAR as a `JarFile`.
2. Wraps the type loader in a `CompositeTypeLoader(new JarTypeLoader(jar), oldTypeLoader)` so types within the JAR resolve each other.
3. Forces `showSyntheticMembers` to `false` for the duration.
4. Iterates `JarEntry` names, calling `decompileType()` for each `.class` entry.
5. Recreates `MetadataSystem` every 100 classes to prevent memory accumulation (`NoRetryMetadataSystem`).

`NoRetryMetadataSystem` is a local subclass of `MetadataSystem` that caches failed lookups to avoid redundant resolution attempts on broken class references.

Sources: [Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java:215-269](), [Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java:459-483]()

---

## Programmatic API

### `Decompiler` — Convenience Class

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/Decompiler.java:24-72]()

`Decompiler` provides two static methods:

```
Decompiler.decompile(String internalName, ITextOutput output)
Decompiler.decompile(String internalName, ITextOutput output, DecompilerSettings settings)
```

The no-settings overload uses a default `DecompilerSettings` instance. Internally, it:
1. Creates an `InputTypeLoader` (or uses `settings.getTypeLoader()` if set).
2. Constructs a `MetadataSystem` with that loader.
3. Resolves the `TypeDefinition`.
4. Calls `DeobfuscationUtilities.processType()`.
5. Builds a `DecompilationOptions` and delegates to `settings.getLanguage().decompileType()`.

**Programmatic decompilation flow:**

```mermaid
flowchart LR
    A["Decompiler.decompile()"]
    B["DecompilerSettings\n.getTypeLoader()"]
    C["MetadataSystem\n(typeLoader)"]
    D["MetadataSystem\n.lookupType(internalName)"]
    E["TypeReference\n.resolve()"]
    F["TypeDefinition"]
    G["DeobfuscationUtilities\n.processType()"]
    H["DecompilationOptions\n.setSettings()"]
    I["Language\n.decompileType(TypeDefinition, ITextOutput, options)"]
    J["ITextOutput"]

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/Decompiler.java:29-71]()

### `DecompilerSettings`

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerSettings.java:27-258]()

`DecompilerSettings` is the primary configuration object for the programmatic API. It maps almost 1:1 to the `CommandLineOptions` fields:

| Setting method | Default | CLI equivalent |
|---|---|---|
| `setLanguage(Language)` | `Languages.java()` | `-b`, `-r` |
| `setTypeLoader(ITypeLoader)` | `null` (falls back to `InputTypeLoader`) | — |
| `setOutputDirectory(String)` | `null` | `-o` |
| `setShowSyntheticMembers(boolean)` | `false` | `-ss` |
| `setExcludeNestedTypes(boolean)` | `false` | `-ent` |
| `setForceExplicitImports(boolean)` | `false` | `-ci` (inverted) |
| `setForceExplicitTypeArguments(boolean)` | `false` | `-eta` |
| `setRetainRedundantCasts(boolean)` | `false` | `-ec` |
| `setFlattenSwitchBlocks(boolean)` | `false` | `-fsb` |
| `setRetainPointlessSwitches(boolean)` | `false` | `-ps` |
| `setMergeVariables(boolean)` | `false` | `-mv` |
| `setDisableForEachTransforms(boolean)` | `false` | `--disable-foreach` |
| `setSimplifyMemberReferences(boolean)` | `false` | `-sm` |
| `setForceFullyQualifiedReferences(boolean)` | `false` | `-fq` |
| `setUnicodeOutputEnabled(boolean)` | `false` | `--unicode` |
| `setIncludeLineNumbersInBytecode(boolean)` | `true` | `-ln` |
| `setTextBlockLineMinimum(int)` | `3` | `--text-block-line-min` |
| `setForcedCompilerTarget(CompilerTarget)` | `null` | `--compiler-target` |
| `setJavaFormattingOptions(JavaFormattingOptions)` | `null` | — |
| `setBytecodeOutputOptions(BytecodeOutputOptions)` | `null` | `-v`, `-cp`, etc. |
| `setOutputFileHeaderText(String)` | `null` | (banner text) |

The static helper `DecompilerSettings.javaDefaults()` creates a settings object with `JavaFormattingOptions.createDefault()` already applied.

### `DecompilationOptions`

`DecompilationOptions` is a thin wrapper that carries a `DecompilerSettings` reference and a `fullDecompilation` flag:

```
options.setSettings(settings);
options.setFullDecompilation(true);
```

When `fullDecompilation` is `false`, only type-level structure (fields, method signatures) is decompiled without method bodies. This is used internally when building stub references to nested types.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/Decompiler.java:61-64](), [Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java:118-125]()

---

## Language Selection

The `Languages` factory class [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/Languages.java:24-73]() provides static accessors for the available output languages:

**Language modes and their relationships:**

```mermaid
graph TD
    S["DecompilerSettings\n.getLanguage()"]
    J["JavaLanguage\nLanguages.java()\n→ .java files"]
    BA["BytecodeAstLanguage\nLanguages.bytecodeAst()\n→ .jvm files"]
    BAU["BytecodeAstLanguage (Unoptimized)\nLanguages.bytecodeAstUnoptimized()\n→ .jvm files"]
    B["BytecodeLanguage\nLanguages.bytecode()\n→ .class listings"]

    S --> J
    S --> BA
    S --> BAU
    S --> B

    BA -- "AstOptimizer fully applied" --> BA
    BAU -- "AstOptimizer stopped at step 0" --> BAU
```

| Language | Factory method | File ext | CLI flag |
|---|---|---|---|
| `JavaLanguage` | `Languages.java()` | `.java` | (default) |
| `BytecodeAstLanguage` | `Languages.bytecodeAst()` | `.jvm` | `-b` |
| `BytecodeAstLanguage` (unoptimized) | `Languages.bytecodeAstUnoptimized()` | `.jvm` | `-b -u` |
| `BytecodeLanguage` | `Languages.bytecode()` | — | `-r` |

`Languages.java()` is the default when `DecompilerSettings.getLanguage()` is called and no language has been set explicitly. All language implementations extend the abstract `Language` class and must implement `decompileType(TypeDefinition, ITextOutput, DecompilationOptions)`.

`BytecodeAstLanguage.getDebugLanguages()` returns an extended list of incremental languages, each aborting the `AstOptimizer` at a different step — used by GUI tools for step-by-step inspection.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/Languages.java:24-73](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeAstLanguage.java:296-310](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerSettings.java:105-111]()

### Language Selection in the CLI

[Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java:107-116]()

```
if (options.isRawBytecode())
    settings.setLanguage(Languages.bytecode())
else if (options.isBytecodeAst())
    settings.setLanguage(options.isUnoptimized()
        ? Languages.bytecodeAstUnoptimized()
        : Languages.bytecodeAst())
// else: JavaLanguage is the default
```

---

## Key Class Relationships

The diagram below maps the main entry points and configuration objects to their source files:

```mermaid
graph LR
    CLI["DecompilerDriver\n(main entry point)"]
    CO["CommandLineOptions\n(JCommander @Parameter)"]
    DS["DecompilerSettings\n(all config state)"]
    DO["DecompilationOptions\n(settings + fullDecompilation)"]
    DV["Decompiler\n(convenience static API)"]
    MS["MetadataSystem\n(type resolution cache)"]
    ITL["InputTypeLoader\n(file + classpath fallback)"]
    LANG["Languages\n(factory for Language instances)"]
    JL["JavaLanguage\n(.decompileType → AstBuilder)"]
    BL["BytecodeLanguage"]
    BAL["BytecodeAstLanguage"]

    CLI --> CO
    CLI --> DS
    CLI --> DO
    DV --> DS
    DV --> DO
    DV --> MS
    DS --> LANG
    DS --> ITL
    DS --> JL
    MS --> ITL
    LANG --> JL
    LANG --> BL
    LANG --> BAL
    DO --> DS
```

Sources: [Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java:44-155](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/Decompiler.java:24-72](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerSettings.java:27-258](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/Languages.java:24-73]()

---

## Output Infrastructure

### `ITextOutput` and Writers

The decompiler writes through `ITextOutput`. Two concrete implementations are used in `DecompilerDriver.decompileType()`:

- **`PlainTextOutput`** — Used when writing to a file (`FileOutputWriter`). No terminal escape codes.
- **`AnsiTextOutput`** — Used when writing to stdout. Supports `ColorScheme.DARK` (default) or `ColorScheme.LIGHT` (flag `-lc`).

Unicode output is controlled by `settings.isUnicodeOutputEnabled()` and flows into both the `ITextOutput` and the `OutputStreamWriter` charset selection.

Sources: [Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java:308-335]()

### Line Number Post-Processing

When `-ln` (line numbers as comments) or `-sl` (stretch lines) is requested and output is going to a file, the driver calls `LineNumberFormatter.reformatFile()` after the initial decompilation pass. This reformats the already-written file using the `LineNumberPosition` list returned by `Language.decompileType()`.

Sources: [Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java:341-363]()

---

# Page: Type Loading and Metadata System

# Type Loading and Metadata System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/InputTypeLoader.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/InputTypeLoader.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/flowanalysis/ControlFlowGraphBuilder.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/flowanalysis/ControlFlowGraphBuilder.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/Instruction.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/Instruction.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/OpCode.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/OpCode.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/StackBehavior.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/StackBehavior.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/StackMappingVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/StackMappingVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClassFileReader.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClassFileReader.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClasspathTypeLoader.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClasspathTypeLoader.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CommonTypeReferences.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CommonTypeReferences.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CoreMetadataFactory.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CoreMetadataFactory.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/DeobfuscationUtilities.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/DeobfuscationUtilities.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ExceptionHandlerMapper.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ExceptionHandlerMapper.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/JarTypeLoader.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/JarTypeLoader.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataSystem.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataSystem.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodBinder.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodBinder.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodReader.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodReader.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/TypeDefinition.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/TypeDefinition.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/TypeReference.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/TypeReference.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/VariableDefinitionCollection.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/VariableDefinitionCollection.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/Decompiler.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/Decompiler.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/InstructionHelper.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/InstructionHelper.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizationStep.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizationStep.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeLanguage.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeLanguage.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/Languages.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/Languages.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaLanguage.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaLanguage.java)

</details>



This page covers the type loading pipeline: how `.class` files are located and read into memory, how `MetadataSystem` resolves and caches `TypeDefinition` objects, and the supporting utilities (`CommonTypeReferences`, `MethodBinder`) that the rest of the decompiler consumes. The material here corresponds to the "Type Loading" box in the end-to-end pipeline.

For how `TypeDefinition` data is subsequently consumed to build the IR AST, see [3.4](#3.4). For the CLI entry points that construct a `MetadataSystem`, see [3.1](#3.1). For the bytecode-level structures (`Instruction`, `MethodBody`, etc.) that `ClassFileReader` populates inside a `TypeDefinition`, see [3.3](#3.3).

---

## Overview

The loading pipeline has two layers:

1. **Byte retrieval** — An `ITypeLoader` implementation locates a class by its internal name and fills a `Buffer` with raw bytes.
2. **Parsing** — `MetadataSystem` passes that buffer to `ClassFileReader`, which parses the `.class` format and populates a `TypeDefinition`. The result is cached in a `ConcurrentHashMap` so each type is parsed at most once per `MetadataSystem` instance.

**Type Loading Pipeline**

```mermaid
flowchart TD
    Caller["Caller\n(Decompiler / DecompilerDriver)"]
    MS["MetadataSystem\n.lookupType(internalName)\n.resolve(TypeReference)"]
    Cache["ConcurrentHashMap\n_types"]
    ITypeLoader["ITypeLoader\n.tryLoadType(name, buffer)"]
    ITL["InputTypeLoader"]
    CTL["ClasspathTypeLoader"]
    JTL["JarTypeLoader"]
    Buffer["Buffer\n(raw .class bytes)"]
    CFR["ClassFileReader\n.readClass(buffer, options, resolver)"]
    TD["TypeDefinition\n(fields, methods, attributes, constantPool)"]

    Caller --> MS
    MS --> Cache
    Cache -->|"miss"| ITypeLoader
    ITypeLoader --> ITL
    ITypeLoader --> CTL
    ITypeLoader --> JTL
    ITL --> Buffer
    CTL --> Buffer
    JTL --> Buffer
    Buffer --> CFR
    CFR --> TD
    TD --> Cache
    TD --> Caller
```

Sources:
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataSystem.java:1-157]()
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClassFileReader.java:42-125]()
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/InputTypeLoader.java:37-339]()
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClasspathTypeLoader.java:28-81]()
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/JarTypeLoader.java:32-115]()

---

## ITypeLoader Interface

`ITypeLoader` is a single-method interface defined in `com.strobel.assembler.metadata`:

```
boolean tryLoadType(String internalName, Buffer buffer)
```

The contract is:
- `internalName` uses JVM internal format (`java/lang/String`, not `java.lang.String`).
- On success: returns `true` and `buffer` is populated with the raw class bytes, positioned at 0.
- On failure: returns `false`; `buffer` state is undefined.

Three implementations ship with the library:

| Class | Location | Strategy |
|---|---|---|
| `ClasspathTypeLoader` | `metadata/ClasspathTypeLoader.java` | Delegates to `ClassLoader.getSystemClassLoader().getResourceAsStream(name + ".class")` |
| `JarTypeLoader` | `metadata/JarTypeLoader.java` | Opens a `JarFile` and calls `jarFile.getJarEntry(name + ".class")` |
| `InputTypeLoader` | `assembler/InputTypeLoader.java` | Tries a known-file map, then falls back to a delegate `ITypeLoader`, then probes the filesystem |

Sources:
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClasspathTypeLoader.java:28-81]()
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/JarTypeLoader.java:32-115]()
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/InputTypeLoader.java:37-112]()

---

## ITypeLoader Implementations

### ClasspathTypeLoader

[Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClasspathTypeLoader.java:28-81]()

The simplest loader. It holds a `ClassLoader` reference (defaulting to `ClassLoader.getSystemClassLoader()`) and uses `getResourceAsStream` to locate the class file. This is the fallback for standard JDK and classpath types.

`MetadataSystem`'s no-arg constructor wires up a `ClasspathTypeLoader` directly, making it the default resolution strategy when no explicit type loader is provided.

### JarTypeLoader

[Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/JarTypeLoader.java:32-115]()

Wraps a `JarFile`. On `tryLoadType`, it calls `_jarFile.getJarEntry(internalName + ".class")` and streams the bytes into the buffer.

It also maintains a `_knownMappings` map: if the internal name read from the class file's constant pool differs from the requested name, the mapping is recorded so future lookups for the actual name also succeed. This handles obfuscated jars where the jar entry name diverges from the class's self-reported name.

### InputTypeLoader

[Procyon.CompilerTools/src/main/java/com/strobel/assembler/InputTypeLoader.java:37-339]()

The most capable loader. It is the loader created by the `Decompiler` convenience class and by `DecompilerDriver`. It:

1. Accepts both file paths (`.class` extension) and internal names.
2. Tries a `_knownFiles` map (populated as files are discovered).
3. Falls back to a delegate `ITypeLoader` (default: `ClasspathTypeLoader`).
4. Probes the filesystem at relative paths derived from the internal name.
5. Retries with inner-class `$`-substitution for names like `com/example/Outer/Inner`.

When a file is successfully loaded, `InputTypeLoader` records the directory in `_packageLocations` to accelerate future sibling-class lookups.

**Key method:** `tryLoadFile(internalName, path, buffer, trustName)` — reads the file, peeks at the constant pool to extract the class's self-reported name (via `getInternalNameFromClassFile`), and validates that the name matches the requested name before committing the buffer.

Sources:
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/InputTypeLoader.java:44-339]()

---

## MetadataSystem

`MetadataSystem` extends `MetadataResolver` and is the central registry.

[Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataSystem.java:28-157]()

### State

| Field | Type | Purpose |
|---|---|---|
| `_typeLoader` | `ITypeLoader` | Byte source |
| `_types` | `ConcurrentHashMap<String, TypeDefinition>` | Cache keyed by internal name |
| `_isEagerMethodLoadingEnabled` | `boolean` | If true, method bodies are parsed immediately when a class is loaded |

### Resolution Flow

Two entry points are used by callers:

- `lookupType(String descriptor)` — calls `lookupTypeCore(descriptor)` → `resolveType(descriptor, true)`.
- `resolve(TypeReference)` — calls `resolveCore(type)` → `resolveType(type.getInternalName(), false)`.

`resolveType` checks for primitive types first (single-character descriptors like `I`, `Z`, etc.), then probes `_types`. On a cache miss, it calls `_typeLoader.tryLoadType(descriptor, buffer)`. If the buffer is populated, it passes it to `ClassFileReader.readClass(buffer, OPTIONS_DEFAULT, this)` to produce a `TypeDefinition`, which is inserted into `_types` via `putIfAbsent`.

**Key method:** `addTypeDefinition(TypeDefinition)` — allows programmatic registration of types without going through the loader, used in testing and special cases.

**Type Resolver flow**

```mermaid
flowchart TD
    LT["MetadataSystem\n.lookupType(descriptor)"]
    RT["resolveType(descriptor, mightBePrimitive)"]
    Prim["return\nBuiltinTypes.primitive"]
    CacheHit["return\n_types.get(descriptor)"]
    LoadBytes["ITypeLoader\n.tryLoadType(descriptor, buffer)"]
    Parse["ClassFileReader\n.readClass(buffer, OPTIONS_DEFAULT, this)"]
    Cache2["_types.putIfAbsent(internalName, typeDef)"]
    ReturnTD["return TypeDefinition"]
    Fail["return null"]

    LT --> RT
    RT -->|"length==1 && primitive"| Prim
    RT -->|"cache hit"| CacheHit
    RT -->|"cache miss"| LoadBytes
    LoadBytes -->|"false"| Fail
    LoadBytes -->|"true"| Parse
    Parse --> Cache2
    Cache2 --> ReturnTD
```

Sources:
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataSystem.java:78-157]()

---

## ClassFileReader

`ClassFileReader` is the `.class` file parser. It extends `MetadataReader` and is the bridge between raw bytes and the populated `TypeDefinition` object.

[Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClassFileReader.java:42-125]()

### Options

| Constant | Value | Effect |
|---|---|---|
| `OPTION_PROCESS_ANNOTATIONS` | `1 << 0` | Parse annotation attributes |
| `OPTION_PROCESS_CODE` | `1 << 1` | Inflate `CodeAttribute` with full byte[] content (needed for decompilation) |
| `OPTIONS_DEFAULT` | `OPTION_PROCESS_ANNOTATIONS` | Code is loaded lazily unless this flag is set |

When `OPTION_PROCESS_CODE` is not set, `CodeAttribute` is stored as a lazy reference (offset + length into the original buffer) rather than a copied byte array. The method body is only fully parsed when `MethodReader.readBody()` is called.

### Parsing Steps

1. Reads the magic number (`0xCAFEBABE`), major/minor versions.
2. Reads the `ConstantPool`.
3. Sets access flags, class name, package name on the `TypeDefinition`.
4. Reads superclass and interface entries.
5. Reads fields via `readFields()` → creates `FieldDefinition` objects.
6. Reads methods via `readMethods()` → creates `MethodDefinition` objects with lazily-attached `CodeAttribute`.
7. Reads class-level attributes (inner classes, signature, annotations, module info, record components, etc.) via `readAttributeCore()`.

The `MetadataParser` and `Scope` (an `IMetadataScope` implementation) created inside `ClassFileReader` resolve constant pool tokens to `TypeReference`, `MethodReference`, and `FieldReference` objects during parsing.

**ClassFileReader internal structure**

```mermaid
flowchart LR
    CFR["ClassFileReader\n(MetadataReader)"]
    TD["TypeDefinition\n._typeDefinition"]
    CP["ConstantPool\n._constantPool"]
    MP["MetadataParser\n._parser"]
    SC["Scope\n._scope (IMetadataScope)"]
    RF["ResolverFrame\n._resolverFrame"]
    Fields["List<FieldDefinition>"]
    Methods["List<MethodDefinition>"]
    Attrs["List<SourceAttribute>"]

    CFR --> TD
    CFR --> CP
    CFR --> MP
    CFR --> SC
    CFR --> RF
    TD --> Fields
    TD --> Methods
    TD --> Attrs
    SC -->|"lookupType(token)"| CP
    SC -->|"lookupMethod(token)"| CP
    SC -->|"lookupField(token)"| CP
```

Sources:
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClassFileReader.java:42-230]()

---

## TypeDefinition

`TypeDefinition` is the fully parsed representation of a class or interface. It extends `TypeReference` and implements `IMemberDefinition`.

[Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/TypeDefinition.java:32-84]()

Key collections it exposes:

| Method | Returns | Contains |
|---|---|---|
| `getDeclaredFields()` | `List<FieldDefinition>` | All fields |
| `getDeclaredMethods()` | `List<MethodDefinition>` | All methods and constructors |
| `getDeclaredTypes()` | `List<TypeDefinition>` | Nested / inner types |
| `getExplicitInterfaces()` | `List<TypeReference>` | Implemented interfaces |
| `getGenericParameters()` | `List<GenericParameter>` | Type parameters |
| `getSourceAttributes()` | `List<SourceAttribute>` | Raw JVM attributes |
| `getConstantPool()` | `ConstantPool` | The class's constant pool |

`TypeDefinition` also carries a back-reference to the `IMetadataResolver` (typically the `MetadataSystem`) via `getResolver()`, allowing any component that holds a `TypeDefinition` to resolve further type references.

---

## CommonTypeReferences

[Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CommonTypeReferences.java:21-60]()

`CommonTypeReferences` is a static utility class that provides pre-resolved `TypeReference` constants for commonly used Java standard library types. The constants are initialized once in a static initializer via `MetadataSystem.instance()`.

Examples:

| Constant | Java type |
|---|---|
| `CommonTypeReferences.Object` | `java.lang.Object` |
| `CommonTypeReferences.String` | `java.lang.String` |
| `CommonTypeReferences.Throwable` | `java.lang.Throwable` |
| `CommonTypeReferences.AutoCloseable` | `java.lang.AutoCloseable` |
| `CommonTypeReferences.Integer` | `java.lang.Integer` |
| `CommonTypeReferences.StringBuilder` | `java.lang.StringBuilder` |
| `CommonTypeReferences.Iterable` | `java.lang.Iterable` |
| `CommonTypeReferences.Enum` | `java.lang.Enum` |

These constants are used throughout the transformation pipeline (e.g., in `ConvertLoopsTransform` for iterable pattern detection, in `RemoveImplicitBoxingTransform` for wrapper type recognition) to avoid repeated `MetadataSystem` lookups.

---

## MethodBinder

[Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodBinder.java:26-200]()

`MethodBinder` resolves method overloads. Its primary entry point is:

```
MethodBinder.selectMethod(List<MethodReference> matches, List<TypeReference> argumentTypes)
```

It returns a `BindResult` with three possible states:

| Constant | Meaning |
|---|---|
| `BindResult.FAILURE` | No candidate matches the given argument types |
| `BindResult.AMBIGUOUS` | More than one equally good match |
| `BindResult(method)` | Unique best match |

### Selection Algorithm

1. For generic candidates, infer type arguments by walking parameter types via `AddMappingsForArgumentVisitor`, then substitute via `TypeSubstitutionVisitor.instance().visitMethod(candidate, mappings)`.
2. Filter to candidates whose parameter count equals the argument count.
3. Check applicability: each argument type must be assignable to the corresponding parameter type using `MetadataHelper.isAssignmentCompatible`.
4. Among applicable candidates, find the most specific: a candidate `A` is more specific than `B` if every parameter of `A` is assignable to the corresponding parameter of `B`.
5. If exactly one most-specific candidate exists, return it; otherwise return `AMBIGUOUS`.

`MethodBinder` is used by the AST transformation pipeline when synthesizing or matching method references during decompilation (for example, when resolving lambda bootstrap method descriptors or checking that a reconstructed method call has an unambiguous target).

---

## Component Relationships

The diagram below maps the components from a caller's perspective to the class names that implement them.

**Class-level dependency map**

```mermaid
graph TD
    DEC["Decompiler\n.decompile(internalName, output, settings)"]
    MS["MetadataSystem\nextends MetadataResolver"]
    ITL["InputTypeLoader\nimplements ITypeLoader"]
    CTL["ClasspathTypeLoader\nimplements ITypeLoader"]
    JTL["JarTypeLoader\nimplements ITypeLoader"]
    CFR["ClassFileReader\nextends MetadataReader"]
    TD["TypeDefinition\nextends TypeReference"]
    CTR["CommonTypeReferences\n(static fields)"]
    MB["MethodBinder\n.selectMethod(candidates, argTypes)"]
    MR["MethodReader\n.readBody()"]
    BUF["Buffer\n(raw bytes)"]

    DEC -->|"new"| MS
    DEC -->|"new"| ITL
    ITL -->|"wraps"| CTL
    MS -->|"holds"| ITL
    MS -->|"on miss"| BUF
    BUF -->|"parsed by"| CFR
    CFR -->|"produces"| TD
    MS -->|"caches"| TD
    CTR -->|"resolves via"| MS
    MB -->|"uses MetadataHelper\n.isAssignmentCompatible"| TD
    TD -->|"bodies read by"| MR
```

Sources:
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/Decompiler.java:25-65]()
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataSystem.java:28-157]()
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClassFileReader.java:42-125]()
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodBinder.java:26-200]()
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CommonTypeReferences.java:21-60]()
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodReader.java:40-75]()

---

# Page: Bytecode Analysis

# Bytecode Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/flowanalysis/ControlFlowGraphBuilder.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/flowanalysis/ControlFlowGraphBuilder.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/Instruction.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/Instruction.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/OpCode.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/OpCode.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/StackMappingVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/StackMappingVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ExceptionHandlerMapper.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ExceptionHandlerMapper.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodReader.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodReader.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/VariableDefinitionCollection.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/VariableDefinitionCollection.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/InstructionHelper.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/InstructionHelper.java)

</details>



This page covers the low-level bytecode processing layer within `procyon-compilertools`. It describes how a raw method body is decoded into a structured `MethodBody` — containing an instruction list, local variable table, and exception handlers — and how that body is analyzed to produce a `ControlFlowGraph` with exception regions mapped to nodes.

This layer sits between type loading and IR AST construction. For how `MethodDefinition` objects are resolved from `.class` files, see [Type Loading and Metadata System](#3.2). For how the `MethodBody` and `ControlFlowGraph` are used to construct the IR AST, see [IR AST: Construction, Type Analysis, and Optimization](#3.4).

---

## Processing Pipeline

**Figure 1: From `MethodDefinition` to `ControlFlowGraph` — key code entities**

```mermaid
flowchart TD
    MD["MethodDefinition"] --> MR["MethodReader.readBody()"]
    MR --> |"decodes bytecode buffer"| IC["InstructionCollection"]
    MR --> |"populates locals"| VDC["VariableDefinitionCollection"]
    MR --> |"calls"| EHM["ExceptionHandlerMapper.run()"]
    IC --> MB["MethodBody"]
    VDC --> MB
    EHM --> |"List of ExceptionHandler"| MB
    MB --> CFG_B["ControlFlowGraphBuilder.build()"]
    CFG_B --> CFG["ControlFlowGraph"]
    MB --> SMV["StackMappingVisitor\n(used during IR AST build)"]
    SMV --> FV["per-instruction FrameValue state"]
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodReader.java:40-575](), [Procyon.CompilerTools/src/main/java/com/strobel/assembler/flowanalysis/ControlFlowGraphBuilder.java:43-109](), [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ExceptionHandlerMapper.java:46-151]()

---

## OpCode Enum

[Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/OpCode.java:19-235]()

`com.strobel.assembler.ir.OpCode` is an enum that models every JVM bytecode instruction. Each constant is constructed with six properties:

| Property | Type | Description |
|----------|------|-------------|
| `code` | `int` | Numeric value (e.g., `0x60` for `IADD`); wide-prefix instructions use a two-byte value (e.g., `0xC415` for `ILOAD_W`) |
| `flowControl` | `FlowControl` | How execution leaves this instruction |
| `opCodeType` | `OpCodeType` | `Primitive`, `Macro` (shorthand variant), or `ObjectModel` |
| `operandType` | `OperandType` | Shape of the operand bytes following this opcode |
| `stackBehaviorPop` | `StackBehavior` | Operand stack slots consumed |
| `stackBehaviorPush` | `StackBehavior` | Operand stack slots produced |

**`FlowControl` values:**

| Value | Meaning |
|-------|---------|
| `Next` | Falls through to the next instruction |
| `Branch` | Unconditional jump |
| `ConditionalBranch` | Conditional jump |
| `Return` | Returns from method |
| `Throw` | Throws an exception (`ATHROW`) |
| `Call` | Method invocation |
| `Breakpoint` | `BREAKPOINT` opcode |

**Key `OperandType` values:**

| Value | Operand type stored in `Instruction` |
|-------|--------------------------------------|
| `None` | No operand; macro loads/stores like `ILOAD_0` fall here |
| `Local` | `VariableReference` |
| `BranchTarget` / `BranchTargetWide` | `Instruction` (the branch target) |
| `Switch` | `SwitchInfo` |
| `MethodReference` | `MethodReference` |
| `FieldReference` | `FieldReference` |
| `TypeReference` | `TypeReference` |
| `DynamicCallSite` | `DynamicCallSite` |
| `Constant` / `WideConstant` | constant-pool value (`int`, `float`, `String`, `TypeReference`, etc.) |

Instructions with `StackBehavior.VarPop` or `VarPush` (all invoke opcodes, `ATHROW`, `MULTIANEWARRAY`) require method-signature inspection to compute exact stack deltas. `InstructionHelper.getPopDelta()` and `getPushDelta()` handle this.

**Helper predicates on `OpCode`:** `isLoad()`, `isStore()`, `isBranch()`, `isUnconditionalBranch()`, `isReturn()`, `isThrow()`, `isInvoke()`, `isJumpToSubroutine()`, `hasVariableStackBehavior()`.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/OpCode.java:19-236](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/InstructionHelper.java:47-226]()

---

## Instruction Class

[Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/Instruction.java:33-577]()

`com.strobel.assembler.ir.Instruction` is the decoded representation of a single JVM instruction. Instances form a doubly-linked list (`_previous` / `_next`) matching sequential bytecode order.

**Key fields and accessors:**

| Member | Type | Description |
|--------|------|-------------|
| `_offset` | `int` | Byte offset from start of the method body |
| `_opCode` | `OpCode` | The decoded opcode |
| `_operand` | `Object` | Single operand, or `Object[]` for multi-operand instructions (e.g., `IINC`) |
| `_label` | `Label` | Set on instructions that are branch targets |
| `getEndOffset()` | `int` | `_offset + getSize()` |
| `getSize()` | `int` | Computed from opcode + operand type (handles switch alignment padding) |

`accept(InstructionVisitor visitor)` dispatches to the appropriate `visitXxx` method based on `_opCode.getOperandType()`. `Instruction.create(OpCode, ...)` factory methods enforce operand type correctness at construction time.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/Instruction.java:33-165](), [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/Instruction.java:177-240](), [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/Instruction.java:477-565]()

---

## Method Body Parsing: MethodReader

[Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodReader.java:40-575]()

`com.strobel.assembler.metadata.MethodReader` decodes the `Code` attribute of a `MethodDefinition` into a `MethodBody`. It is instantiated and called by `ClassFileReader` during type loading.

**Constructor:** Takes a `MethodDefinition` and an `IMetadataScope`. On construction, extracts the `CodeAttribute` from the method's source attributes and initializes a blank `MethodBody` with `codeSize`, `maxStack`, and `maxLocals`.

**`readBody()`** is the public entry point; it delegates to `readBodyCore()` and wraps any exception in a `MethodBodyParseException`.

### `readBodyCore()` Steps

**Step 1 — variable pre-population.** Creates a `VariableDefinition` for `this` (if the method is non-static) and one for each formal parameter. Each entry gets `scopeStart = 0` and `scopeEnd = codeSize`.

**Step 2 — local variable table processing.** If the `Code` attribute contains a `LocalVariableTable` or `LocalVariableTypeTable` sub-attribute, `processLocalVariableTable()` merges entries into the `VariableDefinitionCollection`, setting names, types, and precise scope ranges. Variables not found in the table have their scope reset to `-1`.

**Step 3 — instruction decoding loop.** Reads bytes from the `CodeAttribute`'s `Buffer`:
- Wide-prefix byte `0xC4` is shifted into the high byte to form a composite code.
- `OpCode.get(code)` looks up the `OpCode` enum constant.
- The opcode's `OperandType` determines how many subsequent bytes are read and what object is constructed as the operand.
- Forward branch targets are deferred via `Fixup` callbacks (see below).
- Each decoded `Instruction` is appended to the `InstructionCollection` with its offset set.

**Step 4 — variable reference resolution.** A second pass re-resolves each instruction whose operand is a `VariableDefinition` placeholder, calling `variables.tryFind(slot, effectiveOffset)` to pick the narrowest-scope `VariableDefinition` that covers the access site.

**Step 5 — exception handler construction.** If the exception table is non-empty, calls `ExceptionHandlerMapper.run(body, exceptionTable)` and adds the results to `_methodBody.getExceptionHandlers()`.

### Forward-Reference Fixups

`MethodReader` allocates a `Fixup[]` array indexed by bytecode offset. When decoding a branch to a not-yet-decoded target, a `Fixup` (anonymous subclass with a `fix(Instruction)` callback) is registered at the target index. When the target instruction is later decoded, all registered fixups are executed to patch the branch operand. Multiple fixups at the same offset are chained via `Fixup.combine()`.

**Figure 2: Instruction decoding and variable resolution flow**

```mermaid
flowchart TD
    BUF["CodeAttribute.getCode() Buffer"] --> LOOP["decode loop:\nOpCode.get(byte)"]
    LOOP --> |"OperandType.Local"| VRREF["VariableDefinitionCollection.reference()"]
    LOOP --> |"OperandType.BranchTarget"| FIX["Fixup[] registered at target offset"]
    LOOP --> |"OperandType.MethodReference"| MREF["IMetadataScope.lookupMethod()"]
    LOOP --> |"OperandType.Switch"| SW["SwitchInfo construction"]
    VRREF --> INSTR["Instruction added to InstructionCollection"]
    FIX --> |"target offset reached"| PATCH["Fixup.fix(Instruction) called"]
    PATCH --> INSTR
    MREF --> INSTR
    SW --> INSTR
    INSTR --> PASS2["post-pass: re-resolve VariableDefinition operands"]
    PASS2 --> EHM2["ExceptionHandlerMapper.run()"]
    EHM2 --> MB2["MethodBody returned"]
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodReader.java:61-574]()

---

## Variable Tracking: VariableDefinitionCollection

[Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/VariableDefinitionCollection.java:26-222]()

`com.strobel.assembler.metadata.VariableDefinitionCollection` extends `Collection<VariableDefinition>` and provides slot/offset-based lookup. It is the authoritative record of all local variables in a method, including parameters and the implicit `this`.

**Core operations:**

| Method | Behavior |
|--------|----------|
| `tryFind(int slot, int instructionOffset)` | Returns the `VariableDefinition` with the given slot whose scope contains `instructionOffset`; among multiple matches, returns the one with the greatest `scopeStart`. Returns `null` on miss. |
| `find(int slot, int instructionOffset)` | Same as `tryFind`, but throws `NoSuchElementException` on miss. |
| `tryFind(int slot, OpCode op, int offset)` | Adjusts `offset` by opcode size for store instructions (stores take effect after the instruction completes), then delegates to `tryFind`. |
| `reference(int slot, OpCode op, int offset)` | Returns the matching `VariableReference`; if none found, creates an `UnknownVariableReference` with a type inferred from the opcode (e.g., `ILOAD` → `BuiltinTypes.Integer`, `ALOAD` → `BuiltinTypes.Object`). |
| `makeReference(int slot, TypeReference type)` | Creates an `UnknownVariableReference` placeholder. |
| `slotCount()` | Returns the total number of local variable slots used. |

A `VariableDefinition` carries: slot number, name (from `LocalVariableTable` if present), type (from `LocalVariableTypeTable` if present), `scopeStart`, `scopeEnd`, `isFromMetadata`, and an optional `ParameterDefinition` back-link. The `UnknownVariableReference` inner class is used as a temporary placeholder when no `VariableDefinition` covers the access site.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/VariableDefinitionCollection.java:26-222]()

---

## Stack State Tracking: StackMappingVisitor

[Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/StackMappingVisitor.java:33-400]()

`com.strobel.assembler.ir.StackMappingVisitor` implements `MethodVisitor` and tracks the JVM operand stack and local variable array as lists of `FrameValue` objects. It is used during IR AST construction (see [IR AST Construction](#3.4)) to determine operand types at each instruction point.

It follows the Decorator pattern: an optional `_innerVisitor` constructor argument causes all callbacks to be forwarded, allowing the visitor to be inserted into an existing visitor chain.

**`FrameValue` constants:**

| Constant | Represents |
|----------|-----------|
| `FrameValue.INTEGER` | `int`, `short`, `byte`, `char`, `boolean` |
| `FrameValue.LONG` | `long` (occupies two stack slots) |
| `FrameValue.FLOAT` | `float` |
| `FrameValue.DOUBLE` | `double` (occupies two stack slots) |
| `FrameValue.TOP` | Unused slot (second word of long/double, or empty) |
| `FrameValue.NULL` | The `null` literal type |
| `FrameValue.UNINITIALIZED_THIS` | `this` inside a constructor before `super()` is called |
| `FrameValue.Uninitialized(Instruction)` | Result of `NEW` before the matching `<init>` call |
| `FrameValue.makeReference(TypeReference)` | Any reference type |

### InstructionAnalyzer Inner Class

`visitBody(MethodBody)` returns an `InstructionAnalyzer` (inner class implementing `InstructionVisitor`). Its `visit(Instruction)` method:
1. Calls `instruction.accept(this)` in pre-execute mode to push values for load instructions.
2. Calls `execute(instruction)` to apply the opcode's `StackBehavior` pop/push sequence.
3. Calls `instruction.accept(this)` again in post-execute mode (`_afterExecute = true`) to commit store instructions to the local array.

`execute(Instruction)` branches on `stackBehaviorPop` and `stackBehaviorPush`. For `VarPop`/`VarPush` cases (invoke instructions), it reads parameter types from the method signature.

**Constructor handling:** When `INVOKESPECIAL` is executed on a constructor (`<init>`), `initialize(FrameValue, TypeReference)` scans both the stack and local array for any matching `UninitializedThis` or `Uninitialized` frame values and replaces them with the initialized reference type. The instruction-to-type mapping is recorded in `_initializations`.

**`visitFrame(Frame)`** resets the stack/locals state from a `StackMapTable` frame entry, which Java 6+ class files include at each branch merge point.

**Key query methods:**

| Method | Returns |
|--------|---------|
| `buildFrame()` | Snapshot of current stack + locals as a `Frame` |
| `getStackSize()` | Current operand stack depth |
| `getStackValue(int offset)` | `FrameValue` at depth `offset` (0 = top of stack) |
| `getLocalValue(int slot)` | `FrameValue` in local variable slot `slot` |
| `getStackSnapshot()` | Copy of current stack as `FrameValue[]` |
| `getInitializations()` | `Map<Instruction, TypeReference>` for resolved `NEW` sites |
| `pruneLocals()` | Removes trailing `OUT_OF_SCOPE` entries from the local array |

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/StackMappingVisitor.java:33-400](), [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/StackMappingVisitor.java:530-950]()

---

## Exception Handler Mapping: ExceptionHandlerMapper

[Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ExceptionHandlerMapper.java:45-660]()

The `Code` attribute's exception table stores `ExceptionTableEntry` records: `(startOffset, endOffset, handlerOffset, catchType)`. `ExceptionHandlerMapper` converts these flat entries into `ExceptionHandler` objects with accurately bounded `InstructionBlock` regions for both the try body and the handler body.

**Entry point:** `ExceptionHandlerMapper.run(InstructionCollection, List<ExceptionTableEntry>)` — static method called from `MethodReader`.

**Steps:**

1. **Create placeholder handlers** (`createHandlerPlaceholders()`). For each `ExceptionTableEntry`, build a preliminary `ExceptionHandler` where the handler block spans only its first instruction (the full extent is determined later). Entries with `catchType == null` become `finally` handlers; others become `catch` handlers.

2. **Build a mini-CFG** (`build()`). Runs the same four-phase CFG construction used by `ControlFlowGraphBuilder` (incoming jump marking, basic block creation, regular edges, exceptional edges), but without the finally-inlining step.

3. **Ensure handler node reachability.** For each entry, locate the `ControlFlowNode` that contains the handler start instruction. If it has no incoming edges, add a synthetic edge from the CFG entry point so it participates in dominance analysis.

4. **Compute dominance** (`cfg.computeDominance()` and `cfg.computeDominanceFrontier()`).

5. **Find handler extent via dominance** (`findDominatedNodes()`). For each entry, collect all `Normal` `ControlFlowNode` instances dominated by the handler start node. The `shouldIncludeExceptionalExit()` helper also captures single-instruction `load + ATHROW` sequences that rethrow the caught exception even if not strictly dominated.

6. **Build final `ExceptionHandler` objects.** Determine the last instruction of the dominated node range, construct `InstructionBlock` values for both try and handler regions, and emit an `ExceptionHandler.createCatch()` or `ExceptionHandler.createFinally()`.

**Figure 3: ExceptionHandlerMapper — from table entries to ExceptionHandler objects**

```mermaid
flowchart TD
    ET["List of ExceptionTableEntry"] --> PH["createHandlerPlaceholders()"]
    PH --> BCFG["build() - 4-step mini CFG"]
    BCFG --> REACH["ensure handler start nodes\nhave incoming edges"]
    REACH --> DOM["cfg.computeDominance()"]
    DOM --> DF["cfg.computeDominanceFrontier()"]
    DF --> FDN["findDominatedNodes(handlerStartNode)"]
    FDN --> EHO["ExceptionHandler.createCatch()\nor ExceptionHandler.createFinally()"]
    EHO --> EHL["List of ExceptionHandler"]
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ExceptionHandlerMapper.java:45-151](), [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ExceptionHandlerMapper.java:171-228](), [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ExceptionHandlerMapper.java:264-500]()

---

## Control Flow Graph Construction: ControlFlowGraphBuilder

[Procyon.CompilerTools/src/main/java/com/strobel/assembler/flowanalysis/ControlFlowGraphBuilder.java:42-900]()

`com.strobel.assembler.flowanalysis.ControlFlowGraphBuilder` produces a `ControlFlowGraph` from a fully-parsed `MethodBody`. The graph is used directly by the IR AST builder.

**Entry points:**
- `ControlFlowGraphBuilder.build(MethodBody)` — primary use
- `ControlFlowGraphBuilder.build(List<Instruction>, List<ExceptionHandler>)` — used by `ExceptionHandlerMapper` and tests

### Node Types

| `ControlFlowNodeType` | Description |
|-----------------------|-------------|
| `EntryPoint` | Virtual entry node; one outgoing `Normal` edge to the first instruction |
| `RegularExit` | Virtual node; target of all return instructions |
| `ExceptionalExit` | Virtual node; target of unhandled exception paths |
| `Normal` | Basic block: a contiguous run of instructions with a single entry |
| `CatchHandler` | Represents a catch handler; holds an `ExceptionHandler` reference |
| `FinallyHandler` | Represents a finally handler; also holds an `EndFinally` node |
| `EndFinally` | Join point after the finally block's body |

### Edge Types

| `JumpType` | Meaning |
|-----------|---------|
| `Normal` | Sequential fall-through or direct branch |
| `JumpToExceptionHandler` | Exceptional dispatch from a try-block instruction to its handler node |
| `LeaveTry` | Branch out of a try/catch block; must pass through any applicable finally block |
| `EndFinally` | Exit from an `EndFinally` node to the instruction following the construct |

### Build Steps

**Figure 4: `ControlFlowGraphBuilder.build()` — five steps**

```mermaid
flowchart TD
    MB3["MethodBody"] --> S1["calculateIncomingJumps()\nmark _hasIncomingJumps[] for all branch targets"]
    S1 --> S2A["createNodes() step 2a\nbuild Normal ControlFlowNodes as basic blocks"]
    S2A --> S2B["createNodes() step 2b\nadd CatchHandler + FinallyHandler nodes"]
    S2B --> S3["createRegularControlFlow()\nfall-through + branch + return edges"]
    S3 --> S4["createExceptionalControlFlow()\nJumpToExceptionHandler edges"]
    S4 --> S5["transformLeaveEdges()\nreplace LeaveTry edges with EndFinally chains"]
    S5 --> CFG3["ControlFlowGraph"]
```

**Step 1 — `calculateIncomingJumps()`:** Iterates all instructions; for each branch or switch, marks target offset(s) in the `_hasIncomingJumps[]` boolean array. Also marks every exception handler entry point.

**Step 2a — basic blocks:** The inner loop extends a block as long as: the current instruction is not a branch, the next instruction is not a jump target, and the next instruction belongs to the same innermost exception handler. Each run forms one `Normal` `ControlFlowNode`.

**Step 2b — handler nodes:** For each `ExceptionHandler`, creates a `ControlFlowNode` of type `CatchHandler` or `FinallyHandler`. Finally handler nodes additionally get an `EndFinally` node.

**Step 3 — regular edges:** Creates a `Normal` edge from `_entryPoint` to the first instruction, fall-through edges between consecutive nodes, branch edges from each branch instruction, and `Normal` edges from return instructions to `_regularExit`. `ENDFINALLY` and `LEAVE` opcodes produce edges to `EndFinally` nodes.

**Step 4 — exceptional edges:** For each `Normal` node whose block ends inside a try region, adds `JumpToExceptionHandler` edges to all handler nodes for that region. Each handler node also gets a `Normal` edge to its handler body start instruction.

**Step 5 — `transformLeaveEdges()`:** Each `LeaveTry` edge is replaced by a path that traverses the innermost applicable `FinallyHandler` node (from source to `FinallyHandler`, then `EndFinally` to the original target). The alternate `copyFinallyBlocksIntoLeaveEdges()` mode physically duplicates the finally block code into each leave path instead.

### Class Structure

**Figure 5: `ControlFlowGraph` and related types — code entity diagram**

```mermaid
classDiagram
    class ControlFlowGraph {
        +getNodes() List
        +getEntryPoint() ControlFlowNode
        +getRegularExit() ControlFlowNode
        +getExceptionalExit() ControlFlowNode
        +computeDominance()
        +computeDominanceFrontier()
    }
    class ControlFlowNode {
        +getNodeType() ControlFlowNodeType
        +getStart() Instruction
        +getEnd() Instruction
        +getBlockIndex() int
        +getIncoming() List
        +getOutgoing() List
        +getExceptionHandler() ExceptionHandler
        +getEndFinallyNode() ControlFlowNode
        +getCopyFrom() ControlFlowNode
        +dominates(ControlFlowNode) boolean
        +getDominanceFrontier() Set
        +getUserData() Object
    }
    class ControlFlowEdge {
        +getSource() ControlFlowNode
        +getTarget() ControlFlowNode
        +getType() JumpType
    }
    class ControlFlowNodeType {
        <<enumeration>>
        EntryPoint
        RegularExit
        ExceptionalExit
        Normal
        CatchHandler
        FinallyHandler
        EndFinally
    }
    class JumpType {
        <<enumeration>>
        Normal
        JumpToExceptionHandler
        LeaveTry
        EndFinally
    }
    ControlFlowGraph "1" --> "*" ControlFlowNode : "nodes"
    ControlFlowNode "1" --> "*" ControlFlowEdge : "outgoing"
    ControlFlowEdge --> ControlFlowNode : "target"
    ControlFlowNode ..> ControlFlowNodeType : "nodeType"
    ControlFlowEdge ..> JumpType : "type"
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/assembler/flowanalysis/ControlFlowGraphBuilder.java:95-621]()

---

## Utility: InstructionHelper

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/InstructionHelper.java:30-344]()

`com.strobel.decompiler.InstructionHelper` provides three static utilities used throughout the analysis pipeline:

| Method | Purpose |
|--------|---------|
| `getLoadOrStoreSlot(Instruction)` | Returns the local variable slot of a load/store instruction, handling both macro forms (e.g., `ALOAD_0`) and explicit forms (e.g., `ALOAD var`) |
| `getPopDelta(Instruction, MethodBody)` | Computes exact stack slots consumed, resolving `VarPop` via parameter types |
| `getPushDelta(Instruction, MethodBody)` | Computes exact stack slots produced, resolving `VarPush` via return type |

`getLoadOrStoreSlot` is used by `ExceptionHandlerMapper.shouldIncludeExceptionalExit()` to detect rethrow patterns. `getPopDelta` and `getPushDelta` are used by `StackMappingVisitor` when processing variable-stack-behavior instructions.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/InstructionHelper.java:31-320]()

---

# Page: IR AST: Construction, Type Analysis, and Optimization

# IR AST: Construction, Type Analysis, and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataFilters.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataFilters.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataHelper.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataHelper.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/TypeSubstitutionVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/TypeSubstitutionVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstBuilder.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstBuilder.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstCode.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstCode.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizer.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizer.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/GotoRemoval.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/GotoRemoval.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Inlining.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Inlining.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/LoopsAndConditions.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/LoopsAndConditions.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Node.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Node.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/PatternMatching.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/PatternMatching.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/TypeAnalysis.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/TypeAnalysis.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstMethodBodyBuilder.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstMethodBodyBuilder.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/InsertParenthesesVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/InsertParenthesesVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/NameResolveResult.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/NameResolveResult.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/BreakTargetRelocation.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/BreakTargetRelocation.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteSwitchExpressionsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteSwitchExpressionsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ConditionalTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ConditionalTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/HandlerTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/HandlerTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ImportTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ImportTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/LoopTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/LoopTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SwitchTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SwitchTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SyncTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SyncTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ThirdPartyTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ThirdPartyTests.java)
- [Procyon.CompilerTools/src/test/resources/GitHubIssue2$EvilClass.class](Procyon.CompilerTools/src/test/resources/GitHubIssue2$EvilClass.class)
- [Procyon.CompilerTools/src/test/resources/GitHubIssue2.class](Procyon.CompilerTools/src/test/resources/GitHubIssue2.class)
- [Procyon.CompilerTools/src/test/resources/GitHubIssue2.java](Procyon.CompilerTools/src/test/resources/GitHubIssue2.java)

</details>



## Purpose and Scope

This page covers Layer 1 of Procyon's two-layer decompilation AST: the IR AST in the `com.strobel.decompiler.ast` package. It documents:

- The IR node class hierarchy and the `AstCode` opcode set
- The `Variable` abstraction for local variables and parameters
- `ast.AstBuilder.build()` — constructing the IR tree from a raw `MethodBody`
- `TypeAnalysis` — constraint-based type inference across all IR nodes
- `AstOptimizer` — the ordered sequence of optimization passes that transforms raw bytecode structure into high-level control flow
- Supporting subsystems: `Inlining`, `LoopsAndConditions`, `GotoRemoval`, and `PatternMatching`

For the bytecode analysis layer that produces the `MethodBody` consumed here, see [Bytecode Analysis (3.3)](#3.3). For how the optimized IR Block is converted into the Java AST (Layer 2), see [Java AST Construction (3.5)](#3.5).

---

## IR AST Node Hierarchy

All IR nodes extend the abstract class `Node` in [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Node.java](). The concrete types form a small, fixed hierarchy.

**IR AST Node Class Hierarchy**

```mermaid
classDiagram
    class Node {
        +getChildren() List
        +getSelfAndChildrenRecursive(Class) List
        +getChildrenAndSelfRecursive(Class) List
    }
    class Expression {
        -AstCode code
        -Object operand
        -List arguments
        -TypeReference inferredType
        -TypeReference expectedType
        -int offset
        +getCode() AstCode
        +getOperand() Object
        +getArguments() List
    }
    class Block {
        -List body
        -Expression entryGoto
        +getBody() List
        +getEntryGoto() Expression
    }
    class BasicBlock {
        -List body
        +getBody() List
    }
    class Label {
        -String name
        +getName() String
    }
    class Condition {
        -Expression condition
        -Block trueBlock
        -Block falseBlock
    }
    class Loop {
        -Expression condition
        -LoopType loopType
        -Block body
    }
    class TryCatchBlock {
        -Block tryBlock
        -List catchBlocks
        -Block finallyBlock
    }
    class CatchBlock {
        -Variable exceptionVariable
        -TypeReference exceptionType
    }
    class Lambda {
        -List parameters
        -Block body
        -DynamicCallSite callSite
    }
    Node <|-- Expression
    Node <|-- Block
    Node <|-- BasicBlock
    Node <|-- Label
    Node <|-- Condition
    Node <|-- Loop
    Node <|-- TryCatchBlock
    Block <|-- CatchBlock
    Node <|-- Lambda
```

| Node type | Purpose |
|---|---|
| `Expression` | Atomic operation; carries an `AstCode`, an optional operand (e.g. `Variable`, `MethodReference`, constant), and zero or more `Expression` arguments |
| `Block` | Ordered sequence of child `Node`s; the top-level method wrapper and the body of structured control-flow nodes |
| `BasicBlock` | Flat sequence of `Label`s followed by `Expression`s; present only during early optimizer stages before `LoopsAndConditions` converts them to `Condition` and `Loop` nodes |
| `Label` | Named branch target consumed by `Goto` expressions |
| `Condition` | If/else; holds a condition `Expression` and two `Block`s |
| `Loop` | While, do-while, or endless; holds an optional condition `Expression` and a body `Block`; `LoopType` is `PreCondition`, `PostCondition`, or `Endless` |
| `TryCatchBlock` | Exception handling; a try `Block`, an ordered list of `CatchBlock`s, and an optional finally `Block` |
| `CatchBlock` | Subclass of `Block`; adds an exception `Variable` and catch `TypeReference` |
| `Lambda` | Lambda capture; holds parameter `Variable` list, a body `Block`, and a `DynamicCallSite` reference |

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Node.java](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/TypeAnalysis.java:128-188](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizer.java:369-421]()

---

## The AstCode Enum

`AstCode` in [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstCode.java]() defines every opcode an `Expression` can carry. There are two naming tiers:

- **Raw JVM opcodes** — prefixed with `__` (e.g. `__IAdd`, `__ILoad0`, `__IfEq`). These map 1-to-1 to JVM bytecode instructions and are present immediately after `AstBuilder.build()`. Early optimizer passes eliminate them.
- **Normalized / virtual opcodes** — no prefix (e.g. `Load`, `Store`, `Add`). Type-erased canonical forms used by type analysis and structural passes.

The `ReduceBranchInstructionSet` pass converts all `__`-prefixed opcodes: `__IAdd`, `__LAdd`, `__FAdd`, `__DAdd` each normalize to `Add`; `__ILoad0` through `__ALoad3` each normalize to `Load` with a `Variable` operand.

| Group | Opcodes |
|---|---|
| Variable access | `Load`, `Store` |
| Array access | `LoadElement`, `StoreElement` |
| Arithmetic | `Add`, `Sub`, `Mul`, `Div`, `Rem`, `Neg` |
| Bitwise / shift | `And`, `Or`, `Xor`, `Not`, `Shl`, `Shr`, `UShr` |
| Comparison | `CmpEq`, `CmpNe`, `CmpLt`, `CmpGe`, `CmpGt`, `CmpLe` |
| Conditional branch | `IfTrue`, `IfFalse` |
| Control flow | `Goto`, `Switch`, `Return`, `AThrow` |
| Object / array creation | `InitObject`, `InitArray`, `NewArray` |
| Increment | `Inc`, `PreIncrement`, `PostIncrement` |
| Exception handling | `LoadException`, `Leave`, `EndFinally` |
| Lambda | `Lambda`, `InvokeDynamic` |
| Compound assignment | `CompoundAssignment` |

`AstCode` also provides boolean query methods: `isStore()`, `isLoad()`, `isJumpToSubroutine()`, `isReturnFromSubroutine()`.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstCode.java](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizer.java:59-67]()

---

## The Variable Abstraction

`Variable` (in `com.strobel.decompiler.ast`) represents a local variable or method parameter at the IR level. It is the operand of `Load` and `Store` expressions.

| Member | Description |
|---|---|
| `getName()` | Variable name; sourced from `LocalVariableTable` debug attribute or synthesized |
| `getType()` / `setType(TypeReference)` | Type reference; populated by `TypeAnalysis` |
| `isGenerated()` | `true` for temporaries synthesized by the decompiler (no source-level counterpart) |
| `isLambdaParameter()` | `true` for parameters captured by a `Lambda` node |
| `getOriginalVariable()` | Back-link to `VariableDefinition` from bytecode; may be `null` |
| `getOriginalParameter()` | Back-link to `ParameterDefinition` if this is a method parameter |

Until `TypeAnalysis` runs, generated variables have `null` types. Variables sourced from a `LocalVariableTable` attribute may already carry a type from bytecode metadata. `TypeAnalysis.shouldInferVariableType()` [TypeAnalysis.java:606-638]() controls whether a given variable's type is eligible for override.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/TypeAnalysis.java:606-638](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Inlining.java:44-64]()

---

## IR Construction: ast.AstBuilder.build()

`AstBuilder.build(MethodBody body, boolean optimize, DecompilerContext context)` [AstBuilder.java:60-130]() is the static entry point for Layer 1 construction. It consumes a `MethodBody` (from the bytecode layer) and returns a `List<Node>` — the root of the IR tree. This list is then wrapped in a `Block` and handed to `AstOptimizer`.

**AstBuilder.build() Construction Pipeline**

```mermaid
flowchart TD
    start["AstBuilder.build(MethodBody, boolean, DecompilerContext)"]
    copy["copyInstructions()\nIndependent InstructionCollection copy;\nbuild _originalInstructionMap"]
    remap["remapHandlers()\nRemap ExceptionHandler list to copied instructions"]
    gc["removeGetClassCallsForInvokeDynamic()\nNOP-out DUP / getClass / POP null-check pattern"]
    prune["pruneExceptionHandlers()\nRemove empty or redundant handler entries"]
    jsr["inlineSubroutines()\nfindSubroutines() via CFG;\ninlineSubroutine() copies body at each JSR site"]
    finally_["FinallyInlining.run()\nDuplicate finally-block bodies at each exit path"]
    cfg["ControlFlowGraphBuilder.build()\n+ computeDominance() + computeDominanceFrontier()"]
    stack["performStackAnalysis()\nSimulate JVM operand stack;\nProduce List~ByteCode~ with StackSlot[] arrays"]
    ast["convertToAst(byteCode, exceptionHandlers, ...)\nRecursively build Block / TryCatchBlock /\nBasicBlock / Label / Expression tree"]
    result["List~Node~ returned to AstMethodBodyBuilder"]

    start --> copy --> remap --> gc --> prune --> jsr --> finally_ --> cfg --> stack --> ast --> result
```

### Instruction pre-processing

Three cleanups run on the copied `InstructionCollection` before the CFG is built:

1. `removeGetClassCallsForInvokeDynamic()` [lines 139-172]() — removes the `DUP / INVOKEVIRTUAL getClass() / POP` null-check idiom that some compilers emit before `INVOKEDYNAMIC`.
2. `pruneExceptionHandlers()` — removes `ExceptionHandler` entries whose try or handler blocks are empty or unreachable.
3. `inlineSubroutines()` [lines 174-246]() — handles legacy JSR/RET subroutines. `findSubroutines()` [lines 515-631]() locates all JSR targets by building a CFG and identifying dominated regions. `inlineSubroutine()` physically copies each subroutine body at each call site. `FinallyInlining.run()` then duplicates `finally`-block bodies for each normal and exceptional exit path.

### Stack analysis

`performStackAnalysis()` simulates the JVM operand stack using a worklist-based data-flow loop over the instruction list. The output is a `List<ByteCode>` where each `ByteCode` carries:
- The `AstCode` and operand for the instruction
- A `StackSlot[]` array representing the operand stack state at that point

`StackSlot` tracks which producer `ByteCode` instructions provide the value at each stack position, enabling `convertToAst()` to reconstruct expression trees from the stack-machine model.

### AST conversion

`convertToAst(byteCode, exceptionHandlers, startIndex, endIndex)` recursively processes the `ByteCode` list and `ExceptionHandler` set. It identifies exception region boundaries, groups instructions into `BasicBlock` sequences, and creates `Expression` nodes from `ByteCode` entries. At this point all expressions carry raw `__`-prefixed `AstCode` values and no type information.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstBuilder.java:60-130](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstBuilder.java:139-246](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstBuilder.java:515-631]()

---

## Type Analysis: TypeAnalysis

`TypeAnalysis.run(DecompilerContext context, Block method)` [TypeAnalysis.java:74-96]() infers and assigns `TypeReference` values to every `Expression.inferredType`, `Expression.expectedType`, and `Variable.type` in the IR tree. The algorithm is a constraint-propagation fixed-point iteration.

**TypeAnalysis Inference Algorithm**

```mermaid
flowchart TD
    init["TypeAnalysis.run(context, Block)"]
    deps["createDependencyGraph()\nPopulate _allExpressions and _assignmentExpressions;\nPre-assign Boolean expected type to Condition/Loop predicates"]
    singles["identifySingleLoadVariables()\nMark variables with exactly one load site;\nmark corresponding assignments as dependsOnSingleLoad"]
    outerloop["Outer loop: while undone expressions remain"]
    innerloop["for each ExpressionToInfer e in _allExpressions"]
    depcheck{"e.dependencies all\nhave known types?"}
    infer["inferTypeForExpression(e.expression)\nSet e.inferredType; propagate\nexpectedType to child arguments"]
    done["e.done = true;\nnumberOfExpressionsAlreadyInferred++"]
    progress{"Progress made\nthis iteration?"}
    vartype["inferTypesForVariables()\nSet Variable.type = common supertype\nof all assignment RHS inferred types;\nInvalidate dependent expressions"]
    nocycle1["ignoreSingleLoadDependencies = true\n(retry ignoring single-load gates)"]
    nocycle2["assignVariableTypesBasedOnPartialInformation = true\n(use partial info to break remaining cycles)"]
    verify["verifyResults()\nAssign Object to null-type variables;\nFix boolean/char constant assignments"]

    init --> deps --> singles --> outerloop
    outerloop --> innerloop
    innerloop --> depcheck
    depcheck -- yes --> infer --> done --> innerloop
    depcheck -- no --> innerloop
    innerloop --> progress
    progress -- yes --> vartype --> outerloop
    progress -- no, ignoreSingleLoad not set --> nocycle1 --> outerloop
    progress -- no, ignoreSingleLoad set --> nocycle2 --> outerloop
    outerloop --> verify
```

### Dependency graph construction

`createDependencyGraph(Node)` [lines 128-188]() recursively walks the IR tree. For each `Expression` it creates an `ExpressionToInfer` record containing:
- `expression` — the `Expression` itself
- `dependencies` — `Variable`s whose types must be known before this expression can be inferred
- `dependsOnSingleLoad` — if set, the assignment waits for the type resolved at the single load context

Two maps are populated:
- `_allExpressions` — flat list of all `ExpressionToInfer` records
- `_assignmentExpressions` — `Map<Variable, List<ExpressionToInfer>>` mapping each variable to expressions that assign to it

### Core inference: inferTypeForExpression

`inferTypeForExpression(Expression, TypeReference expectedType, ...)` [line 777+]() is the per-opcode engine. It switches on `AstCode` and applies JVM type rules:

| Opcode | Inferred type |
|---|---|
| `Load` | Type of the referenced `Variable`; narrows to boolean/char if the expected type demands it |
| `InvokeVirtual` / `InvokeStatic` / `InvokeSpecial` | Method's declared return type |
| `GetField` / `GetStatic` | Field's declared type |
| `CheckCast` | The cast target type |
| `AConstNull` | `BuiltinTypes.Null` |
| `Add`, `Sub`, etc. | JVM numeric promotion of the two operand types |
| Comparison (`CmpEq`, etc.) | `BuiltinTypes.Boolean` |

Expected types are propagated downward to child arguments, allowing integer-vs-boolean and integer-vs-char disambiguation to flow bottom-up.

### Metadata preservation

`shouldInferVariableType(Variable)` [lines 606-638]() returns `false` (do not override) for:
- The `this` parameter
- Non-generic variables with a type from the `LocalVariableTable` attribute (when `_preserveMetadataTypes = true`)
- Generic-type variables with info from `LocalVariableTypeTable` (when `_preserveMetadataGenericTypes = true`)

Generated variables (`isGenerated()`) are always eligible for inference.

### Second pass: TypeInference2

`AstOptimizer` calls `TypeAnalysis.reset(context, method)` followed by `TypeAnalysis.run(context, method)` again at the end of the pipeline [AstOptimizer.java:343-344](). `reset()` [TypeAnalysis.java:98-126]() clears `inferredType` and `expectedType` on all expressions and nulls out `Variable.type` for variables where `shouldResetVariableType()` returns `true`, ensuring a clean slate for the final pass.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/TypeAnalysis.java:74-409](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/TypeAnalysis.java:473-598](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/TypeAnalysis.java:666-775](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizer.java:105-110](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizer.java:339-344]()

---

## Optimization Pipeline: AstOptimizer

`AstOptimizer.optimize(DecompilerContext context, Block method)` [AstOptimizer.java:41-347]() is the static entry point for the IR optimization sequence. All passes are enumerated in `AstOptimizationStep` and applied in fixed order. Each pass is gated by `shouldPerformStep(abortBeforeStep, nextStep)` [lines 349-367](), which allows the pipeline to be halted before any named step — useful for debugging or for the `BytecodeAstLanguage` output mode.

The `AstMethodBodyBuilder` calls this immediately after `ast.AstBuilder.build()` and before `transformBlock()` [AstMethodBodyBuilder.java:200-213]().

**AstOptimizer Phase Overview**

```mermaid
flowchart TD
    subgraph Phase1["Phase 1 - Pre-Inference Normalization"]
        p1a["RemoveRedundantCode"]
        p1b["ReduceBranchInstructionSet\nNormalize __ opcodes; introducePreIncrementOptimization"]
        p1c["InlineVariables - Inlining phase 1"]
        p1d["CopyPropagation - Inlining.copyPropagation()"]
        p1e["RewriteFinallyBlocks + RewriteSynchronized"]
        p1f["SplitToMovableBlocks"]
        p1g["RemoveUnreachableBlocks"]
    end
    subgraph Phase2["Phase 2 - First Type Inference"]
        p2["TypeInference: TypeAnalysis.run(context, method)"]
    end
    subgraph Phase3["Phase 3 - Block-Level Loop (per Block, until fixed-point)"]
        p3["15 passes including:\nSimplifyShortCircuit, JoinBasicBlocks,\nTransformObjectInitializers, TransformArrayInitializers,\nIntroducePostIncrement, MakeAssignmentExpressions,\nInlineLambdas, InlineVariables2, ..."]
    end
    subgraph Phase4["Phase 4 - Control-Flow Reconstruction"]
        p4a["FindLoops - LoopsAndConditions.findLoops()"]
        p4b["FindConditions - LoopsAndConditions.findConditions()"]
        p4c["FlattenNestedMovableBlocks"]
        p4d["GotoRemoval - GotoRemoval.removeGotos() (first pass)"]
        p4e["DuplicateReturns + ReduceIfNesting"]
        p4f["GotoRemoval2 (second pass)"]
        p4g["RecombineVariables + CleanUpTryBlocks"]
    end
    subgraph Phase5["Phase 5 - Final"]
        p5a["InlineVariables3 - Inlining (aggressive mode)"]
        p5b["TypeInference2 - TypeAnalysis.reset() + TypeAnalysis.run()"]
    end
    Phase1 --> Phase2 --> Phase3 --> Phase4 --> Phase5
```

### Complete pass list

| `AstOptimizationStep` | Primary method / class | Phase |
|---|---|---|
| `RemoveRedundantCode` | `removeRedundantCode(method)` | Pre-inference |
| `ReduceBranchInstructionSet` | `reduceBranchInstructionSet(block)` | Pre-inference |
| `InlineVariables` | `Inlining.inlineAllVariables()` | Pre-inference |
| `CopyPropagation` | `Inlining.copyPropagation()` | Pre-inference |
| `RewriteFinallyBlocks` | `rewriteFinallyBlocks()` / `rewriteSynchronized()` | Pre-inference |
| `SplitToMovableBlocks` | `optimizer.splitToMovableBlocks(block)` | Pre-inference |
| `RemoveUnreachableBlocks` | `removeUnreachableBlocks(method)` | Pre-inference |
| `TypeInference` | `TypeAnalysis.run(context, method)` | Type inference |
| `RemoveInnerClassAccessNullChecks` | `RemoveInnerClassAccessNullChecksOptimization` | Block-level |
| `PreProcessShortCircuitAssignments` | `PreProcessShortCircuitAssignmentsOptimization` | Block-level |
| `SimplifyShortCircuit` | `SimplifyShortCircuitOptimization` | Block-level |
| `JoinBranchConditions` | `JoinBranchConditionsOptimization` | Block-level |
| `SimplifyTernaryOperator` | `SimplifyTernaryOperatorOptimization` (x2) | Block-level |
| `JoinBasicBlocks` | `JoinBasicBlocksOptimization` | Block-level |
| `SimplifyLogicalNot` | `SimplifyLogicalNotOptimization` | Block-level |
| `TransformObjectInitializers` | `TransformObjectInitializersOptimization` | Block-level |
| `TransformArrayInitializers` | `TransformArrayInitializersOptimization` + inline | Block-level |
| `IntroducePostIncrement` | `IntroducePostIncrementOptimization` | Block-level |
| `InlineConditionalAssignments` | `InlineConditionalAssignmentsOptimization` | Block-level |
| `MakeAssignmentExpressions` | `MakeAssignmentExpressionsOptimization` | Block-level |
| `InlineLambdas` | `InlineLambdasOptimization` | Block-level |
| `InlineVariables2` | `Inlining.inlineAllInBlock()` + copy propagation | Block-level |
| `MergeDisparateObjectInitializations` | `mergeDisparateObjectInitializations()` | Block-level |
| `FindLoops` | `LoopsAndConditions.findLoops(block)` | Control-flow |
| `FindConditions` | `LoopsAndConditions.findConditions(block)` | Control-flow |
| `FlattenNestedMovableBlocks` | `flattenBasicBlocks(method)` | Control-flow |
| `RemoveRedundantCode2` | `removeRedundantCode(method)` |

---

**Note: This wiki page content was truncated due to reaching the token limit.**

---

# Page: Java AST Construction

# Java AST Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataFilters.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataFilters.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataHelper.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataHelper.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/TypeSubstitutionVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/TypeSubstitutionVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerSettings.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerSettings.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/GotoRemoval.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/GotoRemoval.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/LoopsAndConditions.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/LoopsAndConditions.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Node.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Node.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeAstLanguage.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeAstLanguage.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstMethodBodyBuilder.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstMethodBodyBuilder.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/Keys.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/Keys.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/NameResolveResult.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/NameResolveResult.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/BreakTargetRelocation.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/BreakTargetRelocation.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteSwitchExpressionsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteSwitchExpressionsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/DecompilerTest.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/DecompilerTest.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ImportTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ImportTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/LoopTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/LoopTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SwitchTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SwitchTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ThirdPartyTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ThirdPartyTests.java)
- [Procyon.CompilerTools/src/test/resources/GitHubIssue2$EvilClass.class](Procyon.CompilerTools/src/test/resources/GitHubIssue2$EvilClass.class)
- [Procyon.CompilerTools/src/test/resources/GitHubIssue2.class](Procyon.CompilerTools/src/test/resources/GitHubIssue2.class)
- [Procyon.CompilerTools/src/test/resources/GitHubIssue2.java](Procyon.CompilerTools/src/test/resources/GitHubIssue2.java)
- [Procyon.Decompiler/src/main/java/com/strobel/decompiler/CommandLineOptions.java](Procyon.Decompiler/src/main/java/com/strobel/decompiler/CommandLineOptions.java)
- [Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java](Procyon.Decompiler/src/main/java/com/strobel/decompiler/DecompilerDriver.java)

</details>



## Purpose and Scope

This page documents Layer 2 of Procyon's two-layer AST architecture: the construction of the Java AST within `com.strobel.decompiler.languages.java.ast`. It covers how `java.ast.AstBuilder` converts a `TypeDefinition` into a `CompilationUnit` of `TypeDeclaration` trees, how `AstMethodBodyBuilder.createMethodBody()` bridges the optimized IR `Block` into a Java AST `BlockStatement`, the `Keys` mechanism for attaching typed metadata to AST nodes, and how `AstBuilder.runTransformations()` invokes `TransformationPipeline`.

For the IR AST (Layer 1) construction and optimization that precedes this step, see [IR AST: Construction, Type Analysis, and Optimization](#3.4). For the transformation passes that refine the Java AST after construction, see [AST Transformation Pipeline](#3.6). For final rendering to text, see [Java Source Output and Rendering](#3.7).

---

## Overview: Two Sub-Steps Before Transformation

The Java AST is assembled in two sequential sub-steps before the transformation pipeline runs:

1. **Type-level construction** — `java.ast.AstBuilder` builds the outer shell: package declaration, class/interface/enum header, field declarations, method signatures, and nested type placeholders.
2. **Method body construction** — For each method with a body, `AstMethodBodyBuilder` builds the IR AST (via `com.strobel.decompiler.ast.AstBuilder.build()`), optimizes it, then translates it into Java AST statements and expressions via `transformBlock()`.

After both sub-steps, `AstBuilder.runTransformations()` hands the complete tree to `TransformationPipeline`.

**Diagram: Java AST Construction Pipeline**

```mermaid
flowchart TD
    TypeDef["TypeDefinition"]
    JL["JavaLanguage.decompileType()"]
    AstB["AstBuilder (java.ast)"]
    addType["addType(TypeDefinition)"]
    createTypeCore["createTypeCore()"]
    FieldDecl["FieldDeclaration (per field)"]
    MethodDecl["MethodDeclaration / ConstructorDeclaration"]
    AMBB["AstMethodBodyBuilder.createMethodBody()"]
    IRBuild["com.strobel.decompiler.ast.AstBuilder.build()"]
    IRBlock["IR Block (Layer 1)"]
    AO["AstOptimizer.optimize()"]
    TB["transformBlock()"]
    DV["declareVariables()"]
    BlockSt["BlockStatement (Layer 2)"]
    CU["CompilationUnit"]
    RT["AstBuilder.runTransformations()"]
    TP["TransformationPipeline.runTransformationsUntil()"]
    IPV["InsertParenthesesVisitor"]

    TypeDef --> JL --> AstB --> addType --> createTypeCore
    createTypeCore --> FieldDecl
    createTypeCore --> MethodDecl
    MethodDecl --> AMBB
    AMBB --> IRBuild --> IRBlock --> AO --> TB --> DV --> BlockSt
    BlockSt --> MethodDecl
    createTypeCore --> CU
    AstB --> RT
    RT --> TP
    RT --> IPV
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java:50-200](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstMethodBodyBuilder.java:71-258](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java:83-103]()

---

## `java.ast.AstBuilder`: Type-Level Construction

`AstBuilder` in `com.strobel.decompiler.languages.java.ast` is the top-level coordinator. It must not be confused with `com.strobel.decompiler.ast.AstBuilder`, which is the separate class that builds the IR AST (Layer 1). The two operate at different levels of the pipeline.

### Lifecycle and Context Registration

`AstBuilder` is instantiated with a `DecompilerContext`. Its constructor optionally prepends header comments to the `CompilationUnit` and registers itself into the context:

```java
_context.putUserData(Keys.AST_BUILDER, this);
```

This makes the builder available to downstream transforms and visitors that need to call `convertType()` or other utilities.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java:61-82]()

### `addType(TypeDefinition)`

The external entry point. It:
1. Handles module types specially, emitting a `ModuleDeclaration` via `createModuleNoCache()`
2. Calls `createType(type)` to build the `TypeDeclaration`
3. Sets the `PackageDeclaration` in the `CompilationUnit` the first time a non-empty package is encountered
4. Appends the result under `CompilationUnit.TYPE_ROLE`

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java:127-150]()

### `createType` and the Declaration Cache

`createType(TypeDefinition)` checks `_typeDeclarations` (a `Map<String, Reference<TypeDeclaration>>`) before building. This soft-reference cache prevents re-building the same type when it appears in multiple contexts (e.g., nested types referenced from multiple sites). On a cache miss, it calls `createTypeNoCache()`, which sets `context.currentType` and delegates to `createTypeCore()`.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java:152-200]()

### `createTypeCore`: Assembling the `TypeDeclaration`

`createTypeCore` builds the full `TypeDeclaration` tree for a given `TypeDefinition`. The elements it produces are:

| Source element | Java AST node | Attached key |
|---|---|---|
| Type name and kind | `TypeDeclaration` | `Keys.TYPE_DEFINITION` |
| Modifiers | `JavaModifierToken` list | — |
| Generic type parameters | `TypeParameterDeclaration` list | `Keys.TYPE_REFERENCE` (on each bound) |
| Base class | `AstType` (via `convertType()`) | `Keys.TYPE_REFERENCE` |
| Implemented interfaces | `AstType` list | `Keys.TYPE_REFERENCE` |
| Fields | `FieldDeclaration` | `Keys.FIELD_DEFINITION` |
| Methods | `MethodDeclaration` | `Keys.METHOD_DEFINITION` |
| Constructors | `ConstructorDeclaration` | `Keys.METHOD_DEFINITION` |
| Nested types | `TypeDeclaration` (recursive) | `Keys.TYPE_DEFINITION` |
| Annotations on the type | `Annotation` nodes | `Keys.TYPE_REFERENCE` (on type ref) |

For each method or constructor that has a body and where `_decompileMethodBodies` is `true`, `createTypeCore` calls `AstMethodBodyBuilder.createMethodBody()` to produce the `BlockStatement`.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java:187-400]()

### `convertType(TypeReference) → AstType`

Converts a metadata-layer `TypeReference` to a syntax-tree `AstType` node. The conversion is governed by a `ConvertTypeOptions` object that controls whether wildcards, type arguments, and type parameter definitions are emitted.

| `TypeReference` kind | Produced `AstType` | `Keys.TYPE_REFERENCE` set? |
|---|---|---|
| `ICompoundType` | `IntersectionType` | Yes |
| `UnionType` | `ast.UnionType` | Yes |
| Array | element type wrapped by `makeArrayType()` | — |
| Generic parameter | `SimpleType(simpleName)` | Yes |
| Primitive | `SimpleType(simpleName)` | Yes (resolved definition) |
| Wildcard | `WildcardType` ± bound | Yes |
| Named reference | `SimpleType` or `ComposedType` | Yes |

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java:202-315]()

### `createParameters`

Produces a list of `ParameterDeclaration` nodes from `Iterable<ParameterDefinition>`. Each node receives:
- `Keys.PARAMETER_DEFINITION` → the backing `ParameterDefinition`
- Annotations forwarded from the parameter definition
- A `FINAL` modifier if `p.isFinal()`

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java:210-232]()

---

## `AstMethodBodyBuilder`: Method Body Construction

`AstMethodBodyBuilder` is a package-private class used once per method body. Its only external interface is the static `createMethodBody` factory.

### Static Entry Point

```
AstMethodBodyBuilder.createMethodBody(
    AstBuilder astBuilder,
    MethodDefinition method,
    DecompilerContext context,
    Iterable<ParameterDeclaration> parameters
) → BlockStatement
```

This static method:
1. Pushes `method` into `context.currentMethod`
2. Instantiates a private `AstMethodBodyBuilder`
3. Calls the instance `createMethodBody(parameters)`
4. On any exception, calls `createErrorBlock()` to produce a `BlockStatement` containing the raw bytecode and error diagnostics as comments, followed by `throw new IllegalStateException(...)` to keep the output syntactically valid

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstMethodBodyBuilder.java:71-101](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstMethodBodyBuilder.java:103-184]()

### Instance `createMethodBody` Sequence

**Diagram: AstMethodBodyBuilder.createMethodBody Internal Flow**

```mermaid
sequenceDiagram
    participant AMBB as "AstMethodBodyBuilder"
    participant IRB as "com.strobel.decompiler.ast.AstBuilder"
    participant AO as "AstOptimizer"
    participant TB as "transformBlock()"
    participant DV as "declareVariables()"

    AMBB->>IRB: "build(MethodBody, true, context)"
    IRB-->>AMBB: "IR Block"
    AMBB->>AO: "optimize(context, Block)"
    AO-->>AMBB: "(IR Block mutated in-place)"
    AMBB->>AMBB: "populateVariables(mv, Block)"
    AMBB->>AMBB: "updateParameterDeclarations(mv, params)"
    AMBB->>TB: "transformBlock(Block)"
    TB-->>AMBB: "BlockStatement"
    AMBB->>AMBB: "CommentStatement.replaceAll(astBlock)"
    AMBB->>DV: "declareVariables(mv, astBlock)"
    DV-->>AMBB: "(VariableDeclarationStatements inserted)"
    AMBB->>AMBB: "visit LambdaExpressions, handle inner bodies"
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstMethodBodyBuilder.java:193-258]()

The `MethodVariables mv` object (a private inner class) collects all `Variable` instances seen in the IR tree, separated into `methodParameters`, `localVariables`, and `lambdas`. `updateParameterDeclarations` uses this to synchronize the parameter names inferred from the IR into the `ParameterDeclaration` nodes created earlier by `AstBuilder.createParameters()`.

---

## IR-to-Java AST Translation

`transformBlock()` and `transformNode()` recursively convert IR AST nodes into Java AST nodes.

### `transformBlock(Block) → BlockStatement`

Creates a new `BlockStatement` and iterates the IR `Block`'s children, calling `transformNode(node, nextNode)` for each. The `nextNode` argument enables the `MonitorEnter` + `TryCatchBlock` adjacency check that produces `SynchronizedStatement`.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstMethodBodyBuilder.java:310-332]()

### `transformNode`: IR Node → Java Statement Mapping

| IR node type | Condition | Java AST node |
|---|---|---|
| `Label` | — | `LabelStatement` |
| `Block` | — | `BlockStatement` (recursive) |
| `Expression` (AstCode.MonitorEnter) | next is `TryCatchBlock` with `MonitorExit` finally | `SynchronizedStatement` |
| `Expression` | general case | `ExpressionStatement` |
| `Loop` | `LoopType.PostCondition` | `DoWhileStatement` |
| `Loop` | `LoopType.PreCondition` or no condition | `WhileStatement` |
| `Condition` | — | `IfElseStatement` |
| `Switch` | — | `SwitchStatement` |
| `TryCatchBlock` | — | `TryCatchStatement` |

For `TryCatchBlock`, each `CatchBlock` becomes a `CatchClause` with `Keys.VARIABLE` set on it for the exception variable. For `Switch`, each `CaseBlock` becomes a `SwitchSection`.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstMethodBodyBuilder.java:334-514]()

### `transformByteCode`: IR Expression → Java AST Expression

`transformExpression` delegates to `transformByteCode`, a large switch on `byteCode.getCode()` (`AstCode`). All arguments are recursively translated first. Key mappings:

| `AstCode` value | Produced Java AST expression |
|---|---|
| `Nop` | `null` (statement dropped) |
| `AConstNull` | `NullReferenceExpression` |
| `LdC` (TypeReference operand) | `ClassOfExpression` |
| `LdC` (MethodHandle operand) | `MethodHandlePlaceholder` |
| `LdC` (primitive/string) | `PrimitiveExpression` |
| `Store` | `AssignmentExpression` |
| `Load` | `IdentifierExpression` |
| `GetField` / `GetStatic` | `MemberReferenceExpression` |
| `PutField` / `PutStatic` | `AssignmentExpression` |
| `InvokeVirtual`, `InvokeStatic`, `InvokeInterface`, `InvokeSpecial` | `InvocationExpression` |
| `New` | `ObjectCreationExpression` |
| `NewArray` / `MultiANewArray` | `ArrayCreationExpression` |
| `CheckCast` | `CastExpression` |
| `InstanceOf` | `InstanceOfExpression` |
| `Return` | `ReturnStatement` |
| `Throw` | `ThrowStatement` |
| `Neg` | `UnaryOperatorExpression(Minus)` |
| `Not` | `UnaryOperatorExpression(BitNot)` |
| `Add`, `Sub`, `Mul`, `Div`, etc. | `BinaryOperatorExpression` |
| `TernaryOp` | `ConditionalExpression` |
| `InvokeDynamic` | `DynamicCallSiteExpression` (with `Keys.DYNAMIC_CALL_SITE`) |

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstMethodBodyBuilder.java:533-1300]()

### Variable Declaration Insertion

After `transformBlock()`, `declareVariables()` iterates `_localVariablesToDefine` (the set of `Variable` instances that need an explicit declaration). For each:
1. Calls `_astBuilder.convertType(variableType)` to produce the `AstType`
2. Creates a `VariableDeclarationStatement` and attaches `Keys.VARIABLE`
3. Inserts it before the first use in the `BlockStatement`

For anonymous types used as a variable type, the declared type is widened to the first implemented interface or base class.

`astBlock.putUserData(Keys.NAME_VARIABLES, vi.nv)` stores the variable naming information on the block for use by downstream transforms.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstMethodBodyBuilder.java:278-308]()

### Lambda Body Post-Processing

After variable declarations, a `DepthFirstAstVisitor` traverses the `BlockStatement` looking for `LambdaExpression` nodes. For each one, it:
1. Retrieves the `DynamicCallSite` from `Keys.DYNAMIC_CALL_SITE`
2. Looks up the corresponding `Lambda` from `mv.lambdas`
3. Calls `declareVariables` for the lambda body
4. Updates the lambda's parameter names
5. Applies `LAMBDA_BODY_PATTERN` to simplify single-expression bodies: `{ return expr; }` is collapsed to just `expr`

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstMethodBodyBuilder.java:219-256]()

---

## `Keys`: Attaching Metadata to AST Nodes

`Keys` is a class of static `Key<T>` constants defined in `com.strobel.decompiler.languages.java.ast.Keys`. Every `AstNode` extends `UserDataStore`, which supports `putUserData(Key<T>, T)` / `getUserData(Key<T>)`. Keys provide a typed side-channel for associating original metadata with the synthesized AST nodes, used extensively by transforms and the output visitor.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/Keys.java:31-80]()

### Key Reference

| Constant | Type parameter `T` | Primary attachment site |
|---|---|---|
| `Keys.VARIABLE` | `Variable` | `VariableDeclarationStatement`, `VariableInitializer`, `IdentifierExpression`, `CatchClause` |
| `Keys.VARIABLE_DEFINITION` | `VariableDefinition` | Low-level variable nodes |
| `Keys.PARAMETER_DEFINITION` | `ParameterDefinition` | `ParameterDeclaration` |
| `Keys.MEMBER_REFERENCE` | `MemberReference` | `InvocationExpression`, `MemberReferenceExpression` |
| `Keys.FIELD_DEFINITION` | `FieldDefinition` | `FieldDeclaration` |
| `Keys.METHOD_DEFINITION` | `MethodDefinition` | `MethodDeclaration`, `ConstructorDeclaration` |
| `Keys.TYPE_DEFINITION` | `TypeDefinition` | `TypeDeclaration` |
| `Keys.TYPE_REFERENCE` | `TypeReference` | All `AstType` subtypes |
| `Keys.DYNAMIC_CALL_SITE` | `DynamicCallSite` | `LambdaExpression`, `DynamicCallSiteExpression` |
| `Keys.AST_BUILDER` | `AstBuilder` | `DecompilerContext` user data |
| `Keys.NAME_VARIABLES` | `NameVariables` | `BlockStatement` |
| `Keys.PACKAGE_REFERENCE` | `PackageReference` | `PackageDeclaration` |
| `Keys.MODULE_REFERENCE` | `ModuleReference` | `ModuleDeclaration` |

**Diagram: Keys Bridging Metadata to Java AST Nodes**

```mermaid
flowchart LR
    subgraph "Metadata Layer"
        V["Variable"]
        PD["ParameterDefinition"]
        FD["FieldDefinition"]
        MD["MethodDefinition"]
        TD["TypeDefinition"]
        TR["TypeReference"]
        DCS["DynamicCallSite"]
        NV["NameVariables"]
    end

    subgraph "Keys (java.ast.Keys)"
        KV["Keys.VARIABLE"]
        KPD["Keys.PARAMETER_DEFINITION"]
        KFD["Keys.FIELD_DEFINITION"]
        KMD["Keys.METHOD_DEFINITION"]
        KTD["Keys.TYPE_DEFINITION"]
        KTR["Keys.TYPE_REFERENCE"]
        KDCS["Keys.DYNAMIC_CALL_SITE"]
        KNV["Keys.NAME_VARIABLES"]
    end

    subgraph "Java AST Nodes"
        VDS["VariableDeclarationStatement"]
        ParamDecl["ParameterDeclaration"]
        FieldDecl["FieldDeclaration"]
        MethodDecl["MethodDeclaration"]
        TypeDecl["TypeDeclaration"]
        AstTypeNode["AstType (SimpleType etc.)"]
        LambdaExpr["LambdaExpression"]
        BlockSt["BlockStatement"]
    end

    V --> KV --> VDS
    PD --> KPD --> ParamDecl
    FD --> KFD --> FieldDecl
    MD --> KMD --> MethodDecl
    TD --> KTD --> TypeDecl
    TR --> KTR --> AstTypeNode
    DCS --> KDCS --> LambdaExpr
    NV --> KNV --> BlockSt
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/Keys.java:31-80](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java:61-82](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstMethodBodyBuilder.java:278-310]()

---

## Running the Transformation Pipeline

Once the `CompilationUnit` is fully populated, `AstBuilder.runTransformations()` is called.

### `runTransformations()`

```
public final void runTransformations(Predicate<IAstTransform> transformAbortCondition)
```

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstBuilder.java:117-125]()

Steps:
1. Calls `TransformationPipeline.runTransformationsUntil(_compileUnit, transformAbortCondition, _context)` — iterates through every transform in order, calling `transform.run(_compileUnit)` on each.
2. Calls `_compileUnit.acceptVisitor(new InsertParenthesesVisitor(), null)` — adds parentheses where required by Java operator precedence rules.
3. Sets `_haveTransformationsRun = true` to prevent re-running.

The `transformAbortCondition` predicate, when non-null, causes the loop to stop when a transform matching the predicate is reached. This is used for partial decompilation and debugging.

### `TransformationPipeline.runTransformationsUntil`

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java:83-103]()

```
for (IAstTransform transform : createPipeline(context)) {
    if (abortCondition != null && abortCondition.test(transform)) return;
    transform.run(node);  // node is the CompilationUnit
}
```

`createPipeline(DecompilerContext)` returns a fixed-order array of approximately 40 `IAstTransform` instances. Each transform receives the `CompilationUnit` root and traverses as needed. At `FINE` log level, the name of each running transform is logged. The ordered list and purpose of each transform is covered in [AST Transformation Pipeline](#3.6).

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java:26-103]()

---

# Page: AST Transformation Pipeline

# AST Transformation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/flowanalysis/ControlFlowGraph.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/flowanalysis/ControlFlowGraph.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/attributes/InnerClassEntry.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/attributes/InnerClassEntry.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/attributes/RecordAttribute.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/attributes/RecordAttribute.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/attributes/RecordComponentInfo.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/attributes/RecordComponentInfo.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ConversionType.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ConversionType.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/FieldDefinition.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/FieldDefinition.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/FieldReference.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/FieldReference.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/GenericParameter.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/GenericParameter.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/JvmType.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/JvmType.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataFilters.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataFilters.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataHelper.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataHelper.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataParser.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataParser.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataResolver.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataResolver.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodDefinition.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodDefinition.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodReference.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodReference.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/RecordTypeDefinition.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/RecordTypeDefinition.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Lambda.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Lambda.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/LoopsAndConditions.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/LoopsAndConditions.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Variable.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Variable.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstNode.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstNode.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/BinaryOperatorType.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/BinaryOperatorType.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/ContextTrackingVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/ContextTrackingVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/JavaResolver.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/JavaResolver.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/LocalClassHelper.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/LocalClassHelper.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/NameResolveResult.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/NameResolveResult.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/AddStandardAnnotationsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/AddStandardAnnotationsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/BreakTargetRelocation.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/BreakTargetRelocation.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/ConvertLoopsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/ConvertLoopsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EliminateSyntheticAccessorsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EliminateSyntheticAccessorsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EnumRewriterTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EnumRewriterTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EnumSwitchRewriterTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EnumSwitchRewriterTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/InsertNecessaryConversionsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/InsertNecessaryConversionsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/IntroduceInitializersTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/IntroduceInitializersTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/IntroduceOuterClassReferencesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/IntroduceOuterClassReferencesTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/MarkReferencedSyntheticsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/MarkReferencedSyntheticsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/MergeResourceTryStatementsVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/MergeResourceTryStatementsVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/NewTryWithResourcesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/NewTryWithResourcesTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveHiddenMembersTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveHiddenMembersTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveImplicitBoxingTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveImplicitBoxingTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteLocalClassesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteLocalClassesTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteRecordClassesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteRecordClassesTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/SimplifyArithmeticExpressionsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/SimplifyArithmeticExpressionsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/SimplifyAssignmentsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/SimplifyAssignmentsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TryWithResourcesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TryWithResourcesTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/RedundantCastUtility.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/RedundantCastUtility.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/TypeUtilities.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/TypeUtilities.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/assembler/metadata/MetadataHelperTests.java](Procyon.CompilerTools/src/test/java/com/strobel/assembler/metadata/MetadataHelperTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/assembler/metadata/MetadataResolverTests.java](Procyon.CompilerTools/src/test/java/com/strobel/assembler/metadata/MetadataResolverTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ArrayCreationTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ArrayCreationTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/BoxingTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/BoxingTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/CallTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/CallTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/CastTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/CastTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ConstructorTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ConstructorTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/EnumTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/EnumTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ImportTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ImportTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/InnerClassTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/InnerClassTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/LoopTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/LoopTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/OperatorTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/OperatorTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SwitchTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SwitchTests.java)
- [Procyon.Core/src/main/java/com/strobel/core/CollectionUtilities.java](Procyon.Core/src/main/java/com/strobel/core/CollectionUtilities.java)

</details>



## Purpose and Scope

This page documents every transform registered in `TransformationPipeline`, the order they run, and the category each belongs to. The pipeline operates on the Java AST (`CompilationUnit`) produced by `AstMethodBodyBuilder`, after the IR AST has been fully optimized, and before `JavaOutputVisitor` renders source text.

For the Java AST construction step that precedes this pipeline, see [Java AST Construction](#3.5). For the rendering step that follows, see [Java Source Output and Rendering](#3.7).

Three categories of transforms have dedicated sub-pages:
- **Control flow and loop transforms** → [3.6.1](#3.6.1)
- **Cast, boxing, and expression simplification transforms** → [3.6.2](#3.6.2)
- **Class structure transforms** → [3.6.3](#3.6.3)

---

## Execution Model

The pipeline is implemented entirely in `TransformationPipeline`:

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java:26-104]()

Two static methods drive it:

| Method | Signature | Role |
|--------|-----------|------|
| `createPipeline` | `createPipeline(DecompilerContext) → IAstTransform[]` | Instantiates all transforms in fixed order |
| `runTransformationsUntil` | `runTransformationsUntil(AstNode, Predicate<IAstTransform>, DecompilerContext)` | Iterates the pipeline; calls `transform.run(node)` for each; stops early if the predicate returns `true` |

Every transform implements the `IAstTransform` interface, which has a single method:

```java
void run(AstNode root);
```

The `root` argument is the entire `CompilationUnit`. Transforms may traverse and mutate the tree in place. Most transforms extend `ContextTrackingVisitor<T>`, a `DepthFirstAstVisitor` subclass that tracks the current `TypeDefinition` and `MethodDefinition` in the `DecompilerContext` as the visitor descends.

Sources: `TransformationPipeline.java`, `DeclareVariablesTransform.java`, `EliminateSyntheticAccessorsTransform.java`

---

## Pipeline Invocation Sequence

**Diagram: How `TransformationPipeline` is invoked**

```mermaid
sequenceDiagram
    participant JL as "JavaLanguage"
    participant AB as "java.ast.AstBuilder"
    participant TP as "TransformationPipeline"
    participant TX as "IAstTransform (each in order)"
    participant JOV as "JavaOutputVisitor"

    JL->>AB: decompileType(typeDefinition, options, output)
    AB->>TP: runTransformationsUntil(compilationUnit, null, context)
    TP->>TP: createPipeline(context)
    loop for each IAstTransform in array
        TP->>TX: transform.run(compilationUnit)
        TX-->>TP: AST mutated in place
    end
    AB->>JOV: compilationUnit.acceptVisitor(visitor, null)
    JOV-->>JL: rendered source text via ITextOutput
```

Sources: `TransformationPipeline.java:83-103`

---

## Transform Categories

**Diagram: Transforms grouped by functional category**

```mermaid
graph TD
    subgraph CF["Control Flow and Loop (3.6.1)"]
        cf1["ConvertLoopsTransform"]
        cf2["BreakTargetRelocation"]
        cf3["LabelCleanupTransform"]
        cf4["TryWithResourcesTransform"]
        cf5["NewTryWithResourcesTransform"]
        cf6["DeclareVariablesTransform"]
        cf7["MergeResourceTryStatementsVisitor"]
    end

    subgraph CE["Cast and Expression Simplification (3.6.2)"]
        ce1["RemoveImplicitBoxingTransform"]
        ce2["RemoveRedundantCastsTransform"]
        ce3["InsertNecessaryConversionsTransform"]
        ce4["RewriteBoxingCastsTransform"]
        ce5["SimplifyAssignmentsTransform"]
        ce6["SimplifyArithmeticExpressionsTransform"]
        ce7["VarArgsTransform"]
    end

    subgraph CS["Class Structure (3.6.3)"]
        cs1["EnumRewriterTransform"]
        cs2["EliminateSyntheticAccessorsTransform"]
        cs3["RewriteRecordClassesTransform"]
        cs4["RewriteLocalClassesTransform"]
        cs5["IntroduceOuterClassReferencesTransform"]
        cs6["IntroduceInitializersTransform"]
        cs7["MarkReferencedSyntheticsTransform"]
        cs8["RemoveHiddenMembersTransform"]
        cs9["AddStandardAnnotationsTransform"]
        cs10["DeclareLocalClassesTransform"]
    end

    subgraph SW["Switch and Pattern"]
        sw1["EnumSwitchRewriterTransform"]
        sw2["EclipseEnumSwitchRewriterTransform"]
        sw3["StringSwitchRewriterTransform"]
        sw4["EclipseStringSwitchRewriterTransform"]
        sw5["RewriteSwitchExpressionsTransform"]
        sw6["FlattenSwitchBlocksTransform"]
        sw7["IntroducePatternMatchingTransform"]
    end

    subgraph LM["Lambda and Dynamic"]
        lm1["LambdaTransform"]
        lm2["RewriteNewArrayLambdas"]
        lm3["MethodHandleConstantRewriter"]
        lm4["IntroduceStringConcatenationTransform"]
        lm5["InvokeDynamicRewriter"]
    end

    subgraph Misc["Miscellaneous"]
        m1["RewriteLegacyClassConstantsTransform"]
        m2["AssertStatementTransform"]
        m3["FlattenElseIfStatementsTransform"]
        m4["InlineEscapingAssignmentsTransform"]
        m5["InsertConstantReferencesTransform"]
        m6["AddReferenceQualifiersTransform"]
        m7["CollapseImportsTransform"]
    end
```

Sources: `TransformationPipeline.java:30-81`

---

## Ordered Transform Reference

The table below lists every entry in `createPipeline()` in execution order. When a class appears more than once, the duplicate entry's reason is noted.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java:30-81]()

| # | Transform Class | Category | What It Does |
|---|----------------|----------|--------------|
| 1 | `RewriteLegacyClassConstantsTransform` | Misc | Replaces pre-Java-5 class literal calls (`class$("com.example.Foo")`) with `Foo.class` syntax |
| 2 | `EnumRewriterTransform` | Class Structure (3.6.3) | Converts compiled enum representation (`$VALUES`, synthetic `values()` and `ordinal()`) into source-level `enum` declarations |
| 3 | `EnumSwitchRewriterTransform` | Switch | Unwraps compiler-generated `$SwitchMap` arrays used in `switch`-on-enum into direct `switch(enumValue)` |
| 4 | `EclipseEnumSwitchRewriterTransform` | Switch | Same as above for the Eclipse compiler's enum-switch variant |
| 5 | `AssertStatementTransform` | Misc | Converts the `if (!$assertionsDisabled && !condition) throw new AssertionError()` pattern to `assert condition` |
| 6 | `RemoveImplicitBoxingTransform` | Cast/Expression (3.6.2) | Removes explicit `Integer.valueOf(x)` (boxing) and `x.intValue()` (unboxing) calls that Java's autoboxing makes implicit |
| 7 | `RemoveRedundantCastsTransform` | Cast/Expression (3.6.2) | Removes casts proven unnecessary by type inference; uses `RedundantCastUtility.getRedundantCastsInside()` |
| 8 | `ConvertLoopsTransform` | Control Flow (3.6.1) | Converts `while` loops to `for` loops; detects iterator-based and array-indexed `for-each` patterns |
| 9 | `BreakTargetRelocation` | Control Flow (3.6.1) | Converts residual `GotoStatement` nodes to `BreakStatement` with labels; restructures switch section fall-through |
| 10 | `LabelCleanupTransform` | Control Flow (3.6.1) | Removes `LabelStatement` nodes that are no longer targeted by any `break` or `continue` after goto conversion |
| 11 | `TryWithResourcesTransform` | Control Flow (3.6.1) | Recognizes the Java 7 compiler's try-catch-finally pattern (with `savedException` variable) and rewrites it as `try`-with-resources |
| 12 | `NewTryWithResourcesTransform` | Control Flow (3.6.1) | Handles the updated try-with-resources bytecode pattern emitted by Java 9+ compilers |
| 13 | `DeclareVariablesTransform` | Control Flow (3.6.1) | Uses `DefiniteAssignmentAnalysis` to find the tightest scope for each variable; inserts `VariableDeclarationStatement`; infers `final` where applicable |
| 14 | `MergeResourceTryStatementsVisitor` | Control Flow (3.6.1) | Collapses consecutive try-with-resources blocks into a single `try` with multiple resource declarations |
| 15 | `StringSwitchRewriterTransform` | Switch | Rewrites the double-switch string pattern (hashCode + equals) emitted by `javac` into `switch(string)` |
| 16 | `EclipseStringSwitchRewriterTransform` | Switch | Same as above for the Eclipse compiler's string-switch variant |
| 17 | `SimplifyAssignmentsTransform` | Cast/Expression (3.6.2) | Introduces compound assignment operators (`+=`, `-=`, etc.) and promotes `x = x + 1` to `x++` / `++x` |
| 18 | `EliminateSyntheticAccessorsTransform` | Class Structure (3.6.3) | Inlines calls to compiler-generated `access$nnn` bridge methods with direct field or method accesses |
| 19 | `LambdaTransform` | Lambda | Converts `invokedynamic` lambda sites and method references into Java lambda expressions (`->`) and `::` references |
| 20 | `RewriteNewArrayLambdas` | Lambda | Handles array constructor references (`Type[]::new`) produced from lambda bootstrap metadata |
| 21 | `RewriteRecordClassesTransform` | Class Structure (3.6.3) | Reconstructs Java 16+ `record` declarations from their compiled form |
| 22 | `RewriteLocalClassesTransform` | Class Structure (3.6.3) | Repairs local and anonymous class constructor signatures by removing compiler-inserted outer-this and captured-variable parameters |
| 23 | `IntroduceOuterClassReferencesTransform` | Class Structure (3.6.3) | Replaces synthetic `this$0` field accesses with qualified `OuterClass.this.member` references |
| 24 | `RewriteInnerClassConstructorCalls` | Class Structure (3.6.3) | Adjusts `new Inner(outerThis, ...)` call sites to remove the implicit outer-instance argument |
| 25 | `RemoveRedundantInitializersTransform` | Class Structure (3.6.3) | Removes field initializers that assign Java's default value (`null`, `0`, `false`) since those are already implicit |
| 26 | `FlattenElseIfStatementsTransform` | Misc | Converts `else { if (...) { ... } }` nesting into `else if (...)` |
| 27 | `RewriteSwitchExpressionsTransform` | Switch | Converts Java 14+ switch expressions and arrow-form switch statements from bytecode form to source form. **Ordering invariant**: all transforms requiring control-flow analysis (CFA) or definite assignment analysis (DAA) must run before this point. |
| 28 | `AssertStatementTransform` | Misc | *(Repeat)* Runs again to handle any assert patterns introduced by switch expression rewriting |
| 29 | `FlattenSwitchBlocksTransform` | Switch | Removes superfluous `BlockStatement` wrappers inside switch sections |
| 30 | `IntroduceInitializersTransform` | Class Structure (3.6.3) | Moves assignments from constructors or static initializers to inline field initializers where the assignment always runs unconditionally |
| 31 | `MarkReferencedSyntheticsTransform` | Class Structure (3.6.3) | Scans the entire AST to mark which synthetic members are still referenced, for use by `RemoveHiddenMembersTransform` |
| 32 | `RemoveRedundantCastsTransform` | Cast/Expression (3.6.2) | *(Repeat)* Removes casts that became redundant after synthetic accessor inlining (position 18) |
| 33 | `RewriteBoxingCastsTransform` | Cast/Expression (3.6.2) | Rewrites explicit casts from boxed types (e.g., `(int)(Integer)x`) into canonical unboxing form |
| 34 | `InsertNecessaryConversionsTransform` | Cast/Expression (3.6.2) | Inserts explicit casts wherever `MetadataHelper.getConversionType()` returns `EXPLICIT` or `NONE`; removes casts made redundant by this process |
| 35 | `MethodHandleConstantRewriter` | Lambda | Rewrites `MethodHandle` constant pool entries into source-level `::` method-reference expressions |
| 36 | `IntroduceStringConcatenationTransform` | Lambda | Converts `StringBuilder.append(...)` chains (pre-Java-9 style) into `+` string concatenation |
| 37 | `InvokeDynamicRewriter` | Lambda | Handles any remaining `invokedynamic` call sites not converted by `LambdaTransform` |
| 38 | `SimplifyAssignmentsTransform` | Cast/Expression (3.6.2) | *(Repeat)* Runs again to simplify compound assignments exposed by synthetic accessor inlining and string concatenation rewriting |
| 39 | `InlineEscapingAssignmentsTransform` | Misc | Inlines assignments that escape their declaration scope into the expression that consumes them |
| 40 | `VarArgsTransform` | Cast/Expression (3.6.2) | Converts explicit array arguments passed to vararg methods into the vararg calling convention |
| 41 | `InsertConstantReferencesTransform` | Misc | Replaces inlined constant values with references to their defining `static final` field |
| 42 | `SimplifyArithmeticExpressionsTransform` | Cast/Expression (3.6.2) | Simplifies arithmetic idioms: `x ^ -1` → `~x`, `x + (-y)` → `x - y`, `-(int)x` → `~x + 1`, and similar patterns |
| 43 | `DeclareLocalClassesTransform` | Class Structure (3.6.3) | Moves local class `TypeDeclaration` nodes from the method's preamble to their first point of use |
| 44 | `IntroducePatternMatchingTransform` | Switch | Reconstructs Java 16+ `instanceof` pattern matching (`instanceof Type varName`) from the bytecode's manual cast pattern |
| 45 | `AddStandardAnnotationsTransform` | Class Structure (3.6.3) | Adds `@Override`, `@Deprecated`, and other standard annotations inferred from method metadata flags |
| 46 | `AddReferenceQualifiersTransform` | Misc | Adds qualifying prefixes to member references that would be ambiguous without them |
| 47 | `RemoveHiddenMembersTransform` | Class Structure (3.6.3) | Removes synthetic members that `MarkReferencedSyntheticsTransform` determined are no longer externally referenced |
| 48 | `CollapseImportsTransform` | Misc | Consolidates the import list: removes unused imports, adds wildcard imports where appropriate |

Sources: `TransformationPipeline.java:30-81`, `DeclareVariablesTransform.java`, `RemoveImplicitBoxingTransform.java`, `EliminateSyntheticAccessorsTransform.java`, `TryWithResourcesTransform.java`, `BreakTargetRelocation.java`, `SimplifyArithmeticExpressionsTransform.java`, `InsertNecessaryConversionsTransform.java`

---

## Ordering Constraints

### Transforms That Run Twice

Some classes appear in the pipeline more than once because intermediate passes create new patterns that the earlier pass could not yet see.

| Class | Positions | Reason for Repeat |
|-------|-----------|-------------------|
| `AssertStatementTransform` | 5, 28 | `RewriteSwitchExpressionsTransform` (27) can produce patterns matching the assert guard |
| `RemoveRedundantCastsTransform` | 7, 32 | `EliminateSyntheticAccessorsTransform` (18) inlines accessor bodies that contain casts |
| `SimplifyAssignmentsTransform` | 17, 38 | Accessor inlining (18) and string concatenation rewriting (36) expose new compound-assignment opportunities |

### CFA / DAA Invariant

A comment in `createPipeline()` at position 27 marks a hard ordering boundary:

> *Any transform that requires control-flow analysis (CFA) or definite assignment analysis (DAA) must complete before `RewriteSwitchExpressionsTransform`.*

The primary consumer of DAA is `DeclareVariablesTransform` (13), which uses `DefiniteAssignmentAnalysis` to determine variable liveness and `final` eligibility. After switch expression rewriting, the control-flow graph of the method body may no longer reflect the original bytecode structure, making DAA results unreliable.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java:57-58]()

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java:59-113]()

Sources: `TransformationPipeline.java:57-58`, `DeclareVariablesTransform.java:147-171`, `DefiniteAssignmentAnalysis.java:59-113`

---

## Key Supporting Classes

| Class | Package | Role |
|-------|---------|------|
| `IAstTransform` | `ast.transforms` | Single-method interface (`void run(AstNode)`); implemented by every transform |
| `ContextTrackingVisitor<T>` | `ast.transforms` | `DepthFirstAstVisitor` subclass; tracks current `TypeDefinition` and `MethodDefinition` in `DecompilerContext` as the visitor descends |
| `DecompilerContext` | `decompiler` | Passed to all transforms; holds `DecompilerSettings`, current type/method context, and user data (e.g., `Keys.AST_BUILDER`) |
| `DefiniteAssignmentAnalysis` | `ast` | Builds a control-flow graph over a `BlockStatement`; determines definite/potential assignment status for each variable at each program point; used by `DeclareVariablesTransform` |
| `RedundantCastUtility` | `languages.java.utilities` | Shared utility for cast redundancy checking; used by `RemoveRedundantCastsTransform` and `InsertNecessaryConversionsTransform` |
| `JavaResolver` | `ast` | `Function<AstNode, ResolveResult>` implementation; used by many transforms to look up the `TypeReference` of an expression node |

Sources: `TransformationPipeline.java`, `DeclareVariablesTransform.java`, `DefiniteAssignmentAnalysis.java:40-113`, `RedundantCastUtility.java:39-97`, `InsertNecessaryConversionsTransform.java:39-59`, `JavaResolver.java:29-39`

---

# Page: Control Flow and Loop Transforms

# Control Flow and Loop Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataFilters.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataFilters.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataHelper.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataHelper.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstBuilder.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstBuilder.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstCode.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstCode.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizer.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizer.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Inlining.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Inlining.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/LoopsAndConditions.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/LoopsAndConditions.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/PatternMatching.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/PatternMatching.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/TypeAnalysis.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/TypeAnalysis.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstNode.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/AstNode.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/InsertParenthesesVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/InsertParenthesesVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/NameResolveResult.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/NameResolveResult.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/BreakTargetRelocation.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/BreakTargetRelocation.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/ConvertLoopsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/ConvertLoopsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/MergeResourceTryStatementsVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/MergeResourceTryStatementsVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/NewTryWithResourcesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/NewTryWithResourcesTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TryWithResourcesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TryWithResourcesTransform.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ConditionalTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ConditionalTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/HandlerTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/HandlerTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ImportTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ImportTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/LoopTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/LoopTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SwitchTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SwitchTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SyncTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SyncTests.java)

</details>



## Purpose and Scope

This page covers the group of Java AST transformation passes that restructure control flow constructs into idiomatic Java source. These transforms operate on the Layer 2 Java AST after `AstMethodBodyBuilder` has produced it from the optimized IR Block. They run sequentially as part of the `TransformationPipeline` and handle loops, break/continue routing, try-with-resources reconstruction, and variable declaration placement.

Transforms covered here:
- `ConvertLoopsTransform` — promotes `WhileStatement` nodes to `ForStatement`, `ForeachStatement`, and `DoWhileStatement`
- `BreakTargetRelocation` — converts raw `GotoStatement` nodes to labeled `break`/`continue`
- `TryWithResourcesTransform` — recognizes the Java 7 compiled try-with-resources pattern
- `NewTryWithResourcesTransform` — recognizes the Java 9+ compiled try-with-resources pattern
- `MergeResourceTryStatementsVisitor` — merges nested single-resource try-with-resources
- `DeclareVariablesTransform` — determines optimal variable declaration placement, backed by `DefiniteAssignmentAnalysis`

For the complete ordered list of all transforms and their categories, see [AST Transformation Pipeline](#3.6). For how the Java AST is constructed from the IR, see [Java AST Construction](#3.5). For the IR-level loop and goto handling that precedes this layer, see [IR AST: Construction, Type Analysis, and Optimization](#3.4).

---

## Position in the Transformation Pipeline

The six transforms documented here occupy positions 8–14 in the pipeline defined in `TransformationPipeline.createPipeline()`.

**Pipeline context around these transforms:**

```mermaid
flowchart LR
    prev["RemoveRedundantCastsTransform\n(position 7)"]
    CLT["ConvertLoopsTransform\n(8)"]
    BTR["BreakTargetRelocation\n(9)"]
    LCT["LabelCleanupTransform\n(10)"]
    TWRT["TryWithResourcesTransform\n(11)"]
    NTWRT["NewTryWithResourcesTransform\n(12)"]
    DVT["DeclareVariablesTransform\n(13)"]
    MRTS["MergeResourceTryStatementsVisitor\n(14)"]
    next["StringSwitchRewriterTransform\n(15)"]

    prev --> CLT --> BTR --> LCT --> TWRT --> NTWRT --> DVT --> MRTS --> next
```

The loop transforms must run before the resource transforms because `TryWithResourcesTransform` needs to recognize the iterator patterns that `ConvertLoopsTransform` may have altered. `DeclareVariablesTransform` runs after `TryWithResourcesTransform` so that resource variables are already in their final `try` resource list when declaration points are computed.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java:31-81]()

---

## ConvertLoopsTransform

**File:** `Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/ConvertLoopsTransform.java`

`ConvertLoopsTransform` extends `ContextTrackingVisitor<Void>` and visits every `WhileStatement` in the Java AST. It uses the Java-level `ControlFlowGraphBuilder` (from `com.strobel.decompiler.languages.java.analysis`) to analyze control flow within the loop body, then attempts to match four patterns.

**Recognized patterns and outputs:**

```mermaid
flowchart TD
    subgraph input["Input WhileStatement forms"]
        W1["WhileStatement\nwith preceding assignment\nand trailing increment"]
        W2["WhileStatement\ncondition: it.hasNext()\nbody: it.next()"]
        W3["WhileStatement\ncondition: i < arr.length\nbody: arr[i]"]
        W4["WhileStatement\ncondition at bottom\n(jump structure)"]
    end

    subgraph output["Output Java AST node"]
        F1["ForStatement"]
        F2["ForeachStatement\n(Iterable)"]
        F3["ForeachStatement\n(array)"]
        F4["DoWhileStatement"]
    end

    W1 --> F1
    W2 --> F2
    W3 --> F3
    W4 --> F4
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/ConvertLoopsTransform.java:1-64](), [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/LoopTests.java:25-75]()

### while-to-for Conversion

When a `WhileStatement` is preceded by a compatible assignment (the initializer) and ends with an increment expression as the last statement in the body, `ConvertLoopsTransform` rewrites it into a `ForStatement`. The initializer is moved into the `ForStatement.initializers` slot, and the trailing increment is moved into the `ForStatement.iterators` slot.

This covers tests like class `E` in `LoopTests.java`, which produces a `for (int n = items.size(), i = 0; i < n; i++)` form.

### for-each over Arrays

When the while loop iterates over an integer index from `0` to `arr.length`, and the body accesses `arr[i]`, the transform replaces the loop with a `ForeachStatement`. The loop variable (`i`) and the array access expression (`arr[i]`) are used to synthesize the element variable declaration. This is the pattern produced by `javac` for source-level `for (T x : arr)` when `arr` is an array type.

Class `D` in `LoopTests.java` exercises this path:
```java
public void test(final String[] items) {
    for (final String item : items) { ... }
}
```

### for-each over Iterables

When the while loop condition is a call to `Iterator.hasNext()` and the body calls `Iterator.next()`, the transform recognizes this as a for-each over an `Iterable`. It produces a `ForeachStatement` whose iterable expression is the collection on which `.iterator()` was called. The element variable is typed from the return type of `next()`.

The transform handles not just `Iterable<T>` directly but also subtypes such as `List<T>` (class `B`) and user-defined subtypes (class `C`) as shown in `LoopTests.java`.

### do-while Detection

If the while loop's body always executes its condition test at the bottom (via a conditional jump back to the top), the loop is recognizable as a `do { ... } while (condition)` structure. The transform rewrites the `WhileStatement` into a `DoWhileStatement`.

---

## BreakTargetRelocation

**File:** `Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/BreakTargetRelocation.java`

After `ConvertLoopsTransform`, the AST may still contain `GotoStatement` nodes whose targets are labels at the end of loops or switch sections. `BreakTargetRelocation` converts those gotos into proper Java `break`/`continue` statements, optionally with labels.

The transform extends `ContextTrackingVisitor<Void>` and processes each method or constructor body independently.

**Algorithm:**

```mermaid
flowchart TD
    A["visitMethodDeclarationOverride\nor visitConstructorDeclaration"]
    B["runForMethod: collect all\nLabelStatement + GotoStatement nodes\ninto Map of LabelInfo"]
    C["For each LabelInfo:\nrun(LabelInfo)"]
    D["buildPath for each GotoStatement:\nwalk parent chain to method root"]
    E["rebuildPaths: build path stacks\nfor all gotos referencing this label"]
    F["findLowestCommonAncestor\nof all goto paths (gotoCommonAncestor)"]
    G["add label path; findLowestCommonAncestor\nof all paths including label (commonAncestor)"]
    H{{"commonAncestor is\nloop or switch?"}}
    I["Wrap loop/switch with LabeledStatement;\nreplace GotoStatement with\nBreakStatement or ContinueStatement"]
    J["leave as GotoStatement\n(no rewrite possible)"]

    A --> B --> C --> D --> E --> F --> G --> H
    H -- yes --> I
    H -- no --> J
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/BreakTargetRelocation.java:29-196]()

The internal `LabelInfo` class [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/BreakTargetRelocation.java:34-52]() tracks the `LabelStatement`, all `GotoStatement` nodes targeting it, and whether the label comes last in its block. Only labels that have associated goto statements are processed.

A label that is the target of gotos from within a single enclosing loop body will be converted to a loop label and the gotos become `break labelName` or `continue labelName`. When the label is at the end of a `SwitchSection`, the goto becomes a `break`. If the common ancestor is a plain `BlockStatement` with no loop/switch, no rewrite is possible.

---

## TryWithResourcesTransform

**File:** `Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TryWithResourcesTransform.java`

The Java 7 compiler desugars `try (Resource r = init) { body }` into a try-catch-finally block. `TryWithResourcesTransform` detects this compiled form and reconstructs the source-level `try`-with-resources statement.

The transform extends `ContextTrackingVisitor<Void>` and checks `LanguageFeature` to skip processing when the decompiler is targeting a language version that does not support try-with-resources.

**Compiled Java 7 pattern matched:**

```mermaid
flowchart TD
    subgraph before["Before: Compiled TryCatchStatement structure"]
        RS["resource = init\n(J7_RESOURCE_INIT_PATTERN)"]
        SE["savedException = null\n(J7_CLEAR_SAVED_EXCEPTION_PATTERN)"]
        TRY["try { ... body ... }"]
        CATCH["catch (Throwable t) {\n  savedException = t;\n  throw t;\n}"]
        FIN["finally {\n  if (r != null) {\n    if (savedException != null) {\n      try { r.close(); } catch (...) { ... }\n    } else { r.close(); }\n  }\n}"]
        RS --> SE --> TRY --> CATCH
        TRY --> FIN
    end

    subgraph after["After: TryCatchStatement with resources"]
        TWR["try (Resource r = init) {\n  ... body ...\n}"]
    end

    before --> after
```

The static fields `J7_RESOURCE_INIT_PATTERN` and `J7_CLEAR_SAVED_EXCEPTION_PATTERN` [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TryWithResourcesTransform.java:36-64]() define the pattern nodes. The `_tryPattern` field [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TryWithResourcesTransform.java:84-103]() holds the full `TryCatchStatement` pattern that must match the generated handler structure.

When the match succeeds, the resource variable declaration and the `savedException` variable are removed from the surrounding block, and the `TryCatchStatement.getResources()` collection is populated with the resource initializer.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TryWithResourcesTransform.java:34-196]()

---

## NewTryWithResourcesTransform

**File:** `Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/NewTryWithResourcesTransform.java`

Starting with Java 9, `javac` changed how try-with-resources is compiled. The new pattern does not emit the saved-exception / null-check structure. `NewTryWithResourcesTransform` handles this newer form.

This transform also extends `ContextTrackingVisitor<Void>` and guards itself with `LanguageFeature`. It uses a different set of patterns from `TryWithResourcesTransform` — notably importing `ParameterDefinition` [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/NewTryWithResourcesTransform.java:20-22]() to handle cases where the resource-close call is made via a synthetic parameter or local.

The two transforms are separate rather than combined because the bytecode structures they recognize have no overlap, and the newer form is simpler to match but distinct in shape.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/NewTryWithResourcesTransform.java:35-100]()

---

## MergeResourceTryStatementsVisitor

**File:** `Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/MergeResourceTryStatementsVisitor.java`

When a method declares two or more resources in a single try-with-resources, the compiler may emit them as nested try statements:

```java
// Compiled form after TryWithResources transforms:
try (A a = ...) {
    try (B b = ...) {
        body
    }
}

// Target form:
try (A a = ...; B b = ...) {
    body
}
```

`MergeResourceTryStatementsVisitor` extends `ContextTrackingVisitor<Void>` and visits each `TryCatchStatement`. If the try block contains exactly one statement that is itself a `TryCatchStatement` with resources, and the outer block also has resources, the inner resources are merged into the outer resource list and the inner try is inlined.

The pattern `_emptyResource` [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/MergeResourceTryStatementsVisitor.java:22-33]() uses `DeclaredVariableBackReference` to ensure the inner try's resource variable is the same one referenced in the outer block.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/MergeResourceTryStatementsVisitor.java:1-90]()

---

## DeclareVariablesTransform

**File:** `Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java`

The IR-to-Java-AST bridge initially emits all variable declarations as uninitialized statements at the top of each method body. `DeclareVariablesTransform` relocates each declaration to the tightest enclosing scope where the variable is actually used, optionally converting assignment expressions into declaration-with-initializer, and marks variables as `final` when appropriate.

The class uses an internal `VariableToDeclare` record to collect placement decisions before applying mutations, so that removals do not interfere with insertions.

**Main execution flow:**

```mermaid
flowchart TD
    run["run(AstNode node)"]
    collect["Collect existing VariableDeclarationStatements\nfrom each BlockStatement\nRemove them from the block"]
    DAA["new DefiniteAssignmentAnalysis(context, block)"]
    dvib["declareVariableInBlock(analysis, block,\ntype, name, variable, allowPassIntoLoops)"]
    fdp["findDeclarationPoint(analysis, name,\nallowPassIntoLoops, block, declarationPoint, ...)"]
    recurse["canMoveIntoSubBlocks?\nRecurse into child BlockStatements"]
    vtd["Add VariableToDeclare entry\n(insertionPoint, replacedAssignment)"]
    analyze["analyze(VariableToDeclare v):\nnew DefiniteAssignmentAnalysis\n→ needsInitializer, isSingleAssignment"]
    insert["Insert VariableDeclarationStatement\nor replace AssignmentExpression"]
    final_["Add final modifier\nif isSingleAssignment"]
    init["Add default initializer\nif needsInitializer"]

    run --> collect --> DAA --> dvib
    dvib --> fdp --> recurse --> vtd
    vtd --> analyze
    analyze --> insert
    insert --> final_
    insert --> init
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java:42-380]()

### Placement Logic

`findDeclarationPoint` inspects the `DefiniteAssignmentAnalysis` results to find the statement where the variable is first used. If the variable is used only within a sub-block (e.g., inside a `for` body or one branch of an `if`), `canMoveVariableIntoSubBlocks` returns `true` and `declareVariableInBlock` recurses into that sub-block.

If the variable appears in a `ForStatement` initializer, `DeclareVariablesTransform` attempts to inline the declaration into the initializer directly via `tryConvertAssignmentExpressionIntoVariableDeclaration`.

The `allowPassIntoLoops` flag controls whether a variable can be pushed inside a loop body. Passing a variable into a loop that executes many times is valid Java, but only when the variable is not needed outside the loop.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java:286-379]()

### DefiniteAssignmentAnalysis

**File:** `Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java`

`DefiniteAssignmentAnalysis` builds a control flow graph of a Java AST `BlockStatement` and tracks the assignment state of a named variable at every CFG node. It is not the IR-level analysis; it operates on the Java AST using the `com.strobel.decompiler.languages.java.analysis.ControlFlowGraphBuilder`.

| State | Meaning |
|---|---|
| `DEFINITELY_ASSIGNED` | Variable is assigned on all paths reaching this point |
| `POTENTIALLY_ASSIGNED` | Variable is assigned on at least one, but not all, paths |
| `CODE_UNREACHABLE` | This node is not reachable in the CFG |

**Usage pattern from `DeclareVariablesTransform.analyze()`:**

```java
// DeclareVariablesTransform.java:149-170 (simplified)
DefiniteAssignmentAnalysis analysis = new DefiniteAssignmentAnalysis(context, block);
analysis.setAnalyzedRange(insertionPoint, block);
analysis.analyze(variableName);

boolean needsInitializer = !analysis.getUnassignedVariableUses().isEmpty();
// IsSingleAssignmentVisitor runs separately to count write sites
```

The `getUnassignedVariableUses()` method [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java:151-153]() returns any `IdentifierExpression` nodes that read the variable while it is in `POTENTIALLY_ASSIGNED` state. If this list is non-empty, a default-value initializer must be emitted to avoid a compile error in the output source.

The `analyze()` method [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java:176-211]() iterates over all CFG nodes using a worklist algorithm, propagating state along edges and recording any uses found in `POTENTIALLY_ASSIGNED` state.

The constructor [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java:59-113]() also inserts CFG nodes for lambda body statements via `insertAnonymousMethods`, ensuring that variable assignment tracking works correctly in the presence of lambda expressions.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java:40-211](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java:147-171]()

---

## Summary Table

| Transform | Extends | Key Output |
|---|---|---|
| `ConvertLoopsTransform` | `ContextTrackingVisitor<Void>` | `ForStatement`, `ForeachStatement`, `DoWhileStatement` |
| `BreakTargetRelocation` | `ContextTrackingVisitor<Void>` | `BreakStatement`, `ContinueStatement`, `LabeledStatement` |
| `TryWithResourcesTransform` | `ContextTrackingVisitor<Void>` | `TryCatchStatement` with resources (Java 7 pattern) |
| `NewTryWithResourcesTransform` | `ContextTrackingVisitor<Void>` | `TryCatchStatement` with resources (Java 9+ pattern) |
| `MergeResourceTryStatementsVisitor` | `ContextTrackingVisitor<Void>` | Merged `TryCatchStatement` resource list |
| `DeclareVariablesTransform` | `IAstTransform` (direct) | Scoped `VariableDeclarationStatement`, `final` modifiers |

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java:31-81]()

---

# Page: Cast, Boxing, and Expression Simplification Transforms

# Cast, Boxing, and Expression Simplification Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CompilerTarget.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CompilerTarget.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ConstantPoolPrinter.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ConstantPoolPrinter.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ConversionType.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ConversionType.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/GenericMethodInstance.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/GenericMethodInstance.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/GenericParameter.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/GenericParameter.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/JvmType.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/JvmType.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataResolver.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataResolver.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/AnsiTextOutput.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/AnsiTextOutput.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerHelpers.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerHelpers.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstKeys.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstKeys.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Lambda.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Lambda.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Variable.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Variable.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/BinaryOperatorType.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/BinaryOperatorType.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/JavaResolver.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/JavaResolver.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/InsertNecessaryConversionsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/InsertNecessaryConversionsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveImplicitBoxingTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveImplicitBoxingTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveRedundantCastsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveRedundantCastsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/SimplifyArithmeticExpressionsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/SimplifyArithmeticExpressionsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/SimplifyAssignmentsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/SimplifyAssignmentsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/VarArgsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/VarArgsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/RedundantCastUtility.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/RedundantCastUtility.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/TypeUtilities.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/TypeUtilities.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/assembler/metadata/MetadataHelperTests.java](Procyon.CompilerTools/src/test/java/com/strobel/assembler/metadata/MetadataHelperTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/assembler/metadata/MetadataResolverTests.java](Procyon.CompilerTools/src/test/java/com/strobel/assembler/metadata/MetadataResolverTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ArrayCreationTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ArrayCreationTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/BoxingTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/BoxingTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/CastTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/CastTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/EncodingTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/EncodingTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/OperatorTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/OperatorTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/StringTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/StringTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/TypeInferenceTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/TypeInferenceTests.java)
- [Procyon.Core/src/main/java/com/strobel/core/CollectionUtilities.java](Procyon.Core/src/main/java/com/strobel/core/CollectionUtilities.java)
- [Procyon.Core/src/main/java/com/strobel/core/StringUtilities.java](Procyon.Core/src/main/java/com/strobel/core/StringUtilities.java)

</details>



## Purpose and Scope

This page documents the Java AST transforms that clean up type coercions, remove or insert explicit casts, eliminate unnecessary boxing/unboxing method calls, and simplify arithmetic and assignment expressions. These transforms run on the Java AST (Layer 2) as part of `TransformationPipeline`, after control flow has been reconstructed.

For the overall pipeline ordering, see [3.6](#3.6). For control-flow and loop transforms that run before these, see [3.6.1](#3.6.1). For class-structure reconstruction transforms (synthetic accessors, field initializers, enum rewriting) that follow these, see [3.6.3](#3.6.3).

---

## Transforms at a Glance

All classes in this group reside under:
`Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/`

| Class | Role |
|---|---|
| `RemoveRedundantCastsTransform` | Removes provably redundant `CastExpression` nodes |
| `InsertNecessaryConversionsTransform` | Inserts explicit casts mandated by the Java type system |
| `RemoveImplicitBoxingTransform` | Eliminates explicit `valueOf()`/`xValue()` autoboxing calls |
| `SimplifyArithmeticExpressionsTransform` | Rewrites `x + (-y)` → `x - y`, `x ^ -1` → `~x` |
| `SimplifyAssignmentsTransform` | Introduces `+=`, `++`, `--` compound forms |
| `VarArgsTransform` | Collapses `new T[]{ a, b }` at varargs call sites into inline args |

Each class extends `ContextTrackingVisitor<Void>` and implements `IAstTransform`, traversing and mutating the Java AST in place.

---

## Cast Analysis Infrastructure

The cast-related transforms share a common analysis utility rather than re-implementing type compatibility checks independently.

**Diagram: Cast analysis class structure**

```mermaid
classDiagram
    class RemoveRedundantCastsTransform {
        -JavaResolver _resolver
        +run(compilationUnit)
        +visitCastExpression(node, data)
    }
    class InsertNecessaryConversionsTransform {
        -JavaResolver _resolver
        +visitCastExpression(node, data)
        +visitAssignmentExpression(node, data)
        +visitVariableDeclaration(node, data)
        +visitReturnStatement(node, data)
        -addCastForAssignment(left, right)
    }
    class RedundantCastUtility {
        +getRedundantCastsInside(resolver, site)
        +isCastRedundant(resolver, cast)
        +removeCast(castExpression)
    }
    class IsRedundantVisitor {
        -Function~AstNode_ResolveResult~ _resolver
        +visitAssignmentExpression()
        +visitBinaryOperatorExpression()
        +visitInvocationExpression()
        +visitCastExpression()
        +processPossibleTypeCast()
        +processBinaryExpressionOperand()
        +processCall()
        +processAlreadyHasTypeCast()
    }
    class CastCollector {
        -Set~CastExpression~ _foundCasts
        +addToResults(cast, force)
    }
    class JavaResolver {
        +apply(AstNode) ResolveResult
    }
    class TypeUtilities {
        +isBinaryOperatorApplicable()
        +getExpectedTypeByParent()
        +isBoolean()
        +isArithmetic()
    }

    RemoveRedundantCastsTransform --> RedundantCastUtility
    InsertNecessaryConversionsTransform --> RedundantCastUtility
    RedundantCastUtility --> IsRedundantVisitor
    CastCollector --|> IsRedundantVisitor
    RemoveRedundantCastsTransform --> JavaResolver
    InsertNecessaryConversionsTransform --> JavaResolver
    IsRedundantVisitor --> TypeUtilities
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/RedundantCastUtility.java:39-165](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveRedundantCastsTransform.java:30-72](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/InsertNecessaryConversionsTransform.java:39-593]()

---

## `RemoveRedundantCastsTransform` and `RedundantCastUtility`

`RemoveRedundantCastsTransform` is the pipeline entry point for cast removal. Its `visitCastExpression` delegates all real analysis to `RedundantCastUtility`. The transform is gated by `DecompilerSettings.getRetainRedundantCasts()`: if that flag is set, the whole transform is skipped.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveRedundantCastsTransform.java:39-44]()

### `RedundantCastUtility` Analysis Logic

`RedundantCastUtility` contains an `IsRedundantVisitor` that walks the parent AST node of a cast and tests whether the cast can be removed. Key decision points:

| Context | Redundancy Criterion |
|---|---|
| Assignment (`x = (T) y`) | Cast is redundant if `y`'s type is assignable to `x`'s declared type without the cast |
| Return statement | Cast is redundant if `y` is assignable to the method's return type |
| Binary operator operand | Cast is redundant if the operator still resolves to the same result type without the cast |
| Method/constructor argument | Cast is redundant if removing it still selects the same overload with the same parameter types |
| Nested cast `(T)(U)x` | Inner cast may be redundant if `x → T` is a direct conversion |
| Array initializer element | Cast is redundant if the element type is implicitly assignable to the array element type |

The `processCall` method in `IsRedundantVisitor` performs overload re-resolution using `MethodBinder.selectMethod` after hypothetically dropping the cast, verifying that the same method would still be selected.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/RedundantCastUtility.java:557-784]()

The companion `CastCollector` subclass collects all redundant casts within an AST subtree at once via `getRedundantCastsInside()`. It bypasses nested type declarations so inner class bodies are not scanned during outer class analysis.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/RedundantCastUtility.java:121-166]()

`removeCast` performs the actual AST surgery: it unwraps any enclosing `ParenthesizedExpression` nodes and replaces the cast node with its inner operand.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/RedundantCastUtility.java:73-97]()

---

## `InsertNecessaryConversionsTransform`

This transform is the inverse of `RemoveRedundantCastsTransform`: it identifies places where a cast is *required* by the Java type system but absent, and inserts one. It also incidentally calls `RedundantCastUtility.isCastRedundant`/`removeCast` when it visits an existing `CastExpression` that turns out to be unnecessary.

**Diagram: InsertNecessaryConversionsTransform dispatch**

```mermaid
flowchart TD
    A["visitCastExpression(node)"]
    B["ConversionType == NONE?"]
    C["addCastForAssignment(type, operand)"]
    D["isCastRedundant(resolver, node)?"]
    E["removeCast(node)"]
    F["visitAssignmentExpression(node)"]
    G["visitVariableDeclaration(node)"]
    H["visitReturnStatement(node)"]
    I["visitArrayInitializerExpression(node)"]
    J["addCastForAssignment(left, right)"]
    K["getConversionType(target, value)"]
    L["EXPLICIT or EXPLICIT_TO_UNBOXED"]
    M["Insert CastExpression wrapping right"]
    N["NONE (boolean/numeric mismatch)"]
    O["convertBooleanToNumeric or convertNumericToBoolean"]

    A --> B
    B -- yes --> C
    A --> D
    D -- yes --> E
    F --> J
    G --> J
    H --> J
    I --> J
    J --> K
    K --> L --> M
    K --> N --> O
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/InsertNecessaryConversionsTransform.java:62-345]()

The `addCastForAssignment` helper resolves both sides via `JavaResolver`, then consults `MetadataHelper.getConversionType()` to determine what action to take:

- `EXPLICIT` or `EXPLICIT_TO_UNBOXED` → wraps `right` in a `CastExpression` to the target type.
- `NONE` with boolean/numeric mismatch → calls `convertBooleanToNumeric` (produces a ternary `e ? 1 : 0`) or `convertNumericToBoolean` (produces `e != 0`).
- `IMPLICIT` / `IDENTITY` → no action needed.

The boolean/numeric conversion handles cases where the bytecode used an `int` where a `boolean` was expected (or vice versa), which can happen with bitwise operators operating on boolean results.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/InsertNecessaryConversionsTransform.java:248-344]()

### `ConversionType` Enum

Type compatibility decisions throughout the cast transforms use `ConversionType`:

| Value | Meaning |
|---|---|
| `IDENTITY` | Types are the same; no conversion |
| `IMPLICIT` | Widening primitive/reference conversion; no cast needed |
| `IMPLICIT_LOSSY` | Widening but potentially lossy (e.g., `int → float`) |
| `EXPLICIT` | Narrowing; explicit cast required |
| `EXPLICIT_TO_UNBOXED` | Narrowing via unboxing then narrowing primitive |
| `NONE` | Incompatible types; no valid conversion exists |

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ConversionType.java:1-50]()

---

## `RemoveImplicitBoxingTransform`

The Java compiler emits explicit `Integer.valueOf(x)` (boxing) and `x.intValue()` (unboxing) calls in bytecode wherever autoboxing occurs. This transform detects those explicit calls and removes them when they are implicit in the Java source.

**Diagram: RemoveImplicitBoxingTransform patterns**

```mermaid
flowchart LR
    subgraph "Boxing removal (removeBoxing)"
        B1["InvocationExpression\n1 arg, MemberRef target"]
        B2["key in BOX_METHODS?\ne.g. Integer.valueOf:(I)Ljava/lang/Integer;"]
        B3["isValidPrimitiveParent?"]
        B4["getNumericConversionType(target, source)"]
        B5["IMPLICIT/IMPLICIT_LOSSY/EXPLICIT:\nReplace with CastExpression or remove"]
        B1 --> B2 --> B3 --> B4 --> B5
    end
    subgraph "Unboxing removal (removeUnboxing)"
        U1["InvocationExpression\nno args, target is MemberRef"]
        U2["key in UNBOX_METHODS?\ne.g. java/lang/Integer.intValue:()I"]
        U3["performUnboxingRemoval"]
        U4["getNumericConversionType(returnType, declaringType)"]
        U5["IDENTITY/IMPLICIT/IMPLICIT_LOSSY:\nReplace with CastExpression on boxedValue"]
        U1 --> U2 --> U3 --> U4 --> U5
    end
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveImplicitBoxingTransform.java:32-481]()

`BOX_METHODS` contains the eight `valueOf` signatures (one per primitive type). `UNBOX_METHODS` contains `byteValue`, `shortValue`, `intValue`, `longValue`, `floatValue`, `doubleValue`, `charValue`, and `booleanValue` across the wrapper types.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveImplicitBoxingTransform.java:33-85]()

### Safety Constraints

The transform does **not** remove boxing in these cases:
- The expression is used directly in `ExpressionStatement` context (standalone call with no result).
- The parent is a `SynchronizedStatement`, `ThrowStatement`, or `ClassOfExpression`.
- For unboxing: a `ExpressionStatement` parent prevents removal.
- For `Double → int` (narrowing through a boxed type), `performUnboxingRemoval` only proceeds when `getNumericConversionType` returns `IDENTITY`, `IMPLICIT`, or `IMPLICIT_LOSSY`, not `EXPLICIT` — this preserves the semantic that boxed types cannot be directly cast to non-widening primitive types.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveImplicitBoxingTransform.java:110-163](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveImplicitBoxingTransform.java:247-287]()

The `BoxingTests` test class documents the expected behavior across combinations of boxed and primitive types.

[Procyon.CompilerTools/src/test/java/com/strobel/decompiler/BoxingTests.java:1-332]()

---

## `SimplifyArithmeticExpressionsTransform`

This transform folds sign operators into numeric literals and rewrites expressions that are semantically equivalent to simpler forms.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/SimplifyArithmeticExpressionsTransform.java:26-200]()

### Unary Sign Folding

`visitUnaryOperatorExpression` handles `PLUS` and `MINUS` applied directly to `PrimitiveExpression` literals:

- `-(5)` → the unary node is replaced by the literal `-5`.
- `-(-5)` → the double negation cancels and leaves `5`.
- Floating-point sign is handled by checking the raw IEEE 754 sign bit to correctly handle `-0.0`.

### Binary Literal Simplification

`visitBinaryOperatorExpression` handles ADD and SUBTRACT with a negative literal on the right:

- `x + (-5)` → `x - 5`
- `x - (-5)` → `x + 5`

The operator is flipped and the literal's stored value is negated. The string type is excluded: if the left operand resolves to `String`, the transform is skipped.

### XOR-to-Complement Rewrite

`x ^ -1` is a common compiler pattern for bitwise NOT. The transform rewrites it to `~x`. This is tested in `OperatorTests`:

[Procyon.CompilerTools/src/test/java/com/strobel/decompiler/OperatorTests.java:306-343]()

---

## `SimplifyAssignmentsTransform`

This transform introduces compound assignment operators and pre/post-increment/decrement forms from explicit read-modify-write sequences.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/SimplifyAssignmentsTransform.java:28-200]()

### Compound Assignment Introduction

An assignment `x = x OP y` (where `x` appears identically on both sides, and `OP` is one of `+`, `-`, `*`, `/`, `%`, `&`, `|`, `^`, `<<`, `>>`, `>>>`) is rewritten to `x OP= y`, provided:

- The left-hand side and the inner left operand of the binary expression are structurally identical.
- For string concatenation (`+`), compound form is only allowed when the variable is on the *left* side of the concatenation (`s = s + "x"` → `s += "x"`, but `s = "x" + s` stays as-is).

From `OperatorTests`:

```
s += "allow compound assignment";   // allowed: s is left operand
s = "forbid compound assignment" + s;  // forbidden: s is right operand
```

[Procyon.CompilerTools/src/test/java/com/strobel/decompiler/OperatorTests.java:279-303]()

### Increment and Decrement Promotion

Assignments of the form `x = x + 1` or `x = x - 1` are promoted to `++x` / `--x` (pre) or `x++` / `x--` (post), depending on whether the original value is used before or after the store. This applies to local variables, fields, array elements, and static fields. The transform handles complex cases like `this.a[n++]` and `++G.b[++G.y]`.

[Procyon.CompilerTools/src/test/java/com/strobel/decompiler/OperatorTests.java:250-277]()

---

## `VarArgsTransform`

When a varargs method such as `void f(String... args)` is called, the compiler emits an explicit array creation: `f(new String[] { "a", "b" })`. `VarArgsTransform` detects this pattern and collapses it back to `f("a", "b")`.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/VarArgsTransform.java:1-100]()

The transform visits `InvocationExpression` nodes, retrieves the `MEMBER_REFERENCE` key on the node to get the target `MethodReference`, checks whether the method is varargs (`isVarArgs()`), and tests whether the last argument is a `NewArrayExpression` or `ArrayInitializerExpression` whose element type matches the varargs parameter type. If so, the array creation is replaced by its elements as individual arguments.

Note that `RedundantCastUtility.processCall` deliberately skips marking a cast as redundant when it is the last argument of a varargs method call, preserving necessary disambiguation.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/RedundantCastUtility.java:698-710]()

---

## Supporting Utilities

### `JavaResolver`

`JavaResolver` implements `Function<AstNode, ResolveResult>` and is instantiated by each transform that needs type information. It dispatches to an inner `ResolveVisitor` that walks an AST node and returns a `ResolveResult` containing the resolved `TypeReference`. All cast analysis depends on this for computing operand types.

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/JavaResolver.java:29-600]()

### `TypeUtilities`

`TypeUtilities` provides static helpers consumed by `RedundantCastUtility` and `InsertNecessaryConversionsTransform`:

| Method | Purpose |
|---|---|
| `isBinaryOperatorApplicable()` | Checks if a given operator is valid given operand types and expected result type |
| `getExpectedTypeByParent()` | Infers the required type of an expression from its parent context |
| `isBoolean()` | Checks whether a type (including wrapper) is boolean |
| `isArithmetic()` | Checks whether a type is numeric and non-boolean |
| `isValidPrimitiveLiteralAssignment()` | Checks whether a compile-time constant value fits a target primitive type |

[Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/utilities/TypeUtilities.java:39-539]()

---

## Interaction Between Transforms

**Diagram: Data flow between cast/boxing transforms**

```mermaid
flowchart TD
    IR["IR Block\n(from AstOptimizer)"]
    Build["AstMethodBodyBuilder\n.createMethodBody()"]
    BoxRemove["RemoveImplicitBoxingTransform\nEliminates valueOf/xValue calls"]
    InsertConv["InsertNecessaryConversionsTransform\nAdds missing casts; removes some redundant casts\nvia RedundantCastUtility"]
    RemoveRedund["RemoveRedundantCastsTransform\nScans CastExpression nodes\nvia RedundantCastUtility"]
    SimplifyArith["SimplifyArithmeticExpressionsTransform\nFolds signs, x+(-y), x^-1"]
    SimplifyAssign["SimplifyAssignmentsTransform\nCompound assignments, ++/--"]
    VarArgs["VarArgsTransform\nCollapses varargs array args"]
    Output["JavaOutputVisitor"]

    IR --> Build
    Build --> BoxRemove
    BoxRemove --> InsertConv
    InsertConv --> RemoveRedund
    RemoveRedund --> SimplifyArith
    SimplifyArith --> SimplifyAssign
    SimplifyAssign --> VarArgs
    VarArgs --> Output
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveImplicitBoxingTransform.java:1-30](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/InsertNecessaryConversionsTransform.java:1-60](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveRedundantCastsTransform.java:1-40](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/SimplifyArithmeticExpressionsTransform.java:1-30](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/SimplifyAssignmentsTransform.java:1-30](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/VarArgsTransform.java:1-30]()

The ordering matters: `RemoveImplicitBoxingTransform` runs first so that the remaining cast transforms see fewer explicit boxing calls to reason about. `InsertNecessaryConversionsTransform` runs before `RemoveRedundantCastsTransform` so that required casts are in place before the redundancy analysis examines them. `SimplifyAssignmentsTransform` runs after arithmetic simplification so that `x = x + (-1)` is first normalized to `x = x - 1` before increment detection.

---

## Test Coverage

Key test classes that verify this group of transforms:

| Test Class | Covers |
|---|---|
| `CastTests` | Redundant cast removal, numeric precision casts, cast retention in binary ops |
| `BoxingTests` | Boxing/unboxing removal, exceptional unboxing preservation, overload disambiguation |
| `OperatorTests` | Compound assignments, increment/decrement, XOR-to-complement, string concat forms |
| `ArrayCreationTests` | Varargs collapse, array init casts |
| `TypeInferenceTests` | Boolean/integer inference, compound binary expressions |

[Procyon.CompilerTools/src/test/java/com/strobel/decompiler/CastTests.java:1-212](), [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/BoxingTests.java:1-332](), [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/OperatorTests.java:1-344]()

---

# Page: Class Structure Transforms

# Class Structure Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/flowanalysis/ControlFlowGraph.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/flowanalysis/ControlFlowGraph.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/attributes/InnerClassEntry.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/attributes/InnerClassEntry.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/attributes/RecordAttribute.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/attributes/RecordAttribute.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/attributes/RecordComponentInfo.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/attributes/RecordComponentInfo.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/FieldDefinition.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/FieldDefinition.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/FieldReference.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/FieldReference.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataFilters.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataFilters.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataHelper.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataHelper.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataParser.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataParser.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodDefinition.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodDefinition.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodReference.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MethodReference.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/RecordTypeDefinition.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/RecordTypeDefinition.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/LoopsAndConditions.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/LoopsAndConditions.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/ContextTrackingVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/ContextTrackingVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/LocalClassHelper.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/LocalClassHelper.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/NameResolveResult.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/NameResolveResult.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/AddStandardAnnotationsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/AddStandardAnnotationsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/BreakTargetRelocation.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/BreakTargetRelocation.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EliminateSyntheticAccessorsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EliminateSyntheticAccessorsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EnumRewriterTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EnumRewriterTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EnumSwitchRewriterTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EnumSwitchRewriterTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/IntroduceInitializersTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/IntroduceInitializersTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/IntroduceOuterClassReferencesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/IntroduceOuterClassReferencesTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/MarkReferencedSyntheticsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/MarkReferencedSyntheticsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveHiddenMembersTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveHiddenMembersTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteLocalClassesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteLocalClassesTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteRecordClassesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteRecordClassesTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/CallTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/CallTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ConstructorTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ConstructorTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/EnumTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/EnumTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ImportTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ImportTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/InnerClassTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/InnerClassTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/LoopTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/LoopTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SwitchTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SwitchTests.java)

</details>



This page documents the transforms in the Java AST transformation pipeline that reconstruct high-level class and member structure from compiled bytecode. These transforms address artifacts introduced by the Java compiler for inner classes, enums, records, synthetic accessors, and outer-class reference encoding.

For context on where these transforms fit in the pipeline as a whole, see page [3.6](). For the control-flow and loop transforms that run earlier, see page [3.6.1](). For expression-level simplification transforms, see page [3.6.2]().

---

## Overview

The Java compiler introduces a number of structural artifacts into `.class` files that have no direct source equivalent:

- `access$NNN` bridge methods enabling inner-class cross-access to private members
- Synthetic `this$0` / `this$N` fields holding outer-class instance references
- Synthetic constructor parameters on anonymous and local classes that capture enclosing variables
- Flattened field initializers moved into `<init>` or `<clinit>`
- Enum constants rewritten as static field assignments in `<clinit>`
- Record component accessors and compiler-generated method bodies

The transforms described here systematically undo these transformations to recover readable Java source. All transforms implement `IAstTransform` and operate on the `TypeDeclaration`-rooted Java AST (Layer 2), not the IR AST.

---

## Position in the Pipeline

**Transform pipeline positions for class-structure transforms (selected)**

```mermaid
flowchart TD
    A["EnumRewriterTransform\n(pos 2)"]
    B["EliminateSyntheticAccessorsTransform\n(pos 18)"]
    C["RewriteRecordClassesTransform\n(pos 21)"]
    D["RewriteLocalClassesTransform\n(pos 22)"]
    E["IntroduceOuterClassReferencesTransform\n(pos 23)"]
    F["RewriteInnerClassConstructorCalls\n(pos 24)"]
    G["IntroduceInitializersTransform\n(pos 31)"]
    H["MarkReferencedSyntheticsTransform\n(pos 32)"]
    I["DeclareLocalClassesTransform\n(pos 40)"]
    J["AddStandardAnnotationsTransform\n(pos 41)"]
    K["RemoveHiddenMembersTransform\n(pos 43)"]

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java:31-80]()

---

## `EliminateSyntheticAccessorsTransform`

**File:** [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EliminateSyntheticAccessorsTransform.java]()

When an inner class accesses a `private` member of its enclosing class (or vice versa), the Java compiler emits a package-private synthetic bridge method named `access$NNN`. For example:

```
static int access$000(Outer x) { return x.privateField; }
```

This transform inlines these method bodies at their call sites and removes the method declarations.

### Operation: Two-Phase Approach

```mermaid
flowchart LR
    subgraph "Phase 1: PhaseOneVisitor"
        P1["scan TypeDeclarations"]
        P2["match MethodDeclaration\nagainst SYNTHETIC_GET_ACCESSOR\nSYNTHETIC_SET_ACCESSOR patterns"]
        P3["register in _accessMethodDeclarations\nkeyed by makeMethodKey()"]
        P1 --> P2 --> P3
    end

    subgraph "Phase 2: visitInvocationExpression"
        P4["look up callee key\nin _accessMethodDeclarations"]
        P5["clone MethodDeclaration"]
        P6["ReplaceSuperReferencesVisitor\nrewrites first arg as Outer.this"]
        P7["InliningHelper.inlineMethod()\nsubstitutes arguments into body"]
        P8["replace InvocationExpression\nwith inlined expression or assignment"]
        P4 --> P5 --> P6 --> P7 --> P8
    end

    P3 --> P4
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EliminateSyntheticAccessorsTransform.java:50-185]()

### Pattern Matching

Static `MethodDeclaration` pattern objects are defined at class-load time for each shape of accessor that the Java compiler can emit:

| Pattern constant | Description |
|---|---|
| `SYNTHETIC_GET_ACCESSOR` | `static T access$NNN(Owner x) { return x.field; }` |
| `SYNTHETIC_SET_ACCESSOR` | `static void access$NNN(Owner x, T v) { x.field = v; }` |
| `SYNTHETIC_SET_ACCESSOR_ALT` | variant with pre-read of old value |
| `SYNTHETIC_STATIC_GET_ACCESSOR` | variant for static field reads |
| `SYNTHETIC_STATIC_SET_ACCESSOR` | variant for static field writes |

If the first argument to the accessor is a `this` or `OuterType.this` reference, `ReplaceSuperReferencesVisitor` rewrites the parameter references inside the cloned body before inlining.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EliminateSyntheticAccessorsTransform.java:272-320]()

---

## `LocalClassHelper`

**File:** [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/LocalClassHelper.java]()

`LocalClassHelper` is a utility class (not itself a pipeline transform) called by `IntroduceInitializersTransform` and `RewriteLocalClassesTransform`. Its primary method is `replaceClosureMembers()`, which processes anonymous and local class declarations that capture outer-scope state.

### What the compiler does

For an anonymous class or local class capturing a variable `b`, the compiler:
1. Adds a synthetic `final` constructor parameter for `b`
2. Assigns it to a synthetic `val$b` field inside the constructor
3. References `this.val$b` throughout the class body

### What `replaceClosureMembers` does

It runs two visitor phases over the `TypeDeclaration`:

```mermaid
flowchart TD
    subgraph "Phase 1: ClosureRewriterPhaseOneVisitor"
        V1["visitConstructorDeclaration"]
        V2["for each synthetic parameter assignment\nbefore super() call:\nrecord in _replacements and _initializers\nadd to _parametersToRemove\nadd to _nodesToRemove"]
        V1 --> V2
    end
    subgraph "Intermediate: rewriteThisReferences"
        V3["ThisReferenceReplacingVisitor\nrewrites this in captured initializers"]
    end
    subgraph "Phase 2: ClosureRewriterPhaseTwoVisitor"
        V4["replace field references\n(val$b → b, this$0 → Outer.this)\nusing _replacements map"]
    end
    subgraph "Cleanup"
        V5["remove captured args\nfrom each instantiation site\nremove synthetic nodes"]
    end
    V2 --> V3 --> V4 --> V5
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/LocalClassHelper.java:46-105]()

---

## `IntroduceInitializersTransform`

**File:** [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/IntroduceInitializersTransform.java]()

The Java compiler moves all field initializers into the constructor (`<init>`) or static initializer (`<clinit>`). For example:

```java
class Foo { int x = 5; }
// compiled as: constructor body contains: this.x = 5;
```

`IntroduceInitializersTransform` scans the class body and moves such assignments back to the field declaration.

### Operation

1. `FieldGatherer` pre-pass collects all `FieldDeclaration` nodes that have no initializer, keyed by field name.
2. Main visitor scans constructors and static initializers, pattern-matching assignments to known fields using `FIELD_ASSIGNMENT_PATTERN`.
3. For each match, the assignment expression is extracted and set as the `VariableInitializer.Initializer` on the corresponding `FieldDeclaration`.
4. After the visitor completes, `LocalClassHelper.introduceInitializerBlocks()` promotes groups of non-field assignments remaining in constructors into instance initializer blocks (`{ ... }`).

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/IntroduceInitializersTransform.java:39-140]()

---

## `IntroduceOuterClassReferencesTransform`

**File:** [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/IntroduceOuterClassReferencesTransform.java]()

The compiler represents outer-class references via synthetic `this$0` (and deeper `this$1`, etc.) fields. Accesses look like `this.this$0.someField`.

This transform:
1. Identifies synthetic `this$N` fields in inner class constructors.
2. Rewrites member accesses through those fields as qualified `OuterClass.this.someField` expressions.
3. Removes the synthetic constructor parameters that pass in the outer-class reference.

It tracks the full outer-class chain using `MetadataHelper.isEnclosedBy()` to correctly qualify references at each level of nesting.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/IntroduceOuterClassReferencesTransform.java]()

---

## `RewriteLocalClassesTransform`

**File:** [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteLocalClassesTransform.java]()

Processes both anonymous object creation expressions (`new Foo() { ... }`) and named local class declarations within method bodies. For each, it delegates to `LocalClassHelper.replaceClosureMembers()` to perform the closure rewriting described above.

For named local classes, the `TypeDeclaration` starts out attached to the `CompilationUnit` as a peer of the enclosing class. `DeclareLocalClassesTransform` (further down the pipeline) subsequently moves it inside the method body at the correct position.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteLocalClassesTransform.java]()

---

## `MarkReferencedSyntheticsTransform` and `RemoveHiddenMembersTransform`

These two transforms are designed to work in sequence.

**Files:**
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/MarkReferencedSyntheticsTransform.java]()
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveHiddenMembersTransform.java]()

### `MarkReferencedSyntheticsTransform`

Walks the entire Java AST and, for each `MemberReference` in the tree, checks whether the referenced member is synthetic. If a synthetic member is still referenced after the earlier transforms have run (e.g., a synthetic field that couldn't be fully eliminated), it is marked so that `RemoveHiddenMembersTransform` will not remove it.

### `RemoveHiddenMembersTransform`

Walks `TypeDeclaration` members and removes those for which `AstBuilder.isMemberHidden()` returns `true`. This covers:
- Synthetic fields (e.g., `$assertionsDisabled`, `this$0`, `val$x`) that are no longer referenced
- Synthetic methods that are no longer referenced
- Empty default constructors with only a `super()` call
- Empty `<clinit>` bodies

```mermaid
flowchart LR
    subgraph "MarkReferencedSyntheticsTransform"
        M1["visitMemberReferenceExpression"]
        M2["resolve to FieldDefinition\nor MethodDefinition"]
        M3["if isSynthetic()\nmark as REFERENCED_SYNTHETIC"]
        M1 --> M2 --> M3
    end
    subgraph "RemoveHiddenMembersTransform"
        R1["visitFieldDeclaration\nvisitMethodDeclarationOverride\nvisitConstructorDeclaration\nvisitTypeDeclarationOverride"]
        R2["AstBuilder.isMemberHidden()"]
        R3["node.remove()"]
        R1 --> R2 --> R3
    end
    M3 --> R2
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveHiddenMembersTransform.java:41-143]()

---

## `AddStandardAnnotationsTransform`

**File:** [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/AddStandardAnnotationsTransform.java]()

Standard Java annotations are stored in bytecode attributes, but the decompiled AST does not automatically include them as annotation nodes. This transform adds them back explicitly.

| Annotation | Trigger condition |
|---|---|
| `@Override` | Method overrides a supertype method or implements an interface default |
| `@Deprecated` | `MethodDefinition.isDeprecated()` or `TypeDefinition.isDeprecated()` |
| `@FunctionalInterface` | Interface has exactly one abstract method |
| `@SafeVarargs` | Method is `final`/`static`/constructor, has varargs parameter, and no unchecked warnings |

It uses `MetadataHelper` methods (e.g., `isAssignableFrom`, type resolution) to check override relationships at each level of the class hierarchy.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/AddStandardAnnotationsTransform.java]()

---

## `EnumRewriterTransform`

**File:** [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EnumRewriterTransform.java]()

Runs early in the pipeline (position 2). Enum classes compile to regular classes with a complex `<clinit>` that assigns each constant. This transform reconstructs the high-level enum declaration.

### What it does

1. `findValuesField()` identifies the synthetic `$VALUES` field using pattern matching against the `values()` method body.
2. `visitFieldDeclaration` collects all `FieldDeclaration` nodes for enum constants.
3. `visitAssignmentExpression` collects the `ObjectCreationExpression` for each constant from `<clinit>`.
4. `rewrite()` pairs each constant field with its initializer, converting the field into an `EnumMemberDeclaration` and moving the constructor arguments inline.
5. Synthetic constructor parameters (the implicit `String name, int ordinal` that `Enum` requires) are removed from all enum constructors.
6. The synthetic `$VALUES` array assignment is removed.

```mermaid
flowchart TD
    E1["TypeDeclaration\nis enum?"]
    E2["findValuesField():\npattern-match values() body\nto locate $VALUES field"]
    E3["Collect FieldDeclarations\nfor enum constants\n→ _valueFields"]
    E4["Collect ObjectCreationExpressions\nfor enum constant assignments in clinit\n→ _valueInitializers"]
    E5["rewrite():\nconvert fields to EnumMemberDeclaration\nwith inline constructor args"]
    E6["Remove synthetic\nconstructor parameters"]
    E7["Remove $VALUES assignment\nfrom clinit"]
    E1 --> E2 --> E3 --> E4 --> E5 --> E6 --> E7
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/EnumRewriterTransform.java]()

---

## `RewriteRecordClassesTransform`

**File:** [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteRecordClassesTransform.java]()

Java 16+ record classes ([JEP 395](https://openjdk.org/jeps/395)) compile to regular classes with a `Record` attribute. The compiler also generates accessor methods, plus `equals()`, `hashCode()`, and `toString()` via `invokedynamic`.

### Detection

Checks whether the `TypeDefinition` has a `RecordAttribute` (attribute name `Record`) via `SourceAttribute.find(AttributeNames.Record, ...)`.

### Rewriting steps

1. **Component extraction**: reads `RecordComponentInfo` entries from the `RecordAttribute` to get the canonical component list and types.
2. **Constructor rewriting**: removes synthetic assignments in the canonical constructor that simply do `this.x = x`.
3. **Accessor removal**: for each component, the matching no-argument accessor method is removed from the `TypeDeclaration`.
4. **Generated method removal**: `equals()`, `hashCode()`, and `toString()` bodies that match the `INVOKE_DYNAMIC_BODY` pattern (i.e., delegating to an `invokedynamic` call) are removed.
5. **Declaration rewriting**: changes the `TypeDeclaration` to use `record` class type with a parameter list derived from the components.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RewriteRecordClassesTransform.java]()
Sources: [Procyon.CompilerTools/src/main/java/com/strobel/assembler/ir/attributes/RecordComponentInfo.java]()

---

## `DeclareLocalClassesTransform`

This transform runs late in the pipeline (position 40). After `RewriteLocalClassesTransform` has cleaned up closure members, named local classes still exist as top-level peers of the enclosing class. `DeclareLocalClassesTransform` moves each `TypeDeclaration` for a local class into the method body, inserting a `LocalTypeDeclarationStatement` immediately before the first statement that instantiates or otherwise references the class.

---

## `IntroducePatternMatchingTransform`

Listed as `IntroducePatternMatchingTransform` in the pipeline (position 39). Rewrites `instanceof` type checks followed by a cast into the Java 16+ pattern-matching `instanceof` syntax: `if (x instanceof Foo f) { ... }`.

---

## Inter-transform Dependencies

The class-structure transforms depend on each other in a specific order. The diagram below shows the key data dependencies.

**Data flow between class-structure transforms**

```mermaid
flowchart TD
    ES["EliminateSyntheticAccessorsTransform\ninlines access$NNN calls"]
    RL["RewriteLocalClassesTransform\nreplaceClosureMembers()"]
    OC["IntroduceOuterClassReferencesTransform\nrewrites this$0 → OuterClass.this"]
    IC["RewriteInnerClassConstructorCalls\nfixes qualified new expressions"]
    II["IntroduceInitializersTransform\ninlines field initializers\nfrom constructors"]
    MS["MarkReferencedSyntheticsTransform\nmarks still-needed synthetics"]
    RH["RemoveHiddenMembersTransform\nremoves unreferenced synthetics"]

    ES -->|"access methods removed;\nrefs replaced in-place"| OC
    RL -->|"closure params removed;\nval$x → x replacements"| OC
    OC -->|"this$0 refs rewritten;\nsynthetic fields orphaned"| IC
    IC -->|"constructor args cleaned"| II
    II -->|"field decls have initializers;\nclinit body reduced"| MS
    MS -->|"synthetic members tagged\nREFERENCED_SYNTHETIC or not"| RH
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java:31-80]()

---

## Summary Table

| Transform class | Pipeline position | Key action |
|---|---|---|
| `EnumRewriterTransform` | 2 | Reconstructs `enum` constant declarations; removes synthetic init artifacts |
| `EliminateSyntheticAccessorsTransform` | 18 | Inlines `access$NNN` bridge methods at call sites |
| `RewriteRecordClassesTransform` | 21 | Reconstructs `record` declarations; removes generated accessors and `equals`/`hashCode`/`toString` |
| `RewriteLocalClassesTransform` | 22 | Rewrites closures in anonymous/local classes via `LocalClassHelper` |
| `IntroduceOuterClassReferencesTransform` | 23 | Replaces `this$0` field accesses with `OuterClass.this` |
| `RewriteInnerClassConstructorCalls` | 24 | Fixes inner class `new` expressions to use qualified receiver syntax |
| `IntroduceInitializersTransform` | 31 | Moves field assignments from constructors back to field declaration initializers |
| `MarkReferencedSyntheticsTransform` | 32 | Marks synthetic members still referenced after earlier transforms |
| `DeclareLocalClassesTransform` | 40 | Moves local `TypeDeclaration` nodes into the enclosing method body |
| `IntroducePatternMatchingTransform` | 39 | Rewrites `instanceof` + cast into pattern-matching `instanceof` |
| `AddStandardAnnotationsTransform` | 41 | Adds `@Override`, `@Deprecated`, `@FunctionalInterface` from metadata |
| `RemoveHiddenMembersTransform` | 43 | Removes synthetic/hidden members not marked as still-referenced |

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java:31-80]()

---

# Page: Java Source Output and Rendering

# Java Source Output and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClassFileReader.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ClassFileReader.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CompilerTarget.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CompilerTarget.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ConstantPoolPrinter.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/ConstantPoolPrinter.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CoreMetadataFactory.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/CoreMetadataFactory.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/GenericMethodInstance.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/GenericMethodInstance.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataFilters.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataFilters.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataHelper.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/MetadataHelper.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/TypeDefinition.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/TypeDefinition.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/TypeReference.java](Procyon.CompilerTools/src/main/java/com/strobel/assembler/metadata/TypeReference.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/AnsiTextOutput.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/AnsiTextOutput.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerHelpers.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerHelpers.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstBuilder.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstBuilder.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstCode.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstCode.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstKeys.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstKeys.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizationStep.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizationStep.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizer.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/AstOptimizer.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Inlining.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/Inlining.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/LoopsAndConditions.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/LoopsAndConditions.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/PatternMatching.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/PatternMatching.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/TypeAnalysis.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/ast/TypeAnalysis.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeLanguage.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeLanguage.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/DefiniteAssignmentAnalysis.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/InsertParenthesesVisitor.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/InsertParenthesesVisitor.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/NameResolveResult.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/NameResolveResult.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/BreakTargetRelocation.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/BreakTargetRelocation.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/DeclareVariablesTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveRedundantCastsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/RemoveRedundantCastsTransform.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java)
- [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/VarArgsTransform.java](Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/VarArgsTransform.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ConditionalTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ConditionalTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/EncodingTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/EncodingTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/HandlerTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/HandlerTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ImportTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/ImportTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/LoopTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/LoopTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/StringTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/StringTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SwitchTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SwitchTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SyncTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/SyncTests.java)
- [Procyon.CompilerTools/src/test/java/com/strobel/decompiler/TypeInferenceTests.java](Procyon.CompilerTools/src/test/java/com/strobel/decompiler/TypeInferenceTests.java)
- [Procyon.Core/src/main/java/com/strobel/core/StringUtilities.java](Procyon.Core/src/main/java/com/strobel/core/StringUtilities.java)

</details>



This page covers the final stage of the Procyon decompilation pipeline: rendering the transformed Java AST into human-readable source text. It describes the `JavaOutputVisitor` and its traversal mechanics, the `ITextOutput` abstraction, `TextOutputFormatter`, the `DecompilerHelpers` utility class, the `AnsiTextOutput` implementation for colored terminal output, operator-precedence parenthesization, and the bytecode output mode provided by `BytecodeLanguage` and `ConstantPoolPrinter`.

For information on how the Java AST is constructed from the optimized IR, see [3.5](#3.5). For the pipeline of AST transforms that clean up the Java AST before rendering begins, see [3.6](#3.6).

---

## Where This Stage Fits

By the time rendering begins, the Java AST has been fully built and all transforms in the `TransformationPipeline` have run. The output visitor is the final consumer of that AST. Its job is purely serialization: walk every node and emit the corresponding tokens in source-text order.

**Rendering Sequence**

```mermaid
flowchart LR
    A["TransformationPipeline\n(IAstTransform[])"]
    B["JavaLanguage.decompileType()"]
    C["JavaOutputVisitor\n(IAstVisitor)"]
    D["TextOutputFormatter"]
    E["ITextOutput"]
    F["PlainTextOutput\nor AnsiTextOutput"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java:52-77](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/ast/transforms/TransformationPipeline.java:1-104]()

---

## `ITextOutput` Interface

`ITextOutput` is the single abstraction all rendering code writes to. It lives in `com.strobel.decompiler` and is the sink for every character produced by the decompiler.

| Method | Purpose |
|--------|---------|
| `write(String)` | Emit a raw string |
| `writeLine()` | Emit a newline |
| `writeKeyword(String)` | Emit a keyword token |
| `writeIdentifier(String)` | Emit an identifier |
| `writeOperator(String)` | Emit an operator token |
| `writeDelimiter(String)` | Emit a delimiter (`,`, `;`, etc.) |
| `writeReference(String, Object)` | Emit a reference token (with metadata link) |
| `writeAttribute(String)` | Emit an attribute/annotation string |
| `indent()` / `unindent()` | Increase/decrease indentation level |
| `getRow()` / `getColumn()` | Current cursor position in output |

The distinction between `writeKeyword`, `writeIdentifier`, `writeOperator`, etc. is meaningful: non-plain implementations use these hooks to apply syntax coloring.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java:60-61](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeLanguage.java:67-88]()

---

## `JavaOutputVisitor`

`JavaOutputVisitor` [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java:52-77]() is a final class implementing `IAstVisitor<Void, Void>`. It is the only class responsible for walking the Java AST and emitting Java source text.

**Core State**

```mermaid
classDiagram
    class JavaOutputVisitor {
        +TextOutputFormatter formatter
        +DecompilerSettings settings
        +JavaFormattingOptions policy
        +Stack~AstNode~ containerStack
        +Stack~AstNode~ positionStack
        +ITextOutput output
        -TypeDefinition currentType
        -LastWritten lastWritten
        +getLineNumberPositions() List~LineNumberPosition~
    }
    class TextOutputFormatter {
        +startNode(AstNode)
        +endNode(AstNode)
        +openBrace(BraceStyle)
        +closeBrace(BraceStyle)
        +writeKeyword(String)
        +writeIdentifier(String)
        +writeOperator(String)
        +writeDelimiter(String)
        +indent()
        +unindent()
        +space()
        +newLine()
    }
    class JavaFormattingOptions {
        +BraceStyle MethodBraceStyle
        +BraceStyle ConstructorBraceStyle
        +BraceStyle StatementBraceStyle
        +BraceEnforcement IfElseBraceEnforcement
        +BraceEnforcement WhileBraceEnforcement
        +boolean SpaceBeforeBracketComma
        +boolean SpaceAfterBracketComma
    }
    JavaOutputVisitor --> TextOutputFormatter
    JavaOutputVisitor --> JavaFormattingOptions
    TextOutputFormatter --> ITextOutput
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java:52-77]()

### Traversal Mechanics

The visitor maintains two stacks to allow correct serialization order:

- **`containerStack`** – tracks the AST node currently being visited. Each `startNode(node)` pushes onto this stack; `endNode(node)` pops.
- **`positionStack`** – tracks the "current read position" in each node's child list, used for flushing special (comment/newline) child nodes that sit between regular children.

```
startNode(node)  →  push node onto containerStack
                 →  push node.getFirstChild() onto positionStack
                 →  formatter.startNode(node)

endNode(node)    →  flush any remaining specials via writeSpecials()
                 →  pop both stacks
                 →  formatter.endNode(node)
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java:85-111]()

### Writing Specials (Comments and Blank Lines)

The Java AST can contain `Comment` and `NewLine` nodes as children of any node. They are attached using the `Roles.COMMENT` and `Roles.NEW_LINE` roles. The visitor does not visit them directly in the usual visitor dispatch; instead, `writeSpecials()` is called before visiting each child to flush all comment/newline siblings that precede that child in document order.

Three internal helpers manage this:

| Method | Trigger |
|--------|---------|
| `writeSpecials(start, end)` | Emit all comment/newline nodes between two siblings |
| `writeSpecialsUpToRole(role)` | Advance through children until one with the given role is found |
| `writeSpecialsUpToNode(node)` | Advance through children until the given node is found |

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java:116-173]()

### Token Writing and Spacing

The `LastWritten` enum records the most recently emitted token category. It is used to decide whether a separator space is needed before the next token—for example, to avoid `++` when two separate `+` tokens are emitted consecutively, or to ensure that two identifiers do not merge.

```mermaid
flowchart TD
    W["writeToken(token, role)"]
    K["tokenRole.isKeyword()?"]
    O["tokenRole.isOperator()?"]
    D["tokenRole.isDelimiter()?"]
    FK["formatter.writeKeyword()"]
    FO["formatter.writeOperator()"]
    FD["formatter.writeDelimiter()"]
    FT["formatter.writeToken()"]
    LW["update LastWritten"]

    W --> K
    K -- yes --> FK --> LW
    K -- no --> O
    O -- yes --> FO --> LW
    O -- no --> D
    D -- yes --> FD --> LW
    D -- no --> FT --> LW
```

Key `LastWritten` states: `KeywordOrIdentifier`, `Plus`, `Minus`, `Ampersand`, `QuestionMark`, `Division`, `Operator`, `Delimiter`, `LeftParenthesis`, `Whitespace`, `Other`.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java:270-331]()

### Method Body Rendering

`writeMethodBody(declaredTypes, body)` [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java:489-566]() handles the body of a method or constructor declaration. It:

1. Determines the appropriate `BraceStyle` and `BraceEnforcement` based on the parent node type (`MethodDeclaration`, `ConstructorDeclaration`, `IfElseStatement`, `WhileStatement`).
2. Emits local type declarations (anonymous/local classes) first if present.
3. Iterates the `BlockStatement` children via `acceptVisitor(this, null)` on each `Statement`.

### Operator Precedence and Parenthesization

Parenthesization is handled by a dedicated pre-rendering visitor. Before `JavaOutputVisitor` renders expressions, `InsertParenthesesVisitor` walks the Java AST and wraps sub-expressions in `ParenthesizedExpression` nodes wherever operator precedence requires it. This keeps the rendering visitor simple: it emits a parenthesized expression by calling `leftParenthesis()`, visiting the inner expression, then `rightParenthesis()`.

Within `JavaOutputVisitor` itself, `leftParenthesis()` and `rightParenthesis()` delegate to `writeToken(Roles.LEFT_PARENTHESIS)` and `writeToken(Roles.RIGHT_PARENTHESIS)`, which go through the specials/role-tracking machinery like all other tokens.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java:179-184]()

### Line Number Tracking

`getLineNumberPositions()` [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java:79-81]() returns the list of `LineNumberPosition` objects accumulated during rendering. These map output line numbers back to original bytecode line numbers (from `LineNumberTableAttribute`). The `TextOutputFormatter` collects these during `startNode`/`endNode` calls when `LineNumberMode.WITH_DEBUG_LINE_NUMBERS` is active.

---

## `TextOutputFormatter`

`TextOutputFormatter` sits between `JavaOutputVisitor` and `ITextOutput`. It:

- Manages indentation state, calling `ITextOutput.indent()` / `ITextOutput.unindent()` at brace boundaries.
- Provides `openBrace(BraceStyle)` / `closeBrace(BraceStyle)`, which handle placement according to the `BraceStyle` setting (`EndOfLine`, `NextLine`, `BannerStyle`, `DoNotChange`).
- Accumulates `LineNumberPosition` records when debug line numbers are enabled.
- Dispatches semantic token types (`writeKeyword`, `writeIdentifier`, `writeOperator`, `writeDelimiter`, `writeLabel`) to the corresponding typed methods on `ITextOutput`.

`LineNumberMode` [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java:68-71]() is an enum (`WITH_DEBUG_LINE_NUMBERS`, `WITHOUT_DEBUG_LINE_NUMBERS`) that controls whether the formatter records line number mappings.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java:65-77]()

---

## `DecompilerHelpers`

`DecompilerHelpers` [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerHelpers.java]() is a static utility class used by both `JavaOutputVisitor` and `BytecodeLanguage` to emit metadata entities to an `ITextOutput`. It encapsulates the formatting logic for type names, method signatures, and instruction operands so that the visitors do not have to replicate it.

| Method | Emits |
|--------|-------|
| `writeType(output, type, nameSyntax)` | A type reference, respecting `NameSyntax` |
| `writeType(output, type, nameSyntax, isDefinition)` | Same, with optional definition styling |
| `writeMethod(output, method)` | A method reference |
| `writeField(output, field)` | A field reference |
| `writeOperand(output, operand)` | An instruction operand (for bytecode mode) |
| `writeFunctionPointerType(...)` | Function pointer / handle types |

**`NameSyntax`** controls how type names are formatted:

| Value | Example |
|-------|---------|
| `SHORT` | `String` |
| `TYPE_NAME` | `String` |
| `FULL` | `java.lang.String` |
| `DESCRIPTOR` | `Ljava/lang/String;` |
| `ERASED` | Erased/raw form |

`DecompilerHelpers.writeType()` is called by `BytecodeLanguage` directly (e.g., [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeLanguage.java:85]()) and is also the utility method underlying `AstType` rendering in the Java language output path.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerHelpers.java](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeLanguage.java:85]()

---

## Output Implementations

**Output class hierarchy:**

```mermaid
classDiagram
    class ITextOutput {
        <<interface>>
        +write(String)
        +writeLine()
        +writeKeyword(String)
        +writeIdentifier(String)
        +writeOperator(String)
        +writeDelimiter(String)
        +writeReference(String, Object)
        +indent()
        +unindent()
        +getRow() int
        +getColumn() int
    }
    class PlainTextOutput {
        -Writer _writer
        -int _indent
        -boolean _needsIndent
        +write(String)
        +indent()
        +unindent()
    }
    class AnsiTextOutput {
        -ColorScheme _colorScheme
        +writeKeyword(String)
        +writeIdentifier(String)
        +writeOperator(String)
    }
    ITextOutput <|-- PlainTextOutput
    PlainTextOutput <|-- AnsiTextOutput
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/AnsiTextOutput.java]()

### `PlainTextOutput`

The default implementation. Wraps a `java.io.Writer` and handles indentation by prepending spaces or tabs at the start of each line. All typed token methods (`writeKeyword`, `writeIdentifier`, etc.) delegate to `write()` — no coloring is applied.

### `AnsiTextOutput`

Extends `PlainTextOutput`. Overrides the semantic token-writing methods to wrap each token in ANSI escape sequences before calling `super`. The `ColorScheme` controls which ANSI codes are used per token type (keywords, identifiers, literals, comments, etc.).

The choice between `PlainTextOutput` and `AnsiTextOutput` is made by the caller (`DecompilerDriver` or the programmatic API) before passing the output object to the decompiler. The decompiler itself is agnostic.

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/AnsiTextOutput.java]()

---

## Bytecode Output Mode

When the user selects `BytecodeLanguage` (or `BytecodeAstLanguage`) as the decompilation language, the rendering path is entirely different from `JavaOutputVisitor`. `BytecodeLanguage.decompileType()` [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeLanguage.java:53-145]() writes directly to `ITextOutput` without building a Java AST at all.

**Bytecode rendering flow:**

```mermaid
flowchart TD
    A["BytecodeLanguage.decompileType()"]
    B["writeTypeHeader()"]
    C["writeTypeAttribute()"]
    D["ConstantPool.accept()"]
    E["ConstantPoolPrinter"]
    F["decompileField()"]
    G["decompileMethod()"]
    H["ITextOutput"]

    A --> B --> H
    A --> C --> H
    A --> D --> E --> H
    A --> F --> H
    A --> G --> H
```

### `ConstantPoolPrinter`

`ConstantPoolPrinter` is a `ConstantPool.Visitor` implementation. It is instantiated with an `ITextOutput` and a `DecompilerSettings` and passed to `constantPool.accept(...)` [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeLanguage.java:108]().

Each `visit*Entry()` method formats the corresponding constant pool entry type (class ref, method ref, field ref, string constant, integer, float, long, double, name-and-type, invoke dynamic, etc.) and writes it to the `ITextOutput` using index prefixes and type labels.

### `BytecodeOutputOptions`

`getBytecodeOptions(options)` extracts a `BytecodeOutputOptions` value from the `DecompilationOptions`. This controls which sections of bytecode output to show:

| Flag | Controls |
|------|---------|
| `showTypeHeader` | Access flags, superclass, interfaces |
| `showTypeAttributes` | Raw class-file attributes |
| `showConstantPool` | Constant pool dump via `ConstantPoolPrinter` |

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/BytecodeLanguage.java:53-145]()

---

## Formatting Policy: `JavaFormattingOptions`

`JavaFormattingOptions` controls whitespace and brace placement in Java source output. An instance is obtained from `DecompilerSettings.getJavaFormattingOptions()` or defaulted via `JavaFormattingOptions.createDefault()`.

**Brace style** (`BraceStyle` enum):

| Value | Meaning |
|-------|---------|
| `EndOfLine` | `{` on same line as declaration |
| `NextLine` | `{` on next line |
| `BannerStyle` | Opening `{` inline, closing `}` inline |
| `DoNotChange` | Preserve original |

**Brace enforcement** (`BraceEnforcement` enum) controls whether braces can be removed from single-statement blocks:

| Value | Meaning |
|-------|---------|
| `AddBraces` | Always add braces |
| `RemoveBraces` | Remove braces from single-statement blocks |
| `DoNotChange` | Preserve |

The policy object has fields for nearly every spacing decision: `SpaceBeforeBracketComma`, `SpaceAfterBracketComma`, and brace styles per construct (`MethodBraceStyle`, `ConstructorBraceStyle`, `StatementBraceStyle`).

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java:65-77](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java:489-566]()

---

## End-to-End Summary

```mermaid
flowchart TD
    A["TypeDeclaration\n(Java AST root)"]
    B["InsertParenthesesVisitor\n(precedence parenthesization)"]
    C["JavaOutputVisitor\n(IAstVisitor)"]
    D["TextOutputFormatter\n(brace/indent/lineno mgmt)"]
    E["ITextOutput"]
    F1["PlainTextOutput\n(file/stdout)"]
    F2["AnsiTextOutput\n(colored terminal)"]
    G["DecompilerHelpers\n(type/method/field name formatting)"]

    A --> B --> C
    C --> D --> E
    E --> F1
    E --> F2
    C -.uses.-> G
    D -.uses.-> G
```

Sources: [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/languages/java/JavaOutputVisitor.java:52-77](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/DecompilerHelpers.java](), [Procyon.CompilerTools/src/main/java/com/strobel/decompiler/AnsiTextOutput.java]()

---

# Page: Reflection Framework

# Reflection Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/.name](.idea/.name)
- [.idea/inspectionProfiles/Project_Default.xml](.idea/inspectionProfiles/Project_Default.xml)
- [Procyon.Core/src/main/java/com/strobel/core/HashUtilities.java](Procyon.Core/src/main/java/com/strobel/core/HashUtilities.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/ArrayType.java](Procyon.Reflection/src/main/java/com/strobel/reflection/ArrayType.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/CompoundType.java](Procyon.Reflection/src/main/java/com/strobel/reflection/CompoundType.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/Helper.java](Procyon.Reflection/src/main/java/com/strobel/reflection/Helper.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/Resolver.java](Procyon.Reflection/src/main/java/com/strobel/reflection/Resolver.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java](Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/TypeCache.java](Procyon.Reflection/src/main/java/com/strobel/reflection/TypeCache.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/GenericParameterBuilder.java](Procyon.Reflection/src/main/java/com/strobel/reflection/emit/GenericParameterBuilder.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilderInstantiation.java](Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilderInstantiation.java)
- [Procyon.Reflection/src/test/java/com/strobel/reflection/ReflectionTests.java](Procyon.Reflection/src/test/java/com/strobel/reflection/ReflectionTests.java)
- [Procyon.Reflection/src/test/java/com/strobel/reflection/TypeTests.java](Procyon.Reflection/src/test/java/com/strobel/reflection/TypeTests.java)
- [README.md](README.md)

</details>



This page introduces the `procyon-reflection` module: its purpose, its design origin, and the capabilities it provides. Detailed documentation of the type system internals is in [Type System](#4.1), and documentation of runtime class generation is in [Dynamic Type Generation](#4.2). For information about using `procyon-reflection` as a foundation for expression tree compilation, see [Expressions Framework](#5).

---

## Purpose

The standard Java reflection API (`java.lang.reflect`) has limited support for generic type inspection. While it can retrieve raw `Class` objects and `ParameterizedType` representations, it provides no unified abstraction for constructing, comparing, or reasoning about generic types — particularly around wildcard capture, intersection bounds, erasure, and assignability.

`procyon-reflection` replaces this with a single type hierarchy rooted at `Type<T>`, modeled after .NET's `System.Reflection` and `System.Reflection.Emit` APIs. In addition to deep generic type inspection, the module includes code generation facilities (`TypeBuilder`, `MethodBuilder`, `CodeGenerator`) that allow new JVM classes to be synthesized at runtime. These facilities are used directly by `procyon-expressions` when compiling lambda expression trees into executable delegates.

---

## Motivation: Shortcomings of `java.lang.reflect`

The standard API surface provides `java.lang.reflect.Type`, `ParameterizedType`, `TypeVariable`, `WildcardType`, and `GenericArrayType` as separate, largely unrelated interfaces. There is no built-in way to:

- Determine whether `List<String>` is assignable to `Iterable<? extends CharSequence>`.
- Construct a new parameterized type from components (`Type.makeGenericType(...)`).
- Inspect the upper and lower bounds of a wildcard and navigate the type graph.
- Create a new class with generic parameters and emit bytecode into it.

`procyon-reflection` provides all of these. The following example demonstrates the core API:

```java
final Type<Map> map = Type.of(Map.class);
final Type<?> rawMap = map.getErasedType();
final Type<Map<String, Integer>> boundMap = map.makeGenericType(Types.String, Types.Integer);

System.out.println(map.getDeclaredMethods().get(1));      // public abstract V put(K, V)
System.out.println(rawMap.getDeclaredMethods().get(1));   // public abstract Object put(Object, Object)
System.out.println(boundMap.getDeclaredMethods().get(1)); // public abstract Integer put(String, Integer)
```

Sources: [README.md:17-45]()

---

## Module Layout

All public API classes live under the package `com.strobel.reflection`. Code generation classes are under the sub-package `com.strobel.reflection.emit`.

| Package | Key Classes |
|---|---|
| `com.strobel.reflection` | `Type`, `ReflectedType`, `ArrayType`, `CompoundType`, `WildcardType`, `GenericParameter`, `TypeBindings`, `TypeCache`, `Helper`, `Resolver` |
| `com.strobel.reflection.emit` | `TypeBuilder`, `MethodBuilder`, `ConstructorBuilder`, `FieldBuilder`, `GenericParameterBuilder`, `CodeGenerator`, `TypeBuilderInstantiation` |

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java:1-50](), [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilderInstantiation.java:1-35]()

---

## High-Level Component Map

**Diagram: Type<T> hierarchy and supporting infrastructure**

```mermaid
graph TD
    TypeAbstract["Type&lt;T&gt;\n(abstract base class)"]
    ReflectedType["ReflectedType&lt;T&gt;\n(wraps Class&lt;?&gt;)"]
    ArrayType["ArrayType&lt;T&gt;\n(component element type)"]
    CompoundType["CompoundType&lt;T&gt;\n(intersection bounds)"]
    WildcardType["WildcardType&lt;T&gt;\n(? extends / ? super)"]
    GenericParameter["GenericParameter&lt;T&gt;\n(type variable)"]
    TypeBuilder["TypeBuilder&lt;T&gt;\n(in-progress generated class)"]
    GenericParameterBuilder["GenericParameterBuilder&lt;T&gt;\n(generic param for TypeBuilder)"]
    TypeBuilderInstantiation["TypeBuilderInstantiation&lt;T&gt;\n(parameterized TypeBuilder)"]

    TypeAbstract --> ReflectedType
    TypeAbstract --> ArrayType
    TypeAbstract --> CompoundType
    TypeAbstract --> WildcardType
    TypeAbstract --> GenericParameter
    TypeAbstract --> TypeBuilder
    TypeAbstract --> GenericParameterBuilder
    TypeAbstract --> TypeBuilderInstantiation

    Resolver["Resolver\n(java.lang.reflect -> Type hierarchy)"]
    TypeCache["TypeCache\n(Key -> Type instance map)"]
    Helper["Helper\n(isSubtype, isAssignable,\ncapture, erasure, glb)"]
    TypeBindings["TypeBindings\n(generic param -> type arg mapping)"]

    Resolver --> ReflectedType
    Resolver --> TypeCache
    TypeCache --> TypeAbstract
    Helper --> TypeAbstract
    TypeBindings --> TypeAbstract
```

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java:44-106](), [Procyon.Reflection/src/main/java/com/strobel/reflection/ArrayType.java:27-35](), [Procyon.Reflection/src/main/java/com/strobel/reflection/CompoundType.java:24-43](), [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilderInstantiation.java:25-51](), [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/GenericParameterBuilder.java:26-35]()

---

## Key Entry Points

**Diagram: How callers obtain and use Type instances**

```mermaid
flowchart LR
    UserCode["User / Library Code"]

    subgraph "Obtain a Type"
        TypeOf["Type.of(Class&lt;T&gt;)"]
        TypeForName["Type.forName(String)"]
        TypeMakeGeneric["type.makeGenericType(Type...)"]
        TypeMakeArray["type.makeArrayType()"]
        TypeMakeWildcard["Type.makeWildcard() /\nType.makeExtendsWildcard(Type) /\nType.makeSuperWildcard(Type)"]
    end

    subgraph "Inspect Members"
        GetMethod["type.getMethod(name, Type...)"]
        GetField["type.getField(name)"]
        GetConstructor["type.getConstructor(Type...)"]
        GetMembers["type.getMembers()"]
    end

    subgraph "Type Queries"
        IsAssignable["type.isAssignableFrom(Type)"]
        IsSubType["type.isSubTypeOf(Type)"]
        GetTypeArgs["type.getTypeArguments()"]
        GetErasedClass["type.getErasedClass()"]
    end

    subgraph "Generate a Type"
        TypeBuilderNew["new TypeBuilder(name, modifiers, ...)"]
        MethodBuilderNew["typeBuilder.defineMethod(...)"]
        CreateType["typeBuilder.createType()"]
    end

    UserCode --> TypeOf & TypeForName
    TypeOf & TypeForName --> TypeMakeGeneric & TypeMakeArray & TypeMakeWildcard
    TypeMakeGeneric --> GetMethod & GetField & IsAssignable & GetTypeArgs
    UserCode --> TypeBuilderNew --> MethodBuilderNew --> CreateType
```

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java:76-92](), [Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java:742-835](), [Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java:534-557]()

---

## Relationship to Other Modules

`procyon-reflection` sits between `procyon-core` (which supplies utilities like `VerifyArgument`, `Fences`, and collections) and the two dependent modules that consume it.

```mermaid
graph LR
    Core["procyon-core\n(utilities, Freezable, collections)"]
    Reflection["procyon-reflection\nType&lt;T&gt; hierarchy\nTypeBuilder / CodeGenerator"]
    Expressions["procyon-expressions\nLambdaCompiler uses TypeBuilder\nto emit delegate classes"]
    CompilerTools["procyon-compilertools\nMetadataSystem uses Type&lt;T&gt;\nfor type resolution"]

    Core --> Reflection
    Reflection --> Expressions
    Reflection --> CompilerTools
```

The `Resolver` class is the bridge between the raw `java.lang.reflect` API and the `Type<T>` hierarchy: it walks `Class<?>`, `ParameterizedType`, `TypeVariable`, and `WildcardType` instances from the JDK and produces corresponding `ReflectedType`, `GenericParameter`, and `WildcardType` instances that are cached in a process-wide `TypeCache`.

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/Resolver.java:40-175](), [Procyon.Reflection/src/main/java/com/strobel/reflection/TypeCache.java:27-80]()

---

## Sub-Pages

| Page | Coverage |
|---|---|
| [Type System (4.1)](#4.1) | `Type<T>` and all its concrete subtypes, `Resolver`, `TypeCache`, `TypeBindings`, `Helper` (subtype and assignability logic, capture conversion, erasure) |
| [Dynamic Type Generation (4.2)](#4.2) | `TypeBuilder`, `MethodBuilder`, `ConstructorBuilder`, `FieldBuilder`, `GenericParameterBuilder`, `CodeGenerator` for bytecode emission, `TypeBuilderInstantiation`, and the `ExpressionContext` thread-local |

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Procyon.Core/src/main/java/com/strobel/core/HashUtilities.java](Procyon.Core/src/main/java/com/strobel/core/HashUtilities.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/ArrayType.java](Procyon.Reflection/src/main/java/com/strobel/reflection/ArrayType.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/CompoundType.java](Procyon.Reflection/src/main/java/com/strobel/reflection/CompoundType.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/Helper.java](Procyon.Reflection/src/main/java/com/strobel/reflection/Helper.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/Resolver.java](Procyon.Reflection/src/main/java/com/strobel/reflection/Resolver.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java](Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/TypeCache.java](Procyon.Reflection/src/main/java/com/strobel/reflection/TypeCache.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/GenericParameterBuilder.java](Procyon.Reflection/src/main/java/com/strobel/reflection/emit/GenericParameterBuilder.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilderInstantiation.java](Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilderInstantiation.java)
- [Procyon.Reflection/src/test/java/com/strobel/reflection/ReflectionTests.java](Procyon.Reflection/src/test/java/com/strobel/reflection/ReflectionTests.java)
- [Procyon.Reflection/src/test/java/com/strobel/reflection/TypeTests.java](Procyon.Reflection/src/test/java/com/strobel/reflection/TypeTests.java)

</details>



This page documents the `procyon-reflection` module's type representation layer: the `Type<T>` abstract class, its concrete subtypes, the `Resolver` that bridges `java.lang.reflect` into this hierarchy, `TypeCache` for instance deduplication, `TypeBindings` for generic argument mapping, and the `Helper` utility for subtype and assignability logic.

For information about dynamic type generation using `TypeBuilder`, see page [4.2](#4.2). For how `procyon-compilertools` uses these types during decompilation, see [3.2](#3.2).

---

## Purpose

Java's standard `java.lang.reflect` API cannot cleanly represent all forms of generic types (wildcards, intersection bounds, captures) as first-class objects, and makes it difficult to perform correct subtype and assignability queries. `procyon-reflection` provides a richer, immutable type object model that can represent every kind of Java type — primitive, array, class, parameterized, wildcard, compound (intersection), captured, and type variable — and exposes uniform APIs for querying members, checking relationships, and generating signatures.

---

## The `Type<T>` Abstract Class

[Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java:44-56]()

`Type<T>` is the root of the entire type hierarchy. It extends `MemberInfo` and implements `java.lang.reflect.Type`, making it a drop-in replacement for JDK reflection types. The type parameter `T` is the erased Java class the type corresponds to (e.g., `Type<List>` for any form of `List`).

### Core factory methods on `Type<T>`

| Method | Description |
|---|---|
| `Type.of(Class<T>)` | Resolves and caches a `Type<T>` for the given class |
| `Type.forName(String)` | Looks up a type by its JVM signature string |
| `Type.makeExtendsWildcard(Type<?>)` | Creates a `? extends T` wildcard |
| `Type.makeSuperWildcard(Type<?>)` | Creates a `? super T` wildcard |
| `Type.makeWildcard()` | Creates an unbounded wildcard `?` |
| `Type.makeCompoundType(TypeList)` | Creates an intersection type (e.g., `T & Serializable`) |
| `Type.bottomType()` | Returns the bottom type singleton |
| `Type.nullType()` | Returns the null type singleton |
| `Type.unboundedWildcard()` | Returns the canonical unbounded wildcard |

### Instance methods on `Type<T>`

| Method | Description |
|---|---|
| `makeArrayType()` | Returns the array type for this element type |
| `makeGenericType(Type<?>...)` | Parameterizes this generic type definition |
| `getErasedType()` | Returns the raw/erased form of this type |
| `getErasedClass()` | Returns the underlying `Class<T>` |
| `getGenericTypeDefinition()` | Returns the unparameterized form |
| `getTypeArguments()` | Returns bound type arguments |
| `getGenericTypeParameters()` | Returns unbound type parameters |
| `isGenericType()` | True if the type has any type bindings |
| `isGenericTypeDefinition()` | True if all bindings are unbound parameters |
| `isSubTypeOf(Type<?>)` | Delegates to `Helper.isSubtype()` |
| `isAssignableFrom(Type<?>)` | Delegates to `Helper.isAssignable()` |
| `isEquivalentTo(Type<?>)` | Structural type equality |
| `containsGenericParameters()` | True if any unbound parameters are present |
| `getUnderlyingType()` | Recursively unwraps to the root definition |

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java:76-556]()

---

## Type Hierarchy

**Diagram: `Type<T>` class hierarchy (code names)**

```mermaid
classDiagram
    class "Type_T_" {
        <<abstract>>
        +of(Class) Type
        +makeArrayType() Type
        +makeGenericType(Type[]) Type
        +isSubTypeOf(Type) boolean
        +isAssignableFrom(Type) boolean
        +isEquivalentTo(Type) boolean
        +getErasedClass() Class
        +CACHE TypeCache
    }
    class "ReflectedType_T_" {
        -_rawClass Class
        +setBaseType(Type)
        +addGenericParameter(GenericParameter)
        +complete()
    }
    class "ArrayType_T_" {
        -_elementType Type
        +getElementType() Type
        +isArray() boolean
    }
    class "CompoundType_T_" {
        -_interfaces TypeList
        -_baseType Type
        +isCompoundType() boolean
    }
    class "WildcardType_T_" {
        -_extendsBound Type
        -_superBound Type
        +isWildcardType() boolean
        +hasExtendsBound() boolean
        +hasSuperBound() boolean
    }
    class "GenericParameter_T_" {
        -_name String
        -_position int
        -_upperBound Type
        +isGenericParameter() boolean
    }
    class "GenericType_T_" {
        -_genericDefinition Type
        -_typeBindings TypeBindings
        +isGenericType() boolean
        +getGenericTypeDefinition() Type
    }
    class "CapturedType_T_" {
        -_wildcard WildcardType
        +getWildcard() WildcardType
    }
    class "TypeBuilderInstantiation_T_" {
        -_definition TypeBuilder
        -_typeBindings TypeBindings
    }
    class "PrimitiveType_T_" {
        -_kind TypeKind
        +isPrimitive() boolean
    }
    class "BottomType" {
        <<singleton>>
    }
    class "NullType" {
        <<singleton>>
    }
    "Type_T_" <|-- "ReflectedType_T_"
    "Type_T_" <|-- "ArrayType_T_"
    "Type_T_" <|-- "CompoundType_T_"
    "Type_T_" <|-- "WildcardType_T_"
    "Type_T_" <|-- "GenericParameter_T_"
    "Type_T_" <|-- "GenericType_T_"
    "Type_T_" <|-- "CapturedType_T_"
    "Type_T_" <|-- "TypeBuilderInstantiation_T_"
    "Type_T_" <|-- "PrimitiveType_T_"
    "Type_T_" <|-- "BottomType"
    "Type_T_" <|-- "NullType"
```

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java:44-95](), [Procyon.Reflection/src/main/java/com/strobel/reflection/ArrayType.java:27-170](), [Procyon.Reflection/src/main/java/com/strobel/reflection/CompoundType.java:24-205](), [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilderInstantiation.java:25-208]()

---

## Concrete Subtypes

### `ReflectedType<T>`

[Procyon.Reflection/src/main/java/com/strobel/reflection/Resolver.java:66-90]()

The primary concrete subtype for ordinary classes, interfaces, and enums. Wraps a `Class<?>` obtained from the JDK. Instances are built lazily by `Resolver` and populated with members (methods, fields, constructors, nested types) only on demand. The `complete()` method marks the type as fully resolved and freezes further modification.

### `ArrayType<T>`

[Procyon.Reflection/src/main/java/com/strobel/reflection/ArrayType.java:27-170]()

Represents array types. Holds a reference to `_elementType` (the component type). Its `getErasedClass()` uses `Array.newInstance()` to derive the actual `Class<T[]>` lazily. An `ArrayType` propagates `isGenericType()` from its element type, allowing `List<String>[]` to be modeled.

### `CompoundType<T>`

[Procyon.Reflection/src/main/java/com/strobel/reflection/CompoundType.java:24-44]()

Represents intersection bounds of the form `T extends Foo & Bar & Baz`. Holds a base class (`_baseType`) and a `TypeList` of explicit interfaces (`_interfaces`). Used in generic parameter bounds and in wildcard normalization. `isCompoundType()` returns `true`. The erased class is always the erased class of the base type.

### `WildcardType<T>`

Represents `? extends Foo` (extends wildcard) and `? super Foo` (super wildcard). Stores an upper bound (`_extendsBound`, defaults to `Object`) and lower bound (`_superBound`, defaults to `bottomType()`). An unbounded `?` has `extendsBound == Object` and `superBound == bottomType()`.

- `hasExtendsBound()` — true when `superBound == bottomType()`
- `hasSuperBound()` — true when `superBound != bottomType()`
- `isUnbounded()` — true when extends bound is `Object` and super bound is bottom

### `GenericParameter<T>`

Represents a type variable such as `T`, `E`, `K`. Stores the variable's name, declaring type or declaring method, position index, and upper bound. Created by `Resolver` when visiting `TypeVariable<?>` objects.

### `GenericType<T>`

Represents a fully parameterized generic type like `List<String>`. Holds a reference to the generic type definition and a `TypeBindings` that maps each parameter to its actual argument. Created and cached by `TypeCache.getGenericType()`.

### `CapturedType<T>`

Represents a captured wildcard argument per the JLS capture-conversion rules. Holds a reference back to the original `WildcardType` (`getWildcard()`). Used internally by `Helper.capture()` to implement the subtype checks that require capture conversion.

### `TypeBuilderInstantiation<T>`

[Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilderInstantiation.java:25-51]()

A parameterized view of an in-progress `TypeBuilder`. Used when a `TypeBuilder` for a generic type needs to reference itself or other in-progress types with specific type arguments before `createType()` is called. Member queries throw until the type is created.

### `PrimitiveType<T>` and singletons

Primitive types (boolean, byte, char, short, int, long, float, double, void) are exposed via `PrimitiveTypes` constants. `BottomType` and `NullType` are used as sentinel values in bounds and assignability checks.

---

## `TypeBindings`

`TypeBindings` maps a list of `GenericParameter` instances (the formal parameters) to a parallel list of `Type<?>` instances (the actual arguments).

| Scenario | Factory method |
|---|---|
| Unbound (definition form) | `TypeBindings.createUnbound(TypeList parameters)` |
| Bound (instance form) | `TypeBindings.create(TypeList parameters, TypeList arguments)` |
| Empty | `TypeBindings.empty()` |

Key methods:

| Method | Returns |
|---|---|
| `getGenericParameters()` | The formal parameter `TypeList` |
| `getBoundTypes()` | The actual argument `TypeList` |
| `hasBoundParameters()` | `true` if any argument differs from its parameter |
| `isEmpty()` | `true` if no bindings at all |
| `size()` | Number of entries |

`Type.isGenericType()` returns true when `getTypeBindings().isEmpty()` is false. `Type.isGenericTypeDefinition()` further requires `!hasBoundParameters()`.

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java:155-170](), [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilderInstantiation.java:29-51]()

---

## The `Resolver` Class

[Procyon.Reflection/src/main/java/com/strobel/reflection/Resolver.java:40-731]()

`Resolver` is the bridge from `java.lang.reflect` to `Type<T>`. It uses a recursive visitor pattern over the five `java.lang.reflect.Type` subtypes.

**Diagram: `Resolver` dispatch logic**

```mermaid
flowchart TD
    A["java.lang.reflect.Type"]
    B["Class<?>"]
    C["ParameterizedType"]
    D["GenericArrayType"]
    E["java.lang.reflect.WildcardType"]
    F["TypeVariable<?>"]

    A --> B & C & D & E & F

    B --> RB["visitClass()\nCreates ReflectedType\nResolves superclass, interfaces,\ntype parameters, nested types"]
    C --> RC["visitParameterizedType()\nResolves raw type + args\nCalls makeGenericType()"]
    D --> RD["visitGenericArrayType()\nResolves component type\nCalls makeArrayType()"]
    E --> RE["visitWildcardType()\nResolves upper and lower bounds\nCreates WildcardType or CompoundType"]
    F --> RF["visitTypeVariable()\nLooks up GenericParameter\nin Frame chain"]
```

### `Resolver.Frame`

[Procyon.Reflection/src/main/java/com/strobel/reflection/Resolver.java:52-403]()

`Frame` is an inner class that represents the resolution context at a given class scope. Frames are stacked during recursive resolution to allow type variables in enclosing scopes to be found when resolving nested types.

A frame holds:
- `_type` — the `ReflectedType<?>` being built
- `_typeElement` — the original `java.lang.reflect.Type`
- `_elementTypeMap` — shared across frames: maps resolved `java.lang.reflect.Type` instances to their `Type<?>` results
- `_methods` — stack of currently-being-resolved `ReflectedMethod` instances

The `resolveType(java.lang.reflect.Type)` method first checks `_elementTypeMap`, then falls through to `Type.CACHE`, and finally delegates to the visitor.

### Member resolution

`Resolver.resolveMembers(ReflectedType, flags)` is called lazily when a member query is first made on a type. The `flags` bitfield controls which categories to resolve:

| Flag constant | Members resolved |
|---|---|
| `FLAG_RESOLVE_METHODS` | All declared methods |
| `FLAG_RESOLVE_FIELDS` | All declared fields |
| `FLAG_RESOLVE_CONSTRUCTORS` | All declared constructors |
| `FLAG_RESOLVE_NESTED_TYPES` | All declared nested types |

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/Resolver.java:40-50](), [Procyon.Reflection/src/main/java/com/strobel/reflection/Resolver.java:409-770]()

---

## `TypeCache`

[Procyon.Reflection/src/main/java/com/strobel/reflection/TypeCache.java:27-207]()

`TypeCache` is the singleton instance deduplication store. It is held as `Type.CACHE` (a package-private static field on `Type`). Its role is to ensure that equal types are identical objects.

### Storage structure

| Field | Key | Value |
|---|---|---|
| `_map` | `Key(internalName + TypeList args)` | Any `Type<?>` |
| `_definitionMap` | `String` (internal name) | Definition or erased type |
| `_arrayMap` | `Type<?>` (element type) | `Type<T[]>` |

### `TypeCache.Key`

[Procyon.Reflection/src/main/java/com/strobel/reflection/TypeCache.java:130-206]()

A composite key of:
- `descriptor` — the JVM internal name of the type definition (e.g., `java/util/List`)
- `typeArguments` — the `TypeList` of actual type arguments

Two keys are equal when their descriptor strings match and their type argument lists are element-wise equal.

### Key operations

| Method | Description |
|---|---|
| `find(Key)` | Exact lookup by key |
| `find(Class<T>)` | Lookup by erased class |
| `add(Type<?>)` | Registers a type; arrays and wildcards are skipped |
| `getArrayType(Type<T>)` | Returns or creates the array type |
| `getGenericType(Type<T>, TypeList)` | Returns or creates a `GenericType` |

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/TypeCache.java:27-128]()

---

## The `Helper` Class

[Procyon.Reflection/src/main/java/com/strobel/reflection/Helper.java:41-900+]()

`Helper` is a package-private utility class containing all the type relation algorithms. It is not intended for direct use outside the `com.strobel.reflection` package.

**Diagram: `Helper` method relationships**

```mermaid
graph TD
    isAssignableFrom["Type.isAssignableFrom(type)\n(public API)"]
    isSubTypeOf["Type.isSubTypeOf(type)\n(public API)"]

    isAssignable["Helper.isAssignable(src, tgt)"]
    isConvertible["Helper.isConvertible(src, tgt)"]
    isSubtype["Helper.isSubtype(t, p, capture)"]
    isSubtypeUnchecked["Helper.isSubtypeUnchecked(t, s)"]
    IsSubtypeRelation["IsSubtypeRelation visitor"]
    capture["Helper.capture(t)"]
    asSuper["Helper.asSuper(type, other)\nAsSuperVisitor"]
    AsSuperVisitor["AsSuperVisitor"]
    erasure["Helper.erasure(t)\nErasureVisitor"]

    isAssignableFrom --> isAssignable
    isSubTypeOf --> isSubtype
    isAssignable --> isConvertible
    isConvertible --> isSubtype
    isSubtype --> capture
    isSubtype --> IsSubtypeRelation
    isSubtypeUnchecked --> isSubtype
    isSubtypeUnchecked --> asSuper
    asSuper --> AsSuperVisitor
    isAssignable --> erasure
```

### Subtype and assignability

| Method | Description |
|---|---|
| `isSubtype(t, p)` | Full subtype check including capture conversion |
| `isSubtypeNoCapture(t, p)` | Subtype without capture conversion |
| `isSubtypeUnchecked(t, s)` | Unchecked subtype (ignores generic arguments) |
| `isAssignable(src, tgt)` | Assignment compatibility (handles primitives and boxing) |
| `isConvertible(src, tgt)` | Conversion compatibility including widening primitives |
| `isSameType(t, p)` | Structural identity via `IsSameTypeRelation` visitor |
| `isSuperType(type, other)` | True if `other` is a subtype of `type` |

### Capture conversion

`Helper.capture(t)` implements the JLS §5.1.10 capture conversion. It:
1. Checks if the type has any wildcard type arguments.
2. Calls `freshTypeVariables()` to replace wildcards with fresh `CapturedType` instances.
3. Propagates upper bounds from the corresponding formal parameters.
4. Returns the capture-converted type, or the original if no wildcards were present.

### Type transformation

| Method | Description |
|---|---|
| `erasure(t)` | Erases generic information; delegates to `ErasureVisitor` |
| `erasureRecursive(t)` | Recursively erases type arguments as well |
| `substitute(type, params, args)` | Applies a substitution via `SubstitutingBinder` |
| `substitute(type, TypeBindings)` | Same, taking a `TypeBindings` directly |
| `asSuper(type, other)` | Finds the supertype of `type` that is a form of `other`, via `AsSuperVisitor` |
| `glb(t, p)` | Greatest lower bound of two types (used in wildcard bound computation) |
| `upperBound(t)` | Resolves the upper bound of a wildcard or generic parameter |
| `lowerBound(t)` | Resolves the lower bound |

### Visitor-based algorithms

`Helper` houses several inner visitor classes that use a `TypeVisitor<P, R>` pattern to walk the type graph:

| Inner visitor | Purpose |
|---|---|
| `IsSubtypeRelation` | Implements the core subtype relation |
| `IsSameTypeRelation` | Implements structural type equality |
| `AsSuperVisitor` | Finds the supertype projection |
| `ErasureVisitor` | Computes type erasure |
| `SubstitutingBinder` | Applies a `TypeBindings` substitution |
| `ContainsTypeRelation` | Implements the containment relation used by wildcard assignability |
| `UpperBoundVisitor` / `LowerBoundVisitor` | Extract bounds |
| `InterfacesVisitor` | Returns the transitive interface closure |

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/Helper.java:41-750]()

---

## Type Lookup Flow

**Diagram: End-to-end resolution from `Type.of(Class)` to a cached `Type<T>`**

```mermaid
sequenceDiagram
    participant Caller
    participant "Type.of(Class)" as TypeOf
    participant "Type.CACHE (TypeCache)" as Cache
    participant "Resolver" as Resolver
    participant "ReflectedType" as RT

    Caller->>TypeOf: Type.of(MyClass.class)
    TypeOf->>Cache: find(MyClass.class)
    alt found in cache
        Cache-->>TypeOf: cached Type<?>
    else not found
        TypeOf->>Resolver: resolve(MyClass)
        Resolver->>RT: new ReflectedType<>(MyClass)
        Resolver->>RT: setBaseType / setInterfaces / addGenericParameter
        Resolver->>RT: complete()
        Resolver->>Cache: CACHE.add(ReflectedType)
        Resolver-->>TypeOf: ReflectedType<MyClass>
    end
    TypeOf-->>Caller: Type<MyClass>
```

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java:76-92](), [Procyon.Reflection/src/main/java/com/strobel/reflection/Resolver.java:405-410](), [Procyon.Reflection/src/main/java/com/strobel/reflection/Resolver.java:428-597](), [Procyon.Reflection/src/main/java/com/strobel/reflection/TypeCache.java:80-128]()

---

## The `Types` Class

The `Types` class (in the same package) provides a set of pre-resolved `Type<?>` constants for frequently used standard library types. Examples include `Types.Object`, `Types.String`, `Types.List`, `Types.ArrayList`, `Types.HashMap`, `Types.Iterable`, `Types.Enum`, `Types.Class`, etc. These are resolved once at class-load time via `Type.of(...)` and are safe to compare with `==` since the cache guarantees identity for the same class.

`PrimitiveTypes` provides constants for the eight primitive types (`Boolean`, `Byte`, `Character`, `Short`, `Integer`, `Long`, `Float`, `Double`) and `Void`.

Sources: [Procyon.Reflection/src/test/java/com/strobel/reflection/TypeTests.java:63-80](), [Procyon.Reflection/src/test/java/com/strobel/reflection/ReflectionTests.java:29-43]()

---

## Assignability and Equivalence: Summary Table

| Query | API method | Underlying implementation |
|---|---|---|
| Is `A` a subtype of `B`? | `a.isSubTypeOf(b)` | `Helper.isSubtype(a, b)` |
| Can a value of type `A` be stored in `B`? | `b.isAssignableFrom(a)` | `Helper.isAssignable(a, b)` |
| Are `A` and `B` the same type structurally? | `a.isEquivalentTo(b)` | `Type.isEquivalentTo` + `Helper.isSameType` |
| What is the erasure of `A`? | `a.getErasedType()` | `Helper.erasure(a)` |
| Capture-convert `A`? | (internal) | `Helper.capture(a)` |
| Substitute type args in `T` using `bindings`? | (internal) | `Helper.substitute(t, bindings)` |

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java:504-536](), [Procyon.Reflection/src/main/java/com/strobel/reflection/Helper.java:175-223](), [Procyon.Reflection/src/test/java/com/strobel/reflection/TypeTests.java:117-260]()

---

# Page: Dynamic Type Generation

# Dynamic Type Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Procyon.Core/src/main/java/com/strobel/core/HashUtilities.java](Procyon.Core/src/main/java/com/strobel/core/HashUtilities.java)
- [Procyon.Expressions/src/main/java/com/strobel/expressions/CustomDelegateTypeCache.java](Procyon.Expressions/src/main/java/com/strobel/expressions/CustomDelegateTypeCache.java)
- [Procyon.Expressions/src/main/java/com/strobel/expressions/ExpressionContext.java](Procyon.Expressions/src/main/java/com/strobel/expressions/ExpressionContext.java)
- [Procyon.Expressions/src/test/java/com/strobel/expressions/AbstractExpressionTest.java](Procyon.Expressions/src/test/java/com/strobel/expressions/AbstractExpressionTest.java)
- [Procyon.Expressions/src/test/java/com/strobel/expressions/CallTests.java](Procyon.Expressions/src/test/java/com/strobel/expressions/CallTests.java)
- [Procyon.Expressions/src/test/java/com/strobel/expressions/ConvertTests.java](Procyon.Expressions/src/test/java/com/strobel/expressions/ConvertTests.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/ArrayType.java](Procyon.Reflection/src/main/java/com/strobel/reflection/ArrayType.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/CompoundType.java](Procyon.Reflection/src/main/java/com/strobel/reflection/CompoundType.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/Helper.java](Procyon.Reflection/src/main/java/com/strobel/reflection/Helper.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/Resolver.java](Procyon.Reflection/src/main/java/com/strobel/reflection/Resolver.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java](Procyon.Reflection/src/main/java/com/strobel/reflection/Type.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/TypeCache.java](Procyon.Reflection/src/main/java/com/strobel/reflection/TypeCache.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/Error.java](Procyon.Reflection/src/main/java/com/strobel/reflection/emit/Error.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/GenericParameterBuilder.java](Procyon.Reflection/src/main/java/com/strobel/reflection/emit/GenericParameterBuilder.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilder.java](Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilder.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilderInstantiation.java](Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilderInstantiation.java)
- [Procyon.Reflection/src/main/java/generated/PackageAccess.java](Procyon.Reflection/src/main/java/generated/PackageAccess.java)
- [Procyon.Reflection/src/test/java/com/strobel/reflection/ReflectionTests.java](Procyon.Reflection/src/test/java/com/strobel/reflection/ReflectionTests.java)
- [Procyon.Reflection/src/test/java/com/strobel/reflection/TypeTests.java](Procyon.Reflection/src/test/java/com/strobel/reflection/TypeTests.java)
- [Procyon.Reflection/src/test/java/com/strobel/reflection/emit/TypeBuilderTests.java](Procyon.Reflection/src/test/java/com/strobel/reflection/emit/TypeBuilderTests.java)

</details>



This page documents the runtime bytecode generation subsystem located in the `com.strobel.reflection.emit` package within `procyon-reflection`. It covers `TypeBuilder` and the builder types it aggregates, the `CodeGenerator` instruction emitter, the `MethodHandles.Lookup` package-access resolution mechanism, `TypeBuilderInstantiation` for generic instantiation of in-progress types, and the `ExpressionContext` thread-local. For background on the type system that these builders integrate with, see [4.1](#4.1). For how the Expressions framework drives `TypeBuilder` to compile lambda expressions, see [5.2](#5.2).

---

## Overview

The `emit` package allows programs to define new JVM classes at runtime entirely through Java API calls, with full support for generics, annotations, bridge methods, and custom bytecode. The primary entry point is `TypeBuilder<T>`, which accumulates a class definition incrementally and emits a `.class` file in memory when `createType()` is called.

The bytecode generation output flows directly into the JVM via `MethodHandles.Lookup.defineClass()`, making the new type available to the classloader of the package from which the `Lookup` was obtained.

---

## TypeBuilder Lifecycle

A `TypeBuilder` passes through two distinct phases: a **mutable definition phase** and a **frozen post-creation phase**.

**TypeBuilder phase diagram**

```mermaid
stateDiagram-v2
    [*] --> "Definition Phase": "new TypeBuilder(...)"
    "Definition Phase" --> "Definition Phase": "defineMethod / defineField / defineConstructor"
    "Definition Phase" --> "Definition Phase": "defineGenericParameters / setBaseType / setInterfaces"
    "Definition Phase" --> "Definition Phase": "addCustomAnnotation"
    "Definition Phase" --> "Post-Creation Phase": "createType()"
    "Post-Creation Phase" --> "Post-Creation Phase": "member queries delegated to _generatedType"
```

During the definition phase all `verifyNotCreated()` guards are active; attempting to add members after `createType()` throws an `IllegalStateException`. Conversely, querying members (via `getMethods()`, `getField()`, etc.) before creation throws because `_generatedType` is null.

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilder.java:482-503]()

---

## Builder Classes

### Class Relationships

**Builder class relationships**

```mermaid
classDiagram
    class TypeBuilder~T~ {
        +constantPool: ConstantPool
        +constructorBuilders: ArrayList~ConstructorBuilder~
        +methodBuilders: ArrayList~MethodBuilder~
        +fieldBuilders: ArrayList~FieldBuilder~
        +genericParameterBuilders: ArrayList~GenericParameterBuilder~
        +methodOverrides: ArrayList~MethodOverride~
        +createType() Type~T~
        +defineMethod(...) MethodBuilder
        +defineConstructor(...) ConstructorBuilder
        +defineField(...) FieldBuilder
        +defineGenericParameters(String...) GenericParameterBuilder[]
        +addCustomAnnotation(AnnotationBuilder)
        +defineDefaultConstructor() ConstructorBuilder
        +defineMethodOverride(MethodBuilder, MethodInfo)
        +isBridgeMethodNeeded(MethodInfo, MethodBuilder) bool
    }
    class MethodBuilder {
        +getCodeGenerator() CodeGenerator
        +defineGenericParameters(String...) GenericParameterBuilder[]
        +defineParameter(int, String) ParameterBuilder
        +setReturnType(Type)
        +setParameters(TypeList)
        +findOverriddenMethod() MethodInfo
    }
    class ConstructorBuilder {
        +getCodeGenerator() CodeGenerator
    }
    class FieldBuilder {
        +setConstantValue(Object)
    }
    class GenericParameterBuilder~T~ {
        +typeBuilder: TypeBuilder~T~
        +setBaseTypeConstraint(Type)
        +setInterfaceConstraints(TypeList)
    }
    class AnnotationBuilder~A~ {
        +getAnnotation() A
        +getAnnotationType() Type~A~
    }
    class CodeGenerator {
        +emit(OpCode, ...)
        +emitLoadArgument(int)
        +emitReturn(Type)
        +emitThis()
        +call(OpCode, MethodInfo)
        +emitConstant(Object)
        +emitInteger(int)
        +emitNewArray(Type)
        +emitNewObject(ConstructorInfo)
        +emitStoreElement(Type)
        +dup()
    }
    TypeBuilder~T~ --> MethodBuilder : "creates"
    TypeBuilder~T~ --> ConstructorBuilder : "creates"
    TypeBuilder~T~ --> FieldBuilder : "creates"
    TypeBuilder~T~ --> GenericParameterBuilder~T~ : "creates"
    TypeBuilder~T~ --> AnnotationBuilder : "holds"
    MethodBuilder --> CodeGenerator : "provides"
    ConstructorBuilder --> CodeGenerator : "provides"
    GenericParameterBuilder~T~ --> TypeBuilder~T~ : "delegates to typeBuilder"
```

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilder.java:49-90](), [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/GenericParameterBuilder.java:26-32]()

---

### TypeBuilder Constructors

`TypeBuilder` has several public constructors. The most important parameter is the `MethodHandles.Lookup` argument (`packageAccess`), which controls which classloader will own the generated type and which package it logically belongs to.

| Constructor signature | When to use |
|---|---|
| `TypeBuilder(String name, int modifiers)` | Automatically resolves package access from caller |
| `TypeBuilder(String name, int modifiers, MethodHandles.Lookup packageAccess)` | Explicit package, defaults to `Object` base |
| `TypeBuilder(String name, int modifiers, Type<?> baseType, TypeList interfaces)` | Full hierarchy, auto-resolved package |
| `TypeBuilder(String name, int modifiers, Type<?> baseType, TypeList interfaces, MethodHandles.Lookup packageAccess)` | Full control |

The `name` parameter sets the fully-qualified class name. The package is derived from the `Lookup`'s declaring class; if no explicit `Lookup` is given, the package is resolved automatically (see *Package Access Resolution* below).

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilder.java:92-175]()

---

### MethodBuilder

Obtained by calling `typeBuilder.defineMethod(name, modifiers, returnType, parameterTypes)`. Key operations:

- `getCodeGenerator()` – returns a `CodeGenerator` and permanently locks the method signature; calling any setter after this throws `cannotModifyMethodAfterCallingGetGenerator()`.
- `defineGenericParameters(String... names)` – turns the method into a generic method. Returns `GenericParameterBuilder[]` that can be used as return/parameter types.
- `defineParameter(int index, String name)` – assigns a debug name to a parameter slot.
- `setReturnType(Type)` / `setParameters(TypeList)` – may only be called before `getCodeGenerator()`.

If the method overrides an inherited method that erases to a different signature, a JVM bridge method is required. `TypeBuilder.isBridgeMethodNeeded(MethodInfo overridden, MethodBuilder override)` is the static predicate that decides this; it is also called internally during `createType()`.

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilder.java:947-1000](), [Procyon.Reflection/src/test/java/com/strobel/reflection/emit/TypeBuilderTests.java:101-161]()

---

### FieldBuilder

Obtained via `typeBuilder.defineField(name, type, modifiers)`. Fields can be modified (e.g. assigned a constant initializer value) until the declaring type is created. After `createType()`, `verifyNotCreated()` throws on any setter.

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/Error.java:468-470]()

---

### AnnotationBuilder

`AnnotationBuilder<A>` represents an annotation to be applied to a type or method. It is created via the static factory:

```
AnnotationBuilder.create(Type<A> annotationType, MethodList attributes, ReadOnlyList<Object> values)
```

After construction, `getAnnotation()` synthesizes a Java `Annotation` proxy that can be compared to the real annotation that ends up on the generated class. Annotations are attached to a `TypeBuilder` with `addCustomAnnotation(AnnotationBuilder)`. Each annotation type may only be applied once; a duplicate throws `IllegalArgumentException`.

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilder.java:764-787](), [Procyon.Reflection/src/test/java/com/strobel/reflection/emit/TypeBuilderTests.java:67-99]()

---

## CodeGenerator and Bytecode Emission

`CodeGenerator` is the low-level bytecode stream for a single method or constructor body. It is retrieved once from `MethodBuilder.getCodeGenerator()` or `ConstructorBuilder.getCodeGenerator()`.

**CodeGenerator instruction categories**

| Category | Representative methods |
|---|---|
| Load/store | `emitLoadArgument(int)`, `emitThis()`, `emitLoadLocal(LocalBuilder)`, `emitStoreLocal(LocalBuilder)` |
| Constants | `emitConstant(Object)`, `emitInteger(int)`, `emitNull()` |
| Arithmetic | `emit(OpCode.IADD)`, `emit(OpCode.ISUB)`, etc. via raw `emit(OpCode)` |
| Invocation | `call(OpCode, MethodInfo)` — accepts `INVOKEVIRTUAL`, `INVOKESPECIAL`, `INVOKESTATIC`, `INVOKEINTERFACE`, `INVOKEDYNAMIC` |
| Object creation | `emitNewObject(ConstructorInfo)`, `emitNewArray(Type)` |
| Conversions | `emit(OpCode.CHECKCAST, Type)`, `emitConvert(Type, Type)` |
| Stack manipulation | `dup()`, `pop()` |
| Control flow | `emitGoto(Label)`, `emitBranch(OpCode, Label)`, `markLabel(Label)`, `defineLabel()` |
| Return | `emitReturn(Type)` |
| Arrays | `emitStoreElement(Type)`, `emitLoadElement(Type)` |
| Exception blocks | `beginExceptionBlock()`, `beginCatchBlock(Type)`, `endExceptionBlock()` |
| Locals | `declareLocal(Type)` → `LocalBuilder` |

The `OpCode` enum covers all JVM opcodes. `call()` automatically selects `INVOKEVIRTUAL`, `INVOKESPECIAL`, or `INVOKEINTERFACE` based on the method's declaring type when called through the convenience overload.

Sources: [Procyon.Reflection/src/test/java/com/strobel/reflection/emit/TypeBuilderTests.java:78-99](), [Procyon.Reflection/src/test/java/com/strobel/reflection/emit/TypeBuilderTests.java:130-145]()

---

## Generic Type Support

### defineGenericParameters

Both `TypeBuilder` and `MethodBuilder` expose `defineGenericParameters(String... names)`, which returns a `GenericParameterBuilder<?>[]`. Each `GenericParameterBuilder` is a thin proxy around its own internal `TypeBuilder` configured as a generic parameter. It:

- Returns `true` from `isGenericParameter()`
- Exposes `setBaseTypeConstraint(Type)` and `setInterfaceConstraints(TypeList)` to set bounds
- Can be used as a return type or parameter type in subsequent `defineMethod()` calls or as a type argument in `makeGenericType()`

Calling `defineGenericParameters()` twice on the same builder throws `defineGenericParametersAlreadyCalled()`.

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/GenericParameterBuilder.java:320-327](), [Procyon.Reflection/src/test/java/com/strobel/reflection/emit/TypeBuilderTests.java:55-65]()

---

### TypeBuilderInstantiation

When `makeGenericType(TypeList)` is called on a `TypeBuilder` that is a generic type definition (i.e., `defineGenericParameters` has been called but `createType()` has not yet been called), the result is a `TypeBuilderInstantiation<T>` rather than the normal `GenericType<T>`.

`TypeBuilderInstantiation` stores the original `TypeBuilder` definition (`_definition`) and a `TypeBindings` object mapping generic parameters to their arguments. It is used as a base type or interface type in other `TypeBuilder`s while the definition is still open.

**TypeBuilderInstantiation – generic instantiation flow**

```mermaid
flowchart TD
    TB["TypeBuilder&lt;T&gt;\n(isGenericTypeDefinition=true)"]
    MG["makeGenericType(TypeList)"]
    TBI["TypeBuilderInstantiation&lt;T&gt;\n(_definition=TypeBuilder, _typeBindings=...)"]
    RT["RuntimeType / GenericType\n(after createType())"]

    TB --> MG
    MG -->|"before createType()"| TBI
    MG -->|"after createType()"| RT
    TBI -->|"isEquivalentTo()"| RT
```

`TypeBuilderInstantiation` delegates `getBaseType()` and `getExplicitInterfaces()` to the definition's corresponding fields, applying `substitute()` to recursively replace any nested `TypeBuilderInstantiation` or `GenericParameterBuilder` references with the actual bound type arguments.

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilderInstantiation.java:25-208](), [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilder.java:884-890]()

---

## Package Access Resolution

JVM security requires that a new class be defined within a specific classloader and package. `TypeBuilder` uses `MethodHandles.Lookup` as the token that grants permission to define a class in a given package.

### Resolution Algorithm

`TypeBuilder.resolvePackageAccess(MethodHandles.Lookup explicitValue)` runs the following search when no explicit `Lookup` is provided:

**Package access resolution flow**

```mermaid
flowchart TD
    A["resolvePackageAccess(null)"]
    B["tryResolvePackageAccessForClass(_baseType)\nwalk base-type hierarchy"]
    C{"Found\nPACKAGE_ACCESS\nor packageAccess?"}
    D["tryResolvePackageAccessForClass(callerType)\nwalk caller's declaring-type hierarchy"]
    E{"Found?"}
    F["defaultPackageAccess()\ngenerated.PackageAccess.defaultPackage()"]
    G["Use resolved Lookup"]

    A --> B
    B --> C
    C -->|"yes"| G
    C -->|"no"| D
    D --> E
    E -->|"yes"| G
    E -->|"no"| F
    F --> G
```

`findPackageAccessDeclaration()` looks for:
1. A `public static` field named `PACKAGE_ACCESS` or `packageAccess` of type `MethodHandles.Lookup`
2. A `public static` no-argument method named `packageAccess` returning `MethodHandles.Lookup`

These are searched on the current type, then walk up the inheritance or enclosing-type chain.

If no such member is found anywhere, the fallback is `generated.PackageAccess.defaultPackage()`, which lives in the `generated` package and provides a lookup in that package's context.

If `MethodHandles.publicLookup()` is the resolved value (lacking package access), `TypeBuilder` throws `packageAccessRequired()`.

### Convention for declaring package access

The conventional way to grant package access to a `TypeBuilder` is to declare a public static field in your class:

```java
public static final MethodHandles.Lookup PACKAGE_ACCESS = MethodHandles.lookup();
```

This is exactly what `TypeBuilderTests` does at [Procyon.Reflection/src/test/java/com/strobel/reflection/emit/TypeBuilderTests.java:40]().

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilder.java:312-403](), [Procyon.Reflection/src/main/java/generated/PackageAccess.java:1-13]()

---

## ExpressionContext Thread-Local

`ExpressionContext` is a thread-local stack of `MethodHandles.Lookup` instances that the Expressions framework uses to determine which package a generated type (delegate, lambda implementation) should be defined in. It is located in `com.strobel.expressions`.

### Structure

```mermaid
flowchart LR
    subgraph "Thread-local stack"
        DEFAULT["DEFAULT\n(generated.PackageAccess.defaultPackage())"]
        USER["user-pushed ExpressionContext\n(caller's Lookup)"]
    end
    EC["ExpressionContext.current()"]
    LC["LambdaCompiler\n(reads packageAccess())"]

    USER --> EC
    EC --> LC
    DEFAULT -.->|"fallback if stack is empty"| EC
```

Key API:

| Method | Description |
|---|---|
| `ExpressionContext.create(Lookup)` | Creates a new context without pushing it |
| `ExpressionContext.push(Lookup)` | Creates and immediately pushes onto the thread stack |
| `context.push()` | Pushes an already-created context |
| `context.pop()` | Removes from the stack |
| `context.close()` | Alias for `pop()`; supports try-with-resources |
| `ExpressionContext.current()` | Returns the top of the thread-local stack |
| `ExpressionContext.defaultContext()` | Returns the static default instance |

The `DEFAULT` sentinel is always at the bottom of every thread's stack; `current()` never returns `null`.

Test infrastructure pushes a caller-site lookup at test setup and pops it at teardown, illustrated in `AbstractExpressionTest.setUp()` / `tearDown()` at [Procyon.Expressions/src/test/java/com/strobel/expressions/AbstractExpressionTest.java:88-105]().

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/ExpressionContext.java:25-86]()

---

## createType() Internals

Calling `createType()` is the point of no return. Internally it:

1. Validates all method bodies are non-empty for non-abstract, non-native methods.
2. For each registered `MethodOverride`, determines via `isBridgeMethodNeeded()` whether a synthetic bridge method must be added.
3. Writes the constant pool, class header, field table, method table, and attribute tables (including `Signature` attributes for generic types) to a `ByteArrayOutputStream`.
4. Calls `MethodHandles.Lookup.defineClass(byte[])` (or the `Unsafe`-based fallback on older JVMs) to load the class.
5. Wraps the resulting `Class<T>` in a `RuntimeType<T>` and stores it as `_generatedType`.
6. Sets `_hasBeenCreated = true`, transitioning all member queries to delegate through `_generatedType`.

An optional `OutputStream` overload (`createType(OutputStream)`) writes the bytecode to a stream simultaneously, useful for debugging. The system properties below also support debug output:

| System property | Effect |
|---|---|
| `com.strobel.reflection.emit.TypeBuilder.DumpGeneratedClasses` | Write `.class` files to disk |
| `com.strobel.reflection.emit.TypeBuilder.GeneratedClassOutputPath` | Directory for dumped files |
| `com.strobel.reflection.emit.TypeBuilder.VerifyGeneratedClasses` | Run bytecode verifier after generation |

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilder.java:54-57](), [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilder.java:896-921]()

---

## CustomDelegateTypeCache

`CustomDelegateTypeCache` in `procyon-expressions` illustrates a real-world use of `TypeBuilder`: it generates functional interface types (delegates) on demand, keyed by return type and parameter type signatures.

**CustomDelegateTypeCache generation flow**

```mermaid
flowchart TD
    REQ["get(returnType, parameterTypes)"]
    CACHE{"CacheKey\nin TypeCache?"}
    CREATE["createDelegateType(returnType, parameterTypes)"]
    TB["new TypeBuilder\n(PUBLIC | ABSTRACT | INTERFACE)"]
    GP["defineGenericParameters(String...)\nfor non-primitive types"]
    DM["defineMethod('invoke', PUBLIC | ABSTRACT,\ngenericReturnType, genericParamTypes)"]
    CT["typeBuilder.createType()"]
    BIND["makeGenericType(actualTypeArgs)\nif generic parameters present"]
    RET["return Type<?>"]

    REQ --> CACHE
    CACHE -->|"hit"| BIND
    CACHE -->|"miss"| CREATE
    CREATE --> TB
    TB --> GP
    GP --> DM
    DM --> CT
    CT --> BIND
    BIND --> RET
```

Non-primitive types are replaced with generic parameters (`T0`, `T1`, ...) so that a single generated interface can be reused for different object-typed signatures. Primitive types remain as-is since they cannot be type arguments in Java. The interface has a single abstract method named `invoke`.

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/CustomDelegateTypeCache.java:105-180]()

---

## Error Constraints Summary

The `Error` class documents every invariant enforced by the builder system:

| Condition | Exception message |
|---|---|
| Adding members after `createType()` | `"Operation cannot be performed after createType() has been called."` |
| Querying members before `createType()` | `"Operation cannot be performed until createType() has been called."` |
| Calling setters after `getCodeGenerator()` | `"Method cannot be modified after calling getCodeGenerator()."` |
| Defining generic parameters twice | `"Generic parameters have already been defined."` |
| Abstract method on non-abstract class | `"Abstract method declared on non-abstract class."` |
| Non-abstract method with empty body | `"Method '...' on type '...' has an empty body."` |
| Base type is an interface | `"Base type cannot be an interface."` |
| Using `publicLookup()` | `"A MethodHandles.Lookup instance with package access is required..."` |
| Non-interface passed to `setInterfaces` | `"Type ... is not an interface."` |

Sources: [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/Error.java:34-471]()

---

# Page: Expressions Framework

# Expressions Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.idea/.name](.idea/.name)
- [.idea/inspectionProfiles/Project_Default.xml](.idea/inspectionProfiles/Project_Default.xml)
- [Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java](Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java)
- [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java](Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java)
- [Procyon.Expressions/src/main/java/com/strobel/expressions/UnaryExpression.java](Procyon.Expressions/src/main/java/com/strobel/expressions/UnaryExpression.java)
- [Procyon.Expressions/src/test/java/com/strobel/expressions/BinaryExpressionTests.java](Procyon.Expressions/src/test/java/com/strobel/expressions/BinaryExpressionTests.java)
- [Procyon.Expressions/src/test/java/com/strobel/expressions/UnaryExpressionTests.java](Procyon.Expressions/src/test/java/com/strobel/expressions/UnaryExpressionTests.java)
- [README.md](README.md)

</details>



This page introduces `procyon-expressions`: what it is, its design origin, and how its major components fit together. Detailed API reference for the expression node types is in [Expression Tree API](#5.1), and the compilation pipeline is documented in [Lambda Compilation](#5.2). For the `TypeBuilder` and `MethodBuilder` types that the compiler emits against, see [Dynamic Type Generation](#4.2).

---

## Overview

`procyon-expressions` provides a declarative API for constructing code as data. Rather than emitting bytecode instructions directly through a `CodeGenerator`, you build a tree of `Expression` nodes that describe the computation. The tree can then be compiled into an executable `Delegate<T>`, or injected into an existing `MethodBuilder`.

The design is a direct port of `System.Linq.Expressions` from .NET's Dynamic Language Runtime (DLR), minus dynamic callsite support, and with relaxed rules around type conversions. It depends on both `procyon-core` and `procyon-reflection`.

**Typical use pattern:**

1. Build a tree of `Expression` nodes using static factory methods on `Expression`.
2. Wrap the body in a `LambdaExpression<T>` (where `T` is a functional interface).
3. Call `lambda.compile()` or `lambda.compileHandle()` to get an executable result.

```java
// From README.md example
LambdaExpression<Runnable> runnable = lambda(
    Type.of(Runnable.class),
    forEach(item, items, call(...))
);
Runnable delegate = runnable.compile();
delegate.run();
```

Sources: [README.md:47-109]()

---

## Module Position

**Module diagram** showing `procyon-expressions` and its dependencies:

```mermaid
graph TD
    C["procyon-core"]
    R["procyon-reflection\nType, TypeBuilder, MethodBuilder, CodeGenerator"]
    E["procyon-expressions\nExpression, LambdaExpression, LambdaCompiler, Delegate"]

    C --> R
    C --> E
    R --> E
```

`procyon-expressions` depends on `procyon-reflection` for:
- `Type<T>` — the type representation used on every `Expression` node
- `TypeBuilder` / `MethodBuilder` — used by `LambdaCompiler` to generate a class at runtime
- `CodeGenerator` — the bytecode emitter driven by `LambdaCompiler`
- `MethodInfo`, `FieldInfo`, `ConstructorInfo` — referenced in call, field, and `new` nodes

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:1-50](), [README.md:47-56]()

---

## Key Classes

The following table lists every significant class in the `com.strobel.expressions` package and its role.

| Class / Interface | Role |
|---|---|
| `Expression` | Abstract base for all expression nodes; hosts all static factory methods |
| `ExpressionType` | Enum identifying the operation kind of a node (`Add`, `Call`, `Lambda`, `Try`, …) |
| `LambdaExpression<T>` | Top-level node representing a closure; produced by `Expression.lambda(…)` |
| `UnaryExpression` | Wraps a single operand; covers negation, conversion, increment, is-null, etc. |
| `BinaryExpression` | Wraps two operands; covers arithmetic, comparison, assignment, array index, etc. |
| `ConstantExpression` | Holds a literal value or a reference to a captured object |
| `ParameterExpression` | Represents a variable or lambda parameter |
| `BlockExpression` | Sequence of expressions with optional local variable declarations |
| `ConditionalExpression` | Ternary conditional (`if/then/else`) |
| `LoopExpression` | Infinite loop with optional break and continue labels |
| `ForEachExpression` | High-level for-each reducible to a `LoopExpression` |
| `ForExpression` | High-level for-loop reducible to a `LoopExpression` |
| `TryExpression` | try/catch/finally block |
| `CatchBlock` | Catch clause attached to a `TryExpression` |
| `GotoExpression` | Goto, break, continue, or return transfer |
| `LabelExpression` | A reachable label target within a body |
| `MemberExpression` | Field read; produced by `Expression.field(…)` |
| `MethodCallExpression` | Method invocation; produced by `Expression.call(…)` |
| `NewExpression` | Constructor invocation |
| `NewArrayExpression` | Array creation (`newArrayInit` / `newArrayBounds`) |
| `LambdaCompiler` | Translates a `LambdaExpression` into JVM bytecode via reflection's `TypeBuilder` |
| `AnalyzedTree` | Output of the analysis phase; maps lambda nodes to `CompilerScope` and `BoundConstants` |
| `StackSpiller` | Rewrites expression trees to ensure exception-handler entry points have empty stacks |
| `VariableBinder` | Resolves all variable references; assigns each to a `CompilerScope` |
| `BoundConstants` | Tracks constants too complex to inline; emits them into a `Closure` field |
| `CompilerScope` | Maps `ParameterExpression` nodes to JVM locals or closure slots during emission |
| `Delegate<T>` | Returned by `compile()`; holds the generated object instance and its method |
| `ExpressionVisitor` | Visitor base class for tree traversal and rewriting |

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:44-170](), [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:41-103](), [Procyon.Expressions/src/main/java/com/strobel/expressions/UnaryExpression.java:27-86]()

---

## Expression Node Taxonomy

**Node type categories** drawn from `ExpressionType` and the dispatch switch in `LambdaCompiler.emitExpression`:

```mermaid
graph TD
    E["Expression (abstract)"]

    E --> LEAF["Leaf nodes"]
    E --> UNARY["UnaryExpression"]
    E --> BINARY["BinaryExpression"]
    E --> CTRL["Control flow"]
    E --> OBJ["Object/array"]
    E --> LAMBDA["LambdaExpression"]

    LEAF --> C1["ConstantExpression\n(Constant)"]
    LEAF --> C2["ParameterExpression\n(Parameter)"]
    LEAF --> C3["DefaultValueExpression\n(DefaultValue)"]

    UNARY --> U1["Negate, Not, OnesComplement\nIsTrue, IsFalse, IsNull, IsNotNull"]
    UNARY --> U2["Convert, ConvertChecked, Unbox"]
    UNARY --> U3["Increment, Decrement\nPreIncrementAssign, PostIncrementAssign\n(reducible)"]
    UNARY --> U4["ArrayLength, Throw"]

    BINARY --> B1["Add, Subtract, Multiply, Divide, Modulo"]
    BINARY --> B2["And, Or, ExclusiveOr\nLeftShift, RightShift, UnsignedRightShift"]
    BINARY --> B3["Equal, NotEqual, LessThan, GreaterThan\nReferenceEqual, InstanceOf"]
    BINARY --> B4["Assign, ArrayIndex, Coalesce"]

    CTRL --> CF1["BlockExpression (Block)"]
    CTRL --> CF2["ConditionalExpression (Conditional)"]
    CTRL --> CF3["LoopExpression (Loop)"]
    CTRL --> CF4["ForEachExpression, ForExpression (reducible)"]
    CTRL --> CF5["GotoExpression (Goto/Break/Continue/Return)"]
    CTRL --> CF6["LabelExpression (Label)"]
    CTRL --> CF7["TryExpression (Try)"]
    CTRL --> CF8["SwitchExpression (Switch)"]

    OBJ --> O1["NewExpression (New)"]
    OBJ --> O2["NewArrayExpression\n(NewArrayInit, NewArrayBounds)"]
    OBJ --> O3["MemberExpression (MemberAccess)"]
    OBJ --> O4["MethodCallExpression (Call)"]
    OBJ --> O5["ConcatExpression"]

    LAMBDA --> L1["Lambda (compiled or nested)"]
    LAMBDA --> L2["InvocationExpression (Invoke)"]
```

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:473-666](), [Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:169-760]()

---

## End-to-End Compilation Flow

**Compilation pipeline** from `LambdaExpression.compile()` to a running `Delegate<T>`:

```mermaid
flowchart TD
    LE["LambdaExpression&lt;T&gt;\n.compile()"]

    subgraph Analysis ["Analysis Phase (analyzeLambda)"]
        SS["StackSpiller.analyzeLambda(lambda)\nRewrites tree to empty stack at handler entries"]
        VB["VariableBinder.bind(analyzedLambda)\nBuilds CompilerScope tree + BoundConstants"]
        AT["AnalyzedTree\n(scopes map, constants map)"]
        SS --> VB --> AT
    end

    subgraph Emit ["Emission Phase (LambdaCompiler)"]
        TB["TypeBuilder\n(fresh generated class, implements T)"]
        MB["MethodBuilder\n(implements T's functional interface method)"]
        CG["CodeGenerator\n(emits JVM bytecode)"]
        ELB["emitLambdaBody()\ndispatches per ExpressionType"]
        TB --> MB --> CG
        ELB --> CG
    end

    subgraph Closure ["Closure (if needed)"]
        BC["BoundConstants.emitCacheConstants()\nStores complex constants as fields"]
        CF["Closure object\n(Object[] constants array)"]
        BC --> CF
    end

    subgraph Output ["Result"]
        CT["typeBuilder.createType()\nGenerates and loads the class"]
        DL["createDelegate(generatedClass)\nInstantiates + wraps in Delegate&lt;T&gt;"]
        D["Delegate&lt;T&gt;\n(instance + MethodInfo)"]
        CT --> DL --> D
    end

    LE --> Analysis
    Analysis --> Emit
    Emit --> Closure
    Emit --> Output
    Closure --> Output
```

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:278-331](), [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:352-362]()

---

## Integration with procyon-reflection

`LambdaCompiler` does not write bytecode directly to a file or byte array. Instead, it drives `procyon-reflection`'s code generation layer:

1. A `TypeBuilder` is created for a fresh class named after the lambda, implementing the target functional interface (`lambda.getType()`). [LambdaCompiler.java:65-71]()
2. A `MethodBuilder` is defined on that type, corresponding to the single abstract method of the interface. [LambdaCompiler.java:75-89]()
3. A `CodeGenerator` is obtained from the `MethodBuilder` and used throughout `emitExpression` to push opcodes. [LambdaCompiler.java:91]()
4. If captured constants are needed, `ensureClosure()` adds a constructor accepting a `Closure` argument and a field storing it. [LambdaCompiler.java:98-100]()
5. `typeBuilder.createType()` finalizes and loads the class via `MethodHandles.Lookup` package access provided by `ExpressionContext.current()`. [LambdaCompiler.java:296]()

An alternative entry point — `LambdaCompiler.compile(lambda, methodBuilder, debugInfoGenerator)` [LambdaCompiler.java:333-350]() — skips class generation entirely and emits the lambda body directly into a caller-supplied `MethodBuilder`. This path is used by `procyon-reflection`'s `ExpressionContext` to compile expression trees that are part of a type being constructed by a `TypeBuilder`.

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:62-103](), [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:333-350]()

---

## Reducible Nodes

Some node types are not directly emitted by `LambdaCompiler`. Instead they implement `canReduce() == true` and override `reduce()` to return a lower-level equivalent tree. The compiler calls `reduceAndCheck()` on these before emitting.

Examples:
- `ForEachExpression` reduces to a `LoopExpression` with iterator bookkeeping.
- `ForExpression` reduces to a `LoopExpression`.
- `UnaryExpression` with `PreIncrementAssign`, `PostIncrementAssign`, `PreDecrementAssign`, `PostDecrementAssign` reduces to a combination of `assign` and `Increment`/`Decrement` nodes. [UnaryExpression.java:74-103]()
- `UnaryExpression` with `UnaryPlus` and no custom method reduces to its operand directly. [UnaryExpression.java:91-93]()

Extension nodes (custom subclasses of `Expression` with `getNodeType() == ExpressionType.Extension`) must also be reduced before compilation; `LambdaCompiler` throws `Error.extensionNotReduced()` if one is encountered without being reduced first. [LambdaCompiler.java:668-670]()

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:74-130](), [Procyon.Expressions/src/main/java/com/strobel/expressions/UnaryExpression.java:74-171]()

---

## Sub-Pages

| Page | Content |
|---|---|
| [Expression Tree API (5.1)](#5.1) | `Expression` base class, `ExpressionType` enum, all factory methods, `UnaryExpression`, `BinaryExpression`, visitor pattern |
| [Lambda Compilation (5.2)](#5.2) | `LambdaCompiler` internals, `AnalyzedTree`, `StackSpiller`, `VariableBinder`, `BoundConstants`, `Closure`, `Delegate`, `CustomDelegateTypeCache` |

---

# Page: Expression Tree API

# Expression Tree API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java](Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java)
- [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java](Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java)
- [Procyon.Expressions/src/main/java/com/strobel/expressions/UnaryExpression.java](Procyon.Expressions/src/main/java/com/strobel/expressions/UnaryExpression.java)
- [Procyon.Expressions/src/test/java/com/strobel/expressions/BinaryExpressionTests.java](Procyon.Expressions/src/test/java/com/strobel/expressions/BinaryExpressionTests.java)
- [Procyon.Expressions/src/test/java/com/strobel/expressions/UnaryExpressionTests.java](Procyon.Expressions/src/test/java/com/strobel/expressions/UnaryExpressionTests.java)

</details>



This page documents the expression tree node model in `procyon-expressions`: the `Expression` abstract base class, the `ExpressionType` enum, all concrete node subtypes, and the factory methods used to construct trees. For information on how a completed `LambdaExpression` tree is compiled into an executable `Delegate`, see page [5.2](#5.2). For the `TypeBuilder` and `MethodBuilder` used during compilation, see page [4.2](#4.2).

---

## The `Expression` Base Class

Every node in an expression tree is a subclass of `Expression`, located at [Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:45-164](). The class is abstract; users always interact with one of its concrete subtypes.

Every `Expression` exposes two core properties:

| Method | Return type | Description |
|---|---|---|
| `getNodeType()` | `ExpressionType` | The kind of expression this node represents |
| `getType()` | `Type<?>` | The static Java type that this expression evaluates to |

Both methods throw by default and must be overridden by concrete subclasses. A third property supports reducible (compound) nodes:

| Method | Return type | Description |
|---|---|---|
| `canReduce()` | `boolean` | Whether the node can be simplified to a more primitive form |
| `reduce()` | `Expression` | Returns a simpler but semantically equivalent expression |
| `reduceAndCheck()` | `Expression` | Like `reduce()`, but validates the invariants of the result |
| `reduceExtensions()` | `Expression` | Reduces any `Extension` node recursively until a known type is reached |

Reducible nodes are used to implement compound constructs (`PreIncrementAssign`, `PostDecrementAssign`, etc.) in terms of simpler primitives at compile time. See [UnaryExpression.java:74-103]() for an example.

The visitor pattern is supported via `accept(ExpressionVisitor)`. Each concrete subclass overrides this to dispatch to the specific `visitXxx()` method on `ExpressionVisitor`.

A debug-readable representation is available from `getDebugView()`, which uses `DebugViewWriter`, and `toString()` which delegates to `ExpressionStringBuilder`.

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:45-164]()

---

## The `ExpressionType` Enum

`ExpressionType` is the discriminant for all nodes. The `LambdaCompiler` dispatches on it exhaustively in a large switch statement. The values fall into several functional categories:

**ExpressionType categories and representative members**

```mermaid
graph TD
    subgraph "Arithmetic"
        A1["Add"]
        A2["Subtract"]
        A3["Multiply"]
        A4["Divide"]
        A5["Modulo"]
        A6["Negate"]
        A7["UnaryPlus"]
        A8["Increment"]
        A9["Decrement"]
    end
    subgraph "Bitwise"
        B1["And"]
        B2["Or"]
        B3["ExclusiveOr"]
        B4["LeftShift"]
        B5["RightShift"]
        B6["UnsignedRightShift"]
        B7["OnesComplement"]
        B8["Not"]
    end
    subgraph "Comparison"
        C1["Equal"]
        C2["NotEqual"]
        C3["LessThan"]
        C4["LessThanOrEqual"]
        C5["GreaterThan"]
        C6["GreaterThanOrEqual"]
        C7["ReferenceEqual"]
        C8["ReferenceNotEqual"]
    end
    subgraph "Short-circuit / Null"
        D1["AndAlso"]
        D2["OrElse"]
        D3["Coalesce"]
        D4["IsNull"]
        D5["IsNotNull"]
    end
    subgraph "Type operations"
        E1["Convert"]
        E2["ConvertChecked"]
        E3["Unbox"]
        E4["InstanceOf"]
        E5["TypeEqual"]
        E6["IsTrue"]
        E7["IsFalse"]
    end
    subgraph "Compound assignment"
        F1["Assign"]
        F2["PreIncrementAssign"]
        F3["PostIncrementAssign"]
        F4["PreDecrementAssign"]
        F5["PostDecrementAssign"]
    end
    subgraph "Structural"
        G1["Block"]
        G2["Conditional"]
        G3["Loop"]
        G4["Switch"]
        G5["Try"]
        G6["Goto"]
        G7["Label"]
        G8["Lambda"]
        G9["Invoke"]
    end
    subgraph "Values"
        H1["Constant"]
        H2["Parameter"]
        H3["DefaultValue"]
        H4["MemberAccess"]
        H5["ArrayIndex"]
        H6["ArrayLength"]
    end
    subgraph "Allocation"
        I1["New"]
        I2["NewArrayInit"]
        I3["NewArrayBounds"]
    end
    subgraph "Invocation"
        J1["Call"]
        J2["RuntimeVariables"]
    end
    subgraph "Misc"
        K1["Throw"]
        K2["Extension"]
    end
```

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:473-661]()

---

## Class Hierarchy

The following diagram shows the concrete subclasses of `Expression` and how they map to the node categories above.

**Expression class hierarchy**

```mermaid
classDiagram
    class Expression {
        +getNodeType() ExpressionType
        +getType() Type
        +canReduce() boolean
        +reduce() Expression
        +accept(ExpressionVisitor) Expression
    }
    class UnaryExpression {
        +getOperand() Expression
        +getMethod() MethodInfo
    }
    class BinaryExpression {
        +getLeft() Expression
        +getRight() Expression
        +getMethod() MethodInfo
    }
    class BlockExpression {
        +getVariables() ParameterExpressionList
        +getExpressions() ExpressionList
        +getExpressionCount() int
        +getExpression(int) Expression
    }
    class ConstantExpression {
        +getValue() Object
    }
    class ParameterExpression {
        +getName() String
    }
    class ConditionalExpression {
        +getTest() Expression
        +getIfTrue() Expression
        +getIfFalse() Expression
    }
    class LambdaExpression {
        +getBody() Expression
        +getParameters() ParameterExpressionList
        +getReturnType() Type
        +getName() String
        +compile() Delegate~T~
        +compileHandle() MethodHandle
    }
    class LoopExpression {
        +getBody() Expression
        +getBreakTarget() LabelTarget
        +getContinueTarget() LabelTarget
    }
    class ForEachExpression {
        +getVariable() ParameterExpression
        +getSequence() Expression
        +getBody() Expression
    }
    class ForExpression {
        +getVariable() ParameterExpression
        +getInitializer() Expression
        +getTest() Expression
        +getStep() Expression
        +getBody() Expression
    }
    class TryExpression {
        +getBody() Expression
        +getHandlers() ReadOnlyList~CatchBlock~
        +getFinallyBlock() Expression
    }
    class GotoExpression {
        +getKind() GotoExpressionKind
        +getTarget() LabelTarget
        +getValue() Expression
    }
    class LabelExpression {
        +getTarget() LabelTarget
        +getDefaultValue() Expression
    }
    class MemberExpression {
        +getTarget() Expression
        +getMember() MemberInfo
    }
    class NewExpression {
        +getConstructor() ConstructorInfo
        +getArguments() ExpressionList
    }
    class NewArrayExpression {
        +getExpressions() ExpressionList
    }
    class ConcatExpression {
        +getOperands() ExpressionList
    }
    class DefaultValueExpression
    class SelfExpression
    class SuperExpression
    class MethodCallExpression {
        +getObject() Expression
        +getMethod() MethodInfo
        +getArguments() ExpressionList
    }
    class TypeBinaryExpression {
        +getExpression() Expression
        +getTypeOperand() Type
    }
    class SwitchExpression
    class InvocationExpression
    class RuntimeVariablesExpression

    Expression <|-- UnaryExpression
    Expression <|-- BinaryExpression
    Expression <|-- BlockExpression
    Expression <|-- ConstantExpression
    Expression <|-- ParameterExpression
    Expression <|-- ConditionalExpression
    Expression <|-- LambdaExpression
    Expression <|-- LoopExpression
    Expression <|-- ForEachExpression
    Expression <|-- ForExpression
    Expression <|-- TryExpression
    Expression <|-- GotoExpression
    Expression <|-- LabelExpression
    Expression <|-- MemberExpression
    Expression <|-- NewExpression
    Expression <|-- NewArrayExpression
    Expression <|-- ConcatExpression
    Expression <|-- DefaultValueExpression
    Expression <|-- SelfExpression
    Expression <|-- SuperExpression
    Expression <|-- MethodCallExpression
    Expression <|-- TypeBinaryExpression
    Expression <|-- SwitchExpression
    Expression <|-- InvocationExpression
    Expression <|-- RuntimeVariablesExpression
    MemberExpression <|-- FieldExpression
    NewArrayExpression <|-- NewArrayInitExpression
```

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:169-1800](), [Procyon.Expressions/src/main/java/com/strobel/expressions/UnaryExpression.java:27-180]()

---

## Factory Methods on `Expression`

All expression trees are constructed using static factory methods on the `Expression` class. The constructor of each concrete subclass is package-private; users never call `new XyzExpression(...)` directly.

**Factory method groupings**

```mermaid
graph LR
    subgraph "Expression (factory class)"
        direction TB
        F_const["constant(value)\nconstant(value, type)\nclassConstant(type)"]
        F_param["parameter(type)\nparameter(type, name)\nvariable(type)\nvariable(type, name)"]
        F_unary["negate / not / onesComplement\nunaryPlus / increment / decrement\nconvert / unbox / arrayLength\nisNull / isNotNull\nisTrue / isFalse\npreIncrementAssign / postIncrementAssign\npreDecrementAssign / postDecrementAssign\nmakeThrow\nmakeUnary(ExpressionType, ...)"]
        F_binary["add / subtract / multiply / divide / modulo\nand / or / exclusiveOr\nleftShift / rightShift / unsignedRightShift\nequal / notEqual\nlessThan / lessThanOrEqual\ngreaterThan / greaterThanOrEqual\nreferenceEqual / referenceNotEqual\nandAlso / orElse / coalesce\narrayIndex / assign\nmakeBinary(ExpressionType, ...)"]
        F_block["block(expressions...)\nblock(type, expressions...)\nblock(variables, expressions...)\nblock(type, variables, expressions...)"]
        F_control["ifThen / ifThenElse / condition\nloop / forEach / makeFor\nmakeGoto / makeBreak / makeContinue / makeReturn\nlabel(target) / label(target, defaultValue)"]
        F_call["call(target, method, args...)\ncallVirtual(target, method, args...)\ninvoke(expression, args...)"]
        F_field["field(target, FieldInfo)\nfield(type, name)\nmakeMemberAccess(target, MemberInfo)"]
        F_new["makeNew(type, args...)\nmakeNew(ConstructorInfo, args...)\nnewArrayInit(elementType, initializers...)\nnewArrayBounds(elementType, dimension)"]
        F_try["tryCatch / tryFinally / tryCatchFinally\nmakeTry / makeCatch"]
        F_lambda["lambda(body, params...)\nlambda(delegateType, body, params...)"]
        F_misc["empty() / defaultValue(type)\nself(type) / base(type)\nconcat(operands...)\ninstanceOf / typeEqual\nruntimeVariables(...)"]
    end
    F_const --> C1["ConstantExpression"]
    F_param --> C2["ParameterExpression"]
    F_unary --> C3["UnaryExpression"]
    F_binary --> C4["BinaryExpression"]
    F_block --> C5["BlockExpression"]
    F_control --> C6["ConditionalExpression\nLoopExpression\nForEachExpression\nForExpression\nGotoExpression\nLabelExpression"]
    F_call --> C7["MethodCallExpression\nInvocationExpression"]
    F_field --> C8["FieldExpression (MemberExpression)"]
    F_new --> C9["NewExpression\nNewArrayExpression"]
    F_try --> C10["TryExpression\nCatchBlock"]
    F_lambda --> C11["LambdaExpression"]
    F_misc --> C12["DefaultValueExpression\nSelfExpression\nSuperExpression\nConcatExpression\nTypeBinaryExpression\nRuntimeVariablesExpression"]
```

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:169-1800]()

---

## Constants, Parameters, and Variables

### Constants

`ConstantExpression` wraps a literal value and its type.

| Factory method | Notes |
|---|---|
| `constant(value)` | Infers `Type` from the runtime class of `value`; `null` maps to `Types.Object` |
| `constant(value, type)` | Explicit type; validates assignability |
| `classConstant(type)` | Produces a `Class<T>` constant (a `java.lang.Class` literal) |

[Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:763-786]()

### Parameters and Variables

`ParameterExpression` represents both method parameters and local variables. The two factory method families `parameter(...)` and `variable(...)` produce identical objects; the naming is purely semantic.

| Factory method | Notes |
|---|---|
| `parameter(type)` | Anonymous parameter; `void` is not permitted |
| `parameter(type, name)` | Named parameter |
| `variable(type)` | Anonymous local variable |
| `variable(type, name)` | Named local variable |

`ParameterExpressionList` is a typed list used to collect parameter or variable declarations. Convenience constructors `parameters(ParameterExpression...)` and `variables(ParameterExpression...)` wrap arrays into these lists.

[Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:792-826]()

### Default Values and Special Receivers

| Factory method | Result node type | Notes |
|---|---|---|
| `empty()` | `DefaultValueExpression` | A `void` no-op |
| `defaultValue(type)` | `DefaultValueExpression` | Type's zero value (`0`, `false`, or `null`) |
| `self(type)` | `SelfExpression` | The `this` reference |
| `base(type)` | `SuperExpression` | The `super` reference |

[Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:169-179]()

---

## UnaryExpression

`UnaryExpression` handles all single-operand operations. Its fields are:

| Field accessor | Type | Description |
|---|---|---|
| `getOperand()` | `Expression` | The single child expression |
| `getMethod()` | `MethodInfo` | Optional; non-null when the operation is method-dispatched |
| `getNodeType()` | `ExpressionType` | The specific unary operation |
| `getType()` | `Type<?>` | The result type |

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/UnaryExpression.java:27-72]()

### Unary factory methods

| Factory method | ExpressionType | Valid operand types |
|---|---|---|
| `negate(e)` | `Negate` | Arithmetic primitives, or via `MethodInfo` |
| `unaryPlus(e)` | `UnaryPlus` | Arithmetic primitives; reduces to identity |
| `not(e)` | `Not` | Integral or boolean |
| `onesComplement(e)` | `OnesComplement` | Integral only |
| `isFalse(e)` | `IsFalse` | Boolean; result is boolean |
| `isTrue(e)` | `IsTrue` | Boolean; result is boolean |
| `increment(e)` | `Increment` | Arithmetic |
| `decrement(e)` | `Decrement` | Arithmetic |
| `arrayLength(e)` | `ArrayLength` | Array; result is `int` |
| `convert(e, type)` | `Convert` | Identity, reference, or arithmetic conversion |
| `unbox(e, type)` | `Unbox` | Reference to primitive |
| `makeThrow(e, type)` | `Throw` | `Throwable`; `type` sets expression result type |
| `isNull(e)` | `IsNull` | Reference type; result is boolean |
| `isNotNull(e)` | `IsNotNull` | Reference type; result is boolean |
| `preIncrementAssign(e)` | `PreIncrementAssign` | Reducible; reduces to `assign(e, increment(e))` |
| `postIncrementAssign(e)` | `PostIncrementAssign` | Reducible; reduces to temp + assign pattern |
| `preDecrementAssign(e)` | `PreDecrementAssign` | Reducible |
| `postDecrementAssign(e)` | `PostDecrementAssign` | Reducible |

The generic dispatcher `makeUnary(ExpressionType, operand, type)` / `makeUnary(ExpressionType, operand, type, method)` selects the appropriate factory based on the `ExpressionType` value.

[Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:832-886]()

### Reducible unary nodes

`UnaryPlus` with no method reduces directly to its operand. `PreIncrementAssign`, `PostIncrementAssign`, `PreDecrementAssign`, and `PostDecrementAssign` reduce to `block` + `assign` + `increment`/`decrement` combinations. When applied to a `MemberExpression` target, the receiver is first stored in a temp variable.

[Procyon.Expressions/src/main/java/com/strobel/expressions/UnaryExpression.java:74-157]()

### Method-based unary operators

When a built-in unary operator is not applicable (e.g., `negate` on a custom `TestNumber` type), a `MethodInfo` can be supplied. The helper `getMethodBasedUnaryOperatorOrThrow` also searches for a conventionally-named method on the operand type automatically (e.g., method `"negate"` for `Negate`).

[Procyon.Expressions/src/test/java/com/strobel/expressions/UnaryExpressionTests.java:76-108]()

---

## BinaryExpression

`BinaryExpression` handles all two-operand operations. Its key accessors are:

| Field accessor | Type | Description |
|---|---|---|
| `getLeft()` | `Expression` | Left operand |
| `getRight()` | `Expression` | Right operand |
| `getMethod()` | `MethodInfo` | Optional; non-null for method-dispatched operators |
| `getNodeType()` | `ExpressionType` | The specific binary operation |
| `getType()` | `Type<?>` | The result type |

### Binary factory methods

**Arithmetic**

| Factory method | ExpressionType |
|---|---|
| `add(left, right)` | `Add` |
| `subtract(left, right)` | `Subtract` |
| `multiply(left, right)` | `Multiply` |
| `divide(left, right)` | `Divide` |
| `modulo(left, right)` | `Modulo` |

**Bitwise**

| Factory method | ExpressionType |
|---|---|
| `and(left, right)` | `And` |
| `or(left, right)` | `Or` |
| `exclusiveOr(left, right)` | `ExclusiveOr` |
| `leftShift(left, right)` | `LeftShift` |
| `rightShift(left, right)` | `RightShift` |
| `unsignedRightShift(left, right)` | `UnsignedRightShift` |

**Comparison**

| Factory method | ExpressionType |
|---|---|
| `equal(left, right)` | `Equal` |
| `notEqual(left, right)` | `NotEqual` |
| `lessThan(left, right)` | `LessThan` |
| `lessThanOrEqual(left, right)` | `LessThanOrEqual` |
| `greaterThan(left, right)` | `GreaterThan` |
| `greaterThanOrEqual(left, right)` | `GreaterThanOrEqual` |
| `referenceEqual(left, right)` | `ReferenceEqual` |
| `referenceNotEqual(left, right)` | `ReferenceNotEqual` |

**Logical short-circuit**

| Factory method | ExpressionType | Notes |
|---|---|---|
| `andAlso(left, right)` | `AndAlso` | Short-circuits: right not evaluated if left is false |
| `orElse(left, right)` | `OrElse` | Short-circuits: right not evaluated if left is true |
| `coalesce(left, right)` | `Coalesce` | Returns left if non-null, otherwise right |

**Array and assignment**

| Factory method | ExpressionType | Notes |
|---|---|---|
| `arrayIndex(array, index)` | `ArrayIndex` | Produces an l-value; usable as `assign` target |
| `assign(left, right)` | `Assign` | Valid l-values: `Parameter`, `ArrayIndex`, `MemberAccess` |

The generic dispatcher is `makeBinary(ExpressionType, left, right)` and its overloads accepting a `MethodInfo`.

### Method-based binary operators

For non-primitive types, each binary factory method searches the operand types for a conventionally named method (`add`, `subtract`, `multiply`, `divide`, `mod`, `shiftLeft`, `shiftRight`, `compareTo`, `equals`). This allows working with types like `BigInteger` transparently:

```
// Expression.add(constant(big), constant(big)) resolves BigInteger.add()
```

[Procyon.Expressions/src/test/java/com/strobel/expressions/BinaryExpressionTests.java:33-70]()

---

## Blocks

`BlockExpression` sequences a list of expressions and optionally declares local variable slots.

| Factory method | Notes |
|---|---|
| `block(expressions...)` | No local variables; type is last expression's type |
| `block(type, expressions...)` | Explicit result type |
| `block(variables, expressions...)` | Declares locals; type is last expression's type |
| `block(type, variables, expressions...)` | Explicit result type plus locals |

The last expression in the block is the block's value. All others are evaluated for side effects. When a block declares variables, those `ParameterExpression` objects are only in scope within the block.

[Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java]()

---

## Conditionals

| Factory method | Notes |
|---|---|
| `condition(test, ifTrue, ifFalse)` | Both branches must have the same type |
| `condition(test, ifTrue, ifFalse, type)` | Explicit result type; supports `void` |
| `ifThen(test, ifTrue)` | `void` result; equivalent to `condition(test, ifTrue, empty(), Void)` |
| `ifThenElse(test, ifTrue, ifFalse)` | `void` result |

`test` must be boolean-convertible. Both `ifTrue` and `ifFalse` must be assignment-compatible with the declared result type.

[Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:647-702]()

---

## Loops

### `LoopExpression`

An infinite loop with optional break and continue targets:

```
loop(body)
loop(body, breakTarget)
loop(body, breakTarget, continueLabel)
```

`continueLabel` must have `void` type. The loop's result type is determined by the `breakTarget`'s type (or `void` if no break target is given). Control exits via a `GotoExpression` targeting `breakTarget`.

### `ForEachExpression`

```
forEach(variable, sequence, body)
forEach(variable, sequence, body, breakTarget)
forEach(variable, sequence, body, breakTarget, continueTarget)
```

Iterates over `sequence`, binding each element to `variable`. The sequence must be an array or `Iterable`-compatible type.

### `ForExpression`

```
makeFor(variable, initializer, test, step, body)
makeFor(variable, initializer, test, step, body, breakTarget)
makeFor(variable, initializer, test, step, body, breakTarget, continueTarget)
```

`initializer` must be assignment-compatible with `variable`'s type. `test` must be boolean. `step` is an arbitrary expression evaluated after each iteration.

[Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:287-387]()

---

## Goto, Labels, Break, Continue, and Return

### `LabelTarget`

A `LabelTarget` is a named typed handle that `GotoExpression` jumps to and `LabelExpression` anchors.

```
label()                      // void, anonymous
label(name)                  // void, named
label(type)                  // typed, anonymous
label(type, name)            // typed, named
```

### `LabelExpression`

Marks the position of a label in the tree:

```
label(target)                // void target; no default value
label(target, defaultValue)  // typed target; default value used if jumped to with no value
```

### `GotoExpression`

`GotoExpression` carries a `GotoExpressionKind` that distinguishes its semantic intent:

| `GotoExpressionKind` | Factory method | Notes |
|---|---|---|
| `Goto` | `makeGoto(target)` | Unconditional jump |
| `Break` | `makeBreak(target)` | Exits a loop |
| `Continue` | `makeContinue(target)` | Continues next iteration |
| `Return` | `makeReturn(target)` | Returns from a lambda |

All `makeXxx` variants accept an optional `value` expression to carry through the jump, and an optional `type` that sets the `GotoExpression`'s own result type (which is the "never evaluates" type at the jump site).

[Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:184-281]()

---

## Object and Array Creation

### `NewExpression`

Constructs a new object by calling a constructor:

```
makeNew(type, args...)              // resolves constructor by argument types
makeNew(ConstructorInfo)            // no-arg constructor
makeNew(ConstructorInfo, args...)
makeNew(ConstructorInfo, ExpressionList)
```

Argument types are validated against the constructor's parameter types via `validateArgumentTypes`.

### Array creation

| Factory method | ExpressionType | Notes |
|---|---|---|
| `newArrayInit(elementType, initializers...)` | `NewArrayInit` | Fixed-length array with element expressions; all must be assignable to `elementType` |
| `newArrayBounds(elementType, dimension)` | `NewArrayBounds` | Array with a single dimension size expression |

[Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:393-488]()

---

## Field Access and Method Calls

### `MemberExpression` / `FieldExpression`

Accesses a single field on a target expression, or a static field with no target:

| Factory method | Notes |
|---|---|
| `field(target, FieldInfo)` | Instance field; `target` must be non-null |
| `field(FieldInfo)` | Static field; no target |
| `field(declaringType, fieldName)` | Static field looked up by name |
| `field(target, fieldName)` | Instance field looked up by name |
| `makeMemberAccess(target, MemberInfo)` | Wraps a `FieldInfo`; throws for non-field members |

### Method calls

| Factory method | Result type | Notes |
|---|---|---|
| `call(target, method, args...)` | `MethodCallExpression` | Instance method call |
| `call(method, args...)` | `MethodCallExpression` | Static method call |
| `callVirtual(target, method, args...)` | `MethodCallExpression` | Explicit virtual dispatch |
| `invoke(expression, args...)` | `InvocationExpression` | Invokes a `LambdaExpression` or `Delegate` |

[Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:704-757]()

---

## Try / Catch / Finally

### `TryExpression`

```
tryCatch(body, handlers...)
tryFinally(body, finallyBlock)
tryCatchFinally(body, finallyBlock, handlers...)
makeTry(type, body, handlers...)
makeTry(type, body, finallyBlock, handlers...)
makeTry(type, body, catchBlocks, finallyBlock)
```

A `TryExpression` must have at least one `CatchBlock` or a `finallyBlock`. If `type` is omitted, the result type is inferred from `body`.

### `CatchBlock`

`CatchBlock` is not a subclass of `Expression`; it is a data holder built by `makeCatch`:

| Factory method | Notes |
|---|---|
| `makeCatch(type, body)` | Catches any instance of `type`; no variable binding |
| `makeCatch(variable, body)` | Catches and binds to `variable` |
| `makeCatch(type, body, filter)` | With a boolean filter expression |
| `makeCatch(type, variable, body, filter)` | Full form |

`filter` must be boolean-typed.

[Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:525-627]()

---

## Type Test Expressions

`TypeBinaryExpression` holds an operand expression and a `Type` operand.

| Factory method | ExpressionType | Notes |
|---|---|---|
| `instanceOf(expression, type)` | `InstanceOf` | Emits `instanceof`; result is `boolean` |
| `typeEqual(expression, type)` | `TypeEqual` | Exact runtime type equality; result is `boolean` |

[Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:591-637]()

---

## Lambda Expressions

`LambdaExpression<T>` represents a compilable anonymous function, where `T` is a functional interface type that the lambda will implement.

| Factory method | Notes |
|---|---|
| `lambda(body, params...)` | Infers delegate type; parameters are `ParameterExpression` vararg |
| `lambda(delegateType, body, params...)` | Explicit functional interface type `T` |

The `getReturnType()` is derived from `T`'s single abstract method. The `getBody()` must be type-compatible with the return type.

A built tree is compiled by calling:
- `lambda.compile()` — returns a `Delegate<T>`, which wraps the generated class instance
- `lambda.compileHandle()` — returns a `MethodHandle` for the underlying method

For nested lambdas, the inner lambda uses a separate `LambdaCompiler` instance sharing the parent's type builder.

The relationship between `LambdaExpression` and compilation is covered in detail in page [5.2](#5.2).

[Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java](), [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:62-103]()

---

## String Concatenation

`ConcatExpression` represents `String.concat` chaining across two or more operands:

```
concat(first, second)
concat(first, second, rest...)
concat(ExpressionList)
```

At least two operands are required. All operands are validated as readable. The result type is `String`.

[Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:494-519]()

---

## Switch Expressions

`SwitchExpression` is constructed via `makeSwitch(...)`. It holds a switch value, a list of `SwitchCase` objects, and an optional default body. Emission behavior is influenced by `SwitchOptions` (from the reflection emit layer), which controls whether the compiler uses a `tableswitch` or `lookupswitch` JVM instruction.

[Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:623-624]()

---

## Extension and Reducible Nodes

Custom `Expression` subclasses may carry `ExpressionType.Extension`. Such a node must override `canReduce()` to return `true` and `reduce()` to return a non-extension tree. The compiler calls `reduceExtensions()` to fully normalize extension nodes before emitting bytecode. Attempting to emit an unreduced extension node throws an `Error.extensionNotReduced()` exception.

[Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:70-129](), [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:668-670]()

---

## The Visitor Pattern

Each concrete `Expression` subclass overrides `accept(ExpressionVisitor visitor)` to call its corresponding typed visit method. Custom tree walkers subclass `ExpressionVisitor` and override only the `visitXxx()` methods they need.

| Node type | Visitor method |
|---|---|
| `UnaryExpression` | `visitUnary(UnaryExpression)` |
| `BinaryExpression` | `visitBinary(BinaryExpression)` |
| `BlockExpression` | `visitBlock(BlockExpression)` |
| `ConstantExpression` | `visitConstant(ConstantExpression)` |
| `ParameterExpression` | `visitParameter(ParameterExpression)` |
| `LambdaExpression` | `visitLambda(LambdaExpression)` |
| `MethodCallExpression` | `visitMethodCall(MethodCallExpression)` |
| `MemberExpression` | `visitMember(MemberExpression)` |
| `ConditionalExpression` | `visitConditional(ConditionalExpression)` |
| `TryExpression` | `visitTry(TryExpression)` |
| `GotoExpression` | `visitGoto(GotoExpression)` |
| `LabelExpression` | `visitLabel(LabelExpression)` |
| `NewExpression` | `visitNew(NewExpression)` |
| `NewArrayExpression` | `visitNewArray(NewArrayExpression)` |
| `LoopExpression` | `visitLoop(LoopExpression)` |
| `SwitchExpression` | `visitSwitch(SwitchExpression)` |
| `TypeBinaryExpression` | `visitTypeBinary(TypeBinaryExpression)` |
| `InvocationExpression` | `visitInvocation(InvocationExpression)` |
| Extension nodes | `visitExtension(Expression)` |

The default implementation of each visit method returns a (possibly rewritten) copy of the node with children recursively visited via `visitChildren`. This makes `ExpressionVisitor` suitable for tree rewriting as well as tree traversal.

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java:136-163](), [Procyon.Expressions/src/main/java/com/strobel/expressions/UnaryExpression.java:68-71]()

---

# Page: Lambda Compilation

# Lambda Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Procyon.Expressions/src/main/java/com/strobel/expressions/CustomDelegateTypeCache.java](Procyon.Expressions/src/main/java/com/strobel/expressions/CustomDelegateTypeCache.java)
- [Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java](Procyon.Expressions/src/main/java/com/strobel/expressions/Expression.java)
- [Procyon.Expressions/src/main/java/com/strobel/expressions/ExpressionContext.java](Procyon.Expressions/src/main/java/com/strobel/expressions/ExpressionContext.java)
- [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java](Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java)
- [Procyon.Expressions/src/main/java/com/strobel/expressions/UnaryExpression.java](Procyon.Expressions/src/main/java/com/strobel/expressions/UnaryExpression.java)
- [Procyon.Expressions/src/test/java/com/strobel/expressions/AbstractExpressionTest.java](Procyon.Expressions/src/test/java/com/strobel/expressions/AbstractExpressionTest.java)
- [Procyon.Expressions/src/test/java/com/strobel/expressions/BinaryExpressionTests.java](Procyon.Expressions/src/test/java/com/strobel/expressions/BinaryExpressionTests.java)
- [Procyon.Expressions/src/test/java/com/strobel/expressions/CallTests.java](Procyon.Expressions/src/test/java/com/strobel/expressions/CallTests.java)
- [Procyon.Expressions/src/test/java/com/strobel/expressions/ConvertTests.java](Procyon.Expressions/src/test/java/com/strobel/expressions/ConvertTests.java)
- [Procyon.Expressions/src/test/java/com/strobel/expressions/UnaryExpressionTests.java](Procyon.Expressions/src/test/java/com/strobel/expressions/UnaryExpressionTests.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/Error.java](Procyon.Reflection/src/main/java/com/strobel/reflection/emit/Error.java)
- [Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilder.java](Procyon.Reflection/src/main/java/com/strobel/reflection/emit/TypeBuilder.java)
- [Procyon.Reflection/src/main/java/generated/PackageAccess.java](Procyon.Reflection/src/main/java/generated/PackageAccess.java)
- [Procyon.Reflection/src/test/java/com/strobel/reflection/emit/TypeBuilderTests.java](Procyon.Reflection/src/test/java/com/strobel/reflection/emit/TypeBuilderTests.java)

</details>



This page describes how `LambdaExpression` trees are compiled into executable `Delegate` objects by `LambdaCompiler`. It covers the analysis passes, bytecode generation via `TypeBuilder`/`MethodBuilder`/`CodeGenerator`, closure construction, delegate type synthesis, and the role of `ExpressionContext`. For the expression tree API itself (node types, factory methods), see [5.1](#5.1). For `TypeBuilder`, `MethodBuilder`, and `CodeGenerator` internals, see [4.2](#4.2).

---

## Overview

The Expressions framework in `procyon-expressions` represents code as an immutable tree of `Expression` nodes. Compilation turns a `LambdaExpression<T>` into a `Delegate<T>`: a live Java object that implements the functional interface `T` and can be invoked at runtime.

The entry point is the static method `LambdaCompiler.compile()` in [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:278-300](). Compilation proceeds in three major stages:

| Stage | Responsible class(es) | Output |
|---|---|---|
| Analysis | `StackSpiller`, `VariableBinder` | `AnalyzedTree` (rewritten lambda + scope/constant maps) |
| Code generation | `LambdaCompiler`, `TypeBuilder`, `MethodBuilder`, `CodeGenerator` | `.class` bytecode in a generated `TypeBuilder` |
| Instantiation | `LambdaCompiler.createDelegate()` | `Delegate<T>` wrapping an instance of the generated class |

---

## Compilation Pipeline

**Figure: LambdaCompiler compile() flow**

```mermaid
flowchart TD
    A["LambdaExpression.compile()"]
    B["LambdaCompiler.compile()"]
    C["StackSpiller.analyzeLambda()"]
    D["VariableBinder.bind()"]
    E["AnalyzedTree\n(scopes, constants)"]
    F["new LambdaCompiler(tree, lambda)"]
    G["TypeBuilder\n(generated class)"]
    H["MethodBuilder\n(invoke method)"]
    I["ensureClosure()\n(optional)"]
    J["initializeMethod()\naddReturnLabel()\nBoundConstants.emitCacheConstants()"]
    K["emitLambdaBody()"]
    L["TypeBuilder.createType()"]
    M["createDelegate(generatedClass)"]
    N["Delegate<T>"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H
    F --> I
    F --> J
    J --> K
    K --> L
    L --> M
    M --> N
```

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:278-362]()

---

## Analysis Phase

Before any bytecode is emitted, the lambda tree is processed by two visitors.

### StackSpiller

`StackSpiller.analyzeLambda()` rewrites the expression tree to ensure that all constructs requiring an empty operand stack on entry (exception handlers, certain control-flow nodes) are preceded by temporaries that save and restore any live stack values. The result is a structurally equivalent but "safe" lambda that can be emitted linearly.

### VariableBinder

`VariableBinder.bind()` performs a full pass over the rewritten lambda. It returns an `AnalyzedTree` with two important maps:

| Field | Type | Content |
|---|---|---|
| `scopes` | `Map<Object, CompilerScope>` | One `CompilerScope` per lambda body or `BlockExpression` that declares variables |
| `constants` | `Map<LambdaExpression, BoundConstants>` | One `BoundConstants` per lambda, tracking non-inlineable constant values |

`VariableBinder` determines which variables are accessed from nested scopes (closures) and marks those `CompilerScope` instances with `needsClosure = true`.

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:352-362]()

---

## LambdaCompiler Construction

The primary constructor [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:62-103]() performs the following in order:

1. **Creates a `TypeBuilder`** with a unique name (via `getUniqueLambdaName()`), `public final` modifiers, and the lambda's delegate type (`lambda.getType()`) as a directly implemented interface.
2. **Defines a `MethodBuilder`** whose signature matches the single abstract method of the delegate interface (discovered via `Expression.getInvokeMethod()`). The method is registered as an override of the interface method via `typeBuilder.defineMethodOverride()`.
3. **Obtains a `CodeGenerator`** from the method builder for bytecode emission.
4. **Calls `ensureClosure()`** if `_scope.needsClosure` is true or `_boundConstants.count() > 0`. This adds a `Closure`-typed field `_closureField` and a constructor that accepts a `Closure` parameter.
5. **Calls `initializeMethod()`** which scans for a return label (`addReturnLabel()`) and emits code to cache bound constants from the closure into local variables (`_boundConstants.emitCacheConstants()`).

```
TypeBuilder
  ├── implements: lambda.getType() (e.g., Runnable, Callable<T>, or generated delegate type)
  ├── MethodBuilder: "invoke" / matching SAM method
  │     └── CodeGenerator (bytecode stream)
  └── ConstructorBuilder: (Closure) constructor  ← only if needsClosure
```

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:41-103]()

---

## Closure and Bound Constants

### BoundConstants

`BoundConstants` collects every constant value that cannot be represented as an inline JVM constant (e.g., arbitrary Java objects, arrays, `Type<?>` references). Each such value is assigned a slot index in a `Closure.constants[]` array.

During `initializeMethod()`, `emitCacheConstants(this)` is called. This emits bytecode that:
1. Loads the `Closure` from `_closureField`.
2. Reads each constant from `Closure.constants[i]`.
3. Stores each constant into a dedicated local variable so it can be accessed cheaply during expression emission.

### Closure Construction at Runtime

In `createDelegate()` [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:302-331](), once the class has been created, the compiler decides how to instantiate it:

```
if (_hasClosureArgument):
    Closure closure = new Closure(_boundConstants.toArray(), null)
    instance = generatedClass.getConstructor(Closure.class).newInstance(closure)
else:
    instance = generatedClass.newInstance()
```

The `Closure` class is from `com.strobel.compilerservices.Closure` and its `constants` field receives the array of bound objects.

**Figure: Closure data flow**

```mermaid
flowchart LR
    BC["BoundConstants\n(per-lambda constant list)"]
    CF["_closureField\n(FieldBuilder in TypeBuilder)"]
    CL["Closure.constants[]"]
    LV["Local variables\n(cached in emitCacheConstants)"]

    BC -->|"toArray()"| CL
    CL -->|"passed to constructor"| CF
    CF -->|"emitCacheConstants loads each slot"| LV
    LV -->|"referenced during emit"| emitter["CodeGenerator"]
```

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:42-43, 98-103, 183-189, 302-331]()

---

## Custom Delegate Type Cache

When a `LambdaExpression` is created without an explicit functional interface type, the framework uses `CustomDelegateTypeCache` [Procyon.Expressions/src/main/java/com/strobel/expressions/CustomDelegateTypeCache.java:34-199]() to synthesize one.

`CustomDelegateTypeCache.get(returnType, parameterTypes)` works as follows:

1. Builds a `CacheKey` from the `TypeKind` of the return type and each parameter type (collapsing all reference types to `DECLARED`).
2. Looks up an existing interface in an internal `Cache<CacheKey, Type<?>>`.
3. On a miss, calls `createDelegateType()` which uses `TypeBuilder` to emit a new `public abstract interface` with a single `abstract invoke(...)` method.
4. If any parameters are reference types, the interface is made generic — one type parameter per distinct reference position (`T0`, `T1`, …). Primitives use concrete types directly.
5. Returns the bound generic type (e.g., `GeneratedDelegateTT.makeGenericType(String.class, Integer.class)`).

**Naming convention:** Generated interfaces follow the pattern `com.strobel.expressions.GeneratedDelegate<codes>` where each character in `<codes>` is the JVM signature character of the type (`I`, `J`, `V`, etc.) for primitives, or `T` for reference types.

| Signature example | Cache key shape | Resulting interface |
|---|---|---|
| `() → void` | `[VOID]` | `GeneratedDelegateV` |
| `(int) → int` | `[INT, INT]` | `GeneratedDelegateII` |
| `(String) → String` | `[DECLARED, DECLARED]` | `GeneratedDelegateTT<T0,T1>` |
| `(int, Object) → void` | `[VOID, INT, DECLARED]` | `GeneratedDelegateVIT<T0>` |

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/CustomDelegateTypeCache.java:34-199]()

---

## ExpressionContext and Package Access

`TypeBuilder` requires a `MethodHandles.Lookup` with package-level access to define new classes into the JVM (see [4.2](#4.2)). The `ExpressionContext` class [Procyon.Expressions/src/main/java/com/strobel/expressions/ExpressionContext.java:25-86]() provides this via a thread-local stack.

**Figure: ExpressionContext thread-local stack**

```mermaid
flowchart TD
    caller["Caller code\nExpressionContext.create(MethodHandles.lookup()).push()"]
    stack["THREAD_CONTEXT\n(ThreadLocal<ArrayDeque<ExpressionContext>>)"]
    current["ExpressionContext.current()"]
    lookup["MethodHandles.Lookup\npackageAccess()"]
    tb["TypeBuilder constructor\nExpressionContext.current().packageAccess()"]

    caller -->|"push()"| stack
    stack -->|"peekFirst()"| current
    current --> lookup
    lookup --> tb
```

The `DEFAULT` context uses `generated.PackageAccess.defaultPackage()` [Procyon.Reflection/src/main/java/generated/PackageAccess.java:1-13]() which resolves to the `generated` package. Tests push a caller-specific lookup via `ExpressionContext.create(MethodHandles.lookup()).push()` [Procyon.Expressions/src/test/java/com/strobel/expressions/AbstractExpressionTest.java:88-90]() so generated classes land in the test's own package.

Key API:

| Method | Behavior |
|---|---|
| `ExpressionContext.create(lookup)` | Creates a new context (not yet active) |
| `ExpressionContext.push(lookup)` | Creates and immediately activates a context |
| `ExpressionContext.current()` | Returns the topmost active context on the current thread |
| `context.pop()` / `context.close()` | Removes the context from the thread stack |

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/ExpressionContext.java:25-86](), [Procyon.Reflection/src/main/java/generated/PackageAccess.java:1-13]()

---

## Bytecode Emission

`emitLambdaBody()` drives the main emission. It calls `emitExpression(lambda.getBody())`, which dispatches through a large `switch` on `ExpressionType` [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:461-666]().

**Figure: emitExpression() dispatch (representative subset)**

```mermaid
flowchart TD
    EE["emitExpression(node, flags)"]
    EE -->|"Add/Subtract/Multiply/..."| EB["emitBinaryExpression()"]
    EE -->|"AndAlso"| EAA["emitAndAlsoBinaryExpression()"]
    EE -->|"OrElse"| EOE["emitOrElseBinaryExpression()"]
    EE -->|"Call"| EMC["emitMethodCallExpression()"]
    EE -->|"Constant"| EC["emitConstantExpression()"]
    EE -->|"Convert"| ECU["emitConvertUnaryExpression()"]
    EE -->|"Parameter"| EP["emitParameterExpression()"]
    EE -->|"Assign"| EA["emitAssignBinaryExpression()"]
    EE -->|"Block"| EBL["emitBlockExpression()"]
    EE -->|"Lambda"| EL["emitLambdaExpression()"]
    EE -->|"Try"| ET["emitTryExpression()"]
    EE -->|"Goto"| EG["emitGotoExpression()"]
    EE -->|"Loop"| ELP["emitLoopExpression()"]
    EE -->|"Switch"| ES["emitSwitchExpression()"]
    EE -->|"New"| EN["emitNewExpression()"]
    EE -->|"MemberAccess"| EME["emitMemberExpression()"]
```

### Compilation Flags

`CompilationFlags` [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:403-417]() is an internal bitmask controlling each emission call:

| Flag group | Values | Purpose |
|---|---|---|
| `EmitExpressionStartMask` | `EmitExpressionStart`, `EmitNoExpressionStart` | Whether to manage the label block stack around this node |
| `EmitAsTypeMask` | `EmitAsDefaultType`, `EmitAsVoidType` | Whether to discard the expression's result |
| `EmitAsTailCallMask` | `EmitAsTail`, `EmitAsMiddle`, `EmitAsNoTail` | Position within the lambda (used for tail-call optimizations) |

### Variable Access

`CompilerScope.emitSet(variable)` and `CompilerScope.getLocalForVariable(variable)` translate `ParameterExpression` references to `LocalBuilder` slots. Closed-over variables are accessed via `emitClosureArgument()` [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:183-189](), which emits `this` followed by `GETFIELD _closureField`.

### Local Variable Pooling

Temporary locals needed during emission (e.g., to save intermediate values in compound assignments) are managed via `getLocal(type)` / `freeLocal(local)` [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:381-401](). Released locals of the same type are pooled in `_freeLocals` (a `KeyedQueue<Type<?>, LocalBuilder>`) and reused to minimise the total local variable count.

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:381-666]()

---

## Block and Scope Handling

Each `BlockExpression` or `CatchBlock` that declares variables triggers `enterScope()` / `exitScope()` [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:908-939](). These push/pop `CompilerScope` objects from the `_scope` chain, allocating `LocalBuilder`s for the block's declared variables on entry.

If a block was not visited by `VariableBinder` (internally reduced nodes), a new unbound `CompilerScope` is created on the fly with `needsClosure` inherited from the current scope.

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:887-943]()

---

## Output: Delegate

After `emitLambdaBody()` completes, `typeBuilder.createType()` is called, which finalizes the bytecode and loads the class into the JVM. `createDelegate()` then:

1. Reflectively instantiates the class (with or without a `Closure` argument).
2. Finds the concrete `invoke` method via `Type.findMembers()` using `Type.FilterMethodOverride`.
3. Returns a `Delegate<T>` wrapping both the instance and the `MethodInfo`.

**Figure: Generated class structure at runtime**

```mermaid
classDiagram
    class "GeneratedLambda$N" {
        -Closure _closureField
        +invoke(params...) returnType
    }
    class "Delegate~T~" {
        -T _instance
        -MethodInfo _method
        +call(args...) T
        +compileHandle() MethodHandle
    }
    class "Closure" {
        +Object[] constants
        +Object[] locals
    }

    "GeneratedLambda$N" ..|> "FunctionalInterface T"
    "Delegate~T~" --> "GeneratedLambda$N" : instance
    "GeneratedLambda$N" --> "Closure" : _closureField
```

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:278-331]()

---

## Compiling to an Existing MethodBuilder

A second overload of `LambdaCompiler.compile()` [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:333-350]() accepts an externally supplied `MethodBuilder` and compiles the lambda body directly into it, without creating a new type. The corresponding `LambdaCompiler` constructor [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:105-138]() sets up the compiler against the caller's `TypeBuilder` / `MethodBuilder` pair and skips closure construction. This is used by `LambdaExpression.compileToMethod()` when code is being generated as part of a larger class (see the test in [Procyon.Expressions/src/test/java/com/strobel/expressions/CallTests.java:36-68]()).

Sources: [Procyon.Expressions/src/main/java/com/strobel/expressions/LambdaCompiler.java:105-138, 333-350](), [Procyon.Expressions/src/test/java/com/strobel/expressions/CallTests.java:36-68]()