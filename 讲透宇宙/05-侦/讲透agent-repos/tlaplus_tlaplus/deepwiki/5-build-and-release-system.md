<!-- source: DeepWiki mcp.deepwiki.com · repo tlaplus/tlaplus · page 5 Build and Release System · fetched 2026-11-19 -->

# Build and Release System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/perf.yml](.github/workflows/perf.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/rrsync-inria.yml](.github/workflows/rrsync-inria.yml)
- [.gitignore](.gitignore)
- [general/performance/Bloemen/BloemenSCC.tla](general/performance/Bloemen/BloemenSCC.tla)
- [general/performance/Bloemen/MC.cfg](general/performance/Bloemen/MC.cfg)
- [general/performance/Bloemen/MC.tla](general/performance/Bloemen/MC.tla)
- [general/performance/EWD840/EWD840.tla](general/performance/EWD840/EWD840.tla)
- [general/performance/EWD840/MC.cfg](general/performance/EWD840/MC.cfg)
- [general/performance/EWD840/MC.tla](general/performance/EWD840/MC.tla)
- [general/performance/Ghostferry/MC.cfg](general/performance/Ghostferry/MC.cfg)
- [general/performance/Ghostferry/MC.tla](general/performance/Ghostferry/MC.tla)
- [general/performance/Ghostferry/README.md](general/performance/Ghostferry/README.md)
- [general/performance/Ghostferry/ghostferry.tla](general/performance/Ghostferry/ghostferry.tla)
- [general/performance/Grid5k/Grid5k.tla](general/performance/Grid5k/Grid5k.tla)
- [general/performance/Grid5k/MC.cfg](general/performance/Grid5k/MC.cfg)
- [general/performance/Grid5k/MC.tla](general/performance/Grid5k/MC.tla)
- [pom.xml](pom.xml)
- [tlatools/org.lamport.tlatools/.classpath](tlatools/org.lamport.tlatools/.classpath)
- [tlatools/org.lamport.tlatools/META-INF/MANIFEST.MF](tlatools/org.lamport.tlatools/META-INF/MANIFEST.MF)
- [tlatools/org.lamport.tlatools/customBuild.xml](tlatools/org.lamport.tlatools/customBuild.xml)
- [tlatools/org.lamport.tlatools/lib/gson/gson-2.14.0.jar](tlatools/org.lamport.tlatools/lib/gson/gson-2.14.0.jar)
- [tlatools/org.lamport.tlatools/lib/javacc-4.0.jar](tlatools/org.lamport.tlatools/lib/javacc-4.0.jar)
- [tlatools/org.lamport.tlatools/lib/javax.mail/mailapi-1.6.8.jar](tlatools/org.lamport.tlatools/lib/javax.mail/mailapi-1.6.8.jar)
- [tlatools/org.lamport.tlatools/lib/javax.mail/smtp-1.6.8.jar](tlatools/org.lamport.tlatools/lib/javax.mail/smtp-1.6.8.jar)
- [tlatools/org.lamport.tlatools/lib/vendored-jars.json](tlatools/org.lamport.tlatools/lib/vendored-jars.json)
- [tlatools/org.lamport.tlatools/ossrh.xml](tlatools/org.lamport.tlatools/ossrh.xml)
- [tlatools/org.lamport.tlatools/pom.xml](tlatools/org.lamport.tlatools/pom.xml)
- [toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml](toolbox/org.lamport.tla.toolbox.feature.standalone/feature.xml)
- [toolbox/org.lamport.tla.toolbox.feature.uitest/feature.xml](toolbox/org.lamport.tla.toolbox.feature.uitest/feature.xml)
- [toolbox/org.lamport.tla.toolbox.jnlp/files/dist-tlc.zip](toolbox/org.lamport.tla.toolbox.jnlp/files/dist-tlc.zip)
- [toolbox/org.lamport.tla.toolbox.p2repository/category.xml](toolbox/org.lamport.tla.toolbox.p2repository/category.xml)
- [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target](toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target)
- [toolbox/org.lamport.tla.toolbox.product.product/entitlements.plist](toolbox/org.lamport.tla.toolbox.product.product/entitlements.plist)
- [toolbox/org.lamport.tla.toolbox.product.product/pom.xml](toolbox/org.lamport.tla.toolbox.product.product/pom.xml)
- [toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java](toolbox/org.lamport.tla.toolbox.product.standalone/src/org/lamport/tla/toolbox/ApplicationWorkbenchWindowAdvisor.java)
- [toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java](toolbox/org.lamport.tla.toolbox.tool.tlc/src/org/lamport/tla/toolbox/tool/tlc/job/TLCProcessJob.java)
- [toolbox/org.lamport.tla.toolbox.uitest/META-INF/MANIFEST.MF](toolbox/org.lamport.tla.toolbox.uitest/META-INF/MANIFEST.MF)

</details>



The TLA+ Tools repository employs a dual build system: **Maven/Tycho** for Eclipse-based Toolbox artifacts and **Ant** for standalone tools. This system generates platform-specific packages for Linux, macOS (x86_64 and ARM64), and Windows, distributing them through GitHub Releases, INRIA servers (dl.tlapl.us), and Maven Central. This page documents the build infrastructure, CI/CD pipeline, code signing process, and release procedures.

## Build System Architecture

The TLA+ Tools repository uses a hybrid build approach combining Maven/Tycho and Ant. Maven coordinates the overall multi-module build and generates Eclipse-based Toolbox products, while Ant handles compilation and packaging of standalone tools like `tla2tools.jar`.

**Build System Architecture**

```mermaid
graph TB
    subgraph "Maven Multi-Module Build"
        [ParentPOM]["pom.xml (parent POM)"]
        [TychoPlugin]["Tycho Maven Plugin v4.0.13"]
        [TargetPlatform]["TLAToolbox.target (Eclipse 4.29)"]
        
        [ParentPOM] --> [TychoPlugin]
        [TychoPlugin] --> [TargetPlatform]
    end
    
    subgraph "Ant Build System"
        [CustomBuild]["customBuild.xml"]
        [JavaCC]["JavaCC Parser Generation"]
        [Compile]["Java Compilation"]
        [TestExec]["Test Execution"]
        [TLA2Tools]["tla2tools.jar"]
        
        [CustomBuild] --> [JavaCC]
        [CustomBuild] --> [Compile]
        [CustomBuild] --> [TestExec]
        [CustomBuild] --> [TLA2Tools]
    end
    
    subgraph "Build Products"
        [ToolboxZips]["Toolbox ZIP Files (Linux/Windows/macOS)"]
        [DebPackage]["Debian Package TLAToolbox-1.8.0.deb"]
        [P2Repo]["P2 Repository (Update Site)"]
        [StandaloneJar]["tla2tools.jar (Standalone)"]
    end
    
    [ParentPOM] -->|"invokes"| [CustomBuild]
    [TychoPlugin] --> [ToolboxZips]
    [TychoPlugin] --> [P2Repo]
    [CustomBuild] --> [StandaloneJar]
    [ToolboxZips] -->|"repackaged"| [DebPackage]
```

**Maven Module Structure**: The parent POM at [pom.xml:1-68]() defines 31+ modules including core tools (`org.lamport.tlatools`), OSGi bundles, Eclipse features, and the product definition. Tycho version 4.0.13 provides OSGi/Eclipse build capabilities [pom.xml:81-81]().

**Target Platform**: [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:1-54]() specifies Eclipse 4.29 as the base platform, pulling dependencies from Eclipse Update Sites, Eclipse Orbit, and JustJ JRE 17 [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:49-51]().

For details, see [Build System Overview](#5.1).

Sources: [pom.xml:1-81](), [toolbox/org.lamport.tla.toolbox.product.product/TLAToolbox.target:1-54](), [tlatools/org.lamport.tlatools/customBuild.xml:1-84]()

## Maven/Tycho Build Process

The Maven build orchestrates compilation across multiple modules using Tycho for OSGi/Eclipse integration. The build configuration includes code signing, platform-specific product generation, and P2 repository creation.

**Maven Build Flow**

```mermaid
flowchart TD
    [MavenCommand]["mvn verify"] --> [Enforcer]["maven-enforcer-plugin (Verify Java 11+)"]
    [Enforcer] --> [AntRun]["maven-antrun-plugin (Execute customBuild.xml)"]
    [AntRun] --> [TychoCompile]["tycho-compiler-plugin (Compile OSGi bundles)"]
    [TychoCompile] --> [JarSigner]["maven-jarsigner-plugin (Sign JARs)"]
    [JarSigner] --> [P2Metadata] ["tycho-p2-plugin (Generate P2 metadata)"]
    [P2Metadata] --> [ProductBuild]["tycho-p2-director-plugin (Materialize products)"]
    [ProductBuild] --> [Archive]["Archive products (Create ZIPs)"]
    
    [Archive] --> [LinuxZip]["TLAToolbox-1.8.0-linux.gtk.x86_64.zip"]
    [Archive] --> [WindowsZip]["TLAToolbox-1.8.0-win32.win32.x86_64.zip"]
    [Archive] --> [MacZip]["TLAToolbox-1.8.0-macosx.cocoa.x86_64.zip"]
```

**Key Maven Plugins**:

| Plugin | Purpose | Configuration |
|--------|---------|---------------|
| `tycho-maven-plugin` | Enables Tycho extensions | Version 4.0.13 [pom.xml:148-152]() |
| `tycho-compiler-plugin` | Compiles with Java 11 target | Uses `<release>11</release>` [pom.xml:158-158]() |
| `maven-jarsigner-plugin` | Signs JARs with certs | Configured at [pom.xml:173-180]() |
| `maven-antrun-plugin` | Invokes Ant `customBuild.xml` | Defined in [tlatools/org.lamport.tlatools/pom.xml:61-112]() |

For details, see [Maven/Tycho Multi-Module Build](#5.2).

Sources: [pom.xml:122-180](), [tlatools/org.lamport.tlatools/pom.xml:61-166]()

## Ant Build System

The Ant build system in [tlatools/org.lamport.tlatools/customBuild.xml]() handles JavaCC parser generation, Java compilation, and standalone packaging for the `tla2tools.jar` artifact.

**Ant Build Targets**

```mermaid
flowchart LR
    subgraph "Primary Targets"
        [default] --> [compile]
        [default] --> [compile-test]
        [default] --> [test]
        [default] --> [dist]
    end
    
    subgraph "Supporting Targets"
        [generate] ["generate (JavaCC)"]
        [clean]
        [dist-mixed-zip] ["dist-mixed-zip (Release)"]
    end
    
    [compile] --> [generate]
    [compile] --> [clean]
    [dist] --> [compile]
```

**Key Ant Targets**:

| Target | Description | Key Operations |
|--------|-------------|----------------|
| `generate` | Run JavaCC parser generator | Generates `TLAplusParser.java` from `tla+.jj` [tlatools/org.lamport.tlatools/customBuild.xml:106-122]() |
| `compile` | Compile Java sources | Compiles `src` to `class` with Java 11 target [tlatools/org.lamport.tlatools/customBuild.xml:145-165]() |
| `dist` | Create `tla2tools.jar` | Bundles classes and libraries like `jline` and `gson` [tlatools/org.lamport.tlatools/customBuild.xml:67-74]() |
| `test` | Run JUnit tests | Executes test suites with optional `test.halt` [tlatools/org.lamport.tlatools/customBuild.xml:137-141]() |

For details, see [Ant Build System](#5.3).

Sources: [tlatools/org.lamport.tlatools/customBuild.xml:67-165]()

## CI/CD Pipeline

The GitHub Actions workflows at [.github/workflows/main.yml]() and [.github/workflows/pr.yml]() implement continuous integration and deployment.

**CI/CD Workflow**

```mermaid
flowchart TB
    [Trigger]["Push/PR to master"] --> [Matrix]["Matrix (Ubuntu, macOS, Windows)"]
    [Matrix] --> [Setup]["Setup JDK 17"]
    [Setup] --> [AntTests]["Run Ant Tests (customBuild.xml)"]
    [AntTests] --> [MavenBuild]["Run Maven Build (Tycho)"]
    [MavenBuild] --> [Signing]["Code Signing & Notarization"]
    [Signing] --> [Artifacts]["Upload Release Artifacts"]
```

**Workflow Features**:
- **Matrix Build**: Runs on `ubuntu-latest`, `macos-latest`, and `windows-latest` [.github/workflows/main.yml:26-26]().
- **Code Signing**: Uses Comodo for Windows/Linux [.github/workflows/main.yml:103-124]() and Apple Developer ID for macOS.
- **Integration Testing**: Triggers builds for downstream projects like `tlaplus/CommunityModules` [.github/workflows/pr.yml:86-99]().

For details, see [CI/CD Pipeline](#5.4).

Sources: [.github/workflows/main.yml:18-38](), [.github/workflows/pr.yml:8-20](), [.github/workflows/pr.yml:86-99]()

## Release Process and Distribution

Distribution is handled through GitHub Releases, an INRIA server (dl.tlapl.us), and Maven Central.

**Release Procedures**:
- **Version Updates**: Versions are synchronized in `pom.xml` via the `<toolbox.version>` property [pom.xml:112-112]().
- **P2 Repository**: A P2 repository is generated for the Toolbox's internal update mechanism [pom.xml:63-64]().
- **Maven Central**: The `ossrh.xml` file configures distribution to Sonatype/Maven Central for the `tla2tools` artifact [tlatools/org.lamport.tlatools/ossrh.xml:47-56]().

For details, see [Release Process and Distribution](#5.5).

Sources: [pom.xml:63-112](), [tlatools/org.lamport.tlatools/ossrh.xml:1-90]()

## Testing Infrastructure

The testing infrastructure includes unit tests, long-running model checking tests, and UI validation.

- **JUnit Suites**: Covers core model checker logic and parser semantics executed via Ant [tlatools/org.lamport.tlatools/customBuild.xml:67-74]().
- **Performance Tests**: Scheduled workflows monitor TLC performance regressions by running against a baseline of examples [.github/workflows/perf.yml:1-82]().
- **Verification Tests**: Uses JPF (Java PathFinder) for formal verification of tool components [.github/workflows/pr.yml:101-116]().

For details, see [Testing Infrastructure](#5.6).

Sources: [tlatools/org.lamport.tlatools/customBuild.xml:91-103](), [.github/workflows/perf.yml:69-74](), [.github/workflows/pr.yml:101-116]()

---

