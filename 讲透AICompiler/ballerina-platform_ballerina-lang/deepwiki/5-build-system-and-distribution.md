<!-- source: DeepWiki mcp.deepwiki.com · repo ballerina-platform/ballerina-lang · page 5 Build System and Distribution · fetched 2026-11-17 -->

# Build System and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/daily_build.yml](.github/workflows/daily_build.yml)
- [.github/workflows/daily_spec_conformance_test_runner.yml](.github/workflows/daily_spec_conformance_test_runner.yml)
- [.github/workflows/nightly_publish_timestamped_release.yml](.github/workflows/nightly_publish_timestamped_release.yml)
- [.github/workflows/observe_package_push.yaml](.github/workflows/observe_package_push.yaml)
- [.github/workflows/publish_release.yml](.github/workflows/publish_release.yml)
- [.github/workflows/publish_timestamped_release.yml](.github/workflows/publish_timestamped_release.yml)
- [.github/workflows/pull_request_full_build.yml](.github/workflows/pull_request_full_build.yml)
- [.github/workflows/pull_request_ubuntu_build.yml](.github/workflows/pull_request_ubuntu_build.yml)
- [.github/workflows/pull_request_windows_build.yml](.github/workflows/pull_request_windows_build.yml)
- [.github/workflows/push_master.yml](.github/workflows/push_master.yml)
- [.github/workflows/trivy-scan.yml](.github/workflows/trivy-scan.yml)
- [build.gradle](build.gradle)
- [bvm/ballerina-rt/build.gradle](bvm/ballerina-rt/build.gradle)
- [bvm/ballerina-runtime/build.gradle](bvm/ballerina-runtime/build.gradle)
- [bvm/ballerina-runtime/src/main/java/module-info.java](bvm/ballerina-runtime/src/main/java/module-info.java)
- [compiler/ballerina-lang/src/main/java/org/ballerinalang/util/BootstrapRunner.java](compiler/ballerina-lang/src/main/java/org/ballerinalang/util/BootstrapRunner.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/diagnostic/BLangDiagnosticLocation.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/diagnostic/BLangDiagnosticLocation.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/diagnostic/DiagnosticComparator.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/diagnostic/DiagnosticComparator.java)
- [compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/util/diagnotic/DiagnosticPos.java](compiler/ballerina-lang/src/main/java/org/wso2/ballerinalang/compiler/util/diagnotic/DiagnosticPos.java)
- [distribution/zip/jballerina-tools/LICENSE](distribution/zip/jballerina-tools/LICENSE)
- [distribution/zip/jballerina-tools/build.gradle](distribution/zip/jballerina-tools/build.gradle)
- [distribution/zip/jballerina/LICENSE](distribution/zip/jballerina/LICENSE)
- [distribution/zip/jballerina/build.gradle](distribution/zip/jballerina/build.gradle)
- [gradle.properties](gradle.properties)
- [language-server/modules/langserver-core/build.gradle](language-server/modules/langserver-core/build.gradle)
- [misc/lib-creator/build.gradle](misc/lib-creator/build.gradle)
- [misc/lib-creator/spotbugs-exclude.xml](misc/lib-creator/spotbugs-exclude.xml)
- [misc/testerina/modules/testerina-core/build.gradle](misc/testerina/modules/testerina-core/build.gradle)
- [misc/testerina/modules/testerina-core/src/main/java/module-info.java](misc/testerina/modules/testerina-core/src/main/java/module-info.java)
- [project-api/ballerina-projects/src/main/java/module-info.java](project-api/ballerina-projects/src/main/java/module-info.java)
- [settings.gradle](settings.gradle)
- [tests/ballerina-spec-conformance-tests/build.gradle](tests/ballerina-spec-conformance-tests/build.gradle)
- [tests/ballerina-test-utils/build.gradle](tests/ballerina-test-utils/build.gradle)
- [tests/ballerina-test-utils/src/main/java/org/ballerinalang/test/util/BFileUtil.java](tests/ballerina-test-utils/src/main/java/org/ballerinalang/test/util/BFileUtil.java)
- [tests/ballerina-tools-integration-test/build.gradle](tests/ballerina-tools-integration-test/build.gradle)
- [tests/jballerina-integration-test/build.gradle](tests/jballerina-integration-test/build.gradle)
- [tests/jballerina-integration-test/src/test/java/org/ballerinalang/test/util/SQLDBUtils.java](tests/jballerina-integration-test/src/test/java/org/ballerinalang/test/util/SQLDBUtils.java)
- [tests/jballerina-unit-test/build.gradle](tests/jballerina-unit-test/build.gradle)
- [tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/lock/TestThreadPool.java](tests/jballerina-unit-test/src/test/java/org/ballerinalang/test/lock/TestThreadPool.java)
- [tests/jballerina-unit-test/src/test/resources/testng.xml](tests/jballerina-unit-test/src/test/resources/testng.xml)

</details>



This document provides a comprehensive overview of the Ballerina build system architecture and distribution processes. It covers how the codebase is built, tested, packaged, and distributed.

## Build System Architecture

The Ballerina project uses Gradle as its build system, with a comprehensive multi-project structure. The build configuration is defined by several key files:

```mermaid
graph TD
    subgraph "Core Build Configuration"
        GradleProps["gradle.properties\n(version, dependencies)"]
        Settings["settings.gradle\n(project structure)"]
        BuildGradle["build.gradle\n(common configuration)"]
        Plugins["gradle/plugins\n(custom build logic)"]
    end
    
    GradleProps --> BuildGradle
    Settings --> BuildGradle
    Plugins --> BuildGradle
```

The build system defines two main distribution packages:
1. **jballerina** - Core runtime and standard libraries
2. **jballerina-tools** - Full distribution with development tools

Sources: [gradle.properties:1-14](), [settings.gradle:1-289](), [build.gradle:1-150]()

## Project Structure

The Ballerina repository is organized into a modular structure with over 150 subprojects defined in the settings.gradle file:

```mermaid
graph TD
    Root["ballerina-parent"]
    
    Root --> Compiler["compiler/\n(parser, tools-api)"]
    Root --> BVM["bvm/\n(runtime, rt)"]
    Root --> LangLib["langlib/\n(lang libraries)"]
    Root --> Distribution["distribution/\n(packaging)"]
    Root --> Tests["tests/\n(unit, integration)"]
    Root --> CLI["cli/\n(cli, central-client)"]
    Root --> LS["language-server/\n(core, modules)"]
    Root --> Misc["misc/\n(tools, utilities)"]
    
    Distribution --> JBallerina["jballerina\n(core runtime)"]
    Distribution --> JBallerinaTools["jballerina-tools\n(full distribution)"]
```

Each subproject has a specific role in the overall build process and contributes components to the final distribution packages.

Sources: [settings.gradle:10-274]()

## Distribution Packages

### jballerina (Core Runtime)

The `jballerina` distribution contains the core runtime components and standard libraries. It's defined in `distribution/zip/jballerina/build.gradle` and includes:

```mermaid
graph TD
    JBallerina["jballerina distribution"]
    
    JBallerina --> BRE["bre/\n(runtime environment)"]
    JBallerina --> Lib["lib/\n(libraries)"]
    JBallerina --> Bin["bin/\n(executables)"]
    
    BRE --> RuntimeJARs["Runtime JARs\n(ballerina-rt, etc.)"]
    Lib --> LangLibs["Language Libraries\n(lang.array, lang.string, etc.)"]
    Bin --> BallerinaCmd["ballerina command"]
```

The jballerina distribution is assembled through specific copy tasks defined in its build file, including:

- `copyJarSpec` - Copies JAR files to the bre/lib directory
- `copyBalaSpec` - Copies Ballerina archives to the lib directory
- `copyBinSpec` - Copies executable scripts to the bin directory
- `copyStaticSpec` - Copies static files like LICENSE and README

Sources: [distribution/zip/jballerina/build.gradle:1-171]()

### jballerina-tools (Full Distribution)

The `jballerina-tools` distribution extends the core runtime with development tools. It's defined in `distribution/zip/jballerina-tools/build.gradle` and includes:

```mermaid
graph TD
    JBallerinaTools["jballerina-tools distribution"]
    
    JBallerinaTools --> CoreComponents["jballerina components\n(runtime, libraries)"]
    JBallerinaTools --> DevTools["Development Tools"]
    JBallerinaTools --> Docs["API Documentation"]
    
    DevTools --> LanguageServer["Language Server\n(IDE integration)"]
    DevTools --> DebugAdapter["Debug Adapter\n(debugging support)"]
    DevTools --> FormatterCore["Formatter\n(code formatting)"]
    DevTools --> BindGen["Bindgen\n(Java binding generator)"]
    DevTools --> Profiler["Profiler\n(performance analysis)"]
    
    Docs --> ApiDocs["API Documentation\n(generated from code)"]
```

The jballerina-tools distribution adds several components beyond the core runtime, including:
- Language server for IDE integration
- Debug adapter for debugging Ballerina programs
- Documentation tools and pre-generated API docs
- Various command-line utilities

Sources: [distribution/zip/jballerina-tools/build.gradle:17-536]()

## Build Process and Tasks

The build process consists of several key steps orchestrated by Gradle tasks:

```mermaid
graph LR
    Compile["Compile Code"] --> Test["Run Tests"]
    Test --> Package["Package Libraries"]
    Package --> Assemble["Assemble Distribution"]
    Assemble --> CreateZip["Create Distribution ZIPs"]
```

### Key Build Tasks

| Task | Description | Defined In |
|------|-------------|------------|
| `build` | Main build task | build.gradle |
| `createZip` | Creates distribution ZIP files | distribution build.gradle files |
| `createDistribution` | Creates extracted distribution for testing | distribution build.gradle files |
| `createCodeCoverageReport` | Generates code coverage reports | build.gradle |
| `generateDocs` | Generates API documentation | jballerina-tools build.gradle |
| `test` | Runs unit tests | subproject build.gradle files |

Sources: [build.gradle:110-148](), [distribution/zip/jballerina-tools/build.gradle:427-503]()

## Dependency Management

Ballerina uses Gradle's dependency management system to handle both internal project dependencies and external libraries. Dependencies are declared in various build.gradle files:

```mermaid
graph TD
    subgraph "Dependencies"
        ProjectDeps["Project Dependencies\n(internal modules)"]
        ExternalDeps["External Dependencies\n(third-party libraries)"]
        DistDeps["Distribution Dependencies\n(components to include)"]
    end
    
    ProjectDeps --> BuildProcess["Build Process"]
    ExternalDeps --> BuildProcess
    DistDeps --> DistPackaging["Distribution Packaging"]
    
    BuildProcess --> DistPackaging
```

For distribution packaging, dependencies are collected through specific configurations:
- `dist` - Core distribution dependencies
- `distBal` - Ballerina archives
- `langserverLib` - Language server libraries
- `debugAdapterLib` - Debug adapter libraries

Sources: [distribution/zip/jballerina-tools/build.gradle:23-229](), [bvm/ballerina-rt/build.gradle:25-131]()

## Continuous Integration

Ballerina uses GitHub Actions for CI/CD, with workflows defined in the `.github/workflows/` directory:

```mermaid
graph TD
    subgraph "CI/CD Workflows"
        PR["Pull Request Builds"]
        Daily["Daily Builds"]
        Release["Release Publishing"]
    end
    
    PR --> UbuntuBuild["Ubuntu Build\n(full tests)"]
    PR --> WindowsBuild["Windows Build\n(partial tests)"]
    PR --> SonarScan["Sonar Analysis\n(code quality)"]
    
    Daily --> DailyUbuntu["Ubuntu Build\n(all tests)"]
    Daily --> DailySonar["Sonar Analysis"]
    
    Release --> BuildRelease["Build Release"]
    BuildRelease --> PublishArtifacts["Publish Artifacts"]
    PublishArtifacts --> CreateTag["Create Git Tag"]
    CreateTag --> CreateRelease["Create GitHub Release"]
```

The CI workflows perform various checks and builds depending on the context:
- **PR Builds**: Run tests on both Ubuntu and Windows
- **Daily Builds**: Run all tests on Ubuntu with additional analysis
- **Release Workflows**: Build and publish official releases

Sources: [.github/workflows/pull_request_ubuntu_build.yml:1-146](), [.github/workflows/daily_build.yml:1-127](), [.github/workflows/publish_release.yml:1-65]()

## Versioning and Release Management

Version information is stored in `gradle.properties` following a specific format:

```
version=2201.13.0-SNAPSHOT
```

The project uses several different versioning approaches:
1. **Regular releases**: Fixed versions (e.g., 2201.13.0)
2. **Snapshots**: Development versions with -SNAPSHOT suffix
3. **Timestamped releases**: Versions with timestamp and commit hash (for nightly builds)

During the release process, the version is extracted from gradle.properties, and appropriate Git tags and GitHub releases are created.

Sources: [gradle.properties:9-13](), [.github/workflows/publish_timestamped_release.yml:32-41]()

## Building Locally

To build Ballerina locally:

1. Clone the repository and initialize submodules:
   ```
   git clone https://github.com/ballerina-platform/ballerina-lang.git
   git submodule update --init
   ```

2. Ensure JDK 21 is installed

3. Build with Gradle:
   ```
   ./gradlew build
   ```

4. Find distribution packages in:
   - `distribution/zip/jballerina/build/distributions/`
   - `distribution/zip/jballerina-tools/build/distributions/`

The build process supports multiple environments, with special handling for Windows to address path length limitations.

Sources: [.github/workflows/pull_request_ubuntu_build.yml:28-64](), [distribution/zip/jballerina-tools/build.gradle:390-399]()

## Testing Framework

The build system includes comprehensive testing capabilities:

```mermaid
graph TD
    subgraph "Test Types"
        UnitTests["Unit Tests\n(jballerina-unit-test)"]
        IntegrationTests["Integration Tests\n(jballerina-integration-test)"]
        ToolsTests["Tools Tests\n(ballerina-tools-integration-test)"]
        DebuggerTests["Debugger Tests\n(jballerina-debugger-integration-test)"]
    end
    
    UnitTests --> TestNG["TestNG Framework"]
    IntegrationTests --> TestNG
    ToolsTests --> TestNG
    DebuggerTests --> TestNG
    
    TestNG --> Reports["Test Reports"]
```

The test framework uses TestNG and is configured in subproject build files. Test configuration files define the test suites and packages to include.

Sources: [tests/jballerina-unit-test/src/test/resources/testng.xml:1-154](), [tests/jballerina-unit-test/build.gradle:1-81]()

## Runtime and Distribution License

The Ballerina distributions include license files that detail the licenses for all included components:

- `LICENSE` - Main license file (Apache 2.0)
- List of third-party libraries and their respective licenses

The distribution build process includes these license files as part of the static resources copied to the distribution packages.

Sources: [distribution/zip/jballerina-tools/LICENSE:1-16](), [distribution/zip/jballerina/LICENSE:1-16]()