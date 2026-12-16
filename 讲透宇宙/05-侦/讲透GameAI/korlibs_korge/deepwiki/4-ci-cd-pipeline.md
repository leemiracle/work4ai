<!-- source: DeepWiki mcp.deepwiki.com · repo korlibs/korge · page 4 CI/CD Pipeline · fetched 2026-11-12 -->

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/DEPLOY.yml
- .github/workflows/TEST.yml
- .gitignore
- buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/KorgeJavaExec.kt
- e2e/e2e-test-multi/client/src/commonMain/kotlin/main.kt
- e2e/e2e-test-multi/gradle.properties
- korge-core/src/korlibs/kgl/KmlGlContext.kt
- korge-core/src@jvm/korlibs/render/DefaultGameWindowJvm.kt

</details>



This document describes the continuous integration and continuous deployment (CI/CD) pipeline for the KorGE game engine. It covers the automated testing across multiple platforms, artifact generation, and deployment processes. For information about the build system itself, see [Build System](#2).

## CI/CD Pipeline Overview

The KorGE CI/CD infrastructure consists of two primary GitHub Actions workflows:

1. **TEST workflow**: Validates code quality across multiple platforms
2. **DEPLOY workflow**: Handles artifact generation and publication to repositories

CI/CD Pipeline Architecture:

```mermaid
flowchart TD
    GitHub["GitHub Repository"] --> CI["CI/CD Pipeline"]
    CI --> TEST["TEST.yml Workflow"]
    CI --> DEPLOY["DEPLOY.yml Workflow"]
    
    TEST --> TestMatrix["Test Matrix"]
    TestMatrix --> iOSTest["iosX64Test"]
    TestMatrix --> JSTest["wasmJsBrowserTest/jsBrowserTest/jsDenoTest"]
    TestMatrix --> AndroidTest["connectedCheck"]
    TestMatrix --> JVMTest["jvmTest (macOS/Linux/Windows)"]
    
    TEST --> E2ETests["E2E Tests"]
    E2ETests --> Sandbox["korge-sandbox"]
    E2ETests --> HotReload["Hot Reload Testing"]
    E2ETests --> PackageFatJar["packageJvmFatJar"]
    
    DEPLOY --> MavenLocal["publishToMavenLocal"]
    DEPLOY --> GenerateArtifacts["generateArtifactsTarZstd"]
    DEPLOY --> MavenCentral["startReleasingMavenCentral"]
    DEPLOY --> PublishAll["publishAllPublicationsToMavenRepository"]
    DEPLOY --> ReleaseMaven["releaseMavenCentral"]
    DEPLOY --> GitHubRelease["GitHub Release"]
```

Sources: [.github/workflows/TEST.yml](), [.github/workflows/DEPLOY.yml]()

## Testing Workflow

The testing workflow (`TEST.yml`) is designed to verify code functionality across all supported platforms. It's triggered on pushes to main and release branches, as well as on pull requests targeting these branches.

### Test Matrix Configuration

The test matrix runs platform-specific test tasks in parallel across different operating systems:

| Platform | OS | Test Task | Additional Tasks |
|----------|-------|---------|-----------------|
| iOS | macOS | `iosX64Test` | `compileTestKotlinIosX64` |
| JavaScript | Ubuntu | `wasmJsBrowserTest` | `jsBrowserTest`, `jsDenoTest` |
| Android | Ubuntu | `connectedCheck` | `compileDebugAndroidTestSources` |
| JVM (macOS) | macOS | `jvmTest` | `compileTestKotlinJvm` |
| JVM (Linux) | Ubuntu | `jvmTest` | E2E tests, Sandbox tests |
| JVM (Windows) | Windows | `jvmTest` | `compileTestKotlinJvm` |

The workflow uses concurrency controls to cancel in-progress runs when new commits are pushed:

```mermaid
flowchart TD
    Trigger["Trigger: Push/PR"] --> Concurrency["Concurrency Group Check"]
    Concurrency -->|"Cancel in-progress"| NewBuild["Start New Build"]
    Concurrency -->|"Already running"| CancelOld["Cancel Old Build"]
    
    NewBuild --> Matrix["Test Matrix"]
    Matrix --> Platform["Platform-specific Setup"]
    Platform --> Environment["Set Environment Variables"]
    Environment --> RunTests["Run Test Tasks"]
    
    RunTests --> ArchiveResults["Archive Test Results (on failure)"]
    RunTests --> E2E{"E2E Tests?"}
    
    E2E -->|"Yes"| PublishLocal["Publish to Maven Local"]
    PublishLocal --> RunE2E["Run E2E Tests"]
    E2E -->|"No"| Done["Done"]
    RunE2E --> Done
```

Sources: [.github/workflows/TEST.yml:10-33]()

### Environment Configuration

Key environment variables control the test environment:

```
CI: true
SKIP_KORGE_SAMPLES: true
DISPLAY: ":99"
JAVA_VERSION: 21
JAVA_DISTRIBUTION: zulu
ENABLE_BENCHMARKS: false
```

Platform-specific flags are set conditionally:
- `DISABLE_KOTLIN_NATIVE`: Controls Kotlin/Native availability
- `DISABLE_ANDROID`: Controls Android test execution
- `DISABLE_SANDBOX`: Controls sandbox test execution

Sources: [.github/workflows/TEST.yml:14-40]()

### End-to-End Testing

The Linux JVM configuration includes additional end-to-end (E2E) tests that verify:

1. Sandbox compilation (`korge-sandbox:jvmJar`)
2. Maven local publication
3. Reference test execution
4. Hot reload functionality
5. Multi-module project configuration

These tests ensure the engine functions correctly in real-world scenarios and validate the configuration cache compatibility.

Sources: [.github/workflows/TEST.yml:63-70](), [e2e/e2e-test-multi/gradle.properties:1-3]()

## Deployment Workflow

The deployment workflow (`DEPLOY.yml`) handles the release process, including artifact generation and publication to repositories. It's triggered on tag pushes (tags starting with 'v') or manually through workflow dispatch.

### Deployment Process

```mermaid
flowchart TD
    Trigger["Trigger: Tag push or manual"] --> Checkout["Checkout Repository"]
    Checkout --> Setup["Setup Node.js and Java"]
    Setup --> GradlePrep["Prepare Gradle"]
    GradlePrep --> LocalPublish["publishToMavenLocal"]
    LocalPublish --> GenArtifacts["generateArtifactsTarZstd"]
    GenArtifacts --> MavenStaging["startReleasingMavenCentral"]
    MavenStaging --> PublishAll["publishAllPublicationsToMavenRepository"]
    PublishAll --> ReleaseMaven["releaseMavenCentral"]
    ReleaseMaven --> GitHubRelease["Create GitHub Release"]
```

Sources: [.github/workflows/DEPLOY.yml:24-45]()

### Environment Variables and Secrets

The deployment workflow requires several environment variables and secrets:

| Variable/Secret | Purpose |
|-----------------|---------|
| `FORCED_VERSION` | Version to use (from tag or input) |
| `ORG_GRADLE_PROJECT_signingKey` | GPG signing key |
| `ORG_GRADLE_PROJECT_signingPassword` | GPG signing password |
| `SONATYPE_USERNAME` | Sonatype repository username |
| `SONATYPE_PASSWORD` | Sonatype repository password |

Sources: [.github/workflows/DEPLOY.yml:13-21]()

### Artifact Generation

The workflow generates several types of artifacts:

1. Maven artifacts for all supported platforms (JVM, JS, Native)
2. Compressed archive (.tar.zstd) for binary distribution
3. GitHub release with attached artifacts

The `stagedRepositoryId` file is tracked in `.gitignore` to store the Maven Central staging repository ID during the release process.

Sources: [.github/workflows/DEPLOY.yml:35-45](), [.gitignore:25]()

## Headless Testing Support

For CI environments, KorGE provides headless testing with the `KORGE_HEADLESS` environment variable:

```kotlin
actual fun CreateDefaultGameWindow(config: GameWindowCreationConfig): GameWindow = when {
    System.getenv("KORGE_HEADLESS") == "true" -> AwtOffscreenGameWindow(config)
    else -> AwtGameWindow(config)
}
```

This enables testing in environments without graphical displays by using an offscreen rendering context.

Sources: [korge-core/src@jvm/korlibs/render/DefaultGameWindowJvm.kt:6-9]()

## Hot Reload Testing

KorGE supports hot code reloading for rapid development, which is tested in the CI pipeline:

```mermaid
flowchart LR
    Gradle["Gradle --watch-fs"] --> Compile["compileKotlinJvm"]
    Compile --> Notify["compileKotlinJvmAndNotify"]
    Notify --> Agent["KorgeReloadAgent"]
    Agent --> Running["Running Application"]
    Running --> Redefinition["Class Redefinition"]
```

The `KorgeJavaExecWithAutoreload` class configures hot reloading by:
1. Setting up a Java agent for class redefinition
2. Configuring Gradle with `--watch-fs` to monitor file changes
3. Enabling configuration cache for faster incremental builds
4. Configuring the environment with `KORGE_AUTORELOAD=true`

Sources: [buildSrc/src/main/kotlin/korlibs/korge/gradle/targets/jvm/KorgeJavaExec.kt:19-120](), [.github/workflows/TEST.yml:67-68]()

## Integration with Other Systems

The CI/CD pipeline integrates with other KorGE systems:

1. **Build System** ([#2](#2)): Uses Gradle tasks for compilation, testing, and artifact generation
2. **Gradle Plugin System** ([#2.2](#2.2)): Leverages KorGE Gradle plugins for platform-specific building
3. **Multiplatform Support** ([#3](#3)): Tests across all supported platforms (JVM, JS, Native, Android, iOS)
4. **Resource Processing** ([#5.3](#5.3)): Verifies resource processing in end-to-end tests

This integration ensures all components of the engine work together correctly.

Sources: [.github/workflows/TEST.yml](), [.github/workflows/DEPLOY.yml]()

---

