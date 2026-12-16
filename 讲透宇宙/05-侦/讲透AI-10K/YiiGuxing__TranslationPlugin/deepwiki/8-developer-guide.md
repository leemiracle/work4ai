<!-- source: DeepWiki mcp.deepwiki.com · repo YiiGuxing/TranslationPlugin · page 8 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/bug_report_zh.yml](.github/ISSUE_TEMPLATE/bug_report_zh.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/feature_request_zh.yml](.github/ISSUE_TEMPLATE/feature_request_zh.yml)
- [.github/labels.json](.github/labels.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/issues.yml](.github/workflows/issues.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/snapshot.yml](.github/workflows/snapshot.yml)
- [.run/Run Plugin.run.xml](.run/Run Plugin.run.xml)
- [build.gradle.kts](build.gradle.kts)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Logs.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Logs.kt)

</details>



This guide provides technical guidance for developers who want to contribute to the Translation Plugin. It covers the build system, continuous integration, issue management, and general contributing guidelines.

## 1. Build System

The project uses Gradle with the Kotlin DSL for its build system. It leverages the [Gradle IntelliJ Plugin](https://github.com/JetBrains/gradle-intellij-plugin) to manage the development environment and plugin distribution.

### 1.1 Versioning Logic
The plugin follows Semantic Versioning (SemVer) with a custom logic for pre-releases and snapshots. Versions are composed of a major version, an optional pre-release part (e.g., `-alpha.1` or `-SNAPSHOT.230401`), and optional build metadata.

| Component | Source Property | File Citation |
| :--- | :--- | :--- |
| **Major Version** | `pluginMajorVersion` | [build.gradle.kts:35-35]() |
| **Pre-release** | `pluginPreReleaseVersion` | [build.gradle.kts:28-32]() |
| **Build Metadata** | `pluginBuildMetadata` | [build.gradle.kts:33-34]() |
| **Snapshot Logic** | `autoSnapshotVersion` | [build.gradle.kts:22-27]() |

### 1.2 Dependency Management
External dependencies are centralized in a version catalog. Key libraries include:
*   **HTML Parsing**: `jsoup` [gradle/libs.versions.toml:19-19]()
*   **Database**: `dbutils` [gradle/libs.versions.toml:20-20]()
*   **Communication**: `websocket` [gradle/libs.versions.toml:23-23]()
*   **Audio**: `mp3spi` [gradle/libs.versions.toml:21-21]()

For more details on tasks like `patchPluginXml`, `signPlugin`, and release channels, see the **[Build System](#8.1)** child page.

Sources: [build.gradle.kts:8-55](), [gradle/libs.versions.toml:1-30]()

## 2. Continuous Integration (CI/CD)

The project utilizes GitHub Actions to automate testing, verification, and deployment.

### 2.1 Build and Verification Pipeline
The `Build` workflow ([.github/workflows/build.yml]()) runs on every push to `master`/`next` and on all pull requests.

```mermaid
graph TD
    Trigger["Push / Pull Request"] --> Fetch["Fetch Sources"]
    Fetch --> Setup["Setup Java 17 & Gradle"]
    Setup --> BuildTask["./gradlew buildPlugin"]
    BuildTask --> TestTask["./gradlew check (Tests & Kover)"]
    TestTask --> VerifyTask["./gradlew runPluginVerifier"]
    VerifyTask --> Artifact["Upload Plugin Artifact"]
```

### 2.2 Release and Snapshot Channels
*   **Releases**: Triggered by publishing a GitHub Release. The workflow signs the plugin, patches the `CHANGELOG.md`, and publishes to the JetBrains Marketplace [ .github/workflows/release.yml:81-87]().
*   **Snapshots**: Pushes to `**/snapshot/*` branches trigger the `Snapshot` workflow, which publishes to the custom `snapshot` channel [ .github/workflows/snapshot.yml:46-51]().

For detailed workflow steps and secret management, see the **[Build System](#8.1)** child page.

Sources: [.github/workflows/build.yml:13-54](), [.github/workflows/release.yml:5-13](), [.github/workflows/snapshot.yml:4-13]()

## 3. Issue Management

Issue tracking is standardized through GitHub Issue Templates and automated triage.

### 3.1 Issue Templates
The project provides structured YAML templates for:
*   **Bug Reports**: (English/Chinese) Requires version, engine, and environment details [ .github/ISSUE_TEMPLATE/bug_report.yml:1-66]().
*   **Feature Requests**: (English/Chinese) Focuses on proposed solutions and additional context [ .github/ISSUE_TEMPLATE/feature_request_zh.yml:1-33]().

### 3.2 Automated Triage
The `Issues` workflow ([.github/workflows/issues.yml]()) automatically labels and closes issues based on patterns defined in `labels.json`.

```mermaid
graph LR
    subgraph "Code Entities"
        L_JSON[".github/labels.json"]
        I_WF[".github/workflows/issues.yml"]
    end

    subgraph "Natural Language Space"
        B_CRASH["Bug/Crash Label"]
        D_PLUG["Dynamic Plugin Issue"]
        W_FIX["Wontfix Logic"]
    end

    L_JSON -- "defines pattern for" --> B_CRASH
    L_JSON -- "defines pattern for" --> D_PLUG
    I_WF -- "triggers action for" --> W_FIX
    
    style L_JSON stroke-dasharray: 5 5
```

For label taxonomy and triage rules, see the **[Issue Management](#8.2)** child page.

Sources: [.github/workflows/issues.yml:1-68](), [.github/labels.json:1-124]()

## 4. Contributing Guidelines

### 4.1 Local Development
Developers can use the pre-configured **Run Plugin** configuration [.run/Run Plugin.run.xml]() which sets internal IDE flags and enables debug logging for `cn.yiiguxing.plugin.translate` [build.gradle.kts:107-109]().

### 4.2 Logging Utility
The plugin uses a custom `Logs.kt` utility to wrap the standard `com.intellij.openapi.diagnostic.Logger`.

| Function | IntelliJ Level | File Citation |
| :--- | :--- | :--- |
| `Logger.v(msg)` | `trace` | [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Logs.kt:7-7]() |
| `Logger.d(msg)` | `debug` | [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Logs.kt:8-8]() |
| `Logger.e(msg, tr)` | `error` | [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Logs.kt:14-14]() |

### 4.3 Funding and Support
The project is supported via **Open Collective** [ .github/FUNDING.yml:1-1](). Financial contributors are recognized in the `SupportDialog` (see the **[Contributing](#8.3)** child page for implementation details).

For environment setup and contribution workflows, see the **[Contributing](#8.3)** child page.

Sources: [.run/Run Plugin.run.xml:1-25](), [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Logs.kt:1-15](), [.github/FUNDING.yml:1-3]()

---

