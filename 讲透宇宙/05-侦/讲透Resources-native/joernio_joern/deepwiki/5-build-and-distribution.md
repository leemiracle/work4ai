<!-- source: DeepWiki mcp.deepwiki.com · repo joernio/joern · page 5 Build and Distribution · fetched 2026-11-16 -->

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.sbt](build.sbt)
- [console/build.sbt](console/build.sbt)
- [joern-cli/build.sbt](joern-cli/build.sbt)
- [joern-cli/src/universal/schema-extender.sh](joern-cli/src/universal/schema-extender.sh)
- [joern-cli/src/universal/schema-extender/project/build.properties](joern-cli/src/universal/schema-extender/project/build.properties)
- [project/Projects.scala](project/Projects.scala)
- [project/Versions.scala](project/Versions.scala)
- [project/build.properties](project/build.properties)
- [querydb/build.sbt](querydb/build.sbt)

</details>



This page provides a high-level overview of how the Joern codebase is structured, built, tested, and distributed. Joern uses a multi-project SBT build system (`build.sbt` [build.sbt:1-175]()) to coordinate core components, query engines, and over a dozen language frontends into unified distribution artifacts. 

For detailed technical explanations, configuration specifics, and workflow steps, refer to the following child pages:
- [Project Structure](#5.1) — Organization of the root project, subprojects, frontend modules via `Projects.scala` [project/Projects.scala:1-35](), and dependency management through `Versions.scala` [project/Versions.scala:1-65]().
- [Build System](#5.2) — SBT build configuration, plugins, linter rules, frontend staging, and distribution packaging tasks (`createDistribution` in `build.sbt` [build.sbt:28-28]() and `querydb/build.sbt` [querydb/build.sbt:1-74]()).
- [Release Process and Containers](#5.3) — Automated release workflows, daily builds, cross-platform testing, Sonatype publishing (`publishingSettings` in `build.sbt` [build.sbt:31-46]()), and container images.
- [Testing Infrastructure](#5.4) — Test fixture frameworks, `TestCpg`/`Code2CpgFixture` implementations, dataflow test suites, and distribution testing scripts.

---

## 5.1 Project Structure

Joern is organized as a multi-project SBT build defined in `build.sbt` [build.sbt:1-175]() and `project/Projects.scala` [project/Projects.scala:1-35](). The root project aggregates core analysis libraries, the interactive console, the query database, and numerous frontend modules located under `joern-cli/frontends`. External and internal dependency versions are centrally managed in `project/Versions.scala` [project/Versions.scala:1-65](), which extracts version constants from `build.sbt`.

```mermaid
graph TB
    subgraph "RootBuild"
        root["root [build.sbt:119]"]
    end
    
    subgraph "CoreModules"
        joerncli["joerncli [project/Projects.scala:7]"]
        console["console [project/Projects.scala:9]"]
        semanticcpg["semanticcpg [project/Projects.scala:12]"]
        x2cpg["x2cpg [project/Projects.scala:16]"]
    end
    
    subgraph "LanguageFrontends"
        c2cpg["c2cpg [project/Projects.scala:14]"]
        javasrc2cpg["javasrc2cpg [project/Projects.scala:21]"]
        pysrc2cpg["pysrc2cpg [project/Projects.scala:17]"]
        kotlin2cpg["kotlin2cpg [project/Projects.scala:23]"]
    end

    root --> joerncli
    root --> console
    root --> semanticcpg
    root --> x2cpg
    root --> c2cpg
    root --> javasrc2cpg
    root --> pysrc2cpg
    root --> kotlin2cpg

    joerncli --> console
    console --> semanticcpg
    c2cpg --> x2cpg
    javasrc2cpg --> x2cpg
```
*Figure 5.1: High-level multi-project aggregation linking build definitions to code entities.*

For deep dives into project layout, module dependencies, and version synchronization scripts, see [Project Structure](#5.1).

Sources: `[build.sbt:1-176]`, `[project/Projects.scala:1-35]`, `[project/Versions.scala:1-65]()`

---

## 5.2 Build System

The build system leverages SBT (configured via `project/build.properties` [project/build.properties:1]()) with plugins such as `sbt-native-packager` to compile sources, execute linter rules, stage individual language frontends, and generate standalone distribution archives. Tasks like `createDistribution` in `build.sbt` [build.sbt:28-28]() package the core CLI tools along with all frontend binaries into release-ready zip files, while auxiliary tasks like `createDistribution` in `querydb/build.sbt` [querydb/build.sbt:1-74]() build separate extension packages.

```mermaid
graph LR
    subgraph "BuildTasks"
        compilerSettings["compilerSettings [build.sbt:49]"]
        stage["FrontendStage [joern-cli/build.sbt:44]"]
        pkg["UniversalPackageBin [joern-cli/build.sbt:24]"]
    end
    
    subgraph "ArtifactOutputs"
        cliZip["JoernCliZip [build.sbt:152]"]
        querydbZip["QueryDbZip [querydb/build.sbt:34]"]
    end

    compilerSettings --> stage
    stage --> pkg
    pkg --> cliZip
    compilerSettings --> querydbZip
```
*Figure 5.2: Compilation, frontend staging, and packaging tasks mapping to build code entities.*

For details on SBT configuration, linter rules, frontend staging, and artifact generation, see [Build System](#5.2).

Sources: `[build.sbt:28-95]`, `[joern-cli/build.sbt:1-112]`, `[querydb/build.sbt:1-74]`, `[project/build.properties:1]()`

---

## 5.3 Release Process and Containers

Releases and CI/CD operations are driven by GitHub Actions workflows that execute automated testing across Linux, macOS, and Windows platforms. Verified builds trigger tagging, publishing to Maven Central via Sonatype (`publishingSettings` in `build.sbt` [build.sbt:31-46]()), and the generation of GitHub releases containing distribution zips, checksums, and container definitions.

```mermaid
sequenceDiagram
    participant CI as GitHubActions
    participant SBT as SbtBuild [build.sbt:119]
    participant Sonatype as SonatypeOSS [build.sbt:41]
    participant GH as GitHubReleases

    CI->>SBT: sbt test
    SBT-->>CI: TestsPassed
    CI->>SBT: sbt ciReleaseSonatype
    SBT->>Sonatype: PublishArtifacts
    CI->>SBT: sbt createDistribution
    SBT-->>CI: joern-cli.zip
    CI->>GH: CreateReleaseAndUploadAssets
```
*Figure 5.3: Automated release workflow sequence mapping to SBT tasks.*

For details on release workflows, environment matrix configurations, and container images, see [Release Process and Containers](#5.3).

Sources: `[build.sbt:31-46]`, `[build.sbt:119-158]()`

---

## 5.4 Testing Infrastructure

Joern's testing infrastructure centers around reusable test fixtures provided by `x2cpg` and language-specific modules. Utilities such as `TestCpg`, `Code2CpgFixture`, and `LanguageFrontend` enable concise integration testing of AST creation, semantic passes, and dataflow queries. Additionally, end-to-end distribution tests validate staged frontends, analysis scripts, and query plugins in simulated user environments (such as `schema-extender.sh` [joern-cli/src/universal/schema-extender.sh:1-6]()).

```mermaid
graph TB
    subgraph "TestingFramework"
        testCpg["TestCpg / Code2CpgFixture"]
        languageFrontend["LanguageFrontend"]
        schemaExtender["schema-extender.sh [joern-cli/src/universal/schema-extender.sh:3]"]
    end

    subgraph "VerificationPasses"
        astCheck["AstAndCpgValidation"]
        flowCheck["DataflowAndQueryTests"]
        scriptCheck["ScriptSmokeTests"]
    end

    testCpg --> astCheck
    languageFrontend --> astCheck
    testCpg --> flowCheck
    schemaExtender --> scriptCheck
```
*Figure 5.4: Overview of testing layers linking test fixtures and execution scripts to validation tasks.*

For documentation on test fixtures, frontend test suites, and integration scripts, see [Testing Infrastructure](#5.4).

Sources: `[joern-cli/build.sbt:18-35]`, `[console/build.sbt:26]`, `[querydb/build.sbt:19]`, `[joern-cli/src/universal/schema-extender.sh:1-6]()`

---

