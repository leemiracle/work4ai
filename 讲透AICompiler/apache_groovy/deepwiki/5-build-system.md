<!-- source: DeepWiki mcp.deepwiki.com · repo apache/groovy · page 5 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [build-logic/build.gradle](build-logic/build.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-asciidoctor.gradle](build-logic/src/main/groovy/org.apache.groovy-asciidoctor.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-bad-practices-detection.gradle](build-logic/src/main/groovy/org.apache.groovy-bad-practices-detection.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-base.gradle](build-logic/src/main/groovy/org.apache.groovy-base.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-core.gradle](build-logic/src/main/groovy/org.apache.groovy-core.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-dep-updates.gradle](build-logic/src/main/groovy/org.apache.groovy-dep-updates.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-distribution.gradle](build-logic/src/main/groovy/org.apache.groovy-distribution.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-library.gradle](build-logic/src/main/groovy/org.apache.groovy-library.gradle)
- [build-logic/src/main/groovy/org.apache.groovy-published-library.gradle](build-logic/src/main/groovy/org.apache.groovy-published-library.gradle)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/GroovyLibraryExtension.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/GroovyLibraryExtension.groovy)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/JarJarTask.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/JarJarTask.groovy)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/PerformanceTestsExtension.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/PerformanceTestsExtension.groovy)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/ReleaseInfoGenerator.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/ReleaseInfoGenerator.groovy)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/SharedConfiguration.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/SharedConfiguration.groovy)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/SwingBuilderWidgetDocTask.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/SwingBuilderWidgetDocTask.groovy)
- [build-logic/src/main/groovy/org/apache/groovy/gradle/Versions.groovy](build-logic/src/main/groovy/org/apache/groovy/gradle/Versions.groovy)
- [build-logic/src/main/resources/org/apache/groovy/gradle/GenerateSwingBuilderWidgetDocs.groovy](build-logic/src/main/resources/org/apache/groovy/gradle/GenerateSwingBuilderWidgetDocs.groovy)
- [build.gradle](build.gradle)
- [gradle.properties](gradle.properties)
- [gradle/eclipse.gradle](gradle/eclipse.gradle)
- [gradle/verification-keyring.keys](gradle/verification-keyring.keys)
- [gradle/verification-metadata.xml](gradle/verification-metadata.xml)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [src/spec/doc/assets/css/theme.css](src/spec/doc/assets/css/theme.css)
- [src/spec/doc/assets/js/theme-switcher.js](src/spec/doc/assets/js/theme-switcher.js)
- [src/test/groovy/bugs/Groovy10461.groovy](src/test/groovy/bugs/Groovy10461.groovy)
- [subprojects/binary-compatibility/build.gradle](subprojects/binary-compatibility/build.gradle)
- [subprojects/groovy-all/build.gradle](subprojects/groovy-all/build.gradle)
- [subprojects/groovy-binary/build.gradle](subprojects/groovy-binary/build.gradle)
- [subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/c/DescendantF.groovy](subprojects/groovy-groovydoc/src/test/groovy/org/codehaus/groovy/tools/groovydoc/testfiles/c/DescendantF.groovy)
- [subprojects/groovy-jsr223/src/spec/doc/_integrating-jsr223.adoc](subprojects/groovy-jsr223/src/spec/doc/_integrating-jsr223.adoc)
- [subprojects/groovy-servlet/src/spec/doc/servlet-userguide.adoc](subprojects/groovy-servlet/src/spec/doc/servlet-userguide.adoc)
- [subprojects/groovy-servlet/src/spec/test/servlet/GroovyServletTest.groovy](subprojects/groovy-servlet/src/spec/test/servlet/GroovyServletTest.groovy)
- [subprojects/groovy-swing/src/spec/doc/_swing-builder-widgets.adoc](subprojects/groovy-swing/src/spec/doc/_swing-builder-widgets.adoc)
- [subprojects/groovy-swing/src/spec/doc/_swing-builder.adoc](subprojects/groovy-swing/src/spec/doc/_swing-builder.adoc)
- [subprojects/groovy-test-junit5/src/test/groovy/JQwikTest.groovy](subprojects/groovy-test-junit5/src/test/groovy/JQwikTest.groovy)
- [subprojects/performance/build.gradle](subprojects/performance/build.gradle)
- [subprojects/tests-preview/build.gradle](subprojects/tests-preview/build.gradle)
- [subprojects/tests-preview/src/test/groovy/groovy/bugs/vm14/Groovy9505.groovy](subprojects/tests-preview/src/test/groovy/groovy/bugs/vm14/Groovy9505.groovy)
- [versions.properties](versions.properties)

</details>



The Apache Groovy build system is based on Gradle and provides the foundation for building, testing, and distributing the Groovy language and its modules. This page describes the structure and key components of the build system, how dependencies are managed, and the main build workflows.

## Overview

Apache Groovy uses a Gradle-based build system with a multi-project structure. The build system manages a complex set of interdependent modules, handles dependency management, and provides various tasks for building, testing, and releasing the Groovy language.

```mermaid
flowchart TB
    subgraph "Main Build Configuration"
        direction LR
        BuildGradle["build.gradle"]
        SettingsGradle["settings.gradle"]
        GradleProperties["gradle.properties"]
        Versions["versions.properties"]
    end

    subgraph "Build Logic (Code Entity Space)"
        direction LR
        BuildLogic["build-logic/"]
        CustomPlugins["org.apache.groovy-core\norg.apache.groovy-library\norg.apache.groovy-base"]
    end

    subgraph "Project Structure"
        direction LR
        RootProject["Root Project (groovy-core)"]
        Subprojects["Subprojects (groovy-json, groovy-xml, etc.)"]
    end

    subgraph "Gradle Wrapper"
        direction LR
        GradleW["gradlew/gradlew.bat"]
        WrapperJar["gradle-wrapper.jar"]
        WrapperProps["gradle-wrapper.properties"]
    end

    BuildGradle --> RootProject
    SettingsGradle --> Subprojects
    Versions --> BuildGradle
    GradleProperties --> BuildGradle
    BuildLogic --> CustomPlugins
    CustomPlugins --> BuildGradle
    GradleW --> WrapperJar
    WrapperJar --> WrapperProps
```

Sources: [build.gradle:1-28](), [gradle.properties:1-55](), [versions.properties:1-73](), [gradle/wrapper/gradle-wrapper.properties:1-8]()

For deep technical details on the Gradle setup, see [Gradle Configuration](#5.1).

## Project Structure

Apache Groovy is organized as a multi-project Gradle build. The root project represents the core Groovy language (`groovy-core`), while specialized features are moved into subprojects.

```mermaid
flowchart TB
    Root["Root Project (groovy)"] --> Core["Core (groovy-core)"]
    Root --> Modules["Submodules (subprojects/)"]
    
    Modules --> JSON["groovy-json"]
    Modules --> XML["groovy-xml"]
    Modules --> SQL["groovy-sql"]
    Modules --> Test["groovy-test"]
    Modules --> GINQ["groovy-ginq"]
    Modules --> Macro["groovy-macro"]
    Modules --> Others["..."]
    
    Root -.-> BuildLogic["build-logic/ (Convention Plugins)"]
```

Sources: [build.gradle:154-161](), [build-logic/build.gradle:1-22](), [subprojects/performance/build.gradle:19-21]()

The build logic is encapsulated in the `build-logic` subproject, which defines custom convention plugins like `org.apache.groovy-core` and `org.apache.groovy-library` [build-logic/build.gradle:20-22]().

## Gradle Configuration

The project uses the Gradle Wrapper to ensure build reproducibility [gradle/wrapper/gradle-wrapper.properties:3-3](). Key build parameters are tuned in `gradle.properties`, including:
* **Target Bytecode**: Set to JDK 17 [gradle.properties:20-21]().
* **Memory Settings**: Specific allocations for `groovyc` and `javac` [gradle.properties:31-33]().
* **Performance**: Parallel execution and build caching are enabled by default [gradle.properties:41-45]().

For details on convention plugins and specific build tasks, see [Gradle Configuration](#5.1).

## Dependency Management

Groovy centralizes its third-party library versions in `versions.properties` [versions.properties:1-73]().

### Repackaging (JarJar)
To prevent classpath conflicts (shadowing), Groovy repackages several critical dependencies using `JarJarTask`. This includes `asm`, `antlr4`, and `picocli` [build.gradle:39-42](). These are relocated to the `groovyjarjar` namespace.

### Verification
The build enforces dependency integrity via `verification-metadata.xml`, which stores PGP keys and checksums for all external artifacts [gradle/verification-metadata.xml:45-101]().

For details on versioning and the jarjar process, see [Dependency Management](#5.2).

## CI/CD and Quality Workflows

The project utilizes GitHub Actions for its continuous integration pipeline. This includes:
* **Multi-JDK Testing**: Validation across different Java versions.
* **Binary Compatibility**: Using `japicmp` to ensure the current build doesn't break APIs relative to a baseline version (e.g., `latest5`) [subprojects/binary-compatibility/build.gradle:40-45]().
* **Performance Benchmarking**: JMH-based tests for core language features [subprojects/performance/build.gradle:23-30]().
* **Code Quality**: Integration with SonarQube and SpotBugs [build.gradle:23-28]().

For details on CI/CD pipelines and quality checks, see [CI/CD and Quality Workflows](#5.3).

## Distribution and Documentation

The `groovy-binary` subproject aggregates all modules into a cohesive distribution [subprojects/groovy-binary/build.gradle:21-25]().

| Output Type | Source Task/Entity | Description |
| :--- | :--- | :--- |
| **Binary ZIP** | `distSpec` | Includes `lib/`, `bin/`, and `conf/` [subprojects/groovy-binary/build.gradle:80-118]() |
| **Javadoc** | `javadocAll` | Aggregated Java API docs [subprojects/groovy-binary/build.gradle:135-136]() |
| **Groovydoc** | `groovydocAll` | Aggregated Groovy API docs [subprojects/groovy-binary/build.gradle:137-139]() |
| **User Guide** | `asciidoctor` | Documentation generated from Asciidoc [subprojects/groovy-binary/build.gradle:42-48]() |

```mermaid
flowchart LR
    subgraph "Aggregation (Code Entity Space)"
        DocAgg["docAggregation"]
        Dist["distribution"]
    end

    Core["Core JAR"] --> Dist
    Submodules["Submodule JARs"] --> Dist
    GDK["DefaultGroovyMethods"] --> DocAgg
    
    Dist --> Zip["groovy-bin.zip"]
    DocAgg --> Site["Documentation Site"]
```

Sources: [subprojects/groovy-binary/build.gradle:33-40](), [subprojects/groovy-binary/build.gradle:50-73]()

For information on the documentation generation tools, see [Developer Tools](#8).

---

