<!-- source: DeepWiki mcp.deepwiki.com · repo mstrobel/procyon · page 2 Module Structure and Build · fetched 2026-11-16 -->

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

