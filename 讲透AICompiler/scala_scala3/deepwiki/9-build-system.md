<!-- source: DeepWiki mcp.deepwiki.com · repo scala/scala3 · page 9 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build-chocolatey.yml](.github/workflows/build-chocolatey.yml)
- [.github/workflows/build-msi.yml](.github/workflows/build-msi.yml)
- [.github/workflows/build-sdk.yml](.github/workflows/build-sdk.yml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/cleanup.sh](.github/workflows/cleanup.sh)
- [.github/workflows/dependency-graph.yml](.github/workflows/dependency-graph.yml)
- [.github/workflows/issue_nightly_failed.md](.github/workflows/issue_nightly_failed.md)
- [.github/workflows/language-reference.yaml](.github/workflows/language-reference.yaml)
- [.github/workflows/lts-backport.yaml](.github/workflows/lts-backport.yaml)
- [.github/workflows/publish-chocolatey.yml](.github/workflows/publish-chocolatey.yml)
- [.github/workflows/publish-winget.yml](.github/workflows/publish-winget.yml)
- [.github/workflows/release-maven-artifacts.yml](.github/workflows/release-maven-artifacts.yml)
- [.github/workflows/release-nightly.yml](.github/workflows/release-nightly.yml)
- [.github/workflows/releases.yml](.github/workflows/releases.yml)
- [.github/workflows/repositories](.github/workflows/repositories)
- [.github/workflows/scaladoc.yaml](.github/workflows/scaladoc.yaml)
- [.github/workflows/spec.yml](.github/workflows/spec.yml)
- [.github/workflows/stdlib.yaml](.github/workflows/stdlib.yaml)
- [.github/workflows/test-chocolatey.yml](.github/workflows/test-chocolatey.yml)
- [.github/workflows/test-launchers.yml](.github/workflows/test-launchers.yml)
- [.github/workflows/test-msi.yml](.github/workflows/test-msi.yml)
- [build.sbt](build.sbt)
- [project/Build.scala](project/Build.scala)
- [project/scripts/addToBackportingProject.scala](project/scripts/addToBackportingProject.scala)
- [project/scripts/is-version-published.sh](project/scripts/is-version-published.sh)

</details>



This document describes the sbt-based build system used to compile, test, and distribute the Scala 3 compiler and its associated tools. The build system implements a sophisticated bootstrapping process, manages version configuration across multiple release channels, and orchestrates CI/CD pipelines for testing and publishing.

For information about the testing infrastructure that validates compiler correctness, see [Testing Infrastructure](#10). For details on CI/CD workflows specific to testing, see [CI/CD Workflows](#9.2).

---

## Version Management

The build system maintains multiple version identifiers that control compilation, artifact naming, and compatibility checking.

### Version Configuration

The core version variables are defined in [project/Build.scala:48-101]():

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `referenceVersion` | Stable compiler version fetched from Maven to bootstrap compilation | `"3.8.4-RC3"` |
| `developedVersion` | Target version for the current release cycle (no suffixes) | `"3.9.0"` |
| `baseVersion` | Base version with RC prefix before environment-specific suffixes | `"3.9.0-RC1"` |
| `dottyVersion` | Final computed version including environment-specific suffixes | Varies by build mode |
| `expectedTastyVersion` | TASTy format version that the compiler emits | `"28.9-experimental-1"` |

### Environment-Controlled Versioning

The final `dottyVersion` is calculated based on environment variables [project/Build.scala:90-104]():

```mermaid
graph TB
    baseVersion["baseVersion<br/>'3.9.0-RC1'"]

    isRelease{"RELEASEBUILD<br/>== 'yes'"}
    isNightly{"NIGHTLYBUILD<br/>== 'yes'"}
    isBenchmark{"BENCHMARKBUILD<br/>== 'yes'"}

    release["dottyVersion<br/>'3.9.0-RC1'"]
    nightly["dottyVersion<br/>'3.9.0-RC1-bin-YYYYMMDD-gitHash-NIGHTLY'"]
    benchmark["dottyVersion<br/>'3.9.0-RC1-bin-gitHashFull-BENCH'"]
    snapshot["dottyVersion<br/>'3.9.0-RC1-bin-SNAPSHOT'"]

    baseVersion --> isRelease
    isRelease -->|Yes| release
    isRelease -->|No| isNightly
    isNightly -->|Yes| nightly
    isNightly -->|No| isBenchmark
    isBenchmark -->|Yes| benchmark
    isBenchmark -->|No| snapshot
```

**Diagram: Version Calculation Flow**

For nightly builds, the version includes a UTC timestamp and git hash [project/Build.scala:93-96](). The `dottyNonBootstrappedVersion` adds a `-nonbootstrapped` suffix [project/Build.scala:108-111]() to distinguish non-bootstrapped artifacts.

Sources: [project/Build.scala:48-111]()

---

## Bootstrapping Architecture

The build implements a two-stage bootstrapping process where the compiler compiles itself to ensure correctness. For details, see [Bootstrapping](#9.1).

### Bootstrapping Pipeline

```mermaid
graph LR
    subgraph "Stage 0: Reference"
        RefCompiler["referenceVersion<br/>3.8.4-RC3<br/>from Maven Central"]
    end

    subgraph "Stage 1: Non-Bootstrapped"
        ScalaLibNB["scala-library-nonbootstrapped"]
        Scala3LibNB["scala3-library-nonbootstrapped"]
        TastyCoreNB["tasty-core-nonbootstrapped"]
        CompilerNB["scala3-compiler-nonbootstrapped"]
        SbtBridgeNB["scala3-sbt-bridge-nonbootstrapped"]
    end

    subgraph "Stage 2: Bootstrapped"
        ScalaLibB["scala-library-bootstrapped"]
        Scala3LibB["scala3-library-bootstrapped"]
        TastyCoreB["tasty-core-bootstrapped"]
        CompilerB["scala3-compiler-bootstrapped"]
        SbtBridgeB["scala3-sbt-bridge-bootstrapped"]
        Tools["scala3-repl<br/>scaladoc<br/>scala3-staging<br/>scala3-tasty-inspector"]
    end

    RefCompiler -->|compiles| ScalaLibNB
    RefCompiler -->|compiles| Scala3LibNB
    RefCompiler -->|compiles| TastyCoreNB
    RefCompiler -->|compiles| CompilerNB
    RefCompiler -->|compiles| SbtBridgeNB

    CompilerNB -->|compiles| ScalaLibB
    CompilerNB -->|compiles| Scala3LibB
    CompilerNB -->|compiles| TastyCoreB
    CompilerNB -->|compiles| CompilerB
    CompilerNB -->|compiles| SbtBridgeB
    CompilerB -->|compiles| Tools
```

**Diagram: Two-Stage Bootstrap Compilation**

### Stage 1: Non-Bootstrapped Projects

Non-bootstrapped projects use `fetchedScalaInstanceSettings` [project/Build.scala:455-475]() to configure `scalaInstance` by fetching the reference compiler from Maven:

```
scalaInstance := {
  val lm = dependencyResolution.value
  val ver = scalaVersion.value  // referenceVersion
  val comp = lm.retrieve("org.scala-lang" % "scala3-compiler_3" % ver, ...)
  Defaults.makeScalaInstance(ver, Array.empty, comp.toSeq, ...)
}
```

The key non-bootstrapped projects are defined in [build.sbt:2-16]() and aggregate under `scala3-nonbootstrapped` [project/Build.scala:708-710]().

### Stage 2: Bootstrapped Projects

Bootstrapped projects use `bootstrappedScalaInstanceSettings` [project/Build.scala:478-505]() to configure `scalaInstance` using the non-bootstrapped compiler:

```
scalaInstance := {
  val tastyCore = (tasty-core-nonbootstrapped / Compile / packageBin).value
  val scalaLibrary = (scala-library-nonbootstrapped / Compile / packageBin).value
  val scala3Interfaces = (scala3-interfaces / Compile / packageBin).value
  val scala3Compiler = (scala3-compiler-nonbootstrapped / Compile / packageBin).value

  Defaults.makeScalaInstance(
    dottyNonBootstrappedVersion,
    libraryJars = Array(scalaLibrary),
    allCompilerJars = Seq(tastyCore, scala3Interfaces, scala3Compiler) ++ externalDeps,
    ...
  )
}
```

The build uses actual jar files rather than directories [project/Build.scala:483-491]() because sbt's compiler instance cache only invalidates based on jar timestamps, not directory contents.

Bootstrapped projects are aggregated under `scala3-bootstrapped` [project/Build.scala:834-935]() and use `commonBootstrappedSettings` [project/Build.scala:536-588]().

Sources: [project/Build.scala:455-588](), [build.sbt:1-46](), [project/Build.scala:708-790]()

---

## Project Organization

The build defines multiple categories of projects organized in [build.sbt:1-54]().

### Project Categories

```mermaid
graph TB
    subgraph "Aggregate Projects"
        scala3nb["scala3-nonbootstrapped"]
        scala3b["scala3-bootstrapped"]
    end

    subgraph "Core Compiler"
        interfaces["scala3-interfaces<br/>(Java-only)"]
        compilernb["scala3-compiler-nonbootstrapped"]
        compilerb["scala3-compiler-bootstrapped"]
    end

    subgraph "Standard Library"
        scala2lib["scala2-library"]
        scalalib_nb["scala-library-nonbootstrapped"]
        scala3lib_nb["scala3-library-nonbootstrapped"]
        scalalib_b["scala-library-bootstrapped"]
        scala3lib_b["scala3-library-bootstrapped"]
    end

    subgraph "Scala.js Support"
        scalalib_sjs["scala-library-sjs"]
        scala3lib_sjs["scala3-library-sjs"]
    end

    subgraph "TASTy"
        tasty_nb["tasty-core-nonbootstrapped"]
        tasty_b["tasty-core-bootstrapped"]
    end

    subgraph "Build Tool Bridges"
        sbtbridge_nb["scala3-sbt-bridge-nonbootstrapped"]
        sbtbridge_b["scala3-sbt-bridge-bootstrapped"]
    end

    subgraph "User-Facing Tools"
        repl["scala3-repl"]
        scaladoc["scaladoc"]
        staging["scala3-staging"]
        inspector["scala3-tasty-inspector"]
        langserver["scala3-language-server"]
        presentation["scala3-presentation-compiler"]
    end

    subgraph "Distribution"
        dist["dist<br/>(universal)"]
        dist_linux_x64["dist-linux-x86_64"]
        dist_linux_arm["dist-linux-aarch64"]
        dist_mac_x64["dist-mac-x86_64"]
        dist_mac_arm["dist-mac-aarch64"]
        dist_win["dist-win-x86_64"]
    end

    scala3nb --> compilernb
    scala3nb --> scalalib_nb
    scala3nb --> scala3lib_nb
    scala3nb --> tasty_nb
    scala3nb --> sbtbridge_nb
    scala3nb --> interfaces

    scala3b --> compilerb
    scala3b --> scalalib_b
    scala3b --> scala3lib_b
    scala3b --> tasty_b
    scala3b --> sbtbridge_b
    scala3b --> repl
    scala3b --> scaladoc
    scala3b --> staging
```

**Diagram: Project Dependency Structure**

### Key Project Types

**Core Compiler Projects:**
- `scala3-interfaces` [project/Build.scala:615-623](): Java-only interfaces with `commonJavaSettings` [project/Build.scala:348-356]()
- `scala3-compiler-nonbootstrapped` / `scala3-compiler-bootstrapped`: Main compiler implementation

**Library Projects:**
- `scala-library-nonbootstrapped` [project/Build.scala:936-1073](): Scala 2.13 standard library with `ScalaLibraryPlugin`
- `scala3-library-nonbootstrapped` / `scala3-library-bootstrapped`: Scala 3 standard library additions

**Tool Projects:**
- `scala3-repl` [project/Build.scala:1388-1412](): Interactive REPL
- `scaladoc` [project/Build.scala:1562-1655](): Documentation generator
- `scala3-staging` [project/Build.scala:1413-1437](): Staging metaprogramming support
- `scala3-tasty-inspector` [project/Build.scala:1438-1467](): TASTy inspection API

Sources: [build.sbt:1-54](), [project/Build.scala:615-1655]()

---

## Build Configuration Hierarchy

The build defines a hierarchy of settings that configure compilation, testing, and publishing.

### Settings Hierarchy

```mermaid
graph TB
    thisBuildSettings["thisBuildSettings<br/>organization, scalacOptions,<br/>test options, develocity config"]
    globalSettings["globalSettings<br/>credentials, PGP keys,<br/>JVM options"]
    commonSettings["commonSettings<br/>+ publishSettings<br/>source dirs, dependencies,<br/>manifest attributes"]

    commonJavaSettings["commonJavaSettings<br/>Java-only projects<br/>autoScalaLibrary := false"]
    commonDottySettings["commonDottySettings<br/>Dotty compilation<br/>autoScalaLibrary := false"]

    commonBootstrappedSettings["commonBootstrappedSettings<br/>+ commonDottySettings<br/>scalaVersion := dottyNonBootstrappedVersion<br/>scalaInstance from non-bootstrapped"]

    fetchedScalaInstanceSettings["fetchedScalaInstanceSettings<br/>scalaInstance from Maven"]
    bootstrappedScalaInstanceSettings["bootstrappedScalaInstanceSettings<br/>scalaInstance from non-bootstrapped jars"]

    thisBuildSettings -.inThisBuild.-> allProjects["All Projects"]
    globalSettings -.inScope Global.-> allProjects

    commonSettings --> commonJavaSettings
    commonSettings --> commonDottySettings
    commonDottySettings --> commonBootstrappedSettings

    fetchedScalaInstanceSettings --> nonbootstrapped["Non-Bootstrapped<br/>Projects"]
    bootstrappedScalaInstanceSettings --> utilities["Utility<br/>Projects"]
    commonBootstrappedSettings --> bootstrapped["Bootstrapped<br/>Projects"]
```

**Diagram: Build Settings Hierarchy**

### thisBuildSettings

Defined in [project/Build.scala:181-264]() and applied via [build.sbt:52]():

- **Organization:** `dottyOrganization = "org.scala-lang"` [project/Build.scala:182]()
- **Compiler Options:** `-feature`, `-deprecation`, `-encoding UTF8`, `--java-output-version:8`, `-Yexplicit-nulls`, `-Wsafe-init` [project/Build.scala:187-198]()
- **Test Configuration:** JUnit with verbose output [project/Build.scala:215](), parallel execution disabled [project/Build.scala:210]()
- **Develocity Configuration:** Build scan publishing, caching configuration, test retry policy [project/Build.scala:218-258]()

### commonSettings

Defined in [project/Build.scala:312-345]():

- **Source Directories:** `src`, `test`, `resources`, `test-resources` [project/Build.scala:313-318]()
- **Dependencies:** `junit-interface` for testing [project/Build.scala:323]()
- **Manifest Attributes:** `Automatic-Module-Name` for Java 9+ module system [project/Build.scala:331-334]()
- **Cache Key Components:** Includes `extraDevelocityCacheInputFiles` [project/Build.scala:337-344]()

### commonBootstrappedSettings

Defined in [project/Build.scala:536-588]():

- **Version:** `dottyVersion` [project/Build.scala:541]()
- **Scala Version:** `dottyNonBootstrappedVersion` [project/Build.scala:542]()
- **Module Name:** Strips `-bootstrapped` suffix for artifact naming [project/Build.scala:552]()
- **Target Directory:** `out/bootstrap/{name}` to avoid conflicts [project/Build.scala:555]()
- **Scala Instance:** Custom configuration using non-bootstrapped compiler jars [project/Build.scala:559-583]()

Sources: [project/Build.scala:181-588](), [build.sbt:52-53]()

---

## CI/CD Pipeline

The CI/CD infrastructure uses GitHub Actions workflows to test, build, and publish releases. For details, see [CI/CD Workflows](#9.2).

### Main CI Workflow

The primary workflow is [.github/workflows/ci.yaml](). It defines job dependencies and orchestrates the entire build pipeline.

```mermaid
graph TB
    trigger["Trigger:<br/>push to tag, branch, PR,<br/>merge group"]

    stdlib["stdlib-tests<br/>Compile all library components<br/>in dependency order"]

    test_win["test_windows_full<br/>Windows full test suite"]

    scalafmt["scalafmt<br/>Code formatting check"]

    build_sdk["build-sdk-package<br/>Build platform-specific SDKs"]

    build_msi["build-msi-package<br/>Build Windows MSI installer"]
    test_msi["test-msi-package<br/>Test MSI installation"]

    build_choco["build-chocolatey-package<br/>Build Chocolatey package"]
    test_choco["test-chocolatey-package<br/>Test Chocolatey installation"]

    publish["publish_release<br/>Publish to Maven + GitHub"]

    trigger --> stdlib
    trigger --> test_win
    trigger --> scalafmt
    trigger --> build_sdk
    trigger --> build_msi

    stdlib -->|on tag push| publish
    build_msi --> test_msi
    build_sdk --> build_choco
    build_choco -.optional.-> test_choco

    publish --> maven["Maven Central<br/>org.scala-lang"]
    publish --> github["GitHub Releases<br/>SDKs + MSI"]
```

**Diagram: CI Workflow Orchestration**

Key jobs in [.github/workflows/ci.yaml:53-283]():

- **stdlib-tests** [ci.yaml:55-58](): Calls [.github/workflows/stdlib.yaml]() on tag pushes before release
- **test_windows_full** [ci.yaml:60-82](): Compiles and tests on Windows self-hosted runner
- **publish_release** [ci.yaml:84-232](): Publishes artifacts when tags are pushed
- **build-msi-package** [ci.yaml:233-237](): Builds MSI installer via [.github/workflows/build-msi.yml]()
- **build-sdk-package** [ci.yaml:248-257](): Builds platform-specific SDKs via [.github/workflows/build-sdk.yml]()

### Standard Library Workflow

[.github/workflows/stdlib.yaml]() compiles all library components in dependency order with parallel jobs:

**Compilation Order:**
1. `scala-library-nonbootstrapped`, `scala3-interfaces` (parallel) [stdlib.yaml:18-69]()
2. `scala3-library-nonbootstrapped` [stdlib.yaml:35-51]()
3. `tasty-core-nonbootstrapped` [stdlib.yaml:70-85]()
4. `scala3-compiler-nonbootstrapped` [stdlib.yaml:87-102]()
5. `scala3-sbt-bridge-nonbootstrapped` [stdlib.yaml:104-119]()
6. `scala-library-bootstrapped` [stdlib.yaml:121-138]()
7. `scala3-library-bootstrapped` [stdlib.yaml:140-156]()
8. `tasty-core-bootstrapped` [stdlib.yaml:158-173]()
9. `scala3-compiler-bootstrapped` [stdlib.yaml:175-190]()
10. `scala3-sbt-bridge-bootstrapped`, `scala3-staging`, `scala3-tasty-inspector`, tool projects (parallel) [stdlib.yaml:192-352]()

The workflow also runs MiMa binary compatibility checks [stdlib.yaml:358-468]() and comprehensive test suites [stdlib.yaml:474-727]().

Sources: [.github/workflows/ci.yaml](), [.github/workflows/stdlib.yaml]()

---

## Distribution and Packaging

The build produces multiple distribution formats for different platforms and package managers. For details, see [Distribution and Packaging](#9.4).

### Platform-Specific Distributions

Distribution projects are defined in [project/Build.scala:1842-2063]():

| Project | Target | Output Format |
|---------|--------|---------------|
| `dist` | Universal (JVM-based) | ZIP, TAR.GZ |
| `dist-linux-x86_64` | Linux x86-64 | ZIP, TAR.GZ with native launchers |
| `dist-linux-aarch64` | Linux ARM64 | ZIP, TAR.GZ with native launchers |
| `dist-mac-x86_64` | macOS x86-64 | ZIP, TAR.GZ with native launchers |
| `dist-mac-aarch64` | macOS ARM64 | ZIP, TAR.GZ with native launchers |
| `dist-win-x86_64` | Windows x86-64 | ZIP with native launchers |

### Universal Distribution

The base `dist` project [project/Build.scala:1842-1920]() uses `UniversalPlugin` to package:

- Compiler jars: `scala3-compiler`, `scala3-library`, `scala-library`, `tasty-core`, `scala3-interfaces`
- Tool jars: `scaladoc`, `scala3-tasty-inspector`, `scala3-staging`
- Scripts: `common`, `scala`, `scalac`, `scaladoc` from [compiler/src/dotty/tools/scripts/]()
- Dependencies: External libraries via `(Compile / externalDependencyClasspath)`

```
mappings := {
  val compilerMappings = (scala3-compiler-bootstrapped / Compile / exportedProductJars).value
  val libraryMappings = (scala3-library-bootstrapped / Compile / exportedProducts).value
  val interfaces = (scala3-interfaces / Compile / exportedProducts).value
  val tastyCore = (tasty-core-bootstrapped / Compile / exportedProducts).value

  val scalaLibrary = fetchArtifact(scala-library-bootstrapped)
  val scaladoc = fetchArtifact(scaladoc)
  val tastyInspector = fetchArtifact(scala3-tasty-inspector)
  val staging = fetchArtifact(scala3-staging)

  val scripts = List("common", "scala", "scalac", "scaladoc")

  compilerMappings ++ libraryMappings ++ interfaces ++ tastyCore ++
    List(scalaLibrary, scaladoc, tastyInspector, staging) ++
    scripts.map(s => sourceDirectory.value / "bin" / s -> s"bin/$s")
}
```

[project/Build.scala:1859-1903]()

### Platform-Specific Launchers

Platform distributions like `dist-linux-x86_64` [project/Build.scala:1922-1983]() add native launcher executables:

- `scala-cli` launcher downloaded from GitHub releases [project/Build.scala:1937-1954]()
- Coursier jar for dependency resolution [project/Build.scala:1955-1962]()
- Platform-specific `scala`, `scalac`, `scaladoc` shell scripts [project/Build.scala:1963-1980]()

### Windows MSI Package

The MSI installer is built via [.github/workflows/build-msi.yml]() using sbt's `WindowsPlugin`:

```
sbt 'dist-win-x86_64/Windows/packageBin'
```

The MSI configuration is in [project/Build.scala:2007-2025]() and creates a `.msi` file at `dist/win-x86_64/target/windows/scala.msi`.

### Chocolatey Package

The Chocolatey build workflow [.github/workflows/build-chocolatey.yml]() creates a `.nupkg` file:

1. Replace version placeholder in `pkgs/chocolatey/scala.nuspec` [build-chocolatey.yml:32-36]()
2. Replace URL and checksum in `pkgs/chocolatey/tools/chocolateyInstall.ps1` [build-chocolatey.yml:38-48]()
3. Run `choco pack` to create `.nupkg` [build-chocolatey.yml:50]()

Sources: [project/Build.scala:1842-2063](), [.github/workflows/build-msi.yml](), [.github/workflows/build-chocolatey.yml](), [.github/workflows/build-sdk.yml]()

---

## Publishing

The build publishes artifacts to multiple repositories using different workflows.

### Publishing Configuration

Publishing settings are defined in [project/Build.scala:2065-2150]():

```scala
lazy val publishSettings = Def.settings(
  publishMavenStyle := true,
  isSnapshot := dottyVersion.contains("NIGHTLY"),
  publishTo := {
    val nexus = "https://central.sonatype.com/"
    if (isSnapshot.value)
      Some("snapshots" at nexus + "content/repositories/snapshots")
    else
      Some("releases" at nexus + "service/local/staging/deploy/maven2")
  },
  publishConfiguration := publishConfiguration.value.withOverwrite(true),
  publishLocalConfiguration := publishLocalConfiguration.value.withOverwrite(true),

  licenses += ("Apache-2.0", url("https://www.apache.org/licenses/LICENSE-2.0")),
  homepage := Some(url(homepageUrl)),
  scmInfo := Some(ScmInfo(
    url(dottyGithubUrl),
    "scm:git:git@github.com:scala/scala3.git"
  ))
)
```

### Maven Central Publishing

The release workflow [.github/workflows/ci.yaml:206-231]() publishes to Maven Central:

**Step 1: Publish org.scala-lang artifacts** [ci.yaml:207-225]():
```bash
./project/scripts/sbtPublish "all
  scala-library-bootstrapped/publishSigned
  scala3-compiler-bootstrapped/publishSigned
  scala3-interfaces/publishSigned
  scala3-language-server/publishSigned
  scala3-library-bootstrapped/publishSigned
  scala3-library-sjs/publishSigned
  scala3-presentation-compiler/publishSigned
  scala3-repl/publishSigned
  scala3-sbt-bridge-bootstrapped/publishSigned
  scala3-staging/publishSigned
  scala3-tasty-inspector/publishSigned
  scaladoc/publishSigned
  tasty-core-bootstrapped/publishSigned
;sonaUpload"
```

**Step 2: Publish org.scala-js artifacts** [ci.yaml:227-231]():
```bash
rm -rf ./target/sona-staging/
./project/scripts/sbtPublish "scala-library-sjs/publishSigned ;sonaUpload"
```

The `sbtPublish` script [project/scripts/sbtPublish]() configures PGP signing using Bouncy Castle instead of GPG [project/scripts/sbtPublish:27-28]().

### GitHub Releases

The workflow creates GitHub releases with SDKs [ci.yaml:142-204]():

1. Prepare SDKs for all platforms by running `Universal/packageBin` and `Universal/packageZipTarball` [ci.yaml:145-166]()
2. Calculate SHA256 checksums for each archive [ci.yaml:156-159]()
3. Download MSI package from artifacts [ci.yaml:168-178]()
4. Create GitHub release with `gh release create` [ci.yaml:186-204]():
   - Draft release with changelog from `changelogs/{tag}.md`
   - Attach all `.zip`, `.tar.gz`, `.sha256`, and `.msi` files
   - Mark as prerelease if tag contains `-RC`

### Nightly Releases

The nightly workflow [.github/workflows/release-nightly.yml]() runs daily at 3 AM UTC [release-nightly.yml:7]():

1. Run `stdlib-tests` workflow [release-nightly.yml:10-12]()
2. Publish to Maven via [.github/workflows/release-maven-artifacts.yml]() [release-nightly.yml:14-19]()
3. Generate documentation and deploy to `nightly.scala-lang.org` [release-nightly.yml:22-51]()

The `release-maven-artifacts.yml` workflow [.github/workflows/release-maven-artifacts.yml:13-103]():
- Checks if version is already published using [project/scripts/is-version-published.sh]() [release-maven-artifacts.yml:41-45]()
- Publishes via `sbt scala3-bootstrapped/publishSigned` [release-maven-artifacts.yml:48]()
- Uses environment variables from `release-nightly` GitHub environment [release-maven-artifacts.yml:18-22]()

Sources: [project/Build.scala:2065-2150](), [.github/workflows/ci.yaml:142-231](), [project/scripts/sbtPublish](), [.github/workflows/release-nightly.yml](), [.github/workflows/release-maven-artifacts.yml]()

---

## Binary Compatibility

The build enforces binary compatibility using MiMa (Migration Manager for Scala) and TASTy compatibility checks. For details, see [Binary Compatibility](#9.3).

### MiMa Configuration

Common MiMa settings are defined in [project/Build.scala:597-613]():

```scala
lazy val commonMiMaSettings = Def.settings(
  mimaPreviousArtifacts += {
    val thisProjectID = projectID.value
    val crossedName = thisProjectID.crossVersion match {
      case cv: Disabled => thisProjectID.name
      case cv: Binary => s"${thisProjectID.name}_${cv.prefix}3${cv.suffix}"
    }
    (thisProjectID.organization % crossedName % mimaPreviousDottyVersion)
  },

  mimaCheckDirection := (compatMode match {
    case CompatMode.BinaryCompatible          => "backward"
    case CompatMode.SourceAndBinaryCompatible => "both"
  }),

  mimaExcludeAnnotations += "scala.annotation.experimental"
)
```

**Binary Compatibility Version:** `mimaPreviousDottyVersion = "3.8.0"` [project/Build.scala:123]()

### Compatibility Mode

The `compatMode` determines the level of compatibility checking [project/Build.scala:135-140]():

```scala
val compatMode = {
  val VersionRE = """^\d+\.(\d+)\.(\d+)""".r
  developedVersion match {
    case VersionRE(_, "0")   => CompatMode.BinaryCompatible          // Patch = 0
    case _                   => CompatMode.SourceAndBinaryCompatible // Patch > 0
  }
}
```

For version `3.9.0`, the mode is `BinaryCompatible` because the patch version is `0` [project/Build.scala:138]().

### MiMa Filters

Projects can exclude specific breaking changes using `MiMaFilters`. For example, `scala3-interfaces` [project/Build.scala:620-622]():

```scala
mimaForwardIssueFilters := MiMaFilters.Interfaces.ForwardsBreakingChanges,
mimaBackwardIssueFilters := MiMaFilters.Interfaces.BackwardsBreakingChanges,
```

### TASTy Compatibility

The expected TASTy version is validated at [project/Build.scala:86-87]():

```scala
val expectedTastyVersion = "28.9-experimental-1"
checkReleasedTastyVersion()
```

The TASTy version format is `{major}.{minor}-experimental-{patch}`:
- Major version: Always `28` [project/Build.scala:77]()
- Minor version: Matches compiler minor version or `minor + 1` depending on development stage [project/Build.scala:78-81]()
- Experimental flag: Set for nightly builds and first release candidate [project/Build.scala:82-84]()

### MiMa Workflow Integration

The stdlib workflow [.github/workflows/stdlib.yaml:358-468]() runs MiMa checks for:
- `scala3-interfaces` [stdlib.yaml:377-393]()
- `tasty-core-nonbootstrapped` [stdlib.yaml:395-411]()
- `scala-library-bootstrapped` [stdlib.yaml:413-432]() (also runs `missinglinkCheck`)
- `tasty-core-bootstrapped` [stdlib.yaml:434-450]()
- `scala-library-sjs` [stdlib.yaml:452-468]()

Sources: [project/Build.scala:123-140](), [project/Build.scala:597-613](), [project/Build.scala:620-622](), [.github/workflows/stdlib.yaml:358-468](), [project/Build.scala:70-87]()

---

## Custom Build Tasks

The build defines several custom sbt tasks for development workflows.

### testCompilation Task

Defined in [project/Build.scala:756-788](), this task runs compiler tests with filtering:

```
sbt testCompilation [--help] [--from-tasty] [--update-checkfiles] [--failed] [<filter>]
```

Options:
- `--from-tasty`: Run `dotty.tools.dotc.FromTastyTests` instead of `*CompilationTests`
- `--update-checkfiles`: Override mismatched checkfiles with current output
- `--failed`: Re-run only failed tests
- `<filter>`: Substring filter for test file paths

The task constructs an sbt command [project/Build.scala:782-786]():
```scala
val test = if (fromTasty) "dotty.tools.dotc.FromTastyTests"
           else "dotty.tools.dotc.*CompilationTests dotty.tools.dotc.coverage.*"
val cmd = s" $test -- --exclude-categories=dotty.SlowTests" +
  (if (updateCheckfile) " -Ddotty.tests.updateCheckfiles=TRUE" else "") +
  (if (rerunFailed) " -Ddotty.tests.rerunFailed=TRUE" else "") +
  (if (args1.nonEmpty) " -Ddotty.tests.filter=" + args1.mkString(" ") else "")
```

### scalac Task

Defined in [project/Build.scala:722-755](), this task provides a command-line interface to the compiler:

```
sbt scalac [options] <files>
```

Special modes:
- `-decompile`: Run `dotty.tools.dotc.decompiler.Main` [project/Build.scala:737]()
- `-print-tasty`: Run `dotty.tools.dotc.core.tasty.TastyPrinter` [project/Build.scala:738]()
- `-Ythrough-tasty`: Run `dotty.tools.dotc.fromtasty.Debug` [project/Build.scala:739]()

The task automatically adds `-d` flag with default output directory [project/Build.scala:731-733]() and injects classpath [project/Build.scala:751]().

### Property File Generation

The build generates runtime properties files [project/Build.scala:379-417]():

**compiler.properties** [project/Build.scala:389-403]():
```properties
version.number=${version.value}
maven.version.number=${version.value}
git.hash=${VersionUtil.gitHash}
copyright.string=Copyright 2002-${currentYear}, LAMP/EPFL
```

**library.properties** [project/Build.scala:407-416]():
```properties
version.number=${version.value}
maven.version.number=${version.value}
copyright.string=Copyright 2002-${currentYear}, LAMP/EPFL
shell.banner=${shellBanner}
```

These files are consumed by `dotty.tools.dotc.config.Properties` and `scala.util.Properties` at runtime.

Sources: [project/Build.scala:722-788](), [project/Build.scala:379-417]()

---

