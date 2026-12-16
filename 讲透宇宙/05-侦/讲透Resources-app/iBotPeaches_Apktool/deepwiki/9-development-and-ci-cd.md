<!-- source: DeepWiki mcp.deepwiki.com · repo iBotPeaches/Apktool · page 9 Development and CI/CD · fetched 2026-11-16 -->

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/analyze.yml](.github/workflows/analyze.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/gradle.yml](.github/workflows/gradle.yml)
- [README.md](README.md)
- [gradle/scripts/publishing.gradle](gradle/scripts/publishing.gradle)

</details>



## Purpose and Scope

This document provides an overview of Apktool's development workflows and continuous integration/continuous deployment (CI/CD) infrastructure. It covers automated testing, multi-platform build validation, security analysis, and artifact generation processes that run on every code change.

As a parent page, this document gives a high-level summary. For detailed GitHub Actions workflows, build matrices, and pre-verification steps, see [CI/CD Pipeline](#9.1). For testing infrastructure details, base classes, and fixture patterns, see [Testing Framework](#9.2). For notable regression tests categorized by theme, see [Regression Test Catalog](#9.3). For Gradle build configurations, see [Gradle Build Configuration](#8.1). For manual release procedures, see [Release Process](#8.4).

Sources: [.github/workflows/build.yml:1-125](), [.github/workflows/analyze.yml:1-37]()

## Development Workflow Overview

Apktool follows a standard GitHub-based development workflow with automated CI/CD processes triggered on code changes. The development cycle consists of local development via Gradle, continuous integration on GitHub Actions across multiple OS/JDK combinations, static analysis via CodeQL, and binary verification of `aapt2` executables [.github/workflows/build.yml:25-73](), [.github/workflows/analyze.yml:11-37]().

### Workflow Integration Diagram

```mermaid
title "Workflow Integration to Code Entities"
flowchart TB
    subgraph "LocalDevelopment"
        Dev["Developer"]
        LocalBuild["Gradle Build Tasks<br/>./gradlew build shadowJar proguard"]
        Commit["git commit"]
    end
    
    subgraph "GitHubActionsWorkflows"
        Push["git push / PR"]
        BuildWorkflow[".github/workflows/build.yml"]
        AnalyzeWorkflow[".github/workflows/analyze.yml"]
        GradleWorkflow[".github/workflows/gradle.yml"]
    end
    
    subgraph "TestAndVerificationInfrastructure"
        AaptVerify["AAPT2 Binary Verification<br/>brut.apktool/apktool-lib/src/main/resources/prebuilt/"]
        TestRunner["BaseTest Suite<br/>brut.androlib.BaseTest"]
    end
    
    subgraph "ArtifactsAndPublishing"
        ArtifactGen["apktool.jar Generation<br/>brut.apktool/apktool-cli/build/libs/"]
        Publishing["Maven Central Publishing<br/>gradle/scripts/publishing.gradle"]
    end
    
    Dev --> LocalBuild
    LocalBuild --> Commit
    Commit --> Push
    Push --> BuildWorkflow
    Push --> AnalyzeWorkflow
    Push --> GradleWorkflow
    
    BuildWorkflow --> AaptVerify
    AaptVerify --> TestRunner
    TestRunner --> ArtifactGen
    ArtifactGen --> Publishing
```

Sources: [.github/workflows/build.yml:1-125](), [.github/workflows/analyze.yml:1-37](), [.github/workflows/gradle.yml:1-24](), [brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:39-164](), [gradle/scripts/publishing.gradle:1-38]()

## Continuous Integration Architecture

The CI system is implemented using GitHub Actions workflows organized into three primary pipelines:

| Workflow | File | Trigger | Purpose |
| :--- | :--- | :--- | :--- |
| **CI** | `.github/workflows/build.yml` | Push to `main`, PRs with code changes | Main build/test pipeline with multi-platform validation [.github/workflows/build.yml:1-16]() |
| **Gradle Validate** | `.github/workflows/gradle.yml` | Changes to `gradle-wrapper.jar` | Validates Gradle wrapper integrity [.github/workflows/gradle.yml:1-10]() |
| **Analyze** | `.github/workflows/analyze.yml` | Push/PR to `main` | CodeQL security scanning [.github/workflows/analyze.yml:1-6]() |

### Concurrency Control

All workflows implement concurrency groups to cancel in-progress runs when new commits are pushed:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

For detailed descriptions of job definitions, matrix strategies, and artifact publishing steps, see [CI/CD Pipeline](#9.1).

Sources: [.github/workflows/build.yml:17-19](), [.github/workflows/gradle.yml:11-13](), [.github/workflows/analyze.yml:7-9]()

## Build and Test Automation Overview

### AAPT Binary Verification

Before running the main build matrix, the CI system verifies that all embedded `aapt2` binaries under `brut.apktool/apktool-lib/src/main/resources/prebuilt/` are executable and properly linked across macOS, Linux, and Windows [.github/workflows/build.yml:21-60](). For details on pre-verification, see [CI/CD Pipeline](#9.1).

### Build Matrix and Test Infrastructure

The core build job `build-and-test-with-Java-8-and-later` evaluates a matrix of operating systems (`ubuntu-latest`, `macOS-latest`, `windows-latest`) and test JDK versions (`8`, `11`, `17`, `21`, `25`) [.github/workflows/build.yml:61-72]().

The test suite relies heavily on `BaseTest` (`brut.androlib.BaseTest`), which sets up XMLUnit protections, temporary directories via `OS.createTempDirectory()`, binary folder comparisons, and framework cleanups [.github/apktool-lib/src/test/java/brut/androlib/BaseTest.java:39-190]().

### Testing Architecture Diagram

```mermaid
title "Testing Infrastructure Mapping to BaseTest"
flowchart LR
    subgraph "TestCases"
        BuildAndDecode["BuildAndDecodeTest"]
        RegressionTests["Regression Tests"]
    end
    
    subgraph "BaseInfrastructure"
        BaseTest["brut.androlib.BaseTest"]
        ConfigInit["Config Initialization<br/>brut.androlib.Config"]
        TmpDir["Temporary Directory<br/>brut.util.OS.createTempDirectory()"]
    end
    
    subgraph "AssertionsAndComparisons"
        XmlUnit["XMLUnit XMLAssert<br/>compareXmlFiles()"]
        BinaryComp["Binary Folder Check<br/>compareBinaryFolder()"]
        FrameworkClean["Framework Cleanup<br/>brut.androlib.res.Framework"]
    end
    
    BuildAndDecode --> BaseTest
    RegressionTests --> BaseTest
    
    BaseTest --> ConfigInit
    BaseTest --> TmpDir
    
    BaseTest --> XmlUnit
    BaseTest --> BinaryComp
    BaseTest --> FrameworkClean
```

For detailed testing patterns, XML comparison strategies, and resource fixtures, see [Testing Framework](#9.2). For specific bug regressions cataloged by theme, see [Regression Test Catalog](#9.3).

Sources: [.github/workflows/build.yml:61-91](), [brut.apktool/apktool-lib/src/test/java/brut.androlib/BaseTest.java:39-190]()

## Artifact Generation and Security Analysis

Upon successful test execution, artifacts such as `apktool.jar` are packaged from `brut.apktool/apktool-cli/build/libs/` [.github/workflows/build.yml:122-125](). Formal releases utilize Maven Central publishing via the `com.vanniktech.maven.publish` plugin [gradle/scripts/publishing.gradle:1-38](). 

Security and static code quality analysis are continuously maintained via CodeQL scanning (`.github/workflows/analyze.yml`) and wrapper validation (`.github/workflows/gradle.yml`) [.github/workflows/analyze.yml:1-37](), [.github/workflows/gradle.yml:1-24](). For further details on artifact publishing and vulnerability scanning, see [CI/CD Pipeline](#9.1).

Sources: [.github/workflows/build.yml:92-125](), [.github/workflows/analyze.yml:1-37](), [.github/workflows/gradle.yml:1-24](), [gradle/scripts/publishing.gradle:1-38]()

---

