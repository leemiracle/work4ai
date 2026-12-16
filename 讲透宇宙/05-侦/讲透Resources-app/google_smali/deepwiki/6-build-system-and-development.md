<!-- source: DeepWiki mcp.deepwiki.com · repo google/smali · page 6 Build System and Development · fetched 2026-11-16 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AUTHORS](AUTHORS)
- [README.md](README.md)
- [baksmali/build.gradle](baksmali/build.gradle)
- [build.gradle](build.gradle)
- [dexlib2/accessorTestGenerator/build.gradle](dexlib2/accessorTestGenerator/build.gradle)
- [dexlib2/build.gradle](dexlib2/build.gradle)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [settings.gradle](settings.gradle)
- [smali/build.gradle](smali/build.gradle)
- [util/build.gradle](util/build.gradle)

</details>



This document covers the build infrastructure, development workflow, and toolchain integration for the smali toolkit. It provides an overview of the multi-project Gradle build system, code generation processes, and artifact publishing pipeline. For detailed information about specific build configurations, see [Gradle Build System](#6.1). For Android-specific build integration, see [Android Build Integration](#6.2). For development environment setup, see [IDE Support (smalidea)](#6.3).

## Project Structure and Module Dependencies

The smali repository uses a multi-project Gradle build system that coordinates four main publishable modules along with supporting components. The build is structured as a hierarchical dependency graph where core libraries are consumed by higher-level tools.

```mermaid
graph TD
    ROOT["build.gradle<br/>Root Project"] --> SETTINGS["settings.gradle<br/>Project Structure"]
    
    ROOT --> UTIL["util<br/>Shared Utilities"]
    ROOT --> DEXLIB2["dexlib2<br/>Core DEX Library"] 
    ROOT --> SMALI["smali<br/>Assembler Tool"]
    ROOT --> BAKSMALI["baksmali<br/>Disassembler Tool"]
    ROOT --> ATG["dexlib2:accessorTestGenerator<br/>Test Generation"]
    
    SMALI --> DEXLIB2
    SMALI --> UTIL
    BAKSMALI --> DEXLIB2
    BAKSMALI --> UTIL
    UTIL --> DEXLIB2
    ATG --> UTIL
    
    SMALI --> SMALI_JAR["smali-x.y.z-fat.jar"]
    BAKSMALI --> BAKSMALI_JAR["baksmali-x.y.z-fat.jar"]
    
    ROOT --> MAVEN["Google Maven<br/>Published Artifacts"]
    SMALI --> MAVEN
    BAKSMALI --> MAVEN
    DEXLIB2 --> MAVEN
    UTIL --> MAVEN
```

**Sources:** [build.gradle:70-71](), [settings.gradle:1](), [smali/build.gradle:83-84](), [baksmali/build.gradle:49-50](), [util/build.gradle:40]()

The `maven_release_projects` configuration in the root build file defines which modules are published to Maven repositories: `smali`, `baksmali`, `dexlib2`, and `util`.

## Build Configuration and Version Management

The build system implements sophisticated version management that differentiates between development and release builds. Version numbering follows semantic versioning with additional metadata for development builds.

```mermaid
graph LR
    VERSION["version = '3.0.9'"] --> RELEASE_CHECK{"gradle.startParameter.taskNames<br/>contains 'release'?"}
    
    RELEASE_CHECK -->|No| DEV_BUILD["Development Build"]
    RELEASE_CHECK -->|Yes| RELEASE_BUILD["Release Build"]
    
    DEV_BUILD --> GIT_INFO["JGit Integration<br/>Get commit hash"]
    GIT_INFO --> DIRTY_CHECK{"Git working tree<br/>clean?"}
    DIRTY_CHECK -->|No| DIRTY_VERSION["version-aaaaaaaa-dirty"]
    DIRTY_CHECK -->|Yes| CLEAN_VERSION["version-aaaaaaaa"]
    
    RELEASE_BUILD --> JCOMMANDER_NEW["JCommander 1.64"]
    DEV_BUILD --> JCOMMANDER_OLD["JCommander 1.48"]
    
    DIRTY_VERSION --> FAT_JAR["Fat JAR Generation"]
    CLEAN_VERSION --> FAT_JAR
```

**Sources:** [build.gradle:33-59](), [build.gradle:198-205]()

The build automatically appends Git commit information to development versions using the JGit library, enabling traceability of unofficial builds while maintaining clean version numbers for releases.

## Code Generation Pipeline

The smali build process incorporates multiple code generation steps that transform grammar definitions and finite state machines into Java source code. This pipeline is essential for processing Smali assembly language.

```mermaid
graph TD
    GRAMMAR_SRC["smaliParser.g<br/>ANTLR Grammar"] --> ANTLR_TASK["generateGrammarSource<br/>ANTLR Plugin"]
    LEXER_SRC["smaliLexer.jflex<br/>JFlex Definition"] --> JFLEX_TASK["jflex<br/>JFlex Plugin"]
    RAGEL_SRC["SyntheticAccessorFSM.rl<br/>Ragel Definition"] --> RAGEL_TASK["ragel<br/>Manual Task"]
    
    ANTLR_TASK --> JAVA_SRC["Generated Java Sources<br/>com/android/tools/smali/smali/"]
    JFLEX_TASK --> JAVA_SRC
    RAGEL_TASK --> FSM_JAVA["SyntheticAccessorFSM.java"]
    
    JAVA_SRC --> COMPILE["compileJava"]
    FSM_JAVA --> COMPILE
    
    COMPILE --> JAR["jar<br/>Standard Library JAR"]
    COMPILE --> FAT_JAR["fatJar<br/>Self-contained Executable"]
    
    TOKENS["Generated .tokens files"] --> RESOURCES["processResources"]
    RESOURCES --> JAR
```

**Sources:** [smali/build.gradle:31-32](), [smali/build.gradle:125-131](), [dexlib2/build.gradle:109-116](), [smali/build.gradle:95-97]()

The `generateGrammarSource` task produces both Java parser classes and `.tokens` files that are included as resources in the final JAR artifacts.

## Artifact Generation and Distribution

The build system creates multiple types of artifacts for different consumption patterns, including standard library JARs for programmatic use and self-contained "fat" JARs for command-line execution.

| Artifact Type | Module | Description | Main Class |
|---------------|--------|-------------|------------|
| Standard JAR | All modules | Library for programmatic use | N/A |
| Fat JAR | smali | Self-contained assembler | `com.android.tools.smali.smali.Main` |
| Fat JAR | baksmali | Self-contained disassembler | `com.android.tools.smali.baksmali.Main` |
| ProGuard JAR | smali | Minimized executable | Same as fat JAR |
| ProGuard JAR | baksmali | Minimized executable | Same as fat JAR |

**Sources:** [smali/build.gradle:100-118](), [baksmali/build.gradle:63-81](), [smali/build.gradle:148-170](), [baksmali/build.gradle:99-122]()

Fat JARs include all runtime dependencies and create symbolic links (`smali.jar`, `baksmali.jar`) for convenient command-line access on Unix-like systems.

## Maven Publishing and Release Pipeline

The publishing system integrates with Google's infrastructure for official releases while supporting local development workflows. The configuration handles both snapshot and release versions with appropriate repository selection.

```mermaid
graph TD
    POM_CONFIG["POM Configuration<br/>Metadata & SCM"] --> MAVEN_PUB["MavenPublication<br/>mavenJava"]
    SOURCE_JAR["withSourcesJar()"] --> MAVEN_PUB
    JAVADOC_JAR["withJavadocJar()"] --> MAVEN_PUB
    
    MAVEN_PUB --> SIGNING["Signing<br/>Required for publish task"]
    SIGNING --> REPO_SELECT{"Repository Selection"}
    
    REPO_SELECT -->|Local Dev| MAVEN_LOCAL["publishToMavenLocal"]
    REPO_SELECT -->|Release| SONATYPE["Sonatype OSS<br/>oss.sonatype.org"]
    REPO_SELECT -->|Google| GOOGLE_MAVEN["Google Maven<br/>maven.google.com"]
    
    RELEASE_TASK["release task"] --> MAVEN_PUB
    GOOGLE_INFRA["Google R8 Infrastructure<br/>tools/trigger.py --smali"] --> GOOGLE_MAVEN
```

**Sources:** [build.gradle:119-195](), [README.md:61-84](), [build.gradle:143-168]()

Official releases are managed through Google's R8 repository infrastructure using the `tools/trigger.py` script, while the local build system supports development and testing workflows.

## Development Workflow and Testing

The build system provides several convenience targets and configurations to support different development scenarios, from rapid iteration to comprehensive testing.

```mermaid
graph LR
    DEV_TASKS["Development Tasks"] --> ASSEMBLE["./gradlew assemble<br/>Build all modules"]
    DEV_TASKS --> TEST["./gradlew test<br/>Run all tests"]
    DEV_TASKS --> FAT_BUILD["./gradlew smali:fatJar<br/>Create executable JARs"]
    
    FAST_TASKS["Fast Build Tasks"] --> FASTBUILD["./gradlew fastbuild<br/>Skip javadoc and tests"]
    FAST_TASKS --> FB["./gradlew fb<br/>Alias for fastbuild"]
    
    TESTING["Testing Pipeline"] --> UNIT_TESTS["Unit Tests<br/>JUnit 4.12"]
    TESTING --> MOCKITO["Mocking<br/>Mockito 5.12.0"]
    TESTING --> ACCESSOR_TESTS["Accessor Tests<br/>Generated DEX files"]
```

**Sources:** [baksmali/build.gradle:126-138](), [README.md:24-49](), [build.gradle:102-103](), [dexlib2/build.gradle:128-143]()

The `fastbuild` task optimizes the development cycle by conditionally skipping time-intensive operations like Javadoc generation and comprehensive test execution.

---

