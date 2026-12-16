<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · page 7 Build System · fetched 2026-11-22 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pom.xml](pom.xml)
- [time-series/time-series-api/src/main/java/com/powsybl/timeseries/TimeSeries.java](time-series/time-series-api/src/main/java/com/powsybl/timeseries/TimeSeries.java)
- [time-series/time-series-api/src/test/java/com/powsybl/timeseries/TimeSeriesTest.java](time-series/time-series-api/src/test/java/com/powsybl/timeseries/TimeSeriesTest.java)

</details>



## Purpose and Scope

This page gives a high-level map of the Maven build for PowSyBl Core. The repository root POM identifies the project as `powsybl-core`, uses `pom` packaging, and declares the modules included in the build. The POM also sets shared properties, including the Java version and dependency versions. [pom.xml:13-27]()[pom.xml:51-89]()[pom.xml:91-158]()

The sections below connect the build’s main concerns—module organization, configuration, local builds, CI, and distribution—to one another. For details, see [Module Structure](#7.1), [Maven Configuration](#7.2), [Building and Installing](#7.3), [CI/CD Pipeline](#7.4), and [Distribution Package](#7.5).

Sources: [pom.xml:13-27](), [pom.xml:51-89](), [pom.xml:91-158]()

## Build System at a Glance

The root `pom.xml` is the project-level entry point: it declares the modules and shared properties. The module list spans foundational components, analysis and conversion areas, tests, and distribution-related projects. The root POM excerpt establishes that list; module-specific POMs determine details of how individual projects are packaged and related. [pom.xml:51-89]()

**Diagram: Project POM and module entry points**

```mermaid
graph TD
    Root["pom.xml: powsybl-core"]
    Root --> Commons["commons"]
    Root --> Iidm["iidm"]
    Root --> Cgmes["cgmes"]
    Root --> Loadflow["loadflow"]
    Root --> Contingency["contingency"]
    Root --> Security["security-analysis"]
    Root --> Distribution["distribution-core"]
    Root --> Packager["itools-packager"]
    Root --> TimeSeries["time-series"]
```

Sources: [pom.xml:51-89]()

The build configuration also defines shared properties such as `java.version`, `maven.compat`, and version properties for third-party libraries. These properties provide a central place to review selected build and dependency versions. [pom.xml:91-158]()

**Diagram: Shared property names and the Maven configuration entity**

```mermaid
graph LR
    RootPom["pom.xml"]
    RootPom --> JavaVersion["java.version"]
    RootPom --> MavenCompat["maven.compat"]
    RootPom --> JacksonVersion["jackson.version"]
    RootPom --> GroovyVersion["groovy.version"]
    RootPom --> Rdf4jVersion["rdf4j.version"]
    RootPom --> JunitVersion["junit-jupiter.version"]
```

Sources: [pom.xml:91-158]()

## 7.1 Module Structure

The root POM’s `<modules>` section is the index of projects participating in the Maven build. It includes modules such as `commons`, `iidm`, `cgmes`, `loadflow`, `contingency`, `security-analysis`, `time-series`, and `distribution-core`. The complete list is available in the root POM; consult the child page for the organization of aggregator projects and module dependencies. [pom.xml:51-89]()

For details, see [Module Structure](#7.1).

Sources: [pom.xml:51-89]()

## 7.2 Maven Configuration

The root POM declares the project coordinates and inherits from `com.powsybl:powsybl-parent:29`. Its shared properties include `java.version` set to `21`, `maven.compat` set to `3.9.9`, and version properties for external dependencies. The POM also contains a `<profiles>` section; consult the child page for a detailed account of dependency management and profile behavior. [pom.xml:13-24]()[pom.xml:91-158]()[pom.xml:160-161]()

For details, see [Maven Configuration](#7.2).

Sources: [pom.xml:13-24](), [pom.xml:91-158](), [pom.xml:160-161]()

## 7.3 Building and Installing

Build and installation instructions—including Maven and Maven Wrapper usage, `install.sh`, and producing the iTools distribution—are covered in the child page. This overview does not prescribe commands because the supplied root POM excerpt identifies the project configuration but does not provide those operational instructions.

For details, see [Building and Installing](#7.3).

Sources: [pom.xml:13-27](), [pom.xml:51-89]()

## 7.4 CI/CD Pipeline

The CI/CD child page covers the repository workflows, fork pull-request handling, and Sonar analysis. The supplied root POM excerpt defines a `sonar.coverage.jacoco.xmlReportPaths` property, with paths pointing to an aggregate JaCoCo report under `distribution-core/target/site/jacoco-aggregate/`. Workflow behavior is documented separately. [pom.xml:91-99]()

For details, see [CI/CD Pipeline](#7.4).

Sources: [pom.xml:91-99]()

## 7.5 Distribution Package

The root POM includes both `distribution-core` and `itools-packager` in the Maven reactor. The child page explains how these projects contribute to the distribution package and documents its contents. [pom.xml:51-89]()

For details, see [Distribution Package](#7.5).

Sources: [pom.xml:51-89]()

---

