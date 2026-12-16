<!-- source: DeepWiki mcp.deepwiki.com · repo scala-native/scala-native · page 6 Development and Contribution · fetched 2026-11-17 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/linux-setup-env/action.yml](.github/actions/linux-setup-env/action.yml)
- [.github/actions/macos-setup-env/action.yml](.github/actions/macos-setup-env/action.yml)
- [.github/actions/windows-setup-env/action.yml](.github/actions/windows-setup-env/action.yml)
- [.github/workflows/build-docs.yml](.github/workflows/build-docs.yml)
- [.github/workflows/check-lint.yml](.github/workflows/check-lint.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/publishForScalaRelease.yml](.github/workflows/publishForScalaRelease.yml)
- [.github/workflows/run-jdk-compliance-tests.yml](.github/workflows/run-jdk-compliance-tests.yml)
- [.github/workflows/run-tests-linux-multiarch.yml](.github/workflows/run-tests-linux-multiarch.yml)
- [.github/workflows/run-tests-linux.yml](.github/workflows/run-tests-linux.yml)
- [.github/workflows/run-tests-macos.yml](.github/workflows/run-tests-macos.yml)
- [.github/workflows/run-tests-windows.yml](.github/workflows/run-tests-windows.yml)
- [.scalafmt.conf](.scalafmt.conf)
- [docs/changelog/0.5.x/0.5.0-RC2.md](docs/changelog/0.5.x/0.5.0-RC2.md)
- [docs/changelog/0.5.x/0.5.3.md](docs/changelog/0.5.x/0.5.3.md)
- [docs/changelog/0.5.x/0.5.5.md](docs/changelog/0.5.x/0.5.5.md)
- [docs/changelog/0.5.x/0.5.6.md](docs/changelog/0.5.x/0.5.6.md)
- [docs/changelog/0.5.x/0.5.7.md](docs/changelog/0.5.x/0.5.7.md)
- [docs/changelog/0.5.x/0.5.8.md](docs/changelog/0.5.x/0.5.8.md)
- [docs/changelog/0.5.x/0.5.9.md](docs/changelog/0.5.x/0.5.9.md)
- [docs/changelog/0.5.x/index.rst](docs/changelog/0.5.x/index.rst)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/lib/index.rst](docs/lib/index.rst)
- [javalib/src/main/resources/scala-native/ifaddrs.c](javalib/src/main/resources/scala-native/ifaddrs.c)
- [javalib/src/main/resources/scala-native/netinet/unixIf.c](javalib/src/main/resources/scala-native/netinet/unixIf.c)
- [javalib/src/main/scala/java/util/zip/Checksum.scala](javalib/src/main/scala/java/util/zip/Checksum.scala)
- [javalib/src/main/scala/java/util/zip/DataFormatException.scala](javalib/src/main/scala/java/util/zip/DataFormatException.scala)
- [javalib/src/main/scala/java/util/zip/ZipException.scala](javalib/src/main/scala/java/util/zip/ZipException.scala)
- [nativelib/src/main/resources/scala-native/gc/immix_commix/CommonConstants.h](nativelib/src/main/resources/scala-native/gc/immix_commix/CommonConstants.h)
- [nativelib/src/main/resources/scala-native/gc/shared/MemoryInfo.h](nativelib/src/main/resources/scala-native/gc/shared/MemoryInfo.h)
- [nir/src/main/scala/scala/scalanative/nir/Versions.scala](nir/src/main/scala/scala/scalanative/nir/Versions.scala)
- [project/Build.scala](project/Build.scala)
- [project/Commands.scala](project/Commands.scala)
- [project/MultiScalaProject.scala](project/MultiScalaProject.scala)
- [project/ScalaVersions.scala](project/ScalaVersions.scala)
- [project/Settings.scala](project/Settings.scala)
- [project/build.properties](project/build.properties)
- [scalalib/overrides-2.12/scala/reflect/Manifest.scala.patch](scalalib/overrides-2.12/scala/reflect/Manifest.scala.patch)
- [scripts/changelog.scala](scripts/changelog.scala)
- [scripts/clangfmt](scripts/clangfmt)
- [scripts/scalafmt](scripts/scalafmt)
- [unit-tests/shared/src/test/scala/org/scalanative/testsuite/scalalib/reflect/ClassTagTest.scala](unit-tests/shared/src/test/scala/org/scalanative/testsuite/scalalib/reflect/ClassTagTest.scala)
- [unit-tests/shared/src/test/scala/scala/Issues212PlusTest.scala](unit-tests/shared/src/test/scala/scala/Issues212PlusTest.scala)

</details>



This page provides an overview for developers contributing to Scala Native. It covers local development setup, project structure, contribution workflow, and release processes. For detailed information on specific topics, see:

- [Testing Infrastructure](#6.1) - Test organization and execution
- [Code Style and Formatting](#6.2) - Formatting standards and tools
- [Documentation and Changelog Management](#6.3) - Documentation and release notes

## Getting Started

### Prerequisites

Contributing to Scala Native requires:

- **JDK**: Version 8 or later (version 17+ recommended). The build system detects the JDK version at runtime.
- **sbt**: Version 1.11.3 or later (defined in [project/build.properties:1]())
- **LLVM toolchain**: Version 14-20 supported (varies by platform)
- **Git**: For version control
- **Platform-specific dependencies**:
  - Linux: `libgc-dev` (Boehm GC)
  - macOS: `bdw-gc` (via Homebrew)
  - Windows: Dependencies managed via vcpkg

Sources: [project/build.properties:1](), [project/Settings.scala:42-54](), [.github/actions/linux-setup-env/action.yml:33-42]()

### Fork and Clone

1. Fork the repository at https://github.com/scala-native/scala-native
2. Clone your fork:
   ```bash
   git clone https://github.com/YOUR_USERNAME/scala-native.git
   cd scala-native
   ```
3. Add upstream remote:
   ```bash
   git remote add upstream https://github.com/scala-native/scala-native.git
   ```

The repository uses Git hooks to enforce formatting checks. The `pre-push` hook is automatically installed on Unix systems via [project/Settings.scala:55-70]().

Sources: [project/Settings.scala:55-70]()

## Project Structure

### Build Organization

The Scala Native build is organized using a custom `MultiScalaProject` abstraction that creates separate sbt projects for each Scala binary version (2.12, 2.13, 3, 3-next).

**Diagram: Project Categories and Key Modules**

```mermaid
graph TB
    subgraph "Compiler Plugins"
        nscPlugin["nscPlugin<br/>Scala 2 & 3 compiler plugin"]
        junitPlugin["junitPlugin<br/>JUnit test integration"]
    end
    
    subgraph "Core Toolchain"
        nir["nir / nirJVM<br/>NIR type system"]
        util["util / utilJVM<br/>Utilities"]
        tools["tools / toolsJVM<br/>Linker, optimizer, codegen"]
    end
    
    subgraph "Runtime Libraries"
        nativelib["nativelib<br/>GC, arrays, intrinsics"]
        clib["clib<br/>C standard library"]
        posixlib["posixlib<br/>POSIX bindings"]
        windowslib["windowslib<br/>Windows bindings"]
        javalib["javalib<br/>java.* APIs"]
        scalalib["scalalib / scala3lib<br/>Scala stdlib"]
    end
    
    subgraph "Testing Infrastructure"
        testInterface["testInterface<br/>Test framework"]
        testRunner["testRunner<br/>Test execution"]
        tests["tests / testsExt<br/>Test suites"]
    end
    
    subgraph "Build & Publishing"
        sbtScalaNative["sbtScalaNative<br/>sbt plugin"]
    end
    
    nscPlugin --> nir
    tools --> nir
    tools --> util
    nativelib --> javalib
    posixlib --> nativelib
    windowslib --> nativelib
    javalib --> posixlib
    javalib --> windowslib
    scalalib --> javalib
    testInterface --> javalib
    tests --> testInterface
```

Sources: [project/Build.scala:31-61](), [project/MultiScalaProject.scala:11-137]()

### Multi-Scala Version Support

The build supports multiple Scala versions through the `MultiScalaProject` abstraction defined in [project/MultiScalaProject.scala](). Each logical project becomes 3-4 physical sbt projects:

- `projectName2_12` - Scala 2.12 version
- `projectName2_13` - Scala 2.13 version  
- `projectName3` - Scala 3 stable version
- `projectName3_next` - Scala 3 nightly (optional)

Supported versions are defined in [project/ScalaVersions.scala:19-82]():
- **Scala 2.12**: versions 2.12.14 through 2.12.21
- **Scala 2.13**: versions 2.13.8 through 2.13.18
- **Scala 3**: versions 3.1.2 through 3.7.4

Sources: [project/ScalaVersions.scala:19-82](), [project/MultiScalaProject.scala:11-137]()

## Local Development

### Building the Project

Use sbt to build Scala Native:

```bash
# Compile all sources for current Scala version
sbt compile

# Compile for specific Scala version
sbt ++2.13.18 compile

# Publish artifacts to local Ivy repository
sbt publishLocal
```

The build system defines custom commands in [project/Commands.scala]() for common development tasks.

**Diagram: Custom sbt Commands**

```mermaid
graph LR
    subgraph "Test Commands"
        testAll["test-all<br/>Full test suite"]
        testTools["test-tools<br/>Compiler & toolchain"]
        testRuntime["test-runtime<br/>Runtime tests"]
        testGC["test-gc<br/>All GC implementations"]
        testScripted["test-scripted<br/>sbt plugin tests"]
    end
    
    subgraph "Development Commands"
        publishLocalDev["publish-local-dev<br/>Publish for development"]
        publishRelease["publish-release-for-version<br/>Release artifacts"]
    end
    
    testAll --> testTools
    testAll --> testRuntime
    testAll --> testScripted
```

Sources: [project/Commands.scala:12-229]()

### Testing Locally

Run tests using the custom commands:

```bash
# Run all tests for Scala 3
sbt "test-all 3"

# Run toolchain tests only
sbt "test-tools 2.13"

# Run runtime tests with specific configuration
sbt "test-runtime 3"

# Test all GC implementations
sbt "test-gc 3"
```

The `test-gc` command compiles and runs the `sandbox` project with all GC implementations (none, immix, commix, boehm) to verify basic functionality.

For detailed testing information, see [Testing Infrastructure](#6.1).

Sources: [project/Commands.scala:23-92]()

### Code Formatting

Code formatting is enforced using:
- **ScalaFmt** for Scala code (configured in [.scalafmt.conf:1-92]())
- **ClangFormat** for C/C++ code (version 10+)

Format code using the provided scripts:

```bash
# Format all code
./scripts/scalafmt
./scripts/clangfmt

# Check formatting without modifying files
./scripts/scalafmt --test
./scripts/clangfmt --test
```

For complete formatting guidelines, see [Code Style and Formatting](#6.2).

Sources: [.scalafmt.conf:1-92](), [scripts/scalafmt:1-28](), [scripts/clangfmt:1-101]()

## Contribution Workflow

### Making Changes

1. **Create a feature branch**:
   ```bash
   git checkout -b feature/my-contribution
   ```

2. **Make your changes** following the project structure and coding standards

3. **Format your code**:
   ```bash
   ./scripts/check-lint.sh
   ```

4. **Run tests locally**:
   ```bash
   sbt "test-all 3"
   ```

5. **Commit your changes** with descriptive commit messages

### Submitting a Pull Request

1. **Push to your fork**:
   ```bash
   git push origin feature/my-contribution
   ```

2. **Create a pull request** on GitHub with:
   - Clear description of changes
   - References to related issues
   - Test results

3. **CI Checks**: The following checks run automatically:
   - CLA verification ([.github/workflows/check-cla.yml]())
   - Code formatting ([.github/workflows/check-lint.yml]())
   - Documentation build ([.github/workflows/build-docs.yml]())
   - Test suite on Linux, macOS, Windows ([.github/workflows/run-tests-*.yml]())

4. **Address feedback** from code reviewers

### Contributor License Agreement

All contributors must sign the Scala CLA before contributions can be accepted. The CLA check runs automatically on pull requests.

Sources: [.github/workflows/check-cla.yml:1-9](), [.github/workflows/check-lint.yml:1-12](), [.github/workflows/build-docs.yml:1-19]()

## Release Process

### Version Management

Scala Native uses semantic versioning with two internal version numbers for the NIR format (defined in [nir/src/main/scala/scala/scalanative/nir/Versions.scala:24-26]()):

- **compat**: Breaking format changes (current: 6)
- **revision**: All format changes (current: 11)

The public release version follows the pattern `0.5.x` and is automatically extracted from Git tags for documentation builds via [docs/conf.py:32-71]().

**Diagram: Version Calculation**

```mermaid
graph LR
    GitTag["Git Tag<br/>last-published"] --> |"Extract commit"| CommitSHA["Commit SHA"]
    CommitSHA --> |"Get date"| CommitDate["Commit Date<br/>yyyyMMdd"]
    CommitDate --> |"Compute"| SnapshotVersion["Snapshot Version<br/>0.5.10-date-sha-SNAPSHOT"]
    
    ReleaseTag["Release Tag<br/>v0.5.x"] --> |"Trigger"| PublishWorkflow["publish.yml"]
```

Sources: [nir/src/main/scala/scala/scalanative/nir/Versions.scala:1-59](), [docs/conf.py:32-71]()

### Publishing Process

The publishing workflow in [.github/workflows/publish.yml]() is triggered by:
- **Release tags**: Tags matching `v0.5.*` trigger stable releases
- **Scheduled builds**: Daily at midnight UTC for snapshot releases
- **Manual dispatch**: On-demand releases

**Diagram: Publish Workflow Stages**

```mermaid
graph TB
    Trigger["Workflow Trigger<br/>Tag, Schedule, Dispatch"] --> CheckChanges["load_tag job<br/>Check for changes"]
    CheckChanges --> |"Changes detected"| CheckCompiles["check-compiles job<br/>Compile all modules"]
    CheckChanges --> |"No changes"| Skip["Skip publication"]
    
    CheckCompiles --> Publish["publish job<br/>Per Scala version"]
    
    subgraph "Publish Matrix"
        Publish --> Scala212["Scala 2.12<br/>JDK 8"]
        Publish --> Scala213["Scala 2.13<br/>JDK 8"]
        Publish --> Scala3["Scala 3<br/>JDK 17"]
    end
    
    Scala212 --> SaveTag["save_tag job<br/>Update last-published"]
    Scala213 --> SaveTag
    Scala3 --> SaveTag
    
    SaveTag --> BuildDocs["build_docs job<br/>Trigger RTD"]
    SaveTag --> Dispatch["dispatch job<br/>Notify dependent projects"]
```

The `publish-release-for-version` command in [project/Commands.scala:190-229]() handles publishing for a specific Scala binary version. It:
1. Publishes the base Scala version using `publishSigned`
2. Cross-publishes compiler plugins for all supported minor versions
3. Uploads artifacts to Sonatype (for non-snapshot releases)

Sources: [.github/workflows/publish.yml:1-152](), [project/Commands.scala:190-229]()

### Changelog Generation

Release notes are generated using [scripts/changelog.scala:1-165](), which:
1. Queries Git for commits between two tags
2. Searches GitHub for merged PRs using the GitHub API
3. Generates contributor statistics
4. Outputs formatted markdown to `docs/changelog/0.5.x/VERSION.md`

The changelog script is executed manually before a release:

```bash
# Generate changelog from v0.5.8 to v0.5.9
scala-cli run scripts/changelog.scala -- v0.5.8 v0.5.9
```

For detailed documentation practices, see [Documentation and Changelog Management](#6.3).

Sources: [scripts/changelog.scala:1-165](), [docs/changelog/0.5.x/0.5.9.md:1-111]()

## Development Best Practices

### Testing Strategy

- **Run relevant tests locally** before pushing using `test-tools`, `test-runtime`, or `test-all`
- **Test across Scala versions** if changes affect the compiler plugin or standard library
- **Verify formatting** using `./scripts/check-lint.sh` before committing
- **Add regression tests** for bug fixes in the appropriate test suite

### Code Organization

- **Follow the MultiScalaProject pattern** when adding new modules
- **Separate platform-specific code** into `native/` and `jvm/` subdirectories
- **Use version-specific sources** in `scala-2.12/`, `scala-2.13/`, `scala-3/` when necessary
- **Document NIR changes** carefully as they may affect binary compatibility

### Pull Request Guidelines

- **Keep changes focused**: Address one feature or bug per PR
- **Provide context**: Reference related issues and explain the approach
- **Update documentation**: Include doc updates for API changes
- **Be responsive**: Address review feedback promptly

### Binary Compatibility

When making changes to published artifacts:
- Check MiMa compatibility using `sbt "test-mima 3"`
- NIR format changes require bumping `compat` (breaking) or `revision` (non-breaking)
- Runtime changes may require coordinated releases with dependent projects

Sources: [project/Settings.scala:237-254](), [project/Commands.scala:94-102]()

## Development Best Practices

When contributing to Scala Native, consider these best practices:

1. **Test thoroughly**: Add tests for new functionality and ensure existing tests pass
2. **Document your changes**: Update documentation for API changes and new features
3. **Follow the coding style**: Maintain consistency with the existing codebase
4. **Keep pull requests focused**: Address a single concern or feature per PR
5. **Be responsive**: Engage with reviewers and address feedback promptly

By following these guidelines, you'll help maintain the quality and stability of the Scala Native project while making the review process smoother for everyone involved.

---

