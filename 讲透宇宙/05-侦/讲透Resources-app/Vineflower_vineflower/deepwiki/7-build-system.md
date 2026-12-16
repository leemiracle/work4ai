<!-- source: DeepWiki mcp.deepwiki.com · repo Vineflower/vineflower · page 7 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/snapshot.yml](.github/workflows/snapshot.yml)
- [build.gradle](build.gradle)
- [buildSrc/build.gradle](buildSrc/build.gradle)
- [buildSrc/src/main/java/org/vineflower/build/JasmCompile.java](buildSrc/src/main/java/org/vineflower/build/JasmCompile.java)
- [buildSrc/src/main/java/org/vineflower/build/JasmCompileOptions.java](buildSrc/src/main/java/org/vineflower/build/JasmCompileOptions.java)
- [gradle.properties](gradle.properties)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [settings.gradle](settings.gradle)

</details>



This page documents the Gradle-based build configuration, artifact generation, and CI/CD pipelines for Vineflower. It covers how the project is compiled, tested, packaged, and distributed.

## Project Configuration

Vineflower uses Gradle for build automation, with Java 17 as the minimum compilation requirement [build.gradle:28-35](). The project structure consists of the main decompiler module and several plugins managed as subprojects [settings.gradle:14-21]().

```mermaid
graph TD
    A["Root Project (vineflower)"] --> B["Core Decompiler"]
    A --> C["Plugins (plugins/)"]
    C --> D["idea-not-null"]
    C --> E["kotlin"]
    C --> F["variable-renaming"]
    
    B --> H["src/ (Main Source Code)"]
    B --> I["test/ (Test Code)"]
    B --> J["testFixtures/ (Test Utilities)"]
    B --> K["testData/ (Test Bytecode)"]
```

Sources: [settings.gradle:12-21](), [build.gradle:66-73]()

### Gradle Setup

The project uses Gradle 9.2.1 via the Gradle wrapper [gradle/wrapper/gradle-wrapper.properties:3]().

| File | Purpose |
|------|---------|
| `gradle/wrapper/gradle-wrapper.properties` | Defines Gradle version and distribution URL [gradle/wrapper/gradle-wrapper.properties:1-7]() |
| `gradlew` / `gradlew.bat` | Platform-specific Gradle launcher scripts [gradlew:1-201](), [gradlew.bat:1-95]() |
| `build.gradle` | Main build configuration [build.gradle:1-257]() |
| `settings.gradle` | Project structure and plugin management [settings.gradle:1-21]() |

Sources: [gradle/wrapper/gradle-wrapper.properties:1-8](), [gradlew:1-201](), [gradlew.bat:1-95](), [settings.gradle:1-21]()

### Build Plugins

Vineflower's build leverages several key plugins for lifecycle management:

```groovy
plugins {
  id 'jacoco'                                      // Code coverage [build.gradle:9]()
  id 'com.gradleup.shadow' version '8.3.8'         // Uber JAR creation [build.gradle:10]()
  id 'org.jetbrains.kotlin.jvm' version '2.0.0'    // Kotlin support [build.gradle:11]()
  id 'io.github.gradle-nexus.publish-plugin' version '2.0.0' // Sonatype publishing [build.gradle:12]()
}
```

Sources: [build.gradle:8-20]()

## Test Data Generation System

A significant portion of the build system is dedicated to generating and compiling test data across multiple Java versions and JVM languages to ensure decompiler accuracy.

For details, see [Test Data Compilation](#7.2).

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        JS["Java Sources"]
        KS["Kotlin Sources"]
        AS["Assembly (JASM)"]
    end

    subgraph "Code Entity Space"
        CJT["createJavaTestDataSet()"]
        JCT["JasmCompile"]
        TDRP["TestDataRuntimesProvider"]
    end

    JS --> CJT
    KS --> CJT
    AS --> JCT
    CJT --> OUT["testData/classes/"]
    JCT --> OUT
    OUT --> TDRP
    TDRP --> RUN["test task"]
```

Sources: [build.gradle:115-150](), [build.gradle:174-178](), [buildSrc/src/main/java/org/vineflower/build/JasmCompile.java:1-10]()

### Multi-Java Version Support

The build compiles test data with a matrix of JDKs (Java 8 through 25) [build.gradle:132-140](). It uses the `createJavaTestDataSet` helper to configure specific toolchains for each version [build.gradle:115-128]().

Sources: [build.gradle:115-140]()

## Artifact Generation

Vineflower produces multiple artifact variants, primarily a "slim" JAR and an "all" JAR.

### Core Artifacts

1.  **Slim JAR** (`vineflower-slim.jar`): Contains only the core decompiler classes [build.gradle:184-196]().
2.  **All JAR** (`vineflower.jar`): A fat JAR containing the core decompiler plus all bundled plugins [build.gradle:223-233]().
3.  **Sources & Javadoc**: Standard artifacts for library consumption [build.gradle:213-216]().

Sources: [build.gradle:184-233]()

## CI/CD Pipeline

Vineflower uses GitHub Actions for continuous integration and deployment. For details, see [CI/CD Pipeline](#7.1).

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflows"
        BW["build.yml"]
        SW["snapshot.yml"]
        RW["release.yml"]
    end

    subgraph "Build Tasks"
        GTB["./gradlew build"]
        GTP["./gradlew publish"]
        GTR["./gradlew publishToSonatype"]
    end

    BW --> GTB
    SW --> GTP
    RW --> GTR
```

Sources: [.github/workflows/build.yml:1-47](), [.github/workflows/snapshot.yml:1-21](), [.github/workflows/release.yml:1-24]()

### Version Management

The project version is defined in `build.gradle` and appended with metadata based on the environment:
- **Local**: `1.12.0+local` [build.gradle:63]()
- **Snapshot**: `1.12.0-SNAPSHOT` [build.gradle:64]()
- **Release**: `1.12.0` [build.gradle:60]()

Sources: [build.gradle:60-65]()

## Publishing

Artifacts are published to Maven Central via Sonatype using the `io.github.gradle-nexus.publish-plugin` [build.gradle:12](). Releases require PGP signing, configured via the `signing` plugin [build.gradle:20]().

Sources: [build.gradle:12-20](), [.github/workflows/release.yml:18-23]()

---

