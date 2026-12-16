<!-- source: DeepWiki mcp.deepwiki.com · repo RevEngAI/plugin-ghidra · page 7 Build, CI/CD and Testing · fetched 2026-11-16 -->

# Build, CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [build.gradle](build.gradle)

</details>



## Purpose and Scope

This page provides a high-level overview of the build system, automated continuous integration/continuous deployment (CI/CD) pipelines, test infrastructure, and feature standards for the RevEng.AI Ghidra extension. The extension is compiled as a Ghidra extension bundle using Gradle, validated across multiple Ghidra versions in GitHub Actions, and tested using automated integration harnesses.

For deep technical details, configuration files, and implementation scripts, refer to the child pages:
- [Gradle Build and Packaging](#7.1)
- [CI/CD Workflows](#7.2)
- [Test Infrastructure](#7.3)
- [Feature Standard and Scripts](#7.4)

---

## 7.1 Gradle Build and Packaging

The extension relies on a Groovy-based Gradle build script [build.gradle:1-162]() that integrates with Ghidra's extension mechanism via `buildExtension.gradle` [build.gradle:47](). The build system resolves the required Ghidra installation path through the `GHIDRA_INSTALL_DIR` environment variable or project property [build.gradle:37-44](), pinning external dependencies such as `ai.reveng:sdk` [build.gradle:72]().

To prevent stale artifacts from remaining on the classpath or inside the final extension bundle, a custom task `pruneStaleJars` clears the `lib/` directory prior to copying resolved runtime dependencies [build.gradle:100-104](). The test execution task configures JVM arguments for desktop headless execution and handles Ghidra 12.1+ serial filter factories [build.gradle:105-126](). Finally, `buildExtension` packages the compiled bundle while excluding development-only directories like documentation, scripts, and source control files [build.gradle:127-137]().

```mermaid
graph TD
    A["Environment Variable GHIDRA_INSTALL_DIR"] --> B["build.gradle"]
    B -->|Applies| C["buildExtension.gradle"]
    B -->|Resolves Dependencies| D["ai.reveng:sdk"]
    B -->|Executes Task| E["pruneStaleJars"]
    E --> F["lib/ Directory"]
    B -->|Packages Bundle| G["buildExtension"]
    G --> H["Distribution ZIP"]

    classDef default stroke:#000,fill:none;
```
*Diagram 1: Gradle Build and Packaging Pipeline*

For detailed information on Gradle configuration, dependency pinning, and `Module.manifest` management, see [Gradle Build and Packaging](#7.1).

Sources: `build.gradle` [build.gradle:1-162]()

---

## 7.2 CI/CD Workflows

Automated workflows in `.github/workflows/` manage code validation, versioning, and publishing. The build pipeline (`build.yml`) executes a matrix across multiple Ghidra versions (ranging from 11.4 to 12.1.4) running on Java 21 [._github/workflows/build.yml:10-39](). It sets up the environment, downloads the specified Ghidra version via `setup-ghidra`, builds the extension, precompiles slaspec files, and runs the test suite under a virtual framebuffer (`xvfb-run`) [._github/workflows/build.yml:41-67]().

The release pipeline (`release.yml`) calculates semantic versioning increments based on conventional commit messages (`feat`, `fix`, `BREAKING CHANGE`) parsed since the last git tag [._github/workflows/release.yml:30-81](), automatically generating changelogs, creating git tags, and publishing GitHub releases [._github/workflows/release.yml:82-95]().

```mermaid
graph TD
    A["Pull Request / Push"] --> B["build.yml Matrix Strategy"]
    B -->|Sets up Java 21| C["setup-java"]
    B -->|Installs Ghidra| D["setup-ghidra"]
    B -->|Builds Extension| E["buildExtension"]
    B -->|Runs Tests| F["xvfb-run ./gradlew test"]
    
    G["Push to Main"] --> H["release.yml"]
    H -->|Parses Commits| I["Calculate Version"]
    I -->|Generates Release| J["GitHub Release & Tag"]

    classDef default stroke:#000,fill:none;
```
*Diagram 2: CI/CD Workflows Architecture*

For detailed information on matrix configurations, release automation scripts, and branch protections, see [CI/CD Workflows](#7.2).

Sources: `.github/workflows/build.yml` [._github/workflows/build.yml:1-82](), `.github/workflows/release.yml` [._github/workflows/release.yml:1-95]()

---

## 7.3 Test Infrastructure

The testing framework uses JUnit 5 with parallel fork execution enabled for efficiency [build.gradle:105-107](). Test runs execute in batch mode (`ghidra.test.property.batch.mode = true`) [build.gradle:109]() with specific JVM exports for AWT components [build.gradle:108](). 

Integration and component tests utilize mockable service plugins and static test binary resources (such as `fdupes` binaries) located under `src/test/resources` [README.md:83](). Test execution results are captured and published via GitHub Action artifacts and JUnit test reporters [._github/workflows/build.yml:68-81]().

```mermaid
graph TD
    A["Gradle Test Task"] --> B["JUnit 5 Platform"]
    B -->|Parallel Forks| C["Component Tests"]
    B -->|Headless Harness| D["Integration Tests"]
    D -->|Loads Resources| E["fdupes Binaries"]
    D -->|Uses Mocks| F["MockApi / UnimplementedAPI"]

    classDef default stroke:#000,fill:none;
```
*Diagram 3: Test Infrastructure Execution Flow*

For detailed information on setting up headed/headless test harnesses and writing component tests, see [Test Infrastructure](#7.3).

Sources: `build.gradle` [build.gradle:105-126](), `README.md` [README.md:83](), `.github/workflows/build.yml` [._github/workflows/build.yml:65-81]()

---

## 7.4 Feature Standard and Scripts

To maintain architectural consistency across the plugin codebase, features must comply with documented standards. The development process relies on helper scripts located in the repository root and `scripts/` directories to validate schema conformity, emit feature metadata, and automate documentation generation.

Examples include script helpers for generating README screenshots [build.gradle:139-146]() and updating integration definitions. For further details on writing compliant features, see [Feature Standard and Scripts](#7.4).

Sources: `build.gradle` [build.gradle:139-146](), `README.md` [README.md:79]()

---

