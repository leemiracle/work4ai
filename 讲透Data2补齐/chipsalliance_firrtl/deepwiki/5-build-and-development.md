<!-- source: DeepWiki mcp.deepwiki.com · repo chipsalliance/firrtl · page 5 Build and Development · fetched 2026-11-22 -->

# Build and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/configs/mergify_config.yml](.github/configs/mergify_config.yml)
- [.github/workflows/setup-oss-cad-suite/action.yml](.github/workflows/setup-oss-cad-suite/action.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [.install_verilator.sh](.install_verilator.sh)
- [.install_yosys.sh](.install_yosys.sh)
- [.mergify.yml](.mergify.yml)
- [.run_formal_checks.sh](.run_formal_checks.sh)
- [.scalafmt.conf](.scalafmt.conf)
- [build.sbt](build.sbt)
- [build.sc](build.sc)
- [project/build.properties](project/build.properties)
- [project/plugins.sbt](project/plugins.sbt)
- [scripts/formal_equiv.sh](scripts/formal_equiv.sh)

</details>



This page documents the build system, testing infrastructure, and development workflow for the FIRRTL compiler. It provides technical details on how to build, test, and contribute to the FIRRTL project. For information about the compiler architecture, see [FIRRTL Compilation Pipeline](#3), and for annotation systems, see [Annotation System](#4).

## Build Systems

FIRRTL supports two build systems: SBT (Simple Build Tool) and Mill. SBT is the primary build system used for development and CI/CD, while Mill provides an alternative build experience.

### SBT Configuration

SBT is configured with a modular settings approach. The main settings are organized into logical groups:

```mermaid
flowchart TD
    subgraph "SBT Build Configuration"
        commonSettings["commonSettings"] --> firrtlSettings["firrtlSettings"]
        firrtlSettings --> |configures| firrtlProject["firrtl project"]
        
        protobufSettings["protobufSettings"] --> firrtlProject
        antlrSettings["antlrSettings"] --> firrtlProject
        assemblySettings["assemblySettings"] --> firrtlProject
        publishSettings["publishSettings"] --> firrtlProject
        docSettings["docSettings"] --> firrtlProject
        mimaSettings["mimaSettings"] --> firrtlProject
    end
    
    firrtlProject --> benchmark["benchmark project"]
    firrtlProject --> fuzzer["fuzzer project"]
    firrtlProject --> jqf["jqf project"]
```

Key SBT settings include:

- **Version configuration**: Scala 2.12.17 and 2.13.10 are supported cross-versions
- **Dependency management**: Libraries such as scopt, json4s, and others
- **Plugin configuration**: Antlr4 for grammar parsing, Protobuf for serialization
- **Assembly configuration**: For creating standalone JAR files

Sources:
[build.sbt:1-186]()
[project/plugins.sbt:1-33]()
[project/build.properties:1-2]()

### Mill Configuration

Mill provides an alternative build system with similar configurations but a different syntax:

```mermaid
flowchart TD
    firrtlCross["firrtl Cross Module"] --> config["Configuration Functions"]
    
    subgraph "Configuration Functions"
        ivyDeps["ivyDeps()"] 
        publishVersion["publishVersion()"]
        generatedSources["generatedSources()"]
        antlr4Source["generatedAntlr4Source()"]
        protoSource["generatedProtoSources()"]
    end
    
    firrtlCross --> test["test module"]
```

Mill configuration handles:
- Cross-compilation for Scala 2.12 and 2.13
- Dependency management similar to SBT
- Code generation from Antlr and Protobuf
- Test configuration

Sources:
[build.sc:1-324]()

## Development Environment Setup

A proper development environment requires:

1. **JDK 8** (or higher)
2. **Scala** (2.12.17 or 2.13.10)
3. **SBT** (1.8.2) or **Mill**
4. For formal verification: **Yosys** or **OSS CAD Suite**

For CI environments and formal verification, FIRRTL provides scripts to set up required tools:

- `.install_yosys.sh` - Installs Yosys for formal verification
- `.install_verilator.sh` - Installs Verilator for simulation
- GitHub Actions workflows include setup for the OSS CAD Suite

Sources:
[.install_yosys.sh:1-12]()
[.install_verilator.sh:1-19]()
[.github/workflows/setup-oss-cad-suite/action.yml:1-14]()

## Building FIRRTL

### SBT Build Process

```mermaid
flowchart LR
    source["Source Code"] --> sbt["SBT Build Tools"]
    
    subgraph "SBT Build Flow"
        compile["compile"] --> test["test"]
        test --> assembly["assembly"]
        test --> publishLocal["publishLocal"]
    end
    
    sbt --> |generates| jar["firrtl.jar"]
    sbt --> |unit tests| testResults["Test Results"]
    sbt --> |documentation| docs["ScalaDoc"]
```

Common SBT commands:

- `sbt compile` - Compiles the FIRRTL code
- `sbt test` - Runs the test suite
- `sbt assembly` - Creates a standalone JAR at `./utils/bin/firrtl.jar`
- `sbt "runMain firrtl.stage.FirrtlMain [args]"` - Runs FIRRTL directly

Sources:
[build.sbt:74-78](), [build.sbt:80-90]()

### Mill Build Process

Mill provides similar commands:

- `mill firrtl[2.12.17].compile` - Compiles for Scala 2.12
- `mill firrtl[2.13.10].compile` - Compiles for Scala 2.13
- `mill firrtl[2.13.10].test` - Runs tests for Scala 2.13

Sources:
[build.sc:14-324]()

## Testing Framework

The FIRRTL testing infrastructure combines ScalaTest-based unit testing with formal verification.

```mermaid
flowchart TD
    subgraph "FIRRTL Testing Framework"
        direction LR
        scalatest["ScalaTest Suite"] --> unitTests["Unit Tests"]
        scalatest --> integrationTests["Integration Tests"]
        formalTests["Formal Verification"] --> yosysEquiv["Yosys Equivalence Check"]
        fuzzTests["Fuzzing"] --> jqfFuzz["JQF Fuzzing"]
    end
    
    unitTests --> results["Test Results"]
    integrationTests --> results
    yosysEquiv --> formalResults["Formal Verification Results"]
    jqfFuzz --> fuzzResults["Fuzzing Results"]
```

### Unit and Integration Testing

FIRRTL uses ScalaTest for unit and integration testing. The test dependencies are defined in:

- SBT: `"org.scalatest" %% "scalatest" % "3.2.14" % "test"`
- Mill: `ivy"org.scalatest::scalatest:3.2.14"`

Test cases are run with:
- `sbt test` - Runs all tests
- `sbt "testOnly firrtl.PackageName*"` - Runs specific test suites

Sources:
[build.sbt:30-34](), [build.sc:68-79]()

### Formal Verification

FIRRTL includes formal verification using Yosys to ensure correctness between versions. The formal equivalence testing:

1. Compiles the same design with two different FIRRTL versions
2. Uses Yosys to formally prove the outputs are equivalent

This is particularly useful for ensuring that optimizations and transformations don't change circuit behavior.

The formal verification scripts:
- `scripts/formal_equiv.sh` - Compares FIRRTL output between two git revisions
- `.run_formal_checks.sh` - Used by CI to validate pull requests

Sources:
[scripts/formal_equiv.sh:1-71](), [.run_formal_checks.sh:1-30]()

### Fuzzing

FIRRTL includes JQF-based fuzzing support for finding bugs through randomized testing:

- `fuzzer` project for running fuzzing tests
- JQF integration for guided fuzzing

Commands for fuzzing:
- `sbt "fuzzer/jqfFuzz [test class] [test method]"`
- `sbt "fuzzer/jqfRepro [test class] [test method]"`

Sources:
[build.sbt:210-259]()

## Continuous Integration

FIRRTL uses GitHub Actions for CI/CD, defined in `.github/workflows/test.yml`.

```mermaid
flowchart TD
    pr["Pull Request"] --> |triggers| ci["CI Workflow"]
    
    subgraph "CI Workflow"
        test["SBT Test"]
        millTest["Mill Sanity Check"]
        equiv["Formal Equivalence"]
    end
    
    ci --> testResults["All Tests Passed"]
    push["Push to Master/Release Branch"] --> |triggers| publish["Publish Workflow"]
    publish --> sonatype["Sonatype Repository"]
```

Key CI steps:
1. **Compile and test** - Both Scala 2.12 and 2.13
2. **Mill validation** - Ensures Mill build works
3. **Formal equivalence** - On selected designs (RocketCore, FPU, etc.)
4. **Publication** - For pushes to main branches

The CI configuration includes:
- Cross-version testing for Scala 2.12 and 2.13
- Documentation generation
- Build artifact creation
- Binary compatibility checks using MiMa

Sources:
[.github/workflows/test.yml:1-132]()

## Publishing and Release Process

FIRRTL uses `sbt-ci-release` for publishing to Sonatype. The release workflow:

1. Merging to main branches triggers CI
2. CI builds and tests the code
3. For tagged releases, artifacts are published to Sonatype

The publish configuration is defined in `publishSettings` in `build.sbt`.

Binary compatibility is maintained and checked using MiMa, which ensures API stability:
- `sbt mimaReportBinaryIssues` - Reports any binary incompatibilities

Sources:
[build.sbt:100-129](), [build.sbt:63-65]()

## Code Style and Formatting

FIRRTL uses Scalafmt for code formatting, configured in `.scalafmt.conf`:

- 120 character line length
- Standard formatting rules
- Configured via `.scalafmt.conf`

Formatting is checked in CI for PRs and can be run locally:
- `sbt scalafmtCheckAll` - Checks formatting
- `sbt scalafmtAll` - Formats all files

Sources:
[.scalafmt.conf:1-27]()

## Documentation Generation

FIRRTL uses ScalaDoc with customized settings for API documentation:

- ScalaUnidoc plugin combines all documentation
- Custom ScalaDoc settings in `docSettings`
- Documentation links to the source code on GitHub

Commands:
- `sbt doc` - Generates documentation
- `sbt unidoc` - Generates unified documentation

Sources:
[build.sbt:131-162]()

---

