<!-- source: DeepWiki mcp.deepwiki.com · repo Vineflower/vineflower · page 9 Contributing Guide · fetched 2026-11-16 -->

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/PULL_REQUEST_TEMPLATE/bugfix.md](.github/PULL_REQUEST_TEMPLATE/bugfix.md)
- [.github/PULL_REQUEST_TEMPLATE/enhancement.md](.github/PULL_REQUEST_TEMPLATE/enhancement.md)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/snapshot.yml](.github/workflows/snapshot.yml)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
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
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleFileSaver.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleFileSaver.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/DirectoryResultSaver.java](src/org/jetbrains/java/decompiler/main/decompiler/DirectoryResultSaver.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/SingleFileSaver.java](src/org/jetbrains/java/decompiler/main/decompiler/SingleFileSaver.java)
- [src/org/jetbrains/java/decompiler/util/ZipFileCache.java](src/org/jetbrains/java/decompiler/util/ZipFileCache.java)

</details>



This guide provides comprehensive information for developers who want to contribute to Vineflower, a modern JVM decompiler. It covers the development setup, contribution workflow, code standards, and testing requirements.

## Development Environment Setup

### Prerequisites

- Java Development Kit (JDK) 17 or newer [build.gradle:28-35]()
- Git
- Gradle (wrapper is included in the repository) [gradle/wrapper/gradle-wrapper.properties:3-3]()

### Building the Project

1. Clone the repository:
```bash
git clone https://github.com/Vineflower/vineflower.git
cd vineflower
```

2. Build the project using the Gradle wrapper: [README.md:34-34]()
```bash
./gradlew build
```

3. Run the full test suite: [build.gradle:48-50]()
```bash
./gradlew test
```

The build produces multiple artifacts:
- `vineflower-slim.jar`: Core decompiler only [build.gradle:184-185]()
- `vineflower.jar`: Complete decompiler with bundled plugins [build.gradle:223-226]()

Sources: [build.gradle:28-35](), [build.gradle:184-185](), [build.gradle:223-226](), [README.md:34-34](), [gradle/wrapper/gradle-wrapper.properties:3-3]()

## Contribution Workflow

Vineflower follows a standard GitHub flow. Contributors should discuss significant changes on social platforms before implementation.

### Branch Strategy and PR Process

```mermaid
flowchart TD
    A["Find Issue/Feature"] --> B["Discuss on Social Platforms"]
    B --> C["Fork Repository"]
    C --> D["Create Branch from develop/1.xx.y"]
    D --> E["Implement Changes"]
    E --> F["Add Tests in testData/src/"]
    F --> G["Run ./gradlew test"]
    G --> H["Submit PR to develop branch"]
    H --> I["Address Review Feedback"]
    I --> J["PR Merged into develop"]
    
    style A stroke-width:2px
    style J stroke-width:2px
```

- **Target Branch**: Always target the latest `develop/1.xx.y` branch for pull requests [README.md:41-41](). The `master` branch is reserved for releases.
- **AI Policy**: Contributions must be the original work of the author. While AI tools can assist, the contributor is responsible for the correctness and style of the code.
- **License**: All contributions are licensed under the Apache License, Version 2.0 [build.gradle:1-1](), [gradlew:6-18]().

Sources: [README.md:41-41](), [build.gradle:1-1](), [gradlew:6-18]()

## Project Structure and Entities

This diagram maps the conceptual decompilation pipeline to specific code entities within the Vineflower codebase.

```mermaid
graph TB
    subgraph "Entry and IO"
        ConsoleDecompiler["ConsoleDecompiler (Main Entry)"]
        SingleFileSaver["SingleFileSaver (JAR/ZIP Output)"]
        DirectoryResultSaver["DirectoryResultSaver (Folder Output)"]
    end
    
    subgraph "Core Pipeline (MethodProcessor.codeToJava)"
        StructContext["StructContext (Bytecode Reading)"]
        ClassesProcessor["ClassesProcessor (Class Hierarchy)"]
        MethodProcessor["MethodProcessor (Orchestrator)"]
        ControlFlowGraph["ControlFlowGraph (CFG Construction)"]
        ExprProcessor["ExprProcessor (Expression Parsing)"]
    end
    
    subgraph "Plugins"
        KotlinPlugin["Kotlin Plugin (plugins/kotlin)"]
        VarRenaming["Variable Renaming (plugins/variable-renaming)"]
        IdeaNotNull["Idea NotNull (plugins/idea-not-null)"]
    end
    
    ConsoleDecompiler --> StructContext
    ConsoleDecompiler --> SingleFileSaver
    ConsoleDecompiler --> DirectoryResultSaver
    
    StructContext --> ClassesProcessor
    ClassesProcessor --> MethodProcessor
    MethodProcessor --> ControlFlowGraph
    MethodProcessor --> ExprProcessor
    
    KotlinPlugin -.-> ConsoleDecompiler
    VarRenaming -.-> ConsoleDecompiler
```

### Key Components

- **Main Entry**: `org.jetbrains.java.decompiler.main.decompiler.ConsoleDecompiler` is the CLI entry point [build.gradle:190-190]().
- **Result Savers**: `SingleFileSaver` [src/org/jetbrains/java/decompiler/main/decompiler/SingleFileSaver.java:20-20]() and `DirectoryResultSaver` [src/org/jetbrains/java/decompiler/main/decompiler/DirectoryResultSaver.java:15-15]() implement the `IResultSaver` interface to handle decompiled output.
- **Plugins**: Bundled plugins are located in the `plugins/` directory and include `kotlin`, `variable-renaming`, and `idea-not-null` [settings.gradle:14-21]().

Sources: [build.gradle:190-190](), [settings.gradle:14-21](), [src/org/jetbrains/java/decompiler/main/decompiler/SingleFileSaver.java:20-20](), [src/org/jetbrains/java/decompiler/main/decompiler/DirectoryResultSaver.java:15-15]()

## Coding Standards

### Code Style Guidelines

- **Instance Fields**: Always qualify with `this.` to distinguish from local variables.
- **Braces**: Always use braces for control flow statements (`if`, `for`, `while`), even for single-line blocks.
- **Finality**: Use `final` for variables and parameters where possible to ensure immutability.
- **Naming**: Follow standard Java conventions (UpperCamelCase for classes, camelCase for methods/variables).

### Recommended Resources

Contributors are encouraged to be familiar with:
- **JVM Specification**: Specifically Chapter 6 for bytecode instructions.
- **Graph Theory**: Concepts like Dominators, Post-dominators, and Irreducible Graphs.
- **SSA Form**: Static Single Assignment form used for variable analysis.

## Testing

Vineflower uses a regression-based testing framework that compares decompiler output against expected source files.

### Test Data Compilation

The project uses a custom Gradle setup to compile test data across multiple JDK versions [build.gradle:132-137]().

```mermaid
graph LR
    subgraph "testData/src/"
        J8["java8/"]
        J17["java17/"]
        J21["java21/"]
        Koltin["kt/"]
        Jasm["jasm/"]
    end
    
    subgraph "Gradle Tasks"
        TaskJ["compileTestDataJava..."]
        TaskJasm["compileTestDataJasm"]
    end
    
    J8 --> TaskJ
    J17 --> TaskJ
    J21 --> TaskJ
    Jasm --> TaskJasm
    
    TaskJ --> Output["testData/classes/"]
    TaskJasm --> Output
```

- **Adding a Test**: 
    1. Add a source file to `testData/src/java<version>/`.
    2. Run `./gradlew testDataClasses` to compile the bytecode [build.gradle:110-113]().
    3. Create a `.dec` file in the corresponding `testData/results/` directory containing the expected output.
- **JASM**: For tests requiring specific, possibly invalid, bytecode sequences, use the `.jasm` format in `testData/src/jasm/` [build.gradle:141-145]().

Sources: [build.gradle:110-113](), [build.gradle:132-137](), [build.gradle:141-145]()

## Build and CI/CD Process

The project uses GitHub Actions for continuous integration and deployment.

| Workflow | Trigger | Purpose |
| :--- | :--- | :--- |
| `build.yml` | Push, PR | Compiles and runs tests on JDK 17 and 21 [.github/workflows/build.yml:1-7]() |
| `snapshot.yml` | Push to `develop` | Publishes SNAPSHOT builds to Sonatype [.github/workflows/snapshot.yml:1-5]() |
| `release.yml` | Tag Push | Performs full release to Maven Central and Sonatype [.github/workflows/release.yml:1-6]() |

- **Version Management**: Versions are defined in `build.gradle` [build.gradle:60-60](). Local builds are suffixed with `+local` [build.gradle:63-63]().
- **Artifacts**: Releases include a `slim` JAR (core only) and an `all` JAR (with plugins) [build.gradle:184-185](), [build.gradle:223-226]().

Sources: [build.gradle:60-65](), [build.gradle:184-185](), [build.gradle:223-226](), [.github/workflows/build.yml:1-7](), [.github/workflows/snapshot.yml:1-5](), [.github/workflows/release.yml:1-6]()

---

