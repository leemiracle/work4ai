<!-- source: DeepWiki mcp.deepwiki.com · repo powsybl/powsybl-core · page 9 Contributing · fetched 2026-11-22 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pom.xml](pom.xml)
- [time-series/time-series-api/src/main/java/com/powsybl/timeseries/TimeSeries.java](time-series/time-series-api/src/main/java/com/powsybl/timeseries/TimeSeries.java)
- [time-series/time-series-api/src/test/java/com/powsybl/timeseries/TimeSeriesTest.java](time-series/time-series-api/src/test/java/com/powsybl/timeseries/TimeSeriesTest.java)

</details>



## Purpose and scope

This page summarizes contributor-facing information that can be verified from the supplied project files: the Maven parent project, its module list and Java version, and the `TimeSeries` API and tests. It does not prescribe repository workflows or quality gates that are not documented in those files. [pom.xml:10-27](), [pom.xml:51-99](), [time-series/time-series-api/src/main/java/com/powsybl/timeseries/TimeSeries.java:58-75](), [time-series/time-series-api/src/test/java/com/powsybl/timeseries/TimeSeriesTest.java:45-74]()

Sources: [pom.xml:10-27](), [pom.xml:51-99](), [time-series/time-series-api/src/main/java/com/powsybl/timeseries/TimeSeries.java:58-75](), [time-series/time-series-api/src/test/java/com/powsybl/timeseries/TimeSeriesTest.java:45-74]()

## Project and build context

The repository root POM declares `powsybl-core` as a Maven `pom`-packaged project and identifies the framework as software for building power-system-oriented applications. Its declared Java version is 21. [pom.xml:22-27](), [pom.xml:91-99]()

The root project aggregates modules including `commons`, `iidm`, `loadflow`, `time-series`, and `tools`; when contributing, identify the owning module and follow its existing package and test organization. The available root POM excerpt establishes module membership, but does not describe module-specific contribution rules. [pom.xml:51-89]()

**Sources:** [pom.xml:22-27](), [pom.xml:51-99]()

### Contributor view: Maven project entities

This diagram maps the Maven project concepts in the root POM to their named XML entities. [pom.xml:22-27](), [pom.xml:51-99]()

**Diagram: Root Maven project and contributor-relevant entities**

```mermaid
flowchart TD
    P["powsybl-core"]
    PACK["packaging: pom"]
    JAVA["java.version: 21"]
    MOD["modules"]
    COMMONS["commons"]
    IIDM["iidm"]
    LOADFLOW["loadflow"]
    TS["time-series"]
    TOOLS["tools"]
    SONAR["sonar.coverage.jacoco.xmlReportPaths"]

    P --> PACK
    P --> JAVA
    P --> MOD
    MOD --> COMMONS
    MOD --> IIDM
    MOD --> LOADFLOW
    MOD --> TS
    MOD --> TOOLS
    P --> SONAR
```

Sources: [pom.xml:22-27](), [pom.xml:51-99]()

## Code and API conventions visible in the supplied files

The `TimeSeries` API is a generic interface parameterized by point and series types. Its contract includes metadata access, index synchronization, point iteration and streaming, chunk splitting, and a name resolver. Default `stream()` and `iterator()` use their uncompressed counterparts; the default compressed stream and iterator also delegate to uncompressed access. [time-series/time-series-api/src/main/java/com/powsybl/timeseries/TimeSeries.java:58-75](), [time-series/time-series-api/src/main/java/com/powsybl/timeseries/TimeSeries.java:77-125](), [time-series/time-series-api/src/main/java/com/powsybl/timeseries/TimeSeries.java:128-135]()

For new or changed API behavior, tests should make the observable contract explicit. The supplied tests use JUnit Jupiter annotations and assertion methods, and include both ordinary and parameterized test patterns. [time-series/time-series-api/src/test/java/com/powsybl/timeseries/TimeSeriesTest.java:16-19](), [time-series/time-series-api/src/test/java/com/powsybl/timeseries/TimeSeriesTest.java:34-45]()

**Sources:** [time-series/time-series-api/src/main/java/com/powsybl/timeseries/TimeSeries.java:58-135](), [time-series/time-series-api/src/test/java/com/powsybl/timeseries/TimeSeriesTest.java:16-45]()

### Contributor view: API behavior and tests

This diagram connects the public `TimeSeries` API entities to the test class and behaviors demonstrated in the supplied test excerpt. [time-series/time-series-api/src/main/java/com/powsybl/timeseries/TimeSeries.java:58-75](), [time-series/time-series-api/src/main/java/com/powsybl/timeseries/TimeSeries.java:77-135](), [time-series/time-series-api/src/test/java/com/powsybl/timeseries/TimeSeriesTest.java:45-74](), [time-series/time-series-api/src/test/java/com/powsybl/timeseries/TimeSeriesTest.java:76-140]()

**Diagram: `TimeSeries` contract mapped to tests**

```mermaid
flowchart LR
    API["TimeSeries"]
    META["getMetadata"]
    SYNC["synchronize"]
    STREAM["stream and uncompressedStream"]
    ITER["iterator and uncompressedIterator"]
    SPLIT["split and splitByRanges"]
    CSV["parseCsv"]
    TEST["TimeSeriesTest"]
    REGULAR["testRegularTimeSeriesIndex"]
    IRREGULAR["testIrregularTimeSeriesIndex"]
    ASSERT["assertOnParsedTimeSeries"]

    API --> META
    API --> SYNC
    API --> STREAM
    API --> ITER
    API --> SPLIT
    CSV --> TEST
    TEST --> REGULAR
    TEST --> IRREGULAR
    REGULAR --> ASSERT
    IRREGULAR --> ASSERT
```

Sources: [time-series/time-series-api/src/main/java/com/powsybl/timeseries/TimeSeries.java:58-75](), [time-series/time-series-api/src/main/java/com/powsybl/timeseries/TimeSeries.java:77-135](), [time-series/time-series-api/src/test/java/com/powsybl/timeseries/TimeSeriesTest.java:45-74](), [time-series/time-series-api/src/test/java/com/powsybl/timeseries/TimeSeriesTest.java:76-140]()

## Testing guidance from the available tests

`TimeSeriesTest` demonstrates tests for CSV parsing into regular and irregular indexes. The shared `assertOnParsedTimeSeries` helper checks the parsed versions, series names and data types, and representative numeric and string values, including missing values. [time-series/time-series-api/src/test/java/com/powsybl/timeseries/TimeSeriesTest.java:45-74](), [time-series/time-series-api/src/test/java/com/powsybl/timeseries/TimeSeriesTest.java:76-140]()

The regular-index test supplies CSV variants with quoted fields and timestamps at different precision levels; the irregular-index test uses timestamps with a gap. These examples provide concrete test cases for preserving parsing behavior when changing `TimeSeries` CSV handling. [time-series/time-series-api/src/test/java/com/powsybl/timeseries/TimeSeriesTest.java:76-140]()

The API’s `createDouble` and `createString` factory methods validate non-null inputs and require provided value counts to match the index point count. Tests for changes to those factories should cover both valid construction and the corresponding invalid-input behavior. [time-series/time-series-api/src/main/java/com/powsybl/timeseries/TimeSeries.java:137-175]()

**Sources:** [time-series/time-series-api/src/test/java/com/powsybl/timeseries/TimeSeriesTest.java:45-74](), [time-series/time-series-api/src/test/java/com/powsybl/timeseries/TimeSeriesTest.java:76-140](), [time-series/time-series-api/src/main/java/com/powsybl/timeseries/TimeSeries.java:137-175]()

## Pull requests, CI, and SonarCloud

The supplied files identify the repository’s SCM connection and URL, and define a `sonar.coverage.jacoco.xmlReportPaths` property containing relative paths to an aggregated JaCoCo XML report. [pom.xml:30-34](), [pom.xml:91-99]()

The provided content does not include pull-request instructions, CI workflow definitions, SonarCloud project settings, code-style rules, coverage thresholds, or required quality-gate status. Therefore, this page cannot establish those requirements or describe the CI/SonarCloud execution flow. Contributors should consult the repository’s current contribution documentation and workflow configuration for those project policies; those files were not included in the supplied material. [pom.xml:30-34](), [pom.xml:91-99]()

**Sources:** [pom.xml:30-34](), [pom.xml:91-99]()

---

